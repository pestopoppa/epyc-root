---
schema: epyc.brief.v1
id: SPEC-DFLY21-SHARED-KV-INDEX-DESIGN-1
box_text_sha: t:264acdaf2506b4d4
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/routing/role_model_composition.py@64cabac49
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0h.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1e.md
approach: '1) Model the zero-extra-KV drafter ownership and speculative rollback invariants (target owns physical sparse-KV
  pages and top-k index buffers; rejected draft steps never mutate committed sparse indices) as a deterministic Python state
  machine with property tests. 2) Extend RoleProfile VRAM accounting to separate shared target-KV bytes from incremental drafter
  scratch bytes (~2K constant sparse-key window). 3) Add a numerical-contraction lint guard documenting Strata #7120''s FMA-vs-separate-mul+add
  logit divergence trap.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_dfly21_shared_kv_spec.py
new_tests:
- tests/unit/test_dfly21_shared_kv_spec.py
non_goals:
- 'Do not port full hy_v4_flash llama.cpp model code yet (upstream PR #32960 & transformers #50903 monitored in M2).'
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/routing/role_model_composition.py@64cabac49: e678e451c9774be6775197d5ef290807d21978df
    epyc-root:handoffs/active/speculative-decoding.md: 12d0241c4b4d226770cd85382c119c571af15982
    epyc-root:research/deep-dives/intake-20261225-dec25/w0h.md: a6d5780e844df994f970c882882f7e2a294c9fbc
    epyc-root:research/deep-dives/intake-20261225-dec25/w1e.md: a18b59670992e98ef347bd1a77b099ffefc52d61
---
