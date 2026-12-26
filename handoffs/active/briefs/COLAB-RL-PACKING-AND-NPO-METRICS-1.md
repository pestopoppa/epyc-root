---
schema: epyc.brief.v1
id: COLAB-RL-PACKING-AND-NPO-METRICS-1
box_text_sha: t:8b862b9dd859126e
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-inference-research:scripts/colab_prep/colab_dm_transition_lora.py@478a77892
- epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_pack_l2wm.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_npo.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_subcubic.md
approach: '1) Replace padded batch collators in our Colab trainer scripts with unpadded variable-length attention offsets,
  balanced bin-packing, shared-prefix tree masking, and normalized loss denominators for immediate step speedup.

  2) Instrument training receipts with calibrated forgetting perplexity deltas, double-precision truncated log-probability
  traces, and automated table consistency checks.

  3) Execute a sub-30-minute A100 microbenchmark of Strassen-Winograd FP16 matmul against cuBLAS to gate any future HIP kernel
  investment.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_rl_packing_npo_metrics.py
new_tests:
- tests/test_colab_rl_packing_npo_metrics.py
non_goals:
- Do not activate the NPO RL policy arm on Qwen4 own-harness (held on monitor M3 pending HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO
  lift) or apply SubCubic to batch-1 quantized decode (D5).
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9b3749ac324d45a4851a67407e55c019de47f4d6
    epyc-inference-research:scripts/colab_prep/colab_dm_transition_lora.py@478a77892: 8f5b70025961d4b52ac043bbf19afd2d589ce04e
    epyc-inference-research:scripts/colab_prep/distill_dwc_cdopd_trainer.py@478a77892: 4a1d1340fe0ab6fc7a43b9056ce7c946dbfcb772
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_pack_l2wm.md: 4816fbf63176f491a953d52ec339475e2297d03d
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_npo.md: c81143a638aebc30bbcbd63bdacc153b2efdc8aa
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_subcubic.md: 68fc468aba91cd26413e139e998257930e9d0bd9
---
