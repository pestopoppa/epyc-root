---
schema: epyc.brief.v1
id: AP-BOUTE-COGNIFY-SEARCH-EFFICIENCY-1
box_text_sha: t:ccfd813300d7dcb2
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/autopilot-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_cognify.md
- epyc-orchestrator:scripts/autopilot/species/numeric_swarm.py@55d66a75c
- epyc-orchestrator:scripts/autopilot/species/prompt_forge.py@55d66a75c
- epyc-orchestrator:scripts/autopilot/species/gepa_optimizer.py@55d66a75c
approach: '1) Add a default-off BOute search transform module for numeric_swarm that maps raw routing thresholds onto per-role
  load fractions via empirical score CDFs and applies log(latency) and logit(quality) transforms to multi-objective Optuna/NSGA-II
  targets.

  2) Add a Cognify AdaSeek single-role sensitivity pre-screener that freezes other roles at incumbent/cheapest settings, sweeps
  each role''s ParamSpec bounds on T0, and ranks/prunes low-spread dimensions before launching full search.

  3) Add opt-in in-chunk successive halving (eta in {2, 3}) plus convergence early stopping inside prompt_forge and gepa_optimizer
  candidate batches, verified with deterministic replay unit tests and byte-identical flag-off defaults.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ap_boute_cognify_search_efficiency.py
new_tests:
- tests/unit/test_ap_boute_cognify_search_efficiency.py
non_goals:
- Pure-CPU AutoPilot search utilities only (0 GPU, 0 CU); explicitly exclude Cognify's autonomous LLM code-rewrite cog (D2)
  and BOute cloud GPU rental knapsack (D1).
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/autopilot-program.md: 3df66bdaf04f98f650180c043412ab4c9b8ce627
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_boute_cascade.md: 0a42154694b9cbc7ba2be4c1e6aca48093e35eac
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_cognify.md: 45ff9839443063b7a49acc6bc5373269a6e5bf84
    epyc-orchestrator:scripts/autopilot/species/numeric_swarm.py@55d66a75c: 292c0d8c23f5cbf9fd20a8d255c64bb1fb144a1b
    epyc-orchestrator:scripts/autopilot/species/prompt_forge.py@55d66a75c: 35a712391be36fde8f64cbf3f362b2d1491f5c85
    epyc-orchestrator:scripts/autopilot/species/gepa_optimizer.py@55d66a75c: 4f3bbbcadb4c29cbba5bb75bc80a0c8b2e2460ef
---
