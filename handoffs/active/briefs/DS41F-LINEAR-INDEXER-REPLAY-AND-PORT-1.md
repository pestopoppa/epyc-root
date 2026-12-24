---
schema: epyc.brief.v1
id: DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1
box_text_sha: t:6cf2c02e0e40c798
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu@b50185a54
- epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54
- epyc-root:research/deep-dives/intake-20261224-dec24/w0k.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1q.md
approach: '1) Instrument long-prompt ingestion runs across four context lengths (16K through 128K tokens) with stage timers
  separating sparse-index scoring, top-k extraction, and row gathering; abort kernel work if combined share stays under 10%.
  2) Build an offline Python trace evaluator on saved attention tensors measuring top-k recall and retained probability mass
  across three training-free folding/proxy schemes over candidate shortlist sizes. 3) When offline accuracy holds, implement
  a prototype SIMD and wave64 matrix-multiply folding path, sweeping sequence length to pin the exact break-even threshold.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ds41f_linear_indexer_replay.py
new_tests:
- tests/test_ds41f_linear_indexer_replay.py
non_goals:
- Do not write HIP/CPU kernel code if the prefill Amdahl share is <10% or offline recall fails quality gates.
tier: terra
grounded:
  at: '2026-12-24'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/lightning-indexer.cu@b50185a54: e405067ce812cbe3e61f506290515cb25089e79e
    epyc-llama:ggml/src/ggml-cpu/ops.cpp@b50185a54: 631d90d0f31a5634d92eaa61e90e3f05ac53e6a0
    epyc-root:research/deep-dives/intake-20261224-dec24/w0k.md: 0793b1b21ae4ce8eb99633c9811e9f0d56f311ba
    epyc-root:research/deep-dives/intake-20261224-dec24/w1q.md: 3a514e9335b124b5fe20fc82108a05e541ebdb3a
---
