---
schema: epyc.brief.v1
id: MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1
box_text_sha: t:41329ee8af23dffa
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/tools/knowledge.py@64cabac49
- epyc-root:handoffs/active/knowledge-pipelines.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0u.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0v.md
approach: '1) Extend kb_rag.query with an opt-in 3-index weighted BM25 Reciprocal Rank Fusion pipeline combining title, passage,
  and full-page lexical ranks alongside an offline multi-hop QA evaluation fixture for MindDR. 2) Implement DecKER''s masked-relation
  query planner and calibrated top-score/margin conflict detector flagging parametric-vs-retrieved contradictions before injection.
  3) Run a standalone research-only EPYC DDR5 product-key lookup bandwidth microbenchmark (clean-room numpy/C, zero CC-BY-NC
  code vendored into production) measuring latency/GBps at 1M-key scale.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_decker_conflict_cirrus_rrf.py
new_tests:
- tests/unit/test_decker_conflict_cirrus_rrf.py
non_goals:
- Do not vendor CC-BY-NC-4.0 facebookresearch/memory code into production (K3) or alter live search defaults.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/tools/knowledge.py@64cabac49: 83cf1a0eef7611be2ab142b8fb9ac2442850c898
    epyc-root:handoffs/active/knowledge-pipelines.md: d138856f7d62c3455219d6413a758ebdf2179aac
    epyc-root:research/deep-dives/intake-20261225-dec25/w0u.md: adba55a5ca35ff115f6191803979b34aeb042c88
    epyc-root:research/deep-dives/intake-20261225-dec25/w0v.md: 2184c36269b66df9f848822a968abc522dbf6c2d
---
