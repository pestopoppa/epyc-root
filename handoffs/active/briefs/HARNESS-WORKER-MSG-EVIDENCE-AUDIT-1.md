---
schema: epyc.brief.v1
id: HARNESS-WORKER-MSG-EVIDENCE-AUDIT-1
box_text_sha: t:5bf838dc11f60748
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Run a zero-training evidence-first worker-message audit reusing existing worker_task_brief.py brief and result
  contracts: count sourced facts, unsupported final guesses, and downstream answer quality at equal message-token budgets
  on existing traces.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_worker_msg_evidence_audit.py
new_tests:
- tests/unit/test_worker_msg_evidence_audit.py
non_goals:
- Do not estimate causal CoMO CMR rewards from existing traces or launch RL.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/harness-program.md: a21e205f2c540c04ed814c06e7d716e38124b443
quality_override: intake-stage4-new-box-brief
---
