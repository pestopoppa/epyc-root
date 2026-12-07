---
schema: epyc.brief.v1
id: GDN-RESTING-STATE-INT8-KLD-AUDIT-1
box_text_sha: t:15c977152aae73fa
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:src/llama-memory-recurrent.cpp
- epyc-root:handoffs/active/kv-cache-program.md
approach: 'Inspect llama-memory-recurrent.cpp buffer sizing to explain why the earlier smoke allocated ~4x metadata bytes,
  verify speculative rollback slots stay uncompressed FP32, replace the top-3-probability proxy with full-vocabulary KL divergence
  plus an A/A baseline, and teacher-force 8,192 tokens after a single value-axis INT8 restore stratified by per-head decay
  half-life.

  '
acceptance: JSON receipt reconciles exact GDN state byte accounting, verifies speculative-rollback exclusion, and reports
  A/A + value-axis INT8 vs FP32 full-vocab KLD (<= 0.005 gate) and 8k post-restore per-head drift with GO/DROP verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:src/llama-memory-recurrent.cpp: e64596aa527ee80b41862638dab0d38faa4438aa
    epyc-root:handoffs/active/kv-cache-program.md: 793f02ac65a288b322f7993a444e4ad98fc570d0
---
