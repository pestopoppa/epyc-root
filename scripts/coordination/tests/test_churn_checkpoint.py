#!/usr/bin/env python3
"""checkpoint.py + the vidya-belief-quarantine behaviour of flip_checkbox / wrapup / file_result (sandboxed)."""
import io
import json
import os
import re
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

_T = os.path.dirname(os.path.abspath(__file__))
_C = os.path.join(os.path.dirname(_T), "churn")
for p in (_T, _C, os.path.dirname(_T)):
    if p not in sys.path:
        sys.path.insert(0, p)
import test_churn_wrapup as tw  # noqa: E402  (module only: its tests are not re-collected)
import checkpoint as cp  # noqa: E402
import flip_checkbox as fc  # noqa: E402
import wrapup as wu  # noqa: E402

HOLD = "holds:\n- id: other-hold\n  scope: loop-launch\n  sessions: [x]\n- id: vidya-belief-quarantine\n  scope: loop-launch\n  sessions: [vidya]\n"
NOHOLD = "holds:\n- id: other-hold\n  scope: loop-launch\n  sessions: [x]\n"


class _HoldsMixin:
    def set_holds(self, text):
        root = os.environ["EPYC_HOLDS_ROOT"]   # pinned per-test by tests/conftest.py
        d = os.path.join(root, "handoffs", "active")
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, "holds.yaml")
        if text is None:
            if os.path.exists(path):
                os.unlink(path)
        else:
            open(path, "w").write(text)


class FlipQuarantineTests(_HoldsMixin, unittest.TestCase):
    def test_suffix_with_and_without_hold(self):
        self.set_holds(HOLD)
        self.assertTrue(fc.belief_quarantined())
        self.assertEqual(fc.tick_suffix("2026-12-01", None, "ok abc123"), "✅ 2026-12-01 ok abc123")
        self.assertEqual(fc.tick_suffix("2026-12-01", "cc", "ok"), "✅ 2026-12-01 ok")  # supplied belief ignored
        self.assertEqual(fc.tick_suffix("2026-12-01"), "✅ 2026-12-01")
        self.set_holds(NOHOLD)
        self.assertFalse(fc.belief_quarantined())
        self.assertEqual(fc.tick_suffix("2026-12-01", "cc", "ok"), "✅ 2026-12-01 [belief: cc] ok")
        with self.assertRaises(fc.CheckboxFlipError):
            fc.tick_suffix("2026-12-01", None, "ok")

    def test_missing_or_broken_holds_behaves_as_today(self):
        self.set_holds(None)
        self.assertFalse(fc.belief_quarantined())
        self.set_holds("holds: [unclosed\n  - id: vidya-belief-quarantine\n")
        self.assertFalse(fc.belief_quarantined())
        with self.assertRaises(fc.CheckboxFlipError):
            fc.tick_suffix("2026-12-01", None, "ok")

    def test_file_result_tick_line(self):
        import file_result as fr
        self.set_holds(HOLD)
        self.assertNotIn("belief", fr.tick_line("r1", 0, "PASS", {"x": 1.0}, "me"))
        self.set_holds(NOHOLD)
        self.assertIn("[no-belief: row verdict filed by me]", fr.tick_line("r1", 0, "PASS", {"x": 1.0}, "me"))


class CheckpointTests(_HoldsMixin, unittest.TestCase):
    def setUp(self):
        tw.WrapupTests.setUp(self)   # sandbox: bare origin + lane worktree

    _git = staticmethod(tw._git)

    def _args(self, *extra):
        return ["--slug", "demo", "--tick", "D-1 — first task.", "--verdict", "built it", "--lane", self.lane,
                "--flags", self.flags, *extra]

    def _run(self, argv):
        def inproc(jp, a):
            out, err = io.StringIO(), io.StringIO()
            wargs = ["--json", jp, "--lane", a.lane, "--flags", a.flags] + (["--dry-run"] if a.dry_run else [])
            with patch.object(wu, "run_push", tw.fake_push), patch.object(wu, "PUSH_SLEEP_S", 0), \
                    redirect_stdout(out), redirect_stderr(err):
                rc = wu.main(wargs)
            return rc, out.getvalue() + (err.getvalue() if rc else "")
        out = io.StringIO()
        with patch.object(cp, "run_wrapup", inproc), redirect_stdout(out):
            rc = cp.main(argv)
        return rc, out.getvalue()

    def _line(self):
        ho = open(os.path.join(self.lane, "handoffs/active/demo.md")).read()
        return [l for l in ho.splitlines() if "D-1" in l][0]

    def test_quarantined_tick_has_no_belief_tag(self):
        self.set_holds(HOLD)
        rc, out = self._run(self._args("--evidence", "abc1234", "--path", "notes.md"))
        self.assertEqual(rc, 0, out)
        sha = self._git(self.lane, "rev-parse", "HEAD").strip()
        self.assertEqual(out.strip().splitlines()[-1], f"WRAPPED {sha}")
        line = self._line()
        self.assertRegex(line, r"✅ \d{4}-\d{2}-\d{2} built it \[abc1234\]$")
        self.assertNotIn("belief", line)

    def test_without_hold_default_belief_tag(self):
        self.set_holds(NOHOLD)
        rc, out = self._run(self._args())
        self.assertEqual(rc, 0, out)
        self.assertRegex(self._line(), r"✅ \d{4}-\d{2}-\d{2} \[no-belief: checkpoint\] built it$")

    def test_wrapup_validate_belief_optional_only_when_held(self):
        rec = dict(self.rec); rec.pop("belief")
        self.set_holds(HOLD)
        wu.validate(rec)
        self.set_holds(NOHOLD)
        with self.assertRaises(wu.WrapupError):
            wu.validate(rec)

    def test_failure_last_line_and_dry_run_writes_nothing(self):
        self.set_holds(HOLD)
        rc, out = self._run(["--slug", "demo", "--tick", "NO-SUCH-BOX", "--verdict", "v", "--lane", self.lane, "--flags", self.flags])
        self.assertEqual(rc, 1)
        self.assertTrue(out.strip().splitlines()[-1].startswith("CHECKPOINT-FAILED:"), out)
        head = self._git(self.lane, "rev-parse", "HEAD")
        rc, out = self._run(self._args("--dry-run"))
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.strip().splitlines()[-1], "DRY-RUN OK")
        self.assertIn("no belief tag", out)
        self.assertEqual(self._git(self.lane, "rev-parse", "HEAD"), head)
        self.assertNotRegex(self._line(), r"\[x\]")

    def test_real_subprocess_dry_run(self):
        self.set_holds(HOLD)
        r = subprocess.run([sys.executable, os.path.join(_C, "checkpoint.py"), *self._args("--dry-run")],
                           capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip().splitlines()[-1], "DRY-RUN OK")


if __name__ == "__main__":
    unittest.main()
