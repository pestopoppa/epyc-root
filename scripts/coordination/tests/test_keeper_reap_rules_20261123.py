"""Reaper rule fixes (pipeline-mgmt, operator 2026-11-23): future-mtime clamp, classified handoff pins, FILED / CANCELLED / stale-row
release, declared-inputs-only rule, partial vault, pressure window floor. Pure helpers are extracted from the keeper heredoc between
its REAP-RULES markers; the group pass runs end to end through the same temp-tree harness as test_keeper_reap_inputs_ws58 (guarded_rm
is a recorder). Nothing here touches the live tree."""
import glob
import json
import os
import re
import subprocess
import time
import types
import unittest

import pytest
import test_keeper_reap_inputs_ws58 as inp

HERE = os.path.dirname(os.path.abspath(__file__))
KEEPER = inp.KEEPER
DAY = 86400
SYSDIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "system")


def helpers():
    src = open(KEEPER).read().split("<<'PY'", 1)[1]
    block = src.split("# <<REAP-RULES-BEGIN>>", 1)[1].split("# <<REAP-RULES-END>>", 1)[0]
    block = block.split("\n", 1)[1]
    ns = {"os": os, "re": re, "glob": glob, "time": time}
    exec(block, ns)
    return types.SimpleNamespace(**ns)


H = helpers()


def st(m, c):
    return types.SimpleNamespace(st_mtime=m, st_ctime=c)


class Etime(unittest.TestCase):
    def test_future_mtime_ages_by_ctime(self):
        now = 1_800_000_000.0
        far = now + 3 * 365 * DAY                              # a 2030 fixture stamp
        before = H.FUTURE["n"]
        self.assertEqual(H.etime(st(far, now - 5 * DAY), now), now - 5 * DAY)
        self.assertEqual(H.FUTURE["n"], before + 1)

    def test_normal_and_slightly_ahead_mtimes_are_untouched(self):
        now = 1_800_000_000.0
        self.assertEqual(H.etime(st(now - DAY, now), now), now - DAY)
        self.assertEqual(H.etime(st(now + 1800, now), now), now + 1800)   # within the 1 h slop

    def test_ctime_also_in_the_future_keeps_the_dir(self):
        now = 1_800_000_000.0
        far = now + 3 * 365 * DAY
        self.assertEqual(H.etime(st(far, far), now), now)     # fail closed: looks like activity right now


