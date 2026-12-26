#!/bin/bash
set -euo pipefail
# Operator ratifier: persist Zero-Missed-Fold Mandatory Rules into CLAUDE.md (AGENTS.md symlink)
# and cross-link from agents/shared/SESSION_LIFECYCLE.md (operator direction 2026-12-26).
#
# Why: CLAUDE.md (AGENTS.md) and agents/shared/*.md are AUD-15 human-amendment-only instruction
# surfaces (coordination/session-bus/human_only_paths.yaml). The canonical full spec is already
# live in .agents/rules/zero-missed-fold.md (auto-loaded by Antigravity); this ratifier lands the
# concise cross-harness summary in CLAUDE.md (auto-loaded by Claude Code, Codex via AGENTS.md,
# and opencode) and links it from agents/shared/SESSION_LIFECYCLE.md.
#
# Both patch and payload are pinned by SHA-256: edited after review, --apply refuses.
#
# Usage:
#   bash scripts/operator/ratify_zero_missed_fold_20261226.sh --dry-run
#   RATIFY_OPERATOR="Daniele" bash scripts/operator/ratify_zero_missed_fold_20261226.sh --apply --attest RATIFY-20261226-ZERO-MISSED-FOLD
#
# ratify-targets: CLAUDE.md agents/shared/SESSION_LIFECYCLE.md

PATCH_SHA256="444478c1074aedd5b43e468b5982304a3e9c01cb1cc1f634dd6c536e3650854e"
PAYLOAD_SHA256="de51f64e46e56a93e1320b4ffb19558975cffe1e021da2c084c0ebd384859dec"
MAX_BYTES=24000

MODE="dry-run"
ATTEST=""
ROOT="/workspace"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) MODE="dry-run"; shift ;;
    --apply)   MODE="apply"; shift ;;
    --attest)  ATTEST="$2"; shift 2 ;;
    --root)    ROOT="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

RID="RATIFY-20261226-ZERO-MISSED-FOLD"
PATCH="$ROOT/scripts/operator/patches/zero-missed-fold-20261226.patch"
PAYLOAD="$ROOT/scripts/operator/payloads/CLAUDE.zero-missed-fold-20261226.md"
PATCHED=(
  agents/shared/SESSION_LIFECYCLE.md
)

actual="$(sha256sum "$PATCH" | awk '{print $1}')"
if [[ "$actual" != "$PATCH_SHA256" ]]; then
  echo "REFUSED: patch sha256 $actual does not match pinned $PATCH_SHA256" >&2; exit 1
fi
actual="$(sha256sum "$PAYLOAD" | awk '{print $1}')"
if [[ "$actual" != "$PAYLOAD_SHA256" ]]; then
  echo "REFUSED: payload sha256 $actual does not match pinned $PAYLOAD_SHA256" >&2; exit 1
fi
if (( $(wc -c < "$PAYLOAD") > MAX_BYTES )); then
  echo "REFUSED: payload exceeds $MAX_BYTES-byte harness limit" >&2; exit 1
fi

if grep -q "## Zero-Missed-Fold Mandatory Rules" "$ROOT/CLAUDE.md"    && grep -q "Zero-Missed-Fold" "$ROOT/agents/shared/SESSION_LIFECYCLE.md"; then
  echo "already-present: CLAUDE.md and agents/shared/SESSION_LIFECYCLE.md already carry Zero-Missed-Fold rules"
  exit 0
fi

if ! git -C "$ROOT" apply --check "$PATCH"; then
  echo "REFUSED: patch does not apply cleanly to $ROOT" >&2; exit 1
fi
git -C "$ROOT" apply --stat "$PATCH"
echo "CLAUDE.md: $(wc -c < "$ROOT/CLAUDE.md") -> $(wc -c < "$PAYLOAD") bytes (limit $MAX_BYTES)"
git -C "$ROOT" diff --no-index --stat -- "$ROOT/CLAUDE.md" "$PAYLOAD" || true

if [[ "$MODE" != "apply" ]]; then
  echo "dry-run: patch and payload apply cleanly; nothing changed"
  exit 0
fi

if [[ "$ATTEST" != "$RID" ]]; then
  echo "REFUSED: --apply requires --attest $RID" >&2; exit 1
fi
if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
  echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2; exit 1
fi
if [[ -n "$(git -C "$ROOT" status --porcelain -- CLAUDE.md agents/shared/SESSION_LIFECYCLE.md)" ]]; then
  echo "REFUSED: CLAUDE.md or agents/shared/SESSION_LIFECYCLE.md has uncommitted changes" >&2; exit 1
fi

# shellcheck source=/dev/null
export ROOT
source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
receipt_capture CLAUDE.md "${PATCHED[@]}"
git -C "$ROOT" apply "$PATCH"
cp "$PAYLOAD" "$ROOT/CLAUDE.md"

RATIFY_NO_EVIDENCE_REASON="Operator-directed cross-harness governance rules (Zero-Missed-Fold); no new benchmark measurement" RATIFY_VALIDATION="python3 scripts/handoffs/index_state.py --check --strict-go-fold" receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY"   --script "scripts/operator/ratify_zero_missed_fold_20261226.sh"   --anchor "Zero-Missed-Fold Mandatory Rules"   --anchor "strict-go-fold"   --out "$ROOT/artifacts/operator/ratify_zero_missed_fold_20261226.receipt.json"

echo
echo "Commit:"
mapfile -t commit_paths < <(ratify_changed_paths CLAUDE.md "${PATCHED[@]}" artifacts/operator/ratify_zero_missed_fold_20261226.receipt.json)
printf '%s' "  python3 scripts/git/commit_paths.py -m \"RATIFIED: $RID — persist Zero-Missed-Fold rules in CLAUDE.md (AGENTS.md) & SESSION_LIFECYCLE.md\" --trailer \"Operator-Ratified: yes\" --"
printf ' %q' "${commit_paths[@]}"
printf '\n'
