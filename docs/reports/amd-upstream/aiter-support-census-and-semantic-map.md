# AITER gfx90a support census and ggml-to-AITER/CK semantic map (INF-88 A1 + A2)

**Dated:** 2026-12-21. Read-only. Nothing was built, run on a GPU, cloned or posted. **No AITER source was inspected and no live GitHub query was made.** Every AITER/CK statement below is therefore either (a) quoted from [`library-runtime-scout.md`](library-runtime-scout.md) or [`contribution-ledger.md`](contribution-ledger.md), or (b) marked `UNVERIFIED: read AITER at a pinned SHA`. The ggml side is read from `llama.cpp@b50185a54` (`ggml/src/ggml-common.h`, `ggml/include/ggml.h`).

## 1. Pinned host versions (agent container, read 2026-12-21)

| Component | Value |
|---|---|
| ROCm | `/opt/rocm/.info/version` = `6.2.0-66` |
| HIP / compiler | HIP `6.2.41133-dd7f95766`; AMD clang `18.0.0git` (`roc-6.2.0`, llvm-project 26466ce8) |
| Python | 3.12.3 (system); gcc 15.2.0 |
| Library set | rocBLAS 4.2.60200, hipBLASLt 0.8.60200, CK headers (version header 1.1.0, no commit tie), Triton 3.2.0 / 3.6.0 in venvs, torch builds are CUDA (not a ROCm test env) |
| AITER | **not installed; no SHA pinned** |
| GPU | one Instinct MI210, gfx90a (CDNA2, wave64) |

Wording caveat from the scout: receipts say "ROCm 6.2.4"; this container reports 6.2.0 / HIP 6.2.41133. Quote the exact strings. The stack is below 6.3 (upstream llama.cpp HIP configure requires >= 6.3).

## 2. gfx90a support census (what is known)

| Question | Status | Source |
|---|---|---|
| AITER primary targets | mainly gfx942 / gfx950 | scout section 1 (background knowledge, not re-verified) |
| FP8 and block-scaled paths on gfx90a | reported to fail to compile or dispatch without workarounds | scout section 1 (B) |
| Community gfx90a INT8/CK gate patches | exist | scout section 1 (B) |
| Our measured AITER-vs-C12 gfx90a timing | topksoftmax 8.39x, i8gemm 1.49x, AITER ahead; indicative only (kernel vs graph time, not quiet), raw file scratch-only | ledger A1 row, INF-06 `ak-asm-aiter-vs-c12-timing-20261117-r2` |
| `3d9acf320` embedded AITER `.co` binaries | not a contribution; licence not reviewed | ledger |
| Per-operator gfx90a guard/dispatch map | **NOT PRODUCED** | requires reading AITER at SHA |

### Dispatch/guard map: method to fill (box, not result)

For each AITER op family, record `file:line` of the arch guard at a pinned SHA:

| Probe | Command (run on a clone in its own empty dir) | Record |
|---|---|---|
| Arch allowlists | `grep -rn "gfx90a\|gfx942\|gfx950\|get_gfx" aiter/ csrc/ 2>/dev/null` | per-op: allowed / gated / absent |
| CK instance targets | `grep -rn "gfx9" csrc/ck_*` | instances compiled for gfx90a? |
| Python dispatch | `grep -rn "get_gfx()" aiter/ops` | fallback or raise on gfx90a |
| JIT build | `python -I -c "import aiter"` under ROCm >= 6.3 container | exact error at first failing op |

All cells are `UNVERIFIED` until run.

## 3. ggml quant layouts at b50185a54 (verified from source)

| Type | Block elems | Struct | Bytes/block | Scale | Zero-point/min | Packing |
|---|---|---|---|---|---|---|
| Q8_0 | 32 | `{half d; int8 qs[32]}` | 34 | fp16 `d` per 32 | none (symmetric) | int8 direct |
| Q4_K | 256 (QK_K) | `{half d, dmin; uint8 scales[12]; uint8 qs[128]}` | 144 | super `d` x 6-bit sub-scale, 8 sub-blocks of 32 | `dmin` x 6-bit sub-min (asymmetric: `x = d*sc*q - dmin*m`) | 4-bit nibbles; scales/mins packed 6-bit in 12 bytes (`K_SCALE_SIZE`) |
| IQ4_XS | 256 | `{half d; uint16 scales_h; uint8 scales_l[4]; uint8 qs[128]}` | 136 | 6-bit sub-scale (4 low bits in `scales_l`, 2 high bits in `scales_h`), 8 sub-blocks of 32; minus 32 bias | none; values are **non-linear codebook** (`kvalues_iq4nl`, 16 entries) | 4-bit index into LUT, not integer |
| MXFP4 | 32 (`QK_MXFP4`) | `{uint8 e; uint8 qs[16]}` | 17 | E8M0 shared exponent | none | 4-bit E2M1 |
| NVFP4 (adjacent) | 64, sub-block 16 | `{uint8 d[4]; uint8 qs[32]}` | 36 | UE4M3 per 16 | none | E2M1 |
| EXL3_1..8 | 16x16 tile = 256 weights | `ggml.h:434-440` comment only: trellis-coded, mul1 codebook, K=1..8 bits, band8 storage; `svh`/`suh` extra operands (src3/src4 in MUL_MAT_ID); ids 60+ match buun-llama.cpp | not read from a struct | per-row/col sign+scale vectors `suh`/`svh` | n/a | trellis bitstream, **not** block-local |
| Q8_K (activation) | 256 | `{float d; int8 qs[256]; int16 bsums[16]}` | 292 | fp32 per 256 | none | bsums per 16 |

