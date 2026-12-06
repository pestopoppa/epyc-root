# d05 llm.asm PR #137: AVX-512 VNNI batched Q8_0 prefill (KEY llmasm137, intake-3580)

Pinned: alesha-pro/llm.asm merge commit f9e1d3434208d3a7b253e6c55ecdcdae21b36f81 (parent chain 22f9298 = #134). Read: full diff, merged shared/matmul.asm, shared/threads.asm, shared/transformer.asm. The PR web page was blocked. Nothing was assembled or run.

## Claim table
| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 0 | 16 rows x 16 tokens per pass, 8 vpdpbusd per token per 32-byte block | CONFIRMED, narrowed | q8r_vnni_range header and Q8R_BLK macro (matmul.asm:1320-1410 @ f9e1d34). 128 vpdpbusd per block per tile, 16 zmm token accumulators, weights in zmm16-23. K must be a multiple of 128; batch max is 32 tokens (constants.inc PREFILL_BATCH_MAX) so two passes, each re-transposing the weight rows. |
| 1 | s8 x s8 via u8 x s8 with exact result | CONFIRMED | weights XOR 0x80 (w+128 as u8, zmm24 = 0x80), accumulator seeded with xc = -128 * sum(x codes) from quantize_x_q8_0_to (new dst_c arg). (w+128)*x + (-128 sum x) = w*x exactly; checked on 20,000 random blocks here, 0 mismatches. |
| 2 | Same float steps as AVX2, so byte-identical | CONFIRMED by construction, narrowed | per block per (row, token): vcvtdq2ps, vmulps ws*xs, vfmadd231ps into F[b%4]; final ((F0+F1)+(F2+F3))+0. Identical to ROWDOT_A5 (#134: vphaddd int lanes, cvt, vmulps, vfmadd231ps, vhaddps x2, + t with t=0 when K%128==0). No test in the diff; no docs/VERIFICATION.md. |
| 3 | Other CPUs keep AVX2 | CONFIRMED | see dispatch below |
| 4 | Thread-count determinism | PARTIAL, reattributed | inherited from whole-row slices (threads.asm:229 ceiling-balanced) and per-row independence, not from the tile |
| 5 | PR-body benchmark numbers | NOT-FOUND-IN-SOURCE | grep for 750/661/9R14/VNNI/438/610/b12855 in repo docs/READMEs/tests at f9e1d34: none. Operator-relayed only. |

## Answers to the "Specifically" questions
- **Tile shape**: 16 rows (one per dword lane of a zmm) x 16 tokens. Per block the rows' 32 bytes are loaded (ymm + vinserti64x4 for two rows per zmm), transposed with vpunpck[l/h]dq, vpunpck[l/h]qdq and vpermt2q so lane r holds row r's 4 bytes at k..k+3; per token a vpbroadcastd of the activation dword with vpdpbusd (embedded broadcast {1to16}). A short last row block clamps row offsets to the last row and masks the store with k1.
- **Signedness**: described above. Weight -128 becomes u8 0, fine. Activations are clamped to [-127,127] by the quantizer (so x is never -128; not needed by VNNI but needed by the AVX2 |w|*sign trick, which is why the two kernels agree).
- **Accumulation width and headroom**: vpdpbusd (non-saturating) into int32. Max intermediate per block (w+128)*x: 32*255*127 = 1,036,320 (about 2,070x below 2^31). After compensation |T_b| <= 32*128*127 = 520,192 < 2^24, so float(T_b) is exact. The int32 accumulator is re-seeded every block, so no cross-block integer growth.
- **Where the float step happens**: once per 32-value block per (row, token), after the 8 vpdpbusd: cvt, ws*xs (separate rounding, as in AVX2), one FMA into F[b%4]. The 64 F accumulators (4 x 16 tokens x 64 B) are a 4 KB stack array loaded and stored each block, not registers. "One float step" is therefore one convert and one fma rounding; fl(ws*xs) is a second rounding present in the old code too.
- **Why byte-identical**: both kernels produce the same exact integer T_b, the same fl(ws*xs) (fp16 scales via exact vcvtph2ps), the same fused F[b%4] += T_b*s order (b = 4g+q), and the same final association. Caveat: relies on default MXCSR and on no kernel disagreement for K%128 != 0 (those calls use the AVX2 kernel anyway).
- **CPUID dispatch**: build-time FAST_Q8 && !AVX1 && !QWEN35 && Q8_VNNI(default 1); runtime in matmul_set_fp16: CPUID.0 max leaf >= 7, CPUID.1 OSXSAVE, CPUID.7.0 EBX bits 16/17/30/31 (F/DQ/BW/VL), ECX bit 11 (AVX512_VNNI), XGETBV & 0xE6 == 0xE6; per call, K%128==0 and K != 0 else the AVX2 batched kernel. Zen 4 and Zen 5 EPYC and Sapphire Rapids pass. No environment-variable kill switch (only the build flag).
- **Threading**: bb_matmul quantizes the batch (now with xc), sets q8b_n, and tp_matmul_q8_0 hands each worker a row slice [r0,r1); workers call the kernel on their slice. Each 16-row group starts at r0 (no alignment needed). Rows are lane-independent, so result bytes do not depend on the slicing. The threads.asm header says "4-row-aligned" but the FAST_Q8 branch is ceiling-balanced; the header comment is stale and harmless.
- **Benchmarks**: NOT-FOUND-IN-SOURCE (operator-relayed). Structural note only: the F spill traffic and second-pass re-transpose are plausible reasons it stays below llama.cpp at 16T; not measured.

## Performance principles and hardware assessment
| Principle | Zen 5 EPYC 9655 | MI210 |
|---|---|---|
| Exact int32 per block, then one float FMA in a fixed order (ISA-independent canonical order) | works as-is (VNNI, full-width 512-bit); useful as a reference oracle only | an i8 MFMA (16x16x16 or 32x32x8) also accumulates exact int32; the structure is expressible, but there is no CPU-style cross-ISA reason to port; conceptual only |
| s8 x s8 via XOR 0x80 plus -128*sum(x) seed | already in our fork (GGML_IQK_Q8_0_ZMM, cpu-decode-roofline-program.md:163 @ 5d731fe, 6x32 ZMM kernel) | gfx90a has native signed i8 MFMA, so no bias needed |
| Tile of 16 rows x 16 tokens with F in memory | works; fork's 6x32 tile is already tuned for Zen 5 | n/a |
| Row-lane independence gives thread-slicing invariance | holds in ggml already (whole-dot per output, Dec 5 dive); the open risk is chunk-parity coupling and CPU FA split-KV | n/a |

## Comparison with ggml's AVX-512 VNNI Q8_0 path (in principle)
ggml (per the Dec 5 dive, w1c-llmasm-qwen4-determinism.md, production 32a68f0): vec_dot keeps one 8-lane float accumulator in block order with a per-lane FMA each block and hsum_float_8; in-house VNNI path puts two blocks in a zmm dpbusd but still accumulates in block order. That is the pre-#134 association, so llm.asm bytes will NOT equal ggml bytes. To diff on the host: (1) the iqk Q8_0 zmm micro-kernel (iqk_gemm_legacy_quants.cpp): how it handles s8s8 (^0x80 + comp seed vs abs/sign), where cvt/scale/FMA occur, number of float accumulators and final reduction; (2) whether the output of a given (row, token) depends on ne11 tile/tail variant or on nth chunk parity; (3) repack gemm/gemv split (nrows - nrows%4) noted but unverified in the Dec 5 dive.

## Smallest probe and the decision it changes
One C test with a scalar fmaf reference of the A5 order and a byte-compare sweep (ne11 in 1,2,5,8,16,31,32,64 x nth 1/24/48/96 x zmm on/off) on one Q8_0 shape. Decision: is CPU Q8_0 prefill/verify batch- and thread-invariant (INF-70 receipts, spec-decode greedy equivalence), or is an A5-style fixed order needed in the zmm kernel. Not a speed experiment.

## Derived-actionables ledger
1. TASK: byte-exactness probe above (cpu-decode-roofline-program.md).
2. MONITOR: optional Zen 5 run of llm.asm itself (Q8_VNNI=0 vs 1, md5 of logits at -t 1/8/16).
3. DECLINE: porting the kernel (technique already integrated in the fork; single ISA fleet).

## Dive-surfaced sources
None.

## Prior context
intake-3517 dive (Dec 5): thread invariance came from whole-row partitioning, not from #134; this dive confirms the same for #137. intake-3057/3058 (llm.asm eBPF/ring-1 subprojects) are unrelated to this kernel; their corrections (marketing vs repo evidence) argue for treating the PR-body numbers as unverified.

SOURCE-QUARANTINE: url https://raw.githubusercontent.com/alesha-pro/llm.asm/f9e1d3434208d3a7b253e6c55ecdcdae21b36f81/shared/matmul.asm, retrieved 2026-12-06T10:14:24Z, sha256 1ffcf913a0d3. Excerpt (header comment of q8r_vnni_range): "16 rows (one per dword lane) against 16 tokens at a time".

Artifact audit: clean
