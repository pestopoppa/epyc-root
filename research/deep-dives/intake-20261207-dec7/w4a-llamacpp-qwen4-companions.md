# W4A — llama.cpp Qwen4 / GDN / Vulkan companions (final wave)

Lane: `5f735f71884b8264fe1e19ae07d430ff69336808`. Read-only local llama.cpp: `32a68f07aa52a7ece99bcccd365119071bb7feea` (production-consolidated-v11). Date: 2026-12-07.

Artifact audit: clean

Five sources, 15 claim anchors verified with `build_verified_anchor`; no anchor marks. No build, test, inference, commit or handoff change. Performance numbers are source authors' or commenters' observations, not local measurements; unstated threads, slots, context or repetitions are not inferred. intake-3681 is PARTIAL (diff inspected at targeted sections only).

## What this settles for D01

- **intake-3677** (from intake-3655): Settles D01's long-ubatch alias question for the Inkling 2 short conv only: snapshot past, do not run split threads on the live cell. It does not change #33868's GDN conv (<=32 tokens, one thread per channel).
- **intake-3678** (from intake-3654): Distinct from #33751. #33941 is same-settings run-to-run drift in a SYCL/oneDNN path; #33751 is split (-ub) dependence reported on CUDA and aarch64 CPU. Neither explains the other. #33941 makes an A/A repeat mandatory before attributing any difference to -ub.
- **intake-3679** (from intake-3655): Scope: a PLE/depthwise im2col launch-geometry fix. No overlap with #33868 GDN conv fusion despite sharing a thread.
- **intake-3680** (from intake-3655): Scope: CUDA QSA decode dispatch only, no overlap with GDN conv fusion. Also reports a multi-sequence unified-KV slowdown that this PR does not address (indexer scores all pooled blocks).
- **intake-3681** (from intake-3656): Confirms D01's precedence concern: merging #33412 and #33710 needs an explicit exception or HC-post epilogue support. HC-post A/B on Vulkan must pin codegen on/off.

## intake-3677 — CUDA: fuse the short conv at prefill when the state is read in place

Source: https://github.com/ggml-org/llama.cpp/pull/33595 — OPEN (one approval; snapshot says two required), head 58aed9f5f6f12b9131ed154b161c123fade82119. Read: FULL. Credibility 3/6. Verdict: `adopt_patterns`.

- C0: **CONFIRMED** — The old recurrent state is copied before a split-sequence kernel can overwrite it in place. Diff copies (K-1)*C*S floats when a sequence exceeds 8 tokens and past is the cell. The PR body still says pool buffer; the final head uses scheduler scratch.
- C1: **CONFIRMED** — The scratch tensor and alloc dependency are planned for every ubatch so graph topology does not change with batch shape. Raised in review; fixed in 58aed9f. Scratch is added only for the CPY state-store form.
- C2: **PARTIAL** — On Inkling 2 Mini all 192 prefill short convs fuse with unchanged output and 2-6 % faster prefill. Author-run: RTX 5090 4-6%, DGX Spark 2-6%, 2 rounds, master 8c447d5 predating #33389. Spark -ub 64 row is from a first version. Inkling 2 graph, not the Qwen GDN conv; no HIP result.

Local: Absent: no ggml-cuda/fusion.cu and no short-conv matcher. The local analogue ak-fused.cu H15 (default OFF, nt<=32) rejects any overlap between state-store destinations and st/qkv (reject 9) and between outputs and inputs (reject 14), so it falls back instead of snapshotting.

MI210 (gfx90a, wave64, 64KB LDS): The snapshot is a device-to-device 2D copy and needs no warp-size, FP8 or LDS feature. Useful only if a local conv fusion is meant to fire with in-place state; H15 first needs its own correctness fix.

Zen 5 (AVX-512, NPS4): A CPU fused conv that processes a sequence in parallel chunks needs the same old-history snapshot; one thread walking a channel in order does not. NPS4 has no special bearing beyond first-touch of scratch.

## intake-3678 — Eval bug: SYCL oneDNN GEMM is not run-to-run deterministic; Qwen4-35B-A3B greedy outputs differ

Source: https://github.com/ggml-org/llama.cpp/issues/33941 — OPEN, one follow-up comment. Read: FULL. Credibility 3/6. Verdict: `worth_investigating`.

