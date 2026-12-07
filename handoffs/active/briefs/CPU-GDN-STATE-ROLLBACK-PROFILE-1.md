---
schema: epyc.brief.v1
id: CPU-GDN-STATE-ROLLBACK-PROFILE-1
box_text_sha: t:57f0d1e336460cca
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:src/llama-memory-recurrent.cpp
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
approach: 'Run E22 memory-bandwidth preflight on Nodes 2+3 (48T, HIP_VISIBLE_DEVICES=-1), capture per-op decode timings and
  llama_memory_recurrent state-copy microseconds with MTP disabled vs enabled at fixed context length, and close DeltaLog
  as unneeded if total state-copy/rollback time stays below 3%.

  '
acceptance: Per-op Zen 5 profile receipt reports exact GDN state-write and rollback-snapshot wall-time share (MTP on vs off)
  with predeclared gate (prototype DeltaLog rollback only if state-snapshot overhead >= 3% of decode wall-time).
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:src/llama-memory-recurrent.cpp: e64596aa527ee80b41862638dab0d38faa4438aa
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: 785b4e54505c8210148a59134b88f855f4281439
---
