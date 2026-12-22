---
schema: epyc.brief.v1
id: HARNESS-NOCA-CONTAIN-AND-TXN-1
box_text_sha: t:1b4a1ec6784ed48b
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-orchestrator:src/edit_transaction.py
- epyc-orchestrator:src/harness_loop/attempt_ledger.py
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_5_noca_paper.md
approach: 'Implement NOCA, OpenShell, and jillclimb containment/transaction invariants behind default-OFF feature flags in
  epyc-orchestrator with deterministic fault-injection fixtures. Require verifiable observation hashes before completing edit
  transactions, write intent records prior to side-effecting tool execution so crash recovery reconciles uncertain_call_id
  instead of blindly replaying, bind preexec_gate approvals to exact canonicalized argument digests, scope broker credential
  placeholders to endpoints with revocation generations and verify child processes close non-stdio FDs via CLOEXEC, and persist
  spent budgets with SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chains and parent-funded refill grants in D-RI-CONTAIN.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_noca_contain_and_txn.py
new_tests:
- tests/unit/test_noca_contain_and_txn.py
non_goals:
- Do not deploy managed NOCA services (router hardcodes :8090 colliding with live embeddinggemma-2).
- Do not implement desktop stale-state refusal or in-process JS code mode (monitored in M3).
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-orchestrator:src/edit_transaction.py: 58be1ce714e0b8571eaae633368f3801c95333aa
    epyc-orchestrator:src/harness_loop/attempt_ledger.py: f4a644d8435268b05c785cd145acf85331038b09
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_5_noca_paper.md: add9de5de8ec8c022ef2d43c692ce1ae390a075e
---
