#!/usr/bin/env python3
"""safe_download.py — run any download command so it cannot leave partial files behind.

WHY. The 2026-10-03 disk audit found 9.2 GB of `*.incomplete` stubs from aborted HF downloads,
a 35.9 GB `.part2` chunk kept after its join, and stray multi-GB GGUFs in /tmp. Every download
on this host is an ad-hoc `hf download` / `huggingface-cli` / `curl` / `wget` / `aria2c`, and
none of them cleans up after an abort. This wrapper is the one place that does:

    python3 scripts/utils/safe_download.py --dest /mnt/raid0/llm/models/<org>/<repo> -- \
        hf download <org>/<repo> --include '*Q4_K_M*' --local-dir /mnt/raid0/llm/models/<org>/<repo>

    python3 scripts/utils/safe_download.py --check /mnt/raid0/llm/models      # list leftovers

What it does around the command:
  * refuses a --dest under /tmp or /var/tmp (large artifacts belong on /mnt/raid0; pass
    --allow-tmp for a deliberate small download), and defaults HF_HOME / TMPDIR to the project
    locations (OPERATING_CONSTRAINTS.md "Filesystem and Storage") when they are unset or /tmp;
  * forwards SIGINT/SIGTERM to the command, so an interrupted run still reaches the cleanup;
  * afterwards finds partial files (`*.part`, `*.incomplete`, `*.aria2`, `*.crdownload`) under
    --dest that THIS run created or modified (mtime >= start) and that no process holds open, then:
      - command succeeded  -> deletes them (a finished download has no use for its stubs);
      - command failed     -> deletes them, unless --keep-partial (keep to resume; they are
                              then still logged, and the daily hygiene scan reports them after 24 h);
  * appends one JSONL record per run that found any partial to the ledger
    (default /mnt/raid0/llm/epyc-root/logs/hygiene/partial_downloads.jsonl).
It never touches a partial file it did not create in this run (mtime before the start) — those
belong to a concurrent or earlier download; `--check` lists them.

SEC-ART-1 provenance (handoffs/active/stack-lifecycle-program.md). With `--hf-repo ORG/REPO [--revision REF]`
the wrapper, BEFORE the command runs, resolves REF (default `main`) to a 40-hex commit sha through the HF API
and, for `hf|huggingface-cli download ...` commands, appends `--revision <sha>` so the bytes fetched are the
bytes pinned (no ref-moves-mid-download race). After a successful run it reads the tree at that sha
(`?recursive=1&expand=1`) and appends one record to the PROVENANCE ledger
(default <epyc-root>/data/provenance/model_downloads.jsonl, override --provenance-ledger / SAFE_DOWNLOAD_PROVENANCE_LEDGER):
the resolved commit and, for every tree file present under --dest, its path, size, LFS sha256 (the oid; null for
non-LFS files, which carry the git blob oid instead) and whether the local size matches. Nothing is hashed locally.
The ledger is a TRACKED path, not logs/: provenance evidence must resolve in git history (a deleted or rewritten
line shows in a diff) and survive log rotation/hygiene sweeps; records are ~1 KB per download. Append-only by
convention (open mode "a"); commit it with the registry change that cites it. If the ref cannot be resolved the
run is REFUSED (exit 2) unless --no-resolve.

SEC-ART-7 re-pull drift check (scripts/utils/model_pin_guard.py). Before the command runs, the resolved commit and the
tree's LFS oids are compared with the registry pins (`roles.<role>.model.{hf_repo,hf_revision,sha256}` in
--registry, default the orchestrator master registry). A commit or oid that differs from a registered pin REFUSES
the download (exit 2, nothing fetched) unless `--review-record FILE` carries an approving model-review-record/1 for
that exact repo and resolved commit. A download without --hf-repo into a directory that holds a registered GGUF is
refused the same way (it would bypass the comparison). Repos with no registry pins are unaffected.

Exit code: the command's own exit code (130 on SIGINT); 2 usage/refusal; `--check`: 0 none, 3 found.
Tests: tests/test_safe_download.py
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

PARTIAL_SUFFIXES = (".part", ".incomplete", ".aria2", ".crdownload")
TMP_ROOTS = ("/tmp", "/var/tmp")
DEFAULT_LEDGER = os.environ.get(
    "SAFE_DOWNLOAD_LEDGER", "/mnt/raid0/llm/epyc-root/logs/hygiene/partial_downloads.jsonl")
DEFAULT_PROVENANCE_LEDGER = os.environ.get(
    "SAFE_DOWNLOAD_PROVENANCE_LEDGER", "/mnt/raid0/llm/epyc-root/data/provenance/model_downloads.jsonl")
LEDGER_SCHEMA = "model-download-ledger/1"
HF_ENDPOINT = "https://huggingface.co"
SHA40 = re.compile(r"^[0-9a-f]{40}$")
HF_REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")
DEFAULT_REGISTRY = os.environ.get(
    "SAFE_DOWNLOAD_REGISTRY", "/mnt/raid0/llm/epyc-orchestrator/orchestration/model_registry.yaml")
PROJECT_ENV = {"HF_HOME": "/mnt/raid0/llm/cache/huggingface", "TMPDIR": "/mnt/raid0/llm/tmp"}


def is_partial(name: str) -> bool:
    return name.endswith(PARTIAL_SUFFIXES)


def find_partials(dest: str) -> list[str]:
    out = []
    for dirpath, _dirnames, filenames in os.walk(dest):      # hidden dirs (.cache/huggingface) too
        out += [os.path.join(dirpath, f) for f in filenames if is_partial(f)]
    return out


def open_paths(proc_root: str = "/proc") -> set[str]:
    held: set[str] = set()
    try:
        pids = [p for p in os.listdir(proc_root) if p.isdigit()]
    except OSError:
        return held
    for pid in pids:
        try:
            fds = os.listdir(f"{proc_root}/{pid}/fd")
        except OSError:
            continue
        for fd in fds:
            try:
                held.add(os.readlink(f"{proc_root}/{pid}/fd/{fd}"))
            except OSError:
                continue
    return held


def under_tmp(path: str) -> bool:
    real = os.path.realpath(path)
    return any(real == r or real.startswith(r + "/") for r in TMP_ROOTS)


def ledger_write(ledger: str, rec: dict) -> None:
    try:
        Path(ledger).parent.mkdir(parents=True, exist_ok=True)
        with open(ledger, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
    except OSError as exc:
        print(f"safe_download: could not write ledger {ledger}: {exc}", file=sys.stderr)


def hf_get_json(url: str):
    """GET a HF API URL as JSON (HF_TOKEN honoured). Tests replace this function."""
    req = urllib.request.Request(url, headers={"User-Agent": "epyc-safe-download/1"})
    if os.environ.get("HF_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['HF_TOKEN']}")
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed https host
        return json.load(resp)


def resolve_revision(repo: str, ref: str) -> str:
    """Resolve a branch/tag/sha to the 40-hex commit sha (a sha still round-trips the API, proving it exists)."""
    info = hf_get_json(f"{HF_ENDPOINT}/api/models/{repo}/revision/{urllib.parse.quote(ref, safe='')}")
    sha = info.get("sha", "")
    if not SHA40.match(sha):
        raise ValueError(f"HF returned no 40-hex commit sha for {repo}@{ref}: {sha!r}")
    return sha


def inject_revision(cmd: list[str], sha: str) -> list[str]:
    """Pin `hf download` / `huggingface-cli download` to the resolved sha; other commands are left alone."""
    is_hf = (len(cmd) >= 2 and os.path.basename(cmd[0]) in ("hf", "huggingface-cli") and cmd[1] == "download")
    if not is_hf:
        return cmd
    out, i = [], 0
    while i < len(cmd):                       # replace any caller --revision with the resolved sha
        if cmd[i] == "--revision":
            i += 2
            continue
        if cmd[i].startswith("--revision="):
            i += 1
            continue
        out.append(cmd[i])
        i += 1
    return out + ["--revision", sha]


def fetch_tree(repo: str, sha: str):
    """The HF tree-API listing (recursive, LFS oids expanded) at one commit. Tests replace hf_get_json."""
    return hf_get_json(f"{HF_ENDPOINT}/api/models/{repo}/tree/{sha}?recursive=1&expand=1")


def _load_pin_guard():
    """model_pin_guard.py lives next to this file; load it by path so this works however safe_download was imported."""
    import importlib.util  # noqa: PLC0415
    spec = importlib.util.spec_from_file_location("model_pin_guard", Path(__file__).with_name("model_pin_guard.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("model_pin_guard", mod)
    spec.loader.exec_module(mod)
    return mod


def _load_security_gate():
    """gguf_security_gate.py lives next to this file; load it by path so safe_download works standalone."""
    import importlib.util  # noqa: PLC0415
    existing = sys.modules.get("gguf_security_gate")
    if existing is not None:
        return existing
    spec = importlib.util.spec_from_file_location(
        "gguf_security_gate", Path(__file__).with_name("gguf_security_gate.py")
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gguf_security_gate"] = mod
    spec.loader.exec_module(mod)
    return mod


SECURITY_OVERRIDE_SCHEMA = "gguf-security-override/1"


def _security_gate_enabled(args: argparse.Namespace) -> bool:
    """Enabled by default in CLI runs; in pytest runs enabled via --security-scan or SAFE_DOWNLOAD_SECURITY_GATE=1."""
    if getattr(args, "no_security_scan", False):
        return False
    if getattr(args, "security_scan", False):
        return True
    raw = os.environ.get("SAFE_DOWNLOAD_SECURITY_GATE", "").strip().lower()
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    return "PYTEST_CURRENT_TEST" not in os.environ


def _extract_hf_file_filters(cmd: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Extract (--include patterns, --exclude patterns, explicit positional filenames) from `hf download` argv."""
    includes: list[str] = []
    excludes: list[str] = []
    explicit_files: list[str] = []
    is_hf = len(cmd) >= 2 and os.path.basename(cmd[0]) in ("hf", "huggingface-cli") and cmd[1] == "download"
    if not is_hf:
        return includes, excludes, explicit_files
    i = 2
    seen_repo = False
    value_flags = {
        "--revision", "--repo-type", "--cache-dir", "--local-dir", "--local-dir-use-symlinks",
        "--token", "--max-workers", "--endpoint",
    }
    while i < len(cmd):
        tok = cmd[i]
        if tok == "--include" and i + 1 < len(cmd):
            includes.append(cmd[i + 1])
            i += 2
            continue
        if tok.startswith("--include="):
            includes.append(tok.split("=", 1)[1])
            i += 1
            continue
        if tok == "--exclude" and i + 1 < len(cmd):
            excludes.append(cmd[i + 1])
            i += 2
            continue
        if tok.startswith("--exclude="):
            excludes.append(tok.split("=", 1)[1])
            i += 1
            continue
        if tok in value_flags and i + 1 < len(cmd):
            i += 2
            continue
        if tok.startswith("-"):
            i += 1
            continue
        if not seen_repo:
            seen_repo = True
        else:
            explicit_files.append(tok)
        i += 1
    return includes, excludes, explicit_files