class Mentions(unittest.TestCase):
    ROOT = "/mnt/raid0/llm/tmp/job"
    PAT = re.compile(re.escape(ROOT) + r"(?![A-Za-z0-9_-])")

    def cls(self, text):
        return H.mention_class(text, self.PAT)

    def test_open_box_pins_ticked_box_and_prose_do_not(self):
        self.assertEqual(self.cls("- [ ] run on %s again\n" % self.ROOT), "pin")
        self.assertEqual(self.cls("- [x] result at %s\n" % self.ROOT), "cite")
        self.assertEqual(self.cls("The result is under %s.\n" % self.ROOT), "cite")
        self.assertIsNone(self.cls("nothing here\n"))

    def test_continuation_lines_inherit_their_box(self):
        self.assertEqual(self.cls("- [ ] box\n  evidence in %s\n" % self.ROOT), "pin")
        self.assertEqual(self.cls("- [x] box\n  evidence in %s\n" % self.ROOT), "cite")
        self.assertEqual(self.cls("- [ ] box\n\nplain paragraph %s\n" % self.ROOT), "cite")   # dedented: not the box's

    def test_waiting_wording_pins_and_lean_keep_is_hard(self):
        for w in ("on hold", "waiting for reboot", "awaiting the operator", "keep until Friday", "retained"):
            self.assertEqual(self.cls("- [x] %s: %s\n" % (w, self.ROOT)), "pin", w)
        self.assertEqual(self.cls("%s is KEEP: 4 good quants remain\n" % self.ROOT), "hard")
        self.assertEqual(self.cls("LEAN retention for %s\n" % self.ROOT), "hard")
        self.assertEqual(self.cls("keep: %s\n" % self.ROOT), "hard")

    def test_subpath_only_mention_is_not_a_root_mention_for_cited_pattern(self):
        pat = re.compile(re.escape(self.ROOT) + r"(/[^\s`|;,\)\]'\"<>]*)?")
        self.assertIsNone(H.mention_class("- [ ] see %s/out/RESULT.json\n" % self.ROOT, pat))
        self.assertEqual(H.mention_class("- [ ] see %s and %s/x\n" % (self.ROOT, self.ROOT), pat), "pin")

    def test_waiting_wording_within_two_lines_pins(self):
        near = "Run 23 started.\nanchor %s\nwe keep it until the champion lands\n" % self.ROOT
        self.assertEqual(self.cls(near), "pin")
        far = "we keep it\n\n\n\nx\nx\nanchor %s\nx\nx\nx\nx\n" % self.ROOT
        self.assertEqual(self.cls(far), "cite")

    def test_error_is_hard(self):
        self.assertEqual(H.mention_class("x", None), "hard")

    def test_filed_receipt_releases_pin_but_not_hard(self):
        self.assertTrue(H.handoff_blocks("pin", False))
        self.assertFalse(H.handoff_blocks("pin", True))
        self.assertTrue(H.handoff_blocks("hard", True))
        self.assertFalse(H.handoff_blocks("cite", False))
        self.assertFalse(H.handoff_blocks(None, False))

    def test_completed_and_progress_never_pin_regression(self):
        """Rule 3: the reaper reads only handoffs/active (+FILLERS); never widen HDIR to completed/archived/progress."""
        s = open(KEEPER).read()
        heredoc = s.split("<<'PY'", 1)[1]
        self.assertRegex(heredoc, r"HDIR = '/workspace/handoffs/active'")
        self.assertRegex(heredoc, r"HOFF = \{p: sread\(p\) for p in glob\.glob\(HDIR \+ '/\*\.md'\)\}")
        for bad in ("handoffs/completed", "handoffs/archived", "handoffs/blocked", "progress/"):
            self.assertNotIn(bad, heredoc)


class ReadyRowsAndFillers(unittest.TestCase):
    def setUp(self):
        import tempfile
        self._td = tempfile.TemporaryDirectory()
        self.F = self._td.name + "/"
        for d in ("filing-done", "closed-stale", "grants"):
            os.makedirs(self.F + d)
        self.now = time.time()

    def tearDown(self):
        self._td.cleanup()

    def touch(self, rel, age_h=0):
        p = self.F + rel
        open(p, "w").write("x")
        os.utime(p, (self.now - age_h * 3600,) * 2)

    def test_filed_ready_row_does_not_pin(self):
        self.assertTrue(H.ready_row_pins("r1", self.F, self.now))
        self.touch("filing-done/r1.FILED")
        self.assertFalse(H.ready_row_pins("r1", self.F, self.now))

    def test_closed_stale_marker_releases_only_after_48h_and_not_if_objected(self):
        self.touch("closed-stale/r2.CLOSED-STALE", 10)
        self.assertTrue(H.ready_row_pins("r2", self.F, self.now))
        self.touch("closed-stale/r3.CLOSED-STALE", 49)
        self.assertFalse(H.ready_row_pins("r3", self.F, self.now))
        self.touch("closed-stale/r3.KEEP")
        self.assertTrue(H.ready_row_pins("r3", self.F, self.now))

    def test_stale_candidate(self):
        man = self.F + "r4.json"
        open(man, "w").write("{}")
        G = self.F + "grants/"
        os.utime(man, (self.now - 15 * DAY,) * 2)
        self.assertTrue(H.stale_candidate("r4", man, self.F, G, self.now, 14))
        os.utime(man, (self.now - 13 * DAY,) * 2)
        self.assertFalse(H.stale_candidate("r4", man, self.F, G, self.now, 14))
        os.utime(man, (self.now - 15 * DAY,) * 2)
        self.touch("grants/r4.ended")                         # any grant record at all => not stale
        self.assertFalse(H.stale_candidate("r4", man, self.F, G, self.now, 14))

    def test_filler_statuses_that_release(self):
        for stt in ("COMPLETE", "DONE", "RETIRED", "CANCELLED", "SKIPPED", "WITHDRAWN"):
            self.assertTrue(H.FILL_DONE.match(stt), stt)
        for stt in ("RUNNING", "QUEUED", "PARKED", "READY", ""):
            self.assertFalse(H.FILL_DONE.match(stt), stt)

    def test_vault_subset_takes_evidence_then_smallest_up_to_cap(self):
        evid = re.compile("VERDICT")
        sized = [("/a/big.bin", 90), ("/a/VERDICT.json", 50), ("/a/s1.txt", 5), ("/a/s2.txt", 6)]
        chosen, left = H.vault_subset(sized, 70, evid)
        self.assertEqual(chosen, ["/a/VERDICT.json", "/a/s1.txt", "/a/s2.txt"])
        self.assertEqual(left, ["/a/big.bin"])
        self.assertEqual(H.vault_subset([("/a/x", 10)], 5, evid), ([], ["/a/x"]))

    def test_owner_name_is_sanitised(self):
        self.assertEqual(H.safe_owner("pipeline-mgmt"), "pipeline-mgmt")
        self.assertNotIn("/", H.safe_owner("../../etc/x y"))
        self.assertEqual(H.safe_owner(None), "unknown")
        self.assertEqual(H.safe_owner(".hidden"), "unknown")


