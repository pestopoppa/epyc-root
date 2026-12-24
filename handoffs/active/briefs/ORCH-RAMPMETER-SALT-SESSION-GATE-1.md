---
schema: epyc.brief.v1
id: ORCH-RAMPMETER-SALT-SESSION-GATE-1
box_text_sha: t:bb71e558659b294c
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-orchestrator:src/scheduling/kv_pool_admission.py@c7e062aff
- epyc-orchestrator:src/inference/barter_slot_valuation.py@c7e062aff
- epyc-orchestrator:src/routing/gpu_concurrency_admission.py@c7e062aff
- epyc-root:research/deep-dives/intake-20261224-dec24/w0d.md
approach: '1) Wrap the existing pool admission class with an opt-in multi-turn session gate that estimates active cache footprint
  across tool-execution stalls using existing latency histograms. 2) Build a deterministic discrete-event trace replayer over
  archived burst logs comparing three anti-collapse policies (expected-KV budgeting, early turn-one HTTP 429 shedding with
  Gaussian safety margins, and weighted shortest processing time scheduling accounting for suspended sessions). 3) Assert
  bounded wait times, zero livelock, and unchanged default production routing via standalone unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rampmeter_salt_tandem_admission.py
new_tests:
- tests/unit/test_rampmeter_salt_tandem_admission.py
non_goals:
- Do not flip live orchestrator admission defaults or disrupt active Wave DK Pareto sweeps.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-orchestrator:src/scheduling/kv_pool_admission.py@c7e062aff: 5d90035b5673e8249c1e2105cdc8393d1d57eb5c
    epyc-orchestrator:src/inference/barter_slot_valuation.py@c7e062aff: edff80cc348fbe4d181db9cec34cb66f6b2b2f96
    epyc-orchestrator:src/routing/gpu_concurrency_admission.py@c7e062aff: 5ee6ffc820a7d49006de2b4d9004c2bdf6bcafac
    epyc-root:research/deep-dives/intake-20261224-dec24/w0d.md: 78fd15c3d948eadb52319d7f9cee3d0306414bb5
---