def _filter_tree_ggufs(tree_files: list[str], cmd: list[str]) -> list[str]:
    """Select exact target `.gguf` files from HF tree matching cmd's --include/--exclude/positional args."""
    ggufs = [f for f in tree_files if f.lower().endswith(".gguf")]
    includes, excludes, explicit = _extract_hf_file_filters(cmd)
    if explicit:
        exp_set = set(explicit)
        ggufs = [f for f in ggufs if f in exp_set or os.path.basename(f) in exp_set]
    if includes:
        ggufs = [
            f for f in ggufs
            if any(fnmatch.fnmatch(f, pat) or fnmatch.fnmatch(os.path.basename(f), pat) for pat in includes)
        ]
    if excludes:
        ggufs = [
            f for f in ggufs
            if not any(fnmatch.fnmatch(f, pat) or fnmatch.fnmatch(os.path.basename(f), pat) for pat in excludes)
        ]
    return ggufs


def _security_override_valid(
    receipt_path: str | None,
    verdict: str,
    repo: str | None,
    sha: str | None,
) -> tuple[bool, str | None]:
    if not receipt_path:
        return False, None
    try:
        rec = json.loads(Path(receipt_path).read_text())
    except (OSError, ValueError) as exc:
        return False, f"security override receipt unreadable: {exc}"
    if not isinstance(rec, dict):
        return False, "security override receipt is not a JSON object"
    if rec.get("schema") != SECURITY_OVERRIDE_SCHEMA:
        return False, f"receipt schema is {rec.get('schema')!r}, need {SECURITY_OVERRIDE_SCHEMA!r}"
    if rec.get("decision") != "approve":
        return False, f"receipt decision is {rec.get('decision')!r}, need 'approve'"
    if not str(rec.get("reviewer") or "").strip():
        return False, "receipt has no reviewer"
    if repo and str(rec.get("hf_repo", "")).lower() != repo.lower():
        return False, f"receipt is for {rec.get('hf_repo')!r}, not {repo!r}"
    if sha and rec.get("to_revision") != sha:
        return False, f"receipt approves revision {rec.get('to_revision')!r}, not {sha}"
    if verdict == "MALICIOUS" and rec.get("allow_malicious") is not True:
        return False, "receipt does not set allow_malicious=true for MALICIOUS verdict"
    return True, None


