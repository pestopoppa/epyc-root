---
schema: epyc.brief.v1
id: AP-RAS-1SE-AND-GEPA-OMNI-1
box_text_sha: t:b68d714012512345
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-orchestrator:scripts/autopilot/lexicographic_selection.py@64cabac49
- epyc-orchestrator:scripts/autopilot/species/gepa_optimizer.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_ras.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_harness2.md
approach: '1) Upgrade scripts/autopilot/lexicographic_selection.py (compare_lexicographic) with RAS composite 1-SE keep rules,
  capped min-over-gates S_c=min{c,D,L}, shuffled-target memorization guards, and an automated preflight checklist.

  2) Refactor scripts/autopilot/species/gepa_optimizer.py onto the GEPA omni Task/Engine/Result protocol with an independent
  best_of_n control engine, atomic eval slot reservations, and saturation-aware outcomes.

  3) Validate on frozen offline AutoPilot replay logs verifying noisy promotion rejection and typed engine contracts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_ras_1se_gepa_omni.py
new_tests:
- tests/unit/test_ap_ras_1se_gepa_omni.py
non_goals:
- Do not trigger live GPU AutoPilot trials during this non-inference refactor (gated behind post-matrix warm stack restore).
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: b2342cb3aa04d9ecbd67052b70c837b367a00032
    epyc-orchestrator:scripts/autopilot/lexicographic_selection.py@64cabac49: 64feb50b80b332abc4409593d384a6be3f9e313d
    epyc-orchestrator:scripts/autopilot/species/gepa_optimizer.py@64cabac49: 6dc0e8854a2bdfd169a1ed9616468060975db65c
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_ras.md: f14ba45dfdaf7e442c6a89e4f9f570586a64a450
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_harness2.md: b6a91a199bfbe147a1168aec003368c897f4db31
---
