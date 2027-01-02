# Stage-2 Wave-2 kernel source review

<!-- ENTRY: intake-5365 -->

## CUDA: MXFP6_E2M3 support with a matrix-vector kernel for decode

The CUDA proposal adds a way to test MXFP6 as a storage format while holding the representable weights fixed. Its control is a Q8_0 copy of the MXFP6 weights, with output and embeddings kept at Q8_0. The proposed decode path expands four six-bit codes into signed byte lanes, performs an integer dot with the Q8_1 activation block, then applies the scale. The full diff includes the parent CPU and GGUF work. The CUDA additions are distinguishable in the conversion, unpack, dot, dispatch and configuration hunks. The payload is unaligned across successive 25-byte blocks, and the dot hunk assembles the three code bytes explicitly. That detail matters when considering wider HIP loads.

The single table shows a decode gain in all four NVIDIA rows alongside a prompt-processing loss in all four rows. The prompt path materializes dequantized weights before cuBLAS, and larger routed batches also sort tokens by expert. The CUDA test sweep and reported exhaustive decoder comparison warrant a precise porting fixture. AMD support checks and missing AMD MMVQ configuration rows constrain what can run on MI210 from this patch. Use #36194 and #36488 for the distinct CPU format and repack work. For a future experimental HIP arm, compare raw decoder integers and scale edge cases first, then prove device dispatch and compare dense and routed decode with the identical-value Q8_0 control. Measure prefill separately so conversion and fallback costs remain visible.

[Retained source URL](https://github.com/ggml-org/llama.cpp/pull/36327)

<!-- ENTRY: intake-5366 -->

## [FATTN][gfx906/gfx908] Comprendre les spills introduits par le builtin fdot2

Issue #38 isolates resource pressure after the broad fdot2 substitution in the parent draft. The ROCm 7.2.4 device-only sweep runs actual F16/F16 tile translation units and shows that spill incidence depends on architecture and shape. For the matched gfx908 128/128 symbol, scratch instructions fall inside the KV-loop region, which makes the substitution worth screening even if the arithmetic is correct. The counts describe static instructions. Their execution frequency depends on the dispatched kernel and workload. The diagnostic replay keeps nearly all spills after switching the same IR back to dot2, so the compact encoding alone cannot explain the pressure. The first causal scheduling or live-range divergence remains open, as does reproduction under the precise CI inputs.

For MI210, attach the matched-symbol IR/MIR/ISA comparison to the existing #36509 correctness work. Check allocation, occupancy and scratch for the local tile and vector subsets as well as instruction separation at accumulator reads. Include D128/C16, D256/C32 and the tuned FA256 helper, where crossing the existing VGPR budget can matter even with zero spills. The older gfx906/gfx908 numbers establish a compiler failure mode to test on gfx90a. Existing Wave 0 gfx90a disassembly addresses the hazard separately. Keep #36511's MMQ low-lane FP32 scale product and independent correction in its own experimental arm. That narrow arithmetic change supplies a separate correctness and dispatch question from the Flash Attention helper selection.

[Retained source URL](https://github.com/thelittlefireman/llama.cpp/issues/38)

<!-- ENTRY: intake-5367 -->

## [Perf][MoE] Load packed INT4 weights along K in the Triton WNA16 pointer path

The proposed packed-K branch changes byte addressing inside the regular Triton pointer path. Where adjacent K positions share one byte, the new load tile traverses the actual packed byte extent. It unpacks and interleaves the two nibbles in order, then presents the original K-by-N tile to the dequantization and dot code. The diff enables this only for aligned, contiguous packed W4A16 weights and full K blocks. Inspect dispatch for both projections independently, since the input dimension and layout can differ between them. The offset and padded partial-K tests matter because a silently disabled fast path can still give byte-identical outputs.

The reported benefit spans several workloads. On the RTX 4090, GLM serving gains at all three tested concurrencies. Concurrency eight has the most pairs, with roughly doubled aggregate output rate on the fixed prompt and completion lengths. The FP16 and BF16 synthetic operator cases agree in direction, and a separate SM120 reviewer reproduces a similar reduction on the same shapes. Qwen1.5 GPTQ's single-stream rates include startup, so the TPOT and TTFT table explains what moves. TPOT improves at both lengths. Short-input TTFT varies with run order and the author measured substantial baseline repeat variation. The reviewer finds added spills for some small shapes even though the full measured call is faster. Exact replay and operator parity coexist with unresolved differences under concurrent generation, and the Qwen3.5 GSM8K sample leaves quality equivalence open.

For ROCm, first isolate the packed loads against the generic pointer arm with weights, routing, tile configuration and dequantization fixed. Then compare with the group-aligned #74496 arithmetic where its predicate is eligible. That patch hoists group scale and zero-point work, whereas #75117 isolates the byte-load layout and admits symmetric and asymmetric cases. The gfx12-oriented #74827 and ROCm #1513 give separate comparison arms with different dispatch. Gfx90a needs its own compile and execution evidence for both projections. Inspect emitted loads, VGPRs, scratch, and alignment/tail fallbacks before timing. Use the paired operator improvement as the first performance criterion and preserve concurrent schedule and raw logits for a later serving comparison.

[Retained source URL](https://github.com/vllm-project/vllm/pull/75117)
