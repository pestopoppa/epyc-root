---
schema: epyc.brief.v1
id: RTG-INFRAMIND-DYSERVE-REGIME-GUARDS-1
box_text_sha: t:50f916f2e19b4e6b
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_inframind_dyserve.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
- epyc-orchestrator:src/backends/context_limits.py@55d66a75c
- epyc-orchestrator:src/llm_primitives/primitives.py@55d66a75c
approach: '1) Feed KV-cell occupancy ratios parsed by parse_kv_cell_metrics (kv_cells_used/kv_cells_size) into _tier_utils
  and LoadRegimeClassifier alongside /slots processing counts so KV-pool pressure triggers hot-tier regimes before slot exhaustion.

  2) Wire remaining-deadline budget pressure b_k derived from get_request_deadline_s() and an optional clipped dual-ascent
  lambda controller on realized WAL cost into compute_expected_utility behind the existing default-off feature flag.

  3) Add Dyserve-style minimum dwell time, estimated quality-drop tolerance, dominant-model annotations, and undispatched-only
  switch guards to LoadRegimeClassifier, verifying byte-identical flag-off behavior and zero live HTTP under pytest and check_runtime_wiring.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_decoupled_utility.py
new_tests:
- tests/unit/test_decoupled_utility.py
non_goals:
- Default-off behind ORCHESTRATOR_FEATURE_DECOUPLED_COST_UTILITY=0; zero live HTTP calls or production routing flips.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_inframind_dyserve.md: 46b2641f242b7f683cf1283ef44920c07dc5b1b1
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
    epyc-orchestrator:src/backends/context_limits.py@55d66a75c: 04c272b5cbc1462ea0a42155e3cbd448258df9e5
    epyc-orchestrator:src/llm_primitives/primitives.py@55d66a75c: 1cc43ba79f87207dff7a73f377cee3e811cd4f38
---
