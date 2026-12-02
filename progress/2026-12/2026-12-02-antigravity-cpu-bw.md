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

## Wave 8 & Wave 9 Landed Commits (`experimental/c27r6-s2-cpu-bw-20261201`)

12. **`de93b4c89` — `cpu: MXFP4 MoE 1-row/2-row DDR5-5600 stream fix (GGML_IQK_MXFP4_NY1_ROWS) + IQ4_NL ZMM opt-in`**
    - Added runtime-selectable 1-row/2-row/4-row `MXFP4` `ny=1` streaming (`GGML_IQK_MXFP4_NY1_ROWS=1|2|4`, default `1`) to eliminate 384/768-stream DRAM thrash in DS41 `up_gate_ny1` & `ny1`, capped `ny=2..4` to `R_ROWS<=2`, and flipped `IQ4_NL_ZMM` default OFF (YMM faster on 48T); `44/44` `MUL_MAT` & `74/74` `MUL_MAT_ID` PASS across all 3 modes.
13. **`84f9312ca` — `cpu: Zen5 AVX-512 VBMI vpermi2b IQ3_S ny=1..8 (GGML_IQK_IQ3S_ZMM, R_ROWS=1, 0-spill)`**
    - Extended zero-gather `vpermi2b` `IQ3_S` kernel across `ny=1..8` (replacing `vpgatherdd` in `mul_mat_iq3s_q8_K_reuse` for Q38FN MTP verify & prefill), dropping 5 scale-constant ZMMs via L1 `sv[4]`; `MUL_MAT` & `MUL_MAT_ID` PASS.
14. **`7a9293152` — `cpu: parallel 2-pass 11-bit radix histogram TOP_K (GGML_CPU_TOPK_EXACT=2, AVX-512 compressstore)`**
    - Replaced single-threaded `nr=1` `TOP_K` heap scan with parallel 2-pass 11-bit radix histogram + AVX-512 `_mm512_mask_compressstoreu_epi32` (`-0.0f` normalized to `+0.0f`, exact ascending-index tie-break); `472/472` `TOP_K` PASS.
15. **`e1bdf9938` — `cpu: fix Q8_K_R16 iqk_block_q8_K_sum *d bug + zero-spill IQ4_XS ZMM + 1-stream tiled fused up+gate`**
    - Fixed missing `* b.d` in `iqk_block_q8_K_sum` (`iqk_ext_blocks.h:238`, root cause of `~1e3` "token salad" error in `IQ4_XS`/`IQ3_S` `Q8_K_R16` prefill repacking!) + folded `-128*isum` in int32 inside `mul_mat_q8_k_r16_q8_k`; added zero-spill L1d-prepared `mul_mat_iq4_xs_q8_K_zmm_fast<1..8>` (`15..22` live regs vs `28..42`) and 1-stream 2-pass L1d-tiled fused `IQ4_XS` up+gate; `19/19` + `3/3` `IQ4_XS` (`REPACK=0` and `REPACK=1`) & `46/46` + `16/16` `IQ3_S/Q2_K/Q3_K` PASS.
16. **`54977f209` — `cpu: DS41 two-segment zero-concat mqa512 (src[7..8]) + default-ON GGML_CPU_TOPK_EXACT=2 radix histogram`**
    - Added two-segment zero-concat `mqa512` (`src[7]=comp_k`, `src[8]=sel_mask_2d`, `LLAMA_DSV41_ZERO_CONCAT=1`) eliminating `38×` `k_all` concats (`85–423 MiB/step`) + `38×` `raw_k_rep` repeats on DS41 CPU, and promoted `GGML_CPU_TOPK_EXACT=2` to default ON; `157/157` champion defaults + `472/472` `TOP_K` + `113/113` `FLASH_ATTN_EXT hsk=512` + `test-lsa-cpu` + `test-fa-sparse-topk` PASS.

## Wave 5 E22 Receipts (`epyc-inference-research/data/c26-campaign-20261130/`)

- **`S2-WAVE8-Q38FN-48T-NODES23.json` (`Q38FN 125B` plain `d64k`, 48T Nodes 2+3, `--interleave=all`, `-mmp 0`, ABBA):**
  - `A_w7b_ref`: `15.47 t/s` (`15.46/15.48`, wall `336.1s`) -> **`B_topk_ex2` (`GGML_CPU_TOPK_EXACT=2 + IQ3S_ZMM=1`): `16.94 t/s` (`16.92/16.97`, `+9.51%`, wall `313.0s`, `+50.6%` over initial `11.25` plain `d64k` baseline!)**; `C_w8_full` (`+ HC_FUSE=1`) cut 64k prefill wall to `301.5s` (`-10.3%`) with `tg32 15.95 t/s` (cache-miss / thermal soak under Wave 10 audit).
- **`S2-WAVE9-Q38FN-48T-NODES23.json` (`Q38FN 125B`, 48T Nodes 2+3, `--interleave=all`, `-mmp 0`, `ABCDEF-FEDCBA` vs sealed `339922d77`):**
  - Live greedy parity (64-tok prompt > 48 tokens triggering `Q8_K_R16` `ny>=32`): **`C_w9_repack` (`IQ4XS_REPACK=1`) and `E_w9_hcfuse` (`HC_FUSE=1`) are BOTH 100% bit-exact identical to sealed `339922d77` (`sha12 5d79e1817625`)!**
  - `A_sealed` (`339922d77`): `pp512 363.65 / tg64 27.97 t/s`
  - `B_w9_iq4xs_zmm` (default ON): **`pp512 415.93 (+14.38%)`** / `tg64 27.99`
  - `C_w9_repack` (`IQ4XS_REPACK=1`, bit-exact): **`pp512 424.33 (+16.69%)`** / `tg64 27.98`
  - `E_w9_hcfuse` (`HC_FUSE=1`, bit-exact): **`pp512 436.80 (+20.12%) / tg64 29.20 (+4.42%, peak 29.47)`**
  - **`F_w9_all` (`IQ4XS_ZMM + REPACK + FUSED_UPGATE + HC_FUSE`):** **`pp512 476.77 t/s (+31.11%, peak 478.84 on 48T — beats old 96T record 406.17 by +17.4%!)` / `tg64 28.97 (+3.58%)`**.
- **`S2-WAVE9-DS41-48T-NODES23.json` (`DS41`, 48T Nodes 2+3, `--interleave=all`, `GGML_IQK_MXFP4=1`, paired ABBA vs sealed `339922d77`, auto-evicted 501.6 GB -> 793 GB free):**
  - `d0` `MXFP4` stream-count ABBA: `A_sealed 198.49/16.55` -> `B_r4 206.28/16.60`, `C_r2 206.61/16.47`, **`D_r1` (`GGML_IQK_MXFP4_NY1_ROWS=1`): `pp512 209.77 (+5.69%) / tg64 17.08 t/s (+3.17%, peak 17.14)`** (`+34.8%` over initial `12.67` DS41 `tg64`!).
  - `d8k f16 KV` Zero-Concat ABBA: `A_sealed 69.16/15.45` -> `zc0 69.49/16.06 (+3.98%)` -> **`zc1` (`LLAMA_DSV41_ZERO_CONCAT=1`): `pp 71.09 (+2.79%) / tg 16.26 (+5.26%)`**.
  - `d8k q8_0 KV`: `A_sealed 105.94/14.01` -> **`pp 115.25 (+8.78%) / tg 15.76 (+12.55%)`**.

## Wave 10 & Wave 11 Landed Work & E22 Receipts (`experimental/c27r6-s2-cpu-bw-20261201`)

17. **`915344a3d` — `cpu: HC_FUSE V2.1 process-wide 8-entry LRU cache, 64B-aligned AVX-512 COMBINE, L1 SCALE_SILU`**
    - Moved `HC_FUSE` plan cache to a process-wide mutex-guarded 8-entry LRU cache with `active_refs` (survives `llama-server` disposable threadpools), aligned `HC_FUSE_COMBINE` to 64B (`n16`) with bit-exact AVX-512 mul+add (eliminates 4,512 false-sharing bounces/tok), and pinned `N <= 1024` `HC_FUSE_SCALE_SILU` to core 0 L1d (eliminates 1,940 cross-CCD bounces/tok); `test-hc-fuse-plan` PASS, `test-cpu-hc-fuse` ALL OK.
18. **`ab8155573` — `cpu: Q38FN d64k QSA speedups (MT SCALE, mrope n_dims, AVX-512 F16->F32, fused RELU+SUM_ROWS, dead QSA mask elision)`**
    - Parallelized `GGML_OP_SCALE` (`nrows>1, ne>=16384`), fixed `ggml_mrope_cache_init` 2× trig loop (`cache_dims = is_vision ? ne0 : n_dims`), hoisted `qsa_mask_f32` cast once per graph + zero-copy `n_tps==1` reshape around `get_rows(cell_blk)`, added multi-threaded AVX-512 `dup_flt<f16,f32>`, fused `RELU->PERMUTE->CONT->SUM_ROWS` in `ggml_cpu_try_fuse_ops`, and elided 48 dead O(n_kv) QSA mask ops (`FILL/SET_ROWS/ADD`) under `FA_SPARSE_TOPK=1`; `157/157` champion defaults + `911/911` `SCALE/CPY/ROPE/SUM_ROWS` + `test-lsa-cpu` + `test-fa-sparse-topk` PASS.
