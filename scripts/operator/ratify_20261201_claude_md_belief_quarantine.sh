#!/bin/bash
set -euo pipefail
# Operator ratifier: align CLAUDE.md's Belief Kernel section with the 2026-11-29
# Vidya quarantine (RATIFY-20261129-RESET).
#
# The section "## Belief Kernel — wiring new sources" still required belief tick
# tags, VB wiring tasks and cite-check, contradicting the Reset Directive at the
# top of the same file, and linked a handoff that was archived. This replaces that
# one section with a short quarantine note. No other text changes.
#
# Usage:
#   bash scripts/operator/ratify_20261201_claude_md_belief_quarantine.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261201_claude_md_belief_quarantine.sh --apply --attest RATIFY-20261201-CLAUDE-BELIEF-QUARANTINE
#
# ratify-targets: CLAUDE.md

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
RID="RATIFY-20261201-CLAUDE-BELIEF-QUARANTINE"
RECEIPT="$ROOT/artifacts/operator/ratify_20261201_claude_md_belief_quarantine.json"

if [[ "$MODE" == "apply" ]]; then
  if [[ "$ATTEST" != "$RID" ]]; then
    echo "REFUSED: --apply requires --attest $RID" >&2
    exit 1
  fi
  if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
    echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
    exit 1
  fi
  # Pre-state must be clean HEAD so the receipt carries the exact diff.
  git -C "$ROOT" checkout HEAD -- CLAUDE.md
  # shellcheck source=/dev/null
  source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
  receipt_capture CLAUDE.md
fi

python3 - "$MODE" "$ROOT" "$RECEIPT" "${RATIFY_OPERATOR:-dry-run}" "$RID" <<'PY'
import datetime, hashlib, json, pathlib, subprocess, sys

mode, root_s, receipt_s, operator, rid = sys.argv[1:]
root = pathlib.Path(root_s)
receipt = pathlib.Path(receipt_s)
path = root / "CLAUDE.md"
OLD_HEADER = "## Belief Kernel — wiring new sources"
NEW_HEADER = "## Belief Kernel — QUARANTINED (2026-11-29)"
END_HEADER = "## Debugging"
NEW_BLOCK = """## Belief Kernel — QUARANTINED (2026-11-29)

The Vidya belief substrate is quarantined (`vidya-belief-quarantine` in
[`handoffs/active/holds.yaml`](handoffs/active/holds.yaml); see the Reset Directive above). Until the
operator lifts that hold:

- **No belief tags.** A result tick does NOT carry `[belief: ...]` or `[no-belief: ...]`.
- **No wiring work.** Do not add rows to `scripts/vidya/adapters/README.md`, do not create
  `VB-*-WIRE` tasks, and do not write adapters or grading rules.
- **No `cite-check`.** `index_state.py` skips it; do not run or require it for `intake-NNN` citations.
- **Record provenance directly.** A benchmark verdict or result tick carries its commit SHA and
  artifact path.
- **Still true:** never invent a run's measurement warrant after the fact — record only what the run
  itself captured.

The pre-quarantine wiring rules are reference only:
[`handoffs/archived/2026-11-vidya-quarantine/vidya-belief-substrate-program.md`](handoffs/archived/2026-11-vidya-quarantine/vidya-belief-substrate-program.md).
"""
# Dry-run reads committed HEAD so it previews the real diff even when the working
# tree already carries the proposed text.
if mode == "dry-run":
    orig = subprocess.run(["git", "-C", root_s, "show", "HEAD:CLAUDE.md"],
                          check=True, capture_output=True, text=True).stdout
else:
    orig = path.read_text(encoding="utf-8")
lines = orig.split("\n")
if NEW_HEADER in lines:
    new, status = orig, "already-present"
else:
    assert lines.count(OLD_HEADER) == 1, f"expected exactly one {OLD_HEADER!r}"
    a = lines.index(OLD_HEADER)
    b = lines.index(END_HEADER)
    assert a < b, "section order changed; refusing"
    new = "\n".join(lines[:a] + NEW_BLOCK.split("\n") + lines[b:])
    status = "would-apply" if mode == "dry-run" else "applied"
if mode == "apply" and new != orig:
    path.write_text(new, encoding="utf-8")
payload = {
    "schema": "epyc.operator_ratification.v1",
    "id": rid,
    "mode": mode,
    "operator": operator,
    "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "targets": {"claude_md": {
        "path": str(path),
        "status": status,
        "before_sha256": hashlib.sha256(orig.encode("utf-8")).hexdigest(),
        "after_sha256": hashlib.sha256(new.encode("utf-8")).hexdigest(),
        "delta_bytes": len(new.encode("utf-8")) - len(orig.encode("utf-8")),
    }},
}
if mode == "apply":
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote decision record: {receipt}")
print(json.dumps(payload, indent=2))
PY

if [[ "$MODE" == "apply" ]]; then
  RATIFY_NO_EVIDENCE_REASON="Editorial alignment with RATIFY-20261129-RESET (Vidya quarantine); no new measurement" \
  RATIFY_VALIDATION="python3 scripts/handoffs/index_state.py --check" \
  receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
    --script "scripts/operator/ratify_20261201_claude_md_belief_quarantine.sh" \
    --anchor "## Belief Kernel — QUARANTINED (2026-11-29)" \
    --out "$ROOT/artifacts/operator/ratify_20261201_claude_md_belief_quarantine.receipt.json"
fi
