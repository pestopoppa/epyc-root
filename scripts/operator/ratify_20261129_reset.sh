#!/bin/bash
set -euo pipefail
# Consolidated Operator Trust-Boundary Reset Ratifier (2026-11-29).
#
# Applies ALL trust-boundary changes from the operator-approved 2026-11-29
# 3-month forensic audit in a SINGLE operator signature:
#   1. epyc-orchestrator/orchestration/instrument_eras.yaml -> adds E22-cpu-membw-ddr5-5600-20261129
#   2. epyc-root/CLAUDE.md -> adds 2026-11-29 Governance, Memory-BW & Reset Directive
#   3. epyc-root/agents/shared/OPERATING_CONSTRAINTS.md -> adds 2026-11-29 Reset Addendum
#   4. epyc-root/agents/shared/SESSION_LIFECYCLE.md -> lifts Vidya belief-tag requirement
#   5. epyc-root/scripts/validate/ratification_receipt_exemptions.json -> marks pre-existing
#      read-only hash script ratify_v11_candidate_decisions_20261129.py as not-a-boundary-write
#
# Usage:
#   bash scripts/operator/ratify_20261129_reset.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261129_reset.sh --apply --attest RATIFY-20261129-RESET
#
# ratify-targets: CLAUDE.md agents/shared/OPERATING_CONSTRAINTS.md agents/shared/SESSION_LIFECYCLE.md scripts/validate/ratification_receipt_exemptions.json

MODE="dry-run"
ATTEST=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) MODE="dry-run"; shift ;;
    --apply)   MODE="apply"; shift ;;
    --attest)  ATTEST="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

ROOT="/workspace"
ORCH="/workspace/repos/epyc-orchestrator"
RECEIPT="$ROOT/artifacts/operator/ratify_20261129_reset.json"

if [[ "$MODE" == "apply" ]]; then
  if [[ "$ATTEST" != "RATIFY-20261129-RESET" ]]; then
    echo "REFUSED: --apply requires --attest RATIFY-20261129-RESET" >&2
    exit 1
  fi
  if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
    echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
    exit 1
  fi
  # Ensure pre-state snapshot captures clean HEAD (safe recovery if retrying after a refused receipt)
  git -C "$ROOT" checkout HEAD -- \
    CLAUDE.md \
    agents/shared/OPERATING_CONSTRAINTS.md \
    agents/shared/SESSION_LIFECYCLE.md \
    scripts/validate/ratification_receipt_exemptions.json
  # shellcheck source=/dev/null
  source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
  receipt_capture CLAUDE.md agents/shared/OPERATING_CONSTRAINTS.md agents/shared/SESSION_LIFECYCLE.md scripts/validate/ratification_receipt_exemptions.json
fi

python3 - "$MODE" "$ROOT" "$ORCH" "$RECEIPT" "${RATIFY_OPERATOR:-dry-run}" <<'PY'
import datetime, hashlib, json, pathlib, sys, yaml

mode, root_s, orch_s, receipt_s, operator = sys.argv[1:]
root = pathlib.Path(root_s)
orch = pathlib.Path(orch_s)
receipt = pathlib.Path(receipt_s)

ERA_ID = "E22-cpu-membw-ddr5-5600-20261129"
ERA_BLOCK = """  - id: E22-cpu-membw-ddr5-5600-20261129
    from: "2026-11-29T20:00:00Z"
    scope: cpu_bench
    memory_speed_mts: 5600
    df_channel_interleave: true
    stream_1numa_24t_gbs: 124.8
    stream_socket_96t_interleave_gbs: 485.9
    stream_socket_96t_local_gbs: 539.3
    note: >
      2026-11-29 post-reboot memory subsystem restoration (operator-verified).
      12x96 GB Samsung DDR5 configured at 5600 MT/s (was 4800) with DF channel
      interleaving ON (was OFF). Measured via scripts/session/preflight_membw.sh:
      1-NUMA 24T = 117.8-124.8 GB/s (was 36.3 GB/s), 48T half = 248.8 GB/s,
      96T local = 539.3 GB/s / --interleave=all = 485.9 GB/s (was 155.4 GB/s).
      Local latency 122.2 ns (was ~127 ns). BIOS remains 4.0 (2026-03-23).
      RECONCILIATION: ALL pre-2026-11-29 CPU bandwidth-bound benchmarks, decode
      rooflines, and NUMA/--interleave=all placement conclusions are INVALID for
      cross-era comparison and must be re-baselined under scripts/session/preflight_membw.sh
      (fail-closed >=105 GB/s 24T, >=420 GB/s 96T). hsmp.py is retired (/dev/hsmp absent).
      Do NOT reopen DF-interleave/APBDIS/FCLK investigation. Monitor host DIMMA~F vs 85C alarm.
      Quality era cuts are FROZEN until AutoPilot completes a live post-v11 cycle.

"""

