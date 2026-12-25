---
schema: epyc.brief.v1
id: KERNEL-GFX90A-KV-ROW-PAD-128B-1
box_text_sha: t:a796c20e00c1d2b8
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:src/llama-kv-cache.cpp@b50185a54
- epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0e.md
approach: '1) Profile MI210 long-context F16 KV decode at 32K and 64K with rocprofv3 to measure attention wall-time share
  and L2/HBM2e bank-conflict stalls before applying any pitch change. 2) Apply PR #35769''s conditional 128-byte F16 row pitch
  alignment in an experimental branch and compare paired decode throughput, memory overhead, and logit exactness against baseline.
  3) Add a short multi-turn HIP graph VRAM-slope regression check verifying zero per-token kernarg-pool growth beside our
  integrated #35807 re-instantiation path.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_gfx90a_kv_row_pad_128b.py
new_tests:
- tests/test_gfx90a_kv_row_pad_128b.py
non_goals:
- Do not alter Q8_0/Q4_0 KV layouts or merge padding if attention share is below threshold.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:src/llama-kv-cache.cpp@b50185a54: e9008c12a28b8cc090bcb346d4cf5b0fb643c416
    epyc-llama:ggml/src/ggml-cuda/ggml-cuda.cu@b50185a54: 321500217a3ca055c257fac3e87ff91a6182d198
    epyc-root:research/deep-dives/intake-20261225-dec25/w0e.md: e98ec5088ba12b2a0b0954d08149ef4328f8aa3d
---
