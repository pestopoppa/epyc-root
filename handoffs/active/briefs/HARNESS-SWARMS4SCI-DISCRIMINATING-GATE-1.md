---
schema: epyc.brief.v1
id: HARNESS-SWARMS4SCI-DISCRIMINATING-GATE-1
box_text_sha: t:b768521ac4a6746f
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-orchestrator:src/proactive_delegation/worker_msg_evidence_audit.py@64cabac49
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0p.md
approach: '1) Define a typed PeerVerificationReceipt contract requiring a discriminating test command/result and SHA-256 digest
  of the inspected candidate artifact distinct from JSON-schema parsing status. 2) Wire an opt-in verification gate into proactive
  delegation merge/adoption paths so unbacked peer assertions are flagged as hypotheses rather than ground truth. 3) Add synthetic
  n=4 and n=8 swarm error-cascade unit tests confirming blind peer-claim propagation is blocked.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_swarms4sci_discriminating_gate.py
new_tests:
- tests/unit/test_swarms4sci_discriminating_gate.py
non_goals:
- Do not change live single-agent routing behavior when multi-agent delegation is inactive.
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-orchestrator:src/proactive_delegation/worker_msg_evidence_audit.py@64cabac49: 9b6e484b6790bb0bd58c0b248b354ec5561761ee
    epyc-root:handoffs/active/routing-program.md: 585de87092f7256e55d1d05ecd42747b936b660c
    epyc-root:research/deep-dives/intake-20261225-dec25/w0p.md: 4befc96f13dd5009cba1336db60e5baf918e7dfb
---
