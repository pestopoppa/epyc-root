#!/usr/bin/env python3
"""submit_wait.py - the row owner loop as ONE blocking command (publish -> prove queued -> wait -> verdict -> file).

    submit_wait.py <spec.json>      [--flags DIR] [--timeout S] [--poll-s N] [--no-file] [--tick --lane DIR] [--no-reclaim]
    submit_wait.py --attach <row-id> [--flags DIR] [--timeout S] [--poll-s N] [--no-file] [--tick --lane DIR] [--no-reclaim]

Replaces the hand-run loop of `.claude/skills/row-owner-loop/` steps 2-4 (publish, prove queued, watch, triage, file) with
zero LLM turns in between. stdout carries EXACTLY ONE line: the final JSON record. Progress goes to stderr, one line per
state change. Python stdlib only. Writes nothing of its own into the flags dir except the owner-watch heartbeat
(<flags>/state/owner-watch/<owner>.hb, owner_watch.py) touched once per poll, because this process IS the owner watcher.

REUSED, NEVER REIMPLEMENTED
  publish     publish_row.py <spec> --flags DIR as a subprocess (override: env SUBMIT_WAIT_PUBLISH_CMD, shlex-split; the
              spec path and `--flags DIR` are appended).
  end record  churn/filing.py load_end / withdrawn_no_run / smoke_complete_end (capcut + auto-requeue are NOT ends).
  requeue     rowflow.autorequeue_decision (requeue -> keep waiting; stop-parked -> parked; suspect -> held, judgment).
  park/stop   rowflow.status() for a PASSed row (precond park, MAX_FAILS arming park, STOP file, launcher missing).
  verdict     churn/file_result.py (the only sanctioned FILED writer: machine decision_rule, no-result -> no-claim rule,
              resumable partial, declared-nonpass coercion). `--no-file` runs it with --dry-run --no-reclaim.
              Prose rule (file_result exit 4): research autokernel.loop.gate_eval (as runend.py --gate-eval); a
              policy_decided verdict is filed through file_result.py --verdict-json, anything else -> needs_judgment.
  smoke RESULT  dryrun/<id>/SMOKE-RESULT.json mapped with row-owner-loop runend.map_verdict (the smoke decided the row).
  override filer: env SUBMIT_WAIT_FILE_CMD (shlex-split; row id + flags are appended), for tests.

TERMINAL STATES (state -> detecting file / condition; checked in this order every poll)
  publish-refused   publish_row.py exit 2 / a `REFUSED:` line (lint, rehearsal, preflight, holds; nothing published)
  publish-error     publish_row.py any other non-zero exit, or a timeout of the publish subprocess
  not-queued        publish exit 0 but within the grace no proof: ready/<id>.json, dryrun/<id>/SMOKE-QUEUED.json,
                    dryrun/<id>/GPU-SMOKE-QUEUED.json or any record below
  withdrawn         grants/<id>.ended + (ready/.withdrawn/<id>.json or dryrun/<id>/.withdrawn/), no .complete
  ended-ok          grants/<id>.complete, or grants/<id>.ended `rc=0` (or the smoke-complete dryrun/<id>/ended)
  ended-failed      grants/<id>.ended with rc != 0 that filing.load_end accepts as an end
  parked            .ended that rowflow.autorequeue_decision calls `stop-parked` (resumable owner STOP), or a PASSed
                    row rowflow.status() calls `parked` (precond rc=12 refusal / >= MAX_FAILS arming failures)
  stopped           rowflow.status() `stopped`: the row's STOP file exists (never granted until it is removed)
  keeper-failed     rowflow.status() `failed` for a PASSed row (e.g. launcher file missing): never granted
  held-suspect      .ended that rowflow.autorequeue_decision calls `suspect` (keeper holds it, files nothing)
  smoke-result      dryrun/<id>/SMOKE-RESULT.json: the smoke wrote complete:true + a terminal verdict (the row's result)
  smoke-fail        newest dry-run record is dryrun/<id>/FAIL-N.json (not an arm/launch FAIL): the row is unpublished
  smoke-dropped     newest record is dryrun/<id>/QUEUED-DROPPED-N.json (queued smoke ended with no FAIL record)
  filed             filing-done/<id>.FILED exists with no end record (filed by receipt / elsewhere)
  absent            --attach: no trace of the row at all; submit: a queued row with no trace for ABSENT_POLLS polls
  timeout           this tool's --timeout elapsed; the row is still live (state_at_timeout says where)
  interrupted       SIGINT / SIGTERM to this tool; the row is untouched
WAIT (non-terminal) states: smoke-queued, smoke-running, ready, armed, running (grants/<id>.grant), withdraw-pending,
requeue-pending (capcut / auto-requeue under the same id), published.
In submit mode only records written at/after the publish (mtime >= t0 - 2 s) count, so an old FAIL of the same id is
never mistaken for this attempt's result. --attach counts everything.

EXIT CODES (one per outcome class)
  0  ended-ok, verdict decided by a predeclared rule, filed (or would be, under --no-file)
  5  ended-failed (run rc != 0), verdict decided (usually WITHDRAWN/SUPERSEDED by the no-result rule), filed
  3  needs judgment: run ended but no predeclared rule decided; `judgment_input` lists the files to read
  4  filing failed or refused (file_result.py exit 2/5/6/other) - verdict may still be decided
  10 publish-refused
  11 publish-error / not-queued
  20 smoke-fail / smoke-dropped (fix the job and republish; `fix_task` in the record)
  21 withdrawn (before or instead of a run; filed WITHDRAWN-NO-RUN / SUPERSEDED unless --no-file)
  22 parked / stopped / keeper-failed / held-suspect (the keeper will not run or file it without owner action)
  23 smoke-result decided but not filed (file_result.py needs a grants/<id>.ended the smoke path never writes)
  24 filed elsewhere (filing-done/<id>.FILED without an end record)
  30 timeout          31 interrupted          2 usage / absent row          1 internal error
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CHURN = os.path.join(os.path.dirname(HERE), "churn")
RUNEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), ".claude", "skills", "row-owner-loop",
                          "scripts")
for _p in (HERE, CHURN):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import filing  # noqa: E402  (THE end-record / manifest readers)
import owner_watch  # noqa: E402
import smoke_verdict  # noqa: E402

KERNEL_RND = os.environ.get("AK_RESEARCH_KERNEL_RND", "/mnt/raid0/llm/epyc-inference-research/scripts/kernel_rnd")
FRESH_SLACK_S = 2.0
QUEUE_GRACE_S = 10.0
ABSENT_POLLS = 3   # submit mode: a queued row with no trace for this many consecutive polls is `absent` (terminal)
MAX_FAILS = 3   # mirrors rowflow.MAX_FAILS; used only when rowflow cannot be imported
ARM_FAIL_KINDS = ("arm", "launch")

EXIT = {"ended-ok": 0, "ended-failed": 5, "needs-judgment": 3, "file-failed": 4, "publish-refused": 10,
        "publish-error": 11, "not-queued": 11, "smoke-fail": 20, "smoke-dropped": 20, "withdrawn": 21, "parked": 22,
        "stopped": 22, "keeper-failed": 22, "held-suspect": 22, "smoke-result-unfiled": 23, "filed": 24,
        "timeout": 30, "interrupted": 31, "absent": 2, "usage": 2, "internal": 1}
TERMINAL = {"publish-refused", "publish-error", "not-queued", "withdrawn", "ended-ok", "ended-failed", "parked", "stopped",
            "keeper-failed", "held-suspect", "smoke-result", "smoke-fail", "smoke-dropped", "filed", "absent"}


def log(msg):
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} submit_wait {msg}", file=sys.stderr, flush=True)


def load_json(path):
    try:
        with open(path) as f:
            v = json.load(f)
        return v if isinstance(v, dict) else None
    except (OSError, ValueError):
        return None


def mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


def _rowflow():
    """rowflow module or None (it is optional: every caller has a file-level fallback)."""
    try:
        import rowflow  # noqa: PLC0415
        return rowflow
    except Exception:  # noqa: BLE001
        return None


# Injectable for tests: (flags, rid) -> dict with at least "state"/"reason", or None.
def rowflow_status(flags, rid):
    rf = _rowflow()
    if rf is None:
        return None
    try:
        return rf.status(flags, rid)
    except Exception as e:  # noqa: BLE001
        log(f"rowflow.status({rid}) failed: {type(e).__name__}: {e}")
        return None


# Injectable for tests: (flags, rid) -> (kind, why) as rowflow.autorequeue_decision, or (None, "").
def autorequeue_decision(flags, rid):
    rf = _rowflow()
    if rf is None:
        return None, ""
    try:
        return rf.autorequeue_decision(flags, rid)
    except Exception as e:  # noqa: BLE001
        log(f"rowflow.autorequeue_decision({rid}) failed: {type(e).__name__}: {e}")
        return None, ""


def _pid_alive(pid):
    try:
        return os.path.exists(f"/proc/{int(pid)}") and "zombie" not in open(f"/proc/{int(pid)}/status").read().lower()
    except (OSError, ValueError, TypeError):
        return False


def manifest_of(flags, rid):
    """(path, manifest) from ready/ (filing.load_manifest), else the unpublished copy, else a queued marker's spec."""
    p, m = filing.load_manifest(flags, rid)
    if m:
        return p, m
    dd = os.path.join(flags, "dryrun", rid)
    up = os.path.join(dd, "unpublished.json")
    m = load_json(up)
    if m:
        return up, m
    for n in ("SMOKE-QUEUED.json", "GPU-SMOKE-QUEUED.json"):
        q = load_json(os.path.join(dd, n))
        if q and isinstance(q.get("spec"), dict):
            return os.path.join(dd, n), q["spec"]
    return None, None


