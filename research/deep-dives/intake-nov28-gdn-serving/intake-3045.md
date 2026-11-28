# ggml: support quant scales for fp8 and nvfp4

intake-3045#record · Sweep 2. [Primary source](https://github.com/ggml-org/llama.cpp/pull/28898)

## Evidence

The merged core API requires scale_weight for formats flagged by ggml_needs_scale and F32 scale tensors. Dense matmul accepts scalar or output-channel weight scales. Indexed matmul accepts scalar, per-expert or output-channel × expert weight scales, with scalar/expert activation scales. A scale input does not make low-bit activation storage supported.

- The API requires a weight scale when the storage type needs scaling. [ggml_mul_mat_ext L3418](https://raw.githubusercontent.com/ggml-org/llama.cpp/a386950136a817a6e0368446922a48431920103c/ggml/src/ggml.c)
- Indexed weights admit three explicitly checked scale layouts. [ggml_mul_mat_id_ext L3525](https://raw.githubusercontent.com/ggml-org/llama.cpp/a386950136a817a6e0368446922a48431920103c/ggml/src/ggml.c)

## Applicability and uncertainty

This is implementation evidence for the b12818 release, not another performance result. Confirm converter→loader→graph→backend uses the same scale axis and unsupported paths reject. Positive and negative CPU reference outputs are essential before any mixed-precision port.

On MI210 budget conversion, weight traffic and a scale epilogue for supported storage types. CDNA2 has no native FP8 matrix instruction. Zen 5 has AVX-512; check native CPU backend layout, packing and accumulator rounding against an explicit FP32 reference.

Read extent — Pinned ggml.c and selected relevant PR hunks; not all changed files reviewed.

## Derived actionables

**P4 · QUANT-SCALE-REBASE-WITNESS**. Build a pinned rebase fixture manifest for scalar, channel, expert and channel-by-expert scales with positive and negative CPU reference outputs.

The fork has prior narrow NVFP4 overlap. Scale sidecars, graph builder, M(O)E indexing, CPU repack and backend rejection all affect correctness. Use independent dense/routed microtensors and deliberately distinct per-axis scales, absent/wrong shape and F32-type negatives. Check views, split weights, LoRA and fallback declarations including the MoE cache. Preserve raw outputs and precise placement/refusal for all cases, hold out an expert permutation. Require agreement vs explicit F32 epilogue and no silent CPU fallback before a HIP compatibility run. Compare HBM/DDR bytes and conversion cost only when actual scaled models require it.

Owner and inspected implementation — [kernel-champion-and-promotion](../../../handoffs/active/kernel-champion-and-promotion.md). llama.cpp b1e1864cb ggml/src/ggml.c, src/llama-graph.cpp; root FOLD-CENSUS-1; b12818 ggml_mul_mat and ggml_mul_mat_id.

## Sources surfaced

Expanded from [intake-3036#record](intake-3036.md).
