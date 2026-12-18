# w1a: intake-4276 (lifeiteng/llama.cpp ftq branch, ftq.cu) — 2026-12-18
Expands intake-4241 (FTQ repo; see d01). Read FULL: ftq.cu, ftq.cuh, CMake diff.

## Findings
- **ftq.cu is glue, not kernels.** It wraps external `ftq/ftq_cuda.h` (`ftq_cuda_gemm_f32_device`, `..._moe_gemm_...`, `ftq_cuda_decode_f16_device`, `get_rows`). No PTX asm, `__shfl_*`, `__dp4a`, `cp.async`, wmma/mma or LDS sizing appears in the file; its only own kernel is `ftq_strided_glu_f32_kernel` (elementwise GLU). The 0.125 bpw trellis decode lives in libftq (not read) — CUDA-specific audit of it is OPEN.
- **Dispatch (mul_mat_vec):** FP16-MMA (5.5-8.0 bpw) fused for M<=128, else decode_f16 + cuBLAS; W8A8 INT8-MMA (1.5-4.5 bpw) fused for 32<=M<=256 (env `GGML_CUDA_FTQ_W8A8`, default on), M=512 falls back. MoE fused table kernel only up to `FTQ_FUSED_MOE_MAX_TOKENS=8`.
- **Layout visible from host code:** 16x16 tiles (`FTQ_TILE_DIM`), cols padded to 16 (or 128 with `FTQ_FLAG_ROT_IN_128`, i.e. FWHT-128), blob sections: row_meta (`FTQ_FLAG_VAR_RATE`, per-row payload offsets), scales (fp32/fp16), signs_in/out (16 B per group), optional custom LUT. Exact 0.125 bpw bit packing is NOT in these files.
- **Fusions:** bias, GLU (SWIGLU/GEGLU/OAI/CLAMP), packed gate-up, ext-up, MoE weighted-reduce; CUDA-graph pinning/eviction epoch (relevant to our HIP graph capture work).
- **Build:** CMake adds `GGML_USE_FTQ` and links `ftq_cuda` only under the CUDA target; no HIP branch.

## MI210 (gfx90a) port cost
Blockers: libftq source/license (AGPL per 4241), trellis decoder rewrite for wave64 (our common.cuh defines WARP_SIZE 32 unconditionally, so ggml HIP kernels use 32-lane logical warps on wave64; libftq would need its own wave64 decision), W8A8 path maps to INT8 MFMA (available on gfx90a) but needs new tiles; no cp.async so async staging must be plain LDS double-buffering; 64 KB LDS ok. Compare: our mmvq.cu is dp4a-based fused dequant-GEMV with no cuBLAS crossover logic of this kind. Zen 5: AVX-512 path exists upstream in libftq (per 4241).

## Verdict
worth_investigating but low priority: MONITOR. Dispatch-threshold pattern is the cheap takeaway.
