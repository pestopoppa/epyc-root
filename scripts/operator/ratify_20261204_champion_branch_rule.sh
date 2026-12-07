#!/bin/bash
set -euo pipefail
# Operator ratifier: add one bullet to "The Single Champion" in
# agents/shared/OPERATING_CONSTRAINTS.md (operator direction of 2026-12-04):
#   The champion candidate is the tip of ONE named branch, `champion/llama-cpp`, advanced only by
#   merging into it or by `scripts/kernel/champion.py adopt`; gate results are commit-bound
#   receipts; promotion requires `champion.py verify`.
#
# Why: the rule said "merged into one branch" without naming it, so each unification cut a new
# dated branch and "which branch is the candidate" lived in handoff prose and agent recall. On
# 2026-12-04 the candidate moved from v12-unified (96dc34adc) to s1-v12-candidate (9811e364a)
# with nothing a tool could read. The branch, tool and dashboard reader landed in 59f919828; this
# bullet makes the rule binding and points at the tool instead of restating it.
#
# Usage:
#   bash scripts/operator/ratify_20261204_champion_branch_rule.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261204_champion_branch_rule.sh --apply --attest RATIFY-20261204-CHAMPION-BRANCH-RULE
#
# When /workspace cannot be pulled (other sessions' uncommitted work), run from a clean worktree:
#   cd <worktree at origin/main> && RATIFY_ROOT="$PWD" RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261204_champion_branch_rule.sh --apply --attest RATIFY-20261204-CHAMPION-BRANCH-RULE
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

# The shared /workspace checkout usually carries other sessions' uncommitted work and cannot be
# fast-forwarded. RATIFY_ROOT points the ratifier at a clean worktree of origin/main instead.
ROOT="${RATIFY_ROOT:-/workspace}"
RID="RATIFY-20261204-CHAMPION-BRANCH-RULE"
TARGET="agents/shared/OPERATING_CONSTRAINTS.md"
SELF="scripts/operator/ratify_20261204_champion_branch_rule.sh"
RECEIPT="$ROOT/artifacts/operator/ratify_20261204_champion_branch_rule.json"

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
MARK = "- **The champion is one named branch, read by tools, never recalled**"
NEW = (
    "- **The champion is one named branch, read by tools, never recalled** (operator 2026-12-04).\n"
    "  For `llama.cpp` it is `champion/llama-cpp`; the name and the gate list live in\n"
    "  `dashboard/data/champion_policy.json`. The candidate is the tip of that branch and nothing\n"
    "  else. It advances only by a merge into it, or by `scripts/kernel/champion.py adopt <branch>`\n"
    "  for a unify branch that already contains it; `adopt` fast-forwards and refuses a sibling. A\n"
    "  dated unify or track branch is a lane until then. Gate results and measured cells are\n"
    "  commit-bound receipts written by `champion.py receipt` / `cell`; a gate counts only at the\n"
    "  exact commit the branch points at, so every advance resets the gates. Promotion requires\n"
    "  `champion.py verify` to exit 0, and after promotion the branch is reseeded with\n"
    "  `champion.py adopt <new production branch>`. Never record candidate identity or gate status\n"
    "  in a hand-edited file; `/loop` reads the branch and the receipts live.\n"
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
  RATIFY_NO_EVIDENCE_REASON="Operator policy direction of 2026-12-04 on champion identity; no measurement claim. Implementation: scripts/kernel/champion.py, dashboard/data/champion_policy.json (59f919828)" \
  RATIFY_VALIDATION="python3 scripts/kernel/champion.py status" \
  receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
    --script "$SELF" \
    --anchor "- **The champion is one named branch, read by tools, never recalled**" \
    --out "$ROOT/artifacts/operator/ratify_20261204_champion_branch_rule.receipt.json"
  echo
  echo "Commit (name the files on the commit itself in this shared checkout):"
  mapfile -t commit_paths < <(ratify_changed_paths "$TARGET" "$SELF" artifacts/operator/ratify_20261204_champion_branch_rule.json artifacts/operator/ratify_20261204_champion_branch_rule.receipt.json)
  printf '%s' "  python3 scripts/git/commit_paths.py -C $ROOT -m \"RATIFIED: $RID — the champion is one named branch; gates are commit-bound receipts\" --trailer \"Operator-Ratified: yes\" --"
  printf ' %q' "${commit_paths[@]}"
  printf '\n'
fi
