---
schema: epyc.brief.v1
id: GDN-INV-REGRESSION-CORPUS-1
box_text_sha: t:a77367c5e14ec2ff
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
approach: 'Construct adversarial collinear-key and extreme-decay delta-rule test matrices with per-item residual/NaN/drift
  assertions and missing-case invalidation so future MXR or KVBuffer kernels cannot hide subtle numerical regressions.

  '
acceptance: Regression corpus passes targeted pytest + ruff clean, verifies FP32/FP16 reference inversion tolerances, and
  flags planted ill-conditioned repeated-squaring failures.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
---
