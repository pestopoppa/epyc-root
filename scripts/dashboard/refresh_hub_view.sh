#!/bin/bash
# =============================================================================
# refresh_hub_view.sh — advance the read-only hub VIEW checkout to origin/main.
# =============================================================================
#
# WHY (2026-09-16, operator-approved "dashboard fix A"). The :8100 hub reads
# handoffs, the index graph and "today's activity" from the checkout it is
# launched from (dashboard/server.py: REPO = parents[1]). The launch manifest
# pointed that at an AutoKernel lane that sat 141 commits behind origin/main, so
# pushed progress never appeared. The hub now serves a dedicated VIEW: a
# standalone clone (NOT a linked worktree) at /mnt/raid0/llm/views/epyc-root-main,
# detached at origin/main, whose only writer is this script.
#
# WHAT IT DOES, in order:
#   1. refuses unless the view carries the marker file `.epyc-view-readonly`, is a
#      git top-level, and is NOT a linked worktree (a lane is never a view);
#   2. `git fetch origin` + `git checkout --detach --force origin/main`
#      (discarding local edits is the point: nobody may write here);
#   3. regenerates the untracked, gitignored artifacts the hub reads —
#      handoffs/active/.index-state.json + .index-graph.json (index_state.py) and
#      data/handoff_timeline.json (build_handoff_timeline.py) — when HEAD moved,
#      an artifact is missing, or the oldest is older than HUB_VIEW_REGEN_MAX_AGE_S;
#   4. index_state.py also rewrites the TRACKED master index rollup block; that
#      edit is reverted (checkout --force HEAD) so the view stays byte-identical to
#      origin/main and `git status` never shows the view as dirty.
#
# git checkout only rewrites files whose content changed, so dashboard/*.py
# mtimes move only when dashboard code changed. hub_supervisor.sh's stale-source
# check therefore restarts the hub on a dashboard change and NOT on every
# handoff refresh.
#
# Invoked by hub_supervisor.sh (refresh_hub_view, every HUB_VIEW_REFRESH_INTERVAL_S)
# using the supervisor's OWN sibling copy of this script — never the view's copy,
# which this script overwrites while bash may still be reading it.
#
# Usage: refresh_hub_view.sh [--force] [VIEW_DIR]     (default $HUB_VIEW_DIR)
#        --force (or HUB_VIEW_FORCE_REGEN=1): regenerate now, bypassing the batch gate
#        (wrap-up callers); a live whole-host quiet-host grant still defers it.
# Exit:  0 refreshed (or already current) · 1 fetch/checkout/regen failure
#        3 refused (no marker / not a view)
# Env:   HUB_VIEW_DIR HUB_VIEW_MARKER HUB_VIEW_REMOTE HUB_VIEW_BRANCH
#        HUB_VIEW_REGEN_MAX_AGE_S HUB_VIEW_PYTHON HUB_VIEW_LOG HUB_VIEW_SKIP_REGEN
#        HUB_VIEW_FORCE_REGEN HUB_VIEW_GATE_QUIET_S
# =============================================================================
set -euo pipefail

FORCE="${HUB_VIEW_FORCE_REGEN:-0}"
VIEW_ARG=""
for arg in "$@"; do
  case "${arg}" in
    --force) FORCE=1 ;;
    *) VIEW_ARG="${arg}" ;;
  esac
done
VIEW="${VIEW_ARG:-${HUB_VIEW_DIR:-/mnt/raid0/llm/views/epyc-root-main}}"
MARKER="${HUB_VIEW_MARKER:-.epyc-view-readonly}"
REMOTE="${HUB_VIEW_REMOTE:-origin}"
BRANCH="${HUB_VIEW_BRANCH:-main}"
REGEN_MAX_AGE_S="${HUB_VIEW_REGEN_MAX_AGE_S:-300}"
SKIP_REGEN="${HUB_VIEW_SKIP_REGEN:-0}"
LOG_FILE="${HUB_VIEW_LOG:-}"
PY="${HUB_VIEW_PYTHON:-$(command -v python3 || true)}"
GATE="${HUB_VIEW_REGEN_GATE:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../coordination/index_regen.py}"
GATE_FLAGS="${HUB_VIEW_GATE_FLAGS:-/mnt/raid0/llm/tmp/compute-flags}"
GATE_QUIET_S="${HUB_VIEW_GATE_QUIET_S:-45}"
# The ONE quiet-host check (scripts/coordination/quiet_host.py). Heavy regeneration (index_state.py, and
# build_handoff_timeline.py's `git log -M -p` over handoffs/) defers under a live whole-host grant and otherwise
# runs niced; the cheap fetch + checkout above it always runs. Origin: 2026-11-10 23:36Z, AutoKernel
# ak-c10-q38fn-floor-r4-20261110 failed closed on this job's `git log -p -- handoffs/`.
QUIET="${HUB_VIEW_QUIET_HOST:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../coordination/quiet_host.py}"

