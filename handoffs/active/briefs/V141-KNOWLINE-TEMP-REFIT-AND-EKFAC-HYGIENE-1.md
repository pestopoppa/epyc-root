---
schema: epyc.brief.v1
id: V141-KNOWLINE-TEMP-REFIT-AND-EKFAC-HYGIENE-1
box_text_sha: t:87299666318969f5
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@a1500e2d0
- epyc-orchestrator:src/llm_primitives/stat_tests.py@a1500e2d0
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_kfac2.md
approach: '1) Re-evaluate the refitted per-edge scalar temperatures from EIR@d04dbf51a across the full routing calibration
  split and update the static temperature table in decision_backend_pin.py if ECE improves without accuracy regression.

  2) Manually audit the sixteen highest-influence training outliers surfaced by the verified EK-FAC scan and write a deterministic
  exclusion manifest for the upcoming DM-LoRA v4 data build.

  3) Cover updated temperature folding and manifest integrity with targeted unit tests and runtime wiring checks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_knowline_temp_refit_ekfac_hygiene.py
new_tests:
- tests/unit/test_knowline_temp_refit_ekfac_hygiene.py
non_goals:
- Do not re-introduce K-FAC Woodbury or diagonal Fisher Laplace serving heads on :8198 (closed STOP_NO_PROMOTE in P9).
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 97048d08da25fd4ec86ada4980b3c59d690a2536
    epyc-orchestrator:src/typed_decisions/decision_backend_pin.py@a1500e2d0: 2cbf72524aa5c0dc3a1e6ab6fdfd742b293e51ef
    epyc-orchestrator:src/llm_primitives/stat_tests.py@a1500e2d0: d5b487f36c8896ed07be2352573c1d53df45a207
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_kfac2.md: b949f74a473595a0a0dc36b82cd6d2747ad1d944
---
