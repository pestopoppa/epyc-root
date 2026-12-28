---
schema: epyc.brief.v1
id: SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1
box_text_sha: t:7b08c3116e5af769
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_swarms_paradigm.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_dair_swarms_rhe.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_swarms_context_repos.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_ttc_mem_evals.md
- epyc-orchestrator:src/proactive_delegation/delegator.py@de44ed29b
approach: '1) Write an offline journal-replay script computing accepted breakthrough yield versus iteration count across at
  least three historical campaign logs to quantify lineage lock-in.

  2) Add default-OFF delegation ownership guards enforcing single-writer board claims, commit-pinned completion votes that
  reset on every new integration, and blind peer-verification receipts that reject self-signed builder approvals.

  3) Extend delegation budget accounting and evaluation specs with weighted-token totals (1.0 output, 0.25 uncached input,
  0.02 cached input) alongside mandatory restarted-single-agent and best-of-k solo control rows.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_swarm_relay_dov_controls.py
new_tests:
- tests/unit/test_swarm_relay_dov_controls.py
non_goals:
- Do not enable DOV delegation flags by default or modify active production AutoPilot trials.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 9bc83ff54a4a7b396e640c601724277044aec114
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_swarms_paradigm.md: 252e2f7bb973488754a0556548e0b816e758a893
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_dair_swarms_rhe.md: d6113c54ecbd76501e7350bc033f840d4d406986
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_swarms_context_repos.md: 1ae73c3b8108f8fa15637b07dadd8797d6f056a3
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_ttc_mem_evals.md: 2ba877b14c9eab37a4ede39b2e5c757fb7daff79
    epyc-orchestrator:src/proactive_delegation/delegator.py@de44ed29b: 65cb40373a8abbc7bb7df3b2dc42e1f31d448a0c
---
