"""Regression tests for HUB-SUPERVISOR-STALE-ALARM.

Verifies staleness, malformed-report, and missing-on-view detection for
``.git/epyc-view-refresh.json`` across ``dashboard/panels.py``,
``dashboard/server.py`` (``/api/hub_view``, ``/api/handoff_board``, ``/api/health``),
and ``dashboard/static/handoffs.html`` (view alarm banner and viewLine output),
alongside explicit negative controls proving a fresh report stays healthy.

Run: ``taskset -c 1 /workspace/repos/epyc-orchestrator/.venv/bin/python -m pytest -q tests/test_hub_view_stale_alarm.py``
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest import mock

from dashboard import panels, server


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _healthy_panel_envelopes(hub_env: dict) -> dict[str, dict]:
    """Return a total panel-envelope dict where every other panel is fresh/ok."""
    now = datetime.now(UTC).timestamp()
    envs: dict[str, dict] = {}
    for name, src in panels.PANELS.items():
        if name == "hub_view":
            envs[name] = hub_env
        elif src.kind in panels.LIVE_KINDS:
            envs[name] = panels.envelope(src, panels.live(), now=now)
        else:
            envs[name] = panels.envelope(
                src,
                panels.Observation(
                    artifact_present=True,
                    timestamp=now - 30.0,
                    source=src.timestamp_field,
                    populated=True,
                ),
                now=now,
            )
    return envs


class HubViewStaleAlarmTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        (self.repo / ".git").mkdir()
        (self.repo / "handoffs" / "active").mkdir(parents=True)
        (self.repo / "handoffs" / "blocked").mkdir(parents=True)
        (self.repo / "handoffs" / "completed").mkdir(parents=True)
        (self.repo / "handoffs" / "archived").mkdir(parents=True)
        self.status_path = self.repo / ".git" / "epyc-view-refresh.json"
        self.marker_path = self.repo / ".epyc-view-readonly"

    def _run_with_repo(self, fn, *, is_view: bool = True, env_override: dict | None = None):
        if is_view:
            self.marker_path.write_text("readonly\n", encoding="utf-8")
        elif self.marker_path.exists():
            self.marker_path.unlink()
        git_values = {
            ("rev-parse", "HEAD"): "a" * 40,
            ("rev-parse", "origin/main"): "a" * 40,
            ("rev-list", "--count", "HEAD..origin/main"): "0",
            ("log", "-1", "--format=%ct", "HEAD"): "1700000000",
        }
        with (
            mock.patch.object(server, "REPO", self.repo),
            mock.patch.object(server, "VIEW_STATUS_PATH", self.status_path),
            mock.patch.object(server, "HANDOFF_DIR", self.repo / "handoffs"),
            mock.patch.object(server, "TIMELINE_PATH", self.repo / "data" / "handoff_timeline.json"),
            mock.patch.object(server, "_git_out", side_effect=lambda *args: git_values.get(args)),
            mock.patch.dict(os.environ, env_override or {}, clear=False),
        ):
            server._watchdog_state.clear()
            server._view_cache = None
            return fn()

    def test_negative_control_fresh_report_stays_healthy(self):
        now_dt = datetime.now(UTC)
        self.status_path.write_text(
            json.dumps({
                "attempted_at": _iso(now_dt - timedelta(seconds=60)),
                "ok": True,
                "stage": "done",
                "detail": None,
                "head": "a" * 40,
                "last_ok_at": _iso(now_dt - timedelta(seconds=60)),
            }),
            encoding="utf-8",
        )

        def _check():
            hub = server.hub_view_payload()
            env = hub["_freshness"]
            board_view = server.board_payload(force=True)["_freshness"]["view"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return hub, env, board_view, health

        _, env, board_view, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["staleness_class"], panels.CLASS_FRESH)
        self.assertEqual(env["reporting"], panels.REPORTING_OBSERVED)
        self.assertEqual(env["watchdog"]["state"], panels.WATCHDOG_OK)
        self.assertEqual(env["data_health"], "ok")
        self.assertFalse(env["stale_alarm"])
        self.assertIsNone(env["stale_reason"])
        self.assertFalse(board_view["stale_alarm"])
        self.assertEqual(board_view["staleness_class"], panels.CLASS_FRESH)
        self.assertEqual(health["status"], panels.STATUS_OK)
        self.assertEqual(health["attention"], [])

    def test_frozen_attempted_at_degrades_health_and_sets_alarm(self):
        # Reproduce the 2026-11-09 13:02 -> 14:28 (86 min = 5160 s) supervisor freeze
        # where ok=True and behind=0 while attempted_at stopped advancing.
        now_dt = datetime.now(UTC)
        self.status_path.write_text(
            json.dumps({
                "attempted_at": _iso(now_dt - timedelta(seconds=5160)),
                "ok": True,
                "stage": "done",
                "detail": None,
                "head": "a" * 40,
                "last_ok_at": _iso(now_dt - timedelta(seconds=5160)),
            }),
            encoding="utf-8",
        )

        def _check():
            hub = server.hub_view_payload()
            env = hub["_freshness"]
            board_view = server.board_payload(force=True)["_freshness"]["view"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, board_view, health

        env, board_view, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["staleness_class"], panels.CLASS_STALE)
        self.assertEqual(env["watchdog"]["state"], panels.WATCHDOG_STOPPED)
        self.assertGreaterEqual(env["age_s"], 5100.0)
        self.assertTrue(env["stale_alarm"])
        self.assertIn("stopped advancing", env["stale_reason"])
        self.assertTrue(board_view["stale_alarm"])
        self.assertEqual(board_view["staleness_class"], panels.CLASS_STALE)
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)
        self.assertEqual(health["status_set_by"]["panel"], "hub_view")
        self.assertTrue(
            any(a["panel"] == "hub_view" and a["verdict"] == panels.STATUS_DEGRADED for a in health["attention"])
        )

    def test_stale_file_mtime_degrades_health_even_if_attempted_at_recent(self):
        now_dt = datetime.now(UTC)
        self.status_path.write_text(
            json.dumps({
                "attempted_at": _iso(now_dt - timedelta(seconds=30)),
                "ok": True,
                "stage": "done",
            }),
            encoding="utf-8",
        )
        old_epoch = (now_dt - timedelta(seconds=3600)).timestamp()
        os.utime(self.status_path, (old_epoch, old_epoch))

        def _check():
            env = server.hub_view_payload()["_freshness"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, health

        env, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["staleness_class"], panels.CLASS_STALE)
        self.assertIn("file_mtime older", env["source"])
        self.assertTrue(env["stale_alarm"])
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)

    def test_custom_stale_threshold_env_override_applies(self):
        now_dt = datetime.now(UTC)
        self.status_path.write_text(
            json.dumps({
                "attempted_at": _iso(now_dt - timedelta(seconds=120)),
                "ok": True,
                "stage": "done",
            }),
            encoding="utf-8",
        )
        env = self._run_with_repo(
            lambda: server.hub_view_payload()["_freshness"],
            is_view=True,
            env_override={"HUB_VIEW_STALE_S": "60"},
        )
        self.assertEqual(env["staleness_class"], panels.CLASS_STALE)
        self.assertTrue(env["stale_alarm"])
        self.assertEqual(env["thresholds"]["stale_s"], 60.0)

    def test_malformed_json_degrades_health_and_triggers_alarm(self):
        self.status_path.write_text("{corrupt", encoding="utf-8")

        def _check():
            env = server.hub_view_payload()["_freshness"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, health

        env, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["data_health"], "degraded")
        self.assertTrue(env["stale_alarm"])
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)
        self.assertTrue(any(a["panel"] == "hub_view" for a in health["attention"]))

    def test_missing_attempted_at_degrades_health_and_triggers_alarm(self):
        self.status_path.write_text(json.dumps({"ok": True, "stage": "done"}), encoding="utf-8")

        def _check():
            env = server.hub_view_payload()["_freshness"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, health

        env, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["data_health"], "degraded")
        self.assertTrue(env["stale_alarm"])
        self.assertIn("attempted_at", env["stale_reason"])
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)

    def test_missing_report_on_marked_view_degrades_health(self):
        def _check():
            env = server.hub_view_payload()["_freshness"]
            board_view = server.board_payload(force=True)["_freshness"]["view"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, board_view, health

        env, board_view, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["data_health"], "degraded")
        self.assertTrue(env["stale_alarm"])
        self.assertTrue(board_view["stale_alarm"])
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)

    def test_missing_report_on_non_view_checkout_stays_absent_non_degraded(self):
        def _check():
            env = server.hub_view_payload()["_freshness"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, health

        env, health = self._run_with_repo(_check, is_view=False)
        self.assertEqual(env["reporting"], panels.REPORTING_ABSENT)
        self.assertEqual(env["data_health"], "ok")
        self.assertFalse(env["stale_alarm"])
        self.assertEqual(health["status"], panels.STATUS_OK)

    def test_stale_and_failed_fetch_deduplicates_attention_entry(self):
        now_dt = datetime.now(UTC)
        self.status_path.write_text(
            json.dumps({
                "attempted_at": _iso(now_dt - timedelta(seconds=5160)),
                "ok": False,
                "stage": "fetch",
                "detail": "git fetch origin failed",
            }),
            encoding="utf-8",
        )

        def _check():
            env = server.hub_view_payload()["_freshness"]
            with mock.patch.object(
                server, "panel_envelopes", return_value=_healthy_panel_envelopes(env)
            ):
                health = server.health_payload()
            return env, health

        env, health = self._run_with_repo(_check, is_view=True)
        self.assertEqual(env["staleness_class"], panels.CLASS_STALE)
        self.assertEqual(env["data_health"], "degraded")
        self.assertTrue(env["stale_alarm"])
        self.assertEqual(health["status"], panels.STATUS_DEGRADED)
        hub_entries = [a for a in health["attention"] if a["panel"] == "hub_view"]
        self.assertEqual(len(hub_entries), 1)
        self.assertIn("fetch", hub_entries[0]["why"])


class HubViewPageAlarmContractTests(unittest.TestCase):
    html = (Path(server.__file__).parent / "static" / "handoffs.html").read_text(encoding="utf-8")

    def test_alarm_banner_element_exists_and_render_flow_updates_it(self):
        self.assertIn('id="flow-view-alarm"', self.html)
        render = self.html[self.html.index("function renderFlow"):self.html.index("function renderBacklog")]
        self.assertIn('$("#flow-view-alarm")', render)
        self.assertIn("viewAlarmMessage(view)", render)
        self.assertIn("STALE VIEW ALARM", render)

    @unittest.skipIf(shutil.which("node") is None, "node unavailable")
    def test_view_line_hides_zero_behind_claim_on_stale_alarm_and_shows_on_fresh(self):
        start = self.html.index("function viewAlarmMessage(view)")
        end = self.html.index("function renderFlow(win, act, view)")
        js_fns = self.html[start:end]
        probe = js_fns + """
