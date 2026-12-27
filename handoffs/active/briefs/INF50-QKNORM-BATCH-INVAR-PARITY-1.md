---
schema: epyc.brief.v1
id: INF50-QKNORM-BATCH-INVAR-PARITY-1
box_text_sha: t:39a0faa9fc490808
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_llmasm_inline.md
approach: '1) Generate standalone deterministic activation tensors and execute identical query/key normalization rows under
  single-row and multi-row batches plus shuffled row orders on both GPU and host CPU backends.

  2) Assert bitwise output equality within each backend across batch sizes, then verify zero greedy token divergence over
  128-step rollouts comparing single-token decode against multi-token speculative verification.

  3) Include a test-only perturbed reduction-order switch that must trigger a deterministic failure so silent regressions
  cannot hide.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_inf50_qknorm_batch_invariance.py
new_tests:
- tests/test_inf50_qknorm_batch_invariance.py
non_goals:
- Zero reuse of alesha-pro/llm.asm code, kernels, or scripts (D1 MITNC-1.0 firewall).
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 63ad4e3db1f87098bd7186bfa4990ea8d981ec7c
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_llmasm_inline.md: 3b1d1fce35b4a088f30dd140141846ded992c526
---