19. **Wave 11A+11B+11C (staged in `$WT`, awaiting DS41 ABBA before final `ny=1` default commit):**
    - **11A (`quants.h`, `arch/x86/quants.c`, `ggml-cpu.c`, `iqk_gemm_legacy_quants.cpp`)**: Switched `iqk` `Q8_0` `ny=2..8` default from 16-row `zmm_fused` (768 streams @ 48T!) to K-paired `kpaired<2, 2..6>` / `<1, 7..8>` (`GGML_IQK_Q8_0_ZMM_ROWS=1|2|4|16`) and added 1-row XOR-0x80 ZMM pre-packed-`y` `Q8_0` GEMV (`GGML_CPU_Q8_0_4ROW_ZMM=4`).
    - **11B (`ops.cpp`, `hc-fuse-cpu.cpp`)**: `GATED_DELTA_NET` read-only Pass 1 (saves `108 MiB/tok` plain / `540 MiB/step` MTP) + non-temporal `_mm512_stream_ps` for linear MTP `curr_state_o` snapshots (saves `540 MiB/step` RFO reads + L3 thrash); zero-heap-allocation flat-array `HC_FUSE V2.2` CPU planner (`hc_fast_planner`, cuts `d64k` cache-miss replan from `~3.0 ms` to `<0.08 ms`); templated `mul_mat_f32_avx512_tile<20/16/12/8/4>` with `BR=16`-row L1D staging (eliminates 3× `pooled` re-read & 64 KiB 20-way L1D set aliasing at `ne11=20`).
    - **11C (`deepseek41.cpp`, `ops.cpp`)**: Moved DS41 `ggml_cast(comp_k)` before `reshape_4d` (`ne01=512` across 48T instead of `ne01=1` Thread 0); multi-threaded AVX-512 `F32→F16` cast; 512-bit ZMM paired-block XOR-0x80 `mqa512` `Q8_0` scoring + `fa_sp_vacc_q8` prefetch + F16 `+768` prefetch; `LIGHTNING_INDEXER` `TBLK=4→8`.
    - **Verification (`2,761/2,761` CPU `test-backend-ops` + 7 unit suites PASS):** `MUL_MAT q8_0` (`3×513`), `MUL_MAT f32` (`218`), `MUL_MAT_ID q8_0` (`81`), `GATED_DELTA_NET` (`329`), `CPY` (`449`), `FLASH_ATTN_EXT hsk=512` (`113`), `test-hc-fuse-plan`, `test-cpu-hc-fuse`, `test-qsa-idxk-cache`, `test-kv-prev-tokens` (`3000/3000`), `test-c27r6-champion-defaults` (`157/157`), `test-lsa-cpu`, `test-fa-sparse-topk`.

### Wave 6–7 E22 Receipts (`epyc-inference-research/data/c26-campaign-20261130/`)

- **`S2-WAVE10-Q38FN-48T-NODES23.json` (`153aef8f2`):** 48T `Q38FN` (`--interleave=all`, `-mmp 0`): `d0` `pp512 347.75 -> 460.92 (+32.54%, peak 479.50)` / `tg64 27.91 -> 28.60 (+2.48%)`; `d64k` plain decode `A_w10_base 18.02` (`+6.37%` vs Wave 8 `16.94`) -> `B_w10_hcfuse21 16.82` (`-6.64%` cache-miss planner drag) -> **`C_w10_idxk_cache 26.65 t/s` (`+47.87%`, `+136.85%` vs initial `11.25`)**.
- **`S2-WAVE11-Q38FN-48T-NODES23.json` (`0b7a65392`):** 48T `Q38FN` (`--interleave=all`, `-mmp 0`):
  - `d0` `pp512`: **`486.65 t/s` (`+35.21%` vs sealed `359.92`, peak `496.93 t/s` on 48T)**; `tg64`: **`28.64 t/s` (`+3.33%`, peak `29.17`; stock `Q8_0` `28.64` slightly ahead of `1row 28.44`/`2row 28.48` on Q38FN skinny rows)**.
  - Live greedy parity (`A_sealed` vs `C_w11_full` with `HC_FUSE V2.2 + REPACK + IDXK_CACHE + KV_PREV_FAST`): **`bit_exact = True` (`sha12 6a3931876a29`)**.
  - `d64k` plain decode: `A_w11_hc0_idx0 17.84` -> **`B_w11_hc1_idx0 18.12 (+1.60%, flat planner V2.2 eliminated -6.64% drag & cut 64k prefill -14.8s)`** -> **`C_w11_hc1_idx1 27.35 ± 0.03 t/s` (`+53.29%` vs `hc0`, `+143.09%` / `2.43×` vs initial `11.25`, 96% of `d0` speed at 64k!)**.
- **`S2-WAVE11-Q38FN-MTP-D5-D32K-48T-NODES23.json` (`7966bcd1b`):** 48T `Q38FN + MTP D5` `d32k` (`pn=30,622`, `n_predict=128`, `--interleave=all`, `-mmp 0`, `f16` KV):
  - `A_sealed`: `pp 248.49 / tg 23.09 t/s`
  - `B_w11_core`: **`pp 307.24 (+23.64%) / tg 37.44 t/s (+62.13% vs A_sealed, +80.77% vs Wave 9b 20.71)`**
  - **`C_w11_max` (`+ FUSE_UPGATE_ALL_MT=1 + GDN_SNAP_INPLACE=1 + ROUTER_BF16=1 + CONV_STATE_FWD=1`):** **`pp 310.45 (+24.93%) / tg 38.10 t/s` (peak `38.45`, `+64.98%` vs `A_sealed`, `+83.95%` vs Wave 9b `20.71`, `B == C` 100% bit-exact `sha12 05c757829fb3`)**.

## Wave 12 & Wave 13 Landed Work, KLD Audit, & Sealed `C27-r7-cpu` Wave 13 Store (`287980f87`)

- **Q38FN KLD Sensitivity Audit (Resolved — Zero Kernel Bugs):** Investigated `llama-perplexity` `Max KLD ~1.1` / `Same top p ~93.8%` vs `C27-r6` (`339922d77`) via library swap (`libllama.so.0` `100.000%` identical), exact `ggml-cpu` bisect, and `C27-r6` self-sensitivity check: running sealed `C27-r6` against itself across `-t 16` vs `-t 24` produces `Mean KLD 0.0417 / Max KLD 0.818 / Same top p 93.92%` (`GGML_IQK_FA=0` vs `1` gives `Max KLD 1.66 / 94.12%`) due to Q38FN's 512-expert MoE top-10 discrete router + 36-layer GDN recurrence amplifying 1-ULP FP reassociation. Wave 12 bare 8-chunk WikiText-2 PPL improved vs `C27-r6` (`2.0698` vs `2.0929`, `Same top p 95.44%`), and live greedy parity is 100% bit-exact (`d0 sha12 6a3931876a29`, `MTP D5 pn=19370 sha12 a42103837421`).
- **5 Atomic Commits Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`080508230..287980f87`, 25 total atop `339922d77`, 0 file overlap with S1 GPU branch):**
  - `7500951f3` (Wave 12A): `repack.cpp` barrier-free D1 (`ids->ne[1]==1`) + `cne1`-weighted D5 (`ids->ne[1] in 2..32`) flat-slab (`GGML_CPU_REPACK_FLATSLAB=1` default ON; `168/168` `MUL_MAT_ID` TBO PASS).
  - `c0412cb86` (Wave 12B) + `973aa0a9c` (Wave 13C): `Q8_0` k-paired dense up+gate+SwiGLU with `R==1` pre-unpacked 2-chain ZMM specialization, auto-gated to `ne11>=2 || ne01>=2048` (`GGML_CPU_Q8_0_DENSE_UPGATE=1` default ON, `=2` force all; `220/220` `test-cpu-35g-fused-quants` PASS).
  - `83faf56d9` (Wave 12C): Promoted `GGML_CPU_HC_FUSE`, `LLAMA_KV_PREV_FAST`, `LLAMA_QSA_IDXK_CACHE` to default ON (`=0` kill-switches) + AVX-512 in-register BF16 router widening (`166/166` `test-c27r6-champion-defaults` PASS).
  - `287980f87` (Wave 13A+B): Unconditional single-pass `NC=5` F32 GEMM (`2x` router DRAM cut on MTP D5 `503.3->251.7 MB/step`) + bit-exact `GGML_ROUTER_BF16` multi-column shadow (`126/126` `test-router-bf16` PASS; kept default-OFF because single-node `malloc()` shadow regresses `--interleave=all` NUMA BW) + O(1) use-count-guarded 6-op GDN `SSM_CONV->SILU->VIEW(q)->L2_NORM(q)->VIEW(k)->L2_NORM(k)` fuse (`GGML_CPU_GDN_CONV_L2_FUSE=1` default ON, `-108` barriers/step & `-20.6 MB/step` MTP D5; `test-gdn-conv-l2-fuse` PASS `<=4.77e-7`, confirmed live engagement on Q38FN).
