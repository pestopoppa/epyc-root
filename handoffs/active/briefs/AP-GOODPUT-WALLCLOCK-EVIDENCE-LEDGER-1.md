---
schema: epyc.brief.v1
id: AP-GOODPUT-WALLCLOCK-EVIDENCE-LEDGER-1
box_text_sha: t:e8f21cb2b77e3b9a
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:src/autopilot_core/measurement_guards.py@9e51af06e
- epyc-orchestrator:src/autopilot_core/task_rate.py@9e51af06e
- epyc-orchestrator:scripts/benchmark/harness_failure_code_tagger.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0f.md
approach: '1) Build an observe-only offline journal analyzer joining src/autopilot_core/measurement_guards.py dispositions
  and task_rate.replay_archive intervals against recorded crash/recovery timestamps to compute wall-clock availability and
  productive goodput separately from conditional quality scores. 2) Extend harness_failure_code_tagger.py receipt construction
  with a per-trial score/meter/trajectory completeness matrix bound to content SHA-256, byte size, and validator version,
  adding finite regression fixtures for missing, empty, partial, recoverable, hash-mismatch, and identity-mismatch trial artifacts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_autopilot_goodput_evidence_ledger.py
new_tests:
- tests/unit/test_autopilot_goodput_evidence_ledger.py
non_goals:
- Do not alter live AutoPilot scoring objectives, auto-restart policies, or active Wave trials.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:src/autopilot_core/measurement_guards.py@9e51af06e: f9761f50786c800c789f974c77cc1664a3d8294d
    epyc-orchestrator:src/autopilot_core/task_rate.py@9e51af06e: a2632d85739749f30da209f488c8e1c7fe4203a5
    epyc-orchestrator:scripts/benchmark/harness_failure_code_tagger.py@9e51af06e: 133ac551b90ce71d8c40d9bff004f6735aaa6e93
    epyc-root:research/deep-dives/intake-20261223-dec23/w0f.md: e3478e70cbcf015baf7627b220be42114f258159
---
