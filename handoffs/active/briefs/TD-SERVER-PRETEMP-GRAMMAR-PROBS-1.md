---
schema: epyc.brief.v1
id: TD-SERVER-PRETEMP-GRAMMAR-PROBS-1
box_text_sha: t:27c8f1c4d86293b1
written: '2026-12-15'
accepted: auto
where:
- /mnt/raid0/llm/llama.cpp/common/sampling.cpp
- /mnt/raid0/llm/llama.cpp/tools/server/server-context.cpp
- /mnt/raid0/llm/epyc-orchestrator/src/typed_decisions/native.py
approach: 'Capture grammar-masked logits before temperature, export a T=1 softmax snapshot via top_probs, and verify greedy
  selection remains byte-identical.

  '
acceptance: llama-server unit test verifies non-one-hot grammar-masked top_probs under temperature=0.0 with byte-identical
  greedy token selection.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-root:/mnt/raid0/llm/llama.cpp/common/sampling.cpp: 7d88a6a3359a8673eb8a7448e9018c47b3d83be5
    epyc-root:/mnt/raid0/llm/llama.cpp/tools/server/server-context.cpp: 7937f1c1985574e9e3869875e281ab02c13a3361
    epyc-root:/mnt/raid0/llm/epyc-orchestrator/src/typed_decisions/native.py: 3a04a743e42388efaedb37be95a8243bce8f8165
---