def is_arm_fail(rec):
    return (rec or {}).get("kind") in ARM_FAIL_KINDS or str((rec or {}).get("reason", "")).startswith(
        "poller did not log 'launcher up pid='")


# ---------------------------------------------------------------- the classifier (pure read of the flags dir)
def classify(flags, rid, t0=None):
    """-> dict(state, reason, terminal, **evidence). Read-only. t0 (epoch) = only records at/after t0 count."""
    G = os.path.join(flags, "grants")
    dd = os.path.join(flags, "dryrun", rid)

    def fresh(p):
        t = mtime(p)
        return t is not None and (t0 is None or t >= t0 - FRESH_SLACK_S)

    filed_p = filing.filed_path(flags, rid)
    ended_p, complete_p = os.path.join(G, rid + ".ended"), os.path.join(G, rid + ".complete")
    sc_end = filing.smoke_complete_end(flags, rid)
    has_end = any(fresh(p) for p in (ended_p, complete_p)) or bool(sc_end and fresh(sc_end))
    if has_end:
        if not os.path.exists(complete_p) and (
                filing.withdrawn_no_run(flags, rid)
                or os.path.exists(os.path.join(flags, "ready", ".withdrawn", rid + ".json"))
                or os.path.isdir(os.path.join(dd, ".withdrawn"))):
            line = filing._head1(ended_p)
            return dict(state="withdrawn", terminal=True, reason=f"withdrawn: {line}", end_record=ended_p, end_line=line)
        ep, rc, line = filing.load_end(flags, rid)
        if ep is None:   # capcut or auto-requeue under the same id: NOT an end, unless the keeper parks/holds it
            kind, why = autorequeue_decision(flags, rid)
            line = filing._head1(ended_p)
            if kind == "stop-parked":
                return dict(state="parked", terminal=True, reason=f"stop-parked: {why}", end_record=ended_p, end_line=line)
            if kind == "suspect":
                return dict(state="held-suspect", terminal=True, reason=f"keeper holds a suspect end: {why}",
                            end_record=ended_p, end_line=line)
            return dict(state="requeue-pending", terminal=False, reason=f"{kind or 'capcut'}: {why or line}")
        st = "ended-ok" if (ep.endswith(".complete") or rc == 0) else "ended-failed"
        return dict(state=st, terminal=True, reason=line or os.path.basename(ep), end_record=ep, end_line=line, rc=rc)
    if os.path.exists(filed_p) and (t0 is None or fresh(filed_p)):
        return dict(state="filed", terminal=True, reason=filing._head1(filed_p))
    sr_p = os.path.join(dd, "SMOKE-RESULT.json")
    if fresh(sr_p):
        sr = load_json(sr_p) or {}
        return dict(state="smoke-result", terminal=True, reason=f"smoke RESULT {sr.get('verdict')}", smoke_result=sr_p,
                    smoke_verdict=sr.get("verdict"), result_path=sr.get("result_path"))
    if os.path.exists(os.path.join(flags, "ready", ".withdrawn", rid + ".pending.json")):
        return dict(state="withdraw-pending", terminal=False, reason="withdrawal pending (keeper finishes it)")
    if os.path.exists(os.path.join(G, rid + ".grant")):
        return dict(state="running", terminal=False, reason="grants/<id>.grant open")
    # dry-run records: the newest one decides (arm/launch FAILs are counted against the PASS instead)
    recs = []
    for n in ("SMOKE-QUEUED.json", "GPU-SMOKE-QUEUED.json"):
        p = os.path.join(dd, n)
        if os.path.exists(p):
            recs.append(("queued", p))
    arm_fails = []
    for p in sorted(glob.glob(os.path.join(dd, "FAIL-*.json"))):
        if is_arm_fail(load_json(p)):
            arm_fails.append(p)
        else:
            recs.append(("fail", p))
    for p in glob.glob(os.path.join(dd, "QUEUED-DROPPED-*.json")):
        recs.append(("dropped", p))
    pp = os.path.join(dd, "PASS.json")
    if os.path.exists(pp):
        recs.append(("pass", pp))
    recs = [(k, p) for k, p in recs if k == "queued" or fresh(p)]
    if recs:
        kind, p = max(recs, key=lambda kp: (mtime(kp[1]) or 0, kp[0] != "queued"))
        if kind == "queued":
            running = any(_pid_alive((load_json(os.path.join(dd, n)) or {}).get("pid"))
                          for n in ("RUNNING.json", "SMOKE-PLACED.json"))
            return dict(state="smoke-running" if running else "smoke-queued", terminal=False, reason=os.path.basename(p),
                        marker=p, marker_age_s=int(time.time() - (mtime(p) or time.time())))
        if kind == "fail":
            r = load_json(p) or {}
            return dict(state="smoke-fail", terminal=True, reason=str(r.get("reason") or "")[:300], fail_file=p,
                        fix_task=r.get("fix_task"))
        if kind == "dropped":
            r = load_json(p) or {}
            return dict(state="smoke-dropped", terminal=True, reason=str(r.get("reason") or "")[:300], fail_file=p,
                        fix_task=r.get("fix_task"))
        # PASS: the row is ready; the keeper's own status() decides park/stop, with a file-level fallback
        st = rowflow_status(flags, rid) if os.path.exists(os.path.join(flags, "ready", rid + ".json")) else None
        s = (st or {}).get("state")
        if s in ("parked", "stopped"):
            return dict(state=s, terminal=True, reason=str(st.get("reason") or "")[:300], fail_file=st.get("fail_file"),
                        fix_task=st.get("fix_task") or st.get("fix"))
        if s == "failed":
            return dict(state="keeper-failed", terminal=True, reason=str(st.get("reason") or "")[:300],
                        fix_task=st.get("fix_task"))
        if st is None:
            pt = mtime(pp) or 0
            after = [load_json(f) or {} for f in arm_fails if (mtime(f) or 0) >= pt]
            if any("refuse rc=12: not ready: precond-cmd failed" in str(a.get("reason", "")) for a in after) \
                    or len(after) >= MAX_FAILS:
                return dict(state="parked", terminal=True, reason=f"{len(after)} arming/launch failure(s) since PASS "
                                                                  f"(file-level fallback; rowflow not importable)")
        if s == "armed" or (st is None and os.path.exists(os.path.join(dd, "ARMED.json"))):
            return dict(state="armed", terminal=False, reason=str((st or {}).get("reason") or "ARMED.json"))
        return dict(state="ready", terminal=False, reason=str((st or {}).get("reason") or "dry run PASSed; waiting for a grant"))
    if os.path.exists(os.path.join(flags, "ready", rid + ".json")):
        return dict(state="published", terminal=False, reason="ready/<id>.json present")
    if os.path.exists(os.path.join(dd, "unpublished.json")):
        return dict(state="absent", terminal=False, reason="only dryrun/<id>/unpublished.json: no queue marker, no record")
    return dict(state="absent", terminal=False, reason="no ready/, dryrun/, grants/ or filing-done/ record")


