#!/bin/bash
set -euo pipefail
# Operator ratifier: make the human-only agent files consistent with the rewritten CLAUDE.md
# (2026-11-29 Reset Directive, 2026-12-01 token-economy and tool rules).
#
# What changes (full proposals are in scripts/operator/payloads/*.proposed-20261201.md):
#   agents/shared/SESSION_LIFECYCLE.md
#     - tick suffix is `✅ YYYY-MM-DD <verdict>`; the "result tick names its belief" bullet becomes
#       "names its verdict and evidence" (commit SHA / artifact path), and the 2026-11-29 Vidya
#       Quarantine addendum that overrode it is deleted (the rule is now written once).
#     - tick writers and the per-task commit point at checkpoint.py / commit_paths.py.
#   agents/shared/OPERATING_CONSTRAINTS.md
#     - post-measurement analysis no longer lists "belief" candidates.
#     - the subagent close-out bullet "wires measurements into the belief kernel" is deleted.
#     - the 60k-token rotate rule becomes a pointer to context_budget.py / CLAUDE.md Token economy.
#     - the every-spawn-sets-model-and-effort rule names its enforcing hook.
#     - the per-task commit step names scripts/git/commit_paths.py.
#   agents/shared/ENGINEERING_STANDARDS.md, agents/AGENT_INSTRUCTIONS.md
#     - links to CLAUDE.md anchors that the rewrite removed (#repository-map,
#       #experimental-kernel-workflow--production-kernel-immutability) now point to #reference and
#       #safety-rules-that-are-never-optional (validate_agents_references.py failed on them).
#
# Each payload is pinned by SHA-256, and so is the committed (HEAD) base it was derived from: if
# either differs, the script refuses.
#
# Usage:
#   bash scripts/operator/ratify_20261201_agent_files_consistency.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261201_agent_files_consistency.sh --apply --attest RATIFY-20261201-AGENT-FILES-CONSISTENCY
#
# ratify-targets: agents/shared/SESSION_LIFECYCLE.md agents/shared/OPERATING_CONSTRAINTS.md agents/shared/ENGINEERING_STANDARDS.md agents/AGENT_INSTRUCTIONS.md agents/shared/INVARIANTS.md agents/shared/ENGINEERING_STANDARDS.compressed-mild.md agents/shared/ENGINEERING_STANDARDS.compressed-medium.md agents/shared/ENGINEERING_STANDARDS.compressed-aggressive.md