def _summarize_scan(scan_res) -> dict:
    """Compact provenance-ledger summary of a gguf_security_gate TargetScanResult."""
    files_out = []
    for f in scan_res.files:
        row = {
            "target": f.target,
            "source_type": f.source_type,
            "verdict": f.verdict,
            "overlay_bytes": f.overlay_bytes,
            "slack_nonzero_bytes": f.slack_nonzero_bytes,
            "dead_block_payloads": f.dead_block_payloads,
            "template_sha256": f.template_sha256,
            "template_risk_score": f.template_risk_score,
            "template_names": sorted(f.templates.keys()),
        }
        if f.template_diff is not None:
            row["template_diff_status"] = f.template_diff.get("status")
        if f.config_audit is not None:
            row["config_verdict"] = f.config_audit.get("verdict")
        files_out.append(row)
    return {
        "verdict": scan_res.verdict,
        "py_files_in_repo": list(scan_res.py_files_in_repo),
        "files": files_out,
        "error": scan_res.error,
    }


def _print_scan_findings(stage: str, scan_res) -> None:
    if scan_res.error:
        print(f"safe_download: [{stage}] ERROR: {scan_res.error}", file=sys.stderr)
    for f in scan_res.files:
        if f.verdict == "CLEAN":
            continue
        print(
            f"safe_download: [{stage}] {f.verdict} {f.target} "
            f"(overlay={f.overlay_bytes}B slack={f.slack_nonzero_bytes}B "
            f"dead_payloads={f.dead_block_payloads} tmpl_risk={f.template_risk_score})",
            file=sys.stderr,
        )
        for anom in f.anomalies[:8]:
            print(f"  anomaly: {anom}", file=sys.stderr)
        for tf in f.template_findings[:8]:
            print(f"  template[{tf.template_name}] {tf.severity}/{tf.category}: {tf.description}", file=sys.stderr)
        if f.template_diff and f.template_diff.get("status") not in ("IDENTICAL", "SKIPPED_LATER_SHARD"):
            print(f"  template_diff: {f.template_diff.get('status')} vs {f.template_diff.get('base')}", file=sys.stderr)
        if f.config_audit and f.config_audit.get("verdict") != "CLEAN":
            for cf in f.config_audit.get("findings", [])[:8]:
                print(f"  config {cf['severity']}/{cf['category']} @ {cf['path']}: {cf['description']}", file=sys.stderr)


