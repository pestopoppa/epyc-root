---
schema: epyc.brief.v1
id: MEQ-GDN-SSMDT-BIAS-PROBE-1
box_text_sha: t:ee1fdef401f4db1c
author: intake
written: '2026-12-11'
accepted: auto
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
approach: 'Because primary-source verification traced the published gain to a simple scalar shift on linear-attention decay
  biases, audit existing logs for truncation loops first and gate any copied-GGUF evaluation on powered McNemar significance
  and drafter parity.

  '
acceptance: Stage 0 truncation/looping trace count receipt filed (<5% -> STOP/DROP); if >=5%, Stage 1 paired >=400-item receipt
  files exact McNemar p-value, long-context recall, and DFlash2/MTP acceptance with KEEP/DROP verdict.
non_goals:
- Do not queue 24+ GPU-h self-rewriting sessions on Colab and never mutate pinned production GGUF files in place.
tier: local
grounded:
  at: '2026-12-11'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: f548de5dbb5d488d30e2f1b4c45f779a23e02575
---
