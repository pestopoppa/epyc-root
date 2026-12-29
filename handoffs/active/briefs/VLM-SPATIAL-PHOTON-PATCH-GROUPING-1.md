---
schema: epyc.brief.v1
id: VLM-SPATIAL-PHOTON-PATCH-GROUPING-1
box_text_sha: t:2570fc42f4b69e2c
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md
- epyc-inference-research:scripts/benchmark/odl_bench/paddleocr_vl.py@520484fcb
approach: '1) Hook a zero-training two-dimensional spatial patch-clustering transform ahead of self-attention inside the vision-tower
  CPU runner while keeping full dense attention selectable as a golden numerical baseline.

  2) Execute pinned 48-thread host benchmarks across a locked twenty-four-image evaluation set spanning documents, interfaces,
  and charts, measuring wall-clock encoder acceleration and exact character/VQA accuracy deltas.

  3) Package latency breakdowns, regression checks, and a quantitative engineering verdict determining whether a subsequent
  CDNA2 GPU vision-kernel port is justified.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_vlm_spatial_photon_patch_grouping.py
new_tests:
- tests/test_vlm_spatial_photon_patch_grouping.py
non_goals:
- Training-free frozen-weight CPU prototype only; no weight fine-tuning or GPU kernel work in this task.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: a339193ea832b2fde82cf46aa5fd7ebf319e8eea
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md: 5841723e1ef31c1d4e2862b01730fda14da19e05
    epyc-inference-research:scripts/benchmark/odl_bench/paddleocr_vl.py@520484fcb: 6bae695165916c3ca37d6212904510f31c09cdfa
---