def queued_proof(flags, rid, t0):
    """The on-disk proof the row entered the pipeline (row-owner-loop step 2): a path, or None."""
    dd = os.path.join(flags, "dryrun", rid)
    for p in (os.path.join(flags, "ready", rid + ".json"), os.path.join(dd, "SMOKE-QUEUED.json"),
              os.path.join(dd, "GPU-SMOKE-QUEUED.json")):
        if os.path.exists(p):
            return p
    c = classify(flags, rid, t0)
    return c.get("end_record") or c.get("smoke_result") or c.get("fail_file") or (
        c["state"] if c["state"] not in ("absent", "published") else None)


# ---------------------------------------------------------------- publish
def publish_cmd(spec, flags):
    env = os.environ.get("SUBMIT_WAIT_PUBLISH_CMD")
    base = shlex.split(env) if env else [sys.executable, os.path.join(HERE, "publish_row.py")]
    return base + [spec, "--flags", flags]


def publish(spec, flags, timeout_s=1800):
    """-> (state|None, reason, stdout). None = published (rc 0)."""
    cmd = publish_cmd(spec, flags)
    log(f"publish: {' '.join(shlex.quote(c) for c in cmd)}")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return "publish-error", f"publish subprocess exceeded {timeout_s} s", ""
    except OSError as e:
        return "publish-error", f"publish could not start: {e}", ""
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        log(f"publish| {line[:300]}")
    refused = next((ln for ln in out.splitlines() if ln.startswith("REFUSED")), "")
    if r.returncode == 2 or refused:
        return "publish-refused", (refused or f"publish exit {r.returncode}")[:600], out
    if r.returncode != 0:
        tail = " | ".join(out.strip().splitlines()[-3:])
        return "publish-error", f"publish exit {r.returncode}: {tail}"[:600], out
    return None, "", out


