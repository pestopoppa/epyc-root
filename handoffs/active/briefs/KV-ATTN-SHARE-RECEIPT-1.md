---
schema: epyc.brief.v1
id: KV-ATTN-SHARE-RECEIPT-1
box_text_sha: t:f8582c01901667b1
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-inference-research:data/c26-campaign-20261130
approach: 'Reuse existing 27B d128k rocprof kernel tables first; add one 30-minute rocprof run per model only where a trace
  is missing. Qwen4 holds KV in 10 of 40 layers, so the share may be small. This number decides whether any sub-4-bit KV format
  (Octave) or shared-KV drafter (DStreamer) addresses a real cost before any port work.

  '
acceptance: 'a JSON receipt gives, per model and depth, KV bytes per token from config arithmetic, KV bytes read per step
  as a share of HBM bytes read, flash-attention kernel time as a share of step time from rocprof traces, and draft-KV bytes
  and draft-step share from the server load log and round trace, with the upper bound on decode gain from a 2x smaller KV
  stated per cell. Stop rule: model Qwen3.8-27B Q8_0, Qwen4-35B-A3B Q8_0 · build Super-Champion 97163a1a5 · metric share of
  step time and of bytes (descriptive) · question: is KV read cost large enough that a smaller KV format changes decode speed
  · effect vs error: long-context-program.md records KV reads near 10% of HBM bytes on 27B; kernel-time shares are stable
  to about 2% across 3 reps · checkpoints: existing traces, then missing cells · stop on answer: attention share < 15% of
  step time at d128k on both models makes smaller KV a capacity-only question · futility: none'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-inference-research:data/c26-campaign-20261130: tree:96ad635a900c826aea4623a97597f007702acec2
---
