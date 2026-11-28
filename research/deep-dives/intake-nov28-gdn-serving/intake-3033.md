# hip: vectorize gated_delta_net state/Q/K memory accesses with coalesced float4

intake-3033#record · Sweep 1. [Primary source](https://github.com/ggml-org/llama.cpp/pull/33208)

## Evidence

On RX 9070 XT the author reports +31.63% throughput for 27B H48/NT64 GDN prefill and +1.25% for the decode microbenchmark. The model benchmark reports +7.43% tg128 and +6.59% pp512. The correctness comparison reports NMSE 1.220e-14. These measurements used upstream code and a different GPU.

- The vector specialization requires non-KDA, rows per lane divisible by four and state width of at least 64. [allow_vec4 predicate, L87](https://raw.githubusercontent.com/JVCSampaio/llama.cpp/9af53690a20ad81264a9c83b8b78cc227ab3a997/ggml/src/ggml-cuda/gated_delta_net.cu)
- The author reports 7.43% higher decode throughput on the tested RDNA4 workload. [End-to-end control–candidate–control](https://github.com/ggml-org/llama.cpp/pull/33208)

## Applicability and uncertainty

Closed temporarily and unmerged at review. ISA counts on gfx942 do not establish coalesced transactions or a gain on gfx90a. C22 already vectorizes several routes; its legacy wave64 S_v128 geometry yields two rows per lane. Inspect individual addresses/strides on offset views, snapshot and replay as well as the allocation base. When state is vector-safe but Q/K or replay is not, scalar loads retain the quad mapping. The fallback for unaligned state can change lane ownership and hence reduction order.

MI210 can issue 128-bit global loads. On CDNA2, derive lane-to-row assignment from the dispatched specialization and test alignment of each row and view. CPU AVX-512 uses contiguous groups and alignment checks with different lane/reduction ordering.

Read extent — Complete PR body, discussion and changed HIP kernel at 9af53690; no local build or measurement.

## Derived actionables

**P2 · GDN-VEC4-ROUTE-AUDIT**. Join retained DF2 verify and decode dispatches to the C22 GDN code objects and bound the time in eligible scalar loads before considering a remap.

The native wave64 S_v128 fallback has two rows per lane. Several served rows/fused variants already vectorize. A literal upstream guard can be dead code. Record wave width, lanes per column, rows per lane, aligned base/stride/offset for state and Q/K, KDA, K=1 vs K>1 and replay snapshots. Freeze all observed symbols and a held-out request window, including zero hits. Compare existing scalar, vector and scalar-load/quad-mapped paths. ISA dwordx4 proves width, not transaction coalescing; require memory counters, per-state parity and the existing deterministic/KLD checks before any isolated candidate can advance to a served comparison.

Owner and inspected implementation — [autokernel-loop](../../../handoffs/active/autokernel-loop.md). llama.cpp b1e1864cb ggml/src/ggml-cuda/gated_delta_net.cu::gdn_fused_try; GDN-FUSED-SERVED-GATE and NP2 closed.

## Sources surfaced

Implementation and tests reviewed within the primary source. No further independent source was selected.
