---
schema: epyc.brief.v1
id: QWEN4-MTP-1207-BENCH-1
box_text_sha: t:8f53e9ef14035c4e
author: intake
written: '2026-12-08'
accepted: owner
where:
- epyc-root:research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Stage ggml-org 1207 MTP Q8_0 (26cf4dec...) beside existing 665a2bdf... without mutating pinned lineup-swap paths;
  run 3 interleaved ABBA pairs across k={1,2,3,4} on S2 48T and S1 MI210 np={1,4,8}, then verify exact acceptance counts behind
  the Zen 5 top-65536 70.13%->66.46% log discrepancy.

  '
acceptance: Paired Zen 5 48T + MI210 np={1,4,8} ABBA JSON receipt filed with both MTP SHA-256s and reconciled top-65536 acceptance
  note.
non_goals:
- Do not modify production serving configs or run unapproved full-scale reproductions before local smoke/KLD gates pass.
tier: terra
grounded:
  at: '2026-12-08'
  blobs:
    epyc-root:research/deep-dives/intake-20261208-dec8/d06-qwen4-mtp1207-flashhead.md: 99078f28a3eb181311bd90864613d8aa301d4baf
    epyc-root:handoffs/active/speculative-decoding.md: ad2919885b80fabb494ef6ef55734dfd513e13dc
---
