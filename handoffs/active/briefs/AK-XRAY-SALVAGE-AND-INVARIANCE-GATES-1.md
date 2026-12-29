---
schema: epyc.brief.v1
id: AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1
box_text_sha: t:f3053cc5ed17106d
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_xray_shelf.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_xray_shelf_internals.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_tundra_v020.md
- epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py@520484fcb
- epyc-inference-research:scripts/kernel_rnd/autokernel/loop/gate_graph_kld_policy.py@520484fcb
approach: '1) Refactor the kernel-optimization verification state machine to enforce distinct numerical tolerances for floating-point
  distributions versus integer indices, quarantine unverified fast kernels into an archival state that blocks promotion, and
  evaluate baseline noise stability prior to paired speedup tests.

  2) Extend benchmark receipts with exact timing-window counters, end-to-end application duration, immutable reference oracle
  hashes, separate artifact digests across engine and binary layers, and multi-width contraction determinism sweeps.

  3) Build an offline regression test suite injecting NaN corruption, integer drift, noisy controls, truncated JSON logs,
  and summation-order mutations to confirm every failure path halts promotion cleanly.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_xray_salvage_invariance_gates.py
new_tests:
- tests/test_ak_xray_salvage_invariance_gates.py
non_goals:
- Pure CPU runner/contract upgrade; do not launch live MI210 AutoKernel loops in this task.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: c60774c8aa8ae98ea1a6da8524b682f52db690b4
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_xray_shelf.md: ae8a1f0675de7bd94cab8b53b42d0194ed0f9904
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_xray_shelf_internals.md: 7faadba66c0841f5c8f9403c0eebb16218af7805
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md: 3dcf9a66baf4884c77525ba5e9797a71ace51188
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_tundra_v020.md: a6b81568cd93464c4e2d93e70e1e3fc2d146d8cc
    epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py@520484fcb: 1855ae8df8aedbe294d0bf84b62f293d2fccf122
    epyc-inference-research:scripts/kernel_rnd/autokernel/loop/gate_graph_kld_policy.py@520484fcb: 544077b3d6b018c01a434af74d49c78341ef4845
---
