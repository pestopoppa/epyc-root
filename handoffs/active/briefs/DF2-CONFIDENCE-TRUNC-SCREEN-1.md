---
schema: epyc.brief.v1
id: DF2-CONFIDENCE-TRUNC-SCREEN-1
box_text_sha: t:e4da6bd550d605d1
author: intake
written: '2026-12-13'
accepted: owner
where:
- epyc-llama:src/models/dflash.cpp
approach: 'Log per-slot draft token probability scores over a frozen prompt split, fit a dynamic stop cutoff offline, and
  test greedy bit-identity plus step latency against static draft depth.

  '
acceptance: Held-out calibration + paired ABBA receipt compares dynamic confidence truncation vs fixed DFlash2 block size
  on Qwen4-35B-A3B with GO (>=2% tok/s, bit-exact greedy) or DROP.
non_goals: []
tier: local
grounded:
  at: '2026-12-13'
  blobs:
    epyc-llama:src/models/dflash.cpp: 9ccd56482bbb02cc9334294e252b4cc2b121c219
---
