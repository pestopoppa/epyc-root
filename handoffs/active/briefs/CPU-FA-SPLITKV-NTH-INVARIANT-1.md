---
schema: epyc.brief.v1
id: CPU-FA-SPLITKV-NTH-INVARIANT-1
box_text_sha: t:e47bfbb27e764ec2
author: intake
written: '2026-12-06'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cpu/ops.cpp
approach: 'Fix the split count independent of nth, merge in chunk order, gate on cross-nth md5 identity then speed parity;
  never touch the frozen store. Work on a lane branch cut from champion/llama-cpp; it enters the candidate only by a merge,
  which resets the gates.

  '
acceptance: 'On the lane branch, logits md5 is identical at 24T/48T/96T on a d32k case and an MTP verify case, test-fa-rowexact
  passes, and tg is within -1% of the current split-KV per lane (ABBA n>=3), or the box closes with the all-match verdict
  of the probe. Stop rule: stop-on-answer when the cross-thread md5 identity and the speed check are both recorded on the
  served CPU MTP model (Qwen3.6-35B-A3B Q8_0); stop-on-futility if the fixed-chunk variant stays more than 1% slower after
  ABBA n>=3.'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:ggml/src/ggml-cpu/ops.cpp: 356bc5d941d0644cc7dac999ca041e523a929ff8
---
