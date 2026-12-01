#!/usr/bin/env python3
"""publish_row.py <spec.json> [--migrate] | publish_row.py --repair <row-id>   [--flags DIR] - the owner's ONE tool.

publish   LINT the spec, then rowflow.publish derives the rest. The lint rewrites the two defects that used to cost a dry
          run plus an agent turn (CAF-4): a result_path that is a completion marker (.complete/.ended/.done/.FILED,
          grants/, COMPLETE*/TERMINAL*) becomes the declared results file in the same run dir (result_format json ->
          RESULT.json, jsonl -> results.jsonl; no declared format -> refused in one line), and the derivable fields
          lane (launcher --class), scratch_root (the launcher's job dir) and kind=compute are filled when missing. keep is
          left as the owner wrote it: empty = inputs + result (the reaper never deletes a file older than the row's first
          job start and always keeps result_path; keep globs only add). Every rewrite is printed as one LINT line.
--repair  after a dry-run FAIL of a known class: rebuild the spec from ready/<id>.json, apply the fix, lint, republish
          under the SAME id (a spec change makes the keeper re-dry-run it; the keeper starts that run, not this tool).
          Known: (1) "no unit in <p>" / "before writing a unit to <p>" where <p> is a completion marker or a results file
          (RESULT.json|results.jsonl) was written in its run dir during the run; (2) a publish refusal naming a
          lint-derivable field. Anything else: exit 3 `UNKNOWN-FAILURE-CLASS <reason>` and nothing changes.

Ownership (operator 2026-11-02): handoff_task must name an existing handoffs/active/<file>.md (`file.md:ROW` or
`file.md`); the row belongs to that HANDOFF and its PASS/FAIL/run-end events reach that handoff's session.
Task lint (BRF-T6-1, D6 staged, operator 2026-11-02): handoff_task must also name the TASK (`file.md:<TASK-ID>` or
`file.md:<LINE>`); that open box is linted with `scripts/handoffs/task_lint.py publish`. RELAXED (operator 2026-11-03):
the row is REFUSED only when the box names no model/build identity (field c), states no stop rule (field s), or
handoff_task does not resolve to a real open task box (file-only, or not found), or (RTG-100, 2026-11-10) a compute row's
box is confidently non-inference / its launcher runs a known non-inference payload. Every other finding (NEEDS-*, pending
operator choice, roll-up, prose prerequisite, standing hold, metric/rule/region/estimate
fields) is a WARNING, printed and recorded in the row's `publish_warnings`; the smoke still gates every row. The lint
runs before the smoke, so a refused row costs no compute.
Preflight (pipeline audit 2026-11-10 #4, operator scope "Publish-time checks"; `preflight`): before anything is published,
each bounded to PREFLIGHT_TIMEOUT_S and run in the engine's --workdir with the smoke env minus FILLER_SMOKE*. REFUSED: a
prose decision_rule (file_result/auto_file cannot parse it) unless the spec says "verdict_by": "agent" with an owner;
a smoke_predicate that already exits 0; an engine --complete-cmd that already exits 0 ("nothing to do; already
complete", `--rerun` overrides); an engine --precond-cmd that exits non-0 (the gate would park the row). WARNED: a check
that timed out; job files (the smoke_branch_files set) that clean the environment without passing FILLER_ID through
(`env -i`, `env={`, `env=dict(`) or use start_new_session=True. rowflow.publish separately refuses a launcher whose
--claim-cpus/--gpu-quiet claim is wider than the contract's grant (CLAIM-WIDER-THAN-CONTRACT, the rc=13 class).
Smoke = THE dry run (operator 2026-11-05: a KEEPER-SCHEDULED filler): a CPU row's smoke is QUEUED
(dryrun/<id>/SMOKE-QUEUED.json) and this tool returns at once; the keeper's allocate places it first, on 4 genuinely
free cores, in the next free slot. Waiting is never a failure. `--smoke-now` runs it here, at once, on free cores of the
keeper's snapshot (queued if none). (GPU rows: on their own regions, VRAM residency checked, and only while the GPU is free - otherwise QUEUED as
dryrun/<id>/GPU-SMOKE-QUEUED.json and run by the allocator in the next GPU gap, or by `rowflow.py gpu-batch` from any
session; never refused). PASS (operator 2026-11-03) = the job's FIRST REAL PROGRESS within first_progress_s (300; the spec
may set it): spec.smoke_predicate exits 0, or a NEW non-placeholder record appears in result_path (rowflow.FirstProgress),
then a clean stop -> dryrun/<id>/PASS.json: ready at once. FAIL writes the FAIL memo and prints ONE line (cause + fix +
the log path); the allocator grants only PASSed rows."""
import argparse
import ast
import contextlib
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import shlex
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rowflow as rf  # noqa: E402
import ak_row_lint  # noqa: E402
import supersedes_check  # noqa: E402  - AK RCA 2026-11-24 item 4: computed supersedes
try:
    import handoff_ref  # noqa: E402  (installed beside this file in bin/rowflow)
except ImportError:  # repo checkout: scripts/coordination/handoff_ref.py
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import handoff_ref  # noqa: E402

_MARKER = re.compile(r"\.(complete|ended|done|FILED)$|/grants/|/(RUN_)?(COMPLETE|TERMINAL)[^/]*$", re.I)
RESULT_FILE = {"json": "RESULT.json", "jsonl": "results.jsonl"}
RESULT_NAMES = ("RESULT.json", "RESULT.jsonl", "results.jsonl", "results.json")
SPEC_KEYS = ("id", "owner", "lane", "regions", "result_path", "result_format", "decision_rule", "estimate_s", "handoff_task",
             "priority_rank", "scratch_root", "keep", "dryrun_timeout_s", "min_window_s", "lineage", "lineage_reset", "supersedes",
             "notes", "row", "snapshot", "admission_class", "dryrun_native_result", "publish_warnings", "busy_fraction", "handoff_task_sha",
             "first_progress_s", "smoke_predicate", "unit_key", "fix_ref", "baseline_ref", "shape_override", "width_justification", "timing", "verdict_by",
             "kernel_store", "kernel_store_sha256", "estimate_basis", "resumable", "max_window_s", "expects_created", "quiet_guard_regions", "scratch_gb", "reclaimable", "declared_threads", "shape_widen", "autorequeue_max",
             "requires_quiet_host", "bandwidth_heavy", "quiet_sensitive", "exclusive_cpu", "futility", "keep_rule", "generator")
REPO = os.environ.get("ROWFLOW_REPO", "/mnt/raid0/llm/views/epyc-root-main")  # tracks origin/main; /workspace is a stale detached checkout
SMOKE_TIMEOUT_S = 300
MIN_ESTIMATE_S = 300  # ws58 2026-11-02: a shorter job runs in the owner's turn, not as a row
PUBLISH_REHEARSAL = 'warn'  # warn | enforce; static only, never executes the launcher or server
DERIVABLE = ("lane", "scratch_root", "kind")
_UNIT_RE = re.compile(r"(?:no unit in|before writing a unit to) (\S+) \(")


HUB_VIEW = "/mnt/raid0/llm/views/epyc-root-main"
VIEW_REFRESH_TIMEOUT_S = 60


def _refresh_script():
    """refresh_hub_view.sh to run: $ROWFLOW_VIEW_REFRESH_SCRIPT, else this checkout's copy, else the view's own."""
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.environ.get("ROWFLOW_VIEW_REFRESH_SCRIPT"),
              os.path.join(here, "..", "..", "dashboard", "refresh_hub_view.sh"),
              os.path.join(REPO, "scripts", "dashboard", "refresh_hub_view.sh")):
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    return None