- **E22 48T Nodes 2+3 Uncontended Receipts (`epyc-inference-research` `21a1eefdb`):**
  - `S2-WAVE12-Q38FN-48T-NODES23.json`: 0-env bare `d0 pp512 435.92 (+26.95%) / tg64 28.97 (+4.17%)`, **`d64k` plain `26.97 t/s` (peak `27.67`, `+110.03% / 2.10x` vs `C27-r6` bare `12.84`, `-57s` prefill)**, live greedy `bit_exact=True`.
  - `S2-WAVE13-Q38FN-48T-NODES23.json`: 0-env bare `d0 pp512 455.70 (+27.97%, peak 463.33)` / **`tg64 29.06 (+4.85%, peak 29.34)`** (bit-exact `sha12 6a3931876a29`; O(1) `GDN_CONV_L2_FUSE` added `+3.85 pp512` / `+0.31 tg64`); **0-env bare `MTP D5` (`pn=19,370`, `f16 KV`) `pp 359.17 (+27.03%) / tg 41.37 t/s` (peak `42.02 t/s`, `+42.92%` vs `C27-r6` bare `28.94`, 100% bit-exact `sha12 a42103837421`)**.
  - `S2-WAVE13-DS41-48T-NODES23.json`: DS41 (`-mmp 1`, all 9 shards `501.6 GB` auto-evicted -> `836 GB` free): `d0 pp512 105.08 (+8.66%) / tg64 14.37 (+3.31% via W13-C tall shexp vs C27-r6 bare 13.91, +1.55% over ne11>=2-only)`, `d8k q8_0 KV 14.68 (+16.89%, peak 15.56)`, `d8k f16 KV 15.40 (+3.79%, peak 15.67)`.
- **Permanent Sealed Store & Serving Config Updated:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-287980f87-c27r7-cpu/` (`llama_version 10898`, `$ORIGIN` RUNPATH normalized, `SHA256SUMS` `5f85503b305827a7...` OK, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS); updated `docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json` and `handoffs/active/kernel-champion-and-promotion.md`.

## Wave 14 Landed Work & Sealed `C27-r7-cpu` Wave 14 Store (`1818711cf`, `b10901`)

- **3 Atomic Commits Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`110c3c82c`, `8aaa7cec8`, `1818711cf`; 28 total atop `339922d77`; 1 benign overlapping file `src/llama-graph.cpp` with S1 GPU branch):**
  - `110c3c82c` (Wave 14A): Fixed all 3 `GGML_ROUTER_BF16` bugs (anonymous `mmap` inheriting `MPOL_INTERLEAVE`, `>=1 MiB` byte floor, O(1) 4-word spot-check) + promoted `GGML_ROUTER_BF16` & `GGML_CONV_STATE_FWD` to default-ON (`174/174` `test-c27r6-champion-defaults`, `126/126` `test-router-bf16` PASS) + MT `SIGMOID` (`>=16384`) + O(1) `GGML_CPU_SIGMOID_MUL_FUSE`.
  - `8aaa7cec8` (Wave 14B): CPU-only default-ON `LLAMA_GDN_SNAP_INPLACE` (`ggml_backend_buft_is_host` + CPU device check; `-1.70 GB/step`, `-36` barriers/step MTP D5) + chain-`par_d` NT-store fix (`-566 MB/step` cold RFO reads) + AVX-512 `MOE_TOPK_NORM` (`329/329` `GATED_DELTA_NET` TBO PASS).
  - `1818711cf` (Wave 14C): AVX-512 VNNI scattered-pointer multi-row `iq4_nl_8x8` (`nr=2..4`, `GGML_CPU_REPACK_IQ4NL_MR=1` default-ON) + 1-stream `TILE_R=16` `MXFP4` `ny=1` fused `up+gate` (`79/79` `MUL_MAT_ID` `iq4_nl|mxfp4` TBO PASS).
- **E22 48T Nodes 2+3 Uncontended Receipts (`epyc-inference-research` `7acd86399`):**
  - `S2-WAVE14-Q38FN-48T-NODES23.json`: 0-env bare `d0` `pp512 466.72 (+30.12% vs C27-r6, peak 473.58)` / **`tg64 29.59 (+5.14% vs C27-r6, +1.72% vs W13, peak 29.74)`** (bit-exact `sha12 6a3931876a29`); **0-env bare `MTP D5 pn=19370` `pp 361.83 (+6.20% vs W13)` / `tg 42.59 t/s` (`+2.30%` vs W13 `41.63`, `+47.2%` vs `C27-r6` bare `28.94`, peak `43.15 t/s`, 100% bit-exact `sha12 a42103837421` across all 6 visits)**.
  - `S2-WAVE14-DS41-48T-NODES23.json` (`-mmp 0`, all 9 shards `501.6 GB` evicted -> `899.7 GB` free): `d0 tg64 16.77 (+1.14% vs W13 bare, peak 16.95 at 0-env)`, `d8k q8_0 KV 15.20 (-1.01%)`.
- **Permanent Sealed Store & Serving Config Updated:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-1818711cf-c27r7-cpu/` (`llama_version 10901`, `68` files + `12` symlinks, `$ORIGIN` RUNPATH first, `SHA256SUMS` `0657f3eb56d3a289...` OK, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS); updated `docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json` and `handoffs/active/kernel-champion-and-promotion.md`.
- **0-Env Bare `Q38FN + MTP D5 d32k & d64k` Confirmation (`epyc-inference-research` `01f8c5785`, `S2-WAVE14-Q38FN-MTP-D5-D32K-D64K-48T-NODES23.json`):** Sealed W14 (`1818711cf`) vs sealed `C27-r6` (`339922d77`) at ZERO extra env vars: `d32k (pn=33,161)` `pp 254.31 -> 319.43 (+25.61%) / tg 20.92 -> 35.09 t/s (+67.68%, peak 35.43)`; `d64k (pn=66,299)` `pp 182.95 -> 222.98 (+21.88%) / tg 14.93 -> 37.31 t/s (+149.96% / 2.50x, peak 37.38, -62s wall)`.

## Wave 15 & Wave 16 Landed Work & Sealed `C27-r7-cpu` Wave 16 Store (`3a01a3fdd`, `b10905`)

- **4 Atomic Commits Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`64eb4ebca`, `1c05b4921`, `0365b93ba`, `3a01a3fdd`; 32 total atop `339922d77`):**
  - `64eb4ebca` (Wave 15A+C): DS41 `mqa512` CCD-aligned split mapping (`sp = t/n_groups`, eliminates 6x redundant DRAM KV reads) + pre-packed ZMM `Q8_0` KV + 4-op GDN `build_norm_gated` fusion (`GGML_CPU_RMS_NORM_GATED_FUSE=1`, `-36` barriers/step, bit-exact).
  - `1c05b4921` (Wave 15B): **`Q38FN` multi-token fused MoE `up+gate+SwiGLU` for `IQ3_S` + `IQ4_XS` (`GGML_IQK_FUSE_UPGATE_IQ34_MT=1` default-ON, covering all 48/48 Q38FN layers)** + `IQ4_NL` `mr` stack-cached bias/scale & `NR=5` & BW-weighted D5 flat-slab + `IQ3_S` prefetch & register-kept `sv`.
  - `0365b93ba` (Wave 16): **Zen 5 AVX-512 VNNI + `iqk` ZMM `NVFP4` kernel suite** (`GGML_IQK_NVFP4=1` default-ON; 512-bit `ggml_vec_dot_nvfp4_q8_0` fallback in `quants.c` + Zen 5 ZMM `ny=1..8` & fused `up+gate` in `iqk_gemm_legacy_quants.cpp`; `43/43 MUL_MAT` + `73/73 MUL_MAT_ID` PASS; `n=512` `2.57x` `2.52 TFLOPS` vs W14 AVX2 `980 GFLOPS`).
  - `3a01a3fdd` (MXFP4 cleanup): Dropped 16 KiB `ay_neg_pre` stack buffer in `MXFP4` `ny=1` kernels (kept `da_pre` gated on `nrc_x>=32` + direct `_mm512_mask_sub_epi8` + `+16` T0 prefetch; `GGML_IQK_MXFP4=1` `MUL_MAT` & `MUL_MAT_ID` PASS).
- **E22 48T Nodes 2+3 Uncontended Receipts (`epyc-inference-research` `dfa1e2172`):**
  - `S2-WAVE15-Q38FN-48T-NODES23.json`: 0-env bare `d0 tg64 25.96 -> 26.46 (+1.94%)`, live greedy `bit_exact` (`sha12 5a0d94e92357`); **`MTP D5 (pn=21,610)` `A_w14 34.09` / `C_w15_iq34mt=0 33.68` -> `B_w15_bare 36.71 t/s` (`peak 37.90`, `+7.66%` vs W14, `+8.98%` causal gain, `224/224` chars exact)**.
  - `S2-WAVE15-DS41-48T-NODES23.json`: Warm `d8192 q8_0 KV` `16.16 -> 16.06` (`-0.61%`, `GGML_ROUTER_BF16=0` neutral `-0.38%`), prompting `3a01a3fdd` `ay_neg_pre` removal; all 9 DS41 shards (`501.6 GB`) evicted (`848 GB` free across all 4 NUMA nodes).
  - `S2-WAVE16-INK2-NVFP4-48T-NODES23.json` (`INK2-NVFP4-PI-DSPARK-EVAL-1` Zen 5 CPU arm): `Inkling-2-Mini-NVFP4.gguf` (`17.63 GB`, `0.0029 KLD`): `d0` **`pp512 177.39 -> 254.29 (+43.35%, +12.1% faster than IQ3_S 226.82)`** / `tg64 22.30 -> 22.78 (+2.13%)`; `d8192` **`pp512 144.96 -> 205.27 (+41.61%, +16.0% faster than IQ3_S 176.93)`** / `tg64 16.41 -> 16.58 (+1.02%)`; served `-c 32768 -np 1` + `DSpark Q8_0`: `plain 22.98` -> **`dspark_n3 37.60 t/s avg (40.30 peak, +63.6%, alpha=0.607)`**.
