---
schema: epyc.brief.v1
id: KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1
box_text_sha: t:727b187c84e514ed
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_grammar_batch.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_runtime.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md
approach: '1) Port physical stream-head rollback across unified and hybrid KV cache layouts and replay uneven multi-slot retirement
  schedules with row-list batching extended to quantized KV dtypes.

  2) Repair the upstream empty failure branch in grammar mask application so invalid states fail closed instead of dereferencing
  uninitialized buffers.

  3) Wire server-side Anthropic thinking-disabled normalization and strict HTTP-400 effort rejection with end-to-end integration
  tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_streamhead_rollback_rowlist.py
new_tests:
- tests/test_kv_streamhead_rollback_rowlist.py
non_goals:
- Do not promote over frozen production binaries until full rollback and grammar tests pass.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 84a89f0f881d1f3a723c4d1508143d79ce2b8a5c
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_llama_grammar_batch.md: 9a8993c5b3179ac1b3bc1b1fc4b1936725acc649
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_llama_runtime.md: ad6c2ba92d6f7a3a4faefafd058d139642753ed0
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_runtime_audit.md: 875d958d31c13c205f917f27993cb7b38c0a4048
---