def refresh_view(repo=None, timeout=VIEW_REFRESH_TIMEOUT_S):
    """Advance the hub view to origin/main ONCE before its boxes are read (publish refused "no checkbox" for boxes
    already on origin/main whenever hub_supervisor.sh was down). Reuses refresh_hub_view.sh as is, including its own
    flock. Only when REPO is the hub view; ROWFLOW_NO_VIEW_REFRESH=1 opts out. Best-effort: any failure is a WARN
    and the existing view is used. Returns True only when the refresh ran and exited 0."""
    repo = repo or REPO
    if os.environ.get("ROWFLOW_NO_VIEW_REFRESH") == "1":
        return False
    view = os.environ.get("ROWFLOW_HUB_VIEW", HUB_VIEW)
    if os.path.realpath(repo) != os.path.realpath(view):
        return False
    script = _refresh_script()
    if not script:
        print("WARN view refresh skipped: refresh_hub_view.sh not found; using the existing view", file=sys.stderr)
        return False
    # Run a private copy: the script force-checks-out the view, which may rewrite the very file bash is reading.
    # Its gate/quiet-host helpers resolve from the script's dir, so pin them to the source copy's siblings.
    sdir = os.path.dirname(script)
    env = dict(os.environ)
    env.setdefault("HUB_VIEW_REGEN_GATE", os.path.join(sdir, "..", "coordination", "index_regen.py"))
    env.setdefault("HUB_VIEW_QUIET_HOST", os.path.join(sdir, "..", "coordination", "quiet_host.py"))
    tmp = None
    try:
        import tempfile
        fd, tmp = tempfile.mkstemp(prefix="refresh_hub_view.", suffix=".sh")
        os.close(fd)
        shutil.copyfile(script, tmp)
        r = subprocess.run(["bash", tmp, repo], env=env, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            print(f"WARN view refresh failed rc={r.returncode}: {(r.stderr or r.stdout).strip()[-800:]}; "
                  "using the existing view", file=sys.stderr)
            return False
        return True
    except subprocess.TimeoutExpired:
        print(f"WARN view refresh timed out after {timeout}s; using the existing view", file=sys.stderr)
    except Exception as e:  # never fail a publish because the view could not be refreshed
        print(f"WARN view refresh error: {e}; using the existing view", file=sys.stderr)
    finally:
        if tmp:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
    return False


def is_marker(p):
    return bool(_MARKER.search(str(p or "")))


# Operator 2026-11-01 23:55Z "DO BETTER" (third occurrence: inf70, kvu-vkq3 tokenize, sr6 `sha256sum -c FULL-MODEL.sha256` on one
# core inside a whole-host quiet grant): hashing model weights or single-core prep inside the grant is flagged at publish.
# Operator 2026-11-03 (session review §5 item 8): a WARNING (printed + publish_warnings), never a refusal.
PREP_RX = re.compile(r"(?:sha256sum|sha256|shasum|md5sum|b2sum|hashlib\.sha256)\b[^\n]*(?:\.gguf|FULL-MODEL|\bMODEL[^\s]*\.sha256|/models?/|weights?)"
                     r"|\b(?:tokeni[sz]e|tokenizer\.encode|pretokeni[sz]e)\b"
                     r"|\b(?:wget|curl|aria2c|rsync|huggingface-cli download|hf_hub_download|snapshot_download)\b"
                     r"|\bcp\b[^\n]*\.gguf", re.I)
# small source/packet checksum lists (SOURCE-SHA256SUMS, PACKET-SHA256SUMS, INPUT.sha256 over scripts) are cheap integrity
# checks and are not flagged; only WEIGHT hashing (gguf / FULL-MODEL / models dir) and single-core prep are warned about.
PREP_MSG = "verify/prepare inputs once before publishing, not inside the grant"


def executed_texts(launcher):
    """The launcher's text plus every local script it executes (engine line tokens and $D/<file> references in its own dir)."""
    texts = {}
    try:
        texts[launcher] = open(launcher, errors="replace").read()
    except OSError:
        return texts
    d = os.path.dirname(launcher)
    cands = set()
    try:
        cands.update(rf.referenced_paths(rf.parse_launcher(launcher)))
    except Exception:
        pass
    for m in re.finditer(r"(?:\$D|\$\{D\}|" + re.escape(d) + r")/([A-Za-z0-9_.-]+\.(?:sh|py|bash))", texts[launcher]):
        cands.add(os.path.join(d, m.group(1)))
    for c in cands:
        if os.path.isfile(c) and c != launcher and os.path.getsize(c) < 2_000_000:
            try:
                texts[c] = open(c, errors="replace").read()
            except OSError:
                pass
    return texts


def prep_in_grant(launcher):
    """(file, offending line) when the launcher or a script it runs hashes weights or does single-core prep in the grant."""
    for f, txt in executed_texts(launcher).items():
        for ln in txt.splitlines():
            if ln.lstrip().startswith("#"):
                continue
            if PREP_RX.search(ln):
                return f, ln.strip()[:160]
    return None


# AKX-ALL-15 item 4 (operator 2026-11-07 "Guard into live keeper"; ported from rowflow2.gpu_quiet_guard_conflicts, 83edc1cc2).
# Incident: c6-w3-halfb-census-20261105 died rc1 six seconds after grant ("exclusive GPU-quiet ancestor required") because a
# launcher/job.py that demands the MI210 quiet lock was published as a CPU row. Refuse at publish unless the row books the GPU.
_GPUQ_GUARD = re.compile(r"(gpu.?quiet[^\n]{0,80}ancestor|ancestor[^\n]{0,80}gpu.?quiet)", re.I)


def books_gpu(spec, launcher_info=None):
    """True when the row books the GPU: spec gpu exclusive/quiet, lane gpu, or engine --class gpu|cpu+gpu."""
    if spec.get("gpu") in ("exclusive", "quiet") or spec.get("quiet") or spec.get("lane") == "gpu":
        return True
    return bool(launcher_info and launcher_info.get("class") in ("gpu", "cpu+gpu"))


def gpu_quiet_guard_conflicts(spec, read=None, info=None):
    """Refusal reasons ([] = ok). Reads only the launcher + sibling job.py (<=256 KiB each); an unreadable file never blocks."""
    launcher = str(spec.get("launcher") or "")
    if info is None:
        try:
            info = rf.parse_launcher(launcher)
        except Exception:  # noqa: BLE001 - publish reports a launcher defect itself
            info = None
    if books_gpu(spec, info):
        return []
    read = read or (lambda f: open(f, errors="replace").read(262144))
    d = os.path.dirname(os.path.abspath(launcher))
    for f in dict.fromkeys([launcher, os.path.join(d, "job.py")]):
        try:
            m = _GPUQ_GUARD.search(read(f))
        except (OSError, TypeError, ValueError):
            continue
        if m:
            return [f"{os.path.basename(f)} requires an exclusive GPU-quiet ancestor ({m.group(0)[:60]!r}) but the row does not "
                    f"book the GPU (lane={spec.get('lane')!r} gpu={spec.get('gpu')!r}): FIX: publish it as a GPU row "
                    "(engine --class cpu+gpu --gpu-quiet exclusive, or spec gpu \"exclusive\"), or remove the guard from the job"]
    return []


def check_smoke_estimate(spec):
    """AK harness 2026-11-23 (ak-rsreplay-q4x-singleslot-repro-cpu-20261123 r1, estimate guessed) + KEEPER-GRANT-CAP:
    a spec with an estimate_basis (a smoke_measure.json from ak_row_harness.write_smoke_measure + units) is REFUSED when
    estimate_s is below ceil((unit_s x units + loads_s) x margin). An autokernel row without one, or any row with
    estimate_s > UNMEASURED_ESTIMATE_WARN_S without a measured basis, gets a WARNING (publish continues)."""
    try:
        import ak_row_harness as H
    except ImportError:
        return
    try:
        _, warns = H.check_spec_estimate(spec)
    except ValueError as e:
        raise rf.Refused(f"estimate_s: {e}. FIX: set estimate_s >= the derived value (ak_row_harness.py estimate ...)")
    gate_plan = (spec.get("generator") or {}).get("profile") == "gate" and (spec.get("estimate_basis") or {}).get("units")
    is_ak = str(spec.get("owner") or "").startswith("autokernel")
    est = int(spec.get("estimate_s") or 0)
    if warns and not gate_plan and (is_ak or est > rf.UNMEASURED_ESTIMATE_WARN_S):   # a gate row re-books from its smoke
        _warn(spec, "estimate-unmeasured: " + warns[0] + " (publish continues)")


check_kernel_store = rf.check_kernel_store

def lint(spec):
    """Rewrite the known spec defects in place; returns the LINT notes. Everything else is rowflow.publish's job."""
    notes = []
    check_kernel_store(spec)
    launcher = os.path.abspath(str(spec.get("launcher") or ""))
    if os.path.isfile(launcher):
        findings = ak_row_lint.lint_dir(os.path.dirname(launcher))
        failures = [f"{code}: {message}" for level, code, message in findings if level == "FAIL"]
        if failures:
            raise rf.Refused("row lint: " + "; ".join(failures))
        errs = gpu_quiet_guard_conflicts(dict(spec, launcher=launcher))
        if errs:
            raise rf.Refused("gpu-quiet guard: " + "; ".join(errs))
        if str(spec.get("kind") or "compute") == "compute":
            bad = noninference_payload(launcher)
            if bad:
                raise rf.Refused(f"non-inference payload as a compute row: {bad[0]} runs `{bad[1]}`; run it in the owner's "
                                 "turn, not on a compute grant (RTG-100)")
        hit = prep_in_grant(launcher)
        if hit:  # operator 2026-11-03 (session review §5 item 8): WARN, never refuse; recorded in the row's publish_warnings
            w = f"prep-in-grant: {hit[0]} runs `{hit[1]}`; {PREP_MSG} (it spends grant time; publish continues)"
            print(f"WARN {w}")
            pw = list(spec.get("publish_warnings") or [])
            if w not in pw:
                spec["publish_warnings"] = pw + [w]
        if spec.get("snapshot") is not True:  # operator 2026-11-03: snapshot is opt-in; say what is NOT frozen
            try:
                vol = [p for p in rf.referenced_paths(rf.parse_launcher(launcher)) if rf.volatile_root(p)]
            except Exception:  # noqa: BLE001 - publish reports a launcher defect itself
                vol = []
            if vol:
                w = (f"volatile-paths: the job runs {', '.join(vol[:3])} from a lane/worktree path that can change or vanish "
                     "before its grant; set \"snapshot\": true in the spec to freeze it (publish continues)")
                print(f"WARN {w}")
                pw = list(spec.get("publish_warnings") or [])
                if w not in pw:
                    spec["publish_warnings"] = pw + [w]
        if not spec.get("lane"):
            try:
                cls = rf.parse_launcher(launcher)["class"]
                spec["lane"] = "gpu" if cls in ("gpu", "cpu+gpu") else "cpu"
                notes.append(f"lane={spec['lane']} (launcher --class {cls})")
            except rf.Refused:
                pass  # publish reports the launcher defect
        if not spec.get("scratch_root") and launcher.startswith(rf.TMP):
            spec["scratch_root"] = rf.TMP + launcher[len(rf.TMP):].split("/")[0]
            notes.append(f"scratch_root={spec['scratch_root']} (launcher's job dir)")
    amx = rf.autorequeue_max_check(spec.get("autorequeue_max"))   # refuses a non-int / out-of-range value
    if amx is not None and amx > 12 and not (spec.get("resumable") is True and spec.get("max_window_s") is not None):
        _warn(spec, f"autorequeue-max: autorequeue_max={amx} > 12 without `resumable: true` and a `max_window_s`; auto-requeue "
                    "only applies to resumable rows, and a long chain needs bounded windows (publish continues)")
    if spec.get("scratch_gb") is None:   # disk guards 2026-11-21: WARN (never refuse); the keeper's SCRATCH-OVER default is 40 GB
        w = ("no-scratch-gb: the spec declares no `scratch_gb` (expected peak scratch_root size in GB); the keeper logs "
             "SCRATCH-OVER at 40 GB by default, so declare it when the row writes GGUF/trace intermediates (publish continues)")
        print(f"WARN {w}")
        pw = list(spec.get("publish_warnings") or [])
        if w not in pw:
            spec["publish_warnings"] = pw + [w]
    kg = spec.get("keep")   # 2026-11-23: a keep glob that names model files without a raw/reclaimable declaration is a >1G leak waiting
    if isinstance(kg, (list, tuple)) and spec.get("reclaimable") is None and any(str(k).lower().endswith(rf.LARGE_DERIVED_SUFFIXES) for k in kg):
        w = ("keeps-model-files: `keep` names GGUF/safetensors/bin files and the spec declares no `reclaimable` globs; the keeper logs "
             "LARGE-DERIVED for undeclared >1 GiB model files and the reaper will not free kept ones (publish continues)")
        print(f"WARN {w}")
        pw = list(spec.get("publish_warnings") or [])
        if w not in pw:
            spec["publish_warnings"] = pw + [w]
    rp = str(spec.get("result_path") or "")
    if is_marker(rp):
        fn = RESULT_FILE.get(str(spec.get("result_format") or ""))
        rf.need(fn, f"result_path {rp} is a completion marker, not a results file: declare result_format json|jsonl "
                    f"(-> RESULT.json|results.jsonl in the run dir) or point result_path at the file the filer reads")
        rundir = spec.get("scratch_root") if "/grants/" in rp else os.path.dirname(rp)
        rf.need(rundir, f"result_path {rp} is a grants/ marker and the spec has no scratch_root to place {fn} in")
        spec["result_path"] = rp = os.path.join(rundir, fn)
        notes.append(f"result_path={rp} (was a completion marker)")
    # keep is not linted (operator 2026-11-03, session review 3.1): an empty keep = every input (older than the first job
    # start) + the result; the keeper's reaper protects both and keep globs only add to them.
    rf.check_busy_fraction(spec)   # before the smoke: a bad value costs no compute
    rf.check_quiet_guard(spec)     # likewise: guard quarters must be a subset of the booked regions
    check_smoke_estimate(spec)     # AK harness (c): estimate_s below the smoke-derived value is refused
    if not spec.get("kind"):
        spec["kind"] = "compute"
        notes.append("kind=compute")
    return notes


SESSIONS_NAME = "handoff-sessions.json"  # same registry the dispatcher reads, under the rowflow flags dir
RATIFY_SUBDIR = "operator-ratify"         # mirrors token_guards.RATIFY_SUBDIR (publish_row is installed without it)
# PRODUCTION kernel promotion only (operator 2026-11-18): champion work (C13/C14/... fold/build/gate/keep rows,
# kernel-champion-and-promotion.md, llama.cpp-experimental) is never gated. Used when the registry has no
# operator_gated_row_prefixes key; the registry key, when present, replaces it.
DEFAULT_GATED_ROW_PREFIXES = ("v11-", "v12-", "v13-", "v14-")
PROMOTION_HANDOFF_RX = re.compile(r"^(v1\d+-)promotion[^/]*\.md$")  # handoffs/active/v1N-promotion*.md


def ratified(flags, name):
    """(ok, why) for <flags>/operator-ratify/<name>.json: slug/by/at/reason present and slug == name."""
    p = os.path.join(flags, RATIFY_SUBDIR, f"{name}.json")
    d = rf.load_json(p)
    if d is None:
        return False, f"no valid ratification file {p}"
    missing = [k for k in ("slug", "by", "at", "reason") if not str(d.get(k) or "").strip()]
    if missing:
        return False, f"ratification file {p} lacks {', '.join(missing)}"
    if d["slug"] != name:
        return False, f"ratification file {p} names slug {d['slug']!r}, not {name!r}"
    return True, f"ratified by {d['by']} at {d['at']}"


def check_release_scope(flags, name, rid):
    """D9 2026-11-19: a release with `rows` admits only matching row ids; an unscoped one admits all, with a WARN."""
    d = rf.load_json(os.path.join(flags, RATIFY_SUBDIR, f"{name}.json")) or {}
    rows = d.get("rows")
    if rows is None:
        print(f"WARN: operator release {name}.json is UNSCOPED (no `rows`): it admits every row of its handoff; "
              f"write scoped releases with \"rows\": [ids or id-prefixes]", file=sys.stderr)
        return
    rf.need(isinstance(rows, list) and any(isinstance(r, str) and r and (rid == r or rid.startswith(r)) for r in rows),
            f"OPERATOR-GATED: row {rid!r} is outside the operator release scope {name}.json rows={rows}")


def check_operator_gate(spec, flags):
    """Operator gate (2026-11-18): refuse a row whose id starts with a registry operator_gated_row_prefixes entry, or that
    a hold refuses (F4: holds.yaml + the registry's operator_gate view, keyed by (session, scope), admitted by the row's
    owner - see hold_refuses), unless operator-ratify/<hold id | slug | rowprefix-<prefix>>.json exists."""
    reg = rf.load_json(os.path.join(flags, SESSIONS_NAME)) or {}
    rid = str(spec.get("id") or "")
    if "operator_gated_row_prefixes" in reg:
        prefixes = reg["operator_gated_row_prefixes"]
    else:   # C3: derived from holds.yaml `row_prefixes` when the file declares any; the constant is the no-file fallback
        prefixes = [p for h in load_holds() for p in h.get("row_prefixes") or []] or DEFAULT_GATED_ROW_PREFIXES
    for pre in prefixes or []:
        if pre and rid.startswith(pre):
            ok, why = ratified(flags, f"rowprefix-{pre}")
            rf.need(ok, f"OPERATOR-GATED: row {rid!r} matches gated prefix {pre!r}; only the operator may release it ({why})")
            check_release_scope(flags, f"rowprefix-{pre}", rid)
    f = os.path.basename(handoff_ref.file_of(str(spec.get("handoff_task") or "").strip()) or "")
    m = PROMOTION_HANDOFF_RX.match(f) if f else None
    if m:  # a production promotion handoff: released by the same version-prefix ratification
        ok, why = ratified(flags, f"rowprefix-{m.group(1)}")
        rf.need(ok, f"OPERATOR-GATED: handoff {f} is production kernel promotion; only the operator may release it ({why})")
        check_release_scope(flags, f"rowprefix-{m.group(1)}", rid)
    check_holds(spec, flags, reg, f)


HOLDS_CANDIDATES = ("handoffs/active/holds.yaml", "coordination/holds.yaml")   # == box_index.HOLDS_CANDIDATES
HOLD_SCOPES = ("loop-launch", "all-rows", "boxes")
HOLD_TARGET_KEYS = ("handoffs", "rows", "boxes", "files", "sessions")
OWNER_PREFIX_RX = re.compile(r"^(handoff-|h-)")   # == file_result.py: Codex rows publish owner handoff-<slug>


def owner_slug(owner):
    return OWNER_PREFIX_RX.sub("", str(owner or ""))


def session_targets(slug):
    """Every spelling a session's rows carry as owner: slug, handoff-<slug>, h-<slug>."""
    b = owner_slug(slug)
    return {b, f"handoff-{b}", f"h-{b}"} if b else set()


def _toolroot():
    try:
        import toolroot
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import toolroot
    return toolroot


def config_path(rel, repo=None):
    """F5: a config file from the hub view first (toolroot.resolve), unless a caller pins `repo` explicitly."""
    if repo:
        return os.path.join(repo, rel)
    try:
        return _toolroot().resolve(rel, __file__)
    except Exception:  # noqa: BLE001
        return os.path.join(REPO, rel)


def load_holds(repo=None):
    """F4 (AK audit B4): the operator's holds.yaml (handoff standard decision 3), read via toolroot.resolve (hub first).

    Schema (flat; box_index.load_holds reads the same file and ignores the keys it does not know):
        holds:
          - id: H-AKAGG                 # required; operator-ratify/<id>.json releases it
            scope: loop-launch          # loop-launch (default) | all-rows | boxes
            sessions: [akagg]           # session slugs; handoff-<slug> / h-<slug> owners match too
            handoffs: [autokernel-agg.md]
            rows: [row-id, ...]
            boxes: [BOX-ID or text_sha, ...]
            files: [path, ...]
            row_prefixes: [v11-, ...]   # a row id starting with one is refused whatever its owner
            since: 2026-11-20T00:00Z
            reason: free text
    Returns [{id, scope, targets, row_prefixes, since, reason, source}]. A broken file -> no holds (WARN)."""
    for rel in HOLDS_CANDIDATES:
        p = config_path(rel, repo)
        if not os.path.exists(p):
            continue
        try:
            import yaml
            doc = yaml.safe_load(open(p, encoding="utf-8").read()) or {}
        except Exception as e:  # noqa: BLE001
            print(f"WARN: holds file {p} unreadable ({type(e).__name__}); no holds applied", file=sys.stderr)
            return []
        items = doc.get("holds", doc) if isinstance(doc, dict) else doc
        if isinstance(items, dict):
            items = [{"id": k, **(v if isinstance(v, dict) else {})} for k, v in items.items()]
        out = []
        for h in items or []:
            if isinstance(h, dict) and h.get("id"):
                t = {str(x) for k in HOLD_TARGET_KEYS if k != "sessions" for x in (h.get(k) or [])}
                for x in h.get("sessions") or []:
                    t |= session_targets(x)
                out.append({"id": str(h["id"]), "scope": str(h.get("scope") or "loop-launch"), "targets": t,
                            "row_prefixes": [str(x) for x in (h.get("row_prefixes") or []) if x],
                            "since": h.get("since"), "reason": h.get("reason"), "source": p})
        return out
    print("HOLDS-SOURCE-MISSING: no holds.yaml found; registry operator_gate view + default row prefixes apply",
          file=sys.stderr)   # C3 fail closed: the registry gates and DEFAULT_GATED_ROW_PREFIXES still refuse
    return []


def registry_holds(reg):
    """The registry's operator_gate entries as holds (the derived view; migrate_operator_gates_to_holds.py writes them to
    holds.yaml once): id = slug, targets = {slug, handoff-<slug>, h-<slug>, handoff basename}, scope default loop-launch."""
    out = []
    for slug, e in (reg.get("sessions") or {}).items():
        if isinstance(e, dict) and e.get("operator_gate"):
            g = e["operator_gate"] if isinstance(e["operator_gate"], dict) else {}
            out.append({"id": slug, "scope": str(g.get("scope") or "loop-launch"), "row_prefixes": [],
                        "targets": session_targets(slug) | ({os.path.basename(str(e.get("handoff")))} if e.get("handoff") else set()),
                        "since": g.get("since"), "reason": g.get("reason"), "source": "handoff-sessions.json"})
    return out


_BOX_ID_RX = re.compile(r"^[A-Za-z][A-Za-z0-9]*(?:[-._][A-Za-z0-9]+)+$")


def box_keys(task, repo=None):
    """F4 review S4: the identities of the row's box - its **ID** and, via handoffs/active/.box-index.json, its text_sha.
    A `file.md:LINE` ref is not a box ID: it is resolved through the index by (file, line) or yields nothing."""
    if ":" not in task:
        return set()
    f, ref = task.rsplit(":", 1)
    ref = ref.strip()
    keys = {ref} if _BOX_ID_RX.match(ref) and not ref.isdigit() else set()
    try:
        idx = json.load(open(config_path("handoffs/active/.box-index.json", repo)))
        fb = os.path.basename(f)
        for rec in (idx.get("boxes") or {}).values():
            if not isinstance(rec, dict) or os.path.basename(str(rec.get("file") or "")) != fb:
                continue
            if (ref.isdigit() and rec.get("line") == int(ref)) or (keys and rec.get("id") == ref):
                keys.add(str(rec.get("text_sha")))
                if rec.get("id"):
                    keys.add(str(rec["id"]))
    except (OSError, ValueError, AttributeError):
        pass
    return {k for k in keys if k and k != "None"}


def hold_refuses(h, spec, handoff_file, repo=None):
    """F4: a hold refuses a row only when the row's OWNER (handoff-/h- prefix normalised) is a target, its id starts with
    a hold row_prefix, or (scope all-rows and the row's handoff, id or box is a target). A row with no owner cannot be
    admitted by owner, so a hold on its handoff still refuses it."""
    owner = str(spec.get("owner") or "")
    rid = str(spec.get("id") or "")
    t = h["targets"]
    if owner and (owner in t or owner_slug(owner) in t):
        return f"its owner {owner!r} is held"
    pre = next((p for p in h.get("row_prefixes") or [] if rid.startswith(p)), None)
    if pre:
        return f"its id matches held row prefix {pre!r}"
    hit = (handoff_file and handoff_file in t) or rid in t or bool(box_keys(str(spec.get("handoff_task") or ""), repo) & t)
    if hit and (h["scope"] == "all-rows" or not owner):
        return f"its handoff {handoff_file} is held" + ("" if owner else " and the row names no owner")
    return None


def check_holds(spec, flags, reg, handoff_file, repo=None):
    rid = str(spec.get("id") or "")
    seen = set()
    for h in load_holds(repo) + registry_holds(reg):
        if h["id"] in seen:
            continue   # holds.yaml wins over its registry-derived twin
        seen.add(h["id"])
        why = hold_refuses(h, spec, handoff_file, repo)
        if not why:
            continue
        ok, rwhy = ratified(flags, h["id"])
        rf.need(ok, f"OPERATOR-GATED: row {rid!r} refused by hold {h['id']!r} (scope {h['scope']}, {h['source']}): {why} "
                    f"({h.get('reason')}); only the operator may release it ({rwhy})")
        check_release_scope(flags, h["id"], rid)


ROSTER_REL = "coordination/session-bus/config.yaml"


def roster_ids(repo=None):
    """{roster id: role} from config.yaml, read via toolroot.resolve (hub view first). {} when unreadable."""
    try:
        import yaml
        cfg = yaml.safe_load(open(config_path(ROSTER_REL, repo), encoding="utf-8")) or {}
        return {str(r.get("id")).strip(): str(r.get("role") or "") for r in cfg.get("roster") or [] if isinstance(r, dict) and r.get("id")}
    except Exception:  # noqa: BLE001
        return {}


OWNER_NOT_ROSTER_FILE = "owner-not-roster.jsonl"   # <flags>/: distinct non-roster owners, for the operator


def owner_check_mode(flags, enforce=None):
    """F9 mode: refuse | warn | off. enforce=True -> refuse (tests). ROWFLOW_ROSTER_CHECK=refuse|1 -> refuse, =warn -> warn,
    =off|0 -> off; unset: warn on the live flags tree (review S1: 41 of 284 live publishes use registered bare slugs or
    historical owners), off on scratch/test trees (they never route alerts)."""
    if enforce is True:
        return "refuse"
    v = os.environ.get("ROWFLOW_ROSTER_CHECK", "").strip().lower()
    if v in ("refuse", "1"):
        return "refuse"
    if v in ("warn", "off", "0"):
        return "off" if v == "0" else v
    return "warn" if rf.notify.is_live(flags) else "off"


def _record_non_roster(flags, owner, rid):
    """Append `owner` to <flags>/owner-not-roster.jsonl once (distinct owners); never raises."""
    if _REHEARSING:
        return   # a rehearsal writes nothing under flags/
    p = os.path.join(flags, OWNER_NOT_ROSTER_FILE)
    try:
        seen = {json.loads(x).get("owner") for x in open(p)} if os.path.exists(p) else set()
        if owner not in seen:
            with open(p, "a") as f:
                f.write(json.dumps({"owner": owner, "first_row": rid, "at": rf.now_iso()}) + "\n")
    except (OSError, ValueError):
        pass


def check_owner_roster(spec, flags, repo=None, enforce=None):
    """F9 (AK audit B9): a row's owner should be someone an alert can reach: a non-retired roster id in config.yaml, or
    a session slug registered in <flags>/handoff-sessions.json (bare `<slug>` as Codex publishes it, or handoff-/h-<slug>).
    An EMPTY owner is always refused. Any other owner: refused in `refuse` mode; in `warn` mode (the live default) it is
    logged owner-not-roster, recorded once in <flags>/owner-not-roster.jsonl, and its alerts route to `inference`."""
    owner = str(spec.get("owner") or "").strip()
    rf.need(owner, "owner is empty: every row needs an owner its alerts can reach (your roster id)")
    mode = owner_check_mode(flags, enforce)
    if mode == "off":
        return
    roster = roster_ids(repo)
    if owner in roster and roster[owner] != "retired":
        return
    reg = rf.load_json(os.path.join(flags, SESSIONS_NAME)) or {}
    if owner_slug(owner) in (reg.get("sessions") or {}):
        return
    why = (f"owner {owner!r} is not a roster id in {config_path(ROSTER_REL, repo)}"
           f"{' (retired)' if roster.get(owner) == 'retired' else ''}{' (roster unreadable)' if not roster else ''} nor a session "
           f"registered in {os.path.join(flags, SESSIONS_NAME)}")
    if mode == "warn":
        print(f"WARN owner-not-roster: {why}; its alerts go to `inference` (recorded in {OWNER_NOT_ROSTER_FILE}; "
              f"`session_bus.py roster add {owner} ...` to route them to you)", file=sys.stderr)
        _record_non_roster(flags, owner, str(spec.get("id") or ""))
        return
    raise rf.Refused(f"{why}: its alerts (smoke FAIL, row-ended, UNDERUSED) would reach nobody. FIX: publish with your "
                     f"roster id as owner, or add the roster row first (`session_bus.py roster add {owner} ...`)")


def check_handoff(spec, repo=None):
    """The row belongs to a handoff: handoff_task must name an existing handoffs/active/<file>.md."""
    ht = str(spec.get("handoff_task") or "").strip()
    f = handoff_ref.file_of(ht) or ""
    rf.need(f.endswith(".md") and os.path.isfile(os.path.join(repo or REPO, "handoffs", "active", f)),
            f"handoff_task {ht!r} names no handoffs/active/<file>.md; write \"handoff_task\": \"<file>.md:<ROW-ID>\" (or "
            f"\"<file>.md\") for the handoff whose task this row serves - the row belongs to that handoff, and its "
            f"dry-run FAIL/PASS and run-end reach that handoff's session (FILLERS, session pids and engines are not owners)")


def _task_lint():
    """task_lint.py: TASK_LINT_DIR, else a copy installed beside this file (compute-flags/bin/rowflow), else the checkout
    this file lives in, else the repo's scripts/handoffs (ROWFLOW_REPO)."""
    here = os.path.dirname(os.path.abspath(__file__))
    # the checkout this file lives in wins over ROWFLOW_REPO, so a checkout's tests lint with that checkout's lint
    for d in (os.environ.get("TASK_LINT_DIR"), here, os.path.join(os.path.dirname(os.path.dirname(here)), "handoffs"),
              os.path.join(REPO, "scripts", "handoffs")):
        if d and os.path.isfile(os.path.join(d, "task_lint.py")):
            if d not in sys.path:
                sys.path.insert(0, d)
            import task_lint  # noqa: E402
            return task_lint
    raise rf.Refused("task_lint.py not found (set TASK_LINT_DIR or ROWFLOW_REPO); publish cannot lint the task box")


def task_box(spec, repo=None, problems=None):
    """(file, line, box text, children) of the OPEN box handoff_task names: `<file>.md:<TASK-ID>` matches the bold ID at
    the start of a checkbox; `<file>.md:<N>` is a 1-based line number. problems=[...] (collect mode, gate rehearsal
    2026-11-25): a box that is not open is APPENDED there and the box is still returned, so its lint runs too."""
    tl = _task_lint()
    ht = str(spec.get("handoff_task") or "").strip()
    f, _, task = ht.partition(":")
    path = os.path.join(repo or REPO, "handoffs", "active", os.path.basename(f))
    if task.strip() and not task.strip().isdigit() and hasattr(handoff_ref, "resolve"):
        # C4: a box moved by a track split since publish resolves by (handoff_task_sha) first, then id, via .moves.jsonl
        moved = handoff_ref.resolve(ht, repo or REPO, spec.get("handoff_task_sha"))
        if moved and moved != handoff_ref.key(ht):
            print(f"WARN: handoff_task {ht!r} moved -> {moved} (.moves.jsonl); the row is repointed", file=sys.stderr)
            spec["handoff_task"] = ht = moved
            f, _, task = ht.partition(":")
            path = os.path.join(repo or REPO, "handoffs", "active", os.path.basename(f))
    rf.need(task.strip(), f"handoff_task {ht!r} names no task: write \"<file>.md:<TASK-ID>\" so the publish gate can lint "
                          f"the box this row serves (BRF-T6-1)")
    task = task.strip()
    rf.need(os.path.isfile(path), f"handoff_task {ht!r}: {path} does not exist")
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    idx = None
    if task.isdigit():
        idx = int(task) - 1
        rf.need(0 <= idx < len(lines) and tl.L1.CHECKBOX.match(lines[idx]), f"handoff_task {ht!r}: line {task} is not a checkbox")
    else:
        rx = re.compile(r"^\s*[-*] \[.\]\s*\*\*" + re.escape(task) + r"(?![A-Za-z0-9.-])")
        idx = next((i for i, l in enumerate(lines) if rx.match(l)), None)
        rf.need(idx is not None, f"handoff_task {ht!r}: no checkbox **{task}** in {os.path.basename(f)}")
    state = tl.L1.CHECKBOX.match(lines[idx]).group(2)
    closed = f"handoff_task {ht!r}: the box is [{state}], not open; a row serves an open task"
    if problems is not None and state != " ":
        problems.append(closed)
    else:
        rf.need(state == " ", closed)
    txt, ch = tl.L1.block(lines, idx)
    return path, idx + 1, txt, ch


def box_identity_findings(spec, path, txt, repo=None):
    """Handoff standard §2.2/§5: the box's IDENTITY is text_sha (first line). Records spec["handoff_task_sha"] on first
    publish; REFUSES a republish/repair whose box first line changed since (refine = new ID, never an edit). Cross-checks
    `.box-index.json` (gitignored, rebuilt on read): WARN when the index knows the box as frozen / roll-up / gated /
    held, or the ID's indexed text_sha differs from the live line. A `file.md:LINE` handoff_task WARNS (use the ID)."""
    import sys as _sys
    root = repo or REPO
    _sys.path.insert(0, os.path.join(root, "scripts", "handoffs"))
    import box_index as _bi
    first = txt.split("\n")[0]
    sha = _bi.text_sha(first)
    refuse, warn = [], []
    old = spec.get("handoff_task_sha")
    if old and old != sha:
        refuse.append(f"box identity changed: handoff_task_sha {old} recorded at publish, live first line hashes to "
                      f"{sha} — a box's first line is immutable once rowflow-bound; refine it as a NEW ID "
                      f"(handoff_box.py refine) and point handoff_task there")
    spec["handoff_task_sha"] = sha
    task = str(spec.get("handoff_task") or "").partition(":")[2].strip()
    if task.isdigit():
        warn.append("handoff_task names a LINE; write `<file>.md:<TASK-ID>` (handoff standard §5: lines are hints)")
    try:
        doc = _bi.load(root, regenerate=False)   # never rebuild inside the rowflow view; read what is there
    except Exception:  # noqa: BLE001 — the index is advisory here
        doc = {}
    note = _bi.stale_note(doc, "publish_row") if hasattr(_bi, "stale_note") else None
    if note:                                     # C0.2: never silently read zero boxes
        if doc.get("stale"):
            warn.append(note)                    # a copy exists but is stale / its rebuild failed
        else:
            print(note, file=_sys.stderr)        # never built (fresh tree): logged, not a publish warning
    if doc.get("stale") and not doc.get("boxes"):
        doc = {}
    bid = _task_lint().L1.head_id(first)
    name = os.path.basename(path)
    rec = None
    for k, r in (doc.get("boxes") or {}).items():
        if os.path.basename(r.get("file", "")) == name and (r.get("text_sha") == sha or (bid and r.get("id") == bid)):
            rec = r
            if r.get("text_sha") == sha:
                break
    if doc and rec is None:
        warn.append(f"box not found in .box-index.json ({name} sha {sha})")
    elif rec is not None:
        if rec.get("text_sha") != sha:
            warn.append(f".box-index.json has {bid} with text_sha {rec.get('text_sha')} != live {sha} (index stale?)")
        if rec.get("state") in ("frozen", "rollup", "needs-owner"):
            warn.append(f"box state is {rec['state']} in .box-index.json"
                        + (f" (frozen until: {rec.get('frozen_until')})" if rec.get("frozen_until") else ""))
        if rec.get("gate_open"):
            warn.append(f"box gate still open: {', '.join(rec.get('gate') or [])}")
        if rec.get("holds"):
            warn.append(f"box under operator hold(s): {', '.join(rec['holds'])}")
    return refuse, warn


NONINF_REFUSE_BASES = ("explicit", "deliverable")
# launcher payloads that are never inference: a repo indexer holding a compute grant (gitnexus analyze held 96 cores).
# Kernel builds are deliberately absent: a build-then-bench row is legitimate compute.
NONINF_PAYLOAD_RX = re.compile(r"(?:^|[\s;&|/(])(?:gitnexus\s+analyze|gitnexus-analyze\.sh)\b", re.I)


def noninference_payload(launcher):
    """(file, line) when the launcher or a script it runs is a known non-inference payload (indexer, install, build)."""
    for f, txt in executed_texts(launcher).items():
        for ln in txt.splitlines():
            if ln.lstrip().startswith("#"):
                continue
            if NONINF_PAYLOAD_RX.search(ln):
                return f, ln.strip()[:160]
    return None


def check_task_lint(spec, repo=None):
    """BRF-T6-1, relaxed (operator 2026-11-03): refuse only (1) a box that does not resolve to a real open task (task_box),
    (2) a box with no model/build identity, (3) a box with no stop rule. Every other finding is a WARNING: printed, and
    recorded in the row's publish record as spec["publish_warnings"] (-> ready/<id>.json). Returns the warnings."""
    closed = []
    path, ln, txt, ch = task_box(spec, repo, problems=closed)
    tl = _task_lint()
    refuse, warn = tl.publish_findings(txt, ch)
    refuse, warn = closed + list(refuse), list(warn)
    ident_refuse, ident_warn = box_identity_findings(spec, path, txt, repo)
    refuse += ident_refuse
    warn += ident_warn
    # RTG-100 "Rows published with a non-inference payload as compute rows" (operator 2026-11-10): a compute row whose box
    # is CONFIDENTLY non-inference (explicit [non-inference]/[operator-decision]/[blocked-external] tag, or the deliverable
    # validator) is refused; the advisory regex guess stays a warning.
    if str(spec.get("kind") or "compute") == "compute":
        sc = tl.score2(txt, ch)
        cls, basis = sc["class"], sc["class_basis"]
        if cls != "inference" and basis in NONINF_REFUSE_BASES:
            refuse = list(refuse) + [f"class {cls} ({basis}): a non-inference payload cannot be a compute row; do the work "
                                     f"in the owner's turn, or tag the box [inference] if it really measures something"]
            warn = [w for w in warn if not w.startswith("class ")]
    rf.need(not refuse, f"task_lint publish REFUSED {os.path.basename(path)}:{ln} ({spec.get('handoff_task')}):\n  - "
            + "\n  - ".join(refuse) + f"\nFIX: edit the box at {path}:{ln} as listed above, then re-run publish_row.py")
    if hasattr(tl, "DONE_WHEN_TEXT") and not tl.DONE_WHEN_TEXT.search(txt):   # gate rehearsal 2026-11-25: warn, never refuse
        warn.append("box states no `· done when:` line (the tick has no test); add it with handoff_box.py")
    warn = [f"{os.path.basename(path)}:{ln}: {w}" for w in warn]
    for w in warn:
        print(f"WARN task_lint {w}")
    if warn:
        spec["publish_warnings"] = warn
    else:
        spec.pop("publish_warnings", None)
    return warn


# ---------------------------------------------------------------- publish preflight (pipeline audit 2026-11-10 #4)
# Each trip-up below cost a published, queued, placed smoke (or a whole run) plus an agent round-trip; each is decidable
# before the smoke by running a command the row already declares, once, bounded. Operator 2026-11-10 scope "Publish-time
# checks". Refusals raise rf.Refused (publish exits 2, nothing published, no compute spent); warnings are printed and
# recorded in publish_warnings.
PREFLIGHT_TIMEOUT_S = 30
ENV_CLEAN_RX = re.compile(r"\benv\s+-i\b|\benv\s*=\s*\{|\benv\s*=\s*dict\(")
NEW_SESSION_RX = re.compile(r"\bstart_new_session\s*=\s*True\b")
VERDICT_BY = ("agent",)


def _churn_mod(name):
    """A bin/churn module: installed beside bin/rowflow (compute-flags/bin/churn) or in the checkout (scripts/coordination/churn)."""
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "churn")
    if d not in sys.path:
        sys.path.insert(0, d)
    return __import__(name)


