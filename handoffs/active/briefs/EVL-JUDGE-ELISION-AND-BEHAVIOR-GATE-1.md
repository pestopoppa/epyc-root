---
schema: epyc.brief.v1
id: EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1
box_text_sha: t:d4b490194d3b0079
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/eval-tower-program.md
approach: 'Grep every LLM-judge prompt builder across epyc-orchestrator and eval scripts for character/check-count truncation,
  add synthetic tests placing a critical pass/fail assertion in the middle of a >4,000-char trace to verify fail-closed inconclusive
  status when elided, and document paired refusal + harmful-answer + over-refusal controls next to KLD for <=Q3 models.

  '
acceptance: Judge boundary unit tests PASS across all audited assembly sites with explicit elision metadata, and scoring-infra
  docs/checklists codify the <=Q3 behavioral-drift controls and exclusion of refusal-ablated packs.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: 4db3e7c3dcb2c378888075d9b9bba1c6d4324d93
---