def security_scan_remote(
    repo: str,
    sha: str,
    cmd: list[str],
    *,
    base_template: str | None = None,
    allow_auto_map: bool = False,
):
    """Pre-download zero-weight HTTP Range scan hook (tests may monkeypatch this function)."""
    gate = _load_security_gate()
    tree = fetch_tree(repo, sha)
    tree_files = [e["path"] for e in tree if e.get("type") == "file" and e.get("path")]
    target_ggufs = _filter_tree_ggufs(tree_files, cmd)
    base_tmpls, base_lbl = (None, "")
    if base_template:
        base_tmpls, base_lbl = gate.load_templates_from_source(base_template)
    return gate.scan_remote_repo(
        repo,
        revision=sha,
        target_files=target_ggufs,
        tree_files=tree_files,
        base_templates=base_tmpls,
        base_label=base_lbl,
        allow_auto_map=allow_auto_map,
    )


def security_scan_local(
    dest: str,
    *,
    base_template: str | None = None,
    allow_auto_map: bool = False,
):
    """Post-download full local scan hook (tests may monkeypatch this function)."""
    gate = _load_security_gate()
    base_tmpls, base_lbl = (None, "")
    if base_template:
        base_tmpls, base_lbl = gate.load_templates_from_source(base_template)
    return gate.scan_local_path(
        dest,
        inspect_dead_blocks=True,
        base_templates=base_tmpls,
        base_label=base_lbl,
        allow_auto_map=allow_auto_map,
    )


