---
schema: epyc.brief.v1
id: AKX-PRIMITIVE-CATALOG-CONTRACTS-1
box_text_sha: t:ea7768b62eac5a3e
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-root:docs/guides
- epyc-root:scripts/autokernel
approach: 'Step 1: Audit existing verified gfx90a MFMA/LDS and Zen 5 AVX-512 snippets across our repos to catalog inputs,
  legal shapes, emitted ISA, FTZ assumptions, and waitcnt contracts. Step 2: Encode each entry using an eight-field JSON/YAML
  contract schema paired with an event-tagged JSONL receipt validator, three-state (stub/bad/good) calibration fixtures, and
  an optional k=10 batched Freivalds checker complementing strict bit-exact gates.

  '
acceptance: Provenance-keyed gfx90a + AVX-512 primitive catalogue + JSONL contract validator schema + unit tests (including
  stub/bad/good calibration triple) pass offline with zero op-ak-hold violation.
new_tests:
- Offline pytest verifying eight-field schema validation, JSONL trace parsing, and stub/bad/good calibration detection.
non_goals:
- Never activate autonomous AutoKernel search loops (op-ak-hold stays intact) and never cite intake-3936[1] or unverified
  Blackwell claims.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-root:docs/guides: tree:247488a10b4deae1b5d6e735fd1b8a33471e1f50
    epyc-root:scripts/autokernel: tree:926ada9d4c0c67729f2b17cae695410530bccbe0
---
