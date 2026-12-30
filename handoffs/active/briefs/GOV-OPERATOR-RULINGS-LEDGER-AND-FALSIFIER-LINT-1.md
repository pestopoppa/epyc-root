---
schema: epyc.brief.v1
id: GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1
box_text_sha: t:8ec717382617021a
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_hindsight_rulings.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md
approach: '1) Add a Git-backed verbatim operator rulings ledger schema and verifier in epyc-root (MIT gbasin/rulings format:
  verbatim text, question, options_shown, source_pointer, status, supersedes, adding-commit integrity check) and extend scripts/handoffs/task_lint.py
  so resolved [operator-decision] boxes reference an immutable ruling.

  2) Add an optional cheapest-falsifier pre-experiment ranking checklist field (Han Xiao steering rubric) for Stage-3/AutoPilot
  screening without creating a redundant promotion ladder.

  3) Fix scripts/vidya/html_sidecar.py so substantive static project pages whose optional interactive-figure fallback mentions
  JavaScript (verified against retained intake-5123 HTML) are not misclassified as challenge_wrapper, and add regression tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short scripts/handoffs/tests/test_rulings_ledger_lint.py scripts/vidya/tests/test_html_sidecar_static_pages.py
new_tests:
- scripts/handoffs/tests/test_rulings_ledger_lint.py
- scripts/vidya/tests/test_html_sidecar_static_pages.py
non_goals:
- Do not rewrite historical closed handoffs retroactively; enforce rulings linkage on new resolutions and lint diffs cleanly.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: 6bc881f0778f2d766788ae99218f50070d1ff437
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_hindsight_rulings.md: 246e99bcd0faa473e666150bb66983aaf3cf2c99
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rsigalaxy_inlines.md: 72415fcc5d1c56d31eea52db38062761f507e4cb
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md: 5935370ba7945ba190d0a99cf3e97ff53b98a616
---
