"""Contract tests for the canonical E22 serving scoreboard, internal /benchmarks,
and the outward-facing epyc-web / /amd-ai-lab/ publication pipeline.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dashboard import panels, server

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "dashboard"))
import export_amd_ai_lab as exporter  # noqa: E402


class ServingScoreboardTests(unittest.TestCase):
    def test_panel_registered_and_payload_fresh(self):
        self.assertIn("serving_scoreboard", panels.PANELS)
        self.assertIn("/api/serving_scoreboard", server.API_ROUTES)
        self.assertIs(server.API_ROUTES["/api/serving_scoreboard"], server.serving_scoreboard_payload)

        payload = server.serving_scoreboard_payload()
        self.assertEqual(payload.get("schema"), "epyc.serving_scoreboard.v1")
        self.assertGreaterEqual(len(payload.get("rows") or []), 12)
        self.assertGreaterEqual(len(payload.get("levers") or []), 10)
        self.assertIn("_freshness", payload)
        self.assertTrue(payload["_freshness"]["artifact_present"])
        self.assertEqual(payload["_freshness"]["content"], "populated")
        self.assertEqual(payload["_freshness"]["staleness_class"], "fresh")
        self.assertIn("serving_scoreboard", server.panel_envelopes())

    def test_missing_scoreboard_fails_honestly_not_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "serving_scoreboard.json"
            with mock.patch.object(server, "SERVING_SCOREBOARD_JSON", missing):
                payload = server.serving_scoreboard_payload()
                self.assertEqual(payload.get("status"), "not_built")
                self.assertIsNone(payload.get("rows"))
                self.assertFalse(payload["_freshness"]["artifact_present"])

    def test_public_export_strips_internal_paths_and_preserves_history(self):
        raw_sb = json.loads((REPO / "data" / "serving_scoreboard.json").read_text(encoding="utf-8"))
        # Confirm internal minutiae ARE present in canonical internal scoreboard
        self.assertIn("/mnt/raid0/", json.dumps(raw_sb))

        pub_catalog = json.loads(
            (REPO / "dashboard" / "static" / "amd-ai-lab" / "data" / "catalog.json").read_text(encoding="utf-8")
        )
        pub_text = json.dumps(pub_catalog)
        self.assertEqual(pub_catalog.get("schema"), "amd-ai-lab.catalog.v2")
        self.assertNotIn("/mnt/raid0/", pub_text, "internal filesystem path leaked to public catalog")
        self.assertNotIn('"internal"', pub_text, "internal sub-object leaked to public catalog")
        self.assertNotIn('"internal_store"', pub_text, "internal store path leaked to public catalog")
        self.assertEqual(len(pub_catalog.get("scoreboard") or []), len(raw_sb["rows"]))
        self.assertGreaterEqual(len(pub_catalog.get("records") or []), 7)

    def test_strip_internal_helper_recursively_sanitizes(self):
        sample = {
            "id": "x",
            "internal": {"artifacts": ["/mnt/raid0/secret.json"]},
            "nested": [{"ok": 1, "internal_store": "/mnt/raid0/store"}],
        }
        cleaned = exporter.strip_internal(sample)
        self.assertEqual(cleaned, {"id": "x", "nested": [{"ok": 1}]})

    def test_hub_snapshot_matches_epyc_web_source(self):
        web_dir = REPO / "repos" / "epyc-web"
        snap_dir = REPO / "dashboard" / "static" / "amd-ai-lab"
        if not web_dir.exists():
            self.skipTest("epyc-web checkout not present")
        for rel in ("index.html", "styles.css", "app.js", "data/catalog.json"):
            self.assertEqual(
                (web_dir / rel).read_bytes(),
                (snap_dir / rel).read_bytes(),
                f"hub snapshot {rel} drifted from epyc-web",
            )

    def test_benchmarks_html_wires_both_apis_and_shared_nav(self):
        html = (REPO / "dashboard" / "static" / "benchmarks.html").read_text(encoding="utf-8")
        self.assertIn("/api/serving_scoreboard", html)
        self.assertIn("/api/benchmark_artifacts", html)
        self.assertIn('id="epyc-nav"', html)
        self.assertIn('src="/nav.js"', html)
        self.assertIn('href="/amd-ai-lab/"', html)


if __name__ == "__main__":
    unittest.main()
