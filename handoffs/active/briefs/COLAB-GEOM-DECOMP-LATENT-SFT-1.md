---
schema: epyc.brief.v1
id: COLAB-GEOM-DECOMP-LATENT-SFT-1
box_text_sha: t:fcb0b92397530538
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md
approach: '1) Pin Newiz430/Geometric-Decomposition at commit 040ffd907ba6 on Colab S4, normalize the README triple-hyphen
  seed flag to the parser-supported option, and resolve the DeepSpeed CoT-SFT path and dataset/model revisions (GD-A6).

  2) Run a strictly matched 4-arm ablation (answer-distill, principal-only, orthogonal-only, combined L_GD) on frozen Qwen3-0.6B/Qwen3-4B
  holding base checkpoint, train-token budget, latent count (6), and deterministic math verifier identical.

  3) Report paired MATH and NuminaMath-CoT pass@1 with bootstrap CIs, latent spectral diagnostics, and exact CU consumption
  in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_geom_decomp_latent_sft.py
new_tests:
- tests/test_colab_geom_decomp_latent_sft.py
non_goals:
- Off-host Colab S4 GPU only; never mix unpinned baseline numbers with matched-verifier ablation arms.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md: 5935370ba7945ba190d0a99cf3e97ff53b98a616
---
