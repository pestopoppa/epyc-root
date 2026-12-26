---
schema: epyc.brief.v1
id: COLAB-JEPA-PILOT-B-POWERED-N600-1
box_text_sha: t:fc2eb8a67c6f3377
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-inference-research:scripts/colab_prep/colab_jepa_pilot_b_sft.py@46670b1d6
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2a.md
approach: '1) Scale the frozen held-out code and QA benchmark set in colab_jepa_pilot_b_sft.py to at least 600 strictly decontaminated
  prompts (zero 13-token train overlap) to eliminate small-sample confidence interval width.

  2) Evaluate original base weights, matched standard fine-tuning, and auxiliary latent-predictive fine-tuning on Qwen3-1.7B
  under identical optimization budgets, logging per-stratum MBPP accuracy, perplexity, and view rank.

  3) Declare GO only when paired bootstrap lower bounds stay strictly above zero against both controls without language-modeling
  degradation; otherwise stop cleanly inside a one-CU cap.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_pilot_b_n600.py
new_tests:
- tests/test_colab_jepa_pilot_b_n600.py
non_goals:
- Do not exceed 1.0 CU or launch Qwen4-35B-A3B SFT without strictly positive lower 95% CIs at n>=600.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 288538929a45ceacf19d122a05348e1a885ad96b
    epyc-inference-research:scripts/colab_prep/colab_jepa_pilot_b_sft.py@46670b1d6: f71f68c11d3ac3f770ea7cde8d6e8363c8c19dba
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md: d7df839477e5817d40e34f2f4befdd023e1d2a5d
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa2a.md: b668a61a40ee3ee918734a89ffbe539d3e0fbffc
---
