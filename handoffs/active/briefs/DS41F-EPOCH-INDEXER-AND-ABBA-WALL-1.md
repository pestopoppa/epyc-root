---
schema: epyc.brief.v1
id: DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1
box_text_sha: t:df3da33f98cf61de
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54
- epyc-llama:src/models/deepseek41.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0b.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1c.md
approach: '1) Verify algebraic operation identity before porting O(1) epoch-membership indexer parallelization and confirm
  0 bit-diff logits under ABBA testing. 2) Measure NPS4 routed bytes, expert-union oracle W1/W2/W4/W8 verification ceilings,
  and 1-second decodebench p05 slow-tail endpoints on DeepSeek-V4.1-Flash (48T+MI210 only). 3) Isolate BF16 gate fusion waits
  with CPU/GPU cross-device profiling and wire matched-read + swapped-state negative controls into the MoE surrogate screening
  harness.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_epoch_indexer_wall.py
new_tests:
- tests/test_ds41f_epoch_indexer_wall.py
non_goals:
- Do not run 96T full-box benchmarks while cooling is constrained, and do not bundle BF16 gate fusion with the O(1) indexer
  port.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
    epyc-llama:src/models/deepseek41.cpp@b50185a54: 07b1f1d61f59ba1288b5c0ed990c2690520bbba1
    epyc-root:research/deep-dives/intake-20261224-dec24/w0b.md: 7216945d1658ebc7cef70deb8c58cbcd004391a5
    epyc-root:research/deep-dives/intake-20261224-dec24/w1c.md: 60b76f758cbeed014d80dff85bc2d58baac6509f
---
