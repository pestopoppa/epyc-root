---
schema: epyc.brief.v1
id: HARNESS-TML-PRE-EXEC-MONITOR-AND-ALDERSON-1
box_text_sha: t:50f8162153888ef4
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/runtime/bwrap_isolation.py@64cabac49
- epyc-orchestrator:src/runtime/pier_allowlist.py@64cabac49
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0s.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w1n.md
approach: '1) Build a deterministic synchronous pre-execution policy interceptor validating every tool invocation against
  task-paired capability and path allowlists before subprocess dispatch (blocking reward-hacking test-tampering and unauthorized
  destructive actions). 2) Port a local offline TML-Honeypot and DestructiveActions test battery modeled on Harbor/Terminal-Bench
  2.0 task fixtures verifying detection rate and zero false positives on legitimate edits. 3) Add a non-blocking async CPU
  shadow security-event observer hook logging structured telemetry beside bwrap/seccomp kernel enforcement.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_tml_pre_exec_monitor_alderson.py
new_tests:
- tests/unit/test_tml_pre_exec_monitor_alderson.py
non_goals:
- Do not replace bwrap/seccomp kernel isolation with ML-only classifiers or mutate live production sandbox defaults without
  feature flags.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/runtime/bwrap_isolation.py@64cabac49: 3d0080c80871b51f459fc66cca92afbb2994489a
    epyc-orchestrator:src/runtime/pier_allowlist.py@64cabac49: 654b483a341340fb8aeb851751e141761d5a7504
    epyc-root:handoffs/active/harness-program.md: 65e49728ce268c23ca495a9574e30718660e1930
    epyc-root:research/deep-dives/intake-20261225-dec25/w0s.md: d58f12877c503dc604105f76abb5404745d17fc7
    epyc-root:research/deep-dives/intake-20261225-dec25/w1n.md: ad26b9eb23220d2237fb09d55b9f2a428c978de4
---
