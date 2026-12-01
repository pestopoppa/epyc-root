#!/usr/bin/env python3
"""CAF-2 — AI-free wrap-up for a handoff session (churn-pipeline.md, "Churn AI-free mechanization").

    python3 scripts/coordination/churn/wrapup.py --json <file.json> [--lane <dir>] [--flags <dir>] [--dry-run]

Input = the ONE turn-record schema: {slug, state, task_text, ticks: [text], progress_md, paths: [], belief,
[evidence: {verdict, paths, commands: [{cmd, rc}], artifact_class} -- C2: checked against each box's done-when],
message, question, rows_published, trailers?: [lines], verdict?: str | [str per tick]}. Steps (one log line each; the first failure stops with rc 1):
validate -> merge origin/main into the lane -> resolve ticks by TEXT (exactly one open box) -> progress append ->
flip ticks (the ONE suffix `✅ <date> [belief: …|no-belief: …] <verdict>`; while holds.yaml carries the `vidya-belief-quarantine`
hold, `belief` is optional, ignored if given, and the suffix is `✅ <date> <verdict>` -- handoff standard decision 1, written via
flip_checkbox.flip_line — this tool is its only agent-facing writer; `verdict` is REQUIRED when belief is cc / clm_*,
optional (default empty) for a no-belief tick) -> pathspec commit with trailers -> serialized_push.py --repo <lane> (retry while lock-held) -> cherry empty ->
report.json (+wrapped_sha, wrapped_at) -> `WRAPPED <sha>` as the LAST stdout line. --dry-run prints the plan and
writes nothing. Stdlib only.

This is the LIGHT worker persist (operator ruling 2, 2026-11-02): ticks + progress + the worker's own paths, commit,
push, report.json. NO index regeneration, no `index_state.py`, no master rollup, no pruning: the generated index files
are written centrally by scripts/coordination/index_regen.py and are dropped from a worker's pathspec.

Invoked as a script, the work runs in a detached child (own session, log under
<flags>/handoff-sessions/<slug>/wrapup-*.log) that the caller follows; killing the caller
does not kill the wrap-up or orphan the push lock (main_detached).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE))
from flip_checkbox import CheckboxFlipError, _unified_diff, flip_line  # noqa: E402  (shared primitive)
from flip_checkbox import belief_tag as _fc_belief_tag  # noqa: E402
from flip_checkbox import belief_quarantined  # noqa: E402

STATES = ("progress", "ready", "blocked", "failed", "idle", "dropped")
BELIEF_RX = re.compile(r"^(cc|clm_[A-Za-z0-9_-]+|no-belief: \S.*)$")
LANES_DIR = "/mnt/raid0/llm/worktrees/mains"
FLAGS_DEFAULT = "/mnt/raid0/llm/tmp/compute-flags"
PUSH_RETRIES, PUSH_SLEEP_S = 5, 20
PUSH_LOCK_WAIT_S = 900  # serialized_push --wait: queue up to 15 min on the push lock (ws58)
LOCK_WAITS = 3  # extra lock-held rounds if --wait itself timed out
OPEN_BOX_RX = re.compile(r"^\s*- \[ \] ")


class WrapupError(RuntimeError):
    pass


def log(step: str, msg: str) -> None:
    print(f"[wrapup] {step}: {msg}", flush=True)


def _git(lane: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", lane, *args], capture_output=True, text=True, timeout=600)


def _ok(r: subprocess.CompletedProcess, what: str) -> str:
    if r.returncode != 0:
        tail = (r.stderr or r.stdout).strip().splitlines()
        raise WrapupError(f"{what} failed: {tail[-1] if tail else 'rc %d' % r.returncode}")
    return r.stdout


def _now() -> _dt.datetime:
    return _dt.datetime.now(_dt.timezone.utc)


# ---------------------------------------------------------------- 1. validate
def validate(rec: dict) -> None:
    quarantined = belief_quarantined()  # vidya-belief-quarantine hold: belief optional, never written
    for k in ("slug", "state", "task_text", "ticks", "progress_md", "paths", "belief", "message"):
        if k not in rec and not (k == "belief" and quarantined):
            raise WrapupError(f"missing key {k!r}")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", str(rec["slug"])):
        raise WrapupError(f"bad slug {rec['slug']!r}")
    if rec["state"] not in STATES:
        raise WrapupError(f"bad state {rec['state']!r}; expected one of {'|'.join(STATES)}")
    if quarantined:
        if rec.get("belief") is not None and not isinstance(rec["belief"], str):
            raise WrapupError("belief, when given, must be a string (ignored while vidya-belief-quarantine is held)")
    elif not isinstance(rec["belief"], str) or not BELIEF_RX.match(rec["belief"]):
        raise WrapupError(f"bad belief {rec['belief']!r}; expected cc | clm_<id> | 'no-belief: <reason>'")
    if not isinstance(rec["ticks"], list) or not all(isinstance(t, str) and t.strip() for t in rec["ticks"]):
        raise WrapupError("ticks must be a list of non-empty strings")
    v = rec.get("verdict")
    if v is not None and not (isinstance(v, str) or (isinstance(v, list) and len(v) == len(rec["ticks"])
                                                       and all(isinstance(x, str) for x in v))):
        raise WrapupError("verdict must be a string or a list with one string per tick")
    if rec["ticks"] and not quarantined and not rec["belief"].startswith("no-belief:") and not all(x.strip() for x in tick_verdicts(rec)):
        raise WrapupError(f"result tick (belief {rec['belief']!r}) needs a `verdict` for every tick "
                          f"(handoff standard decision 1: `✅ date [belief] verdict`)")
    if rec.get("evidence") is not None and not isinstance(rec["evidence"], (dict, list)):
        raise WrapupError("`evidence` must be an object {verdict, paths, commands:[{cmd, rc}], artifact_class} "
                          "or a list of them (one per tick)")
    if not isinstance(rec["paths"], list) or not all(isinstance(p, str) and p and not p.startswith("/") for p in rec["paths"]):
        raise WrapupError("paths must be lane-relative strings")
    if not str(rec["message"]).strip():
        raise WrapupError("empty commit message")
    if not str(rec.get("box") or "").strip():
        log("validate", "WARNING: no `box` - every turn names the box id it advances (ws58)")
    if not isinstance(rec.get("trailers", []), list):
        raise WrapupError("trailers must be a list of lines")


# ------------------------------------------------------------------- 2. merge
#: Generated by scripts/handoffs/index_state.py and written ONLY by index_regen.py (ruling 3, 2026-11-02). A worker
#: never commits them; a merge conflict confined to them takes origin's version.
GENERATED = ("handoffs/active/.index-state.json", "handoffs/active/.index-graph.json",
             "handoffs/active/master-handoff-index.md")


def merge_main(lane: str) -> str:
    if not os.path.isdir(lane) or _git(lane, "rev-parse", "--is-inside-work-tree").returncode != 0:
        raise WrapupError(f"lane {lane} is not a git worktree")
    _ok(_git(lane, "fetch", "-q", "origin"), "fetch")
    if _git(lane, "merge", "-q", "--ff-only", "origin/main").returncode == 0:
        return "fast-forwarded"
    r = _git(lane, "merge", "--no-edit", "origin/main")
    if r.returncode != 0:
        unmerged = _git(lane, "diff", "--name-only", "--diff-filter=U").stdout.split()
        if unmerged and all(f in GENERATED for f in unmerged):
            _ok(_git(lane, "checkout", "--theirs", "--", *unmerged), "checkout --theirs")
            _ok(_git(lane, "add", "--", *unmerged), "git add")
            _ok(_git(lane, "commit", "-q", "--no-edit"), "merge commit")
            return f"merged (generated conflicts took origin: {', '.join(unmerged)})"
        _git(lane, "merge", "--abort")
        raise WrapupError(f"merge conflict with origin/main: {(r.stdout + r.stderr).strip().splitlines()[-1]}")
    return "merged"


# ------------------------------------------------------------------- 4. ticks
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def resolve_ticks(lane: str, ticks: list[str], extra_md: list[str]) -> list[tuple[str, int, str]]:
    """Each tick text must match EXACTLY ONE open `- [ ]` line across handoffs/**/*.md (+ listed .md paths)."""
    files = sorted({os.path.join(dp, f) for sub in ("handoffs/active", "handoffs/blocked")
                    for dp, _, fs in os.walk(os.path.join(lane, sub)) for f in fs if f.endswith(".md")}
                   | {os.path.join(lane, p) for p in extra_md if p.endswith(".md") and os.path.isfile(os.path.join(lane, p))})
    boxes = [(f, i, ln) for f in files for i, ln in enumerate(open(f, encoding="utf-8").read().splitlines())
             if OPEN_BOX_RX.match(ln)]
    out = []
    for t in ticks:
        hits = [b for b in boxes if _norm(t) in _norm(b[2])]
        if len(hits) != 1:
            where = "; ".join(f"{os.path.relpath(h[0], lane)}:{h[1] + 1}" for h in hits[:5])
            raise CheckboxFlipError(f"tick {t!r} matches {len(hits)} open boxes (need exactly 1){': ' + where if where else ''}")
        out.append(hits[0])
    return out


def tick_evidence(rec: dict, n: int) -> dict:
    """The evidence a tick is judged on (C2): rec['evidence'] (dict, or list per tick) merged with the tick's verdict and
    the record's paths. Schema: {verdict, paths: [repo-relative], commands: [{cmd, rc}], artifact_class}."""
    ev = rec.get("evidence") or {}
    if isinstance(ev, list):
        ev = ev[n] if n < len(ev) and isinstance(ev[n], dict) else {}
    out = dict(ev)
    out.setdefault("verdict", tick_verdicts(rec)[n] if n < len(tick_verdicts(rec)) else "")
    out["paths"] = list(out.get("paths") or []) + [p for p in rec.get("paths") or [] if p not in (out.get("paths") or [])]
    return out


