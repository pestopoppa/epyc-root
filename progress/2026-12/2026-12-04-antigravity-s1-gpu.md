# 2026-12-04 — S1 GPU wrap-up #1

- **P8 HIP arm PASS.** epyc-llama@d82dced2f (branch experimental/s1-p8-canaries-20261204), EIR@0b625ffd0, receipt data/p8-canaries-20261204/p8_mi210_receipt.json, runner scripts/autokernel/run_p8_canaries.py. MI210 ROCm0 verdict PASS across all 8 P6-touched ops (FLASH_ATTN_EXT, QSA_SPARSE_ATTN, SOFT_MAX, ARGSORT, CONCAT, TOP_K, TOPK_MOE, MOE_WEIGHTED_REDUCTION). Champion 4.02s (211 cases, 0 false positives within 60s budget); boundary_fault 2.74s (196 cases, 8/8 ops caught); race_fault 2.43s (15 LDS stress x 100 bitwise repeats, 8/8 ops caught). Box AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 stays [ ] pending S2 CPU arm.
- **P3 baseline filed.** Same-era Qwen3.6-35B-A3B-MTP-Q8_0 on MI210, EIR@4e3299e9a, frozen v11@32a68f07a.
  - d1k np=1/4/8 tg/slot: 152.21 / 53.36 / 32.14 t/s
  - d32k np=1/4/8 tg/slot: 124.10 / 16.18 / 8.29 t/s
  - MTP depth 0..4: peak d=3 176.99 t/s, 1.2045x, AL=2.902

## Wrap-up #2 — P6 (MI210-FA4-SPLITKV-AND-SPARSE-SOFTMAX-1) CLOSED

- epyc-llama@94de97ca2 (branch experimental/s1-p6-fa4-20261204), EIR@5a7e33b6e; artifacts tmp/s1-p6-notes/ (p6_mi210_verdict.json, sibling_attention_mi210.md).
- AOT cache key validation: PASS (336 split-budget + invalidation checks; live rebuild on fattn.cu change). KEEP candidate for v12.
- fa4-amd CU-aware split-KV (GGML_HIP_FA_CU_SPLITKV=1): 3450/3450 FA PASS; isolated nb=1 -130.3% (A/A 0.50%); E2E Q36 d8k -24.74%, d32k -49.65%. DECLINE_KEEP_DEFAULT_OFF.
- MiniMax-M4 QSA top-1 softmax skip (GGML_HIP_QSA_TOP1_SOFTMAX_SKIP=1): 3450/3450 FA + 34/34 qsa=1 PASS; isolated +0.203% (A/A 0.963%). DECLINE_KEEP_DEFAULT_OFF.
- Strata 256x8 router+planner (GGML_HIP_STRATA_ROUTE_PLAN=1): 320/320 TOPK_MOE + 64/64 TOPK_MOE_ASM PASS; isolated +1.16% (A/A 5.16%); E2E Q36 d8k +3.19% (A/A 6.64%). DECLINE_KEEP_DEFAULT_OFF.
- Shared-expert concat (GGML_HIP_SHEXP_CONCAT=1): 208/208 CONCAT PASS (0 perf cases). DECLINE_KEEP_DEFAULT_OFF.
- SiblingAttention (intake-3450): MI210 gfx90a feasibility note filed.

## Wrap-up #3 — KPF-50 rocprofv3 4x80k gate: DESIGN_TRIGGER (box stays open)

- Setup: Qwen3.8-27B-Q8_0, unified v12 candidate s1-v12-candidate-20261204@582d798bb; 60k shared trunk + 4x20k suffixes; prompt_tokens=[80000,80000,80000,80000], tokens_predicted=[1,1,1,1].
- Whole-run attention GPU time = 23.10% (CK-tile BlockFmhaPipelineQRKSVS 21.93%, 9,872 calls, 73.28s; flash_attn_ext_f16<256> 1.16%, 160 calls, 3.88s). Exceeds 20.0% gate.
- Caveat: 23.10% is whole-run attention across trunk + suffixes, not trunk-only.
- Decision: KPF-50 remains [ ] open for cascade-attention design/gating; not closed as <20%.
- Evidence: epyc-inference-research@abd58279d (data/kpf50-mi210-20261204/kpf50_rocprof_receipt.json, kpf50_top30_kernels.csv).

## Wrap-up #4 — SPEC-ID-NOISE-2 Arm C (MI210) EQUAL_HASHES (box stays open for Arm D)

- Run: Qwen3.8-27B-Q8_0 + Qwen3.8-27B-DFlash2-Q8_0, `--spec-type draft-dflash --spec-draft-n-max 7`, unified v12 candidate s1-v12-candidate-20261204@582d798bb with `LLAMA_CB_EVAL_NODE_HASH` hook; 2 launches L0 vs L1 across the 3 DF2-13 prompts.
- Rows: bcb_BigCodeBench/439 [146,386 cb_eval rows]; math500_Intermediate Algebra_00036 [123,622 rows]; olympiadbench_algebra_2818 [146,386 rows].
- Verdict: EQUAL_HASHES; all_equal=true; tokens_equal=true; first_divergence=null for all 3; stop_on_futility=true (equal node hashes per Arm C stop rule).
- Evidence: epyc-inference-research@216f42c92, data/c26-campaign-20261130/SPEC-ID-NOISE-2-ARM-C-MI210-v12.json.
- SPEC-ID-NOISE-2 checkbox left `[ ]`; Arm D (CPU quarter, Qwen3-4B) or operator closure still outstanding.
