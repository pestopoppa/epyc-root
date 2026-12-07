#!/bin/bash
set -euo pipefail
# Operator ratifier: let the filesystem-containment guard resolve a write target that is a
# shell variable assigned a plain literal earlier in the SAME command (e.g.
# `S=/mnt/raid0/llm/tmp/x && mkdir -p $S`). The resolved path then goes through the
# unchanged allow/deny decision. Everything not statically resolvable stays refused.
#
# Why: this guard produced 2,858 of 6,044 measured hook blocks, a large share of them this
# false positive (docs/reports/coordination/session-efficiency-review-20261201.md).
# Security boundary: the change is a patch pinned by SHA-256, applied only by the operator.
#
# Usage:
#   bash scripts/operator/ratify_20261201_containment_static_vars.sh --dry-run
#   RATIFY_OPERATOR="<name>" bash scripts/operator/ratify_20261201_containment_static_vars.sh --apply --attest RATIFY-20261201-CONTAINMENT-STATIC-VARS
#
# ratify-targets: scripts/hooks/filesystem_containment_scan.py

PATCH_SHA256="85370d4b113349c8299408037477983cf57489dffcb101f87e0858c2c31d85c6"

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
RID="RATIFY-20261201-CONTAINMENT-STATIC-VARS"
PATCH="$ROOT/scripts/operator/patches/containment-static-vars-20261201.patch"
TARGET="scripts/hooks/filesystem_containment_scan.py"
NEW_TEST="scripts/hooks/tests/test_filesystem_containment_static_vars.py"

actual_sha="$(sha256sum "$PATCH" | awk '{print $1}')"
if [[ "$actual_sha" != "$PATCH_SHA256" ]]; then
  echo "REFUSED: patch sha256 $actual_sha does not match the pinned $PATCH_SHA256" >&2
  exit 1
fi

if [[ -e "$ROOT/$NEW_TEST" ]]; then
  echo "already-present: $NEW_TEST exists; nothing to apply"
  exit 0
fi

if ! git -C "$ROOT" apply --check "$PATCH"; then
  echo "REFUSED: patch does not apply cleanly to the working tree" >&2
  exit 1
fi
git -C "$ROOT" apply --stat "$PATCH"

if [[ "$MODE" != "apply" ]]; then
  echo "dry-run: patch applies cleanly; nothing changed"
  exit 0
fi

if [[ "$ATTEST" != "$RID" ]]; then
  echo "REFUSED: --apply requires --attest $RID" >&2
  exit 1
fi
if [[ -z "${RATIFY_OPERATOR:-}" ]]; then
  echo "REFUSED: set RATIFY_OPERATOR=\"<your-name>\" before --apply" >&2
  exit 1
fi

# shellcheck source=/dev/null
source "$ROOT/scripts/operator/lib/ratify_receipt.sh"
receipt_capture "$TARGET"
git -C "$ROOT" apply "$PATCH"

RATIFY_NO_EVIDENCE_REASON="Guard change, no measurement; rationale and block counts in docs/reports/coordination/session-efficiency-review-20261201.md" \
RATIFY_VALIDATION="python3 -m pytest -q -p no:cacheprovider scripts/hooks/tests/test_filesystem_containment_static_vars.py" \
receipt_emit "$RID" "RESET-20261129-HUMAN-ONLY" \
  --script "scripts/operator/ratify_20261201_containment_static_vars.sh" \
  --anchor "def " \
  --out "$ROOT/artifacts/operator/ratify_20261201_containment_static_vars.receipt.json"

echo
echo "Commit:"
mapfile -t commit_paths < <(ratify_changed_paths "$TARGET" "$NEW_TEST" scripts/operator/ratify_20261201_containment_static_vars.sh scripts/operator/patches/containment-static-vars-20261201.patch artifacts/operator/ratify_20261201_containment_static_vars.receipt.json)
printf '%s' "  python3 scripts/git/commit_paths.py -m \"RATIFIED: $RID — containment guard resolves literal same-command variables\" --trailer \"Operator-Ratified: yes\" --"
printf ' %q' "${commit_paths[@]}"
printf '\n'
