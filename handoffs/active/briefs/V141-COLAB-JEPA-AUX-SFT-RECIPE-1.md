---
schema: epyc.brief.v1
id: V141-COLAB-JEPA-AUX-SFT-RECIPE-1
box_text_sha: t:a696d552b3d2cc61
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-inference-research:scripts/colab_prep/colab_dm_transition_lora.py@3594021a0
- epyc-inference-research:scripts/colab_prep/colab_jepa_pilot_b_sft.py@3594021a0
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md
approach: '1) Extract the proven auxiliary cosine predictive loss and exponential-moving-average target encoder from colab_jepa_pilot_b_sft.py
  into a reusable trainer mixin with effective-rank and perplexity health checks.

  2) Wire opt-in CLI toggles into colab_catalyzed_ft_recipe.py and colab_dm_transition_lora.py (defaulting off for backwards
  compatibility, defaulting lambda=0.25 and ema=0.996 when enabled) with full unit-test coverage of forward/backward parity
  and collapse guards.

  3) Promote or archive the 67 MB proof checkpoint SHA-256 provenance cleanly out of scratch storage so future DM-LoRA v4
  and Qwen4 SFT jobs inherit the verified recipe.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_jepa_aux_sft_recipe.py
new_tests:
- tests/test_colab_jepa_aux_sft_recipe.py
non_goals:
- Do not launch large-model Qwen4-35B-A3B or Q38FN Colab training runs without explicit operator CU spend approval.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 2ec5d9f5d4290a92a17cb6a26e14a5c2c9119525
    epyc-inference-research:scripts/colab_prep/colab_dm_transition_lora.py@3594021a0: f8161dcd652b03b3023bd049e7f7bccde2d8ad98
    epyc-inference-research:scripts/colab_prep/colab_jepa_pilot_b_sft.py@3594021a0: 4f259a7658ec2ccce0bae892f94cf350b27b8b18
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_jepa1a.md: d7df839477e5817d40e34f2f4befdd023e1d2a5d
---