- C0: **PARTIAL** — SYCL runs with bit-identical inputs diverge with oneDNN enabled and stop diverging at the first-order level with it disabled. Reporter: self-KLD 0.0087 -> 0.000000 mean, but max 5.6e-5 and 99.98% same top p remain. Second reporter sees byte-identical files with oneDNN off on one card.
- C1: **OVERTURNED** — The nondeterminism is specific to BF16 weights. Follow-up: a Qwen3.6 file with no BF16/F16 tensors also differs, and the first Qwen4 difference is a Q8_0 matmul at layer 0. Split-K is the commenter's untested guess.
- C2: **CONFIRMED** — Vulkan is a deterministic control for the same model and cards. As reported: max KLD about 1e-6 on B70 and 2x B60. Not reproduced here.

Local: No local reproduction attempted. The reported fix and fault path are SYCL-specific.

MI210 (gfx90a, wave64, 64KB LDS): oneDNN/SYCL is not the HIP path, so the fault does not transfer. The method does: run each -ub arm twice and require A/A identity (or a declared floor) first.

Zen 5 (AVX-512, NPS4): Not the ggml CPU path. Same A/A rule at fixed threads and NPS4 placement; a BLAS/oneDNN-enabled CPU build would need its own check.

## intake-3679 — CUDA: speed up im2col when IC*KH*KW is small

Source: https://github.com/ggml-org/llama.cpp/pull/33791 — MERGED 2026-12-06T19:33:24Z as a97b379, head 72211ef47900d8cbc16f37c6ecd3ec52157753c1. Read: FULL. Credibility 4/6. Verdict: `not_applicable`.

- C0: **CONFIRMED** — Several output positions are packed into one im2col block when at least three fit. Diff: IC*KH*KW <= 85; larger shapes use the old launch via a separate template instantiation.
- C1: **CONFIRMED** — The upstream qwen4exp PLE conv im2col drops from 7.9 ms to 0.39 ms per 2048-token ubatch and pp32768 gains 4.5%. Author-run on RTX 5090, UD-Q4_K_M, pp32768 12297->12847 t/s; repetitions not stated.
- C2: **OVERTURNED** — The speedup applies to our qwen4exp graph. That premise is upstream's graph. Local qwen4exp.cpp (from line 1536) builds the PLE conv as a sum of shifted view/transpose/cont/mul/add terms and calls neither ggml_conv_1d_dw nor im2col.

Local: Local im2col.cu is an older layout (blockIdx.x chunks channels, blockIdx.y is output position), so the diff does not apply as is; qwen4exp does not reach it.

MI210 (gfx90a, wave64, 64KB LDS): Block geometry is portable to wave64 HIP but untested there. No qwen4exp benefit locally. Only worth taking for a profiled depthwise/vision shape.

Zen 5 (AVX-512, NPS4): CUDA occupancy fix has no CPU analogue. The local shifted-sum PLE chain could be a CPU/HIP fusion target, but its share of time is unmeasured.

## intake-3680 — CUDA: sparse flash attention decode for a q8_0 K/V cache

Source: https://github.com/ggml-org/llama.cpp/pull/33682 — OPEN, head a48e61a9fbfff174dc78282fd02f81c755c2c387. Read: FULL. Credibility 4/6. Verdict: `already_integrated`.

- C0: **CONFIRMED** — Quantized q8_0 K/V decode now takes the sparse MMA kernel, converting only listed rows. Final head restricts row conversion to kv_rows or a single stream: a multi-stream (--no-kv-unified) bug left other streams unconverted and was fixed in a48e61a (in the JSON comments and diff).
- C1: **OVERTURNED** — This is a general decode speedup. It removes a q8_0 deficit: Ada/Ampere q8_0 at 128k 64.4->97.6 vs f16 99.2 t/s. f16 unchanged; q4_0 unchanged.
- C2: **OVERTURNED** — The change affects HIP. The quoted line confirms other backends are untouched; the CUDA sparse MMA path is NVIDIA-only. An earlier graph-level draft halved depth decode on gfx1100 and was dropped.

Local: Equivalent present and broader on MI210: qsa-sparse.cu fuses QSA FA natively for matched F16 or Q8_0 K/V without f16 conversion (default on, MIN_KV_RATIO 8). qsa-sparse-plan.h:286 rejects mixed K/V types and q4_0.