def check_done_when(lane: str, hits: list[tuple[str, int, str]], rec: dict) -> list[dict]:
    """C2 / AK audit B13: each ticked box's `· done when:` is checked against the tick's evidence (done_when.check).
    `fail` REFUSES the whole wrap-up naming the box and the reason; `unchecked` (free text, or a command the record
    did not report running) proceeds and is recorded in report.json as done_when: unchecked."""
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [os.path.join(os.path.dirname(os.path.dirname(here)), "handoffs"),   # repo: scripts/handoffs
             os.path.join(os.path.dirname(here), "handoffs")]                    # deployed: bin/handoffs
    sys.path[:0] = cands
    try:
        import done_when as _dw
    finally:
        del sys.path[:len(cands)]
    out = []
    for n, (f, i, line) in enumerate(hits):
        lines = open(f, encoding="utf-8").read().split("\n")
        res, why, text = _dw.check_box(lines, i, tick_evidence(rec, n), lane)
        rel = f"{os.path.relpath(f, lane)}:{i + 1}"
        log("done-when", f"{rel} {res}: {why}")
        if res == "fail":
            raise WrapupError(f"tick refused (done-when not met): {line.strip()[:160]!r} at {rel} — done when: "
                              f"{text!r}; {why}. Put the evidence (paths / verdict / commands rc) in the record.")
        out.append({"box": rel, "result": res, "reason": why})
    return out


