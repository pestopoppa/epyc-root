---
schema: epyc.brief.v1
id: PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1
box_text_sha: t:e9c579764f4f3f62
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/speech-and-multimodal.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_pixrenderer_a.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md
approach: '1) Build an isolated ROCm 6.2 dependency manifest reconciling torch 2.5.1+rocm6.2 versus 2.6.0+rocm6.2.4 wheels
  and test SDPA head_dim=128, Conv2d, grid_sample, BF16 weights, FP32 readout, FP64 complex rotary, and rotary-table growth
  against CPU FP32 references.

  2) Execute a <=30 GPU-minute bounded single-MI210 screen over 6 calibration and 12 held-out 1280x704 clips recording cold
  prompt encoding, 9/12-frame boundary counts, steady-state block latency, and peak HBM over 60 seconds.

  3) Halt cleanly on any unsupported ROCm op or OOM, deferring UFH media-worker integration and readout/4K refinement (M4)
  until base feasibility passes.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_pixrenderer_mi210_rocm62_screen.py
new_tests:
- tests/test_pixrenderer_mi210_rocm62_screen.py
non_goals:
- Cap at 30 GPU minutes on MI210; never alter live serving PyTorch/ROCm environments or run readout training (M4).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/speech-and-multimodal.md: 4a04aa38c48a14a6ce1ba28da3615f425a1fe77b
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_pixrenderer_a.md: b53a406f1de510c202ea052f785332557d6f7567
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md: 328fda4647b60f472cff1671ba77c4cd4f1f38f8
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_lispm_pix_mem.md: 598d390641329a1112348d52e1fe199e71ef7746
---
