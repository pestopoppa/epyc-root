---
schema: epyc.brief.v1
id: GDN-REPLAY-NP48-AUDIT-1
box_text_sha: t:95bdf411c87e628f
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:src/models/qwen35.cpp
- epyc-llama:src/llama-memory-hybrid.cpp
approach: 'Benchmark our already-present GDN input-replay path under concurrent multi-slot speculative rollback (np=4, np=8)
  against full state snapshots, verifying exact logit parity and checking qwen4exp PLE interactions.

  '
acceptance: Paired np=4/8 MI210 receipt verifies bit-identical restore logits, documents qwen4exp PLE status, and files GO/DROP
  on recurrent VRAM savings vs decode speed.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:src/models/qwen35.cpp: 6153747fe160ff9929cb68f774a2437e134dd649
    epyc-llama:src/llama-memory-hybrid.cpp: b3e40204bcd0f29247a30a68b2267eaa94f1505b
---
