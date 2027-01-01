---
schema: epyc.brief.v1
id: COLAB-FROST-CALIBRATE-QWEN4-PILOT-1
box_text_sha: t:c2db581194d85c13
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_tools.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_release.md
approach: '1) Consume the disk-streamed low-RAM calibrator manifest produced by P1 on a single Colab GPU, verifying peak host
  memory remains well below sixteen gibibytes during a 20/10 resume smoke run over an initial layer slice.

  2) Scale across all transformer layers with atomic per-layer Drive checkpoints under a two-to-four GPU-hour budget, fitting
  two-bank non-linear eight-bit codebooks and quantizing frozen Qwen4-35B-A3B experts into FROST3.5/FROST4 GGUF tensors.

  3) Export checksummed codebook metadata, calibration logs, and the GGUF shard for post-soak local KLD, confident-flip, tail-metric,
  and speculative acceptance comparisons.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_frost_calibrate_qwen4_pilot.py
new_tests:
- tests/test_colab_frost_calibrate_qwen4_pilot.py
non_goals:
- Strictly sequenced after P1 low-RAM prep; off-host Colab S4 only; zero Gemma.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: a3b7043ea374455357286fc6ecb91123dd1e72a5
    epyc-root:handoffs/active/quantization-and-low-bit.md: cec637a9788953e380960e4f2ad3de1c84e1506f
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_tools.md: a71e4b6c7e71f44ba0347ee6f04a407eefb22559
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_release.md: c1eaa071051bb6e107cc496663a7d1a53c1cb2ba
---
