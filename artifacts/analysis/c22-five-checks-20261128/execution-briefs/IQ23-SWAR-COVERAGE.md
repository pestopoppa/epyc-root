---
schema: epyc.brief.v1
id: IQ23-SWAR-COVERAGE
box_text_sha: t:ce38aa0bfdf9b919
author: owner
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3034.md
- epyc-root:artifacts/operator/ratify_c22_champion_20261126.json
approach: 'Reproduce the proposed byte algebra against frozen C22 codebook bytes and current sign semantics, keeping IQ4,
  IQ1 and unsupported signed ranges separate. Join actual quantized types and executed shapes from retained traces. Exact
  arithmetic alone cannot justify served work without sufficient measured exposure.

  '
acceptance: IQ23-SWAR-COVERAGE.json binds codebooks and enumerated type/sign/code pairs, retains every mismatch and excluded
  zero/minimum-value case, and reports exact applicable trace exposure before any kernel nomination.
non_goals:
- production changes or a qualified speed/default claim from source or discovery evidence
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3034.md: 68b6276dbaa615d96f4d60badaf3fac7426e29ee
    epyc-root:artifacts/operator/ratify_c22_champion_20261126.json: cd69201c9860801c52761d1418646dd4499c8dd0
---