# ---------------------------------------------------------------- verdict + filing (file_result.py does the deciding)
def file_cmd(rid, flags):
    env = os.environ.get("SUBMIT_WAIT_FILE_CMD")
    base = shlex.split(env) if env else [sys.executable, os.path.join(CHURN, "file_result.py")]
    return base + [rid, "--flags", flags]


def run_filer(rid, flags, extra=(), timeout_s=600):
    cmd = file_cmd(rid, flags) + list(extra)
    log(f"file: {' '.join(shlex.quote(c) for c in cmd)}")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
    except (subprocess.TimeoutExpired, OSError) as e:
        return 99, f"filer did not complete: {type(e).__name__}: {e}"
    out = (r.stdout or "") + (r.stderr or "")
    for line in out.splitlines():
        log(f"file| {line[:300]}")
    return r.returncode, out


def parse_filer_verdict(rid, out):
    """The verdict word file_result.py printed (FILED <id>: <v> / WOULD-FILE <id>: <v> / NOOP), else None."""
    m = re.search(rf"^(?:WOULD-FILE|FILED) {re.escape(rid)}: (\S+)", out, re.M)
    return m.group(1) if m else None


def filed_record(flags, rid):
    return load_json(os.path.join(flags, "filing-done", rid + ".verdict.json"))


