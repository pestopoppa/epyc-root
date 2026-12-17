---
schema: epyc.brief.v1
id: DF2-COMPACT-VOCAB-SUBHEAD-1
box_text_sha: t:94121737a30551d3
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-llama:src/models/dflash.cpp
- epyc-llama:src/llama-mtp-vocab.cpp
approach: 'Prototype a device-resident compact DFlash2 draft-only vocabulary head (19.8% row subset style, Q4/Q8/BF16, no
  MXFP8) with explicit token-ID remapping and full-vocabulary target verification; benchmark code, prose, rare IDs, and multilingual
  separately.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_df2_compact_vocab_subhead.py
new_tests:
- tests/test_df2_compact_vocab_subhead.py
non_goals:
- Never prune target verification logits; do not assume NVFP4/MXFP8 availability.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-llama:src/models/dflash.cpp: 9ccd56482bbb02cc9334294e252b4cc2b121c219
    epyc-llama:src/llama-mtp-vocab.cpp: 1467b11168377122d2a3cbd839171c822a4bb370
quality_override: intake-stage4-new-box-brief
---
