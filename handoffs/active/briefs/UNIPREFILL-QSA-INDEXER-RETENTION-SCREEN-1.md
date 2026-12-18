---
schema: epyc.brief.v1
id: UNIPREFILL-QSA-INDEXER-RETENTION-SCREEN-1
box_text_sha: t:168303573aa0a656
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
approach: From existing QSA-GVR-TOPK-1 index-score dumps compute per-block retained-token fraction at top-p 0.98/0.99 for
  each QSA layer, bounding skippable later GDN/MoE FLOPs; 0 G4-h.
acceptance: Freeze score-dump manifest, record per-block outputs and all missing/invalid denominators on held-out requests.
  UniPrefill hybrid Qwen3-Next 3:1 is 1.68× TTFT@128K, not dense LLaMA’s 2.1×. Stop/DROP if median retention >=70%; otherwise
  report bound for a separately gated implementation.
new_tests: []
non_goals:
- No production deployment, live-store mutation or added Colab allocation.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 53660c77c68e25ccd3ab7e6b8d6312e3e585af6e
quality_override: intake-stage4-new-box-brief
---
