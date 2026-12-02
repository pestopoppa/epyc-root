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

## Next Wave (Wave 5 Benchmarks + Wave 6 — Active)

1. Collect 48T Wave 5 `Q38FN` ABBA (`sealed 339922d77` vs `GDN` + `Q8_0` 1-row/2-row/4-row) & `Q38FN MTP D5` `d32k`/`d64k` ABCCBA.
2. Execute `fullbox-96t` `POST1129-NUMA-TOPOLOGY` sweep (`Q38FN` & `DS41`, single + `2x48T` + `4x24T`) and `DS41-W8b` `smaps_rollup` + `d8k`/`d32k` `f16`/`q8_0` KV sweep.
3. Wave 6 kernel push: `Q6_K` AVX-512 VNNI multi-row (`output.weight` = 8.9% Q38FN + every MTP draft step) & DS41 `MXFP4` no-`isum` / `Q8_0_R16U` prefill.
