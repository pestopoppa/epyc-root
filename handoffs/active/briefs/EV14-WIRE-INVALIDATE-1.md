---
schema: epyc.brief.v1
id: EV14-WIRE-INVALIDATE-1
box_text_sha: t:e3dcad91eb676b30
author: intake
written: '2026-12-14'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/safety_gate.py
- epyc-inference-research:scripts/benchmark/ev14_resolution_band_gate.py
approach: 'Integrate the calibrated asymmetric 3-state resolution-band classifier into safety_gate.py and introduce an explicit
  invalidation outcome on infrastructure or missing-data failures to stop corrupted runs from biasing accept/reject decisions.

  '
acceptance: Targeted pytest suite passes across PASS, INCONCLUSIVE_BAND, FAIL, and INVALIDATE fixtures in safety_gate.py with
  zero ruff errors and live Wave 5 untouched.
non_goals: []
tier: local
grounded:
  at: '2026-12-14'
  blobs:
    epyc-orchestrator:scripts/autopilot/safety_gate.py: 644e24f130db6861e39e354d90c1c9b69a2d16f9
    epyc-inference-research:scripts/benchmark/ev14_resolution_band_gate.py: dc336c6a678ca79342caa75528c4cd9ce192e34c
---
