---
schema: epyc.brief.v1
id: MODEL-DORY2-4B-LOOPED-EVAL-1
box_text_sha: t:4f01106ec51639d1
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b50185a54
- epyc-llama:src/llama-kv-cache.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0g.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w2b.md
approach: '1) Cherry-pick PR #32765 (rectangular GDN states) and PR #32766 (dory2.cpp) into a clean experimental llama.cpp
  worktree and build both Zen 5 AVX-512 and MI210 gfx90a targets. 2) Add Kestrel''s deterministic per-loop KV parity check
  verifying that token-by-token cached looped decode matches full-sequence prefill logits bit-for-bit across k=1..4. 3) Benchmark
  Dory2.0-4B BF16/Q8/Q4 on MI210 and Zen 5 across loop counts k=1..4 plus SandRunes #322 loop_draft k=1 self-speculation with
  GDP/conv state rollback.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_dory2_4b_looped_eval.py
new_tests:
- tests/test_dory2_4b_looped_eval.py
non_goals:
- Do not train Kestrel-145M from scratch (M6) or block S0 v14 promotion.
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/gated_delta_net.cu@b50185a54: 70a6c056f799cec796115532ef6df83b1fba1bf8
    epyc-llama:src/llama-kv-cache.cpp@b50185a54: e9008c12a28b8cc090bcb346d4cf5b0fb643c416
    epyc-root:research/deep-dives/intake-20261225-dec25/w0g.md: 5ebbf9d661b7a7d06b8fcad68b91dec3a37b00e5
    epyc-root:research/deep-dives/intake-20261225-dec25/w2b.md: a70bfe77203476865a10b6fe611aea578e6e08de
---
