# 2026-12-02 — Session S2 (`antigravity-cpu-bw`) Wave 1 Progress Shard

- **Session / Role:** S2 (`antigravity-cpu-bw`), pure CPU kernel-BW campaign on EPYC 9655 (`E22-cpu-membw-ddr5-5600-20261129`).
- **Scope:** `Q38FN 125B` (`UD-IQ4_XS`), `DS41` (`DeepSeek-V4.1-Flash-1017-MXFP4-experts`), and `35B-A3B` (`Q8_0`, shared CPU kernel validation only). Strict isolation from Node 0 / MI210 / 27B / web / orchestrator.
- **Worktree / Branch:** `/mnt/raid0/llm/worktrees-cow/worktrees/c27r6-s2-cpu-bw-20261201` (`experimental/c27r6-s2-cpu-bw-20261201`, off sealed `339922d77` C27-r6 Wave 9b).
- **E22 Preflight:** PASS (`q0=121.3 GB/s`, `96T=533.3 GB/s`, `Tctl=58.9°C`, `/mnt/raid0/llm/tmp/preflight-membw-s2-20261201.json`).

## Landed Commits (`experimental/c27r6-s2-cpu-bw-20261201`)

1. **`1afd3892d` — `cpu: native LSA-CPU + iqk-fa, AVX-512 GQA-12 sparse_topk, default-ON TOPK_SELECT`**
   - Emits ascending `topk_3d` (`I32`, `-1` padded, `-2` overflow) alongside sparsified `mask` in `llama_lsa_cpu::build_decode_sparse` (`LLAMA_LSA_CPU_MAX_Q`, default `1`, clamped `1..8`).
   - Fixed critical graph-ordering bug: stamps `fa->src[5]` (`lsa_topk_3d`) and `fa->src[6]` (`lsa_mask_orig`) inside `llm_graph_context::build_attn_mha()` **before** `ggml_build_forward_expand(gf, cur)` so `decode_indices_op` executes strictly ahead of `FLASH_ATTN_EXT` (`sort=0`, eliminating uncomputed buffer reads).
   - Skips dead 60 MiB LSA `ik` buffer allocation on native QSA layers (`dsv4_compress_ratios[il] > 0`).
   - Upgraded `ggml_cpu_try_flash_attn_ext_sparse_topk` (default ON, `GGML_CPU_FA_SPARSE_TOPK=0` kill-switch) with GQA grouping (`GH <= 12`), split-KV (`<= 64`), 16-wide AVX-512 `fa_sp_exp_ps` (`_mm512_scalef_ps`) online softmax, and 32-element full-cacheline `fa_sp_vacc_f16` unroll (24 ZMM accumulators, zero spills).
   - Flipped bit-exact `GGML_CPU_TOPK_SELECT=1` to default ON (`=0` kill-switch).
   - **Verification:** `test-lsa-cpu` PASS (`max_abs=1.19e-7`, `sort=0`); `test-fa-sparse-topk` ALL OK (`max_err=8.38e-9` @ 48T); `test-q38fn-topk-select 1` PASS; `test-c27r6-champion-defaults` `157/157` PASS; `test-backend-ops -b CPU -o FLASH_ATTN_EXT -p hs=256` `144/144` PASS; live `35B-A3B` `B0 == B1 == C1` bit-exact `sha256` (`3a08bf8fb1ff...`, `sort=0`).

2. **`a50990880` — `cpu: Zen5 AVX-512 VNNI 4-row Q8_0 GEMV (auto-gated nth<=32)`**
   - Added `ggml_gemv_q8_0_q8_0_avx512` (zero-overflow XOR-0x80 `vpdpbusd` 4-row streaming, register-broadcast scales, `nrows >= 16`).
   - Auto-gated `GGML_CPU_Q8_0_4ROW_ZMM=1` (default) to `nth <= 32` (`=2` forces all `nth`, `=0` disables), preserving 24T gains (`+0.63%` pinned 1-node, `+6.84%` interleaved) with zero regression on 48T/96T DDR5-5600 streams.
   - **Verification:** `test-backend-ops` `MUL_MAT` (`513/513`) & `MUL_MAT_ID` (`81/81`) `Q8_0` PASS; live 24T `35B-A3B` ABBA `bit_exact_AB=true` (`sha12 c061485c7f22`).

