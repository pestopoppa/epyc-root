---
schema: epyc.brief.v1
id: MTP-LMHEAD-SHARE-1
box_text_sha: t:33ecce22a1729a16
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/models/qwen4exp.cpp
approach: 'Upstream PR 29143 adds a d2t trimmed draft vocabulary for qwen35 and qwen35moe only, with no converter; tqLLM and
  Basalt use the same idea. The fork has LLAMA_MTP_DRAFT_VOCAB, which gained at d1k and lost at d32k. Before any conversion
  or training work, the share of lm_head in a draft step bounds what a trimmed head can return. Take the shares in the same
  instrumented run as SPEC-VERIFY-CPU-SAMPLER-TIMING-1: the served verify sampler runs on the CPU, so report lm_head, logits
  device-to-host copy and sampler as separate lines of one step breakdown.

  '
acceptance: 'a JSON receipt gives lm_head time and total draft-step time per device, model, depth and head (3 repeats), and
  the ceiling on draft-step speedup from any trimmed head, with a verdict: trimmed-head work can pay (share >= 5% on either
  device) or cannot. Stop rule: model Qwen3.6-35B-A3B-MTP Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric
  lm_head share of draft step (descriptive) · question: what is the most a trimmed draft head can save · effect vs error:
  Wave 31 profile has lm_head 390.7 of 6415.9 us (6.1%) per token; kernel-time spread under 2% at 3 repeats · checkpoints:
  MI210, then Zen 5 · stop on answer: share < 5% on both devices closes trimmed-head work · futility: none'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
---
