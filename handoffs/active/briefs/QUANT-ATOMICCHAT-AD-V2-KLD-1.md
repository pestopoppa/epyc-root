---
schema: epyc.brief.v1
id: QUANT-ATOMICCHAT-AD-V2-KLD-1
box_text_sha: t:046a6943fbebf553
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
approach: 'Run our local KLD-vs-BF16 comparator with alternating A/A noise floor for the MTP-capable AtomicChat AD-Q4_K_M-v2
  (38.58 GB) against the live :8070 Qwen4-35B-A3B-Q4_K_M GGUF before considering any swap.

  '
acceptance: Paired KLD-vs-BF16 + A/A floor receipt archived with clear KEEP/DROP/SWAP recommendation; no live :8070 swap in
  this box.
new_tests: []
non_goals:
- Skip NoMTP variants (drops MTP path) and do not benchmark FIT17 FTQ Swift fine-tune (intake-4242, declined).
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: d0024ec0fa26cc07c682fa47cb047b4278f473c8
quality_override: intake-stage4-new-box-brief
---
