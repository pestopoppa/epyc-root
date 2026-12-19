---
schema: epyc.brief.v1
id: LLAMA-PRETOKENIZER-REGEX-UPLIFT-1
box_text_sha: t:e6476e8af9bc15f2
author: intake
written: '2026-12-19'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'Cherry-pick the three upstream PRs as one series onto a v14 worktree, fix the four context conflicts, build with
  GCC 14 -Werror, and diff token IDs against the incumbent tokenizer over fixed corpora.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_pretokenizer_regex_parity.py
new_tests:
- tests/test_pretokenizer_regex_parity.py
non_goals:
- Do not promote v14 to production.
tier: local
grounded:
  at: '2026-12-19'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 8f2e8257390ea937ee72e964882274701df0eead
---
