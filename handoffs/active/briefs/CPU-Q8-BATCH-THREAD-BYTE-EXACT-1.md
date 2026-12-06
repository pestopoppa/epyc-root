---
schema: epyc.brief.v1
id: CPU-Q8-BATCH-THREAD-BYTE-EXACT-1
box_text_sha: t:286abe244164daf4
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:tests
approach: 'llm.asm PR 137 gets byte identity by construction: exact int32 block sums and one float step per block in a fixed
  order. The fork uses the same bias trick but its accumulation order across batch width and threads is not recorded. This
  is a test only, about 60 lines, no kernel change. If bytes differ, CPU greedy equivalence for speculative verify cannot
  rely on batch invariance and a fixed-order reduction becomes a candidate. Put it in the same test file as the Q8_0 vec_dot
  variant test of CPU-LOGIT-HASH-DETERMINISM-PROBE-1. The batch-width axis is the new part; the Dec 5 code reading places
  the thread-count dependence in flash-attention split-KV, so the thread axis here is a control.

  '
acceptance: the test runs on one Q8_0 weight shape with fixed synthetic inputs and reports, per configuration pair, zero differing
  bytes or the first differing row and token; the result names whether Q8_0 prefill and verify are batch- and thread-invariant
  byte for byte on the EPYC 9655.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:tests: tree:2efec54f7a17033f5423b56f9d7b44b3a5c6f663
---
