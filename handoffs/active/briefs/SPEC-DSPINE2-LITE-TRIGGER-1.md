---
schema: epyc.brief.v1
id: SPEC-DSPINE2-LITE-TRIGGER-1
box_text_sha: t:6daf5c5627fe17b3
author: wrap-up
written: '2026-12-29'
accepted: owner
where:
- epyc-inference-research:data/spec_qwen4_retrieval_cliff_hspec_audit_1/audit_report.json
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Add retrieval bridge to the DFlash2 drafter or fall back to MTP past 2K lag; A/B against stock DFlash2 on frozen
  manifest.

  '
acceptance: Cliff 36.26% -> <=15%, short-context decode regression >=0%, exact greedy parity.
non_goals: []
tier: local
grounded:
  at: '2026-12-29'
  blobs:
    epyc-inference-research:data/spec_qwen4_retrieval_cliff_hspec_audit_1/audit_report.json: null
    epyc-root:handoffs/active/speculative-decoding.md: b4e9a9dcae12947567107805eda9c8d50cedf9ec
---
