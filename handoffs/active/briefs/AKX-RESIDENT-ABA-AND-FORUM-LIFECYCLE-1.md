---
schema: epyc.brief.v1
id: AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1
box_text_sha: t:5cbbd63a47d959ea
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_a.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_b.md
approach: '1) Implement an ordered A-B-A cold/resident/batch replay harness contract in epyc-inference-research exercising
  typed device baselines, explicit seed precedence, failed-middle-job isolation, shape-change recapture, and tight-memory
  checks.

  2) Extend campaign forum event schemas with typed proposed/claimed/measured/retracted lifecycle transitions preserving authenticated
  producer identity separately from recipient hints.

  3) Add non-mutating old-tail drain and ambiguous-send reconciliation replay tests so interrupted forum deliveries never
  corrupt read state, verified via targeted pytest and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_akx_resident_aba_forum_lifecycle.py
new_tests:
- tests/test_akx_resident_aba_forum_lifecycle.py
non_goals:
- Pure-CPU harness/contract tests only; zero live GPU kernel execution.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: c4feff8c5aa01c70a53b98ae0caba6316beb8fd1
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_a.md: c371ad4f163729dd8fe5d38a5dff84eb35de4809
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_b.md: 5e75a2945d57d1a41a57ef304f32c9d75bc89e78
---