CLAUDE_MARKER = "## 2026-11-29 Reset Directive (Authoritative Override)"
CLAUDE_BLOCK = """## 2026-11-29 Reset Directive (Authoritative Override)

Ratified per operator-approved 3-month forensic audit (`epyc_3month_forensic_audit_20261129.md`):

- **Post-2026-11-29 Memory-BW Era (`E22-cpu-membw-ddr5-5600-20261129`):** DDR5-5600 + DF channel interleave ON (`117.8-124.8 GB/s` 24T, `248.8 GB/s` 48T, `485.9-539.3 GB/s` 96T). All pre-2026-11-29 CPU bandwidth/NUMA timings are invalid for cross-era comparison. Run `scripts/session/preflight_membw.sh` before any CPU benchmark (`hsmp.py` retired). Do NOT reopen DF-interleave/APBDIS/FCLK. Monitor host `DIMMA~F` (<85°C alarm). Re-test `--interleave=all` vs local/quarter/half placement.
- **Vidya Belief Kernel QUARANTINED (`vidya-belief-quarantine`):** Do NOT require `[belief: ...]` or `[no-belief: ...]` tick tags, do NOT create `VB-*-WIRE` adapter tasks, and skip `cite-check` in `index_state.py`. Record commit SHA + artifact path directly on benchmark verdicts.
- **Autonomous Loops Held:** Keep `autokernel/loop/` (`op-ak-hold`) and unbudgeted Codex/Claude dispatchers (`op-token-dispatcher-restart`) permanently stopped; use `region-lock` + slim `rowflow` only for compute-slot mutual exclusion.
- **Research Intake Digestion (High Volume, High Conversion):** Keep research ingestion active, and route promising leads directly into crisp, smoke-testable handoff rows eligible for bounded keeper smoke slots rather than stalling as unexecuted prose.
- **Orchestrator Non-Inference Flag Development:** Code-only feature flags in `epyc-orchestrator/src/features.py` may continue landing behind default-`False` switches pending the 2nd GPU, model reshuffle, and AutoPilot relaunch; track activation readiness cleanly without blocking non-inference implementation.
- **Narrowed Ratification Scope:** Operator ratification scripts apply strictly to (a) production kernel/stack promotions, (b) `MEASUREMENT.md` protocol math & `instrument_eras.yaml`, and (c) filesystem/security boundaries — NOT agent prose tweaks or internal code-line budgets.

"""

OC_MARKER = "## 2026-11-29 Reset Addendum"
OC_BLOCK = """
## 2026-11-29 Reset Addendum

- **Hooks & Orchestration Slimming:** `.claude/settings.json` retains load-bearing safety guards only; retired duplicate/warn-only hooks and autonomous tmux dispatchers stay retired.
- **Subagent Cost Floor:** Always specify explicit cheap-tier models for search/clerical/log tasks; do not fan out unbounded Opus/high or terra/high subagents.
- **CPU Preflight:** Every CPU benchmark run must pass `scripts/session/preflight_membw.sh` (`>=105 GB/s` 24T, `>=420 GB/s` 96T) and observe host DIMMA~F `<85°C`.
- **Research Intake & Orchestrator Flags:** Keep research ingestion active with direct conversion into bounded keeper-schedulable smoke tasks; non-inference `epyc-orchestrator` features may remain flag-off pending the 2nd GPU, model reshuffle, and AutoPilot relaunch.
"""

SL_MARKER = "## 2026-11-29 Reset Addendum (Vidya Quarantine)"
SL_BLOCK = """
## 2026-11-29 Reset Addendum (Vidya Quarantine)

- Under `vidya-belief-quarantine` (`handoffs/active/holds.yaml`), the wrap-up belief-capture gate (`[belief: clm_<id>]`, `[belief: cc]`, `[no-belief: <reason>]`) is **SUSPENDED**.
- Ticking a result box requires only the factual verdict + commit SHA / artifact path. Do not open `VB-*-WIRE` follow-up boxes.
"""

