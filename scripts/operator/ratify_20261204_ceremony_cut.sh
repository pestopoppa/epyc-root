#!/bin/bash
set -euo pipefail
# Operator ratifier: cut residual ceremony for Claude sessions (operator direction 2026-12-04).
#
# What it changes:
#   1. NO Claude Code hook is unwired. The three first proposed for removal (scratch-delete,
#      pytest worker cap, live-run interference) were read afterwards: each protects other
#      sessions' files or running benchmarks, so they stay.
#   2. scripts/hooks/check_d9_loop_plane.py — the commit-time D9 "loop-plane ack" becomes a
#      one-line notice. EPYC_D9_ENFORCE=1 restores the refusal. Tests updated to match.
#   3. Rule registry (json + rendered page) follows 1 and 2.
#   4. CLAUDE.md — the "Compute rows: one call" keeper bullet is replaced by the method that
#      has been in use since 2026-11-29: fixed hardware slices, PID-chained runs, cheap gates
#      before long runs.
#
# Why: the keeper has granted nothing since 2026-11-29 and five days of work ran without it;
# the ack line added a step without adding a check
# (docs/reports/coordination/session-efficiency-review-20261201.md).
#
# The patch and the payload are pinned by SHA-256: edited after review, --apply refuses.
#
# Usage:
#   bash scripts/operator/ratify_20261204_ceremony_cut.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261204_ceremony_cut.sh --apply --attest RATIFY-20261204-CEREMONY-CUT
#
# ratify-targets: CLAUDE.md scripts/hooks/check_d9_loop_plane.py

PATCH_SHA256="f47a4b51e3929a79b5ed2a0f880b13f208a74227f69eaf8842647e858612b3a7"
PAYLOAD_SHA256="fbf073e845055af791cef6e84c7792e267e4e46f5a1111a93bb6a8d9e369668d"
MAX_BYTES=24000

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
RID="RATIFY-20261204-CEREMONY-CUT"
PATCH="$ROOT/scripts/operator/patches/ceremony-cut-20261204.patch"
PAYLOAD="$ROOT/scripts/operator/payloads/AGENTS.ceremony-cut-20261204.md"
PATCHED=(
  scripts/hooks/check_d9_loop_plane.py
  scripts/hooks/tests/test_d9_loop_plane.py
  docs/reference/governance/rule_registry.json
  docs/reference/governance/RULE_REGISTRY.md
)

actual="$(sha256sum "$PATCH" | awk '{print $1}')"
if [[ "$actual" != "$PATCH_SHA256" ]]; then
  echo "REFUSED: patch sha256 $actual does not match the pinned $PATCH_SHA256" >&2; exit 1
fi
actual="$(sha256sum "$PAYLOAD" | awk '{print $1}')"
if [[ "$actual" != "$PAYLOAD_SHA256" ]]; then
  echo "REFUSED: payload sha256 $actual does not match the pinned $PAYLOAD_SHA256" >&2; exit 1
fi
if (( $(wc -c < "$PAYLOAD") > MAX_BYTES )); then
  echo "REFUSED: payload is over the $MAX_BYTES-byte harness limit" >&2; exit 1
fi

if grep -q "EPYC_D9_ENFORCE" "$ROOT/scripts/hooks/check_d9_loop_plane.py" \
   && cmp -s "$PAYLOAD" "$ROOT/CLAUDE.md"; then
  echo "already-present: patch and payload are both applied; nothing to do"
  exit 0
fi

if ! git -C "$ROOT" apply --check "$PATCH"; then
  echo "REFUSED: patch does not apply cleanly to the working tree" >&2; exit 1
fi
git -C "$ROOT" apply --stat "$PATCH"
echo "CLAUDE.md: $(git -C "$ROOT" show HEAD:CLAUDE.md | wc -c) -> $(wc -c < "$PAYLOAD") bytes"
git -C "$ROOT" diff --no-index --stat -- "$ROOT/CLAUDE.md" "$PAYLOAD" || true

if [[ "$MODE" != "apply" ]]; then
  echo "dry-run: patch applies cleanly; nothing changed"
  exit 0
fi

if [[ "$ATTEST" != "$RID" ]]; then
  echo "REFUSED: --apply requires --attest $RID" >&2; exit 1
fi
if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
  echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2; exit 1
fi
if [[ -n "$(git -C "$ROOT" status --porcelain -- CLAUDE.md)" ]]; then
  echo "REFUSED: CLAUDE.md has uncommitted changes; commit or discard them first" >&2; exit 1
fi

# shellcheck source=/dev/null
source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
receipt_capture CLAUDE.md "${PATCHED[@]}"
git -C "$ROOT" apply "$PATCH"
cp "$PAYLOAD" "$ROOT/CLAUDE.md"

RATIFY_NO_EVIDENCE_REASON="Guard and prose change, no measurement; rationale in docs/reports/coordination/session-efficiency-review-20261201.md; operator direction 2026-12-04" \
RATIFY_VALIDATION="python3 -m pytest -q -p no:cacheprovider scripts/hooks/tests/test_d9_loop_plane.py scripts/governance/tests/test_rule_registry.py" \
receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
  --script "scripts/operator/ratify_20261204_ceremony_cut.sh" \
  --anchor "Gate ladder before any long run" \
  --anchor "EPYC_D9_ENFORCE" \
  --out "$ROOT/artifacts/operator/ratify_20261204_ceremony_cut.receipt.json"

echo
echo "Commit:"
mapfile -t commit_paths < <(ratify_changed_paths CLAUDE.md "${PATCHED[@]}" scripts/operator/ratify_20261204_ceremony_cut.sh scripts/operator/patches/ceremony-cut-20261204.patch scripts/operator/payloads/AGENTS.ceremony-cut-20261204.md artifacts/operator/ratify_20261204_ceremony_cut.receipt.json)
printf '%s' "  python3 scripts/git/commit_paths.py -m \"RATIFIED: $RID — D9 ack advisory, keeper bullet replaced by slices and chained runs\" --trailer \"Operator-Ratified: yes\" --"
printf ' %q' "${commit_paths[@]}"
printf '\n'