- **Permanent Sealed Store & Serving Config Updated:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-3a01a3fdd-c27r7-cpu/` (`llama_version 10905`, `76` files + `12` symlinks, `$ORIGIN` RUNPATH first, `SHA256SUMS` `604efb0ac034417a...` OK, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS); updated `C27-r7-cpu.serving-config.json`, `kernel-champion-and-promotion.md`, and `model-evaluation-queue.md`.

## Wave 17 & `SPEC-PARD-ALPHA-CPU-CHECK-1` Closure

- **`SPEC-PARD-ALPHA-CPU-CHECK-1` CLOSED (`[x]`, `NO-GO` stop-on-futility; `epyc-inference-research` `81436640d`, `epyc-root` `2191a2c95`):** Offline 24T CPU PyTorch BF16 greedy eval of `PARD-Qwen3-0.6B` vs `Qwen3-4B-Instruct-2507` across 24 frozen prompts (`8 humaneval + 8 gsm8k + 8 math_500`, `64` tok/prompt) measured `K=4 alpha=0.7138`, **`K=8 alpha=0.5500` (`-31.3%` vs `DFlash2 ~0.80`)**, `K=12 alpha=0.4105`, `K=16 alpha=0.3205`, plus vocab (`151936` vs `248320`), `llama.cpp` support, and ROCm `6.2.0-66` vs `6.3.2` blockers.
- **Wave 17 (`87abdb232`, `epyc-inference-research` `d23178529`, `S2-WAVE17-INK2-Q38FN-48T-NODES23.json`):** Landed AVX-512 `tanh`/`clamp`/`ssm_conv` + Inkling-2-Mini `clip`/`SITU`/`RMS-concat` pure-CPU fusions on `experimental/c27r6-s2-cpu-bw-20261201`. Paired 48T Nodes 2+3 E22 ABBA vs sealed Wave 16 (`3a01a3fdd`):
  - `Inkling-2-Mini-NVFP4`: `d0` **`tg64 24.996 -> 32.484 t/s (+29.96%, peak 32.709)`** / **`pp512 251.675 -> 297.271 (+18.12%, peak 301.462)`**; `d8k` **`tg64 18.586 -> 22.066 (+18.72%, peak 22.083)`** / **`pp512 205.298 -> 221.726 (+8.0%, peak 222.631)`**; served `-c 32768 -np 1` **`plain 24.723 -> 31.913 t/s (+29.08%, peak 32.268)`**, `dspark_n3 41.31 -> 42.567 t/s (+3.04%, peak 43.627, alpha=0.549 vs 0.6074)`. `ink2fuse=0` greedy parity matches W16 `290/290` chars (`sha12 883809e0bb34`); bare W17 diverges at char `13/258`.
  - `Q38FN d0`: neutral (`pp512 469.386 -> 463.738 [-1.2%]`, `tg64 29.678 -> 29.609 [-0.23%]`).

## Wave 18 Landed Work & Sealed `C27-r7-cpu` Wave 18 Store (`f30cf5e00`, `b10907`)

- **2 New Commits Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`87abdb232`, `f30cf5e00`; 34 total atop `C27-r6` `339922d77`):**
  - `87abdb232` (Wave 17): AVX-512 `ggml_vec_tanh_f32` (`GGML_VEC_TANH=1` default-ON), MT/AVX-512 `clamp_f32`, AVX-512 `nc==4` `ssm_conv_rows_f32`, Inkling-2-Mini pure-CPU `clip()`/`LLM_FFN_SITU`/`RMS+RMS+CONCAT` fusions (`GGML_CPU_INK2_FUSE=1` default-ON).
  - `f30cf5e00` (Wave 18): Promoted `GGML_IQK_IQ4XS_REPACK=1` to default-ON (`=0` kill-switch; verified 4-chunk PPL `2.6054` vs `2.6425`), AVX-512 `gdn-conv-l2-fuse.cpp` (`nc==4` + L2), AVX-512 `l2_norm_f32`, Inkling-2-Mini `control()` `TANH+MUL+SUB/ADD` + `convolve()` `ADD+SCALE` + `mix()` multi-`CONCAT(dim=1)->RMS_NORM` fusions.
- **E22 48T Nodes 2+3 Uncontended 0-Env Bare Receipts (`epyc-inference-research` `05904fc05`, `S2-WAVE18-INK2-Q38FN-48T-NODES23.json` vs sealed W16 `3a01a3fdd`):**
  - **`Inkling-2-Mini-NVFP4` (`17.63 GB`, `0.0029 KLD`):** `d0` **`pp512 278.51->311.94 (+12.00%, peak 313.61, +76.8% vs W14 177.39)`** / **`tg64 25.37->33.13 (+30.60%, peak 34.23, +53.5% vs W14 22.30)`**; `d8192` **`pp512 210.80->230.23 (+9.22%)`** / **`tg64 18.43->22.21 (+20.48%)`**; served `-c 32768 -np 1` **`plain 24.47->33.10 (+35.26%)`**, `DSpark n=3` **`43.07->44.23` (`peak 45.17 t/s`)**; 4-chunk WikiText-2 PPL `6.7189` vs `6.7073`.
  - **`Q38FN 125B` (`UD-IQ4_XS`):** `d0` **`pp512 461.21->503.93 (+9.26%, peak 511.27, +40.5% vs C27-r6 358.69)`**, **`pp2048 454.17->492.39 (+8.42%)`**, `tg64 29.63`; `MTP D5 (pn=21,610)` `pp 350.05->362.96 (+3.69%, wall 63.17s vs 64.97s; tg 35.32 on 168 draft toks vs 39.74 on 150 draft toks due to 1-ULP prefill repack tie-break)`.
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-f30cf5e00-c27r7-cpu/` (`llama_version 10907`, `f30cf5e00ae109e0b4455707d7e02970a698552f`, `82` files + `12` links, `$ORIGIN` first, `SHA256SUMS` `a36e3d6c1c0e5049b1a4acbbeef2ecddcc046683e8a525065f934887409278ed`, `verify_ggml_linkage` 4/4 PASS, `verify_kernel_store` 4/4 PASS, `test-c27r6-champion-defaults` 174/174, `test-gdn-conv-l2-fuse` PASS `<=8.94e-8`, TBO `MUL_MAT`/`MUL_MAT_ID` `iq4_xs|iq3_s` + `L2_NORM` + `RMS_NORM` + `CONCAT` + `TANH` + `CLAMP` + `SSM_CONV` ALL PASS).
- **2026-12-02 96T Full-Box Validation (`epyc-inference-research` `e3b8832f9`, `S2-WAVE18-Q38FN-96T-FULLBOX.json`):** Paired ABBA on `Q38FN 125B` (`--physcpubind=0-95 --interleave=all -mmp 0`) vs sealed `C27-r6` (`339922d77`): `d0 pp512 405.267 -> 513.754 t/s` (`+26.77%`, peak `525.365`), `d0 pp2048 408.600 -> 511.466 t/s` (`+25.18%`), `d0 tg64 27.662 -> 28.668 t/s` (`+3.64%`, peak `29.081`), `d64k tg32 13.972 -> 28.095 t/s` bare 0-env (**`2.011x` / `+101.08%`**, peak `28.751`, `98.0%` of `d0`), and `28.187 t/s` w/ `IDXK_CACHE=1` (**`2.017x` / `+101.74%`**, `98.3%` of `d0`).

## Wave 19 & Wave 20 Landed Work & Sealed `C27-r7-cpu` Wave 20 Store (`ca0fc3a48`, `b10908`)

- **Commit Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`ca0fc3a48`, 35 total atop `C27-r6` `339922d77`, 100% pure-CPU `ggml/src/ggml-cpu/`, ZERO Inkling; Wave 19 `IQ4XS_MOE_UPGATE` reverted and superseded):**
  - `GGML_CPU_GDN_STATE_FWD=1` (`-432 MiB/tok` plain / `-216 MiB/step` MTP), `GGML_CPU_GDN_CONV_SCATTER_FUSE=1` (`-396 bar/verify` MTP), `GGML_CPU_SHEXP_GATE_ADD_FUSE=1` (`-96 bar/step`), `GGML_CPU_QSA_IDXK_POOL_FUSE=1` (`-72 bar/tok`), `GGML_CPU_GDN_GATE_FUSE=1` (`-72 bar/tok` AVX-512 `ADD+SOFTPLUS+MUL`), `GGML_IQK_IQ4XS_SKINNY_REPACK=1` (`Q8_K_R16` skinny-branch repack), `GGML_CPU_BLOCK8_MAXPOOL_FUSE=1` (`DS41` 29-node candidate-mask block-8 max-pool).
