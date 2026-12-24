---
schema: epyc.brief.v1
id: KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1
box_text_sha: t:cbfde3786fab2b12
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/kvq_kmean_sim.py@478a77892
- epyc-inference-research:scripts/benchmark/kvq_local_affine_sim.py@478a77892
- epyc-llama:src/llama-kv-cache.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0f.md
approach: '1) Add offline simulation modes to our post-RoPE cache analyzer evaluating single-layer high-precision key restoration,
  mean-aligned perturbation subtraction, equal-norm random-vector controls, and Pareto-optimal precision groupings across
  dense and hybrid transformer dumps. 2) Introduce a startup validation check flagging biased first-layer key projections
  whenever aggressive low-bit key quantization flags are requested. 3) Draft an engineering scoping diff in the C++ cache
  allocator contrasting full first-layer promotion against key-only promotion memory and kernel requirements.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kvq_keepl0_funcal_kvtuner.py
new_tests:
- tests/test_kvq_keepl0_funcal_kvtuner.py
non_goals:
- Do not expand GGML_CUDA_FA_ALL_QUANTS mixed-type FlashAttention kernels here (held in M5 until functional-calibration delta
  proves need).
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-inference-research:scripts/benchmark/kvq_kmean_sim.py@478a77892: fe22c9b8cd2d4df8f64ff68af818516a812a2acd
    epyc-inference-research:scripts/benchmark/kvq_local_affine_sim.py@478a77892: bc5ca2af18dd2197b51370a079dc0b74550ebd12
    epyc-llama:src/llama-kv-cache.cpp@b50185a54: e9008c12a28b8cc090bcb346d4cf5b0fb643c416
    epyc-root:research/deep-dives/intake-20261224-dec24/w0f.md: 7d421b48f2218e8a7ab8e0a46dcf24ed8cfb4d0a
---
