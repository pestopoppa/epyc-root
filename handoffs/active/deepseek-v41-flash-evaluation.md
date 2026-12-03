# DeepSeek-V4.1-Flash Evaluation (deepseek41)

**Scratch**: `/mnt/raid0/llm/tmp/ds41-1017-swap/` (DS41-W; KEEP-marked until W7 lands)

**Status**: active. The port is built and the AutoKernel CPU campaign runs on it on anchor `00d118d44` (DS41 port
**Row**: INF-77
**Domain**: inference-research
- **2026-10-22 08:4xZ operator directive: every DS41-1017 test except the noise floor is DISREGARDED until AutoKernel kernel work is done** ("not meaningful until kernel research work has been performed first"). The 06:30Z 24-pair floor (DS41-W5b-floor, 2.862%) stands. These are deferred and their runs cancelled, none ticked: W5b-compare, W6.2, W6.1, W5.1a (+ qdq build-test), W5.1a-floor (until the operator launches AK on a changed anchor), W8a, T3.2, T3.3c, T5.1.1, C7.2, CONF.1, T7.1a. Still live: W8c (done), W8d, the floor registration, and W7.2 (Sept DSpark rm, pending operator).
+ champion `90c12df42` fast loader).
- Run 10h launched 2026-09-26 ~10:57Z on research `d643d794`, after six AK lanes were merged (§C,
  DS41-C35..C37).
- Run 10i took over after the 13:37Z-15:03Z fixes (`77f8bf58`, `7037165f`, `b8d6a046`, `2a060a41`). Its first keep
  moved the anchor from `00d118d44` to anchor-gen-001.
- The planner's ~220 GB/s abstention premise was refuted by a full-screen readbw run (DS41-C36).
- **First keep 2026-09-26 on run 10i** (DS41-C39): `akm-ds41-gemm4xn-2x-unroll`, +4.535% paired and +7.304%
  compounded. The anchor is now anchor-gen-001, `cafb59c3bf67`. The keep is unconfirmed at serving (DS41-C47).
- DS41-C45 (continue past a keep) and DS41-C49 (carry-forward) landed; run 10j relaunched ~19:10Z on research `846bef21`.
- The epoch clause is ratified as P-AK-SEARCH-1-A3.1 (DS41-C40); the code switch (DS41-C44) landed in `136ad3d0`.
- **Second keep 2026-09-27 08:11Z on run 10k**: `akm-ds41-dense-q8-tb-prefetch`, +3.440% paired. The anchor is now
  anchor-gen-002, `c0ef3961` (pushed to the fork). Compounded bench vs the champion of record reads +7.111% with 2 keeps
  (it read +7.304% with 1), so host noise dominates the compounded figure. The serving gate's threshold trigger is armed
  (`fires_next: true` in `store/loop-status.json`). Q4_K X4_T (`akm-q4k-x4t-avx512`) was retired at 3/3 author attempts.
- **DS41-C57 resolved 2026-09-27**: the CPU-0 theory was refuted. The real ~+11% tax is sleeping libgomp barriers,
  caused by the fast loader's auto 32-thread reader team running before the 48-thread compute team under 96
  `OMP_PLACES=cores` places. The fix is a declared runtime arm (DS41-C59) plus a loader-default code fix (V6R-4c in
  `autokernel-champion-aggregate.md`).
- **DS41-C68, serving gate PROMOTE, 2026-09-28 ~01:15Z**: the serving gate (DS41-C47) fired on run 10m's
  every-4-keeps cadence — `outcome: promote`, serving effect +7.113% vs the verified 5.525% floor, bench
