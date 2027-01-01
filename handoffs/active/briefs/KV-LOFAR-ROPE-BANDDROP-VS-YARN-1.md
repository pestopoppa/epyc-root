---
schema: epyc.brief.v1
id: KV-LOFAR-ROPE-BANDDROP-VS-YARN-1
box_text_sha: t:d24149bed8a06ffb
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_lofar_oarskv.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_lofar_tinyasr.md
approach: '1) Implement a feature-flagged attention path in our experimental HIP and AVX-512 kernels applying exact rotary
  embeddings within the near window while stripping high- and mid-frequency rotary bands at a fixed distant coordinate for
  far tokens.

  2) Add sink-pivoted far-attention logit calibration using reference sink maxima and per-head scaling factors without modifying
  model weights.

  3) Benchmark post-soak head-to-head against YaRN on local Qwen long-context passkey and retrieval suites, filing accuracy,
  KLD, and throughput receipts gating any narrow far-key store work.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_lofar_rope_banddrop_vs_yarn.py
new_tests:
- tests/test_kv_lofar_rope_banddrop_vs_yarn.py
non_goals:
- Default-off experimental attention arm only; post-soak benchmarking; no CUDA FA3/4 dependency.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: a3eeeffeddf11689a0827d89f6ce64a5e15725e4
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_lofar_oarskv.md: fc4d8eda63f506d5c308a33c40003dd4808ae25f
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_lofar_tinyasr.md: 5870555220a5f31076588769c048a759bb24e914
---
