---
schema: epyc.brief.v1
id: MEM-DSWAP-BIAS-AUDIT-1
box_text_sha: t:ac2f27f1b4e7a2b1
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-orchestrator:src
approach: 'Add dswap/dzero diagnostics to MemRL evals and run a bounded zero-state/swapped-state verification of memt.gguf
  on CPU/HIP.

  '
acceptance: MemRL eval suite emits dswap/dzero mode-bias diagnostics on frozen test episodes (pytest pass), and the memt.gguf
  audit JSON confirms HIP/CPU compilation (0 CUDA-only ops) and records exact empty/swapped/live recall deltas (stop-on-futility
  if live-minus-empty <+30 pp).
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-orchestrator:src: tree:92dbf979d76aa9c0e1ed49545d31448faf3c59d0
---
