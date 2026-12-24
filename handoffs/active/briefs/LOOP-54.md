---
schema: epyc.brief.v1
id: LOOP-54
box_text_sha: 7f8d4e22da715faf
author: backfill
written: '2026-11-20'
accepted: owner
where:
- epyc-root:.github/workflows
- epyc-root:artifacts/operator/staged
approach: 'CI green: F2 owner branches forked before 561e6ae9b still run on every push (owners merge main: codex3-root-lane,
  m4-c3, lb49, lane/codex-refactor-*); F4 stale workflow registrations (66 with no file on main); root tests already green
  from d69e5165d; the operator applies the staged ratification-exemptions-add-20261109.json for the dashboard step. Step:
  list red workflows per branch with gh, message each owner to merge main, delete stale registrations. Done when every main
  is green and no owner branch is red.

  '
acceptance: gh run list --branch main --limit 5 --json conclusion
non_goals:
- no workflow re-enable of the AutoKernel guards (operator click)
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:.github/workflows: tree:1c7e5b8bdc30ff1ca76a79fb278d5e963e030316
    epyc-root:artifacts/operator/staged: tree:caa2692206f59732c2b0e85940fac65e935f8f7a
---
