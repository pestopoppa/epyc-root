---
schema: epyc.brief.v1
id: AP-PROPOSER-GENWISE-EVAL-1
box_text_sha: t:c9da367540c56cfa
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/experiment_journal.py
approach: 'Detect generation-to-generation proposer oscillation highlighted by Improving the Improver by evaluating each saved
  E23 era on one sealed reference set, reporting the complete trajectory against A/A noise, and raising a halt signal on consecutive
  drops.

  '
acceptance: Offline generation-wise replay script runs on saved E23 trial history, outputs full trajectory + stop-rule status,
  and passes targeted pytest + ruff clean.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-orchestrator:scripts/autopilot/experiment_journal.py: a4f5eb0fa0329690b9f0f727b9be7f8d03196299
---