def check_supersedes(spec, flags):
    """AK RCA 2026-11-24 item 4: WARN (SUPERSEDES_ENFORCE: refuse) when spec.supersedes omits a live lower -rN of its family."""
    try:
        missing, msg = supersedes_check.check(spec, flags)
    except Exception as e:  # noqa: BLE001 - a scan error never blocks a publish while warn-first
        print(f"WARN supersedes check: {type(e).__name__}: {e}")
        return {}
    if msg:
        rf.need(not supersedes_check.SUPERSEDES_ENFORCE, msg)
        _warn(spec, msg)
    return missing


def _warn(spec, w):
    print(f"WARN {w}")
    pw = list(spec.get("publish_warnings") or [])
    if w not in pw:
        spec["publish_warnings"] = pw + [w]


def _rule_metrics(ast, out=None):
    out = [] if out is None else out
    if ast and ast[0] == "cmp":
        out.append(f"{ast[1]} {ast[2]} {ast[3]:g}")
    elif ast:
        for sub in ast[1:]:
            _rule_metrics(sub, out)
    return out


def check_decision_rule(spec):
    """A rule auto_file can check (file_result.parse, as auto_file.machine_checkable) files itself; prose needs a
    hand-written verdict, so the author must say so up front: "verdict_by": "agent" plus an owner. Returns the parsed
    checks ([] = prose with verdict_by agent)."""
    fr = _churn_mod("file_result")
    rule = str(spec.get("decision_rule") or "")
    try:
        checks = _rule_metrics(fr.parse(rule))
    except fr.RuleError as e:
        vb = str(spec.get("verdict_by") or "").strip()
        rf.need(vb in VERDICT_BY and str(spec.get("owner") or "").strip(),
                f"decision_rule is prose, not machine-checkable ({e}): auto_file cannot file this run and it would wait as "
                f"NEEDS-AGENT-VERDICT. FIX: write it as `<metric> <op> <number>` joined by and/or (e.g. `tps >= 10 and "
                f"ppl_delta <= 0.01`, metrics read from result_path), or add \"verdict_by\": \"agent\" to the spec - then the "
                f"owner ({spec.get('owner') or 'set spec.owner'}) files the verdict after the run with "
                f"`file_result.py {spec.get('id')} --verdict-json <verdict>`")
        print(f"DECISION-RULE prose; verdict_by agent: owner {spec.get('owner')} files the verdict by hand after the run")
        return []
    print(f"DECISION-RULE machine-checkable; auto_file will check: {'; '.join(checks)} (read from {spec.get('result_path')})")
    return checks


