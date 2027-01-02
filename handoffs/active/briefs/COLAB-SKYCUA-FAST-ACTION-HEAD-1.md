---
schema: epyc.brief.v1
id: COLAB-SKYCUA-FAST-ACTION-HEAD-1
box_text_sha: t:4ddb5f88c10f05ef
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_skycua.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_cards.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md
approach: '1) Preflight a bounded Apache-2.0 SkyCUA-Data subset and run a fast 9B smoke validation before scaling to frozen
  Qwen3.8-27B on single-GPU Colab with per-stage Drive checkpoints.

  2) Distill slow-teacher pre-action hidden states using cosine plus 0.1 smooth-L1 losses into 8 learned latent slots, rank-64
  LoRA from layer 12, and spatial action heads.

  3) Measure held-out action agreement, refusal calibration, and KLD, exporting checksummed GGUF-compatible adapters within
  8-16 GPU-hours.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_skycua_fast_action_head.py
new_tests:
- tests/test_colab_skycua_fast_action_head.py
non_goals:
- Off-host Colab S4 GPU only; frozen Qwen backbone (zero Gemma); zero local GPU disruption.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_skycua.md: c9557cb24ef6a2bd9f91ac31261aacc847ef1af9
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_cards.md: 606fc564a70b07e9564e627f005283cf928f5dd7
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md: 29d328065c9e5c7ad9d1b58eaf25660e4d971982
---
