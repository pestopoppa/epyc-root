---
schema: epyc.brief.v1
id: DS41F-V13P1P1-FOLD-V14-1
box_text_sha: t:7ab189c0f8735931
written: '2026-12-15'
accepted: owner
where:
- /mnt/raid0/llm/llama.cpp/common/sampling.cpp
approach: 'Integrate the dual-schema support onto the experimental consolidated v14 candidate, build with LLAMA_LLGUIDANCE=ON,
  run the load and decode smoke, and push the candidate branch.

  '
acceptance: v14 consolidated branch includes a9333421a dual-schema support, builds cleanly with LLAMA_LLGUIDANCE=ON, and passes
  DS41F-1214 load+decode smoke.
non_goals: []
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:/mnt/raid0/llm/llama.cpp/common/sampling.cpp: 7d88a6a3359a8673eb8a7448e9018c47b3d83be5
---
