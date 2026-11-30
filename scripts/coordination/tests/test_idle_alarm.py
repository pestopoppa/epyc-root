#!/usr/bin/env python3
"""Unit tests for scripts/session/idle_alarm.py (D9-ack 2026-11-30: q1 GPU host lane + half-gpu/half-cpu awareness)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "session"))
import idle_alarm as ia  # noqa: E402


class IdleAlarmTests(unittest.TestCase):
    def test_ready_for_dual_half_and_q1_shapes(self):
        grantable = [
            {"id": "hg", "shape": "half-gpu"},
            {"id": "hc", "shape": "half-cpu"},
            {"id": "mq", "shape": "multi-quarter(3)"},
            {"id": "gq1", "shape": "gpu-q1"},
            {"id": "gq3", "shape": "gpu-q3"},
            {"id": "q1c", "shape": "quarter"},
            {"id": "qh", "shape": "quiet-host"},
        ]
        ids = lambda r: [x["id"] for x in ia.ready_for(r, grantable)]  # noqa: E731
        self.assertEqual(ids("gpu-quiet"), ["hg", "gq1", "gq3", "qh"])
        self.assertEqual(ids("q0"), ["hg", "hc", "mq", "q1c", "qh"])
        self.assertEqual(ids("q1"), ["hg", "q1c", "qh"])   # half-cpu & multi-quarter never book q1
        self.assertEqual(ids("q2"), ["hc", "mq", "q1c", "qh"])
        self.assertEqual(ids("q3"), ["hc", "mq", "q1c", "qh"])

    def test_evaluate_idle_alarm_and_drain_suppression(self):
        snaps = [
            {"t": 1000.0, "free": {"q2", "q3", "gpu-quiet"}, "busy": ["q0:hg", "q1:hg"], "cands": 1,
             "util": {"q0": 90.0, "q1": 90.0, "q2": 0.0, "q3": 0.0, "gpu": 0.0}},
            {"t": 1400.0, "free": {"q2", "q3", "gpu-quiet"}, "busy": ["q0:hg", "q1:hg"], "cands": 1,
             "util": {"q0": 90.0, "q1": 90.0, "q2": 0.0, "q3": 0.0, "gpu": 0.0}},
        ]
        qjson = {"buckets": {"GRANTABLE": [{"id": "td19-half", "shape": "half-cpu"}], "RUNNING": []}}
        res = ia.evaluate(snaps, {}, qjson, now=1450.0, idle_s=300.0, stale_s=360.0)
        self.assertTrue(res["alarm"])
        regions = {a["region"] for a in res["alarms"]}
        self.assertEqual(regions, {"q2", "q3"})
        self.assertNotIn("gpu-quiet", regions)   # half-cpu does not alarm on gpu-quiet

    def test_cli_once_dry_run_does_not_write_flag(self):
        with tempfile.TemporaryDirectory() as td:
            log = os.path.join(td, ia.KEEPER_LOG)
            now = ia.datetime.now(ia.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            open(log, "w").write(f"{now} SNAPSHOT free= busy=q0:a,q1:a,q2:a,q3:a,gpu-quiet:a cands=0 util q0=95% q1=95% q2=95% q3=95% gpu=99%\n")
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/session/idle_alarm.py"),
                                "--flags", td, "--once", "--dry-run", "--json"],
                               capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 0, r.stderr)
            doc = json.loads(r.stdout)
            self.assertFalse(doc["alarm"])
            self.assertFalse(os.path.exists(os.path.join(td, ia.FLAG_NAME)))


if __name__ == "__main__":
    unittest.main()
