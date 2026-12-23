---
schema: epyc.brief.v1
id: EVAL-TRANSPORT-MUTANT-GATES-1
box_text_sha: t:fadbfd782ae4fc55
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:scripts/benchmark/verifier_soundness_gates.py@9e51af06e
- epyc-orchestrator:tests/unit/test_cs14_token_streaming.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0i.md
approach: '1) Add four typed fault injections into scripts/benchmark/verifier_soundness_gates.py::mutant_non_vacuity_gate
  targeting HTTP/SSE completion invariants: discarding readable reply bytes upon socket send error, truncating the final SSE
  frame, suppressing a terminal end-event exception, and leaking an upstream worker reservation on client cancel. 2) Run baseline-controlled
  workspace comparison asserting every mutant fails on its exact semantic assertion (distinct from import/setup errors) alongside
  positive controls for healthy completion, typed 413 refusal, and partial read timeout.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_transport_mutant_gates.py
new_tests:
- tests/unit/test_transport_mutant_gates.py
non_goals:
- Do not mutate sealed T4-v1.1/T4-v1.2 evaluation datasets or run live inference.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:scripts/benchmark/verifier_soundness_gates.py@9e51af06e: b70402be01a3c783732c456e0a3f111d8d97288e
    epyc-orchestrator:tests/unit/test_cs14_token_streaming.py@9e51af06e: bdaf78c7c0227e469be1c369607c2869c7cc90ea
    epyc-root:research/deep-dives/intake-20261223-dec23/w0i.md: e071c511a517a07a498089df64080400743a7ccc
---
