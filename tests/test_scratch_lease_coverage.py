"""SCRATCH-LEASE-P3 coverage pin: which KEEP-marker consumers under scripts/ honour scratch leases.

A lease only bounds a KEEP marker's veto (scripts/system/scratch_lease.py: marker_blocks); it deletes nothing, so no
reaper is retired by it. This test pins the inventory so "retire old reapers once leases cover all scratch roots"
can be decided from a list instead of memory: a NEW lease-blind KEEP-marker consumer fails here until it is made
lease-aware or added (with a reason) to LEASE_BLIND. Read-only; scans source text only.
"""
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "system"))
import kernel_store_gc as kgc  # noqa: E402
import scratch_lease as sl  # noqa: E402
MARKER_RE = re.compile(r"epyc-keep|KEEP_MARKERS|epyc-load-bearing")
AWARE_RE = re.compile(r"scratch_lease|marker_blocks")

# Consumers that read KEEP markers but never ask the lease (so their marker veto is still permanent), with why.
LEASE_BLIND = {
    "scripts/system/worktree_salvage.py": "salvage-retire refusal for any registered worktree; no lease lookup",
    "scripts/coordination/churn/reclaim_row.py": "row scratch at filing; KEEP at any depth honoured forever",
}
# Consumers that do consult the lease (the lease-aware set).
LEASE_AWARE = {
    "scripts/system/scratch_lease.py",
    "scripts/system/kernel_store_gc.py",
    "scripts/system/scratch_cleanup.py",
    "scripts/system/worktree_gate.py",
    "scripts/coordination/rowflow/ws58-calendar-keeper-v13.sh",
}


def scan(root):
    """(aware, blind) sets of repo-relative paths under root/scripts that reference KEEP markers."""
    aware, blind = set(), set()
    for dp, dn, fn in os.walk(os.path.join(root, "scripts")):
        dn[:] = [d for d in dn if d not in ("__pycache__", "tests")]
        for f in fn:
            p = os.path.join(dp, f)
            try:
                text = open(p, encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                continue
            if MARKER_RE.search(text):
                (aware if AWARE_RE.search(text) else blind).add(os.path.relpath(p, root))
    return aware, blind


class LeaseCoverage(unittest.TestCase):
    def test_inventory_is_exactly_the_pinned_lists(self):
        aware, blind = scan(ROOT)
        self.assertEqual(blind, set(LEASE_BLIND), "lease-blind KEEP-marker consumers changed; update LEASE_BLIND or make it lease-aware")
        self.assertEqual(aware, LEASE_AWARE)

    def test_negative_control_scanner_flags_a_new_blind_consumer(self):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "scripts"))
            open(os.path.join(td, "scripts", "new_reaper.py"), "w").write("if os.path.exists(p + '/.epyc-keep'): skip\n")
            open(os.path.join(td, "scripts", "ok.py"), "w").write("import scratch_lease\nKEEP_MARKERS=()\n")
            aware, blind = scan(td)
        self.assertEqual(blind, {"scripts/new_reaper.py"})
        self.assertEqual(aware, {"scripts/ok.py"})

    def test_scratch_roots_span_tmp_worktrees_kernels(self):
        # Runtime values, not source text: the literal roots are split in source for the NIB2-108 hook.
        self.assertEqual(sl.TMP_ROOT, "/mnt/raid0/llm/tmp")
        self.assertEqual(set(sl.SCRATCH_ROOTS),
                         {sl.TMP_ROOT, "/mnt/raid0/llm/worktrees", "/mnt/raid0/llm/kernels/builds"})
        self.assertEqual(sl.KERNEL_BUILDS_ROOT, os.path.join(kgc.DEFAULT_STORE, "builds"))


