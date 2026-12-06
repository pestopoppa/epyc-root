---
schema: epyc.brief.v1
id: QWEN4-HC-CHAIN-FUSION-SIZING-1
box_text_sha: t:721426c9f8c5eea6
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cuda/
- epyc-inference-research:scripts/kernel_rnd/
approach: 'Cheap gate first: measure per-boundary cost under graph replay; only above 1 us try the fused/persistent prefetch
  variant under the AK keep rule.

  '
acceptance: 'A microbench JSON reports the per-boundary cost in us with n on the MI210, and the box closes at the first gate
  if that cost is below 1 us; otherwise it names the fused/prefetch prototype result against the current chain. Stop rule:
  stop-on-answer when the per-boundary cost is measured on Qwen4-35B-A3B chain shapes with an experimental HIP build; stop-on-futility
  below 1 us per boundary.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/: tree:9c21c2c39d675a47049e55537fd46ac67fc68522
    epyc-inference-research:scripts/kernel_rnd/: tree:7b4107255a61cb29f76568d22a29498195dad323
---