## Key E22 Measurements & Receipts (`epyc-inference-research/data/c26-campaign-20261130/`)

- **Q38FN 125B 48T NUMA & IQK baseline (`--no-mmap`):**
  - `--cpunodebind=2,3 --interleave=2,3` (`pp512 152.5 / tg64 22.47 t/s` bare; **`pp512 346.9 / tg64 23.74 t/s`** with `GGML_IQK=1`) crushes `--membind=2,3` (`14.36`, `-35.2%`) and `--numa distribute` (`17.41`, `-21.4%`).
- **Q38FN 125B 48T `d32k` & `d64k` (`GGML_IQK=1`, `--no-mmap`, `f16` KV):**
  - `d32k`: `14.54` (`SPARSE_TOPK=0, TOPK_SELECT=0`) -> `16.09` (`SPARSE_TOPK=1`, `+10.67%`) -> **`16.88 t/s`** (`+ TOPK_SELECT=1`, **`+16.06%`**). Live 32k greedy parity between `B_topk` and `C_topk_select` bit-exact (`sha12 84368872c8af`).
  - `d64k`: `11.61` -> **`13.22 t/s`** (`+13.87%` pre-AVX-512 `exp_ps`/`vacc_f16` & pre-`TOPK_SELECT=1`; clean `-mmp 0` re-bench queued in Wave 4).
- **35B-A3B Native `LSA-CPU + iqk-fa` (`d32k`, `f16` KV):**
  - 24T Node 1 (`S2-LSA-IQK-NATIVE-35B-D32K-24T-NODE1.json`): prefill `138.68 -> 185.79 t/s` (**`+33.97%`** vs Wave 8 `iqk-fa=off`), decode `18.81 -> 21.29 t/s` (**`+13.16%`** vs dense `iqk-fa`, `+6.99%` vs Wave 8).
  - 48T Nodes 2+3 (`S2-LSA-IQK-NATIVE-35B-D32K-48T-NODES23.json`): prefill `252.08 -> 326.03 t/s` (**`+29.34%`** vs Wave 8 `iqk-fa=off`). Cross-thread determinism exact (`sha12 cec1c3b00257` on both 24T and 48T).
- **DS41 48T BW Sweep (`S2-DS41-BW-SWEEP-48T-NODES23.json`):**
  - `GGML_IQK=1 GGML_IQK_MXFP4=1` warm load+bench `28.5 s`, RSS `467.5 GiB` (no 276 GiB anon MXFP4 repack), `pp512 177.2 t/s`, `tg64 12.67 t/s` (`64.3%` 48T DDR5 BW; `10.68 t/s` under `-mmp 0 --interleave=2,3`, exposing the `--interleave=all` 4-node channel opportunity for `POST1129-NUMA-TOPOLOGY`).
- **Hardware PMU (`perf`) Hotspot Finding (`Q38FN 125B` `tg64`):**
  - `IPC = 0.59`, `32.57%` LLC miss rate (`6.07 GB/tok`).
  - **`21.0%` of user cycles at 24T are `libgomp.so.1.0.0` OpenMP barrier spin** (`GOMP_SPINCOUNT=0` drops throughput `-35%`; `OMP_PROC_BIND=close OMP_PLACES=cores` adds `+0.95%`).

## Wave 4 & Wave 5 Landed Commits (`experimental/c27r6-s2-cpu-bw-20261201`)

3. **`d32344715` — `cpu: fuse LSA-CPU decode_select kept-index capture + graph-order tests`**
   - Captures ascending kept cell indices directly into `st.kept_idx` during the single `decode_select_impl` mask pass so `decode_indices_op` becomes a single `memcpy` (>100× faster, zero rescan).
   - Added `test_decode_fused_capture` (F16/F32 masks, unaligned `n_kv`, overflow `-2`, fallback parity, `sort=0` invariant) and `test_build_attn_mha_graph_order` (verifies `written < scored < mask < topk_3d < FLASH_ATTN_EXT` with `-99` poison check) to `tests/test-lsa-cpu.cpp`.