TARGETS=(
  "agents/shared/SESSION_LIFECYCLE.md"
  "agents/shared/OPERATING_CONSTRAINTS.md"
  "agents/shared/ENGINEERING_STANDARDS.md"
  "agents/AGENT_INSTRUCTIONS.md"
  "agents/shared/INVARIANTS.md"
  "agents/shared/ENGINEERING_STANDARDS.compressed-mild.md"
  "agents/shared/ENGINEERING_STANDARDS.compressed-medium.md"
  "agents/shared/ENGINEERING_STANDARDS.compressed-aggressive.md"
)
PAYLOAD_NAMES=(
  "SESSION_LIFECYCLE"
  "OPERATING_CONSTRAINTS"
  "ENGINEERING_STANDARDS"
  "AGENT_INSTRUCTIONS"
  "INVARIANTS"
  "ENGINEERING_STANDARDS.compressed-mild"
  "ENGINEERING_STANDARDS.compressed-medium"
  "ENGINEERING_STANDARDS.compressed-aggressive"
)
PAYLOAD_SHA256=(
  "962fd19101b5315c2fda36e4ae180b8d82b4ce7deaa9a08d0d27306b837d546b"
  "9099abf9ba3e65e710825c0495ecfb8456cb8bcb27d8e9a87a770256950db0c3"
  "efaf5292e6330f034db4c3ac18c32f84db365be4466f8e98367c6678e4e4ff74"
  "eb038051ff1baeee3042eafa10b177e35f521248ccec4e783df5702b747aaf6f"
  "5ae935b829e18d015fb9b7bf2adb9d970fa700e8e754e89f6b076cee39ef630c"
  "50c1bfeacc0073a150aca1ad344c53cd6bc83dfb5262e08a5ca162c7a40993d6"
  "01eba1c5ba9e2b72b87f8d003e8ed463d29bf7d834b2aa1cf1b687b2519ab6c9"
  "fa54eb6fd70f052136913ec9a506c72d39c12775d951fe4436f337e179ef7ea3"
)
BASE_SHA256=(
  "8c697e18308aecf360c496918d93040607524b109c75ee865503d6a536e1e943"
  "7f886e8400b919d1ca8c8561ee9e61350b47cb726a6bb19f4c230ac2009c260c"
  "f319dece71b2c9fde34e07aa56bcf82ea4eab61d79d85ba4c5cfbf37c9fe5db9"
  "a0f7fc3a5722f3e1f78f25784b239b963a1270df8d47a6d3f8cd10626231e25a"
  "a08e3131f7f71f0e7710800fc9247e01b0bc1f25a6f10391565206a41dd97625"
  "98609a2708980ba1bfdcfe6368a2390cd22ee5b6f8c1184e3c7d15ae63acf140"
  "108c89a68257e7d2fdf16833434f4ddeb66876445e3ec6e8e232d5ea80c1eec0"
  "b4dcc85ba882d9307baf6cd13cef540e68d2c6077a5b53475447b33a2dcfc634"
)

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
RID="RATIFY-20261201-AGENT-FILES-CONSISTENCY"
PAYLOAD_DIR="$ROOT/scripts/operator/payloads"
RECEIPT="$ROOT/artifacts/operator/ratify_20261201_agent_files_consistency.json"

for i in "${!TARGETS[@]}"; do
  payload="$PAYLOAD_DIR/${PAYLOAD_NAMES[$i]}.proposed-20261201.md"
  actual_sha="$(sha256sum "$payload" | awk '{print $1}')"
  if [[ "$actual_sha" != "${PAYLOAD_SHA256[$i]}" ]]; then
    echo "REFUSED: payload $payload sha256 $actual_sha does not match the pinned ${PAYLOAD_SHA256[$i]}" >&2
    exit 1
  fi
  base_sha="$(git -C "$ROOT" show "HEAD:${TARGETS[$i]}" | sha256sum | awk '{print $1}')"
  if [[ "$base_sha" != "${BASE_SHA256[$i]}" ]]; then
    echo "REFUSED: HEAD:${TARGETS[$i]} sha256 $base_sha is not the base the payload was derived from (${BASE_SHA256[$i]})" >&2
    exit 1
  fi
done

if [[ "$MODE" == "apply" ]]; then
  if [[ "$ATTEST" != "$RID" ]]; then
    echo "REFUSED: --attest $RID is required with --apply" >&2
    exit 1
  fi
  if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
    echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
    exit 1
  fi
  # Pre-state must be clean HEAD so the receipt carries the exact diff.
  git -C "$ROOT" checkout HEAD -- "${TARGETS[@]}"
  # shellcheck source=/dev/null
  source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
  receipt_capture "${TARGETS[@]}"
fi

python3 - "$MODE" "$ROOT" "$PAYLOAD_DIR" "$RECEIPT" "${RATIFY_OPERATOR:-dry-run}" "$RID" "${#TARGETS[@]}" "${TARGETS[@]}" "${PAYLOAD_NAMES[@]}" <<'PY'
import datetime, hashlib, json, pathlib, subprocess, sys

