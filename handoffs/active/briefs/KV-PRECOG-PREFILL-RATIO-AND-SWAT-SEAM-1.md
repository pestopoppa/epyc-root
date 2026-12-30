---
schema: epyc.brief.v1
id: KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1
box_text_sha: t:9d0c44e5ecd3d0a4
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_precog_kv_a.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_precog_kv_b.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_precog_splice.md
approach: '1) Run a zero-training hardware preflight on MI210 and Cool-48T measuring 4B dense sender prefill tok/s (BF16/Q8_0)
  plus Apache-2.0 NativeMapperV3-8L (328.1 MiB, Qwen4-35B-A3B) and NativeMapperV3-6L (316.7 MB, Qwen3.8-Flash-Next) inference
  time against native receiver prefill.

  2) Verify gated HF access status for pplx-decider-flash-v1.{2,3}; if the prefill speedup ratio clears >=1.5x, add a default-off
  /internal/swat prepare+generate endpoint onto an experimental llama.cpp branch injecting mapped K/V (re-RoPE + Hadamard
  Q8_0) and GDN recurrent state via llama_state_seq_set_data_ext.

  3) Replay the 120-question doc-only exact-ID suite with PRECOG_EXACT_ID_GUARD (CPU reference first, then MI210) and file
  a crisp GO/NO-GO receipt for Plato''s Key latent KV transfer.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_precog_prefill_ratio_swat.py
new_tests:
- tests/test_kv_precog_prefill_ratio_swat.py
non_goals:
- Never treat pplx-decider-flash model cards as splice specs; never enable /internal/swat on live production ports.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 507057293398b4226d83c15abe4819ade91baa73
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_precog_kv_a.md: 54ec3fcaa33d743e8e2353021872ad04694d1e8a
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_precog_kv_b.md: ad5ca350e59cf03fdc3e2b327d9b98edaa2f3e67
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_precog_splice.md: 3e433603fe6b5d13d4a021022000d46db0ac0ffb
---
