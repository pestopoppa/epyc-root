---
schema: epyc.brief.v1
id: QUANT-MERGE-GGUF-SR-STAY-AND-Q4K-CODEC-1
box_text_sha: t:a5c294d7520622b4
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/tsuki_merge_gguf.py@478a77892
- epyc-inference-research:scripts/quant_loopchk/score.py@478a77892
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0d.md
- epyc-root:research/deep-dives/intake-20261225-dec25/w0r.md
approach: '1) Implement the pure-NumPy Q4_K super-block encode/decode codec inspired by Ablagent PR #5 while explicitly fixing
  the two CodeRabbit-flagged edge bugs (scale/min bit-packing and boundary clamping) and validating byte-exact round-trips
  against llama.cpp ggml Q4_K blocks. 2) Add a copy-preserving binary GGUF LoRA merger supporting paired frozen-scale stochastic
  rounding (SR) and StayPolish (SR-Stay) arms on EPYC CPU without 16-bit master weights. 3) Add a metadata/weight-signature
  refusal-ablation pack detector enforcing eval-tower rule 4 against unflagged abliterated adapters.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_merge_gguf_sr_stay_q4k_codec.py
new_tests:
- tests/test_merge_gguf_sr_stay_q4k_codec.py
non_goals:
- Do not implement production refusal removal (declined in K3) or synthetic 4-bit continual editing (declined in K2).
tier: luna
grounded:
  at: '2026-12-25'
  blobs:
    epyc-inference-research:scripts/colab_prep/tsuki_merge_gguf.py@478a77892: 89b540eda5dde066f69c64734d1e2e26b610dd6e
    epyc-inference-research:scripts/quant_loopchk/score.py@478a77892: dcc3dfc29ad3cbed4aa2128b50cf17354238b280
    epyc-root:handoffs/active/quantization-and-low-bit.md: f17eb9039e02d06fcd9ce46d1fa21c49a0307ca8
    epyc-root:research/deep-dives/intake-20261225-dec25/w0d.md: ab755cdea105e2c2982a5af3f8752a205f9abec7
    epyc-root:research/deep-dives/intake-20261225-dec25/w0r.md: 46dfe565b27810f592947a2f8320dc6963b2d9a6
---
