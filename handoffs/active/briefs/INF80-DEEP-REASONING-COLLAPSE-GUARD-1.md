---
schema: epyc.brief.v1
id: INF80-DEEP-REASONING-COLLAPSE-GUARD-1
box_text_sha: t:c55581819cbe3888
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-inference-research:scripts/benchmark/quant_loopchk.py@f1368a71d
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_llmasm_inline.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_ternarynet.md
approach: '1) Add a stratified depth-bin evaluator helper inside the benchmark loop-check module that pairs candidate responses
  against a high-precision reference across short, medium, and extended generation ceilings without filtering on candidate
  length alone.

  2) Track explicit outcome buckets (exact match, incorrect, runaway repetition, ceiling truncation, malformed output, abstention)
  alongside paired standard errors and fail closed whenever required deep-reasoning strata are absent.

  3) Write synthetic unit fixtures proving a model that passes short tool-call and perplexity checks still triggers a hard
  failure when deep-chain accuracy collapses.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_loopchk_deep_reasoning_guard.py
new_tests:
- tests/test_quant_loopchk_deep_reasoning_guard.py
non_goals:
- Do not treat quarantined inline percentages as promotion evidence or relax existing PPL/KLD gates.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: c0e76fa706b8545c92f3229c5b975d93c89ebe40
    epyc-inference-research:scripts/benchmark/quant_loopchk.py@f1368a71d: 84b4fc3023efe081ba6907241a24a3db088a96bc
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_llmasm_inline.md: 3b1d1fce35b4a088f30dd140141846ded992c526
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_ternarynet.md: 2695f79878fad10c8f301167f174670476ab186f
---
