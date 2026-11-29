---
schema: epyc.brief.v1
id: PERF20-C22-GPU-ATTRIBUTION
box_text_sha: t:0d33db3c45df8fa3
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-kernel-program-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-warm-27b.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/q8-conversion-c22.md
approach: 'Run one frozen exact-tuned-C22 plain/profiled pair after sealed source review. Resolve actual occupied depth, cached
  tokens, concurrency and emitted tokens/rounds; join executed symbols to code objects and retain total attention time alongside
  strict RF7 eligibility and packed-prefill conversion exclusions. Compute union intervals and optimistic removable wall bounds
  while preserving unknown and invalid panels.

  '
acceptance: python3 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/c22-attribution/check_complete.py
non_goals:
- No kernel speed, correctness, production promotion or signed serving-matrix result from diagnostic bounds.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/perf20-kernel-program-20261129.md: 1e029acccba23eff5965a1ec3371c86b9fcc3742
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/rf7-warm-27b.md: 8f22c7f1d2d67565222ee49d7b4eaacf31c3bc7e
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/q8-conversion-c22.md: fef5d82cc859df0aa668296cd83f709fbc8eb2ec
---
