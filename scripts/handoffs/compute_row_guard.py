#!/usr/bin/env python3
"""Deterministic compute-row payload classification guard (RTG-100).

Prevents non-inference payloads (repo indexers like ``gitnexus analyze``,
test/lint tools like ``pytest``/``ruff``/``mypy``, handoff index/intake
validators, ripgrep/grep searches, static analysis, doc generators, and pure
git/disk audits) from being published or admitted as compute rows on inference
regions (``gpu``, ``gpu-q*``, ``q0``..``q3``, ``half``, ``whole-host``, etc.).

Read-only and fail-closed:
  - Unknown commands fail closed (``UNKNOWN_PAYLOAD_FAIL_CLOSED``).
  - Non-inference payloads on compute regions route fail-closed to
    ``class: "non-inference"`` (``NON_INFERENCE_PAYLOAD_ON_COMPUTE_REGION``).
  - Build lanes (``cmake``/``hipcc``/``ninja``/``make``/``ctest``) require an
    explicit bounded build-core pin (e.g. ``taskset -c 16-23``).
  - Genuine inference/kernel benchmarks (``llama-server``, ``llama-bench``,
    ``llama-perplexity``, ``llama-completion``, ``test-backend-ops``,
    ``rocprofv3``, ``whisper-server``, ``tts-server``, etc.) are cleanly
    admitted.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

SCHEMA_VERSION = "epyc.compute_row_guard.v1"

ADMITTED_CODE = "ADMITTED_COMPUTE_ROW"
NON_INFERENCE_CODE = "NON_INFERENCE_PAYLOAD_ON_COMPUTE_REGION"
NON_INFERENCE_OWNER_TURN_CODE = "NON_INFERENCE_NOT_COMPUTE_ROW"
UNPINNED_BUILD_CODE = "UNPINNED_BUILD_ON_COMPUTE_REGION"
UNKNOWN_PAYLOAD_CODE = "UNKNOWN_PAYLOAD_FAIL_CLOSED"

MAX_SCRIPT_BYTES = 262_144

# Compute regions where non-inference payloads must never hold grants.
COMPUTE_REGION_TOKENS = frozenset(
    {
        "gpu",
        "gpu-q0",
        "gpu-q1",
        "gpu-q2",
        "gpu-q3",
        "gpu-quiet",
        "half-gpu",
        "mi210",
        "mi210_0",
        "rocm0",
        "q0",
        "q1",
        "q2",
        "q3",
        "quarter",
        "any-cpu-quarter",
        "half",
        "half-cpu",
        "whole-host",
        "quiet-host",
        "host",
        "multi-quarter",
    }
)
COMPUTE_SHAPES = frozenset(
    {
        "gpu",
        "gpu-q0",
        "gpu-q1",
        "gpu-q2",
        "gpu-q3",
        "half-gpu",
        "quarter",
        "sub-quarter",
        "half",
        "half-cpu",
        "host",
        "whole-host",
        "quiet-host",
        "multi-quarter(2)",
        "multi-quarter(3)",
    }
)
CORE_RANGE_RX = re.compile(r"^\d+(?:-\d+)?$")
WHOLE_HOST_REGION_RX = re.compile(r"^(?:0-95|0-191|whole-host|host|quiet-host|all)$", re.I)

# Non-inference tool rules: (label, compiled regex matching an executable segment).
NON_INFERENCE_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("gitnexus", re.compile(r"(?:^|[/\s])gitnexus(?:-analyze\.sh|\b)", re.I)),
    ("pytest", re.compile(r"(?:^|[/\s])(?:py\.?test|pytest)\b", re.I)),
    ("ruff", re.compile(r"(?:^|[/\s])ruff\b", re.I)),
    ("mypy", re.compile(r"(?:^|[/\s])mypy\b", re.I)),
    ("index_state", re.compile(r"(?:^|[/\s])index_state\.py\b", re.I)),
    ("validate_intake", re.compile(r"(?:^|[/\s])validate_intake(?:\.py|\.sh)?\b", re.I)),
    ("ripgrep_grep", re.compile(r"(?:^|[/\s])(?:rg|ripgrep|[ef]?grep|ag|ack)\b")),
    (
        "static_analysis",
        re.compile(
            r"(?:^|[/\s])(?:flake8|pylint|black|isort|clang-tidy|cppcheck|bandit|pyright|semgrep|vulture|shellcheck)\b",
            re.I,
        ),
    ),
    (
        "doc_index_gen",
        re.compile(
            r"(?:^|[/\s])(?:build_handoff_timeline\.py|index_regen\.py|box_index\.py|"
            r"handoff_compact\.py|task_lint\.py|cleanup_brief_accept_cd\.py|mkdocs|sphinx-build)\b",
            re.I,
        ),
    ),
    (
        "git_disk_audit",
        re.compile(
            r"(?:^|[/\s])(?:git\s+(?:log|status|diff|grep|ls-tree|show|branch|rev-parse|shortlog)\b|"
            r"(?:du|df|ncdu|find)\b|disk_janitor(?:\.sh)?\b)",
            re.I,
        ),
    ),
)

# Genuine inference / kernel-benchmark binaries mapped to workload class.
INFERENCE_BINARIES: dict[str, str] = {
    "llama-server": "abba_served",
    "llama-completion": "abba_served",
    "llama-cli": "abba_served",
    "llama-bench": "llamabench",
    "llama-perplexity": "ppl",
    "llama-quantize": "llamabench",
    "llama-imatrix": "ppl",
    "test-backend-ops": "tbo",
    "rocprofv3": "llamabench",
    "rocprof": "llamabench",
    "whisper-server": "abba_served",
    "whisper-cli": "abba_served",
    "whisper-bench": "llamabench",
    "tts-server": "abba_served",
    "qwentts-server": "abba_served",
    "qwentts-cli": "abba_served",
}

BUILD_BINARIES = frozenset({"cmake", "hipcc", "ninja", "make", "ctest"})
INFERENCE_HELPER_SCRIPTS = frozenset(
    {
        "preflight_membw.sh",
        "verify_ggml_linkage.sh",
        "verify_llama_cpp.sh",
        "verify_kernel_store.sh",
        "verify_speech_kernels.sh",
    }
)

WRAPPER_BINARIES = frozenset(
    {"env", "numactl", "taskset", "nice", "ionice", "timeout", "stdbuf", "time", "exec", "nohup"}
)
INTERPRETER_BINARIES = frozenset({"python", "python3", "bash", "sh"})
VAR_ASSIGN_RX = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=.*$")
FLAGS_WITH_VALUE = frozenset(
    {
        "-c",
        "-n",
        "-u",
        "-t",
        "-s",
        "-C",
        "-p",
        "--cpunodebind",
        "--membind",
        "--physcpubind",
        "--interleave",
        "--cpu-list",
    }
)
SHELL_SPLIT_RX = re.compile(r"(?:&&|\|\||[;\n|])")
PIN_IN_CMD_RX = re.compile(
    r"(?:\btaskset\s+-c\s+\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*\b|"
    r"\bnumactl\s+[^;\n|]*(?:--physcpubind|--cpunodebind)\s*=?\s*\d+)",
    re.I,
)


@dataclass(frozen=True)
class GuardDecision:
    """Fail-closed compute-row classification result."""

    admitted: bool
    row_id: str
    row_class: str
    code: str
    reason: str
    workload_class: str | None
    region: str
    compute_region: bool
    matched_tools: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": SCHEMA_VERSION,
            "admitted": self.admitted,
            "row_id": self.row_id,
            "class": self.row_class,
            "row_class": self.row_class,
            "code": self.code,
            "reason": self.reason,
            "workload_class": self.workload_class,
            "region": self.region,
            "compute_region": self.compute_region,
            "matched_tools": list(self.matched_tools),
        }


def is_compute_region(
    region: str,
    *,
    shape: str = "",
    substrate: str = "",
    lane: str = "",
    cpu_cores: str = "",
) -> tuple[bool, str]:
    """Return ``(is_compute_region, normalized_region_label)``."""
    raw = str(region or "").strip()
    shape_norm = str(shape or "").strip().lower()
    sub_norm = str(substrate or "").strip().lower()
    lane_norm = str(lane or "").strip().lower()
    cores_norm = str(cpu_cores or "").strip()

    label = raw or shape_norm or cores_norm or lane_norm or sub_norm or ""
    if raw.lower() in ("none", "owner-turn", "non-inference", "local-turn"):
        return False, raw

    tokens = [t.strip().lower() for t in re.split(r"[,+\s]+", raw) if t.strip()]
    for tok in tokens:
        if tok in COMPUTE_REGION_TOKENS or tok.startswith(("gpu-q", "mi210", "rocm")):
            return True, label
        if CORE_RANGE_RX.match(tok):
            return True, label

    if shape_norm in COMPUTE_SHAPES or shape_norm.startswith("gpu-q"):
        return True, label
    if sub_norm in ("cpu", "gpu") or lane_norm in ("cpu", "gpu"):
        return True, label
    if cores_norm and any(CORE_RANGE_RX.match(c.strip()) for c in cores_norm.split(",")):
        return True, label
    return False, label or "unspecified"


def _strip_comments_and_continuations(text: str) -> str:
    joined = re.sub(r"\\\r?\n", " ", text)
    kept: list[str] = []
    for line in joined.splitlines():
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        kept.append(line)
    return "\n".join(kept)


def extract_command_segments(command: str) -> list[str]:
    """Split shell command text into normalized non-comment command segments."""
    cleaned = _strip_comments_and_continuations(command)
    if not cleaned.strip():
        return []
    segments: list[str] = []
    for seg in SHELL_SPLIT_RX.split(cleaned):
        s = seg.strip()
        if s:
            segments.append(s)
    return segments


def _extract_command_segments_with_pipe(command: str) -> list[tuple[str, bool]]:
    """Split shell command text into ``(segment, is_pipe_consumer)`` pairs."""
    cleaned = _strip_comments_and_continuations(command)
    if not cleaned.strip():
        return []
    out: list[tuple[str, bool]] = []
    for chunk in re.split(r"(?:&&|\|\||[;\n])", cleaned):
        c = chunk.strip()
        if not c:
            continue
        pipe_parts = [p.strip() for p in c.split("|") if p.strip()]
        for idx, part in enumerate(pipe_parts):
            out.append((part, idx > 0))
    return out


def _head_executable(segment: str) -> tuple[str, list[str]]:
    """Peel env assignments and process wrappers to reveal the primary executable."""
    try:
        tokens = shlex.split(segment, comments=True)
    except ValueError:
        tokens = segment.split()
    if not tokens:
        return "", []

    idx = 0
    while idx < len(tokens):
        tok = tokens[idx]
        if VAR_ASSIGN_RX.match(tok):
            idx += 1
            continue
        base = Path(tok).name
        if base in WRAPPER_BINARIES:
            idx += 1
            while idx < len(tokens):
                arg = tokens[idx]
                if arg == "--":
                    idx += 1
                    break
                if arg in FLAGS_WITH_VALUE:
                    idx += 2
                    continue
                if arg.startswith("-") or VAR_ASSIGN_RX.match(arg):
                    idx += 1
                    continue
                break
            continue
        if base in INTERPRETER_BINARIES:
            # Handle `python3 -m pytest`, `bash -c "pytest ..."`, `python3 scripts/handoffs/index_state.py`.
            rest = tokens[idx + 1 :]
            if len(rest) >= 2 and rest[0] == "-m":
                return rest[1], rest[2:]
            if len(rest) >= 2 and rest[0] in ("-c", "-lc"):
                return base, rest
            for sub_idx, arg in enumerate(rest):
                if arg.startswith("-"):
                    continue
                return Path(arg).name, rest[sub_idx + 1 :]
            return base, rest
        return base, tokens[idx + 1 :]
    return "", []


def _extract_row_command_text(row: Mapping[str, Any], base_dir: Path | None = None) -> tuple[str, list[Path]]:
    """Collect executable command text from inline fields or launcher script files."""
    parts: list[str] = []
    for key in ("command", "cmd", "exec", "script"):
        val = row.get(key)
        if isinstance(val, str) and val.strip():
            parts.append(val.strip())
    args = row.get("args")
    if isinstance(args, Sequence) and not isinstance(args, (str, bytes)):
        joined = " ".join(str(x) for x in args if x is not None)
        if joined.strip():
            parts.append(joined.strip())

    launcher_files: list[Path] = []
    launcher = row.get("launcher")
    if isinstance(launcher, Mapping):
        for key in ("cmd", "engine"):
            val = launcher.get(key)
            if isinstance(val, str) and val.strip():
                parts.append(val.strip())
        lpath = launcher.get("path")
    elif isinstance(launcher, str):
        lpath = launcher
    else:
        lpath = None

    if isinstance(lpath, str) and lpath.strip():
        p = Path(lpath.strip())
        if not p.is_absolute() and base_dir is not None:
            p = base_dir / p
        if p.is_file() and p.stat().st_size <= MAX_SCRIPT_BYTES:
            launcher_files.append(p)
            parts.append(p.read_text(encoding="utf-8", errors="replace"))

    return "\n".join(parts), launcher_files


def _has_bounded_build_pin(command_text: str, row: Mapping[str, Any]) -> bool:
    """Return True if a build lane declares an explicit bounded CPU core pin."""
    if PIN_IN_CMD_RX.search(command_text):
        # Reject explicit 0-95 whole-host pins masquerading as bounded build pins.
        for m in re.finditer(r"(?:taskset\s+-c|--physcpubind\s*=?\s*)(\d+(?:-\d+)?)", command_text):
            if m.group(1) in ("0-95", "0-191"):
                return False
        return True
    cpu_cores = str(row.get("cpu_cores") or row.get("build_cores") or "").strip()
    if cpu_cores and not WHOLE_HOST_REGION_RX.match(cpu_cores):
        return True
    region = str(row.get("region") or row.get("regions") or "").strip()
    if region and re.fullmatch(r"\d+-\d+", region) and not WHOLE_HOST_REGION_RX.match(region):
        return True
    return False


def _match_non_inference_segment(segment: str, head: str, rest: list[str]) -> str | None:
    """Return matched non-inference label if segment runs a non-inference tool."""
    # Unpack `bash -c "..."` / `sh -c "..."` payloads recursively.
    if head in ("bash", "sh") and len(rest) >= 2 and rest[0] in ("-c", "-lc"):
        inner_segs = extract_command_segments(rest[1])
        for inner in inner_segs:
            inner_head, inner_rest = _head_executable(inner)
            hit = _match_non_inference_segment(inner, inner_head, inner_rest)
            if hit:
                return hit

    # Direct check on head executable + first argument for interpreter calls.
    effective = f"{head} {' '.join(rest[:2])}".strip() if rest else head
    for label, pattern in NON_INFERENCE_RULES:
        if pattern.search(effective) or pattern.search(segment):
            # Avoid false positives on model paths/flags containing e.g. `-g` or `find` substring in path.
            if label == "git_disk_audit" and head not in ("git", "du", "df", "ncdu", "find", "disk_janitor", "disk_janitor.sh"):
                continue
            if label == "ripgrep_grep" and head not in ("rg", "ripgrep", "grep", "egrep", "fgrep", "ag", "ack"):
                continue
            return label
    return None


def classify_row(row: Mapping[str, Any], *, base_dir: Path | None = None) -> GuardDecision:
    """Classify a single row spec or pool entry fail-closed."""
    row_id = str(row.get("id") or row.get("row_id") or "<unnamed>")
    raw_region = str(row.get("region") or row.get("regions") or "")
    shape = str(row.get("shape") or "")
    substrate = str(row.get("substrate") or "")
    lane = str(row.get("lane") or "")
    cpu_cores = str(row.get("cpu_cores") or "")
    kind = str(row.get("kind") or "compute").strip().lower()

    compute_reg, region_label = is_compute_region(
        raw_region,
        shape=shape,
        substrate=substrate,
        lane=lane,
        cpu_cores=cpu_cores,
    )
    # Default compute rows with omitted region are treated as targeting compute.
    effective_compute_region = compute_reg or (kind == "compute" and not raw_region.strip())

    cmd_text, _ = _extract_row_command_text(row, base_dir=base_dir)
    seg_pairs = _extract_command_segments_with_pipe(cmd_text)

    if not seg_pairs:
        return GuardDecision(
            admitted=False,
            row_id=row_id,
            row_class="unknown",
            code=UNKNOWN_PAYLOAD_CODE,
            reason="missing executable command/launcher payload (fail-closed)",
            workload_class=None,
            region=region_label,
            compute_region=effective_compute_region,
            matched_tools=(),
        )

    noninf_hits: list[str] = []
    pipe_filter_hits: list[str] = []
    inf_hits: list[tuple[str, str]] = []
    build_hits: list[str] = []
    unknown_heads: list[str] = []

    for seg, is_pipe_consumer in seg_pairs:
        head, rest = _head_executable(seg)
        if not head:
            continue
        noninf = _match_non_inference_segment(seg, head, rest)
        if noninf:
            if is_pipe_consumer and noninf == "ripgrep_grep":
                pipe_filter_hits.append(noninf)
            else:
                noninf_hits.append(noninf)
            continue
        # Handle inline `bash -c "llama-bench ..."` payloads.
        if head in ("bash", "sh") and len(rest) >= 2 and rest[0] in ("-c", "-lc"):
            inner_segs = extract_command_segments(rest[1])
            for inner in inner_segs:
                ih, _ = _head_executable(inner)
                if ih in INFERENCE_BINARIES:
                    inf_hits.append((ih, INFERENCE_BINARIES[ih]))
                elif ih in BUILD_BINARIES:
                    build_hits.append(ih)
                elif ih:
                    unknown_heads.append(ih)
            continue

        if head in INFERENCE_BINARIES:
            inf_hits.append((head, INFERENCE_BINARIES[head]))
        elif head in BUILD_BINARIES:
            build_hits.append(head)
        elif head in INFERENCE_HELPER_SCRIPTS or head in ("cd", "export", "echo", "mkdir", "true"):
            continue
        else:
            unknown_heads.append(head)

    if not inf_hits and not build_hits and pipe_filter_hits:
        noninf_hits.extend(pipe_filter_hits)

    if noninf_hits:
        dedup = tuple(dict.fromkeys(noninf_hits))
        if effective_compute_region:
            return GuardDecision(
                admitted=False,
                row_id=row_id,
                row_class="non-inference",
                code=NON_INFERENCE_CODE,
                reason=(
                    f"non-inference payload ({', '.join(dedup)}) requested on compute region "
                    f"{region_label!r}; run in owner turn, never as a compute row"
                ),
                workload_class="non_inference",
                region=region_label,
                compute_region=True,
                matched_tools=dedup,
            )
        return GuardDecision(
            admitted=False,
            row_id=row_id,
            row_class="non-inference",
            code=NON_INFERENCE_OWNER_TURN_CODE,
            reason=f"non-inference payload ({', '.join(dedup)}) routed out of compute pool",
            workload_class="non_inference",
            region=region_label,
            compute_region=False,
            matched_tools=dedup,
        )

    if inf_hits:
        tools = tuple(dict.fromkeys(tool for tool, _ in inf_hits))
        workload = inf_hits[-1][1]
        if kind == "non-inference":
            return GuardDecision(
                admitted=False,
                row_id=row_id,
                row_class="non-inference",
                code=NON_INFERENCE_OWNER_TURN_CODE,
                reason="row explicitly declares kind=non-inference",
                workload_class="non_inference",
                region=region_label,
                compute_region=effective_compute_region,
                matched_tools=tools,
            )
        return GuardDecision(
            admitted=True,
            row_id=row_id,
            row_class="inference",
            code=ADMITTED_CODE,
            reason=f"admitted inference/kernel workload ({', '.join(tools)}) on {region_label!r}",
            workload_class=workload,
            region=region_label,
            compute_region=effective_compute_region,
            matched_tools=tools,
        )

    if build_hits:
        tools = tuple(dict.fromkeys(build_hits))
        if _has_bounded_build_pin(cmd_text, row):
            return GuardDecision(
                admitted=True,
                row_id=row_id,
                row_class="inference",
                code=ADMITTED_CODE,
                reason=f"admitted pinned kernel build lane ({', '.join(tools)}) on {region_label!r}",
                workload_class="build_hip",
                region=region_label,
                compute_region=effective_compute_region,
                matched_tools=tools,
            )
        return GuardDecision(
            admitted=False,
            row_id=row_id,
            row_class="non-inference",
            code=UNPINNED_BUILD_CODE,
            reason=(
                f"build command ({', '.join(tools)}) on {region_label!r} lacks explicit bounded "
                "build-core pin (e.g. taskset -c 16-23)"
            ),
            workload_class="build_hip",
            region=region_label,
            compute_region=effective_compute_region,
            matched_tools=tools,
        )

    unk = tuple(dict.fromkeys(unknown_heads))
    return GuardDecision(
        admitted=False,
        row_id=row_id,
        row_class="unknown",
        code=UNKNOWN_PAYLOAD_CODE,
        reason=f"unrecognized command payload ({', '.join(unk) or 'empty'}); fail-closed for compute admission",
        workload_class=None,
        region=region_label,
        compute_region=effective_compute_region,
        matched_tools=unk,
    )


def _load_structured(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        return yaml.safe_load(text)
    return json.loads(text)


def check_pool(pool_path: Path) -> dict[str, Any]:
    """Validate every row in a YAML/JSON pool manifest."""
    doc = _load_structured(pool_path)
    if not isinstance(doc, Mapping) or not isinstance(doc.get("rows"), list):
        raise ValueError(f"pool manifest {pool_path} must be a mapping with a 'rows' list")
    results = [classify_row(r, base_dir=pool_path.parent) for r in doc["rows"] if isinstance(r, Mapping)]
    admitted = sum(1 for r in results if r.admitted)
    rejected = len(results) - admitted
    return {
        "schema": SCHEMA_VERSION,
        "pool_path": str(pool_path),
        "total": len(results),
        "admitted": admitted,
        "rejected": rejected,
        "all_admitted": rejected == 0 and len(results) > 0,
        "results": [r.to_dict() for r in results],
    }


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compute-row payload classification guard (RTG-100).")
    ap.add_argument("--check-row", type=Path, help="Path to a JSON or YAML row spec to classify")
    ap.add_argument("--check-pool", type=Path, help="Path to a YAML or JSON pool manifest (with 'rows:')")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = ap.parse_args(argv)

    if not args.check_row and not args.check_pool:
        ap.error("provide at least one of --check-row or --check-pool")

    payload: dict[str, Any] = {}
    ok = True

    if args.check_row:
        raw = _load_structured(args.check_row)
        if isinstance(raw, list):
            decs = [classify_row(item, base_dir=args.check_row.parent) for item in raw if isinstance(item, Mapping)]
            all_ok = all(d.admitted for d in decs)
            ok = ok and all_ok
            payload["row_checks"] = [d.to_dict() for d in decs]
        elif isinstance(raw, Mapping):
            dec = classify_row(raw, base_dir=args.check_row.parent)
            ok = ok and dec.admitted
            payload["row_check"] = dec.to_dict()
        else:
            raise ValueError(f"row file {args.check_row} must contain a mapping or list of mappings")

    if args.check_pool:
        pool_res = check_pool(args.check_pool)
        ok = ok and bool(pool_res["all_admitted"])
        payload["pool_check"] = pool_res

    if args.json:
        out = payload["row_check"] if ("row_check" in payload and "pool_check" not in payload) else (
            payload["pool_check"] if ("pool_check" in payload and "row_check" not in payload) else payload
        )
        print(json.dumps(out, indent=2))
    else:
        if "row_check" in payload:
            r = payload["row_check"]
            status = "ADMIT" if r["admitted"] else "REFUSE"
            print(f"{status} {r['row_id']} class={r['class']} code={r['code']} region={r['region']}: {r['reason']}")
        if "row_checks" in payload:
            for r in payload["row_checks"]:
                status = "ADMIT" if r["admitted"] else "REFUSE"
                print(f"{status} {r['row_id']} class={r['class']} code={r['code']} region={r['region']}: {r['reason']}")
        if "pool_check" in payload:
            pc = payload["pool_check"]
            print(f"POOL {pc['pool_path']}: {pc['admitted']}/{pc['total']} admitted, {pc['rejected']} rejected")
            for r in pc["results"]:
                status = "ADMIT" if r["admitted"] else "REFUSE"
                print(f"  {status} {r['row_id']} [{r['workload_class']}] ({r['code']})")

    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
