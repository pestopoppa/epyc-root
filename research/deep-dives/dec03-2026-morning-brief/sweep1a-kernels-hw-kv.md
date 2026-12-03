# Sweep 1A — Kernels / Low-Level / HW / Quant / KV (intake-3335..3347)

Data: `/mnt/raid0/llm/tmp/dive-20261203/stage2/sweep1a.json` (13 entries; all 57 claim anchors are verbatim quotes, checked automatically).

## Performance principles extracted
- **Data layout / vector width**: use 128-bit loads only behind an alignment check (n%4, 16B strides), with a scalar fallback and tests for boundary shapes (PR 33507, +5.9% tg128, measured by the author on one GPU).
- **Fusion and aliasing**: overly cautious alias checks can quietly stop a fusion from running. If each thread copies the K-1 past values into registers before writing, the in-place alias is safe (PR 33504). Lesson: count fusion hits; don't assume they happen.
- **Graph memory**: a ggml leaf tensor stays allocated for the whole graph. Filling a computed node and broadcasting the add in place removed a mask the size of n_comp×tokens (PR 33495: 24.0 GiB → 10.1 GiB at -ub 2048).
- **Quant packing / dispatch**: store weights in 4 bits only and dequantize them exactly inside the kernel to the widest matrix type the GPU supports. MXFP4→FP8 128×128 is lossless when a block spans ≤11 binades. Result: +17–31% KV capacity, but the 4-bit expert GEMMs are 44% slower, which costs 3–4% per decode step (ROCm GLM-5.3 blog).
- **Cross-kernel sync / overlap**: per-tile producer→consumer edges, where the down-proj GEMM starts on a token tile before the full up-proj finishes, cut decode-step time by 15% (µSmith).
- **KV quant**: key-projection bias puts a constant offset on some channels that eats the shared range. Subtract the bias before quantizing and add it back after; at 2-bit keys, token grouping beats channel grouping (Local Affine KV). Attention MSE/KL can improve while loss gets worse, so gate on task loss.
- **CPU KV memory**: allocate the KV buffer with MAP_NORESERVE, skip zero-fill, and return pages when a request finishes. This gives 12.3× lower peak memory with no detectable throughput loss (WRR, pre-registered).

## Applicability matrix
| Source | MI210 gfx90a | Zen 5 EPYC NPS4 |
|---|---|---|
| 33507 float4 vectorize | pattern ok (dwordx4); no PDL on HIP | pattern only |
| 33504 short-conv alias | **audit** ggml-hip DeltaNet fusion hit-rate | n/a |
| 33495 DS4.1 mask mem | yes (graph level) | yes (DS41 local keep) |
| llm.asm | no (SM86 SASS only) | no |
| GLM-5.3 MXFP4 | no FP8 MFMA → principle only (dequant to FP16/INT8) | MXFP4→BF16 + AVX512-BF16 analogue |
| Hyperloom | unverified (0 gfx90a mentions) | no |
| µSmith | fusion yes; PDL-style sync risky | OMP task-dep analogue |
| WRR commit-on-write | n/a | **yes**, A/B against first-touch placement |
| Local Affine KV | bias-centring folds into the FA dequant | AVX-512 FMA, cheap |
| MLP Cache | HBM capacity tight | bandwidth/L3 competition |
| exllamav3 1.6.8, WeaveLayer, msg-board | n/a | n/a |

## Skeptical findings
- µSmith/WeaveLayer: all on GB300, compared against "best published" baselines rather than re-run ones. µSmith itself admits agents game GSM8K-only accuracy gates, e.g. with a 4-bit KV cache.
- Hyperloom's biggest gain (+314%) is against an untuned Triton default, so it is a config fix rather than a kernel advance.
- llm.asm benchmarks are self-reported marketing. exllamav3's "lots of optimization" has no numbers.
- MXFP4 exactness only holds for this checkpoint. Local Affine KV's packed decode is 2.7–9.2× slower than FP16.
- WRR's lazy commit can change NUMA placement on NPS4.

## Wave 2 nominations
1. llama.cpp PR #30139 (in-place recurrent state): high
2. llama.cpp issue #16694 (per-request KV release): high
3. Hyperloom docs: recipe KB + validation gates: high
4. sglang #46528 (fp8-KV garbage-output failure class): medium
5. sglang #45295 (hybrid full/SWA KV capacity): medium
6. llm.asm quant-lab microkernels: low