const staleView = {
  head: "abcdef1234567890",
  behind: 0,
  is_view: true,
  refresh_present: true,
  staleness_class: "stale",
  age_s: 5160,
  stale_alarm: true,
  stale_reason: "hub view refresh report stopped advancing (5160s old)",
  refresh: { ok: true, stage: "done", attempted_at: "2026-11-09T13:02:00Z" },
};
const freshView = {
  head: "abcdef1234567890",
  behind: 0,
  is_view: true,
  refresh_present: true,
  staleness_class: "fresh",
  age_s: 42,
  stale_alarm: false,
  stale_reason: null,
  refresh: { ok: true, stage: "done", attempted_at: "2026-11-09T13:02:00Z" },
};
const absentNonView = {
  head: "abcdef1234567890",
  behind: 0,
  is_view: false,
  refresh_present: false,
  staleness_class: "missing",
  stale_alarm: false,
  refresh: null,
};
console.log(JSON.stringify({
  staleAlarm: viewAlarmMessage(staleView),
  staleLine: viewLine(staleView, null),
  freshAlarm: viewAlarmMessage(freshView),
  freshLine: viewLine(freshView, null),
  absentAlarm: viewAlarmMessage(absentNonView),
  absentLine: viewLine(absentNonView, null),
}));
"""
        proc = subprocess.run(
            [shutil.which("node"), "-e", probe],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        out = json.loads(proc.stdout)
        self.assertIn("stopped advancing", out["staleAlarm"])
        self.assertNotIn("0 behind origin/main", out["staleLine"])
        self.assertIn("UNKNOWN", out["staleLine"])
        self.assertIn("ALARM:", out["staleLine"])

        # Negative control: fresh view keeps healthy 0 behind origin/main and empty alarm
        self.assertEqual(out["freshAlarm"], "")
        self.assertIn("0 behind origin/main", out["freshLine"])

        # Non-view checkout with no report qualifies local ref and raises no alarm
        self.assertEqual(out["absentAlarm"], "")
        self.assertNotIn("0 behind origin/main", out["absentLine"])
        self.assertIn("no refresh report", out["absentLine"])


if __name__ == "__main__":
    unittest.main()