def belief_tag(belief: str | None) -> str:
    if belief_quarantined():
        return "no belief tag (vidya-belief-quarantine)"
    return _fc_belief_tag(belief)


VERDICT_MAX = 160


def tick_verdicts(rec: dict) -> list[str]:
    """One verdict per tick: rec['verdict'] (str or list); default empty (review S2: never the commit message)."""
    v = rec.get("verdict")
    if isinstance(v, list):
        return [" ".join(x.split())[:VERDICT_MAX] for x in v]
    return [" ".join(str(v or "").split())[:VERDICT_MAX]] * len(rec.get("ticks") or [])


def apply_ticks(lane: str, hits: list[tuple[str, int, str]], date: str, belief: str,
                verdicts: list[str] | None = None) -> list[str]:
    touched: list[str] = []
    for n, (f, i, _) in enumerate(hits):
        before = open(f, encoding="utf-8").read()
        lines = before.split("\n")
        lines[i] = flip_line(lines[i], date, belief, (verdicts or [""] * len(hits))[n])
        after = "\n".join(lines)
        open(f, "w", encoding="utf-8").write(after)
        rel = os.path.relpath(f, lane)
        log("tick", _unified_diff(before, after, rel).splitlines()[-1])
        touched.append(rel)
    return touched


# ---------------------------------------------------------------- 3. progress
def progress_target(lane: str, slug: str, now: _dt.datetime) -> str:
    return os.path.join("progress", now.strftime("%Y-%m"), f"{now.strftime('%Y-%m-%d')}-handoff-{slug}.md")


