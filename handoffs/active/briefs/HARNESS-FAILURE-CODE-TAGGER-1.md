---
schema: epyc.brief.v1
id: HARNESS-FAILURE-CODE-TAGGER-1
box_text_sha: t:355f53db42788056
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Build a zero-GPU offline trajectory tagger applying TraceGym failure-code taxonomy (premature success without verification,
  stale edit, loop stall) over saved epyc-orchestrator and UFH-CLIENT-SPIKE-1 traces to rank prescriptive-scaffold fixes.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_harness_failure_code_tagger.py
new_tests:
- tests/test_harness_failure_code_tagger.py
non_goals:
- Keep Qwen4 own-harness RL blocked behind HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp) at 0 Colab G4-h.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/harness-program.md: d48d8a9afc9913c760727391787e96e6eba62c1d
quality_override: intake-stage4-new-box-brief
---