- **E22 48T Nodes 2+3 Uncontended Receipts (`epyc-inference-research` `e567f6430`, vs Wave 18 `f30cf5e00`):**
  - `S2-WAVE20-Q38FN-48T-NODES23.json`: `Q38FN 125B` **`MTP D5` (`pn=29,171`) `45.14 -> 48.29 t/s` (`+6.98%`, peak `49.36 t/s`, `2.09x` vs `C27-r6` `23.09`, `pp 321.27 -> 322.66`)**, `d0 tg64` `29.76 -> 30.31 t/s` (`+1.83%` causal from `GDN_STATE_FWD` vs `w20_nostatefwd` `29.81`; follow-up `GGML_IQK_IQ4XS_SKINNY_REPACK=1` ABBA hit `pp512 521.04 ± 0.10 t/s` `+3.25%` / `tg64 30.58`, peak `30.87`), `d0 pp2048` `492.06 -> 504.29 t/s` (`+2.49%`), 4-chunk WikiText-2 PPL `2.1457 -> 2.1277`.
  - `S2-WAVE20-DS41-48T-NODES23.json`: `DS41` `d8192` (`q8_0` KV) `pp512 82.52 -> 83.10` (`+0.71%`), `tg32 14.44 -> 14.60` (`+1.05%`); all 9 shards (`501.6 GB`) evicted.
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-ca0fc3a48-c27r7-cpu/` (`llama_version 10908`, `ca0fc3a484a02d7fc2aa522a3dd61397f3b0604f`, `SHA256SUMS` `b84af5c93d5e9c658edee07b24e3576cc40254ba6fa63ad492ebe21c43006705`, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS, `test-c27r6-champion-defaults` 174/174, `test-cpu-35g-fused-quants` 220/220, `test-gdn-conv-l2-fuse` PASS, `test-qsa-idxk-cache` bit-identical OK).

## Active / Next Wave

1. **`POST1129-CPU-NONWEIGHT-LEVERS` CLOSED (`[x]`, `epyc-inference-research` `c1b0976b5`, `POST1129-CPU-NONWEIGHT-LEVERS-PER-LEVER-NODES23.json`):** Per-lever 2–3 pair leave-one-in ABBA on sealed Wave 20 `ca0fc3a48` (`Q38FN UD-IQ4_XS + MTP-Q8_0`, 48T Nodes 2+3) finalized all 6 levers: **KEEP** (0-diff, already wired in `c25_overnight_20261130` & `C27-r7-cpu.serving-config.json`): `LLAMA_KV_PREV_FAST` (`d1k +1.17%` `CI95 [+0.69%, +2.07%]`, `d32k +4.95%` `CI95 [-0.21%, +8.68%]`, `3/3` exact) and `GGML_CPU_TOPK_SELECT` (`d1k +3.06%` `CI95 [+1.00%, +6.04%]`, `d32k pp +1.7%`, `d32k tg -1.22%`, `3/3` exact); **DROP**: `GGML_Q38FN_GDNPROJ_FUSE` (`d1k -12.31%`, `d32k +10.37%`, `0/3` exact); **FUTILITY_STOP @ pair 2**: `GGML_CONV_STATE_FWD` (`d1k -0.37%`, `d32k -0.08%`, `2/2` exact, absorbed by Wave 20 `GDN_STATE_FWD` + `GDN_CONV_SCATTER_FUSE`), `GGML_IQK_IQ4_NL` (`d1k -12.88%`, `d32k -6.74%`, `0/2` exact — keep OFF), and `GGML_IQK_IQ3S_REUSE` (`d1k +0.23%`, `d32k -2.52%`, `2/2` exact).
2. **`AKX-ALL-13a` CLOSED (`[x]`, `KEEP_PRODUCTION -t 96`, `epyc-inference-research` `81be72f38`, `AKX-ALL-13A-Q38FN-96T-FULLBOX.json`):** E22 96T full-box (`q0-q3`, `--interleave=all --no-mmap`, ABCCBA) `Q38FN + MTP D5` on sealed Wave 20 `ca0fc3a48`: `t96_tb96` (`d1k 1,075 tok pp 423.21 / tg 46.81 / wall 4.595s` `2/2` exact `c4a954163ce2`; `d32k 31,351 tok pp 337.90 / tg 44.35 / wall 95.051s` `2/2` exact `1af923890d1d`) beats `t48_tb96` (`d1k pp 428.16 / tg 45.23 [0.966x] / wall 4.636s [-0.89%]`; `d32k pp 340.17 / tg 42.18 [0.951x] / wall 94.529s [+0.55%]`) — `t48_tb96` fails both `>= 3%` e2e and `>= 0.99x` decode (`KEEP_PRODUCTION -t 96`; vs `-t 48 -tb 48` `5.415s / 101.808s`, `-tb 96` gains `+7.0%..+8.1%` pp & `-7.3s` `d32k` wall). Wave 20 (`ca0fc3a48`) vs `C27-r6` (`339922d77`) 96T MTP D5: `d1k pp 345.32 -> 423.21 (+22.56%)`, `tg 41.37 -> 46.81 (+13.15%, peak 47.58)`; `d32k pp 294.97 -> 337.90 (+14.55%)`, **`tg 25.56 -> 44.35 t/s (+73.55% / 1.74x, peak 45.67)`**, `wall 110.13s -> 95.05s`.
3. **`POST1129-CPU-QUANT-LADDER` CLOSED (`[x]`, `epyc-inference-research` `30e846f9f`, `POST1129-CPU-QUANT-LADDER-48T.json` & `POST1129-CPU-QUANT-LADDER-96T.json`):** Sealed Wave 20 `ca0fc3a48` (`E22` DDR5-5600, `--interleave=all -mmp 0`): **96T:** `q38fn_ud_iq4_xs` **`pp512 556.00 (CV 1.18%) / tg128 33.89 / MTP d1k 63.36 t/s`** (beats `q38fn_iq3_xxs` `318.36 / 33.54 / 47.95` on every metric), `a3b_q8_0` `1144.77 / 68.70 / MTP d1k 64.21`, `a3b_q4_k_m` `1024.28 / 87.35 (+27.1%)`; **48T:** `a3b_q8_0` `1088.48 / 59.77 / MTP d1k 64.02`, `a3b_q4_k_m` `1066.40 / 78.32 (+31.0%)`, `q38fn_ud_iq4_xs` `514.98 / 30.55 / MTP d1k 54.84` vs `q38fn_iq3_xxs` `245.82 / 31.48 / MTP d1k 40.48`. **Pareto:** `Q38FN` CPU `UD-IQ4_XS` strictly dominates `IQ3_XXS` under Wave 20 AVX-512 `IQ4_XS` ZMM + `Q8_K_R16` repack (`+32–35%` MTP, `1.75–2.09x` prefill, 16c PPL `3.3725` vs `3.3900`); `A3B` CPU `Q4_K_M` wins raw decode (`+27–31%`, flat PPL `6.2502` vs `6.2589`) while `Q8_0` stays preferred for embedded MTP (`64.2 t/s`) & peak prefill (`1,145 t/s`).
4. Next: unified `C27-r7` CPU+GPU fold.

## Wave 21 Landed Work & Sealed `C27-r7-cpu` Wave 21 Store (`ea2c4b40e`, `b10909`)

- **Commit Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`ea2c4b40e`, 36 total atop `C27-r6` `339922d77`, 100% pure-CPU `ggml/src/ggml-cpu/`):**
  - `GGML_CPU_DS41_MOE_ROUTE_FUSE=1` (DS41 12-op `SQRT_SOFTPLUS` MoE routing fusion, `-120 bar/tok` decode / `-320 bar/step` prefill).
  - `GGML_CPU_DS41_ROPE_CONCAT_FUSE=1` (DS41 `ROPE[_BACK]+CONCAT` fusion, `-128 bar/tok`).
  - Wave 21C `fa_sp_scores_q8_zmm` reverted after `-2.26%` Q38FN `d32k q8_0` KV regression (`28.27 -> 27.63`).
- **E22 48T Nodes 2+3 Uncontended Receipt (`epyc-inference-research` `fb6e4bc0f`, `S2-WAVE21-DS41-Q38FN-48T-NODES23.json`, vs Wave 20 `ca0fc3a48`):**
  - `DS41` `d8192 q8_0 KV`: `pp512 80.11 -> 84.07 (+4.94%, peak 84.31)`, `tg32 14.56 -> 14.63 (peak 14.86)`.
  - `DS41` `d0`: `pp512 103.03 -> 103.88 (+0.82%)`, `tg32 15.32 -> 15.46 (+0.87%, peak 15.67)`.
  - All 9 DS41 shards (`501.6 GB`) evicted after bench run.
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-ea2c4b40e-c27r7-cpu/` (`llama_version 10909`, `ea2c4b40e40ea13b7b528ec837f6a8eb705bc05b`, `SHA256SUMS` `3d0eb6dfba3a1c078b86a7d7fc053599c6cd023dd409604bc6726b907f05ec4f` across 88 files, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS, `test-c27r6-champion-defaults` 174/174, `test-fa-sparse-topk` ALL OK).
- Updated `C27-r7-cpu.serving-config.json`, `kernel-champion-and-promotion.md`, and `2026-12-02.md`.
- **`POST1129-CPU-SPECDEC-RECAL` CLOSED (`[x]`, `epyc-inference-research` `26ae26def`, `POST1129-CPU-SPECDEC-RECAL-Q38FN-D32K-CI95-NODES23.json`):** 3-block CI95 on sealed Wave 21 `cpu-20261202-ea2c4b40e-c27r7-cpu` (`Q38FN 125B` 48T, `pn=29,899`, `--interleave=all --no-mmap`): `mtp_D4_p50` (default) `34.505 ± 0.456 t/s` (`1.181x` vs `plain 29.222 ± 0.148`, `acc=0.7105`, `3/3` exact `0x3501e53e0494`), `mtp_D5_p50` `33.020 ± 0.120 t/s` (`-4.29%` vs `D4_p50`, CI95 `[-5.56%, -2.53%]`, `acc=0.6795`, `3/3` exact), `mtp_D4_p00` `31.191 ± 0.320 t/s` (`-9.60%` vs `D4_p50`, CI95 `[-10.87%, -8.85%]`, `acc=0.4621`). Verdict: KEEP default `(D=4, p_min=0.50, draft_head=exact, draft_window=OFF)` for `Q38FN` CPU (`model_registry.yaml` unchanged) and `(D=4, p_min=0.50..0.75)` up to `d16k` / MTP-OFF past `d16k` for `A3B` CPU.

