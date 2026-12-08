"""KEEPER-RESIDENT-TENANT-ACCOUNTING: registration, VRAM budget, measured_with_resident labels, no eviction."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rowflow"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_direct as rdr
from test_rowflow import Fixture

import rowflow as rf

G = 1 << 30


class Resident(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f = tmp.name
        os.makedirs(os.path.join(self.f, "grants"))

    def end(self, rid, rc=0):
        with open(os.path.join(self.f, "grants", rid + ".ended"), "w") as fh:
            fh.write(f"rc={rc} time=2026-12-08T10:00:00Z reason=x\n")

    def read(self, path):
        with open(path) as fh:
            return fh.read()

    def test_register_only_on_success_and_clear(self):
        d = {"resident_after": {"name": "embedder_gpu", "vram_gib": 2.5}}
        for rid, rc, n in (("bad", 1, 0), ("ok", 0, 1)):
            self.assertEqual(rf.resident_mark(self.f, rid, d, True), [])
            self.assertFalse(rf.resident_finalize(self.f, rid, lambda m: None))   # still running
            self.end(rid, rc)
            rf.resident_finalize_all(self.f, lambda m: None)
            self.assertEqual(len(rf.read_residents(self.f)), n)
        self.assertEqual(rf.read_residents(self.f)["embedder_gpu"]["vram_bytes"], int(2.5 * G))
        self.assertTrue(rf.clear_resident(self.f, "embedder_gpu"))
        self.assertEqual(rf.read_residents(self.f), {})

    def test_declaration_forms_and_refusals(self):
        self.assertEqual(rf.parse_resident_after(["a", {"name": "b", "vram_bytes": 5}]),
                         [{"name": "a", "vram_bytes": 0}, {"name": "b", "vram_bytes": 5}])
        for bad in ({"vram_gib": 1}, {"name": "a", "vram_gib": -1}, {"name": "a b"}, 3):
            with self.assertRaises(rf.Refused):
                rf.parse_resident_after(bad)

    def test_budget_holds_oversized_admits_fitting_never_evicts(self):
        self.assertIsNone(rf.resident_budget_refusal(self.f, "big", {"vram_gib": 100}, total=64 * G))
        rf.register_residents(self.f, {"name": "embedder_gpu", "vram_gib": 2.5})
        before = self.read(rf.resident_table_path(self.f))
        self.assertIn("embedder_gpu", rf.resident_budget_refusal(self.f, "big", {"vram_gib": 62}, total=64 * G))
        self.assertIsNone(rf.resident_budget_refusal(self.f, "fit", {"vram_gib": 61.5}, total=64 * G))
        os.makedirs(rf.dry_dir(self.f, "smoked"))
        rf.atomic_json(rf.pass_path(self.f, "smoked"), {"vram_used_max_bytes": 63 * G})
        self.assertIsNotNone(rf.resident_budget_refusal(self.f, "smoked", {}, total=64 * G))
        again = {"resident_after": {"name": "embedder_gpu", "vram_gib": 3}}   # replacing itself is not double-counted
        self.assertIsNone(rf.resident_budget_refusal(self.f, "again", again, total=4 * G))
        self.assertEqual(self.read(rf.resident_table_path(self.f)), before)

    def test_corrupt_table_holds(self):
        with open(rf.resident_table_path(self.f), "w") as fh:
            fh.write("{broken")
        self.assertIn("unreadable", rf.resident_budget_refusal(self.f, "r", {}, total=64 * G))

    def test_jsonl_labels_only_new_lines_and_keeps_mtime(self):
        rf.register_residents(self.f, {"name": "emb", "vram_gib": 1})
        rp = os.path.join(self.f, "r.jsonl")
        with open(rp, "w") as fh:
            fh.write('{"u": 1}\n')
        self.assertEqual(rf.resident_mark(self.f, "r", {"result_path": rp}, True), [{"name": "emb", "vram_bytes": G}])
        with open(rp, "a") as fh:
            fh.write('{"u": 2}\n')
        os.utime(rp, (1000, 1000))
        self.end("r")
        self.assertTrue(rf.resident_finalize(self.f, "r"))
        old, new = [json.loads(x) for x in self.read(rp).splitlines()]
        self.assertNotIn("measured_with_resident", old)
        self.assertEqual(new["measured_with_resident"][0]["name"], "emb")
        self.assertEqual(os.path.getmtime(rp), 1000)
        self.assertIn(f"\nmeasured_with_resident=emb:{G}\n", self.read(os.path.join(self.f, "grants", "r.ended")))

    def test_no_resident_or_cpu_row_is_unlabelled(self):
        rp = os.path.join(self.f, "r.json")
        self.assertEqual(rf.resident_mark(self.f, "r", {"result_path": rp}, True), [])
        rf.register_residents(self.f, "emb")
        self.assertEqual(rf.resident_mark(self.f, "c", {"result_path": rp}, False), [])
        self.assertFalse(os.path.exists(os.path.join(self.f, "resident_pending")))

    def direct(self, rid, vram_gib):
        rp = os.path.join(self.f, rid + ".json")
        d = {"launcher": {"path": "x"}, "regions": "gpu", "window_s": 600, "result_path": rp, "vram_gib": vram_gib}
        o = {"class": "gpu", "stop": os.path.join(self.f, "STOP"), "workdir": self.f,
             "cmd": f"echo '{{\"tok_s\": 1}}' > {rp}"}
        a = mock.Mock(regions=None, gpu_quiet="none", window_s=None, timeout_s=5, no_wait=True)
        with mock.patch.object(rf, "parse_launcher", return_value=o), mock.patch.object(rf, "vram_total_bytes", return_value=64 * G):
            rc = rdr.launch(self.f, rid, d, a, spawn=lambda spec: 1)
        return rc, rp

    def test_run_direct_refuses_and_labels(self):
        rf.register_residents(self.f, {"name": "emb", "vram_gib": 4})
        self.assertEqual(self.direct("big", 62)[0], 2)
        rc, rp = self.direct("fit", 10)
        self.assertEqual(rc, 0)
        spec = rdr.direct_path(self.f, "fit")
        rec = rf.load_json(spec)
        self.assertEqual(rec["measured_with_resident"][0]["name"], "emb")
        rec["argv"] = rec["argv"][-3:]   # the job without region-lock
        rf.atomic_json(spec, rec)
        self.assertEqual(rdr.supervise(spec), 0)
        self.assertEqual(json.loads(self.read(rp))["measured_with_resident"][0]["name"], "emb")


class KeeperTick(unittest.TestCase):
    """allocate() wiring: publish carries the declarations, the budget holds/admits, the grant is tagged."""

    def test_publish_hold_then_grant_tagged(self):
        fx = Fixture()
        self.addCleanup(fx.cleanup)
        rid = "t-resident-20261208"
        spec = fx.spec(rid, fx.job(rid), estimate_s=3600)
        spec.update(vram_gib=62, resident_after="other")
        row = rf.publish(spec, fx.flags)
        self.assertEqual((row["vram_gib"], row["resident_after"]), (62, [{"name": "other", "vram_bytes": 0}]))
        rf.atomic_json(rf.pass_path(fx.flags, rid), {"id": rid, "passed_at": rf.now_iso(),
                                                     "launcher_sha256": row["launcher"]["sha256"]})
        rf.register_residents(fx.flags, {"name": "emb", "vram_gib": 4})
        contract = rf.contract_of
        def gpu(*a, **k):
            return dict(contract(*a, **k), options=[frozenset({rf.GPU})])
        free = (set(), {rf.GPU}, {})
        patches = {"contract_of": gpu, "host_snapshot": lambda *a, **k: free, "gpu_quiet_gate": lambda *a, **k: None,
                   "vram_total_bytes": lambda: 64 * G, "arm_one": lambda *a, **k: (424242, "armed"),
                   "admit": lambda *a: (True, "admitted"), "alive": lambda p: False, "preflight_hold": lambda *a: False,
                   "mem_available_gib": lambda: 512.0, "grant_regions": lambda *a: "mi210_0,136-143"}
        logs = []
        with mock.patch.multiple(rf, **patches):
            self.assertEqual(rf.allocate(fx.flags, log=logs.append), [])
            self.assertTrue(any(x.startswith(f"VRAM-BUDGET {rid}:") for x in logs), logs)
            row["vram_gib"] = 10
            rf.atomic_json(rf.ready_path(fx.flags, rid), row)
            out = rf.allocate(fx.flags, log=logs.append)
        self.assertEqual([x[1] for x in out], [rid], logs)
        self.assertEqual(rf.load_json(rf.granted_path(fx.flags, rid))["measured_with_resident"],
                         [{"name": "emb", "vram_bytes": 4 * G}])
        self.assertFalse([x for x in logs if "failed:" in x and ("RESIDENT" in x or "IDLE-NUDGE" in x)], logs)
        self.assertTrue(os.path.exists(rf.idle_nudge_state_path(fx.flags)))


if __name__ == "__main__":
    unittest.main()
