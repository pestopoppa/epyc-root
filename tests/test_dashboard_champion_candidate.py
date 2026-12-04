"""`/api/candidate`: the champion-candidate pointer plus a live git scan."""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from dashboard import champion_candidate as cc

REPO = Path(__file__).resolve().parents[1]


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
         "-c", "commit.gpgsign=false", *args], stderr=subprocess.DEVNULL).decode().strip()


def _commit(repo: Path, subject: str) -> str:
    _git(repo, "commit", "--allow-empty", "-q", "-m", subject)
    return _git(repo, "rev-parse", "HEAD")


class ChampionCandidateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        self.prod = _commit(self.repo, "base: production")
        _git(self.repo, "tag", "production-x")
        _git(self.repo, "checkout", "-q", "-b", "experimental/cand")
        _commit(self.repo, "hip,fa: gpu change")
        _commit(self.repo, "cpu: cpu change")
        self.head = _commit(self.repo, "server: serving change")
        _git(self.repo, "checkout", "-q", "-b", "experimental/lane")
        _commit(self.repo, "cpu: not folded yet")
        self.pointer = self.root / "pointer.json"

    def _write(self, gated: str, **over):
        doc = {"schema": cc.POINTER_SCHEMA, "as_of": "2026-12-04",
               "candidate": {"label": "vX", "branch": "experimental/cand"},
               "production": {"tag": "production-x"},
               "gates": [{"id": "g", "status": "pass", "title": "t", "recorded_at_commit": gated},
                         {"id": "later", "status": "pending", "title": "p"}],
               "measurements": []}
        doc.update(over)
        self.pointer.write_text(json.dumps(doc), encoding="utf-8")

    def _read(self):
        return cc.read_candidate(pointer_path=self.pointer, repo=self.repo)

    def test_surface_is_read_from_the_subject_prefix_only(self):
        self.assertEqual(cc.classify_surface("hip,fa,df2: x"), "gpu")
        self.assertEqual(cc.classify_surface("cpu,ds41,kpf: x"), "cpu")
        self.assertEqual(cc.classify_surface("server,kv-cache: x"), "serving")
        self.assertEqual(cc.classify_surface("tests: cpu and hip cases"), "tests")
        self.assertEqual(cc.classify_surface("merge the cpu and gpu lanes"), "other")

    def test_scan_lists_commits_past_production_and_unfolded_lanes(self):
        self._write(self.head)
        git = self._read()["git"]
        self.assertTrue(git["scanned"])
        self.assertEqual(git["head"], self.head)
        self.assertEqual(git["commits_past_production"], 3)
        self.assertEqual(git["by_surface"], {"gpu": 1, "cpu": 1, "serving": 1})
        self.assertTrue(git["gates_cover_head"])
        self.assertEqual([(l["branch"], l["ahead"]) for l in git["lanes"]],
                         [("experimental/lane", 1)])

    def test_gates_recorded_at_an_older_commit_do_not_cover_the_head(self):
        self._write(_git(self.repo, "rev-parse", f"{self.head}~1"))
        out = self._read()
        self.assertFalse(out["git"]["gates_cover_head"])
        self.assertEqual(out["git"]["passes_not_covering_head"], ["g"])
        gate = out["gates"][0]
        self.assertIs(gate["covers_head"], False)
        self.assertEqual(gate["commits_since"], 1)
        self.assertIsNone(out["gates"][1]["covers_head"])

    def test_missing_or_malformed_pointer_declares_no_candidate(self):
        for text in (None, "{", json.dumps({"schema": "other"}),
                     json.dumps({"schema": cc.POINTER_SCHEMA, "candidate": {}})):
            if text is None:
                self.pointer.unlink(missing_ok=True)
            else:
                self.pointer.write_text(text, encoding="utf-8")
            out = self._read()
            self.assertFalse(out["present"])
            self.assertTrue(out["error"])
            self.assertNotIn("candidate", out)

    def test_unresolvable_branch_keeps_the_pointer_and_names_the_failure(self):
        self._write(self.head, candidate={"label": "vX", "branch": "experimental/nope"})
        out = self._read()
        self.assertTrue(out["present"])
        self.assertFalse(out["git"]["scanned"])
        self.assertIn("experimental/nope", out["git"]["error"])

    def test_the_checked_in_pointer_is_well_formed(self):
        pointer, error = cc._read_pointer(REPO / "dashboard" / "data" / "champion_candidate.json")
        self.assertIsNone(error)
        for gate in pointer["gates"]:
            self.assertIn(gate["status"], {"pass", "pending", "fail"})
            if gate["status"] == "pass":
                self.assertTrue(gate.get("evidence"), "a passed gate names its evidence")
                self.assertTrue(gate.get("recorded_at_commit"),
                                "a passed gate names the commit it was recorded at")
        for row in pointer["measurements"]:
            for key in ("model", "shape", "metric", "baseline", "candidate", "evidence"):
                self.assertIn(key, row)


if __name__ == "__main__":
    unittest.main()
