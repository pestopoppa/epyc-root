#!/usr/bin/env bash
# Stage-2/2b worker launcher template (policy stage2-quality/v1).
#
#   run_stage2_template.sh --provider codex|claude --worker <id> --model <m> --effort <e> \
#       --cores <taskset-spec> --brief <file> --run-dir <dir> [--max-turns 70] \
#       [--repo-root <dir>] [--prior-index <intake_index.yaml>] [--python <py>]
#
# Exit: 0 pass, 1 quality fail, 2 input/config error, 3 worker execution failure.
# The coordinator (this script), not the worker, writes receipts/<worker>_dispatch.json.
# There is no --force / --ignore-quality bypass. Copy per run; never hardcode dates/paths.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AUDIT="$SCRIPT_DIR/audit_stage2_quality.py"
PY="${STAGE2_PYTHON:-/mnt/raid0/llm/epyc-orchestrator/.venv/bin/python}"
PROVIDER="" WORKER="" MODEL="" EFFORT="" CORES="" BRIEF="" RUN_DIR="" MAX_TURNS=70
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || pwd)" PRIOR_INDEX=""

die() { printf 'ERROR: %s\n' "$1" >&2; exit "${2:-2}"; }
while (( $# )); do
  case "$1" in
    --provider) PROVIDER="$2"; shift 2 ;;
    --worker) WORKER="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    --effort) EFFORT="$2"; shift 2 ;;
    --cores) CORES="$2"; shift 2 ;;
    --brief) BRIEF="$2"; shift 2 ;;
    --run-dir) RUN_DIR="$2"; shift 2 ;;
    --max-turns) MAX_TURNS="$2"; shift 2 ;;
    --repo-root) REPO_ROOT="$2"; shift 2 ;;
    --prior-index) PRIOR_INDEX="$2"; shift 2 ;;
    --python) PY="$2"; shift 2 ;;
    *) die "unknown argument: $1" ;;
  esac
done
[[ "$PROVIDER" == codex || "$PROVIDER" == claude ]] || die "--provider must be codex|claude"
for v in WORKER MODEL EFFORT CORES BRIEF RUN_DIR; do [[ -n "${!v}" ]] || die "--${v,,} is required"; done
[[ "$WORKER" =~ ^[A-Za-z0-9._-]+$ ]] || die "bad --worker id"
[[ "$MAX_TURNS" =~ ^[0-9]+$ ]] || die "--max-turns must be an integer"
[[ -f "$BRIEF" ]] || die "brief not found: $BRIEF"
[[ -f "$RUN_DIR/manifest.json" ]] || die "missing $RUN_DIR/manifest.json"
if [[ "$PROVIDER" == claude && "$MODEL" == *opus* ]] && (( MAX_TURNS < 70 )); then
  die "opus workers require --max-turns >= 70 (got $MAX_TURNS)" 1
fi

mkdir -p "$RUN_DIR/receipts" "$RUN_DIR/stage2" "$RUN_DIR/logs"
DISPATCH="$RUN_DIR/receipts/${WORKER}_dispatch.json"
LOG="$RUN_DIR/logs/s2_${WORKER}.log"
ATTEMPT_ID="${WORKER}-$(date -u +%Y%m%dT%H%M%SZ)-$$"

if [[ "$PROVIDER" == codex ]]; then
  CMD=(codex exec --ephemeral -C "$REPO_ROOT" -c "model=\"$MODEL\"" -c "model_reasoning_effort=\"$EFFORT\"" -)
else
  CMD=(claude -p --model "$MODEL" --effort "$EFFORT" --max-turns "$MAX_TURNS" --no-session-persistence
       --permission-mode bypassPermissions --setting-sources user --output-format json -- "$(cat "$BRIEF")")
