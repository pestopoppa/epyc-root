#!/bin/bash
set -euo pipefail
# Operator ratifier: add two bullets to "The Single Champion" in
# agents/shared/OPERATING_CONSTRAINTS.md (operator decisions of 2026-12-04):
#   1. Parallel device tracks (pure CPU, pure GPU plus hybrid) are one lineage, not two champions.
#   2. The upstream rebase happens once per cycle, as the first act after a promotion.
#
# Why: the rule called two lineages on one tree a defect while the operator runs two device
# sessions by design, and it did not say where an upstream rebase belongs. The fork is 899
# commits ahead of and 2,939 behind upstream (measured 2026-12-04, INF-88).
#
# Usage:
#   bash scripts/operator/ratify_20261204_champion_tracks_and_rebase.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261204_champion_tracks_and_rebase.sh --apply --attest RATIFY-20261204-CHAMPION-TRACKS-REBASE
#
# ratify-targets: agents/shared/OPERATING_CONSTRAINTS.md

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
RID="RATIFY-20261204-CHAMPION-TRACKS-REBASE"
TARGET="agents/shared/OPERATING_CONSTRAINTS.md"
SELF="scripts/operator/ratify_20261204_champion_tracks_and_rebase.sh"
RECEIPT="$ROOT/artifacts/operator/ratify_20261204_champion_tracks_and_rebase.json"

if [[ "$MODE" == "apply" ]]; then
  if [[ "$ATTEST" != "$RID" ]]; then
    echo "REFUSED: --apply requires --attest $RID" >&2
    exit 1
  fi
  if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
    echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
    exit 1
  fi
  if ! git -C "$ROOT" diff --quiet HEAD -- "$TARGET"; then
    echo "REFUSED: $TARGET differs from HEAD; commit or resolve that first so the receipt carries the exact diff" >&2
    exit 1
  fi
  # shellcheck source=/dev/null
  source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
  receipt_capture "$TARGET"
fi

python3 - "$MODE" "$ROOT" "$TARGET" "$RECEIPT" "${RATIFY_OPERATOR:-dry-run}" "$RID" <<'PY'
import datetime, hashlib, json, pathlib, subprocess, sys

mode, root_s, target, receipt_s, operator, rid = sys.argv[1:]
path = pathlib.Path(root_s) / target
ANCHOR = "- **Enforced in code, not memory**: `autokernel.loop.run` refuses to start"
MARK = "- **Device tracks are one lineage, not two champions**"
NEW = (
    "- **Device tracks are one lineage, not two champions** (operator 2026-12-04). The operator may\n"
    "  run parallel kernel sessions split by device on the same tree (today: one pure-CPU, one\n"
    "  pure-GPU plus experimental hybrid kernels). Each keeps its own track branch on the current\n"
    "  frozen production state, and the tracks are unified into the ONE champion candidate, which is\n"
    "  validated as a whole before promotion (v11 = `C27-r20-GPU` + `C27-r7-cpu-final`). A track is\n"
    "  not a second champion; a branch never unified into the candidate does not exist at promotion\n"
    "  time.\n"
    "- **The upstream rebase happens once per cycle, right after a promotion** (operator 2026-12-04).\n"
    "  The first act after promotion N is to rebase that production state onto current upstream, on\n"
    "  its own branch, and validate it as its own version with no feature change mixed in; it is\n"
    "  promoted like any other version and the next cycle's tracks start from it. Never rebase onto\n"
    "  upstream mid-cycle, inside a candidate, or on a frozen tree, and no session rebases its own\n"
    "  branches onto upstream. Work left outside the promoted champion is forward-ported onto the\n"
    "  rebased base afterwards, one feature per commit.\n"
)
if mode == "dry-run":
    orig = subprocess.run(["git", "-C", root_s, "show", f"HEAD:{target}"],
                          check=True, capture_output=True, text=True).stdout
else:
    orig = path.read_text(encoding="utf-8")
if MARK in orig:
    new, status = orig, "already-present"
else:
    if orig.count(ANCHOR) != 1:
        sys.exit(f"REFUSED: anchor found {orig.count(ANCHOR)} times in {target}, expected 1")
    new = orig.replace(ANCHOR, NEW + ANCHOR)
    status = "would-apply" if mode == "dry-run" else "applied"
    if mode == "apply":
        path.write_text(new, encoding="utf-8")
payload = {
    "schema": "epyc.operator_ratification.v1",
    "id": rid,
    "mode": mode,
    "operator": operator,
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "targets": {"operating_constraints": {
        "path": str(path),
        "status": status,
        "before_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
        "after_sha256": hashlib.sha256(new.encode("utf-8")).hexdigest(),
        "added_text": NEW,
    }},
}
if mode == "apply":
    receipt = pathlib.Path(receipt_s)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote decision record: {receipt}")
print(json.dumps(payload, indent=2))
PY

if [[ "$MODE" == "apply" ]]; then
  RATIFY_NO_EVIDENCE_REASON="Operator policy decisions of 2026-12-04 on kernel lineage; no measurement claim. Context: handoffs/active/amd-upstream-contribution.md (INF-88)" \
  RATIFY_VALIDATION="python3 scripts/handoffs/index_state.py --check" \
  receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
    --script "$SELF" \
    --anchor "- **Device tracks are one lineage, not two champions**" \
    --anchor "- **The upstream rebase happens once per cycle, right after a promotion**" \
    --out "$ROOT/artifacts/operator/ratify_20261204_champion_tracks_and_rebase.receipt.json"
  echo
  echo "Commit (name the files on the commit itself in this shared checkout):"
  mapfile -t commit_paths < <(ratify_changed_paths "$TARGET" "$SELF" artifacts/operator/ratify_20261204_champion_tracks_and_rebase.json artifacts/operator/ratify_20261204_champion_tracks_and_rebase.receipt.json)
  printf '%s' "  python3 scripts/git/commit_paths.py -m \"RATIFIED: $RID — device tracks are one lineage; upstream rebase right after promotion\" --trailer \"Operator-Ratified: yes\" --"
  printf ' %q' "${commit_paths[@]}"
  printf '\n'
fi
