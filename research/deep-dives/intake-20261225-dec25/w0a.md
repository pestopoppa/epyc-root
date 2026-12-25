# Stage-2 deep dive — worker w0a (run intake-20261225-dec25, policy stage2-quality/v1)

Entries: intake-4555 (FITQ 2.0 repo), intake-4556 (HyperHadamard blog), intake-4557 (Strata PR #11236). All three were read in full with the receipt tool (`receipts/w0a_reads.json`), along with these extras: the FITQ LICENSE file, the GitHub landing page raw anchor, and the complete 10-file `__pr.diff` for Strata #11236. Grounding views are pinned at epyc-root-main `1cccfaf3c`, epyc-inference-research-main `478a77892` and epyc-orchestrator-main `64cabac49`.

<!-- ENTRY: intake-4555 -->
## intake-4555 — FITQ 2.0: Fewest-Instruction Trellis Quantization (Morrowmake/fitq)

**Verdict: worth_investigating (relevance high).** The repo holds two separate projects. The first is the FITQ 2.0 format: a frozen v2.0 spec (CC BY 4.0) with a C99 reference decoder, a NumPy reader and 19 conformance vectors. The second is the Apache-2.0 `fitq` quantizer, which handles sensitivity allocation, LDLQ trellis encoding, personalization, +0 B row-scale healing and drafter conversion. They matter to us in different ways, so we score them separately.

**Mechanism: decode.** Each trellis code turns a 32-bit integer state into 4, 8 or 16 weights per step. There is no codebook lookup table, so the GPU kernel keeps the codebook entirely in registers (LDS stays free for tiles). The README puts the cost at 0.31–2.95 integer ops per weight across the 0.50–6.00 bpw ladder, against roughly 5 for EXL3. The decoded value is an *unsigned* 8-bit integer that goes straight to an INT8 matrix unit. A mandatory FP32 per-row scale (`s_row`) is applied in the epilogue. Activations are rotated by baked-in Hadamards and quantized to dynamic INT8 per 128-element block (`A8`). The container is ordinary sharded safetensors. Weights are stored in `input_major` `[K/16, N/16]` tile order with 256-byte alignment and 16 KiB shard padding so the files can be mmapped without copying, and each tensor carries a SHA-256.

**Quantizer.** Sensitivity comes from one backward pass that measures Fisher information and accumulates the output-gradient Hessian (`H_out`) at the same time. That pass drives two-sided LDLQ rounding through fused V16/V8/V4 encoders. `--personalize` takes calibration data from session logs while holding back a general-capability reserve. Healing tunes only the FP32 row scales by forward-KL distillation, so the checkpoint stays byte-identical in size.

**Steering checks.**
- The 16x16 tile packing is confirmed in the source (`[K/16, N/16]`).
- LUT-free INT8 decode is confirmed.
- Hadamard plus block-128 INT8 activations is confirmed qualitatively. The README gives no KLD or PPL figure for "virtually lossless", so we mark it PARTIAL.
- The "factored-centre epilogue" named in the steering note does not appear anywhere in the README (NOT-FOUND). The epilogue would have to come from FORMAT.md, which is why that file is queued for expansion.

**MI210 (gfx90a, CDNA2) analysis.** The README's headline is that INT8 gives "2× the theoretical throughput of FP16/BF16". That holds on NVIDIA tensor cores and CDNA3. It does **not** hold on CDNA2: on MI210, `v_mfma_i32_16x16x16i8` has the same peak as `v_mfma_f32_16x16x16f16` (about 181 dense TOPS/TFLOPS each). So for MI210 we mark this claim PARTIAL. What INT8 does buy on gfx90a:
- B fragments are half the bytes in VGPRs and LDS.
- No u8→FP16 conversion is needed. Our EXL3 Wave-3 path currently does that conversion with the 0x6400 magic-number trick before every `v_mfma_f32_16x16x16f16`.
- Accumulation is exact INT32, so rounding order is deterministic. That would have avoided the subnormal FP16 rounding-order PPL gap that EXL3 Wave-5 had to chase down.

The costs: activations become INT8 (the block-128 A8 scheme), and the unsigned weight code needs a zero-point. It can be corrected per output with `centre * sum(a_block)` (one extra FP32 FMA per tile per K=128 block). This is probably what "factored centre" refers to, but that is unverified.

The ROCm encoder is Wave32-only and explicitly refuses CDNA. Our MI210s therefore cannot *produce* FITQ checkpoints. They can still *consume* them if we write a decoder, since the format is engine-agnostic and the C99 reference is the oracle.

**Zen 5 EPYC 9655 analysis.** This is where the format fits best:
- u8 weights × s8 activations is exactly the operand signature of `vpdpbusd` (AVX-512 VNNI). Each instruction does 64 u8×s8 MACs per ZMM with no sign-fixup.
- Block-128 A8 lines up with two ZMM loads of activations per block.
- The decode works only on 32-bit integer registers with no LUT gathers, so it stays in ZMM lanes. Our EXL3 CPU path (`experiments/exl3_cpu/exl3_cpu.cpp`, `mul1_q8`) already calls `_mm512_dpbusd_epi32`, so the instruction plumbing is in place.

The thing to measure is decode ops/weight on Zen 5, compared with our EXL3 mul1 decode. On a ~460 GB/s DDR5 host, a 3-bpw model needs roughly 3.5 G weights/s/core-equivalent of decode to stay bandwidth-bound. Dropping from about 5 ops/weight to about 1–2 could move decode from compute-bound back to memory-bound at high thread counts.

**Colab lane (steering #47).** The CUDA quantizer supports sm_80+ and names both the A100 and the RTX PRO 6000. A Qwen4-35B-A3B FITQ conversion plus a DFlash2 drafter (`fitq drafter`) is technically feasible on a single G4. Under INF-89, new Colab spend needs operator approval, so this stays at monitor. If approved, validation is a KLD gate on EPYC using the C99/NumPy reader as oracle.

**Actionables.**
- (a) Expand FORMAT.md and `check_spec_20.py` (wave 1) to pin down the exact decode recurrence, the zero-point/centre epilogue and the A8 scaling.
- (b) Port the C99 decoder into a Zen 5 microbench (`vpdpbusd`, one FITQ code at 3 bpw) and compare GB/s and ops/weight against `exl3_cpu.cpp` mul1_q8 at 1/24/96 threads on NPS4.
- (c) Write an MI210 paper estimate: INT8 MFMA with no 2x uplift, but fewer VGPRs and no cvt. Only prototype it if (b) shows a decode-op advantage of 2x or more.

<!-- ENTRY: intake-4556 -->
## intake-4556 — HyperHadamard: layout-aware Hadamard transforms on Tensor Cores (Utkarsh, ICLR 2027)

**Verdict: adopt_patterns (relevance high).** The paper starts from the standard FWHT: log2 N butterfly stages, where stage k pairs indices that differ in bit k. A tensor-core MMA computing `H16·B` performs four of those stages at once. The obstacle is that the MMA writes its output in a different lane/register layout from the one it reads, so a fixed stage order forces warp shuffles or a shared-memory transpose between MMA groups. The key observation is that the stages commute, because each acts on its own Kronecker factor. A compile-time representation therefore tracks, for each fragment, which physical lane/register bit holds which logical axis and which axes are already done. After each MMA it picks the next four unfinished axes that happen to sit in the MMA's input positions. For N=256 this transforms bits {3,4,0,1}, swaps two register indices inside each lane, then transforms {6,7,5,2}: four MMAs, no shuffle, no SMEM. For N ≥ 4,096 the axes are split into two phases with one shared-memory exchange, and global memory is still read once and written once.

**Results.**
- **Figure `throughput`:** on H100 it stays at or above 98.3% of a measured 3.03 TB/s roofline from 256 to 32,768 points.
- **§Performance:** 2.98–3.03 TB/s across all eight sizes. HadaCore drops to 62–65% at 32,768 and issues 3.60x the warp instructions in BF16.
- **Nsight ablation:** forcing one extra layout materialization costs 1.75% (FP16) and 5.89% (BF16) latency.
- **Figure-5:** the BF16 speedup at 32,768 grows from 1.37x on A100 to 1.59x on H100 and 2.97x on B200. The faster the memory, the more the avoided transposes matter.
- **Table-1 (vLLM 0.14.0, H100):** the dense FP64 rotation fallback for the 14,336-wide QuIP W4A16 rotation is 95% of kernel time. A fused `H28⊗H512` kernel gives a 14.70x prefill speedup over that fallback, 1.915x over Dao-AILab+cuBLAS and 1.123x over HadaCore+cuBLAS. On Llama 3.2 1B, where vLLM already uses HadaCore, the gain is only 1.022–1.052x (prefill) and 1.014–1.019x (decode).

**Quality tables.**
- **Table-2:** with INT3 weights and per-token INT4 activations, a full-width rotation beats 128-channel blocks: Mistral 6.986→6.540 (−6.4%), Llama 12.082→10.582 (−12.4%).
- **Table-3:** with FP4 W4A4 the picture is mixed. On MXFP4, full width is best for Mistral (5.831) and the 128-block is best for Llama (7.607). On NVFP4, skipping the rotation lands within 0.2% of the best.
- **Our most relevant point:** with INT8 or BF16 activations, full width *slightly increased* perplexity relative to 128-channel blocks. That independently supports block-local rotation for INT8 activations, which is the regime FITQ's block-128 A8 and our EXL3 H128 both use. It also matches our QUANT-ROT-1 MambaQuant result that rotation gains shrink as scale granularity narrows.
- **Figure `rotation-plots`:** median per-token peak activation falls from 0.549 to 0.0530 (10.4x) over 14,336 channels.
- **Figure-6:** the Influence-Distillation FP32 projector drops from 33.2 to 19.0 ms (1.747x) with bit-identical outputs.
- **Figure-1 and figure-4** are the animated 256-point schedule and the register-layout explorer. Both illustrate the {3,4,0,1}→{6,7,5,2} sequence; their content is the schedule itself.

Code release is pending ("We'll release the code soon"), so this is a pattern to adopt, not a dependency.

**gfx90a wave64 MFMA transfer (our derivation, needs checking with amd_matrix_instruction_calculator).** For `v_mfma_f32_16x16x16f16`, lane L holds `r = L%16` and `g = L/16`. Each lane owns k = 4g+j (j = 0..3) for A[r,k] and B[k,r], and the output is C[4g+j, r]. Two things follow:
- C's row index is laid out exactly like B's k index. So the output of an X·H16 step (X loaded as the A operand) can be fed unchanged as the B operand of a following H16·D step.
- The first step transforms the four axes held in (lane bits 4–5, register bits 0–1). It also moves the untransformed axes into exactly those positions. The second MFMA therefore finishes the other four.

The result would be a 256-point FWHT per wave64 in **two** `v_mfma_f32_16x16x16f16` with no `ds_bpermute`, no DPP row shuffle and no LDS, plus an in-register FP32→FP16 repack between the two steps. Using a Kronecker H8⊗I2 constant as the second H16 gives two 128-point transforms (two tokens) per MFMA pair, which is EXL3's H128.

Our `fwht128` in `scripts/kernel_rnd/exl3_gfx90a/wave2_proto/exl3_fast_wave64_gemv_w2.hip` currently does seven `__shfl_xor` steps. On CDNA2, the xor-32 and xor-16 steps lower to `ds_bpermute_b32`, which goes through the LDS crossbar. For the decode GEMV that is a small cost. The bigger win is the EXL3-6 M≥64 prefill epilogue. There, the output Hadamard reserved 64 KiB of LDS per CTA, and splitting it off to 16 KiB more than doubled pp512 (548→1,212 t/s). An in-register MFMA output Hadamard could remove the LDS phase buffer altogether, raising occupancy and letting the full 64 KiB LDS go to the GEMM tiles.

**Zen 5 AVX-512.** A 128-point FP32 vector is 8 ZMM registers. Three of its stages (bits 4–6) are pure `vaddps`/`vsubps` between registers. The other four (bits 0–3) are within a register and need `vpermilps`/`vshuff32x4` or a 16x16 transpose. The paper's lesson carries over: don't restore the natural order. Run the four cross-register-friendly stages after a single 4x4 transpose that moves intra-lane bits into register-index positions. Then fold the leftover output permutation into the offline weight repack. EXL3/FITQ already bake the weight-side permutation in, so this is free at runtime. Our `had()` in `experiments/exl3_cpu/exl3_cpu.cpp` is the target to benchmark.

**Actionables.**
- (a) An MI210 microbench comparing the 2-MFMA H256 and dual-H128 against `fwht128` (7× shfl_xor) for cycles and VGPRs, gated on bit-exact parity with FP64 H128.
- (b) A prototype of an in-register output Hadamard inside the EXL3-6 BM128 epilogue to remove the 16 KiB LDS phase buffer.
- (c) A ZMM butterfly reorder in `exl3_cpu.cpp::had` with the permutation folded into the repack.

<!-- ENTRY: intake-4557 -->
## intake-4557 — Strata PR #11236: DeepSeek-V4.1-Flash (dsv41) sm_80+ MMA prefill, AVX2 CPU lane, multi-GPU borrow/DMA

**Verdict: worth_investigating (relevance medium).** This is a clean-room, 10-file draft PR (+6,016/−331 lines) against Strata v0.2.40 (`715c2c3`) for DeepSeek-V4.1-Flash-1214 IQ1_S + Engram-IQ4_NL + DSpark-MXFP4 on 1–2× RTX 3090 with a Zen 2 AVX2 host. It is the same model family as our DS41 lane (DS41F MXFP4 hybrid MI210+CPU, `C24-MOE-CACHE-CPUSHARE-SMOKE`). Every change is CUDA- or AVX2-specific. HIP paths are guarded off and AVX-512 was not run (Zen 2, `avx512=0`). So what we can take is the mechanisms, not the code.

**Results (tables 1–2, reversed ABBA, zero env vars).**
- **2x 3090:** 32k_dspark prefill 808.2→3152.5 tok/s (3.90x), 32k_plain 811.4→2982.5 (3.68x), short_plain decode 25.38→36.30 (1.43x), short_dspark decode 36.20→65.33 (1.80x).
- **1x 3090:** 32K prefill 907.2→2120.8 tok/s (2.34x), short DSpark decode 31.61→49.36 (1.56x).
- **Load time:** 54.1→63.4 s, from pinning `tail_bak` and pre-allocating room for 317 more hot VRAM experts.
- **Tables 5–6 (single-pass, not ABBA):** at 256K, cold prefill on 2x rises from 815.9 to 3,055.3 tok/s (3.74x; peak 3,560.3 at 128K). On 1x it rises from 858.9 to 1,724.0 (2.01x). Decode stays flat at 41.6–53.2 tok/s on 2x. Bit-exact 64-token SHA matches at 64K across all four arms.
- **Parity:** forward KL 0.002026, which is below the v0.2.40 TC-vs-no-TC noise floor of 0.002371. Top-1 is 98.05% and dNLL is +0.000990 with a 95% CI straddling zero. All AVX2 kernels are 0-ULP across 1,411,552 checks.

**Mechanisms in the diff.**
1. **Dense GEMM.** `mma_gemm_f16_f32_kernel<BM,BN,SPLIT_K>` runs a 3-stage `cp.async.cg` pipeline. It writes SMEM with a 16-byte-chunk XOR swizzle, `dst_c = tq ^ ((tr>>1)&3)`, at a 32-half row pitch, and reads it back with `ldmatrix.x4` using the matching `a_sw`/`b_sw`. CTA order is grouped by M (`kGroupM=8`) for L2 reuse. The epilogue issues STG.128 stores through `dsmem`. Split-K partitions the K=32 super-blocks by `blockIdx.y` and reduces through `mma_dense_reduce_sk_kernel`, with scratch capped at 8 MiB per stream, for the under-filled `wo_a`/`i_wq_b` grids. On consumer sm_86 it uses `mma.f16` accumulation flushed to FP32 every K=32 tile, which gets past GA102's half-rate FP32-accumulate cap. Against cuBLAS it wins 12/12 shapes at 1.02–1.74x.
2. **Sparse attention.** The tensor-core kernel uses `mma.m16n8k16` with `ldmatrix.x4[.trans]` and 25.2 KiB of SMEM, fitting 3 blocks/SM.
3. **Multi-column GEMVs.** NC = 1,2,4,6,8,16, so T=6 DSpark verification reads each weight row once. `lm_head` reaches 808 GB/s.
4. **AVX2 CPU kernels.** IQ1_S decodes its 11-bit index with vectorized shifts and no PDEP. It accumulates exact int16 (max |sum| 30,720 < 32,767). IQ2_XS reaches 67.0 GB/s, 84% of the 79.8 GB/s DDR4 ceiling. `q10_gate_up16_lut_tc` fuses the 16-row gate and up projections with SwiGLU, halving LUT loads, and reaches 67.5 GB/s.
5. **`xfer_put_dma`.** For hand-offs of 64 KiB or more, SM zero-copy stores to pinned host memory (4.29 GB/s) are replaced by `cudaMemcpyAsync` D2H plus an in-stream flag, reaching 23.88 GB/s (5.56x). It also adds `__ldcs` streaming loads and a `wplan2` two-pass verify, so VRAM-resident experts run before the streamed ones arrive.

**Community follow-ups.**
- **Tables 3–4 (RTX 5090):** IQ1_S decodes at 36.85 tok/s with 79.3 GB of experts on the CPU. Forcing full expert pinning (`STRATA_DS4_PIN_BY_NEED=0`) raised IQ2_XXS prefill by 51.9% and decode by 10.1%, at the cost of locking another 53.8 GB of host memory.
- **Tables 7–9:** reserving 1M context moved 118 experts to the host at a cost of +0.79%, and long-context retrieval at 131,146 tokens got 3/3 lookups right.

**MI210 (gfx90a) transfer.**
- **DMA threshold.** The DMA idea transfers, but the threshold does not. Our `NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1` closure (EIR@6bad3da17) found two regimes. Copies of 1 MiB or less go through ROCclr's CU-blit kernel (`__amd_rocclr_copyBuffer`) and stall 7.0–16.6x under compute load. Copies of 4 MiB or more go to hardware SDMA at about 28 GB/s (89% of Gen4 x16). A HIP port of `xfer_put_dma` therefore needs a threshold of 4 MiB or more, or batching of chunk hand-offs, rather than Strata's 64 KiB.
- **Swizzle.** The XOR swizzle maps to LDS: gfx90a has 32 four-byte banks, and `ds_read_b128` with the same `chunk ^ ((row>>1)&3)` pattern removes the conflicts. Our EXL3 Wave-3/4b MFMA kernels already run 0-spill tiles and in-kernel split-K counters, so split-K counts as covered.
- **FP32 accumulation.** The half-rate FP32-accumulate trick does not apply. CDNA2 MFMA FP16→FP32 accumulate already runs at full rate.

**Zen 5 transfer.** The AVX2 kernels avoid PDEP and stay 0-ULP. On Zen 5 the natural port is AVX-512 VBMI (`vpermb` for 64-entry grid lookups) plus VNNI `vpdpbusd` for the q8 dot, with 2x the vector width.

**Pinning.** The pinning result points the other way from our C24 recipe, which runs with `GGML_CUDA_NO_PINNED=1`. A paired A/B of pinned versus unpinned host expert buffers for DS41F hybrid prefill on MI210 is warranted.

**Actionables.**
- (a) A pinned-vs-unpinned DS41F hybrid prefill A/B on MI210 + NPS4.
- (b) A batched-SDMA hand-off (4 MiB or more) design note for the 2x MI210 layer-split.
- (c) An AVX-512 VBMI port screen of the IQ1_S/IQ2_XS dot and the fused Q1_0 gate+up+SwiGLU for the DS41 CPU lane.
- (d) Cross-reference the ISTA-DASLab DeepSeek-V4.1-Flash-1214 GSQ-RCO GGUF card, already dived on 2026-12-24 as intake-4500, for IQ1_S/IQ2_XXS quality before any CPU-lane port.
