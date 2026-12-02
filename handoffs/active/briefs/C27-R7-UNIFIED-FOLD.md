---
schema: epyc.brief.v1
id: C27-R7-UNIFIED-FOLD
box_text_sha: t:f1a961cceadf7809
author: wrap-up
written: '2026-12-02'
accepted: owner
where:
- docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json
- handoffs/active/kernel-champion-and-promotion.md
approach: 'Merge fork/experimental/c27r6-s2-cpu-bw-20261201 and experimental/c27r6-s1-gpu-bw-20261201 (verified 0 file overlap
  off 339922d77), build CPU+ROCm stores, run TBO/linkage/resource gates, and publish C27-r7.serving-config.json.

  '
acceptance: Both CPU and GPU C27-r7 stores pass SHA256SUMS, verify_ggml_linkage, check_hip_kernel_resources (0 violations),
  and champion-defaults tests.
non_goals:
- Do not touch frozen production v10 ffc1bac82.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json: 283f30069c9c004a85e81883856fa599d3ac841d
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: b2afa0e86b7a93b0c98bdea655a5e1d5bce7460a
---