log() {
  local line
  line="$(date '+%Y-%m-%dT%H:%M:%S%z') [hub-view] $*"
  if [[ -n "${LOG_FILE}" ]]; then
    printf '%s\n' "${line}" >>"${LOG_FILE}" 2>/dev/null || printf '%s\n' "${line}" >&2
  else
    printf '%s\n' "${line}" >&2
  fi
}

# --- 1. is this a view? ------------------------------------------------------ #
if [[ ! -d "${VIEW}" ]]; then
  log "REFUSED: view dir ${VIEW} does not exist"; exit 3
fi
VIEW="$(cd "${VIEW}" && pwd -P)"
if [[ ! -f "${VIEW}/${MARKER}" ]]; then
  log "REFUSED: ${VIEW} has no ${MARKER} marker — not a read-only view, will not force-checkout it"
  exit 3
fi
top="$(git -C "${VIEW}" rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "${top}" || ! "${top}" -ef "${VIEW}" ]]; then
  log "REFUSED: ${VIEW} is not a git top-level (toplevel='${top}')"; exit 3
fi
dirs="$(git -C "${VIEW}" rev-parse --path-format=absolute --git-dir --git-common-dir 2>/dev/null || true)"
if [[ "$(sed -n 1p <<<"${dirs}")" != "$(sed -n 2p <<<"${dirs}")" ]]; then
  log "REFUSED: ${VIEW} is a LINKED worktree (lane-owned); a view must be a standalone clone"
  exit 3
fi

# --- single writer ----------------------------------------------------------- #
LOCK="$(git -C "${VIEW}" rev-parse --path-format=absolute --git-dir)/epyc-view-refresh.lock"
exec 8>"${LOCK}"
if ! flock -n 8; then
  log "another refresh holds ${LOCK}; skipping this pass"
  exit 0
fi

# Report every outcome where the hub can read it (dashboard/server.py, /api/hub_view).
# In the git dir, so it never dirties the view. Best-effort: reporting cannot fail a refresh.
STATUS_F="$(git -C "${VIEW}" rev-parse --path-format=absolute --git-dir)/epyc-view-refresh.json"
report_status() {  # ok(true|false) stage detail regenerated(0|1)
  [[ -n "${PY}" ]] || return 0
  "${PY}" - "${STATUS_F}" "$1" "$2" "$3" "$4" "$(git -C "${VIEW}" rev-parse HEAD 2>/dev/null || true)" \
    <<'PYEOF' 2>/dev/null || true
import json, os, sys, time
path, ok, stage, detail, regen, head = sys.argv[1:7]
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
try:
    prev = json.load(open(path, encoding="utf-8"))
except (OSError, ValueError):
    prev = {}
success = ok == "true"
doc = {"attempted_at": now, "ok": success, "stage": stage, "detail": detail or None, "head": head,
       "last_ok_at": now if success else prev.get("last_ok_at"),
       "last_regen_at": now if regen == "1" else prev.get("last_regen_at"),
       # The SHA the artifacts were last regenerated at. Survives passes where another process already
       # moved HEAD (pre-fetch old == post-fetch new), so a missed head move is still detected.
       "last_regen_sha": head if regen == "1" else prev.get("last_regen_sha")}
tmp = f"{path}.tmp.{os.getpid()}"
with open(tmp, "w", encoding="utf-8") as fh:
    json.dump(doc, fh)
os.replace(tmp, path)
PYEOF
}

last_regen_sha() {
  [[ -n "${PY}" && -f "${STATUS_F}" ]] || return 0
  "${PY}" -c 'import json,sys; print(json.load(open(sys.argv[1])).get("last_regen_sha") or "")' \
    "${STATUS_F}" 2>/dev/null || true
}
LAST_REGEN_SHA="$(last_regen_sha)"

