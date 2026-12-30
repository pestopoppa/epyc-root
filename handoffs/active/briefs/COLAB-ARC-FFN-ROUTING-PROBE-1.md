---
schema: epyc.brief.v1
id: COLAB-ARC-FFN-ROUTING-PROBE-1
box_text_sha: t:79bf87fad466a0c8
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_ffn_blindspot.md
approach: '1) Load a frozen Qwen-family checkpoint on Colab S4 in eager attention mode (output_attentions=True) across early,
  mid, and late transformer layers over a fixed reasoning/retrieval calibration corpus.

  2) Extract per-head attention weight rows, compute routing statistics r_i = [max, entropy, ...] per A4.T12, and fit ridge/linear
  probes predicting r_i from post-V_h attention outputs vs hidden states.

  3) Quantify kernel-projected routing information loss across sequence lengths and evaluate lightweight RA-FFN summary-feature
  recovery, filing layer-wise R^2 and accuracy tables.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_arc_ffn_routing_probe.py
new_tests:
- tests/test_colab_arc_ffn_routing_probe.py
non_goals:
- Frozen-backbone linear probe diagnostic only; no full-model fine-tuning.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_ffn_blindspot.md: 319e7cd2370de5d13c7b0bc22fb915dd4ea104a6
---
