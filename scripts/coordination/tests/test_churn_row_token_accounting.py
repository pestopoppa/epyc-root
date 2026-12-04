"""TOKEN-AUDIT-6 per-row: rollout turns matched to the row-run window, honest unknown/partial, never fabricated."""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

_COORD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_COORD / "churn"))
import file_result
import tokens_per_task as tpt

U = dt.UTC


def T(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=U)


def ev(ts, typ, **kw):
    return json.dumps({"timestamp": ts, "type": "event_msg", "payload": dict({"type": typ}, **kw)})


def tok(ts, i, o):
    return ev(ts, "token_count", info={"last_token_usage": {"input_tokens": i, "output_tokens": o}})


def wr(p, txt):
    with open(p, "w") as fh:
        fh.write(txt)


def rollout(td, name, tid, turns):
    lines = [json.dumps({"timestamp": "2026-11-29T00:00:00Z", "type": "session_meta", "payload": {"id": tid, "cwd": "/x"}})]
    for st, en, i, o in turns:
        lines.append(ev(st, "task_started"))
        lines.append(tok(st, i, o))
        if en:
            lines.append(ev(en, "task_complete"))
    p = os.path.join(td, name)
    wr(p, "\n".join(lines) + "\n")
    return p


class RowTokens(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.mkdtemp()
        self.sid = {"S1": "alpha", "S2": "beta"}

    def test_inside_overlap_outside_and_other_owner(self):
        f1 = rollout(self.td, "a.jsonl", "S1", [
            ("2026-11-29T18:10:00Z", "2026-11-29T18:20:00Z", 100, 10),   # inside
            ("2026-11-29T18:00:00Z", "2026-11-29T18:30:00Z", 50, 5),     # straddles start
            ("2026-11-29T12:00:00Z", "2026-11-29T12:10:00Z", 999, 9),    # outside
            ("2026-11-29T19:40:00Z", None, 7, 3)])                       # open turn inside -> overlap only
        f2 = rollout(self.td, "b.jsonl", "S2", [("2026-11-29T18:10:00Z", "2026-11-29T18:20:00Z", 5000, 0)])
        r = tpt.row_tokens("alpha", T("2026-11-29T18:06:50"), T("2026-11-29T19:48:07"), sid2slug=self.sid,
                           files_for_day=lambda d: [f1, f2])
        self.assertEqual((r["status"], r["lower"], r["upper"]), ("partial", 110, 110 + 55 + 10))
        self.assertEqual((r["turns_inside"], r["turns_overlapping"]), (1, 2))

    def test_complete_when_all_turns_inside(self):
        f1 = rollout(self.td, "a.jsonl", "S1", [("2026-11-29T18:10:00Z", "2026-11-29T18:20:00Z", 100, 10)])
        r = tpt.row_tokens("alpha", T("2026-11-29T18:00:00"), T("2026-11-29T19:00:00"), sid2slug=self.sid,
                           files_for_day=lambda d: [f1])
        self.assertEqual((r["status"], r["lower"], r["upper"]), ("complete", 110, 110))

    def test_zero_tokens_is_complete_zero_not_unknown(self):
        r = tpt.row_tokens("alpha", T("2026-11-29T18:00:00"), T("2026-11-29T19:00:00"), sid2slug=self.sid,
                           files_for_day=lambda d: [rollout(self.td, "b.jsonl", "S2", [])])
        self.assertEqual((r["status"], r["lower"], r["upper"]), ("complete", 0, 0))

    def test_missing_logs_unknown_and_partial_days(self):
        r = tpt.row_tokens("alpha", T("2026-11-29T18:00:00"), T("2026-11-29T19:00:00"), sid2slug=self.sid,
                           files_for_day=lambda d: [])
        self.assertEqual((r["status"], r["lower"], r["upper"]), ("unknown", None, None))
        f1 = rollout(self.td, "a.jsonl", "S1", [("2026-11-29T23:10:00Z", "2026-11-29T23:20:00Z", 100, 10)])
        r = tpt.row_tokens("alpha", T("2026-11-29T23:00:00"), T("2026-11-30T01:00:00"), sid2slug=self.sid,
                           files_for_day=lambda d: [f1] if d == dt.date(2026, 11, 29) else [])
        self.assertEqual((r["status"], r["lower"], r["missing_days"]), ("partial", 110, ["2026-11-30"]))

    def test_missing_or_inverted_window_unknown(self):
        for s, e in ((None, T("2026-11-29T19:00:00")), (T("2026-11-29T19:00:00"), None),
                     (T("2026-11-29T19:00:00"), T("2026-11-29T18:00:00"))):
            r = tpt.row_tokens("alpha", s, e, sid2slug=self.sid, files_for_day=lambda d: 1 / 0)
            self.assertEqual((r["status"], r["lower"]), ("unknown", None))


class Window(unittest.TestCase):
    def test_ended_file_and_grant_fallback(self):
        td = tempfile.mkdtemp()
        os.makedirs(os.path.join(td, "grants"))
        p = os.path.join(td, "grants", "r.ended")
        wr(p, "rc=0 time=2026-11-29T19:48:07Z reason=complete\nstarted=2026-11-29T18:06:50Z\n")
        s, e, src = tpt.row_window(p, flags=td, rid="r")
        self.assertEqual((s, e, src), (T("2026-11-29T18:06:50"), T("2026-11-29T19:48:07"), ["ended:started", "ended:time"]))
        wr(p, "rc=0 time=2026-11-29T19:48:07Z\n")
        wr(os.path.join(td, "grants", "r.json"), json.dumps({"granted_at": "2026-11-29T18:00:00Z"}))
        self.assertEqual(tpt.row_window(p, flags=td, rid="r")[0], T("2026-11-29T18:00:00"))
        self.assertEqual(tpt.row_window(None, flags=td, rid="nope")[:2], (None, None))


class FilingRecord(unittest.TestCase):
    def test_row_accounting_wraps_window_and_never_raises(self):
        td = tempfile.mkdtemp()
        p = os.path.join(td, "r.ended")
        wr(p, "rc=0 time=2026-11-29T19:48:07Z started=2026-11-29T18:06:50Z\n")
        seen = {}

        def fake(slug, s, e, flags=None):
            seen.update(slug=slug, s=s, e=e)
            return {"status": "complete", "lower": 5, "upper": 5}
        r = file_result.row_token_accounting({"owner": "handoff-alpha"}, td, p, "r", row_tokens=fake)
        self.assertEqual((seen["slug"], r["lower"], r["window_start"]), ("alpha", 5, "2026-11-29T18:06:50+00:00"))

        def boom(*a, **k):
            raise RuntimeError("boom")
        r = file_result.row_token_accounting({"owner": "x"}, td, p, "r", row_tokens=boom)
        self.assertEqual((r["status"], r["lower"]), ("unknown", None))
        self.assertIn("boom", r["reason"])


if __name__ == "__main__":
    unittest.main()