def result_json_path(m):
    """The RESULT gate_eval reads: the keeper's complete_result, else a literal .json result_path, else <wd>/out/RESULT.json."""
    cr = smoke_verdict.complete_result(m or {})
    if cr:
        return cr["path"], True
    rp = str((m or {}).get("result_path") or "")
    if rp.endswith(".json") and not glob.has_magic(rp) and os.path.isfile(rp):
        return rp, False
    for root in ((m or {}).get("workdir"), (m or {}).get("scratch_root")):
        if root and os.path.isfile(os.path.join(str(root), "out", "RESULT.json")):
            return os.path.join(str(root), "out", "RESULT.json"), False
    return None, False


# Injectable for tests: (flags, rid, manifest) -> gate_eval dict or None.
def gate_eval(flags, rid, m):
    """research autokernel.loop.gate_eval exactly as runend.gate_eval_draft builds it, but against THIS flags dir."""
    res, complete = result_json_path(m)
    if not res or not os.path.isdir(KERNEL_RND):
        return None
    cmd = [sys.executable, "-m", "autokernel.loop.gate_eval", res, "--row", rid]
    ep, _rc, _line = filing.load_end(flags, rid)
    if ep and not complete:
        cmd += ["--ended", ep]
    succ = None if complete else filing.no_result_successor(flags, rid)
    if succ:
        cmd += ["--successor", succ]
    try:
        r = subprocess.run(cmd, cwd=KERNEL_RND, capture_output=True, text=True, timeout=120)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return None


def _write_tmp_json(name, obj):
    d = os.path.join(tempfile.gettempdir(), "submit-wait")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p + ".tmp", "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(p + ".tmp", p)
    return p


def judgment_files(flags, rid, m, mp, extra=()):
    dd = os.path.join(flags, "dryrun", rid)
    ep, _rc, _l = filing.load_end(flags, rid)
    res, _c = result_json_path(m)
    cands = [mp, ep, res or (m or {}).get("result_path"), os.path.join(dd, "launcher.out"), *extra]
    return [p for p in dict.fromkeys(cands) if p and (glob.has_magic(str(p)) or os.path.exists(str(p)))]