STATE_REL="handoffs/active/.index-state.json"
GRAPH_REL="handoffs/active/.index-graph.json"
STATE_F="${VIEW}/${STATE_REL}"
GRAPH_F="${VIEW}/${GRAPH_REL}"
TIMELINE_F="${VIEW}/data/handoff_timeline.json"
SIDECAR_BAK="$(mktemp -d "${TMPDIR:-/tmp}/epyc-view-sidecars.XXXXXX")"
trap 'rm -rf "${SIDECAR_BAK}"' EXIT

mark_skip_worktree() {
  local rel
  for rel in "${STATE_REL}" "${GRAPH_REL}"; do
    if [[ -f "${VIEW}/${rel}" ]] && git -C "${VIEW}" ls-files --error-unmatch "${rel}" >/dev/null 2>&1; then
      git -C "${VIEW}" update-index --skip-worktree -- "${rel}" >/dev/null 2>&1 || true
    fi
  done
}

clear_skip_worktree() {
  git -C "${VIEW}" update-index --no-skip-worktree -- "${STATE_REL}" "${GRAPH_REL}" >/dev/null 2>&1 || true
}

graph_generated_epoch() {
  [[ -n "${PY}" && -f "$1" ]] || { echo 0; return 0; }
  "${PY}" - "$1" <<'PYEOF' 2>/dev/null || echo 0
import datetime, json, sys
try:
    ts = json.load(open(sys.argv[1], encoding="utf-8")).get("generated_at") or ""
    if ts:
        dt = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        print(int(dt.timestamp()))
    else:
        print(0)
except Exception:
    print(0)
PYEOF
}

# Snapshot existing generated sidecars before Step 2's force-checkout so a tracked
# stale copy on origin/main (when index_regen.py is paused) cannot clobber a newer
# hub-regenerated sidecar already sitting in VIEW.
[[ -f "${STATE_F}" ]] && cp -p "${STATE_F}" "${SIDECAR_BAK}/state.json"
[[ -f "${GRAPH_F}" ]] && cp -p "${GRAPH_F}" "${SIDECAR_BAK}/graph.json"
clear_skip_worktree

# --- 2. advance -------------------------------------------------------------- #
old="$(git -C "${VIEW}" rev-parse -q --verify HEAD 2>/dev/null || echo none)"
if ! git -C "${VIEW}" fetch --quiet "${REMOTE}" >/dev/null 2>&1; then
  mark_skip_worktree
  log "fetch ${REMOTE} FAILED in ${VIEW} (offline?) — view left at ${old:0:12}"
  report_status false fetch "git fetch ${REMOTE} failed; view left at ${old:0:12}" 0
  exit 1
fi
# Refresh index stat info first: `checkout --force` rewrites any file whose stat
# no longer matches the index even when its content is identical, which would
# bump dashboard/*.py mtimes (and restart the hub) after a mere `touch`.
git -C "${VIEW}" update-index -q --refresh >/dev/null 2>&1 || true
if ! git -C "${VIEW}" checkout --quiet --detach --force "${REMOTE}/${BRANCH}" >/dev/null 2>&1; then
  mark_skip_worktree
  log "checkout --detach --force ${REMOTE}/${BRANCH} FAILED in ${VIEW} — view left at ${old:0:12}"
  report_status false checkout "git checkout ${REMOTE}/${BRANCH} failed; view left at ${old:0:12}" 0
  exit 1
fi
new="$(git -C "${VIEW}" rev-parse HEAD)"
if [[ "${old}" == "${new}" ]]; then
  moved="unchanged"
else
  n="$(git -C "${VIEW}" rev-list --count "${old}..${new}" 2>/dev/null || echo '?')"
  moved="${old:0:12}->${new:0:12} (+${n})"
fi
# Missed head move: someone else already checked out origin/main here (old == new) but the
# artifacts were last regenerated at an older SHA. Treat it as a head move when handoff
# inputs changed since then (or the old SHA is unknown to git).
head_moved=0
[[ "${old}" != "${new}" ]] && head_moved=1
if [[ "${head_moved}" == "0" && -n "${LAST_REGEN_SHA}" && "${LAST_REGEN_SHA}" != "${new}" ]]; then
  drc=0
  git -C "${VIEW}" diff --quiet "${LAST_REGEN_SHA}" "${new}" -- handoffs/ scripts/handoffs/ >/dev/null 2>&1 || drc=$?
  if [[ "${drc}" != "0" ]]; then
    head_moved=1
    n="$(git -C "${VIEW}" rev-list --count "${LAST_REGEN_SHA}..${new}" 2>/dev/null || echo '?')"
    moved="unchanged(since-regen ${LAST_REGEN_SHA:0:12}->${new:0:12} +${n})"
  fi
