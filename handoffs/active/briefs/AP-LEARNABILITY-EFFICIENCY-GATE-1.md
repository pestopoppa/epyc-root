---
schema: epyc.brief.v1
id: AP-LEARNABILITY-EFFICIENCY-GATE-1
box_text_sha: t:d6a7a7ec1771d3ca
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-orchestrator:src/autopilot_core/rlvr_tiers.py
- epyc-orchestrator:src/autopilot_core/measurement_guards.py
approach: 'Add model-keyed Wilson mixed-outcome filtering to rlvr_tiers.py (so Qwen3.8-27B selects from its own qwen_* attempt
  records, not another model''s) and encode the budget-efficiency reward + generous-budget non-regression guard in measurement_guards.py
  behind offline config (default-False).

  '
acceptance: Unit tests in epyc-orchestrator verify per-model Wilson learnability filtering (separating Qwen3.8-27B vs sibling
  models), efficiency reward calculation, and fail-closed rejection of synthetic arms that gain at 1h while regressing >=1
  pp at generous budget.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/autopilot_core/rlvr_tiers.py: 7924ad6c275943813e283334436af5e8fc65c27e
    epyc-orchestrator:src/autopilot_core/measurement_guards.py: 172a29758fa14fcf116fa299b8faa888b16253de
---
