"""KEEPER-DRAIN-HOLDS-GPU: the two real incidents of handoffs/active/churn-pipeline.md, replayed against plan().
(a) inf75 W3: a row needing gpu-quiet+q2+q3 drained ~5.5 h and idled the MI210 while GPU-only rows were ready.
(b) 2026-11-18: CPU targets (multi-quarter(2), host) blocked by a running CPU row; MI210+q3 held ~6 h.
Both current (q1) and incident-era (q3) GPU host cpus are covered. Negative controls: a GPU-only row that would overrun a
sticky or near drain T on regions the target needs stays held. Token-level caller, as the live keeper is."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rowflow"))
import rowflow as rf

NOW = 1_800_000_000.0
H = 3600.0
GPU_Q1 = frozenset(rf.GPU_Q1_TOKENS)
GPU_Q3 = frozenset({rf.GPU} | {f"c{k}" for k in rf.LEGACY_GPU_Q3_CORES} | {f"t{k}" for k in rf.LEGACY_GPU_Q3_THREADS})
LAYOUTS = (("q1", GPU_Q1), ("q3", GPU_Q3))


def cand(rid, options, shape, rank=50, since=NOW, est=H, window=None, minwin=300, lane="cpu"):
    return {"id": rid, "kind": "grant", "lane": lane, "rank": rank, "lane_count": 1, "gib": 8, "bench": False,
            "options": [frozenset(o) for o in options], "shape": shape, "since": since, "estimate_s": est,
            "window_s": window or est, "min_window_s": minwin}


def gpu(opt, est=H, minwin=300, rid="gpu-only", rank=60):
    return cand(rid, [opt], "gpu", rank=rank, est=est, minwin=minwin, lane="gpu")


def w3(shape="multi-quarter(2)"):
    return cand("inf75-w3", [{rf.GPU, "q2", "q3"}], shape, rank=30, since=NOW - 4 * H, est=2 * H)


def run(rows, busy_q, T, drain_prev=None, gpu_free=True):
    busy = rf.expand(set(busy_q)) | set(busy_q)
    free = (rf.expand(set(rf.QUARTERS)) | set(rf.QUARTERS) | GPU_Q1 | GPU_Q3) - busy
    if not gpu_free:
        free -= {rf.GPU}
    a, idle, _ = rf.plan(free, rows, 1000, now=NOW, grant_ends=[T], region_ends={t: T for t in busy},
                         drain_prev=drain_prev)
    return {c["id"] for c, _ in a}, idle


class W3GpuDrain(unittest.TestCase):
    """W3 itself needs the MI210; q2+q3 are busy with CPU work."""

    def test_fits_before_near_T_admitted_uncapped(self):
        got, _ = run([w3(), gpu(GPU_Q1, est=H)], {"q2", "q3"}, NOW + 1.5 * H)
        self.assertEqual(rf.plan.last_drain[0]["id"], "inf75-w3")
        self.assertIn("gpu-only", got)
        self.assertNotIn("gpu-only", rf.plan.hard_end)

    def test_overrun_with_small_min_window_admitted_capped_at_T(self):
        got, _ = run([w3(), gpu(GPU_Q1, est=5 * H)], {"q2", "q3"}, NOW + 1.5 * H)
        self.assertIn("gpu-only", got)
        self.assertEqual(rf.plan.hard_end["gpu-only"], NOW + 1.5 * H)

    def test_T_beyond_horizon_no_reservation(self):
        for est, capped in ((3 * H, False), (8 * H, True)):
            with self.subTest(est=est):
                got, idle = run([w3(), gpu(GPU_Q1, est=est)], {"q2", "q3"}, NOW + 5.5 * H)
                self.assertIsNone(rf.plan.last_drain)
                self.assertEqual([c["id"] for c, _ in rf.plan.drain_deferred], ["inf75-w3"])
                self.assertIn("gpu-only", got)
                self.assertEqual("gpu-only" in rf.plan.hard_end, capped)
                self.assertFalse(any("draining for" in v for v in idle.values()))

    def test_negative_overrun_of_near_T_is_held(self):
        got, idle = run([w3(), gpu(GPU_Q1, est=5 * H, minwin=5 * H)], {"q2", "q3"}, NOW + 1.5 * H)
        self.assertNotIn("gpu-only", got)
        self.assertIn("draining for", idle[rf.GPU])

    def test_negative_sticky_T_binds_even_a_better_ranked_row(self):
        T = NOW + 1.5 * H
        got, _ = run([w3(), gpu(GPU_Q1, est=5 * H, minwin=5 * H, rank=20)], {"q2", "q3"}, T,
                     drain_prev={"inf75-w3": T})
        self.assertTrue(rf.plan.last_drain[0]["drain_sticky"])
        self.assertNotIn("gpu-only", got)


class CpuTargetsRecurrence(unittest.TestCase):
    """c15-fold-cpu holds q0-q2 until +6 h; MI210 and q3 are free; c14-fold-gpu-r2 is ready."""

    T = NOW + 6 * H

    def mq2(self):
        return cand("rka-mq2", [{"q0", "q2"}], "multi-quarter(2)", rank=30, since=NOW - 4 * H)

    def host(self):   # CPU-only host booking: q0+q2+q3 plus q1 cores 24-35
        return cand("akx-host", [{"q0", "q2", "q3"} | rf.HOST_Q1_CPU], "host", rank=31, since=NOW - 4 * H)

    def test_current_layout_gpu_row_admitted_uncapped(self):
        for targets in (("mq2",), ("host",), ("mq2", "host")):
            for T in (NOW + H, self.T):
                with self.subTest(targets=targets, T=T - NOW):
                    rows = [getattr(self, t)() for t in targets] + [gpu(GPU_Q1, est=12 * H, minwin=12 * H)]
                    got, _ = run(rows, {"q0", "q2"}, T)
                    self.assertIn("gpu-only", got)
                    self.assertNotIn("gpu-only", rf.plan.hard_end)

    def test_mq2_target_never_holds_either_layout(self):
        for name, opt in LAYOUTS:
            with self.subTest(name):
                got, _ = run([self.mq2(), gpu(opt, est=12 * H, minwin=12 * H)], {"q0", "q2"}, self.T)
                self.assertIn("gpu-only", got)

    def test_host_target_sharing_gpu_host_cpus_admits_what_can_end_by_T(self):
        for est, capped in ((3 * H, False), (12 * H, True)):
            with self.subTest(est=est):
                got, _ = run([self.host(), gpu(GPU_Q3, est=est)], {"q0", "q1", "q2"}, self.T)
                self.assertIn("gpu-only", got)
                self.assertEqual("gpu-only" in rf.plan.hard_end, capped)

    def test_negative_host_target_sharing_cpus_holds_an_uncappable_overrun(self):
        host = self.host()
        got, _ = run([host, gpu(GPU_Q3, est=12 * H, minwin=12 * H)], {"q0", "q1", "q2"}, NOW + H,
                     drain_prev={"akx-host": NOW + H})
        self.assertEqual(rf.plan.last_drain[0]["id"], "akx-host")
        self.assertNotIn("gpu-only", got)

    def test_negative_quiet_host_with_gpu_holds_overrun(self):
        quiet = cand("quiet", [set(rf.QUARTERS) | {rf.GPU}], "quiet-host", rank=30, since=NOW - 4 * H)
        got, _ = run([quiet, gpu(GPU_Q1, est=12 * H, minwin=12 * H)], {"q0", "q2"}, self.T)
        self.assertEqual(rf.plan.last_drain[0]["id"], "quiet")
        self.assertNotIn("gpu-only", got)


if __name__ == "__main__":
    unittest.main()