def append_progress(lane: str, rel: str, slug: str, task_text: str, body: str, now: _dt.datetime) -> None:
    p = os.path.join(lane, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    head = "" if os.path.exists(p) else f"# {now.strftime('%Y-%m-%d')} — handoff {slug}\n"
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(f"{head}\n## {now.strftime('%H:%MZ')} — {task_text}\n\n{body.rstrip()}\n")


# ------------------------------------------------------- 5/7. external steps (patchable in tests)
def run_push(lane: str, slug: str) -> tuple[int, str]:
    sp = os.path.join(os.path.dirname(_HERE), "serialized_push.py")  # installed next to wrapup (has --wait); lane copy may be stale
    if not os.path.isfile(sp):
        sp = os.path.join(lane, "scripts/coordination/serialized_push.py")
    r = subprocess.run([sys.executable, sp, "--agent",
                        f"handoff-{slug}", "--repo", lane, "--fetch", "--push", "--wait", str(PUSH_LOCK_WAIT_S)],
                       capture_output=True, text=True, timeout=PUSH_LOCK_WAIT_S + 900)
    return r.returncode, r.stdout + r.stderr


def push_with_retry(lane: str, slug: str) -> None:
    """Lock-held waits have their own budget and never consume a rejection retry (ws58: yarn/mtp exhausted
    5 tries on lock contention and failed `rc=4 ... NOT published`)."""
    rejections = waits = 0
    while True:
        rc, out = run_push(lane, slug)
        if rc == 0:
            return
        if "lock-held" in out and waits < LOCK_WAITS:
            waits += 1
            log("push", f"lock held, wait {waits}/{LOCK_WAITS} in {PUSH_SLEEP_S}s")
            time.sleep(PUSH_SLEEP_S)
            continue
        rejections += 1
        if rejections < PUSH_RETRIES:  # rejected because origin/main advanced: re-merge (generated files take origin), retry
            log("push", f"rc={rc}, re-merging origin/main, retry {rejections}/{PUSH_RETRIES}: {merge_main(lane)}")
            continue
        raise WrapupError(f"serialized_push rc={rc}: {out.strip().splitlines()[-1] if out.strip() else 'no output'}")


# --------------------------------------------------------------------- 6. commit
def _load_sibling(name: str, path: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


_BLOAT_PATH = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "hooks", "check_commit_bloat.py")


def _bloat_hint() -> str:
    try:
        return _load_sibling("check_commit_bloat", _BLOAT_PATH).HINT
    except (OSError, ImportError):
        return "Cite evidence by repo path + git object/SHA-256; never copy files into packets."


def bloat_errors(lane: str) -> list[str]:
    """D9 fix 4: run scripts/hooks/check_commit_bloat.py's own rules (duplicate blobs > 2 lines, files > 2000 lines,
    evidence/packet volume) on the lane's staged index, in-process, so a refusal is reported before `git commit`."""
    try:
        cb = _load_sibling("check_commit_bloat", _BLOAT_PATH)
    except (OSError, ImportError) as ex:
        log("bloat", f"check_commit_bloat unavailable ({ex}); the commit hook still applies")
        return []
    cb._git = lambda *a: _git(lane, *a).stdout  # bind the hook's reader to the lane (its own module copy)
    return cb.check(cb.staged())


#: D9 fix 3: at most this many net new `- [ ]` boxes per wrap-up (mirrors token_guards.MAX_NEW_BOXES_PER_TURN).
MAX_NEW_BOXES = 2
_OPEN_DIFF_RX = re.compile(r"^[-+]\s*[-*] \[ \]")
_TICK_DIFF_RX = re.compile(r"^[-+]\s*[-*] \[[xX]\]")


def new_open_boxes(lane: str) -> int:
    """Net new open boxes the wrap-up would land under handoffs/: the lane's handoffs/ (committed + working tree) vs
    origin/main. A tick flips -[ ]/+[x] and nets to zero; a moved/edited open box nets to zero."""
    diff = _git(lane, "diff", "origin/main", "--", "handoffs/").stdout
    add_o = rem_o = add_x = rem_x = 0
    for l in diff.splitlines():
        if l.startswith(("+++", "---")):
            continue
        if _OPEN_DIFF_RX.match(l):
            add_o, rem_o = (add_o + 1, rem_o) if l[0] == "+" else (add_o, rem_o + 1)
        elif _TICK_DIFF_RX.match(l):
            add_x, rem_x = (add_x + 1, rem_x) if l[0] == "+" else (add_x, rem_x + 1)
    closed = max(0, add_x - rem_x)
    return max(0, add_o - max(0, rem_o - closed))


def check_box_cap(lane: str) -> None:
    n = new_open_boxes(lane)
    if n > MAX_NEW_BOXES:
        raise WrapupError(f"box cap: this wrap-up adds {n} net new open `- [ ]` boxes to handoffs/ (max {MAX_NEW_BOXES} per "
                          f"turn, D9). Keep at most {MAX_NEW_BOXES}: fold the rest into one follow-ups: line in progress_md, "
                          f"remove them from the handoff, then re-run wrapup.py")


def generated_commit_check(lane: str, pathspec: list[str]) -> None:
    """Rule G (S1): this subprocess commit is invisible to the Claude hook, so run the hook's own staged-surface check
    here. Warns + logs by default; EPYC_GENERATED_COMMIT_MODE=refuse refuses."""
    for path in (os.path.join(lane, "scripts", "hooks", "check_commit_hygiene.py"),
                 os.path.join(os.path.dirname(os.path.dirname(_HERE)), "hooks", "check_commit_hygiene.py")):
        if not os.path.isfile(path):
            continue
        try:
            mod = _load_sibling("check_commit_hygiene", path)
        except (OSError, ImportError, SyntaxError) as ex:
            log("generated", f"check_commit_hygiene unavailable ({ex}); Rule G not applied")
            return
        if mod.check_generated_commit(lane, extra_paths=pathspec, worktree=True) == 2:
            raise WrapupError("Rule G (generated-file commit guard) refused the commit: generated index surface(s) in the "
                              "pathspec/index; the hub regenerates them. Drop them from the pathspec (EPYC_GENERATED_COMMIT_MODE=refuse)")
        return
    log("generated", "check_commit_hygiene.py not found; Rule G not applied")


def commit(lane: str, pathspec: list[str], message: str, trailers: list[str]) -> str:
    junk = [l[3:] for l in _git(lane, "status", "--porcelain", "--untracked-files=all", "--", "artifacts/").stdout.splitlines() if l.startswith("??")]
    if junk:
        raise WrapupError(f"untracked scratch under artifacts/ in the lane ({len(junk)} file(s), e.g. {junk[0]}): scratch belongs in "
                          f"/mnt/raid0/llm/tmp/<slug>/ - move or delete it, then wrap up (disk incident 2026-11-02)")
    _ok(_git(lane, "add", "--", *pathspec), "git add")
    if not _git(lane, "diff", "--cached", "--quiet").returncode:
        raise WrapupError("nothing staged under the pathspec")
    bloat = bloat_errors(lane)
    if bloat:
        raise WrapupError("D9 evidence-by-SHA guard refused the commit: " + "; ".join(bloat) + ". " + _bloat_hint())
    generated_commit_check(lane, pathspec)
    text = message.rstrip() + ("\n\n" + "\n".join(trailers) if trailers else "") + "\n"
    r = subprocess.run(["git", "-C", lane, "commit", "-q", "-F", "-", "--", *pathspec], input=text,
                       capture_output=True, text=True, timeout=600,
                       env=dict(os.environ, EPYC_CODEX_WRAPUP="1"))  # D9: arms scripts/hooks/check_commit_bloat.py
    _ok(r, "git commit")
    return _ok(_git(lane, "rev-parse", "HEAD"), "rev-parse").strip()


def write_report(flags: str, slug: str, rec: dict) -> str:
    d = os.path.join(flags, "handoff-sessions", slug)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "report.json")
    tmp = p + f".tmp{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, p)
    return p


