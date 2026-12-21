---
schema: epyc.brief.v1
id: SPEC-ZE-TREE-PROTO-1
box_text_sha: t:c4241072148c9e44
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Host-side C++ unit test first: per-(pos,token_id) splitmix64 tape with u strictly in (0,1), exponential-race argmax compared token-for-token against plain exponential-race sampling under identical tapes; only after 0 mismatches run the paired natural-EOS ABBA under TRIDENT gates.'
acceptance: 'ctest --test-dir build -R ''rng-poskey|speculative-tree|zero-entropy'' --output-on-failure'
new_tests:
- 'tests/test-zero-entropy-tree.cpp (llama.cpp)'
non_goals:
- Do not enable ZE by default or implement relaxed MZE.
- Do not alter the v13.1 champion or live production stack.
tier: inference
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 5928f704328698a15bd871470683225413aaa095
---
