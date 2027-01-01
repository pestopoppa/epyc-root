---
schema: epyc.brief.v1
id: QUANT-FROST-MF-ORACLE-AND-CALIB-STREAM-1
box_text_sha: t:12db482cbb12c926
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/quantization-and-low-bit.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_tools.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_v031_mf.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_quant_repos_codex.md
approach: '1) Inspect the upstream MIT statistics-collection script, replace its monolithic in-memory n-gram buffer with a
  sequential disk-backed streaming loader writing atomic per-layer checkpoints, and enforce a strict sixteen-gibibyte peak
  RSS cap validated by a bounded dry run.

  2) Write an independent pure-Python reference decoder checking exact integer accumulation, sign-bit codebook bank selection,
  and SwiGLU scale migration across synthetic tensors without bundling copyleft runtime code.

  3) Emit a checksummed off-host preparation manifest ready for Colab single-GPU execution and pass targeted pytest and ruff
  checks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_quant_frost_mf_oracle_calib_stream.py
new_tests:
- tests/test_quant_frost_mf_oracle_calib_stream.py
non_goals:
- Pure-CPU zero-CU offline prep only; zero redistribution of AGPL-3.0 reference code.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/quantization-and-low-bit.md: cec637a9788953e380960e4f2ad3de1c84e1506f
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_frost_tools.md: a71e4b6c7e71f44ba0347ee6f04a407eefb22559
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_tundra_v031_mf.md: 3f150458f7a6c3968e9a2d688663829b4b24fe5e
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_quant_repos_codex.md: 58448a4225686583da27fab97ed07e9b9337c346
---
