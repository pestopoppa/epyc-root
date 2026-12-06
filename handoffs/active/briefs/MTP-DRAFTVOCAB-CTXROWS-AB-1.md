---
schema: epyc.brief.v1
id: MTP-DRAFTVOCAB-CTXROWS-AB-1
box_text_sha: t:14e71653fd962301
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-llama:src/models/qwen4exp.cpp
approach: 'The plain 32k sub-head loses acceptance at long context because copied prompt tokens fall outside the fixed row
  set. Basalt''s draft head adds context rows per request; tqLLM''s subset head does not. This is the one change that could
  turn the sub-head from an under-4k opt-in into a default. Gated on the lm_head share so it is skipped if the head is too
  small a part of the step.

  '
acceptance: 'a JSON receipt holds 4 ABBA blocks at d1k and d32k for exact head, sub-head and sub-head plus context rows on
  Q38FN with MTP on Zen 5 48T, with acceptance per draft position, tok/s and zero differences in accepted output against the
  exact arm, and a verdict against the existing +3% keep gate at both depths. Stop rule: model Q38FN UD-IQ4_XS + MTP · build
  Super-Champion 97163a1a5 · metric tok/s (higher) and acceptance pp · question: do context rows remove the d32k acceptance
  loss of the sub-head · effect vs error: prior result +14.91% at d1k and -4.44% at d32k with acceptance -4.18 pp; ABBA spread
  about 1% · checkpoints: d32k first (the failing cell), then d1k · stop on answer: d32k >= +3% over exact with acceptance
  within 1 pp passes · futility: d32k acceptance still more than 2 pp under exact after 2 blocks stops'
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-llama:src/models/qwen4exp.cpp: 5c616bc4310a071f45cacbc2b6d530822be836c6
---
