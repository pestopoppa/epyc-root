---
schema: epyc.brief.v1
id: EVL14-TARGET-GUARD-AND-INFRARSI-GATE-1
box_text_sha: t:43e3c770aef9d842
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py
approach: 'Enforce positive target-delta requirement and fail-closed handling directly inside the EVL-14 admission gate; layer
  InfraRSI independent confirmation re-run, measured A/A noise floor, Reopen/Protect verifier pairs, and scoped experience
  metadata.

  '
acceptance: Targeted pytest (including target 1->0, missing/invalid, Reopen/Protect, and noise-floor fixtures) + ruff PASS.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py: c4cff0117fd19ae2cc1e21f92cff3741b697e52a
---
