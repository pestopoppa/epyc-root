"""KEEPER-FAST-COMPLETE-FLAG (D9-ack 2026-12-08): an rc=0 completion under 5% of estimate_s is flagged in the keeper log and
queue_status; the row's state, receipts and manifest are never changed."""
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rowflow"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", ".claude", "skills", "inference-backlog-scheduling", "scripts"))
import queue_status as qs  # noqa: E402
import rowflow as rf  # noqa: E402

RID = "c12-r1"
EST = 25200


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class FastComplete(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.f = self.tmp.name
        for d in ("grants", "ready"):
            os.makedirs(os.path.join(self.f, d))
        self.t0 = float(int(time.time()) - 40000)
        self.logs = []

    def tearDown(self):
        self.tmp.cleanup()

    def row(self, elapsed=5, rc=0, est=EST, complete=True, started=True):
        m = {"schema": "epyc.row.v3", "id": RID, "owner": "autokernel", "lane": "cpu", "launcher": {"path": "/nonexistent"}}
        if est is not None:
            m["estimate_s"] = est
        with open(rf.ready_path(self.f, RID), "w") as fh:
            json.dump(m, fh)
        with open(os.path.join(self.f, "grants", RID + ".ended"), "w") as fh:
            fh.write(f"rc={rc} time={iso(self.t0 + elapsed)} reason=complete\n")
            if started:
                fh.write(f"started={iso(self.t0)}\n")
        if complete:
            open(os.path.join(self.f, "grants", RID + ".complete"), "w").close()

    def snapshot(self):
        out = {}
        for d in ("grants", "ready"):
            for n in os.listdir(os.path.join(self.f, d)):
                with open(os.path.join(self.f, d, n)) as fh:
                    out[d, n] = fh.read()
        return out

    def test_5s_of_7h_flagged_once_and_state_unchanged(self):
        self.row()
        before, state = self.snapshot(), rf.status(self.f, RID)["state"]
        rf.log_fast_completes(self.f, log=self.logs.append)
        rf.log_fast_completes(self.f, log=self.logs.append)
        self.assertEqual(len(self.logs), 1)
        self.assertIn(f"FAST-COMPLETE {RID}: rc=0 after 5s", self.logs[0])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((state, rf.status(self.f, RID)["state"]), ("done", "done"))

    def test_threshold(self):
        for elapsed, flagged in ((1259, True), (1260, False), (EST, False)):
            with self.subTest(elapsed=elapsed):
                self.row(elapsed=elapsed)
                self.assertEqual(rf.fast_complete(self.f, RID) is not None, flagged)

    def test_not_flagged(self):
        for name, kw in (("rc!=0", {"rc": 75}), ("no estimate", {"est": None}), ("zero estimate", {"est": 0}),
                         ("negative estimate", {"est": -1}), ("junk estimate", {"est": "x"}),
                         ("no started= (elapsed unknown)", {"started": False}), ("no .complete", {"complete": False})):
            with self.subTest(name):
                p = os.path.join(self.f, "grants", RID + ".complete")
                if os.path.exists(p):
                    os.remove(p)
                self.row(**kw)
                self.assertIsNone(rf.fast_complete(self.f, RID))

    def test_old_receipt_not_scanned(self):
        self.row()
        self.assertEqual(rf.fast_completes(self.f, now=time.time() + rf.FAST_COMPLETE_WINDOW_S + 60), [])

    def test_queue_status_surfaces_it(self):
        self.row()
        for args, want in ((["--flags", self.f], "FAST-COMPLETE (1)"), (["--flags", self.f, "--json"], '"fast_complete"')):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(qs.main(args), 0)
            self.assertIn(want, buf.getvalue())
            self.assertIn(RID, buf.getvalue())
        self.assertEqual(qs.classify(self.f, owner="someone-else")["FAST-COMPLETE"], [])


if __name__ == "__main__":
    unittest.main()
