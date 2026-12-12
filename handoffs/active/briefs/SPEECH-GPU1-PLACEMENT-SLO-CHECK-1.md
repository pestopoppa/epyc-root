---
schema: epyc.brief.v1
id: SPEECH-GPU1-PLACEMENT-SLO-CHECK-1
box_text_sha: t:98063865172c1573
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-orchestrator:src
approach: 'Step 1: Review current whisper.cpp and qwentts.cpp device assignments against our dual-MI210 + EPYC 9655 topology.
  Step 2: Run a bounded concurrent speech + LLM replay verifying p95 LLM decode latency and speech turnaround under physical
  GPU1 or CPU isolation. Step 3: Record the verified placement policy and close Edro HIP kernel throttling as unnecessary
  if isolated SLOs pass.

  '
acceptance: Bounded placement/SLO check receipt filed documenting GPU1/CPU speech isolation vs LLM p95 SLOs and closing Edro
  HIP throttle as unnecessary unless co-location SLO breach is reproduced.
new_tests:
- Concurrent placement SLO receipt comparing isolated GPU1/CPU speech latency and LLM p95 against target SLOs.
non_goals:
- Do not implement cooperative HIP memory-throttle rewriting or ROCm CU masking unless co-location SLO breach is reproduced.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 66d2fdbcf927ac2c7a6a339f4a9b90600a2c62dd
    epyc-orchestrator:src: tree:557959dae930a34450a7c10ab6d8dbab8f53f66c
---
