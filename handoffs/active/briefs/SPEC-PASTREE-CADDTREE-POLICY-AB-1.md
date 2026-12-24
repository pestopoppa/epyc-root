---
schema: epyc.brief.v1
id: SPEC-PASTREE-CADDTREE-POLICY-AB-1
box_text_sha: t:9cc73ad09d4d69d9
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:common/speculative-tree.cpp@b50185a54
- epyc-llama:src/llama-kv-cache.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0e.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1h.md
approach: '1) Sweep MI210 target verification latency C_v(n, ctx) across draft tree sizes and context lengths to verify convexity
  and parameterize CaDDTree''s per-round throughput-optimal stop rule. 2) Run paired greedy and sampled ABBA on 27B/Qwen4
  DFlash2 comparing existing opt-in LLAMA_DTREE_POLICY=1 pair-scored trees plus CaDDTree stop against baseline flat/chain
  speculation. 3) Capture rocprofv3 FlashAttention verify mask-byte share at 8K/32K/64K for tail-only [N_tree, N_tree] mask
  eligibility and record MoE expert-union tax in DS41-VERIFY.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_pastree_caddtree_abba.py
new_tests:
- tests/test_spec_pastree_caddtree_abba.py
non_goals:
- Do not flip LLAMA_DTREE_POLICY=1 to default-ON until paired ABBA clears the W2 CI floor on both greedy and sampled arms.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:common/speculative-tree.cpp@b50185a54: a866b01b10912548e338b48d5e543a0af3582b67
    epyc-llama:src/llama-kv-cache.cpp@b50185a54: e9008c12a28b8cc090bcb346d4cf5b0fb643c416
    epyc-root:research/deep-dives/intake-20261224-dec24/w0e.md: 1904425501383e9c652ff17a416e05349e2086b4
    epyc-root:research/deep-dives/intake-20261224-dec24/w1h.md: 6e1244f4e00a467ba64294cf577d20ce396b4489
---