fi

# Restore pre-checkout sidecars if they are newer than what checkout wrote from git.
if [[ -f "${SIDECAR_BAK}/graph.json" ]]; then
  bak_gen="$(graph_generated_epoch "${SIDECAR_BAK}/graph.json")"
  cur_gen="$(graph_generated_epoch "${GRAPH_F}")"
  if (( bak_gen > cur_gen )) || [[ "${old}" == "${new}" && -f "${GRAPH_F}" ]]; then
    cp -p "${SIDECAR_BAK}/graph.json" "${GRAPH_F}"
    [[ -f "${SIDECAR_BAK}/state.json" ]] && cp -p "${SIDECAR_BAK}/state.json" "${STATE_F}"
  fi
fi

# --- 3. regenerate the hub's untracked/generated artifacts ------------------- #
regen_reason=""
gated="no"
if [[ "${SKIP_REGEN}" == "1" ]]; then
  regen_reason=""
elif [[ "${FORCE}" == "1" ]]; then
  regen_reason="forced"   # wrap-up: bypass the batch gate; quiet_host.py below still defers under a grant
else
  # TOKEN-REGEN-TRIPLE-DEBOUNCE: a head move alone is not a reason -- every batch
  # commit and the central index-regen commit each moved it, so the view regenerated
  # once per commit. Ask index_regen.py's once-per-batch quiet-window gate on EVERY
  # pass (exit 0 = run, 10 = skip): it holds regeneration inside a batch AND releases
  # it when the batch ends even though the head has stopped moving. A missing gate or
  # any other result falls back to the old head-moved rule (fail open), and the
  # missing/aged artifact checks below always apply.
  grc=99
  if [[ -f "${GATE}" ]]; then
    grc=0
    "${PY:-python3}" "${GATE}" --gate hub-view --worktree "${VIEW}" --flags "${GATE_FLAGS}" \
      --quiet-s "${GATE_QUIET_S}" >/dev/null 2>>"${LOG_FILE:-/dev/stderr}" || grc=$?
  fi
  if [[ "${grc}" == "0" ]]; then
    if [[ "${head_moved}" == "1" ]]; then regen_reason="head-moved"; else regen_reason="batch-ended"; fi
  elif [[ "${grc}" == "10" ]]; then
    gated="yes"   # always honest: the gate held regen, whether or not HEAD moved this pass
  elif [[ "${head_moved}" == "1" ]]; then
    regen_reason="head-moved"
  fi
  if [[ -z "${regen_reason}" ]]; then
    now="$(date +%s)"
    for f in "${STATE_F}" "${GRAPH_F}" "${TIMELINE_F}"; do
      if [[ ! -f "${f}" ]]; then regen_reason="missing:${f#"${VIEW}"/}"; break; fi
      if (( now - $(stat -c %Y "${f}") > REGEN_MAX_AGE_S )); then
        regen_reason="aged:${f#"${VIEW}"/}"; break
      fi
    done
    if [[ -z "${regen_reason}" && -f "${GRAPH_F}" ]]; then
      ggen="$(graph_generated_epoch "${GRAPH_F}")"
      if (( ggen > 0 && now - ggen > REGEN_MAX_AGE_S )); then
        regen_reason="aged:${GRAPH_REL}"
      fi
    fi
  fi
fi

