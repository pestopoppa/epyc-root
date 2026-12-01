"""KEEPER-GRANT-CAP: maximum grant length for non-resumable rows + warning on unmeasured estimates."""
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

_COORD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_COORD, "rowflow"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publish_row as pr
import rowflow as rf
from test_rowflow import Fixture


class CapHelper(unittest.TestCase):
    def test_caps_non_resumable_above_limit(self):
        win, capped = rf.cap_non_resumable_window(52 * 3600, resumable=False)
        self.assertTrue(capped)
        self.assertEqual(win, rf.NON_RESUMABLE_MAX_GRANT_S)

    def test_leaves_within_limit_and_resumable_uncapped(self):
        self.assertEqual(rf.cap_non_resumable_window(14400, resumable=False), (14400, False))
        self.assertEqual(rf.cap_non_resumable_window(52 * 3600, resumable=True), (52 * 3600, False))
        self.assertEqual(rf.cap_non_resumable_window(52 * 3600, resumable=False, max_grant_s=0), (52 * 3600, False))
        self.assertEqual(rf.cap_non_resumable_window(20000, resumable=False, max_grant_s=14400), (14400, True))


class UnmeasuredWarning(unittest.TestCase):
    def test_publish_row_warns_non_autokernel_unmeasured_estimate(self):
        spec = {"id": "codex-bfcl-test", "owner": "codex", "lane": "cpu", "estimate_s": 21600}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pr.check_smoke_estimate(spec)
        self.assertIn("WARN estimate-unmeasured:", out.getvalue())
        self.assertTrue(any(w.startswith("estimate-unmeasured:") for w in spec.get("publish_warnings") or []))

    def test_measured_estimate_emits_no_unmeasured_warning(self):
        with tempfile.TemporaryDirectory() as td:
            sm = os.path.join(td, "smoke_measure.json")
            with open(sm, "w") as f:
                json.dump({"unit_s": 100.0, "units_measured": 1, "loads_s": 60.0}, f)
            spec = {"id": "codex-measured", "owner": "codex", "lane": "cpu", "estimate_s": 21600,
                    "estimate_basis": {"smoke_measure": sm, "units": 100}}
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                pr.check_smoke_estimate(spec)
            self.assertEqual(out.getvalue(), "")
            self.assertFalse(spec.get("publish_warnings"))
            self.assertIsNone(rf.estimate_unmeasured_warning(spec))

    def test_provisional_basis_warns_unless_gate_plan(self):
        prov = {"estimate_s": 7200, "estimate_basis": {"provisional": True, "reason": "pre-smoke", "rebook_from": "s.json"}}
        self.assertIsNotNone(rf.estimate_unmeasured_warning(prov))
        gate = dict(prov, generator={"profile": "gate"}, estimate_basis={"provisional": True, "units": 10, "reason": "x", "rebook_from": "s.json"})
        self.assertIsNone(rf.estimate_unmeasured_warning(gate))


class PublishGrantCap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fx = Fixture()

    @classmethod
    def tearDownClass(cls):
        cls.fx.cleanup()

    def test_non_resumable_52h_estimate_refused_at_publish(self):
        d = self.fx.job("t-cap-52h-20261201")
        spec = self.fx.spec("t-cap-52h-20261201", d, estimate_s=156000)
        with self.assertRaises(rf.Refused) as cm:
            rf.publish(spec, self.fx.flags)
        self.assertIn("NON_RESUMABLE_MAX_GRANT_S", str(cm.exception))
        self.assertIn("resumable", str(cm.exception))

    def test_non_resumable_window_margin_capped_and_warned_at_publish(self):
        d = self.fx.job("t-cap-margin-20261201")
        # est=40000s <= 43200s, but 1.2*est + 300 = 48300s > 43200s -> capped to 43200s
        spec = self.fx.spec("t-cap-margin-20261201", d, estimate_s=40000)
        row = rf.publish(spec, self.fx.flags)
        self.assertEqual(row["window_s"], rf.NON_RESUMABLE_MAX_GRANT_S)
        self.assertTrue(any(w.startswith("grant-cap:") for w in row.get("publish_warnings") or []), row.get("publish_warnings"))
        self.assertTrue(any(w.startswith("estimate-unmeasured:") for w in row.get("publish_warnings") or []), row.get("publish_warnings"))

    def test_resumable_long_estimate_allowed_at_publish(self):
        d = self.fx.job("t-cap-resumable-20261201")
        spec = self.fx.spec("t-cap-resumable-20261201", d, estimate_s=156000, resumable=True)
        row = rf.publish(spec, self.fx.flags)
        self.assertGreater(row["window_s"], rf.NON_RESUMABLE_MAX_GRANT_S)

    def test_rebook_gpu_smoke_respects_non_resumable_cap(self):
        with tempfile.TemporaryDirectory() as td:
            sm = os.path.join(td, "smoke_measure.json")
            with open(sm, "w") as f:
                json.dump({"unit_s": 500.0, "units_measured": 1, "loads_s": 0.0}, f)
            row = {"lane": "gpu", "estimate_s": 600, "min_window_s": 300, "window_s": 1020,
                   "estimate_basis": {"units": 100}, "resumable": False}
            # derived = ceil(500 * 100 * 1.25) = 62500s > 43200s cap
            with self.assertRaisesRegex(rf.Refused, "SMOKE-ESTIMATE"):
                rf.rebook_gpu_smoke(dict(row), sm)


