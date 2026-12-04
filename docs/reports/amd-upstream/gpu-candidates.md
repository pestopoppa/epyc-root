# AMD-UP-2: GPU (HIP, MI210 / gfx90a) first-PR candidates

Prepared 2026-12-04. Discovery set: the 29 commits `339922d77..48b191b4c` in `/mnt/raid0/llm/llama.cpp`
(339922d77 is the exclusive base; it was also looked at, see rejected list). Read-only git only. Upstream =
`origin/master` at fetch tip `7a7142b20` (2026-12-04; the brief's `017c3a785` is an ancestor of it).
Evidence paths: `K` = `/workspace/handoffs/active/kernel-champion-and-promotion.md`,
`D` = `/workspace/repos/epyc-inference-research/data/c26-campaign-20261130/`.

Key structural finding: about 20 of the 29 commits live almost entirely in files that do not exist upstream
(`mmq-q8-mf.cu`, `mmq-q8-m1.cu`, `mmq-q8-skinny.cu`, `mmid-compact-plan.h`, `mmid-tile-dispatch.h`,
`shortrow-plan.h`, `fattn-gqa-verify.cu`, `fattn-asm-gfx90a.cu`, `inkling2-fuse.cu`, `gdn-sublayer.cu`,
`fattn-mma-f16q8-cdna.cu`, `i8gemm-asm-gfx90a.cu`, `q8m1-gemv-plan.h`; checked with
`git cat-file -e origin/master:<path>`). Only four commits touch upstream files in a separable, small way:
d3c836d57 + 932491382 (argmax.cu), 97873eae1 (set-rows.cu part), a8ca0cc48 (mmvf.cu part). Those are the
survivors.

## Top three (ranked)

Scores are 0-3 on reviewability / measured value / direct upstream fit / provenance / portability / time to
proof. Triage aid only, not a performance claim.

### 1. SET_ROWS Q8_0 32-lane sub-warp kernel (from 97873eae1, "Wave 18B") - score 17/18 (3/2/3/3/3/3)

| Field | Value |
|---|---|
| SHA / subject | `97873eae1` "ggml-cuda: S1 Wave 18 CDNA2 kernel-BW (Q8-MF6 R64-M32, W32 SET_ROWS, WPR-MOE QK256-R8 IQ1S/IQ2S, Ink2 1-pass mix)". Bundled commit: only the `set-rows.cu` hunk is wanted; must be split out. |
| Files / lines (wanted part) | `ggml/src/ggml-cuda/set-rows.cu` only, +117/-0 (kernel `k_set_rows_quant_q8_0_w32`, host wrapper `set_rows_cuda_quant_q8_0_w32`, 13-line dispatch hunk). Whole commit is 4 files, +839/-9. |
| Mechanism | Upstream `k_set_rows_quant` runs one thread per 32-element Q8_0 block with a serial scalar loop; the new kernel gives each block 32 lanes (one element per lane, `__shfl_xor` amax over 32 lanes), 0 LDS, 0 barriers, same `roundf(v*id)` arithmetic as `quantize_f32_q8_0_block` (commit text and code say bit-exact). |
| General vs model-specific | General: any model with a Q8_0 destination in SET_ROWS (i.e. `-ctk q8_0` / `-ctv q8_0` KV writes). The measured model (Inkling 2) is incidental. |
| HIP-guard status | Already inside `#if defined(GGML_USE_HIP)` plus a runtime `GGML_CUDA_CC_IS_CDNA2(...)` check in the fork. CUDA path unchanged. Cleanest of all candidates. |
| Fork-only dependencies | None that block it: uses `fast_div_modulo`, `init_fastdiv_values`, `ggml_cuda_pdl_sync`, all present upstream (`git grep` on origin/master of set-rows.cu shows same helpers in the generic kernel). Needs one adaptation: upstream `set_rows_cuda` is now templated on `src_t` (BF16 support, #32387), so the new path must be taken only when `src_t == float`. Q8_0 branch still at `origin/master:ggml/src/ggml-cuda/set-rows.cu:320`. |
| Upstream equivalent? | None found. `git log origin/master --since=2026-07-16 -- ggml/src/ggml-cuda/set-rows.cu` shows only `7fce5439f` (BF16 SET_ROWS) and `9e9619d03` (FP8); neither adds a wide Q8_0 kernel. Not verified against open PRs (no network check). |
| Measured effect | "cuts Ink2 tg16 set_rows -29.3% (11.03 -> 7.80 ms)" - commit message of `97873eae1`. Shape: Inkling 2, tg16, per-kernel-category GPU time from a profile, MI210, n and quant not stated in the message. No raw per-op receipt found: `D/S1-WAVE18-GPU-BW-ABBA-MI210.json` holds only `tbo_rocm0_set_rows` = 159/159 PASS and bundled-wave ABBA throughput, which cannot be attributed to this kernel. Patch artifact: `D/S1-WAVE18-97873eae1.patch`. |
| Correctness vs perf | Performance change, claimed bit-exact. Test travels: yes in effect, upstream `test_set_rows` already has Q8_0 destination cases (`tests/test-backend-ops.cpp:12596-12608` on origin/master: `{256,5,1,3}`, `{256,5,b,3}`, `{31,..}`, `{33,..}`) and fork TBO passed 159/159 on ROCm0. |
| gfx942 / gfx950 | Likely also helps: the kernel is plain wave64 shuffle code and CDNA3/4 are wave64. The fork guard is CDNA2-only, so the PR would widen it to `GGML_CUDA_CC_IS_CDNA` (untested on gfx942, unverified). Not gfx90a-specific in mechanism. |
| Provenance | Single fork author, own code, no ik_llama.cpp/IQK lineage. AI-assisted: commit trailers must become `Assisted-by:` and the operator must be able to defend it. |
| Biggest risk | The only number is a profile line in a commit message; need a fresh paired microbench on the clean upstream build (test-backend-ops `perf` for SET_ROWS Q8_0 at decode shapes) before any claim. |

### 2. Multi-workgroup float4 ARGMAX for large vocab / few rows (from d3c836d57 + 932491382) - score 14/18 (2/2/3/3/2/2)

| Field | Value |
|---|---|
| SHA / subject | `d3c836d57` "ggml-hip: Wave 22 I8PC direct-M1+GLU, multi-WG float4 argmax, 7-op shexp-norm fusion, YT=1 q8m1" (bundled) and `932491382` "hip(cdna2): Wave 24 argmax/norm5120, ..." (bundled; argmax hunk is 5 lines). |
| Files / lines (wanted part) | `ggml/src/ggml-cuda/argmax.cu` only: +162/-0 in d3c836d57, +3/-2 in 932491382; about 165 lines net. Two kernels `argmax_f32_stage1/stage2` and one dispatch block. |
| Mechanism | Upstream launches one block per row (`argmax_f32<<<nrows,...>>>`), so a single-row argmax over a 248k-entry vocab occupies one CU. New path splits each row across up to 64 blocks (float4 loads, `n_splits = clamp(ne00/4096, 2, 64)`), writes partials to a pool buffer, then a second tiny kernel reduces them; explicit lowest-index tie-break. Condition: `ne00 >= 16384`, `nrows <= 64`, 16-byte aligned, `ne00 % 4 == 0` or `nrows == 1` (scalar tail handled by last split). |
| General vs model-specific | General: any F32 ARGMAX with a large row. Upstream uses `ggml_argmax` in the backend greedy sampler (`src/llama-sampler.cpp:1087,1842,2052`), `src/models/dspark.cpp:320,424` and several mtmd models. |
| HIP-guard status | Not guarded; written with `WARP_SIZE` so it runs on both. Could be put behind a runtime `GGML_CUDA_CC_IS_AMD(cc)` check cleanly, but that makes the PR look vendor-specific; otherwise it unavoidably changes the CUDA path (the same one-block-per-row under-occupancy exists on NVIDIA). No NVIDIA hardware here, so a CUDA run is untested either way. |
| Fork-only dependencies | None. Needs a port: fork code calls `__shfl_xor_sync(0xFFFFFFFF, ...)` directly, upstream `278a89cb7` replaced that with `ggml_cuda_shfl_xor` (`common.cuh:459`). `origin/master:argmax.cu` is otherwise unchanged since `278a89cb7`. |
| Upstream equivalent? | None for CUDA/HIP. Other backends got argmax work upstream: `df1170213` metal, `39febd2ad` sycl work-group argmax, `c7fc50941` opencl. Good precedent for acceptance. Not checked against open PRs. |
| Measured effect | "multi-WG vectorized `float4` `argmax_f32` (`101.9->12.8 us`, `7.93x` op speedup, 100% bit-exact tie-breaking)" - `K:46`, vocab 248,320 M=1 per the code comment. Wave 24 extension: "`Ink2` argmax `44.05->13.76 us`, `3.2x`" - `K:48`. Code comment in d3c836d57 says "~102 us on 1 CU to ~9 us across 60 CUs", which disagrees with 12.8 us and 60 vs 104 CUs; unreconciled. No raw microbench receipt found (grep of `D/` for `101.9` finds nothing). End-to-end effect not isolated: it is about 0.09 ms of a roughly 6.9 ms token at 145 t/s (my arithmetic from `K:46` 35B tg64 `144.35`, about 1%, and only when argmax runs in the graph). |
| Correctness vs perf | Performance change. Test does NOT travel: all ARGMAX cases in the fork and upstream are narrower than the 16384-column threshold (`tests/test-backend-ops.cpp:13131-13137` on origin/master, max 5438 columns) so `ARGMAX 7/7 PASS` in `D/S1-WAVE22-GPU-BW-ABBA-MI210.json` (`tbo_rocm0`) never exercised the new path. The PR must add cases (e.g. `{248320,1}`, `{16384,8}`, `{100003,1}` non-multiple-of-4, a tied-values case). |
| gfx942 / gfx950 | Mechanism is arch-agnostic and more valuable on bigger GPUs (more idle CUs with one block). Tuning constant `4096` per split was set on MI210 only. |
| Provenance | Single fork author; no third-party lineage. |
| Biggest risk | Unverified on NVIDIA (maintainers will ask; the PR would have to say so) and a thin end-to-end story (about 1% at best); needs tests added by us. |

### 3. M=1 zero-LDS wave64 GEMV for F32/F16/BF16 (from a8ca0cc48, "Wave 19B") - score 14/18 (2/2/2/3/3/2)

| Field | Value |
|---|---|
| SHA / subject | `a8ca0cc48` "ggml-cuda: S1 Wave 19 CDNA2 wave64 topk_moe + zero-LDS M=1 MMVF + async staged H2D + O(1) graph fast reuse" (bundled; only 19B wanted). |
| Files / lines (wanted part) | `ggml/src/ggml-cuda/mmvf.cu` only: +93/-0 in this commit (65-line kernel `mul_mat_vec_f_cdna_m1<T>` + 28-line dispatch). Later fork waves (cf181197d Wave 25 "flat-grid twin") extend it and are NOT part of this. |
| Mechanism | For `ncols_dst == 1`, one 64-lane wave per output row, 16-byte vector loads of the weight row, no LDS and no `__syncthreads`, final `warp_reduce_sum<64,true>`; replaces upstream's 2-wave LDS reduction with narrow loads for F32 router/small matrices and BF16/F16 weights. |
| General vs model-specific | General (F32/F16/BF16 M=1 mat-vec). Measured on F32/BF16 routers and projections of Inkling 2 and a 35B-A3B MoE. |
| HIP-guard status | Inside `#if defined(GGML_USE_HIP)` with `GGML_CUDA_CC_IS_CDNA2(cc)` and kernel body under `defined(CDNA2)`. CUDA path unchanged. |
| Fork-only dependencies | None for the kernel itself. Dispatch hunk is applied before `switch (src0->type)` at `ggml_cuda_mul_mat_vec_f`; upstream changed that function since the fork point (`ec3dac264` DPP sum, `09c141064` BF16 src1, `22b99122e` offset overflow, `459ab1cdd`, `9d3aba6b5` MMVF for thin f16/bf16), so it needs a hand re-port and a check that fusion/`ids` exclusions (`ids == nullptr && fusion == nullptr`) still match. |
| Upstream equivalent? | None for CDNA M=1. Upstream commits above tune other regimes. Not checked against open PRs. |
| Measured effect | "cuts Ink2 mul_mat_vec_f -19.2% (17.82 -> 14.40 ms)" - commit message of `a8ca0cc48`; shape: Inkling 2, per-kernel-category GPU time, MI210, tg16-class profile, n and exact quant not stated. No per-op raw receipt found; `D/S1-WAVE19-GPU-BW-ABBA-MI210.json` has `tbo_rocm0_mul_mat_f32` 218/218, `_f16` 270/270, `_bf16` 165/165 PASS and bundled ABBA only. Patch: `D/S1-WAVE19-a8ca0cc48.patch`. |
| Correctness vs perf | Performance change. Not bit-identical to the upstream kernel (different summation order); fork claims end-to-end bit-exact (27B `0x320548ad7ae4`) only. Tests travel: upstream `test_mul_mat` BF16/F32/F16 n=1 cases already exist (`test-backend-ops.cpp:14200-14201`), but they use small `k`; add n=1 cases at k=2048/5120 with 16-byte-aligned and unaligned rows. |
| gfx942 / gfx950 | Kernel is plain wave64 and would likely help, but the guard is `CDNA2` only; widening needs a gfx942 run, which we lack (unverified). |
| Provenance | Single fork author, no third-party lineage. |
| Biggest risk | Contributes a third dispatch path into a function other people are actively editing (high rebase churn), and the 19.2% figure is a single profile line, not a paired A/B on the upstream base. |

## Rejected (one line each)

Sub-parts of the three surviving commits are listed too.

Fork-only code base / model-specific mechanism (cannot be a small upstream PR without importing the fork's kernel family) - 18 commits:
- `fa1cafde0` MMID-Q8-PAIR: lives in fork-only `mmq-q8-m1.cu`, `mmid-compact-plan.h`.
- `857efb2d4` q8mf inline M=1/M=32: fork-only `mmq-q8-mf.cu`.
- `614b30a71` hw16 Q8_0 MoE kernels: fork-only `mmq-q8-m1.cu`.
- `365c045f7` mmid_compact_pairs v2 ("3.9x"): extends fork-only compaction machinery (`mmid_compact_pair`), not in upstream `mmid.cu`.
- `b16b170d0` compact WPR MoE vdr4/qk256: depends on fork-only compact helpers in `mmvq.cu`.
- `57978347f` zero-weight-LDS q8mf: fork-only `mmq-q8-mf.cu`.
- `57c302ce9` W14: `mmq-q8-mf`/`mmq-q8-m1`/`inkling2-fuse` fork-only.
- `d095c6885` W15 q8mf6 det GLU: fork-only, 595 lines.
- `fb8fa78fe` W16: fork-only q8mf plus compact WPR.
- `159cd237e` W20 GDN sublayer + shexp tail fusion: fork-only `gdn-sublayer.cu` and fork graph fusion.
- `273ee24c3` W23 23-op mega-fusion: fork graph/`qwen35*.cpp` and q8m1 files.
- `cf181197d` W25: twin mmvf m1 depends on W19B plus fork `fattn-gqa-verify`, rope fusion for Ink2.
- `9025436f2` W26A q8_m1_preq: fork-only.
- `a3d86069c` W27 RF7 128k FA: fork-only `fattn-gqa-verify.cu`, 806 lines.
- `a8ae93177` W29A: NVFP4 WPR in fork mmvq plus a one-line fix in fork-only `inkling2-fuse.cu` (`warp_reduce_sum<WAVE,true>` to `false`); that function does not exist upstream, so the fix has no upstream target.
- `66c620f8e` W30B DFlash ring: fork-only speculative code.
- `c547e47f2` W31B MMID ceil: fork-only `mmid-tile-dispatch.h`; the original `nbytes_shared <= smpbo` abort is already fixed upstream (`origin/master:mmid.cu:258-259` clamps the store).
- `48b191b4c` W35: fork-only gv7 asm AGPR pins and asymmetric K=Q8_0/V=Q4_0, 477 lines in `fattn-gqa-verify.cu`.

Duplicate / already upstream - 2:
- `a85d71b87` W30A short-row softmax/sum_rows: it is a port of upstream PR #33187 (`019951ec4`) per `/workspace/handoffs/active/autokernel-loop.md:533`; upstream already has it, and the fork extension depends on fork-only `shortrow-plan.h`.
- `bcf9c7783` W28A FA-MMA-DEQ: ports upstream #31234/#30792 (`rocm-kernel-authoring.md:302`), adds fork-only `fattn-mma-f16q8-cdna.cu`, +704 lines.

Rocm-library or binary provenance - 2:
- `dad79160d` W21: 13 exact-key rocBLAS Tensile solution-index overrides (library-version-specific); GDN part fork-only.
- `3d9acf320` W32-33: embeds 9 prebuilt AITER `.co` binaries plus fork-only `i8gemm-asm-gfx90a.cu`; binary blob provenance and gfx90a-only dispatch, not suitable for a first upstream PR.

Real mechanism but not worth a first PR - 3:
- `9886b15be` W17: fattn-vec inline -INF skip is CDNA2-guarded but 73 lines inside upstream `fattn-vec.cuh` aimed at Inkling 2 per-head masks, bundled with fork-only MMVF m16 (`mul_mat_vec_f_cdna_m16`) and q8sk; no per-op receipt found.
- `372a8dfc9` W13: `mmq.cuh` stream-K per-tile cap (17 lines, CDNA guard, "3.0x faster mul_mat_q_stream_k_fixup") overlaps upstream `4c1004c49` (#30553, caps Stream-K blocks at k iterations); remainder is fork-only Q8SK.
- `d181ea6f2` Wave 34 `LLAMA_KV_HEAD_MAJOR=1`: opt-in env-var KV layout change in `llama-kv-cache.cpp` (+165), "27B tg32 @ d=131072 ABBA: 18.83 -> 30.46 t/s (+61.7%)" (commit message), but it is not AMD-specific, is a core design change, and touches fork-only `llama-kv-compress.cpp` / host-mirror files; our biggest-win class, not a small first PR.

Fork feature, not applicable upstream - 1 (base commit, outside the 29):
- `339922d77` k_mean persistence: `git grep kmean origin/master -- src` returns nothing; fork-only KV quant feature.

Rejected sub-parts of surviving commits:
- a8ca0cc48 19A `topk_moe_wave64`: upstream `topk-moe.cu` already derives lane count from `ggml_cuda_get_physical_warp_size()` and has changed a lot (`f2f667b02`, `a7af149a2`, `51ab45e3c`); gain "10.96 -> 9.58 ms" is small and it would conflict.
- a8ca0cc48 19C-1 staged H2D ring + `ggml-backend.cpp` single-sync copy: touches scheduler core, overlaps upstream `62d6c8cb3` "allow input async copies" and `740251a92`.
- a8ca0cc48 19C-2 O(1) graph fast reuse: overlaps upstream `15759e0ca` "skip graph compat check when graph is being reused".
- d3c836d57 remaining (I8PC, 7-op shexp fusion, q8m1 YT=1) and 932491382 remaining (norm5120, FWHT+SET_ROWS, sigmoid-mul, Ink2 q8_1 producers): fork-only or Ink2/Qwen-specific fusions.
- 97873eae1 remaining (R64-M32 q8mf6, WPR IQ1S/IQ2S, Ink2 1-pass mix): fork-only. Also note IQ quants in `mmvq.cu` are separate from the IQK third-party lineage but were not audited for it.

Totals: of the 29 commits, 4 feed the surviving three (d3c836d57, 932491382, 97873eae1, a8ca0cc48); 25 are rejected as whole commits: 18 fork-only/model-specific, 2 duplicate-upstream, 2 library/binary provenance, 3 not-worth-first-PR. Plus the base 339922d77 (not applicable upstream).

## What I could not verify

- Nothing was built or run (read-only, no NVIDIA, no clean upstream worktree). All timings are quoted from commit messages and handoffs; none was re-measured. No raw per-op receipt was found for the set_rows, mmvf or argmax numbers; the committed JSONs carry only TBO pass counts and bundled-wave ABBA.
- Whether any of the three is already open as an upstream PR or issue (no network check made). Search upstream issues/PRs for "CUDA argmax", "set_rows q8_0 HIP", "mmvf CDNA" before choosing.
- Whether each patch applies cleanly to `origin/master`; I only compared the touched upstream code by reading it.
- CUDA behaviour of the argmax kernel; gfx942/gfx950 behaviour of all three.
- The 12.8 us vs "~9 us" and 104-CU vs "60 CUs" discrepancy in the argmax numbers.
- Upstream's current AI-contribution policy beyond what the handoff section quotes; the `Assisted-by:` rewrite of every commit is required.
- Upstream tests for the set_rows hunk cover `{256,...}` Q8_0 only; I did not confirm which exact shapes hit the CDNA2 branch on MI210 (all must be `ne00 % 32 == 0`, asserted in the fork).