MI210 (gfx90a, wave64, 64KB LDS): Nothing to port. Keep the multi-stream case as a correctness fixture for qsa-sparse (2+ streams, q8_0, different content per slot). Local indexer also scores every pooled block in a stream, so the unified-KV multi-slot cost is plausible but unmeasured.

Zen 5 (AVX-512, NPS4): No CPU kernel change. The score-only-this-sequence's-blocks idea applies to the CPU indexer too; measure with 2 deep sequences before building.

## intake-3681 — vulkan: generated epilogue fusion

Source: https://github.com/ggml-org/llama.cpp/pull/33412 — OPEN, head 0fa9eb5e89d749f44b204d693b5500ac2a1860af. Read: PARTIAL. Credibility 4/6. Verdict: `worth_investigating`.

- C0: **CONFIRMED** — Runtime GLSL splicing appends elementwise, rope and store epilogues to anchor shaders. Body and diff agree; shapes and strides are embedded in generated code; GGML_VK_DISABLE_CODEGEN disables.
- C1: **CONFIRMED** — Generated epilogues can preempt the restored hand-written HC-post fusion. Current diff's ggml_vk_epilogue_node_ok protects only the four-node hc_post_gate pattern (plus TOPK_MOE), not the three-node form. A commenter's exception patch is not in the diff.
- C2: **OVERTURNED** — Generated fusion is a uniform speed win with unchanged behaviour. One R9700 eGPU report: DFlash2-7 8-15% slower, acceptance 70->66% / 57->55%, attributed to RMS_NORM and MUL_MAT anchors; author could not reproduce the acceptance drop. Other sweeps also show per-device regressions.

Local: Local ggml-vulkan.cpp has no codegen. Vulkan is not an inference path considered here.

MI210 (gfx90a, wave64, 64KB LDS): No direct port. Transferable: a hipRTC epilogue generator is a possible design; require fusion decisions invariant across batch sizes, per-anchor kill switches and verify-path (n=2..16) numeric/acceptance checks.

Zen 5 (AVX-512, NPS4): Generated GLSL does not transfer. Producer-consumer epilogue fusion would need CPU JIT or templates; not justified by this GPU evidence.

## Derived-actionables ledger

Stage-3 candidates only; nothing filed.

| ID | Source | Owner | Action |
|---|---|---|---|
| W4A-A1 | intake-3677 | kernel-champion-and-promotion.md / HIP owner | Amend D01-A6: for any in-place conv-state fusion (H15 revival or #33868 port), require scheduler-path alias tests at tokens 1/8/9/32/33 and 2 sequences; snapshot history only if threads split a sequence. |
| W4A-A2 | intake-3678 | kernel-champion-and-promotion.md / correctness owner | Amend D01-A5: run every -ub arm twice and require A/A identity or a declared floor before attributing divergence to split geometry. |
| W4A-A3 | intake-3680 | kernel-champion-and-promotion.md / HIP owner | Verify or add a qsa-sparse fixture with 2+ KV streams, q8_0, distinct content per stream. |
| W4A-A4 | intake-3680 | kernel-champion-and-promotion.md / HIP and CPU owners | Profile 1 vs 2 deep unified-KV sequences on qwen4exp to size indexer block scoring before any scoping change. |
| W4A-A5 | intake-3681, intake-3656 | kernel-champion-and-promotion.md / HIP owner | Amend D01-A1: gate HC-post fusion with a dispatch counter, and gate new fusions for consistency between ubatch 1 and verify-sized ubatches. |

## Surfaced sources

The 4-wave cap is reached: these are recorded, not queued. Checked absent from `dedup_index.json`.

- [Restrict qwen4exp QSA to a sequence's own cells with unified KV](https://github.com/ggml-org/llama.cpp/issues/32181) — Multi-sequence indexer cost (intake-3680); deferred.
- [Score only the k-pools of the ubatch sequences](https://github.com/ggml-org/llama.cpp/pull/32247) — Candidate fix for the indexer cost (intake-3680); deferred.
- [Qwen4-35B-A3B DFlash2 support](https://github.com/ggml-org/llama.cpp/pull/33695) — Verify-path workload used in the epilogue regression report (intake-3681); deferred.