def decide_and_file(flags, rid, no_file=False, tick=False, lane=None, no_reclaim=False):
    """Run the existing filer on an ended row. -> dict(verdict, filed, filed_by, result_path, needs_judgment, ...)."""
    mp, m = filing.load_manifest(flags, rid)
    out = {"verdict": None, "filed": False, "filed_by": None, "needs_judgment": False, "judgment_input": None,
           "result_path": (m or {}).get("result_path"), "rule": (m or {}).get("decision_rule"), "file_outcome": None}
    rec = filed_record(flags, rid) if filing.is_filed(flags, rid) else None
    if rec is not None or filing.is_filed(flags, rid):   # auto_file.py (filing_watch) or another filer got there first
        rec = rec or {}
        out.update(verdict=rec.get("row_verdict"), filed=True, filed_by=rec.get("filed_by") or "unknown",
                   result_path=rec.get("native_result_path") or rec.get("result_path") or out["result_path"],
                   file_outcome="already-filed")
        return out
    base = ["--no-reclaim"] if no_reclaim else []
    # 1. dry run: what the predeclared rules decide, without writing anything
    rc, txt = run_filer(rid, flags, ["--dry-run", "--no-reclaim"])
    v = parse_filer_verdict(rid, txt)
    agent = None
    if rc == 4:   # NEEDS-AGENT-VERDICT: prose rule. The deterministic gate evaluator is the only other rule we have.
        g = gate_eval(flags, rid, m)
        draft = None
        if g:
            draft = {"verdict": g.get("filed_verdict"), "answer": g.get("verdict"), "superseded_by": g.get("successor"),
                     "rationale": f"gate_eval {g.get('gate_id')} ({g.get('verdict')}): {g.get('rationale')}",
                     "policy_decided": bool(g.get("policy_decided")), "gate_eval": g,
                     "filed_by": "submit_wait gate_eval (policy-decided, 0 LLM turns)"}
        if not (draft and draft["policy_decided"] and draft["verdict"]):
            dp = _write_tmp_json(f"{rid}.verdict-draft.json", draft or {
                "verdict": None, "rule": out["rule"], "note": "gate_eval unavailable or not applicable"})
            out.update(needs_judgment=True, verdict=(draft or {}).get("verdict"), file_outcome="needs-agent-verdict",
                       judgment_input={"rule": out["rule"], "files": judgment_files(flags, rid, m, mp, [dp]),
                                       "draft": dp, "file_with": f"python3 {os.path.join(CHURN, 'file_result.py')} {rid} "
                                                                f"--flags {flags} --verdict-json <verdict.json>"})
            return out
        agent, v = draft, draft["verdict"]
    elif rc != 0:
        out.update(file_outcome=f"filer-dry-run-exit-{rc}", file_error=txt.strip().splitlines()[-1:] or [""])
        return out
    out["verdict"] = v
    if no_file:
        out["file_outcome"] = "not-filed (--no-file)"
        return out
    # 2. file for real (optionally with a tick_text so file_result ticks the box through its own done-when gate)
    extra = list(base)
    if tick and v in ("pass", "fail", "inconclusive"):
        agent = dict(agent or {"verdict": v, "rationale": f"predeclared rule decided {v} (file_result dry run)"},
                     tick_text=f"row {rid} filed {v} by submit_wait.py")
        extra += ["--lane", lane or os.getcwd()]
    if agent:
        extra += ["--verdict-json", _write_tmp_json(f"{rid}.verdict.json", agent)]
    rc, txt = run_filer(rid, flags, extra)
    rec = filed_record(flags, rid)
    if rc == 0 and filing.is_filed(flags, rid):
        rec = rec or {}
        out.update(filed=True, verdict=rec.get("row_verdict") or parse_filer_verdict(rid, txt) or v,
                   filed_by=rec.get("filed_by"), file_outcome="filed",
                   result_path=rec.get("native_result_path") or rec.get("result_path") or out["result_path"],
                   ticked=bool(re.search(r"^TICKED ", txt, re.M)), tick_refused="TICK-REFUSED" in txt)
        sug = re.search(r"^SUGGESTED-TICK (.*)$", txt, re.M)
        if sug:
            out["suggested_tick"] = sug.group(1)
    else:
        out.update(file_outcome=f"filer-exit-{rc}", file_error=(txt.strip().splitlines() or [""])[-1][:300])
    return out


def smoke_result_verdict(sr_path):
    """runend.map_verdict over the SMOKE-RESULT verdict (+ the RESULT's polar token)."""
    sr = load_json(sr_path) or {}
    native, polar = str(sr.get("verdict") or ""), None
    res = load_json(str(sr.get("result_path") or "")) or {}
    if "polar" in res:
        polar = res.get("polar")
    try:
        if RUNEND_DIR not in sys.path:
            sys.path.insert(0, RUNEND_DIR)
        import runend  # noqa: PLC0415
        return runend.map_verdict(native, {}, polar), native
    except Exception:  # noqa: BLE001
        return None, native


# ---------------------------------------------------------------- main loop
class Interrupted(Exception):
    pass


def _on_signal(signum, _frame):
    raise Interrupted(signal.Signals(signum).name)


def touch_heartbeat(flags, owner):
    if not owner:
        return
    try:
        d = owner_watch.hb_dir(flags)
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, owner + ".hb")
        with open(p, "a"):
            pass
        os.utime(p, None)
    except OSError:
        pass


