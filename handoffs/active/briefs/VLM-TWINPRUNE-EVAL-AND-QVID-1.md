---
schema: epyc.brief.v1
id: VLM-TWINPRUNE-EVAL-AND-QVID-1
box_text_sha: t:e70db40ce9d1c18a
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/mtmd/mtmd.cpp
approach: 'Build a paired full-sequence VLM evaluation harness with no-eviction and zero-visual-KV controls to eliminate first-token-probe
  confounds, then benchmark isolated QViD query-vision SVD pruning vs TwinPrune density merge on local OCR and VLM suites.

  '
acceptance: Eval harness passes targeted tests and paired receipt reports full-sequence OCR + free-form accuracy, separate
  prefill/decode timing, and KV byte savings for QViD vs density merge vs uncompressed.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/mtmd/mtmd.cpp: 73420664e9949ae0471821cd4f63c0906b9524de
---