class _Base(inp.ReapInputs):
    sysdir = SYSDIR


for _n in [n for n in dir(inp.ReapInputs) if n.startswith("test_")]:
    setattr(_Base, _n, None)                                   # run the harness, not the old-rule tests again


class GroupPass(_Base):
    def run_reaper(self):
        for f in glob.glob(self.flags + "state/reap/logged.json"):
            os.remove(f)                                       # REAP lines are logged once per (dir, verdict): reset between passes
        return super().run_reaper()

    def declare(self, inputs=("inputs",), rid="job-r1"):
        self.packet(keep=[], rid=rid)
        p = self.flags + "ready/%s.json" % rid
        m = json.load(open(p))
        m["scratch_inputs"] = [{"path": x} for x in inputs]
        json.dump(m, open(p, "w"))

    def test_only_manifest_declared_inputs_survive(self):
        self.declare()
        out, handed = self.run_reaper()
        # pre-start files that are NOT declared (launch.sh, helper/, mixed/) are now reclaimable; inputs/ and the result stay
        # (release_inputs, unchanged, frees a declared input it cannot re-derive through guarded_rm as soon as the row is released)
        self.assertEqual(handed, ["helper", "inputs", "launch.sh", "mixed", "out/big.tmp", "work"], out)
        self.assertIn("5 entries", out)
        self.assertIn("manifest-declared only", out)

    def test_old_mtime_rule_still_applies_when_declared_rule_is_unavailable(self):
        self.declare()
        self.sysdir = "/nonexistent"
        out, handed = self.run_reaper()
        self.assertEqual(handed, ["mixed/new.tmp", "out/big.tmp", "work"], out)

    def cite(self, line):
        open(os.path.join(self.hdir, "x.md"), "w").write(line % self.root + "\n")

    def test_filed_row_releases_open_box_pin_but_not_lean(self):
        self.declare()
        self.cite("- [ ] rerun in %s")
        out, handed = self.run_reaper()
        self.assertIn("5 entries", out)                        # FILED receipt exists: the open box no longer pins
        os.remove(self.calls)
        self.cite("LEAN retention: %s is kept")
        out, handed = self.run_reaper()
        self.assertEqual(handed, [], out)
        self.assertIn("handoff-live", out)

    def test_ready_row_pin_released_by_filing_and_cancelled_filler_row(self):
        self.declare()
        other = {"id": "other-r2", "launcher": {"path": os.path.join(self.root, "launch.sh")}}
        json.dump(other, open(self.flags + "ready/other-r2.json", "w"))
        out, handed = self.run_reaper()
        self.assertEqual(handed, [], out)                      # unfiled ready row names the root: pinned
        self.assertIn("ready-manifest:other-r2", out)
        open(self.flags + "filing-done/other-r2.FILED", "w").write("filed\n")
        out, handed = self.run_reaper()
        self.assertTrue(handed, out)                           # filed: no longer pins
        os.remove(self.calls)
        row = ["", "fill-9"] + [""] * 6 + ["CANCELLED"] + [""] * 10 + [" names %s " % self.root, ""]
        open(self.flags + "FILLERS.md", "w").write("|".join(row) + "\n")
        out, handed = self.run_reaper()
        self.assertTrue(handed, out)                           # CANCELLED row does not pin
        os.remove(self.calls)
        row[8] = "RUNNING"
        open(self.flags + "FILLERS.md", "w").write("|".join(row) + "\n")
        out, handed = self.run_reaper()
        self.assertEqual(handed, [], out)
        self.assertIn("FILLERS-live:fill-9", out)

    def test_matured_closed_stale_marker_drops_the_row_so_its_dir_is_released(self):
        self.declare(rid="job-r1")
        os.remove(self.flags + "filing-done/job-r1.FILED")     # never filed: the group would WAIT forever
        out, handed = self.run_reaper()
        self.assertIn("WAIT", out)
        if os.path.exists(self.calls):
            os.remove(self.calls)
        os.makedirs(self.flags + "closed-stale")
        mk = self.flags + "closed-stale/job-r1.CLOSED-STALE"
        open(mk, "w").write("{}")
        os.utime(mk, (self.now - 49 * 3600,) * 2)
        out, handed = self.run_reaper()
        self.assertNotIn("WAIT job-r1", out)
        self.assertEqual(handed, [], out)                      # dropped from groups; the idle pass (disabled here) owns the dir now

    def test_rule8_writes_marker_and_owner_log_only(self):
        self.declare(rid="stale-r9")
        m = self.flags + "ready/stale-r9.json"
        d = json.load(open(m))
        d["owner"] = "pipeline-mgmt"
        json.dump(d, open(m, "w"))
        for f in glob.glob(self.flags + "grants/stale-r9.*") + glob.glob(self.flags + "filing-done/stale-r9.*"):
            os.remove(f)
        os.utime(m, (self.now - 15 * DAY,) * 2)
        out, handed = self.run_reaper()
        self.assertIn("CLOSED-STALE stale-r9", out)
        self.assertTrue(os.path.exists(self.flags + "closed-stale/stale-r9.CLOSED-STALE"))
        self.assertIn("stale-r9", open(self.flags + "closed-stale/pipeline-mgmt.owner.log").read())
        self.assertTrue(os.path.exists(m))                     # the row itself is untouched
        self.assertEqual(handed, [])                           # released only 48 h later


