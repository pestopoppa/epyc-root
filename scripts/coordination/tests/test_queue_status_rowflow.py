"""queue_status.py reads live rowflow state (ready/grants/dryrun/filing-done/keeper log), never FILLERS.md."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import UTC, datetime
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", ".claude", "skills", "inference-backlog-scheduling", "scripts"))
import queue_status as qs  # noqa: E402


def w(path, text=""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text if isinstance(text, str) else json.dumps(text))


def packing_status(flags, rf, widths, *, occupied=False, declared=True):
    """Run the planner, locked grant writer and queue status against a fixed snapshot."""
    now = datetime(2026, 12, 28, 12, tzinfo=UTC)
    engine = os.path.join(flags, "filler_run15.sh")
    launcher = os.path.join(flags, "launch.sh")
    w(engine, "#!/bin/bash\n# CONTRACT_LOCK\n")
    w(launcher, "#!/bin/bash\n")
    manifest = {}
    cands = []
    for i, width in enumerate(widths):
        rid = f"row-{i}"
        row = {"schema": rf.SCHEMA, "id": rid, "owner": "test", "lane": "cpu",
               "declared_shape": "sub-quarter", "declared_threads": width, "regions": "any-of q1",
               "launcher": {"path": launcher}, "priority_rank": 10}
        if not declared:
            row.pop("declared_shape")
        contract = rf.contract_of(row, {"class": "cpu", "engine": engine}, flags=flags)
        manifest[rid] = dict(row, shape=contract["shape"])
        w(f"{flags}/ready/{rid}.json", manifest[rid])
        w(f"{flags}/dryrun/{rid}/PASS.json", {"launcher_sha256": rf.sha256(launcher)})
        cands.append(dict(contract, id=rid, kind="grant", rank=10, lane_count=0, lane="cpu", gib=0, window_s=600))

    available = rf.expand({"q1"}) | rf.qthreads("q1", 24)
    original_hold = rf.cpu_tokens("24-31") if occupied else set()
    with mock.patch.object(rf, "grant_start", return_value=now):
        if original_hold:
            rf.write_row_grant_locked(flags, "prior", rf.tokens_cpus(original_hold), original_hold, 600)
        assigned, _, _ = rf.plan(available - original_hold, cands, 1000, now=now.timestamp())
        for cand, option in assigned:
            rid = cand["id"]
            regions = rf.grant_regions(manifest[rid], option)
            line, clash = rf.write_row_grant_locked(flags, rid, regions, option, 600, rf.lock_cpus(option))
            assert line and clash is None

    grants = rf.open_grants(flags)
    busy, free, holders = rf.host_snapshot(flags, grants, rl={})
    idle = rf.idle_partial_quarters(flags, free & available, busy, grants, holders)
    log = ["2026-12-28T12:00:00Z SNAPSHOT free=- busy=-"]
    log.extend(f"2026-12-28T12:00:00Z IDLE-WHY {q}: {why}" for q, why in sorted(idle.items()))
    w(os.path.join(flags, qs.KEEPER_LOG), "\n".join(log) + "\n")

    with (mock.patch.object(qs, "_rowflow", return_value=rf),
          mock.patch.object(qs, "datetime", wraps=datetime) as clock,
          mock.patch.object(qs, "measure_util", return_value=None),
          mock.patch.object(qs, "keeper_stale", return_value=None)):
        clock.now.return_value = now
        rendered = []
        for extra in (["--json"], []):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                assert qs.main(["--flags", flags, *extra]) == 0
            rendered.append(buf.getvalue())
    status = json.loads(rendered[0])
    running = status["buckets"]["RUNNING"]
    queued = status["buckets"]["GRANTABLE"]
    cores = busy.intersection(rf.qcores("q1"))
    return {
        "running": len(running),
        "queued": len(queued),
        "packable_cores_free": 24 - len(cores),
        "declared_cores_running": sum(manifest[x["id"]]["declared_threads"] for x in running),
        "assignments": {x["id"]: x["regions"] for x in running},
        "idle": status["idle"],
        "text": rendered[1],
    }


class PackingStatus(unittest.TestCase):
    def test_packed_grants_and_idle_cores_render(self):
        with tempfile.TemporaryDirectory() as flags:
            before = packing_status(flags, qs._rowflow(), (8, 8), occupied=True, declared=False)
        with tempfile.TemporaryDirectory() as flags:
            result = packing_status(flags, qs._rowflow(), (8, 8), occupied=True)
        self.assertEqual((before["running"], before["queued"], before["packable_cores_free"]), (0, 2, 16))
        self.assertIn("16 cores free for packing", before["text"])
        self.assertEqual((result["running"], result["queued"], result["packable_cores_free"]), (2, 0, 0))
        self.assertEqual(len(result["assignments"]), 2)
        self.assertIn("0 cores free", result["idle"]["q1"])
        self.assertIn("RUNNING (2)", result["text"])
        self.assertIn("GRANTABLE/QUEUED (0)", result["text"])
        self.assertIn("0 cores free for packing", result["text"])


class Fixture(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.f = f = self.td.name
        w(os.path.join(f, "FILLERS.md"), "| garbage |\n")   # must be ignored
        rf = qs._rowflow()
        lp = os.path.join(f, "launcher.sh"); w(lp, "#!/bin/bash\n")
        sha = rf.sha256(lp)

        def row(i, **kw):   # a real epyc.row.v3 row: rowflow.rows() ignores anything else (NOT-A-ROW)
            w(os.path.join(f, "ready", i + ".json"), {"schema": rf.SCHEMA, "id": i, "owner": "o-" + i, "lane": "l-" + i,
                                                      "launcher": {"path": lp}, "shape": "quarter", "priority_rank": 5.0, **kw})
        ok = {"launcher_sha256": sha}
        row("run1", shape="gpu-q3")
        w(f + "/grants/run1.grant", "regions=mi210_0,184-191 start=2026-11-07T17:13Z end=2026-11-07T22:06Z holds=x\n")
        row("ready-cpu"); w(f + "/dryrun/ready-cpu/PASS.json", ok)
        row("ready-gpu", shape="gpu-q3"); w(f + "/dryrun/ready-gpu/PASS.json", ok)
        row("smoke"); w(f + "/dryrun/smoke/RUNNING.json", {"pid": os.getpid(), "started": "T0"})
        row("failed"); w(f + "/dryrun/failed/FAIL-1.json", {"reason": "boom", **ok})
        row("parked")
        for n in (1, 2, 3):
            w(f + f"/dryrun/parked/FAIL-{n}.json", {"reason": f"bad{n}", **ok})
        stop = os.path.join(f, "STOPFILE"); w(stop)
        row("stopped", stop_file=stop); w(f + "/dryrun/stopped/PASS.json", ok)
        row("done-filed"); w(f + "/grants/done-filed.ended", "rc=0"); w(f + "/filing-done/done-filed.FILED")
        row("done-unfiled"); w(f + "/grants/done-unfiled.complete")
        w(os.path.join(f, "ready", "gone.json.withdrawn-x"), {"id": "gone"})
        w(f + "/" + qs.KEEPER_LOG,
          "2026-11-07T17:00:00Z SNAPSHOT free=q2 busy=q0:old\n2026-11-07T17:00:00Z IDLE-WHY q9: stale\n"
          "2026-11-07T17:05:00Z SNAPSHOT free=q2,q3 busy=gpu-quiet:run1,q0:x\n"
          "2026-11-07T17:05:00Z IDLE-WHY q2: nothing fits\n")

    def tearDown(self):
        self.td.cleanup()

    def test_classify(self):
        r = qs.classify(self.f)
        ids = lambda k: sorted(x["id"] for x in r[k])  # noqa: E731
        self.assertEqual(ids("RUNNING"), ["run1"])
        self.assertEqual(ids("GRANTABLE"), ["ready-cpu", "ready-gpu"])
        self.assertEqual(ids("SMOKE-QUEUED"), ["smoke"])
        self.assertEqual(ids("FAILED"), ["failed"])
        self.assertEqual(ids("PARKED"), ["parked"])
        self.assertEqual(ids("BLOCKED"), ["stopped"])
        self.assertEqual(r["UNFILED-ENDED"], 1)
        g = {x["id"]: x for x in r["GRANTABLE"]}
        self.assertIsNone(g["ready-cpu"]["gpu_wait"])
        self.assertIn("gpu-quiet:run1", g["ready-gpu"]["gpu_wait"])
        self.assertEqual(r["keeper"]["idle_why"], {"q2": "nothing fits"})

    def test_deferred_host_is_visible_in_queue(self):
        rf = qs._rowflow()
        real_contract = rf.contract_of
        def contract(row, **kw):
            if row.get("id") == "ready-cpu":
                return {"shape": "host", "options": [frozenset({"q0", "q1", "q2", "q3"})]}
            return real_contract(row, **kw)
        with mock.patch.object(rf, "contract_of", side_effect=contract), mock.patch.object(rf, "host_after_gpu_count", return_value={"gpu-a", "gpu-b"}):
            rec = next(x for x in qs.classify(self.f)["GRANTABLE"] if x["id"] == "ready-cpu")
            self.assertEqual(rec["reason"], "DEFERRED-AFTER-GPU-QUEUE (2 GPU rows queued)")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(qs.main(["--flags", self.f]), 0)
            self.assertIn(rec["reason"], buf.getvalue())

    def test_json_and_text(self):
        qs.measure_util = lambda: None
        for argv in (["--flags", self.f, "--json"], ["--flags", self.f]):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(qs.main(argv), 0)
            out = buf.getvalue()
            if "--json" in argv:
                j = json.loads(out)
                self.assertEqual([x["id"] for x in j["buckets"]["RUNNING"]], ["run1"])
                self.assertEqual(j["unfiled_ended"], 1)
            else:
                for h in ("RUNNING (1)", "GRANTABLE/QUEUED (2)", "PARKED/BLOCKED (2)", "IDLE", "UNFILED-ENDED: 1", "GPU: waiting"):
                    self.assertIn(h, out)
                self.assertNotIn("FILLERS", out.replace("FILLERS.md is retired", ""))


if __name__ == "__main__":
    unittest.main()
