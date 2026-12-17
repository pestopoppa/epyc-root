---
schema: epyc.brief.v1
id: HIP-FA-SPLITKV-MERGE-AND-LAYOUT-1
box_text_sha: t:1ab1a76af42c6f57
author: intake
written: '2026-12-17'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
approach: 'After reading ROCm vllm csrc/rocm RDNA attention source directly (vllm#67445 declined), prototype a clean-room
  gfx90a last-work-group atomic piece-counter in-kernel split-KV merge and review llm.asm Q8_0 SoA QSA KV + fused GDN epilogue
  with Transfer-law shape/dtype/stride logs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_hip_fa_splitkv_merge.py
new_tests:
- tests/test_hip_fa_splitkv_merge.py
non_goals:
- Do not port RDNA WMMA tables from vllm#67445 directly.
tier: local
grounded:
  at: '2026-12-17'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 4ce359eca8a14283e5263d1f0a803dcfb5d5fcbe
quality_override: intake-stage4-new-box-brief
---
