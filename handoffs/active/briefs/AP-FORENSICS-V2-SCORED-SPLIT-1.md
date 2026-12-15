---
schema: epyc.brief.v1
id: AP-FORENSICS-V2-SCORED-SPLIT-1
box_text_sha: t:afc1c7e441447b06
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/experiment_journal.py
approach: 'Port the five deterministic trajectory-forensics metrics and paired question-flip view from traj-analyser into
  E23 failure_forensics.py reusing our existing atif_safe_scanner.py without adding any LLM calls.

  '
acceptance: Upgraded failure_forensics.py runs cleanly over persisted E23 trial logs and passes targeted pytest + ruff clean
  with zero disruption to live waves.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/experiment_journal.py: a4f5eb0fa0329690b9f0f727b9be7f8d03196299
---
