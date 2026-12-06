---
schema: epyc.brief.v1
id: CPU-LOGIT-HASH-DETERMINISM-PROBE-1
box_text_sha: t:d0114de1bf48c6ae
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
- epyc-inference-research:scripts/benchmark/
approach: 'Use llama-server or llama-cli logits dumps on one CPU quarter slice; hash full rows; stop on the first mismatch
  family (confirms) or all-match at kv>=512 (overturns the code-read finding).

  '
acceptance: 'A probe JSON reports matched/total row hashes per relation and nth with INVALID witnesses counted, top1-top2
  margins at mismatches, and a verdict on whether split-KV makes bytes nth-dependent at kv>=512; the Q8_0 vec_dot variant
  test passes or names the diverging variant. Stop rule: stop-on-answer at the first mismatch family (confirms thread-count
  dependence) or at all-match with kv>=512 (overturns the code reading); stop-on-futility if logits rows cannot be dumped
  without changing the measured path.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 356bc5d941d0644cc7dac999ca041e523a929ff8
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
