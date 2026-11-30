#!/usr/bin/env python3
"""D9-ack 2026-11-30: MI210 PCIe-local q1 host lane (40-47/136-143), backward-compat gpu-q3 alias, clean q0/q2/q3
CPU quarters, native dual-half packing (half-gpu: q0+q1+mi210_0 || half-cpu: q2+q3), and run_direct.sh shape support."""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_rowflow_shape_evidence import ALL_TOKENS, Fx, rf  # noqa: E402
import run_direct as rd  # noqa: E402


def _cand(row, flags, rank=20, lane=None):
    k = rf.contract_of(row, flags=flags)
    return {
        "id": row["id"],
        "kind": "grant",
        "lane": lane or row.get("lane") or "cpu",
        "rank": rank,
        "lane_count": 0,
        "gib": int(row.get("gib") or 48),
        "bench": k["bench"],
        "options": k["options"],
        "shape": k["shape"],
        "since": time.time(),
        "window_s": 3600,
        "estimate_s": 3600,
        "threads": k["threads"],
        "cpu_only": k["cpu_only"],
    }


def _free_only(quarters, include_gpu=True):
    busy = set()
    for q in set(rf.QUARTERS) - set(quarters):
        busy |= rf.expand({q})
    if not include_gpu:
        busy.add(rf.GPU)
    return {t for t in ALL_TOKENS if t not in busy}


