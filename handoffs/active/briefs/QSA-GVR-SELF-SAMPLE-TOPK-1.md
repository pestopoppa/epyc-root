---
schema: epyc.brief.v1
id: QSA-GVR-SELF-SAMPLE-TOPK-1
box_text_sha: t:57980c10e736369f
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/top-k.cu@b50185a54
- epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0c.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1d.md
approach: '1) Add adaptive dual-rank self-sampling and a 256-bin wave64 LDS histogram (fitting within 64 KB LDS without Hopper
  cluster DSMEM) plus stride-s nested-rescue exact radix to top-k.cu preserving count-before-truncation certification, tie
  order, and HIP-graph workspace lifetimes. 2) Implement the Zen 5 AVX-512 private-histogram fused score gate and LiteDSA
  16-query KV-union gather in ggml-cpu/ops.cpp. 3) Stress-test exact index identity across edge lengths and require >=5% operator
  speedup on paired MI210/Zen 5 microbenchmarks before serving activation.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qsa_gvr_self_sample_topk.py
new_tests:
- tests/test_qsa_gvr_self_sample_topk.py
non_goals:
- Do not use approximate Top-K shortcuts that drop exact rank-K certification or break deterministic tie contracts.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/top-k.cu@b50185a54: 3bc7b5e3df3be5f3923c22244e7919b53ff99560
    epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
    epyc-root:research/deep-dives/intake-20261224-dec24/w0c.md: d29f32081790d7a5e191e0f0bef8a52df0fa5b5e
    epyc-root:research/deep-dives/intake-20261224-dec24/w1d.md: e99b618ecaf923f02510a4b2306500498d822807
---
