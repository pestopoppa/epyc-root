---
schema: epyc.brief.v1
id: RTG-KAIROS-PRIORITY-AND-TIMESLOT-KV-1
box_text_sha: t:21b719b5ab335e14
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261229-arch-review/w1_kairos_r2router.md
- epyc-orchestrator:src/scheduling/session_admission_gate.py@55d66a75c
- epyc-orchestrator:src/routing/gpu_concurrency_admission.py@55d66a75c
approach: '1) Extend SessionAdmissionGate''s deterministic burst-replay harness with two Kairos app-level remaining-latency
  priority policies — Wasserstein distance + 1D MDS anchored at zero and mean-remaining SRPT — parameterized from historical
  WAL role-duration distributions.

  2) Add an optional 0.5-second discrete time-slot KV-growth projection (prompt + decode_tps * t through role modal latency)
  inside GpuConcurrencyAdmissionController behind a default-off feature flag.

  3) Replay frozen multi-agent WAL bursts comparing none, rampmeter, salt, tandem, SRPT, and Wasserstein-MDS on p50/p95 workflow
  latency and KV eviction counts, emitting a receipt governed by the >=10% p95 reduction and zero-eviction-regression rule.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_kairos_priority_timeslot_kv.py
new_tests:
- tests/unit/test_kairos_priority_timeslot_kv.py
non_goals:
- Pure-CPU offline replay and default-off admission logic only (0 GPU, 0 CU); no live scheduler activation.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 9cc17b8140d2efe4b5b2bea3b4d276e1808b0503
    epyc-root:research/deep-dives/intake-20261229-arch-review/w1_kairos_r2router.md: 125c40c636a9cc7a93254b9755cd74a8542d83c5
    epyc-orchestrator:src/scheduling/session_admission_gate.py@55d66a75c: 142b87c8f770ed31b091312709f1c69777477804
    epyc-orchestrator:src/routing/gpu_concurrency_admission.py@55d66a75c: 5ee6ffc820a7d49006de2b4d9004c2bdf6bcafac
---