class Q1HostLaneAndDualHalf(Fx):
    def _enable_contract_lock(self, rid):
        with open(os.path.join(self.root, rid, "filler_run15.sh"), "a") as f:
            f.write("# CONTRACT_LOCK\n# GRANT_CPUS\n")

    def test_q1_topology_constants_and_smoke_pockets(self):
        self.assertEqual(rf.GPU_HOST_QUARTER, "q1")
        self.assertEqual(rf.CPU_CLEAN_QUARTERS, ("q0", "q2", "q3"))
        self.assertEqual(rf.GPU_HOST_CORES, frozenset(range(40, 48)))
        self.assertEqual(rf.GPU_HOST_THREADS, frozenset(range(136, 144)))
        self.assertEqual(rf.LIGHT_CORES, frozenset(range(36, 40)))
        self.assertNotIn("q1", rf.SMOKE_POCKETS)
        self.assertEqual(set(rf.SMOKE_POCKETS), {"q0", "q2", "q3"})
        self.assertFalse(rf.POCKET_TOKENS & {f"t{k}" for k in rf.GPU_HOST_THREADS})

    def test_gpu_q1_canonical_and_legacy_gpu_q3_alias(self):
        # Canonical gpu-q1 timing row
        lp1 = self.launcher("g-q1", cls="gpu", cmd="llama-bench -t 8", extra="--no-fold-siblings --role bench --gpu-quiet shared")
        self._enable_contract_lock("g-q1")
        r1 = rf.publish(self.spec("g-q1", lp1, lane="gpu", shape="gpu-q1", regions="mi210_0,40-47,136-143"), self.flags)
        k1 = rf.contract_of(r1, flags=self.flags)
        self.assertEqual(k1["shape"], "gpu-q1")
        self.assertEqual(k1["options"], [rf.GPU_Q1_TOKENS])
        self.assertEqual(rf.grant_regions(r1, k1["options"][0]), "mi210_0,40-47,136-143")

        # Legacy gpu-q3 timing row with legacy 88-95,184-191 remaps seamlessly onto q1 (40-47,136-143)
        lp2 = self.launcher("g-legacy", cls="gpu", cmd="llama-bench -t 8", extra="--no-fold-siblings --role bench --gpu-quiet shared")
        self._enable_contract_lock("g-legacy")
        r2 = rf.publish(self.spec("g-legacy", lp2, lane="gpu", shape="gpu-q3", regions="mi210_0,88-95,184-191"), self.flags)
        k2 = rf.contract_of(r2, flags=self.flags)
        self.assertEqual(k2["shape"], "gpu-q1")
        self.assertEqual(k2["options"], [rf.GPU_Q1_TOKENS])
        self.assertEqual(rf.grant_regions(r2, k2["options"][0]), "mi210_0,40-47,136-143")

        # Legacy non-timing gpu row with 184-191 remaps onto 136-143
        lp3 = self.launcher("g-plain", cls="gpu", cmd="python3 test.py", extra="--no-fold-siblings --gpu-quiet shared")
        self._enable_contract_lock("g-plain")
        r3 = rf.publish(self.spec("g-plain", lp3, lane="gpu", shape="gpu", regions="mi210_0,184-191"), self.flags)
        k3 = rf.contract_of(r3, flags=self.flags)
        self.assertEqual(k3["shape"], "gpu")
        self.assertEqual(rf.grant_regions(r3, k3["options"][0]), "mi210_0,136-143")

    def test_multiquarter_uses_clean_q0_q2_q3_and_coruns_with_gpu_q1(self):
        lp_cpu = self.launcher("mq3-clean", cls="cpu", cmd="llama-bench -t 72")
        self._enable_contract_lock("mq3-clean")
        rcpu = rf.publish(self.spec("mq3-clean", lp_cpu, lane="cpu", shape="multi-quarter(3)", regions="any-cpu-quarter"), self.flags)
        kcpu = rf.contract_of(rcpu, flags=self.flags)
        self.assertEqual(kcpu["shape"], "multi-quarter(3)")
        self.assertEqual(kcpu["options"], [frozenset({"q0", "q2", "q3"})])

        lp_gpu = self.launcher("gpu-q1-co", cls="gpu", cmd="llama-bench -t 8", extra="--no-fold-siblings --role bench --gpu-quiet shared")
        self._enable_contract_lock("gpu-q1-co")
        rgpu = rf.publish(self.spec("gpu-q1-co", lp_gpu, lane="gpu", shape="gpu-q1"), self.flags)

        out, _, _ = rf.plan(ALL_TOKENS, [_cand(rcpu, self.flags), _cand(rgpu, self.flags)], 1000.0)
        by_id = {c["id"]: opt for c, opt in out}
        self.assertEqual(set(by_id), {"mq3-clean", "gpu-q1-co"})
        self.assertEqual(by_id["mq3-clean"], frozenset({"q0", "q2", "q3"}))
        self.assertEqual(by_id["gpu-q1-co"], rf.GPU_Q1_TOKENS)

    def test_half_gpu_and_half_cpu_publish_and_corun_concurrently(self):
        # 48T+MI210 hybrid job (e.g. Q38FN -t 48) with CONTRACT_LOCK engine: NOT forced to 0-95 whole-host!
        lp_hg = self.launcher("q38fn-half", cls="cpu+gpu", cmd="llama-bench -t 48",
                              extra="--claim-cpus 0-47 --role bench --gpu-quiet shared")
        self._enable_contract_lock("q38fn-half")
        rhg = rf.publish(self.spec("q38fn-half", lp_hg, lane="gpu", shape="half-gpu", regions="mi210_0,0-47"), self.flags)
        khg = rf.contract_of(rhg, flags=self.flags)
        self.assertEqual(khg["shape"], "half-gpu")
        self.assertEqual(khg["options"], [rf.HALF_GPU_TOKENS])
        self.assertEqual(khg["held"], 48)
        self.assertEqual(rf.grant_regions(rhg, khg["options"][0]), "mi210_0,0-47")

        # 48T CPU job (e.g. TD19 KnowLine-35B) with default abstract regions -> prefers q2+q3 (48-95)
        lp_hc = self.launcher("td19-half", cls="cpu", cmd="llama-bench -t 48")
        self._enable_contract_lock("td19-half")
        rhc = rf.publish(self.spec("td19-half", lp_hc, lane="cpu", shape="half-cpu", regions="any-cpu-quarter"), self.flags)
        khc = rf.contract_of(rhc, flags=self.flags)
        self.assertEqual(khc["shape"], "half-cpu")
        self.assertEqual(khc["held"], 48)
        self.assertIn(frozenset({"q2", "q3"}), khc["options"])
        self.assertTrue(all("q1" not in o for o in khc["options"]))

        # Even when all 4 quarters are free, half-cpu alone picks q2+q3 to keep q0+q1 open for half-gpu
        out_solo, _, _ = rf.plan(ALL_TOKENS, [_cand(rhc, self.flags)], 1000.0)
        self.assertEqual(out_solo[0][1], frozenset({"q2", "q3"}))

        # Together on tick 0: BOTH half-gpu (q0+q1+mi210_0) AND half-cpu (q2+q3) start concurrently with zero overlap!
        out_both, _, _ = rf.plan(ALL_TOKENS, [_cand(rhg, self.flags, rank=10), _cand(rhc, self.flags, rank=20)], 1000.0)
        by_id = {c["id"]: opt for c, opt in out_both}
        self.assertEqual(set(by_id), {"q38fn-half", "td19-half"})
        self.assertEqual(by_id["q38fn-half"], rf.HALF_GPU_TOKENS)
        self.assertEqual(by_id["td19-half"], frozenset({"q2", "q3"}))
        self.assertFalse(rf.expand(by_id["q38fn-half"]) & rf.expand(by_id["td19-half"]))

        # Fallback: when q3 is busy and q0+q2 are free (no half-gpu), half-cpu still fits on q0+q2
        out_fb, _, _ = rf.plan(_free_only({"q0", "q2"}, include_gpu=False), [_cand(rhc, self.flags)], 1000.0)
        self.assertEqual(len(out_fb), 1)
        self.assertEqual(out_fb[0][1], frozenset({"q0", "q2"}))

    def test_half_gpu_defaults_regions_and_refuses_tiny_overbook(self):
        # Omitted regions on half-gpu defaults to mi210_0,0-47
        lp_def = self.launcher("hg-def", cls="cpu+gpu", cmd="llama-bench -t 48", extra="--gpu-quiet shared")
        self._enable_contract_lock("hg-def")
        spec = self.spec("hg-def", lp_def, lane="gpu", shape="half-gpu")
        spec.pop("regions", None)
        row = rf.publish(spec, self.flags)
        self.assertEqual(row["regions"], "mi210_0,0-47")
        self.assertEqual(row["shape"], "half-gpu")

        # Tiny 8-thread job without width_justification cannot overbook half-gpu (48 cores)
        lp_tiny = self.launcher("hg-tiny", cls="cpu+gpu", cmd="llama-bench -t 8", extra="--gpu-quiet shared")
        self._enable_contract_lock("hg-tiny")
        with self.assertRaises(rf.Refused):
            rf.publish(self.spec("hg-tiny", lp_tiny, lane="gpu", shape="half-gpu", regions="mi210_0,0-47"), self.flags)

    def test_run_direct_resolves_dual_half_and_q1_shapes(self):
        self.assertEqual(rd.resolve_regions("half-gpu"), "mi210_0,0-47")
        self.assertEqual(rd.resolve_regions("half-cpu"), "48-95")
        self.assertEqual(rd.resolve_regions("gpu-q1"), "mi210_0,40-47,136-143")
        self.assertEqual(rd.resolve_regions("gpu-q3"), "mi210_0,40-47,136-143")
        self.assertEqual(rd.resolve_regions("any-cpu-quarter", {"shape": "half-cpu"}), "48-95")
        self.assertEqual(rd.resolve_regions("", {"shape": "half-gpu"}), "mi210_0,0-47")
        self.assertEqual(rd.parse_regions("half-gpu", "cpu+gpu"), ("0-47", 48, True))
        self.assertEqual(rd.parse_regions("half-cpu", "cpu"), ("48-95", 48, False))
        self.assertEqual(rd.parse_regions("gpu-q1", "gpu"), ("40-47,136-143", 16, True))


if __name__ == "__main__":
    unittest.main()