mode, root_s, payload_dir, receipt_s, operator, rid, n_s = sys.argv[1:8]
n = int(n_s)
targets = sys.argv[8:8 + n]
names = sys.argv[8 + n:8 + 2 * n]
out_targets = {}
for rel, name in zip(targets, names):
    path = pathlib.Path(root_s) / rel
    new = (pathlib.Path(payload_dir) / f"{name}.proposed-20261201.md").read_text(encoding="utf-8")
    # Dry-run previews against committed HEAD.
    if mode == "dry-run":
        orig = subprocess.run(["git", "-C", root_s, "show", f"HEAD:{rel}"],
                              check=True, capture_output=True, text=True).stdout
    else:
        orig = path.read_text(encoding="utf-8")
    if new == orig:
        status = "already-present"
    else:
        status = "would-apply" if mode == "dry-run" else "applied"
        if mode == "apply":
            path.write_text(new, encoding="utf-8")
    out_targets[name.lower()] = {
        "path": str(path),
        "status": status,
        "before_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
        "after_sha256": hashlib.sha256(new.encode("utf-8")).hexdigest(),
        "before_bytes": len(orig.encode("utf-8")),
        "after_bytes": len(new.encode("utf-8")),
    }
payload = {
    "schema": "epyc.operator_ratification.v1",
    "id": rid,
    "mode": mode,
    "operator": operator,
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "targets": out_targets,
}
if mode == "apply":
    receipt = pathlib.Path(receipt_s)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote decision record: {receipt}")
print(json.dumps(payload, indent=2))
PY

if [[ "$MODE" == "apply" ]]; then
  RATIFY_NO_EVIDENCE_REASON="Consistency edit: removes belief-kernel text overridden by the 2026-11-29 Reset Directive, points to the 2026-12-01 tools, repairs two CLAUDE.md anchors; no new measurement or policy" \
  RATIFY_VALIDATION="python3 scripts/validate/validate_agents_references.py" \
  receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
    --script "scripts/operator/ratify_20261201_agent_files_consistency.sh" \
    --anchor "A result tick names its verdict and evidence." \
    --anchor "Main threads stay under the context budget" \
    --anchor "(../../CLAUDE.md#safety-rules-that-are-never-optional)" \
    --anchor "(../CLAUDE.md#reference)" \
    --anchor "handoffs/completed/coordinator-role-failure-modes-and-refactor.md" \
    --anchor "Use the canonical [repository map](../../CLAUDE.md#reference) before placing a file." \
    --anchor "Canonical [repository map](../../CLAUDE.md#reference) before placing files." \
    --anchor "[Repository map](../../CLAUDE.md#reference) first." \
    --out "$ROOT/artifacts/operator/ratify_20261201_agent_files_consistency.receipt.json"
  echo
  echo "Commit (explicit file list; run from the shared checkout):"
  mapfile -t commit_paths < <(ratify_changed_paths agents/shared/SESSION_LIFECYCLE.md agents/shared/OPERATING_CONSTRAINTS.md agents/shared/ENGINEERING_STANDARDS.md agents/AGENT_INSTRUCTIONS.md agents/shared/INVARIANTS.md agents/shared/ENGINEERING_STANDARDS.compressed-mild.md agents/shared/ENGINEERING_STANDARDS.compressed-medium.md agents/shared/ENGINEERING_STANDARDS.compressed-aggressive.md scripts/operator/ratify_20261201_agent_files_consistency.sh scripts/operator/payloads/SESSION_LIFECYCLE.proposed-20261201.md scripts/operator/payloads/OPERATING_CONSTRAINTS.proposed-20261201.md scripts/operator/payloads/ENGINEERING_STANDARDS.proposed-20261201.md scripts/operator/payloads/AGENT_INSTRUCTIONS.proposed-20261201.md scripts/operator/payloads/INVARIANTS.proposed-20261201.md scripts/operator/payloads/ENGINEERING_STANDARDS.compressed-mild.proposed-20261201.md scripts/operator/payloads/ENGINEERING_STANDARDS.compressed-medium.proposed-20261201.md scripts/operator/payloads/ENGINEERING_STANDARDS.compressed-aggressive.proposed-20261201.md artifacts/operator/ratify_20261201_agent_files_consistency.json artifacts/operator/ratify_20261201_agent_files_consistency.receipt.json)
  printf '%s' "  python3 scripts/git/commit_paths.py -m \"RATIFIED: $RID — agent files consistent with CLAUDE.md\" --trailer \"Operator-Ratified: yes\" --"
  printf ' %q' "${commit_paths[@]}"
  printf '\n'
fi
