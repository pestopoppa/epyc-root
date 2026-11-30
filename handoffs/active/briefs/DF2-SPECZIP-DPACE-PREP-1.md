---
schema: epyc.brief.v1
id: DF2-SPECZIP-DPACE-PREP-1
box_text_sha: t:8deca80ac5f2e8db
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-inference-research:scripts/speculative/dflash2_ft/df2_model.py
- epyc-inference-research:scripts/speculative/dflash2_ft/train_df2.py
- epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md
approach: 'OP-D2 option A is approved: build zero-GPU Qwen4-27B-portable infra now while keeping full DF2 training

  deferred. Wire 15-LOC D-PACE (valid_tokens norm — NOT /bsz — + double-masked cumprod/cumsum), add SpecZip

  16x PCA-RWF cache codec resolving fc.bias=False centering, and port 6 left-padding invariance tests.

  '
acceptance: smoke_test.py passes all 18 existing tests plus D-PACE proportionality, SpecZip 16x round-trip/fold equivalence,
  and 6 left-padding invariance tests on CPU.
non_goals:
- Do not launch 21-30 MI210-h DF2 training (remains deferred under OP-D2 option A / DF2-FT-1).
tier: luna
grounded:
  at: '2026-11-30'
  blobs:
    epyc-inference-research:scripts/speculative/dflash2_ft/df2_model.py: 3370f53b0474523b318b11b540a8aa47f65a4280
    epyc-inference-research:scripts/speculative/dflash2_ft/train_df2.py: e64a2da5aa2c11f8bcdb010250657c3241e8147a
    epyc-root:research/deep-dives/intake-nov30-mega-batch/sweep3-q38fn-dflash2-benice-dloop-dpace.md: ccb8c38423a8a9b309561f7e092a11e4344f582d
---
