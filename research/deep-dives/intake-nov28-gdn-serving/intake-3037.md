# CUDA: one thread per row for soft_max and sum_rows on short rows

intake-3037#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/pull/33187)

## Evidence

The CUDA patch maps contiguous short rows to separate threads with fast row indexing. The Hy4 Q2_K_XL author panel reports 66→87, 39→73 and 17→48 tokens/s at 8K, 32K and 107K. Workload and operator choice drive the effect.

- The proposed short softmax cutoff is 8 columns. [short dispatcher L145](https://raw.githubusercontent.com/ggml-org/llama.cpp/ce57ccaef8ce868bbac6a49628dd2cbdd19bd0a1/ggml/src/ggml-cuda/softmax.cu)
- The reported 107k decode rate for one Hy4 configuration increased from 17 to 48 tokens/s. [Overview](https://github.com/ggml-org/llama.cpp/pull/33187)

## Applicability and uncertainty

A cutoff of eight on CUDA does not establish an optimal wave64 cutoff. The previous MI210 short-row census measured matmul families, not these operators. Local SUM_ROWS bypasses its helper in the normal op entry point. CPU vectorization across independent rows would be a different implementation.

Wave64 can distribute independent rows among lanes. Cross-lane work, contiguous lane addresses and number of rows per dispatch set the threshold. CPU AVX-512 can pack multiple rows where strides permit; measure the transpose/gather cost.

Read extent — Full body and changes to reduction/softmax/sumrows/backend tests at ce57ccae; no local Hy4 measurements.

## Derived actionables

**P5 · SHORT-REDUCE-DISPATCH**. Count SOFT_MAX and SUM_ROWS ncols≤8 in retained served GPU traces, with shape, dispatch entry, summed kernel time and a full-request upper bound.

The earlier census was about weight matmuls. SUM_ROWS has a separate backend entry path. Local incidence of tiny reduction rows is unknown. Freeze eligible workloads and hold out later traces. Retain zeros, missing shapes, partial joins, row strides, masks and tail widths. Compare current block/row to one thread/row only for a material bin; test 1–8 and adjacent widths, FP32 reference, noncontiguous/masked cases. AMD wave64 and CPU SIMD across rows have distinct thresholds. Stop on negligible recoverable wall time.

Owner and inspected implementation — [autokernel-loop](../../../handoffs/active/autokernel-loop.md). llama.cpp b1e1864cb ggml/src/ggml-cuda/sumrows.cu::ggml_cuda_op_sum_rows, softmax.cu; AK-SHORT-ROW-CENSUS.

## Sources surfaced

Metal sibling #33189 benchmarks another device and cannot establish C22 operator exposure.
