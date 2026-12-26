"""Contract tests for the canonical E22 serving scoreboard, internal /benchmarks,
outward-facing epyc-web / /amd-ai-lab/ publication pipeline, and event-armed drift checks.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from dashboard import panels, server

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts" / "dashboard"))
import check_scoreboard_freshness as fresh_check  # noqa: E402
import export_amd_ai_lab as exporter  # noqa: E402


class ServingScoreboardTests(unittest.TestCase):
    def test_panel_registered_and_payload_fresh(self):
        self.assertIn("serving_scoreboard", panels.PANELS)
        self.assertIn("/api/serving_scoreboard", server.API_ROUTES)
        self.assertIs(server.API_ROUTES["/api/serving_scoreboard"], server.serving_scoreboard_payload)

        payload = server.serving_scoreboard_payload()
        self.assertEqual(payload.get("schema"), "epyc.serving_scoreboard.v1")
        rows = payload.get("rows") or []
        manifest = yaml.safe_load((REPO / "data" / "web_release_manifest.yaml").read_text(encoding="utf-8"))
        expected_cards = len(manifest["cards"])
        self.assertEqual(len(rows), expected_cards, f"expected {expected_cards} unified (model, surface) cards (manifest)")
        ids = {r["id"] for r in rows}
        self.assertIn("gpu-qwen38-27b", ids)
        self.assertIn("gpu-qwen4-35b-a3b", ids)
        self.assertNotIn("gpu-qwen38-27b-np4", ids, "single & concurrent should live on one card")

        hw = payload.get("hardware_envelope") or {}
        for surf in ("gpu", "cpu"):
            eff = (hw.get(surf) or {}).get("effective_bandwidth") or {}
            tiers = eff.get("tiers") or []
            self.assertGreaterEqual(len(tiers), 4, f"missing effective_bandwidth tiers on {surf}")
            self.assertTrue(eff.get("spec_callout"), f"missing spec_callout on {surf}")
            self.assertTrue(
                any(isinstance(t.get("cuda_ref_pct"), int) and t["cuda_ref_pct"] > 0 for t in tiers),
                f"missing cuda_ref_pct markers on {surf}",
            )

        for r in rows:
            self.assertIn("single_stream", r, f"missing single_stream on {r['id']}")
            self.assertIn("ctx_np_matrix", r, f"missing ctx_np_matrix on {r['id']}")
            # bandwidth_profile is optional on recompiled cards; validate fully only when present.
            bp = r.get("bandwidth_profile")
            if bp:
                for k in ("active_bytes", "realized_bw", "apparent_bw", "takeaway"):
                    self.assertTrue(bp.get(k), f"missing bandwidth_profile.{k} on {r['id']}")
            mat = r["ctx_np_matrix"]
            cols = mat.get("columns") or []
            self.assertTrue(mat.get("rows"), f"empty ctx_np_matrix on {r['id']}")
            for mrow in mat["rows"]:
                self.assertEqual(
                    len(mrow.get("cells") or []),
                    len(cols),
                    f"cell/column count mismatch on {r['id']} row {mrow.get('row')}",
                )
            if (r.get("category") == "llm" and r["id"] != "gpu-inkling2-mini") or "vl-30b" in r["id"]:
                joined = " ".join(cols).lower()
                self.assertIn("64k", joined, f"missing 64k column on {r['id']}")
                self.assertIn("128k", joined, f"missing 128k column on {r['id']}")

        eras = payload.get("lever_history_eras") or []
        preserved_tail = [
            "era-v12", "era-c27", "era-c27-r9-gpu-split-store", "era-c27-r8-gpu-split-store",
            "era-c27-r7-split-stores", "era-c27-r6-s1-s2-waves", "era-c27-wave7-9b",
            "era-c27-r6-wave5-6", "era-c27-r5", "era-c26", "era-c25", "era-c1-c24",
            "era-v10", "era-pre-v10",
        ]
        era_ids = [e.get("id") for e in eras]
        self.assertGreaterEqual(len(eras), len(preserved_tail), "expected v12+ and preserved historical chapters")
        self.assertEqual(len(era_ids), len(set(era_ids)), "duplicate lever_history_eras ids")
        self.assertEqual(
            era_ids[-len(preserved_tail):],
            preserved_tail,
            "historical lever chapters must remain preserved in order as newer releases prepend",
        )
        total_hist = sum(len(e.get("items") or []) for e in eras)
        self.assertGreaterEqual(total_hist, 42)

        self.assertIn("_freshness", payload)
        self.assertTrue(payload["_freshness"]["artifact_present"])
        self.assertEqual(payload["_freshness"]["content"], "populated")
        self.assertEqual(payload["_freshness"]["staleness_class"], "fresh")
        self.assertEqual(payload.get("_drift_warnings"), [])
        self.assertIn("serving_scoreboard", server.panel_envelopes())

    def test_missing_scoreboard_fails_honestly_not_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "serving_scoreboard.json"
            with mock.patch.object(server, "SERVING_SCOREBOARD_JSON", missing):
                payload = server.serving_scoreboard_payload()
                self.assertEqual(payload.get("status"), "not_built")
                self.assertIsNone(payload.get("rows"))
                self.assertFalse(payload["_freshness"]["artifact_present"])

    def test_public_export_strips_internal_paths_and_carries_eras_and_matrices(self):
        raw_sb = json.loads((REPO / "data" / "serving_scoreboard.json").read_text(encoding="utf-8"))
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
        self.assertEqual(len(pub_catalog.get("lever_history_eras") or []), len(raw_sb["lever_history_eras"]))
        self.assertTrue(pub_catalog["hardware_envelope"]["gpu"].get("effective_bandwidth"))
        for card in pub_catalog["scoreboard"]:
            cid = card.get("id")
            mat = card.get("ctx_np_matrix") or {}
            self.assertTrue(mat.get("columns"), f"empty ctx_np_matrix.columns on {cid}")
            self.assertTrue(mat.get("rows"), f"empty ctx_np_matrix.rows on {cid}")
            self.assertTrue(card.get("headline_value"), f"missing headline_value on {cid}")
            self.assertIn("single_stream", card, f"missing single_stream on {cid}")
            self.assertNotIn("internal", card)
            self.assertNotIn("internal_store", card)
        self.assertGreaterEqual(len(pub_catalog.get("records") or []), 7)

    def test_freshness_checker_detects_unexported_drift(self):
        self.assertEqual(fresh_check.check_scoreboard_drift(REPO), [])
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "data").mkdir(parents=True)
            (troot / "dashboard" / "static" / "amd-ai-lab" / "data").mkdir(parents=True)
            shutil.copy2(REPO / "data" / "serving_scoreboard.json", troot / "data" / "serving_scoreboard.json")
            cat = json.loads(
                (REPO / "dashboard" / "static" / "amd-ai-lab" / "data" / "catalog.json").read_text(encoding="utf-8")
            )
            cat["generated_at"] = "2026-09-25T00:00:00+00:00"
            (troot / "dashboard" / "static" / "amd-ai-lab" / "data" / "catalog.json").write_text(
                json.dumps(cat), encoding="utf-8"
            )
            issues = fresh_check.check_scoreboard_drift(troot, check_git_events=False)
            self.assertTrue(any("generated_at differs" in i for i in issues), issues)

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
        self.assertIn('href="https://epyc.pestopoppa.com/"', html)
        self.assertIn('/api/bw_census', html)


if __name__ == "__main__":
    unittest.main()
