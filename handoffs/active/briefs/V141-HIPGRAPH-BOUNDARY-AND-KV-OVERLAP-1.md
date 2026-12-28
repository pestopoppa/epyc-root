---
schema: epyc.brief.v1
id: V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1
box_text_sha: t:f5607a0e5e3e7fde
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_docs.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_tundra_kernels.md
- epyc-inference-research:scripts/benchmark/ds41_cafe7_hybrid_parity_contract.py@06342dcd9
- epyc-inference-research:scripts/benchmark/ds41f_pinned_expert_ab.py@06342dcd9
approach: '1) Split experimental HIP execution per layer at the host-movement boundary using fixed device routing, slot, and
  accumulator buffers so attention/routing and expert segments capture cleanly without mutating sealed production binaries.

  2) Wire per-slot reader-release and upload-ready HIP event fences over a bounded pinned staging pool for overlapped KV and
  expert transfers, draining cleanly on cancel or relayout.

  3) Quantify Cool-48T host expert bandwidth under zero, one, and two concurrent MI210 copy streams, then run at most two
  balanced ABBA blocks verifying bit-exact outputs before promotion.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_hipgraph_boundary_kv_overlap.py
new_tests:
- tests/test_v141_hipgraph_boundary_kv_overlap.py
non_goals:
- Never modify sealed v14 production binaries or add extra KV staging memory pools.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 70d8e73935862951ffff231fff0af64e9c391fdd
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_docs.md: 66d6a0c29bb9f18e7eb844aed6e88feacf52f4c1
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_tundra_kernels.md: 639bc32625778e8bb014a5765394a5cf66945b16
    epyc-inference-research:scripts/benchmark/ds41_cafe7_hybrid_parity_contract.py@06342dcd9: 3f77a0b9e37c6f3efa435241daf85185ca60e63a
    epyc-inference-research:scripts/benchmark/ds41f_pinned_expert_ab.py@06342dcd9: 28dcc8a598da1a7512dcddad09e093b871f99f88
---
