---
schema: epyc.brief.v1
id: SPEC-CACHE-IDENTITY-AND-PARITY-CORPUS-1
box_text_sha: t:ed41da920705fb7e
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/benchmark-suites.md
approach: 'Add offline regression fixtures checking cached quantized-activation source identity AND batch length jointly (dim-1024
  vs dim-2048 per llm.asm#316) plus PLE/MTP boundary checks comparing batch-1 vs verify logits/state, prefill chunks, and
  fresh-process long-context repeats.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_spec_cache_identity_parity.py
new_tests:
- tests/test_spec_cache_identity_parity.py
non_goals:
- Do not require live GPU inference for offline corpus execution.
tier: local
grounded:
  at: '2026-12-16'
  blobs:
    epyc-root:handoffs/active/benchmark-suites.md: 9bd0053bf61fc083b35dcc6ca1f8bdbbb8a8324c
quality_override: intake-stage4-new-box-brief
---
