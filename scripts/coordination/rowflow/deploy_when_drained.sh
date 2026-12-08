#!/bin/bash
# deploy_when_drained.sh - wait until no LEGACY grant reads the live engine, then deploy rowflow. NO admission hold
# (operator 2026-11-07 "no-hold deploys": a global HOLD-ADMISSIONS idled q2, q3 and the GPU for hours).
#
#   timeout 28800 deploy_when_drained.sh [--reason "<text>"] [--poll-s 30] [--repo /path/to/main-clone] [--ref origin/main] [--no-fetch]
#
# Rows armed by a snapshot-aware keeper run their own engine copy (<flags>/dryrun/<id>/engine/), so they never block a
# deploy and nothing has to drain. Only LEGACY grants (pollers armed before the snapshot keeper, which still re-read
# bin/rowflow/) are waited for; admissions continue the whole time.
# 0. acquire single-loop flock ($FLAGS/.deploy_when_drained.lock; second concurrent loop refused, rc 79)
#    and open unique per-loop log ($LOG_DIR/deploy-loop-$RUN_ID.log)
# 1. fresh detached worktree at <ref> (removed on every exit)
# 2. wait until `rowflow.py legacy-grants` (from that worktree) prints nothing
# 3. run  deploy_rowflow.sh --repo <fresh worktree> --ref HEAD --emergency "<reason>"
# 4. verify $FLAGS/bin/rowflow/DEPLOYED.json sha == target SHA before reporting success
# Nothing under <flags> is created or removed as a hold by this script (no HOLD-ADMISSIONS, no HOLD_* link).
set -euo pipefail

FLAGS=${ROWFLOW_FLAGS:-/mnt/raid0/llm/tmp/compute-flags}
REPO=/workspace
REF=origin/main
POLL=30
NO_FETCH=${DEPLOY_NO_FETCH:-0}
DEPLOY_SCRIPT=${DEPLOY_SCRIPT:-}
REASON="operator 2026-11-07: rowflow deploy (no-hold)"
while [ $# -gt 0 ]; do
  case "$1" in
    --reason) REASON=$2; shift 2 ;;
    --owner) shift 2 ;;   # accepted for compatibility; there is no hold to own
    --poll-s) POLL=$2; shift 2 ;;
    --repo) REPO=$2; shift 2 ;;
    --ref) REF=$2; shift 2 ;;
    --no-fetch) NO_FETCH=1; shift ;;
    --deploy-script) DEPLOY_SCRIPT=$2; shift 2 ;;
    *) echo "unknown arg $1" >&2; exit 64 ;;
  esac
done

LOCK_FILE=${DEPLOY_LOOP_LOCK_FILE:-$FLAGS/.deploy_when_drained.lock}
mkdir -p "$(dirname "$LOCK_FILE")"
exec 8>"$LOCK_FILE"
if ! flock -n 8; then
  echo "REFUSED: another deploy_when_drained.sh loop holds $LOCK_FILE (only one deploy loop may run); retry when it ends" >&2
  exit 79
fi

ts() { date -u +%FT%TZ; }
TS_COMPACT=$(date -u +%Y%m%dT%H%M%SZ)
RAND_HEX=$(od -An -N4 -tx1 /dev/urandom 2>/dev/null | tr -d ' \n' || printf '%04x%04x' "$RANDOM" "$RANDOM")
RUN_ID=${TS_COMPACT}-$$-${RAND_HEX}
LOG_DIR=${DEPLOY_LOG_DIR:-${REPLAY_SCRATCH:-/mnt/raid0/llm/tmp/rowflow-replay}}
mkdir -p "$LOG_DIR"
LOOP_LOG=$LOG_DIR/deploy-loop-$RUN_ID.log
log() {
  local line
  line="$(ts) [run_id=$RUN_ID] $*"
  printf '%s\n' "$line"
  printf '%s\n' "$line" >> "$LOOP_LOG"
}

FRESH=""
cleanup() {
  local rc=$?
  trap - EXIT INT TERM HUP
  [ -z "$FRESH" ] || git -C "$REPO" worktree remove --force "$FRESH" >/dev/null 2>&1 || true
  log "deploy_when_drained: exit $rc (log=$LOOP_LOG)"
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 143' INT TERM HUP

if [ "$NO_FETCH" != 1 ]; then
  git -C "$REPO" fetch -q origin
fi
FRESH=$(mktemp -u "${REPLAY_SCRATCH:-/mnt/raid0/llm/tmp/rowflow-replay}/dwd-XXXXXX")
mkdir -p "$(dirname "$FRESH")"
git -C "$REPO" worktree add --detach -q "$FRESH" "$REF"
TARGET_SHA=$(git -C "$FRESH" rev-parse HEAD)
log "deploy_when_drained: fresh worktree $FRESH at $(git -C "$FRESH" rev-parse --short HEAD) target_sha=$TARGET_SHA; admissions continue (no hold)"

last=""
while :; do
  legacy=$(ROWFLOW_FLAGS="$FLAGS" python3 -I "$FRESH/scripts/coordination/rowflow/rowflow.py" --flags "$FLAGS" legacy-grants | tr '\n' ' ')
  [ -z "${legacy// /}" ] && break
  [ "$legacy" = "$last" ] || log "deploy_when_drained: waiting for legacy grant(s) on the live engine: $legacy"   # log on change only
  last=$legacy
  sleep "$POLL"
done
log "deploy_when_drained: no legacy grant reads the live engine; deploying"
RUNNER=${DEPLOY_SCRIPT:-$FRESH/scripts/coordination/rowflow/deploy_rowflow.sh}
rc=0
set +e
DEPLOY_RUN_ID="$RUN_ID" bash "$RUNNER" --repo "$FRESH" --ref HEAD --emergency "$REASON" 2>&1 | tee -a "$LOOP_LOG"
rc=${PIPESTATUS[0]}
set -e
log "deploy_when_drained: deploy_rowflow exit $rc"
if [ "$rc" -ne 0 ]; then
  exit "$rc"
fi

DEPLOYED_JSON="$FLAGS/bin/rowflow/DEPLOYED.json"
if ! VERIFY_MSG=$(python3 - "$DEPLOYED_JSON" "$TARGET_SHA" <<'PY' 2>&1
import json, sys
path, target = sys.argv[1], sys.argv[2]
try:
    with open(path) as f:
        rec = json.load(f)
except (OSError, ValueError) as exc:
    print(f"DEPLOY VERIFY FAILED: cannot read {path}: {exc}")
    sys.exit(4)
actual = rec.get("sha") if isinstance(rec, dict) else None
if not isinstance(actual, str) or actual != target:
    print(f"DEPLOY VERIFY FAILED: {path} sha={actual!r} != target={target!r}")
    sys.exit(4)
print(f"VERIFIED DEPLOYED.json sha={actual}")
PY
); then
  log "deploy_when_drained: $VERIFY_MSG"
  echo "$VERIFY_MSG" >&2
  exit 4
fi
log "deploy_when_drained: $VERIFY_MSG"
exit 0
