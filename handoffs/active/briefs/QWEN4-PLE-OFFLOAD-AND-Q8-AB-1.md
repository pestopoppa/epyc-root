---
schema: epyc.brief.v1
id: QWEN4-PLE-OFFLOAD-AND-Q8-AB-1
box_text_sha: t:e7485a245e770f77
author: intake
written: '2026-12-16'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
approach: 'Audit live :8070 Qwen4-35B-A3B Q4_K_M shard-3 4.9 GB PLE HBM residency (--no-mmap -ngl 99, no -ot) and run a one-slot
  paired A/B comparing -ot per_layer_token_embd=CPU and Unsloth --ple Q8_0 swap under full-vocab KLD and paired decode tok/s
  gates.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_ple_offload_ab.py
new_tests:
- tests/test_ple_offload_ab.py
non_goals:
- Do not interrupt live Wave 20 serving on :8070; treat Unsloth MTP rates as prior only.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: 44301b642b5d97d2294affa9fdd84914e79d0694
quality_override: intake-stage4-new-box-brief
---
