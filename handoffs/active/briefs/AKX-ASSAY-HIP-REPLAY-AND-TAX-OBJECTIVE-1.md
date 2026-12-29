---
schema: epyc.brief.v1
id: AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1
box_text_sha: t:01775fe10097bab6
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:docs/policy/kernel-promotion-ladder.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md
approach: '1) Extend the retained G2/G3 experimental HIP verification harness on an isolated branch to execute cold and warm
  HIP graph replays after overwriting fixed input buffers, testing aliased, offset, and non-contiguous tensor views, caller-buffer
  immutability, and fresh-process driver VRAM deltas.

  2) Upgrade the gap_budget scoring utility to measure null-site speedup potential, isolate baseline-wrapper integration tax,
  compute union-time coverage intervals across production-matched row shapes, and log dependency-keyed microkernel-to-engine
  transfer factors.

  3) Validate both harnesses on MI210 gfx90a using known-good and intentionally poisoned replay/alias fixtures, recording
  raw per-replay outputs and complete error denominators without touching production serving binaries.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_akx_assay_hip_replay_tax.py
new_tests:
- tests/test_akx_assay_hip_replay_tax.py
non_goals:
- Experimental worktree only during an isolated MI210 slot; never mutate sealed v14.2.3 production builds or run autonomous
  search loops.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 7d438975cefa98e114f0afa28e5d4f8f020e3ea3
    epyc-root:docs/policy/kernel-promotion-ladder.md: dd17a32802cb18a0f864cff42c8a02c213877cae
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_assay_arc.md: a09210f94438876a2c0966f89c28c24c0511f5c7
---