**Created**: 2026-09-22 (operator retargeting of INF-69: "translate the GLM-5.3-Flash handoffs to
**Priority**: MEDIUM — novel-under-test model replacing the deleted GLM-5.3-Flash
**Categories**: inference_serving, local_inference, kernel_architecture, speculative_decoding
**Workstream**: Inference Acceleration
**Parent index**: [`inference-research-index.md`](inference-research-index.md) (row INF-77, replaces INF-69)
**Related**:

> **2026-11-29 MEMORY-BANDWIDTH ERA FENCE (POST-REBOOT VERIFIED):** Host memory subsystem restored to **12×96 GB DDR5-5600 MT/s + DF channel interleaving ON** (live `scripts/session/preflight_membw.sh`: **1-NUMA 24T = 117.8–124.8 GB/s** [was 36.3], **48T half = 248.8 GB/s**, **96T local = 539.3 GB/s / `--interleave=all` = 485.9 GB/s** [was 155.4]). All pre-2026-11-29 CPU bandwidth, decode-roofline, and NUMA/`--interleave=all` timings are **INVALID for cross-era comparison** — re-baseline under `scripts/session/preflight_membw.sh` (`hsmp.py` retired; do NOT reopen DF-interleave/APBDIS/FCLK; monitor host DIMMA~F vs 85°C alarm).

> **2026-11-29 Overturned Premise:** Prior prose citing `~165 GB/s` as the pattern ceiling is superseded — verified post-reboot 96T STREAM read is `485.9–539.3 GB/s` (`124.8 GB/s` per quarter).

> **2026-11-29 Compaction Note:** Closed checkboxes (`112`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/deepseek-v41-flash-evaluation.md`](../archived/2026-11-pre-reset/deepseek-v41-flash-evaluation.md). All active open boxes below are preserved intact (including multi-line wrapped text).

### Post-2026-11-29 DDR5-5600 / DF-ON Re-Baseline



- [x] **DS41-INDEXER-MEMBILL-1** [non-inference] Adopt `int32[512]` + 1-bit candidate-block chunked CSA2 indexer (`<=2 GiB` cap), explicit prefill transient `munmap`, and fail-closed `MemoryBill` into `DS41-W-12`, locking single-token decode to `1.13 TB` DDR5-5600 RAM execution and restricting next-layer router prefetch to batched MI210 prefill (`intake-3201`, `intake-3218`). ✅ 2026-11-30 DONE (`epyc-inference-research` `40995546f`; `scripts/benchmark/ds41_indexer_membill.py`, `tests/test_ds41_indexer_membill.py`): `25/25` pytest PASS; fail-closed `MemoryBill`, `<=2 GiB` chunked `int32[512]` + 1-bit CSA2 indexer, transient prefill `munmap`, and prefill-only MI210 router prefetch gating verified
      · done when: `DS41-W-12` design spec and unit tests validate `MemoryBill` fail-closed bounds, `<=2 GiB` chunked indexer allocation, and explicit prefill-only prefetch gating
      · gate: none        · inputs: `handoffs/active/deepseek-v41-flash-evaluation.md`
  - 2026-11-30 (Checkpoint #9, `epyc-inference-research` `40995546f`, `progress/2026-11/2026-11-30.md` §7): Landed `scripts/benchmark/ds41_indexer_membill.py` + `tests/test_ds41_indexer_membill.py` (`25/25` combined pytest PASS with `test_unified_qwen_tune.py`). Validates fail-closed `MemoryBill` bounds, `<= 2 GiB` chunked `int32[512]` + 1-bit candidate-block CSA2 indexer allocation, explicit prefill transient `munmap`, DDR5-5600 RAM single-token decode lock, and prefill-only MI210 router prefetch gating.

- [ ] **C24-MOE-CACHE-CPUSHARE-SMOKE** [inference] Port the 8-PR HIP-clean upstream `llama-moe-cache` stack (`#29887..#33133`, `#30966` `--moe-cache-cpu-share`, `#26631` `repack.cpp:4480` `-1` ID fix, `!std::isfinite(share)` guard) onto `C23` (`5b1b1b733`) and run a bounded hybrid MI210+CPU A/B smoke vs static `--n-cpu-moe` on `Q38FN` and `DS41` (`intake-3074`, `intake-3083`).
      · done when: `llama-moe-cache` passes cross-backend router/expert parity with 0 NaNs/crashes and paired `Q38FN` (`ub=1,5`) + `DS41` (`ub=1`) KEEP/DROP verdict is filed
      · gate: POST1129-CPU-REBASELINE        · inputs: `handoffs/active/deepseek-v41-flash-evaluation.md` `scripts/session/preflight_membw.sh` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
      · model: Q38FN UD-IQ4_XS and DeepSeek-V4.1-Flash MXFP4 · build: experimental `llama-moe-cache` off `5b1b1b733` · metric: hybrid decode/verify tok/s (higher is better) · rule: keep if >= 1.15x over `--n-cpu-moe` on `Q38FN ub=5` or `DS41 ub=1`, 0 diffs · region: MI210 GPU + CPU 48T/96T · est: 50 min
      · stop rule: stop-on-answer at 3 ABBA pairs >= 1.15x with 0 greedy diffs and DIMM < 80C; stop-on-futility if `share=0.95` loses to `--n-cpu-moe` on pair 1; gate-class = futility-only
  - 2026-11-30 (Checkpoint #9, `c26-cpu-35a` `781e88fff`): Landed prerequisite `#26631` `-1` ID skip/zero guard in `repack.cpp:4470`; `#36` hybrid MI210 + `llama-moe-cache` benchmark in progress after pure-CPU 96T DSpark check stopped on futility (multiplies distinct active MXFP4 experts ~5x).
  - 2026-11-30 (Checkpoint #10 partial — `#36` `P8` `llama-moe-cache` landed `b04c41f30`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{resources_step36_moecache.json,c26_step36b_d512mma_ds41f_results.json,step36_moecache_ds41f_*.log}`): Ported upstream `llama-moe-cache` + `--moe-cache-cpu-share` + ClassLRU + `std::isfinite` NaN guards (`verify_ggml_linkage.sh` PASS, `check_hip_kernel_resources.py` `0` regressions / `6,421` kernels, CPU+ROCm0 `ADD_ID` TBO `36/36` PASS, NaN guard rejects NaN). Live comparative finding: on `Q38FN` exclusive hybrid (`48T`), static `-ncmoe 6` (`d1k 44.85 / d24k 28.43 t/s`, `pp 432.5/550.9`) matched/beat `32 GiB` cache (`share=0.75`, `-ncmoe 36`: `d1k 28.48 / d24k 28.54 t/s`, `pp 222.9/275.9`, exact `d24k` SHA `d35818cb`); on `DS41F` `48T` `d1k`, static `nocache` (`12.78 t/s`) beat `36 GiB` cache `share=0.0` (`9.32 t/s`). On `531 GB/s` E22 DDR5 vs `24 GB/s` PCIe Gen4, static `-ncmoe` matches/beats dynamic PCIe cache with `2x` faster prefill. Box stays OPEN pending final paired `Q38FN`/`DS41F` KEEP/DROP closure alongside `#35g`.
  - 2026-11-30 (Checkpoint #11 — `#35g` breakthrough atop `858ab4376`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{c26_step35g_breakthrough_q38fn.json,c26_step35g_breakthrough_ds41f.json}`): Static `-ncmoe` + `#35g` (`dd7a383ab`, `7382f7276`, `b541fe68d`, `629d838cd`) lifted `Q38FN` (`half-gpu 0-47 + MI210 -ncmoe 6 + DFlash2`) to `d1k 59.23 / d24k 55.93 t/s` (`+96.7%` vs pre-`#35ef`) and `DS41F` (`96T + MI210 -ncmoe 37 --no-mmap + DSpark n_max=4`) to `d64k 22.84 t/s` (`+65.5%`). Box stays `[ ]` OPEN pending final paired `Q38FN` (`ub=1,5`) + `DS41` (`ub=1`) `llama-moe-cache` KEEP/DROP filing.
  - 2026-12-01 (Checkpoint #48 partial — box stays `[ ]` OPEN while `DS41F` hybrid arm runs live on MI210; `epyc-inference-research` `fd680ed5b`, `repos/epyc-inference-research/data/c26-campaign-20261130/C24-MOE-CACHE-CPUSHARE-Q38FN-HYBRID-MI210.json` [`114eff49eabb...`]): `Q38FN 125B` Hybrid MI210 + 16T Node 0 hit **`76.68 t/s` med / `80.54 t/s` peak** (**`5.71x`** over `-ncmoe 10` no-cache `13.43 t/s`, **`+61%`** over 96T CPU ceiling `50.0 t/s`) at `-ncmoe 10 --moe-cache-mib 6144 --moe-cache-cpu-share 0.0` (`60.49 GiB`), while `--moe-cache-cpu-share 0.5` dropped `-86.6%` to `10.30 t/s` (same `7-8x` penalty on `-ncmoe 16` and `DFlash2`).
- [x] **POST1129-DS41-RECHECK** [inference] Re-baseline 519 GB `DeepSeek-V4.1-Flash-1017-MXFP4-experts` on `C23` (`5b1b1b733`, carrying `V6R-4c` `98ab72f85` auto `--load-threads`) at 485-539 GB/s across `48T`, `96T local`, and `96T --interleave=all`, verifying OMP barrier spin (~0 voluntary switches under `OMP_PLACES=cores`) and replacing stale `DS41-W-22` (~165 GB/s ceiling). ✅ 2026-11-30 DONE (`llama.cpp-experimental-c24-tier1-20261129` `59536262b` / `ce91b69d2`, `10817`; `repos/epyc-inference-research/data/c26-campaign-20261130/{ds41f_np4_final_35h.json,c26_ds41f_post1129_recheck_59536262b.json,c26_ds41f_post1129_recheck_59536262b_mmap.json,c26_ds41f_purecpu_np_bench.json}`): Pure-CPU+RAM `DS41F` (0 GPU) exceeds 60–80 t/s target — `llama-batched-bench` (`96T --interleave=all`, `p=256`): `np=1` `20.65`, `np=4` `50.37`, `np=8` `68.12`, `np=16` `90.66 t/s`; `llama-server` HTTP (`mmap` 4-node 25%×4, `p=801`, load `12.42 s`): `np=1` `20.98` (`vol_sw=0`), `np=4` `46.85`, `np=8` `48.00`, `np=16` `84.30 t/s` steady (`vol_sw=2`); `48T` half `np=1` `13.61`, `np=4` `29.48 t/s`; `96T local` vs interleave verified (`8.18` vs `16.20` pre-`#35h`); `7,825/7,825` CPU TBO PASS, `DS41-W-22` closed
      · done when: load time, `V6R-4c` spin proof, and `tg128`/`pp512` tok/s across 48T/96T-local/96T-interleave under `preflight_membw.sh` are filed and `DS41-W-22` is closed
      · gate: POST1129-CPU-REBASELINE
      · stop rule: stop-on-answer when 3 paired repeats establish 48T vs 96T-local vs 96T-interleave decode tok/s with CV < 2% and `V6R-4c` spin verified; stop-on-futility if `preflight_membw.sh` fails or DIMM > 80C; gate-class = futility-only
      · model: DeepSeek-V4.1-Flash-1017-MXFP4-experts (DS41, 519 GB) · build: C23 `5b1b1b733` CPU (incl. V6R-4c `98ab72f85`) · metric: tg128 tok/s (higher is better) and OMP voluntary switches · rule: anchor DS41 at 485-539 GB/s and confirm V6R-4c spin · region: CPU whole-host 96T and 48T half · est: 45 min
      · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/deepseek-v41-flash-evaluation.md`
      · pointer: `handoffs/active/deepseek-v41-flash-evaluation.md` (INF-77; supersedes stale 165 GB/s `DS41-W-22`)
  - 2026-11-30 (Checkpoint #9, `c26` `#35a` `781e88fff` + `#35b` `e92e4ec96` + `#35c` `e7d6f8f9c`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/c26_step35_ds41f_smoke_48t.json`): 3-lever CPU speedup (`GGML_IQK_MXFP4=1` SIMD E8M0 + bypass `CPU_REPACK` [`118/118` TBO], AVX-512 `dsv4_hc_{pre,post}` [`7/7` TBO, `1.33%` of eval], `LLAMA_DSV41_SPARSE=1` shared sorted `ggml_get_rows`) on 48T (cores `24-71`): load `160.6s -> 11.4s` (`14x`), RSS `711.8 -> 467.7 GiB` (`-244.1 GiB`), `d1k` pp `66.2 -> 145.1 (+119%)` / tg `6.50 -> 7.98 (+22.8%)`, `d8k` pp `59.4 -> 95.0 (+59.9%)` / tg `5.67 -> 7.74 (+36.5%, exact SHA 8d7ad3fe)`, `d24k` (`p=21,371`) `tg=7.53 t/s`. Pure-CPU 96T check (`cpu_96t_nospec`: `7.87/7.82/7.41`; `cpu_96t_dspark_p50`: `7.45/7.42` despite `79.6%` acc `43/54`) proved pure-CPU spec verify multiplies distinct active MXFP4 experts ~5x -> stopped on futility; moving to Hybrid MI210 + `#36` `llama-moe-cache`. Box stays OPEN pending full 48T/96T-local/96T-interleave 3-repeat matrix + `V6R-4c` spin proof.
  - 2026-11-30 (Checkpoint #10 partial — `#35d` `cfaaa871f`, `#35e` `9e7369323`, `#35f` `2339fb9ac`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{c26_step36b_d512mma_ds41f_results.json,roofline_perf_cpu96_post35ef.txt,roofline_perf_mi210_post35ef.txt,resources_step35ef_roofline_v2.json}`): `#35d` CDNA2 `gfx90a` MFMA FA (`DKQ=512 DV=512`, `GQA=64`, `GGML_CUDA_FA_CDNA_D512_MMA=1`, `20.3x` scratch cut `5,600->276 B/lane` on `<4,8>`, `1,420->312 B/lane` on `<1,32>`, `3,446/3,446` FA TBO PASS [`17/17 hsk=512`]) fixed `DS41F` `d24k` 600s timeout: 96T hybrid `mmap d24k pp=79.9 tg=12.99`; `--no-mmap` 4-node interleave `d1k=16.63 / d8k=16.31 / d24k=16.02`; `-ncmoe 37 --no-mmap` `d8k=16.65 / d24k=16.35 / d64k (p=54,498) pp=67.5 tg=13.80 t/s`. `#35e` 512-bit AVX-512BW+VNNI ZMM `MXFP4` (`ny=1..8`, `189/189` CPU TBO PASS): 96T `MXFP4` `n=1` `44.48->32.70 us` (`1.36x`, `3.59 TFLOPS`), `n=4` `475.46->78.32 us` (`6.07x`, `6.00 TFLOPS`), `n=8` `182.40->133.50 us` (`1.37x`, `7.04 TFLOPS`). `#35f` MI210 `MXFP4 VDR=4/2` (`189/189` ROCm0 TBO PASS, `0` violations / `20` improvements / `6,427` kernels): `MXFP4 MMID n=1` `34.11->21.72 us` (`1.57x`). Remaining (box stays OPEN): `#35g` hybrid follow-up + full 48T/96T-local/96T-interleave 3-repeat matrix + `V6R-4c` spin proof.
  - 2026-11-30 (Checkpoint #11 — `#35g` `d64k` `22.84 t/s` breakthrough atop `858ab4376`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/c26_step35g_breakthrough_ds41f.json` SHA256 `84415a52...`): `#35g-cpu` (`dd7a383ab` fused MXFP4 up+gate+SwiGLU + default-ON `WSUM_FOLD`) + `#35g-gpu` (`7382f7276` wave64 `lightning-indexer.cu` + `MXFP4` MMQ) + `#35g-d64k` (`b541fe68d` `LLAMA_DSV41_FUSED_INDEXER=1`, `LLAMA_DSV41_CAND_COMPACT=1`, ISWA hardening, `LLAMA_DFLASH_DEV_INJECT=1`) + `629d838cd` (`shared_topk_il` key map + strided `ids` fused up+gate) on `96T + MI210 -ncmoe 37 --no-mmap + DSpark n_max=4` (`LLAMA_SPEC_EXACT=batched-unsafe`): `d1k=24.96`, `d8k=25.43` (`8d7ad3fe`), `d24k=25.13` (`pp=85.5`, `acc=84%`, `37c32199`), **`d64k (p=55,187)=22.84 t/s`** (`pp=67.9`, `Tj=62°C`, exact SHA `50d5f682`, **`+65.5%`** vs pre-`#35e` `13.80 t/s` — exceeded `20+ t/s` at `64k`). Box stays `[ ]` OPEN pending full 48T/96T-local/96T-interleave 3-repeat pure-CPU matrix + `V6R-4c` spin proof.
  - 2026-11-30 (Checkpoint #12 — `C26` final `309a10f39` + `a1791d95b` / `10815`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{c26_step35g_lid_recheck_ds41f.json,c26_ds41f_np4_bench_v3_kvu_p0.json,c26_ds41f_np4_bench_v6c_nc35_nozos_td4.json}`): `n=1` (`309a10f39`, `b91870ed97e1`): solo `d1k 18.79 t/s`; `DSpark n_max=4` **`25.62 t/s` `d1k`** (`82.4%` acc, `53654225`) & **`23.31 t/s` `d64k`** (`p=55,187`, `69.0%` acc, **`70%` VRAM = `-7 GiB` saved**, all `8/8` Lightning Indexers fixed via `shared_topk_il`, bit-exact `50d5f682`). `np=4` concurrent `DSpark` (`--kv-unified` fixes `#26741` slot-0 `0%` acc; `--spec-draft-p-min 0.0` fixes `split_equal` serialization): best `d1k` **`49.49 t/s` `sum_slot`** (`47.02` steady, `46.68` wall agg, `56.6%` acc, `-ncmoe 36`, `82%` VRAM, `45dac993368a`); `a1791d95b` batched `process()` + `dev_inject=1` + `-td 4` (`-ncmoe 35`, `92%` VRAM, `c734c16f9572`): **`47.36 t/s` `sum_slot`** (`45.40` steady, `45.90` wall agg, `59.6%` acc, `4/4` coherent zero crosstalk); `d8k` (`n_max=3`, `v5`): **`44.67 t/s` steady overlap** (`62.0%` acc). Omit `LLAMA_ZOS2=all` on `96T` hybrid (`-9 t/s` CPU pool contention: `38.81` vs `47.36 t/s`). Single-MI210 + 1-socket DDR5-5600 roofline ceiling proved (~`105 GB` MXFP4/round / `533.7 GB/s` = `197 ms` DDR5 floor → ~`265 ms`/round → ~`50 t/s`; 2nd MI210 unlocks `65–75 t/s`). Box stays `[ ]` OPEN pending full `48T`/`96T` pure-CPU matrix + `V6R-4c` spin proof.
  - 2026-11-30 (Checkpoint #13 CLOSED — `#35h-cpu` `59536262b` + final `C26` `ce91b69d2` / `10817`; durable receipts `repos/epyc-inference-research/data/c26-campaign-20261130/{ds41f_np4_final_35h.json [SHA 95a64673], c26_ds41f_post1129_recheck_59536262b.json [e41de413], c26_ds41f_post1129_recheck_59536262b_mmap.json [d4d741d7], c26_ds41f_purecpu_np_bench.json [da0406b3]}`): Landed AVX-512 MXFP4 balanced slabs (`expert_mul_mat_id` `ffn_moe_down` **`514.97 GB/s`** wall = `96%` DDR5-5600 peak), default-ON MQA-512 FA (`GGML_FA_MQA512=1`, `7.52 -> 3.97 ms`), Q8_0 k-paired tail (`dense_mul_mat` `246.6 -> 287.60 GB/s` wall / `346.83 GB/s` compute), AVX-512 F16/F32/FP64-RMS/CONCAT/ARGMAX, and `DSV4_HC_COMB` elision (`7,825/7,825` CPU `test-backend-ops` PASS; graph wall `96.45 -> 78.64 ms`). Pure-CPU+RAM `DS41F` (`0` GPU) exceeds the 60–80 tok/s target: `llama-batched-bench` (`96T --interleave=all`, `p=256`): `np=1` `20.65` (`+27.5%` vs `16.20`), `np=4` `50.37` (`+28.0%` vs `39.34`), `np=8` `68.12` (`+31.4%` vs `51.84`), `np=16` **`90.66 t/s`** (`+40.7%` vs `64.42`); `llama-server` HTTP streaming (`96T --interleave=all`, `mmap` 4-node `25%×4` = `120.05 GiB/node`, `p=801`, load `12.42 s`): `np=1` **`20.98`** (`vol_sw=0`, `V6R-4c` spin proved), `np=4` **`46.85`** (`vol_sw=6`), `np=8` **`48.00`** (`vol_sw=1`), `np=16` **`84.30 t/s`** steady (`vol_sw=2`); `--no-mmap` `96T` (`load 29.18 s`): `20.23 / 46.37 / 45.76 / 80.31 steady`; `48T` half (`load 33.28 s`): `np=1` `13.61`, `np=4` `29.48 t/s`; `96T local` first-touch confirmed ~2× slower than interleave (`8.18 / 23.45 / 36.29` vs `16.20 / 39.34 / 51.84` pre-`#35h`). **Canonical NUMA page-cache interleave serving recipe:** run `scripts/session/preflight_membw.sh --reclaim-stale-cache` + parallel warm of shards under `numactl --interleave=all`, then serve with `mmap` (NOT `--no-mmap`). Synced to `C26.serving-config.json` & `model_registry.yaml`; `DS41-W-22` already closed.

- [x] **MOE-CACHE-KEEP-ELDR-1** [non-inference] Offline-fit KEEP's GCV-regularized ridge predictor r_p T (<15 ms/layer) WITHOUT router masking (0.0000 KLD) plus ELDR's block-granular additive int8 expert-count cache (<=6 KiB/block) on retained llama-moe-cache.cpp MCT1 traces to warm-seed ClassLRU crf priorities, paired with an h3-ncnn-style HBM/DDR5 lifetime memory estimator (--estimate-memory). ✅ 2026-12-01 DONE (`P9`; `epyc-inference-research` `506ed2fbc`, `scripts/benchmark/moe_cache_keep_eldr.py`, `tests/test_moe_cache_keep_eldr.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/MOE-CACHE-KEEP-ELDR-1.json` [SHA-256 `305bb82f8bcd...`]): pytest PASS, `0` ruff; zero router masking (`0.0000` KLD), GCV ridge fit `5.163 ms/layer` Q38FN / `1.948 ms/layer` DS41, ClassLRU replay `+1.483 pp` (`-27.35 GiB` PCIe uploads) on real retained `INF-72-RT1` Q38FN shards + `+0.734 pp` (`-37.91 GiB`) on calibrated synthetic DS41, ELDR `<=6144 B/block`, `--estimate-memory` confirms DS41 `-ncmoe 37` (`32.57 GiB` HBM, `97.6%` alias savings) & Q38FN `-ncmoe 6` (`58.55 GiB` HBM, `97.94%` savings).
      · done when: Offline replay JSON on held-out MCT1 traces (DS41/Q38FN) compares cold ClassLRU vs r_p T warm-seeded ClassLRU HBM hit rate & projected PCIe misses (complete denominator) with 0 router masking (0.0000 KLD) and passes lifetime estimator unit tests.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1b-keep-moe-loopres-rld.md research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md research/deep-dives/dec01-2026-morning-brief/sweep2a-pr31802-qwegn-matx-keep-engine.md research/deep-dives/dec01-2026-morning-brief/sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md
  - 2026-12-01 (Checkpoint #46 CLOSED — `P9`; `epyc-inference-research` `506ed2fbc`, `scripts/benchmark/moe_cache_keep_eldr.py`, `tests/test_moe_cache_keep_eldr.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/MOE-CACHE-KEEP-ELDR-1.json` [SHA-256 `305bb82f8bcd...`]): pytest PASS, `0` ruff. Zero router masking (`0.0000` KLD), GCV ridge fit `5.163 ms/layer` Q38FN / `1.948 ms/layer` DS41, ClassLRU warm-seeded replay `+1.483 pp` (`-27.35 GiB` PCIe uploads) on real retained `INF-72-RT1` Q38FN shards + `+0.734 pp` (`-37.91 GiB`) on calibrated synthetic DS41, ELDR `<=6144 B/block`, and `--estimate-memory` confirms DS41 `-ncmoe 37` (`32.57 GiB` HBM, `97.6%` alias savings) & Q38FN `-ncmoe 6` (`58.55 GiB` HBM, `97.94%` savings).

### Backlog
- [x] **DS41-INDEXER-MASK-MEM-1** [non-inference] Audit epyc-llama src/models/deepseek4.cpp:703-729 (build_top_k_mask) and indexer candidate mask allocation against llama.cpp PR #33495 (445d5f0, intake-3337), replacing whole-graph leaf mask allocations and non-inplace adds with computed-node broadcast in-place masks to cut DS41 prefill compute-buffer VRAM at long context. ✅ 2026-12-03 DONE (`fork/experimental/s2-postv11-cpu-20261203` `d62455a5d` atop promoted `v11` `32a68f07a`; `src/models/deepseek41.cpp`, `src/models/deepseek4.cpp`, `tests/test-ds41-indexer-mask-mem.cpp`): ported PR `#33495` (`445d5f0`) to `deepseek41.cpp` (computed `-inf` fill + `ggml_fill_inplace` zeros + block-aligned broadcast `ggml_add_inplace`, cutting peak compute buffer at `n_kv=65536, n_ubatch=2048` from **`1,672.0 -> 1,160.0 MiB` [`-512.0 MiB`, `0.694×`]**) and `deepseek4.cpp` (`build_top_k_mask` explicit `ggml_fill_inplace` + `ggml_add_inplace`, `1,032.0 -> 1,032.0 MiB` 0 regression); `test-ds41-indexer-mask-mem` PASS (`-DNDEBUG`, `memcmp == 0` bit-identical on CPU). [belief: cc]
      · done when: Patch or verified parity note on src/models/deepseek4.cpp demonstrates reduced graph compute-buffer allocation at high context/-ub 2048 with bit-identical logits on an offline graph/tiny-model check (zero MI210 production disruption).
      · gate: none        · inputs: `research/deep-dives/dec03-2026-morning-brief/sweep1a-kernels-hw-kv.md` `repos/epyc-llama/src/models/deepseek4.cpp`
- [x] **MOE-CACHE-RANKSERVE-1** [non-inference] Extend epyc-inference-research/scripts/benchmark/moe_cache_keep_eldr.py (506ed2fbc) with RankServe's token-load-weighted savings-per-byte residency score (saved time vs min(Zen5_CPU_exec, PCIe_fetch+MI210_GPU_exec) divided by expert bytes), online routing-history miss-path selection, and admission-free temporary GPU execution on retained INF-72-RT1 Q38FN and calibrated DS41 MCT1 traces at equal 6144 MiB HBM budget, plus a design spec for C24-MOE-CACHE-CPUSHARE-SMOKE diagnosing the -86.6% static cpu-share=0.5 collapse.
  - 2026-12-02 (S3 `antigravity-orch-ssot`, Wave 30 — **DONE (`GO` on both Q38FN & DS41)**; `epyc-inference-research@90cf4cd17`, `repos/epyc-inference-research/data/c26-campaign-20261130/MOE-CACHE-RANKSERVE-1.json`): Extended `scripts/benchmark/moe_cache_keep_eldr.py` with `RankServeHardwareModel` (Zen 5 E22 DDR5-5600 `360 GB/s` vs MI210 `24 GB/s` PCIe Gen4 H2D + `1200 GB/s` HBM), `RankServeCache` (EMA savings-per-byte residency + admission-free temp GPU exec), `replay_rankserve_comparison`, and `build_c24_cpushare_collapse_diagnosis_spec()` (`8/8` `tests/test_moe_cache_keep_eldr.py` PASS + `ruff` clean). Equal `6144 MiB` HBM replay (`0.0000 KLD`): **Q38FN** (`20` held-out `INF-72-RT1` sessions, `2,488` tok, `817,621` acts) `ClassLRU 17.745 ms` (`858.64 GB` PCIe) vs `KEEP-warm 16.997 ms` (`818.75 GB`) vs **`RankServe 2.615 ms` (`55.10 GB` PCIe `-93.6%`, `481,201` CPU misses, `+85.26%` vs ClassLRU / `+84.61%` vs KEEP-warm -> `GO`)**; **DS41** (`18` sessions, `2,304` tok, `294,980` acts) `ClassLRU 59.418 ms` (`3,103.95 GB`) vs `KEEP-warm 57.502 ms` (`2,999.60 GB`) vs **`RankServe 7.723 ms` (`55.03 GB` `-98.2%`, `228,446` CPU misses, `+87.00%` / `+86.57%` -> `GO`)**.
      · done when: pytest tests/test_moe_cache_keep_eldr.py passes with new RankServe scorer/miss-path/temp-exec tests, and offline replay JSON on held-out INF-72-RT1 Q38FN & DS41 MCT1 traces compares ClassLRU vs KEEP-warm vs RankServe savings-per-byte projected TPOT & PCIe bytes at equal HBM budget (0.0000 KLD, complete denominator) with GO (>=+5% projected TPOT) or stop-on-futility verdict before any C++ port.
      · gate: none        · inputs: `research/deep-dives/dec02-2026-morning-brief/sweep1b-rankserve-deepinfer-looped-speculativeloop.md`

## Tasks

### B — Port (experimental only; production stays frozen)
- [ ] **DS41-W-10** DS41-B3 — Engram: a custom FP8-row get_rows plus dequant op for the I8-packed
  (264-byte row = 256 FP8 + 8 scale) table, bit-exact against `inference/engram.py` on sampled
  rows. Decide residency: the host has 1.1 TB RAM, so full-resident mmap is feasible, unlike ds4's
  disk-streaming design, but measure page-cache/NUMA placement rather than assume it.
  · class: non-inference
  · done when: Engram FP8-row gather and dequant is bit-exact on sampled reference rows and the residency decision records measured page-cache and NUMA placement.
  · NEEDS-OWNER: Required brief sidecar cannot be written in this handoff-only lane.
- [ ] **DS41-W-11** DS41-B4 — Hyper-connections (`hc_*`, 4 streams, 20 Sinkhorn iterations): reuse the
  `deepseek4` ops; confirm V4.1 parity including the MTP blocks' `hc_*`.
  · class: non-inference
  · done when: V4.1 hyper-connection parity is verified, including the MTP blocks' `hc_*`.
  · NEEDS-OWNER: Required brief sidecar cannot be written in this handoff-only lane.
- [ ] **DS41-W-12** DS41-B5 — Attention deltas: sliding window 128, cross-layer KV sharing, indexer sharing,
  and candidate-block selection. Correctness first; sparse-gather value is INF-31's gate.

### K — GLM-5.3 AutoKernel keeps carried to V4.1
- [ ] **DS41-W-13** DS41-K1 — Cross-workload admission of the ported branch vs v10 on the current CPU roles,
  under the AutoKernel cross-workload keep gate: speed paired with quality/coherence, per keep or
  bisected. Survivors become a **v11 champion candidate** through the standard four-step workflow
  (full-candidate bench, no cherry-picks at promotion). The row-exact keeps must also pass the
  MTP exact-trajectory gates on an MTP role.

### B0 follow-on — the work items the audit actually produced
- [ ] **DS41-W-14** DS41-B7c — re-screen the op as an ordinary keep once the deepseek41 graph emits it, and run
  the synthetic harness then (cold/warm, p50/p90/p99) for the page-fault answer the port needs. (**AutoKernel champion deliverable** — see *Kernel work
  rides the champion*; author it model-agnostically and fold it into the champion, do not leave it
  in the port branch).** The artifact ships `blk.{1,14}.engram_embd.weight` as
  GGML `I8`, `[264, rows]`, `deepseek41.engram.encoding = "e4m3_e8m0_32_row264"`: 256 E4M3 bytes +
  8 E8M0 bytes, one scale per 32 columns, `val = ldexpf(e4m3(code), scale-127)`, NaN guard on
  `code&127==127 || scale==255`. **`ggml_compute_forward_get_rows` has no I8 case — it `GGML_ABORT`s,
  and CPU `supports_op` returns true, so it builds and dies at the first forward.** Two routes:
  (i) a new I8-row gather + 264→256 dequant op, keeping the file as shipped; (ii) an offline
  requantize of the table to MXFP4 (97.3 GiB, whose scale *is* ue8m0) or Q8_0 (194.6 GiB), both
  already get_rows-supported. Price (i) against (ii) before writing either.
- [ ] **DS41-B8 — Engram addressing, host side.** 24 rows per token per engram layer (3 n-gram
  orders x 8 heads), 48 per token, 12.4 KB of random reads per token, on the decode critical path
  with no prefetch depth (the 4-gram suffix ends at the token just sampled). **The GGUF ships the
  complete hash spec** — `engram.token_map` (129,280 -> 99,092 distinct, `pad_id=2`), per-layer
  primes and offsets — so the HF normalizer chain does NOT have to be reimplemented. Verified:
  the 24 primes of L1 sum to 384,006,168 and L14 to 384,016,682, exactly the tensor `ne[1]`, and
  the multipliers reproduce bit-for-bit. Hash is `h = id0*m0`, then `h ^= idj*mj` for j=1..3,
  `row = h % prime[col] + offset[col]`. Bit-exact or garbage; no multi-probe, no collision handling.
- [ ] **DS41-B9 — Residency.** antirez `munmap`s the engram region after load
  (`ds4.c:2761-2796`) and `pread`s each 264-byte row through a separate fd, 16 concurrent readers,
  sorted and deduped, no LRU. Our v10 already auto-registers tensors >4 GiB as lazy mmap ranges
  with `POSIX_MADV_RANDOM` and suppresses `MAP_POPULATE` — **test that first**, it may approximate
  the same behaviour for free. Never with `--mlock`, `--no-mmap` or `--direct-io`. With 1.1 TB RAM,
  fully resident is also viable; measure page-fault cost per decode step either way.
- DS41-B10 (KV-key adapter + arch delta, `f493088b3`) is done; detail in the completed sibling.
- [ ] **DS41-B11 — RoPE and norm deltas.** RoPE covers only the last 64 of 512 dims as
  **interleaved adjacent pairs** (not NeoX half-split), and the **inverse rotation is applied to the
  attention output** because the cache holds one shared rotated latent; YaRN applies only on
  compressed layers at `compress_rope_theta=160000`, pure-SWA layers use theta=10000 with YaRN off.
  `rms_norm_eps=1e-20`, and the top-k normalization hardcodes 1e-20 rather than norm_eps.
  - *(2026-10-20, workspace-f8.)* RoPE (interleaved pairs, inverse rotation, YaRN placement) anchored and MATCH; only the top-k renorm epsilon remains: official model.py:825 adds 1e-20, ours clamps 6.1035e-5 at src/llama-graph.cpp:2260 @ dd3d9721c; evidence /mnt/raid0/llm/tmp/zero-inference-20261020/DS41-B12.1/REPORT.md.
- [ ] **DS41-B14 — Rollback is value-level, not a position rewind.** Every cache here is
  destructively mutated: the 128-slot window ring for all blocks, the compressor's fixed-size
  `kv_state`/`score_state` accumulators on the 4 kv-source layers, the compressed-KV and indexer
  row writes that fire only when a group completes, and the n-gram hash state. The accumulators
  cannot be undone by rewinding a counter — the pre-step slot values must be saved. A naive port of
  `llama_kv_cache_seq_rm` corrupts them silently. This is the precondition for DS41-T4.

### C — AutoKernel campaign (operator-directed 2026-09-23)
- [ ] **DS41-W-15** DS41-C4 — **Engram profiling: designed and prepared 2026-09-23**
  (`/mnt/raid0/llm/tmp/ds41-engram-profile/`, two patches, `git apply --check` clean against
  `7c18bb8c1`; not applied yet because the DSpark runtime patches land on the same files first).
  Split so the op keeps no `deepseek41` symbol: op-side counters keyed by the *table address*
  (champion), engram-side counters in `llama-dsv41-engram.*` (port), joined at run time by `dlsym`
  so `libllama` gains no dependency on the CPU backend; an op slot maps to a layer by row count, so
  the model file needs no edit.
  **Level 1 is ~0.013% of a 78 ms token**: calls, rows, bytes, thread-0 span + log2 histogram, host
  hashing time, the decode-step wall as denominator, plus per-layer distinct rows, repeat-of-previous
  and a simulated row cache at 4K/64K/1M/4M rows. **Level 2 (~0.2-0.5%/token) attributes minor vs
  major faults** per thread via `getrusage(RUSAGE_THREAD)`, and the artifact records `fault_source`
  so a level-1 zero can never be misread as "no faults".
  **The first number: gather share of the decode step.** 48 resident random reads cost ~4.8 us
  (0.006% of a token); 48 major faults cost ~4.8 ms (~6%). So if the share is under ~1%, **Engram is
  exonerated and the whole lever table dies at once** — which is exactly the result worth getting
  before a campaign spends its budget there.
  **Already refuted without running anything: prefetch, for plain decode.** All 24 columns include
  the token just sampled, so no column is knowable early; prefetch is reachable only behind
  speculative decoding. Not measurable and deliberately not faked: a resident-row *hit* (residency is
  only the absence of a fault, so re-hits undercount and can never become a hit rate), TLB/LLC/DRAM
  traffic, and whether Engram explains the flat 24->96 scaling at all — that needs a comparison arm,
  which is a protocol, not a counter.
  Remaining scope: time in the gather vs the rest of the token, rows/bytes touched, **major vs minor page
  faults** (disk vs page cache have opposite fixes), row-index distribution (does a cache pay?), and
  a machine-readable per-run artifact split by layer (1 and 14 differ). Prepared under
  `/mnt/raid0/llm/tmp/ds41-engram-profile/`.
- [x] **DS41-W-16** DS41-C4b — apply the profiling patches after the DSpark runtime lands, rebuild, and run an A/A ✅ 2026-11-30 CLOSED (SETTLED EXONERATED; `llama.cpp-experimental-c24-tier1-20261129` `#35a`–`#35c` `e7d6f8f9c`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{ds41f_engram_prof_decode.json,ds41f_host_prof_decode.json,ds41f_cpu_prof_decode.json}`): `op_profiler=resolved`, `op_level=2`, `fault_source=getrusage_thread`; `GATHER_ROWS_E4M3_E8M0` = `0.009%` of decode (`11.5 us / 131,174 us`, `0` faults) and `0.02%` overall (`<< 1%` bar) -> zero Engram caching warranted
  first: every overhead figure above is arithmetic, not measured. Note the phase classifier
  (`n_tokens==1` -> decode) breaks once the 5-wide drafter lands, and the dlsym link surface is
  untested.
  - *(2026-11-01 triage.)* The previously named `/mnt/raid0/llm/tmp/ds41-engram-profile/`
    is absent; the patches and an executable launcher need recovery or recreation. The 2026-10-22
    hold applies to a 1017-model run until the stated AutoKernel work is complete.
  - 2026-11-30 (Checkpoint #9, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{ds41f_engram_prof_decode.json,ds41f_host_prof_decode.json,ds41f_cpu_prof_decode.json}`): Live level-2 Engram profiling (`op_profiler=resolved`, `fault_source=getrusage_thread`, `decode_us_per_token=131,173.9 us`, `host` `28llm_graph_input_dsv41_engram=7.47 us/tok`) measured `GATHER_ROWS_E4M3_E8M0` at `11.5 us / 131,174 us = 0.009%` of decode (`0` page faults) and `0.02%` overall — decisively below the `1%` exoneration bar in `DS41-W-15`. Settled CLOSED: zero Engram caching warranted.
- [x] **DS41-W-17** DS41-C14 — `--node-profile` is opt-in in `run.py` (default OFF) because run.py's hermetic
  fixtures would gain a real build + a second launch if it defaulted on. Make the fixtures opt out
  explicitly, then flip the default so no future campaign can launch without the instrument. ✅ 2026-12-01 DONE (`epyc-inference-research` `ebb40d4c8`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W17-W19-NODE-PROFILE-AND-DRYRUN-COR.json`): hermetic fixtures opt out via `--no-node-profile` (`serial_roster.py` updated) and `--node-profile` flipped default ON (`True`) in `run_args.py` (`82/82` pytest + `49/49` CPU caller suite + `0` new ruff).
  - 2026-12-01 (Checkpoint #42 CLOSED — `epyc-inference-research` `ebb40d4c8`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W17-W19-NODE-PROFILE-AND-DRYRUN-COR.json`): Flipped `--node-profile` to `argparse.BooleanOptionalAction` (`default=True`) in `scripts/kernel_rnd/autokernel/loop/run_args.py`, added `--no-node-profile` to `serial_roster.py` common-args `switches`, and updated CPU hermetic fixtures (`test_existing_cpu_run.py`, `test_cpu_screen.py`, `test_runtime_arms.py`, `test_matched_serving.py`) to pass `--no-node-profile` (`82/82` pytest + `49/49` CPU caller suite + `0` new ruff).
- [ ] **DS41-W-18** DS41-C15 — `node_profile` semantics under speculation: `llama-host-prof` counts one batched
  verify call as `n_eval=1`, so `decode_us_per_token` is per graph eval, not per token, when DSpark
  is on (carried as a limitation string; needs a no-drafter cross-check to state the ratio).
- [x] **DS41-W-19** DS41-C27 — **The dry run must check the store's champion of record against the anchor.** Run 9's dry run
  returned rc=0, and the live launch was then refused on COR `ebb68dc55` ≠ anchor `5a60152ae`. A refusal found
  only at launch costs an off-hours window. Fix: `serial_run --dry-run` (and `run.py`'s dry path) reads the store's
  COR the same way the live preflight does and fails with the same refusal text. The failure should name the two
  remedies: the DS41-C13 fresh-store route, or rebinding the anchor. Test: a store whose COR differs from the
  resolved anchor makes the dry run exit non-zero with that reason; a matching store passes.
  **Still open 2026-09-25.** Run 10's re-anchor on `00d118d44` took the fresh-store route again, by hand (the old
  store is archived as `store-run9d-cor-5a60152ae/`). Nothing in the dry run checked the COR, so this is the second
  anchor change that relied on a manual comparison. ✅ 2026-12-01 DONE (`epyc-inference-research` `ebb40d4c8`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W17-W19-NODE-PROFILE-AND-DRYRUN-COR.json`): unified `_cor_mismatch_refusal()` across `--dry-run` and live preflight naming both remedies (DS41-C13 fresh-store route & anchor rebind) with focused mismatch/match regression tests (`82/82` pytest + `0` new ruff).
  - *(2026-11-02 verification.)* Current research `scripts/kernel_rnd/autokernel/loop/run.py`
    `_dry_run_accumulator_and_resume` checks the stored COR against the resolved anchor and refuses a
    mismatch without a verified COR build; matching COR is accepted. The dry-path caller invokes it.
    `test_serial_run.py:950-1034` exercises a resumed keep and verified COR build, but does not directly
    assert mismatch refusal text or acceptance without an override. The refusal offers original
    `--cor-build` / `--resume-run`, not the requested fresh-store / rebind-anchor remedies. Keep C27
    open for the missing diagnostic guidance and focused regression cases; the core guard exists.
  - 2026-12-01 (Checkpoint #42 CLOSED — `epyc-inference-research` `ebb40d4c8`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W17-W19-NODE-PROFILE-AND-DRYRUN-COR.json`): Extracted shared `_cor_mismatch_refusal()` in `scripts/kernel_rnd/autokernel/loop/run.py` used identically by `--dry-run` (`_dry_run_check_cor` via `_dry_run_accumulator_and_resume` / `_dry_run_cor_for_restore`) and live preflight, naming both remedies (DS41-C13 fresh-store route `--new-store` and anchor rebind) with focused mismatch/match regression tests in `test_ds41_w19_w17_dryrun_and_node_profile.py` (`82/82` pytest + `0` new ruff).
- **[declined: ws58 2026-11-03 content-review: superseded — runs 10m and later ran on newer anchors; the first-results read has no consumer now]** DS41-C33 — **Read run 10's first results on anchor `00d118d44`.**
  - The half-screen floor is written. Compare its interval and between-launch SD with `5a60152ae`'s 5.789%
    (2.91-9.55%): the loader changed, the decode kernels did not.
  - Record the mean launch time over the whole series and the calibration's total wall, against run 9's ~4 h.
  - The hoist, now admitted by op_scope, is built and measured on this anchor, from the inbox patches or from a
    fresh proposal. It would be the first measured candidate for `mul_mat_qX_K_q8_2_X4_T`.

  Acceptance: the floor file path, the launch-time mean, and the hoist's measured disposition (keep, reject or
  refused, with its reason) are recorded here.
  - *(2026-11-01 triage.)* Three recorded calibration launches took 163, 170 and 167 s (mean
    166.7 s for those three only; not the full-series mean or total wall). The run-10 floor path
    and statistics were not located in the examined handoff and progress records. C39 explicitly
    distinguishes its kept kernel from this hoist; its measured disposition remains unverified.
    Evidence: completed sibling §C DS41-C32/C39 and `progress/2026-09/2026-09-25-main-ak-seat.md`.
- [x] **DS41-W-20** DS41-C34 — **Delete the partial build dir left by the re-anchor, once the operator confirms.** ✅ 2026-12-01 DONE — verified `/mnt/raid0/llm/llama.cpp-experimental-fastload-ds41-20260925/build-cpu-cc-partial-20260925` is absent on disk (`ls -ld` confirmed removed).
  `/mnt/raid0/llm/llama.cpp-experimental-fastload-ds41-20260925/build-cpu-cc-partial-20260925` is not used by run
  10 (its binary is `build-cpu/`). Deleting it needs an explicit operator confirmation.
  - 2026-11-02 operator decision: Delete (decisions-batch2-4-20261102.json)
  - 2026-12-01 (Checkpoint #41 CLOSED): Verified `/mnt/raid0/llm/llama.cpp-experimental-fastload-ds41-20260925/build-cpu-cc-partial-20260925` is absent on disk (`ls -ld` confirmed removed per 2026-11-02 operator Delete decision).
- [ ] **DS41-W-21** DS41-C41 — **25 dirty REVIEW worktrees from the 2026-09-26 inventory need an operator look.**
  - They are listed in `/mnt/raid0/llm/tmp/worktree-inventory-20260926.md` (REVIEW class).
  - Per worktree: keep, commit and push, or remove.
  - Never `--force`, and never `git worktree prune`.
- [x] **DS41-W-22** DS41-C43 — **Re-base the C6 ladder arithmetic on the 2026-09-26 readbw.** C6's "~165 GB/s gemv-pattern ✓ 2026-11-29 [INVALIDATED ~165 GB/s pre-reboot ceiling; superseded by POST1129-DS41-RECHECK]
  ceiling" comes from INF-70 C0 (2026-09-02). That predates the 2026-09-21 BIOS change.
  - On the full screen, today's gemv-2560 is 377.5 GB/s at 48 threads and 475.9 at 96.
  - Keep the operator's gate and target (30 / 45-50 t/s). Only re-derive the BW → t/s rows.
  - Repeat the reading on an idle host before quoting it as the ceiling.
- [x] **DS41-W-23** DS41-C48 — **A freshness gate on seeded numeric evidence in the campaign inbox.** ✅ 2026-12-01 DONE (`epyc-inference-research` `35c4cbf6e`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W23-W24-INBOX-AND-FLOOR-REUSE.json`): landed `scripts/kernel_rnd/autokernel/loop/inbox_freshness.py` + `SameStateGuard`/`loop.py`/`run.py` wiring routing stale-ceiling repeated abstentions to `REMEASURE_STALE_CEILING` (verified `56/56` pytest, `0` ruff).
  - A stale "~220 GB/s" read ceiling, which predated the 2026-09-21 BIOS/config change, drove 13 batches of
    planner abstention (DS41-C36). The real figure was 399.6-449.4 GB/s full-screen.
  - Fix: every hard numeric ceiling seeded into `store/inbox/` carries its measurement timestamp and the host-config
    identity it was taken under. When a planner abstention cites a ceiling older than the last host-config change,
    re-measure it before a second abstention on the same ground.
  - Acceptance: a stub campaign seeded with a pre-change ceiling triggers the re-measure path instead of a
    repeated abstention.
  - 2026-12-01 (Checkpoint #41 CLOSED — `epyc-inference-research` `35c4cbf6e`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W23-W24-INBOX-AND-FLOOR-REUSE.json`): Landed `scripts/kernel_rnd/autokernel/loop/inbox_freshness.py` and wired `SameStateGuard`/`loop.py`/`run.py` so repeated abstentions citing a ceiling older than the last host-config change route to `REMEASURE_STALE_CEILING` (`56/56` pytest PASS, `0` ruff).
- [x] **DS41-W-24** DS41-C50 — **An in-run keep still recalibrates 48 launches for the new anchor.** `ensure_source_floor` after an
  in-run keep does not reuse the COR arm's verified matched floor, unlike the startup path (4598cb87). Harmless at
  `--batch-iterations 1` (each batch restarts), a real cost at >1. Fix: reuse the COR frame's floor in-run, as at startup. ✅ 2026-12-01 DONE (`epyc-inference-research` `35c4cbf6e`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W23-W24-INBOX-AND-FLOOR-REUSE.json`): wired `_ensure_source_floor` + `_select_source_floor` to reuse verified matched COR floors with `0` recalibration launches (fail-closed on absent/corrupt/mismatched COR; `56/56` pytest, `0` ruff).
  - 2026-12-01 (Checkpoint #41 CLOSED — `epyc-inference-research` `35c4cbf6e`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W23-W24-INBOX-AND-FLOOR-REUSE.json`): Wired `_ensure_source_floor` + `_select_source_floor` to reuse verified matched COR floors with `0` recalibration launches, failing closed on absent, corrupt, or mismatched COR (`56/56` pytest PASS, `0` ruff).
- [x] **DS41-W-25** DS41-C51 — **AK-H-NRI-1 falsifier (NUMA interleave of CPU_REPACK).** Operator hypothesis in
  `store/inbox/50-numa-repack-interleave-reassess-20260926.md`. The DS41 recipe already runs under `numactl
  --interleave=all`, which should interleave the repack allocation process-wide. A read-only `numa_maps` probe of the
  loop's own champion llama-server is armed (`/mnt/raid0/llm/tmp/ds41-scope-20260926/numa_maps_probe.py`, log beside
  it). Append the per-node page split to the inbox note; if skewed (>25%±10pp off), add a repack-alloc route to the
  admitted scope so the loop can port and A/B it. ✅ 2026-12-03 DONE (**`SKEWED_REPACK_ALLOC_NEEDED`** — `epyc-inference-research` `0a637d31d`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W25-AK-H-NRI1-FALSIFIER.json`): live `/proc/<pid>/numa_maps` probe under `numactl --interleave=all --no-mmap` (`Q38FN` `89,787 MiB` anon, `d62455a5d` `llama-server`) proved **`CPU_REPACK` (`19,350 MiB`) landed `100.0%` on Node 3 (`[0%, 0%, 0%, 100%]`, `75.0 pp` skew)** and `Host` (`69,982 MiB`) landed `[12.87%, 20.02%, 16.99%, 50.12%]` (`total [10.07%, 15.63%, 13.27%, 61.03%]`, `max_skew 36.03 pp > 10 pp`) despite `interleave:0-3` VMA policy because `zone_reclaim_mode=0` + stale `Inactive(file)` (`128–202 GiB`/node) left only `8–14 GiB` `MemFree` on Nodes 0/1/2 vs `61.8 GiB` on Node 3. Confirms need for both explicit `CPU_REPACK` interleave/reclaim and raising `preflight_membw.sh` `MemFree` warning threshold above `4 GiB` before large `--no-mmap` loads. [belief: cc]
  - 2026-12-03 Follow-up fix landed & verified (`fork/experimental/s2-postv11-cpu-20261203` `e3c4ee5ef`, `epyc-inference-research` `8eb782b63`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W25-REPACK-MBIND-VERIFY.json`): (1) Added `PREFLIGHT_WARN_NUMA_NOMMAP_INTERLEAVE_SKEW` (`MemFree < 32 GiB` & `Inactive(file) >= 32 GiB`) to `scripts/session/preflight_membw_numa.py` / `preflight_membw.sh` (`7/7` pytest PASS); (2) Reclaiming `467.15 GiB` stale DS41F pagecache restored balanced `N2 49.99% / N3 49.99%` and lifted `Q38FN` 48T decode `+31.3%` (`30.67 -> 40.26 t/s`); (3) Implemented opt-in `GGML_CPU_REPACK_NUMA_INTERLEAVE=1` (`mmap` + raw `SYS_mbind(MPOL_INTERLEAVE)` + `munmap` in `ggml/src/ggml-cpu/repack.cpp`, zero `libnuma` dep) — verified live on 125B `Q38FN` even without `numactl --interleave`: `CPU_REPACK` `19,350 MiB` VMA achieved **`interleave:0-3` `24.99% / 25.00% / 25.00% / 25.00%`** (`N0..N3`).
- [ ] **DS41-W-26** DS41-C52 — **Dense Q8_0 `gemm4xN` follow-ups from the GEMM-ladder intake (stage1, dives running).** Inbox note
  `store/inbox/41-ds41-gemm-ladder-hypotheses-20260926.md`: GGML_IQK_Q8_0=1 runtime arm (operator: let the loop
  propose it), spill check, offset-trick VNNI (bit-identical), B-scale hoist, zmm widening. Track what the loop tries.
  Stage-2 dives landed as intake-1822/1823 (renumbered from 1783/1784); the dives did not change the CPU set (not
  ladder-derived; stands on its own merit); add a static spill check of the gemm4xN disassembly before timing any
  register-raising variant (intake-1823#record).
  - Loop tries so far: B-side software prefetch in `gemm4xN` kept 2026-09-27 as `akm-ds41-dense-q8-tb-prefetch`
    (+3.440% paired, anchor-gen-002). The GGML_IQK_Q8_0 runtime arm has not been proposed yet.
  - PARKED 2026-09-27 (operator): one follow-up has landed through the loop: B-side prefetch, kept as `akm-ds41-dense-q8-tb-prefetch` (+3.440% paired, anchor-gen-002 `c0ef3961`). The GGML_IQK_Q8_0 runtime arm, offset-trick VNNI, B-scale hoist and zmm widening have not been proposed, and the static gemm4xN spill check is not built; resume by adding the static spill check of the gemm4xN disassembly (needed before any register-raising variant is timed) and leaving the remaining ideas to the loop through inbox note 41.
  - 2026-12-03 (Session S2 `antigravity-cpu-bw` static spill-checker built & run — box stays `[ ]` OPEN for AK loop follow-ups; `epyc-inference-research` `815748d4b`, `scripts/benchmark/check_gemm4xn_spills.py`, `tests/test_check_gemm4xn_spills.py` `2/2` PASS, `ruff` clean, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W26-GEMM4XN-SPILL-AUDIT.json`): Audited **184 symbols** in live post-v11 `libggml-cpu.so`: `gemm4xN<5>` already has `205–255` static inner-loop vector stack refs (`q5_0=255`, `q4_0=220`, `iq4_nl=205`), `mul_mat_q8_0_q8_2H_zmm_kpaired` `124–171`, `mul_mat_iq4_xs_q8_K_func16` `70`, `mul_mat_iq3_s_q8_K_vbmi<16>` `43`.
- [ ] **DS41-W-27** DS41-C60 — **The ~20 µs on-CPU hc-norm gap in serving.** Thread-0 compute on the hc RMS_NORM is 32-33 µs in
  every C57 arm (spinning or not), against ~12 µs in the isolated micro-bench. Run-queue wait is ≤0.2% and stime ≤2%,
  so the time is on-CPU work. Candidates: producer spread across CCDs/quadrants and `numactl --interleave=all` placing
  the input remote. Observation first, from the existing C57 per-node profiles, before any route or recipe change.
  - 2026-12-03 (Session S2 `antigravity-cpu-bw` observation-only locality + cross-CCD falsifier — box stays `[ ]` OPEN for in-serving hc-norm profiling; `epyc-inference-research` `815748d4b` + `1477df210`, `scripts/benchmark/ds41_w27_hcnorm_probe.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W27-HCNORM-GAP-ATTRIBUTION.json`): Confirmed archived C57 report (`32.0–33.3 µs` thread-0 compute, barrier dead time separate `10.3–16.3 µs` sleeping / `0.9–1.3 µs` spinning) and ran 2,000-iter `H=7168` F32 locality + true Node 1 cross-CCD (`core 24 [L3 24-31]` <-> `core 32 [L3 32-39]`) probe: `local_hot 3.55 µs`, `same_ccd 3.58 µs (+0.03)`, **`cross_ccd 3.91 µs (+0.36)`**, `local_cold 4.53 µs (+0.98)`, `remote_cold N3 4.39 µs` — falsifying BOTH cross-CCD coherency and remote-NUMA placement (`< 1 µs << 20 µs`) as the driver of the `~20 µs` serving gap (leaving serving-loop overhead / L1/L2 pollution or thread-0 scheduling as the remaining candidate). Note: also fixed pre-existing `deepseek41.cpp:1298` `use_zero_concat` single-slot `nt in 2..32` `q->ne[3] % mask->ne[3] == 0` crash at `fork/experimental/s2-postv11-cpu-20261203` `590492357`.
- [ ] **DS41-W-28** DS41-C61 — **Production CPU root-thread sampling (C57 decision package B, P0).** The root threads of :8074 and
  :8070 are hard-pinned to CPU 0 (:8080's to 0/96), and whisper can land there. Sample the root threads' schedstat
  run-queue wait under real concurrent traffic in the next production-affecting window; two samples during load. Any
  placement change goes through `stack-change` and the operator's signature. Proposal P1 (distinct root places) is
  expected to be worth <0.5%.
  - [ ] **DS41-W-65** Confirm the first post-promotion launch under the new code logs `request-bound floor … [carried_forward]`
    instead of scheduling calibration.
  - [ ] **DS41-W-67** Follow-up: verify the first salvage turn in production (actor-calls.jsonl `actor_salvage_turn.v1`
    rows; does the 27B obey "no tool calls"?); if salvage turns burn 900 s calling tools, consider lowering
    planner thinking effort.
- [ ] **DS41-W-29** DS41-C81 — serving floor 4.533% was inflated by our own test activity during calibration (operator: keep for now); at the next COR promotion quarantine it and recalibrate with zero test/dry-run activity.
  - The recalibration ran while pytest/dry-runs/find ran (some pinned to SMT siblings 184-191 of DS41 cores
    0-95); low samples clustered 00:06-00:14 and 00:30-00:48Z (20.9-23.4 vs a 24.2-25.1 band); previous floor
    1.876%. Candidates now need >4.5% to be decisive (gate threshold 11.333%).
- [x] **DS41-W-30** DS41-C82 — loop full-CPU pytest fixtures take the real MI210 device lock (claim.DEVICE_LOCK); make fixtures use a private lock by default so tests can't block or hang behind a live loop. ✅ 2026-12-01 DONE (`epyc-inference-research` `e939449bb`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W30-W31-W32-LOOP-HYGIENE.json`): added `DEFAULT_DEVICE_LOCK` + `AUTOKERNEL_GPU_DEVICE_LOCK` env isolation in `claim.py` & `conftest.py` (`_isolate_host_claims` + opt-in `real_device_lock`), verified in `test_gpu_quiet_measurement_window.py` (`112` targeted + custody pytest PASS, `0` new ruff).
  - Path: `_q3_cpu_gpu_quiet_window` (run.py:124) takes `/mnt/raid0/llm/tmp/gpu_device.mi210_0.lock`.
    Workaround meanwhile: private-lock runner `/mnt/raid0/llm/tmp/c78-dry/runtests.py`.
  - Note 2026-09-30: DS41-C84 made pytest fixtures exit when their parent dies, which covers orphaned fixtures
    but not the shared device lock itself; still open.
  - 2026-12-01 (Checkpoint #45 CLOSED — `epyc-inference-research` `e939449bb`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W30-W31-W32-LOOP-HYGIENE.json`): `claim.DEVICE_LOCK` now honors `AUTOKERNEL_GPU_DEVICE_LOCK` in-process and in subprocesses; `conftest.py` `_isolate_host_claims` binds per-test private locks by default and provides opt-in `real_device_lock` (`112` targeted + custody pytest PASS, `0` new ruff).
- [x] **DS41-W-31** DS41-C91 — planner "formed but never measured — consider FIRST" list should drop superseded ideas already re-proposed/queued on the new champion (contradicts "do NOT re-propose"; invited both lanes to re-propose at once). ✅ 2026-12-01 DONE (`epyc-inference-research` `e939449bb`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W30-W31-W32-LOOP-HYGIENE.json`): `_unmeasured_superseded_rows` in `actor_render.py` filters superseded/already-reproposed/queued/at-head ideas while keeping genuinely unmeasured & reopened old-epoch ideas (`test_seed.py` PASS, custody SHA updated, `0` new ruff).
- [x] **DS41-W-32** DS41-C92 — floor selection prefers the COR exact floor (4.533%, contaminated) over the cleaner carried lineage floor after each anchor advance; quarantine the 4.533 record or re-order selection (operator decision pending). ✅ 2026-12-01 DONE (`epyc-inference-research` `e939449bb`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W30-W31-W32-LOOP-HYGIENE.json`): implemented 2026-11-02 operator decision (`decisions-batch2-4-20261102.json`) via `_has_v2_outlier_guard` + `_prefer_carried_over_cor` in `run.py` (`_select_source_floor` prefers clean v2 carried floor over suspect/wider/older COR exact floor; `test_floor_carry_forward.py` + `test_in_run_cor_floor_reuse.py` PASS, custody SHA updated, `0` new ruff).
  - 2026-11-02 operator decision: Re-order selection (carried lineage floor first after an anchor advance) (decisions-batch2-4-20261102.json)
- [x] **DS41-W-33** DS41-C93 — reconstruct the fold receipt for bscale-cvtph 6f8e232aa41f (lost when run10s stopped mid-batch) before the C47/C68 fold. ✅ 2026-12-01 DONE (`RECONSTRUCTED_RECEIPT` / `ALREADY_FOLDED_AND_PRESENT_IN_C27R3`; `epyc-inference-research` `811d95994`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W33-BSCALE-CVTPH-RECEIPT.json` [SHA-256 `c00d35863aff...`]): archived sidecar patch bit-exact reconstructs `6f8e232aa41f` tree `b1604a91d3c5...`, folded via `5ec3d9af1` -> `f07671130` (verified ancestor of `C26` `ce91b69d2` & `C27-r3` `dc7f6eb49`), live at `ggml/src/ggml-cpu/llamafile/sgemm.cpp:1584,1599`.
  2026-10-04: `6f8e232aa` is one of the 14 held keeps (fold inventory `/mnt/raid0/llm/tmp/fold-allkeeps-20261004/inventory.tsv`, now `853a1a00e` on Z'); it was not folded, so the receipt matters only if Z' is re-gated (DS41-C125).
  - 2026-12-01 (Checkpoint #46 CLOSED — `RECONSTRUCTED_RECEIPT` / `ALREADY_FOLDED_AND_PRESENT_IN_C27R3`; `epyc-inference-research` `811d95994`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W33-BSCALE-CVTPH-RECEIPT.json` [SHA-256 `c00d35863aff...`]): Archived sidecar patch bit-exact reconstructs `6f8e232aa41f` tree `b1604a91d3c5...`, folded via `5ec3d9af1` -> `f07671130` (verified ancestor of `C26` `ce91b69d2` and `C27-r3` `dc7f6eb49`), live at `ggml/src/ggml-cpu/llamafile/sgemm.cpp:1584,1599`.
- [x] **DS41-W-34** DS41-C94 — C84 remaining gap: per-call cgroup v2 scopes so a SIGKILLed run.py's cookie-less children (llama-server, builds) are killed, not just flagged. ✅ 2026-12-01 DONE (`epyc-inference-research` `2eb4cdfd8`, `scripts/kernel_rnd/autokernel/cgroup_scope.py`, `tests/test_ds41_w34_cgroup_scope.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W34-C94-CGROUP-SCOPE.json` [SHA-256 `4729a0189ed3...`]): pytest PASS, `0` ruff; native `cgroup2_leaf` (`cgroup.kill` verified live on host `6.8.0-149-generic`) + `systemd_user_scope` + `pdeathsig_pgid` fallback reaping cookie-less `start_new_session=True` grandchildren after parent `SIGKILL` without `pkill`/`pgrep`.
  - 2026-12-01 (Checkpoint #46 CLOSED — `epyc-inference-research` `2eb4cdfd8`, `scripts/kernel_rnd/autokernel/cgroup_scope.py`, `tests/test_ds41_w34_cgroup_scope.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W34-C94-CGROUP-SCOPE.json` [SHA-256 `4729a0189ed3...`]): pytest PASS, `0` ruff. Native `cgroup2_leaf` (`cgroup.kill` verified live on host `6.8.0-149-generic`) + `systemd_user_scope` + `pdeathsig_pgid` fallback reaping cookie-less `start_new_session=True` grandchildren after parent `SIGKILL` without `pkill`/`pgrep`.
- [x] **DS41-W-35** DS41-C99 — e2e correctness oracle for scheduling-only routes (cpu_graph_sync): compare --autokernel-harden output hashes vs anchor; op-level suites can't see shared deterministic walk defects (C96 caveat). ✅ 2026-12-01 DONE (`epyc-inference-research` `811d95994`, `scripts/kernel_rnd/autokernel/e2e_harden_oracle.py`, `tests/test_ds41_w35_e2e_harden_oracle.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W35-C99-E2E-HARDEN-ORACLE.json` [SHA-256 `7f0b69ae8906...`]): `18/18` pytest PASS, `0` ruff; scheduling-route e2e `--autokernel-harden` output-hash oracle with real `verify_ggml_linkage.sh` pre-check, `8` anti-vacuity guards, and `5` walk-defect mutant detections.
  - 2026-12-01 (Checkpoint #46 CLOSED — `epyc-inference-research` `811d95994`, `scripts/kernel_rnd/autokernel/e2e_harden_oracle.py`, `tests/test_ds41_w35_e2e_harden_oracle.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W35-C99-E2E-HARDEN-ORACLE.json` [SHA-256 `7f0b69ae8906...`]): `18/18` pytest PASS, `0` ruff. Scheduling-route e2e `--autokernel-harden` output-hash oracle with real `verify_ggml_linkage.sh` pre-check, `8` anti-vacuity guards, and `5` walk-defect mutant detections.
- [ ] **DS41-W-36** DS41-C100 — UFH-12 context.search (hybrid lexical+dense, rrf_fuse, pointers only) in the orchestrator REPL; add an orsv arm to C95 once deployed (coordinate the API reload with workspace-8d).
  - 2026-10-01: built and live (orch `b384cdbb`; branch d02942f7 + 002b6fc4, dense-index timeout fix by workspace-8d →
    `lexical_fallback:index_timeout`). `repl_embedding_pool` is runtime-only: any API reload resets it. orsv pending C102.
- **[declined: ws58 2026-11-03 content-review: duplicate — vidya-belief-substrate-program VB-DS41-C95 carries this wiring]** DS41-C101 — wire the C95 graded results into the belief kernel (source row in scripts/vidya/adapters/README.md + task in vidya-belief-substrate-program.md), per CLAUDE.md.
  - 2026-10-01: graded results `/mnt/raid0/llm/tmp/ds41-c95/grading/report.json` (+ `report.md`, `grades/`, `key.json`);
    source row and task drafted in the C95 wrap-up, applied by the owning session. Copy the dir durably first (`tmp` is scratch).
- [ ] **DS41-W-61** DS41-C102 — orv/orsv arms (27B via orchestrator REPL; + UFH-12 context.search) orchestrator 500 int('') bug FIXED 2026-10-01 (orch 2d97ade2: context.get dict-style default; root cause model wrote context.get('inbox','')); operator chose a DS41 pause to run them 2026-10-01; needs frontdoor quiet (REPL delegates to worker roles on :8070) and repl_embedding_pool re-enabled after any API reload.
- **[declined: ws58 2026-11-03 content-review: conditional on a reconsideration nobody has filed]** DS41-C103 — if the 27B is reconsidered as a planner: use codex with INLINE context (best arm, P(keep) 0.5 partial) and a longer budget; the 4500 s budget is the main failure (≥50% no-reply).
- [ ] **DS41-W-37** DS41-C107 — AutoKernel seed ledger: Fable CPU seeds (inbox 56) + structural seeds (inbox 57). Operator 2026-10-04: "I want to see autokernel progressively nail all of these".
  - Sources: `/mnt/raid0/llm/tmp/cpu-lowbit-seeds-20261003/hypotheses-fable-cpu.md` (inbox 56) and
    `/mnt/raid0/llm/tmp/cpu-structural-seeds-20261004/hypotheses-structural.md` (inbox 57 = DS41 note; Q38FN note in the
    same dir, not yet in any campaign inbox). The inbox copies live in the campaign store
    (`store/inbox/56-ds41-fable-cpu-lowbit-seeds-20261003.md`, `57-ds41-structural-sync-numa-seeds-20261004.md`); the
    `tmp` originals are scratch.
    2026-10-04: the Q38FN structural note is now Q38FN-lane inbox 61
    (`/mnt/raid0/llm/tmp/q38fn-lane-inputs-20261003/inbox/61-q38fn-structural-seeds-20261004.md`, read when the
    DS41-C111 lane starts). DS41 inbox 55 (blocked `cpu_graph_sync`) is marked SUPERSEDED, since C96 repaired that route.
  - **Attempt ledger 2026-10-03 16:00Z → 2026-10-04 04:00Z** (`store/experiments.db`; accumulator tip `7ef803926`, COR
    still `053c3bd82`):
    - kept: `akm-ds41-dense-qact-flat-block-partition` +1.82% (01:02Z, loop-originated, not a numbered seed);
      `akm-ds41-rmsnorm-eight-double-chains` +1.26% (21:40Z, Fable seed 4 = s04); `akm-ds41-rmsnorm-single-pass-output`
      +0.13% (23:03Z, after a −2.2% measured_null first try at 22:19Z).
    - keep_candidate: `akm-ds41-hc-norm-mixes-splitk-fusion` +2.23% (19:01Z, Fable seed 3 = s03); the `akm-cpu-` variant
      +0.19% (19:50Z).
    - measured_null: `akm-ds41-q4q5-metadata-allocation-reuse` −0.47%, `akm-ds41-dense-q8-flat-conversion-blocks`
      −1.69%, `akm-ds41-mmid-verify-block-qact` −0.72%, `akm-ds41-mmid-expert-owned-map` −1.67% (the last two are MoE
      N>1 neighbours of s12, not s12 itself).
    - 03:53Z: one `anchor_guard_excursion` at 4.09% (anchor A/A guard). Read it before trusting the next keep.
  - Every sub-task closes the same way: the loop keeps it, rejects it with a measured A/B, or abstains with a recorded
    reason. Cite the experiments.db row. Q38FN-only seeds wait for the Q38FN lane (DS41-C111). Do not re-seed the
    classes both notes list (barrier primitives, OMP wait, pairwise fusion, map-owner, NUMA_MIRROR, in-body gemm4xN).
  - [ ] **DS41-W-68** DS41-C107-s02 — `akm-cpu-q8-rn5plus-single-pass`: mnpack streams A twice at N=5..7, so make it one pass (+15-20% UD). Q38FN-UD. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-69** DS41-C107-s03 — `akm-cpu-hc-norm-mixes-splitk-fusion`: rms_norm→hc_mixes as one 48t split-K op (TOL, +5-6%). DS41. Closes: keep / measured-A/B reject / recorded abstain.
    2026-10-03: attempted twice. Both reached keep_candidate, not kept: +2.23% (`akm-ds41-` id, 19:01Z) and +0.19%
    (`akm-cpu-` id, 19:50Z). Closes when the candidate is admitted or rejected.
  - [ ] **DS41-W-70** DS41-C107-s05 — `akm-cpu-q8k-bsums-vector` + `akm-cpu-q82x4-zmm-quant`: vectorise the activation quantisers (+2-3% Q38FN, +1-2% DS41). Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-71** DS41-C107-s06 — `akm-cpu-small-node-prelude-collapse`: cut the 7.7 µs/node fixed cost (+1.5-3%). DS41+Q38FN. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-72** DS41-C107-s07 — `akm-cpu-q8-gemv-n1-4row-zmm`: real N=1 Q8_0 kernel in place of the ymm vec_dot (TOL, +3-8%). Q38FN-UD. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-73** DS41-C107-s08 — `akm-cpu-iq4xs-scale-fold`: fewer int ops per IQ4_XS superblock (BE-int, +3-6%). Q38FN-uniform. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-74** DS41-C107-s09 — `akm-cpu-next-node-slab-prefetch`: prefetch next-node rows during barrier spin (+1-3%). DS41+Q38FN. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-76** DS41-C107-s11 — `akm-cpu-q4k-vector-scale-unpack`: SIMD make_q4_scales (+1-3%); never pair with a 2-row unroll. DS41. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-77** DS41-C107-s12 — `akm-cpu-mmid-n2plus-prelude-parallel`: parallelise the MoE N>1 prelude (+0.5-1%); bundle or drop. DS41+Q38FN. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-78** DS41-C107-s13 — `akm-cpu-struct-moe-expert-group-numa`: (A) node-affine MoE slab with s01 (+5-15% MoE path); (B) after R1. DS41+Q38FN. Closes: keep / measured reject / recorded abstain.
    2026-10-04: (A) KILLED by s00a. (B) (after R1) stays open.
  - [ ] **DS41-W-79** DS41-C107-s14 — `akm-cpu-struct-cogroup-independent-nodes`: siblings on 12t groups (+3-5% DS41, +6-10% Q38FN). Needs R1. Closes: keep / measured-A/B reject / recorded abstain.
    2026-10-04: the Q38FN half DROPPED by s00b (0% recoverable from routed‖shared co-grouping). The DS41 half stays open.
  - [ ] **DS41-W-80** DS41-C107-s15 — `akm-cpu-struct-norm-to-q8-fusion`: norm quantises src1 into wdata (+2-3% DS41, +3-5% Q38FN); carrier: new_helpers. Closes: keep / measured-A/B reject / recorded abstain.
    2026-10-04: Q38FN half KEPT by s00b (5.0% ≥ 3%).
  - [ ] **DS41-W-81** DS41-C107-s16 — `akm-cpu-struct-solo-rows-verify-width`: key the solo gate on graph N≤8 (+1-2% DS41, +4-8% Q38FN). cpu_graph_sync. Closes: keep / measured-A/B reject / recorded abstain.
    2026-10-04: Q38FN half KEPT by s00b (770 solo nodes × 7.7 µs ≈ 7.6% ≥ 3%).
  - [ ] **DS41-W-82** DS41-C107-s17 — `akm-cpu-struct-sibling-gemv-pack`: pack same-input projections at load (+1-3% DS41, +2-4% Q38FN). Needs R2. Closes: keep / measured-A/B reject / recorded abstain.
    2026-10-04: Q38FN half KEPT by s00b (240 nodes, 3.5% ≥ 2%).
    - 2026-11-30 (Ckpt #4, `#19` `e78dac95e` / `1a2a679a1`, `cpu_wave_final_v2_48t.json`, `cpu_wave_final_v2_96t.json`): Widened `GGML_Q38FN_GDNPROJ_FUSE=1` to `ne11=1..8` (`test-mm-sibling-fuse` `60/60` `bitdiff=0`, `-108` barriers/verify step); KEEP in C25 `WIN_10` Grand Finale (`2026-11-30-c25-overnight.md` §12–§14). Open: DS41 half & AK `experiments.db` row (`op-ak-hold`).
  - [ ] **DS41-W-83** DS41-C107-s18 — DS41 width arm: draft-dspark n-max 3 (N=4) as a declared runtime arm (no code). DS41. Closes: keep / measured-A/B reject / recorded abstain.
  - [ ] **DS41-W-84** DS41-C107-s19 — `akm-cpu-struct-q4e-hc-fused-ops`: port DS41 fused HC ops to qwen4exp (~1,500 nodes/token, +12-20%). Needs R2. Q38FN. Closes: keep / measured reject / recorded abstain.
    2026-10-04: DROPPED by s00b (hc ops 5.4% of wall < the 12% bar). Expected to close as a recorded abstain once the Q38FN lane reads inbox 62; the planner may re-propose on new evidence.
    - 2026-11-30 (Ckpt #4, `#20` `0bf8e654a` + `#24` `1a2a679a1`, `cpu_wave_final_v2_48t.json`, `cpu_wave_final_v2_96t.json`, `step24_cpu_p1_final_win10_kld2c.log`): Ported all 4 hyper-connection seam fusions to CPU via `GGML_CPU_HC_FUSE=1` (`hc-fuse-cpu.cpp`, reusing C7R `hc-fuse-plan.h`, eliding `284` anchors / `928` ops & barriers/step; `test-cpu-hc-fuse` `T=1/5` `bitdiff=0`; `HC_ANCHOR` unstarved); KEEP in C25 `WIN_10` Grand Finale (48T `d26k +29.41%`, 96T `d1k +9.11%` [peak `50.13`], KLD parity `0.52σ` null). Open: AK `experiments.db` row (`op-ak-hold`).
  - [ ] **DS41-W-85** DS41-C107-s20 — `akm-cpu-struct-mtp-width-arm`: spec-draft-n-max 5/6 runtime arm; flat on UD until s02. Recipe change = operator ruling. Q38FN. Closes: measured A/B or recorded abstain.
- [ ] **DS41-W-62** DS41-C108a — **deploy R1/R2/R3 at a DS41 boundary and confirm each route admits a seed candidate.** (filed 2026-10-04) Relaunch DS41 (and the C111 Q38FN lane) on a research checkout that contains `e2ccd6b8`. Then cite one experiments.db row per route whose candidate was admitted, meaning built and gated rather than refused at admission: R1 via s13(B)/s14, R2 via s17/s19, R3 via s14 or dropped with a reason.
- [ ] **DS41-W-38** DS41-C113 — **the DS41 launchers depend on a scratch worktree path.** (filed 2026-10-04; INC-20261004-cleanup-removed-load-bearing-worktree) `ds41_watchdog.sh`, `swap_*.sh` in
  `/mnt/raid0/llm/tmp/ds41-scope-20260926/` export `EPYC_ROOT_REPO=/mnt/raid0/llm/worktrees/root-main-epyc-root-repo`; its removal on 2026-10-04 crashed DS41 (02:25Z, relaunched 02:36Z).
  Point it at a pinned, marked-LOAD-BEARING path (or the canonical root clone), make the launcher fail fast with a named error when the path is missing, and stop the
  watchdog from falling to fallback args on a missing-dependency death. Robustness work in progress by another ak-ds41-main subagent; close when the relaunched loop runs on the new path.
  - [ ] **DS41-W-86** DS41-C115a — **trial it.** Run one lane with `--actor-local-via-orchestrator` at a DS41 boundary. Record the lock-wait distribution against the 180 s bound and whether it sends 503 `contention_denied` to the loop. Then decide default-on or keep-off, with a reason. Until this runs the flag is landed but off.
- [ ] **DS41-W-63** DS41-C118 — **DS41's coherence gate must be built on `coherence_gate`, never on the INF-70 classifier.** (filed 2026-10-04) workspace-ec found that the INF-70 classifier (`scripts/inf70/harness1/classify.py`) was fed synthetic token ids, so only its word and ascii rules could fire: a 200-token stuck loop classifies COHERENT. It is on hold, and the `coherence_gate` library replaces it (tiers 0/1/2; research `feat/coherence-gate-ec`). The rectification list (`/mnt/raid0/llm/tmp/classifier-rectify/RECTIFY.md` §e) has no DS41 handoff entry. It lists the research recipe `scripts/lib/deepseek_v41_flash_recipe.py:369` ("coherence gate at production prompt length") as a future requirement that should use `coherence_gate`. Close when the DS41 recipe's coherence gate and the C112 bisect's quality arm both run through `coherence_gate`.
- [ ] **DS41-W-39** DS41-C119 — **the Q38FN lane's held-out floor.** (filed 2026-10-04) `heldout_frozen_prompts` in owned-targets makes
  `run.py` refuse until an explicit `--cpu-calibrate-heldout` has run, and `serial_run` cannot schedule that step, so
  run 1 launched without held-out prompts (matching DS41). Either run `--cpu-calibrate-heldout` once at the lane's
  restart (inputs: `/mnt/raid0/llm/tmp/q38fn-lane-run1-20261004/owned-targets.with-heldout.json`) or teach `serial_run`
  to schedule it. Done when a Q38FN lane run carries a held-out floor, or the gap is recorded as accepted with a reason.
- [ ] **DS41-W-40** DS41-C120 — **opencode's 120 s shell timeout TERMs ak-check during its peer wait.** (filed 2026-10-04) Research
  `aef2da6c` makes ak-check wait up to 2700 s on another loop's `autokernel-cpu` claim (and is deployed into DS41's
  pinned worktree as local commit `5d947693`). An actor running ak-check through opencode's shell tool is killed at
  120 s, so a peer wait ends as a TERM the author reads as a failure rather than as a refusal. Fix one of: ak-check
  returns a "peer busy, retry" refusal before the harness timeout; the actor seat raises the shell timeout for
  ak-check; or the wait moves out of the actor's shell. Done with a test and one observed peer wait that ends as a
  refusal or a completed check.
    - [ ] **DS41-W-87** **(b) `dryrun.sh` exited 0 on failure.** Fixed ad hoc in the prep dir
      (`/mnt/raid0/llm/tmp/ak-lanes-relaunch-20261005/`); pre-flight API now exists; wire it into the relaunch dryrun before the build lock.
    - [ ] **DS41-W-88** **(d) the newcomer-lane calibration-vs-incumbent-batch race.** Q38FN cannot start hosted planning
      until its startup CPU calibration runs; with DS41 holding the CPU it waited >30 min past its wait bound.
      Operator ruling 2026-10-05: *"if the calibration is indispensable, prioritize making space for it."* Applied:
      DS41 pause queued via its control endpoint (`pause-for-q38fn-calibration-20261005`, takes effect at the next
      batch boundary ~05:30Z); watcher `resume_ds41_v3.py` resumes DS41 after Q38FN's calibration plus
      workspace-ec's decode check and the :8083 relaunch (gated on files `EC_DECODE_CHECK_DONE`,
      `EC_8083_RELAUNCH_DONE`; 120-min bound). Structural follow-up, still open: the loop should schedule a
      newcomer lane's calibration ahead of the incumbent's next batch automatically, rather than needing this
      per-incident watcher.
    - **[declined: ws58 2026-11-03 content-review: duplicate — kernel-champion-and-promotion AKX-AUTO-7 owns the drained-lane resume]** **(e) serial-control: offer a supported way to resume a drained lane (or make the control UI warn that drain is terminal).** 2026-10-05 Q38FN incident: drained at 11:11Z to open a measurement window sooner; drain is terminal for that state, so the lane could not be resumed from that point.
    - [ ] **DS41-W-89** Give `serial_run`/`run.py` a pause/yield that lands at measurement granularity (one case),
      so a GPU-window request doesn't need a kill. Tracked in `autokernel-unified-surface-program.md`
      → AKU-RED-LOOP.
- [ ] **DS41-W-41** DS41-C123 — **Final attention is a dense −inf mask plus a full compressed-plane concat; the long-context lever
  is the graph/mask/host path, not the FA kernel.** (filed 2026-10-04, from the AutoKernel long-context audit
  `/mnt/raid0/llm/tmp/ak-longctx-audit-20261004/REPORT.md` §5; code reading at `dd6c9cdbd`, arithmetic not measured.)
  `deepseek41.cpp:1095-1100`: the top-k becomes a −inf mask over all compressed rows (`build_top_k_mask`), and
  `ggml_concat(raw_k, comp_k)` copies the full compressed plane in every layer at every step (~29 KiB per context
  token per step: ~0.9 GiB at 32k, ~3.6 GiB at 128k, against ~8.7 GB/token of weights). The CPU FA kernel skips −inf
  cells one by one (`ops.cpp:9367`), so FA dot products stay at ~640 rows per head; what grows with context is the
  concat, the mask fill / set_rows / add, the lightning indexer and `top_k` over the whole compressed set on 8
  index-source layers, and the host-side mask rebuild (DS41-C9). Attention design from GGUF metadata: sliding window
  128; compression ratio 2 on layers 2–19 and 1 on 20–39; `index_topk 512`; 64 heads over a 512-dim shared latent
  (K = V). This partly answers finding 1 and DS41-T2's disposition question (dense mask, at the final-attention
  stage); the cap-semantics half of T2 stays open. AutoKernel work on it is INF-81 AKX-ALL-12 (DS41 attention-graph
  route, which needs the AKX-ALL-4 long surface and the AKX-ALL-5 restore-identity gate). Done when AKX-ALL-12
  measures one candidate on this path at depth, or a measured profile at depth shows the concat/mask/indexer share
  is immaterial.
- [ ] **DS41-W-42** DS41-C125 — **The 14 held keeps after COR: re-gate or drop.** (filed 2026-10-04) Each kept on a 5-pair
  keep-grade A/B, but two bundle gates were null: `dca32b0e3` (8 keeps) DIVERGED, +0.10% vs the 4.533% floor; and Z
  (X + 14 keeps + the C112 shape gate) vs X on 2026-10-04: DS41 **−2.51%** (floor 4.533%), Q38FN −1.40%, greedy
  identical (`/mnt/raid0/llm/tmp/fold-allkeeps-20261004/runs/20261004T125648Z/`). Not folded. Rebased onto Y as Z'
  `70e7133a1` (`fold/champion-Zp-20261004`, CPU image `cpu-20261004-70e7133a1`, full CPU suite PASS). Options: (a)
  drop them and let the relaunched loop re-find what is real on the new champion; (b) re-gate Z' on the
  `b0ba1d427` champion once the DS41 floor is cleaner (DS41-C92). Recommendation (a): two nulls at bundle level, and
  the loop re-proposes on the new base anyway. Done when Z' is dropped or re-gated with a ledgered verdict.
- [ ] **DS41-W-43** DS41-C26 — **A stop during floor calibration must stop launching.** DS41-C22 covers actor calls only.
  Measured when run 8 stopped (2026-09-24 ~15:32Z): TERM to `serial_run` and `run.py` drained, calibration started
  its next `matched_process_v2` launch (llama-server 3961920), and ending the run needed KILL on `run.py`,
  `serial_run` and the calibration server.
  - Fix: calibration consults `should_stop()` before each launch, and on a stop it TERMs its own captured
    llama-server pid, never a name pattern. Discard the partial floor, and never cache it.
  - Test: a fake calibration launcher with a stop asked mid-series → no further launch, the child is reaped, and
    the process exits.
  - [ ] **DS41-W-90** DS41-C20d — **cache perf output in `actor_tools_mcp`** so `profile_top` / `symbol_annotate` run `perf report`
    once per (profile, dso, sort) and serve later calls from the cache; then re-run the bounded arm once on the same
    driver. Bounded's 12-minute wall deficit in C20c is tool time, and its proposal was the better grounded one.
    **Progress 2026-09-24 (evening, reduced-scope build): the cache is built and measured. The re-run is still
    pending, and the premise may be wrong.**
    - Built on research `lane/ak-perfcache-20260924` `f4a5d240` (unmerged, 111 tests): `perf_cache.py`, plus
      `actor_tools_mcp` `cache=`, which the live server always constructs. An optional `cpu_profile` prewarm is
      gated behind `AK_PERF_CACHE_PREWARM=1`, default OFF.
    - The key is the exact perf argv plus the profile's identity (realpath, size, `mtime_ns`, first/last-1 MiB
      hash) plus a memoized `perf --version`. `limit` never reaches perf, so one report serves every limit.
    - The cache lives beside, never inside, the integrity-checked `cpu-raw` dir.
    - Real run-7 profile (25.7 MB): uncached `perf report` 1.283 s, cache hit 0.0012 s, byte-identical.
    - **The premise is doubtful.** 1.3 s per call cannot explain a ~12-minute deficit, `annotate` is unmeasured,
      and the plain seat never calls these tools: the C20c plain export shows 25 calls, `{bash 11, glob 1,
      read 13}`, 0 MCP. The per-call metrics row (`actor_call_metrics.v1`, research `lane/ak-turns-20260924`
      `0bf2d7c2`) is what will show where the bounded seat's time went. Techniques write-up:
      `autokernel-orchestrator-actor-backend.md` → *Techniques learned in the opencode seat*.
    - Closes when the bounded arm is re-run once on the same driver with the cache and the metrics rows, and the
      deficit is attributed: to tool time from step timestamps, or explicitly "unknown" if the export lacks them.
    - [ ] **DS41-W-91** DS41-C20d2 — re-run the bounded arm once with the cache and the metrics rows (after the integration lane
      merges; campaign-idle GPU window) and attribute the C20c deficit, or record it as unattributed

### C6 — Targets (operator, 2026-09-23) and the arithmetic behind them
- [ ] **DS41-W-45** DS41-C7 — **Per-op-class achieved bandwidth, before the campaign starts.** The 101 GB/s is
  blended and the 8.7 GB/token is derived, not measured. The profiler (now actually compiled in,
  DS41-C8) reports bytes and GB/s per weight path. If the dense projections stream near 165 while
  the expert gather sits at 60, those are different problems with different fixes — and today we
  cannot tell them apart. Run this first; it decides where the campaign aims.
- [ ] **DS41-W-46** DS41-C9 — **Host-side blind spot the node profiler can never see**: the dsv4 compressed-cache
  plan (visibility counts, five index vectors, the full `[n_kv, n_tokens]` mask) is rebuilt on the
  host **every ubatch** in O(n_tokens x ratio) loops, as is the engram hash and its 48-row scatter.
  At long context this is plausibly the dominant host term. Patch 0002 accumulates host phases per
  graph-input class; apply and verify it reconciles (attributed + unattributed within 5%).

### W — 1017 weight swap (operator 2026-10-20)
- [ ] **DS41-W-47** DS41-W5 — **Validate the 1017 MXFP4 build in the port.**
  - Load check: 9-shard split load, 1046 tensors, `deepseek41` KVs, `general.alignment=32`. The Sept
    file was 16384-aligned, so re-check anything that assumed 16 KiB direct-IO alignment.
  - Gates: ppl on the standard text (compare with the Sept Q4 record), the coherence gate at
    production prompt length, NMSE spot checks, and DSpark alpha once W6 lands.
  - Serving speed vs the Sept Q4 AK headline. The MXFP4 CPU path is the AVX2 `mxfp4_8x8_q8_0`
    repack, not iqk. It was x1.00 at N=1 and x1.04 at N=3 against Q4_K iqk *before* the keeps
    (DS41-C114a).
  - This starts a new DS41 measurement era.
  - *(2026-10-21, correctness half.)* Port `experimental/ds41-ak-20261005` @ `3376147f8`, CPU build `build-cpu`
    (binaries built 4 min after HEAD, tree clean), q0 (`region-lock --role build --cpu-list 0-23`), `-t 24`.
    Results, harness and capture rows: `epyc-inference-research/data/ds41-1017-w5-20261021/` (SUMMARY.md).
    The rows are written by the VB-DS41-1017-WIRE producer and bind the 9 shard sha256s. No protocol id,
    so they are OBSERVATIONS.
    - Load: **PASS.** 9-shard split load, 1046 tensors, `deepseek41`, `general.alignment=32`. The direct-IO
      reader rounds its offsets to `st_blksize`, so no 16 KiB assumption bites. Both arms log
      `unused tensor blk.N.exp_probs_b_vl.bias` on all 40 layers; that is not new in 1017.
    - Coherence: **PASS.** Paired `coherence_gate`, base = Sept Q4, cand = 1017, greedy. 0 regressions over
      5 items at 7/41/65/235/2041 prompt tokens. The p220 `BOTH_BAD` is the needle scorer missing Sept's
      `(1,6)` spacing; both arms answer correctly. 1017 is also coherent at 2030 prompt tokens. Shared
      quirk: a raw prompt of article + question + `Answer:` gets an immediate EOS in both arms at 309+
      tokens (DS41-W5b).
    - ppl (wiki.test.raw, c=512, 32 chunks): 1017 **2.6675 ± 0.0675** vs Sept Q4 **2.6122 ± 0.0655**
      (+2.1%, within 1 sigma). This is a different finetune, not a pure quant delta. It is measured
      without the W5.1 FP8 round trip.
    - NMSE spot checks: **not run** (DS41-W5a).
    - Serving speed: **DONE** ✅ 2026-10-21 (ABA per the operator ruling; INDICATIVE). Full table and caveats in
      `data/ds41-1017-w5-20261021/SUMMARY.md` (research `da71fa603`). Served decode, 1017 vs Sept Q4 under identical
      conditions (segment B, beside the f8 G1 GPU job): 15.01 vs 13.89 t/s, +8.1% for 1017. llama-bench tg128
      -5.1% and pp512 -29.9% for 1017 (the `mxfp4_8x8_q8_0` repack prefill is slower than iqk Q4_K). 1017 drifted
      12.87 (A1) -> 15.01 -> 16.34 -> 15.99 (A2); A1 is a cold-state outlier. GPU impact B2 (on) vs A2 (off)
      +2.2%, within drift: no measurable penalty on full-host CPU decode. Each 1017 server holds ~276 GiB private
      RAM plus ~463 GiB mapped; two concurrent servers caused the 15:57Z earlyoom kills.
      *(2026-10-23, workspace-f8: protocol defect; the served numbers above are unaffected.)* The llama-bench pair
      crosses protocols: `bench-B-sept-q4.json` rows say `"autokernel_hardened": true` with no `--autokernel-harden` in
      its argv, while `bench-B-1017.json` ran ordinary (llama-bench uninitialised `autokernel_harden`, V11-103). The
      tg128 -5.1% and pp512 -29.9% are therefore INVALID until re-measured on a V11-103 build, and the DS41-W8a /
      S5 premise needs that re-measure first. Disposition tracked in LBH-2, `autokernel-rebuild-program.md`.
      *(2026-10-23, llama-bench harden UB, 3c4ca599.)* Verdict: the "1017 vs Sept" llama-bench delta (tg128 -5.1%, pp512 -29.9%) is **INVALID**
      (Sept arm hardened, 1017 arm ordinary) and **permanently unrecoverable** (operator ruling 2026-10-23: the Sept Q4 GGUF was deleted
      2026-10-21 and will NOT be re-downloaded; closed INVALID, not "re-measure later"). The S5 / W8a premise is re-tested without the Sept model
      by DS41-W5d below (1017-only baseline + model-free MUL_MAT_ID microbench). Tasks below.
      - [ ] **DS41-W5d — 1017 baseline + MUL_MAT_ID premise microbench (operator choice "1017-only + microbench", 2026-10-23): (a) clean UNHARDENED absolute pp512/tg128 baseline of the 1017 (6 llama-bench processes, `-r 3`, with its 95% CI, no comparison arm) on the CH-28-fixed image `kernels/builds/cpu-20261023-141e4bcf5-lbh`; (b) model-free MUL_MAT_ID microbench at the 1017 pp512 expert shapes (gate/up 5120x2304, down 2304x5120, 384 experts, 6 used, MXFP4; N=512 tokens = 8 rows/expert): does the served MXFP4 CPU_REPACK path lose to the Q4_K iqk path by more than 3.0% (unit = per-round layer-time ratio, uncalibrated), i.e. is the DS41-W8a / AK seed S5 premise real, and what share of the pp512 wall could S5 recover.** Prepared (predeclared, sha-pinned, self-tested, NOT armed) at `/mnt/raid0/llm/tmp/ds41-1017-baseline-mmid-20261023` (`PREDECLARED.md`, `job.sh`, `analyze.py`, `ROW.md` = the 18-cell FILLERS row `ds41-w5d-baseline-mmid`, ~45 min typical / 90 bound, 739 GiB, whole host, block-timing-quiet). ARMED 2026-10-23 (no longer blocked; ch28 fold done): FILLERS row `ds41-w5d-baseline-mmid` is booked for 2026-10-24 ~10:00Z; the operator's DS41-1017 hold is lifted for this one task. Supersedes the earlier workspace-f8-filed wording of this ID (same intent: extend the c2 microbench to pp512 shapes, which has no 1017/pp512 baseline). (derived 2026-10-23 from the LBH-2 W5 note above; re-scoped by 3c4ca599 per the operator decision)
        - 2026-10-27 harvest (ds41-w5d-baseline-mmid, ended 2026-10-24T06:37Z rc 0 complete): predeclared sha `fd6a3ab8…`, `/mnt/raid0/llm/tmp/ds41-1017-baseline-mmid-20261023/out/RESULT.json`. (b) MXFP4 CPU_REPACK (served) vs Q4_K iqk MUL_MAT_ID layer-time ratio at N=512: gm 1.783 (95% CI 1.778-1.789), >1 in 6/6 rounds vs the 1.03 bar: **PREMISE_STANDS** (N=1024 1.785, N=4096 4.07; native MXFP4 arm 2.448x; S5 ceiling about 22.2% of the pp512 wall, MMID share about 50.6%; arm CV 0.15-0.18%). (a) absolute 1017 baseline: pp512 mean 103.55 t/s (CI 100.55-106.56, CV 2.8%), tg128 mean 15.22 t/s (CI 13.32-17.11, CV 11.87% > 4.0% cap): **INVALID_NOISY**, so no baseline is quotable. Classification: performance premise (microbench, uncalibrated ratio), baseline invalid. The (b) number is already quoted in W5e below. [belief: cc]
        - [ ] **DS41-W5d.1 — re-run part (a) only (6 llama-bench processes of the 1017, quiet whole host) to get a tg128 baseline under the 4.0% process-CV cap; the 10-24 run's tg128 values drifted 11.75 -> 16.65 t/s across processes (first process lowest), so check warm-up/page-cache residency before the re-run.** (filed 2026-10-27, harvest of ds41-w5d-baseline-mmid)
          - *(2026-10-31, READY preparation.)* `codex3-ds41-w5d1-r1-20261031` predeclares one warmup and six fixed fresh 1017 CPU processes, original strict pp512/tg128 process/within-process CV rules, 0–95 CPUs plus exclusive GPU quiet, 739 GiB, minimum 13,500s / window 14,400s. Actual 1017 full run remains unrun. Same-launcher public 0.8B native control rc0 in 5.161s, sampled 974,184,448 bytes; active STOP rc75 partial and drained. Static normal R13 assembly includes role, exclusive quiet and completion checker; it is not a real full grant. Existing prospective writer has native capture-start; strict reader/canary pending. [Evidence](../../artifacts/compute/codex3-ds41-w5d1-ready-20261031/SHA256SUMS). [no-belief: preparation only]
          - *(2026-11-02 qualification triage; no run.)* Existing row
            `codex3-ds41-w5d1-r1-20261031` is owned by `codex3`; do not duplicate it. Its
            `dryrun/.../FAIL-1.json` reports a 2026-11-01 preflight exit before a result; retained
            `full/linkage.txt` says `/workspace/repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
            was then missing. The path resolves in this checkout on 2026-11-02. This is a historical
            observation, not proof that a future keeper qualification will pass; the row owner and keeper
            retain their normal responsibilities. No benchmark or qualification was run in this triage.
          - Identity: model DeepSeek-V4.1-Flash-1017-MXFP4-experts (nine GGUF shards, first `DeepSeek-V4.1-Flash-1017-MXFP4-experts-00001-of-00009.gguf`; identity = size plus first and last 64 MiB SHA-256, captured before compute), quant_build MXFP4 experts with Q8_0 non-experts on `kernels/builds/cpu-20261023-141e4bcf5-lbh` (llama-bench binary 141e4bcf5, SHA-256 `f78b8ba80b76a215caca66dfd04119c56aa4ef864e0ea9978ef1b9234b5b0214`; GGML_IQK=1, OMP_PROC_BIND=spread, OMP_PLACES=cores, OMP_WAIT_POLICY=active, OMP_DYNAMIC=false), harness llama-bench `-t 48 -fa 1 -mmp 0 -p 512 -n 128 -r 3` under `numactl --interleave=all`, one full-protocol warmup then six fresh processes (predeclared `PREDECLARED.md`, source protocol SHA-256 `fd6a3ab8ad7e7007eeef7b062308257882724ddd19a9aeb953fff86b6cb1b835`), metric pp512 and tg128 tokens/s (higher is better) with process CV (lower is better), rule original strict validity: process CV <= 4% for each metric and at most one process per metric with within-process CV > 4%; the requested condition tg128 process CV <= 4% is reported separately, and no valid-baseline claim is made if strict validity fails, region cpus 0-95 whole host with exclusive GPU quiet (739 GiB admitted per process), est: provisional 14400 s (minimum 13500 s), pilot: bounded to one warmup plus six processes (7 x 1800 s plus 900 s reserve). Stop rule: stop-on-answer (the six process values and CVs are the answer); futility-only stop on a protocol mismatch or an interrupted unit (rc75 keeps partial work, the unit restarts in full), never on a performance result.
      - [ ] **DS41-W5e — annotate the live campaign inbox note `ak-ds41-1017-cpu-decode-20261021/store/inbox/30-ds41-1017-mxfp4-seeds-20261021.md`: its -29.9% pp512 premise for seed S5 is INVALID (cross-protocol, LBH-2 item 1).** The campaign store is the campaign owner's single-writer surface, so the owner writes the note; a wrap-up subagent does not. (derived 2026-10-23 from the LBH-2 W5 note above; filed by the workspace-f8 midday wrap-up)
        - *(2026-10-24, workspace-f8 vidya batch; box stays open, per this task's own rule.)* The annotation text is prepared: `/mnt/raid0/llm/tmp/f8-vb-batch-20261024/ds41-w5e/ANNOTATION-for-inbox-30.md` (sha256 `4a42eb55...`). It marks -29.9% INVALID and unrecoverable, and replaces it with the DS41-W5d result from 06:37Z today: (b) the MXFP4 CPU_REPACK MUL_MAT_ID takes 1.783x the Q4_K iqk per-layer time at the pp512 shapes (95% CI 1.778-1.789, PREMISE_STANDS, S5 ceiling about 22% of the pp512 wall); (a) the absolute baseline is INVALID_NOISY. The campaign `ak-ds41-1017-cpu-decode-20261021` has never launched, so no planner has read the note yet. Named event: the campaign owner appends it (or adds it as note `32-...`) before the first launch.
  - [ ] **DS41-W5a — NMSE spot checks for the MXFP4 expert path.** The CPU-only build has no second backend,
    so `test-backend-ops` has nothing to compare against. Use a served-shape MUL_MAT_ID MXFP4 case set (the
    `served_shape_cases.py` lane profile from the 1017 GGUF) against an f32-dequant reference, cap 5e-4.
    (derived 2026-10-21 from DS41-W5)
    - *(2026-10-21, weight half DONE, no server; research `73aab47cc`, `data/ds41-1017-w5-20261021/w5a/`.)*
      The 1017 experts are **natively MXFP4**. HF stores them as `I8` packed E2M1 with an `F8_E8M0` scale per 32.
      In the GGUF, the E2M1 codes and E8M0 scales are **bit-identical** to the source on 4/4 checked expert matrices,
      so NMSE = 0.0 by construction. Q8_0 non-experts vs their FP8 E4M3 source (32x32 E8M0 blocks) measure NMSE
      2.92e-5 to 2.99e-5 on 4 tensors. F16 tensors vs F32 source measure about 4e-8.
    - *(2026-10-21, kernel half: existing evidence VACUOUS.)* The AK served-shape calibration's MXFP4 NMSE = 0.0
      proves nothing about the served path: `test-backend-ops` allocates plain CPU buffers, so it never runs the
      `CPU_REPACK` `mxfp4_8x8_q8_0` GEMV that the 1017 server uses for every routed row, and both of its arms
      execute the same generic kernel. A real-weight harness is built (`w5a/mxfp4_repack_nmse.cpp`). It compares
      CPU_REPACK and plain-buffer MUL_MAT_ID against an f32 reference at n = 1 to 512, asserts that the weights
      were repacked, and runs no server. It is armed as step W5A of the DS41-W6.2 slot driver (starts >= 2026-10-22T23:30Z).
      Close this box when `w5a_kernel.jsonl` shows every case at or under 5e-4 with `repacked` true.
  - [ ] **DS41-W5b — raw-completion empty-EOS on article + question + `Answer:` prompts.** Both arms
    (Sept Q4 and 1017) emit EOS as the first token at 309-2041 prompt tokens. A question-first variant
    answers fine at 2030 tokens. Check whether this is a template/BOS effect (DS41-T3.3b) or model
    behaviour before using raw-completion prompts in any long-prompt gate. Rows:
    `data/ds41-1017-w5-20261021/raw/coh-1017-len.rows.jsonl`. (derived 2026-10-21 from DS41-W5)
    - *(2026-10-21, static findings; research `73aab47cc`, `data/ds41-1017-w5-20261021/w5b/`.)*
      - Ruled out: tokenization, double BOS, the chat template and the harness. llama.cpp ids equal HF
        `tokenizer.json` (1017) on all 10 W5 prompts, there is a single BOS, `/completion` applies no template,
        and `coherence.py` is plain greedy with no stop strings.
      - The only token-level difference between failing and passing prompts: every failing prompt ends with the
        merged token `?Ċ` before `Answer:`, while `q40`/`p220` end `.Ċ`/`.ĊĊ`. The failing prompts are also
        wikitext-formatted and cut mid-word.
      - `qfirst9000` passing does not clear the port: its answer is inside the last ~128 tokens.
      - Decisive run armed: step W5B of the slot driver. One target-only server runs 20 probes with `n_probs`:
        suffix, content and length-ladder variants, EOS-banned controls and a chat-rendered arm. The
        reading table is in `w5b/README.md`.
- [ ] **DS41-W-64** DS41-W5b - **Run the DS41-1017 target-only baseline (24 A/A pairs, then champion vs candidate C) on the AK loop's `matched_process_v2` instrument.** Armed 2026-10-21: `/mnt/raid0/llm/tmp/ds41-1017-baseline-20261021/chained_launch.sh` (starts itself at 2026-10-22T06:30Z, then blocks on the region lock and takes q0-q3 plus gpu-quiet exclusive in one claim, runs a 9-shard page-cache warm-up, `calibrate` 24 pairs, `compare` 5 pairs; refuses unless `APPROVED` matches `gate_1017.py` and `PREDECLARED.md` and `SMOKE_OK` is newer than `APPROVED`). Recipe `ds41-1017-mxfp4-cpu-t48-targetonly` (template_hash `65f1c793...`, request digest `e50732d9...`, split-model digest `ba9f129c...`), predeclared counts N_AA=24 / N_CMP=5, effect = median(C)/median(champion)-1 judged against the instrument's floor. Done when `RUN_RECORD.json` exists with the floor file path (first DS41-1017 process-level floor, not comparable to the Sept 3.412%/4.533%) and the compare row. Retirement independence checked 2026-10-21: a guarded dry-run (stat/open/listdir/scandir/access/readlink/subprocess patched to raise, plus an audit hook) of `gate_1017.py --dry-run` and `calibrate` plan shows ZERO touches of the Sept Q4 or the DSpark drafter, so deleting them does not affect the run. (filed 2026-10-21) — *(2026-10-22: the floor half is done, see DS41-W5b-floor; the compare half is DEFERRED, see DS41-W5b-compare; operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done.)*
  - 2026-10-21 smoke gate PASS (`SMOKE_OK` 12:37Z): champion `dd3d9721c` and candidate `f0c96dc1f` both load and serve the 1017 split GGUF with the exact recipe argv/env/port; frozen request x2 deterministic with 256 tokens; the two builds are token-identical; load 95-105 s; 16.8-17.2 tok/s (single run, no claim beyond load/coherence/determinism); text coherent. First sight of 1017 target-only decode speed on these builds; not a baseline.
  - 2026-10-21 (c2-regate) **candidate switched C -> C2** (`c-plus-nemotron-bolt-20261021` @ `49550eda5`, approved by main): arm now `chained_launch_c2.sh`, patched `gate_1017.py`/`PREDECLARED.md` re-approved; evidence `/mnt/raid0/llm/tmp/c2-regate-20261021/SMOKE_C2.json` (C2 loads 1017 via mmap, 2x256 tokens deterministic, coherent, 256/256 identical to the champion in the SAME config).
  - 2026-10-21 **LESSON: DS41-1017 greedy output depends on the thread count (and load mode).** The same champion build at `-t 40` mmap vs `-t 48 --no-mmap` diverged from token 10 (244/256 tokens differ); C2 vs champion at identical `-t 40` mmap config was 256/256 identical. Gates and smokes must compare only same-config arms (same `-t`, same load mode, same cpuset); never compare tokens across configs, and never read a cross-config mismatch as a build regression without the same-config control. Source: `/mnt/raid0/llm/tmp/c2-regate-20261021/SMOKE_C2.json` + `SMOKE_CTL_champion.json`.
  - [ ] **DS41-W5b-compare — champion `dd3d9721c` vs candidate C2 `49550eda5` (5 alternating pairs = 10 launches) and `RUN_RECORD.json`.** RUNNING at 08:41Z (launch 2 of 10 recorded; started 08:36Z in `chained_launch_c2.sh`, `cmp/launches-compare.jsonl`); judge the effect against the 2.862% floor, tag every compare launch against `HOST_ACTIVITY_DISCLOSURES.md`, flag any >3xMAD outlier. Done when `RUN_RECORD.json` exists with the compare row; then DS41-W5b, CH-20.1 (i) and VB-DS41-1017-BASELINE-WIRE can be settled. (filed 2026-10-22) — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; stage-3 stopped the compare and its server at ~08:5xZ, ~739 GiB freed; no compare row exists). Not done; reopen when AK kernel work has landed.
- [ ] **DS41-W-48** DS41-W7 — **Cut over and retire the Sept artifacts.**
  - Update `epyc-inference-research/scripts/lib/deepseek_v41_flash_recipe.py`. The trunk is now a
    9-shard split, so `TRUNK_GGUF` becomes shard 1 plus a shard/sha256 list, following the
    `qwen38_flash_next_recipe.py` `TRUNK_SHARDS` precedent. `assert_artifacts_exist` currently assumes
    a single file. Also update `TRUNK_GGUF_VERSION` and `DRAFT_GGUF`.
  - Do not land the recipe before the shards are complete: every live DS41 launcher asserts the
    pinned artifacts.
  - Then delete the Sept Q4 (approved in W2) via `guarded_rm.sh --bypass-guard` after
    `assert_not_mapped.sh` passes, and record its graveyard row.
- [ ] **DS41-W-49** DS41-W8 — **Re-point AutoKernel at the MXFP4 expert path.** The DS41 keeps (+7.11% serving;
  keeps 3 and 4 target the Q4_K X4_T kernel) do not apply to MXFP4 experts. After W5, re-anchor the
  DS41 AK campaign on the 1017 MXFP4 artifact and seed the AVX2 `mxfp4_8x8_q8_0` repack GEMV/GEMM as
  the target surface (AK decides knobs; low-bit perf is AK's job).
  - *(2026-10-21, note; W8 stays open.)* MXFP4 served-shape oracle (research `3cf5e5b0f`), calibrated at anchor
    `06b169e27` with 360 + 8 routed cases; 2 IQ3_XXS cases held anchor-relative (operator).
    `--require-serving-floor` (`577f50d44`) and `--serving-calibration-only` (`c5997024e`). New campaign
    `ak-ds41-1017-cpu-decode-20261021`; the old campaign `ak-ds41-cpu-decode-20260923` is SUPERSEDED (operator).
    The floor is booked for 2026-10-22 18:00–22:00Z (launcher PID 4188290). *(Superseded: the operator cancelled that booking 2026-10-21 21:2xZ, launcher stopped, in favour of one calibration post-C2-CAS + W5.1a; on 2026-10-22 that became DS41-W5.1a-floor, now deferred until the operator launches AK on a changed anchor.)*
  - *(2026-10-21, seeds; W8 stays open until the loop has run on them.)* Two operator-inbox notes were seeded into the
    new store (the inbox is re-read on every iteration by `controller/inbox.read_inbox`; the same channel as old
    notes 10–74): `/mnt/raid0/llm/autokernel/campaigns/ak-ds41-1017-cpu-decode-20261021/store/inbox/30-ds41-1017-mxfp4-seeds-20261021.md`
    (sha256 `40d5eebe…`) and `…/31-ds41-1017-carried-lessons-20261021.md` (sha256 `88d0ab29…`).
    - Source finding: MXFP4 is in neither the iqk repack-diversion list (`repack.cpp:4547`) nor
      `iqk_typeA_supported`, so the experts run CPU_REPACK `mxfp4_8x8_q8_0`. Its `forward_mul_mat_id` calls one
      `gemv` per routed row (never `gemm`), quantizes src1 on 1–6 threads, and builds the row map on thread 0
      alone. None of the champion's MMID keeps reach that path.
    - Seeds S1–S4 target the N=1 decode the target measures:
      - S1 `akm-ds41-1017-mxfp4-mmid-flat-activation-quant`, a port of the champion's `4348de400`;
      - S2 `akm-ds41-1017-mxfp4-gemv-weight-prefetch`;
      - S3 `akm-ds41-1017-mxfp4-gemv-zmm-two-groups`;
      - S4 `akm-ds41-1017-mxfp4-gemv-vector-e8m0-scale`.
    - S5 `akm-ds41-1017-mxfp4-mmid-gemm-tiles` (premise: the repacked MXFP4 MMID prefill GEMM is slower than iqk Q4_K; the −29.9% pp512 once quoted
      for it, research `da71fa603`, is INVALID and unrecoverable, see DS41-W5) is record-only until the premise is tested by DS41-W5d (microbench at the
      pp512 shapes). This target (`-np 1`, no drafter, cached 45-token prompt) cannot see prefill.
    - Memory (276 GiB repack copy) is not an AK objective. The `capacity` dimension is only a guard.

### T — Gates (translated from INF-69 T0-T4 / T0-SPEC / T15)
  - [ ] **DS41-W8a — give the DS41-1017 AK target a prefill surface.** The campaign target runs `-np 1`, no drafter, one cached 45-token prompt, so it cannot see prefill; seed S5 (`akm-ds41-1017-mxfp4-mmid-gemm-tiles`; premise: the repacked MXFP4 MMID prefill GEMM is slower than iqk Q4_K) stays record-only (*2026-10-23: the -29.9% pp512 once quoted for it is INVALID and unrecoverable, operator ruling, no Sept re-download, see DS41-W5/W5c; the premise is now tested by DS41-W5d, microbench at the 1017 pp512 shapes. Gate this item on the W5d verdict `PREMISE_STANDS` with an S5 ceiling above tolerance*) until the target adds `--keep-dimensions prefill_at_depth` with a `--longctx-surface` (or the W6 drafter's verify shapes). Needs its own floor (new recipe). (filed 2026-10-21 from the AK-seeding report) — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; FILLERS row `ds41-1017-w8a-longctx-floor` CANCELLED). Not done; reopen when AK kernel work has landed.
    - *(2026-10-21, note; W8a stays open.)* Traced on research `c036eaa40` (autokernel code = `c5997024e`).
      **W8a does not invalidate the 2026-10-22 decode floor.** The decode floor path is built only from the
      launch template, the anchor execution digest and the frozen decode requests (`run.py` 1113-1127, 1615-1636,
      3302-3311). `longctx.derive_launch` builds a SEPARATE recipe, `ds41-1017-cpu-t48-nospec-lc32k-2e0d3fb7`
      (hash `7959844b...`, `-c 35840`). That recipe has its own slot and its own 24-pair floor under
      `store/longctx/<target>/` (`longctx.py` 256-286, 669-784). `serial_run` classes both flags as keep policy
      (`serial_run.py` 331-361). A dry-run with both flags added differs from the armed one only by the two
      flags (same target revision, recipe `a22332136f30`, floor dir). **Gap:** `--serving-calibration-only`
      never calibrates the longctx surface, because `ensure_slot`/`ensure_floor` run only inside a keep A/B. So
      adding the flags to tomorrow's launcher would add nothing. Decision: (a) keep tomorrow's run as armed.
      Prepared:
      - spec `inputs/ds41-1017-longctx-32k.longctx.json` (digest `2e0d3fb7`; depth 32768, tail 2048,
        wikitext2, tokenizer round-trip checked);
      - args, dry-runs and a 16-line research patch `w8a-longctx-calibration-only.patch` that calibrates the
        surface in the calibration-only exit (test files pass), all in `/mnt/raid0/llm/tmp/ds41-1017-w8a-20261021/`;
      - FILLERS row `ds41-1017-w8a-longctx-floor` (block-timing-quiet, ~2.5-4.5 h, ready n).

      Next: land the patch on research main, then book the block after the decode floor exists.
  - [ ] **DS41-W8b — in-place / mmap-friendly MXFP4 CPU repack (non-AK engineering).** The repack copies all experts into ~276 GiB of anonymous RAM per server (INC-20261021-earlyoom-session-kills); `block_mxfp4` and `block_mxfp4x8` are both 17 B per 32 weights, so the repack only reorders bytes and could run in place. AK's `capacity` dimension is a pass/fail guard, so a memory-only win can never be kept by AK. First verify the RssFile figure with `smaps_rollup` (the target runs `--no-mmap`). Experimental branch only; a fold is a champion-owner decision. (filed 2026-10-21)
    - 2026-12-02 (Session S2 `antigravity-cpu-bw` E22 `smaps_rollup` & Wave 7B ABBA on `nodes23-48t`, `230d7fceb`, `repos/epyc-inference-research/data/c26-campaign-20261130/{S2-POST1129-DS41-W8B-SMAPS-48T-NODES23.json,S2-DS41-WAVE7B-ABBA-48T-NODES23.json}`): Verified via `/proc/<pid>/smaps_rollup` + `numa_maps` that `GGML_IQK=1 GGML_IQK_MXFP4=1` with `-mmp 1` (`--interleave=all`, `OMP_PROC_BIND=close`, 48T) eliminates the 276 GiB anonymous repack (`Rss 467.6 GiB` = `467.2 GiB` file-backed `Private_Clean`, **only `0.4 GiB` `Anonymous`**, balanced across `N0..N3`: `30.5M/30.7M/28.1M/33.1M` pages) while beating `-mmp 0` (`320.8 GiB Anon`, `11.95 t/s`) by **`+39.3%`** (`pp512 207.06 / tg64 16.65 t/s`). Paired Wave 7B ABBA vs sealed `339922d77` (`-mmp 1`, `GGML_IQK_MXFP4=1`): `d0 pp512 +8.73%` (`195.12 -> 212.16 t/s`, vectorized AVX-512 `MXFP4->Q8_0_R16U`), `d8k f16 tg +2.24%` (`15.47 -> 15.82 t/s`), `d8k q8_0 pp +7.59%` (`105.30 -> 113.29`) / `tg +8.79%` (`13.90 -> 15.13 t/s`, `mqa512_q8_0`); at `d32k`, `q8_0` KV (`15.13 t/s`, wall `317.2s`) matches `f16` KV (`15.23 t/s`, wall `755.7s`) at **`2.38x` faster total wall time** (`0.5 GiB` Anon). Box stays `[ ]` OPEN pending fold/promotion decision.
    - 2026-12-02 (Session S2 `antigravity-cpu-bw` Wave 8+9 `MXFP4` 1-row stream fix + Two-Segment Zero-Concat `mqa512` on `nodes23-48t`, `54977f209`, `repos/epyc-inference-research/data/c26-campaign-20261130/S2-WAVE9-DS41-48T-NODES23.json`): Paired ABBA vs sealed `339922d77` (`-mmp 1`, `GGML_IQK_MXFP4=1`, `--interleave=all`, 48T): `d0` `GGML_IQK_MXFP4_NY1_ROWS=1` (eliminates 384/768-stream DRAM thrash) hit **`pp512 209.77 (+5.69%)`** and **`tg64 17.08 t/s (+3.17%, peak 17.14)`** (beating 4-row `16.60` and 2-row `16.47`); `d8k f16 KV` with `LLAMA_DSV41_ZERO_CONCAT=1` hit **`pp 71.09 (+2.79%) / tg 16.26 (+5.26%)`** (`+2.3% pp` & `+1.28% tg` over `ZERO_CONCAT=0`); `d8k q8_0 KV` hit **`pp 115.25 (+8.78%) / tg 15.76 (+12.55%)`**. Box stays `[ ]` OPEN pending fold/promotion decision.
    - 2026-12-02 (Session S2 `antigravity-cpu-bw` Wave 11 DS41 1-row ZMM Q8_0 + parallel `comp_k` cast + 512-bit ZMM `mqa512` Q8_0 + `C27-r7-cpu` store `080508230`, `epyc-inference-research` `ace180702`, `repos/epyc-inference-research/data/c26-campaign-20261130/S2-WAVE11-DS41-48T-NODES23.json`): Paired ABBA vs sealed `339922d77` (`-mmp 1`, `GGML_IQK_MXFP4=1`, `--interleave=all`, 48T, 501.6 GB auto-evicted): `d0` `1row` ZMM `Q8_0` (`211.03 / 16.45`, `+3.03%`) + `ROUTER_BF16=1` + `HC_FUSE V2.2` hit **`tg64 16.79 t/s (+5.13%, peak 16.85)`**; `d8k f16 KV` hit **`70.56 (+1.49%) / 15.88 (+5.96%)`**; **`d8k q8_0 KV` hit `115.54 (+8.15%) / 15.87 t/s (+16.18%, peak 15.94)` — achieving full decode parity with `f16 KV` (`15.87` vs `15.88`) at `+63.7%` faster prefill & half KV RAM!** `d32k q8_0 KV` hit **`15.43 t/s`** (`+1.96%` vs Wave 7B `15.13`). Sealed into `/mnt/raid0/llm/kernels/builds/cpu-20261202-080508230-c27r7-cpu/`. Box stays `[ ]` OPEN pending unified fold/promotion decision.
- [ ] **DS41-W-50** DS41-T2 — Sparse-attention disposition: dense-mask vs sparse gather, and a top-k /
  candidate-block cap semantics probe **before** any quality run (findings 1-2). Correctness
  findings also update INF-31.
- [x] **DS41-W-51** DS41-T3a — **Prompt-rendering parity is available today**: `encoding/encoding.py` is a
  pure-stdlib renderer with 5 byte-exact goldens, and `tokenizer_config.json` has **no
  chat_template**, so `encoding.py` is the only normative prompt spec — any llama.cpp template is a
  fresh re-derivation. DSML tool tags are space-prefixed (`" calls"`, `" invoke"`, `" parameter"`),
  which is the V4->V4.1 delta. Gaps: the goldens cover 5 of ~10 paths, 4 of 5 end in EOS, and
  double-BOS against llama.cpp's own BOS handling is unverified. **The official harness is NOT a
  usable parity instrument**: it is a TypeScript agent framework speaking the Anthropic Messages
  protocol, needing Docker and external DeepSWE task images; llama-server's OpenAI endpoint cannot
  serve it without a provider-adapter patch. ✅ 2026-12-01 DONE (`epyc-inference-research` `426d25844`, `repos/epyc-inference-research/tests/test_ds41_t3a_prompt_rendering_parity.py`, `repos/epyc-inference-research/docs/reports/ds41-t3a-prompt-rendering-parity-20261201.md`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W51-T3A-PROMPT-PARITY.json`): `27/27` new parity tests + `50/50` upstream `test_encoding.py` + `0` ruff; confirmed `C27-r3` `dc7f6eb49` double-BOS `[0,0,...]` on `/completion` (`add_bos_token=True` in MXFP4 GGUF vs `false` in `tokenizer_config.json`), unspaced vs spaced DSML gap in `common/chat.cpp`, and `token_type=1` BPE fragmentation of `<｜User｜>`.
  - 2026-12-01 (Checkpoint #45 CLOSED — `epyc-inference-research` `426d25844`, `repos/epyc-inference-research/docs/reports/ds41-t3a-prompt-rendering-parity-20261201.md`, `repos/epyc-inference-research/data/c26-campaign-20261130/DS41-W51-T3A-PROMPT-PARITY.json`): Landed `tests/test_ds41_t3a_prompt_rendering_parity.py` (`27/27` PASS, `0` ruff) alongside `50/50` upstream `encoding/test_encoding.py` PASS (`GAPS_CONFIRMED_TESTS_PASS`, zero inference/servers launched). Verified `C27-r3` `dc7f6eb49` emits double-BOS `[0, 0, ...]` (`15` vs `14` tokens) on raw `/completion` & `llama-tokenize` (`add_bos_token=True` in MXFP4 GGUF & official DSpark vs `false` in `tokenizer_config.json`; Jinja `/v1/chat/completions` strips via `common/chat.cpp:947-950`), `common/chat.cpp` `deepseek_v3_2` lacks V4.1 spaced DSML tags, and `role_token_type=1` fragments `<｜User｜>` in trunk MXFP4 GGUF.
- [ ] **DS41-W-52** DS41-T3 — **Reference parity**: logits/top-k tokens vs the official `inference/` reference
  on a manageable fixture (the FP8 reference cannot run full-size on this host; use a layer-
  truncated or per-op comparison), plus the V4 quality-gate runner/comparator
  (`epyc-inference-research/scripts/benchmark/v4_quality_gate_{runner,compare}.py`). Run the
  `deepseek-harness` evaluation path (`evaluation/dsh-minimal.patch`) as the model-native task
  harness. Separate quantization drift (Q4_K experts vs FP4/FP8 source) from port defects.
  - *2026-09-23 (intake-1508):* before any KLD/divergence claim, audit whether the reference is a dequantized upcast of
    the FP8/FP4-native release (a 'BF16' release can sit on the FP8 grid, as shown for GLM-5.3-Flash) and name it
    `dequantized_from_quant` in the claim.
- [ ] **DS41-W-53** DS41-T4 — **MTP exact rollback/replay**: forced rejection at every draft position; all
  accepted, none accepted, repeated cycles; rollback continuation vs replay of the accepted
  prefix; full vs chunked prefill; state save/restore; both KV-shared and index-shared layers.
- [ ] **DS41-W-54** DS41-T5 — **Full-model trajectory gates**: plain vs MTP exact parity over the
  multi-prompt set (GLM precedent was 31 pairs), with real draft rejection witnessed. Measure
  depths 1/2/3 separately; depth parity does not generalize.
- DS41-T6 (first llama-bench baseline) and T6c (placement-sampler fix, with its superseded original box) are done; detail in the completed sibling.
- [ ] **DS41-W-55** DS41-T6b — repeat at claim grade once the operating point is fixed: unit=launch, n>=3, the
  noise floor with its unit, and a serving-shaped run (`llama-server`, np sweep) — llama-bench
  tg128 must never be quoted as a serving rate.
- [ ] **DS41-W-56** DS41-T6 — Throughput baseline at the canonical CPU recipe (interleave, no-mmap, t48/t64,
  r5), plain vs native MTP, prefill and decode separated. Observation-grade first.
  - *(2026-10-21 note, wrap-up 3c4ca599-c; box stays open.)* The 1017 MXFP4 target-only baseline (A/A floor N=24 plus champion `dd3d9721c` vs candidate C `f0c96dc1f`, N=5; recipe `ds41-1017-mxfp4-cpu-t48-targetonly`) is built and ARMED, not run: launcher `/mnt/raid0/llm/tmp/ds41-1017-baseline-20261021/chained_launch.sh` (PID 1676247, started 2026-10-21 10:33:58Z, still alive at 11:39Z) sleeps to the 2026-10-22 06:30Z slot, is gated on a fresh `SMOKE_OK`, and then runs under `region-lock run --cpu-list 0-95 --role bench --gpu-quiet exclusive`. It dies on host reboot and nothing re-arms it. The belief-kernel write side is `VB-DS41-1017-BASELINE-WIRE` in `vidya-belief-substrate-program.md`. The smoke test finished 12:37:35Z with `all_ok` true and champion and candidate token-identical (`SMOKE_OK` written), so the gate is open; no baseline result exists yet.
- [ ] **DS41-W-57** DS41-T7 — GPU (MI210) path. The 483 GiB model cannot be VRAM-resident, so scope what can
  (hybrid offload of attention/shared/MTP) and measure it with proven residency.
- [ ] **DS41-W-58** DS41-T8 — **Performance admission vs champion** (**acceleration-path caveat**: if the
  experts land as MXFP4, they are served by CPU_REPACK's AVX2 `mxfp4_8x8_q8_0` GEMM and **not** by
  iqk — `iqk_typeA_supported` excludes MXFP4/NVFP4 — so a comparison against a Q4_K MoE baseline
  compares two different acceleration paths, and the INF-70 iqk work the rest of the fleet relies
  on does not apply. NVFP4 cannot even be produced here: `llama-quant.cpp` throws on that ftype.): run the cross-model CPU and HIP
  regression on the full candidate before any champion fold. GLM's core passed its own gates but
  held a −25.71% Flash-Next CPU signal. AutoKernel gets a pointer only after this passes (see D).
- [ ] **DS41-W-59** DS41-T9 — Role/quality fit per the standard suites; GO / WAIT / KILL disposition with the
  disk-retention decision (~483 GiB in the novel-under-test keep bucket until this verdict).

### D — Downstream
- [ ] **DS41-W-60** DS41-D1 — AutoKernel source handoff (`docs/reference/models/deepseek41-autokernel-handoff.md`)
  on the GLM-5.3 template: exact branch/commit, build and launch recipe, mandatory MTP gates, and
  the objective (MTP-on output tok/s under exact trajectories).

## Research intake 2026-10-20 — DeepInfer (research intake entries 2116–2142, see research/intake_index.yaml)
- [ ] **DS41-CED.1 — CED-aware prefill spike on the experimental DS41 port (intake-2117#record, intake-2116#record, intake-2125#record).** Behind a default-off flag in deepseek41.cpp, after layer 19 keep only a tail of prompt rows for decoder layers 20-39 while layer 20's KV-source path (compressor, index K, shared plane) still runs on every row: arm (a) EXACT tail = last 20x128+128 = 2688 rows (decoder SWA receptive field, YOCO-exact for the compressed plane), arm (b) vendor bounded replay = last KEEP in {134, 140} rows (approximate). Report per arm: last-row logit max-abs/KL vs full prefill (arm (a) must sit inside the f32 reduction-order floor measured by an A/A full-prefill pair; if not, the exactness premise is falsified and the non-tail-local decoder state is named), decode-continuation greedy identity for 128 tokens, and prefill t/s at 8K/32K/128K next to the layer-count bound 0.5*(1 - tail/N). Correctness first (build-role claim, region-lock 0-95), timing only in a CPU window; production v10 untouched; arm (b) never becomes a default without DS41-CED.2.
  - *(2026-10-23 15:12Z, f8.)* Deliberately NOT dispatched. Its consumer run KPF-28 (`kpf-28-ds41-ckpt`) is held by the operator's DS41-1017 ruling (2026-10-22: only the DS41 noise floor runs until the AK kernel work). The FILLERS blocker now names that hold. Re-open both when it lifts.
- [ ] **DS41-CED.2 — Quality gate for the approximate decoder bounded replay before any default (intake-2117#record, intake-2127#record, intake-2128#record).** Frozen prompt manifest with sha256; incumbent = full prefill on the same binary; arms = replay tail k in {134, 256, 512, 2688(exact)}. Measure: teacher-forced KL and top-1 agreement on the final 256 tokens and at cache-resume offsets; passkey/NIAH at 2K/8K/16K/32K; RULER variable tracing and multi-hop QA at the same lengths (stacked-SWA collapse case); short-context parity (HellaSwag/WinoGrande/ARC subsets) with paired-bootstrap CI; the coherence gate at production prompt length. Holdout = a second prompt manifest drawn after the k is chosen; count every invalid/timeout. Predeclared rule: the smallest k whose every long-context metric is within the full-prefill A/A noise floor becomes the candidate default; if none below 2688 passes, ship arm (a) only and record the negative.
- [ ] **DS41-W5.1 — Port fidelity vs the 1017 reference code deltas (intake-2121#record).** The 1017 inference/model.py quantize-dequantizes the attention output to FP8 (block 32, ue8m0) before wo_a in the main and DSpark attention (L787, L1073) and always publishes shared index_k (L548); our wo_a call site (deepseek41.cpp:1221 @ dd3d9721c) has no round trip. (1) read-only: confirm the index-key owner path matches L548 when no compression group completes; (2) per-op fixture: NMSE of the layer output with vs without the round trip; add a flag-gated emulation only if NMSE exceeds the Q8_0 activation noise. Correctness class (shard + build-role claim), no quiet host.
  - *(2026-10-21, part 1, static read; source `/mnt/raid0/llm/tmp/ds41-w51-20261021/REPORT.md`.)* For the
    1017 config, the index-key owner path matches reference L548. KV sources are layers 2/8/14/20, and
    index-source layers 24-36 all resolve to owner 20. The port stops walking back at a ratio change and the
    reference does not; this config cannot reach that case.
  - *(2026-10-21, part 2, same report.)* On a synthetic fixture, the FP8 e4m3/ue8m0/32 round trip before
    wo_a gives NMSE ~7e-4, against Q8_0 noise of 2.9e-5 to 1.25e-4 (6-25x). That exceeds the gate, so an
    emulation is recommended.
  - [ ] **DS41-W5.1a — flag-gated FP8 (e4m3, ue8m0, block 32) QDQ of the attention output before wo_a (main + DSpark, deepseek41.cpp ~1221), default off, then a real-model ppl/NMSE A/B on the 1017 build.** (derived 2026-10-21 from /mnt/raid0/llm/tmp/ds41-w51-20261021/REPORT.md) — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; FILLERS rows `ds41-qdq-build-test` and `ds41-w51a-ab` CANCELLED; the build-test launcher the operator armed 08:43Z was stopped at the operator's choice, killed and verified dead). Not done; reopen when AK kernel work has landed.
    - *(2026-10-21 note, workspace-58 subagent; code only, not built or run.)* Flag and op are on llama.cpp branch `experimental/ds41-qdq-flag-20261021` (from champion dd3d9721c; worktree `/mnt/raid0/llm/worktrees/llama-ds41-qdq-flag-20261021`, pushed to `fork`).
      `ac496d6f3` adds `src/llama-qdq.{h,cpp}`: `llama_build_qdq`, built on ggml_map_custom1 and CPU only. Its
      scale and rounding rules are copied bit for bit from kernel.py act_quant/fp4_quant (inplace). The same
      commit adds `tests/test-dsv41-qdq.cpp`, which checks against an independent enumerated-code oracle. `c17db6af9`
      wires `LLAMA_DSV41_QDQ=wo_a` before wo_a in the main attention (deepseek41.cpp) and the DSpark attention
      (dflash-dspark41.cpp). With the flag off, no node is added. Known residual delta: the reference input is bf16, ours is f32.
      Queued in FILLERS.md: `ds41-qdq-build-test` (build plus tests, not DS41-class), then `ds41-w51a-ab`
      (DS41-class). That runs three arms on the W5 ppl recipe: off, champion vs off (KLD must be 0), and wo_a
      (PPL plus KLD vs off). Scripts and results are in `/mnt/raid0/llm/tmp/ds41-qdq-20261021/`.
    - *(2026-10-22, note, workspace-58; scheduling only.)* W5.1a is now scheduled: evening chain v7 (`/mnt/raid0/llm/tmp/compute-flags/grant-chain-20261022-evening-v7.sh`, RAM-admitted) runs `ds41-qdq-build-test` and then `ds41-w51a-ab` first tonight. Both launchers were prepared on 10-21 but never armed; arming them needs the operator (the session permission classifier refused it).
  - [ ] **DS41-W5.1a-floor — post-CAS DS41-1017 AK floor.** FILLERS row `ds41-1017-ak-floor-postcas`, trigger: C2 CAS landed AND W5.1a decided. The morning 1017 floor is registered by f8 as decision-grade (pre-W5.1a epoch); this floor re-measures after W5.1a so AK keeps are compared in the right epoch. Owner: workspace-58. The 2.862% floor is valid only for `dd3d9721c` (pre-W5.1a epoch); this is the separate post-C2-CAS, post-W5.1a recalibration on the new anchor. (operator guarantee via f8, 2026-10-22) — **DEFERRED 2026-10-22 until the operator launches AK on a changed anchor** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; FILLERS row `ds41-1017-ak-floor-postcas` CANCELLED). Not done.
- [ ] **DS41-T3.2 — KV fake-quant attribution for reference parity (intake-2117#record, intake-2116#record).** The official reference round-trips window KV (FP8 ue8m0/32), main compressed KV (FP4 E2M1 + E4M3 per 16) and indexer K/Q (FP4 E8M0/32) before caching (model.py L546/L552/L707/L760/L1042); the port stores at the llama.cpp KV type with no QDQ. (1) On a layer-truncated fixture run the reference with its QDQ on and off to size its own sensitivity; (2) add an opt-in QDQ graph op on the experimental port; (3) re-run the DS41-T3 logit comparison with it on and label the claim kv_fakequant_matched. Never read a T3 divergence as a port defect before (1)-(3). Correctness class. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; FILLERS row `ds41-t32-kvfq` CANCELLED). Not done; reopen when AK kernel work has landed.
  - *(2026-10-21 note, workspace-58 subagent; code only, not built or run.)* Step (2) is written: `ac496d6f3` (the op, modes
    FP8 e4m3 ue8m0/32, FP4 e2m1 ue8m0/32 and FP4 e2m1 + e4m3/16, with `test-dsv41-qdq`) and `156b3ea94` (the sites).
    The sites are opt-in through `LLAMA_DSV41_QDQ`: kv_win (main window KV, plus the DSpark ring and block KV), kv_comp, idx_k, idx_q, and the alias kv for all four. Each sits before the Hadamard K rotation; with the flag off, no node is added. Branch: llama.cpp branch `experimental/ds41-qdq-flag-20261021` (from champion dd3d9721c; worktree `/mnt/raid0/llm/worktrees/llama-ds41-qdq-flag-20261021`, pushed to `fork`).
    Step (1) fixture finding: **no layer-truncated reference fixture exists on this host.** Three things are missing:
    (a) The 1017 weights. None of its safetensors are on disk: `/mnt/raid0/llm/tmp/dive-deepinfer-1017/` holds code and
    `model.safetensors.index.json` only, and the three local Sept MTP shards (44-46) do not help. A fixture up to layer 3 (SWA,
    engram, first KV and index source) needs 1017 shards 00002 (embed), 00003-00006 (L0-L3), 00047 (L1 engram) and
    00043 (head and norm). The indexer-reuse layers 24-36 need most of the model. The alternative is to dequantize from the 1017
    GGUF; the claim is then `dequantized_from_quant`.
    (b) A tilelang-free CPU shim of inference/kernel.py. `lib/qdq_size.py` already notes it is absent;
    `llama_qdq_ref` is a C reference of the act-quant part only.
    (c) The DS41-T3 comparison harness itself (not written), plus a matching truncated port run.
    Step (3), port side, is queued as `ds41-t32-kvfq` (DS41-class, after the build). Arms: off, kv, kv_win, kv_comp and idx, each as KLD vs off at ctx 2048 (at 512 the indexer's top-512 selects every row). Label: kv_fakequant_port_sensitivity, not kv_fakequant_matched. Results: `/mnt/raid0/llm/tmp/ds41-qdq-20261021/t32-kvfq/`.
  - [ ] **DS41-T3.2a — build the reference side of the T3.2 step (1) fixture.** Missing (2026-10-21 tooling report): (i) 1017 reference weights for a layer-truncated fixture — HF safetensors shards 00002 (embed), 00003–00006 (layers 0–3), 00043 (head/norm), 00047 (layer-1 engram); or dequantize from the 1017 GGUF and label the claim `dequantized_from_quant`; the indexer-reuse layers 24–36 need most of the model; (ii) a CPU (no tilelang) port of `inference/kernel.py`; (iii) the DS41-T3 comparison harness + a matching truncated port run. Until then the port-side runner (`ds41-t32-kvfq`, QDQ branch `experimental/ds41-qdq-flag-20261021` @ `156b3ea94`) reports `kv_fakequant_port_sensitivity` only. (filed 2026-10-21)
- [ ] **DS41-B3.1 — Make the Engram gate exact at dot == +0.0 (intake-2124#record).** Replace ggml_sgn(dot) in the deepseek41.cpp engram gate with a +1-at-zero sign (copysign semantics of inference/model.py and the trained kernel); pure graph change, no new op. Done when a zero-key row's gate equals the reference value and decode logits are bit-identical elsewhere on the T1 smoke.
  - *(2026-10-20.)* Implemented as `sgn = 1 - 2*step(-dot)` on `experimental/intake-fixes-20261020` @ abcd831fb, queued for tests: exact at +0.0; at -0.0 it still yields +1 where torch copysign yields -1 — decide whether that case matters before closing.
  - *(2026-10-21.)* `test-dsv41-engram-gate` pass=14 fail=0 (graph-level, small tensors: exact at +0.0, bit-identical elsewhere) on `experimental/intake-fixes-20261020` @ 6b8291de5.
- [ ] **DS41-T3.3 — Token-id parity of the DS41 serving path against two official renderers (intake-2118#record, intake-2121#record).** Oracles: the 1017 encoding/encoding.py (it differs from the September copy: tool-result-only user turns no longer start a turn) and deepseek-recipe @ 935817c. Render the 5 goldens plus tool, thinking, effort, mid-system and reasoning-retention cases (the second reader found the recipe drops reasoning for non-prefix assistant turns where encoding.py keeps it), tokenize with the DS41 GGUF vocab and diff against llama-server /apply-template + /tokenize as served; report the first divergence per case and which oracle disagrees. Host-side only, no inference.
  - [ ] **DS41-T3.3b — template-arm token parity.** Authored `/mnt/raid0/llm/models/chat-templates/deepseek-v41-flash-epyc-v1.jinja` (sha256 4cab67bd5c8e…, targets the 1017 encoding.py 13231c59…99e2): 14/14 text-identical to both the Sept and 1017 encodings under a jinja2 proxy (tojson as llama.cpp renders it). Run CPU queue job `61-ds41-t33-template-parity.sh` (`--jinja --chat-template-file`); report per-case first token divergence for both oracles, check the add_special column for a double BOS, confirm the template loads in llama.cpp's jinja runtime and passes the object-arguments capability probe; then decide whether the template goes into the DS41 launch recipe. Known deliberate divergence: tools with no system message (encoding.py drops them; the template synthesises a system message).
    - [ ] **DS41-T3.3c — close the T3.3b divergences.** (1) Chat-mode cases are served with a `Reasoning Effort` preamble, i.e. thinking is on when the request sends no `chat_template_kwargs`: send `enable_thinking:false` for chat cases and decide the launch-recipe default; (2) save the served prompt text per case in `t33.py`; (3) locate golden1's divergence at id 586/622 (likely final-turn reasoning retention or tool_result); (4) add the object-arguments capability probe and send tool-call arguments as the server delivers them; (5) skip or mmproj-load golden5; (6) decide BOS (template emits it vs server add_special) so add_special=false and true agree; (7) rerun on the 1017 GGUF WITH `--jinja --chat-template-file`. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; queue launcher `ds41-t33c` killed, verified dead). Not done; reopen when AK kernel work has landed.
      - Note 2026-10-21 (operator ruling, via workspace-5c): Sept-GGUF arm moot; one job on 1017 (job 65-ds41-t33c-1017, released) compares against both oracle encodings (Sept and 1017 encoding.py, text specs). Header check: arch deepseek41, 9 shards, binary libggml-cpu has mxfp4_8x8.
      - *(2026-10-21 note)* Harness fixed in `lib/t33.py` v2: explicit `enable_thinking` per case, served prompt saved, object-arguments probe, golden5 = SKIP(no mmproj) kept in the denominator, add_special false/true both reported (BOS undecided); template v1 confirmed chat-by-default when `enable_thinking` is false (no v2 needed). Jobs `62-ds41-t33c-sept` / `-1017` queued (first attempts killed rc=125 by the pairguard, requeued). Still open: (3) golden1 divergence location and (6) BOS decision, from the rerun.
      - *(2026-10-21, workspace-58 queue prep, no inference run; offline analysis of `ds41-t33c-1017b`)* Findings: **(6) BOS decided** = `add_special=true`: the template emits no BOS, the server adds it; 9/13 evaluated cases are token-identical with it, 0/13 without. **(3) golden1 localized**: the residual divergence of golden1 (id 586/622) and golden2/3/4 is in the FINAL assistant turn only (<= 165 chars from the end): golden1 served `<think><think>` where encoding.py has one; golden2/3 re-render the final assistant reasoning as `<think>..</think>` in chat mode where encoding.py drops it; golden4 loses the `<｜action｜>` task marker (the `task` field does not reach the template). **(4) arguments probe still UNDETERMINED** in v2 (the call was the last message; both forms rendered neither form). (1), (2), (5), (7) done earlier. What still needs running: ONE rerun, `t33.py` v3 (round-trip probe + reasoning_content/task variants for golden1-4; ~0.5 h, one load, no generation); the residual divergences themselves need a template/server fix first (not made here), then a second rerun to close. Analysis `t33c/analyze_t33c.py`, result `/mnt/raid0/llm/tmp/ds41-queue-20261021/t33c_offline_analysis.json`; research `2a40ce4b4`, `artifacts/ds41_queue_20261021/` and `artifacts/ds41_w6_dspark_1017_20261021/w6.1c/`; queue row in `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md` (launcher armed, idles until a grant; DS41-class, refuses via ps scan if another DS41 server is live), id `ds41-t33c`.
- [ ] **DS41-T4.1 — Golden-forced exactness driver for DS41-T4/T5 (intake-2116#record).** Force one fixed token sequence (>=8 prompts, 2 context lengths) through the DS41 server once batched-with-DSpark and once single-plain, diff (token id, logprob, top-5) per row at zero tolerance and report the first diverging row with its top-1/top-2 margin; reuse the LLAMA_SPEC_EXACT modes. Observation grade until the unit and noise floor are named.
  - *(2026-10-21, job 60-ds41-t41-golden-exactness, sept-q4, n=1 per cell.)* The zero-tolerance diff's "16/16 diverge" is dominated by missing logprobs: the speculative serial path returned no logprob/top-5 for 491/512 rows (ids identical). At token-id level, serial is 16/16 identical to plain; batched 11/16 (first id divergences ctx512 p6 row 10, p7 row 22; ctx2048 p0 row 14, p1 row 29, p4 row 13). Results `/mnt/raid0/llm/tmp/ds41-parity-20261021/ds41-t41-golden-exactness/`.
  - [ ] **DS41-T4.1.1 — obtain logprobs/top-5 on the speculative serial path** (the server returns none for accepted tokens), then rerun the logprob/top-5 diff; until then only the token-id result stands.
    - Note 2026-10-21 (operator ruling, via workspace-5c): retargeted to 1017 MXFP4: job 66-ds41-t41b-1017 (held). Plain arm unconditional; dspark_batched/dspark_serial gated on /mnt/raid0/llm/models/deepseek-ai/DeepSeek-V4.1-Flash-1017-DSpark.gguf (DS41-W6 conversion) plus marker DSPARK_1017_OK, else recorded SKIPPED(drafter-not-ready). The Sept DSpark drafter matches Sept Q4 only. Also recheck anything assuming 16 KiB direct-IO alignment: 1017 has general.alignment=32.
  - [ ] **DS41-T4.1.2 — capture per-step top-n_probs in the serial verify loop** (read logits at `tok_idx` right after `common_sampler_sample`, before the next `llama_decode`; feed `result.probs`/`prob` in the accept loop instead of `verify_idxs[i]`); then rerun the logprob/top-5 diff.
    - *(2026-10-21 note)* Cause: `server-context.cpp` `sample_and_accept_dspark_serial()` leaves n_probs empty (`TODO(TD-1d.2)`). `lib/t41.py` v2 compares ids only where probs are unavailable and reports logprob/top-5 NOT AVAILABLE/PARTIAL; old rows recomputed: serial vs plain 0/16 token-id divergence, only 21/512 rows had comparable probs. Job `63-ds41-t41b` queued (parked until the window allows). Server-side fix: DS41-T4.1.2.
    - *(2026-10-21 note, workspace-58)* Code + test committed: llama `experimental/ds41-t412-serial-verify-nprobs-20261021` @ `02c139f11` (from champion `dd3d9721c`). `sample_and_accept_dspark_serial()` captures prob/top-n_probs per sampled row via `populate_token_probs()` (pre- and post-sampling) before the next `llama_decode`; the accept loop uses those for serial rounds. Test `test_n_probs_serial_verify_matches_plain[pre|post]` (stories15M MoE + q4_0 draft, `LLAMA_SPEC_EXACT=serial`, temp 0) requires per-row id, prob and top-n to equal the no-draft run. NOT yet built or run (quiet block): CPU build + tests via `/mnt/raid0/llm/tmp/ds41-t412-20261021/run.sh <cpus>` under `region-lock run --role build --tag ds41-t412`, then the DS41 logprob/top-5 rerun (job 66 retarget) on this branch or a champion that folds it.
- [ ] **DS41-T5.1 — n-invariance audit of the DS41 verify path (intake-2116#record).** For each op class on verify rows (MoE gemv/gemm, attention, compressor, indexer) measure the bit difference of row r computed inside an n-row batch (n = 1, 2, 4, 6) vs alone on CPU; output a ranked list of ops whose accumulation order depends on n (the list, not a fix). Cross-reference intake-2037/2039 for the GPU side. Correctness class.
  - *(2026-10-21, jobs 60-ds41-t51-ninv-q4 / -1017.)* Only the first differing op is informative: dense matmul `qr-0` is n-variant at n=2 row 0 in both eras (n=1 control 0/3395 differ, as required). ~99% of downstream nodes differ by propagation, so the per-op ranking and `max_rel_diff` (1e30–1e32, a +1e-30-denominator artefact) are not an n-invariance list. Results `/mnt/raid0/llm/tmp/ds41-parity-20261021/ds41-t51-ninv-{q4,1017}/`.
  - [ ] **DS41-T5.1.1 — fix the n-invariance harness**: compare each node with its inputs substituted from the single-row reference (or stop each op class at its first differing node with matching inputs) so MoE gemv, attention, compressor and indexer are attributed per op; rerun both eras. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; f8 cancelled job 67 (`67-ds41-t51b-1017`, 10:45-14:15Z)). Not done; reopen when AK kernel work has landed.
    - Note 2026-10-21 (operator ruling, via workspace-5c): retargeted to the 1017 MXFP4 GGUF only (Sept Q4 being deleted): queue job 67-ds41-t51b-1017 (released). MXFP4 experts take the AVX2 mxfp4_8x8_q8_0 path, not iqk Q4_K, so the audit sees different expert kernels and is not node-comparable with the Sept ds41-t51 evidence.
    - *(2026-10-21 note)* Harness v2 (`lib/ds41_ninv.cpp`, marker `ninv_v2_inputs_matched`): a node is n-variant only if its output row differs and every comparable input is bit-identical to the single-row reference (strict); incomparable inputs = cand, differing inputs = prop (not attributed); rel diff floored, max_abs reported. Not yet rebuilt; job `64-ds41-t51b` builds it and runs Q4 (+1017 when verified), parked until the window allows.
- [ ] **DS41-W6.1 — DSpark alpha and block-2/3 speedup at the card sampling (temperature 1.0, top_p 1.0) on the 1017 weights, beside the W6 temperature-0.7 and greedy arms (intake-2121#record).** State the sampling triple in every claim tuple; same frozen prompt manifest and binary for all arms; >=5 interleaved pairs; count every invalid run. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; queue launcher `ds41-w61` killed, verified dead). Not done; reopen when AK kernel work has landed.
  - *(2026-10-21, workspace-58 queue prep, no inference run)* Card-sampling arm added in `w6.1c/`: T=1.0 top_p=1.0 sent with top_k=0 min_p=0 repeat_penalty=1 explicit (server defaults are top_k=40, min_p=0.05), sampling triple on every row and in `sampling.json` with the server `/props` read-back. Arms are strictly sequential (one DS41 server): pair = plain target-only arm + dspark arm, ABBA, same cpus/-t; T=0.7 reference arm in the same pair; greedy identity in pair 1; every invalid row counted; 5 pairs. Speedup = dspark tok/s / plain tok/s (indicative host, no baseline claim). research `2a40ce4b4`, `artifacts/ds41_queue_20261021/` and `artifacts/ds41_w6_dspark_1017_20261021/w6.1c/`; queue row in `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md` (launcher armed, idles until a grant; DS41-class, refuses via ps scan if another DS41 server is live), id `ds41-w61`.
- [ ] **DS41-W7.1 — Record the vendor sampling contract in the DS41 recipe at cutover (intake-2121#record).** In deepseek_v41_flash_recipe.py add temperature 1.0 / top_p 1.0 (1017 card) as RECOMMENDED_SAMPLING with the citation, and make every DS41 quality or A/B harness send it explicitly or record the deviation; lands with DS41-W7, not before the shards are complete.
- [ ] **DS41-C123.1 — Gather-form final attention for decode (intake-2116#record, intake-2122#record).** Replace the concat(raw window, whole compressed plane) + top-k -inf mask (deepseek41.cpp:1091-1097 @ dd3d9721c) on decode and verify widths 1-3 by get_rows(top-512 compressed rows) ++ window rows and flash attention over ~640 rows, using the indexed-op interface fixed in DSA-IDX.1; prefill keeps the mask path. Gate: with identical top-k sets, gather (ggml FA) vs mask (ggml FA) is bitwise identical under the DS41-T2 cap probe, and gather (iqk) vs gather (ggml) is tolerance-class (bit-identity holds only with the same kernel and row order; intake-2506); then a timed A/B at 32K/64K/128K in a CPU window (frozen manifest, champion baseline, 5 interleaved pairs, predeclared keep at >= the window noise floor). Kernel work is authored model-agnostically and folded into the champion.
  - [ ] **DS41-C123.1a — CPU kernel template and port hazards for the gathered decode attention (intake-2506, intake-2507).** Template: ik #2165's T=1 indexed branch (heads split over threads, one shared gather, one sink per head at normalisation; `iqk_flash_attn.cpp` L193-L240 @ 7945404) WITH #2511's sinks + first offset and #2287's K==V reuse (ik master c12b5ac L165-L216). Port #2165's sink_stride change with it (`iqk_flash_impl.h`, `iqk_fa_templates.h` normalize_and_store_1row, every `iqk_fa_*.cpp`), because the port reads one sink per call (port `iqk_fa_templates.h` L1129 @ 9a338d4f1). Close three port hazards: (a) bound the mask-to-index writes in release builds (ik relies on an assert); (b) reuse K as V only when row_size_k == row_size_v (#2287 compares pointers only); (c) index-from-mask assumes a binary mask (selected = mask == 0), so take the indices from the top-k set through the DSA-IDX.1 int32-index contract, not from an additive mask. Verify widths 2-3: ik's per-row N > 1 branch keeps only N threads busy (`iqk_flash_attn.cpp` L242-L253 @ 7945404); use a (row x head) split. Sinks tests follow the AKX-ALL-10.1 rule. Implementation and correctness now; the timed A/B waits with the other DS41 tests until AutoKernel kernel work lands (operator, 2026-10-22).
- [ ] **DS41-C7.2 — Break out GGML_OP_TOP_K and the indexer from the DS41-C8 node profile (intake-2120#record, intake-2130#record).** At ctx 8K/32K/128K report the decode-step share of top-k (8 index-source layers + the 2048-block candidate stage), its thread occupancy at nrows = 1 (the CPU top-k is std::partial_sort, one row per thread), and the lid_kq node count (must be 8: reuse layers must not recompute the indexer). Decides whether a single-pass threshold-filter top-k (DeepSelect pattern) is worth an AutoKernel op lane. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; queue launcher `ds41-c72` killed, verified dead). Not done; reopen when AK kernel work has landed.
  - *(2026-10-21, workspace-58 queue prep, no inference run)* Instrument = the DS41-C8 `build-cpu-prof` sibling (not the champion build, which has no `GGML_CPU_PROF`; shares transfer, absolutes do not). `c72/run_c72.sh` runs one profiled 1017 target-only server per ctx (8K/32K/128K) with an exact-N-token id prompt so `GGML_CPU_PROF_SKIP` is exact, 64 decode steps; `group_nodes.py` groups TOP_K (index-source `lid_top_k` vs candidate stage), `lid_*` indexer nodes and counts `lid_kq` (gate == 8), with per-thread effective-thread occupancy. research `2a40ce4b4`, `artifacts/ds41_queue_20261021/` and `artifacts/ds41_w6_dspark_1017_20261021/w6.1c/`; queue row in `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md` (launcher armed, idles until a grant; DS41-class, refuses via ps scan if another DS41 server is live), id `ds41-c72`. The 128K ctx needs a >= 2 h window and resumes across grants.
- [ ] **DS41-KV.1 — Compressed-plane KV type A/B on the DS41 port (intake-2116#record, intake-2122#record).** q8_0 first, then an NVFP4-layout plane (ggml NVFP4 is 288 B per 512-dim token with the same ue4m3-per-16 scale rule as the vendor FP4 KV; block interleave differs). Measure NMSE and ppl vs f16 KV at 8K and 32K, then decode/prefill t/s in a CPU window; stop the NVFP4 arm if NMSE is worse than q4_0; report the minimal patch if NVFP4 is not a selectable KV type. Frozen manifest, champion baseline, interleaved pairs, predeclared keep rule.
- [ ] **DS41-CONF.1 — DSpark confidence-head reliability probe (intake-2116#record, intake-2116#record).** On the experimental branch log, per draft position, the head value, the cumulative product and whether the position was accepted (read the head with a negligible p_min so nothing is truncated), over >= 500 verify rounds of real DS41 traffic at the recipe block width; report AUC of confidence vs acceptance, of the cumulative product, of position index alone, and a 10-bin reliability table per position, plus DeepInfer's batch calibration error. Holdout = a later traffic window. Rule: cumulative-confidence AUC >= position-only AUC + 0.05 opens the cost-aware truncation (dormant trigger below); otherwise record the decline. No timing claim. — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; queue launcher `ds41-conf1` killed, verified dead). Not done; reopen when AK kernel work has landed.
  - *(2026-10-21, workspace-58 queue prep, no inference run)* Logging patch: llama.cpp branch `experimental/ds41-conf1-logging-20261021` @ `b428d7392` (from champion `dd3d9721c`, worktree `/mnt/raid0/llm/worktrees/ds41-conf1-20261021`). Env `LLAMA_DSPARK_CONF_LOG=<jsonl>` (default off, one JSON line per verify round: conf, cum, accepted, evaluated) and `LLAMA_DSPARK_CONF_PMIN_LOG` (default 0 = nothing truncated). **Authored WITHOUT a compile proof** (region-lock q0 was held): the queue driver builds it inside its first grant and proves the knob with `strings` before any run. Analysis: `conf_reliability.py` (AUC conf/cum/position, 10-bin reliability per position, ECE approximation of DeepInfer's batch calibration error, 0.05 rule, holdout). Driver runs main then a separate holdout server with disjoint prompts; each needs >= 500 rounds. research `2a40ce4b4`, `artifacts/ds41_queue_20261021/` and `artifacts/ds41_w6_dspark_1017_20261021/w6.1c/`; queue row in `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md` (launcher armed, idles until a grant; DS41-class, refuses via ps scan if another DS41 server is live), id `ds41-conf1`.
- [ ] **DS41-T7.1 — Price the DSpark drafter on the MI210 from existing logs (intake-2116#record).** From existing llama-server timing logs extract draft ms per step and its share of the DS41 step at block 2; if the share is >= 5%, scope a drafter-only HIP placement (whole 128-expert drafter resident, ~7-9 GiB) with proven residency; otherwise close. Zero inference for the pricing step.
  - *(2026-10-20, workspace-f8.)* NOT JUDGEABLE at the 5% threshold: drafter graph (410 nodes) seen 382x but accumulated 0 in the CPU probes, so its own ms/step was never logged; residual upper bound only (non-verify share 6.7-9.1%, median ~8.7%, CPU drafter, n_max 2), no lower bound; box stays open; evidence /mnt/raid0/llm/tmp/zero-inference-20261020/DS41-T7.1/REPORT.md.
  - *(2026-10-24, f8 sweep.)* Re-checked for a pricing source that would let this close from logs: no log anywhere under `/mnt/raid0/llm/tmp`, the orchestrator logs or the research artifacts/benchmarks carries `draft timing draft-dspark` (the INFO line from `206f9ef34`) or `t_draft_us`, so no DS41 run on the timing patch has happened. The pricing step still needs DS41-T7.1a (one profiled decode run, model load), which is on the operator's 2026-10-22 hold (DS41 tests other than the noise floor wait until AutoKernel kernel work lands). Not a log task any more: reopen with T7.1a.
- [ ] **DS41-T7.1a — one profiled DS41 decode run that accumulates the DSpark drafter graph time** (or prints t_draft_us), prerequisite of DS41-T7.1. (derived 2026-10-20 from /mnt/raid0/llm/tmp/zero-inference-20261020/DS41-T7.1/REPORT.md) — **DEFERRED 2026-10-22, run cancelled** (operator 2026-10-22 08:4xZ: DS41-1017 tests other than the noise floor wait until AutoKernel kernel work is done; FILLERS row `ds41-t71a-drafter-timing` CANCELLED). Not done; reopen when AK kernel work has landed.
  - *(2026-10-21 note, workspace-58 subagent; code only, not built or run.)* Why T7.1 saw 0: the CPU profiler accumulates
    one graph shape (the NNODES filter picked the verify graph), and the server's own `t_draft_us` (`dur(b,g,a)`) is
    printed only at TRACE. `process()` was also untimed, and that is where the DSpark encoder and the KV inject decode
    run on every verify step. Commit `206f9ef34` on llama.cpp branch `experimental/ds41-qdq-flag-20261021` (from champion dd3d9721c; worktree `/mnt/raid0/llm/worktrees/llama-ds41-qdq-flag-20261021`, pushed to `fork`) times `process()`. It also prints at INFO, per slot release:
    `draft timing draft-dspark: draft = X ms / N calls, process = Y ms / M calls, ...`. It is default on because it is zero-cost (two clock reads per call); numerics are unchanged.
    Queued as `ds41-t71a-drafter-timing` (DS41-class, after the build): the W6.2 server recipe at n_max 2 with 9 greedy requests. `/mnt/raid0/llm/tmp/ds41-qdq-20261021/t71a_parse.py` turns each request's figures into drafter ms per step and a share of eval time, which T7.1 compares with its 5% threshold.

### Dec 1, 2026 Morning Brief — Dormant Monitors & Knowledge-Only Closures

- **M2 — Monitor (dormant, no checkbox):** ExFold clean-room zero-leakage prefill/np16-CPU folding (gated on clean calibration passing P-KLD-1 + QUANT-LOOPCHK-1) (intake-3266, intake-3280). *Trigger:* Trigger: prefill TTFT on Q38FN/DS41 or np>=16 pure-CPU DS41 batched decode becomes a measured bottleneck AND a zero-leakage calibration pass clears P-KLD-1 + QUANT-LOOPCHK-1. *Basis:* Closed as dormant monitor: 0% gain at B=1 decode, 0 GiB VRAM saved, and severe upstream calibration/artifact defects.
- **K2 — Knowledge-only close-out (no checkbox):** SlimWise (intake-3250) & DEP (intake-3251) — static/pre-prefill lossy MoE pruning bounds (intake-3250, intake-3251). *Basis:* Closed knowledge-only: zero B=1 speedup, severe quality loss, and no code release.
