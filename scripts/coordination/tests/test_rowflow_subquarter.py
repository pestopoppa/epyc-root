"""ws58 2026-11-02 sub-quarter packing: rows whose claim covers < 24 cores of a quarter share that quarter."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rowflow"))
import rowflow as rf  # noqa: E402

ALL = set(rf.REGIONS) | set(rf.CORES) | set(rf.THREADS)
T = lambda *n: {f"t{k}" for k in n}  # noqa: E731


def shape(claim=None, cls="cpu", regions="any-cpu-quarter", nofold=False, gq=""):
    o = {"class": cls}
    if claim:
        o["claim_cpus"] = claim
    if nofold:
        o["nofold"] = True
    if gq:
        o["gpu_quiet"] = gq
    with mock.patch.object(rf, "parse_launcher", return_value=o):
        return rf.row_shape({"regions": regions, "launcher": {"path": "x"}})[0]


def cand(rid, opts, rank=1):
    return {"id": rid, "kind": "grant", "lane": "cpu", "rank": rank, "lane_count": 0, "gib": 0, "bench": False,
            "options": opts, "window_s": 600}


def floating_candidate(rid, width, quarters="q1", **fields):
    row = {"id": rid, "declared_shape": "sub-quarter", "declared_threads": width, "regions": f"any-of {quarters}"}
    with mock.patch.object(rf, "engine_contract_lock", return_value=True):
        contract = rf.contract_of(row, {"class": "cpu"})
    return dict(cand(rid, contract["options"]), floating_width=contract.get("floating_width"),
                shape=contract["shape"], threads=width, **fields)


class FloatingPacking(unittest.TestCase):
    def test_packs_full_quarter_in_decreasing_width_order(self):
        for widths in ((8, 8, 8), (4, 8, 12)):
            with self.subTest(widths=widths):
                rows = [floating_candidate(str(i), width, "q0,q1,q2,q3") for i, width in enumerate(widths)]
                out, _, pending = rf.plan(ALL, rows, 1000)
                self.assertEqual(pending, [])
                self.assertEqual([len(o.intersection(rf.CORES)) for _, o in out], sorted(widths, reverse=True))
                self.assertEqual(set.union(*(set(o) for _, o in out)), rf.qcores("q1") | rf.qthreads("q1", 24))

    def test_partly_used_quarter_is_preferred_and_can_pack_across_holes(self):
        held = rf.cpu_tokens("49,52,55,58,61,64")
        free = ALL - held
        row = floating_candidate("holes", 8, "q2,q3")
        out, _, pending = rf.plan(free, [row], 1000)
        self.assertEqual(pending, [])
        self.assertEqual(len(out[0][1].intersection(rf.qcores("q2"))), 8)
        self.assertFalse(out[0][1] & held)

    def test_q0_smoke_pocket_stays_free(self):
        rows = [floating_candidate(str(i), width, "q0") for i, width in enumerate((12, 8, 4))]
        out, _, pending = rf.plan(ALL, rows, 1000)
        self.assertEqual([c["id"] for c in pending], ["2"])
        self.assertEqual(set.union(*(set(o) for _, o in out)), rf.cpu_tokens("0-19"))

    def test_pinned_whole_row_keeps_its_quarter(self):
        small = floating_candidate("small", 8, "q0,q2")
        whole = cand("whole", [frozenset({"q0"})], rank=10)
        out, _, pending = rf.plan({"q0", "q2"}, [small, whole], 1000)
        self.assertEqual(pending, [])
        self.assertEqual({c["id"]: o for c, o in out}["whole"], {"q0"})
        self.assertTrue(out[0][1].intersection(rf.qcores("q2")))

    def test_two_whole_rows_keep_their_shared_alternatives(self):
        small = floating_candidate("small", 8, "q0,q2,q3")
        options = [frozenset({"q0"}), frozenset({"q2"})]
        whole = [cand(rid, options, rank=10) for rid in ("whole-a", "whole-b")]
        out, _, pending = rf.plan({"q0", "q2", "q3"}, [small, *whole], 1000)
        self.assertEqual(pending, [])
        self.assertTrue(out[0][1].intersection(rf.qcores("q3")))

    def test_floating_requires_explicit_width_and_contract_lock(self):
        row = {"declared_shape": "sub-quarter", "declared_threads": 8, "regions": "any-of q2"}
        launcher = {"class": "cpu", "threads": 8}
        self.assertEqual(rf.contract_of(row, launcher)["options"], [frozenset({"q2"})])
        with mock.patch.object(rf, "engine_contract_lock", return_value=True):
            self.assertIsNone(rf.contract_of({"regions": "any-of q2"}, launcher)["floating_width"])
            self.assertIsNone(rf.contract_of(dict(row, gib=rf.QUARTER_RAM_GIB + 1), launcher)["floating_width"])

    def test_gpu_waiters_and_ram_limit_still_gate_placement(self):
        rows = [floating_candidate(str(i), 8, gib=40) for i in range(3)]
        out, _, _ = rf.plan(ALL, rows, 1000, gpu_queued=True)
        self.assertEqual(len(out), 2)
        self.assertTrue(all(not (o & rf.Q1_GUARD) for _, o in out))
        out, _, _ = rf.plan(ALL, rows, rf.RAM_MARGIN_GIB + 40)
        self.assertEqual(len(out), 1)


class SubQuarter(unittest.TestCase):
    def test_small_claim_holds_only_its_cores(self):
        (o,) = shape("0-3")
        self.assertEqual(o, frozenset({"c0", "c1", "c2", "c3"} | T(96, 97, 98, 99)))
        self.assertEqual(rf.grant_regions({"regions": "any-cpu-quarter"}, o), "0,1,2,3,96,97,98,99")

    def test_gpu_row_holds_host_threads_not_q3(self):
        (o,) = shape(cls="gpu", regions="mi210_0,136-139")
        self.assertEqual(o, frozenset({rf.GPU} | T(136, 137, 138, 139)))
        self.assertNotIn("q1", o)

    def test_whole_quarter_row_unchanged(self):
        opts = shape()
        self.assertEqual(len(opts), 4)
        self.assertTrue(all(len([t for t in o if t in rf.QUARTERS]) == 1 and len(o) == 1 for o in opts))

    def test_two_small_rows_share_a_quarter_and_block_whole_quarter(self):
        free = {"q0"}   # only q0 free (legacy region-only free set)
        a, b = cand("a", shape("0-3")), cand("b", shape("4-11"))
        w = cand("w", shape(), rank=0)
        out, _, pend = rf.plan(free, [w, a, b], 1000)
        placed = {c["id"] for c, _ in out}
        self.assertEqual(placed, {"w"})   # whole q0 free -> top-ranked whole row takes it
        # keeper class fix 2026-11-05: a sub-quarter row breaks a whole free quarter only while more whole quarters are
        # free than whole-quarter rows that fit now -> with q0+q1 free and one whole row, a+b pack q0 and w gets q1
        out, _, pend = rf.plan({"q0", "q1"}, [dict(a, rank=0), dict(b, rank=0), dict(w, rank=5)], 1000)
        got = {c["id"]: o for c, o in out}
        self.assertEqual(set(got), {"a", "b", "w"})   # sub rows pack; q0 is no longer free for w
        self.assertEqual(got["w"], frozenset({"q1"}))
        self.assertEqual(pend, [])

    def test_overlapping_small_rows_do_not_share(self):
        out, _, pend = rf.plan(ALL, [cand("a", shape("0-3")), cand("b", shape("2-5"))], 1000)
        self.assertEqual(len(out), 1)

    def test_cpu_tokens_folds_siblings_and_caps_at_24_cores(self):
        self.assertEqual(rf.cpu_tokens("0-23,96-119"), {"q0"})
        self.assertEqual(rf.cpu_tokens("96-99"), {"c0", "c1", "c2", "c3"} | T(96, 97, 98, 99))
        self.assertEqual(rf.compress(rf.expand({"q2"}) | {"c1"}), ["c1", "q2"])



def gshape(regions="mi210_0,136-143", claim="", gq="exclusive", engine_text=None, nofold=False):
    import tempfile
    o = {"class": "gpu", "gpu_quiet": gq, "claim_cpus": claim, "nofold": nofold, "engine": "/nonexistent/filler_run15.sh"}
    if engine_text is not None:
        f = tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False)
        f.write(engine_text); f.close(); o["engine"] = f.name
    with mock.patch.object(rf, "parse_launcher", return_value=o):
        return rf.row_shape({"regions": regions, "launcher": {"path": "x"}})[0]


class GpuHostThreads(unittest.TestCase):
    """ws58 2026-11-02 18:21Z: inf22-m4-aa-np4-r6 waited on GPU host quarter behind a host row."""

    def test_grant_cpus_engine_books_only_declared_host_threads(self):
        (o,) = gshape(claim="24-47", engine_text="# GRANT_CPUS\n")
        self.assertEqual(o, frozenset({rf.GPU} | T(*range(136, 144))))
        self.assertFalse(o & set(rf.QUARTERS) or o & set(rf.CORES))

    def test_legacy_engine_keeps_its_claim(self):
        (o,) = gshape(claim="24-47")   # the snapshot engine still region-locks 24-47: booking must match it
        self.assertEqual(o, frozenset({rf.GPU, "q1"}))
        # keeper class fix 2026-11-05: a claimless row is a grant-cpus contract (filler_run15 refuses a claimless
        # gpu exclusive row; it never defaults to 0-95) -> gpu-quiet + its host threads only
        (o,) = gshape(claim="", gq="exclusive")
        self.assertEqual(o, frozenset({rf.GPU} | T(*range(136, 144))))

    def test_nofold_or_claimless_legacy_row_locks_no_cpu(self):
        (o,) = gshape(nofold=True)
        self.assertEqual(o, frozenset({rf.GPU} | T(*range(136, 144))))
        (o,) = gshape(gq="shared")
        self.assertEqual(o, frozenset({rf.GPU} | T(*range(136, 144))))

    def test_explicit_cpu_region_claims_cpus(self):
        # keeper class fix 2026-11-05: declared cpus beyond q1 are clipped without evidence; evidence keeps them
        (o,) = gshape(regions="mi210_0,0-23,136-143", claim="0-23,136-143", engine_text="GRANT_CPUS")
        self.assertEqual(o, frozenset({rf.GPU} | T(*range(136, 144))))
        go = {"class": "gpu", "gpu_quiet": "exclusive", "claim_cpus": "0-23,136-143", "engine": "/nonexistent/x.sh"}
        with mock.patch.object(rf, "engine_grant_cpus", return_value=True):
            (o,) = rf.contract_of({"regions": "mi210_0,0-23,136-143", "baseline_ref": "r"}, go)["options"]
        self.assertEqual(o, frozenset({rf.GPU, "q0"} | T(*range(136, 144))))

    def test_gpu_row_runs_beside_whole_host_row(self):
        host_busy = rf.expand(set(rf.QUARTERS))
        free = ALL - host_busy
        (g,) = gshape(engine_text="GRANT_CPUS")
        c = dict(cand("gpu", [g]), lane="gpu")
        out, idle, _ = rf.plan(free, [c], 1000)
        self.assertEqual([x["id"] for x, _ in out], ["gpu"])
        self.assertNotIn(rf.GPU, idle)

    def test_whole_quarter_row_beside_gpu_host_threads(self):
        (g,) = gshape(engine_text="GRANT_CPUS")
        free = ALL - set(g)   # GPU grant open on t136-143
        out, _, _ = rf.plan(free, [cand("w", [frozenset({"q1"})])], 1000)
        self.assertEqual([sorted(o) for _, o in out], [["q1"]])

    def test_quarter_with_a_busy_core_is_not_whole_free(self):
        free = ALL - {"c40", "t136"}   # a sub-quarter row holds core 40 (+ its sibling)
        out, _, pend = rf.plan(free, [cand("w", [frozenset({"q1"})])], 1000)
        self.assertEqual(out, [])
        out, _, _ = rf.plan(free, [cand("s", shape("24-27"))], 1000)
        self.assertEqual(len(out), 1)

    def test_grant_records_exact_cpu_list(self):
        self.assertEqual(rf.grant_cpus("q1"), "24-47,120-135")
        self.assertEqual(rf.grant_cpus("mi210_0,136-143"), "136-143")
        self.assertEqual(rf.grant_cpus("0,1,96,97"), "0,1,96,97")
        import tempfile
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "grants"))
        line = rf.write_grant(d, "r", "mi210_0,136-143", {rf.GPU} | T(136), 600)
        # explicit-cpu regions: cpus= would repeat them, so the grant keeps exactly regions/start/end/holds
        self.assertEqual(sorted(kv.split("=", 1)[0] for kv in line.split()), ["end", "holds", "regions", "start"], line)
        self.assertIn("holds=gpu-quiet,t136", line)
        line = rf.write_grant(d, "r", "mi210_0,q0", {rf.GPU, "q0"}, 600)
        self.assertTrue(line.endswith("cpus=0-23,96-111"), line)   # a quarter token expands: cpus= carries the list

    def test_gpu_row_with_reviewed_legacy_engine_books_q3_and_gpu(self):
        # inf22 M4 A/A: reviewed pre-GRANT_CPUS engine locks --claim-cpus 24-47, so allocator books q1 + gpu-quiet
        import tempfile
        d = tempfile.mkdtemp()
        eng = os.path.join(d, "filler_run15.sh")
        open(eng, "w").write("#!/bin/bash\n# legacy engine without the marker\n")
        lp = os.path.join(d, "launch.sh")
        open(lp, "w").write(f"#!/bin/bash\nexec bash {eng} --id r --class gpu --gpu-quiet exclusive --claim-cpus 24-47 "
                            f"--role bench --min-window 1800 --stop {d}/STOP --cmd /bin/true --complete-cmd /bin/true\n")
        row = {"id": "r", "regions": "mi210_0,136-143", "launcher": {"path": lp}, "lane": "gpu", "gib": 64}
        opts, _ = rf.row_shape(row)
        self.assertEqual(len(opts), 1)
        self.assertIn("q1", opts[0]); self.assertIn(rf.GPU, opts[0])
        # gpu-q1 NARROW: a GRANT_CPUS GPU-timing row is gpu-q1 = gpu-quiet + 40-47 + 136-143;
        # q1 cores 24-39 are not held (and nothing is lent)
        open(eng, "a").write("# GRANT_CPUS\n")
        c = rf.contract_of(row)
        self.assertEqual(c["shape"], "gpu-q1")
        self.assertNotIn("q1", c["options"][0]); self.assertIn(rf.GPU, c["options"][0]); self.assertIn("c40", c["options"][0])
        self.assertFalse(rf.expand(c["options"][0]) & rf.GPU_TIMING_NEVER_HELD)

class FarDrain(unittest.TestCase):
    def setUp(self):   # D9 2026-11-18: these fixtures put T beyond DRAIN_RESERVE_HORIZON_S; pin it wide to test the cap/backfill itself
        self._hz = rf.DRAIN_RESERVE_HORIZON_S
        # NOT horizon coverage: these tests exercise backfill/cap semantics, so the horizon is raised to 24 h to keep
        # every drain reserving; the real setting (7200 s, partial-host only) is covered in test_rowflow_drain_horizon.py
        rf.DRAIN_RESERVE_HORIZON_S = 24 * 3600

    def tearDown(self):
        rf.DRAIN_RESERVE_HORIZON_S = self._hz

    def test_far_T_still_drains_and_backfills(self):
        now = 1_000_000.0
        host = dict(cand("h", [frozenset(rf.REGIONS)], rank=0), shape="quiet-host")
        short = dict(cand("s", [frozenset({q}) for q in rf.QUARTERS]), window_s=3600)
        longr = dict(cand("l", [frozenset({q}) for q in rf.QUARTERS]), window_s=5 * 3600)
        out, idle, _ = rf.plan({"q3"}, [host, longr, short], 1000, now=now, grant_ends=[now + 3 * 3600])
        self.assertIsNotNone(rf.plan.last_drain)
        self.assertEqual([(c["id"], sorted(o)) for c, o in out], [("s", ["q3"])])


if __name__ == "__main__":
    unittest.main()
