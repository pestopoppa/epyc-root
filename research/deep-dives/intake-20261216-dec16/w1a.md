# Dive w1a — Stage-2b Wave-1 literature expansion (intake-4161..4164)

Read-only cross-check against `/mnt/raid0/llm/llama.cpp` and `handoffs/active/`. Structured data: `dive-20261216/stage2/w1a.json`.

## intake-4161 — llama.cpp #34310, pipelined quantized MoE MMQ (CUDA, open)
- Two-stage `cp.async` double-buffering of weight+Q8_1 activation tiles; tiles processed in expert order for L2 reuse; tile width J chosen from mean tokens/expert; legacy MMQ fallback. Q4_K/Q5_K/IQ4_XS, fused gate/up SwiGLU. +6.3..8.4% pp on DGX Spark (sm_12x), Qwen4-35B-A3B UD-Q4_K_M.
- Diff gates on `ggml_cuda_mmq_kq_pipe_cc` (sm_12x only). **Not portable as-is to gfx90a**: CDNA2 has no `cp.async`; the repo's `cp-async.cuh` exposes only `cp_async_cg_16`/`wait_all` (CUDA path). Our fork already has a gfx90a Q8_0 MUL_MAT_ID prefill path (`mmq.cu:88`, W32W).
- Portable ideas: expert-ordered tile scheduling (L2 is 8 MB on MI210, so reuse window is small; test), mean-tokens/expert width dispatch. Verdict: adopt_patterns, MONITOR; any trial needs a futility look.

## intake-4162 — LLVM GCNHazardRecognizer.cpp (gfx90a rules)
Searched the file: no "CDNA2" string; gfx90a is `hasGFX90AInsts()`.
- **MFMA/MAI:** `checkMAIHazards` dispatches to `checkMAIHazards90A` (gfx90a+) vs `checkMAIHazards908`; `checkMAILdStHazards` returns 0 on gfx90a+ because `checkMAIVALUHazards` covers VALU/VMEM/DS/EXP readers of MFMA results. Wait states are tabulated by pass count (2/4/8/16), SMFMA vs XDL vs DGEMM, overlapped SrcC vs SrcA/B (gfx940/950 tables are separate; not transcribed).
- **gfx90a-only HW bug:** a DGEMM between a VALU write and a VMEM read makes SQ skip two wait states; compiler adds `DMFMABetweenVALUWriteVMEMRead = 2` (gated `hasGFX90AInsts && !hasGFX940Insts`).
- **VMEM/SMEM:** `checkVMEMHazards` 5 wait states for VALU-written SGPR read (subtarget-gated, `hasVMEMReadSGPRVALUDefHazard`); `checkSMRDHazards` 4 wait states is SI-only (`hasSMRDReadVALUDefHazard`); `fixSMEMtoVectorWriteHazards` is gated by `hasSMEMtoVectorWriteHazard` and asserts non-extended waitcnts; waitcnt decode only used to recognize mitigation (lgkmcnt==0).
- **Padding:** `-amdgpu-mfma-padding-ratio` fills neighbor-MFMA latency with `s_nop` (default 0).
- Handoff cross-check: `autokernel-akx-program.md:69` (AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1, 4 advisory rules HOLD / 1 GO) has no MFMA wait-state rule; this file is the ground truth to add one. No handoff mentions `s_nop`/hazard tables. Relevance high for hand-asm only; hipcc already runs this pass.

## intake-4163 — llm.asm #316, quantizer read scale buffer not sx_norm
- Hand-asm host launcher kept a value in RAX across `ARG64_AT` (scratch), so quantizer input was `imma_sc`; `imma_input` still claimed `imma_q` = Q8_0(sx_norm) => every P21 GEMM read wrong X. Shape-dependent: dim 1024 always, dim 2048 never (35B byte-identical) => small-model-only symptom.
- Method worth stealing: ablation-switch bisection (cosine 0.311 vs 0.9998), snapshots proving kernel correct / launch wrong, scripted scan for the bug class.
- Transfer: cache-validity of a derived quantized copy must key on source identity AND length/shape; add dim-varying cases to regression corpus (cf. `GDN-INV-REGRESSION-CORPUS-1`). Not a code port.

## intake-4164 — IBM/swe-kernel-bench-harness
- `skb time-gold`/`time-solution`/`report`, paired gold-vs-solution timing, same `benchmark_worker.py` locally and submitted, anti-cache + input-isolation tests. v0.1.0, pre-release, README: NVIDIA GPU + CUDA-13 image (`nvrtc_patch.py`); no ROCm path. Tasks live in IBM/swe-kernel-bench. Verdict not_applicable as a runner; design ideas only (see benchmark-suites.md).

## Stage-2b expansion
1. https://github.com/ggml-org/llama.cpp/pull/34805 — expert-ordered tile follow-up (from intake-4161).
