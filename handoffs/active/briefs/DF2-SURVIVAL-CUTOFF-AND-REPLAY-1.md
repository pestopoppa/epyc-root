---
schema: epyc.brief.v1
id: DF2-SURVIVAL-CUTOFF-AND-REPLAY-1
box_text_sha: t:4a44ba49fc05d1e9
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-llama:common/speculative.cpp
- epyc-llama:src/llama-memory-recurrent.cpp
- epyc-llama:src/models/qwen4exp.cpp
approach: 'Extend common/speculative.cpp:1738 SpecFit stopping to Qwen4 DFlash2 via held-out depth/concurrency survival calibration;
  audit existing rs_replay for chain verify only (keep tree verify on snapshots per :1248); review refreshed SoloSpec LiteTree
  stop/control/seed fixtures.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_df2_survival_cutoff_replay.py
new_tests:
- tests/test_df2_survival_cutoff_replay.py
non_goals:
- Never enable rs_replay on AK-DTREE tree ubatches.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-llama:common/speculative.cpp: dd6fadab0c4f62d7b2fa8c52864cd47cbd825fc7
    epyc-llama:src/llama-memory-recurrent.cpp: 32cfc79431340f17143410adc608c218cbc6a3bf
    epyc-llama:src/models/qwen4exp.cpp: 501fc2aa34c72f3f83449d5ecad5ec057164608a
quality_override: intake-stage4-new-box-brief
---