4. **`7fcbaf70f` — `cpu: DS41 mqa512_f16 nb<=32, 8-way SIMD horizontal reduce, AVX-512 exp_ps`**
   - Widened `mqa512_f16` from `q->ne[1] <= 8` to `<= 32`, replaced 8× `_mm512_reduce_add_ps` with 16-op 8-way SIMD horizontal reduction, and replaced table lookup softmax with 16-wide AVX-512 `fa_sp_exp_ps`.
5. **`8115645c1` — `cpu: 2-row AVX-512 VNNI Q8_0 GEMV (mode=3) + FA neq3 split-KV scratch`**
   - Added `ggml_gemv_q8_0_q8_0_2row_avx512` (halves concurrent DRAM streams at 48T/96T: 96 vs 192 streams on Q38FN's 66.6% `Q8_0` decode traffic; selectable via `GGML_CPU_Q8_0_4ROW_ZMM=3`) and fixed `ggml_graph_plan` `FLASH_ATTN_EXT` decode scratch to include `neq3` for DS41 gather batches.
6. **`a28c1d417` — `cpu: GDN 2-pass AVX-512 + barrier elision, 8-ZMM LIGHTNING_INDEXER, mqa512 Q8_0 KV`**
   - **`GATED_DELTA_NET` (`ops.cpp`):** Elides unconditional `ggml_barrier` when `nchunk == nth` (**kills 36 full-team barriers/token** on Q38FN) and fuses the 5 state passes (`memcpy` + `scale` + `dot_k` + `mad` + `dot_q`) into **2 AVX-512 passes** (2.0–2.5× less 64 KiB/head L2/DRAM traffic).
   - **`LIGHTNING_INDEXER` (`ops.cpp`, `deepseek41.cpp`):** 8-ZMM K-resident AVX-512 fast path for `n_embd == 128` (`F16`, `Q8_0`, `F32`) with `-inf` mask early-exit (0xFC00) and 4-token K-reuse blocking (8× fewer F16 conversions), plus widened `can_compact` from `nt <= 8` to `nt <= 32`.
   - **`mqa512` `Q8_0` KV (`ops.cpp`):** Extended `mqa512` to `Q8_0` KV via `fa_sp_scores_q8<8>` + `fa_sp_vacc_q8<8>` (eliminating DS41's 64× redundant scalar `one_chunk` fallback for `-ctk/v q8_0`), fixed ceil `n_splits` utilization for `nt = 2..11`, and added multi-CL prefetch.
   - **Full Verification (`1,301/1,301` PASS):** `test-lsa-cpu` PASS, `test-fa-sparse-topk` ALL OK, `test-c27r6-champion-defaults` `157/157`, `test-backend-ops` `GATED_DELTA_NET` `329/329`, `FLASH_ATTN_EXT hsk=512` `113/113`, `MUL_MAT q8_0` (mode 3) `513/513`, `MUL_MAT_ID q8_0` (mode 3) `81/81`, `LIGHTNING_INDEXER` `108/108`.

## Wave 2 E22 Receipts & Findings (`epyc-inference-research/data/c26-campaign-20261130/`)

- **Clean `-mmp 0` `Q38FN 125B` `SPARSE_TOPK` + `TOPK_SELECT` ABCCBA:**
  - `S2-Q38FN-SPARSE-TOPK-D32K-NOMMAP-48T-NODES23.json` (48T `d32k` `f16` KV): `12.99 -> 13.46 (+3.59%) -> 14.47 t/s` (**`+11.34%`**).
  - `S2-Q38FN-SPARSE-TOPK-D64K-NOMMAP-48T-NODES23.json` (48T `d64k` `f16` KV): `11.25 -> 13.03 (+15.76%) -> 13.60 t/s` (**`+20.87%`**, peak `14.05 t/s` plain decode!).
  - `S2-Q38FN-SPARSE-TOPK-D32K-Q8KV-24T-NODE1.json` (24T `d32k` `q8_0` KV): `8.63 -> 9.01 (+4.51%) -> 9.84 t/s` (**`+14.08%`**, peak `10.11 t/s`).
- **48T `Q38FN 125B` OpenMP Pinning & Page-Cache Spill Root Cause (`POST1129-NUMA-TOPOLOGY`):**
  - `OMP_PROC_BIND=close OMP_PLACES=cores` on 48T `Q38FN` (`-mmp 0`, `GGML_IQK=1`, `--interleave=2,3`): `pp512 305.4 -> 361.05 ± 1.40 t/s` (**`+18.2%`**), `tg64 22.85 -> 24.56 ± 0.40 t/s` (**`+7.5%`**, **`+26.5%`** vs `19.41` bare baseline).
  - Unprivileged `os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)` on stale 501 GB DS41 shards cures the `-36.5%` page-cache spill (`15.09 -> 23.78 t/s`, `+57.6%`) without root or Node 0 impact.
  - Built Wave 5 sweep harness `scripts/benchmark/s2_numa_and_mtp_sweep.py` + `tests/test_s2_numa_and_mtp_sweep.py` (`24/24` pytest + `ruff` clean).

## Wave 6 & Wave 7A Landed Commits (`experimental/c27r6-s2-cpu-bw-20261201`)

7. **`f64bd577d` — `cpu: Zen5 AVX-512 VNNI multi-row Q6_K GEMV/GEMM (ny=1..8, unsigned vpdpbusd)`**
   - Unpacks unsigned `q6 ∈ [0..63]` via `vpternlogd` into 4 ZMMs, runs 4× `_mm512_dpbusd_epi32`, and removes hoisted exact `32*bsum16` integer bias (identical to AVX2 to all 9 decimal digits; `+9.9%` on 96T `Q38FN lm_head n=5` MTP verify: `1700 -> 1547 us`, `3.74 -> 4.11 TFLOPS`).
8. **`a025fe472` — `cpu: single-pass AVX-512 quantize_row_q8_2_x4_h + vectorized MXFP4->Q8_0_R16U prefill`**
   - Eliminated stack `tmp[4]` bounce and second pass in `quantize_row_q8_2_x4_h` (benefits `Q8_0`, `MXFP4`, `IQ4_NL`) and added vectorized AVX-512 `iqk_convert_mxfp4_q80_r16u` prefill converter (incl. `skinny-Nx` `R16U` for DS41 `Nx=2304` at 96T; `MXFP4` `44/44` `MUL_MAT`, `74/74` `MUL_MAT_ID`, `Q8_0` `513/513` PASS).
9. **`62cdd4b57` — `cpu: Q6_K ZMM 1-row ny<=2 / 2-row ny=3..6 stream tune + L1-bitset FA_SPARSE_TOPK sort`**
   - Tuned `Q6_K` ZMM to `R_ROWS=1` for `ny<=2` (avoiding 384-stream DDR5-5600 thrash at 96T) and `R_ROWS=2` for `ny=3..6`, and replaced `std::sort + std::unique` in `FA_SPARSE_TOPK` with an L1-resident `uint64_t` bitset + `__builtin_ctzll` (~20× faster at `d32k`/`d64k`).

## Wave 3 E22 Receipts (`epyc-inference-research/data/c26-campaign-20261130/`)

- **`S2-Q38FN-MTP-D5-D32K-48T-NODES23.json` (`Q38FN 125B + MTP D5`, 48T Nodes 2+3, `d32k`, `llama-server` ABCCBA):**
  - `A_base` (`SPARSE_TOPK=0, TOPK_SELECT=0`, Wave 5 + `OMP_PROC_BIND=close`): `23.67 ± 0.14 t/s` (`tpot 42.2 ms`)
  - `B_topk` (`SPARSE_TOPK=1, TOPK_SELECT=0`): `31.56 ± 0.66 t/s` (**`+33.33%`**)
  - **`C_topk_select` (`SPARSE_TOPK=1, TOPK_SELECT=1`, default-ON):** **`32.68 ± 0.04 t/s`** (`CV 0.132%`, `tpot 30.6 ms`, **`+38.09%`** vs `A_base`, **`+57.8%`** vs `20.71` Wave 9b prompt baseline, **`bit_exact_all: true`**, `sha12 d960d84d5534`, `48/64` draft accepted).
- **`S2-POST1129-NUMA-96T-Q38FN.json` (`POST1129-NUMA-TOPOLOGY`, `Q38FN 125B UD-IQ4_XS`, `fullbox-96t`):**
  - **`48t_allnodes_interleave_all_spread`:** **`32.30 t/s` plain `tg64`** (`+66.4%` vs `19.41` bare, `+19.0%` faster than 96T `27.14 t/s`), `pp512 373.20 t/s`.
  - `48t_nodes23_interleave_all_close` (`28.09`) beats `48t_nodes23_interleave23_close` (`24.28`) by **`+15.7%`**.
  - `96t_interleave_all_nommap_close` peaks `pp512` at **`406.17 t/s`** (`tg64 27.14`; vs `local_default 13.77`, `mmap 14.41`, `numa_distribute 14.88`).
  - Concurrent box throughput: **`concurrent_2x48t`: `47.87 t/s` agg `tg64` / `558.22` agg `pp512`**; **`concurrent_4x24t`: `54.16 t/s` agg `tg64` / `702.36` agg `pp512`** (`13.49..13.60`/quarter, `<0.8%` imbalance).
- **Wave 5 `GDN 2-pass + 36-barrier elision` 48T `Q38FN` ABBA (`OMP_PROC_BIND=close`, `-mmp 0`, `GGML_IQK=1`):**
  - Sealed `339922d77` `pp512 355.46 / tg64 24.74` -> Wave 5 **`pp512 365.66 (+2.87%, peak 369.30) / tg64 24.90 t/s (+0.63%)`**.

## Wave 7B Landed Commits (`experimental/c27r6-s2-cpu-bw-20261201`)

10. **`9bf648f92` — `cpu: Zen5 AVX-512 VNNI ZMM IQ4_NL GEMV/GEMM (ny=1..8, unsigned +128 LUT)`**
    - Implemented 512-bit AVX-512 VNNI `IQ4_NL` kernels (`GGML_IQK_IQ4NL_ZMM=1`, `=0` kill-switch) using `load_iq4nl_values_512()` + `-16*isum` per-lane `vpdpbusd` seed; `test-backend-ops` `iq4_nl` `MUL_MAT` & `MUL_MAT_ID` PASS.
11. **`230d7fceb` — `cpu: HC_FUSE V2 plan ring-cache, K-split AVX-512 RMS_GAMMA, vectorized MIX_TAIL`**
    - Added 4-entry topology+data-address hash ring cache + flat open-addressing anchor table (cuts per-token replanning from `~1–2 ms` to `~5 us`), AVX-512 K-split FP64 `HC_FUSE_RMS_GAMMA` (fixes 44/48 idle threads at `T=1`) + `ggml_cpu_node_is_solo` anchor guard, and AVX-512 `ggml_v_sigmoid` `HC_FUSE_MIX_TAIL`; `test-hc-fuse-plan` PASS, `test-cpu-hc-fuse` ALL OK (`E=2560 H=4 T=1/5/16 nth=1/8/48`, `max_err <= 4.77e-7`).

## Wave 4 E22 Receipts (`epyc-inference-research/data/c26-campaign-20261130/`)

- **`S2-Q38FN-MTP-D5-D64K-48T-NODES23.json` (`Q38FN 125B + MTP D5`, 48T Nodes 2+3, `d64k`, `prompt_n=58,878`, `f16` KV, `-mmp 0`, ABCCBA):**
  - `A_base` (`SPARSE_TOPK=0, TOPK_SELECT=0`): `16.65 ± 0.10 t/s` (`pp 201.02`)
  - `B_topk` (`SPARSE_TOPK=1, TOPK_SELECT=0`): `29.63 ± 0.70 t/s` (**`+78.02%`**, `pp 202.34`)
  - **`C_topk_select` (`SPARSE_TOPK=1, TOPK_SELECT=1`, default-ON):** **`30.05 ± 0.67 t/s`** (peak `30.52`, `pp 205.41`, **`+80.52%`** vs `A_base`, **`+119.3%` / `2.19×`** vs `13.70 t/s` Wave 9b baseline; `B == C` 100% bit-exact `sha12 fcafa48c6ebf` across all 4 visits).
- **`S2-WAVE7B-Q38FN-48T-NODES23.json` (`Q38FN 125B`, 48T Nodes 2+3, `--interleave=all`, `-mmp 0`, `ABCDEF-FEDCBA` vs sealed `339922d77`):**
  - `A_sealed` (`339922d77`, `GGML_IQK=1`): `pp512 355.14 / tg64 28.15 t/s`
  - `B_w7b_default`: `pp512 359.68 (+1.28%) / tg64 28.10 (-0.20%)`
  - `C_w7b_iq4nl_ymm` (`GGML_IQK_IQ4_NL=1, ZMM=0`): `pp512 368.93 (+3.88%) / tg64 28.21 (+0.21%)`
  - `D_w7b_iq4nl_zmm` (`GGML_IQK_IQ4_NL=1, ZMM=1`): `pp512 364.29 (+2.58%) / tg64 28.10 (-0.20%)`
  - **`E_w7b_hcfuse` (`GGML_CPU_HC_FUSE=1`, 284 anchors, 928 elided ops):** **`pp512 392.08 (+10.40%) / tg64 29.50 t/s (+4.78%, peak 29.83 t/s)`**!
  - `F_w7b_combo` (`HC_FUSE=1 + IQ4_NL=1`): **`pp512 397.85 (+12.03%, peak 401.88) / tg64 28.97 (+2.91%)`**.
- **`S2-WRAP8-Q38FN-48T-NODES23.json` (`WRAP-8`, 48T Nodes 2+3, 5-block ABBA `GGML_STATIC_CHUNKS=0|1`):**
  - `pp512 360.35 -> 362.89` (`1.0071x`), `pp2048 356.11 -> 360.77` (`1.0131x`), geomean `1.0101x` (`2/5` blocks > 1, `A_cv 4.96% > 1.0%`; stays OPEN).
- **`S2-DS41-WAVE7B-ABBA-48T-NODES23.json` (`DS41`, 48T Nodes 2+3, `--interleave=all`, `GGML_IQK_MXFP4=1`, paired ABBA vs sealed `339922d77`):**
  - `d0 f16 KV`: `pp512 195.12 -> 212.16 t/s` (**`+8.73%`** from vectorized AVX-512 `MXFP4->Q8_0_R16U` prefill + single-pass `quantize_row_q8_2_x4_h`), `tg64 16.56 -> 16.50 t/s` (vs `12.67` pre-interleave!).
  - `d8k f16 KV`: `pp 69.54 -> 70.22 (+0.99%)`, `tg 15.47 -> 15.82 t/s` (**`+2.24%`**).
  - `d8k q8_0 KV`: `pp 105.30 -> 113.29` (**`+7.59%`**), `tg 13.90 -> 15.13 t/s` (**`+8.79%`** from `mqa512_q8_0`).
- **`S2-POST1129-DS41-W8B-SMAPS-48T-NODES23.json` (`DS41-W8b smaps_rollup` + `d8k`/`d32k` depth sweep, `--evict-after` -> 904 GB free RAM):**
  - `-mmp 1` + `GGML_IQK_MXFP4=1`: `Rss 467.6 GiB` (`467.2 GiB` file-backed, **only `0.4 GiB` Anon** vs 276 GiB repack), balanced across `N0..N3`, `pp512 207.06 / tg64 16.65 t/s` (**`+39.3%`** over `-mmp 0` `11.95 t/s` / `320.8 GiB Anon`).
  - `d32k`: `q8_0` KV (`15.13 t/s`, wall `317.2s`) matches `f16` KV (`15.23 t/s`, wall `755.7s`) at **`2.38×` faster total wall time**.

## Next Wave (DS41 48T ABBA + Wave 8 Kernels — Active)

1. Complete DS41 48T ABBA (`S2-DS41-WAVE7B-ABBA-48T-NODES23.json`) + `DS41-W8b smaps_rollup` (`S2-POST1129-DS41-W8B-SMAPS-48T-NODES23.json`).
2. Land Wave 8 kernels: (a) `MXFP4` MoE 1-row/2-row stream-count fix (`GGML_IQK_MXFP4_NY1_ROWS=1|2|4`, kills 384/768-stream thrash on DS41), (b) `IQ3_S` AVX-512 VBMI `ny=1..8` (kills `vpgatherdd` on Q38FN MTP verify), (c) parallel 2-pass 11-bit radix histogram `GGML_CPU_TOPK_EXACT=2` (15–35× faster `TOP_K` at `d64k`), and (d) DS41 two-segment zero-concat `mqa512`.
3. Validate `HC_FUSE` V2 KLD/parity on Q38FN and benchmark `HC_FUSE` V2 on `48t_allnodes_interleave_all_spread` (`32.30+ -> ~34 t/s` plain `tg64`) & `MTP D5 d32k/d64k`.