def preflight_env(spec, flags):
    """The smoke's environment (rowflow.dryrun_run) for this row, minus every FILLER_SMOKE* variable: the commands are
    asked about the job as it stands, not about a smoke."""
    rid = str(spec.get("id") or "")
    dd = rf.dry_dir(flags, rid)
    decl = str(spec.get("shape") or "").strip()
    regions = str(spec.get("regions") or ("mi210_0,0-47" if decl == "half-gpu" else
                                          "mi210_0,136-143" if spec.get("lane") == "gpu" else "any-cpu-quarter"))
    try:
        ws = rf.ws58_cpus(regions)
    except Exception:  # noqa: BLE001 - abstract regions have no cpu list yet
        ws = ""
    env = dict(os.environ, FILLER_DRYRUN="1", FILLER_DRYRUN_DIR=dd, FILLER_STATE_DIR=os.path.join(dd, "state"),
               FILLER_FLAGS_DIR=flags, FILLER_GRANTS_DIR=os.path.join(dd, "grants"), FILLER_POLL="5",
               FILLER_OWNER=str(spec.get("owner") or ""), FILLER_EST_WALL_S=str(spec.get("estimate_s") or ""),
               FILLER_DRYRUN_ONE_QUARTER="0", WS58_REGIONS=rf.ws58_cpu_list(ws), WS58_CPUS=rf.ws58_cpu_list(ws), FILLER_ID=rid,
               FILLER_RESIDENCY_FILE=os.path.join(dd, rf.SMOKE_RESIDENCY_FILE))
    return {k: v for k, v in env.items() if not k.startswith("FILLER_SMOKE")}


def run_bounded(cmd, cwd, env, timeout=None):
    """(rc, first output line); rc None = could not be judged (timeout / unrunnable). Never reads stdin."""
    timeout = timeout or PREFLIGHT_TIMEOUT_S
    try:
        r = subprocess.run(["bash", "-c", cmd], cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout}s"
    except OSError as e:
        return None, f"could not run: {e}"
    first = next((ln.strip() for ln in r.stdout.decode(errors="replace").splitlines() if ln.strip()), "")
    return r.returncode, first[:160]


def env_clean_hits(spec):
    """(file, what) for each job file smoke_branch_files scans (rowflow.smoke_scan_files) that cleans the environment
    without passing FILLER_ID on, or starts a new session."""
    launcher = os.path.abspath(str(spec.get("launcher") or ""))
    try:
        files = rf.smoke_scan_files({"launcher": {"path": launcher}})
    except Exception:  # noqa: BLE001 - publish reports a launcher defect itself
        return []
    hits = []
    for f in files:
        try:
            if os.path.getsize(f) > rf.SMOKE_SCAN_MAX_BYTES:
                continue
            txt = "\n".join(ln for ln in open(f, errors="replace").read().splitlines() if not ln.lstrip().startswith("#"))
        except OSError:
            continue
        m = ENV_CLEAN_RX.search(txt)
        if m and "FILLER_ID" not in txt:
            hits.append((f, f"`{m.group(0)}` (no FILLER_ID passthrough)"))
        m = NEW_SESSION_RX.search(txt)
        if m:
            hits.append((f, f"`{m.group(0)}`"))
    return hits


_ROW_ID_SEG = re.compile(r"[A-Za-z0-9][\w.-]*-2026[01]\d{3}(?:[-_][\w.-]*)?")


def _under(p, root):
    root = os.path.normpath(root)
    return bool(root) and (os.path.normpath(p) == root or os.path.normpath(p).startswith(root + "/"))


def other_row_dirs(flags, rid):
    """{dir: row id} of every OTHER row with a manifest (ready/<id>.json or dryrun/<id>/unpublished.json): its
    scratch_root (when under the tmp root) and its dryrun dir. Used by F8: only these are refused."""
    out = {}
    if not flags:
        return out
    mans = glob.glob(os.path.join(flags, "ready", "*.json")) + glob.glob(os.path.join(flags, "dryrun", "*", "unpublished.json"))
    for m in mans:
        oid = os.path.basename(m)[:-5] if os.path.basename(m) != "unpublished.json" else os.path.basename(os.path.dirname(m))
        if oid == rid:
            continue
        d = rf.load_json(m) or {}
        sr = str(d.get("scratch_root") or "")
        if sr.startswith(rf.TMP) and os.path.normpath(sr) != os.path.normpath(rf.TMP):
            out[os.path.normpath(sr)] = oid
        out[os.path.normpath(rf.dry_dir(flags, oid))] = oid
    return out


def path_provenance_refusal(spec, cmds, warn=None, flags=None):
    """F8 (AK audit B8): absolute paths under the scratch root a smoke_predicate / --complete-cmd / --precond-cmd names.
    REFUSED only when the path lies inside ANOTHER row's scratch_root or dryrun dir, per that row's manifest
    (ready/<id>.json or dryrun/<id>/unpublished.json; review S2) - a predicate must test this run. A path outside the
    row's own dirs that is not another row's (a shared input corpus such as lsa-quality-screen-20261106/, or a path
    naming a row id with no manifest) is a WARN. Declared inputs are quiet: `expects_created: [paths]` and the existing
    `scratch_inputs` ([{path relative to scratch_root}]). A not-yet-existing path in the row's own dirs is a WARN too
    (never for --complete-cmd: a completion marker is absent until its run ends). Paths outside the tmp root are not
    judged. Returns the refusal text, or None; warnings are appended to `warn`."""
    rid = str(spec.get("id") or "")
    stem = rf.id_stem(rid) if rid else ""
    launcher = os.path.abspath(str(spec.get("launcher") or ""))
    sroot = str(spec.get("scratch_root") or "")
    own = [sroot, os.path.dirname(str(spec.get("result_path") or "")), os.path.dirname(launcher)]
    own += [str(w) for w in (spec.get("_workdir"),) if w]
    own = [x for x in own if x.startswith(rf.TMP) and os.path.normpath(x) != os.path.normpath(rf.TMP)]
    exp = [os.path.normpath(str(x)) for x in (spec.get("expects_created") or [])]
    exp += [os.path.normpath(os.path.join(sroot, str(x.get("path")))) for x in (spec.get("scratch_inputs") or [])
            if isinstance(x, dict) and x.get("path") and sroot]
    others = None
    w = warn if warn is not None else []
    for kind, cmd in cmds:
        for p in rf._ABS_TOKEN.findall(cmd or ""):
            p = p.rstrip(",:")
            if not p.startswith(rf.TMP):
                continue
            declared = any(_under(p, e) for e in exp)
            fix = (f"FIX: point {kind} at this row's own output (under {own[0] if own else 'its scratch_root'}), or declare "
                   f"it under \"expects_created\" / \"scratch_inputs\"; then re-run publish_row.py")
            if not any(_under(p, r) for r in own):
                if others is None:
                    others = other_row_dirs(flags, rid)
                hit = next(((d, o) for d, o in others.items() if _under(p, d) and rf.id_stem(o) != stem), None)
                if hit and not declared:
                    return (f"{kind} `{cmd[:80]}` reads {p}, inside row {hit[1]}'s dir {hit[0]} (its manifest is published); "
                            f"another row's output can make it pass or fail - a predicate must test THIS run. {fix}")
                if not declared:
                    named = [seg for seg in p[len(rf.TMP):].split("/") if _ROW_ID_SEG.fullmatch(seg)
                             and not (seg == rid or seg.startswith(rid) or rf.id_stem(seg) == stem)]
                    w.append(f"provenance: {kind} reads {p}, outside this row's dirs"
                             + (f" (names {named[0]}, which has no published manifest)" if named else "")
                             + "; if it is a shared input, declare it under \"scratch_inputs\"/\"expects_created\" (publish continues)")
                continue
            exists = os.path.exists(p) or (any(c in p for c in "*?[") and glob.glob(p))
            if not exists and not declared and kind != "--complete-cmd":
                w.append(f"provenance: {kind} reads {p}, which does not exist yet; if the job creates it, declare "
                         f"\"expects_created\": [\"{p}\"] (publish continues)")
    return None


def warn_filed_replay(spec, flags, identity_spec=None):
    launcher = str(spec.get("launcher") or "")
    row = {"launcher": {"path": launcher}}
    identity = smoke_identity(identity_spec if identity_spec is not None else spec, row)
    if not identity:
        return
    row["smoke_identity"] = identity
    warning = rf.same_filed_result_warning(flags, str(spec.get("id") or ""), row, {"smoke_identity": identity})
    if warning:
        print("WARN " + warning)
        rf._keeper_log_line(flags, warning)


def preflight(spec, flags, rerun=False, identity_spec=None):
    """Run once each, bounded (PREFLIGHT_TIMEOUT_S), before anything is published: the decision-rule parse, the smoke
    predicate, the engine's --complete-cmd and --precond-cmd (in the engine's --workdir, with preflight_env), and the
    env-cleaning scan. Refuses: a prose rule without verdict_by agent; a smoke_predicate that already exits 0; a
    --complete-cmd that already exits 0 (unless rerun); a --precond-cmd that exits non-0. Warns: a check that could not be
    judged (timeout), env cleaning without FILLER_ID / start_new_session in the job files."""
    check_decision_rule(spec)
    launcher = os.path.abspath(str(spec.get("launcher") or ""))
    try:
        o = rf.parse_launcher(launcher)
    except Exception:  # noqa: BLE001 - rowflow.publish reports the launcher defect in its own words
        return
    wd = o.get("workdir") or "/"
    fmt0 = str(spec.get("result_format") or "")
    pred0 = spec.get("smoke_predicate") or (fmt0[len("custom:"):] if fmt0.startswith("custom:") else None)
    pwarn = []
    bad = path_provenance_refusal(dict(spec, _workdir=o.get("workdir")),
                                  [("smoke_predicate", pred0), ("--complete-cmd", o.get("complete_cmd")),
                                   ("--precond-cmd", o.get("precond_cmd"))], warn=pwarn, flags=flags)
    rf.need(not bad, bad)
    for w in pwarn:
        _warn(spec, w)
    for f, what in env_clean_hits(spec):
        _warn(spec, f"env-clean: {f} runs {what}; the keeper attributes the job's processes (and GPU residency) by "
                    "FILLER_ID, so a child that loses it reads as not the row's. FIX: pass FILLER_ID through (env -i "
                    "FILLER_ID=\"$FILLER_ID\" ..., env={..., \"FILLER_ID\": os.environ[\"FILLER_ID\"]}) and keep the child in "
                    "the job's session (publish continues)")
    if not os.path.isdir(wd):
        _warn(spec, f"preflight: engine --workdir {wd} does not exist; smoke_predicate/--complete-cmd/--precond-cmd not run "
                    "(the engine's `cd` would fail too)")
        return
    env = preflight_env(spec, flags)
    fmt = str(spec.get("result_format") or "")
    pred = spec.get("smoke_predicate") or (fmt[len("custom:"):] if fmt.startswith("custom:") else None)
    if pred:
        kind = "smoke_predicate" if spec.get("smoke_predicate") else "result_format custom:"
        rc, out = run_bounded(pred, wd, env)
        rf.need(rc != 0, f"{kind} `{pred[:80]}` already exits 0 BEFORE the launch, so it cannot see the smoke's progress "
                         "and the dry run would FAIL (no first progress possible). FIX: make it test this run's own output "
                         "(e.g. a record newer than $FILLER_SMOKE_T0), then re-run publish_row.py <spec.json>")
        if rc is None:
            _warn(spec, f"preflight: {kind} {out}; not judged")
    if o.get("complete_cmd"):
        rc, out = run_bounded(o["complete_cmd"], wd, env)
        if rc == 0 and not rerun:
            raise rf.Refused(f"nothing to do; already complete: the engine's --complete-cmd `{o['complete_cmd'][:100]}` exits 0 "
                             f"before any run (in {wd}), so the job would end reason=complete at once and be mislabelled "
                             "no-first-progress. FIX: file the existing result, or point --complete-cmd at THIS run's output, "
                             "or publish with --rerun to run it again anyway")
        if rc is None:
            _warn(spec, f"preflight: --complete-cmd {out}; not judged")
    if o.get("precond_cmd"):
        rc, out = run_bounded(o["precond_cmd"], wd, env)
        rf.need(rc in (0, None), f"--precond-cmd `{o['precond_cmd'][:100]}` exits {rc} now ({out or 'no output'}): the admission "
                                 "gate refuses it rc=12 and PARKS the row at its first grant. FIX: make the precondition true "
                                 "(build or fetch it in your turn), then re-run publish_row.py")
        if rc is None:
            _warn(spec, f"preflight: --precond-cmd {out}; not judged (the gate admits a timed-out precond too)")
    warn_filed_replay(spec, flags, identity_spec)


def row_preflight(spec, flags):
    """D9-ack 2026-11-24 deterministic preflight (preflight.py, every owner): WARN-first; only a check switched on in
    preflight.PREFLIGHT_ENFORCE refuses. Findings land in publish_warnings like every other publish warning."""
    import preflight as PF
    PF.publish_check(spec, flags, warn=lambda w: _warn(spec, w))
    try:   # AK bug 2026-11-24: WARN-only COMPLETE-REGEX-EXCLUDES-DECIDE
        import complete_check
        for w in complete_check.warnings(spec):
            _warn(spec, w)
    except Exception as e:  # noqa: BLE001 - advisory check never blocks a publish
        print(f"WARN complete_check skipped: {type(e).__name__}: {e}", file=sys.stderr)


