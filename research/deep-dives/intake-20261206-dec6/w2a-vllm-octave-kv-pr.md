# w2a-vllm-octave-kv-pr: vLLM PR #59774 (ROCM_OCTAVE) as a gfx90a port specification (intake-3605, KEY `vllmoct`)

Sources read from disk: PR head `678cc6e19d26fad082649268969d9eb942897574` (blob-less clone, `git show pr59774:<path>`), registered as `vllmoct-*` (raw sha256 first 12: ref 2f1990ccbcba, mfma-dec a229f9ca90b1, design c54ca54674fe, backend 0b075aeb45ff, test 7980ca19815a, store d1ac897d9bc0, pf3 fde38854e3a8, pfcdna 47efcb63446e, arch 5deb000dfffd, fmt 852a8cc360e1, cmake 65c46da5a87a; retrieved 2026-12-06). The PR web page and review thread are blocked, so no review discussion was read. Lane context cited @ 5d731fe. This extends `d02-octave-kv.md`; line numbers below are file lines at 678cc6e.

## Claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | Slot layouts: block k3v4 248 B, k3v3 216 B, compact 196 B, with offsets below | CONFIRMED | `OctaveFormat` properties; `test_slot_bytes_match_kernel_layout` |
| 1 | Write path is fully specified (seed, FWHT, thresholds, scale) | CONFIRMED, narrowed (torch RNG needed for signs) | `rocm_octave.py` L121-125, L202-254; `octave_attn.cu` L134-165 |
| 2 | MI300 decode: i8 hi/lo MFMA QK, fp16 denormal PV, 128-bias `cp` correction; header comment is stale | CONFIRMED, narrowed | `octave_decode_mfma_cdna.cu` L4-16 vs L409-416, L449-471, L488-489 |
| 3 | Five-layer gating excludes gfx90a; portable decode unreachable; no portable prefill | CONFIRMED | CMake L374; backend L125, L453; pf3 L751; decode L30; arch.cuh L26 |
| 4 | Tests: GPU vs reference on Gaussian data; no real-K/V probe shipped | CONFIRMED | `test_rocm_octave.py` |
| 5 | In-PR contradictions (doc table, contract slot, no-fallback, dot4 comment, mfma header) | CONFIRMED | pinned lines below |

## (1) Slot layout (head 256, rope 64; all offsets in bytes)

| Field | k3v4 (248 B) | k3v3 (216 B) | k3v3_compact (196 B) |
|---|---|---|---|
| K rope block, 4-bit, dims 0-63 | 0-31 | 0-31 | none (K is 3-bit everywhere) |
| K nope, 3-bit | 32-103 (192 dims) | 32-103 | 0-95 (256 dims) |
| V codes (`off_v`) | 104-231 (4-bit) | 104-199 (3-bit) | 96-191 (3-bit) |
| fp16 scales (`off_scales`) | 232-241: K0,K1,K2,K3,V | 200-209 | 192-195: K, V |
| pad | 242-247 | 210-215 | none |

- Formulas: `off_k_nope = k_wide_dim*4/8`, `off_v = off_k_nope + (D - k_wide_dim)*3/8`, `off_scales = off_v + D*v_bits/8`, size `= off_scales + 2*(num_k_scales+1)` rounded up to 8 (block) or 4 (compact).
- Packing, 4-bit: per little-endian dword 8 dims; byte j holds dim j in the low nibble and dim j+4 in the high nibble. 3-bit: a 2-bit plane first (one dword per 16 dims, dims 4i..4i+3 at bit 2i of bytes 0-3), then a 1-bit plane (one dword per 32 dims, dims 4i..4i+3 at bit i of bytes 0-3); code = lo + 4*hi. Scales are plain fp16, fixed-point times 64 (`LUT_ONE`).
- The cache tensor is `(num_blocks, Hkv, block_size, slot)`, block_size a multiple of 16; the CDNA3 path additionally requires token stride == slot (layout LBHNC).
- Byte share vs the served KV: q8_0 K (272 B) + q4_0 V (144 B) = 416 B per token-head at head 256; Octave is 196/216/248 B, i.e. 2.12x/1.93x/1.68x smaller.

## (2) Write path, enough to re-implement on CPU

