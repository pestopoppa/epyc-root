---
schema: epyc.brief.v1
id: COLAB-OARSKV-STATIC-MASK-QWEN4-1
box_text_sha: t:89e24d561093cb2f
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_lofar_oarskv.md
approach: '1) Run a bounded one-to-two GPU-hour calibration sweep on Colab S4 over frozen Qwen4-35B-A3B collecting output-sensitivity
  key-channel scores within each layer and query-weighted channel allocations across layers.

  2) Evaluate both pre-rotary and post-rotary key quantization masks selecting compact four-bit protected channel sets atop
  two-bit baselines, logging Drive-checkpointed calibration statistics and exact CU burn.

  3) Export SHA-256-verified static channel masks and a zero-online-scoring packed memory layout specification for post-soak
  MI210/EPYC KLD and retrieval tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_oarskv_static_mask_qwen4.py
new_tests:
- tests/test_colab_oarskv_static_mask_qwen4.py
non_goals:
- Calibration pass only (no weight fine-tuning); off-host Colab S4; zero Gemma.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: a3b7043ea374455357286fc6ecb91123dd1e72a5
    epyc-root:handoffs/active/kv-cache-program.md: a3eeeffeddf11689a0827d89f6ce64a5e15725e4
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_lofar_oarskv.md: fc4d8eda63f506d5c308a33c40003dd4808ae25f
---
