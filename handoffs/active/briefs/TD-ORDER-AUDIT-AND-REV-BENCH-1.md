---
schema: epyc.brief.v1
id: TD-ORDER-AUDIT-AND-REV-BENCH-1
box_text_sha: t:a2f80f5d7af4d889
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-orchestrator:src/typed_decisions/native.py
- epyc-orchestrator:src/typed_decisions/sidecar_profiles.py
approach: 'Run offline CPU order-permutation, identical-repeat, large-K multi-step, and IIA irrelevant/injected-option probes
  against our live decision sidecar profiles and Rev-gen1-mini, adding conv/recurrent-zero negative controls from qwen-rlcd.

  '
acceptance: CPU audit receipt reports exact flip, AA-repeat, multi-step, and IIA steering metrics on frozen TD-16/TD-17 suites
  with 0 MiB GPU impact and actionable debiasing verdict.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-orchestrator:src/typed_decisions/native.py: 3a04a743e42388efaedb37be95a8243bce8f8165
    epyc-orchestrator:src/typed_decisions/sidecar_profiles.py: 3c25a1f23d7ca6926b7eebec7fb9e38522df3102
---