rc=0
regen="no"
deferred=0
if [[ -n "${regen_reason}" ]]; then
  regen="yes(${regen_reason})"
  if [[ -z "${PY}" ]]; then
    log "regen SKIPPED: no python3"; rc=1
  else
    # quiet_host.py exec: exit 75 under a live grant (DEFER-QUIET-HOST on stderr -> the log), else nice/ionice.
    # A missing helper fails open to a plain nice -n 19 run.
    qexec() {  # TAG cmd...  (cwd = view)
      local tag="$1"; shift
      if [[ -f "${QUIET}" ]]; then
        "${PY}" "${QUIET}" exec "${tag}" -- "$@"
      else
        nice -n 19 "$@"
      fi
    }
    for step in index_state build_handoff_timeline; do
      if [[ "${step}" == "index_state" ]]; then
        cmd=(env EPYC_INDEX_WRITER=hub "${PY}" scripts/handoffs/index_state.py)   # C5: the hub is the one writer
      else
        cmd=("${PY}" scripts/handoffs/build_handoff_timeline.py --repo "${VIEW}")
      fi
      src=0
      (cd "${VIEW}" && qexec "hub-view-${step}" "${cmd[@]}" >/dev/null 2>>"${LOG_FILE:-/dev/stderr}") || src=$?
      if [[ "${src}" == "75" ]]; then
        log "DEFER-QUIET-HOST hub-view-${step}: quiet-host grant live; regeneration skipped this pass"
        deferred=1
      elif [[ "${src}" != "0" ]]; then
        log "WARN: ${step} failed in ${VIEW}"; rc=1
      fi
    done
  fi
  # --- 4. keep the view byte-identical to origin/main ----------------------- #
  # index_state.py splices its rollup into the tracked master index. Revert any
  # tracked edit. Only the touched files are rewritten, so dashboard/ mtimes stay.
  # Record the regen against the gate so the next head move is judged since THIS one.
  if [[ "${rc}" == "0" && "${deferred}" == "0" && -f "${GATE}" ]]; then
    "${PY:-python3}" "${GATE}" --gate hub-view --record --worktree "${VIEW}" --flags "${GATE_FLAGS}" \
      >/dev/null 2>>"${LOG_FILE:-/dev/stderr}" || log "WARN: could not record hub-view regen state"
  fi
  git -C "${VIEW}" update-index -q --refresh >/dev/null 2>&1 || true
  # Preserve every freshly generated artifact across the revert (any of them may be tracked on main).
  FRESH_RELS=("${STATE_REL}" "${GRAPH_REL}" "handoffs/active/.box-index.json" "data/handoff_timeline.json")
  i=0
  for rel in "${FRESH_RELS[@]}"; do
    [[ -f "${VIEW}/${rel}" ]] && cp -p "${VIEW}/${rel}" "${SIDECAR_BAK}/fresh.${i}"
    i=$((i+1))
  done
  clear_skip_worktree
  if ! git -C "${VIEW}" diff --quiet 2>/dev/null; then
    git -C "${VIEW}" checkout --quiet --detach --force "${new}" >/dev/null 2>&1 \
      || { log "WARN: could not revert generated edits to tracked files"; rc=1; }
  fi
  i=0
  for rel in "${FRESH_RELS[@]}"; do
    [[ -f "${SIDECAR_BAK}/fresh.${i}" ]] && cp -p "${SIDECAR_BAK}/fresh.${i}" "${VIEW}/${rel}"
    i=$((i+1))
  done
  if [[ "${rc}" == "0" && "${deferred}" == "0" && -f "${VIEW}/handoffs/active/.box-index.json" ]]; then
    touch "${VIEW}/handoffs/active/.box-index.json"
  fi
fi
mark_skip_worktree

# --- 5. C6 daily sample (handoff standard Stage C) ------------------------- #
# stale_next_action.py --compare-generated --daily appends ONE hand-vs-generated
# Next action sample per UTC day to the C6 ledger (the 7-day hand-row-drop
# criteria). Every pass asks; --daily makes all but the first of the day a cheap
# tail read. Read-only on the view; a failure is logged, never fatal to the hub.
C6_SAMPLER="${VIEW}/scripts/handoffs/stale_next_action.py"
if [[ "${HUB_C6_SAMPLE:-1}" == "1" && -n "${PY}" && -f "${C6_SAMPLER}" && "${deferred}" == "0" ]]; then
  c6rc=0
  (cd "${VIEW}" && nice -n 19 "${PY}" "${C6_SAMPLER}" --compare-generated --daily --quiet \
      ${HUB_C6_LEDGER:+--ledger "${HUB_C6_LEDGER}"} >/dev/null 2>>"${LOG_FILE:-/dev/stderr}") || c6rc=$?
  # exit 1 = criteria not yet met (normal until 7 passing days); anything else is a sampler failure
  if [[ "${c6rc}" != "0" && "${c6rc}" != "1" ]]; then log "WARN: C6 sample failed rc=${c6rc}"; fi
fi

[[ "${gated}" == "yes" && -z "${regen_reason}" ]] && regen="no(gated)"
[[ "${deferred}" == "1" ]] && regen="no(quiet-host-deferred)"
log "refresh view=${VIEW} head=${moved} regen=${regen} rc=${rc}"
if [[ "${rc}" == "0" ]]; then
  regenerated=0; [[ -n "${regen_reason}" && "${deferred}" == "0" ]] && regenerated=1
  report_status true done "" "${regenerated}"
else
  report_status false regen "artifact regeneration failed; see ${LOG_FILE:-stderr}" 0
fi
exit "${rc}"