targets = [
    ("instrument_eras", orch / "orchestration/instrument_eras.yaml"),
    ("claude_md", root / "CLAUDE.md"),
    ("operating_constraints", root / "agents/shared/OPERATING_CONSTRAINTS.md"),
    ("session_lifecycle", root / "agents/shared/SESSION_LIFECYCLE.md"),
    ("ratification_exemptions", root / "scripts/validate/ratification_receipt_exemptions.json"),
]

EXEMPT_ENTRY = {
    "script": "scripts/operator/ratify_v11_candidate_decisions_20261129.py",
    "kind": "not-a-boundary-write",
    "script_sha256": "49b89b58f0c31b00aa43e7289ec4f127d342346802df7acd56d4e498291f474a",
    "evidence": "reviewed 2026-11-29",
    "reason": "hashes measurement/protocols/divergence.md as read-only evidence; writes only operator decision receipts under /mnt/raid0/llm/tmp/compute-flags/operator-ratify",
}

results = {}
for key, path in targets:
    assert path.is_file(), f"Missing target file: {path}"
    orig = path.read_text(encoding="utf-8")
    before_sha = hashlib.sha256(orig.encode("utf-8")).hexdigest()

    if key == "instrument_eras":
        if ERA_ID in orig:
            new = orig
            status = "already-present"
        else:
            anchor = "known_dead_instrument_items:"
            assert anchor in orig, f"Anchor {anchor!r} missing in {path}"
            new = orig.replace(anchor, ERA_BLOCK + anchor, 1)
            # Validate YAML parses cleanly!
            yaml.safe_load(new)
            status = "would-apply" if mode == "dry-run" else "applied"
    elif key == "claude_md":
        if CLAUDE_MARKER in orig:
            new = orig
            status = "already-present"
        else:
            anchor = "## Act, Don't Defer"
            assert anchor in orig, f"Anchor {anchor!r} missing in {path}"
            new = orig.replace(anchor, CLAUDE_BLOCK + anchor, 1)
            status = "would-apply" if mode == "dry-run" else "applied"
    elif key == "operating_constraints":
        if OC_MARKER in orig:
            new = orig
            status = "already-present"
        else:
            new = orig.rstrip() + "\n" + OC_BLOCK
            status = "would-apply" if mode == "dry-run" else "applied"
    elif key == "session_lifecycle":
        if SL_MARKER in orig:
            new = orig
            status = "already-present"
        else:
            new = orig.rstrip() + "\n" + SL_BLOCK
            status = "would-apply" if mode == "dry-run" else "applied"
    elif key == "ratification_exemptions":
        doc = json.loads(orig)
        if any(e.get("script") == EXEMPT_ENTRY["script"] for e in doc.get("exemptions", [])):
            new = orig
            status = "already-present"
        else:
            doc["exemptions"].append(EXEMPT_ENTRY)
            new = json.dumps(doc, indent=2) + "\n"
            status = "would-apply" if mode == "dry-run" else "applied"

    after_sha = hashlib.sha256(new.encode("utf-8")).hexdigest()
    if mode == "apply" and new != orig:
        path.write_text(new, encoding="utf-8")
    results[key] = {
        "path": str(path),
        "status": status,
        "before_sha256": before_sha,
        "after_sha256": after_sha,
        "delta_bytes": len(new.encode("utf-8")) - len(orig.encode("utf-8")),
    }

payload = {
    "schema": "epyc.operator_ratification.v1",
    "id": "RATIFY-20261129-RESET",
    "mode": mode,
    "operator": operator,
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "targets": results,
}
if mode == "apply":
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote decision record: {receipt}")
print(json.dumps(payload, indent=2))
PY

if [[ "$MODE" == "apply" ]]; then
  RATIFY_NO_EVIDENCE_REASON="Operator-approved 2026-11-29 3-month forensic audit reset + post-reboot DDR5-5600 stream preflight" \
  RATIFY_VALIDATION="python3 scripts/handoffs/index_state.py --check" \
  receipt_emit "RATIFY-20261129-RESET" "RESET-20261129-HUMAN-ONLY" \
    --script "scripts/operator/ratify_20261129_reset.sh" \
    --anchor "## 2026-11-29 Reset Directive (Authoritative Override)" \
    --anchor "## 2026-11-29 Reset Addendum" \
    --anchor "## 2026-11-29 Reset Addendum (Vidya Quarantine)" \
    --anchor "ratify_v11_candidate_decisions_20261129.py" \
    --out "$ROOT/artifacts/operator/ratify_20261129_reset.receipt.json"
fi
