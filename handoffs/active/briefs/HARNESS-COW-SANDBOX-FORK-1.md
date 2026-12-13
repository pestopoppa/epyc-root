---
schema: epyc.brief.v1
id: HARNESS-COW-SANDBOX-FORK-1
box_text_sha: t:4f7c5ec0113d0146
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-orchestrator:src/repl_environment/exec_sandbox.py
approach: 'Build an unprivileged namespace overlay mount helper backed by in-memory file descriptors for parallel patch evaluation,
  checking teardown hygiene, path-escape resistance, and wall-clock setup overhead.

  '
acceptance: Disposable userns+overlayfs+memfd candidate fork prototype passes containment/cleanup pytest suite and files latency/reliability
  comparison vs git worktree / bwrap on Zen 5.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-orchestrator:src/repl_environment/exec_sandbox.py: ccd86f4ffed8ee0332f6e14464a3a5b3ef84d73d
---
