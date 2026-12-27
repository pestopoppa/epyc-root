---
schema: epyc.brief.v1
id: INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1
box_text_sha: t:a97bc7ae85ebc81b
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k3_vllm_spec.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k4_vllm_avm.md
approach: '1) Construct lightweight numerical harnesses exercising our speculative verifier logic on both truncated top-k
  probability supports and retained unary-tail supports, plus malformed draft rows (NaN/Inf/zero-sum after a valid first row).

  2) Trace encoder buffer allocations during drafter prefill to check whether unsplit weight matrices trigger unnecessary
  temporary copies.

  3) Add structured cycle-cost fields (physical batch shape, graph cache bucket key, sunk draft latency) to the SpecFit depth-selector
  test fixtures.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_inf50_df2_verifier_support_graphcost.py
new_tests:
- tests/test_inf50_df2_verifier_support_graphcost.py
non_goals:
- Do not attribute dynamic AdaptiveVerificationManager logic to vllm#720 (0 occurrences per K1) or modify production v14 without
  experimental parity.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 63ad4e3db1f87098bd7186bfa4990ea8d981ec7c
    epyc-root:research/deep-dives/intake-20261227-dec27/k3_vllm_spec.md: fa2cd8fe2310d715ae18dd4a4e45ccba6dd6dc66
    epyc-root:research/deep-dives/intake-20261227-dec27/k4_vllm_avm.md: 59e4f31d275978b3e4e5ed1e7312c5e42fbff186
---
