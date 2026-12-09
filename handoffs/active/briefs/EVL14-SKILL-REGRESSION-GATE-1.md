---
schema: epyc.brief.v1
id: EVL14-SKILL-REGRESSION-GATE-1
box_text_sha: t:183086b3dcc47b50
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py
- epyc-root:research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md
approach: 'Harden the Dec 8 four-arm skill validator so candidate edits must clear historical and adjacent-cluster replay
  checks without regressions, while adding preflight checks for malformed tool tags and non-uniform mid-run backend errors.

  '
acceptance: skill_efficacy_paired_ab.py enforces historical + neighbor regression admission gating and eval-tower preflight
  lints backend-error uniformity and injected skill-doc tag schemas with unit tests passing and 0 ruff errors.
non_goals:
- Do not unblock Qwen4 own-harness RL or alter existing autopilot training policies.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py: c4cff0117fd19ae2cc1e21f92cff3741b697e52a
    epyc-root:research/deep-dives/intake-20261209-dec9/d08-rlvr-evoskill-trsi.md: 69d132ad01a83626de5423294fc22ba0ae32af13
---
