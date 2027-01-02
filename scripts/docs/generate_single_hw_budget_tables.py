#!/usr/bin/env python3
"""Render the v15 capacity tables from local, pinned evidence. No runtime probes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH_REPO = Path("/workspace/repos/epyc-inference-research")
RESEARCH_URL = "https://github.com/pestopoppa/epyc-inference-research/blob"
CPU_RECEIPT = Path(
    "/mnt/raid0/llm/kernels/builds/cpu-20270101-bc695d6a00-v15.0/BUILD_INFO.json"
)
CPU_RECEIPT_SHA256 = "bb05c6f518464efa214321604b7fc5c4dc49941eab68897d830e4d697898f67e"
V15_STAGED = "83e0d0f42365976b531bab14dcf37bd1f503c241"
V15_ASSAY = "b39459963a274b84996ad1c2445203dfa33a63ab"
V15P1_ASSAY = "dfa77caee67c87a3b736dcf549e9798b7aa20240"
GPU_DIR = "data/v15_dual_mi210_assay_20270101"
CANDIDATE_DIR = "data/v15p1_hotdrop_assay_20270102"
GPU_COUNT = 2
GPU_GIB = 64
MISSING = "—"
SECTIONS = {
    "gpu": "MI210-only (pure GPU)",
    "cpu": "EPYC + RAM only (pure CPU)",
    "hybrid": "MI210 + EPYC (hybrid offload / split)",
}


@dataclass(frozen=True)
class Profile:
    release: str
    placement: str
    label: str
    model: str | None = None
    quant: str | None = None
    kv: str | None = None
    gpus: int | None = None
    caps_mib: tuple[int | None, ...] | None = None
    # Distinct GPU-resident experts and total model experts, when verified.
    experts: tuple[int, int] | None = None
    fit: str | None = None
    workload: str | None = None
    prefill: float | None = None
    plain_first: float | None = None
    plain_median: float | None = None
    dflash_first: float | None = None
    dflash_median: float | None = None
    reported_decode: str | None = None
    peak: str | None = None
    source: str | None = None


def vram_ceiling(gpus: int | None, caps_mib: tuple[int | None, ...] | None = None) -> str:
    """Calculate physical HBM; list enforced per-card limits only if supplied."""
    if gpus is not None and (type(gpus) is not int or not 0 <= gpus <= GPU_COUNT):
        raise ValueError("invalid active MI210 count")
    if caps_mib is not None and (
        gpus is None or len(caps_mib) != gpus
        or any(cap is not None and (type(cap) is not int or not 0 <= cap <= GPU_GIB * 1024)
               for cap in caps_mib)
    ):
        raise ValueError("expected one valid MiB cap per active MI210")
    if gpus is None:
        return MISSING
    if gpus == 0:
        return "N/A"
    physical = f"{gpus * GPU_GIB} GiB physical ({GPU_GIB} GiB/card)"
    enforced = " / ".join(
        MISSING if cap is None else f"{cap:,} MiB" for cap in caps_mib
    ) if caps_mib is not None else MISSING
    return f"{physical}; enforced {enforced}"


def residency(experts: tuple[int, int] | None, placement: str) -> str:
    if experts is None:
        return "CPU only; GPU experts N/A" if placement == "cpu" else MISSING
    resident, total = experts
    if type(resident) is not int or type(total) is not int or not 0 <= resident <= total or total == 0:
        raise ValueError("expected GPU-resident expert count within positive model total")
    if placement == "cpu" and resident != 0:
        raise ValueError("CPU-only profiles cannot have GPU-resident experts")
    if resident == total:
        mode = "all experts resident"
    elif resident:
        mode = "partial residency"
    else:
        mode = "CPU only" if placement == "cpu" else "no GPU-resident experts"
    return f"{mode} ({resident:,}/{total:,} GPU experts)"


def replay_banner(cpu: dict, parity: dict) -> str:
    claims = []
    greedy = cpu.get("greedy_sha256")
    if valid_sha256(greedy):
        claims.append(f"v15.0 Cool-48T greedy smoke recorded a bit-exact SHA `{greedy}` (CPU)")
    baseline = parity.get("v15p0_sha")
    candidate = parity.get("v15p1_off_sha")
    if valid_sha256(baseline) and valid_sha256(candidate):
        if baseline == candidate and parity.get("bit_exact_match") is True:
            claims.append(f"v15.0 → v15.1 Qwen4 StopHarm-OFF smoke matched output SHA `{baseline}` (Parity)")
        elif baseline != candidate and parity.get("bit_exact_match") is False:
            claims.append("v15.0 → v15.1 Qwen4 StopHarm-OFF output SHA differed (Parity)")
    return "**Replay determinism** — " + (". ".join(claims) + "." if claims else "unmeasured")


def valid_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def cell(value: str | float | None) -> str:
    if value is None or value == "":
        return MISSING
    return str(value).replace("\\", "\\\\").replace("|", r"\|").replace("\n", " ").replace("\r", " ")


def table(headers: tuple[str, ...], rows: list[tuple]) -> list[str]:
    return [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(map(cell, row)) + " |" for row in rows),
    ]


def render(
    hardware: str, profiles: list[Profile], banner: str, sources: dict[str, str],
    release_status: str | None = None,
) -> str:
    lines = [
        "<!-- Generated by scripts/docs/generate_single_hw_budget_tables.py. -->",
        "# Single-hardware capacity and performance budgets — v15.0 / v15.1",
        "", hardware, "", banner, "",
        "Regenerate from the repository root with "
        "`python3 scripts/docs/generate_single_hw_budget_tables.py`.",
        "",
        "**—** means unreported or unmeasured. **N/A** means inapplicable. Physical HBM is a "
        "hardware ceiling. Fit observations apply to the stated workload and placement.",
        "The separate reported-rate column preserves smoke or benchmark summaries whose "
        "first-request or median status is unspecified.",
    ]
    if release_status:
        lines.extend(["", release_status])
    for placement, heading in SECTIONS.items():
        rows = [p for p in profiles if p.placement == placement]
        lines.extend(["", f"## {heading}", "", "### Capacity", ""])
        lines.extend(table(
            ("Profile", "Model", "Weight quant", "KV K/V dtype", "VRAM ceiling / cap",
             "Expert residency", "Fit observation", "Peak memory", "Receipt"),
            [(f"{p.release} {p.label}", p.model, p.quant, p.kv, vram_ceiling(p.gpus, p.caps_mib),
              residency(p.experts, placement), p.fit, p.peak, p.source) for p in rows],
        ))
        lines.extend(["", "### Performance", ""])
        lines.extend(table(
            ("Profile", "Workload", "Prefill tok/s", "Plain first tok/s", "Plain median tok/s",
             "DFlash2 first tok/s", "DFlash2 median tok/s", "Other reported decode tok/s", "Receipt"),
            [(f"{p.release} {p.label}", p.workload, p.prefill, p.plain_first, p.plain_median,
              p.dflash_first, p.dflash_median, p.reported_decode, p.source) for p in rows],
        ))
    lines.extend(["", "## Source receipts", ""])
    lines.extend(f"- **{label}** — {source}" for label, source in sources.items())
    return "\n".join(lines) + "\n"


def local_receipt(path: Path, expected_sha: str | None = None) -> tuple[dict, str]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected_sha is not None and digest != expected_sha:
        raise ValueError(f"{path}: expected SHA-256 {expected_sha}, got {digest}")
    return json.loads(raw), digest


def research_receipt(repo: Path, revision: str, path: str) -> tuple[dict, str]:
    result = subprocess.run(
        ["git", "-C", str(repo), "show", f"{revision}:{path}"],
        capture_output=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""},
    )
    if result.returncode:
        raise ValueError(f"{repo}: missing local Git object {revision}:{path}")
    raw = result.stdout
    digest = hashlib.sha256(raw).hexdigest()
    return json.loads(raw), f"[`{path}`]({RESEARCH_URL}/{revision}/{path}), EIR `{revision}`, SHA-256 `{digest}`."


def reported_rate(mode: str, rate: float | None, scope: str) -> str | None:
    return f"{mode} {rate} ({scope})" if rate is not None else None


def render_release(repo: Path, cpu_path: Path) -> str:
    scoreboard, scoreboard_sha = local_receipt(ROOT / "data/serving_scoreboard.json")
    envelope = scoreboard["hardware_envelope"]
    gpu, cpu = envelope["gpu"], envelope["cpu"]
    hardware = (
        f"**Dual {gpu['name'].removeprefix('2x ')}** ({gpu['arch']}, {GPU_GIB} GiB HBM2e each, "
        f"{GPU_COUNT * GPU_GIB} GiB total) + **Zen 5 {cpu['name']}** "
        f"({cpu['topology'].split(' · ')[0]}, NPS4, 1.13 TB DDR5-5600). "
        "See [hardware specifications](../infrastructure/01-hardware-system.md) and Scoreboard."
    )

    cpu_build, cpu_sha = local_receipt(cpu_path, CPU_RECEIPT_SHA256)
    cpu_smoke = cpu_build["cool48t_smoke"]
    peak, peak_source = research_receipt(repo, V15_ASSAY, f"{GPU_DIR}/rocwmma_gpu0_ON_1.json")
    staged, staged_source = research_receipt(
        repo, V15_STAGED, f"{GPU_DIR}/v15_staged_b5d3b42398_gpu0_verify.json",
    )
    tail, tail_source = research_receipt(repo, V15P1_ASSAY, f"{CANDIDATE_DIR}/tail_v15p1_gpu0_gate.json")
    c3, c3_source = research_receipt(
        repo, V15P1_ASSAY, f"{CANDIDATE_DIR}/partC3_and_qkv_lora_final_verify.json",
    )
    assay, assay_source = research_receipt(
        repo, V15P1_ASSAY, f"{CANDIDATE_DIR}/partA_gpures_v3_w4Q8_B8_q8q8.json",
    )
    parity = tail.get("v15p0_off_parity", {})
    qwen4 = tail.get("qwen4_hc_8192_stopharm_dflash2", {})
    orca = c3.get("partC3_nonspec_causal_parity", {})
    stage_df = staged.get("35b_dflash2", {})
    stage_oars = staged.get("35b_oarskv", {})
    first_arm = next(arm for arm in assay["arms"] if arm["label"] == "A1_OFF")
    short_case = first_arm["cases"]["short_1k5"]
    orca_plain = orca.get("enforce_nonspec_tg_ts")
    orca_df = orca.get("enforce_spec_tg_ts")
    orca_rates = None if orca_plain is None and orca_df is None else (
        f"Plain {cell(orca_plain)} / DFlash2 {cell(orca_df)} (parity case)"
    )
    peak_vram = peak.get("peak_vram_p16384_gib")
    baseline_vram = first_arm.get("vram_mib")
    profiles = [
        Profile(
            "v15.0", "gpu", "ROCWMMA ON pre-release assay", "Qwen4-35B-A3B", "Q4_K_M", gpus=1,
            fit="16,384-token prefill memory sample",
            peak=f"{peak_vram} GiB VRAM" if peak_vram is not None else None,
            source="Peak",
        ),
        Profile(
            "v15.0", "gpu", f"staged `{staged['sha']}` DFlash2 smoke", "Qwen4-35B-A3B", gpus=1,
            fit="llguidance smoke passed" if stage_df.get("llguidance_json_ok") is True else None,
            workload=f"llguidance output {cell(stage_df.get('predicted_n'))} tokens",
            reported_decode=reported_rate("DFlash2", stage_df.get("decode_tps"), "smoke"), source="Staged",
        ),
        Profile(
            "v15.0", "gpu", f"staged `{staged['sha']}` OARSKV smoke", "Qwen4-35B-A3B",
            kv="OARSKV 2.5-bit codec", gpus=1, prefill=stage_oars.get("pp_ts"),
            workload=f"Recall, {cell(stage_oars.get('prompt_n'))} prompt / "
            f"{cell(stage_oars.get('predicted_n'))} output tokens",
            reported_decode=reported_rate("Plain", stage_oars.get("tg_ts"), "smoke"), source="Staged",
        ),
        Profile(
            "v15.0", "gpu", "production `bc695d6a00` OFF parity smoke", "Qwen4-35B-A3B", gpus=1,
            workload="DFlash2, StopHarm OFF",
            reported_decode=reported_rate("DFlash2", parity.get("v15p0_tg_ts"), "smoke"), source="Parity",
        ),
        Profile(
            "v15.1", "gpu", f"candidate assay `{tail['sha']}` OFF replay", "Qwen4-35B-A3B", gpus=1,
            workload=f"StopHarm OFF, first OFF arm output {cell(qwen4.get('off_1_tok'))} tokens",
            dflash_first=qwen4.get("off_1_tg_ts"), source="Parity",
        ),
        Profile(
            "v15.1", "gpu", "candidate StopHarm enforce parity", "Orcarouter Qwen3.8-27B", "Q8_0",
            gpus=1, workload=f"{c3['prompt_id']}, StopHarm enforce in both arms",
            reported_decode=orca_rates, source="Enforce",
        ),
        Profile(
            "v15.1", "gpu", "candidate BIFOCAL-off baseline", "Qwen4-35B-A3B", "— / drafter Q8_0",
            kv=f"{assay['args']['ctk']} / {assay['args']['ctv']}", gpus=1,
            fit=f"{baseline_vram:,} MiB reported VRAM (A1 baseline sample)" if baseline_vram is not None else None,
            workload=f"short_1k5, {cell(short_case.get('prompt_n'))} prompt / "
            f"{cell(short_case.get('predicted_n'))} output tokens",
            reported_decode=reported_rate("DFlash2", short_case.get("tg_ts"), "A1 short case"), source="Baseline",
        ),
        Profile(
            "v15.0", "cpu", f"production `{cpu_build['commit']}` Cool-48T", "Qwen4-35B-A3B",
            "Q4_K_M", gpus=0, fit="Cool-48T smoke completed",
            workload="48 threads on CPUs 48–95 (NPS4 nodes 2+3), pp512 / tg128",
            prefill=cpu_smoke.get("pp512_tps"),
            reported_decode=reported_rate("Plain", cpu_smoke.get("tg128_tps"), "tg128 summary"),
            source="CPU",
        ),
        Profile("v15.1", "cpu", "unmeasured", gpus=0),
        Profile("v15.0", "hybrid", "unmeasured"),
        Profile("v15.1", "hybrid", "unmeasured"),
    ]
    sources = {
        "Scoreboard": f"[`data/serving_scoreboard.json`](../../data/serving_scoreboard.json), SHA-256 `{scoreboard_sha}`.",
        "Peak": peak_source, "Staged": staged_source, "Parity": tail_source, "Enforce": c3_source,
        "Baseline": assay_source,
        "CPU": f"`{CPU_RECEIPT}`, build `{cpu_build['full_commit']}`, receipt SHA-256 `{cpu_sha}`. "
        "[Cool-48T verification notes](../../progress/2027-01/2027-01-01-s2-cpu-v12.md).",
    }
    release_status = (
        "Release status at receipt time was [v15.0 promoted](../../progress/2027-01/2027-01-01-s1.md)"
        " and [v15.1 GPU staged at `1c709ef77b`](../../progress/2027-01/2027-01-02-s1.md)."
        " Candidate assay rows show the measured revision where the receipt identifies it."
    )
    return render(hardware, profiles, replay_banner(cpu_smoke, parity), sources, release_status)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--research-repo", type=Path, default=RESEARCH_REPO)
    parser.add_argument("--cpu-receipt", type=Path, default=CPU_RECEIPT)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/releases/single_hw_budget_tables_v15.md")
    args = parser.parse_args()
    try:
        markdown = render_release(args.research_repo, args.cpu_receipt)
    except (OSError, ValueError, KeyError, StopIteration) as exc:
        parser.exit(1, f"Could not read release evidence: {exc}\n")
    args.output.write_bytes(markdown.encode("utf-8"))


if __name__ == "__main__":
    main()
