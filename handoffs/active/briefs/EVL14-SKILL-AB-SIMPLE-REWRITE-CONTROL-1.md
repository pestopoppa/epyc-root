---
schema: epyc.brief.v1
id: EVL14-SKILL-AB-SIMPLE-REWRITE-CONTROL-1
box_text_sha: t:091a67544930511d
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-root:research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md
approach: 'Encode a mandatory 4-arm comparison contract (no-skill, original, simple-rewrite, optimizer) with held-out item
  checks and token-cost accounting into the EVL-14 skill-benchmark validator and add unit tests.

  '
acceptance: Paired baseline contract + unit test PASS.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: d10932b24723d3a46d839e7c69e284103b534d2e
    epyc-root:research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md: 275e9e5e234e9c96d9c8dda4abf01090f40a5de3
---