def append_step(flags: str, slug: str, step: dict) -> None:
    """One line per landed turn (ws58): the hub counts steps since the last tick from this ledger."""
    try:
        with open(os.path.join(flags, "handoff-sessions", slug, "steps.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(step, ensure_ascii=False) + "\n")
    except OSError as exc:
        log("steps", f"could not append steps.jsonl: {exc}")


# ------------------------------------------------------------- superseded scratch (ws58 2026-11-02, four disk fixes)
SCRATCH_CLEANUP = os.path.normpath(os.path.join(_HERE, "..", "..", "system", "scratch_cleanup.py"))
if not os.path.isfile(SCRATCH_CLEANUP):  # the installed copy (compute-flags/bin/churn/) runs the repo tool
    SCRATCH_CLEANUP = "/workspace/scripts/system/scratch_cleanup.py"
TMP_ROOT, WORKTREES_ROOT = "/mnt/raid0/llm/tmp", "/mnt/raid0/llm/worktrees"


def clean_superseded(rec: dict) -> list:
    """Remove ONLY the attempt dirs the session itself lists as `scratch_superseded: [abs paths]`, each confined to
    <TMP_ROOT>/<slug>/... or <WORKTREES_ROOT>/<slug>-*, through scratch_cleanup.py apply (guarded_rm + worktree_gate).
    Runs after the push landed; never fails the wrap-up. -> [[path, rc]]."""
    paths, slug, done = rec.get("scratch_superseded") or [], rec["slug"], []
    if not isinstance(paths, list):
        log("scratch", f"scratch_superseded is not a list; ignored: {paths!r}")
        return done
    for p in paths:
        rp = os.path.realpath(p) if isinstance(p, str) and os.path.isabs(p) else ""
        in_tmp = rp.startswith(f"{TMP_ROOT}/{slug}/")
        in_wt = os.path.dirname(rp) == WORKTREES_ROOT and os.path.basename(rp).startswith(f"{slug}-")
        if not (in_tmp or in_wt):
            log("scratch", f"REFUSED {p!r}: not under {TMP_ROOT}/{slug}/ or {WORKTREES_ROOT}/{slug}-*")
            continue
        if not os.path.lexists(rp):
            log("scratch", f"GONE {rp}")
            continue
        args = ["--worktree-glob", rp] if os.path.exists(os.path.join(rp, ".git")) else ["--root", rp]
        try:
            r = subprocess.run([sys.executable, SCRATCH_CLEANUP, "apply", *args], capture_output=True, text=True, timeout=900)
            tail = (r.stdout or r.stderr or "").strip().splitlines()
            log("scratch", f"{rp}: rc={r.returncode} {tail[-1][:160] if tail else ''}")
            done.append([rp, r.returncode])
        except (OSError, subprocess.TimeoutExpired) as exc:
            log("scratch", f"{rp}: FAILED {exc!r}")
            done.append([rp, -1])
    return done


# ------------------------------------------------------------------------ main
def run(rec: dict, lane: str, flags: str, dry_run: bool) -> int:
    validate(rec)
    slug, now = rec["slug"], _now()
    date = now.strftime("%Y-%m-%d")
    log("validate", f"slug={slug} state={rec['state']} ticks={len(rec['ticks'])} paths={len(rec['paths'])}")
    log("merge", merge_main(lane))
    hits = resolve_ticks(lane, rec["ticks"], rec["paths"])
    for (f, i, ln), t in zip(hits, rec["ticks"]):
        log("resolve", f"{os.path.relpath(f, lane)}:{i + 1} <- {t!r}")
    if dry_run:
        check_done_when(lane, hits, rec)       # C2: a dry run refuses exactly what the real run would
    check_box_cap(lane)
    prog = progress_target(lane, slug, now)
    pathspec = sorted((set(rec["paths"]) | {prog} | {os.path.relpath(h[0], lane) for h in hits}) - set(GENERATED))
    if dry_run:
        log("dry-run", f"would append progress to {prog}, tick {len(hits)} box(es) with {belief_tag(rec.get('belief'))}, "
                       f"commit pathspec {pathspec}, "
                       f"push lane {lane} as handoff-{slug}, write {os.path.join(flags, 'handoff-sessions', slug, 'report.json')}")
        print("DRY-RUN OK")
        return 0
    append_progress(lane, prog, slug, rec["task_text"], rec["progress_md"], now)
    log("progress", prog)
    dw = check_done_when(lane, hits, rec)
    apply_ticks(lane, hits, date, rec.get("belief"), tick_verdicts(rec))
    sha = commit(lane, pathspec, rec["message"], [str(t) for t in rec.get("trailers", [])])
    log("commit", f"{sha[:12]} {len(pathspec)} path(s)")
    push_with_retry(lane, slug)
    log("push", "serialized_push ok")
    _git(lane, "fetch", "-q", "origin")
    left = _ok(_git(lane, "cherry", "origin/main"), "cherry").strip()
    if left:
        raise WrapupError(f"cherry origin/main not empty after push: {left.splitlines()[0]}")
    log("cherry", "empty")
    cleaned = clean_superseded(rec)
    out = dict(rec, done_when=dw, box=rec.get("box"), step_sha=sha, wrapped=True, wrapped_sha=sha, wrapped_at=_now().strftime("%Y-%m-%dT%H:%M:%SZ"))
    if cleaned:
        out["scratch_cleaned"] = cleaned
    log("report", write_report(flags, slug, out))
    append_step(flags, slug, {"at": out["wrapped_at"], "box": out["box"], "step_sha": sha, "ticks": len(rec["ticks"])})
    print(f"WRAPPED {sha}", flush=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", required=True)
    ap.add_argument("--lane")
    ap.add_argument("--flags", default=FLAGS_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    rec = None
    try:
        rec = json.load(open(a.json, encoding="utf-8"))
        if not isinstance(rec, dict):
            raise WrapupError("JSON top level must be an object")
        lane = a.lane or os.path.join(LANES_DIR, f"h-{rec.get('slug', '?')}")
        return run(rec, os.path.abspath(lane), a.flags, a.dry_run)
    except Exception as exc:  # noqa: BLE001 - every exit path must leave a report.json (ws58, 2026-11-02)
        print(f"[wrapup] FAIL: {exc}", file=sys.stderr, flush=True)
        _failure_report(rec, a.flags, a.dry_run, exc)
        return 1


def _failure_report(rec, flags: str, dry_run: bool, exc: BaseException) -> None:
    """A failed wrap-up still tells the dispatcher what comes next; without this the turn ends `next=unreported`."""
    if dry_run or not isinstance(rec, dict) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", str(rec.get("slug", ""))):
        return
    nxt = rec.get("next") if rec.get("next") in ("non-inference", "inference", "blocked", "done") else "non-inference"
    if nxt == "done":  # a completion that did not land is not done; the session must retry the wrap-up
        nxt = "non-inference"
    out = {k: rec[k] for k in ("slug", "state", "task_text", "box", "blocked_by", "rows_published") if k in rec}
    out.update(next=nxt, wrapped=False, failure=f"{type(exc).__name__}: {exc}",
               failed_at=_now().strftime("%Y-%m-%dT%H:%M:%SZ"))
    try:
        log("report", write_report(flags, rec["slug"], out) + " (wrapped=false)")
    except OSError as werr:
        print(f"[wrapup] could not write failure report: {werr}", file=sys.stderr, flush=True)


def main_detached(argv=None) -> int:
    """Run the wrap-up in its OWN session, then follow it.

    Why (D9, 2026-11-01): handoff-codex-gen ran this inside a Codex exec tool call
    with yield_time_ms=10000. The wrap-up outlived the yield, the model ended its turn,
    and `codex exec` exiting tore down the still-running command — twice (23:16:49Z,
    23:44:12Z), each time ~1s after serialized_push had taken the push lock, so the
    lock was orphaned and the commit never landed. Detached with start_new_session,
    the real work survives whatever kills its caller's process group; the caller
    merely stops watching. The dispatcher (`wrapped()` in handoff_sessions.py) lands
    a clean lane's unlanded commit if nobody is left to read `WRAPPED <sha>`.
    """
    argv = sys.argv[1:] if argv is None else list(argv)
    if os.environ.get("WRAPUP_INNER") == "1" or "--dry-run" in argv or "-h" in argv or "--help" in argv:
        return main(argv)
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--json")
    ap.add_argument("--flags", default=FLAGS_DEFAULT)
    a, _ = ap.parse_known_args(argv)
    try:
        slug = json.load(open(a.json, encoding="utf-8")).get("slug") or "unknown"
        d = os.path.join(a.flags, "handoff-sessions", str(slug))
        os.makedirs(d, exist_ok=True)
    except (OSError, ValueError, TypeError, AttributeError):
        return main(argv)  # let the normal path report the bad input
    logp = os.path.join(d, f"wrapup-{_now().strftime('%Y%m%dT%H%M%SZ')}-{os.getpid()}.log")
    with open(logp, "w", encoding="utf-8") as fh:
        child = subprocess.Popen([sys.executable, os.path.abspath(__file__), *argv], stdin=subprocess.DEVNULL,
                                 stdout=fh, stderr=subprocess.STDOUT, start_new_session=True,
                                 env=dict(os.environ, WRAPUP_INNER="1"))
    log("detached", f"pid={child.pid} log={logp} (keeps running if this call is killed)")
    with open(logp, encoding="utf-8") as rd:
        while True:
            line = rd.readline()
            if line:
                sys.stdout.write(line)
                sys.stdout.flush()
                continue
            if child.poll() is not None:
                rest = rd.read()
                if rest:
                    sys.stdout.write(rest)
                    sys.stdout.flush()
                return child.returncode
            time.sleep(0.2)


if __name__ == "__main__":
    sys.exit(main_detached())
