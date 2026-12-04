# 2026-12-04 — S1 GPU wrap-up #1

- **P8 HIP arm PASS.** epyc-llama@d82dced2f (branch experimental/s1-p8-canaries-20261204), EIR@0b625ffd0, receipt data/p8-canaries-20261204/p8_mi210_receipt.json, runner scripts/autokernel/run_p8_canaries.py. MI210 ROCm0 verdict PASS across all 8 P6-touched ops (FLASH_ATTN_EXT, QSA_SPARSE_ATTN, SOFT_MAX, ARGSORT, CONCAT, TOP_K, TOPK_MOE, MOE_WEIGHTED_REDUCTION). Champion 4.02s (211 cases, 0 false positives within 60s budget); boundary_fault 2.74s (196 cases, 8/8 ops caught); race_fault 2.43s (15 LDS stress x 100 bitwise repeats, 8/8 ops caught). Box AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 stays [ ] pending S2 CPU arm.
- **P3 baseline filed.** Same-era Qwen3.6-35B-A3B-MTP-Q8_0 on MI210, EIR@4e3299e9a, frozen v11@32a68f07a.
  - d1k np=1/4/8 tg/slot: 152.21 / 53.36 / 32.14 t/s
  - d32k np=1/4/8 tg/slot: 124.10 / 16.18 / 8.29 t/s
  - MTP depth 0..4: peak d=3 176.99 t/s, 1.2045x, AL=2.902
