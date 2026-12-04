"""ws58 2026-11-02 scratch leak: worktree-not-copy prompt line + deterministic 10 GiB scratch quota (no auto-delete)."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import handoff_sessions as hs  # noqa: E402


class ScratchQuota(unittest.TestCase):
    def setUp(self):
        self.flags = tempfile.mkdtemp()
        self.tmp = tempfile.mkdtemp()
        self.old = hs.TMP_ROOT
        hs.TMP_ROOT = self.tmp
        os.makedirs(os.path.join(self.tmp, "demo", "r225-v8-work"))

    def tearDown(self):
        hs.TMP_ROOT = self.old

    def test_brief_carries_worktree_line(self):
        self.assertIn("git worktree add --detach", hs.brief_text("demo", {"handoff": "h.md"}, self.flags))

    def test_over_quota_leads_nudge_logs_and_deletes_nothing(self):
        e, root = {}, os.path.join(self.tmp, "demo")
        lead = hs.scratch_lead(self.flags, "demo", e, now=1000.0, du=lambda p: 25.5)
        self.assertTrue(lead.startswith(f"FIRST: your scratch {root} is 25.5 GiB: delete superseded"))
        self.assertTrue(os.path.isdir(os.path.join(root, "r225-v8-work")))
        logs = open(os.path.join(self.flags, "handoff-sessions.log")).read() if os.path.exists(
            os.path.join(self.flags, "handoff-sessions.log")) else "".join(
            open(os.path.join(self.flags, f)).read() for f in os.listdir(self.flags) if f.endswith(".log"))
        self.assertIn("SCRATCH-OVER demo", logs)
        calls = []
        hs.scratch_lead(self.flags, "demo", e, now=1300.0, du=lambda p: calls.append(p) or 1.0)
        self.assertEqual(calls, [])  # cached: du at most every 10 min
        self.assertEqual(hs.scratch_lead(self.flags, "demo", e, now=1700.0, du=lambda p: 2.0), "")

    def test_copy_is_flagged_and_leads_but_worktree_is_not(self):
        import subprocess
        root = os.path.join(self.tmp, "demo")
        cp = os.path.join(root, "attempt2", "epyc-root")
        for d in ("scripts", "handoffs"):
            os.makedirs(os.path.join(cp, d))
        open(os.path.join(cp, "CLAUDE.md"), "w").close()
        clone = os.path.join(root, "clone")
        subprocess.run(["git", "init", "-q", clone], check=True)
        repo = os.path.join(self.tmp, "repo")
        subprocess.run(["git", "init", "-q", "-b", "main", repo], check=True)
        subprocess.run(["git", "-C", repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "s"], check=True)
        wt = os.path.join(root, "wt")
        subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", wt], check=True)
        for d in ("scripts", "handoffs"):
            os.makedirs(os.path.join(wt, d))
        open(os.path.join(wt, "CLAUDE.md"), "w").close()
        self.assertEqual(sorted(hs.find_copies(root)), sorted([cp, clone]))
        e = {}
        lead = hs.scratch_lead(self.flags, "demo", e, now=5000.0, du=lambda p: 2.0)
        self.assertTrue(lead.startswith("FIRST: delete the checkout copy "), lead)
        self.assertIn("use `git worktree add --detach` instead", lead)
        self.assertNotIn(wt + " ", lead)
        logs = "".join(open(os.path.join(self.flags, f)).read() for f in os.listdir(self.flags) if f.endswith(".log"))
        self.assertIn(f"SCRATCH-COPY {cp} 2.0 GiB", logs)
        self.assertTrue(os.path.isdir(cp))  # flagged, never deleted

    def test_done_release_targets_declared_scratch_or_default(self):
        repo = os.path.join(self.tmp, "repo2")
        os.makedirs(os.path.join(repo, "handoffs", "completed"))
        with open(os.path.join(repo, "handoffs", "completed", "h.md"), "w") as fh:
            fh.write("# h\n**Scratch**: /mnt/raid0/llm/tmp/h/ · worktrees: /mnt/raid0/llm/worktrees/h-*\n")
        with open(os.path.join(repo, "handoffs", "completed", "n.md"), "w") as fh:
            fh.write("# n\n**Scratch**: none\n")
        self.assertEqual(hs.scratch_release_targets("demo", {"handoff": "handoffs/active/h.md"}, repo),
                         ["/mnt/raid0/llm/tmp/h", "/mnt/raid0/llm/worktrees/h-*"])
        self.assertEqual(hs.scratch_release_targets("demo", {"handoff": "handoffs/active/none.md"}, repo),
                         [os.path.join(self.tmp, "demo"), "/mnt/raid0/llm/worktrees/demo-*"])
        self.assertEqual(hs.scratch_release_targets("demo", {"handoff": "handoffs/active/n.md"}, repo), [])

    def test_done_releases_leases_via_scratch_lease_and_deletes_nothing(self):
        sl = hs._scratch_lease_mod()
        ldir = os.path.join(self.tmp, ".leases")
        mine = sl.allocate("w1", owner="ws1", ttl_days=5, root=os.path.join(self.tmp, "demo"), now=1000.0, ldir=ldir)
        other = sl.allocate("x", owner="ws2", ttl_days=5, root=self.tmp, now=1000.0, ldir=ldir)
        res = hs.release_scratch(self.flags, "demo", {"handoff": "handoffs/active/none.md"}, self.tmp,
                                 now=2000.0, ldir=ldir)
        self.assertEqual(res["released"], [mine["target"]])
        self.assertFalse(sl.marker_blocks(mine["target"], 2001.0, ldir))
        self.assertTrue(sl.marker_blocks(other["target"], 2001.0, ldir))
        self.assertTrue(os.path.isdir(mine["target"]))
        orig = hs._scratch_lease_mod
        hs._scratch_lease_mod = lambda repo=None: (_ for _ in ()).throw(OSError("boom"))
        try:
            self.assertIsNone(hs.release_scratch(self.flags, "demo", {}, self.tmp))  # never raises
        finally:
            hs._scratch_lease_mod = orig
        logs = "".join(open(os.path.join(self.flags, f)).read() for f in os.listdir(self.flags) if f.endswith(".log"))
        self.assertIn("SCRATCH-RELEASE demo released=1 already=0 errors=0", logs)
        self.assertIn("SCRATCH-RELEASE demo FAILED", logs)

    def test_under_quota_is_silent(self):
        self.assertEqual(hs.scratch_lead(self.flags, "demo", {}, now=1.0, du=lambda p: 3.0), "")


if __name__ == "__main__":
    unittest.main()
