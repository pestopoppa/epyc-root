---
schema: epyc.brief.v1
id: COLAB-LASTKV-CPT-AND-GGUF-PILOT-1
box_text_sha: t:57e60b1dfe0e6c88
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_lastkv.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_lastkv.md
approach: '1) Clone the public training repo at commit cbc0bf67 alongside the published 8B Hugging Face safetensors checkpoint,
  skipping dead legacy git submodules; build a unit verifier covering strict 419-tensor weight loading, cross-chunk attention
  masks around chunk boundaries (C-1, C, C+1, 2C-1, 2C, 2C+1), and an automated step-10 crash/Drive-resume roundtrip over
  20 steps.

  2) Launch a three-condition matched continued-pretraining experiment capped strictly at 4 G4 GPU-hours (50 compute units
  max) comparing standard causal attention, depth-shared final-layer KV recycling, and detached stop-gradient feedback; log
  passkey recall at 8K and 32K, tail perplexity, measured cache footprint, and wall-clock step cost.

  3) Specify and validate a GGUF metadata and runtime export contract for llama.cpp combining a global last-layer KV buffer
  with per-layer local ring slots, verified on 24 held-out prompts against PyTorch logits for later MI210 and Zen 5 benchmarking.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_lastkv_cpt_gguf_pilot.py
new_tests:
- tests/test_colab_lastkv_cpt_gguf_pilot.py
non_goals:
- Hard stop at 4 G4-hours (<=50 CU); do not attempt 59,904-step 8B pretraining or NVS runs (parked in M4).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9471cb5ffd93c1fb3f5dede002624b14597c5ae0
    epyc-root:handoffs/active/kv-cache-program.md: b3f6e83d2a65a87e6051d75517349ed18611d9f6
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_lastkv.md: d237884f9c6ce0bebc77587f3b6d7fc9dd4c27a5
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_espa_tundra_lastkv.md: 494dc4ff8084185bf49f87fef40c54332ddf7ae0
---
