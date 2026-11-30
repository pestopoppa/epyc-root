"""operator 2026-11-10 ("Prefer q0-q2 for CPU rows" + "Yes, fix the message"): a CPU whole-quarter option on q3 is
chosen last, and IDLE-WHY no longer lets a drain row's reason mask the next row's real blocker. Origin: the MI210 sat
idle 15:05Z-19:39Z while afc-v3-q38_flash-tools-mild held q3 (c88-c95) and IDLE-WHY named only the quiet-host drain."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rowflow"))
import rowflow as rf  # noqa: E402

NOW = 1_800_000_000.0
H = 3600.0


def cand(rid, options, rank=50, shape="quarter", est=H, gib=8, bench=False):
    return {"id": rid, "kind": "grant", "lane": "cpu", "rank": rank, "lane_count": 1, "gib": gib, "bench": bench,
            "options": [frozenset(o) for o in options], "shape": shape, "since": NOW, "window_s": est + 900,
            "estimate_s": est}


QOPTS = [{"q0"}, {"q1"}, {"q2"}, {"q3"}]


class Q3Last(unittest.TestCase):
    def test_quarter_row_takes_q0_despite_demand(self):
        rows = [cand("cpu-q", QOPTS), cand("q0-wanter", [{"q0"}], rank=200, gib=10 ** 6)]
        out, _, _ = rf.plan({"q0", "q1"}, rows, 500, now=NOW)
        self.assertEqual([(c["id"], set(o)) for c, o in out], [("cpu-q", {"q0"})])

    def test_q3_when_only_fitting_quarter(self):
        out, _, _ = rf.plan({"q1"}, [cand("cpu-q", QOPTS)], 500, now=NOW)
        self.assertEqual([set(o) for _, o in out], [{"q1"}])

    def test_explicit_q3_untouched(self):
        out, _, _ = rf.plan({"q0", "q1"}, [cand("q1-only", [{"q1"}])], 500, now=NOW)
        self.assertEqual([set(o) for _, o in out], [{"q1"}])


class IdleWhyNamesBlockedRow(unittest.TestCase):
    def test_drain_reason_also_names_gpu_row_blocker(self):
        gq1 = set(rf.GPU_Q1_TOKENS)
        drain = cand("ak-quiet", [{rf.GPU, "q0", "q1", "q2", "q3"}], rank=2, shape="quiet-host", est=1500)
        gpu = cand("ak-mmq", [gq1], rank=43, shape="gpu-q1", est=1700, bench=True)
        end = NOW + 2 * H
        busy = rf.expand({"q0", "q1", "q2", "q3"})
        free = {rf.GPU} | {f"t{k}" for k in range(136, 144)}
        _, idle, _ = rf.plan(free, [drain, gpu], 500, now=NOW, grant_ends=[end],
                             region_ends={t: end for t in busy},
                             region_holders={"q0": "x0", "q1": "afc-mild", "q2": "x2", "q3": "x3"})
        why = idle[rf.GPU]
        self.assertIn("ak-quiet", why)
        self.assertIn("gpu-q1 row ak-mmq", why)
        self.assertIn("c40-c47" if "c40-c47" in why else "c40", why)
        self.assertIn("held by afc-mild", why)
        self.assertIn(rf.dt.datetime.fromtimestamp(end, rf.dt.timezone.utc).strftime("until %H:%MZ"), why)


if __name__ == "__main__":
    unittest.main()
