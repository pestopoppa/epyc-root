---
schema: epyc.brief.v1
id: SPEC-FUSESPEC-EMA-DRAFT-BUDGET-1
box_text_sha: t:54619809cdf4daa3
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:common/speculative.cpp@b50185a54
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0j.md
approach: '1) Add an opt-in online EMA tracker in common/speculative.cpp recording wall-clock ms per emitted token for each
  candidate draft width k and selecting the minimum-latency k with bounded exploration hysteresis. 2) Ensure zero regression
  when disabled and zero dynamic allocation inside HIP-graph captured decode loops. 3) Run paired MI210 ABBA on Qwen4/27B
  DFlash2 and MTP across 2K, 16K, and 64K contexts comparing dynamic EMA k against our static n_max/p_min baseline.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_fusespec_ema_draft_budget.py
new_tests:
- tests/test_fusespec_ema_draft_budget.py
non_goals:
- Do not train FuseSpec row-gated LoRA or bigram heads (deferred to M3) and do not rely on Hopper/GB200 FP8 numbers (K2).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:common/speculative.cpp@b50185a54: dd6fadab0c4f62d7b2fa8c52864cd47cbd825fc7
    epyc-root:handoffs/active/speculative-decoding.md: ec9f34a723480f7cd73d3c5dabe8f4e321a0d2fb
    epyc-root:research/deep-dives/intake-20261225-dec25/w0j.md: 9880f5d96182917b8ceb5c01af793d43cbc23115
---
