---
schema: epyc.brief.v1
id: HARNESS-PHASE-SAMPLER-SEAM-1
box_text_sha: t:cefc46ae13bb33fc
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:tools/server/server-task.cpp
- epyc-orchestrator:src/llm_primitives/inference.py
approach: 'Track boolean in_think state initialized from the prompt''s open/closed reasoning tags, toggle effective temperature
  when emitting <think> or </think> token IDs, ensure explicit client temperature does not silently clobber thinking_temperature,
  and handle speculative verification batches that cross the closing tag mid-accept. Leave feature disabled by default.

  '
acceptance: Unit and integration tests verify exact T_think/T_answer transitions across think-on, think-off, client-override,
  and speculative multi-token accept fixtures with byte-identical behavior when disabled.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:tools/server/server-task.cpp: e3166e048fc623b5279d144ec2fc10dd9e223ebf
    epyc-orchestrator:src/llm_primitives/inference.py: 33f288f88f76fac691c85f9cdbb60e6852fcecb1
---