class KeeperTickGrantCap(unittest.TestCase):
    def _grant_duration_s(self, grant_text):
        m_s = re.search(r"start=(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z)", grant_text)
        m_e = re.search(r"end=(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z)", grant_text)
        self.assertTrue(m_s and m_e, grant_text)
        t0 = dt.datetime.strptime(m_s.group(1), "%Y-%m-%dT%H:%MZ")
        t1 = dt.datetime.strptime(m_e.group(1), "%Y-%m-%dT%H:%MZ")
        return int((t1 - t0).total_seconds())

    def test_keeper_caps_preexisting_52h_non_resumable_grant_and_warns_unmeasured(self):
        fx = Fixture()
        self.addCleanup(fx.cleanup)
        rid = "t-keeper-52h-20261201"
        d = fx.job(rid)
        row = rf.publish(fx.spec(rid, d, estimate_s=3600), fx.flags)
        # Simulate a legacy/pre-existing manifest with a 52 h non-resumable window and no estimate_basis
        row["estimate_s"] = 156000
        row["window_s"] = 52 * 3600
        row["book_s"] = 117000
        row["resumable"] = False
        row.pop("estimate_basis", None)
        rf.atomic_json(rf.ready_path(fx.flags, rid), row)
        rf.atomic_json(rf.pass_path(fx.flags, rid), {
            "id": rid, "passed_at": rf.now_iso(),
            "launcher_sha256": row["launcher"]["sha256"],
        })
        logs = []
        with mock.patch.object(rf, "arm_one", return_value=(424242, f"{rid} pid=424242")), \
             mock.patch.object(rf, "admit", return_value=(True, "admitted")), \
             mock.patch.object(rf, "alive", return_value=False), \
             mock.patch.object(rf, "preflight_hold", return_value=False), \
             mock.patch.object(rf, "mem_available_gib", return_value=512.0), \
             mock.patch.object(rf, "hostutil") as mock_hu:
            mock_hu.measure.return_value = {"q0": 0.0, "q1": 0.0, "q2": 0.0, "q3": 0.0, "gpu": {"busy": 0, "vram_pct": 0}}
            mock_hu.regions_pct.return_value = {}
            out = rf.allocate(fx.flags, log=logs.append)
        self.assertTrue(any(ev[0] == "grant" and ev[1] == rid for ev in out), (out, logs))
        gpath = os.path.join(fx.flags, "grants", f"{rid}.grant")
        self.assertTrue(os.path.exists(gpath), logs)
        with open(gpath) as f:
            gtext = f.read()
        dur_s = self._grant_duration_s(gtext)
        self.assertLessEqual(dur_s, rf.NON_RESUMABLE_MAX_GRANT_S)
        self.assertEqual(dur_s, rf.NON_RESUMABLE_MAX_GRANT_S)
        self.assertTrue(any(l.startswith(f"GRANT-CAP {rid}:") for l in logs), logs)
        self.assertTrue(any(l.startswith(f"ESTIMATE-UNMEASURED {rid}:") for l in logs), logs)


if __name__ == "__main__":
    unittest.main()