## Wave 22 Landed Work & Sealed `C27-r7-cpu` Wave 22 Store (`93f975c87`, `b10910`)

- **Commit Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`93f975c87`, 37 total atop `C27-r6` `339922d77`, 100% pure-CPU `ggml/src/ggml-cpu/`):**
  - Flattened 43x `IQ4_NL` `down_proj` activation quant across all threads (`repack.cpp:4508`).
  - AVX-512 bit-exact `MOE_WSUM_FOLD` (`ggml-cpu.c:6056`).
  - In-register AVX-512 `Q8_K` `bsums` (`arch/x86/quants.c:580`).
  - `Q6_K` `ny=1` prefetch (`iqk_gemm_kquants.cpp:1361`, `5x/verify` MTP `lm_head`).
  - `GGML_CPU_LID_VNNI=1` DS41 AVX-512 VNNI `lightning_indexer` (`ops.cpp:17358`).
- **E22 48T Nodes 2+3 Uncontended Receipt (`epyc-inference-research` `a5df473ed`, `S2-WAVE22-Q38FN-DS41-48T-NODES23.json`, vs Wave 21 `ea2c4b40e`):**
  - `Q38FN`: `d0 pp512 523.31 -> 525.84` (new 48T record), `tg64 30.38 -> 30.41` (peak `30.66`), `MTP D5 d1k pp 414.58 -> 424.46 (+2.38%)`, `d32k tg 50.33 -> 50.53` (`100%` bit-exact `0x981d18feb011` / `0x8e53ce74eecb`).
  - `DS41`: `d8192 q8_0 KV pp512 83.52 -> 85.16 (+1.96%, peak 85.44)`, `tg32 14.77 -> 14.91 (+0.98%, peak 14.97)`; all 9 DS41 shards (`501.6 GB`) evicted.
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-93f975c87-c27r7-cpu/` (`llama_version 10910`, `93f975c873002b283961e7cb4bea62822d468893`, `SHA256SUMS` `eaed8dd7dedf2ea69e0f8839cc1abd92efb7c0a46b3c81442f9bf26d7531fa87`, `verify_ggml_linkage.sh` 4/4 PASS, `verify_kernel_store.sh` 4/4 PASS, `test-c27r6-champion-defaults` 174/174, `test-cpu-35g-fused-quants` 220/220).
- Updated `C27-r7-cpu.serving-config.json`, `kernel-champion-and-promotion.md`, and `2026-12-02.md`.
- **E22 96T Full-Box Headline Receipt vs `C27-r6` (`epyc-inference-research` `aaa820ed0`, `S2-WAVE22-Q38FN-DS41-96T-FULLBOX.json`):**
  - `Q38FN`: `d0 pp512 422.5 -> 552.7 (+30.8%) / pp2048 405.4 -> 537.8 (+32.7%) / tg64 27.65 -> 34.33 (+24.2%)`; `MTP D4 d1k pp 351.2 -> 423.7 (+20.6%) / tg 50.57 -> 51.26 (+1.4%)`; `d32k pp 291.7 -> 354.8 (+21.7%) / tg 31.32 -> 54.42 (+73.8%, peak 54.89)`.
  - `DS41`: `d0 153.3/18.74 -> 155.5/19.03`; `d8192 q8_0 KV pp512 121.4 -> 123.2 (+1.5%) / tg32 16.83 -> 18.92 (+12.4%, peak 19.96)`.
- **`Q38P-1-POST1129` CLOSED (`[x]`, `LEVER_OPEN(f_plain=0.834, f_mtp_union=0.544)`, **`UNBLOCK_Q38P2`**, `epyc-inference-research` `cd474c7bc`, `Q38P-1-POST1129-48T-NODES23.json`):**
  - Wave 22 `93f975c87` on 48T Nodes 2+3 (`E22`, same-window `read-sum` median `277.60 GB/s`, 3P+3N paired visits/mode): reconciliation PASS (`plain G1=1.582%/G2=0.378%`, `mtp G1=0.975%/G2=0.836%`), `100%` bit-exact `N==P` on `S` & `SX` (`0x16f4be0234d1` / `0x0e6d5cb521e2`), profiler overhead `0.56%` (plain) / `0.98%` (mtp).
  - Plain `Q38FN`: `S=30.16`, `SX=30.05`, `P2(code16k)=29.54 t/s`, `pathrow 5.1528 GB/eval` in `22.27 ms` = **`231.40 GB/s` (`83.36%` of `read-sum`)**, eval wall `32.36 ms`.
  - MTP D4 `Q38FN`: `S=32.82 t/s` (`2.2165 tok/step`, `acc=0.5072`, `R_eff=3`, `union=21.42 experts/L`), `SX=38.45`, `P2(code16k)=51.82 t/s`; union-based step `10.207 GB` / `67.53 ms` = **`151.16 GB/s` (`54.45%` of `read-sum`)**; `draft_nodes_wall_share = 44.75%` (`>> 5.0%`) -> **`UNBLOCK_Q38P2`**.
- **`WRAP-8` CLOSED (`[x]`, `DROP_FUTILITY` on Wave 22 `93f975c87`, `epyc-inference-research` `7b1111938`, `WRAP8-STATIC-CHUNKS-W22-48T-NODES23.json`):** 5-block (20-visit) ABBA on quiet `nodes23-48t` (`E22`, `Q38FN UD-IQ4_XS`, `GGML_IQK=1`, `-mmp 0`, `OMP_PROC_BIND=close`): `pp512 511.68 -> 511.19 t/s` (`0.9990x`, A-CV `1.50%`), `pp2048 498.47 -> 499.01 t/s` (`1.0011x`, A-CV `0.996% <= 1.0%`), 5-block geomean **`1.00006x`** (`3/5` blocks > 1.0), running 3-block geomean `1.00089x < 1.002x` (triggers `stop-on-futility`); keep `GGML_STATIC_CHUNKS=0` default OFF.

## Wave 23 Landed Work & Sealed `C27-r7-cpu` Wave 23 Store (`9cb1c3d61`, `b10911`)

- **Commit Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`9cb1c3d61`, 38 total atop `C27-r6` `339922d77`):**
  - Wave 23D `delta-net-base.cpp:47` bug fix: `ggml_backend_cpu_buffer_type()` sets `.device = NULL` with `.is_host = true`, silently disabling `LLAMA_GDN_SNAP_INPLACE` since Wave 14B (`3.59 ms/step` = `5.46%` wasted MTP `CPY`). Fixed to accept `dev == nullptr || dev_type == CPU` when `is_host == true` (GPU/HIP VRAM & pinned host still rejected).
  - `GGML_CPU_PAD_FAST=1` (`=0` kill-switch; `ops.cpp`): parallel `(row, col_chunk)` `memset`/`memcpy` replacing scalar `i3`-inside-`i0` loop (`527 us/call` = `1.58 ms/step` MTP on `248,320`-wide `t_logits` pad).
  - `GGML_CPU_ARGMAX_FAST=1` (`=0` kill-switch; `vec.h`, `ops.cpp`, `ggml-cpu.c`): AVX-512 + parallel multi-thread `ARGMAX` preserving exact lowest-index tie-breaking (`152 us` plain + `0.66 ms/step` MTP).
  - `GGML_CPU_ARGSORT_RADIX=1` (`=0` kill-switch; `ops.cpp`, `ggml-cpu.c`): branchless 8-bit LSB radix sort on `(order_preserving_f32_key, idx)` with constant-byte pass skip + `n_tasks = MIN(n_threads, MAX(1, nrows))` (`1.00 ms/tok` plain `3.08%`, `1.08 ms/step` MTP).
- **E22 48T Nodes 2+3 ABBA Receipt (`epyc-inference-research` `93bd87e3c`, `S2-WAVE23-Q38FN-DS41-48T-NODES23.json`, vs Wave 22 `93f975c87`):**
  - `Q38FN 125B MTP D4`: `d1k tg 45.185 -> 52.175 t/s` (**`+15.47%`**, `100%` bit-exact `0x8e678764715e`, `pp 416.9 -> 433.8`); `d32k (pn=31,975) tg 40.650 -> 47.409 t/s` (**`+16.63%`**, `pp 327.1 -> 334.7`).
  - `Q38FN 125B MTP D5`: `d1k tg 43.195 -> 50.620 t/s` (**`+17.19%`**, peak `52.000`, `100%` bit-exact `0x8e678764715e`, identical `98/140` drafts); `d32k (pn=31,975) tg 43.358 -> 51.629 t/s` (**`+19.08%`**, peak **`52.158 t/s`** on 48T!).
  - Causal `d32k` decomposition (`verify_d32k_parity.py`): `w22_base 40.65` -> `w23_snap=0` (`PAD+ARGMAX+ARGSORT` only) `45.49 (+11.9%)` -> `w23_snap=1` (`+ GDN_SNAP_INPLACE` fix) **`49.28 (+8.33% further / +21.2% total)`**, `100%` bit-exact `snap=0 == snap=1` (`0x20388b7f3add`, `93/120` acceptance).
  - `Q38FN d0`: `pp512` peak `530.30 t/s` (mean `518.23 vs 523.63`), `pp2048 505.50 vs 506.29`, `tg64 28.30 vs 28.69`.
  - `DS41 d8192 q8_0 KV`: `tg32 9.098 -> 10.057 t/s (+10.54%)`, `pp512 82.31 vs 83.22` (all 9 shards evicted).
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-9cb1c3d61-c27r7-cpu/` (`llama_version 10911`, `9cb1c3d61f112b3747f3ded04e91d6d71cf1c0be`, `SHA256SUMS` `e3276e03b42344116a98aa77f868e23b4c58d15f9aa3427473ca56bb6bbee0ce` across 94 entries OK, `verify_ggml_linkage.sh` 4/4 PASS on `llama-bench`/`llama-server`/`llama-cli`/`llama-perplexity`, `test-backend-ops test -b CPU -o PAD,ARGMAX,ARGSORT` (48T) PASS, `test-c27r6-champion-defaults` PASS, `test-cpu-35g-fused-quants` `220/220` PASS, 48T bit-exact `test_w23_ops` stress test PASS).
- Updated `C27-r7-cpu.serving-config.json`, `kernel-champion-and-promotion.md`, and `2026-12-02.md`.
- **E22 96T Full-Box Headline Receipt vs Wave 22 & `C27-r6` (`epyc-inference-research` `45769bfd4`, `S2-WAVE23-Q38FN-96T-FULLBOX.json`):** `fullbox-96t` (`q0-q3`, `--physcpubind=0-95 --interleave=all`, `-mmp 0`, `GGML_IQK=1`) Wave 23 (`9cb1c3d61`) vs Wave 22 (`93f975c87`):
  - `Q38FN d0`: `tg64 33.480 -> 35.541 t/s` (**`+6.15%`**, peak **`35.802 t/s`**, **`+28.5%`** vs `C27-r6` `27.65`); `pp2048 527.090 -> 536.958` (`+1.87%`, peak **`543.218`**, **`+32.5%`** vs `C27-r6` `405.39`); `pp512 536.537 -> 533.282` (peak `544.097`).
  - `Q38FN MTP D4`: `d1k tg 53.708 -> 64.915 t/s` (**`+20.86%`**, peak **`65.859`**, `100%` bit-exact `0x33a890e1d281`); `d32k tg 49.225 -> 62.295 t/s` (**`+26.55%`**, peak **`63.695`**, **`+98.9% / 1.99x`** vs `C27-r6` `31.32`); `d32k pp 371.744 -> 381.525` (`+2.63%`, peak `382.377`, `+30.8%` vs `C27-r6` `291.67`).
  - `Q38FN MTP D5`: `d1k tg 51.220 -> 65.281 t/s` (**`+27.45%`**, peak **`65.767`**, `100%` bit-exact `0x226f0ce0453d`; `pp 435.79 -> 460.44` `+5.66%`, peak `471.74`); `d32k tg 54.340 -> 67.039 t/s` (**`+23.37%`**, peak **`68.223 t/s` at 32K context on pure CPU**, **`2.14x`** vs `C27-r6` D4 `31.32`; `pp 368.58 -> 381.26` `+3.44%`).