1. Sign vector: `torch.Generator().manual_seed(0x5E17)`, `randint(0,2,(256,))`, mapped to `+1/-1` (`*-2+1`); the same vector is used for K and V. Kernels take it as 8 int32 words (`sign_bits(256)`, bit i set = -1). To reproduce without torch, dump those 8 words once.
2. Rotation: multiply by the signs, then an orthonormal natural-order (Sylvester) FWHT, butterflies h=1,2,4,..., scaled by 1/sqrt(block). Block K: four independent 64-dim blocks (scale 1/8). Compact K and V: one 256-dim block (scale 1/16). The query is rotated like K (blocks of 64 for block K, 256 for compact); the output is un-rotated once with the V rotation in the reduce kernel.
3. Quantize each block (64 dims, or 256 for compact K and V): `ss = sum x^2`, `rms = sqrt(ss/n)` clamped at 1e-12, `y = x/rms * 59` (3-bit) or `* 46` (4-bit). Code = number of thresholds below y, with thresholds the midpoints of the int8 table (ties go to the lower code, the same in `torch.bucketize` and the HIP `y > thr` count). 3-bit table -127 -79 -45 -14 14 45 79 127 (midpoints -103 -62 -29.5 0 29.5 62 103); 4-bit table -126 -95 -74 -58 -43 -30 -18 -6 6 18 30 43 58 74 95 126.
4. Scale: `dot = sum x*LUT[code]` (fp32); `scale = ss/dot * 64` if `dot > 0`, else 0; stored as fp16. Dequant value = `LUT[code]*scale/64`; this gives x . x_hat = |x|^2 exactly before fp16 rounding.
5. Block K quantizes block 0 (the 64 rope dims) at 4 bits and blocks 1-3 at 3 bits, each with its own scale; V gets `v_bits` over all 256 dims.
- The HIP store kernel (`store_kernel`, grid tokens x kv-heads, block 32 threads, 8 dims per lane) matches this exactly; `slot < 0` returns early (cudagraph padding).
- Own check: a numpy port of steps 2-4 on synthetic Gaussian data gives relative L2 error V3 0.188, V4 0.097, compact K 0.185, block K 0.166 (random signs, not torch's; not real K/V). Mean |x_hat|/|x| is 1.0175 for this scale and 0.983 for a least-squares scale (the design doc says about 3% shrink; my synthetic figure is 1.7%).

## (3) MI300 decode kernel (`decode_mfma`, `octave_decode_mfma_cdna.cu`)

- Launch: `64*4` threads (`kMfmaNw=4`), grid (query groups, kv heads, ceil(splits/spb)); up to 256 splits, min 32 tokens per split; one split per wave, or two row tiles per split when `QG*hpk > 16`. Eligible only if `hpk*QG <= 32`, cache stride(2)==slot, 16-byte alignment.
- LDS: `max(32*QROW*2, NW*4096)` with QROW=264: 16,896 B. The first use stages up to 32 rotated query vectors as fp16; afterwards each wave owns a 4 KB tile buffer (16 tokens x slot <= 248 B). One `__syncthreads` pair around the query staging; no cross-wave sync in the main loop.
- Registers: output `O[16]` f4v (64 VGPRs, `-mllvm -amdgpu-mfma-vgpr-form` in CMake so rescaling does not copy through AGPRs), query halves `Qh[8], Ql[8]` (32 VGPRs), two raw-tile prefetch sets `uint4[4]` each (32 VGPRs), scale words. About two waves per SIMD per the blog.
- Query: rotated, scaled by 1/8 (block) or 1/16 (compact), quantized per query vector to int8 `hi = rint(x*127/qmax)` and `lo = rint((x*127/qmax - hi)*256)` clamped to +-127; q ~ qsc*(hi + lo/256). Dim map: step `2b+h` holds dims 64b+16gq+8h..+7 (any bijection works if K uses the same map).
- QK per 16-token tile: for each of 4 blocks b and 2 halves h, `a` = 8 K codebook bytes (`octave::lut3` or `lut4_fast<false>`, one perm per 4 codes), then `Sh[g] = mfma_i32_16x16x32_i8(a, Qh[2b+h], Sh[g])` and `Sl[g] = ...(a, Ql[2b+h], Sl[g])`: 16 i8 MFMAs per tile for compact K (one accumulator) and the same 16 for block K with four accumulators `g` (one per K scale). Dot = `Sh*256 + Sl` (int32 -> float), then `v = sum_g scale_g * dot_g`, times `sm_log2*qsc/256` where `sm_log2 = scale*log2(e)/64`.
- Softmax: exp2 domain, per-column max over the four lane groups with `__shfl_xor(16/32)`, rescale of `O` only when `__ballot(alpha != 1)`.
- PV: `hp = (fp16)(p * vscale16 * 256)`; `cp += (float)hp` (sum of the fp16 P values); V bytes come out of the codebook with 0x80 added (tables XOR 0x80808080, so byte b = LUT+128 in 0..255), are transposed by `perm`, and widened to fp16 `[b, 0x00]` = denormal `b*2^-24` (selector 0x0C); `O[4s+d] = mfma_f32_16x16x16f16(A, pb, O)`. 4 s-steps x 4 d-fragments = 16 f16 MFMAs per tile.
- Epilogue: `(O - 128*2^-24*cp) * 2^24/(256*64)`, then partial (m, l) written at `op[D], op[D+1]`; the reduce kernel un-rotates with the V signs.
- Stale text: the file header L6-7 says codebook bytes are fed as x+1152 and debiased, but only the prefill (L243 `1024+(x+128)` less 1152) does that; decode uses denormals.
- CDNA prefill phase 1 (for reference): K unpacked into int8 LDS (row stride D+16), a single int8 query (no hi/lo), `mfma_i32_16x16x32_i8` x 8 per 16-token sub-tile (compact) or 2 per 64-dim block (block K) with per-token scales applied after; V widened to exact fp16 `x` by `1024+(x+128)-1152` in LDS, so prefill needs no `cp` correction.

## (4) Gating, and what else assumes head 256 / gfx942 / gfx1100

| Layer | Condition | File:line |
|---|---|---|
| Build | Octave sources compiled only if `VLLM_GPU_ARCHES MATCHES "gfx942\|gfx1100"` | CMakeLists.txt L374 |
| Backend selection | `current_platform.is_rocm() and (get_rdna_version() == 3 or get_cdna_version() == 3)` | rocm_octave_attn.py L123-126 |
| Tier | `_kernel_tier()` raises NotImplementedError unless RDNA3 or CDNA3 | L50-60 |
| Head shape | `head_size == 256` and `rope_dim == 64` (`int(head_size*partial_rotary_factor)`) and `hasattr(torch.ops._C,"octave_decode")` | L292-301 |
| Features | no ALiBi, sinks, sliding window, soft cap, encoder attention, fused output quant | L270-277, L386 |
| Kernel stubs | `#if __HIP_DEVICE_COMPILE__ && !__gfx942__` makes decode_mfma and prefill_cdna empty | decode L30, prefill_cdna L33 |
| Runtime arch | decode dispatch (0 = gfx1100, 1 = gfx942, else not eligible), reduce (`gfx942` only), prefill (`TORCH_CHECK arch>=0`, "gfx1100 or gfx942 only") | wmma L611-616; attn L967; pf3 L744-751 |
| Layout | CDNA3 supports only LBHNC (16 consecutive tokens form a tile) | backend L139-145 |
| Shapes | GQA group per GPU in {1,2,4,6,8} (portable) and `hpk*QG <= 32` (native); block size multiple of 16 | attn L925-947; decode L660 |
| Sparse | `octave_decode_sparse` and window store (Qwen4 QSA path) are WMMA/RDNA3-only (`ns > 0` check, test skipped unless rdna3) | attn L1075-1076; test L308 |

- The decode dispatcher does fall back to the portable dot4 `decode_kernel` (any arch) when `use_wmma` is false or the native tier declines; the test runs it with `use_wmma=False`. But `_decode` passes `True`, and the backend is not selectable on gfx90a, so the fallback is reachable only from a custom caller.
- Portable kernels assume 32-lane logical waves (shuffles never cross 32) and a 32-thread store block; correct on wave64 by design (`octave_arch.cuh` L13-14), not tested on gfx90a here.
- `dot4_i8` in `octave_arch.cuh`: gfx11/12 sudot4, gfx942 sdot4, anything else a scalar four-term loop (L26-33), although the header comment (L8) says gfx9 uses `v_dot4_i32_i8`. Whether gfx90a has the instruction must be checked with a compile on the host.

## (5) Tests and reusable references

- All GPU tests are skipped unless RDNA3 or CDNA3 and the `_C.octave_decode` op exists (L28-31). They need the built extension, so none runs on our MI210 as is.
- Store: kernel codes vs `reference_quantize` after dequant, rel L2 < 1e-2 (rounding-tie differences), vs original: K < 0.2, V < 0.12 (4-bit) or < 0.22 (3-bit); includes an outlier channel (`k[...,100] *= 8`). Slot-size test (248/216/196). Padding slots (-1) untouched.
- Decode: vs `reference_attention` (fp32 per-query dequant + softmax), rel L2 < 2e-2, for 3 formats x query_group {1,4} x splits {1,7,64} x fp16/bf16 x wmma on/off; lengths 1..3000; a padded query must output exactly 0. Prefill vs a dense reference, < 2e-2. Layout test: bit-exact equality between cache views.
- Data is `torch.randn` (Gaussian), the exact distribution the codebook assumes; thresholds therefore do not certify real K/V.
- GSM8K configs: Qwen3.5-4B, 1319 questions, 5-shot, `accuracy_threshold 0.76`, `--max-model-len 4096`, for the three dtypes.
- The design doc L92-99 states layouts were picked on real Qwen3.8-27B Q/K/V (32k tokens, every full-attention layer, attention-output error), 25-30% below TurboQuant at equal size; no script for that measurement is in the tree (the file list for octave/hadamard shows none). That claim is therefore unverified.
- Reusable as an offline CPU probe on our K/V: `OctaveFormat`, `reference_quantize`, `reference_dequantize`, `reference_attention` are plain torch; `reference_attention` takes a paged uint8 cache, block_table, `q_to_req`, `q_to_klen`, so a dump of K/V plus a real query gives the per-layer attention-output error directly.

## (6) Contradictions with the blog and inside the PR

- Capacity table `docs/design/rocm_octave.md` L170-175: fp16 TBD, `octave_k4v4` 1,402k (not a supported dtype), `octave_k3v3` 1,679k; the blog's 1,678,832 belongs to k3v4 and its k3v3 is 1,897,520. Speed and quality sections TBD (L179, L185).
- L22 "MFMA on CDNA as a contract slot" vs table L144-145 and the shipped gfx942 kernels.
- L124 "There is no fallback" vs L110 and L147 (portable dot4 tier kept as the reference).
- decode_mfma file header L6-7 (x + 1152) vs the body.
- `octave_arch.cuh` L8 vs L26.
- Blog says the MI300 QK uses i8 MFMA with hi/lo split: confirmed. Blog PV description (denormals) confirmed at decode L460-471.

## Principles and dual-hardware assessment

| Principle | MI210 (gfx90a) | Zen 5 |
|---|---|---|
| Fixed sign + Hadamard + int8 codebook + projection scale | works; store kernel is portable | works (AVX-512 FWHT); reference runs on CPU in torch |
| v_perm_b32 codebook | works (GFX9 op) | `vpermb` |
| i8 MFMA QK, hi/lo query | works with change: two `v_mfma_i32_16x16x16i8` per 16x16x32 (gem5 paper notes this MI200 instruction was dropped in MI300; MI210 peak int8 equals peak fp16, 181) | `vpdpbusd` plus bias |
| Denormal V widening | blocked on CDNA2 (flush); use 1024+b | n/a |
| Query-group (MTP) tile sharing, device metadata | works, pattern-level | n/a |

## gfx90a port plan

| # | Change | Effort | Notes |
|---|---|---|---|
| 1 | Plumbing: CMake guard add gfx90a; `_kernel_tier`/`supports_compute_capability` add `get_cdna_version()==2` (or gcnArchName gfx90a) returning a new tier; add `__gfx90a__` to stub guards (decode L30, prefill L33); runtime arch tables (wmma L611, attn L967, pf3 L744); test gate | 0.5-1 day | mechanical; the CDNA2 tier needs wave64 same as gfx942; use gcnArchName, not DeviceCapability |
| 2 | First correctness tier: `__gfx90a__` in `dot4_i8` (`__builtin_amdgcn_sdot4`, verify availability by compile), set `use_wmma` False for gfx90a, run `test_decode_matches_reference` | 0.5 day | gives decode correctness before any MFMA work; does not unblock prefill |
| 3 | QK: replace each `mfma_i32_16x16x32_i8(a, Q, S)` by two `mfma_i32_16x16x16i8(a.lo, Q.lo, S)` then `(a.hi, Q.hi, S)` on 32-bit halves, in decode (hi and lo query: 32 MFMAs per tile, up from 16) and in prefill phase 1 (L338, L349) | 1-1.5 days | same dim map on both operands; operand width is 4 bytes (check with the matrix calculator on the host); alternative: single fp16 MFMA with K as `1024+b` (the RDNA3 method), half the MFMA count, needs a `1152*sum(q)` correction per block |
| 4 | PV V widening: replace denormal `[b,0]` by normal-range `1024+b` with `-1152` subtract before the MFMA (prefill method, one `v_pk_add_f16` per 2 values; roughly 32 per lane per tile in decode), which removes `cp`; or keep `1024+b` and subtract `1152*cp` | 1 day | check VALU cost at long context |
| 5 | Flush-aware bias: if `cp` is kept, accumulate the post-flush value (`|hp| < 2^-14` counts as 0) since CDNA2 MFMA flushes subnormal P inputs; if not, flushed tokens leave a `1152*hp` residue | 0.5 day + unit test | test with a flat 128k-token softmax; also quantifies the mass lost to flushed P (relative error to be measured) |
| 6 | Reduce kernel: use the portable `reduce_kernel` on gfx90a first (already the non-gfx942 path); port `reduce_mfma` later only if profile shows it matters | 0 / 1 day | |
| 7 | Tuning: LDS fits (16.9 KB decode, 55.5 KB prefill phase 1 under 64 KB); VGPR budget 512 arch+acc as gfx942; split count targets from CU count (MI210 has 104 CUs) | 1-2 days | |
| 8 | Port to llama.cpp fork as a ggml KV type with FA kernels, CPU fallback, KLD gates | 3-4 weeks | only if vLLM-side evidence is positive; not planned |

Total about 1 engineer-week for a vLLM gfx90a build, matching d02, now itemised. All unverified on hardware here (no GPU in this container).

## Smallest pre-port probes

1. CPU quality probe: dump K/V (and queries) for a few Qwen3.8-27B full-attention layers at 8k-32k tokens, run the PR reference (torch CPU) for the three formats, report attention-output relative error and top-k agreement against q8_0 K / q4_0 V (and q4_0 with Hadamard). Gate: at or below the q8_0/q4_0 level (Mean KLD 0.001482 at 27B d128k, `handoffs/active/CURRENT-CAMPAIGN.md:L31` @ 5d731fe). The blog's NLL delta +0.0015 (one 380k document) is a different metric and not a gate. Check rope fraction: Qwen3.8-27B head 256 with 4 KV heads fits; the lane records partial RoPE (`long-context-program.md:L32`), to be confirmed as exactly 64 dims.
2. KV byte/time share: arithmetic (attention layers x KV heads x 416 B) vs per-token decode bytes, plus rocprof attention share, at d64k/d128k, np 1 and 4. The lane notes attention KV reads about 10% of HBM (`long-context-program.md:L94`), bounding decode gain at about 5%; value is capacity.
3. Compile probe on the host: does the portable `octave_attn.cu` build for gfx90a and pass the `use_wmma=False` tests.

## INF-88 upstream contribution candidate?

`handoffs/active/amd-upstream-contribution.md` lists vLLM at P2-P3 (L128: only if the mechanism is portable to vLLM execution and scheduler semantics), forbids "fork/port just for visibility" (L131) and routes work through G0-G6 gates (L190) with operator approval for external communication and DCO (L190, L135). A gfx90a enablement patch to PR 59774 would be a contribution to someone else's unmerged PR on a P2-P3 repo, so it is not a first-wave candidate. It becomes one only with this evidence: (a) the PR merges or a maintainer states it will accept gfx90a, since the PR design doc says other architectures are rejected until validated and requires an owner for each architecture (checked only against the design doc text); (b) probe 1 and 2 pass on our K/V; (c) the six-step change passes the existing `test_rocm_octave.py` on an MI210 slot including `use_wmma=False`, plus a new flush unit test; (d) an upstream-native CI recipe (gfx90a CI is not guaranteed; the program notes AITER CI names gfx942/gfx950); (e) provenance and AI disclosure per the program, operator DCO. Disposition: monitor, no task until the PR state is known (PR status not observable here).

## Derived-actionables ledger

| ID | Action | Owner | Disposition |
|---|---|---|---|
| D6-VOCT-01 | CPU quality probe with PR reference quantizer on real K/V | `kv-cache-program.md#track-kv-unified-stack-rollout` | task |
| D6-VOCT-02 | KV byte and time share measurement (same as D6-OCT-01) | same | task |
| D6-VOCT-03 | gfx90a port (steps 1-7) | same | monitor |
| D6-VOCT-04 | CDNA2 flush rule note | `autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate` | knowledge-only |

Duplicate check: D6-OCT-01..05 from d02 already cover the byte-share probe and port trigger; D6-VOCT-02/03 should be folded into them, not opened as separate rows.

## Adversarial pass

Two searches. The vLLM docs hits (docs.vllm.ai design page and API pages) restate the PR files; no independent replication, issue, or critique found (provisional). A search on the MI200 int8 instruction found AnandTech and the AMD brochure listing equal FP16 and INT8 matrix peak (181) for MI210, and a gem5 paper noting `v_mfma_i32_16x16x16i8` exists on MI200 (dropped on MI300); neither gives per-instruction cycles, so the equal-rate premise rests on peak specs only.

## Dive-surfaced sources

- https://docs.vllm.ai/en/latest/design/rocm_octave/ (restatement of the PR doc, decline).
- https://www.amd.com/content/dam/amd/en/documents/instinct-business-docs/product-briefs/instinct-mi210-brochure.pdf (peak rates, decline).

Artifact audit: clean
