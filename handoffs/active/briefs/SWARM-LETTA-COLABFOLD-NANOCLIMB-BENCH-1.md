---
schema: epyc.brief.v1
id: SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1
box_text_sha: t:a5a20f2ba1e6b98d
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_letta_swarms.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_letta_swarm_lit.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w1_letta_swarm_repos.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w2_swarm_internals.md
approach: '1) Assemble a self-contained CLI driver in our orchestration repo layered atop our existing session bus and forum
  lineage primitives, adding threaded replies, direct messages, per-participant read offsets, blocking idle waits, contact-and-poster
  access policies, TOML topology definitions, mention-gated wakeups, and out-of-band pause/cancel hooks.

  2) Wire a unified token-cost ledger and telemetry collector supporting two matched-budget experimental tracks: multi-server
  throughput orchestration comparing hierarchical delegation, scripted pipelines, and capped peer-to-peer messaging; and difficult-problem
  escalation pitting mixed-family integrators plus shared failure logs against clean-context restarts and best-of-k solo controls.

  3) Exercise message delivery, policy enforcement, read-cursor persistence, cost accounting, and full mock-worker dry runs
  through automated unit tests so the operator can trigger live local trials with one command.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_swarm_letta_colabfold_nanoclimb_bench.py
new_tests:
- tests/unit/test_swarm_letta_colabfold_nanoclimb_bench.py
non_goals:
- Pure-CPU standalone harness build + offline dry-run only; do not auto-launch live production swarms without operator start.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/harness-program.md: b0b0ec42a114d98c71e6c3bd36df529ea23640f1
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_letta_swarms.md: 75b8d670072372629eb77ef149ab4da984608b88
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_letta_swarm_lit.md: 87804f62179e9f60a38647f0fdb187d4a221bd71
    epyc-root:research/deep-dives/intake-20261231-dec31/w1_letta_swarm_repos.md: 3c4ff13c26e1692576636ab4bb325cf6aba8764d
    epyc-root:research/deep-dives/intake-20261231-dec31/w2_swarm_internals.md: f53e5d90ee655c111d66a07e25f17511b9a87e27
---
