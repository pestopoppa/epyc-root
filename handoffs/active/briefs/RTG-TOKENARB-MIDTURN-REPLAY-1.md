---
schema: epyc.brief.v1
id: RTG-TOKENARB-MIDTURN-REPLAY-1
box_text_sha: t:43a01eb34c0de008
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md
approach: '1) Implement an offline Token Arbitrage replay overlay over streamed n_probs=20 log-probabilities in epyc-orchestrator:
  track rolling 64-token mean entropy (nats) and trigger frontier cancellation whenever entropy drops below theta in {0.02,
  0.05, 0.2}.

  2) Simulate dispatching k=3 parallel small-model continuations across disjoint MI210/EPYC servers, committing the first
  REPL-parser-valid completion without a judge while enforcing GenerationMonitor loop guards and frontier fallback on non-termination.

  3) Verify entropy trigger math, parser-validity commit rules, and fallback safety via targeted pytest and ruff, filing simulated
  token and latency savings receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rtg_tokenarb_midturn_replay.py
new_tests:
- tests/unit/test_rtg_tokenarb_midturn_replay.py
non_goals:
- Zero-CU offline trace replay only; do not alter live streaming routing before replay validates savings.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 86cc4d29947850c720b459f0b275d87458085bef
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_routing_arb_rasc_stitch.md: 8de56c69ab0879953f2b3c8ff5f6fd881215ee0f
---