def security_preflight_gate(
    repo: str | None,
    sha: str | None,
    cmd: list[str],
    *,
    base_template: str | None,
    allow_auto_map: bool,
    override_receipt: str | None,
) -> tuple[bool, dict | None]:
    """Pre-download HTTP Range gate. Returns (refused, summary)."""
    if not repo or not sha:
        return False, None
    try:
        res = security_scan_remote(
            repo, sha, cmd, base_template=base_template, allow_auto_map=allow_auto_map
        )
    except Exception as exc:  # noqa: BLE001
        print(f"REFUSED: pre-download GGUF security gate error ({exc})", file=sys.stderr)
        return True, None
    summary = _summarize_scan(res)
    if res.verdict == "CLEAN":
        return False, summary
    _print_scan_findings("pre-download", res)
    lifted, problem = _security_override_valid(override_receipt, res.verdict, repo, sha)
    if lifted:
        print(
            f"safe_download: pre-download {res.verdict} lifted by override receipt {override_receipt}",
            file=sys.stderr,
        )
        summary["override_receipt"] = override_receipt
        return False, summary
    if problem:
        print(f"safe_download: override rejected: {problem}", file=sys.stderr)
    print(
        f"REFUSED: pre-download GGUF security gate verdict={res.verdict} for {repo}@{sha}; "
        "aborting before download (pass --allow-suspicious-receipt FILE only after manual audit)",
        file=sys.stderr,
    )
    return True, summary


def security_postdownload_gate(
    dest: str,
    repo: str | None,
    sha: str | None,
    *,
    base_template: str | None,
    allow_auto_map: bool,
    override_receipt: str | None,
) -> tuple[bool, dict | None]:
    """Post-download full local scan gate (EOF, unbounded slack, dead blocks, templates, config.json)."""
    try:
        res = security_scan_local(dest, base_template=base_template, allow_auto_map=allow_auto_map)
    except Exception as exc:  # noqa: BLE001
        print(f"REFUSED: post-download GGUF security gate error ({exc})", file=sys.stderr)
        return True, None
    summary = _summarize_scan(res)
    if res.verdict == "CLEAN":
        return False, summary
    _print_scan_findings("post-download", res)
    lifted, problem = _security_override_valid(override_receipt, res.verdict, repo, sha)
    if lifted:
        print(
            f"safe_download: post-download {res.verdict} lifted by override receipt {override_receipt}",
            file=sys.stderr,
        )
        summary["override_receipt"] = override_receipt
        return False, summary
    if problem:
        print(f"safe_download: override rejected: {problem}", file=sys.stderr)
    print(
        f"REFUSED: post-download GGUF security gate verdict={res.verdict} under {dest}; "
        "artifact quarantined (pass --allow-suspicious-receipt FILE only after manual audit)",
        file=sys.stderr,
    )
    return True, summary


