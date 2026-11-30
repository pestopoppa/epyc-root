# HIP DPP Warp Reductions (`sum`/`max`), MMVF Lane-0 Safety & Zero-GPU Static Spill Gates on MI210 (`gfx90a`)

**Date:** 2026-11-29 · **Intake Entries Covered:** `intake-3052` (`#32215`), `intake-3061` (`#32346`), `intake-3062` (`#32365`), `intake-3073` (`#32235`)  
**Baseline Pinned:** `C23` = `/mnt/raid0/llm/llama.cpp-experimental @ 5b1b1b733` (`5b1b1b733334e7ec703672b38d0ee085cd6f21b0`) & production kernel store `/mnt/raid0/llm/kernels/production/gpu/libggml-hip.so`  
**Target Hardware:**
- **GPU:** AMD Instinct MI210 (`gfx90a`, CDNA2, 104 CUs, wave64, 64 KB LDS/CU, 16 KB L1/CU, 8 MB L2, 1.64 TB/s HBM2e, 256 ArchVGPR + 256 AccVGPR = 512 unified regs/lane, MFMA i8/fp16, no FP8, no WMMA, ROCm 6.2 `clang-18` `roc-6.2.0`)
- **CPU:** AMD EPYC 9655 (96C/192T Zen 5, native 512-bit AVX-512 + AVX-512 VNNI, NPS4, post-2026-11-29 Era `E22-cpu-membw-ddr5-5600-20261129` DDR5-5600 `485.9–539.3 GB/s` 96T / `248.8 GB/s` 48T / `117.8–124.8 GB/s` 24T)

---

## Raw Artifact Provenance

All four upstream `ggml-org/llama.cpp` PRs were read in full from disk (HTML, unified diff, GitHub JSON metadata, and review comments):

