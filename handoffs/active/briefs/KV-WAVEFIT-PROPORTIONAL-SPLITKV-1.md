---
schema: epyc.brief.v1
id: KV-WAVEFIT-PROPORTIONAL-SPLITKV-1
box_text_sha: t:30e8e7eabd3d9d67
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_gguflash_wavefit.md
approach: '1) Inspect experimental ggml_cuda_fattn_parallel_blocks on MI210 gfx90a (104 CUs) and implement WaveFit per-sequence
  proportional split counts via P_max binary search over wave budgets K in {1,2,3,4,6,8}.

  2) Fit the T_fix + T_run + T_red latency model on gfx90a Q8_0/Q4_0 KV decode shapes, select the minimum-CTA wave-rounded
  schedule within 1.5% of optimal, and prototype in-place last-CTA atomic merge.

  3) Verify FLASH_ATTN_EXT TBO mixed-length batch parity and run paired ABBA decode-latency and effective-bandwidth comparisons
  against static split-KV on Qwen4 and Qwen3.8 shapes, filing receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_wavefit_proportional_splitkv.py
new_tests:
- tests/test_kv_wavefit_proportional_splitkv.py
non_goals:
- Never alter sealed production/gpu binaries; keep static split-KV as fallback until ABBA passes.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: e923ecf746026dc1ef1666a878b6aaa0f6805486
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_gguflash_wavefit.md: 3acf1cec10a363f5133b19d3da3ede5f08dff030
---