fi
ARGV_REC=("${CMD[@]}")
[[ "$PROVIDER" == claude ]] && ARGV_REC[${#ARGV_REC[@]}-1]="<brief:$BRIEF>"

# 1. Coordinator-owned dispatch receipt BEFORE launch.
"$PY" - "$DISPATCH" "$WORKER" "$ATTEMPT_ID" "$PROVIDER" "$MODEL" "$EFFORT" "$MAX_TURNS" "$CORES" "$BRIEF" \
  "${ARGV_REC[@]}" <<'PY'
import json, sys, datetime
p, w, aid, prov, model, eff, mt, cores, brief, *argv = sys.argv[1:]
json.dump({"worker_id": w, "attempt_id": aid, "provider": prov, "requested_model": model,
           "requested_effort": eff, "max_turns": int(mt), "cores": cores, "brief_path": brief,
           "argv": argv, "policy_version": "stage2-quality/v1",
           "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}, open(p, "w"), indent=2)
PY

# 2. Pre-launch contract gate: abort before invoking any model on a disallowed tier/effort/batch.
pre_rc=0
HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c "$CORES" \
  "$PY" "$AUDIT" --check-dispatch "$DISPATCH" --manifest "$RUN_DIR/manifest.json" || pre_rc=$?
if (( pre_rc != 0 )); then
  printf 'PRELAUNCH-REJECTED %s rc=%s\n' "$WORKER" "$pre_rc" >&2
  exit "$pre_rc"
fi

# 3. Pinned worker command with explicit exit capture (never masked by a trailing echo).
rc=0
if [[ "$PROVIDER" == codex ]]; then
  HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c "$CORES" "${CMD[@]}" < "$BRIEF" > "$LOG" 2>&1 || rc=$?
else
  ( cd "$REPO_ROOT" && HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c "$CORES" "${CMD[@]}" ) < /dev/null > "$LOG" 2>&1 || rc=$?
fi
printf 'DONE %s rc=%s\n' "$WORKER" "$rc"

# 4. Execution receipt (still coordinator-written; the worker never self-declares).
"$PY" - "$DISPATCH" "$rc" "$LOG" "$RUN_DIR/stage2/${WORKER}.json" "$RUN_DIR/stage2/${WORKER}.md" "$MODEL" "$EFFORT" "$PROVIDER" <<'PY'
import datetime, hashlib, json, os, re, sys
p, rc, log, oj, om, model, eff, prov = sys.argv[1:]
rec = json.load(open(p))
text = open(log, errors="replace").read() if os.path.exists(log) else ""
stop = "completed"
resolved_model = resolved_effort = ""
try:  # claude --output-format json result object
    res = json.loads(text.strip().splitlines()[-1]) if text.strip() else {}
except (ValueError, IndexError):
    res = {}
if isinstance(res, dict) and res.get("type") == "result":
    usage = sorted(res.get("modelUsage") or {})
    resolved_model = next((m for m in usage if "opus" in m), usage[0] if usage else "")
    resolved_effort = eff if resolved_model else ""  # effort is argv-enforced; provider echoes model only
    if res.get("subtype") == "error_max_turns":
        stop = "max_turns"
    elif res.get("is_error"):
        stop = "error"
tail_text = "\n".join(text.splitlines()[-40:])
if int(rc) != 0 and re.search(r"Reached max turns|error_max_turns", tail_text, re.I):
    stop = "max_turns"
elif int(rc) != 0 and re.search(r"budget (?:exhausted|exceeded)|usage limit|rate limit", tail_text, re.I):
    stop = "budget_exhausted"
elif int(rc) != 0:
    stop = "error"
rm = re.search(r"^model:\s*(\S+)", text, re.M | re.I)  # codex exec header
re_ = re.search(r"^reasoning effort:\s*(\S+)", text, re.M | re.I)
resolved_model = resolved_model or (rm.group(1) if rm else "")
resolved_effort = resolved_effort or (re_.group(1) if re_ else "")
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else None
rec.update(exit_code=int(rc), stop_reason=stop, resolved_model=resolved_model, resolved_effort=resolved_effort,
           output_json_sha256=sha(oj), output_md_sha256=sha(om), log_sha256=sha(log),
           finished_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
json.dump(rec, open(p, "w"), indent=2)
PY

if (( rc != 0 )); then
  printf 'WORKER-FAILED %s rc=%s (exit 3)\n' "$WORKER" "$rc" >&2
  exit 3
fi

# 5. Post-worker quality gate; propagate its exact exit code.
audit_args=(--worker "$WORKER" --run-dir "$RUN_DIR")
[[ -n "$PRIOR_INDEX" ]] && audit_args+=(--prior-index "$PRIOR_INDEX")
audit_rc=0
HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c "$CORES" "$PY" "$AUDIT" "${audit_args[@]}" || audit_rc=$?
printf 'AUDIT %s rc=%s\n' "$WORKER" "$audit_rc"
exit "$audit_rc"
