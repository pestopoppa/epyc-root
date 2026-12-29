---
schema: epyc.brief.v1
id: RTG-ARAGOG-ABLATION-AND-ACCURACY-SET-1
box_text_sha: t:0eed9ab2ac09c36d
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_sherlock_aragog.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w0_inframind_dyserve.md
- epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c
- epyc-orchestrator:src/routing/cache_affinity.py@55d66a75c
approach: '1) Implement a default-off Aragog two-step selector in src/routing/decoupled_utility.py that filters roles into
  a hard accuracy-equivalence set within delta of the highest predicted success probability and selects the lowest expected
  TD-33 /slots latency with deadline-EMA fallback to the strongest role.

  2) Build a deterministic offline WAL replay comparator evaluating all five load-aware arms (HW-Router intake-1797 static-latency
  prior, join-shortest-queue, per-workflow fixed, per-input FLOPs, arrival-time Per-input+, and per-call Per-input++) under
  at least two synthetic contention regimes.

  3) Add a multi-call role-ladder upgrade monotonicity audit script measuring how often upgrading a single call lowers final
  workflow score, emitting a machine-readable JSON verdict applying the predeclared <=5% violation and <=1 pp static-prior
  stop rules.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_aragog_ablation_and_monotonicity.py
new_tests:
- tests/unit/test_aragog_ablation_and_monotonicity.py
non_goals:
- Pure-CPU offline WAL replay only (0 GPU, 0 CU); freeze per-call adaptation if within 1 pp of static-latency prior.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 933e386303cf6f0f0e76752738cc1966777ca10e
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_sherlock_aragog.md: 8279fb13532910df301b24fe64137108ba2414a9
    epyc-root:research/deep-dives/intake-20261229-arch-review/w0_inframind_dyserve.md: 46b2641f242b7f683cf1283ef44920c07dc5b1b1
    epyc-orchestrator:src/routing/decoupled_utility.py@55d66a75c: 64cef37718cc5e223b2992b57eb485d6f88d1cb7
    epyc-orchestrator:src/routing/cache_affinity.py@55d66a75c: 8459eff073c9a923689ed567c69fa0ef4920eaa8
---