# ---- PM-REAPER-RULES: offline four-class simulation of the REAL keeper pass (replaces the absent reapsim.py) ----
# Prepended to the keeper heredoc: any write, rename, delete or mkdir outside the sandbox is recorded and refused.
AUDIT = """
import os as _o, sys as _s
def _hook(ev, a, box=%r, log=%r):
    if ev == 'open':
        paths = [a[0]] if (a[2] or 0) & (_o.O_WRONLY | _o.O_RDWR | _o.O_CREAT) else []
    elif ev in ('os.rename', 'os.link', 'os.symlink'):
        paths = list(a[:2])
    elif ev in ('os.remove', 'os.rmdir', 'os.mkdir', 'os.utime', 'os.chmod', 'os.truncate', 'shutil.rmtree'):
        paths = [a[0]]
    else:
        return
    for p in paths:
        if isinstance(p, int): continue
        q = _o.path.abspath(_o.fsdecode(p))
        if q != '/dev/null' and not q.startswith(box + '/'):
            with open(log, 'a') as f: f.write(ev + ' ' + q + chr(10))
            raise PermissionError('outside sandbox: ' + q)
_s.addaudithook(_hook)
"""


class Sim:
    """A synthetic tmp tree plus flag plane. guarded_rm is a recorder, so the pass deletes nothing."""
    AGE_D = 8

    def __init__(self, box):
        self.box = os.path.realpath(str(box))
        self.tmp = self.box + "/a/b/"
        self.flags = self.box + "/flags/"
        self.hdir = self.box + "/handoffs"
        self.calls = self.box + "/rm.calls"
        self.violations = self.box + "/violations"
        self.now = time.time()
        for d in (self.tmp, self.hdir, self.flags + "grants", self.flags + "ready", self.flags + "filing-done", self.flags + "state"):
            os.makedirs(d)
        self.write(self.flags + "FILLERS.md", "# none\n")
        self.write(self.hdir + "/x.md", "nothing is cited\n")
        self.write(self.box + "/rm.sh", f'printf "%s\\n" "$@" >> "{self.calls}"\n')

    def write(self, path, body="x", age_d=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(body)
        if age_d is not None:
            os.utime(path, (self.now - age_d * DAY,) * 2)

    def age(self, root):
        for dp, _, fn in os.walk(root, topdown=False):
            for p in [os.path.join(dp, f) for f in fn] + [dp]:
                os.utime(p, (self.now - self.AGE_D * DAY,) * 2)

    def job(self, name, *markers):
        root = self.tmp + name
        self.write(root + "/payload.bin")
        for m in markers:
            self.write(root + "/" + m)
        self.age(root)
        return root

    def row(self, rid, root, ended=False, filed=False):
        """A declared manifest; the job started 9 d ago, so files aged AGE_D are job output."""
        self.write(self.flags + f"ready/{rid}.json", json.dumps(
            {"id": rid, "scratch_root": root, "keep": [], "result_path": root + "/RESULT.json"}), age_d=9)
        if ended:
            self.write(self.flags + f"grants/{rid}.ended", f"rc=0\nstarted={inp.iso(self.now - 9 * DAY)}\n", self.AGE_D)
        if filed:
            self.write(self.flags + f"filing-done/{rid}.FILED", "filed\n", self.AGE_D)

    def run(self):
        """-> (log, set of paths handed to guarded_rm, relative to the synthetic tmp root)."""
        src = inp.heredoc()
        subs = [(r"^F = '[^']+'; G = F \+ 'grants/'; R = F \+ 'ready/'; TMP = '[^']+'$",
                 f"F = {self.flags!r}; G = F + 'grants/'; R = F + 'ready/'; TMP = {self.tmp!r}"),
                (r"^VAULT = '[^']+'; TRASH = '[^']+'$",
                 f"VAULT = {self.box + '/vault/'!r}; TRASH = {self.box + '/trash-absent'!r}"),
                (r"^    HDIR = .*$", f"    HDIR = {self.hdir!r}"),
                (r"'/[^'\s]*/guarded_rm\.sh'", repr(self.box + "/rm.sh"))]
        for pat, rep in subs:
            src, n = re.subn(pat, lambda _m, r=rep: r, src, flags=re.MULTILINE)
            assert n == 1, pat
        # A clean env: no inherited REAP_* override. No sysdir => no live lease store, every KEEP marker blocks.
        env = {"PATH": os.environ["PATH"], "HOME": self.box, "TMPDIR": self.box, "REAP_MODE": "live", "REAP_LEGACY": "0",
               "REAP_DAYS": "1", "REAP_MAX_GIB": "50", "REAP_MAX_DIRS": "200", "REAP_IDLE": "1", "REAP_IDLE_DAYS": "1",
               "REAP_STATE": self.flags + "state/", "REAP_REPORT": "0", "SCRATCH_LEASE_SYSDIR": self.box + "/no-sysdir"}
        r = subprocess.run(["python3", "-I", "-B", "-"], input=AUDIT % (self.box, self.violations) + src,
                           capture_output=True, text=True, env=env, cwd=self.box, timeout=300, check=False)
        assert r.returncode == 0, r.stderr
        assert not os.path.exists(self.violations), self.violations
        handed = []
        if os.path.exists(self.calls):
            with open(self.calls) as f:
                handed = f.read().splitlines()
        assert all(p.startswith(self.tmp) for p in handed), handed
        return r.stdout, {p[len(self.tmp):] for p in handed}


@pytest.fixture
def sim(tmp_path):
    return Sim(tmp_path)


def test_sim_live_but_idle_7d_is_retained(sim):
    for name in ("live-grant", "live-row", "live-box", "live-filler", "live-pid"):
        sim.job(name)
    for name, suffix in (("live-grant", ".grant"), ("live-row", None)):
        # a row elsewhere (no dir of its own) that references the root
        rid = "ref-" + name
        sim.write(sim.flags + f"ready/{rid}.json", json.dumps({"id": rid, "note": sim.tmp + name}))
        if suffix:
            sim.write(sim.flags + "grants/" + rid + suffix, f"root={sim.tmp + name}\n")
    sim.write(sim.hdir + "/x.md", f"- [ ] rerun in {sim.tmp}live-box\n")
    row = ["", "fill-1"] + [""] * 6 + ["RUNNING"] + [""] * 10 + [sim.tmp + "live-filler", ""]
    sim.write(sim.flags + "FILLERS.md", "|".join(row) + "\n")
    proc = subprocess.Popen(["sleep", "600"], cwd=sim.tmp + "live-pid")
    try:
        out, handed = sim.run()
    finally:
        proc.kill()
        proc.wait()
    assert handed == set(), out
    for name, why in (("live-grant", "open-grant:ref-live-grant"), ("live-row", "ready-manifest:ref-live-row"),
                      ("live-box", "handoff-live:x.md"), ("live-filler", "FILLERS-live:fill-1"),
                      ("live-pid", "process-uses-root")):
        assert re.search(rf"REAP-BLOCKED {name}\[idle\]: [^\n]*{re.escape(why)}", out), out


@pytest.mark.parametrize("marker", [".epyc-keep", ".epyc-load-bearing", "KEEP", "LOAD-BEARING", "sibling"])
def test_sim_keep_marked_is_retained_orphaned_or_filed(sim, marker):
    inside = () if marker == "sibling" else (marker,)
    sim.job("kept-orphan", *inside)
    sim.row("kept-r1", sim.job("kept-filed", *inside), ended=True, filed=True)
    if marker == "sibling":
        for name in ("kept-orphan", "kept-filed"):
            sim.write(sim.tmp + name + ".epyc-keep")
    out, handed = sim.run()
    assert handed == set(), out
    assert "REAP-KEEP kept-orphan[idle]" in out
    assert re.search(rf"REAP-BLOCKED kept-filed\[declared\]: [^\n]*{re.escape(marker)}", out), out


def test_sim_only_filed_and_stale_orphan_are_eligible(sim):
    """All four classes in one pass: eligibility of two never leaks to the retained ones."""
    filed = sim.job("filed")
    sim.write(filed + "/RESULT.json", "{}")
    sim.age(filed)
    sim.row("filed-r1", filed, ended=True, filed=True)
    sim.job("orphan")
    sim.job("marked", "KEEP")
    sim.row("idle-r1", sim.job("unfiled"), ended=True)          # terminal but never filed
    sim.row("queued-r1", sim.job("queued"))                     # live row, not even ended
    out, handed = sim.run()
    assert handed == {"filed/payload.bin", "orphan/payload.bin"}, out
    assert "REAP-WAIT unfiled[declared]" in out and "REAP-WAIT queued[declared]" in out
    assert os.path.exists(filed + "/payload.bin")               # recorder only: the pass itself removed nothing


class Static(unittest.TestCase):
    def test_pressure_floor_caps_and_sort(self):
        s = open(KEEPER).read()
        self.assertIn("REAP_MAX_GIB=${REAP_MAX_GIB_PRESSURE:-200}; REAP_MAX_DIRS=${REAP_MAX_DIRS_PRESSURE:-1000}", s)
        self.assertIn("REAP_PRESSURE=$REAP_PRESSURE REAP_IDLE=$REAP_IDLE", s)
        self.assertIn("IDLE_DAYS = max(IDLE_DAYS, float(E.get('REAP_IDLE_FLOOR_DAYS', '1')))", s)
        self.assertIn("return (-(size / 2**30) * max(0.0, (now - newest) / 86400), name)", s)


if __name__ == "__main__":
    unittest.main()
