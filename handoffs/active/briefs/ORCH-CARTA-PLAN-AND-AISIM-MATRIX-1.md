---
schema: epyc.brief.v1
id: ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1
box_text_sha: t:5a7c0fac714727f0
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-orchestrator:src/graph/compaction.py@c7e062aff
- epyc-orchestrator:src/graph/compaction_telemetry.py@c7e062aff
- epyc-root:research/deep-dives/intake-20261224-dec24/w1g.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w2b.md
approach: '1) Define a structured opt-in staging descriptor inside the graph compaction module tracking edited span offsets,
  history revision IDs, digest acknowledgements, and estimated re-fetch costs for dropped tool outputs. 2) Implement a standalone
  schema validator classifying every model/runtime/hardware cell explicitly as verified, missing data, or unrepresentable
  so unsupported combinations fail closed rather than extrapolating silently. 3) Seed the matrix with measured host and GPU
  probes and add focused pytest suites covering both subsystems.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_carta_plan_and_aisim_matrix.py
new_tests:
- tests/unit/test_carta_plan_and_aisim_matrix.py
non_goals:
- Do not train CARTA's 9B CUDA reproduction model (dormant in M2) or alter default live compaction behavior.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-orchestrator:src/graph/compaction.py@c7e062aff: fec3afc982a4305949cb9967ffb46189b5ace0c1
    epyc-orchestrator:src/graph/compaction_telemetry.py@c7e062aff: cbae3fdbac64a51d5bcc1921b8e8d1586f30a71c
    epyc-root:research/deep-dives/intake-20261224-dec24/w1g.md: baea4df251be1703a7837fc4a9663231d7cb1ab1
    epyc-root:research/deep-dives/intake-20261224-dec24/w2b.md: 314af09763dde2cb43a6a8cb933b8fff27168098
---