def publish_rehearsal(spec, flags):
    """Inspect launch inputs without executing any row code or accessing the GPU.

    Dynamic shell/Python expressions cannot be evaluated safely; report them as
    unverified rather than claiming that the server would successfully start.
    """
    import preflight as PF
    rf.need(PUBLISH_REHEARSAL in ('warn', 'enforce'), "invalid PUBLISH_REHEARSAL mode")
    findings = []

    def fail(message):
        findings.append(message)

    row = PF.Row(spec)
    launcher = str(spec.get("launcher") or "")
    try:
        info = rf.parse_launcher(launcher)
    except (OSError, ValueError, IndexError, StopIteration, rf.Refused) as e:
        fail(f"launcher parse: {e}")
        info = {}
    for level, code, message in PF.check_store(row, {"paths_only": True}):
        if level == "FAIL":
            fail(f"{code}: {message}")
    for level, code, message in PF.check_model(row, {}):
        if level == "FAIL":
            fail(f"{code}: {message}")

    for label, path in (("engine", info.get("engine")), ("workdir", info.get("workdir"))):
        if path and "$" not in path and not os.path.exists(path):
            fail(f"{label} path missing: {path}")
    for field in ("cmd", "complete_cmd", "precond_cmd"):
        try:
            tokens = shlex.split(info.get(field) or "")
        except ValueError as e:
            fail(f"{field} parse: {e}")
            continue
        for index, token in enumerate(tokens):
            if (token.startswith("/") and "$" not in token and
                    (index == 0 or token.endswith((".py", ".sh"))) and not os.path.exists(token)):
                fail(f"{field} path missing: {token}")

    launch_text = row.sh.get(os.path.basename(launcher), "")
    env = preflight_env(spec, flags)
    assigned = set(re.findall(r"^\s*(?:export\s+)?([A-Za-z_]\w*)=", launch_text, re.M))
    for name in sorted(set(re.findall(r"\$\{([A-Za-z_]\w*):\?[^}]*\}", launch_text)) - assigned):
        if not env.get(name):
            fail(f"required environment variable {name} is unset")

    seal = os.path.join(row.dir, "SOURCE.sha256")
    if os.path.isfile(seal) or "SOURCE.sha256" in launch_text:
        try:
            with open(seal, encoding="utf-8") as f:
                lines = f.read().splitlines()
            if not lines:
                fail("SOURCE.sha256 is empty")
            for line in lines:
                match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
                if not match:
                    fail(f"SOURCE.sha256 malformed entry: {line[:100]!r}")
                    continue
                path = os.path.join(row.dir, match.group(2))
                try:
                    # Source seals should not hash model weights during publish.
                    if os.path.getsize(path) > 16 * 1024 * 1024:
                        fail(f"SOURCE.sha256 entry too large to rehearse: {path}")
                    elif PF._sha256(path) != match.group(1).lower():
                        fail(f"SOURCE.sha256 mismatch: {path}")
                except OSError as e:
                    fail(f"SOURCE.sha256: {path}: {e}")
        except (OSError, UnicodeError) as e:
            fail(f"SOURCE.sha256: {e}")

    argvs = []
    ref = spec.get("served_ref")
    if isinstance(ref, dict) and "argv" in ref:
        argvs.append(("served_ref.argv", ref["argv"]))
    for name, source in row.code.items():
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            fail(f"{name} syntax: {e}")
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Load)
                    and isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name)
                    and node.value.value.id == "os" and node.value.attr == "environ"
                    and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str)
                    and not env.get(node.slice.value)):
                _warn(spec, f"publish-rehearsal: {name} reads environment variable {node.slice.value}; "
                            "its value at that point is unverified")
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SERVER_ARGV" for t in node.targets):
                try:
                    argvs.append((f"{name}:SERVER_ARGV", ast.literal_eval(node.value)))
                except (ValueError, TypeError):
                    _warn(spec, f"publish-rehearsal: {name}:SERVER_ARGV is dynamic; server argv unverified")
    for name, source in row.sh.items():
        for line in re.sub(r"\\\n", " ", source).splitlines():
            if "llama-server" not in line or line.lstrip().startswith("#"):
                continue
            try:
                tokens = shlex.split(line, comments=True)
            except ValueError as e:
                fail(f"{name} server argv parse: {e}")
                continue
            start = next((i for i, t in enumerate(tokens) if t.endswith("llama-server")), None)
            if start is not None:
                argvs.append((f"{name}:server", tokens[start:]))
    for name, argv in argvs:
        if not isinstance(argv, (list, tuple)) or not argv or not all(isinstance(x, str) and x for x in argv):
            fail(f"{name} must be a nonempty list of nonempty strings")
            continue
        binary = argv[0]
        if os.path.isabs(binary) and not os.path.isfile(binary):
            fail(f"{name} binary missing: {binary}")
        elif os.path.isabs(binary) and not os.access(binary, os.X_OK):
            fail(f"{name} binary not executable: {binary}")
        elif not os.path.isabs(binary) and "$" not in binary and not shutil.which(binary):
            fail(f"{name} binary not found in PATH: {binary}")
        if any("$" in x or "{" in x.replace("{PORT}", "").replace("{SLOTDIR}", "") for x in argv):   # ak_gate fills these
            _warn(spec, f"publish-rehearsal: {name} contains dynamic arguments; server argv unverified")
        for i, token in enumerate(argv[1:], 1):
            if token in ("-m", "--model", "-t", "--threads", "--port", "--host") and (i + 1 == len(argv) or argv[i + 1].startswith("--")):
                fail(f"{name} missing value for {token}")
            if token in ("-m", "--model") and i + 1 < len(argv):
                model = argv[i + 1]
                if os.path.isabs(model) and not os.path.isfile(model):
                    fail(f"{name} model missing: {model}")
            if token.startswith("--model="):
                model = token.partition("=")[2]
                if not model or (os.path.isabs(model) and not os.path.isfile(model)):
                    fail(f"{name} model missing: {model or '(empty)'}")
    if not argvs and ("llama-server" in row.codetext or "llama_server" in row.codetext):
        _warn(spec, "publish-rehearsal: server argv is dynamic or unavailable; server start unverified")
    for message in dict.fromkeys(findings):
        if PUBLISH_REHEARSAL == 'warn':
            _warn(spec, f"publish-rehearsal: {message} (would refuse if enforced)")
    if findings and PUBLISH_REHEARSAL == 'enforce':
        raise rf.Refused("publish-rehearsal: " + "; ".join(dict.fromkeys(findings)))


def smoke_cpus_of(spec):
    """D9 2026-11-18 SMOKE-CPUS: the spec's optional smoke_cpus (an int SMOKE_CPUS..SMOKE_CPUS_MAX), default SMOKE_CPUS.
    Big-model smokes should test plumbing only (latency pre-check plus one answered request), not the full workload;
    widen with smoke_cpus only when even plumbing cannot finish on 4 cores."""
    v = spec.get("smoke_cpus")
    if v is None:
        return rf.SMOKE_CPUS
    rf.need(isinstance(v, int) and not isinstance(v, bool) and rf.SMOKE_CPUS <= v <= rf.SMOKE_CPUS_MAX,
            f"smoke_cpus {v!r} must be an integer {rf.SMOKE_CPUS}..{rf.SMOKE_CPUS_MAX}. FIX: smoke plumbing only (latency "
            "pre-check plus one answered request); widen only when that cannot finish on 4 cores")
    return v


def smoke_regions(lane, regions, flags, n=None):
    """Where an immediate (--smoke-now) smoke runs: GPU rows on their own regions, CPU rows on 4 genuinely free cores of
    the keeper's snapshot (rowflow.host_snapshot: region-lock, open grants, live smokes). None = nothing free now."""
    if lane == "gpu":
        return regions
    _, free, _ = rf.host_snapshot(flags)
    return rf.pick_smoke_cpus(free, n or rf.SMOKE_CPUS)


def queue_cpu_smoke(flags, rid, spec, smoke_s, why=""):
    """Operator 2026-11-05: the smoke is a keeper-scheduled filler. Unpublish until PASS and queue it; the allocator
    places it in the next free slot. Queued is not a failure. `cpus` = the spec's smoke_cpus (D9 2026-11-18)."""
    unpublish(flags, rid)
    rf.atomic_json(rf.smoke_queued_path(flags, rid), {"id": rid, "smoke_s": smoke_s, "cpus": smoke_cpus_of(spec), "spec": spec,
                                                      "queued_at": rf.now_iso()})
    print(f"queued for smoke{why}; the keeper runs it in the next free slot; your row becomes ready on PASS "
          f"(status: {rf.dry_dir(flags, rid)}/launcher.out) — move to your next task ({rid})")


def run_queued_smoke(flags, rid, regions):
    """The keeper's detached runner for ONE placed CPU smoke (publish_row.py --run-smoke). PASS/FAIL dequeue; WAIT (lock
    contention, a held host) leaves it queued for the next tick."""
    q = rf.smoke_queued_path(flags, rid)
    qd = rf.load_json(q) or {}
    try:
        up = unpublished_path(flags, rid)
        if os.path.exists(up):
            os.replace(up, rf.ready_path(flags, rid))
        try:
            v, msg = run_smoke(flags, rid, regions, int(qd.get("smoke_s") or SMOKE_TIMEOUT_S))
            if v == "PASS":
                row = rf.load_json(rf.ready_path(flags, rid))
                rf.need(row is not None, f"queued smoke {rid} lost its ready manifest")
                rf.supersede(flags, row)
                file_if_complete(flags, rid, row)
        except Exception as e:  # noqa: BLE001
            # keeper-hotfix 2026-11-05: a harness exception is not the row's verdict - WAIT (requeued, bounded), never FAIL
            v, msg = "WAIT", f"harness exception {type(e).__name__}: {e}"
        if v == "WAIT":   # bounded retry: the SMOKE_MAX_WAITS-th WAIT becomes FAIL reason=never-started
            row = rf.load_json(rf.ready_path(flags, rid)) or rf.load_json(unpublished_path(flags, rid))
            v = rf.smoke_wait_or_fail(flags, rid, row, msg[:200], log=print)
        print(f"SMOKE {v} {rid} on {regions}: {msg} (log: {os.path.join(rf.dry_dir(flags, rid), 'launcher.out')})")
        if v != "WAIT" and os.path.exists(q):
            os.remove(q)
        return v
    finally:
        try:
            os.remove(rf.smoke_placed_path(flags, rid))
        except OSError:
            pass


def retire_old_verdicts(flags, rid):
    """ws58 2026-11-02: a publish is a FRESH smoke. An old FAIL memo (or PASS) must never stand in for this smoke's result
    (codex-ni-s18: a 00:07Z FAIL was re-reported at 10:4xZ), so earlier verdicts move to dryrun/<id>/superseded/<ts>/."""
    dd = rf.dry_dir(flags, rid)
    old = rf.fail_paths(flags, rid) + ([rf.pass_path(flags, rid)] if os.path.exists(rf.pass_path(flags, rid)) else [])
    rf.rotate_launcher_out(flags, rid)   # AK audit B13: the superseded attempt keeps its launcher.out (launcher.out.<attempt>)
    if not old:
        return
    dst = os.path.join(dd, "superseded", dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    os.makedirs(dst, exist_ok=True)
    for p in old:
        os.replace(p, os.path.join(dst, os.path.basename(p)))


def supersede_prior_attempts(flags, rid):
    """Operator 2026-11-07: publishing <lineage>-rN files every earlier ended-unfiled attempt as SUPERSEDED-BY <rid> and reclaims
    its scratch (shared-scratch guard + filing-no-reclaim.globs apply); ready/.withdrawn attempts are filed WITHDRAWN. Never raises."""
    try:
        for d in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "churn"),):
            if d not in sys.path:
                sys.path.insert(0, d)
        import filing
        return filing.supersede_on_publish(flags, rid)
    except BaseException as e:  # noqa: BLE001
        print(f"WARN supersede_prior_attempts {rid}: {type(e).__name__}: {e}")
        return None


def unpublished_path(flags, rid): return os.path.join(rf.dry_dir(flags, rid), "unpublished.json")


def unpublish(flags, rid):
    """ws58 2026-11-02: ready/<id>.json exists only for a smoke PASS. A refused/failed smoke moves the manifest to
    dryrun/<id>/unpublished.json (kept for --repair), so nothing outside the owner's turn sees an unsmoked row."""
    rp = rf.ready_path(flags, rid)
    if os.path.exists(rp):
        os.makedirs(rf.dry_dir(flags, rid), exist_ok=True)
        os.replace(rp, unpublished_path(flags, rid))


def queued_path(flags, rid): return os.path.join(rf.dry_dir(flags, rid), "GPU-SMOKE-QUEUED.json")


def gpu_busy(flags):
    """Operator 2026-11-02: a GPU smoke never loads a model onto the MI210 while a GPU job runs (OOM, timing skew).
    Busy = a live grant holds gpu-quiet, a region-lock holder exists on gpu-quiet, or a queued-smoke batch is running."""
    if rf.rl_status().get(rf.GPU, ("free",))[0] != "free":
        return True
    return rf.gpu_batch_running(flags) or any(rf.GPU in g["holds"] for g in rf.open_grants(flags))


def smoke_identity(spec, row):
    """A reusable PASS is bound to the complete submitted spec and referenced code."""
    launcher = (row.get("launcher") or {}).get("path")
    job = rf.job_sha(launcher) if launcher else None
    if not job:
        return None
    encoded = json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    return {"spec_sha256": hashlib.sha256(encoded).hexdigest(), "job_sha256": job}


# Operator 2026-11-24 ("fix pipeline robustness"): a republish that differs from the live ready manifest ONLY in
# priority_rank (+ RERANK_COSMETIC) routes to rowflow.rerank_row - no re-smoke, no "already exits 0" refusal.
RERANK_COSMETIC = ("priority_rank", "notes", "publish_warnings")


def _norank(spec):
    return {k: v for k, v in (spec or {}).items() if k not in RERANK_COSMETIC}


