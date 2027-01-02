---
schema: epyc.brief.v1
id: STACK-FLEET-LAYER-DEFAULT-ON-1
box_text_sha: t:856e77ce89e91b90
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/stack-lifecycle-program.md
- epyc-root:docs/governance/rulings/RULING-20270102-004.md
- epyc-orchestrator:src/fleet.py
- epyc-orchestrator:src/runtime_env_flags.py
approach: '1) Change ORCHESTRATOR_FLEET_LAYER default from false to true across runtime_env_flags, fleet.py, roles.py, and
  llm_primitives/backend.py while preserving explicit env-var opt-out (=0) and fail-closed legacy fallback on FleetBuildError/FleetParityError.

  2) Verify parity between derived ServerFleet bindings and the live production model_registry.yaml + stack_priors so startup
  succeeds cleanly without invoking fallback.

  3) Add regression tests covering default-ON resolution, explicit =0 rollback, and fail-closed fallback under parity faults;
  pass targeted pytest and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_fleet_layer_default_on.py
new_tests:
- tests/unit/test_fleet_layer_default_on.py
non_goals:
- Do not delete _LEGACY_SERVER_URL_FALLBACKS or restart live :8000 (cleanup waits for 7-day soak).
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/stack-lifecycle-program.md: a1e39975564f41c023491a805ebce028c407ccd6
    epyc-root:docs/governance/rulings/RULING-20270102-004.md: 7df5fe0a6adbce0a402eada23ea02de8e45327a3
    epyc-orchestrator:src/fleet.py: e08d04b0bade666a2bf6c5320c646f33235a3bf8
    epyc-orchestrator:src/runtime_env_flags.py: 2945f030461d25218b8a94a89d2d3ef8faed2019
---