| Intake ID | Upstream Source | Status / Commit | Raw HTML (`bytes`) | Raw HTML SHA-256 | Diff (`bytes`) | Diff SHA-256 |
|---|---|---|---:|---|---:|---|
| `intake-3052` | [`ggml-org/llama.cpp#32215`](https://github.com/ggml-org/llama.cpp/pull/32215) | `MERGED` `2026-11-28T14:28:55Z` (`ec3dac264`, head `256719d54`, `+105/-42`, 13 files) | 599,647 | `35d43b8314a1acb23e85f90e39afb5c7bd2742f6cdf6ee1660a923336d1ae0b4` | 14,745 | `d56c3048a8a5615ef2dc253a369788663bd6323e35d2fda79104e8685aac76a7` |
| `intake-3061` | [`ggml-org/llama.cpp#32346`](https://github.com/ggml-org/llama.cpp/pull/32346) | `OPEN` Draft (`2026-11-29`, 18 commits, head `bdfdc3d0e`, `+90/-39`, 5 files) | 311,699 | `a49994d26a5a184e13648bf2c6a4255a2186ce420c87c550406068011a711bd3` | 10,806 | `6ebeeda8e9c50aac45a8848a2dd70dcb7cd27510cad5b40efcc2af6951b673ca` |
| `intake-3062` | [`ggml-org/llama.cpp#32365`](https://github.com/ggml-org/llama.cpp/pull/32365) | `MERGED` `2026-11-26T12:50:34Z` (`fd4b137e3`, head `17aa0c630`, `+821/-142`, 4 files) | 504,677 | `a28366ae015ef1aa1a8d18c52a24772952f78bfa2d7c86cd57895303165db485` | 56,165 | `5243e7509688431cc4ed1f3bc1ce0fb996b0be16ba8cd884a17cbd6f89004f87` |
| `intake-3073` | [`ggml-org/llama.cpp#32235`](https://github.com/ggml-org/llama.cpp/pull/32235) | `CLOSED` `2026-11-23` (folded into `#32215` `a169f04`, head `f9c0f7b69`, `+7/-4`, 1 file) | 297,692 | `7a8a8359fe66a2d1c291ff74930544a44d370da62d8fae51df895a1bb5ff8fea` | 834 | `8d80d6a9e23e60f1460c0aeb4b249f0cd5deb86ea13fc00d91a0592b2bde31cc` |

---

## Executive Summary & Synthesis

These four PRs form one tightly coupled HIP/CDNA2 engineering stack:

1. **Intra-wave sum reduction without `ds_bpermute` (`intake-3052` / `#32215`):** Replaces ROCm's LDS-bridged `__shfl_xor` (`ds_bpermute`) in `warp_reduce_sum` with AMD Data Parallel Primitives (`__builtin_amdgcn_update_dpp`), `ds_swizzle 0x401F` (for `width=32`), and `wave_ror:1` (`only_lane0_is_used=true`). While `C23` (`5b1b1b733`) already beats `#32215` on dense Q4_K/Q6_K/Q8_0 MMVQ and `q8wv`/`q8w8`, five hot MI210 paths (`quantize_q8_1` multi-row, `fattn-gqa-verify`, `mul_mat_vec_q_moe`, `mmvf.cu`, stock `gated_delta_net.cu`) still execute `ds_bpermute` chains.
2. **Mandatory lane-0 LDS store guard (`intake-3073` / `#32235`):** Fixes concurrent 64-lane same-address writes to `buf_iw[tid/warp_size]` in `mmvf.cu`. Still live in `C23` (`mmvf.cu:316-325`) on every served `Qwen3.6-35B-A3B` F32 router dispatch (`41` layers, `block_size=128 > 64`). Transitions from an info-level racecheck cleanup into a **hard correctness requirement** the moment `only_lane0_is_used=true` (`wave_ror:1`) lands on `mmvf.cu`.
3. **Inline-asm DPP `warp_reduce_max` (`intake-3061` / `#32346`):** Solves LLVM's `GCNDPPCombine` failure on `fmaxf(update_dpp(...))` (empirically proven on our live ROCm 6.2 `libggml-hip.so` to stem from `ieee_mode=1` forcing `v_max_f32 v0, v0, v0` `fcanonicalize` between every shuffle and `max`). Directly unblocks **`VATTN-LIMITER-1`** (`fattn-gqa-verify.cu:162,179`: 32 `ds_bpermute`s/chunk → 0 LDS, 0 nops via 4-way interleave) and **`C24-A3B-QUANT-Q81-MULTIROW`** (`quantize.cu:63-74`, `3.1 ms/step = 9.1%`), **provided** we restore `asm volatile`, eliminate `#32346`'s redundant `v_nop\n\tv_nop` via interleaving, and guard `sNaN` canonicalization on `fabsf`.
4. **Zero-GPU static occupancy/spill gate (`intake-3062` / `#32365`):** Caught `#32215`'s VGPR/SGPR spill regressions using Clang device-only YAML remarks (`-Xarch_device -fsave-optimization-record=yaml`, NOT `llvm-objdump`/`llvm-readelf`). Local ROCm 6.2 `clang-18` supports all 10 YAML remark keys natively, AND read-only `NT_AMDGPU_METADATA` ELF extraction from `libggml-hip.so` + `.co` blobs runs in `<1 s` with zero rebuild — giving `INF-48` / `INF-82` (`AKX-P1d T0`) a complete two-layer `gfx90a` static gate that closes `#32365`'s four CDNA2 blind spots (`NumAGPR`, `ScratchSize`, `BytesLDS`, `.co` blobs).

---

## 1. `intake-3052` (`ggml-org/llama.cpp#32215`) — HIP DPP `warp_reduce_sum`

### 1.1 Steering-Note Verification Audit

| Steering Claim | Verdict | Primary-Source Evidence & Forensic Nuance |
|---|---|---|
| Merged `2026-11-28`, commit `ec3dac2` | **CONFIRMED** | `mergedAt: 2026-11-28T14:28:55Z`, `mergeCommit: ec3dac26499ca2d5958d4560b4d76386d361b169`, 14 commits (authors `IMbackK` / Carl Philipp Klemm, `thelittlefireman`, co-author `JohannesGaessler`), approved by `thelittlefireman`, `pwilkin`, `JohannesGaessler`, `CISC`. |
| "HIP `warp_reduce_sum` via `__builtin_amdgcn_mov_dpp` instead of `ds_permute` (avoids LDS bridge)" | **OVERTURNED (stale vs merged head)** | The **Nov 13 PR body** states `__builtin_amdgcn_mov_dpp`, **but** commit `5f9b9dd` (Nov 21, following `thelittlefireman` review `discussion_r4566161511`) replaced `mov_dpp` with **`__builtin_amdgcn_update_dpp(value.i, value.i, dpp_ctrl, 0xf, 0xf, true)`** (`vendors/hip.h:314`). Furthermore, merged `warp_reduce_sum_impl` does **NOT** completely eliminate the LDS bridge in all modes: (1) `width == 32` uses **`__builtin_amdgcn_ds_swizzle(..., 0x401F)`** (`GGML_HIP_SWIZZLE_SWAP16`, commit `96818a3`, 1 LDS swizzle op vs 5 `ds_bpermute`s); (2) `width == 64 && !only_lane0_is_used` finishes with **`ggml_cuda_shfl(x, 63, 64)`** (1 `ds_bpermute` broadcast from lane 63); only `width <= 16` and `width == 64 && only_lane0_is_used` (`GGML_HIP_DPP_WAVE_ROR_1 = 0x13c`, commit `6372e01`) are 100% LDS-free. |
| "Claims any HIP version, all devices since `gfx803`, GCN/CDNA half-wave reductions" | **PARTIAL** | Verbatim in PR body. Verified on local **ROCm 6.2**: `/opt/rocm/include` has **zero** `__reduce_add_sync` (`ROCm/clr@340d6bb` landed `2024-11-25`, post-ROCm 6.2; `ROCm/rocm-systems@5e70580` only made it fast on `2026-07-17`), while `/opt/rocm/include/hip/amd_detail/amd_warp_functions.h:437-442` lowers every `__shfl_xor` to `__builtin_amdgcn_ds_bpermute`. `__builtin_amdgcn_update_dpp` IS present in ROCm 6.2 Clang (confirmed in `/opt/rocm/include/rocwmma/internal/dpp_impl.hpp:110`). However, half-wave `width == 32` on GCN/CDNA uses `ds_swizzle` (`0x401F`), not pure DPP `row_bcast:15`. |
| "MI100 (`gfx908`) `d32000`: llama 8B `tg64` Q4_0 `61.93->72.79 (1.18x)`, Q4_K_M `58.85->67.09 (1.14x)`, Q6_K `1.17x`, Q8_0 `1.05x`; qwen35 27B Q5_K_M `tg 1.02x`, `pp 1.03x`; `pp` mostly `1.00-1.07x`" | **PARTIAL (numbers confirmed, critical caveats)** | Every cited number matches the PR body table verbatim (`Q6_K 53.12->62.41 = 1.17x`, `Q8_0 50.25->52.71 = 1.05x`, `qwen35 27B Q5_K_M tg 21.35->21.73 = 1.02x`, `pp 558.33->577.42 = 1.03x`; across 19 models `pp1024@d32000` spans `0.99x` [`lfm2moe Q5_K_M`] to `1.07x` [`llama 8B Q6_K`]; `granite 3B Q8_0 tg64` regressed `55.63->54.47 = 0.98x`). **CRITICAL CAVEATS:** (1) All MI100 numbers were posted on **Nov 13 against commit 1** (`mov_dpp`, widths 32/64 only, zero call-site edits). **Zero post-rebase benchmarks exist for the final 14-commit merged code** (which added `width=2/4/8/16`, `update_dpp`, `ds_swizzle`, `only_lane0_is_used`, and edited 11 kernel files: `count-equal.cu`, `cross-entropy-loss.cu`, `fattn-vec.cuh`, `gated_delta_net.cu`, `lightning-indexer.cu`, `mmvf.cu`, `mmvq.cu`, `norm.cu`, `quantize.cu`, `ssm-scan.cu`, `wkv.cu`). (2) **CI `ubuntu-22-hip-quality-check` (`#32365`) FAILED** on merged head `256719d`: `thelittlefireman` reported VGPR/SGPR spill regressions; `pwilkin` + `IMbackK` merged anyway pending follow-up spill fixes. |
| "Reviewer: `warp_reduce_max` needs `asm volatile` to avoid spill cascades" | **CONFIRMED** | `thelittlefireman` (`issuecomment-6859274484`, Nov 13): LLVM interposes `mov` and `max` instructions leading to spill cascades because it cannot handle `fmax(dpp)`. Tracked in draft PR `#32346` (`intake-3061`). |
| "Measured MI100 only; DPP exists on `gfx90a`, so it should run on MI210 (unmeasured)" | **CONFIRMED** | Only MI100 (`gfx908`, CDNA1) has benchmark rows in `#32215`. A downstream reference (`Wizard815/mx-llama.cpp-Rocm10@47a5e24`) verified `gfx906` ROCm 6.4.1 `norm.cu` emits 1,260 DPP/swizzle ops and 0 `ds_bpermute`. Zero `gfx90a` measurement exists in the PR. |
| *(Unmentioned in steering)* Width-8 `row_ror:4` correctness bug fixed + `#32235` `mmvf.cu` race fix | **ADDED FINDING** | (1) Commit 2 used `row_ror:4` for `width=8`, which `thelittlefireman` proved crosses 8-lane subgroup boundaries within a 16-lane DPP row (returning `68` instead of `36` on `[1..16]`); fixed in `c83bcb2` via `GGML_HIP_DPP_ROW_HALF_MIRROR` (`0x141`), exact in **1 DPP op** because lanes `0..3` already hold identical quad sums after `quad_perm`. (2) Commit `a169f04` folded `#32235` (`if (tid % warp_size == 0)` around `buf_iw` writes in `mmvf.cu`). |

### 1.2 Exact Merged DPP Sequence & Bit-Level Verification on `gfx90a` (CDNA2 Wave64)

Merged primitives (`ggml/src/ggml-cuda/vendors/hip.h:297-325`, `ggml/src/ggml-cuda/common.cuh:520-564`):

```cpp
#define GGML_HIP_DPP_QUAD_PERM_1032  0x0b1 // quad_perm:[1,0,3,2]
#define GGML_HIP_DPP_QUAD_PERM_2301  0x04e // quad_perm:[2,3,0,1]
#define GGML_HIP_DPP_ROW_HALF_MIRROR 0x141 // row_half_mirror (mirrors 8-lane half-rows)
#define GGML_HIP_DPP_ROW_ROR_8       0x128 // row_ror:8       (rotates 16-lane rows by 8)
#define GGML_HIP_DPP_ROW_BCAST_15    0x142 // row_bcast:15, GCN/CDNA only
#define GGML_HIP_DPP_ROW_BCAST_31    0x143 // row_bcast:31, GCN/CDNA only
#define GGML_HIP_DPP_WAVE_ROR_1      0x13c // wave_ror:1,   GCN/CDNA only
#define GGML_HIP_SWIZZLE_SWAP16      0x401F // ds_swizzle BitMode: xor=16, or=0, and=31
```

All DPP steps invoke `__builtin_amdgcn_update_dpp(value.i, value.i, dpp_ctrl, 0xf, 0xf, true)`:
- `row_mask=0xf`, `bank_mask=0xf`: all 4 rows and 4 banks write; passing `old=value.i` avoids LLVM `poison` from `mov_dpp`, enabling `GCNDPPCombine` to fold into `v_add_f32_dpp` / `v_add_u32_dpp`.
- `bound_ctrl=true`: verified in local ROCm 6.2 `/opt/rocm/include/rocwmma/internal/dpp_impl.hpp:110-116` (`BoundCtrl=true` fills `0` on out-of-bounds source indices, equivalent to ISA `bound_ctrl:0`).

**Exact 64-lane reduction trace (`R0=sum(0..15)`, `R1=sum(16..31)`, `R2=sum(32..47)`, `R3=sum(48..63)`):**
1. **`width >= 2`** (`0x0b1` `quad_perm:[1,0,3,2]`): sums adjacent pairs `(2k, 2k+1)`. Exact for `width=2`.
2. **`width >= 4`** (`0x04e` `quad_perm:[2,3,0,1]`): sums quad halves; every lane in quad `q` holds `Q_q`. Exact for `width=4`.
3. **`width >= 8`** (`0x141` `row_half_mirror`): swaps lanes `0..3` with `7..4` (and `8..11` with `15..12`). Because lanes `0..3` all hold `Q_0` and `4..7` all hold `Q_1`, reversing within a quad is a no-op — all 8 lanes in each half-row get `Q_0 + Q_1` in **1 DPP op**. Exact for `width=8`.
4. **`width >= 16`** (`0x128` `row_ror:8`): rotates each 16-lane row by 8; every lane in Row `r` holds `R_r`. Exact for `width=16`.
5. **`width == 32`** (`ds_swizzle 0x401F`): BitMode `lane' = (lane & 31) ^ 16` independently inside `[0..31]` and `[32..63]`. Every lane in `[0..31]` gets `R0+R1`; every lane in `[32..63]` gets `R2+R3`. Works identically on wave32 RDNA and wave64 CDNA2 (1 LDS swizzle + `lgkmcnt(0)` vs 5 `ds_bpermute`s).
6. **`width == 64`** (CDNA/GCN wave64 only; gated by `width <= ggml_cuda_get_physical_warp_size()`):
   - `row_bcast:15` (`0x142`, `bound_ctrl=true`): Row 0 gets `+0` (`R0`), Row 1 gets `+lane15` (`R0+R1`), Row 2 gets `+lane31` (`R1+R2`), Row 3 gets `+lane47` (`R2+R3`).
   - `row_bcast:31` (`0x143`, `bound_ctrl=true`): Rows 0–1 get `+0`, Row 2 gets `R0+2R1+R2`, **Row 3 (lanes `48..63`, incl. lane 63) gets `R0+R1+R2+R3 = sum(0..63)`**.
   - `only_lane0_is_used == true`: `wave_ror:1` (`0x13c`) rotates full 64-lane wave right by 1 so **lane 0 receives lane 63** (100% pure DPP, 0 LDS ops).
   - `only_lane0_is_used == false`: `ggml_cuda_shfl(x, 63, 64)` → **still 1 `ds_bpermute` LDS bridge op**.

**Three MI210 (`gfx90a`) refinements over upstream `#32215`:**
1. **Eliminate the last `ds_bpermute` for `width == 64 && !only_lane0_is_used`:** ROCm 6.2 `amd_warp_functions.h:124-128` lowers `__shfl(x, 63, 64)` to `__builtin_amdgcn_ds_bpermute`. Replacing it on GCN/CDNA with **`__builtin_amdgcn_readlane(x, 63)`** (`v_readlane_b32` into an SGPR with constant uniform lane 63) broadcasts `sum(0..63)` to all 64 lanes with **zero LDS traffic**.
2. **Subgroup-lane-0 invariant hazard in `only_lane0_is_used`:** Call sites in `#32215` — `quantize.cu:262` (`warp_reduce_sum<32, true>`), `quantize.cu:271` (`warp_reduce_sum<8, true>`), `gated_delta_net.cu:136` (`warp_reduce_sum<lanes_per_col, true>`) — read **every subgroup's lane 0** (`lane % width == 0`: `{0,32}`, `{0,16,32,48}`, `{0,8,...}`), not solely wave lane 0. Safe today because `only_lane0_is_used` branches only under `if constexpr (width == 64)`, where wave lane 0 == subgroup lane 0; any future `width == 32` `only_lane0_is_used` shortcut MUST preserve subgroup lane 0 (`{0, 32}`).
3. **`gfx90a` 2-cycle DPP hazard & spill cascades:** Back-to-back DPP ops reading a just-written VGPR on `gfx90a` require **2 wait states (`s_nop 1`)**. Single-chain `update_dpp` causes LLVM to insert 6× `s_nop 1` (12 wasted issue cycles for `width=64`) and tripped CI `#32365` VGPR/SGPR spill regressions. C23's hand-interleaved inline asm (`mmvq.cu:32-90`, `quantize.cu:125-133`) interleaves 2–4 independent accumulators (`value`/`gate`, `amax`/`sum`, `rmax[0..3]`), hiding the 2-cycle hazard completely.

### 1.3 Exact `C23` (`5b1b1b733`) Subsystem Audit & Transfer Check (MI210 + Zen 5)

| Subsystem in `C23` (`5b1b1b733`) | Current Reduction Implementation | Does `#32215` Help MI210 (`gfx90a`)? |
|---|---|---|
| `common.cuh:433-555` & `vendors/hip.h` | Pure `__shfl_xor_sync` (`ds_bpermute` on ROCm 6.2); zero DPP helpers | **YES — high-value shared primitive** (with `readlane(63)` upgrade + `#32365`/ELF spill gate). |
| `mmvq.cu:13-90, 1555-1579` (`Q4_K`, `Q6_K`, `Q8_0` quadrow) | **ALREADY SUPERIOR** custom `gfx90a` interleaved inline-asm DPP (`reduce_q4_K_halfwave_gfx90a`, `reduce_q6_K_wave_gfx90a`, `dpp_q8_0_quadrow_reduce` — 0 LDS, interleaved `value`/`gate`). | **NO — DO NOT overwrite**; C23's custom paths beat `#32215`. |
| `mmq-q8-wvsk.cu:144,265-270` & `mmq-q8-w8.cu:156,311-316` | **ALREADY SUPERIOR** 6-op 64-lane DPP (`row_shr:8/4/2, wave_shr:1, row_bcast:15/31`), lane 63 stores directly (0 `wave_ror:1`, 0 `ds_bpermute`). | **NO** (`q8wv`/`q8w8` optimal; note `q8wv_quantize` `L116` still uses `__shfl_xor` for `fmaxf` width=32). |
| `quantize.cu:117-151` (`quantize_q8_1_1d`, `ne1==1`) | Custom `gfx90a` 3× `ds_swizzle` (`16,8,4`) + interleaved inline-asm DPP (`quad_perm`). | **MINOR** — upgrades 3 `ds_swizzle`s down to 1 `ds_swizzle` (`0x401F`) + 4 interleaved DPP pairs. |
| **`quantize.cu:63-74` (multi-row `quantize_q8_1`, `ne1>1`)** | **STILL `__shfl_xor_sync`** (`warp_reduce_max<32>` + 1–2× `warp_reduce_sum<32>` = 10–15 `ds_bpermute`s/block!). Tracked in **`C24-A3B-QUANT-Q81-MULTIROW`** (`3.1 ms/step = 9.1%` of A3B GPU verify!). | **HIGH VALUE!** Pair `#32215` DPP sum + `#32346` `asm volatile` `v_max_f32_dpp` interleaved (and delete dead `sum=xi` per `#31247` audit). |
| **`fattn-gqa-verify.cu:162,179` (`gv_fattn`)** | **STILL inline `__shfl_xor(..., off, 64)`** for `off=1,2,4,8` (`rmax[4]` + `rsum` = **32 `ds_bpermute`s per 16-key chunk**!). Top suspect in **`VATTN-LIMITER-1`** (`rocm-kernel-authoring.md:136`). | **HIGH VALUE!** Width-16 pure DPP interleaved across `v=0..3` (`v_max_f32_dpp` + `v_add_f32_dpp`) eliminates all 32 `ds_bpermute`s/chunk with 0 nops! |
| **`mmvq.cu:1715` (`mul_mat_vec_q_moe`, A3B `MUL_MAT_ID`) & `L1582` (generic `mul_mat_vec_q`)** | **STILL `warp_reduce_sum<warp_size>`** (`6 × ds_bpermute`/row on A3B MoE MMVQ & non-Q4K/Q6K/quadrow MMVQ). | **HIGH VALUE** for A3B MoE GPU decode/verify & Q8_0 w2–4 / IQ4_XS MMVQ. |
| **`mmvf.cu:308-338`** (A3B F32 router `MMVF_CHUNK=8`) | **STILL `warp_reduce_sum<warp_size>`** + **LIVE `#32235` unguarded `buf_iw` write bug** (`L317`). | **MEDIUM-HIGH VALUE** — accelerates A3B F32 router + closes 64-lane LDS collision. |
| **`gated_delta_net.cu:660-778`** (stock recurrent, A3B `K=1` decode) | **STILL `warp_reduce_sum<warp_size>`** (`gdn_rows_sum16` `L866` & `gdn_fu_sum8x2` `L1240` use DPP, but `GDN_FUSED_K1` defaults OFF on C19+, so A3B `K=1` hits `L660-778`). | **MEDIUM VALUE** — directly addresses `intake-2962` M1 trigger. |
| `fattn-vec.cuh:290,461,499,508`, `fattn-tile.cuh:647,660,1003`, `topk-moe.cu:32,49,256`, `norm.cu:224-242`, `mmq-q8-mf.cu:926,2158` | **STILL `warp_reduce_sum` / `warp_reduce_max`** (`__shfl_xor_sync`). | **MEDIUM VALUE — MUST gate with `#32365`/ELF spill check** (`fattn-vec.cuh` already carries a 144 B private frame in `FATTN-VEC-PRIVATE-TRAFFIC`, 5.76 ms ceiling!). |

- **Complementarity with `AKX-WAVE64-REDUCE-CODEGEN` (`autokernel-akx-program.md:91`, `intake-3040`):** TileLang v0.1.16 skips LDS workspaces when a reduction fits inside one wave64; `#32215` + `readlane(63)` removes the LDS bridge (`ds_bpermute`) from the intra-wave reduction itself, making single-wave wave64 reductions truly zero-LDS.
- **Zen 5 EPYC 9655 Transfer (AVX-512, 485.9–539.3 GB/s DDR5-5600):** No DPP hardware exists on x86 and `#32215` touches zero CPU files. The underlying principle (register-file lane permutations, zero L1D/stack bridge traffic, lane-0-only epilogues) maps to ZMM in-register horizontal reductions (`vextractf64x4`/`vextractf32x4`/`vpermilps`/`vshufps`) and 4-row/8-row parallel transposes (`hsum_float_4`/`hsum_float_8`), already standard in `iqk`/`ggml-cpu`. No CPU code change follows.

---

## 2. `intake-3073` (`ggml-org/llama.cpp#32235`) — MMVF Concurrent Shared-Memory Write Fix

### 2.1 Defect, Sanitizer Proof & Load-Bearing Role Under HIP DPP

Patch (`+7/-4` in `ggml/src/ggml-cuda/mmvf.cu`, approved by `am17an`, closed `2026-11-23` as folded into `#32215` `a169f04`):

```cpp
if (block_size > warp_size) {
    // one write per warp
    if (tid % warp_size == 0) {
        buf_iw[tid/warp_size] = sumf[j];
        if constexpr (has_fusion) {
            if (use_gate) {
                buf_iw_gate[tid/warp_size] = sumf_gate[j];
            }
        }
    }
    __syncthreads();
```

- **Sanitizer verification (`mercant1982`, CMP 170HX SM80, CUDA 13.0.88, Compute Sanitizer 2025.3.1):** Under `--racecheck-detect-level info --print-level info`, the reverted 128-thread arm emitted identical-data WAW hazards (capped at 12 reports); the PR arm emitted **0** (32-thread controls clean in both; memcheck/synccheck pass; host-reference outputs identical). As `am17an` noted, on pre-DPP `master` (where xor-butterfly broadcasts identical values to all lanes), same-address stores from one warp are well-defined with 0 default hazards.
- **Why MANDATORY once `#32215` lands:** `#32215` changes `mmvf.cu`'s warp reduction to `warp_reduce_sum<warp_size, /*only_lane0_is_used=*/(block_size > warp_size || ncols_dst == 1)>(sumf[j])`. On CDNA2 wave64, `GGML_HIP_DPP_WAVE_ROR_1` (`0x13c`) places the full 64-lane sum **exclusively in lane 0** while lanes `1..63` retain partial sums. Without `if (tid % warp_size == 0)`, lanes `1..63` silently clobber `buf_iw[tid/warp_size]` and **corrupt every `block_size > 64` MMVF output**.

### 2.2 Verification in `C23` (`5b1b1b733`) & MI210 Served Hit Paths

- **Confirmed PRESENT in `C23` (`5b1b1b733:ggml/src/ggml-cuda/mmvf.cu:316-325`):** Pure `-46`-line offset vs upstream `L362-371` (**100% byte-for-byte clean 1-hunk cherry-pick**, zero conflicts).
- **MI210 wave64 geometry (`mmvf.cu:430-451`, `common.cuh:72,77`):** On `gfx90a` (`cc = 0x100090a < GGML_CUDA_CC_RDNA1`), `warp_size = 64` and `max_block_size = 128`. For every tensor with `K = ne00 > 128`, `block_size_best = 128 > 64`, always entering `mmvf.cu:316` and serializing a **64-lane same-address LDS write-collision** across CDNA2's 32-bank LDS.

| Served / Candidate MI210 Model (GGUF Verified) | 2D+ Float Matmul Tensors | Hits `mmvf.cu:316` (`block_size=128 > 64`) on MI210? |
|---|---|---|
| **`Qwen3.6-35B-A3B-MTP-Q8_0.gguf`** (37.8 GB, live frontdoor/coder) | **41 × `F32` MoE routers** `blk.0..40.ffn_gate_inp.weight` `(2048, 256)` (`K = 2048`) | **YES — EVERY DECODE & VERIFY STEP!** Runs `mmvf.cu` directly for `ne11 <= 8` AND at `9 <= ne11 <= 16` via **`AK-A3B-VERIFY-CHUNK` (`GGML_HIP_MMVF_CHUNK=8`, default ON in C20+ at `ggml-cuda.cu:2102`, cutting router latency ~114 → ~11 µs/layer = ~4.4 ms/step, +8.2% served A3B `np4+MTP`)**. |
| **`LightOnOCR-2-1B-bbox-mmproj-F16.gguf`** (0.82 GB, live vision OCR) | **172 × `F16` projections** (`(1024,1024)`, `(1024,4096)`, `(4096,1024)`) | **YES** for small-batch / fused `ncols_dst=1` F16 projections (`K >= 1024`). |
| **`Qwen3.8-27B-Q8_0.gguf`** + **`DFlash2-Q8_0`** | All linear weights are `Q8_0` | **NO** for linear matmuls (`mmvq`/`q8wvsk`/`q8mf`/`mmq`). |
| **Hybrid GPU `Q38FN` (`UD-IQ4_XS`) / `DS41` (`MXFP4`)** | `Q38FN`: **144 × `F32`** (`ffn_gate_inp` `(2560,512)`, `hc_*_inject` `(10240,4)`); `DS41`: **139 × `F16`/`F32`** (`ffn_gate_inp` `(5120,384)`, `hc_*_fn` `(20480,24)`) | **YES** whenever non-expert layers run on MI210 (`K = 2560..20480`). |

---

## 3. `intake-3061` (`ggml-org/llama.cpp#32346`) — HIP DPP `warp_reduce_max`

### 3.1 Exact Inline-ASM Sequence, Strided Support & Masks (`pr_32346.diff`)

Open Draft PR (`18` commits, head `bdfdc3d0e`, `+90/-39` across `common.cuh`, `fattn-common.cuh`, `fattn-mma-f16.cuh`, `fattn-vec.cuh`, `quantize.cu`). Signature:

```cpp
template<int width = WARP_SIZE, bool only_lane0_is_used = false, int stride = 1>
__device__ __forceinline__ float warp_reduce_max(float x);
```

- **Stage ordering & exact ISA (`common.cuh:626-699`, `offset_first = width * stride / 2`):**
  1. `stride == 1 && offset_first >= 1`: `v_max_f32_dpp %0, %0, %0 quad_perm:[1,0,3,2]`
  2. `stride <= 2 && offset_first >= 2`: `v_max_f32_dpp %0, %0, %0 quad_perm:[2,3,0,1]`
  3. `stride <= 8 && offset_first >= 8` *(ordered BEFORE offset 4)*: `v_max_f32_dpp %0, %0, %0 row_ror:8`
  4. `stride <= 4 && offset_first >= 4`:
     - If `offset_first >= 8`: `v_max_f32_dpp %0, %0, %0 row_ror:4` *(exact for XOR-4 only because `row_ror:8` already equalized `{k, k+8}` within each 16-lane row, preserving strided `stride=2,4` groups!)*
     - Else if `stride == 1` (`width == 8`): `v_max_f32_dpp %0, %0, %0 row_half_mirror`
     - Else (`width=4,stride=2` or `width=2,stride=4`): falls back to `fmaxf(x, ggml_cuda_shfl_xor(x, 4, width*stride))` (`row_half_mirror` reverses quad lane order and breaks strided groups).
  5. **`width == 16, stride == 1`**: 4 pure DPP ops, **0 LDS ops**.
  6. **`width == 32` (or strided `offset_first == 16`)**: adds `fmaxf(x, ggml_hip_swizzle<GGML_HIP_SWIZZLE_SWAP16>(x))` (1 `ds_swizzle 0x401F` LDS op; works on both wave32 RDNA and wave64 CDNA2).
  7. **`width == 64 && stride == 1`** (CDNA/GCN wave64 only):
     ```cpp
     asm(
         "v_nop\n\tv_nop\n\tv_max_f32_dpp %0, %0, %0 row_bcast:15 row_mask:0xa\n\t"
         "v_nop\n\tv_nop\n\tv_max_f32_dpp %0, %0, %0 row_bcast:31 row_mask:0xc"
         : "+v"(x));
     if constexpr (only_lane0_is_used) {
         return ggml_hip_dpp_update<GGML_HIP_DPP_WAVE_ROR_1>(x);
     } else {
         return ggml_cuda_shfl(x, 63, 64);
     }
     ```
     **Why `row_mask:0xa` & `row_mask:0xc` are load-bearing:** Unlike `sum` (where `bound_ctrl:0` supplies identity `0.0f`), **`0.0f` is NOT an identity for `max` on negative floats** (`max(-5.0, 0.0) = 0.0` corrupts softmax logits!). `row_mask:0xa` (`0b1010`, rows 1 & 3 only) keeps rows 0 (`M0`) and 2 (`M2`) intact while computing row 1 = `max(M1, lane15=M0)` and row 3 = `max(M3, lane47=M2)`; `row_mask:0xc` (`0b1100`, rows 2 & 3 only) updates row 3 = `max(max(M2,M3), lane31=max(M0,M1)) = max(0..63)`.
  8. **Strided `offset_first == 32` (`width*stride == 64, stride > 1`)**: falls back to `fmaxf(x, ggml_cuda_shfl_xor(x, 32, width*stride))`.
- **Call-site edits:** `fattn-common.cuh:407` (`quantize_q8_1_to_shared`), `fattn-mma-f16.cuh:715,808,1642` (strided max), `fattn-vec.cuh:330,356-367` (strided max + `V_rows[]` precomputation), `quantize.cu:421,525` (`quantize_mmq_mxfp4`, `quantize_mmq_q8_1`; does **NOT** edit `quantize_q8_1`).

### 3.2 Empirical Proof of LLVM `GCNDPPCombine` Failure & IEEE-754/NaN Analysis on Live `gfx90a` Binary

Disassembly of `_ZL13quantize_q8_1PKfPvlllllj15HIP_vector_typeIjLj3EE` in `/mnt/raid0/llm/kernels/production/gpu/libggml-hip.so` (ROCm 6.2 `clang-18`, `gfx90a`):

- **Kernel descriptor (`quantize_q8_1.kd`):** `COMPUTE_PGM_RSRC1 = 0x00af00c1` → **`ieee_mode = 1`**, `dx10_clamp = 1`, `float_mode = 0xf0` (FP32/FP16/FP64 denormals enabled, RNE).
- **Disassembly (`0xB330–0xB418`):**
  ```asm
  v_and_b32_e32   v0, 0x7fffffff, v1   ; fabsf(xi) — bitwise; does NOT quieten sNaN!
  ds_bpermute_b32 v0, v6, v0           ; untyped b32 shuffle
  v_max_f32_e64   v7, |v1|, |v1|       ; fcanonicalize(|v1|)
  s_waitcnt       lgkmcnt(1)
  v_max_f32_e32   v0, v0, v0           ; <-- fcanonicalize shuffled operand BEFORE EVERY max!
  v_max_f32_e32   v0, v7, v0           ; actual max
  ```
- **Root cause of spill cascades:** `fmaxf` lowers to `llvm.maxnum.f32`, and `update_dpp`/`ds_bpermute` returns an untyped `b32`. Under `ieee_mode=1` (and without `-ffast-math`, which `ggml-hip/CMakeLists.txt:291` intentionally omits to preserve `-INFINITY` masking), LLVM cannot prove the shuffled float is not an `sNaN` and inserts `v_max_f32 v_tmp, v_tmp, v_tmp` (`fcanonicalize`) before every max. That intervening instruction blocks `GCNDPPCombine` from folding `update_dpp` into `v_max_f32_dpp`, keeps `v_tmp` live across unrolled chains, and triggers VGPR spill cascades.

| Input Pair | C99 `fmaxf` (`llvm.maxnum.f32`) | Bare `v_max_f32_dpp` (`ieee_mode=1`) | Identical? |
|---|---|---|---|
| Finite `a, b` (incl. `±INFINITY`) | `max(a, b)` | `max(a, b)` | **YES** |
| `qNaN` and finite / `±INF` | returns non-NaN operand | returns non-NaN operand | **YES** |
| `qNaN` and `qNaN` | `qNaN` | `qNaN` | **YES** |
| **`sNaN` and finite / `±INF`** | quietens `sNaN` first → **returns finite** | **`ieee_mode=1` propagates `qNaN`!** | **NO — diverges on raw un-canonicalized `sNaN`!** |
| `-0.0` and `+0.0` | C99 unspecified (`+0.0` IEEE-754-2019) | `+0.0` (canonicalized) | **SAFE** (`fabsf >= +0.0`; softmax insensitive) |

### 3.3 Four MI210 (`gfx90a`) Fixes Required When Porting `#32346` + Target Blueprints

1. **Restore `asm volatile` (REJECT commit `ccdc7e8` bare `asm`):** `v_max_f32_dpp` has implicit cross-lane dataflow invisible to LLVM's per-lane SSA graph; non-`volatile` `asm` allows hoisting/sinking/CSE across divergent `EXEC`-mask branches (`if (tile_active)`, `if (i0 >= ne0)`). Always use `asm volatile` (matching C23 `quantize.cu:125` and `mmvq.cu:32-90`).
2. **Eliminate `v_nop\n\tv_nop` (8 wave64 VALU cycles/stage!):** On `gfx90a`, VALU-write → DPP-read requires 2 wait states (`s_nop 1`), whereas two `v_nop`s burn 2 VALU issue slots. Interleaving 2 independent chains (`amax` & `sum`) drops this to `s_nop 0`; interleaving 4 chains (`rmax[0..3]`) drops wait states to **zero**.
3. **Replace `ggml_cuda_shfl(x, 63, 64)` with `__builtin_amdgcn_readlane(x, 63)`** for `width == 64 && !only_lane0_is_used` (0 LDS ops).
4. **Do NOT blindly port `#32346`'s `fattn-vec.cuh:356-367` `V_rows[]` precomputation:** Audit against **`FATTN-VEC-PRIVATE-TRAFFIC`** (144 B private frame) via the static gate first.

**Optimal MI210 C24 Target Blueprints:**
- **`fattn-gqa-verify.cu:162,179` (`VATTN-LIMITER-1`, `gv_fattn`):** `S[nb][v]*scale + mv` + `fmaxf` (`L157-158`) already canonicalizes every `rmax[v]` (`sNaN` impossible → bare `v_max_f32_dpp` is 100% bit-identical to `fmaxf`). Width-16 pure DPP (`quad_perm:[1,0,3,2]`, `quad_perm:[2,3,0,1]`, `row_ror:8`, `row_ror:4`), **interleaved across `v = 0..3`** in one `asm volatile` block (`v_max_f32_dpp` for `rmax[0..3]`, then `v_add_f32_dpp` for `rsum[0..3]`): **32 `ds_bpermute`s/chunk → 0 LDS ops, 0 `v_nop`s, 0 `s_nop`s**.
- **`quantize.cu:63-74` (`C24-A3B-QUANT-Q81-MULTIROW`, `3.1 ms/step = 9.1%` of A3B GPU verify):** Because `amax = fabsf(xi)` is bitwise `v_and_b32 0x7fffffff` (does NOT quieten `sNaN`), execute the width-32 `ds_swizzle 0x401F` + `fmaxf` step **FIRST** (canonicalizing `amax` for 100% exact `sNaN` semantics!), then run the 4 DPP stages (`quad_perm_1032`, `quad_perm_2301`, `row_ror:8`, `row_ror:4`) interleaved with `v_add_f32_dpp` (when `sum` is actually needed — note `intake-3081` audit shows `Q8_0` needs NO sum reduction at all!) — eliminating 9/10 `ds_bpermute`s and upgrading `quantize_q8_1_1d` (`L118-133`) from 3 `ds_swizzle`s down to 1.
- **Zen 5 EPYC 9655 Transfer:** No x86 DPP equivalent; AVX-512 `vmaxps` follows x86 `src2`-on-NaN semantics (handled by existing `ggml-cpu`). No CPU code change follows.

---

## 4. `intake-3062` (`ggml-org/llama.cpp#32365`) — HIP Zero-GPU Static Occupancy/Spill Gate

### 4.1 Static-Analysis Mechanism (Critical Fact Correction)

**CORRECTION:** `#32365` (`+821/-142`, merged `2026-11-26` `fd4b137e3`, 14 unit tests in `scripts/hip/test_gcn_cdna_metrics.py`) does **NOT** invoke `llvm-objdump`, `llvm-readelf`, or parse `.amdgpu.metadata` ELF notes. It consumes **Clang device-only YAML optimization records (`*.opt.yaml`)** from the AMDGPU `kernel-resource-usage` remark pass:

1. **Preflight probe (`Validate HIP resource remarks`):** Compiles a 2-line `probe.hip` with:
   ```bash
   "$(hipconfig -l)/clang" -x hip --offload-arch=gfx908 -O2 -c probe.hip -o probe.o \
     -Rpass-analysis=kernel-resource-usage --save-temps \
     -Xarch_device -fsave-optimization-record=yaml \
     -Xarch_device -foptimization-record-passes=kernel-resource-usage
   ```
   and verifies `NumVGPR`, `Occupancy`, `VGPRSpill`, `SGPRSpill` appear in `probe.opt.yaml` before launching the build.
2. **Metrics build (`rocm/dev-ubuntu-22.04:7.2.1`, `-DGPU_TARGETS=gfx908`, `-DGGML_HIP_EXPORT_METRICS=On` — option already exists in C23 `ggml/src/ggml-hip/CMakeLists.txt:287-289`):**
   - **`-Xarch_device` is mandatory** (`0be5df8`): without it Clang writes host and device remarks to the same `.opt.yaml` path, clobbering device records.
   - **`CCACHE_DISABLE=1` is mandatory** (`2af2b45`): `ccache` does not cache `.opt.yaml` sidecars.
3. **HF Buckets `HEAD^1` baseline cache:** Archives `build/ggml/src/ggml-hip/**/*.opt.yaml` to `hf://buckets/ggml-org/cache/llama.cpp/hip-quality-check-yaml-device-rocm-7.2.1-gfx908-${SHA}.tar.gz` (30-day prune) on `master`, restoring `HEAD^1` on PRs.
4. **CLI (`scripts/hip/gcn-cdna-metrics.py`) & 5 rules (`L292-302`):**
   - `vgpr <dir_or_yaml>` · `compare <base> <pr> [-t TOL] [--ignore FILE] [--dump deltas.tsv]` · `report <deltas.tsv> -o report.md`
   - Rules: `vgpr_limit` (`blocking`: `vgprs + vgpr_spill > 256`, 24 hardcoded mangled `IGNORED_VGPR` symbols), `vgpr_spill_increase` (`blocking`), `sgpr_spill_increase` (`blocking`; author noted on Nov 24 `fattn` SGPR spills may need allowlisting), `occupancy_vgpr_increase` (`blocking`: `pr_occ < base_occ - tol && pr_vgprs > base_vgprs`), `occupancy_drop` (`warning`, exit 0).
   - Minor formatting bug (`gcn-cdna-metrics.py:578-582`): prints `'The baseline value for total VGPRs is the 256-register threshold.'` *above* `## Total VGPRs` (visually dangling under `## SGPRs Spill improvements`, which confused `IMbackK` on `#32215`).

### 4.2 Empirical Local ROCm 6.2 Verification & Four `gfx90a` Blind Spots

**Verified directly in `/opt/rocm/llvm/bin/clang-18` (`roc-6.2.0`):** Local ROCm 6.2 `clang-18` supports `-fsave-optimization-record=yaml`, `-foptimization-record-passes=kernel-resource-usage`, and emits **all 10 `kernel-resource-usage` YAML remark keys**: `FunctionName`, `NumSGPR`, `NumVGPR`, `NumAGPR`, `ScratchSize`, `DynamicStack`, `Occupancy`, `SGPRSpill`, `VGPRSpill`, `BytesLDS`.

| Blind Spot in Upstream `#32365` | Why It Fails on MI210 (`gfx90a`, CDNA2) | Required Fix for C24 Gate (`INF-48` / `INF-82`) |
|---|---|---|
| **1. Ignores `NumAGPR` & hardcodes `gfx908` 256-VGPR ceiling** | `gfx90a` uses a **unified 512-reg VGPR+AGPR file** (`total = alignUp(NumVGPR,4) + NumAGPR <= 512`, `NumVGPR <= 256`, `NumAGPR <= 256`). Adding AGPRs in MFMA kernels can cut occupancy 4 → 2 waves/SIMD while `NumVGPR` stays flat (`#32365` downgrades to warning!). | Parse `NumAGPR` + `NumSGPR`; compute `total_unified_vgprs = alignUp(vgprs, 4) + agprs`; block occupancy drops whenever `vgprs`, `agprs`, OR `sgprs` rise. Target `-DGPU_TARGETS=gfx90a`. |
| **2. Ignores `ScratchSize` (`[bytes/lane]`) & `DynamicStack`** | Local-array private spills (e.g. **`FATTN-VEC-PRIVATE-TRAFFIC` 144 B frame**) yield **`ScratchSize > 0` with `VGPRSpill == 0`** — 100% invisible to `#32365`! | Parse `ScratchSize` + `DynamicStack`; add `scratch_size_increase` (blocking on hot served kernels, warning elsewhere) and `dynamic_stack_introduced` (blocking). |
| **3. Ignores `BytesLDS` (`[bytes/block]`)** | MI210 has 64 KB LDS/CU; crossing 32 KB halves max WGs/CU (2 → 1) with zero VGPR change! | Parse `BytesLDS`; flag/block LDS tier crossings (`>16 KB`, `>32 KB`, `>64 KB`). |
| **4. Requires `CCACHE_DISABLE=1` full rebuild & misses `.co` blobs / `libggml-hip.so`** | Blind to embedded precompiled `.co` code objects (`fa-asm-gfx90a`, `topk-asm-gfx90a`, `ck-fmha-gfx90a`) and cannot audit already-built DSOs (`kernels/production/gpu/libggml-hip.so`) for `INF-82` `AKX-P1d T0`. | **Hybrid 2-Layer zero-GPU gate** combining `<1 s` `NT_AMDGPU_METADATA` ELF diffing with single-TU `.opt.yaml` attribution! |

### 4.3 Two-Layer Zero-GPU Adoption Blueprint (`INF-48` / `INF-82`)

Empirically verified read-only extraction of `NT_AMDGPU_METADATA` from `/mnt/raid0/llm/kernels/production/gpu/libggml-hip.so` (`__CLANG_OFFLOAD_BUNDLE__` → `EM_AMDGPU` ELF → `llvm-readelf --notes`, `<1 s`, ccache-compatible), yielding exact per-kernel `.vgpr_count`, `.agpr_count`, `.sgpr_count`, `.vgpr_spill_count`, `.sgpr_spill_count`, `.private_segment_fixed_size`, `.group_segment_fixed_size`, `.max_flat_workgroup_size`, `.wavefront_size`, `.uses_dynamic_stack`:

- **Layer 1 (`INF-82` `AKX-P1d T0` post-link DSO gate, `<1 s`, zero rebuild):** Diff `NT_AMDGPU_METADATA` of candidate `libggml-hip.so` + `.co` blobs against `C23` (`5b1b1b733`), computing exact `gfx90a` theoretical occupancy `min(floor(512 / alloc_unified_vgprs), sgpr_waves, floor(64KB / lds) * wg_waves, 8)`. Gate every C24 fold (`C24-A3B-QUANT-Q81-MULTIROW`, `C24-RF7-TAIL-FIX`, `C24-TAILFUSE2-REHAB`, `C24-I8PC-DIRECT-F16-PREFILL`, `#32215`/`#32346` DPP ports) before booking MI210 GPU compute.
- **Layer 2 (`INF-48` single-TU dev loop):** Run `-Xarch_device -fsave-optimization-record=yaml -Xarch_device -foptimization-record-passes=kernel-resource-usage` on individual modified `.cu` TUs (extended to all 10 keys + demangled-stem allowlists) for exact `DebugLoc.{File,Line}` attribution.

---

## 5. Derived-Actionables Ledger

| Action ID | Source Entry | Proposed Concrete Action | Target Owning Handoff | Hardware Scope | Proposed Disposition |
|---|---|---|---|---|---|
| **DA-DPP-1** | `intake-3062` (`#32365`) | Build the 2-layer zero-GPU `gfx90a` static kernel resource gate: Layer 1 `<1 s` `NT_AMDGPU_METADATA` diff on `libggml-hip.so` + `.co` (`NumVGPR`, `NumAGPR`, `NumSGPR`, `VGPRSpill`, `SGPRSpill`, `ScratchSize`, `DynamicStack`, `BytesLDS`, exact 512-reg unified occupancy); Layer 2 single-TU `.opt.yaml` helper with demangled allowlists. | `rocm-kernel-authoring.md` (`INF-48`) & `autokernel-akx-program.md` (`INF-82` `AKX-P1d T0`) | MI210 (`gfx90a`), zero GPU runtime | **Adopt pattern (P0)** — prerequisite gate before C24 DPP & FA folds |
| **DA-DPP-2** | `intake-3073` (`#32235`) | Cherry-pick `+7/-4` `if (tid % warp_size == 0)` lane-0 `buf_iw` / `buf_iw_gate` store guard into `C23/C24` `mmvf.cu:316-325` (100% clean 1-hunk patch). | `rocm-kernel-authoring.md` (`INF-48`) / `kernel-champion-and-promotion.md` | MI210 (`gfx90a`) — live on all 41 A3B F32 routers (`MMVF_CHUNK=8`) & LightOnOCR F16 | **Immediate zero-risk cherry-pick (P0)** — mandatory prerequisite for `#32215` `mmvf.cu` |
| **DA-DPP-3** | `intake-3052` (`#32215`), `intake-3061` (`#32346`) | Port shared `vendors/hip.h` + `common.cuh` DPP `warp_reduce_sum` (upgraded with `__builtin_amdgcn_readlane(x, 63)` for `width==64 && !only_lane0_is_used`) and `asm volatile` `warp_reduce_max` (interleaved / `s_nop 1`, NO bare `asm`, NO `v_nop\n\tv_nop`), preserving C23's superior custom `mmvq.cu`/`q8wv`/`q8w8` paths. Gate with DA-DPP-1 before GPU timing. | `rocm-kernel-authoring.md` (`INF-48`) | MI210 (`gfx90a`) — hits `mul_mat_vec_q_moe`, `mmvf.cu`, `gated_delta_net.cu:660-778`, `norm.cu`, `topk-moe.cu` | **Adopt & refine (P1)** — pair with DA-DPP-1 spill gate |
| **DA-DPP-4** | `intake-3061` (`#32346`), `intake-3052` (`#32215`) | Implement 4-way interleaved width-16 `asm volatile` `v_max_f32_dpp` + `v_add_f32_dpp` in `fattn-gqa-verify.cu:162,179` (`VATTN-LIMITER-1`: 32 `ds_bpermute`s/chunk → 0 LDS, 0 nops; pre-canonicalized logits). | `rocm-kernel-authoring.md` (`VATTN-LIMITER-1`) | MI210 (`gfx90a`) — 27B DFlash2 & A3B verify attention | **High-value C24 kernel candidate (P1)** |
| **DA-DPP-5** | `intake-3061` (`#32346`), `intake-3052` (`#32215`) | Upgrade multi-row `quantize_q8_1` (`quantize.cu:63-74`, `C24-A3B-QUANT-Q81-MULTIROW`, 3.1 ms/step = 9.1%) + `quantize_q8_1_1d` (`L118-133`): run `ds_swizzle 0x401F` + `fmaxf` FIRST (`sNaN`-safe), then 4 interleaved DPP stages (`quad_perm_1032/2301`, `row_ror:8/4`) + `float4` loads (skipping sum entirely on `Q8_0` per `intake-3081`). | `kernel-champion-and-promotion.md` (`C24-A3B-QUANT-Q81-MULTIROW`) | MI210 (`gfx90a`) — A3B verify | **High-value C24 kernel candidate (P1)** |
| **DA-DPP-6** | `intake-3061` (`#32346`) | Reject `#32346`'s `fattn-vec.cuh:356-367` `V_rows[]` precomputation until DA-DPP-1 proves zero `ScratchSize` regression against `FATTN-VEC-PRIVATE-TRAFFIC` (144 B private frame). | `rocm-kernel-authoring.md` (`FATTN-VEC-PRIVATE-TRAFFIC`) | MI210 (`gfx90a`) | **Conditional guard / defer** |
| **DA-DPP-7** | `intake-3052`, `intake-3061` | CPU Zen 5 EPYC 9655 transfer check: confirm no x86 code change needed (AVX-512 horizontal ZMM reductions already in `iqk`/`ggml-cpu`). | `cpu-decode-roofline-program.md` | Zen 5 EPYC 9655 | **Knowledge only / decline CPU port** |

---

## 6. Wave-Cap-4 Declined Sources

Sources surfaced during Stage-2 / Stage-2b dives that bear on `intake-3052`, `intake-3061`, `intake-3062`, or `intake-3073` and were declined (recorded in each bearing entry's `dive_corrections`):

| Source URL | Surfaced From | Bearing Entry | Decline Reason |
|---|---|---|---|
| `https://github.com/ROCm/rocm-systems/commit/5e70580e5ebbdddc1ae9fca81df63520872202a1` (companion `https://github.com/ROCm/clr/commit/340d6bb69f1846086b888eea28fb8919972ae66b`) | `#32215` body | `intake-3052` | Provenance-only ROCm `__reduce_add_sync` timeline (`2024-11-25` / `2026-07-17`); local ROCm 6.2 absence already verified directly in `/opt/rocm/include`. |
| `https://github.com/ggml-org/llama.cpp/pull/32901` | `#32365` HTML cross-ref (`IMbackK`) | `intake-3062` | *CUDA: refactor & deduplicate FA data loading* — declined at wave-cap-4; queue only if `FATTN-VEC-PRIVATE-TRAFFIC` / `C24-RF7-TAIL-FIX` reopens FA data-loading refactors. |