def norank_sha(spec):
    return hashlib.sha256(json.dumps(_norank(spec), sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def rank_only_change(spec, flags):
    """The live ready manifest when `spec` (the SUBMITTED spec) equals the one it was published from except for
    RERANK_COSMETIC and the row is ungranted with its PASS; else None. Rows published before this change carry no
    spec_sha256_norank: then only priority_rank may differ (the spec, with the original rank put back, must reproduce
    the manifest's smoke_identity)."""
    rid = str((spec or {}).get("id") or "")
    if not rid:
        return None
    row = rf.load_json(rf.ready_path(flags, rid))
    if row:
        if not os.path.exists(rf.pass_path(flags, rid)):
            return None
    else:   # smoke-pending row: manifest in dryrun/<id>/unpublished.json, no PASS yet
        row = rf.load_json(unpublished_path(flags, rid))
        if row and rf.smoke_failed_line(flags, rid):
            return None   # failed smoke: not pending; the normal publish path decides
    if not row or os.path.exists(os.path.join(flags, "grants", rid + ".grant")):
        return None
    if str(row.get("owner") or "") != str(spec.get("owner") or ""):
        return None
    if rf.row_rank(spec) == rf.row_rank(row):
        return None   # nothing to rerank: the normal publish path decides
    if row.get("spec_sha256_norank"):
        if row["spec_sha256_norank"] != norank_sha(spec):
            return None
        ident = smoke_identity(spec, row)
        return row if ident and (row.get("smoke_identity") or {}).get("job_sha256") == ident["job_sha256"] else None
    ident = row.get("smoke_identity")
    if not isinstance(ident, dict):
        return None
    hist = row.get("rerank_history") or []
    orig = hist[0].get("old") if hist else row.get("priority_rank")
    for cand in ({**spec, "priority_rank": orig}, {k: v for k, v in spec.items() if k != "priority_rank"}):
        if smoke_identity(cand, row) == ident:
            return row
    return None


def route_rerank(spec, flags, log=print):
    """(old, new) when the republish was a rank-only change and was applied as a rerank; None otherwise."""
    row = rank_only_change(spec, flags)
    if not row:
        return None
    log(f"REPUBLISH-AS-RERANK {spec['id']}: only priority_rank changed ({row.get('priority_rank')} -> "
        f"{spec.get('priority_rank')}); no re-smoke, PASS kept")
    return rf.rerank_row(flags, spec["id"], spec.get("priority_rank", 100), str(spec.get("owner")),
                         "republish-rank-only", log=log, via="publish_row")


def smoke_strikes_path(flags, rid):
    return os.path.join(rf.dry_dir(flags, rid), "SMOKE-STRIKES.json")


def smoke_unpark_sha(flags, rid):
    path = rf.unpark_path(flags, rid)
    try:
        st = os.stat(path)
        return f"{st.st_ino}:{st.st_mtime_ns}:{rf.sha256(path)}"
    except OSError:
        return None


def smoke_strikes(flags, rid):
    rec = rf.load_json(smoke_strikes_path(flags, rid)) or {}
    if rec and smoke_unpark_sha(flags, rid) != rec.get("unpark_sha256"):
        return {}
    return rec


def record_smoke_outcome(flags, rid, verdict, msg):
    if verdict == "WAIT":
        return
    rec = smoke_strikes(flags, rid)
    fails = rf.fail_paths(flags, rid) if verdict == "FAIL" else []
    failure_sha = f"{fails[-1]}:{rf.sha256(fails[-1])}" if fails else None
    if failure_sha and failure_sha == rec.get("failure_sha256"):
        return  # another caller observed the same locked smoke verdict
    n = 0 if verdict in ("PASS", "RESULT") else int(rec.get("count") or 0) + 1   # RESULT: a terminal smoke verdict, no strike
    reason = f"PARKED-3STRIKE: {n} consecutive smoke failures; owner can clear with rowflow.py unpark {rid}" if n >= 3 else ""
    rf.atomic_json(smoke_strikes_path(flags, rid), {"id": rid, "count": n, "updated_epoch": time.time(),
                                                   "reason": reason, "last_failure": msg if n else None,
                                                   "unpark_sha256": smoke_unpark_sha(flags, rid), "failure_sha256": failure_sha})
    if reason:
        print(f"{reason}: {msg}")
    record_family_outcome(flags, rid, verdict, msg, failure_sha)


def record_family_outcome(flags, rid, verdict, msg, failure_sha=None):
    """AK waste audit R2/R6: the FAMILY counter (family_strikes), keyed by id_stem, survives -rN and job sha changes."""
    try:
        import family_strikes as fs
        m = fs.manifest_of(flags, rid)
        harness_failure = False
        if verdict == "RESULT":
            result = rf.load_json(rf.smoke_result_path(flags, rid)) or {}
            fc = rf._failclass_mod()
            harness_failure = bool(fc and fc.classify_result(result).side == "harness")
            if not harness_failure:
                fs.record_clear(flags, rid, verdict)
        elif verdict == "PASS":
            fs.record_clear(flags, rid, verdict)
        elif verdict == "FAIL":
            if failure_sha:
                failure = fs._failure_receipt(flags, rid, failure_sha) or {}
            else:
                fails = rf.fail_paths(flags, rid)
                failure = (rf.load_json(fails[-1]) or {}) if fails else {}
            classification = failure.get("failclass") or {}
            if isinstance(classification, dict) and classification.get("side") == "harness":
                harness_failure = True
                print(f"FAMILY-STRIKES {rid}: harness failure; no family strike")
            else:
                rec = fs.record_strike(flags, rid, "smoke", msg, key=failure_sha, manifest=m)
                why = fs.park_reason(flags, fs.stem_of(rid))
                if why:
                    print(f"PARKED-FAMILY {why} (strikes={rec['count']})")
                    rf.notify.emit(flags, "family-parked", rid, failure_sha or rid, why, "warning",
                                   str(m.get("owner") or rec.get("owner") or ""),
                                   {"family": fs.stem_of(rid), "count": rec["count"]})
        if verdict in ("PASS", "RESULT", "FAIL") and fs.is_gpu(m) and not harness_failure:
            fs.record_gpu_smoke(flags, rid, verdict, failure_sha=failure_sha)
    except rf.Refused:
        raise
    except Exception as ex:  # noqa: BLE001 - the per-id counter above still holds
        print(f"FAMILY-STRIKES {rid}: record failed: {type(ex).__name__}: {ex}")


SMOKE_BUSY_MARK = "not run twice"   # rowflow.dryrun_run's WAIT text when another runner holds dryrun/<id>/SMOKE.lock


def run_smoke(flags, rid, regions, smoke_s, keep_on_wait=False, wait_s=None):
    """THE dry run: (verdict, msg); the manifest survives only a PASS - and a WAIT under keep_on_wait (the GPU batch: a
    ready/ manifest it did not move there belongs to a live concurrent smoke, ak-gap-1-step1-gpu-20261119)."""
    v, msg = "FAIL", "smoke did not run"
    try:
        strikes = smoke_strikes(flags, rid)
        if int(strikes.get("count") or 0) >= 3:
            return "FAIL", strikes.get("reason") or "PARKED-3STRIKE"
        import family_strikes as fs
        fam_why = fs.park_reason(flags, fs.stem_of(rid))
        if fam_why:
            return "FAIL", fam_why   # R2: a parked family's queued smoke is not run (and records no new strike)
        row = rf.load_json(rf.ready_path(flags, rid)) or {}
        identity = row.get("smoke_identity")
        v, msg = rf.dryrun_run(flags, rid, regions, one_quarter=True, smoke_s=smoke_s,
                               **({} if wait_s is None else {"wait_s": wait_s}))
        if v == "PASS" and identity and rf.job_sha(row["launcher"]["path"]) == identity.get("job_sha256"):
            passed = rf.load_json(rf.pass_path(flags, rid))
            if passed:
                passed["smoke_identity"] = identity
                rf.atomic_json(rf.pass_path(flags, rid), passed)
        record_smoke_outcome(flags, rid, v, msg)
    finally:
        if v != "PASS" and not (keep_on_wait and v == "WAIT") and not (v == "WAIT" and SMOKE_BUSY_MARK in msg):
            unpublish(flags, rid)
    return v, msg


def queue_order_key(flags, q):
    """Operator 2026-11-06: the batch drains by the row's priority_rank (unpublished.json, else its ready manifest, else the
    queued spec; default 100), then queued time, then id - never by id alone. GPU-SMOKE-QUEUED.json is only a marker."""
    rid = os.path.basename(os.path.dirname(q))
    qd = rf.load_json(q) or {}
    row = rf.load_json(unpublished_path(flags, rid)) or rf.load_json(rf.ready_path(flags, rid)) or qd.get("spec") or {}
    try:
        at = qd.get("queued_at") or dt.datetime.fromtimestamp(os.path.getmtime(q), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OSError:
        at = ""
    return (rf.row_rank(row), str(at), rid)


def queued_smoke_ahead(flags, rid, spec):
    """PM-SMOKEFIX 2026-11-22 (ak-ea-pool-screen-gpu-20261122-r3, rank 200, smoked ahead of five queued rank 20-30 GPU rows):
    an idle GPU is not permission to smoke inline past the queue. True when another queued GPU smoke sorts at or before
    this one by (priority_rank, FIFO): the queue is older, so an equal rank goes first. A strictly better rank may go now."""
    mine = rf.row_rank(spec)
    return any(rf.row_rank((rf.load_json(unpublished_path(flags, os.path.basename(os.path.dirname(q)))) or
                            rf.load_json(rf.ready_path(flags, os.path.basename(os.path.dirname(q)))) or
                            (rf.load_json(q) or {}).get("spec") or {})) <= mine
               for q in glob.glob(os.path.join(flags, "dryrun", "*", "GPU-SMOKE-QUEUED.json"))
               if os.path.basename(os.path.dirname(q)) != rid)


def alert_queued_nonpass(flags, rid, verdict, msg):
    """Operator 2026-11-06: a queued smoke that is not a PASS always reaches the owner; there is no silent drop. A FAIL with a
    FAIL-N.json re-emits smoke-fail for the newest one (idempotent per file). Any other end (WAIT, an exception, a FAIL that
    wrote no record) leaves dryrun/<id>/QUEUED-DROPPED-<n>.json and a `queued-smoke-dropped` alert with the reason, fix_task
    and the unpublished.json path. Never raises (an alert failure must not stop the batch)."""
    try:
        row = rf.load_json(unpublished_path(flags, rid)) or rf.load_json(rf.ready_path(flags, rid)) or {}
        owner = str(row.get("owner") or "")
        fails = rf.fail_paths(flags, rid)
        if verdict == "FAIL" and fails:
            fp = fails[-1]
            rec = rf.load_json(fp) or {}
            rf.notify.smoke_fail(flags, rid, fp, rec, owner=owner)
            return fp
        dd = rf.dry_dir(flags, rid)
        os.makedirs(dd, exist_ok=True)
        n = len(glob.glob(os.path.join(dd, "QUEUED-DROPPED-*.json"))) + 1
        fp = os.path.join(dd, f"QUEUED-DROPPED-{n}.json")
        reason = f"queued GPU smoke ended {verdict} with no FAIL record: {msg}"[:400]
        rec = {"id": rid, "at": rf.now_iso(), "kind": "queued-smoke-dropped", "verdict": verdict, "reason": reason,
               "unpublished": unpublished_path(flags, rid),
               "fix_task": f"re-run publish_row.py <spec.json> for {rid} ({reason}); manifest kept at {unpublished_path(flags, rid)}"}
        rf.atomic_json(fp, rec)
        rf.notify.emit(flags, "queued-smoke-dropped", rid, os.path.basename(fp), f"row {rid} queued GPU smoke {verdict}: {reason}",
                       "warning", owner, {"fail_file": fp, "reason": reason, "fix_task": rec["fix_task"]})
        return fp
    except Exception as e:  # noqa: BLE001
        print(f"alert-queued-nonpass {rid}: {type(e).__name__}: {e}", file=sys.stderr)
        return None


# a queued GPU smoke that ends WAIT keeps its marker for this many batches (the CPU queue's bound), then queued-smoke-dropped
QUEUED_WAIT_MAX = rf.SMOKE_MAX_WAITS


def clear_stale_dryrun(flags, rid):
    """dryrun/<id>/RUNNING.json whose launcher pid AND harness pid are both dead (/proc, never kill -0) is stale: remove it and
    its private dry-run grant (what reconcile_dryruns would do on the next keeper tick) so status() stops reporting
    dryrun-running and the queued smoke can run now. A live pid (another batch / --smoke-now smoking it) is left alone.
    Returns True when it cleared something."""
    rp = rf.running_path(flags, rid)
    r = rf.load_json(rp)
    if not r or rf.proc_alive(r.get("pid")) or rf.proc_alive(r.get("harness_pid")):
        return False
    rf._rm(rp)
    rf._rm(r.get("grant") or os.path.join(rf.dry_dir(flags, rid), "grants", rid + ".grant"))
    print(f"GPU-SMOKE STALE {rid}: RUNNING.json pid {r.get('pid')} / harness {r.get('harness_pid')} dead; cleared")
    return True


def _marker_smoke_s(q):
    try:
        return int((rf.load_json(q) or {}).get("smoke_s") or rf.QUEUED_SMOKE_DEFAULT_S)
    except (TypeError, ValueError):
        return rf.QUEUED_SMOKE_DEFAULT_S


def run_gpu_queue(flags, max_smoke_s=None):
    """The allocator's detached batch: every queued GPU smoke, one after another, as publish_row would run it - in
    priority_rank order (queue_order_key); every non-PASS reaches the owner (alert_queued_nonpass).
    2026-11-19 (ak-gap-1-step1-gpu-20261119): a stale RUNNING.json is cleared first (clear_stale_dryrun); a WAIT keeps the
    marker with its `wait_attempts` count and puts the manifest back where it was (never steals a ready/ manifest a live
    concurrent smoke is using, never leaves an unsmoked row in ready/); only the QUEUED_WAIT_MAX-th WAIT alerts
    queued-smoke-dropped and removes the marker."""
    n = 0
    done = set()
    while True:   # PM-SMOKEFIX: re-pick the best-ranked marker each time, so a row queued mid-batch is ordered by rank too
        todo = [x for x in glob.glob(os.path.join(flags, "dryrun", "*", "GPU-SMOKE-QUEUED.json"))
                if os.path.basename(os.path.dirname(x)) not in done
                and (max_smoke_s is None or _marker_smoke_s(x) <= max_smoke_s)]   # PM-KEEPER3 #2: a short smoke slot
        if not todo:
            break
        q = min(todo, key=lambda x: queue_order_key(flags, x))
        done.add(os.path.basename(os.path.dirname(q)))
        qd = rf.load_json(q) or {}
        rid = os.path.basename(os.path.dirname(q))
        up = unpublished_path(flags, rid)
        if os.path.exists(rf.withdraw_pending_path(flags, rid)):
            # withdrawn while queued under this batch: never smoked; the keeper's finish_withdrawals ends it (rc=75)
            print(f"GPU-SMOKE SKIP {rid}: withdrawn-pending")
            os.remove(q)
            continue
        try:
            clear_stale_dryrun(flags, rid)
        except Exception as e:  # noqa: BLE001 - a failed cleanup is reported, never stops the batch
            print(f"GPU-SMOKE STALE-CLEAR {rid}: {type(e).__name__}: {e}", file=sys.stderr)
        moved = False
        if os.path.exists(up):
            os.replace(up, rf.ready_path(flags, rid))
            moved = True
        try:
            regions, smoke_s = qd.get("regions") or "mi210_0,136-143", int(qd.get("smoke_s") or SMOKE_TIMEOUT_S)
            # WAIT: a manifest we moved goes back to unpublished.json; one already in ready/ is left for its live smoke
            v, msg = run_smoke(flags, rid, regions, smoke_s) if moved else \
                run_smoke(flags, rid, regions, smoke_s, keep_on_wait=True)
            if v == "PASS" and os.path.exists(rf.withdraw_pending_path(flags, rid)):
                unpublish(flags, rid)   # withdrawn during its smoke: a PASS never lands a withdrawn row in ready/
                v, msg = "WITHDRAWN", "withdrawn-pending; PASS not published"
            elif v == "PASS":
                row = rf.load_json(rf.ready_path(flags, rid))
                rf.need(row is not None, f"queued smoke {rid} lost its ready manifest")
                rf.supersede(flags, row)
                file_if_complete(flags, rid, row)
        except Exception as e:  # noqa: BLE001 - one smoke never stops the batch
            v, msg = "FAIL", f"{type(e).__name__}: {e}"
        print(f"GPU-SMOKE {v} {rid}: {msg}")
        n += 1
        if v == "WAIT":
            k = int(qd.get("wait_attempts") or 0) + 1
            if k < QUEUED_WAIT_MAX:
                rf.atomic_json(q, dict(qd, wait_attempts=k, last_wait_at=rf.now_iso(), last_wait=str(msg)[:200]))
                print(f"GPU-SMOKE REQUEUED {rid}: WAIT {k}/{QUEUED_WAIT_MAX}; marker kept")
                continue
            msg = f"{msg} (WAIT in {k} batches)"
        if v not in ("PASS", "WITHDRAWN", "RESULT"):   # RESULT already notified smoke-result
            alert_queued_nonpass(flags, rid, v, msg)
        os.remove(q)
    release_own_batch_lock(flags)
    return n


def release_own_batch_lock(flags):
    """R8: the queue is empty and the last smoke has ended: wake the keeper. The pid-checked lock removal is
    rf.release_gpu_batch in main()'s finally. Never raises."""
    rf.poke_keeper(flags)


def completed_result(row, passed):
    """Resolve the declared result once; a glob never becomes a destination directory."""
    declared = row.get("declared_result_path", row.get("result_path"))
    scratch = os.path.realpath(row.get("scratch_root") or "")
    rf.need(row.get("scratch_root") and isinstance(declared, str) and os.path.isabs(declared),
            "completed-smoke result needs an absolute declaration and scratch_root")
    matches = glob.glob(declared, recursive=True) if glob.has_magic(declared) else [declared]
    rf.need(len(matches) == 1, "completed-smoke result must match exactly one file")
    source = os.path.realpath(matches[0])
    rf.need(os.path.isfile(source) and os.path.commonpath([scratch, source]) == scratch
            and source != scratch, "completed-smoke result is missing or outside scratch_root")
    recorded = passed.get("result_path")
    rf.need(recorded == declared or (isinstance(recorded, str) and not glob.has_magic(recorded)
            and os.path.realpath(recorded) == source), "PASS result differs from the declared result")
    if passed.get("result_sha256") is not None:
        rf.need(rf.sha256(source) == passed["result_sha256"], "PASS result content hash changed")
    return source


def completed_bindings(flags, rid, row, passed, source):
    """Bind filing to the unchanged PASS, published code and current validated result bytes."""
    rf.need(row.get("schema") == rf.SCHEMA and row.get("id") == rid and passed.get("id") == rid,
            "completed smoke row/PASS identity mismatch")
    rf.need(passed.get("result_format") == row.get("result_format"), "PASS result format mismatch")
    for key in ("launcher", "engine"):
        item = row.get(key) or {}
        rf.need(item.get("path") and item.get("sha256") and os.path.isfile(item["path"]),
                f"completed smoke {key} identity missing")
        rf.need(rf.sha256(item["path"]) == item["sha256"] == passed.get(key + "_sha256"),
                f"completed smoke {key} content hash changed")
    parsed = rf.parse_launcher(row["launcher"]["path"])
    rf.need(os.path.realpath(parsed["engine"]) == os.path.realpath(row["engine"]["path"]),
            "completed smoke launcher engine differs")
    sources = {os.path.realpath(path): rf.sha256(path) for path in rf.referenced_paths(parsed)
               if os.path.isfile(path)}
    return {"schema": "epyc.rowflow.completed_smoke_filing.v1", "id": rid,
            "manifest_sha256": hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "pass_sha256": rf.sha256(rf.pass_path(flags, rid)), "result_path": source,
            "result_sha256": rf.sha256(source), "sources_sha256": sources,
            "launcher_sha256": row["launcher"]["sha256"], "engine_sha256": row["engine"]["sha256"]}


def file_if_complete(flags, rid, row):
    """ws58 2026-11-02: a smoke that COMPLETED the whole job is the run. Its result already sits where the row writes it
    (a declared glob resolves to one literal file); grants/<id>.ended + .complete are written as a granted run leaves them, so
    the row is done (status: grants/<id>.complete) and is never granted."""
    p = rf.load_json(rf.pass_path(flags, rid)) or {}
    if p.get("job_complete") is not True:
        return False
    # Operator 2026-11-02: never file a row complete because its SMOKE passed. Re-checked here (a PASS.json may predate
    # the check): the launcher must have no FILLER_SMOKE/FILLER_DRYRUN branch and the full-job predicate must hold.
    # Preserve the exact published manifest before removing it from READY. The
    # filer needs its rule and result path even when the entire job ran in the
    # owner smoke. Do not reconstruct those fields after the run.
    try:
        ready = rf.ready_path(flags, rid)
        rf.need(not os.path.exists(ready) or rf.load_json(ready) == row,
                "ready manifest differs from completed smoke")
        src = completed_result(row, p)
        bindings = completed_bindings(flags, rid, row, p, src)
        dd = rf.dry_dir(flags, rid)
        receipt_path = os.path.join(dd, "completed-smoke-filing.json")
        previous = rf.load_json(receipt_path)
        rf.need(not os.path.exists(receipt_path) or previous == bindings,
                "completed smoke filing content hash changed")
        ok, why = rf.smoke_completion_check(row, bool(p.get("smoke_units_capped")), p.get("units"))
        if not ok:
            print(f"smoke passed but the row is NOT complete ({rid}): {why}; it stays a row")
            return False
        rf.need(bindings == completed_bindings(flags, rid, row, p, src),
                "completed smoke content changed during full-completion check")
        rf.atomic_json(os.path.join(dd, "published-manifest.json"), row)
        archived = dict(row, result_path=src, declared_result_path=row["result_path"],
                        completed_result_sha256=bindings["result_sha256"])
        rf.atomic_json(os.path.join(dd, "completed-manifest.json"), archived)
        rf.atomic_json(receipt_path, bindings)
        g = os.path.join(flags, "grants")
        os.makedirs(g, exist_ok=True)
        dd = rf.dry_dir(flags, rid)
        for term in ("ended", "complete"):
            terminal_src = os.path.join(dd, term)
            dest = os.path.join(g, f"{rid}.{term}")
            if os.path.exists(terminal_src):
                with open(terminal_src) as f:
                    txt = f.read()
            elif os.path.exists(dest):
                # A retry must retain the terminal bytes already filed, including their time.
                with open(dest) as f:
                    txt = f.read()
            else:
                # the engine's own end-record format (filler_run15.sh: `rc=N time=T reason=R`, `complete time=T id=ID`):
                # grants/<id>.ended + .complete are THE end record a smoke-completed row leaves, as a granted run does
                txt = (f"rc=0 time={rf.now_iso()} reason=complete-in-smoke\n" if term == "ended"
                       else f"complete time={rf.now_iso()} id={rid}\n")
            if os.path.exists(dest):
                with open(dest) as f:
                    rf.need(f.read() == txt, "existing completed-smoke terminal differs")
                continue
            tmp = dest + ".tmp"
            with open(tmp, "w") as f:
                f.write(txt)
            os.replace(tmp, dest)
        ready = rf.ready_path(flags, rid)
        if os.path.exists(ready):
            rf.need(rf.load_json(ready) == row, "ready manifest changed during completed filing")
            os.remove(ready)
    except Exception:
        # Any failure after completed work must not leave it grantable again.
        # Preserve READY in the existing non-ready repair location, then raise.
        unpublish(flags, rid)
        raise
    print(f"job completed inside the smoke: no compute row needed; file the result now ({rid}: {src})")
    return True


def resume_complete(flags, rid):
    """Retry only terminal filing from a prior PASS; never publish, smoke or qualify again."""
    rf.need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", rid), "invalid completed row id")
    dd = rf.dry_dir(flags, rid)
    candidates = [rf.load_json(os.path.join(dd, name)) for name in
                  ("unpublished.json", "published-manifest.json")]
    rows = [row for row in candidates if row is not None]
    if not rows:
        archived = rf.load_json(os.path.join(dd, "completed-manifest.json"))
        if archived is not None:
            row = dict(archived)
            if row.get("completed_result_sha256"):
                rf.need(os.path.isfile(row.get("result_path", ""))
                        and rf.sha256(row["result_path"]) == row["completed_result_sha256"],
                        "archived completed result content hash changed")
            if "declared_result_path" in row:
                row["result_path"] = row.pop("declared_result_path")
                row.pop("completed_result_sha256", None)
            rows = [row]
    rf.need(rows and all(row == rows[0] for row in rows), "prior completed/unpublished manifest missing or ambiguous")
    passed = rf.load_json(rf.pass_path(flags, rid))
    rf.need(passed and passed.get("job_complete") is True, "prior completed PASS missing")
    rf.need(file_if_complete(flags, rid, rows[0]), "prior smoke no longer satisfies full completion")
    return 0


def pid_argv(pid):
    """argv of a live pid as one string ('' when unreadable)."""
    try:
        with open(f"/proc/{int(pid)}/cmdline", "rb") as f:
            return f.read().replace(b"\0", b" ").decode(errors="replace")
    except (OSError, TypeError, ValueError):
        return ""


def smoke_in_flight(flags, rid):
    """Why a smoke of `rid` is in flight, else None. Stale records never block: a RUNNING.json counts only while its pid is
    alive and before its deadline+grace (past that the keeper's reconcile_dryruns owns it); a SMOKE-PLACED.json only while
    its pid is alive AND is still that row's --run-smoke runner (a recycled pid is not a smoke)."""
    r = rf.load_json(rf.running_path(flags, rid)) or {}
    if r.get("pid") and rf.proc_alive(r["pid"]):
        dl = rf.iso_epoch(r["deadline"]) if r.get("deadline") else None
        if dl is None or time.time() < dl + rf.DRYRUN_DEADLINE_GRACE_S:
            return f"dryrun/{rid}/RUNNING.json pid {r['pid']} (since {r.get('started')})"
    pl = rf.load_json(rf.smoke_placed_path(flags, rid)) or {}
    if pl.get("pid") and rf.proc_alive(pl["pid"]):
        argv = pid_argv(pl["pid"])
        if "publish_row.py" in argv and "--run-smoke" in argv and rid in argv:
            return f"dryrun/{rid}/SMOKE-PLACED.json runner pid {pl['pid']} (since {pl.get('at')})"
    return None


def hold_prior_pass(flags, rid):
    """Hide the old PASS before replacing READY, so a new spec is never granted by it."""
    path = rf.pass_path(flags, rid)
    held = os.path.join(rf.dry_dir(flags, rid), f".PASS-republish-{os.getpid()}-{os.urandom(8).hex()}.json")
    try:
        os.replace(path, held)
    except FileNotFoundError:
        return None, {}
    return held, rf.load_json(held) or {}


def archive_held_pass(flags, rid, held):
    if not held:
        return
    folder = os.path.join(rf.dry_dir(flags, rid), "superseded",
                          dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + os.urandom(4).hex())
    os.makedirs(folder, exist_ok=False)
    os.replace(held, os.path.join(folder, "PASS.json"))


# ---------------------------------------------------------------- the publish rehearsal (gate rehearsal 2026-11-25)
# ONE list of every refusal publish makes before it writes, in publish order. main() runs it in collect mode and refuses
# with EVERY item at once; mk_ak_row.py gate new / --check-only run the same list before writing anything. A new publish
# check goes in this list, never beside it, so the rehearsal cannot drift from publish (operator 2026-11-25: one AK gate
# row failed to publish three times for three reasons, found one at a time).
_REHEARSING = False
REHEARSAL_HINTS = {
    "estimate": "raise estimate_s (>= 300 s) or run the work in your turn",
    "operator-gate": "the row is under an operator hold: ask the operator, or pick a box the hold does not cover",
    "owner": "set spec.owner to a roster id (agents roster)",
    "handoff": "handoff_task must be \"<file>.md:<BOX-ID>\" naming handoffs/active/<file>.md on origin/main",
    "box": "fix the box on origin/main (open, with a model/build identity, a stop rule and a done-when), or file a new "
           "box: mk_ak_row.py gate new ... --create-box --handoff <file> --track <t> prints the handoff_box.py add command",
    "lint": "fix the row files (ak_row_lint / spec fields) as named, then re-scaffold",
    "supersedes": "name every live lower -rN of the family in spec.supersedes (mk_ak_row: --supersedes ID[,ID])",
    "publish-rehearsal": "a launch input (engine, workdir, binary, model, env, SOURCE.sha256) is missing or wrong",
    "preflight": "the decision rule / smoke_predicate / --complete-cmd / --precond-cmd check named above",
    "row-preflight": "preflight.py <row_dir> shows every finding with its FIX; enforced checks: "
                     "store ports append witness_log witness_decl witness_log_tools witness_scope inputs replay_receipt",
    "pre-publish": "a smoke in flight, a parked family (3 strikes / R2), the GPU smoke budget (R6) or a missing replay "
                   "receipt (R1: run job.py --replay <prior row dir> and fix what it names, or spec.fix_ref a new store)",
    "placement": "regions / estimate / estimate_basis.units / ports / priority_rank / supersedes as named "
                 "(mk_ak_row: --rank N, --supersedes ID[,ID], --claim, --estimate-s)",
}


def _split_refusal(step, msg):
    """One refusal message -> its items (task_lint lists '  - ' items, preflight joins 'FAIL preflight/...' with '; ')."""
    msg = str(msg)
    if step == "box" and "\n  - " in msg:
        head, _, rest = msg.partition("\n  - ")
        items, _, fix = rest.rpartition("\nFIX: ")
        items = items or rest
        return [x.strip() for x in items.split("\n  - ") if x.strip()]
    if msg.startswith("preflight: ") and "FAIL preflight/" in msg:
        return [x.strip() for x in msg[len("preflight: "):].split("; FAIL ") if x.strip()]
    return [msg]


def futility_missing(spec):
    """Return the missing declaration and its fix; never execute a row's code."""
    import ast
    owner = str(spec.get("owner") or "").lower()
    kind = str(spec.get("kind") or "").lower()
    generator = spec.get("generator") or {}
    gate = "keep_rule" in spec or (isinstance(generator, dict) and generator.get("profile") == "gate")
    keep = spec.get("keep_rule")
    launcher = spec.get("launcher") or ""
    if isinstance(launcher, dict):
        launcher = launcher.get("path") or ""
    directory = spec.get("workdir") or (os.path.dirname(launcher) if isinstance(launcher, str) else "")
    if directory and os.path.isfile(os.path.join(directory, "ak_gate.py")):
        gate = True
        # Older published gates store the declaration in job.py. Read only the literal keep dict.
        try:
            tree = ast.parse(open(os.path.join(directory, "job.py"), encoding="utf-8").read())
            for node in tree.body:
                if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SPEC" for t in node.targets) and isinstance(node.value, ast.Dict):
                    for key, value in zip(node.value.keys, node.value.values):
                        if isinstance(key, ast.Constant) and key.value == "keep":
                            keep = ast.literal_eval(value)
        except (OSError, SyntaxError, ValueError, TypeError):
            pass
    if gate:
        if isinstance(keep, str):
            try:
                import mk_ak_row
                keep = mk_ak_row.parse_keep_rule(keep)
            except (SystemExit, ValueError, TypeError):
                keep = None
        if isinstance(keep, dict):
            n = keep.get("n_blocks", 8)
            look = keep.get("look_blocks")
            if type(n) is int and type(look) is int and 1 <= look <= n // 2:
                return None
        return ("gate missing a valid interim futility look", "add look=<n//2> to --keep-rule")
    if not owner.startswith("autokernel") or kind in ("build", "claim", "doc", "docs", "documentation"):
        return None
    futility = spec.get("futility")
    if isinstance(futility, dict) and isinstance(futility.get("rule"), str) and futility["rule"].strip():
        return None
    return ("measurement missing spec.futility.rule", 'add --futility "..."')


def check_futility(spec, flags):
    missing = futility_missing(spec)
    if missing:
        raise rf.Refused(f"{missing[0]}; FIX: {missing[1]}")


def check_gate_smoke_deadline(spec, flags):
    """Compare the keeper deadline with the gate job's declared smoke budget without executing it."""
    launcher = spec.get("launcher") or ""
    if isinstance(launcher, dict):
        launcher = launcher.get("path") or ""
    directory = spec.get("workdir") or (os.path.dirname(launcher) if isinstance(launcher, str) else "")
    if not directory or not os.path.isfile(os.path.join(directory, "ak_gate.py")):
        return
    try:
        tree = ast.parse(open(os.path.join(directory, "job.py"), encoding="utf-8").read())
        declarations = [node.value for node in tree.body if isinstance(node, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == "SPEC" for t in node.targets)
                        and isinstance(node.value, ast.Dict)]
        if len(declarations) != 1:
            raise ValueError("missing SPEC declaration")
        smoke_nodes = [v for k, v in zip(declarations[0].keys, declarations[0].values)
                       if isinstance(k, ast.Constant) and k.value == "smoke"]
        smoke = ast.literal_eval(smoke_nodes[0]) if smoke_nodes else {}
        budget = float(smoke.get("budget_s", 300))
        import math
        if not math.isfinite(budget) or budget <= 0:
            raise ValueError("invalid smoke budget")
        minimum = math.ceil(budget + 60)
        deadline = int(spec.get("first_progress_s") or spec.get("smoke_timeout_s")
                       or spec.get("dryrun_timeout_s") or rf.FIRST_PROGRESS_S)
    except (OSError, SyntaxError, ValueError, TypeError, AttributeError, OverflowError) as e:
        raise rf.Refused(f"cannot check ak_gate smoke deadline: {e}; FIX: declare a literal smoke budget and first_progress_s")
    if deadline < minimum:
        raise rf.Refused(f"ak_gate first_progress_s {deadline} is below smoke.budget_s + 60 ({minimum}); "
                         f"FIX: --first-progress-s {minimum}")


def rehearsal_steps(rerun=False, identity_spec=None, repo=None):
    """[(step, fn(spec, flags))] in publish order. Each raises rf.Refused; rehearse() collects them all."""
    def estimate(s, f):
        rf.need(s.get("estimate_s") is None or int(s["estimate_s"]) >= MIN_ESTIMATE_S,
                "under 5 min: run it in your turn, not as a row")

    def lint_step(s, f):
        for note in lint(s):
            print(f"LINT {note}")
    return [
        ("estimate", estimate),
        ("futility", check_futility),
        ("gate-smoke-deadline", check_gate_smoke_deadline),
        ("operator-gate", check_operator_gate),
        ("owner", check_owner_roster),
        ("handoff", lambda s, f: check_handoff(s, repo) if repo else check_handoff(s)),
        ("box", lambda s, f: check_task_lint(s, repo) if repo else check_task_lint(s)),
        ("lint", lint_step),
        ("supersedes", check_supersedes),
        ("publish-rehearsal", publish_rehearsal),
        ("preflight", lambda s, f: preflight(s, f, rerun=rerun, identity_spec=identity_spec)),
        ("row-preflight", row_preflight),
        ("pre-publish", pre_publish_checks),
        ("placement", lambda s, f: rf.publish(json.loads(json.dumps(s)), f, dry_run=True)),
    ]


def rehearse(spec, flags, rerun=False, identity_spec=None, repo=None):
    """Run EVERY publish refusal on `spec` (mutated like publish mutates it: lint fields, publish_warnings) WITHOUT
    writing to flags/ready/grants and without fail-fast. -> [(step, item, hint)], empty = publish would not refuse."""
    global _REHEARSING
    out = []
    prev, _REHEARSING = _REHEARSING, True
    try:
        for step, fn in rehearsal_steps(rerun, identity_spec, repo):
            try:
                fn(spec, flags)
            except rf.Refused as e:
                out += [(step, item, REHEARSAL_HINTS.get(step, "")) for item in _split_refusal(step, e)]
            except Exception as e:  # noqa: BLE001 - a crashing check is a refusal, never a silent pass
                out.append((step, f"check crashed: {type(e).__name__}: {e}", "report to pipeline-mgmt"))
    finally:
        _REHEARSING = prev
    return out


def format_rehearsal(refusals, warnings=()):
    lines = [f"{len(refusals)} refusal(s):"] if refusals else ["REHEARSAL PASS: publish would not refuse"]
    for i, (step, item, hint) in enumerate(refusals, 1):
        lines.append(f"  {i}. [{step}] {item}")
        if hint:
            lines.append(f"     FIX: {hint}")
    if warnings:
        lines.append(f"{len(warnings)} publish warning(s):")
        lines += [f"  - {w}" for w in warnings]
    return "\n".join(lines)



def pre_publish_checks(spec, flags):
    """The read-only refusals publish_smoked makes before rf.publish: a smoke in flight, the 3-strike park, the family
    gate (R2 park, R6 GPU budget, R1 receipt) and smoke_cpus. Shared by publish and the rehearsal (rehearse)."""
    busy = smoke_in_flight(flags, str(spec.get("id") or ""))
    if not busy and rf.smoke_lock_holder(flags, str(spec.get("id") or "")):   # F2: a smoke runner without RUNNING.json yet
        busy = "a smoke runner"
    if busy:
        holder = rf.smoke_lock_holder(flags, str(spec.get("id") or ""))
        if holder:
            busy += f"; SMOKE.lock held by {holder}"
        raise rf.Refused(f"smoke already in flight for {spec.get('id')}: {busy}; republishing now would unpublish the live row. "
                         "Wait for its verdict (or stop that smoke), then publish again")
    rid = str(spec.get("id") or "")
    strikes = smoke_strikes(flags, rid)
    rf.need(int(strikes.get("count") or 0) < 3, strikes.get("reason") or "PARKED-3STRIKE")
    import family_strikes as fs
    ok, why = fs.republish_allowed(flags, spec)   # R2 family park + R6 GPU smoke budget; R1 extends republish_allowed
    rf.need(ok, why)
    smoke_cpus_of(spec)


def publish_smoked(spec, flags, source, queue_cpu=False, identity_spec=None):
    """Publish, then THE dry run (rowflow.dryrun_run writes PASS.json or the FAIL memo). queue_cpu=True (the CLI default,
    operator 2026-11-05): a CPU row's smoke is QUEUED for the keeper (returns None). A GPU row whose GPU is busy is QUEUED
    for the next GPU gap. An immediate CPU smoke with no free cores in the keeper's snapshot is queued too.
    A republish while this id's smoke is in flight is refused first: its GPU-busy/queue/fail paths would unpublish the live
    row under the running smoke. Only the CLI publish path reaches here; the keeper's runners call run_smoke directly."""
    pre_publish_checks(spec, flags)
    rid = str(spec.get("id") or "")
    want = smoke_cpus_of(spec)   # refused before anything is published
    ready = rf.ready_path(flags, rid)
    old_ready = rf.sha256(ready) if os.path.isfile(ready) else None
    held_pass, previous_pass = hold_prior_pass(flags, rid)
    try:
        row = rf.publish(spec, flags, source=source)
    except BaseException:
        # If publication changed READY before failing, withdraw it before restoring an old PASS.
        current_ready = rf.sha256(ready) if os.path.isfile(ready) else None
        if current_ready is not None and current_ready != old_ready:
            unpublish(flags, rid)
        if held_pass:
            if not os.path.exists(rf.pass_path(flags, rid)):
                os.replace(held_pass, rf.pass_path(flags, rid))
            else:
                archive_held_pass(flags, rid, held_pass)
        raise
    rid = row["id"]
    identity = smoke_identity(identity_spec if identity_spec is not None else spec, row)
    if identity:
        row["smoke_identity"] = identity
        row["spec_sha256_norank"] = norank_sha(identity_spec if identity_spec is not None else spec)
        rf.atomic_json(rf.ready_path(flags, rid), row)
    if want > rf.SMOKE_CPUS:
        held = int(rf.contract_of(row, flags=flags).get("held") or 0)
        if want > held:
            archive_held_pass(flags, rid, held_pass)
            unpublish(flags, rid)
            raise rf.Refused(f"smoke_cpus {want} exceeds the row's own contract width ({held} cores); a smoke never runs wider "
                             "than its row. FIX: lower smoke_cpus (plumbing only: latency pre-check plus one answered request)")
    # PASSes produced before the fresh-measure gate cannot be carried forward.
    measured_pass = bool(previous_pass.get("smoke_measure"))
    evidence = previous_pass.get("residency_evidence") or {}
    vram = previous_pass.get("vram_used_max_bytes")
    gpu_proof = (isinstance(evidence, dict) and bool(evidence.get("kfd_pids"))) or (
        isinstance(vram, (int, float)) and not isinstance(vram, bool) and vram > 0)
    if (spec.get("lane") == "gpu" and gpu_proof and measured_pass and identity
            and previous_pass.get("smoke_identity") == identity):
        # Recompute the booking only from the exact measurement sealed in the prior PASS.
        try:
            measured_pass = (bool(previous_pass.get("smoke_measure_sha256")) and
                             rf.sha256(previous_pass["smoke_measure"]) == previous_pass["smoke_measure_sha256"])
            if measured_pass:
                row = rf.rebook_gpu_smoke(row, previous_pass["smoke_measure"])
                rf.need(rf.sha256(previous_pass["smoke_measure"]) == previous_pass["smoke_measure_sha256"],
                        "smoke measurement changed while rebooking")
                rf.atomic_json(rf.ready_path(flags, rid), row)
        except (OSError, rf.Refused, ValueError, TypeError, KeyError, OverflowError):
            measured_pass = False
    if held_pass and identity and previous_pass.get("smoke_identity") == identity and measured_pass and (spec.get("lane") != "gpu" or gpu_proof):
        if os.path.exists(rf.pass_path(flags, rid)):
            archive_held_pass(flags, rid, held_pass)
            unpublish(flags, rid)
            raise rf.Refused(f"concurrent PASS appeared for {rid}; retry publish")
        os.replace(held_pass, rf.pass_path(flags, rid))
        print(f"SMOKE PASS REUSED {rid}: identical spec and code sha")
        supersede_prior_attempts(flags, rid)
        rf.supersede(flags, row)
        if file_if_complete(flags, rid, row):
            return None
        return row
    archive_held_pass(flags, rid, held_pass)
    retire_old_verdicts(flags, rid)
    supersede_prior_attempts(flags, rid)
    smoke_s = int(row.get("first_progress_s") or spec.get("first_progress_s") or spec.get("smoke_timeout_s") or SMOKE_TIMEOUT_S)
    default_gpu_regions = "mi210_0,0-47" if str(spec.get("shape") or "").strip() == "half-gpu" else "mi210_0,136-143"
    if spec.get("lane") == "gpu" and (gpu_busy(flags) or queued_smoke_ahead(flags, rid, spec)):
        unpublish(flags, rid)
        rf.atomic_json(queued_path(flags, rid), {"id": rid, "regions": spec.get("regions") or default_gpu_regions, "smoke_s": smoke_s, "spec": spec,
                                                 "queued_at": rf.now_iso()})
        print(f"GPU busy: smoke queued; it runs in the next GPU gap; your row becomes ready on PASS — move to your next task ({rid})")
        return None
    if spec.get("lane") != "gpu" and queue_cpu:
        queue_cpu_smoke(flags, rid, spec, smoke_s)
        return None
    regions = smoke_regions(spec.get("lane"), spec.get("regions") or default_gpu_regions, flags, want)
    if not regions:
        queue_cpu_smoke(flags, rid, spec, smoke_s, " (no free cores right now)")
        return None
    v, msg = run_smoke(flags, rid, regions, smoke_s, wait_s=0)   # F2 review S3: refuse, never block the owner's turn
    if v == "WAIT" and SMOKE_BUSY_MARK in msg:
        raise rf.Refused(f"smoke already in flight for {rid}: {msg}; the row stays as that smoke leaves it")
    if v == "PASS":
        row = rf.load_json(rf.ready_path(flags, rid)) or row
        print(f"SMOKE PASS {rid} on {regions}: {msg}")
        rf.supersede(flags, row)   # refinement 5: a PASSed successor withdraws its predecessors
        if file_if_complete(flags, rid, row):
            return None
        return row
    if v == "RESULT":   # AK RCA 2026-11-24 item 2: the smoke decided the row; file it, never "fix and republish"
        print(f"SMOKE RESULT {rid} on {regions}: {msg} (record: {rf.smoke_result_path(flags, rid)})")
        return None
    if v == "WAIT" and spec.get("lane") != "gpu":   # waiting for a lock / a held host is never a failure: the keeper retries
        queue_cpu_smoke(flags, rid, spec, smoke_s, f" (WAIT: {msg[:160]})")
        return None
    # operator 2026-11-03 design goal: cause + fix in ONE line; the long log stays on disk behind a path
    raise rf.Refused(f"smoke {v} for {rid} on {regions}: {msg} (log: {os.path.join(rf.dry_dir(flags, rid), 'launcher.out')}; "
                     f"the row is not granted until a smoke PASSes)")


def results_written_during(fail, rundir):
    """The newest RESULT.json|results.jsonl in rundir whose mtime falls inside the failed dry run, else None."""
    try:
        t0 = dt.datetime.strptime(fail["at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp() - int(fail.get("elapsed_s") or 0) - 60
    except (KeyError, TypeError, ValueError):
        return None
    hits = [p for p in (os.path.join(rundir, n) for n in RESULT_NAMES) if os.path.isfile(p) and os.path.getmtime(p) >= t0]
    return max(hits, key=os.path.getmtime) if hits else None


def repair(rid, flags):
    """Returns (rc, message). rc 0 = republished; 3 = unknown failure class (nothing changed)."""
    row = rf.load_json(rf.ready_path(flags, rid)) or rf.load_json(unpublished_path(flags, rid))
    rf.need(row and row.get("schema") == rf.SCHEMA, f"no epyc.row.v3 row at ready/{rid}.json or dryrun/{rid}/unpublished.json")
    fails = rf.fail_paths(flags, rid)
    rf.need(fails, f"no FAIL record under dryrun/{rid}/; nothing to repair")
    fail = rf.load_json(fails[-1]) or {}
    reason = str(fail.get("reason") or "")
    spec = {k: row[k] for k in SPEC_KEYS if row.get(k) is not None}
    spec.update(launcher=row["launcher"]["path"], ram_gib=row.get("gib"))
    # JEV-3 replace: the FAIL class is the typed judgment (worker_fast); the regex classifier answers only when typed is unavailable
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "churn"))
    import typed_classify as tc  # noqa: E402
    d = tc.decide_fail(fail)
    cls = d["label"]
    print(f"FAIL-CLASS {cls.value} source={d['source']}" + (f" (typed unavailable: {d['unavailable'][:200]})" if d["unavailable"] else ""), file=sys.stderr)
    m = _UNIT_RE.search(reason)
    rp = m.group(1) if m else None
    if cls == tc.FailClass.result_dir_path and rp:
        found = results_written_during(fail, os.path.dirname(rp.split("*")[0]))
        if not found:
            return 3, f"UNKNOWN-FAILURE-CLASS result_dir_path but nothing was written during the run: {reason}"
        spec["result_path"], spec["result_format"] = found, rf.guess_format(found)
    elif cls == tc.FailClass.marker_result_path and rp:
        if spec.get("result_format") == "text-lines":
            spec.pop("result_format")  # the extension guess for a marker, not a declaration: lint refuses or rewrites
    elif cls != tc.FailClass.derivable_field_missing:
        return 3, f"UNKNOWN-FAILURE-CLASS {reason}" if d["source"] != "typed" else f"UNKNOWN-FAILURE-CLASS (typed {cls.value}) {reason}"
    # no task re-lint here: --repair republishes a row that passed check_task_lint at publish and changes only
    # lint-derivable fields (result_path/result_format/lane/scratch_root/keep), never handoff_task
    for note in lint(spec):
        print(f"LINT {note}")
    publish_rehearsal(spec, flags)
    new = rf.publish(spec, flags, source=f"repair:{fails[-1]}")
    changed = [f"{k} {row.get(k)!r} -> {new.get(k)!r}" for k in ("result_path", "result_format", "lane", "regions", "scratch_root", "keep") if row.get(k) != new.get(k)]
    rf.need(changed, f"repair of {rid} would republish an identical row; the keeper would fail it again")
    return 0, f"REPAIRED {rid} -> {new['id']}: " + "; ".join(changed)



def _toolroot_banner():
    """F5: print tool-commit / stale-checkout WARN (toolroot.py beside this file when installed, else the checkout's)."""
    try:
        try:
            import toolroot
        except ImportError:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            import toolroot
        toolroot.banner(__file__)
    except Exception:  # noqa: BLE001 - never blocks the tool
        pass


def main(argv=None):
    _toolroot_banner()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--migrate", action="store_true", help="spec is a legacy ready/<id>.json manifest")
    ap.add_argument("--repair", metavar="ROW_ID")
    ap.add_argument("--resume-complete", metavar="ROW_ID", help="retry terminal filing from an unchanged prior completed PASS; no smoke rerun")
    ap.add_argument("--flags", default=rf.FLAGS)
    ap.add_argument("--run-gpu-queue", action="store_true", help="(allocator, detached) run every queued GPU smoke")
    ap.add_argument("--max-smoke-s", type=int, help="with --run-gpu-queue: only smokes whose budget is <= this (short slot)")
    ap.add_argument("--smoke-now", action="store_true", help="run the CPU smoke now on free cores of the keeper's snapshot "
                    "instead of queueing it for the keeper (still queued when nothing is free)")
    ap.add_argument("--run-smoke", metavar="ROW_ID", help="(allocator, detached) run ONE keeper-placed CPU smoke")
    ap.add_argument("--regions", help="with --run-smoke: the cpus the keeper assigned")
    ap.add_argument("--rerun", action="store_true", help="publish even though the engine's --complete-cmd already exits 0 "
                    "(the preflight otherwise refuses: nothing to do)")
    ap.add_argument("--smoke-budget-by", help="R6: operator override of the GPU smoke budget (3/family/UTC day); logged")
    ap.add_argument("--reason", help="with --smoke-budget-by: why")
    ap.add_argument("--rehearse", action="store_true", help="run every publish check on spec.json and list ALL refusals; "
                    "writes nothing (the rehearsal mk_ak_row.py gate new/--check-only runs)")
    a = ap.parse_args(argv)
    if a.run_smoke:
        rf.need(a.regions, "--run-smoke needs --regions")
        v = run_queued_smoke(a.flags, a.run_smoke, a.regions)
        return 0 if v in ("PASS", "WAIT") else 1
    if a.run_gpu_queue:
        try:
            print(f"GPU-SMOKE-BATCH ran {run_gpu_queue(a.flags, a.max_smoke_s)}")
        finally:
            rf.release_gpu_batch(a.flags)
        return 0
    try:
        rf.need(sum(bool(x) for x in (a.spec, a.repair, a.resume_complete)) <= 1,
                "choose spec, --repair or --resume-complete")
        if a.resume_complete:
            return resume_complete(a.flags, a.resume_complete)
        if a.repair:
            rc, msg = repair(a.repair, a.flags)
            print(msg)
            return rc
        rf.need(a.spec, "spec.json or --repair <row-id> required")
        spec = rf.load_json(a.spec)
        rf.need(spec, f"{a.spec} is not a JSON object")
        if a.migrate:
            spec = rf.spec_from_legacy(spec, a.flags)
        if a.rehearse:
            refresh_view()
            spec = json.loads(json.dumps(spec))
            refusals = rehearse(spec, a.flags, rerun=a.rerun, identity_spec=json.loads(json.dumps(spec)))
            print(format_rehearsal(refusals, spec.get("publish_warnings") or ()))
            return 2 if refusals else 0
        # Lint/preflight add derived fields and warnings; bind reuse to the submitted spec instead.
        identity_spec = json.loads(json.dumps(spec))
        if route_rerank(identity_spec, a.flags):
            return 0
        # An operator smoke-budget override must be recorded BEFORE the rehearsal: the rehearsal runs the
        # SMOKE-BUDGET check and would refuse first, so the override could never take effect (2026-11-25 fix).
        if a.smoke_budget_by:
            import family_strikes as fs
            fs.override_budget(a.flags, fs.stem_of(spec.get("id")), a.smoke_budget_by, a.reason)
        # gate rehearsal 2026-11-25: every refusal at once (the same list mk_ak_row gate new rehearses before writing).
        # Refuse BEFORE refresh_view (nothing touched on a refusal); the first refusal leads the REFUSED line.
        refusals = rehearse(spec, a.flags, rerun=a.rerun, identity_spec=identity_spec)
        if refusals:
            raise rf.Refused(f"{refusals[0][1]}\n{format_rehearsal(refusals)}")
        refresh_view()
        row = publish_smoked(spec, a.flags, os.path.abspath(a.spec), queue_cpu=not a.smoke_now, identity_spec=identity_spec)
        if row:
            print(rf.published_line(row, a.flags))
        return 0
    except rf.Refused as e:
        print(f"REFUSED: {e}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
