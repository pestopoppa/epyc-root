"""`/api/candidate` and `scripts/kernel/champion.py`.

The candidate is the tip of one stable branch read live from git; gates are
commit-bound receipts. Nothing is hand-maintained status, so these tests pin the
two properties that make that safe: an advance shows up with no file edit, and
an advance resets every gate.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from dashboard import champion_candidate as cc

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("champion_cli", REPO / "scripts" / "kernel" / "champion.py")
cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cli)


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
        # One repository plays both roles, as on the host (the experimental
        # checkout is a worktree of the frozen tree's git dir): `prod` is the
        # frozen tree, `repo` a second worktree where the work happens.
        self.prod_tree = self.root / "prod"
        self.prod_tree.mkdir()
        _git(self.prod_tree, "init", "-q", "-b", "production-consolidated-v7")
        self.prod = _commit(self.prod_tree, "base: production")
        self.repo = self.root / "exp"
        _git(self.prod_tree, "worktree", "add", "-q", "-b", "experimental/unify", str(self.repo))
        _commit(self.repo, "hip,fa: gpu change")
        _commit(self.repo, "cpu: cpu change")
        self.unify = _commit(self.repo, "server: serving change")
        self.receipts = self.root / "receipts"
        self.policy = self.root / "policy.json"
        self.policy.write_text(json.dumps({
            "schema": cc.POLICY_SCHEMA, "tree": "t", "champion_ref": "champion/t",
            "repo": str(self.repo), "production_tree": str(self.prod_tree),
            "advance_command": "champion.py adopt <branch>",
            "gates": [{"id": "gpu-gate", "required": True, "title": "g"},
                      {"id": "cpu-gate", "required": True, "title": "c"},
                      {"id": "promotion", "kind": "operator", "title": "p"}]}), encoding="utf-8")

    def _cli(self, *argv: str) -> int:
        return cli.main(["--policy", str(self.policy), "--receipts-dir", str(self.receipts), *argv])

    def _read(self):
        return cc.read_candidate(policy_path=self.policy, receipts_dir=self.receipts)

    def test_surface_is_read_from_the_subject_prefix_only(self):
        self.assertEqual(cc.classify_surface("hip,fa,df2: x"), "gpu")
        self.assertEqual(cc.classify_surface("cpu,ds41,kpf: x"), "cpu")
        self.assertEqual(cc.classify_surface("server,kv-cache: x"), "serving")
        self.assertEqual(cc.classify_surface("test(df2-exl3): parity"), "tests")
        self.assertEqual(cc.classify_surface("merge the cpu and gpu lanes"), "other")

    def test_no_champion_branch_declares_no_candidate_and_names_the_command(self):
        out = self._read()
        self.assertFalse(out["present"])
        self.assertIn("champion/t", out["error"])
        self.assertIn("adopt", out["error"])
        self.assertNotIn("candidate", out)

    def test_production_is_resolved_live_and_names_the_next_version(self):
        self.assertEqual(self._cli("adopt", "experimental/unify"), 0)
        out = self._read()
        self.assertEqual(out["production"]["commit"], self.prod)
        self.assertEqual(out["production"]["label"], "v7")
        self.assertEqual(out["candidate"]["label"], "v8")
        self.assertEqual(out["git"]["commits_past_production"], 3)
        self.assertEqual(out["git"]["by_surface"], {"gpu": 1, "cpu": 1, "serving": 1})

    def test_a_merge_into_the_champion_branch_is_the_whole_update(self):
        """No file changes between the two reads: only the branch moved."""
        self._cli("adopt", "experimental/unify")
        self.assertEqual(self._cli("receipt", "--gate", "gpu-gate", "--status", "pass",
                                   "--evidence", "run.json"), 0)
        before = self._read()
        self.assertEqual(before["gates_passed_on_head"], 1)
        self.assertTrue(before["gates"][0]["covers_head"])

        new = _commit(self.repo, "cpu: later work")
        lane = self._read()
        self.assertEqual(lane["git"]["head"], self.unify, "an unadopted branch is not the candidate")
        self.assertEqual([(l["branch"], l["ahead"]) for l in lane["git"]["lanes"]],
                         [("experimental/unify", 1)])

        self.assertEqual(self._cli("adopt", "experimental/unify"), 0)
        after = self._read()
        self.assertEqual(after["git"]["head"], new)
        self.assertEqual(after["git"]["lanes"], [])
        gate = after["gates"][0]
        self.assertEqual((gate["status"], gate["covers_head"], gate["commits_since"]),
                         ("pass", False, 1))
        self.assertEqual(after["gates_passed_on_head"], 0, "an advance resets the gates")
        self.assertEqual(after["git"]["passes_not_covering_head"], ["gpu-gate"])

    def test_adopt_refuses_a_sibling_and_anything_off_production(self):
        self._cli("adopt", "experimental/unify")
        _git(self.repo, "checkout", "-q", "-b", "experimental/sibling", self.prod)
        _commit(self.repo, "cpu: forked from production, not from the champion")
        self.assertEqual(self._cli("adopt", "experimental/sibling"), 1)
        _git(self.repo, "checkout", "-q", "--orphan", "experimental/unrelated")
        _commit(self.repo, "other: unrelated history")
        self.assertEqual(self._cli("adopt", "experimental/unrelated"), 1)
        self.assertEqual(self._read()["git"]["head"], self.unify)

    def test_receipts_are_bound_to_a_commit_the_candidate_contains(self):
        self._cli("adopt", "experimental/unify")
        _git(self.repo, "checkout", "-q", "-b", "experimental/elsewhere", self.prod)
        outside = _commit(self.repo, "cpu: never merged")
        self.assertEqual(self._cli("receipt", "--gate", "cpu-gate", "--status", "pass",
                                   "--commit", outside, "--evidence", "x.json"), 0)
        self.assertEqual(self._cli("cell", "--model", "M", "--surface", "cpu", "--shape", "48T np=1",
                                   "--metric", "decode t/s", "--baseline", "10", "--candidate", "12",
                                   "--commit", f"{self.unify}~1", "--evidence", "c.json"), 0)
        (self.receipts / "junk.json").write_text("{", encoding="utf-8")
        out = self._read()
        self.assertEqual(out["gates"][1]["status"], "pending",
                         "a receipt for a commit outside the candidate proves nothing about it")
        self.assertEqual([(m["model"], m["commits_since"]) for m in out["measurements"]], [("M", 1)])
        self.assertEqual(out["receipts"]["refused"], ["junk.json"])
        self.assertEqual(self._cli("receipt", "--gate", "promotion", "--status", "pass",
                                   "--evidence", "x"), 1, "promotion is the operator's, not a receipt")

    def test_verify_passes_only_at_the_tip_with_every_required_gate(self):
        self._cli("adopt", "experimental/unify")
        self.assertEqual(self._cli("verify"), 1)
        for gate in ("gpu-gate", "cpu-gate"):
            self._cli("receipt", "--gate", gate, "--status", "pass", "--evidence", "r.json")
        self.assertEqual(self._cli("verify"), 0)
        self.assertEqual(self._cli("verify", "--commit", f"{self.unify}~1"), 1)

    def test_the_checked_in_policy_and_receipts_are_well_formed(self):
        policy, error = cc.read_policy(REPO / "dashboard" / "data" / "champion_policy.json")
        self.assertIsNone(error)
        gate_ids = {g["id"] for g in policy["gates"]}
        receipts, refused = cc.read_receipts(REPO / "data" / "champion" / "receipts")
        self.assertEqual(refused, [])
        for rec in receipts:
            self.assertTrue(rec.get("evidence"), rec["_file"])
            if rec["kind"] == "gate":
                self.assertIn(rec["gate"], gate_ids)
                self.assertIn(rec["status"], {"pass", "fail"})
            else:
                for key in ("model", "shape", "metric", "baseline", "candidate"):
                    self.assertIsNotNone(rec.get(key), f"{rec['_file']}: {key}")


if __name__ == "__main__":
    unittest.main()
