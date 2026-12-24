# AITER gfx90a support census and ggml-to-AITER semantic map (A1 + A2)

**Dated:** 2026-12-24. Supersedes the 2026-12-21 version (which had no AITER SHA). **Static source read only**: AITER was shallow-cloned (public, read-only) into an isolated empty directory and grepped. Nothing was built, imported, or run on a GPU. No credentials used. Nothing was posted.

## 1. Pins
| Item | Value | Evidence |
|---|---|---|
| ROCm/aiter `main` | `20a190cee1504c7d1a169de1feda4c536f9d1423` | GitHub API `commits/main` and `git rev-parse HEAD` of the clone agree |
| Commit date | 2026-12-24T13:46:58Z (clone shows +08:00 local 21:46:58) | API |
| Commit subject | `[ASM] [Bugfix] Use RTNE for gfx942 FP16 FMHA v3 backward (#10015)` | API |
| AITER license | MIT (`LICENSE`, AMD copyright) | file read |
| llama.cpp side | `b50185a545b9a21511a828424ae4be5f69121d56` (`production-consolidated-v13.1`) | AMD-UP-0 ledger EIR@35962408d |
| Host toolchain | ROCm `6.2.0-66`, HIP `6.2.41133-dd7f95766`, AMD clang `18.0.0git` (roc-6.2.0), Python 3.12.3 | AMD-UP-0 ledger; below the >= 6.3 that current llama.cpp HIP needs |
| GPU | MI210, gfx90a (CDNA2, wave64) | prior receipts; host device count not live-reconciled |

Not pinned (A1 sub-item still open): torch/ROCm container for AITER JIT, because the host ROCm is 6.2 and no ROCm >= 6.3 container was built. That is a host-affecting action and stays operator-gated.

## 2. gfx90a guard / dispatch census (static, at the pinned SHA)
46 files outside `3rdparty` mention `gfx90a`. Relevant entries:

| Layer | Location | What the source says | Classification |
|---|---|---|---|
| Arch table | `aiter/jit/utils/build_targets.py:13` | `GFX_MAP[1] = "gfx90a"` | recognised |
| JIT allowlist | `aiter/jit/core.py:1192` | `gfx90a` in `allowed_archs` (with gfx940/941/942, gfx11xx, ...) | accepted for build |
| Dispatch | `aiter/tuned_gemm.py:500` | skinny-GEMM default branch for `gfx in ("gfx90a","gfx942","gfx950")` | gfx90a explicitly dispatched |
| Dispatch | `aiter/fused_moe.py:4180-4218` | comment: gfx90a fails with `s_waitcnt is not supported on target arch gfx90a`; a16wmix route gated by `_A16WMIX_BF16_ARCHS`, "gfx90a and RDNA must not fall through to the gfx950 compile path" | **gated off** (instruction-set, not just build) |
| INT8 GEMM | `aiter/ops/gemm_op_a8w8.py:66-69` | CK/asm INT8 a8w8 "ships gfx9 (CDNA) code objects only"; guard is `get_gfx().startswith("gfx9")` | gfx90a passes the guard; code-object coverage for gfx90a not verified |
| Block-scale GEMM | `aiter/ops/gemm_op_a8w8.py:50-60` | HIP prebuilt arches = {gfx940, gfx941, gfx942, gfx950, gfx1250}; others SIGSEGV at launch so gated | gfx90a **excluded** |
| HIP kernels | `csrc/kernels/custom_kernels.cu:21` | `__HIP__MI300_MI250__` defined for `__gfx90a__ \|\| __gfx942__` | shared MI250/MI300 path |
| HIP kernels | `csrc/kernels/activation_kernels.cu` (4 sites), `fused_qk_norm.cu` | `#if defined(__gfx906__)\|\|__gfx908__\|\|__gfx90a__...` | arch-conditional codepaths exist (branch content not read) |
| Triton attention | `op_tests/triton_tests/attention/test_unified_attention.py:3885` | prefill on gfx90a raises: "verified on gfx950, gfx942 only" | **runtime raise** |
| MHA recipes | `tests/test_mha_recipes.py:48` | `gfx90a-not-in-allowlist` case | gated by allowlist |
| GEMM tuning rows | `tuned_gemm`/csv | tuned CSVs not searched (open PR #9275 adds gfx908 INT8 rows) | **UNVERIFIED** (not searched file by file) |

Classification answer to the A1 split: gfx90a has **dispatch gates** (explicit raise/skip in MoE a16wmix, block-scale GEMM, Triton unified-attention prefill), at least one **instruction-set cause** (`s_waitcnt`) documented in-source, and **no verified build failure at this SHA** (never built). Upstream issues #179, #1945 (closed) and #4763, #4524 (open) report gfx90a build problems; none was reproduced here.

Target matrix (dtype/hardware facts marked B are background knowledge, not verified against AITER today):

| Capability | gfx90a (MI210/250) | gfx942 (MI300) | gfx950 (MI350) |
|---|---|---|---|
| Wave size | 64 | 64 | 64 |
| FP8 matrix | none (B) | FNUZ FP8 (B) | OCP FP8 (B) |
| MXFP4 / FP4 | none (B); AITER paths gated to gfx942/950 | emulated or absent: UNVERIFIED | native (B); `quant.py:1441` mentions HW RNE on gfx950 vs SW rounding on gfx942 |
| INT8 CK/asm GEMM | passes `startswith("gfx9")`; coverage UNVERIFIED | yes (primary target) | yes |
| Block-scale HIP GEMM | excluded | included | included |
| a16wmix BF16 MoE | excluded in source | see `_A16WMIX_BF16_ARCHS` (list not read) | included |
| Skinny GEMM default | included | included | included |
| LDS capacity table | 64 KiB (`lds_capacity.py:5`) | not read | not read |

## 3. ggml layouts at llama.cpp `b50185a54`
| Type | Block | Struct | Bytes | Scale | Min/zero | Packing |
|---|---|---|---|---|---|---|
| Q8_0 | 32 | `{half d; int8 qs[32]}` | 34 | fp16 per 32 | none | int8 |
| Q4_K | 256 | `{half d,dmin; u8 scales[12]; u8 qs[128]}` | 144 | fp16 super `d` x 6-bit sub-scale (8x32) | `dmin` x 6-bit sub-min; `x = d*sc*q - dmin*m` | nibbles; 12 B packed 6-bit scales |
| IQ4_XS | 256 | `{half d; u16 scales_h; u8 scales_l[4]; u8 qs[128]}` | 136 | 6-bit split across `scales_l`/`scales_h`, bias -32 | none | 4-bit index into 16-entry non-linear LUT |
| MXFP4 | 32 | `{u8 e; u8 qs[16]}` | 17 | E8M0 | none | E2M1 nibbles |
| Q8_K (activation) | 256 | `{float d; int8 qs[256]; int16 bsums[16]}` | 292 | fp32 | none | bsums per 16 |
EXL3 trellis layout: `ggml.h` comment only, not read at struct level (UNVERIFIED).

## 4. Semantic translation (ggml op -> AITER)
AITER-side facts below come from the pinned source where cited; otherwise UNVERIFIED.

| ggml op | ggml semantics | AITER counterpart | Group / scale | Zero-point | Accumulation | Layout / stride | Verdict |
|---|---|---|---|---|---|---|---|
| MUL_MAT Q8_0 x Q8_0 | int8 dot per 32-block, `d_w*d_a*isum` | `a8w8` CK/asm GEMM (`gemm_op_a8w8.py`) | ggml: fp16 scale per 32 on both operands. AITER a8w8: scale-tensor granularity not read here (UNVERIFIED); block-scale variant is a separate gfx942/950-only path | none | int32 per block, fp32 across blocks | ggml: scale interleaved, 34 B block stride; AITER: separate scale tensors (UNVERIFIED) | **Not drop-in**; needs repack or block-scale kernel; unproven |
| MUL_MAT Q4_K x Q8_K | 8 sub-blocks, asymmetric min with `bsums` correction | int4 group GEMM (`per_1x32_i4_quant`, `quant.py:473`: group_size 32, bf16 scale, separate tensor) | nested 6-bit x fp16 vs single bf16 per 32 | per-sub-block min vs none | int32 sub-block then fp32 | 12 B packed scales vs separate tensor | **No equivalent for nested scale + min**; lossless repack not shown |
| MUL_MAT IQ4_XS | LUT dequant | none found | - | - | - | - | No equivalent; dequant first |
| MUL_MAT MXFP4 | E2M1 x E8M0 per 32 | MXFP4 paths gated to gfx942/950 | E8M0 per 32 | none | fp32 | 17 B unaligned block | Not applicable to gfx90a |
| SET_ROWS Q8_0 (G1) | fp32 -> Q8_0, `d=amax/127` | `per_group_quant_hip` / `dynamic_per_group_scaled_quant` (`quant.py:646,712`, default group_size=128, scale tensor separate) | group 32 vs param (default 128) | none | amax reduce | interleaved 34 B vs separate tensors | Same math, different storage; no drop-in |
| MUL_MAT_ID | expert id compaction | `fused_moe` / CK MoE | per type | per type | per type | ids `[n_ids,n_tokens]` | layout adapter required; a16wmix gated off on gfx90a |

Equivalence proof (layout and numerical) was **not attempted**: no gfx90a-capable AITER build exists on this host. Per the A2 fallback clause, mismatched quant formats stay in llama.cpp; Q8_0 SET_ROWS (G1) is a llama.cpp patch, not an AITER one.

## 5. Open items / non-claims
1. No AITER build or run on gfx90a; instruction-level claims come from source comments only.
2. Prior "AITER topksoftmax 8.39x / i8gemm 1.49x" timings are indicative, from a non-quiet host, with no durable raw file. They are **excluded** from this document and from the issue draft.
3. No MI300/MI350 data exists locally; the gfx942/gfx950 columns describe AITER source, not measurements.
4. Search-based duplicate check: see `aiter-issue-draft.md`.
