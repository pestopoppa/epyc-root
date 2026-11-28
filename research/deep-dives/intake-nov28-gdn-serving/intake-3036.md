# llama.cpp b12818 — scaled tensor support

intake-3036#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/releases/tag/b12818)

## Evidence

Release a3869501 introduces scale-aware graph/conversion contracts. CPU tiled/repack and Metal epilogues appear in the delivered change; several other backends explicitly reject unsupported scaled work. Shared HIP sources do not prove coverage. The tagged HIP build requires at least 6.3; the live toolchain is 6.2.

- The release distinguishes four weight-scale layouts. [release change log, scale layout](https://github.com/ggml-org/llama.cpp/releases/tag/b12818)
- The release rejects quantization targets for which scales have not been computed. [quantizer rejection](https://github.com/ggml-org/llama.cpp/releases/tag/b12818)

## Applicability and uncertainty

No measured speed gain. Treat as a rebase and format-compatibility question. A native FP8/NVFP4 tensor-core route is unavailable on gfx90a. Native supported F16/INT8 conversion and adjacent scale multiplication have different rounding, extra bytes and placement costs.

On MI210 budget conversion, weight traffic and a scale epilogue for supported storage types. CDNA2 has no native FP8 matrix instruction. Zen 5 has AVX-512; check native CPU backend layout, packing and accumulator rounding against an explicit FP32 reference.

Read extent — Release notes, PR overview and selected converter/backend/loader/test hunks among 224 changed files. No release build.

## Derived actionables

**P4 · QUANT-SCALE-REBASE-WITNESS**. Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.

The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness. Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives. Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it.

Owner and inspected implementation — [kernel-champion-and-promotion](../../../handoffs/active/kernel-champion-and-promotion.md). llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id.

## Sources surfaced

Selected companions: [intake-3045#record](intake-3045.md) — ggml: support quant scales for fp8 and nvfp4.
