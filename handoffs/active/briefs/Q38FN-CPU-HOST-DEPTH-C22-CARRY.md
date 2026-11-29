---
schema: epyc.brief.v1
id: Q38FN-CPU-HOST-DEPTH-C22-CARRY
box_text_sha: t:96a60034d798b06e
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-llama:src/llama-kv-cache.cpp@9884e9445bfe42b3d966e61ab486b6509a34ab3a
- epyc-llama:tests/test-kv-prev-tokens.cpp@9884e9445bfe42b3d966e61ab486b6509a34ab3a
- epyc-root:docs/reports/q38fn-host-depth-20261129.md
approach: 'Keep the original C22+N10 image as both baseline and A/A; compare its single-feature successor on the frozen CPU96
  raw-continuation MTP recipe. Full CPU/HIP identity and travelling test precede timing. Carry only after the registered six-round
  lower95 ratio clears1 with identical token IDs, otherwise retain the incumbent. Preserve the separate joint-settings and
  final-image matrix obligations.

  '
acceptance: python3 /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/hostdepth-c22-confirm-r1/check_complete.py
non_goals:
- Do not deploy, change the proposed numerical rule, transfer the C21 gain, or silently replace matrix/quality bindings.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-llama:src/llama-kv-cache.cpp@9884e9445bfe42b3d966e61ab486b6509a34ab3a: 21c56e46eed67f33a7b1b6e6f7cf1b9a3a7a0c6f
    epyc-llama:tests/test-kv-prev-tokens.cpp@9884e9445bfe42b3d966e61ab486b6509a34ab3a: 5ea4d18e4c29ec42eae109c10df65b0e1d7b9606
    epyc-root:docs/reports/q38fn-host-depth-20261129.md: 45467aa8ff24dded688e96f3a5358ee427a48fa3
---
