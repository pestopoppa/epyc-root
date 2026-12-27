---
schema: epyc.brief.v1
id: TD-DM-SINGLE-FACT-SENSITIVITY-1
box_text_sha: t:7d6857117a8170fc
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md
- epyc-inference-research:scripts/analysis/td_order_audit_20261215.py@2b93743f1
- epyc-orchestrator:src/typed_decisions/transition_gates.py@f12eeb646
- epyc-orchestrator:src/routing/uncertainty_escalation.py@f12eeb646
approach: '1) Generate a versioned, checksum-pinned catalog of at least one hundred matched input pairs per routing gate plus
  the abstention threshold, isolating one causal signal flip per test pair alongside an inert-field control arm.

  2) Implement an offline evaluator computing directional decision-change rates, probability shifts, and Wilson binomial confidence
  intervals across every gate, verified with deterministic mock-scorer unit tests.

  3) Add an optional read-only HTTP client probing the local shadow decision-model server on CPU with zero GPU writes to record
  per-gate flip metrics and apply the >=0.90 pass versus <0.70 monitor gates.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_td_dm_single_fact_sensitivity.py
new_tests:
- tests/test_td_dm_single_fact_sensitivity.py
non_goals:
- Do not perform GPU writes, retrain DM-LoRA weights, or activate M4 hard-negative oversampling unless measured live flip
  rate drops below 0.70 on any edge.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 71ba30d631afc2ee5e6b41806addba0e854cfbc5
    epyc-root:research/deep-dives/intake-20261227-innoloop/k0_innoloop.md: 8f91e4c8a25ad1eeb75c6ffb456f18833b55ff54
    epyc-inference-research:scripts/analysis/td_order_audit_20261215.py@2b93743f1: 2afa3dc3009fe6fb3b21298778487a9bae1b5853
    epyc-orchestrator:src/typed_decisions/transition_gates.py@f12eeb646: 20d6a06de7581a014fb0914c53e8b91cf0050f95
    epyc-orchestrator:src/routing/uncertainty_escalation.py@f12eeb646: a63745c17d6ed688a2301cd34eb5724450c56acc
---
