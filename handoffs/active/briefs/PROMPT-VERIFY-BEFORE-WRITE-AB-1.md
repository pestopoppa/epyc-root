---
schema: epyc.brief.v1
id: PROMPT-VERIFY-BEFORE-WRITE-AB-1
box_text_sha: t:f9c11e0ccd53ccf6
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/context-and-token-economy.md
approach: 'Evaluate Verify Before Write vs concise don''t overthink vs baseline as prompt_cue arms under the three-budget
  rule on Qwen4-35B-A3B (:8070) and DS41F-1214 (:8074), reporting full-denominator accuracy, thinking tokens, wall time, and
  timeout rate.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_prompt_verify_before_write.py
new_tests:
- tests/test_prompt_verify_before_write.py
non_goals:
- Treat intake-4229 solely as a prompt template with zero reliance on unverified inline claims.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/context-and-token-economy.md: 99601ec2f264d6905e7207cceb84adb5b4a2b90a
quality_override: intake-stage4-new-box-brief
---