- **`Q38P-2` CLOSED (`[x]`, `DROP` on sealed Wave 23 `9cb1c3d61`, `E22` 48T `nodes23-48t`; `epyc-inference-research` `7b59c755b`, `Q38P-2-IQ4XS-DRAFT-HEAD-48T-NODES23.json`):** Requantised `Q38FN` trunk `output.weight` (`Q6_K` `521.47 MB`) -> `IQ4_XS` (`337.72 MB`) as `blk.48.nextn.shared_head_head.weight` (`3.0G`, zero code changes via `qwen4exp.cpp:634`); 5 interleaved AB/BA pairs (`10` launches, `5` frozen held-out prompts incl. `short100` & `code16k`, `Q38FN UD-IQ4_XS + MTP D4 p_min=0.50`): `49.800 -> 46.652 t/s (-6.32%, CI95 [0.9335, 0.9406])` (`CV 0.403%`), `alpha 0.744552 (3075/4130) -> 0.649496 (2900/4465)` (`-9.51 pp`), `10/25` greedy exact; fails all 3 gates -> retain `Q6_K` shared `output.weight`.
- **`XFER-4b` CLOSED (`[x]`, `DROP` on sealed Wave 23 `9cb1c3d61`, `E22` 48T `nodes23-48t`; `epyc-inference-research` `4e7090f6e`, `XFER-4B-IQK-IQ4NL-PREFILL-AND-QUALITY-48T-NODES23.json`):** 3-block ABBA (`12` visits, `Q38FN UD-IQ4_XS`, `-b 2048 -ub 1024`, `GGML_IQK_IQ4_NL=0` vs `1`): `pp256 473.206 -> 463.727 t/s` (`-2.00%`), `pp512 522.877 -> 512.933 t/s` (`-1.90%`), `pp2048 544.585 -> 541.870 t/s` (`-0.50%`), `tg64 31.284 -> 31.217 t/s` (`-0.21%`; combined with `POST1129-CPU-NONWEIGHT-LEVERS` MTP `-12.88% d1k / -6.74% d32k`). Paired 8-item greedy task-quality eval (`llama-server`): `8/8` vs `8/8` correct (`3/8` exact SHA match); keep `GGML_IQK_IQ4_NL=0` OFF and retain Wave 14–22 AVX-512 VNNI `repack` `IQ4_NL` path (`GGML_CPU_REPACK_IQ4NL_MR=1` + flattened quant).

## Wave 24 Landed Work & Sealed `C27-r7-cpu` Wave 24 Store (`490ffc87c`, `b10912`)

- **Commit Pushed to `fork/experimental/c27r6-s2-cpu-bw-20261201` (`490ffc87ceb6c0aca98aface6ca8067797f06ecf`, 39 commits atop `C27-r6` `339922d77`, 100% pure-CPU `ggml/src/ggml-cpu/`, zero GPU impact):**
  - `GGML_CPU_MEAN_D1_AVX512=1` (default ON, `=0` kill-switch; `ops.cpp:2010`): bit-exact 16-wide AVX-512 `MEAN_D1` vectorization (`97` calls/tok in `Q38FN` HC layers).
  - `GGML_CPU_SOLO_EXT=1` (default ON, `=0` kill-switch; `ggml-cpu.c:3197`): extends `ggml_cpu_node_is_solo` to coalesce `SOFT_MAX(nr=1,<=1024)`->`ARGSORT(nr=1,<=1024)`->`MOE_TOPK_NORM(nr=1,<=1024)`, `SET_ROWS(<=16 KiB)`, `GET_ROWS(<=16 KiB)`, `MEAN_D1`, and `REPEAT` into single-barrier `tiny_solo` runs.
- **E22 48T Nodes 2+3 ABCCBA Receipt (`epyc-inference-research` `b35062f87`, `S2-WAVE24-Q38FN-48T-NODES23.json`, vs Wave 23 `9cb1c3d61`):**
  - `100%` bit-exact with Wave 23 on BOTH `d1k` (`0x8e678764715e`) and `d32k` (`0x20388b7f3add`).
  - `Q38FN d0`: `tg64 31.181 -> 31.388 t/s` (`+0.66%`), `pp2048 548.676 -> 548.904` (peak `549.82`).
  - `Q38FN MTP D4`: `d1k 55.913 -> 56.178 t/s` (`+0.47%`, peak **`56.865 t/s`** on 48T), `d32k 50.822 -> 50.842 t/s` (peak `51.047`).
  - Negative ablation (`w24_solo12k`, `GGML_TINY_SOLO_MAX=12288`): regressed `d0 -0.8%` and `MTP d1k -3.6%` and diverged SHA (`0xbe0068815fc2` / `0xb38419a725b3`) -> keep `GGML_TINY_SOLO_MAX=4096`.
