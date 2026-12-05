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

## Wrap-up #5 — AMD-UP-4 measurement/license review (box stays `[ ]`)

- Provenance/license audit of 97873eae1 (`ggml/src/ggml-cuda/set-rows.cu` +117 lines): MIT-clean, fork-owner authored, no third-party/AITER/Apache code; guarded by `#if defined(GGML_USE_HIP)` + `GGML_CUDA_CC_IS_CDNA2(cc)`.
- Upstream rebase: clean onto origin/master@a274a3948 (`s1-amd-up4-upstream-20261204`, adds `std::is_same_v<src_t, float>` guard for upstream #32387 BF16 SET_ROWS). Blocked on clean upstream host build: origin/master `ggml/src/ggml-hip/CMakeLists.txt:55` requires ROCm/HIP >= 6.3 (host ROCm 6.2.4).
- ROCm 6.2.4 single-binary ABBA on MI210 gfx90a (`s1-amd-up4-rocm624-abba` off 32a68f07a; `GGML_HIP_SET_ROWS_Q8_0_W32=0/1`; 4x ABBA, 30 KV shapes: d_head={128,256} x n_kv_head={2,4,8} x n_rows={1,4,16,64,512}):
  - bit_exact=true across all 16 ABBA runs (SHA-256 f083ab555a0f...); `test-backend-ops test -o SET_ROWS` PASS both arms.
  - n_rows <= 64 (decode / small batch): -4.3% to -17.3% faster on 24/24 shapes (peak -17.29%, d_head=256, n_kv_head=8, n_rows=4).
  - Prefill crossover regression at n_rows=512: +3.84% to +50.40% slower (d_head=256, n_kv_head=8: 25.91 -> 38.97 us) once n_blocks saturates MI210 CUs.
  - Upstream PR MUST gate W32 to low-block-count / decode shapes (e.g. n_rows <= 64 / low n_blocks) before submission.
- AMD-UP-4 checkbox left `[ ]`: pending low-block-count dispatch gate, ROCm >= 6.3 clean upstream build, operator DCO/submission approval.
- Evidence: epyc-inference-research@4c4245c55 (data/amd-up4-20261204/amd_up4_rocm624_abba_receipt.json, amd_up4_provenance_audit.json).

## Wrap-up #6 — QWEN4-35B-SYNC-ORACLE-1 (P1 DONE, box flipped [x])

- Branch: `experimental/s1-qwen4-sync-20261204@69d855455` off frozen `production-consolidated-v11@32a68f07a` (zero v11 mutation); also merged into unified v12 candidate `experimental/s1-v12-candidate-20261204`.
- Sync order: #33380 (3D PLE conv + TENSOR_ALLOW_RESHAPE; 2D Flash-Next kept bit-exact) -> #33626 (case 40 35B_A3B, dense-FFN guard, max(n_expert_used,1), tokenizer_pre=qwen4, jinja) -> #31185 (--ple split) + upstream HIP lightning-indexer + #31028 fused tensors.
- Verification (all PASS):
  - Synthetic transformers reference (CPU f32, 3/3 seqs): cos >= 0.99999988, top1=100%, top5=100%.
  - ROCm0 --ngl 99 vs CPU (f16, 3/3 seqs): cos >= 0.99999750, max_abs <= 0.0101, top1=100%.
  - Backend ops (ROCm0): TOPK_QSA 4/4, LIGHTNING_INDEXER 96/96, MUL_MAT+MUL_MAT_ID 2553/2553, GDN/SSM/SET_ROWS/GET_ROWS/TOPK_MOE/SOFT_MAX/ROPE/RMS_NORM 1668/1668; test-arg-parser PASS.
  - 2D Flash-Next (Qwen3.8-Flash-Next-UD-IQ4_XS) vs frozen v11@32a68f07a: CPU 3/3 BIT-EXACT (max_abs_diff=0.0, identical SHA-256).
  - Real ggml-org Qwen4-35B-A3B-Q8_0 (49.00 GB, 3 shards + 2.01 GB MTP): CPU smoke PASS (load 12.75s); MI210 ROCm0 HIP smoke PASS (-ot per_layer_token_embd.weight=CPU, load 8.69s, token-identical to CPU); standalone MTP layer-40 draft PASS; tokenizer parity 28/28 EXACT vs tokenization_qwen4.py.
- Evidence: epyc-inference-research@2c6da206a (data/qwen4-bringup-20261204/{p1_qwen4_oracle_cpu.json, p1_qwen4_hip_vs_cpu_f16.json, p1_flash_next_2d_cpu.json, p1_real_q8_tokenizer_parity.json, p1_real_q8_load_receipt.json}).

## Wrap-up #7 — QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1 S1 MI210 GPU arm (box stays `[ ]`)

- Branch: `experimental/s1-qwen4-sync-20261204@69d855455`. Model: official ggml-org Qwen4-35B-A3B Q8_0 (49.004 GB / 45.638 GiB, 3 shards) + `mtp-Qwen4-35B-A3B-Q8_0.gguf` (2.007 GB / 1.869 GiB).
- Tensor-quant audit (explains ggml-org card KLD 0.0359 anomaly): trunk Q8_0 (424 tensors, 37.001 GB / 34.460 GiB) + BF16/F32 (0.472 GB); the 20.48B-param PLE table `per_layer_token_embd.weight` [128, 160003584] is IQ4_NL (11.520 GB / 10.729 GiB), NOT Q8_0 (21.8 GB).
- PPL / A/A KLD (10,240 tok wiki.test.raw, MI210 ROCm0, `-ot per_layer_token_embd.weight=CPU`): PPL 7.5375 (Qwen3.6-35B-A3B-MTP-Q8_0 6.9233); aa_kld_floor_mean -0.0 (deterministic HIP); peak VRAM 37.09 GiB (~27 GiB HBM spare).
- BF16 reference not run: official BF16 safetensors 113.65 GB vs ~78 GB free on /dev/md127. 567 GiB /dev/shm available if operator authorizes BF16-ref KLD or local Q8_0-PLE requant (would remove the IQ4_NL PLE penalty at zero HBM cost when host-mmapped).
- Host-mmapped PLE matrix vs same-era Qwen3.6-35B-A3B-MTP-Q8_0 (frozen v11, EIR@4e3299e9a), t/s/slot:

| shape | Qwen4 | Qwen3.6 | ratio | HBM |
|---|---|---|---|---|
| np=1 d1k | 71.08 | 152.21 | 0.467x | 36.24 GiB |
| np=1 d32k | 50.34 | 124.10 | 0.406x | 38.04 GiB |
| np=4 d1k | 25.94 | 53.36 | 0.486x | 36.69 GiB |
| np=4 d32k | 7.02 | 16.18 | 0.434x | 40.85 GiB |
| np=8 d1k | 19.44 | 32.14 | 0.605x | 37.23 GiB |
| np=8 d32k | 3.61 | 8.29 | 0.435x | 44.59 GiB |

- Built-in `--spec-type draft-mtp` (np=1, d1k, >=207 rounds each, `-md mtp-Qwen4-35B-A3B-Q8_0.gguf`); d=0 baseline 73.52 t/s:

| depth | accept | AL | t/s | vs d=0 |
|---|---|---|---|---|
| 1 | 94.98% | 1.950 | 62.92 | 0.856x |
| 2 | 71.63% | 2.440 | 66.27 | 0.901x (peak) |
| 3 | 56.15% | 2.697 | 63.23 | 0.860x (vs Qwen3.6 d=3: 176.99 t/s, 1.205x) |
| 4 | 47.53% | 2.921 | 61.62 | 0.838x |

- Verdict: acceptance is strong (AL up to 2.92) but net slower than d=0 under host-mmapped PLE (separate `-md` draft + PLE CPU sync overhead). All-HBM PLE ablation and unified v12 run queued next.
- Still open: S2 CPU arm (4x24T Q8_0 then Q4_K_M), all-HBM PLE ablation, BF16-ref KLD / requant decision. Checkbox stays `[ ]`.
- Evidence: epyc-inference-research@1309287b5 (data/qwen4-bringup-20261204/{p3_qwen4_q8_ppl_aa.json, qwen4_mi210_matrix_hostmmap.json, qwen4_mi210_mtp_d1_to_d4.json}); same-era Qwen3.6 baseline EIR@4e3299e9a.

## Wrap-up #8 — unified v12 candidate gate + Qwen4 default-PLE ablation (boxes unchanged)

- Unified v12 candidate: branch `experimental/s1-v12-candidate-20261204@9811e364a`, zero conflicts, zero frozen v11 mutation. Full MI210 gate PASS (4/4 rc=0, `pass=true`): P8 8/8 canaries, TOPK_QSA + LIGHTNING_INDEXER PASS, Qwen3.6 10k-token KLD mean=0.0 vs frozen v11, Qwen4-35B-A3B-Q8_0 MI210 smoke PASS (72.0 t/s). Evidence: `epyc-inference-research@1ebd9df99` (`data/v12-candidate-20261204/{v12_mi210_gate_receipt.json,v12_p8_canaries.json}`).
- Qwen3.6-35B-A3B-MTP-Q8_0 MI210 E2E vs frozen v11@32a68f07a (`EIR@ff08b9dc2`), t/s: np=1 d1k 152.60 vs 152.21 (+0.3%); np=1 d32k 127.24 vs 124.10 (+2.5%); np=4 d1k 69.15 vs 53.36 (+29.6%); np=4 d32k 18.95 vs 16.18 (+17.1%); np=8 d1k 38.74 vs 32.14 (+20.5%); np=8 d32k 8.21 vs 8.29 (-1.0%); MTP d=0..4 +1.8%..+6.0% (d=3 peak 180.24 vs 176.99, AL 2.92).
- Qwen4 default-PLE vs explicit `-ot` (host-mmapped PLE): identical HBM (36.24 GiB np=1 d1k). np=1 d1k 75.62 vs 71.08 (+6.4%); np=1 d32k 60.46 vs 50.34 (+20.1%); np=4 d1k 29.37 vs 25.94 (+13.2%); np=4 d32k 7.42 vs 7.02 (+5.8%). Evidence: `epyc-inference-research@4f97521b7` (`data/qwen4-bringup-20261204/qwen4_mi210_matrix_default_ple.json`).
- Checkbox `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]` (S2 CPU arm and BF16-ref KLD still open). Kernel-champion coordination note added; no checkboxes flipped.

## Wrap-up #9 — v12 gate receipt confirmation + Qwen4 unified matrices / launch-overhead root cause (boxes unchanged)

- `v12_mi210_gate_receipt.json` backend-ops parser repaired (trailing whitespace/ANSI regex); confirms 100/100 tests passed on ROCm0 (TOPK_QSA 4/4 + LIGHTNING_INDEXER 96/96, 0 FAIL). Raw log `v12_backend_ops.log` sha256 `66f6ed53840c...`, pushed in `epyc-inference-research@2039fcb6e`.
- Unified v12 (`9811e364a`) Qwen4-35B-A3B-Q8_0 MI210, default PLE: np=1 d1k 74.87, d32k 60.34 t/s; np=4 d1k 28.52, d32k 7.30 t/s. Default-PLE MTP d=1..4 identical AL 1.95..2.92, 56.3..63.6 t/s vs d=0 74.36 t/s.
- rocprofv3 64-tok decode root cause (apples-to-apples): Qwen4 2,333 tiny kernel launches/tok (16.43 ms/tok, ~73% micro-op dispatch floor) vs Qwen3.6 609 launches/tok (7.29 ms/tok). Heavy MoE/attn GEMVs are only ~27% (~4.4 ms/tok).
- Bulk 3-track HIP fusion wave (Track A HC, Track B GDN/MoE/Norm reuse, Track C PLE/QSA tails) built cleanly in `experimental/s1-qwen4-hip-fuse-20261204`; gating now.
- Evidence: `epyc-inference-research@a543a720d` & `@2039fcb6e`. Checkboxes unchanged (`QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]`).

## Wrap-up #10 — Qwen4 HIP fusion Wave 1+2A+2B checkpoint (boxes unchanged)

- Branch `experimental/s1-qwen4-hip-fuse-20261204` off unified v12 `9811e364a`; single binary, default PLE. Track C (buggy, KLD 0.017 after bisect) disabled via `GGML_HIP_Q4_TAIL_FUSE=0`.
- Qwen4-35B-A3B Q8_0 MI210 decode, t/s (d1k / d32k):
  - Baseline (all_off): 74.41 t/s (13.44 ms/tok), 2,333 launches/tok, 1,051.3 ms GPU (64 tok).
  - Track B (`GGML_HIP_Q4_REUSE_FUSE=1`): 83.03 (+10.9%) / 65.87 (+9.2%), KLD -0.000000 (RMS Δp 0.001%, A/A floor).
  - Wave 2A+B (`GGML_HIP_Q4_HC_FUSE=1 GGML_HIP_Q4_HC_FUSE_1K=1`, spill-free single-launch `k_q4hc_mix1`): 91.29 (+21.9%) / 71.22 (+18.0%), 1,164 launches/tok.
  - Wave 2A+2B+B (+`GGML_HIP_Q4_WAVE2B=1`): 96.38 t/s d1k (+28.7% vs default-PLE 74.87; +35.6% vs -ot 71.08) / 73.46 t/s d32k (+21.7% vs 60.34; +45.9% vs -ot 50.34); np=4 29.38 d1k / 7.72 d32k t/s/slot; 1,064.5 launches/tok (-54.4%), 740.5 ms GPU (-29.6%).
  - Final checkpoint KLD -0.000000 (10,240 tok), RMS Δp 0.004%, Same top p 100.000%.
- Wave 3 in progress: Q8_1 prequant fused into `k_q4hc_mix1` (~-32 ms), T=2..8 batching for np=4 and MTP.
- Evidence: `epyc-inference-research@dc53d3f87` `data/qwen4-hip-fuse-20261204/{trackB_only_matrix.json,trackB_only_mtp.json,w2ab_1k1_matrix.json,w2ab_1k1_mtp.json,w2ab_2b_matrix.json,w2full_kernel_stats.csv}`.
- Checkbox `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]` (S2 CPU arm and BF16-ref KLD still open).

## Wrap-up #11 — Qwen4 HIP fusion Waves 3A+3B + default-env gate PASS (boxes unchanged)

- Wave 3A (inline Q8_1 prequant, 0 flat loads in `k_q4hc_mix1<Q8_0>`): 98.03 t/s 64-tok decode (10.20 ms/tok; +31.7% vs 74.41 default-PLE, +37.9% vs 71.08 `-ot`); 994.5 launches/tok (-57.4%); 732.5 ms GPU (-30.3%); 10k-tok KLD -0.000000 (RMS Δp 0.004%, Same top p 100.000%).
- Wave 3B (T=2..8 small-batch fusion): np=1 d1k 93.67 / d32k 75.81 t/s; np=4 d1k 29.74 / d32k 7.77; np=8 d1k 19.61 / d32k 3.59. MTP d=0..3: 93.14 / 62.47 / 68.93 / 71.00 t/s (AL 1.96 / 2.45 / 2.69). Remaining MTP/np=4 ceiling: `MTP_WIDE_HIDDEN_TRANSPORT` host round-trip, `ctx->synchronize()` in `src/llama-context.cpp`, T==1 caps.
- Zero-env-var default gate (commit `e2a55dea8`; `GGML_HIP_Q4_TAIL_FUSE=0`, `GGML_HIP_Q4_HC_FUSE_1K=1` default): PASS. P8 8/8 canaries (2.47 s); TOPK_QSA + LIGHTNING_INDEXER 100/100 (2/2 backends); Qwen4 10k-tok KLD -0.000000; Qwen3.6 10k-tok KLD -0.000000; default-env 64-tok decode 96.14 / 93.01 t/s.
- v12 candidate `experimental/s1-v12-candidate-20261204` fast-forwarded `9811e364a` → `e2a55dea8`.
- Evidence: branches `experimental/s1-qwen4-hip-fuse-20261204@e2a55dea8`, `experimental/s1-v12-candidate-20261204@e2a55dea8`; EIR `b677f02da` `data/qwen4-hip-fuse-20261204/`.
- Staged next: Wave 4A (Opus MTP D2D transport) and Wave 4B (Codex Sol HIP kernels). Checkbox `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]` (S2 CPU arm and BF16-ref KLD still open).

## Wrap-up #12 — Wave 4C + Wave 5 + v12@1a779556a (boxes unchanged)

- Wave 4C (`GGML_HIP_UNARY_STRIDED=1`, default ON): fixed contiguous-only `GGML_OP_UNARY` supports_op that split every Qwen4 layer into 9 CPU↔GPU splits at T*B>1; 27/27 unary ops bit-exact on gfx90a. Unlocked HC+GDN fusion at T=2..8 and np=4/8. Qwen4 MTP d=1 62.47→112.08 t/s (+79.4%, 1.18x net), d=2 68.93→111.34 (+61.5%, 1.17x), d=3 71.00→100.17 (+41.1%, 1.05x), d=4 80.00. np=4 d1k 29.74→42.27 t/s/slot (+42.1%; 105.8 agg); np=4 d32k 7.77→9.94; np=8 d1k 19.61→23.08; np=8 d32k 3.59→4.61; np=1 d32k pp 2,546 t/s.
- Wave 5 (`GGML_HIP_Q8_MOE_PREQ_EMIT=1`, default ON): ping-pong Q8_1 prequant in `q8_moe_m1_w64_preq`; removes all 40 decode `q8_prequant_vecs_f32` launches/tok. Qwen4 np=1 98.44 t/s; Qwen3.6 np=1 157.11 t/s.
- Zero-env MI210 gate: P8 8/8 PASS (2.36 s); UNARY+TOPK_QSA+LIGHTNING_INDEXER 100/100 PASS (2/2 backends); Qwen3.6 10k-tok KLD -0.000000; Qwen4 Wave-5-vs-Wave-4C 10k-tok KLD -0.000000 (99.980% top-p; Wave 4C GPU-pure PPL 7.5647). Legacy `strided=0` delta = 1-ULP CPU AVX-512 vs GPU expf amplification.
- v12 candidate `experimental/s1-v12-candidate-20261204` → `1a779556a` (from `e2a55dea8`). Qwen3.6 6-cell non-regression: np=1/4/8 d1k 145.65/68.82/39.83, d32k 124.70/19.53/9.23; MTP d=3 180.58 t/s (EIR `59dfe3018`, `ba34a1aaf`).
- AMD-UP-4 78-shape MI210 crossover: `n_q8_blocks <= 6144` universal win; `>= 8192` regresses. Staged upstream PR patch in EIR `d147772cc`.
- Declined: Wave 4A-v2 (-2.6% per-step recapture); Wave 4D (mix1 near HBM BW floor).
- Evidence: branches `experimental/s1-qwen4-hip-fuse-20261204@1a779556a`, `experimental/s1-v12-candidate-20261204@1a779556a`; EIR `d147772cc`, `59dfe3018`, `ba34a1aaf`. Checkbox `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]` (S2 CPU arm and BF16-ref KLD/requant decision still open).

## Wrap-up #13 — Wave 6A-6H MI210 results + effective HBM BW scorecard + Wave 7/8 staged (boxes unchanged)

- Wave 6 scope: 6A `k_q4hc_mix6`; 6B batched Q8 fix for `ne[2]>1` (1-line `ne[1]` variant in MTP path); 6C FA256 dead-chunk skip + LDS bitonic sort; 6D float4 getrows; 6E GDN B>1 elision; 6F QSA short_skip; 6G mmvf U=8 (F32) / U=4 (BF16); 6H MTP PLE gap.
- Gates: P8 8/8 PASS; 681/681 backend ops PASS (ARGSORT, TOP_K, GET_ROWS, TOPK_QSA, LIGHTNING_INDEXER); Qwen3.6 10k-tok KLD -0.000000 (100.000% same top-p); Qwen4 6A / 6B / 6CDEGH KLD 0.000000 (99.902% same top-p at c512 bisect); 6F bit-exact KLD -0.000001 vs `-fa off` (100.000% same top-p).
- MI210 throughput (all tok/s, workload stated):
  - Qwen4 llama-bench tg128 97.27 → 112.87 (+16.0%); pp1024 1987 → 2117 (+6.5%); whole-model eff BW 426.2 GB/s = 34.1% of 1,250 GB/s.
  - Qwen4 P3 server d1k: np=1 90.17 → 102.91 (+14.1%); np=4 42.02 → 46.47 t/s/slot (+10.6%; +56.2% vs original 29.74); np=8 21.47 → 23.45 t/s/slot (+9.2%).
  - Qwen4 MTP: d=1 115.77 → 126.74; d=3 98.49 → 119.50 (+21.3%, after the 1-line Wave 6B `ne[1]` fix).
  - Qwen3.6 llama-bench tg128 148.92 → 160.42 (+7.7%; eff BW 523.8 GB/s = 41.9%); P3 d1k np=1 145.65 → 149.53 (+2.7%), np=4 68.82 → 69.69 t/s/slot (+1.3%).
- rocprofv3 Qwen4 np=1 (64 tok): GPU ms 726.8 → 622.75 (-14.3%; 11.356 → 9.731 ms/tok); launches/tok 934.2 → 734.9 (-21.3%; -68.5% vs 2,333 baseline); FA256 70.91 → 45.06 us (-36.4%); MoE router 6.72 → 5.16 us (-23.2%, 407 GB/s); ple_proj 7.85 → 4.54 us (-42.2%); gdn_sublayer 16.80 → 16.78 us (250 GB/s, unchanged).
- Staged Wave 7/8 (all compiled gfx90a, 0 spill, ready to stack next):
  - Wave 7C: R3 out-proj preq + R5 64-WG combine.
  - Wave 7D: R1 shared expert as 9th MoE slot (~-0.50 ms/tok, both models).
  - Wave 7F: R4 single-launch MoE mega-kernel.
  - Wave 8B: router + topksoftmax fusion (~-0.35 ms/tok, both models).
  - In flight: Wave 8A (`k_q4hc_mix6` T=1), Wave 8C (`gdn_sublayer` BW).
- Checkbox `QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1` stays `[ ]` (S2 CPU arm and BF16-ref KLD still open).
- Evidence: `/mnt/raid0/llm/tmp/s1-q4-fuse/wave6_full/wave6_summary_receipt.json` (base `1a779556a`).

## Wrap-Up #14 — Wave 7C+7D+8B Part 1 gate & per-wave ABBA (boxes unchanged)

- Base: `975387c92`; EIR receipt: `a8bbe5458`. Scope: 7C (`R3` out-proj inline Q8_1 prequant, `R5` 64-WG combine), 7D (`R1` shared expert as 9th MoE slot), 8B (router+topksoftmax fusion).
- Gates vs Wave 6 `975387c92`: P8 8/8 PASS; Qwen3.6 10k-tok KLD `-0.000000` (`100.000%` same top-p); Qwen4 5k-tok KLD `-0.000000` (`100.000%` same top-p).
- Measured `llama-bench tg128` + `rocprofv3`:
  - **Wave 7C-R3 (`out-proj` preq):** Qwen4 **`116.60 ± 0.42 t/s`** (`440.3 GB/s` whole-model eff BW, `+5.6%` vs `110.43` off, new record!), Qwen3.6 **`160.38 ± 0.94 t/s`** (`+3.4%`, `523.7 GB/s`); out-proj `13.73 → 12.47 µs` (`648 → 714 GB/s`).
  - **Wave 7C-R5 (`combine` 64-WG):** `k_q4_moe_shexp_hc_combine` `9.15 → 6.92 µs` (`-24.4%`).
  - **Wave 8B (`router+topksoftmax`):** **DECLINED** — `rocprofv3` proved `17.92 µs` vs `14.85 µs` 2-kernel (`+3.07 µs` slower).
  - **Wave 7D-R1 (`shexp9`):** bit-exact (`-0.000000` KLD) but hit an `O(N^3)` CPU stall (`83.87 / 120.52 t/s`) in `ggml_cuda_shexp9_order`; `O(N)` rewrite (`r1_fast_order.diff`) staged and applying next alongside Wave 8C (`gdn_sublayer` CTAS=4) + Wave 8D (`K_norm+RoPE+set_rows`) + Wave 8A (`mix8 T=1`).

## Wrap-Up #15 — Wave 7+8v2 Part 1 breakthrough (boxes unchanged)

- Base: `975387c92`; receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w78v2_gate/w78v2_part1_receipt.json`. Gates: P8 8/8 canaries PASS.
- **Wave 7D-R1 (`GGML_HIP_MOE_SHEXP9=1` + O(N) graph order fix):** single-lever jump on both models.
  - Qwen3.6 tg128: `160.42 -> 177.64 ± 1.48 t/s` (+10.7% single lever; +19.3% vs pre-Wave-6 `148.92`; `580.0 GB/s` whole-model eff BW = 46.4% of 1,250 GB/s MI210 ceiling).
  - Qwen4 tg128: `112.87 -> 120.93 ± 4.40 t/s` (R1 alone).
- **Wave 8A (`k_q4hc_mix8` T=1, `s_waitcnt` 203->62, register-direct Wave 3A prequant):** Qwen4 `113.85 t/s` (+8.3% vs `105.10` off).
- **All ON (7C-R3 + 7C-R5 + 7D-R1 + 8A + 8D, no 8C):** Qwen4 `121.28 t/s` (`458.0 GB/s`, 36.6% of ceiling; +24.7% vs pre-Wave-6 `97.27`).
- **Wave 8C (`gdn` CTAS=4): DECLINED.** Slowed Qwen3.6 `177.64 -> 171.13` and shifted KLD (`0.002564` Qwen3.6 / `0.015673` Qwen4). Dropping 8C restores `-0.000000` KLD and unlocks the full R1+R3+R5+8A+8D stack.
- In flight: Part 2 (P3 np=1/4/8, MTP d=1..3, rocprofv3 BW traces) on MI210; Wave 9B (single-wave64 `topksoftmax_256x8`) and Wave 9C (PLE 26-launch fusion).
- Checkboxes unchanged.

## Wrap-Up #16 — Wave 7+8v2 Part 2 (P3 matrix, MTP d=1..3, rocprofv3 effective-BW scorecard)

- Base: `975387c92`; receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w78v2_gate/w78v2_part2_receipt.json`.
- **rocprofv3 np=1 (64 tok):**
  - Qwen4: GPU time `622.75 → 573.20 ms` (`8.956 ms/tok`, `-21.1%` vs `1a779556a` 726.8 ms); launches/tok `734.9 → 651.9` (`-72.1%` vs 2,333 baseline); GPU eff BW `421.6 GB/s`.
  - Qwen3.6: GPU time `417.34 ms` (`6.521 ms/tok`); `522.1` launches/tok; `500.7 GB/s` GPU eff BW.
- **Wave 7D-R1 (`shexp9`):** 0 standalone `q8m1_gemv` shexp launches; marginal cost `+1.55 µs/layer`; `-0.546 ms/tok` measured on BOTH models; combined 9-slot MoE `950 GB/s` eff BW.
- **P3 server (np=1 / MTP):** Qwen4 np=1 `102.91 → 113.96 t/s` (`+10.7%`); Qwen4 MTP d=2 new record `130.25 t/s`; Qwen3.6 np=1 `153.47 t/s`.
- **Verified wins:** Wave 7C-R3 out-proj `12.24 / 11.79 µs` (`727 / 755 GB/s`); Wave 7C-R5 `combine_w7 9.15 → 6.49 µs` (`-29.1%`); Wave 8A `mix8 BF16 21.52 → 19.30 µs`.
- **Declined on rocprofv3/P3 evidence:**
  - Wave 8D (rope+set_rows) regressed `13.18 → 16.19 µs`.
  - Wave 8C (gdn CTAS=4) regressed np=4/MTP `-16..-19%` and shifted KLD.
- **Next:** commit clean bit-exact Wave 7+8 (R3+R5+R1-T1+8A); then stack Wave 9B (single-wave64 zero-LDS `topksoftmax_256x8`, `-0.20 ms/tok` both models) and Wave 9D (fold 40x `hc_combine` into mix8).
- Checkboxes unchanged.

## Wrap-Up #17 — Clean Wave 7+8 (b2de2810a) NEW RECORD; Wave 9B DECLINED

- **Clean Wave 7+8 commit `b2de2810a`** (7C-R3 out-proj preq + 7C-R5 64-WG combine + 7D-R1 O(N) T=1 shexp9 + 8A mix8; Wave 8C/8D dropped).
- **Qwen4 llama-bench tg128: 127.80 ± 0.30 t/s** (ABBA 127.51 / 128.08). +31.4% vs 97.27 pre-Wave-6; +90.5% vs 67.1 unfused. Whole-model effective HBM BW **482.6 GB/s = 38.6% of MI210 ceiling**.
- **Qwen3.6 tg128: 172.2 t/s** (562 GB/s).
- **P8 canaries: 8/8 PASS.**
- **Wave 9B (single-wave64 `topksoftmax_256x8`): DECLINED.** Shifted KLD (Qwen3.6 0.002684 mean KLD / 98.235% same-top-p; Qwen4 0.020850 / 94.275%) and regressed Qwen4 127.80 → 125.75 t/s (Qwen3.6 ABBA 172.01/172.37 off vs 175.95 on, not accepted).
- **Next:** revert 9B after Part 2; verify `b2de2810a` bit-exact KLD; stack Wave 7F-R4 (single-launch MoE mega-kernel) and Wave 9D (40x `hc_combine` folded into mix8).
- Receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w9b_gate/w9b_part1_receipt.json`. Checkboxes unchanged.

## Wrap-Up #18 — ALL-TIME RECORDS on Qwen4 & Qwen3.6 (base b2de2810a; Wave 8C/8D dropped; strict T==1 guard on shexp9_order)

- **Qwen4 P3 np=4 d1k: 46.83 t/s/slot (187.3 t/s agg, +57.5% vs 29.74).** np=8 d1k: 25.62 t/s/slot (204.9 t/s agg).
- **Qwen4 MTP: d=1 134.36 t/s, d=2 135.98 t/s, d=3 122.96 t/s** (+24.8% vs 98.5; +115% vs pre-Wave-4C 62.5).
- **Qwen3.6 P3 np=4 d1k: 70.26 t/s/slot (281.0 t/s agg); MTP d=3: 191.58 t/s** (+6.1% vs 180.6).
- **rocprofv3 np=1 (64 tok):** Qwen4 GPU 560.53 ms = 8.758 ms/tok (-22.9% vs 726.8 ms), 431.1 GB/s GPU eff BW. Qwen3.6 413.42 ms = 6.460 ms/tok, 505.4 GB/s.
- **Wave 9B (topk_moe_fast256) confirmed slower than aiter on Q36 (8.28 vs 6.78 us) -> reverted cleanly.**
- **Next:** Wave 9D (k_q4hc_cmix8 folding all 40 k_q4hc_combine launches into k_q4hc_mix8; 0 spills; building now). Wave 10A (Codex Sol high-effort ISA attack on k_q4hc_mix8<Q8_0>, 23.7 us -> <=12 us).
- Receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w9b_gate/w9b_part2_receipt.json`. Checkboxes unchanged.

## Wrap-Up #19 — Wave 9D k_q4hc_cmix8 BIT-EXACT (base b2de2810a, EIR 53817443e; zero env vars)

- **Wave 9D:** k_q4hc_cmix8 folds all 40 `k_q4hc_combine` launches into `k_q4hc_mix8`; 0 spills.
- **Gates:** P8 8/8 PASS. Qwen3.6 10k-tok KLD -0.000000 (100.000% same top-p). Qwen4 5k-tok KLD -0.000000 (100.000% same top-p).
- **Throughput:** Qwen4 llama-bench tg128 126.37 -> 131.06 ± 0.21 t/s (+3.7%; 494.9 GB/s whole-model eff HBM BW = 39.6% of MI210 ceiling; 1.95x vs unfused 67.1). P3 server np=1 113.96 -> 120.42 t/s (+5.7%); np=4 46.48 t/s/slot. MTP ABBA d=1 131.33 -> 132.21 t/s; d=2 132.34 -> 137.50 t/s (+3.9%, new all-time record).
- **rocprofv3 Qwen4 np=1:** GPU 553.49 ms = 8.648 ms/tok (-23.8% vs 726.8 ms; 436.6 GB/s GPU eff BW). Launches/tok 622.7 (-73.3% vs 2,333 baseline). 0 k_q4hc_combine launches remain.
- **Next:** Wave 10B (single-launch 9-slot MoE+shexp mega-kernel, 0 spills, building now); Wave 10A (Codex Sol k_q4hc_mix8<Q8_0> 22.43 us -> <=12 us); Wave 10C (FA256 48 GB/s -> 300+ GB/s).
- Receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w9d_gate/w9d_receipt.json`. Checkboxes unchanged.

## Wrap-Up #20 — Wave 10B DECLINED on rocprofv3; champion 6ede0b1fc Qwen3.6 tg128 178.88 t/s record (base 6ede0b1fc)

- **Wave 10B (k_moe_fused_gu_down_q8, single-launch 9-slot MoE mega-kernel):** gates PASS. P8 8/8. -0.000000 KLD on Qwen3.6 (10k tok) and Qwen4 (5k tok). Launches/tok 584.2 on Q4.
- **Decision: DECLINED and reverted to champion 6ede0b1fc.** The 1,152-wave phase-1 occupancy (vs 4,608 waves for 2-launch) made the 1-launch path slower than 7D-R1.
  - Q4: 32.63 vs 31.04 us per kernel (+7.49 ms GPU, 553.49 -> 560.98 ms).
  - Q36: 33.46 vs 31.28 us (+33.80 ms GPU, 413.42 -> 447.22 ms).
- **Champion 6ede0b1fc Qwen3.6 llama-bench tg128: 178.88 ± 1.20 t/s** (new record). 584.0 GB/s whole-model effective HBM BW = 46.7% of MI210 ceiling; +20.1% vs pre-Wave-6 148.92 t/s.
- ABBA tg128 (Qwen3.6, off/mega/off): 172.92 / 176.53 / 178.88 t/s. Qwen4 (off/mega/off): 102.43 / 128.11 / 128.41 t/s.
- **Next:** d32k 6-cell baseline on champion 6ede0b1fc, while Wave 10A (Codex Sol, high effort: k_q4hc_mix8<Q8_0> 22.43 us -> <=12 us) and Wave 10C (Opus, high effort: FA256 48 GB/s -> 250+ GB/s at d1k and d32k) finish.
- Receipt: `/mnt/raid0/llm/tmp/s1-q4-fuse/w10b_gate/w10b_receipt.json`. Checkboxes unchanged.

## Wrap-Up #21 — Champion 6ede0b1fc d32k 6-cell baseline; Wave 10C FA256 vmcnt discovery

- **Champion 6ede0b1fc d32k 6-cell baseline (pre-Wave 10C):**
  - Qwen4 np=1/4/8 = 67.68 / 10.20 / 5.78 t/s/slot (np=8 +25.4% vs 1a779556a 4.61).
  - Qwen3.6 np=1/4/8 = 117.87 / 19.33 / 10.53 t/s/slot (np=8 +14.1% vs 1a779556a 9.23).
- **Wave 10C (FA256 D=256 F16/Q8_0) root cause:** an `asm volatile` in `ggml_cuda_mad` (common.cuh:786) serialized every K/V load into 76 `vmcnt(0)` full-memory stalls per 128-cell chunk.
  - Wave 10C cuts `vmcnt(0)` 76 -> 9 (-88%, 0 spills).
  - Building now for d1k + d32k benchmark, alongside Wave 10A (Codex Sol packed `v_pk_fma_f32`, cutting `k_q4hc_mix8<Q8_0>` VALU 1,652 -> 1,078).
- **Receipt:** `/mnt/raid0/llm/tmp/s1-q4-fuse/champ_6ede_d32k/champ_6ede_d32k_receipt.json`. Checkboxes unchanged.

## Wrap-Up #22 — S1 Pure-GPU Wave 10C committed (0e159d62a); EIR@3cca206c0

- **Wave 10C** (`0e159d62a`, branch `experimental/s1-qwen4-hip-fuse-20261204`, `fattn-vec.cuh`): drop `asm volatile` on `v_dot2_f32_f16` + 4x4 K/V batching; `vmcnt(0)` 76 -> 9, 0 spills; `GGML_HIP_FA256_WAVE10C=1` default ON.
- **Gates:** P8 8/8 PASS; `FLASH_ATTN_EXT` backend ops 4326/4326 PASS; KLD Qwen3.6 10k-tok `-0.000000` (100.000% Same top p); KLD Qwen4 5k-tok `-0.000000` (100.000% Same top p).
- **Single-binary ABBA:**
  - Qwen4 tg128: 123.25 -> 132.43 avg / 133.82 peak (505.3 GB/s eff BW); tg128@d1024: 122.43 -> 131.61 avg / 136.87 peak.
  - Qwen3.6 tg128: 175.60 -> 181.67 avg / 184.15 peak (601.3 GB/s eff BW); tg128@d1024: 166.88 -> 181.76 avg / 184.76 peak; tg64@d32768: 126.13 -> 139.23 (+10.4%).
- **rocprofv3 (d=1024), FA256:** Qwen4 43.75 -> 28.24 us (-35.5%); Qwen3.6 36.86 -> 20.61 us (-44.1%).
- **Receipt:** `EIR@3cca206c0` (`data/s1_qwen4_hip_fuse/wave10c_0e159d62a_gate_receipt.json`).
- **Next:** 8 zero-conflict Wave 11+12A+12B env-gated levers (GQA=4 FA256, cmix8<Q8_0/BF16>, out-proj no-LDS, GDN T==1, mf ne[2]>1, common.cuh no-volatile, MoE YT=2 33 VGPRs) building now.

## Wrap-Up #23 — S1 Pure-GPU Wave 11+12A+12B 8-lever ablation & rocprofv3; EIR@0387e2be5

- **Single-binary 8-lever ablation** on MI210 (base `0e159d62a`), ALL 8 ON gates: P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (100.000% Same top p); Q4 5k-tok KLD `-0.000000` (100.000% Same top p).
- **KEEP winners** (rocprofv3 + ABBA):
  - `10A/11D` (`k_q4hc_mix8<Q8_0>`): 22.62 -> 16.99 us (-24.9%, -0.225 ms/tok); Q4 tg128@d1024 **139.63 t/s**.
  - `12B` (`k_q4hc_cmix8<BF16>`): 21.32 -> 19.49 us (-8.6%, -0.073 ms/tok); Q4 tg128 **136.69 t/s**.
  - `11B-2` (`gdn_sublayer_cuda` T==1): Q4 16.07 -> 13.93 us (-13.3%); Q36 14.90 -> 13.42 us (-9.9%); Q36 tg128@d1024 **190.45 t/s** (621.8 GB/s whole-model eff BW).
  - `11A` (FA256 GQA=4): Q4 d32k 72.37 -> 81.15 t/s (+12.1%); Q36 d32k 139.31 -> 154.94 t/s (+11.2%); gated to `min_kv=4096` to avoid short-context occ=2 drag.
  - `11C-1` (`mmq-q8-mf` ne[2]=2..8) + `11C-2` (`common.cuh` no-volatile).
- **DECLINED & REVERTED:** `12A` (MoE YT=2, +2.15 us slower from lost 2-stage prefetch); `11B-1` (out-proj no-LDS, +0.19..0.60 us slower).
- **Receipt:** `EIR@0387e2be5` (`data/s1_qwen4_hip_fuse/wave11_12_ablation_receipt.json`).
- **Next:** curated winning build (`10A + 12B + 11B-2 + 11A(min_kv=4096) + 11C-1/2 + 13A RoPE+set_rows + 13C T=2..8 cmix6`) compiling now for full MI210 gate + P3/MTP/d32k sweep.

## Wrap-Up #24 — S1 Pure-GPU Clean 8-Lever Champion `b0ed9220c`; EIR@ba37dc29c

- **Clean 8-lever Champion** committed at `b0ed9220c` (`experimental/s1-qwen4-hip-fuse-20261204`): `10A/11D` (`mix8/cmix8<Q8_0>`), `11A` (FA256 GQA=4 `min_kv=4096`), `11B-2` (GDN T==1), `11C-1` (`mmq-q8-mf` ne2=2..8), `11C-2` (`common.cuh` novolatile), `12B` (`cmix8<BF16>`), `13B` (Q36 moe_norm+add_norm), `13C` (T=2..8 cmix6).
- **Wave 13A** (`RoPE+set_rows`) isolated as KLD culprit (`0.00256/0.01567`; Q4 `140.85->139.12` slower) and cleanly reverted.
- **Zero-env gates:** P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (100.000% Same top p); Q4 5k-tok KLD `-0.000000` (100.000% Same top p).
- **New All-Time Records (zero env vars):**
  - **Qwen4-35B-A3B-Q8_0:** tg128 **140.85 ± 0.12 t/s** (**531.9 GB/s** whole-model eff HBM BW = 42.6% of ceiling; **2.10x** original unfused 67.1 t/s); `k_q4hc_mix8<Q8_0>` **14.81 us** (-38.7% vs 24.17 us).
  - **Qwen3.6-35B-A3B-MTP-Q8_0:** tg128 **189.85 t/s**; tg128@d1024 **191.66 ± 2.29 t/s** (**625.8 GB/s** = 50.1% of MI210 ceiling); tg64@d32768 **154.41 t/s** (+31% vs pre-Wave-10C 117.9). Wave 13B alone +9.45 t/s (`moe_norm` 9.64->5.88 us, -39%; `add_norm` 6.86->5.35 us, -22%).
- **Receipt:** `EIR@ba37dc29c` (`data/s1_qwen4_hip_fuse/champion_b0ed9220c_gate_receipt.json`).
- **Next:** full P3 `d1k/d32k np=1,4,8` + `MTP d=1..3` sweep on `b0ed9220c` on MI210, alongside Wave 14A (`T=2..4 shexp9`) and Wave 14B (cooperative all-WG `mix8/cmix8`).

## Wrap-Up #25 — S1 Pure-GPU Champion `b0ed9220c` Qwen4 full P3 6-cell matrix + MTP sweep; EIR@59452b308

- **P3 server 6-cell matrix** (zero env vars, all 6 cells status=ok; t/s/slot unless noted):
  - `d1k np=1` **130.31** (+8.2% vs 6ede0b1fc 120.42; +44.5% vs pre-Wave-6 90.17; pp 2,181.9 t/s).
  - `d32k np=1` **81.46** (**+20.4%** vs 6ede0b1fc 67.68; pp 2,564.8 t/s).
  - `d1k np=4` **47.56** (190.2 agg; +59.9% vs pre-Wave-6 29.74). `d1k np=8` 24.65 (197.2 agg).
  - `d32k np=4` **10.58** (+3.7% vs 10.20). `d32k np=8` **5.87** (+27.3% vs pre-Wave-6 4.61).
- **Qwen4 MTP d1k:** d=1 122.89 (96.9% acc), d=2 136.09 (83.2%), d=3 118.81 (59.6%). Flag: slight MTP d=1/d=3 softness vs 6ede0b1fc (134.4 / 123.0); immediate `GGML_HIP_Q4_CMIX6=0` ablation queued right after Q36 P3+MTP finishes.
- **Receipts:** EIR@59452b308 (`q4_b0ed9220c_p3_matrix.json`, `q4_b0ed9220c_mtp.json`). Checkboxes unchanged.

## Wrap-Up #26 — S1 Pure-GPU Champion `b0ed9220c` Qwen3.6 full P3 6-cell records + MTP sweep; EIR@3c7da9c75

- **P3 server 6-cell matrix** (zero env vars, all 6 cells status=ok, all-time records in every cell; t/s/slot unless noted):
  - `d1k np=1` **187.77** (**+22.4%** vs 6ede0b1fc 153.47; **613.1 GB/s** server eff HBM BW; pp 2,961.7 t/s).
  - `d32k np=1` **152.00** (**+29.0%** vs 6ede0b1fc 117.87; pp 3,717.9 t/s).
  - `d1k np=4` **72.23** (288.9 agg; +2.8% vs 70.26). `d1k np=8` **37.93** (**303.4 agg**, first >300 t/s).
  - `d32k np=4` **22.33** (+15.5% vs 19.33). `d32k np=8` **11.59** (+10.0% vs 10.53; +25.5% vs pre-Wave-6 9.23).
- **Qwen3.6 MTP d1k:** d=1 167.57 (85.5% acc), d=2 182.02 (74.4%), d=3 189.33 (64.6%).
- **Receipts:** EIR@3c7da9c75 (`q36_b0ed9220c_p3_matrix.json`, `q36_b0ed9220c_mtp.json`). Checkboxes unchanged.
- **Next:** Wave 14A (`shexp T=2..4`), Wave 14B (cooperative all-WG `mix8/cmix8`), Wave 14C (64-WG fused `router+topk`) building now for MI210 gate + ablation, including `13C cmix6` Q4 MTP check.

## Wrap-Up #27 — S1 Pure-GPU Wave 14 Diagnostic & Clean Champion `d220e0754`; EIR@ec8a4366e

- **Clean 7-lever bit-exact Champion** committed at `d220e0754`. Wave 13C `cmix6` cleanly reverted: MTP ablation showed it cost **-11.8 t/s** on Q4 MTP d=3 (`138.61 -> 126.81 t/s`).
- **Wave 14A (`shexp_t24`)**: large MTP gains — Q4 d=2 `129.2 -> 146.2 t/s` (+13.1%), d=3 `119.7 -> 138.6 t/s` (+15.8%); Q36 d=2 `183.9 -> 192.9 t/s`, d=3 `174.3 -> 190.5 t/s` (+9.3%). **Held**: strict `-b 4 -ub 4` KLD check caught `T=4` drift (`0.0032` Q36 / `0.0159` Q4). Pending Wave 14A-Fix (in flight) to recover the +15.8% bit-exact.
- **Wave 14B** (cooperative `mix8/cmix8`) — GPU memory fault; cleanly declined.
- **Wave 14C** (64-WG fused `router+topk`) — `15.6/15.5 us` vs 2-launch `13.4/12.2 us`; slower; cleanly declined.
- **Receipt:** EIR@ec8a4366e. **Running in parallel:** Wave 15A (wave64 zero-LDS `out-proj`), Wave 15C (`combine_w7` 1-wave fix + `GDN T==1` state hoist), Wave 14A-Fix.

## Wrap-Up #28 — S1 Pure-GPU Wave 15C-1 GDN T==1 State Hoist `1de00aa9b`; EIR@3027a824a

- **Wave 15C-1** (`gdn-sublayer.cu`: T==1 state hoist before Phase-0) committed at `1de00aa9b`: 69 VGPRs, occ=7, 0 spills, CTAS=2, bit-exact.
- **Wave 15C-2** (`combine_w15<8,4>`, 14.19 us vs 6.63 us `combine_w7`) cleanly declined & reverted.
- **Zero-env gates:** P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (`100.000%` Same top p); Q4 5k-tok KLD `-0.000000` (`100.000%` Same top p).
- **New All-Time Records:**
  - **Qwen4:** `tg128@d1024` **143.57 ± 2.34 t/s** (**542.1 GB/s** whole-model eff HBM BW, **2.14x** original unfused 67.1 t/s); `gdn_sublayer_cuda` **13.54 us** (from 16.38 us, -17.3%, 310 GB/s state BW); `FA256` **22.61 us** (-48.3%).
  - **Qwen3.6:** `tg128` **192.79 t/s**; `tg128@d1024` **192.84 ± 2.28 t/s** (**629.6 GB/s = 50.4% of MI210 1,250 GB/s ceiling**); `gdn_sublayer_cuda` **13.38 us** (-11.4%, 313.5 GB/s state BW); `FA256` **19.83 us** (-46.2%).
- **Receipt:** EIR@3027a824a. **Running in parallel:** Wave 15A (wave64 zero-LDS `out-proj`, 33/30 VGPRs, 0-ULP) and Wave 14A-Fix (`T=4` KLD fix for +15.8% MTP).

## Wrap-Up #29 — S1 Pure-GPU Wave 15A wave64 out-proj Declined Receipt; EIR@27ffe407e

- **Wave 15A** (`q8mf6_outproj_w64_w15a`, 33/30 VGPRs, 0 spills, 0 LDS): passed P8 8/8 and bit-exact `-0.000000` KLD on both Q36 & Q4, but `rocprofv3` showed `14.72/14.90 us` (R1) and `13.03 us` (R2) vs `11.55/11.89 us` baseline `ksplit_preq<2,0>` (+1.14..3.17 us slower from crossbar shuffles). Cleanly declined & reverted on `1de00aa9b`.
- **Receipt:** EIR@27ffe407e. **Running in parallel:** Wave 14A-Fix (`T=4` KLD-clean `shexp_t24`) on MI210 `-b 4 -ub 4` KLD + MTP + `np=4` gate, alongside Wave 16A (3-way piggyback GEMV).

## Wrap-Up #30 — S1 Pure-GPU Wave 14A-Fix Declined Receipt; EIR@8edeeb790

- **Wave 14A-Fix** (`shexp_t24` routed-only at T=2..4): restored exact `0.000000` KLD (`100.000%` Same top p) at `-b 4 -ub 4` and `-b 512` on both Q36 & Q4, proving the original 14A T=4 KLD drift was purely the `q8_moe_m1` FP32 scale vs `mmq` FP16 scale on the shared expert. However, restoring standalone shared-expert launches eliminated the MTP win: Q4 d=2 `137.4 -> 127.7` t/s, Q36 d=3 `188.9 -> 185.1` t/s; Q4 np=4 d1k gained `47.1 -> 48.6`/slot. Cleanly declined & reverted to Champion `1de00aa9b`.
- **Receipt:** EIR@8edeeb790. **Running in parallel:** Wave 16A (3-way piggyback GEMV, -40 launches/tok) and Wave 14B-Fix (non-cooperative HIP-graph-safe all-WG `mix8/cmix8`).

## Wrap-Up #31 — S1 Pure-GPU Champion `1de00aa9b` ROCm0 backend-ops verification PASS; EIR@60dc06a54

- **Champion `1de00aa9b` ROCm0 `test-backend-ops` (explicit non-zero executed pass counts; resolves the v12 receipt `ok_lines: 0` parser-regex concern):** `TOPK_QSA` **4/4**, `LIGHTNING_INDEXER` **96/96**, `GATED_DELTA_NET` **329/329**, `RMS_NORM` **21/21**, `MUL_MAT_ID` **854/854**. Subtotal 1,304/1,304 PASS; plus `FLASH_ATTN_EXT` 4,326/4,326 PASS = **5,630/5,630 PASS, 0 FAIL**.
- **Receipt pushed:** EIR@60dc06a54.
- **In flight on MI210:** Wave 16A (3-way piggyback GEMV, 34 VGPRs, 0 spills, -40 launches/tok) and Wave 14B-Fix (HIP-graph-safe all-WG `mix8/cmix8`). No checkboxes changed.

## Wrap-Up #32 — S1 Pure-GPU Wave 16A 3-Way Piggyback GEMV `5eca1729e`; EIR@67c53924e

- **Wave 16A** (3-way piggyback GEMV, `GGML_HIP_Q8MF_TRIPLE_W16A=1` default ON; 34 VGPRs, 0 spills, 0 LDS, 8 waves/SIMD) committed cleanly at `5eca1729e`.
- **Zero-env gates:** P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (`100.000%` Same top p); Q4 5k-tok KLD `-0.000000` (`100.000%` Same top p).
- **New All-Time Records (single-binary ABBA):**
  - **Qwen3.6:** `tg128@d1024` **193.58 ± 0.26 / 193.54 ± 0.14 t/s** vs `185.17 / 185.92` OFF (**+8.0 t/s / +4.3%**); **632.0 GB/s = 50.6% of MI210 1,250 GB/s ceiling**. `rocprofv3` launches `36,846 -> 34,961` (`-29 launches/tok`; 1,885 triple GEMVs at `10.06 us` eliminated `q8m1_gemv_pair` from top-15); total GPU time `714.88 ms` (all-time low).
  - **Qwen4:** `tg128@d1024` **143.62 ± 2.13 t/s** (**542.3 GB/s** whole-model eff HBM BW, **2.14x** unfused 67.1 t/s); total GPU time `917.58 ms` (all-time low).
- **Receipt:** EIR@67c53924e. **In parallel:** Wave 14B-Fix (HIP-graph-safe all-WG `mix8/cmix8`) finishing.

## Wrap-Up #33 — S1 Pure-GPU Wave 14B-Fix Split Discovery & Qwen4 Record 145.34 t/s; EIR@704da7c4f

- **Champion `5eca1729e` (`W14B=0`) new all-time Qwen4 record:** `tg128@d1024` **145.34 ± 1.47 t/s** (**548.8 GB/s** whole-model eff HBM BW, **2.17x** unfused 67.1 t/s); total GPU time **908.48 ms** (all-time low).
- **Wave 14B-Fix** (ordinary launch + atomic generation barrier): HIP-graph replay 0 faults; P8 8/8; Q4 5k-tok KLD `-0.000000`; `T=1` greedy 32-tok exact parity.
- **`rocprofv3` split:** BF16 `21.37 -> 19.56 us` (**-1.81 us / -8.5%** win); Q8_0 `15.12 -> 17.76 us` (+2.64 us regression). Narrowed to BF16-only; ABBA on MI210 in progress.
- **Receipt:** EIR@704da7c4f. **In parallel:** Wave 16B (3-way piggyback GEMV extension to Q4 + remaining 11 Q36 layers) running.

## Wrap-Up #34 — S1 Pure-GPU Wave 14B-Fix BF16-only Declined Receipt; EIR@9b7e5ef82

- **Wave 14B-Fix BF16-only** ABBA on Qwen4: BF16 `coop14b` itself dropped `21.37 -> 19.75 us`, but its 132-WG L2 footprint pushed the following `k_q4hc_mix8<Q8_0>` from `15.12 -> 19.15 us` (**+4.03 us**); net GPU time `908.48 -> 919.99 ms`, ABBA `141.1 -> 139.5 t/s`. Cleanly declined & reverted to Champion `5eca1729e`.
- **Receipt pushed:** EIR@9b7e5ef82. **Awaiting:** Wave 16B (3-way piggyback GEMV extension to Q4 + remaining 11 Q36 layers).

## Wrap-Up #35 — S1 Pure-GPU Champion 5eca1729e P3 np=1 (d1k/d32k) + MTP Sweeps; EIR@2291b5a86

- **Qwen3.6 (zero env vars, P3 Server `np=1`):** `d1k` **188.04 t/s** (`pp` 2,966.9); `d32k` **156.24 t/s** (`pp` 3,728.9) — **new all-time server record**, **+32.6%** vs pre-Wave-10C 117.87. MTP d=1/2/3 = 167.99 / 181.76 / 187.27 t/s.
- **Qwen4 (same config):** `d1k` **129.95 t/s** (`pp` 2,202.7); `d32k` **80.84 t/s** (`pp` 2,580.0). MTP d=1/2/3 = 128.75 / 129.64 / 121.40 t/s.
- **Receipt pushed:** EIR@2291b5a86. **Awaiting:** Wave 16B (3-way piggyback GEMV extension to Q4 + remaining 11 Q36 layers).

## Wrap-Up #36 — S1 Pure-GPU Wave 16B Unified v12 Champion d31ccb7a6 (40/40 piggyback GEMV); EIR@be20c2326

- **Wave 16B** (`d31ccb7a6`; 40/40 piggyback GEMV on both Qwen4 [30 BF16 appends + 10 Q8 triples] and Qwen3.6 [40 Q8 triples]; 0 new spills across 480 specializations) committed and `s1-v12-candidate-20261204` cleanly fast-forwarded (`1a779556a..d31ccb7a6`).
- **Zero-env gates:** P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (`100.000
## Wrap-Up #36 — S1 Pure-GPU Wave 16B Unified v12 Champion d31ccb7a6 (40/40 piggyback GEMV); EIR@be20c2326

- **Wave 16B** (`d31ccb7a6`; 40/40 piggyback GEMV on both Qwen4 [30 BF16 appends + 10 Q8 triples] and Qwen3.6 [40 Q8 triples]; 0 new spills across 480 specializations) committed and `s1-v12-candidate-20261204` cleanly fast-forwarded (`1a779556a..d31ccb7a6`).
- **Zero-env gates:** P8 8/8 PASS; Q36 10k-tok KLD `-0.000000` (`100.000%` Same top p); Q4 5k-tok KLD `-0.000000` (`100.000%` Same top p); `T=1` greedy 32-tok exact parity PASS on Q4 and Q36.
- **All-Time Records (single-binary ABBA):**
  - **Qwen4:** `tg128` `137.7 -> 143.77 ± 0.15 t/s` (+6.0); `tg128@d1024` **146.21 ± 1.63 t/s** (**552.1 GB/s = 44.2%** of ceiling, **2.18x** unfused 67.1 t/s); `rocprofv3` launches `43,826 -> 41,226` (**-40.0/tok**, 40/40 layers); total GPU time **902.24 ms** (all-time low).
  - **Qwen3.6:** `tg128` `186.8 -> 194.08 ± 0.70 t/s` (+7.2); `tg128@d1024` **195.43 ± 2.59 t/s** (**638.1 GB/s = 51.0%** of MI210 ceiling); `rocprofv3` launches `36,846 -> 34,246` (**-40.0/tok**, 40/40 layers); total GPU time **701.52 ms** (all-time low).
- **Receipt:** EIR@be20c2326. **In progress:** final unified v12 `d31ccb7a6` P3 6-cell + MTP promotion verification on MI210; rebuilding `s1-v12-candidate-20261204/build-hip`.

## Wrap-Up #37 — S1 Pure-GPU Unified v12 Champion d31ccb7a6 Qwen4 Full P3 6-Cell Records + MTP; EIR@c17c4ef97

- **Qwen4-35B-A3B-Q8_0 P3 Server 6-Cell Matrix** (zero env vars; all 6 cells ok; **NEW ALL-TIME RECORDS**):
  - `d1k np=1`: **137.29 t/s** (+52.3% vs pre-Wave-6 90.17; +7.0 vs b0ed9220c 130.31); **518.4 GB/s** server eff BW; `pp` 2,235.8 t/s.
  - `d32k np=1`: **83.76 t/s** (+23.8% vs 6ede0b1fc 67.68); `pp` 2,574.4 t/s.
  - `d1k np=4`: 47.40/slot (189.6 t/s agg, +59.4% vs pre-Wave-6); `d1k np=8`: 25.23/slot (201.9 t/s agg).
  - `d32k np=4`: 10.39/slot; `d32k np=8`: 5.76/slot (+24.9% vs pre-Wave-6 4.61).
- **Qwen4 MTP `d1k`:** d=1 130.52, d=2 136.14, d=3 122.26 t/s.
- **Receipts pushed:** EIR@c17c4ef97. **In progress:** PID-chained Q36 v12 `d31ccb7a6` P3 6-cell + MTP on MI210, alongside Wave 17A (4-way quad piggyback GEMV, targeting 200+ t/s Q36).

## Wrap-Up #38 — S1 Pure-GPU Unified v12 Champion d31ccb7a6 Qwen3.6 Full P3 6-Cell Records + MTP; EIR@2d9222f14

- **Qwen3.6-35B-A3B-MTP-Q8_0 P3 Server 6-Cell Matrix** (zero env vars; all 6 cells ok; **NEW ALL-TIME RECORDS ACROSS EVERY CELL**):
  - `d1k np=1`: **190.71 t/s** (**+24.3%** vs 6ede0b1fc 153.47); **622.7 GB/s** HTTP server eff BW (first >190 t/s on server); `pp` 2,962.2 t/s.
  - `d32k np=1`: **156.48 t/s** (**+32.8%** vs 6ede0b1fc 117.87); `pp` 3,708.0 t/s.
  - `d1k np=4`: 73.83/slot (**295.3 t/s agg**); `d1k np=8`: 38.01/slot (**304.1 t/s agg**).
  - `d32k np=4`: 22.34/slot (+15.6%); `d32k np=8`: 11.71/slot (+26.9% vs pre-Wave-6 9.23).
- **Qwen3.6 MTP `d1k`:** d=1 167.84, d=2 184.08, d=3 187.75 t/s.
- **Receipts pushed:** EIR@2d9222f14. **Awaiting:** Wave 17A (4-way quad piggyback GEMV, targeting 200+ t/s on Q36).

## Wrap-Up #39 — S1 MI210 Wave 17A: 4-way Quad Piggyback GEMV on Q36 GDN (committed a61802472; EIR@ec4ec35ee)

- **Commit:** `a61802472` on `s1-qwen4-hip-fuse-20261204`. Quad piggyback GEMV (qkv+z+alpha+beta) on Q36 GDN layers, gated by `GGML_HIP_Q8MF_QUAD_W17A=1` (default ON).
- **Gates:** P8 `8/8` PASS. Q36 10k KLD `-0.000000` (100.000% Same top p, max 0.000065). Q4 5k KLD `-0.000000` (100.000% Same top p, max 0.000058). T=1 greedy 32-tok parity EXACT_PASS on Q36 and Q4.
- **Perf (Q36):** launches/tok `34,246 -> 32,296` (-30.0). GDN projections `62.63 -> 58.06 ms` (-71.4 us/tok). llama-bench tg128 d=0 `196.42-196.92 t/s` (vs 191.33-195.76 OFF); d=1024 `198.04-198.56 t/s`. Whole-model effective HBM BW `648.3 GB/s` = 51.9% of MI210 1,250 GB/s ceiling.
- **Q4:** already merges wqkv_z at load time, so W16B already ran 4-way (23.46 us); no change from 17A.

## Wrap-Up #40 — S1 MI210 Wave 17E/17G Declines + Wave 17D/17F Diagnostics; EIR@d3e19f6fd

- **Wave 17E DECLINED & REVERTED** to `a61802472`: deferred S_new store + CTAS=1 A/B on `gdn_sublayer_cuda`. Gates: P8/KLD `-0.000000`, greedy EXACT_PASS. Cut gdn 14.02 -> 12.83 us (326.9 GB/s) and lifted Q36 d=0 to 198.27 t/s, BUT spilled L2 writeback backpressure onto the following `ssm_out` (+0.77 ms) and regressed Q4 (-0.7 to -1.2 t/s).
- **Wave 17G DECLINED pre-GPU:** disassembly confirmed `aiter::topksoftmax_4x256x8` is already 1-wave / 0-LDS / 24-VGPR hand-tuned GCN ASM; no standalone `topksoftmax_256x8` gain.
- **Wave 17D (T=4 batched/MTP profile):** Q4 T=4 time 29.6% in `k_q4hc_mix6` (Q8_0 69.0 us = 65.1 GB/s = 5.2% of ceiling; BF16 58.9 us = 143.5 GB/s). Q36 T=4 time 22.6% in unfused `mul_mat_vec_q` + prequant.
- **Wave 17F root cause:** Q4 346.4 us/tok mid-graph dead GPU idle gap = CPU-side `get_rows` on the 10.7 GiB IQ4_NL `per_layer_tok_embd` between layer 0 MoE and layer 1 PLE. Zero-VRAM host-input fix (Wave 17F-Fix) now gating on MI210.

## Wrap-Up #41 — S1 MI210 Wave 17F-Fix DECLINED & REVERTED; EIR@3ba7eb756

- **Wave 17F-Fix DECLINED & REVERTED** to `a61802472`: host-side IQ4_NL PLE gather in `llm_graph_input_ple::set_input`.
- **Mechanism confirmed, win not realized:** eliminated the 346.4 us/tok mid-graph GPU idle gap (wall 7061.3 -> 6719.3 us == busy), but the CPU gather simply moved to pre-graph `set_input`. Net only +0.18..0.44 t/s vs warm OFF_2 144.42 (-> 144.60-144.86 t/s), with -30 t/s on pp512.
- **Quality drift:** Q4 KLD 0.016898, 94.353% Same top p. Rejected.
- **Next:** gating Wave 17I-B (rope+set_rows F16 fusion) and Wave 17J-Inline (dense M=2..8 inline MF6) on MI210.

## Wrap-Up #42 — S1 MI210 Wave 17I-B & Wave 17J-Inline DECLINED; EIR@564e26c84

- **Wave 17I-B (F16 SET_ROWS fusion into `k_rms_norm_mul_rope_multi_256`) DECLINED & REVERTED** to `a61802472`: KLD shifted (Q36 0.002564, Q4 0.015673) and `k_rms_norm_mul_rope_multi_256` slowed +75 us/tok. Q36 194.6 -> 191.0 t/s, Q4 144.7 -> 141.6 t/s.
- **Wave 17J-Inline (dense M=2..8 inline MF6 quantization) DECLINED & REVERTED:** per-WG inline quantization regressed Q36 pp4@d1024 300.7/298.6 -> 281.6/283.9 t/s (-17 t/s); Q4 pp4@d1024 194.1 -> 185.3 t/s.
- **Now gating:** Wave 17H-b (Q4 8 KB LDS MoE combine folded into `cmix8<Q8_0>`; 0 spills, occ=4, -37..38 launches/tok) and Wave 18B-Norm (Q36 512T `k_q36_moe_norm_w13b_512`) on MI210.

## Wrap-Up #43 — S1 MI210 Wave 18B-Norm Committed + Wave 17H-b Declined; EIR@a2a61007a

- **Wave 18B-Norm COMMITTED** on `s1-qwen4-hip-fuse-20261204` as `4a34c1d9a`: 512-thread `k_q36_moe_norm_w13b_512` (gated by `GGML_HIP_Q36_MOE_NORM_W18B=1`) issuing all 13 float4 loads upfront.
- **Gates:** P8 PASS. Q36 10k KLD `-0.000000` (100.000% Same top p). Greedy EXACT_PASS.
- **Perf (Q36):** `k_q36_moe_norm` 7.27 -> 6.32 us (-38.2 us/tok). Q36 GPU busy 4,945.6 -> 4,919.4 us (203.3 t/s GPU-only).
- **Wave 17H-b (8 KB LDS MoE combine folded into `cmix8<Q8_0>`) DECLINED & REVERTED:** bit-exact (KLD `-0.000000`, launches/tok 535 -> 497), but 128 WGs redundantly loading 8 experts (64 KB) added 8 MB/layer L2 traffic (+182 us/tok). Q4 145.1/144.0 -> 142.5/141.5 t/s.
- **Now gating:** Wave 18B-FA (`flash_attn_combine` + `sigmoid_mul` + `q8_preq`) and Wave 17B (SLC non-evicting L2 weight streaming, bitmask 1/2/4/7) on MI210.

## Wrap-Up #44 — S1 MI210 Q36 200.89 t/s Milestone + Wave 18B-FA & 17B Declined; EIR@756403e1d

- **MILESTONE (committed `4a34c1d9a`, Wave 17A + Wave 18B-Norm):** Qwen3.6-35B-A3B-MTP-Q8_0 crossed 200 t/s on MI210. llama-bench tg128 @ d1024 = 199.56 / 200.89 ± 1.59 t/s. Whole-model effective HBM BW 655.9 GB/s = 52.5% of the 1,250 GB/s ceiling. GPU busy down to 4,830.3 us/tok (207.0 t/s GPU-only). `k_q36_moe_norm_w13b_512` = 5.65 us (-64.8 us/tok vs 290.8 us).
- **Wave 18B-FA (`flash_attn_combine` + `sigmoid_mul`) DECLINED & REVERTED:** passed P8, KLD -0.000000, greedy EXACT_PASS. But CONT(gate) was not adjacent to FLASH_ATTN_EXT->RESHAPE in the scheduled graph, so the fusion matcher never fired.
- **Wave 17B (SLC non-evicting L2 weight streaming) DECLINED & REVERTED:** SLC=1 slowed HC (+2.31 us cmix8, +1.14 us mix8). SLC=2/4/6 regressed Q36 (200.2 -> 196.8-198.6 t/s).
- **Now gating on MI210:** Wave 18A (MoE early activation staging to fix the s_waitcnt drain on the #1 bottleneck) and Wave 17D-HC-Fix (0-spill, 56/56 bitwise-exact T=2..8 Q4 HC).

## Wrap-Up #45 — S1 MI210 Unified v12 Champion c52182442 (Wave 18A + Wave 17D-HC-Fix); EIR@258d4cb66

- **NEW UNIFIED v12 CHAMPION `c52182442`** committed on `s1-qwen4-hip-fuse-20261204` and fast-forwarded `s1-v12-candidate-20261204` (`d31ccb7a6..c52182442`).
- **Wave 18A COMMITTED** (`GGML_HIP_MOE_W18A=1`): `mmq-q8-m1.cu` early activation staging fixes the s_waitcnt drain. Gates: P8 PASS, Q36/Q4 KLD `-0.000000` (100.000% Same top p), greedy EXACT_PASS. MoE w64 20.65 -> 20.27 us (992 GB/s); hw16 10.47 -> 10.29 us (977 GB/s).
- **Perf (Q36, Wave 18A):** GPU busy down to 4,771.0 us/tok (209.6 t/s GPU-only). ALL-TIME RECORDS: d=0 `202.35 ± 1.46` t/s; d=1024 `204.59 ± 1.22` t/s. Whole-model effective HBM BW `668.0 GB/s` = 53.4% of the 1,250 GB/s ceiling.
- **Wave 17D-HC-Fix COMMITTED** (`GGML_HIP_Q4HC_T28_W17D=1`): `qwen4-hc-fuse.cu` 0-spill, <=122 VGPR, occ=4 `k_q4hc_mix17` for T=2..8. Gates: 56/56 direct GPU bitwise PASS vs mix6; strict `-b 4 -ub 4` Q4 KLD `-0.000001` (100.000% Same top p, 0.001% RMS dp).
- **Perf (Q4, Wave 17D-HC-Fix):** T=4 HC Q8_0 69.0 -> 39.12 us (-43.3%, 65 -> 115 GB/s); BF16 58.9 -> 37.18 us (-36.8%, 144 -> 227 GB/s). Total T=4 GPU 4,551 -> 3,878 ms (-14.8%). pp3 168 -> 191.5 t/s; pp4 181.8/195.7 -> 225.6 t/s (+15-24%); pp8 266.8/269.7 -> 327.7 t/s (+22.2%).
- **Now gating on MI210:** Wave 18C (Q4HC T=1 <=100 WGs single-wave co-resident on 104 CUs; 96/86 VGPRs, occ=5) and Wave 18E-RoPE (8-line powf hoist, -58% ISA).

## Wrap-Up #46 — S1 MI210 NEW CHAMPION bdb278b11 (Wave 18C + Wave 18E-RoPE); EIR@c57d0ebef

- **NEW CHAMPION `bdb278b11`** committed on `s1-qwen4-hip-fuse-20261204`. Gates: P8 PASS, Q36 10k KLD `-0.000000`, Q4 5k KLD `-0.000000`, Q4 greedy EXACT_PASS.
- **Wave 18C** (`qwen4-hc-fuse.cu`: 132 down + 64 up WGs filling all 104 MI210 CUs; 96/86 VGPRs, occ=5, 0 spills; `GGML_HIP_Q4HC_W18C=1`): Q4 ABBA d=0 142.3/142.7 -> 143.8/145.81 ± 0.42 t/s (+3.1 t/s); d=1024 145.6/145.6 -> 147.6/149.68 ± 2.06 t/s. **New all-time Qwen4 record:** 565.2 GB/s whole-model effective HBM BW = 45.2% of MI210 ceiling; 2.23x the original unfused 67.1 t/s. GPU busy 6,624.8 us/tok.
- **Wave 18E-RoPE** (`rope.cu` 8-line powf hoist out of 8 divergent M-RoPE branches; gfx90a ISA 2077 -> 864 lines, 7 -> 1 `v_exp_f32`): `k_rms_norm_mul_rope_multi_256<64>` Q4 181.9 -> 114.1 us/tok (-67.8, 5.70 us/call); Q36 148.0 -> 96.8 us/tok (-51.2, 4.84 us/call).
- **Running now:** full Q4 P3 server benchmark (np=1/4/8, d1k/d32k) + MTP (d=1/2/3) on `bdb278b11`; Wave 19A (q8mf6 ISA) and Wave 19B (FA256 Q4 vs Q36 ISA) on spare cores. Results pending; no serving numbers recorded here yet.

## Wrap-Up #47 — S1 MI210 Qwen4 champion bdb278b11 Official P3 6-Cell + MTP Showcase; EIR@2920cfa2a

- **Qwen4-35B-A3B-Q8_0 official P3 6-cell + MTP d=1..3** on champion `bdb278b11` (Waves 18A + 17D-HC-Fix + 18C + 18E-RoPE, zero env vars).
- **d1k:** np=1 = 144.70 t/s (+7.41 vs d31ccb7a6 137.29; +60.5% vs pre-W6; 546.4 GB/s live server eff HBM BW; pp 2,249). np=4 = 57.40/slot (229.6 agg; +21.1% vs 47.40; +93.0% vs pre-W6). np=8 = 31.92/slot (255.4 agg; +26.5% vs 25.23; +94.6% vs pre-W6).
- **d32k:** np=1 = 87.93 t/s (+5.0% vs 83.76; +29.9% vs pre-W6; pp 2,585). np=4 = 11.06/slot (+6.5% vs 10.39). np=8 = 5.35/slot (+16.1% vs pre-W6).
- **MTP d1k:** d=1 = 141.40 t/s (+10.88 vs 130.52; 96.1% acc; AL=1.96). d=2 = 132.62 (67.8%; AL=2.36). d=3 = 130.51 (+8.25 vs 122.26; 55.0%; AL=2.66).
- **Running now:** official Q36 P3 6-cell + MTP on `bdb278b11`, while Wave 19A (q8mf6 ISA diff) finishes verification. Q36 results pending.

## Wrap-Up #48 — S1 MI210 LIVE-SERVER 200.38 t/s MILESTONE on champion bdb278b11; EIR@9b005034f

- **HISTORIC LIVE-SERVER MILESTONE** on champion `bdb278b11` (zero env vars): Qwen3.6-35B-A3B-MTP-Q8_0 official P3 6-cell + MTP d=1..3.
- **d1k:** np=1 = 200.38 t/s (+9.67 vs d31ccb7a6 190.71; +30.6% vs pre-W6 153.47; pp 2,965); 654.2 GB/s live HTTP server eff HBM BW = 52.3% of MI210 ceiling. np=4 = 74.73/slot (298.9 agg). np=8 = 41.57/slot (332.6 agg; +9.4% vs 304.1 agg).
- **d32k:** np=1 = 162.98 t/s (+6.50 vs 156.48; +38.3% vs pre-W6 117.87; pp 3,738). np=4 = 22.17/slot. np=8 = 10.44/slot.
- **MTP d1k:** d=1 167.86, d=2 179.41, d=3 183.73 t/s (63.9% acc, AL=2.92).
- **Now gating Wave 19A** on MI210: `mmq-q8-mf.cu` activation-first staging + paired loops to fix partial prefetch drains across 33.7% of Q36 and 23.7% of Q4 (0 spills, 8 waves/SIMD).

## Wrap-Up #49 — S1 MI210 NEW CHAMPION e84ff5aae (Wave 19A); Q36 SMASHES 210 t/s; EIR@2b95ad926

- **NEW CHAMPION `e84ff5aae`** committed on `s1-qwen4-hip-fuse-20261204`. Wave 19A (`mmq-q8-mf.cu` activation-first staging + FMA-preserving paired loops; `GGML_HIP_Q8MF_W19A=1`; 0 spills, 8 waves/SIMD).
- **Gates:** P8 8/8 PASS. Q36 10k KLD `-0.000000` (100.000% Same top p). Q4 5k KLD `-0.000000`. T=1 greedy parity EXACT_PASS on Q36 and Q4.
- **Q36 (Wave 19A):** d=0 `207.05/207.54 ± 1.35` t/s (vs 201.8/204.7 OFF). d=1024 `210.08 ± 1.68` / `207.27 ± 1.29` t/s (vs 205.9/200.7 OFF). Whole-model effective HBM BW `685.9 GB/s` = 54.9% of the 1,250 GB/s ceiling. GPU busy -165.8 us/tok to `4,677.2 us/tok` (213.8 t/s GPU-only).
- **Q4 (Wave 19A):** d=1024 `147.01/148.79 ± 1.87` t/s (vs 146.51/145.11 OFF). GPU busy all-time low `6,565.8 us/tok`.
- **Per-op BW:** out-proj ksplit 11.79-11.83 us (756 GB/s). Quad GDN 22.89-23.29 us (1,175 GB/s). lm_head 381.7 us (1,415 GB/s). Q36 RoPE 4.74 us. Q36 moe_norm_512 5.41 us. Q4 HC cmix8 19.09 us, mix8 15.52 us.
- **Now gating Wave 19C-Patch** on MI210 (batched T=2..8 MoE 61->35 VGPR early staging + rope_multi prefill powf hoist).

## Wrap-Up #50 — S1 MI210 Wave 19C COMMITTED `3defc9754`; Wave 19D gating; EIR@5bfe383e6

- **Wave 19C committed** as `3defc9754` on `s1-qwen4-hip-fuse-20261204` (champion `3defc9754`): batched T=2..8 MoE Wave 18A early staging (61->35 VGPRs; `GGML_HIP_MOE_T28_W19C=1`) + rope_multi prefill powf hoist (8 divergent branches -> 1).
- **Gates:** P8 8/8 PASS. Q36 / Q4 `-b 512` KLD `-0.000000` (100.000% Same top p). Matched strict `-b 4 -ub 4` KLD `0.000000` Q36 / `-0.000001` Q4 (100.000% Same top p).
- **T=4 rocprofv3:** Q36 MoE hw16 27.20->25.82 us (-5.1%); w64 53.66->53.02 us (-20.8 ms total Q36 T=4 MoE). Q4 MoE w64 55.28->53.69 us; hw16 26.90->26.55 us.
- **Now gating Wave 19D** on MI210 (Q4 T=2..8 `k_q4hc_mix17` 8-row down tiles: 68->132 down WGs; Q8_0 116->88 VGPRs, occ 4->5; BF16 78 VGPRs, occ 6; 0 spills across all 14 variants).

## Wrap-Up #51 — S1 MI210 Wave 19D COMMITTED `a98fb77dd`; EIR@dc3ff3f6c

- **Wave 19D committed** as `a98fb77dd` on `s1-qwen4-hip-fuse-20261204` (champion `a98fb77dd`): Q4 T=2..8 `k_q4hc_mix17` 8-row down tiles (`GGML_HIP_Q4HC_T28_W19D=1`; 68->132 down WGs; Q8_0 116->88 VGPRs, occ 4->5; BF16 78 VGPRs, occ 6; 0 spills across all 14 variants).
- **Gates:** P8 8/8 PASS. Q4 `-b 512` KLD `-0.000000` (100.000% Same top p). Matched strict `-b 4 -ub 4` KLD `-0.000001` (100.000% Same top p).
- **Perf (ABBA, monotonic win across all four T sizes):** pp2 142.2->143.4, pp3 192.3->193.6, pp4 226.8->227.5, pp8 328.7->331.2 t/s. Q4 T=4 total GPU time all-time low `3,851.5 ms` (-15.4% vs pre-W17D 4,551 ms).
- **Now running:** full ROCm0 `test-backend-ops` certification on `a98fb77dd`, while Wave 20A (512T Q4 `combine_w7`) and Wave 20B (Q4HC up-pass CU-fill & 2-stage K-loop ISA) complete on spare cores.

## Wrap-Up #52 — S1 MI210 ROCm0 test-backend-ops CERTIFIED on champion a98fb77dd (Waves 16A..19D); EIR@a481b22a8

- **Certification:** ROCm0 `test-backend-ops` on `a98fb77dd`, covering Waves 16A..19D.
- **100.0% PASS (1,732/1,732)** across all touched ops: TOPK_QSA 4/4, LIGHTNING_INDEXER 96/96, GATED_DELTA_NET 329/329, RMS_NORM 21/21, ROPE 428/428 (certifies Wave 18E+19C powf hoists), MUL_MAT_ID 854/854 (certifies Wave 18A+19C MoE).
- **FLASH_ATTN_EXT:** 4,289/4,326 PASS. All D=256/GQA/Q36/Q4 tests pass; 37 borderline ERR 0.0007-0.0010 (> 0.0005) sit on untouched hsk=192/hsv=128 MLA. Zero fattn* files modified since 1de00aa9b.
- **Now gating Wave 20A** (512T upfront-load Q4 `combine_w20a`; 67 VGPRs, 0 spills) and **Wave 20B** (256T 128-up-WG + 2-stage prefetch Q4HC; 94/86 VGPRs, occ=5, 0 spills) on MI210.

## Wrap-Up #53 — S1 MI210 Waves 20A/20B DECLINED & REVERTED at champion a98fb77dd; s1-v12-candidate fast-forwarded; EIR@3d6bc2818

- **Wave 20A** (`k_q4_moe_shexp_hc_combine_w20a`, 512T, 1..8 WG): 1WG +124 us/tok; 4/8WG tied `146.21` vs `146.22` t/s. P8/KLD/greedy parity PASS.
- **Wave 20B** (`k_q4hc_mix20b`, 128-up-WG 256T): `1501.1` vs `1400.1` us/tok, -1.3 t/s from 512 KB->1 MB partial traffic. P8/KLD/greedy parity PASS.
- **Decision:** Waves 20A and 20B both DECLINED & REVERTED cleanly at champion `a98fb77dd`.
- **Branch:** fast-forwarded `s1-v12-candidate-20261204` `c52182442..a98fb77dd`; both S1 worktrees synced at Unified v12 Champion `a98fb77dd`.
- **Receipt:** EIR@`3d6bc2818` (`data/s1-qwen4-hip-fuse/wave20ab_decline_20261205.json`).

## Wrap-Up #54 — S1 MI210 Qwen3.6 a98fb77dd Official P3 6-cell + MTP; EIR@100ca7b42

- **Official P3 (a98fb77dd):** d1k np=1 hit new live HTTP server record **201.84 t/s** (659.0 GB/s, up from 200.38 on bdb278b11). MTP d=3 **184.22 t/s** (AL=2.9234, +0.49 vs bdb278b11).
- **Matrix** (concurrent with Node-0 spare-core HIP builds/audits): d1k np=4 73.30/slot, np=8 30.97/slot; d32k np=1 149.56, np=4 17.46/slot, np=8 10.49/slot (d32k np=4/8 FlashAttention 3-6% HBM BW collapse under active Wave 22A emergency fix).
- **Parallel Wave 21/22 breakthroughs ready:** Wave 21A-Fix (GPU IQ4_NL GET_ROWS) + Wave 21C (fattn-vec sigmoid epilogue) compiling now; Wave 21D (128-WG 53-VGPR CTAS=4 GDN, 48/48 bitwise PASS); Wave 22B (Q4HC P0+P2+P3); Wave 22E (blk.1 PLE 37->1 launch fusion); Wave 22F (Q8_0 KV Wave 10C/11A GQA-4x port for d32k..1M).
- **Receipt:** EIR@`100ca7b42` (`data/s1-qwen4-hip-fuse/q36_p3_a98fb77dd_20261205.json`).

## Wrap-Up #55 — S1 MI210 Wave 21A-Fix committed; Waves 21C/21D/22B declined; Wave 22A root cause

- **Wave 21A-Fix COMMITTED (`d9ead5f30`, synced):** GPU IQ4_NL GET_ROWS + safe zero-env auto-VRAM PLE offload (10986 MiB IQ4_NL -> ROCm0 buffer 46723 MiB). Gates: P8 PASS (8/8), ROCm0 GET_ROWS 67/67 PASS, Q4 -b 4 KLD -0.000001 (100.000% Same top p, Max 0.000044), greedy EXACT_PASS. Monotonic ABBA Q4: d=0 142.44->144.57 / 147.94 (-mmp 0), d=1024 146.15->148.40 / **150.73** (= 569.2 GB/s, new Q4 peak!).
- **Declined & Reverted:** Wave 21C (FA sigmoid epilogue), Wave 21D, Wave 22B.
- **Wave 22A root cause + Wave 23/24B now gating:** proved server drops were prefill-decode head-of-line blocking (Slot 7 decoded Q4 / Q36) while Q4 TBD came from CPU-only QSA pooled indexer key cache (TBD) recomputing all TBD blocks every token. Now gating Wave 24B (fused MoE router+topk TBD launches/tok) + Waves 23A/23B/23C (GPU QSA pooled-key cache + TBD KV GQA-4x + 130-WG).
- **Receipt:** EIR@`985c2f0c8` (`data/s1-qwen4-hip-fuse/wave21a_fix_d9ead5f30_and_declines_20261205.json`).

## Wrap-Up #56 — S1 MI210 Waves 23A+23B+23C committed; Wave 24B declined & reverted; EIR@c13809455

- **Waves 23A+23B+23C COMMITTED (`d104797e5`, s1-v12-candidate synced):** GPU QSA pooled-key cache (`LLAMA_QSA_IDXK_CACHE_GPU` default ON, `test-qsa-idxk-cache` bit-identical) + Q8_0 KV GQA-4x decode (`GGML_HIP_FA256_GQA_Q8`) + 130-WG qsa-sparse (`GGML_HIP_QSA_W23C`).
- **Long-context tg64 wins (MI210):** Q4 F16-KV d32k 84.58->92.39 (+9.2%), d64k 69.37->88.80 (+28.0%), d128k 55.05->76.86 (+39.6%, -5.16 ms/tok); Q4 Q8_0-KV d32k 94.15 / d64k 83.08 / d128k 74.72; Q3.6 Q8_0-KV d32k 180.42 (+20.8% vs F16 149.40), d64k 174.13 (+25.7%), d128k 152.19 (+42.3% vs F16 106.97).
- **Gates:** P8 PASS (8/8), Q3.6 20k Q8_0 KLD 0.000000 (100.000% Same top p, greedy EXACT_PASS), Q4/Q3.6 -b 4 KLD -0.000001/0.000000 (100.000%), Q4 20k KLD 0.004665 (below 0.005596 OFF-vs-OFF A/A floor).
- **Wave 24B (fused router+topk) DECLINED & REVERTED:** 14.16 vs 11.71 us/call; regressed Q36 208.9->198.8.
- **Next targets (d23k rocprof):** top 2 remaining O(L) costs are `k_cand_exact_refine` (632.6 us/tok, 1 CU) and `k_qsa_sparse_attn`+combine (736 us/tok, 54 GB/s). Waves 25C & 25D active now alongside Wave 24A/24C/25A MI210 gate.
- **Receipt:** EIR@`c13809455` (`data/s1-qwen4-hip-fuse/waves23abc_d104797e5_and_w24b_decline_20261205.json`).

## Wrap-Up #57 — S1 MI210 Wave 23A-Fix + Wave 24A committed; Waves 24C/25A declined & reverted; EIR@19672f7c5

- **Wave 23A-Fix + Wave 24A COMMITTED (`3dbfd9864`, s1-v12-candidate synced):**
  - **Wave 23A-Fix:** caught & fixed short_skip idxk regression (-13.8 t/s at d<=1024; `get_idxk_plan` broke HIP graph reuse every 4 tokens when n_kv<=2048). Restored Q4 d=0 to 146.74 t/s; new Q4 d=32k F16-KV peak 96.05 t/s (`test-qsa-idxk-cache` OK).
  - **Wave 24A** (`LLAMA_MTP_ZEROCOPY_H` default ON): zero-copy GPU-to-GPU h_nextn handoff for draft-MTP + Qwen4 catch-up fix. Bit-exact, 131 rounds / 93.89% accept (AL=1.9389). Q4 MTP d=1 131.58->134.52 t/s (+2.94 t/s, 1.081x->1.105x).
- **Declined & Reverted:** Wave 24C (blk.1 PLE fuse; KLD 0.013837 / greedy DIFF); Wave 25A (1-CU wave-hist slowed `k_cand_exact_refine` 632.6->749.6 us/tok).
- **Now gating 4-rocket MI210 wave:** Wave 25C (12-bit + 104-CU parallel top-k.cu) + Wave 25D (4-wave zero-LDS coalesced qsa-sparse + 64-WG combine) + Wave 26A (FA-vec pb==1 sigmoid epilogue) + Wave 26B (bit-exact paired K+V `k_set_rows_multi`).
- **Receipt:** EIR@`19672f7c5` (`data/s1-qwen4-hip-fuse/wave23afix_24a_3dbfd9864_and_declines_20261205.json`).

## Wrap-Up #58 — End-of-Week Session Handoff Checkpoint; champion 3dbfd9864; EIR@b139942b2

- **Champion Commit:** `3dbfd9864` (`s1-v12-candidate-20261204` CLEAN at `3dbfd9864`; `s1-qwen4-hip-fuse-20261204` committed at `3dbfd9864` with Waves 25C+25D+26A+26B gating in `/mnt/raid0/llm/tmp/s1-q4-fuse/wave25cd_26ab_gate/`).
- **Cumulative Verified Scorecard** (zero env vars, P8 8/8 PASS, touched backend-ops 1732/1732 + GET_ROWS 67/67 + `test-qsa-idxk-cache` OK, strict zero-KLD):
  - **Qwen3.6-35B-A3B-Q8_0 (3.265 GB/tok):** tg128 d1024 210.08 t/s (685.9 GB/s = 54.9% ceiling); live HTTP d1k np=1 201.84 t/s (659.0 GB/s); long-ctx Q8_0 KV (+W23B) d32k 180.42 / d64k 174.13 / d128k 152.19 t/s (+20.8%..+42.3% vs F16).
  - **Qwen4-35B-A3B-Q8_0 (3.776 GB/tok):** tg128 d1024 150.73 t/s (569.2 GB/s = 45.5% ceiling, 2.25x unfused 67.1 t/s; GPU IQ4_NL auto-VRAM PLE); long-ctx F16-KV (+W23A/23C) d32k 84.58->96.05 (+13.6%), d64k 69.37->88.80 (+28.0%), d128k 55.05->76.86 (+39.6%, -5.16 ms/tok); Q8_0-KV d32k 94.15 / d64k 83.08 / d128k 74.72; MTP d=1 (+W24A GPU zero-copy h_nextn) +2.94 t/s (1.105x, exact 93.89% accept).
- **Ready-to-Resume Next Session Queue** (all diffs pre-compiled on disk, zero wasted work):
  1. Check results of in-flight MI210 gate `/mnt/raid0/llm/tmp/s1-q4-fuse/wave25cd_26ab_gate/` (Wave 25C 12-bit/104-CU top-k.cu, Wave 25D 4-wave zero-LDS qsa-sparse.cu + 64-WG combine, Wave 26A FA-vec pb==1 sigmoid, Wave 26B bit-exact paired SET_ROWS) -> commit winners & sync s1-v12-candidate.
  2. Review Wave 27A (`/mnt/raid0/llm/tmp/s1-q4-fuse/wave27_a_mtp_d0_gap/`) to restore Q4 MTP d=0 from 121.7->145 t/s (unlocking ~160 t/s Q4 MTP d=1).
  3. Run steady-state concurrent long-ctx d32k/d64k np=1/4/8 + `--prefill-budget-decoding` benchmark via `/mnt/raid0/llm/tmp/s1-q4-fuse/bench_steady_longctx.py` (Wave 27B) and final P3 6-cell+MTP on both Q36 & Q4.
- **Receipt:** EIR@`b139942b2` (`data/s1-qwen4-hip-fuse/s1_session_handoff_3dbfd9864_20261205.json`).

## Wrap-Up #59 — S1 MI210 GRAND FINALE: Waves 25C+25D+26B COMMITTED (76ac532e2, BOTH Worktrees Clean & Synced!); Q4 d128k +74.7% (96.15 t/s)!; EIR@48807d03a

- **Committed Champion `76ac532e2`** (`s1-qwen4-hip-fuse-20261204` & `s1-v12-candidate-20261204` both clean & synced):
  - **Wave 25C (`top-k.cu`, 12-bit pass-1 + 104-CU parallel refinement, 0 spills):** slashed `k_cand_exact_refine` `632.6 -> <60 us/tok` (`>10x!`) and `k_cand_threshold` `153.3 -> 103.7 us/tok`.
  - **Wave 25D (`qsa-sparse.cu`, 4-wave zero-LDS coalesced attn + 64-WG parallel combine, 0 spills):** slashed `k_qsa_sparse_attn` `472.2 -> 227.7 us/tok` (`2.07x`) and `k_qsa_sparse_combine` `263.8 -> 62.9 us/tok` (`4.19x`).
  - **Wave 26B (`set-rows.cu`, bit-exact paired K+V `k_set_rows_multi`):** cut `k_set_rows` `88.5 -> 45.8 us/tok` (`-10` launches/tok on both Q3.6 & Q4; `SET_ROWS` 159/159 PASS, Q36/Q4 greedy `EXACT_PASS`).
  - **Wave 26A** (FA-vec pb==1 sigmoid) did not fire; cleanly reverted.
- **Qwen4 Long-Context `tg64` F16-KV Rocket Trajectory (Pre-W23 -> `76ac532e2`):**
  - `d=32,768`: `84.58` -> **`108.74 ± 0.43 t/s` (`+28.6%`!)**
  - `d=65,536`: `69.37` -> **`104.95 ± 1.06 t/s` (`+51.3%`!)**
  - `d=131,072`: `55.05` -> **`96.15 ± 1.30 t/s` (`+74.7%`!)**
  - `d=23k` `rocprofv3` total wall: `8,977.8 -> 8,097.5 us/tok` (`-880.3 us/tok` in one wave!).
- **Gates:** P8 `8/8` PASS, `SET_ROWS` `159/159` PASS, Q36/Q4 greedy `EXACT_PASS`, Q4 `20k` KLD `0.004662` (`98.222%` Same top p, below `0.005596` A/A floor).
- **Wave 27A/27B saved on disk:** 42-line `run_p3_gpu_matrix.py` `--spec-draft-n-max 0` fix (`/mnt/raid0/llm/tmp/s1-q4-fuse/wave27_a_mtp_d0_gap/wave27_a.diff`) + steady-state `d32k/d64k np=1/4/8` harness (`/mnt/raid0/llm/tmp/s1-q4-fuse/bench_steady_longctx.py`).
- **Receipt:** EIR@`48807d03a` (`data/s1-qwen4-hip-fuse/waves25cd_26b_76ac532e2_20261205.json`).

## Wrap-Up #60 — Wave 28 Hybrid Fanout Launch (Champion 76ac532e2; Q4 Prefill Gap -30.8%; EIR@b727dc4dc)

- **Session resumed at champion `76ac532e2`.** Recorded Q4 vs Q3.6 prefill baseline (`bdb278b11`): Q4 pp/slot `2,248.8` d1k / `2,584.7` d32k vs Q3.6 `2,964.8` / `3,737.6` = **-30.8% gap**.
- **Launched 9-stream aggressive hybrid fanout** (MI210 + Codex Sol/Terra + Claude Opus/Sonnet; all spare-core workers `HIP_VISIBLE_DEVICES=-1`):
  - **MI210:** pp2048 at d=0, 32k, 64k, 128k (F16 & Q8_0 KV) + `rocprofv3` pp2k/pp24k Q4 vs Q3.6; W2 build sync at `76ac532e2`.
  - **Prefill & d128k:**
    - Wave 28A (Codex Sol high): Q4 -30% prefill audit.
    - Wave 28B-2 (Opus): unused O(L) dense QSA mask elision.
    - Wave 28D (Opus): fused QSA indexer score, 60 -> 10 launches.
    - Wave 28E (Codex Sol): incremental O(1) `set_input_qsa`.
  - **Short-ctx & HC:**
    - Wave 28B-1 (Sonnet): fix Wave 24C blk.1 PLE KLD 0.0138.
    - Wave 28C (Codex Terra): opt-in load-time BF16->Q8_0 HC quant, -158 MB/tok.
    - Wave 28F (Sonnet): fix Wave 26A FA-vec pb==1 sigmoid guard.
- **Receipt:** EIR@`b727dc4dc` (`data/s1-qwen4-hip-fuse/wave28_fanout_launch_20261205.json`).

## Wrap-Up #61 — Champion 76ac532e2 pp2048 Matrix; Wave 28C/28F Compiled; 4 Diffs Queued (EIR@564753a1d)

- **Apples-to-apples pp2048 matrix** (MI210, `-b 2048 -ub 2048`, champion `76ac532e2`):
  - **Q4 F16 KV:** d0 `3092.70` / d32k `2231.64` / d64k `2105.16` (**+6.4%** vs Q3.6 `1978.63`) / d128k `1790.99` (**+55.5%** vs Q3.6 `1151.53`).
  - **Q4 Q8_0 KV:** d0 `3043.44` / d32k `2089.24` / d64k `1925.93` / d128k `1493.42` (**+7.5%** vs Q3.6 `1389.26`).
  - Short-ctx gap remains: **-15.9%** (d0) / **-20.7%** (d32k).
- **Wave 28C (Codex Terra, `wave28_c_hc_q8.diff`) compiled:** opt-in `LLAMA_Q4_HC_BF16_TO_Q8=1` converts 80 FFN BF16 HC matrices to Q8_0. Pending MI210 KLD + speed gate.
- **Wave 28F (Claude Sonnet, `wave28_f_fa_sigmoid.diff`) compiled:** FA sigmoid epilogue in 18B/21C/26A never fired because the VIEW of external Q|gate was rejected by `ggml_can_fuse_subgraph`. Fix: 6-node `ggml_can_fuse_subgraph_ext`. Pending MI210 gate.
- **Queue:** all 4 ready diffs (28B-2, 28C, 28D, 28F) queued for immediate MI210 gating right after task-3107 rocprofv3 finishes.
- **Receipt:** EIR@`564753a1d`.

## Wrap-Up #62 — rocprofv3 Q4 vs Q3.6 Prefill Traces on 76ac532e2; W2 Rebuilt; Wave 28A Audit; Wave 29A/B/C Running (EIR@fff090374)

- **task-3107 rocprofv3 Q4 vs Q3.6 prefill** (champion `76ac532e2`): pp2k Q4 `1080.30` ms vs Q3.6 `847.77` ms; pp24k Q4 `8777.90` ms vs Q3.6 `6348.75` ms (**+2429 ms gap**). Four smoking guns:
  1. **ck_tile fallback:** Q4 drops from ck_tile (0.89 ms / 6.24 ms per call) to slow `flash_attn_ext_f16` (3.00 ms at 2k, 15.14 ms at 24k = **1060.13 ms / 12.1% of pp24k**).
  2. **QSA sparse attention:** `k_qsa_sparse_attn_w25d` prefill **475.74 ms** (11.89 ms/call) + `k_top_k_radix` **85.13 ms**.
  3. **QSA score expand+transpose+mask:** `cpy_scalar_transpose` 106.8 ms + `k_bin_bcast` 121.6 ms (~46 GiB/chunk at d128k).
  4. **F32<->BF16 HC convert:** `convert_unary` **40.05 ms** on pp2k (241 ms on pp24k).
- **task-3108 W2** (`s1-v12-candidate-20261204`) rebuilt cleanly at `76ac532e2`.
- **task-3109 Wave 28A** (Codex Sol high) completed M=2048 prefill audit (`prefill_audit.md` + `ple_gated_default.diff`).
- **Active:** MI210 gating Wave 28B-2 + 28D + 28F + 28C on W1. Wave 29A (Opus, ck_tile fix), 29B (Opus, qsa-sparse prefill), 29C (Codex Sol, QSA expand+transpose+mask fusion) running in parallel.
- **Receipt:** EIR@`fff090374`.

## Wrap-Up #63 — Wave 29A-R2 Q4 QSA Sparse Controls Compiled; Wave 28 Gating Running; Wave 29D Launched (EIR@9991a7c15)

- **Wave 29A-R2 (Codex Sol, `wave29_a_ck_tile_q4.diff`) compiled cleanly** (gfx90a host+device; `git apply --check` OK): adds HIP global/prefill QSA sparse ratio controls (ratio=1 admits L=4096, attacking the 1060 ms 2k<L<16k dense rocWMMA fallback) plus an opt-in dense MFMA override.
- **Wave 28B-2+28D+28F+28C built cleanly on W1** and already passed `-b 4` KLD (Q4 `100.000%` Same top p, Max `0.000044`; Q3.6 `100.000%` Same top p, Max `0.000049`). Full P8 + 20k KLD + per-feature ABBA running on MI210 (task-3191).
- **Wave 29D (Codex Sol) launched**, attacking the BF16 HC conversion seam (`convert_unary` 40.05 ms pp2k / 241 ms pp24k) alongside Wave 28E, 29B, 29C.
- **Receipt:** EIR@`9991a7c15`.

## Wrap-Up #65 — Wave 28E Incremental QSA Input Compiled; Wave 29F Launched on Q4 HC Fuse Mix8 (EIR@f271affdf)

- **Wave 28E (Codex Sol, `wave28_e_incr_qsa.diff`) compiled cleanly** (4 TUs). CPU tests PASS with `LLAMA_QSA_INCR_INPUT` default, `=0`, and `=1`; output byte-identical through 1M cells. The diff adds O(1) incremental `set_input_qsa` (opt-in `LLAMA_QSA_INCR_INPUT=1`), eliminating the per-decode-token CPU scan and full H2D upload: ~2.5 MB/tok at d128k, ~20 MB/tok at 1M.
- **Wave 29F (Claude Opus, high) launched** on `qwen4-hc-fuse.cu`, targeting `mix8<Q8_0>` (289 GB/s, 621 us/tok) and `cmix8<BF16>` (443 GB/s, 764 us/tok) to push Q4 short- and long-ctx decode toward Q3.6 parity. No MI210 gate result yet.
- **Receipt:** EIR@`f271affdf`.

## Wrap-Up #66 — Wave 29B/29C Compiled; Wave 29E Launched; Wave 29G Launched on concat_non_cont (EIR@1b830c4a9)

- **Wave 29B (Opus + Sonnet, `wave29_b_qsa_prefill.diff`, 432 lines) compiled cleanly** across all 10 F16+Q8_0 variants with 0 spills / 0 scratch; G=8 occ 3 for both F16 and Q8_0. Adds `GGML_HIP_QSA_PREFILL_W29B=1` (n_tokens>=16) with LDS-shared K/V across 8 Q heads.
- **Wave 29C (EIR@`45bd5ff1f`) compiled with 0 spills**: QSA prefill score expand + transpose + mask fusion. Estimated ~46 GiB/chunk of traffic at d128k.
- **Wave 29E launched** (12-bit prefill top-k).
- **Wave 29G (Claude Opus) launched**, attacking `concat_non_cont<unsigned int, 0>` (35.5–36.8 ms pp2k / 180–235 ms pp24k on both Q4 and Q3.6).
- **Receipt:** EIR@`1b830c4a9`.

## Wrap-Up #67 — Wave 29E Compiled; Wave 29H Launched on Q8_0-KV Decode; Wave 28 MI210 Checkpoints (EIR@9fd1e710a)

- **Wave 29E (Codex Sol, `wave29_e_prefill_topk.diff`) compiled cleanly** (0 spills, 216 CPU-model cases PASS, `git apply --check` OK): cuts prefill TOP_K from 5 full HBM scans (~50 GiB/chunk at d128k) to 2-3 scans with deterministic lowest-index tie-breaking. Opt-in `GGML_HIP_TOPK_PREFILL_W29E=1`.
- **Wave 29H (Codex Sol) launched:** fast Q8_0-KV decode in qsa-sparse w25d (dp4a + vectorized loads + occ 3+).
- **MI210 Wave 28 gate (task-3191) checkpoints:** P8 8/8 PASS; Q3.6 28F greedy EXACT_PASS; 28B-2 alone Q4 d131072 95.29 -> 96.78 t/s (+1.49 t/s). Continuing +28D/+28F/+28C/pp2048/Q3.6 ABBA.
- **Receipt:** EIR@`9fd1e710a`.

## Wrap-Up #68 — Wave 29G + 29D Compiled; Wave 28 MI210 ABBA Wins; Wave 29I Launched (EIR@43198bbdc)

- **Wave 29G (Opus, `wave29_g_concat_fast.diff`) compiled cleanly** (27-29 VGPRs, 0 spills, 6-shape CPU emulation 0 mismatches, +20 CONCAT tests): replaces the 32 KB-stride GDN concat transpose with 64x64 padded LDS tiles. Estimated -28..31 ms pp2k / -150..200 ms pp24k on both Q4 and Q3.6 (estimates, not yet measured).
- **Wave 29D (Codex Sol, `wave29_d_hc_bf16_seam.diff`) compiled cleanly** (3 .cu files, host and planner checks PASS): adds vectorized F32<->BF16 conversion and BF16-input HC mix-tail fusion. Targets 40.05 ms pp2k / 241 ms pp24k (targets, not yet measured).
- **MI210 Wave 28 live ABBA wins:** +28D Q4 d32k 109.85 -> 112.24 t/s (+2.39); d64k 105.63 -> 109.17 (+3.54). +28B-2 d128k 95.29 -> 96.78 (+1.49). +28F d0 133.14 -> 135.05; d1024 146.90 -> 148.52.
- **Launched:** Wave 29I (Opus, ssm_conv + GDN prefill) and an 11-diff Wave 29 rebase/compile verifier.
- **Receipt:** EIR@`43198bbdc`.

## Wrap-Up #69 — Wave 28 Combined Zero-KLD Live; Wave 29I Compiled; Wave 29 Rebase Bundle Ready (EIR@b19943625)

- **MI210 Wave 28 combined zero-KLD (28B-2 + 28D + 28F, task-3191 live):** Q4 F16-KV tg64 broke **103.01 +/- 0.68 t/s** at d131072 (+8.1% vs 76ac532e2, +87.1% vs pre-W23 55.05). d65536 110.75 (+59.7%), d32768 114.20 (+35.0%), d1024 150.21 t/s.
- **Wave 29I (Opus, `wave29_i_gdn_ssm_prefill.diff`) compiled cleanly** (0 spills across 10 templates, bit-exact): fixes the 37-load/37-waitcnt stall in `ssm_conv_long_token_f32` (est 302 -> 100 us = -12 ms pp2k / -120 ms pp24k on both Q4 and Q3.6; estimate, not yet measured).
- **Wave 29 Rebase Bundle (Sonnet, `wave29_bundle_on_w28.diff`, 2297 lines: 28E + 29A-R2 + 29B + 29C + 29D + 29E + 29G) passed hipcc gfx90a syntax-check on top of Wave 28,** ready for 0s-delay MI210 build+gate.
- **Receipt:** EIR@`b19943625`.

## Wrap-Up #70 — Wave 29H Compiled Stacked on 29B; Wave 28 pp2048 Gains; Wave 29F cand.o (EIR@3ac8d885a)

- **Wave 29H (Codex Sol, `wave29_h_qsa_q8_dp4a.diff`) compiled cleanly standalone AND stacked on Wave 29B** (0 spills / 0 scratch across 5 specializations). Optimizes Q8_0-KV decode in qsa-sparse w25d (`GGML_HIP_QSA_Q8_DP4A=1`): G=8 VGPRs 176 -> 108, occupancy 2 -> 4 (mean synthetic KLD 1.38e-5).
- **MI210 Wave 28 (task-3191) also boosted Q4 F16-KV prefill:** pp2048 @ d65536 2100.68 -> 2142.81 t/s (+2.0%); d131072 1785.28 -> 1849.63 t/s (+3.6%).
- **Wave 29F (Opus) compiled `cand.o` for `qwen4-hc-fuse.cu`;** Sonnet finisher (task-3279) is packaging `wave29_f_hc_w29f.diff` now.
- **Receipt:** EIR@`3ac8d885a`.

## Wrap-Up #71 — Wave 29F Compiled Clean (HC Grid-Barrier Removal); 10-for-10 Wave 29 Stack; Wave 28C Check (EIR@60f302e56)

- **Wave 29F (Opus + Sonnet, `wave29_f_hc_w29f.diff`, `GGML_HIP_Q4_HC_W29F=1`) compiled cleanly** (0 spills / 0 scratch, 298 lines). Removes the grid-counter barrier in `qwen4-hc-fuse.cu` via tagged-slot down->up pipelining: cmix8<BF16> VGPR 96 -> 72, occupancy 5 -> 7 (+40%); mix8<Q8_0> VGPR 86 -> 80, occupancy 5 -> 6 (+20%).
- **10-for-10 Wave 29 clean sweep:** all 10 diffs (28E, 29A-R2, 29B, 29C, 29D, 29E, 29F, 29G, 29H, 29I) stack cleanly with zero conflicts on top of Wave 28.
- **Wave 28C (opt-in BF16 -> Q8 HC) MI210 decode check:** only +0.6..0.9 t/s at d32k..128k, at 95.88% same-top-p; this is a lossy trade-off, not a bit-exact win.
- **Receipt:** EIR@`60f302e56`.

## Wrap-Up #72 — NEW CHAMPION 83a71a59f (QSA mask elide + fused QSA score + FA sigmoid fix); Mega Wave 29 Build Launched (EIR@81cd03d0a)

- **NEW CHAMPION `83a71a59f`** (synced to both W1 & W2): Wave 28B-2 (QSA mask elide) + 28D (fused QSA score, -60 launches) + 28F (fixed FA sigmoid epilogue). Wave 28C (BF16 -> Q8 HC) cleanly declined & reverted (lossy, 95.88% Same top p for minimal gain).
- **Verified MI210 gates:** P8 8/8 PASS; Q4 `-b 4` 100.000% Same top p (Max 0.000044); Q3.6 `-b 4` 100.000% (Max 0.000049); Q4 20k 97.939% (above 97.695% A/A floor); Q3.6 greedy EXACT_PASS.
- **Verified MI210 records on `83a71a59f`:**
  - Q4 F16 tg64: d1024=150.21, d32k=114.20 (+35.0% vs pre-W23), d64k=110.75 (+59.7%), d128k=103.01 (+8.1% vs 76ac532e2; +87.1% vs pre-W23).
  - Q4 pp2048: d64k=2142.81 (+2.0%), d128k=1849.63 (+3.6%).
  - Q3.6 F16 d1k=211.33 (**all-time record**); Q3.6 Q8_0 d32k=185.08, d128k=152.98 (**all-time record**).
- **Mega Wave 29 MI210 build + gate launched on W1:** all 10 diffs (28E, 29A-R2, 29B, 29C, 29D, 29E, 29F, 29G, 29H, 29I) on top of 83a71a59f.
- **Receipt:** EIR@`81cd03d0a`.

## Wrap-Up #73 — Mega Wave 29 Gates PASS on 83a71a59f; Wave 30A/30C Launched (EIR@b135db533)

- **Mega Wave 29 (all 10 diffs on `83a71a59f`):** built cleanly on first shot. Passed MI210 backend-ops & canary gates: CONCAT (incl. 20 new GDN tests) OK, SSM_CONV OK, TOP_K OK, P8 8/8 PASS. KLD & tg/pp ABBA running now (task-3298).
- **Wave 30A (Codex Sol):** compiled cleanly (0 spills / 0 scratch, 99 matcher checks PASS). `wave30_a.diff` extends Wave 28D QSA score fusion to T=2..8.
- **Finding:** Wave 28E currently rejects multi-sequence np=4/8 batches.
- **Wave 30C (Codex Sol) launched:** extends Wave 28E O(1) incremental `set_input_qsa` to multi-sequence np=4/8 concurrent long-context serving.
- **Receipt:** EIR@`b135db533`.

## Wrap-Up #74 — Wave 30B Compiled; W2 Rebuild Done; Wave 30D Launched; Mega Wave 29 Gate Bisect (EIR@7784b6402)

- **Wave 30B (Opus):** compiled cleanly (64 VGPRs, occ 8, 0 spills, 0 loads after barrier). `wave30_b.diff` eliminates 8 serial L2 round-trips in `k_q4_moe_shexp_hc_combine_w7<8>` (est -90..130 us/tok); disjoint from Wave 29F.
- **W2 (`s1-v12-candidate-20261204`):** full HIP rebuild at champion `83a71a59f` DONE.
- **Wave 30D (Opus) launched:** fuses QSA `rms_norm<256>` + `rope_multi` (est -80..120 us/tok).
- **Mega Wave 29 MI210 gate checkpoint:** Q4 `-b 4` 100.000% + Q4_D0_GREEDY=EXACT_PASS + Q3.6 `-b 4` 100.000% (29D/29F/29G/29I clean). Q4 20k KLD 95.38% and d128k 66.25 t/s were caught by the gate — bisecting 28E/29B/29C/29E now.
- **Receipt:** EIR@`7784b6402`.

## Wrap-Up #75 — Wave 30D Compiled (QSA norm+RoPE fusion); Mega Wave 29 d32k..128k Regression Root-Caused (EIR@0747885d5)

- **Wave 30D (Opus + Sonnet, `wave30_d.diff`) compiled cleanly:** 28/26 VGPRs, 0 spills, 0 LDS, max occupancy 8 waves/SIMD, `git apply --check` OK. Adds `k_rms_norm_mul_rope_multi_128` (opt-in `GGML_HIP_QSA_NORM_ROPE_W30D=1`), cutting 40 launches/tok across Qwen4's 10 QSA layers (est. -80..120 us/tok, not yet measured).
- **Mega Wave 29 d32k..128k decode regression (103 -> 66 t/s) root-caused:** `wave28_e_incr_qsa.diff` line 434 added an unconditional `idxk_reset()` in `llama_memory_hybrid_idx::init_update()`, wiping the Wave 23A pooled-key cache every step. Fixing that 1 line restores 103+ t/s plus 28E's +2.87 t/s incremental win (fix not yet gated on MI210).
- **Receipt:** EIR@`0747885d5`.

## Wrap-Up #76 — Wave 30C Compiled (multi-seq incremental QSA); 4-for-4 Wave 30 Diffs Ready; Mega Wave 29 H Live Checkpoint (EIR@066ff1874)

- **Wave 30C (Codex Sol, `wave30_c_on_w28e.diff`) compiled cleanly:** CPU tests PASS for np=2/4/8/16, unified and separate layouts, invalidation, disjoint uploads, byte-identical through 262,144 cells. Extends Wave 28E O(1) incremental `set_input_qsa` to concurrent multi-sequence serving.
- **4-for-4 Wave 30 compile-checked diffs ready:** 30A (T=2..8 QSA score), 30B (`combine_w30`, occ 8), 30C (multi-seq incremental QSA), 30D (norm+rope_multi_128, -40 launches).
- **Mega Wave 29 MI210 live checkpoint:** Wave 29H (Q8_0-KV dp4a, occ 2->4) already +3.8
## Wrap-Up #76 — Wave 30C Compiled (multi-seq incremental QSA); 4-for-4 Wave 30 Diffs Ready; Mega Wave 29 H Live Checkpoint (EIR@066ff1874)

- **Wave 30C (Codex Sol, `wave30_c_on_w28e.diff`) compiled cleanly:** CPU tests PASS for np=2/4/8/16, unified and separate layouts, invalidation, disjoint uploads, byte-identical through 262,144 cells. Extends Wave 28E O(1) incremental `set_input_qsa` to concurrent multi-sequence serving.
- **4-for-4 Wave 30 compile-checked diffs ready:** 30A (T=2..8 QSA score), 30B (`combine_w30`, occ 8), 30C (multi-seq incremental QSA), 30D (norm+rope_multi_128, -40 launches).
- **Mega Wave 29 MI210 live checkpoint:** Wave 29H (Q8_0-KV dp4a, occ 2->4) already +3.8% at d128k (65.67 -> 68.18 t/s), measured under the init_update bug. pp2048 matrix streaming now.
- **Receipt:** EIR@`066ff1874`.

## Wrap-Up #77 — Mega Wave 29 MI210 Gate: pp2048 Prefill Gains on Q4 and Q3.6; 20k KLD Bisect Started (EIR@d14b61cef)

- **task-3298 Mega Wave 29 MI210 gate PASS for pp2048 prefill.**
- **Q4 F16 pp2048:** d0=3274.59 (+5.6%), d8k=2745.70 (+11.3%, via 29A-R2 RATIO=1; MFMA=1 is slower), d32k=2572.87 (+15.3% vs pre-W28), d64k=2376.88 (+20.1%, faster than Q3.6), d128k=2068.04 (+15.5%, +79.6% faster than Q3.6).
- **Q4 Q8_0 pp2048:** d0=3250.23 (+6.8%), d32k=2497.60 (+19.5%), d64k=2311.55 (+20.0%), d128k=2022.71 (+35.4%, +45.6% faster than Q3.6 Q8_0).
- **Q3.6 F16 pp2048 (29G+29I):** d0=3724.38 (+46 t/s), d32k=2840.44, d128k=1602.60 t/s.
- **Open:** Q4 20k KLD (95.38%) bisect across 29B/29C/29E/28E now, before fixing the 1-line init_update idxk_reset bug and stacking Wave 30.
- **Receipt:** EIR@`d14b61cef`.

## Wrap-Up #78 — Single-Feature Q4 20k KLD Certification; 29C/29I Isolated and Fix Sniped; Clean 12-Diff Wave 29+30 Gate Launched (EIR@925c0609b)

- **Single-feature-ON Q4 20k KLD certification** (all_W29_off = 98.066% / Max 0.682; A/A floor 97.695%):
  - CERTIFIED ZERO-KLD: 29B (98.193%), 29E (97.734%), 29D+29G+29F+28E (98.056%).
  - Isolated regressions: 29C (96.045%) and 29I (95.644%). Both reverted; parallel Codex Sol sniper fixes dispatched (Wave 29C-Fix and 29I-Fix-R2).
- **Wave 30C independently fixed the 1-line `init_update()` `idxk_reset()` bug.**
- **Clean 12-diff Wave 29+30 gate launched on MI210** (28E+29A-R2+29B+29D+29E+29F+29G+29H+30A+30B+30C+30D): full P8, F16 and Q8_0 20k KLD, TAIL_FUSE=1 check, and d0..d128k decode + pp2048 ABBA.
- **Receipt:** EIR@`925c0609b`.

## Wrap-Up #79 — Wave 29C-Fix Sniped (Unsafe F16 Bypass Removed); Clean Re-Gate Ready (EIR@daba580a9)

- **Wave 29C-Fix (Codex Sol) DONE:** removed the unsafe F16 cast bypass in `qsa-expand-fuse.cuh` where the planner missed prior buffer overwrites.
- **CPU repro at 20480x2048:** 39,846,912 mismatches → 0. Full HIP compile passed with 0 spills.
- **Receipt:** EIR@`daba580a9`. `wave29_c_fixed.diff` ready to re-gate on MI210.

## Wrap-Up #80 — Clean 12-Diff Wave 29+30 Stack PASSES MI210 Quality Gates; Wave 29I-Fix-R2 Done (EIR@73c220386)

- **Clean 12-Diff Wave 29+30 stack PASSED ALL MI210 QUALITY GATES:** CONCAT/TOP_K/ROPE OK; P8 8/8 PASS; Q4 `-b 4` 100.000% (Max 0.000044); Q3.6 `-b 4` 100.000% (Max 0.000049); Q4 20k F16-KV 97.842% (Max 0.781, above 97.695% A/A floor).
- **`GGML_HIP_Q4_TAIL_FUSE=1` (MASK=15) confirmed lossy (94.902%) — kept OFF.**
- **Wave 29I-Fix-R2 (Codex Sol) DONE:** root-caused the `ssm_conv_long_token_f32` KLD shift (full unrolling turned separate mul/add into FMA). CPU emulation: 0 mismatches across 219,947,008 outputs; all 10 gfx90a variants 0 spills / 0 scratch. `wave29_i_fixed.diff` ready alongside `wave29_c_fixed.diff`.
- **MI210 task-3407 now running** the full Wave 29+30 speed + per-feature isolation matrix (F16 + Q8_0, d0..d128k decode & pp2048).
- **Receipt:** EIR@`73c220386`.

## Wrap-Up #81 — Wave 29+30 ABBA Isolation Complete; 29F/29H Declined; Super-Champion Gate Launched (EIR@2e3d8707b)

- **task-3407 MI210 Wave 29+30 ABBA isolation DONE. KEPT:** 28E+30C (+4.67 t/s d128k), 30D (+2.91 t/s d1024), 29B+29D+29E+29G (Q4 pp2048 d0=3255, d32k=2525, d64k=2293, d128k=1970 F16 / 1923 Q8_0 [+28.8%]; Q3.6 d0=3717), 30A, 29A-R2.
- **DECLINED & REVERTED 29F** (HC polling regressed -3.2..-7.3 t/s; 29F=0 hit 115.13 t/s NEW d32k RECORD, not attributable to 29F). **DECLINED & REVERTED 29H** (Q8_0 dp4a regressed d128k 98.29->95.56 despite 99.990% Same top p).
- **Freshly fixed:** Wave 29C-Fix (39.8M -> 0 mismatches, 0 spills) and Wave 29I-Fix-R2 (219.9M outputs, 0 mismatches).
- **MI210 Super-Champion Gate launched:** re-checks 30B cleanly without 29F, plus full F16/Q8_0 decode & pp2048.
- **Receipt:** EIR@`2e3d8707b`.

## Wrap-Up #82 — Super-Champion Commit 6ed192bfc: 10 Zero-KLD Wave 29+30 Winners Synced to W1+W2; Steady-State Long-Context Bench Launched (EIR@37a941a67)

- **NEW SUPER-CHAMPION COMMIT `6ed192bfc`** (25 files, synced to both W1 & W2). KEPT 10 verified zero-KLD winners: 28E+30C, 29A-R2, 29B, 29D, 29E, 29G, 29I-Fix-R2, 30A, 30B, 30D. **Cleanly DECLINED & REVERTED:** 29C, 29F, 29H.
- **Certified MI210 gates:** CONCAT/SSM_CONV/TOP_K/ROPE OK; P8 8/8 PASS; Q4 `-b 4` 100.000% (Max 0.000044); Q3.6 `-b 4` 100.000% (Max 0.000049); Q4 20k F16-KV 97.842% (Max 0.781143, above the 97.695% A/A floor); Q4 d0 greedy EXACT_PASS.
- **Verified MI210 numbers on `6ed192bfc`** (np=1, single-stream; metric is tg64 or pp2048 t/s):
  - Q4 F16 tg64 d32k = 115.32 (+36.3% vs pre-W23).
  - Q4 F16 pp2048 d0 = 3267.36 (+5.6%); d32k = 2530.33 (+13.4%); d64k = 2296.59 (+16.1% vs Q3.6); d128k = 1976.93 (+71.7% vs Q3.6).
  - Q4 Q8_0 pp2048 d128k = 1922.84 (+28.8%).
  - Q3.6 F16 pp2048 d0 = 3727.02 (+50 t/s).
- **Steady-state concurrent long-context benchmark launched:** `bench_steady_longctx.py` (np=1/4/8 at 32k/64k/128k, plus mixed-budget) on Q4 and Q3.6 on MI210, with W2 mirror rebuild in parallel. These are serving-side numbers still pending; the figures above are single-stream observations, not steady-state results.
- **Receipt:** EIR@`37a941a67`.

## Wrap-Up #83 — W2 Clean HIP Rebuild at Super-Champion 6ed192bfc; Steady-State Concurrent Long-Context Records on Qwen4 (EIR@dfda4bec9)

- **W2 (s1-v12-candidate-20261204) clean HIP rebuild at Super-Champion `6ed192bfc`: DONE.**
- **Live llama-server Qwen4 steady-state concurrent long-context records on `6ed192bfc`** (live HTTP):
  - Q4 Q8_0-KV nearly FLAT across 32k->64k->128k: 108.00 -> 106.87 -> 106.66 t/s; 9.38 ms ITL at 128k (+93.8% vs pre-W23 55.05).
  - np=4 @ 32k: 126.83 agg F16 (2.87x vs old 44.2) / 123.88 agg Q8_0.
  - np=8 @ 32k: 141.07 agg Q8_0 (17.63/slot, 3.30x vs old 42.8); 52.6 GiB HBM for 256k total KV.
  - np=4 @ 64k Q8_0: 82.86 agg (20.72/slot, 53.2 GiB).
- **Cold mixed prefill+decode** with `--prefill-budget-decoding 64 --prefill-budget-target-ms 20` (np=4 @ 32k): 33.31/slot = 133.24 agg (3.01x vs old 44.2 agg).
- **Pending:** apples-to-apples Q3.6 steady-state 32k/64k/128k is running in task-3450.
- **Receipt:** EIR@`dfda4bec9`.

## Wrap-Up #84 — Apples-to-Apples Steady-State Concurrent Long-Context Showcase: Qwen4 vs Qwen3.6 on Super-Champion `6ed192bfc` (EIR@78dce5141)

- **task-3450 DONE:** 32k/64k/128k, np=1/4/8 + mixed-budget, BOTH Qwen4 and Qwen3.6 on `6ed192bfc` (synced & built on W1 & W2).
- **Q4 cold mixed prefill+decode** (`--prefill-budget-decoding 64 --prefill-budget-target-ms 20`):
  - np=4 @ 32k: 33.31/slot = 133.24 agg (3.01x vs old 44.2).
  - np=8 @ 32k: 19.51/slot = 156.04 agg (3.65x vs old 42.8).
- **Q4 vs Q3.6 Q8_0-KV np=1 scaling (32k -> 64k -> 128k):**
  - Q4: 108.00 -> 106.87 -> 106.66 t/s (-1.2%).
  - Q3.6: 180.91 -> 169.51 -> 134.61 t/s (-25.6%).
- **Q3.6 Q8_0-KV concurrent steady:**
  - np=4 @ 32k: 70.11/slot = 280.45 agg (wall_agg 252.3).
  - np=8 @ 32k: wall_agg 324.4 (min 47.47/slot).
  - np=4 @ 64k: wall_agg 295.3 (min 85.36/slot); 1 early-EOS slot in each of the 32k/64k runs noted above.
- **Receipt:** EIR@`78dce5141`.
