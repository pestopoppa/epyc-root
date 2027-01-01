---
schema: epyc.brief.v1
id: SWARM-DECLARATIVE-SLEEP-AND-REFEREE-1
box_text_sha: t:7e05b06325fdfb45
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_core.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_envs.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_blog.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md
approach: '1) Extend our newly landed swarm benchmark package with a declarative YAML topology loader enforcing non-escalating
  spawn permissions drawn from parent token budgets, guaranteed request terminal states (answer, error notice, or empty-turn
  receipt), turn-ending sleep-until-mail wakeups, supervising respawn hooks, SQLite audit replay, and a local-model ACP allowlist.

  2) Implement an external hidden-state MCP referee process stamping trusted caller identities outside worker sandboxes, paired
  with a fail-closed Linux bubblewrap capability check refusing unsandboxed runs when required.

  3) Add author-blinded peer review with randomized team aliases requiring rule-and-line citations plus sent-versus-received
  message latency forensics, verified through deterministic mock-worker tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_swarm_declarative_sleep_referee.py
new_tests:
- tests/unit/test_swarm_declarative_sleep_referee.py
non_goals:
- Pure-CPU zero-CU harness upgrade + dry-run tests only; do not auto-launch live production swarms.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/harness-program.md: 93bc12aa010940d2b3571e8090b100e69a9d8f48
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_core.md: 7d0bebdb9233347a6b1499b9b5849da1dd1b630f
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_envs.md: ddbea72a31c80afc47b51ca19ddd478c923f425c
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_blog.md: 68738860d51d2d5889e023145290891cc378a08a
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md: 1e2ac9c97c491548c314dd8c0849f8843991c083
---
