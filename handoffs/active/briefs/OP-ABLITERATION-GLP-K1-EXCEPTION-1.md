---
schema: epyc.brief.v1
id: OP-ABLITERATION-GLP-K1-EXCEPTION-1
box_text_sha: t:6179d15135424fd1
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-llama:src/models/qwen4exp.cpp
- epyc-root:research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md
approach: 'Solicit an explicit yes/no ruling on granting a narrow policy waiver for runtime residual-stream projection testing
  inside a sandboxed no-tool endpoint, requiring answer-correctness and repetition checks before any deployment; weight-edited
  packs stay rejected.

  '
acceptance: Operator ruling recorded in speculative-decoding.md.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
    epyc-root:research/deep-dives/intake-20261208-dec8/d07-abliteration-glp-weightless.md: cc8c89812dcc5d8b933ffe8e4b5d0487b0f01070
---
