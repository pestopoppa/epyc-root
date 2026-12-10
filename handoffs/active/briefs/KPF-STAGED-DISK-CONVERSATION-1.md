---
schema: epyc.brief.v1
id: KPF-STAGED-DISK-CONVERSATION-1
box_text_sha: t:60387e02b7007001
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-llama:tools/server/server-context.cpp
approach: 'Decouple existing inline disk slot-save/restore into bounded staged writes with atomic manifest publish and RAII
  temp cleanup; validate fault-injection and multi-slot non-stall behavior before measuring resume TTFT.

  '
acceptance: Fault-injection + round-trip + unrelated-slot non-stall tests PASS and bounded ITL/RSS receipt filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-llama:tools/server/server-context.cpp: 4d5115d77349cb13aefff3f6d1de44b7e538d386
---
