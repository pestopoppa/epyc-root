---
schema: epyc.brief.v1
id: COLAB-CLIPSD-VS-SDPO-ABLATION-1
box_text_sha: t:921424a97e88268c
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_clipped_sd.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2609.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2611.md
approach: '1) After the zero-CU loop-detector prep closes, run a paired Qwen3-4B-Instruct-2507 rank-16 LoRA ablation on single-GPU
  Colab pitting pointwise-clipped FKL (with late decay and nonsense-teacher control) against our promoted SDPO baseline.

  2) Score every arm on reasoning accuracy, P12 tool-calling retention, terminal loop rate, and held-out KLD under a strict
  3-4 GPU-hour cap.

  3) Export checksummed GGUF LoRAs and archive the paired keep/drop verdict in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_clipsd_vs_sdpo_ablation.py
new_tests:
- tests/test_colab_clipsd_vs_sdpo_ablation.py
non_goals:
- Gated strictly behind COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1; off-host Colab S4 only; zero Gemma.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 5157c58ea33621528a8ddec1b27670f0936a9e75
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_clipped_sd.md: bcc3b527a5327be4a6d647cdb44e516429adb33d
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2609.md: 3ff52346c46186537571658e044570d310f06a2e
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_opsd_2611.md: d96c901872ea3ba8f4569ac0e2e4194f54d934c5
---