Q8_K/bsums sizes follow from the K-quant definitions; Q4_K, Q8_0, IQ4_XS, MXFP4 and NVFP4 struct bodies were read directly. EXL3 field layout beyond the `ggml.h` comment was not read (`UNVERIFIED`).

## 4. Semantic translation table (ggml op -> AITER/CK)

"AITER/CK side" cells are what to look for; none was confirmed against AITER source.

| ggml op / type | ggml semantics | AITER/CK equivalent to test | Block / group | Scale | Zero-point | Accumulation | Layout / stride | Match verdict |
|---|---|---|---|---|---|---|---|---|
| MUL_MAT Q8_0 x Q8_0 (mmq/dp4a) | int8 dot per 32-block, `d_w*d_a*isum` in fp32 | per-token/per-block INT8 GEMM (`i8gemm`-class, `gemm_a8w8*`) | ggml 32 vs AITER typically per-row/per-channel or block-128 | ggml fp16 per 32 on both operands | none | int32 per block, fp32 across blocks | ggml `nb[]` byte strides, weights row-major blocks (34 B stride) | **Not equivalent**: scale granularity differs; needs re-quant or block-scale kernel. `UNVERIFIED` |
| MUL_MAT Q4_K x Q8_K | 8 sub-blocks, asym min, `bsums` correction for `dmin` | W4A8 / int4 groupwise GEMM | ggml 256 super, 32 sub | 6-bit nested scales x fp16 | **per-sub-block min** (needs bsums) | int32 sub-block, fp32 final | scales packed 12 B, nibble order low/high halves | Repack required; nested 6-bit scales have no known AITER analogue. `UNVERIFIED` |
| MUL_MAT IQ4_XS | LUT dequant (non-linear) | none expected (INT4 linear only) | 256/32 | 6-bit | none | LUT -> int8 dp4a | `scales_h/scales_l` split | **No equivalent**; dequant to fp16/int8 first |
| MUL_MAT MXFP4 | E2M1 x E8M0 per 32 | MXFP4 block-scaled GEMM (gfx950 native; gfx942 emulated?) | 32 | E8M0 | none | fp32 | qs 16 B + 1 B exponent (17 B, unaligned stride) | gfx90a has no FP4/FP8 hardware; scout reports block-scaled paths fail on gfx90a. `UNVERIFIED` |
| MUL_MAT EXL3 | trellis decode + Hadamard-style `suh`/`svh` | none | tile 16x16 | external vectors | n/a | fp16/fp32 | bitstream, tile-major | **No equivalent** |
| SET_ROWS Q8_0 (G1) | fp32 -> Q8_0 block, `d=amax/127`, `roundf(v*id)` | dynamic per-token/group quant (`per_token_quant`/`dynamic_per_group_scaled_quant`) | ggml 32 vs AITER group size param | ggml fp16 `d` stored; AITER commonly fp32 scale tensor separate from data | none | amax reduction | ggml interleaves scale and data in 34 B block; AITER keeps separate tensors | Same math, **different storage**; no direct drop-in. `UNVERIFIED` |
| ARGMAX (G2) | row argmax, lowest index on tie | `aiter` argmax/topk | n/a | n/a | n/a | compare-reduce | row-major f32 | candidate for comparison only |
| TOP_K / topksoftmax | router top-k | `topk_softmax` (measured: AITER 8.39x ahead of C12) | n/a | n/a | n/a | fp32 | MoE router layout | measured, indicative |
| MUL_MAT_ID | expert-indexed GEMM with id compaction | `fused_moe` / CK moe | per type | per type | per type | per type | ggml ids tensor `[n_ids, n_tokens]` | layout adapter needed |

## 5. Open items and non-claims

1. No AITER SHA, no gfx90a build log, no guard map: sections 2/4 AITER cells stay `UNVERIFIED`.
2. No selected operator exists (see scout section 2); this document supports an issue that asks questions, not one that offers a patch.
3. Timings cited are the ledger's indicative numbers only; nothing was re-measured.
4. Live duplicate search in `ROCm/aiter` is **external-maintainer-check-required** (also an open gate in scout 3.2).
