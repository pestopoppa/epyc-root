---
schema: epyc.brief.v1
id: HARNESS-REPL-TOOL-AND-FINAL-RETRY-1
box_text_sha: t:69639d667612c0bc
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
approach: 'Resolve T1676 exposure and denominator evidence reusing existing in-REPL stubs, CALL, search_tools/describe_tool,
  and REPL-EMB-A7 controls; add a conformance test to the existing FINAL schema path proving invalid FINAL followed by valid
  FINAL retains sentinel objects and does not repeat a counted side-effecting tool.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/unit/test_final_retry_conformance.py
new_tests:
- tests/unit/test_final_retry_conformance.py
non_goals:
- Do not reopen July-closed intake-693 child-schema gap or cite unverified intake-4275 inline numbers.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/harness-program.md: a21e205f2c540c04ed814c06e7d716e38124b443
quality_override: intake-stage4-new-box-brief
---
