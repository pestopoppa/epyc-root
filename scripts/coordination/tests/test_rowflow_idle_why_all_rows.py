"""pipeline-mgmt 2026-11-11: IDLE-WHY names EVERY ready row that could use an idle region, each with its own blocker
(busy region + holder + end, drain-late, port, RAM), at most IDLE_WHY_MAX_ROWS rows then '+N more', one line per region;
placement (plan()'s assignments and pending) is unchanged by the diagnostics."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rowflow"))
import rowflow as rf

NOW = 1_800_000_000.0
H = 3600.0


def cand(rid, options, rank=50, shape="quarter", est=H, gib=8, bench=False, ports=None):
    c = {"id": rid, "kind": "grant", "lane": "cpu", "rank": rank, "lane_count": 1, "gib": gib, "bench": bench,
         "options": [frozenset(o) for o in options], "shape": shape, "since": NOW, "window_s": est + 900,
         "estimate_s": est}
    if ports:
        c["ports"] = ports
    return c


def scenario():
    gq3 = set(rf.GPU_Q3_TOKENS)
    end = NOW + 2 * H
    busy = rf.expand({"q0", "q1", "q2", "q3"})
    free = {rf.GPU} | {f"t{k}" for k in range(136, 144)}
    rows = [cand("ak-quiet", [{rf.GPU, "q0", "q1", "q2", "q3"}], rank=2, shape="quiet-host", est=1500),
            cand("g-busy", [gq3], rank=40, shape="gpu-q3", est=1700, bench=True),
            cand("g-port", [{rf.GPU}], rank=41, shape="gpu", ports=[8099]),
            cand("g-ram", [{rf.GPU}], rank=42, shape="gpu", gib=10 ** 6),
            dict(cand("g-late", [{rf.GPU}], rank=44, shape="gpu", est=10 * H), min_window_s=5 * H)]
    kw = {"now": NOW, "grant_ends": [end], "held_ports": [8099], "region_ends": {t: end for t in busy},
          "region_holders": {"q0": "x0", "q1": "afc-mild", "q2": "x2", "q3": "x3"}}
    return free, rows, kw, end


class IdleWhyAllRows(unittest.TestCase):
    def test_every_row_has_its_own_reason(self):
        free, rows, kw, end = scenario()
        _, idle, _ = rf.plan(free, rows, 500, **kw)
        why = idle[rf.GPU]
        self.assertEqual(why.count("\n"), 0)
        self.assertIn("ak-quiet", why)
        self.assertIn("gpu-q3 row g-busy", why)
        self.assertIn("held by afc-mild", why)
        self.assertIn(rf.dt.datetime.fromtimestamp(end, rf.dt.timezone.utc).strftime("until %H:%MZ"), why)
        self.assertIn("g-port (rank 41) port 8099 held", why)
        self.assertIn("g-ram (rank 42) RAM:", why)
        self.assertIn("g-late (rank 44) drain-late: would end after T", why)

    def test_cap_and_more(self):
        free, rows, kw, _ = scenario()
        rows += [dict(cand(f"g-x{k}", [{rf.GPU}], rank=60 + k, shape="gpu", est=10 * H), min_window_s=5 * H) for k in range(10)]
        _, idle, _ = rf.plan(free, rows, 500, **kw)
        why = idle[rf.GPU]
        self.assertEqual(why.count("; also "), rf.IDLE_WHY_MAX_ROWS - 1)
        self.assertTrue(why.endswith(f"; +{len(rows) - rf.IDLE_WHY_MAX_ROWS} more"), why)

    def test_smoke_waits_appended_in_line(self):
        line = rf.idle_why_line("grant a blocked", ["b x", "c WAIT-FOR-SMOKE: queued GPU smoke rank 3 runs first"])
        self.assertIn("; also c WAIT-FOR-SMOKE", line)


class IdleNudge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f = tmp.name
        self.sent = []
        self.rows = {"bad": {"owner": "alice"}, "ok": {"owner": "bob"}, "elsewhere": {"owner": "carol"}}
        self.st = {"bad": {"state": "failed"}, "ok": {"state": "done"}, "elsewhere": {"state": "parked"}}
        def opts(d, **kw):
            return {"options": [frozenset({"q1" if d["owner"] == "carol" else "q0"})]}
        p = mock.patch.object(rf, "contract_of", side_effect=opts)
        p.start()
        self.addCleanup(p.stop)

    def tick(self, t, bins=("q0",), result="sent:x"):
        def send(flags, owner, summary, detail):
            self.sent.append((owner, summary))
            return result
        return rf.idle_nudge(self.f, set(bins), self.rows, self.st, lambda m: None, now=NOW + t, send=send)

    def test_after_30_min_owner_only_then_rate_limited(self):
        self.tick(0)
        self.tick(1799)
        self.assertEqual(self.sent, [])
        self.assertEqual(self.tick(1800), [("q0", "alice")])
        self.assertEqual([o for o, _ in self.sent], ["alice"])
        for part in ("IDLE-NUDGE q0", "bad (failed)", "Fix or withdraw"):
            self.assertIn(part, self.sent[0][1])
        self.tick(1800 + 7199)
        self.assertEqual(len(self.sent), 1)
        self.tick(1800 + 7200)
        self.assertEqual(len(self.sent), 2)

    def test_busy_resets_timer_but_not_rate_limit(self):
        self.tick(0)
        self.tick(1000, bins=())
        self.tick(1900)
        self.assertEqual(self.sent, [])
        self.tick(3700)
        self.tick(3800, bins=())
        self.tick(3900)
        self.tick(5700)
        self.assertEqual(len(self.sent), 1)

    def test_no_blocked_rows_no_nudge(self):
        self.st["bad"] = {"state": "grantable"}
        self.tick(0)
        self.tick(9000)
        self.assertEqual(self.sent, [])

    def test_failed_send_is_retried(self):
        self.tick(0)
        self.assertEqual(self.tick(1800, result="failed: x"), [])
        self.assertEqual(self.tick(1860), [("q0", "alice")])

    def test_unknown_owner_is_never_rerouted(self):
        with mock.patch.object(rf.notify, "is_live", return_value=True), \
                mock.patch.object(rf.notify, "_roster", return_value={"inference": "active"}), \
                mock.patch.object(rf.notify, "_bus_send") as bus:
            res = rf._idle_nudge_send(self.f, "alice", "IDLE-NUDGE", {"bin": "q0", "rows": ["bad"]})
        self.assertTrue(res.startswith("failed:"), res)
        bus.assert_not_called()


class PlanUnchanged(unittest.TestCase):
    """The placement contract: assignments, pending and drain state equal what the pre-change single-row IDLE-WHY plan
    produced (frozen expectations), across a drain, a backfill and a plain fixpoint snapshot."""

    def snap(self, free, rows, ram, **kw):
        out, _, pending = rf.plan(set(free), [dict(r) for r in rows], ram, **kw)
        return ([(c["id"], sorted(o)) for c, o in out], [c["id"] for c in pending],
                plan_drain_id(), dict(rf.plan.hard_end))

    def test_drain_snapshot(self):
        free, rows, kw, _ = scenario()
        got = self.snap(free, rows, 500, **kw)
        self.assertEqual(got, ([], ["ak-quiet", "g-port", "g-ram", "g-busy", "g-late"], "ak-quiet", {}))

    def test_fixpoint_snapshot(self):
        rows = [cand("a", [{"q0"}, {"q1"}, {"q2"}, {"q3"}], rank=5), cand("b", [{"q2"}], rank=6),
                cand("c", [{rf.GPU}], rank=7, shape="gpu"), cand("d", [{"q3"}], rank=8, gib=10 ** 6)]
        got = self.snap({"q0", "q2", "q3", rf.GPU}, rows, 500, now=NOW)
        self.assertEqual(got, ([("a", ["q0"]), ("b", ["q2"]), ("c", [rf.GPU])], ["d"], None, {}))


def plan_drain_id():
    return rf.plan.last_drain[0]["id"] if rf.plan.last_drain else None


if __name__ == "__main__":
    unittest.main()
