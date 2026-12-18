---
schema: epyc.brief.v1
id: QWEN4-GEN-DEFAULTS-1
box_text_sha: t:a4e0f97458958113
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Audit and align Qwen4-35B-A3B generation_defaults in epyc-orchestrator model_registry.yaml against official sampling:
  think T=1.0/top_p=0.95/top_k=20/min_p=0/pp=0; non-think T=0.7/top_p=0.80/top_k=20/pp=1.5; output caps 262,144/131,072; <=UD-IQ2_XXS
  loop guard min_p=0.01, pp=1.5; 0 G4-h.'
acceptance: Record canonical source SHA, config diff and sampled effective request settings. Canonical epyc-orchestrator-main
  already has Qwen4 on :8070; stale /mnt/raid0/llm/epyc-orchestrator@ab2f9aa3 has Qwen3.6. Do NOT modify live :8070 without
  a paired trial; produce reviewable offline alignment and trial conditions.
new_tests: []
non_goals:
- No production deployment, live-store mutation or added Colab allocation.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: 15a5807cff20241f2e4512161e3e8755bda168d0
quality_override: intake-stage4-new-box-brief
---
