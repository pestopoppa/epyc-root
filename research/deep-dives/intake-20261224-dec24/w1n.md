<!-- ENTRY: intake-4536 -->
# micro58-axcore: AxCore artifact-evaluation repository

Run `intake-20261224-dec24`; worker `w1n`; policy `stage2-quality/v1`. Source: the repository README at https://raw.githubusercontent.com/CLab-HKUST-GZ/micro58-axcore/HEAD/README.md (1,540 bytes, raw sha256 `1d17adc5…`). The read receipt covers all 1,250 extracted characters. I also inspected the GitHub page sidecar and the LICENSE extra (BSD 3-Clause, Copyright (c) 2025 CLab@HKUST(GZ)). Verdict: **worth investigating**, relevance **low**. The entry was expanded from intake-4504 (TensorBridge) because worker w0i traced TensorBridge's FPMA identity (floating-point multiply implemented as an integer add in the encoding domain) back to AxCore.

## What the repository is

This is the artifact-evaluation package for "AxCore: A Quantization-Aware Approximate GEMM Unit For LLM Inference" (MICRO'25). It has a Zenodo DOI, 10.5281/zenodo.16735520. The README maps four top-level trees to the paper artifacts they regenerate:

- `Hardware/AxCore` holds the hardware design (`project/`, `hw/`). This is the RTL for the approximate GEMM unit.
- `Software/AxCore` is a PyTorch framework with `approximation_computation/`, `evaluation/` and `scripts/`. It reproduces the paper's Table 2 and Table 3, which are presumably the model-accuracy tables under approximate GEMM.
- `Software/axcore_simulator` (`run_axcore.py`, `EnergyAll.py`, `params/`, `scripts/`) evaluates performance and energy and reproduces Figure 17.
- `Profile` (`fig2_cal.py`, `fig2.py`) measures what share of runtime GEMM operations take in OPT and LLaMA models across sequence lengths, reproducing Figure 2.

The README is a directory map, so all of the quantitative content (accuracy deltas, energy and area numbers) lives in the paper and in the code it points to. The paper itself is a separate artifact from this README. For this entry I treat the README's directory-to-artifact statements as the verified claims.

## Mechanism relevance to our stack

w0i's dive on TensorBridge (intake-4504) declined the FPMA-to-FP8 bridge on gfx90a. The reason is concrete: CDNA2 MFMA takes FP16, BF16, INT8, FP32 and FP64 operands, and FP8 operands only arrive with gfx940 and later. w0i kept one related row at **monitor**: applying the encoding-domain scale to FP16/BF16 operands instead. On MI210 that row needs numeric error bounds. We need the error FPMA introduces when a 4- or 6-bit code is combined with an E4M3/E8M0/FP16 scale by integer addition, compared with an exact multiply. AxCore's `Software/AxCore/approximation_computation` is the most likely place to find a ready-made, bit-accurate PyTorch emulation of that approximate multiply. If it is a numeric emulator rather than a cycle model, it can serve as a CPU-side oracle and save us writing one from scratch. That is the entire value of this entry to us, and it is why I set relevance to low rather than medium.

## Transferability

- **Hardware/AxCore (ASIC RTL): decline, concrete technical non-transfer.** The unit is a silicon datapath proposal. Neither the MI210's fixed MFMA datapath (`__builtin_amdgcn_mfma_f32_16x16x16f16` in `ggml/src/ggml-cuda/mma.cuh` at llama.cpp `b50185a54`) nor Zen 5's AVX-512 units can be changed. The reason here is the fixed hardware, not build cost.
- **PyTorch approximation emulator: monitor.** Useful as an offline oracle for w0i-A4 if that study is scoped. The emulation runs on the EPYC host in Python, so it does not compete for MI210 time.
- **Profile/fig2 GEMM share: covered.** Our kernel campaign already does per-op attribution on both CPU and GPU, including the Q6_K dot path `ggml_vec_dot_q6_K_q8_K`. A GEMM-share figure for OPT/LLaMA adds nothing new for current champion models.

## Recommendation

Proposal RI4536-A01: if and only if w0i-A4 (FPMA retargeted to FP16/BF16 operands) enters Stage 3, read `approximation_computation/` and check that its rounding matches TensorBridge's FPMA identity. If it does, use it to produce per-format-pair error histograms against an exact FP32 reference. The probe stops after one format pair if the code turns out to be a hardware cycle model. Nothing here needs MI210 time. The BSD-3 licence permits reuse of the emulation code inside our tooling with attribution.

<!-- ENTRY: intake-4537 -->
# FP6-LLM / TC-FPx: FP6-centric algorithm-system co-design for LLM serving

Run `intake-20261224-dec24`; worker `w1n`; policy `stage2-quality/v1`. Source: arXiv 2401.14112v2 HTML (https://arxiv.org/html/2401.14112v2; raw 268,249 B, sha256 `db686612…`; 69,957 extracted characters). The read receipt covers all three chunks: Sections 1–9, Tables 1–2, Figures 1–14 and Algorithm 1. Authors: Xia, Zheng, Wu, Chen, Yao, Youn, Bakhtiari, Wyatt, Zhuang, Zhou, Ruwase, He and Song (University of Sydney, Microsoft, Rutgers). Verdict: **adopt_patterns**, relevance **medium**. w0i expanded this entry from intake-4504 as the FP16-target counterpart of TensorBridge's FP8 bridge. FP16 is an operand type that gfx90a MFMA actually supports, so this is the closer analogue for MI210.

## Problem and design choices

The paper targets weight-only FPx×FP16 inference (W6A16 in its evaluation). Token-generation GEMMs at small batch are bound by DRAM bandwidth. Cutting weights to 6 bits reduces DRAM bytes by roughly 2.7× against FP16, and the paper argues that FP6 keeps quality where INT4 does not. The authors make two design choices.

1. **Use Tensor Cores.** Figure 1 shows that AWQ's SIMT-only W4A16 kernel degrades sharply as batch grows, because SIMT cores are an order of magnitude slower at matrix math and dequantization competes for the same SIMT units.
2. **Fuse dequantization into a single kernel.** Figure 2 explains why: the dual-kernel approach writes FP16 weights back to DRAM and reads them again, which doubles DRAM traffic.

The paper names two obstacles to doing this:

- **Memory access at a 6-bit width.** Shared-memory and global-memory accesses are 32-bit and 8-bit aligned. When a thread reads a 12-bit pair out of a 32-bit word, 62.5% of the bits are wasted, or 81.25% when the pair straddles two words (Figure 3b).
- **Dequantization cost.** Rebuilding an FP16 exponent from an FPx exponent requires bias arithmetic, and that cost is paid for every weight at every decode step.

## Mechanism

**Ahead-of-time bit-level pre-packing (Section 5.2, Figure 5).** Every 32 x-bit weights are combined into x 32-bit words per thread. The packing has two steps:

1. **Per-thread gather.** Each 64×64 warp tile is split into four slices, and each slice into four 16×16 chunks. From each chunk, the weight pairs that a given thread feeds to `mma` are picked in consumption order. Each thread ends up owning 128 x-bit weights.
2. **Jagged warp-level interleave.** The first 32-bit word of every thread is stored, then the second word of every thread, and so on.

The result is 128-byte-aligned data that `cp.async` copies from DRAM to shared memory without change. Warp reads of consecutive 32-bit words are then bank-conflict-free. For 6-bit weights the format splits each weight into a 2-bit and a 4-bit segment, so both segment streams are power-of-two aligned and are pre-packed separately (Section 5.3, "Weight Split and Stitching"). An extra offline pass reorders segments into the order #2, #4, #1, #3 with strides of 6 and 4. This lets four weights be stitched with four instructions.

**SIMT-efficient runtime (Section 5.3, Figure 6, Algorithm 1).** The FP6 exponent is copied directly into the FP16 exponent field, and the bias difference is corrected afterwards by multiplying by an FP16 constant 2^(bias_fp16 − bias_fpx). That multiply folds into the per-channel scale multiply. The cast then costs two ANDs, one shift and one OR. Treating a 32-bit register as four byte slots dequantizes four weights per instruction sequence, using the masks `0x80808080`, `0x1f1f1f1f`, `0x9f009f00` and `0x009f009f`.

While checking Algorithm 1 line by line, I found that line 30 writes `Multiply(R1, …)` where `R2` is evidently intended. Any port should be validated against a scalar reference rather than transcribed from the pseudocode.

**Slice-by-slice pipeline (Section 5.4, Figure 8).** Only one K-slice is dequantized into the register buffer A1 or A2 at a time, which needs 4× fewer registers than dequantizing a whole tile. The kernel overlaps three things:

- `cp.async` global loads, with the barrier placed after slice k=2;
- LDS reads plus the dequantization of slice i+1;
- `mma` on slice i.

Weights are loaded with `lds` rather than `ldmatrix`, because the packed layout does not satisfy `ldmatrix`'s layout constraints. The kernel is about 1.2K lines of CUDA built on Flash-LLM, ships as a `.so` with C++ pre-pack APIs, and is integrated into DeepSpeed.

## Quantitative findings

**Kernel level** (A100-40GB, CUDA 11.8; LLaMA-7b…65b and OPT-30b…175b shapes; batch 8/16/32; Figure 9):

| Baseline | Average speedup (batch 8 / 16 / 32) | Maximum speedup |
|---|---|---|
| cuBLAS W16A16 | 2.2 / 2.2 / 2.0× | 2.6× |
| TensorRT-LLM W8A16 | 1.3 / 1.3 / 1.2× | 1.9× |
| BitsandBytes W4A16 | 7.6 / 7.5 / 6.6× | 8.9× |

BitsandBytes is a weak baseline: it uses the dual-kernel path and runs at 29.6% of cuBLAS speed. Above batch 128 all three Tensor Core kernels converge, because they become compute-bound.

**Hardware utilisation** (Nsight, Figure 10):

- cuBLAS saturates DRAM bandwidth (>80%) while leaving Tensor Cores under 50%.
- FP6 cuts DRAM traffic by up to 2.7×.
- Dequantization raises average ALU utilisation from 6.36% to 38.8% and FMA utilisation from 0.33% to 16.64%. This is the real SIMT budget the scheme consumes.

**Against 4-bit** (LLaMA-65b layers, Figure 11): TC-FPx runs at 1.06/1.04/0.94× the speed of fine-grained W4A16 at batch 8/16/32, and 16/17/24% slower than coarse W4A16. In the memory-bound regime, 6-bit costs only a few percent of decode speed relative to group-wise 4-bit.

**End to end** (A100-80GB, DeepSpeed, 0.5K prompt and 1.5K generated tokens with EOS ignored; metric is tokens per GPU-second):

| Model | Configuration | Result |
|---|---|---|
| LLaMA-70b (Figure 12) | FP6 on 1 GPU vs FP16 on 2 GPUs (≈130 GB of FP16 weights); both capped at batch 32 | 1.69–2.65× tokens per GPU-second. TC-FPx is 1.20× faster than cuBLAS on half the GPUs and NCCL is eliminated. |
| OPT-30b (Figure 13) | FP6 reaches batch 16; FP16 maxes out at batch 4 | 319.1 vs 78.8 tokens per GPU-second (4.05×). At equal batch 1/2/4 the gain is 1.91/1.84/1.72×, and the kernel is 2.39× faster on average. |
| LLaMA-13b (Figure 14) | Same batch for both | Only 1.23× end to end, although linear layers are 2.11× faster: other kernels plus launch and synchronisation idle time dominate at small model size. |

**Quality evidence** (Tables 1–2) is cited from ZeroQuant(4+2):

- FP6 with coarse scaling stays within +0.70 PPL of FP16 at LLaMA-1B and within 0.07 PPL at 13B and 65B.
- On HumanEval-X JavaScript, FP6 is within 0.54 pass@1 of FP16.
- INT4 loses 1.35–6.35 pass@1 points and collapses at 1B.

I noted two internal inconsistencies:

- Section 1 quotes a 1.45× speedup against W8A16 for Figure 1, while Section 3 quotes 1.42× for the same figure.
- The 4.05× OPT-30b headline mixes the larger batch that freed memory permits with the kernel speedup itself.

## Transfer to MI210 (gfx90a) and EPYC 9655

**What transfers directly:**

- The bit tricks use only 32-bit integer ALU operations and an FP16 multiply (`v_and_b32`, `v_lshrrev_b32`, `v_or_b32`, `v_pk_mul_f16`).
- The fused dequantization feeds `__builtin_amdgcn_mfma_f32_16x16x16f16`, already used in `ggml/src/ggml-cuda/mma.cuh` at `b50185a54`.
- The argument that jagged packing avoids bank conflicts holds for gfx90a's 32-bank LDS.

**What must be re-derived:**

- The per-lane gather order, because MFMA lanes in wave64 hold four halves each, unlike the `mma.sync m16n8k16` pairs.
- The 64-thread interleave.
- The asynchronous copy stage. CDNA2 has no direct `cp.async` equivalent, so it maps to either register-staged global loads or the MUBUF LDS-DMA path. That choice needs a rocprof check.

The 4× register saving from slice-wise dequantization matters even more on gfx90a, where VGPR pressure caps occupancy. The VALU headroom also needs profiling: on A100, dequantization used about a third of ALU capacity, and on CDNA2 the VALU budget is shared with MFMA issue.

**Where it fits our stack.** Our existing 6-bit path is GGML `Q6_K`: integer weights with 16-element sub-block scales, served through MMQ's int8 MFMA tile loaders (`mmq.cuh` `AMD_MFMA_AVAILABLE`) with q8_1 activations. FP6 E3M2 would therefore be a new ggml type, which is a substantial change. The cheaper and more immediate gain is the pattern set:

- register-resident dequantization;
- the byte-slot cast;
- slice pipelining.

These can be applied to the EXL3 HIP kernel, whose `decode_lds` stage currently stages expanded weights in LDS. This converges with w0i's adopt rows for intake-4504.

**The one-GPU argument.** The paper's single-GPU LLaMA-70b result maps onto our situation as fitting a model on one 64 GB MI210 that currently needs both cards. That is a placement win, not just a kernel win.

**EPYC 9655.** On Zen 5 the byte-slot cast becomes `vpand`/`vpsrlw`/`vpor` on 512-bit registers, but CPU decode already dequantizes in registers ahead of VNNI dot products, so the added value is small. I declined that row on concrete technical grounds.

## Recommendations (proposals)

- **RI4537-A01 (epyc-cpu): FP6 quality screen.** Fake-quantize a current champion to FP6 E3M2 with per-channel scales, plus a g=128 arm, and compare full-vocab KLD against BF16 alongside the Q6_K and Q8_0 GGUFs. There is a futility look at the halfway point. Kernel work on a new FP6 type proceeds only if FP6 matches or beats Q6_K at equal or fewer bits per weight. This follows our rule of measuring before investing.
- **RI4537-A02 (text-serving): pattern transplant into one gfx90a fused-dequant kernel.** Start with EXL3: keep FP16 weights in VGPRs, dequantize per K-slice, interleave VALU dequantization with MFMA issue, and use the byte-slot integer cast where the format allows. Change one feature per build, stop on any output mismatch, and record VGPR count, occupancy and VALU/MFMA busy percentages alongside decode tok/s with np/ctx stated.
- **Expansion.** The official `usyd-fsalab/fp6_llm` repository (sm_80 CUDA) is skipped for Wave-1 on concrete technical grounds: the HIP port re-derives the layouts, and the paper fully specifies the bit-level logic. Recheck it if A01 is favourable or an upstream ROCm port appears.

MI210 and EPYC empirical evaluation of all of the above is deferred to Stage 4.