def drift_gate(repo: str | None, sha: str | None, dest: str, registry: str, review_path: str | None,
               require_registry: bool):
    """SEC-ART-7. Returns (refused, review_used). Prints every drift; runs BEFORE the download command."""
    guard = _load_pin_guard()
    try:
        pins = guard.load_pins(registry, require=require_registry)
        review = guard.load_review(review_path)
    except (guard.RegistryError, ValueError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return True, None
    if pins is None:
        print(f"safe_download: WARNING registry {registry} not found: SEC-ART-7 drift check skipped", file=sys.stderr)
    verdict = guard.evaluate(repo=repo, resolved_sha=sha, dest=dest, pins=pins, fetch_tree=fetch_tree, review=review)
    for line in verdict.drifts:
        print(f"safe_download: {line}", file=sys.stderr)
    for line in verdict.notes:
        print(f"safe_download: {line}", file=sys.stderr)
    if verdict.refuse:
        print("REFUSED: registered artifact would change; review it and pass --review-record "
              "(model-review-record/1, decision approve, to_revision = the resolved commit)", file=sys.stderr)
    return verdict.refuse, verdict.review_used


def provenance_record(repo: str, requested: str, sha: str, dest: str, rc: int, argv: list[str]) -> dict:
    """Ledger record: per-file LFS sha256 for tree files present under dest. Reads the tree API; hashes nothing."""
    tree = hf_get_json(f"{HF_ENDPOINT}/api/models/{repo}/tree/{sha}?recursive=1&expand=1")
    files = []
    for e in tree:
        if e.get("type") != "file":
            continue
        local = os.path.join(dest, e["path"])
        if not os.path.isfile(local):
            continue
        lfs = e.get("lfs") or {}
        size = os.path.getsize(local)
        files.append({"path": e["path"], "size": size,
                      "sha256": lfs.get("oid"), "git_oid": e.get("oid"), "lfs": bool(lfs),
                      "size_matches_upstream": size == (lfs.get("size") if lfs else e.get("size"))})
    return {"schema": LEDGER_SCHEMA, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "hf_repo": repo, "requested_revision": requested, "hf_revision": sha,
            "dest": dest, "rc": rc, "argv": argv, "files": files}


def cleanup(dest: str, start: float, rc: int, keep: bool, ledger: str, argv: list[str]) -> list[dict]:
    held = open_paths()
    rows = []
    for p in find_partials(dest):
        try:
            st = os.lstat(p)
        except OSError:
            continue
        if st.st_mtime < start - 1:          # not ours: an earlier or concurrent download's file
            continue
        row = {"path": p, "bytes": st.st_size}
        if p in held:
            row["action"] = "kept-held-open"
        elif keep and rc != 0:
            row["action"] = "kept-for-resume"
        else:
            try:
                os.unlink(p)
                row["action"] = "deleted"
            except OSError as exc:
                row["action"] = f"delete-failed: {exc}"
        rows.append(row)
    if rows:
        ledger_write(ledger, {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                              "dest": dest, "rc": rc, "argv": argv, "partials": rows})
        for r in rows:
            print(f"safe_download: {r['action']}: {r['path']} ({r['bytes']} B)", file=sys.stderr)
    return rows


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    cmd: list[str] = []
    if "--" in raw:
        i = raw.index("--")
        raw, cmd = raw[:i], raw[i + 1:]
    ap = argparse.ArgumentParser(description="run a download command without leaving partial files")
    ap.add_argument("--dest", help="directory the command downloads into")
    ap.add_argument("--check", metavar="DIR", help="list partial files under DIR and exit")
    ap.add_argument("--keep-partial", action="store_true", help="on failure keep this run's partials to resume")
    ap.add_argument("--allow-tmp", action="store_true", help="permit a --dest under /tmp")
    ap.add_argument("--ledger", default=DEFAULT_LEDGER)
    ap.add_argument("--hf-repo", help="ORG/REPO being downloaded: pin the revision and record the SEC-ART-1 ledger")
    ap.add_argument("--revision", default="main", help="branch/tag/sha for --hf-repo (resolved to a commit sha)")
    ap.add_argument("--no-resolve", action="store_true", help="with --hf-repo: proceed if the ref cannot be resolved (no ledger)")
    ap.add_argument("--provenance-ledger", default=DEFAULT_PROVENANCE_LEDGER)
    ap.add_argument("--registry", default=DEFAULT_REGISTRY, help="registry holding the SEC-ART-1 pins (drift check)")
    ap.add_argument("--require-registry", action="store_true",
                    default=os.environ.get("SAFE_DOWNLOAD_REQUIRE_REGISTRY", "") == "1",
                    help="refuse (not warn) when --registry does not exist")
    ap.add_argument("--review-record", help="approving model-review-record/1 JSON that lifts a drift refusal")
    ap.add_argument("--security-scan", action="store_true",
                    help="force pre-download HTTP Range + post-download full GGUF security gate ON")
    ap.add_argument("--no-security-scan", action="store_true",
                    help="skip GGUF security gate checks")
    ap.add_argument("--base-template", help="trusted base template file/GGUF/HF repo for mandatory template diffing")
    ap.add_argument("--allow-suspicious-receipt",
                    help="approving gguf-security-override/1 JSON that lifts a security gate refusal")
    ap.add_argument("--allow-auto-map", action="store_true",
                    help="allow validated auto_map entries in config.json during security gate scan")
    a = ap.parse_args(raw)

    if a.check:
        held = open_paths()
        found = find_partials(a.check)
        now = time.time()
        for p in found:
            try:
                st = os.lstat(p)
            except OSError:
                continue
            tag = "held-open" if p in held else f"age {(now - st.st_mtime) / 3600:.1f} h"
            print(f"{st.st_size}\t{tag}\t{p}")
        return 3 if found else 0

    if not a.dest or not cmd:
        ap.error("need --dest DIR -- <download command...> (or --check DIR)")
    if under_tmp(a.dest) and not a.allow_tmp:
        print(f"REFUSED: --dest {a.dest} is under /tmp; large artifacts go under /mnt/raid0 "
              "(pass --allow-tmp for a deliberate small download)", file=sys.stderr)
        return 2
    sha = None
    if a.hf_repo:
        if not HF_REPO_RE.match(a.hf_repo):
            print(f"REFUSED: --hf-repo {a.hf_repo!r} is not ORG/REPO", file=sys.stderr)
            return 2
        try:
            sha = resolve_revision(a.hf_repo, a.revision)
        except Exception as exc:  # noqa: BLE001 - any resolution failure is a refusal
            if not a.no_resolve:
                print(f"REFUSED: cannot resolve {a.hf_repo}@{a.revision} to a commit sha ({exc}); "
                      "pass --no-resolve to download unpinned (nothing is recorded)", file=sys.stderr)
                return 2
            print(f"safe_download: WARNING unpinned download, ledger skipped ({exc})", file=sys.stderr)
        else:
            cmd = inject_revision(cmd, sha)
            print(f"safe_download: pinned {a.hf_repo}@{a.revision} -> {sha}", file=sys.stderr)
    refused, review_used = drift_gate(a.hf_repo, sha, a.dest, a.registry, a.review_record, a.require_registry)
    if refused:
        return 2
    sec_enabled = _security_gate_enabled(a)
    pre_sec_summary = None
    if sec_enabled and a.hf_repo and sha:
        sec_refused, pre_sec_summary = security_preflight_gate(
            a.hf_repo,
            sha,
            cmd,
            base_template=a.base_template,
            allow_auto_map=a.allow_auto_map,
            override_receipt=a.allow_suspicious_receipt,
        )
        if sec_refused:
            return 2
    os.makedirs(a.dest, exist_ok=True)
    env = dict(os.environ)
    for k, v in PROJECT_ENV.items():
        if not env.get(k) or under_tmp(env[k]):
            env[k] = v
    start = time.time()
    proc = subprocess.Popen(cmd, env=env)
    got: list[int] = []

    def forward(signum, _frame):
        got.append(signum)
        try:
            proc.send_signal(signum)
        except ProcessLookupError:
            pass

    old = {s: signal.signal(s, forward) for s in (signal.SIGINT, signal.SIGTERM)}
    try:
        rc = proc.wait()
    finally:
        for s, h in old.items():
            signal.signal(s, h)
    if got and rc >= 0:
        rc = 128 + got[0] if rc == 0 else rc
    elif rc < 0:
        rc = 128 - rc
    cleanup(a.dest, start, rc, a.keep_partial, a.ledger, cmd)
    post_sec_summary = None
    if rc == 0 and sec_enabled:
        post_refused, post_sec_summary = security_postdownload_gate(
            a.dest,
            a.hf_repo,
            sha,
            base_template=a.base_template,
            allow_auto_map=a.allow_auto_map,
            override_receipt=a.allow_suspicious_receipt,
        )
        if post_refused:
            return 2
    if sha and rc == 0:
        try:
            rec = provenance_record(a.hf_repo, a.revision, sha, a.dest, rc, cmd)
            if review_used:
                rec["drift_review"] = {k: review_used.get(k) for k in ("reviewer", "reviewed_at", "to_revision", "diff_path")}
            if pre_sec_summary is not None or post_sec_summary is not None:
                rec["gguf_security_gate"] = {
                    "pre_download": pre_sec_summary,
                    "post_download": post_sec_summary,
                }
            ledger_write(a.provenance_ledger, rec)
        except Exception as exc:  # noqa: BLE001 - the download succeeded; say loudly the record did not
            print(f"safe_download: ERROR provenance ledger NOT written: {exc}", file=sys.stderr)
            return rc or 4
    return rc


if __name__ == "__main__":
    sys.exit(main())