def wait_terminal(flags, rid, t0, timeout_s, poll_s, owner, sleep=time.sleep, clock=time.time):
    start, last, absent_n = clock(), None, 0
    while True:
        touch_heartbeat(flags, owner)
        c = classify(flags, rid, t0)
        if c["state"] != last:
            log(f"{rid}: {c['state']} - {str(c.get('reason'))[:200]}")
            last = c["state"]
        absent_n = absent_n + 1 if c["state"] == "absent" else 0
        if c["terminal"] or (c["state"] == "absent" and (t0 is None or absent_n >= ABSENT_POLLS)):
            if c["state"] == "absent" and t0 is not None:
                c = dict(c, reason=f"row vanished after it was queued ({ABSENT_POLLS} polls): {c['reason']}")
            return c
        if timeout_s is not None and clock() - start >= timeout_s:
            return dict(state="timeout", terminal=True, reason=f"--timeout {timeout_s:g} s elapsed while {c['state']}",
                        state_at_timeout=c["state"])
        sleep(poll_s)


def merge_judge(rec, flags, file=False, **kw):
    """--judge: when the outcome is needs_judgment, let judge_row.py (a small model + deterministic guards) try it.
    Merges the result under rec["judge"]. A filed decision clears needs_judgment and restores the state's exit code;
    anything else leaves the record (and exit 3) exactly as it was. Never raises."""
    if not rec.get("needs_judgment") or not isinstance(rec.get("judgment_input"), dict):
        return rec
    try:
        import judge_row  # noqa: PLC0415
        res, _code = judge_row.judge(rec["judgment_input"], rec.get("row_id"), state=rec.get("state"), flags=flags,
                                     file=file, **kw)
    except Exception as e:  # noqa: BLE001
        res = {"decided": False, "escalate": True, "reason": f"judge_row failed: {type(e).__name__}: {e}"}
    rec["judge"] = res
    if res.get("filed"):
        rec.update(needs_judgment=False, filed=True, verdict=res.get("verdict"), file_outcome="filed-by-judge",
                   filed_by=f"judge_row:{res.get('model')}", exit_code=EXIT.get(rec.get("state"), EXIT["ended-ok"]))
    return rec


def finish(rec, t_start):
    rec["elapsed_s"] = round(time.time() - t_start, 1)
    for k in ("row_id", "state", "verdict", "result_path", "filed", "reason", "needs_judgment", "judgment_input"):
        rec.setdefault(k, None if k not in ("filed", "needs_judgment") else False)
    print(json.dumps(rec, sort_keys=True, default=str), flush=True)
    return rec["exit_code"]


