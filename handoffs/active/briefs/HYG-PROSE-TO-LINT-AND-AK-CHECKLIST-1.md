---
schema: epyc.brief.v1
id: HYG-PROSE-TO-LINT-AND-AK-CHECKLIST-1
box_text_sha: t:2a5fc7b6290d0c61
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-root:AGENTS.md
- epyc-root:docs/reference/agent-config/INCIDENT_LOG.md
- epyc-root:docs/guides/agent-workflows
- epyc-root:research/deep-dives/intake-nov30-mega-batch/specdec-hybrid-state-and-serving.md
approach: 'OP-D3 option A is approved: audit top 5 recurring AGENTS.md/INCIDENT_LOG.md review fixes and enforce them

  as CI lints with actionable diagnostics, and distill a compact <80-line on-demand EPYC E22 / MI210 gfx90a

  Experiment-Hygiene Checklist under docs/guides/agent-workflows/ excluding the 6 Zen 2/GeForce inversions.

  '
acceptance: All 5 CI lints pass positive/negative fixtures cleanly on /workspace, and the <80-line EPYC/MI210 checklist is
  written under docs/guides/agent-workflows/ without increasing always-on prompt tokens.
non_goals:
- Do not install raw alesha-pro/inference-optimization-playbook skill verbatim (OP-D3 option A).
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-root:AGENTS.md: d2b6d4767f36dcacf7984c6bcaf28eedb0a446c4
    epyc-root:docs/reference/agent-config/INCIDENT_LOG.md: 3c8439bfb5dd25f0098f0bb76ae51aa86def9677
    epyc-root:docs/guides/agent-workflows: tree:5a5da6e4a07d2bfc3cf98eec689c8a66699fa89a
    epyc-root:research/deep-dives/intake-nov30-mega-batch/specdec-hybrid-state-and-serving.md: bf7866ad9ff1fc7853a76e2de6e668765e36f83d
---
