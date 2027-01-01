---
schema: epyc.brief.v1
id: GOV-INTAKE-FETCH-GH-API-AND-CODEX-SLUGS-1
box_text_sha: t:c9a3616b40dad01e
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:research/deep-dives/intake-20270101-jan01/stage3-plan.md
approach: '1) Inspect GitHub URL routing inside the research-intake fetcher and add dedicated gh-api handlers for release
  tags, commits, issues, and directory trees writing mode-0600 raw anchors and canonical text sidecars instead of falling
  back to repository README files.

  2) Update the Stage-2 quality gate model allowlist to recognize current active Codex slugs (gpt-6.2-sol and gpt-6.3-astra)
  alongside existing opus and gpt-6.1-sol entries.

  3) Add mocked offline regression unit tests covering all four GitHub URL shapes and dispatch-model validation, passing pytest
  and ruff cleanly.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short .claude/skills/research-intake/scripts/tests/test_fetch_gh_api_and_codex_slugs.py
new_tests:
- .claude/skills/research-intake/scripts/tests/test_fetch_gh_api_and_codex_slugs.py
non_goals:
- Pure-CPU zero-CU intake tooling fix only; preserve backward compatibility for existing anchor formats.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 4e443c0d3dd46ce120e83c2f8a1bc0f4d940e61a
    epyc-root:research/deep-dives/intake-20270101-jan01/stage3-plan.md: 7ce52adbf55f5fd2ee8c6985126730e8a27b91f6
---