def run(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog="States and exit codes: see the module docstring (python3 -c 'help(...)' or the file).")
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--attach", metavar="ROW_ID")
    ap.add_argument("--flags", default=filing.DEFAULT_FLAGS)
    ap.add_argument("--timeout", type=float, default=None, help="seconds to wait for a terminal state (default: no limit)")
    ap.add_argument("--poll-s", type=float, default=30.0)
    ap.add_argument("--no-file", action="store_true", help="decide the verdict (file_result --dry-run) but file nothing")
    ap.add_argument("--tick", action="store_true", help="let file_result.py tick the handoff box (its done-when gate applies)")
    ap.add_argument("--lane", help="with --tick: worktree root holding handoffs/ (default: cwd)")
    ap.add_argument("--no-reclaim", action="store_true", help="pass --no-reclaim to file_result.py")
    ap.add_argument("--publish-timeout", type=float, default=1800.0)
    ap.add_argument("--judge", action="store_true",
                    help="on needs_judgment, ask judge_row.py (small model + guards) and merge its result as `judge` (default off)")
    ap.add_argument("--judge-file", action="store_true",
                    help="with --judge: also file a confident, guard-passing verdict (not with --no-file)")
    ap.add_argument("--judge-backend", default="claude-cli")
    ap.add_argument("--judge-model", default=None)
    a = ap.parse_args(argv)
    t_start = time.time()
    rec = {"row_id": None, "flags": a.flags, "mode": "attach" if a.attach else "submit"}
    if bool(a.spec) == bool(a.attach):
        rec.update(state="usage", reason="give exactly one of <spec.json> or --attach <row-id>", exit_code=EXIT["usage"])
        return finish(rec, t_start)
    signal.signal(signal.SIGTERM, _on_signal)
    signal.signal(signal.SIGINT, _on_signal)
    try:
        t0 = None
        if a.spec:
            spec = load_json(a.spec)
            if not spec or not isinstance(spec.get("id"), str) or not spec["id"]:
                rec.update(state="usage", reason=f"{a.spec}: not a JSON object with an id", exit_code=EXIT["usage"])
                return finish(rec, t_start)
            rid, owner = spec["id"], str(spec.get("owner") or "")
            rec["row_id"] = rid
            t0 = time.time()
            st, why, _out = publish(os.path.abspath(a.spec), a.flags, a.publish_timeout)
            if st:
                rec.update(state=st, reason=why, exit_code=EXIT[st])
                return finish(rec, t_start)
            proof, deadline = None, time.time() + QUEUE_GRACE_S
            while proof is None:
                proof = queued_proof(a.flags, rid, t0)
                if proof is None and time.time() >= deadline:
                    break
                if proof is None:
                    time.sleep(1.0)
            if proof is None:
                rec.update(state="not-queued", exit_code=EXIT["not-queued"],
                           reason="publish exited 0 but no ready/<id>.json, *SMOKE-QUEUED.json or end record appeared")
                return finish(rec, t_start)
            rec["queued_proof"] = proof
            log(f"{rid}: queued, proof {proof}")
        else:
            rid = a.attach
            rec["row_id"] = rid
            _mp, m = manifest_of(a.flags, rid)
            owner = str((m or {}).get("owner") or "")
        c = wait_terminal(a.flags, rid, t0, a.timeout, a.poll_s, owner)
    except Interrupted as e:
        rec.update(state="interrupted", reason=f"signal {e}", exit_code=EXIT["interrupted"])
        return finish(rec, t_start)
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    state = c["state"]
    rec.update({k: v for k, v in c.items() if k != "terminal"})
    mp, m = manifest_of(a.flags, rid)
    rec.setdefault("result_path", (m or {}).get("result_path"))
    rec["manifest"] = mp
    if state in ("ended-ok", "ended-failed", "withdrawn"):
        f = decide_and_file(a.flags, rid, a.no_file, a.tick, a.lane, a.no_reclaim)
        rec.update({k: v for k, v in f.items() if v is not None or k in ("verdict",)})
        if f["needs_judgment"]:
            rec["exit_code"] = EXIT["needs-judgment"]
        elif f["file_outcome"] and f["file_outcome"].startswith("filer-"):
            rec["exit_code"] = EXIT["file-failed"]
            rec["reason"] = f"{c.get('reason')}; filing failed: {f.get('file_error')}"
        else:
            rec["exit_code"] = EXIT[state]
    elif state == "smoke-result":
        v, native = smoke_result_verdict(c["smoke_result"])
        rec.update(verdict=v, native_verdict=native, needs_judgment=v is None)
        if v is None:
            rec.update(exit_code=EXIT["needs-judgment"],
                       judgment_input={"files": [p for p in (c["smoke_result"], c.get("result_path"), mp) if p]})
        elif a.no_file:
            rec.update(exit_code=0, file_outcome="not-filed (--no-file)")
        else:
            f = decide_and_file(a.flags, rid, False, a.tick, a.lane, a.no_reclaim) if filing.load_end(a.flags, rid)[0] else None
            if f and f.get("filed"):
                rec.update(filed=True, filed_by=f.get("filed_by"), exit_code=0, file_outcome="filed")
            else:
                rec.update(exit_code=EXIT["smoke-result-unfiled"], file_outcome="unfiled",
                           reason=f"{c.get('reason')}; file_result.py needs grants/{rid}.ended, which the smoke-result path "
                                  f"never writes - file with `file_result.py {rid} --receipt <commit>:<handoff>#<BOX>`")
    elif state == "filed":
        r = filed_record(a.flags, rid) or {}
        rec.update(filed=True, verdict=r.get("row_verdict"), filed_by=r.get("filed_by"), exit_code=EXIT["filed"])
    elif state == "held-suspect":
        rec.update(needs_judgment=True, exit_code=EXIT[state],
                   judgment_input={"files": judgment_files(a.flags, rid, m, mp), "question": c.get("reason")})
    elif state == "absent":
        rec.update(exit_code=EXIT["absent"])
    else:
        rec["exit_code"] = EXIT.get(state, EXIT["internal"])
    if a.judge or a.judge_file:
        merge_judge(rec, a.flags, file=a.judge_file and not a.no_file, backend=a.judge_backend, model=a.judge_model)
    return finish(rec, t_start)


def main(argv=None):
    try:
        return run(argv)
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 - the one-line contract holds even on a bug
        print(json.dumps({"row_id": None, "state": "internal", "verdict": None, "result_path": None, "filed": False,
                          "reason": f"{type(e).__name__}: {e}", "elapsed_s": None, "needs_judgment": False,
                          "judgment_input": None, "exit_code": EXIT["internal"]}), flush=True)
        return EXIT["internal"]


if __name__ == "__main__":
    sys.exit(main())
