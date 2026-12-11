---
schema: epyc.brief.v1
id: EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1
box_text_sha: t:cd6bf49c45590714
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py
- epyc-orchestrator:scripts/autopilot/paired_stats.py
approach: 'Replace warning-only noise checks with strict rejection when gains sit below measured run-to-run jitter or lack
  confirmation. Track best-ever partition scores to block stepwise erosion, slice counterfactual deltas to active cases, and
  verify false-positive control via Monte Carlo A/A simulation.

  '
acceptance: Targeted pytest on skill_efficacy_paired_ab + new null-simulation/ratchet/fired-delta tests passes with ruff clean,
  proving fail-closed rejection when target_delta <= aa_noise_floor or unconfirmed and simulated A/A false-admission <= predeclared
  alpha.
non_goals:
- Do not adopt ASSAY P_adm>=0.9 (6/11 null false admissions), SSR racing bounds, or launch a live harness evolution loop.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-orchestrator:scripts/autopilot/skill_efficacy_paired_ab.py: c4cff0117fd19ae2cc1e21f92cff3741b697e52a
    epyc-orchestrator:scripts/autopilot/paired_stats.py: 3510322e83dfd889d7c0fca8bb7323411bb09f90
---