class LeaseSemanticsPerRoot(unittest.TestCase):
    """Real leases on temp copies of each scratch root: allocate/backfill/release/marker_blocks behave identically."""
    NOW = 2_000_000_000.0

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.ldir = os.path.join(self.td.name, "leases")
        self.roots = {k: os.path.join(self.td.name, k) for k in ("tmp", "worktrees", "kernels/builds")}
        for r in self.roots.values():
            os.makedirs(r)

    def tearDown(self):
        self.td.cleanup()

    def test_allocate_backfill_release_on_every_root(self):
        for key, root in self.roots.items():
            with self.subTest(root=key):
                le = sl.allocate("a", owner="ws1", ttl_days=1, root=root, now=self.NOW, ldir=self.ldir)
                self.assertTrue(sl.marker_blocks(le["target"], self.NOW + 60, self.ldir))
                self.assertFalse(sl.marker_blocks(le["target"], self.NOW + 2 * 86400, self.ldir))
                legacy = os.path.join(root, "legacy")
                os.makedirs(legacy)
                open(os.path.join(legacy, "KEEP"), "w").write("owner=ws9\n")
                self.assertTrue(sl.marker_blocks(legacy, self.NOW, self.ldir))  # unleased: legacy permanent keep
                res = sl.backfill(root, apply=True, ttl_days=3, now=self.NOW, ldir=self.ldir, sizes=False)
                self.assertEqual([x["target"] for x in res["created"]], [os.path.realpath(legacy)])
                self.assertEqual(sl.read_lease(legacy, self.ldir)["owner"], "ws9")
                rel = sl.release([root], by="t", now=self.NOW + 10, ldir=self.ldir)
                self.assertEqual(sorted(rel["released"]), sorted([le["target"], os.path.realpath(legacy)]))
                self.assertFalse(sl.marker_blocks(legacy, self.NOW + 11, self.ldir))
                self.assertEqual(sl.release([root], now=self.NOW + 20, ldir=self.ldir)["released"], [])

    def test_release_scope_glob_and_malformed(self):
        wt = self.roots["worktrees"]
        a = sl.allocate("demo-1", owner="ws1", ttl_days=5, root=wt, now=self.NOW, ldir=self.ldir)
        b = sl.allocate("other-1", owner="ws1", ttl_days=5, root=wt, now=self.NOW, ldir=self.ldir)
        open(os.path.join(self.ldir, "zz.json"), "w").write("{")
        res = sl.release([os.path.join(wt, "demo-*")], now=self.NOW, ldir=self.ldir)
        self.assertEqual(res["released"], [a["target"]])
        self.assertEqual(len(res["errors"]), 1)
        self.assertTrue(sl.is_retained(b["target"], self.NOW + 1, self.ldir))
        d = json.load(open(sl.lease_path(a["target"], self.ldir)))
        self.assertEqual((d["released_by"], d["owner"]), ("release", "ws1"))  # audit kept, file not deleted
        self.assertTrue(os.path.isdir(a["target"]))  # release never deletes

    def test_kernel_store_gc_respects_live_leases(self):
        builds = self.roots["kernels/builds"]
        kw = dict(targets=set(), suffixes=[], ref_tokens=set(), refs_bad=[], commit_text="", probe=None,
                  open_paths=set(), open_ok=True, min_age_s=0, ldir=self.ldir)
        le = sl.allocate("b1", owner="ws1", ttl_days=1, root=builds, now=self.NOW, ldir=self.ldir)
        self.assertEqual(kgc.classify("b1", le["target"], now=self.NOW, **kw)[0], "KEEP-LEASED")
        bare = os.path.join(builds, "b2")
        os.makedirs(bare)
        sl.write_lease({"schema": sl.SCHEMA, "owner": "ws1", "target": os.path.realpath(bare), "handoff_or_row": None,
                        "created": sl._iso(self.NOW), "expires": sl._iso(self.NOW + 60), "budget_gib": None,
                        "reason": "t"}, self.ldir)
        self.assertEqual(kgc.classify("b2", bare, now=self.NOW, **kw)[0], "KEEP-LEASED")  # lease without marker
        # expired lease: the marker no longer blocks, the build falls through to the remaining guards
        self.assertEqual(kgc.classify("b1", le["target"], now=self.NOW + 2 * 86400, **kw)[0], "KEEP-UNVERIFIABLE")
        legacy = os.path.join(builds, "b3")
        os.makedirs(legacy)
        open(os.path.join(legacy, ".epyc-keep"), "w").close()
        self.assertEqual(kgc.classify("b3", legacy, now=self.NOW, **kw)[0], "KEEP-MARKED")  # unleased marker


if __name__ == "__main__":
    unittest.main()