- **Permanent Sealed Store & Gates:** `/mnt/raid0/llm/kernels/builds/cpu-20261202-490ffc87c-c27r7-cpu/` (`llama_version 10912`, `SHA256SUMS` `9e04335743389541a44cf87d59e165d4684e1b14836c995c662bed920c299e34` across 97 entries, `verify_ggml_linkage.sh` 4/4 PASS on `llama-bench`/`llama-server`/`llama-cli`/`llama-perplexity`, `test-backend-ops test -b CPU -o SOFT_MAX,ARGSORT,SET_ROWS,GET_ROWS,REPEAT` (48T) PASS, `test-c27r6-champion-defaults` PASS, `test-cpu-35g-fused-quants` `220/220` PASS).
- Updated `C27-r7-cpu.serving-config.json`, `kernel-champion-and-promotion.md`, and `2026-12-02.md`.

## End-of-Day Wrap-Up Summary (2026-12-02, Session S2 `antigravity-cpu-bw`)

### 1. Pure-CPU Champion Candidate Lineage (`fork/experimental/c27r6-s2-cpu-bw-20261201`)
- **Committed & Pushed (`39` atomic commits atop `C27-r6` `339922d77` -> Wave 24 `490ffc87c`, `b10912`):**
  - **Waves 1–18 (`f30cf5e00`, `b10907`):** `TOPK_SELECT`/`TOPK_EXACT=2`/`FA_SPARSE_TOPK`, `HC_FUSE V2.2`, `IQ4_XS` ZMM + `Q8_K_R16` `* b.d` fix, `GDN_CONV_L2_FUSE`, `FUSE_UPGATE_IQ34_MT`, `RMS_NORM_GATED_FUSE`, `Q38FN d64k` `13.97 -> 28.10 t/s` (`2.011x`, `98%` of `d0`).
  - **Waves 19–20 (`ca0fc3a48`, `b10908`):** `GDN_STATE_FWD`, `GDN_CONV_SCATTER_FUSE`, `SHEXP_GATE_ADD_FUSE`, `QSA_IDXK_POOL_FUSE`, `GDN_GATE_FUSE`, `IQ4XS_SKINNY_REPACK`, `BLOCK8_MAXPOOL_FUSE`.
  - **Wave 21 (`ea2c4b40e`, `b10909`):** `DS41_MOE_ROUTE_FUSE`, `DS41_ROPE_CONCAT_FUSE` (`DS41 d8192 pp512 +4.94%`).
  - **Wave 22 (`93f975c87`, `b10910`):** Flattened 43× `IQ4_NL` quant, AVX-512 bit-exact `MOE_WSUM_FOLD`, in-register `Q8_K bsums`, `Q6_K ny=1` prefetch, `DS41 LID_VNNI`.
  - **Wave 23 (`9cb1c3d61`, `b10911`):** Fixed 8-wave silent CPU `GDN_SNAP_INPLACE` bug (`delta-net-base.cpp:47`, `.device == NULL`), fast parallel `PAD`, parallel AVX-512 `ARGMAX`, branchless 8-bit LSB radix `ARGSORT` + `n_tasks = MIN(nth, nrows)`. **96T full-box headline (`S2-WAVE23-Q38FN-96T-FULLBOX.json`):** `Q38FN d0 tg64 33.48 -> 35.54` (`+6.15%`, peak `35.80`, `+28.5%` vs `C27-r6`), `MTP D4 d1k 53.71 -> 64.91` (`+20.86%`, peak `65.86`, bit-exact `0x33a890e1d281`), `MTP D4 d32k 49.23 -> 62.29` (`+26.55%`, peak `63.70`, `1.99x` vs `C27-r6` `31.32`), `MTP D5 d1k 51.22 -> 65.28` (`+27.45%`, peak `65.77`, bit-exact `0x226f0ce0453d`), **`MTP D5 d32k 54.34 -> 67.04` (peak `68.22 t/s` pure CPU, `2.14x` vs `C27-r6` D4)**.
  - **Wave 24 (`490ffc87c`, `b10912`, sealed store `/mnt/raid0/llm/kernels/builds/cpu-20261202-490ffc87c-c27r7-cpu`, `SHA256SUMS` `0x9e0433574338...`):** AVX-512 bit-exact `MEAN_D1` + `GGML_CPU_SOLO_EXT=1` (`100%` bit-exact, `+0.66% d0 tg64`, `+0.47% MTP D4 d1k` peak `56.87 t/s` on 48T; verified on 96T in closed `POST1129-CPU-REBASELINE`: `Q38FN tg128 35.81`, `A3B 70.06`, `VL-30B 104.72 t/s`).
- **Staged in Worktree (Uncommitted — Ready Next):** Wave 25 (`GGML_CPU_GDN_ROW_TILE=1` in `/mnt/raid0/llm/worktrees-cow/worktrees/c27r6-s2-cpu-bw-20261201/ggml/src/ggml-cpu/ops.cpp`, `+421` lines — 96T 2× row-slab GDN parallelism + 4-row 2 KiB L1d stack tiling). Untouched during wrap-up; pending commit, unit test, and ABBA next.

### 2. Dashboard Boxes Closed `[x]` Today (10/10 Verified)
| Box ID | Handoff | Verdict | Evidence / EIR Commit |
|---|---|---|---|
| `POST1129-CPU-REBASELINE` | `cpu-decode-roofline-program.md` | `[x] KEEP GGML_NOHUGEPAGE_PROCESS=1` (`preflight 544.7 GB/s`, `peak 56.4C`, `+8.7%/+12.4%/+6.8%` 48T ABBA, 96T `35.81/70.06/104.72`, served `d1k/d8k/d32k`) | `8131d231e` |
| `SPEC-PARD-ALPHA-CPU-CHECK-1` | `speculative-decoding.md` | `[x] NO-GO` (stop-on-futility) | `0x81436640db32` |
| `POST1129-CPU-NONWEIGHT-LEVERS` | `cpu-decode-roofline-program.md` | `[x] KEEP` `LLAMA_KV_PREV_FAST` + `GGML_CPU_TOPK_SELECT` | `c1b0976b5` |
| `AKX-ALL-13a` | `autokernel-akx-program.md` | `[x] KEEP_PRODUCTION -t 96` | `81be72f38` |
| `POST1129-CPU-QUANT-LADDER` | `quantization-and-low-bit.md` | `[x] UD-IQ4_XS` (`Q38FN`); `Q4_K_M`/`Q8_0` (`A3B`) | `30e846f9f` |
| `POST1129-CPU-SPECDEC-RECAL` | `speculative-decoding.md` | `[x] KEEP` default `mtp_D4_p50` (`34.505 ± 0.456 t/s`) | `26ae26def` |
| `Q38P-1-POST1129` | `cpu-decode-roofline-program.md` | `[x] LEVER_OPEN` + `UNBLOCK_Q38P2` | `cd474c7bc` |
| `WRAP-8` | `cpu-decode-roofline-program.md` | `[x] DROP_FUTILITY` (geomean `1.00006x`) | `7b1111938` |
| `Q38P-2` | `cpu-decode-roofline-program.md` | `[x] DROP` (`-6.32%`, `alpha -9.51 pp`) | `7b59c755b` |
| `XFER-4b` | `cpu-decode-roofline-program.md` | `[x] DROP` (`pp256 -2.0% / pp512 -1.9% / pp2048 -0.5%`) | `4e7090f6e` |
- **Closed `POST1129-CPU-REBASELINE` Receipt (`epyc-inference-research` `8131d231e`, `POST1129-CPU-REBASELINE-WAVE24-48T-96T.json`):** `preflight_membw.sh` PASS (`544.7 GB/s` read-sum, `548.7 GB/s` gemv-2560, `333.7 GB/s` triad, `q0..q3 = 114.8/123.5/124.1/119.1 GB/s`, `peak_sensor_c = 56.4C`); 48T `NOHUGEPAGE=0|1` ABBA (`Q38FN +8.7%` `29.10->31.63`, `A3B +12.4%` `53.65->60.30` & `pp512 +56.5%` `703.8->1,101.3`, `VL-30B +6.8%` `85.01->90.79`); 96T `tg128`/`pp512` (`Q38FN 35.81/531.45`, `A3B 70.06/1,138.97`, `VL-30B 104.72/1,304.00`); served `d1k/d8k/d32k`: `Q38FN` (`48T` `50.98/50.61/50.94`, `96T` `58.23/68.37/60.50`), `A3B` (`48T` `75.43/68.84/44.92`, `96T` `87.95/72.67/44.91`), `VL-30B` (`48T` `77.25/63.76/36.62`, `96T` `84.59/71.96/45.84 t/s`).

### 3. Repo & Hygiene Reconciliation
- `epyc-inference-research` (`main`, `8131d231e`): clean, `0/0` vs `origin/main`.
- `c27r6-s2-cpu-bw-20261201` (`experimental/c27r6-s2-cpu-bw-20261201`, `490ffc87c`): `0/0` vs `fork`, plus intentional staged-uncommitted Wave 25 `ops.cpp` (`+421` lines).
- `epyc-root` (`main`): reconciled stale status headers in `CURRENT-CAMPAIGN.md`, `cpu-decode-roofline-program.md`, `kernel-champion-and-promotion.md`, `2026-12-02-antigravity-cpu-bw.md`, and `2026-12-02.md`; `index_state.py --check` `0 problem(s)`. Note: `handoffs/active/inference-research-index.md` hand-written `Next action` rows for `INF-70` & `INF-50` prepared for owning-session refresh (`wrap-up.md` Step 3).
