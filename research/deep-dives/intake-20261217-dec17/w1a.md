# w1a — intake-4235 (llama.cpp#34893) and intake-4236 (vllm#67445)

Date: 2026-12-17. Parents: intake-4170 and intake-4174.

## intake-4235 — llama.cpp#34893 virtual CPU devices (worth_investigating, MONITOR)
- `GGML_CPU_DEVICES=N` registers N virtual CPU devices (`CPU0..`) next to the plain CPU device. Each has its own buffer type and worker thread.
- `graph_compute` is async, like a GPU. Each device copies the graph structure but not tensor data. Skipping the copy gave wrong PPL and segfaults under `-sm layer`.
- Each device runs 4 threads (`GGML_DEFAULT_N_THREADS`). `-t`/`-tb` apply only to the plain CPU device. Per-device threads, NUMA pinning and Meta-backend changes come in later PRs.
- Evidence is correctness only (PPL parity on Icelake and Graviton4, `-sm layer` and `-sm tensor`). There is no speed data. `-sm tensor` still has 43 models that can't load and 103 that crash on `split_state.ne[j] % div == 0`.
- Cross-check against `/mnt/raid0/llm/llama.cpp`: `ggml/src/ggml-cpu` has no `GGML_CPU_DEVICES` and no virtual-device code. Only `ggml_backend_cpu_numa_init` / `ggml_is_numa` exist at ggml-cpu.cpp:780. Our NUMA strategy is process-level (`--numa`, 2x48T halves, page-cache interleave) in `numa-placement-and-contention.md` (INF-45). This PR would give the first in-process node-local tensor split.
- EPYC NPS4 portability is unproven. It needs per-device pinning plus node-local weight placement. It would also compete with the DDR5 bandwidth-bound decode (about 260 GB/s on Nodes 2+3), so cross-device allreduce cost decides it. The fork's custom kernels (IQ2/IQ3, AK-DTREE) would have to work under `-sm tensor`, which upstream does not support for most architectures.
- Action: MONITOR until the thread-control PR lands. Expansion candidate: #32461, the parent plan.

## intake-4236 — vllm#67445 ROCM_RDNA_ATTN (not_applicable, DECLINE)
- **Unverified premise:** the manifest says this PR holds a last-work-group atomic piece-counter split-KV merge. The retrievable page text has no atomics, counter protocol, fence or "last block" logic. The only trace is one header comment in the diff: `partial_o, partial_ml and counters are the split-KV scratch`. The saved diff is cut at 50 KB, before the kernel bodies, so the merge mechanics are not extracted here and I did not invent them.
- What the PR does: per-family config tables for gfx1150..1153 and RDNA4 (gfx1200/1201), default on gfx115x, WMMA 16x16x16 layouts (gfx11 vs gfx12), LDS-only barriers (LGKMcnt vs DScnt), 128 KiB LDS per WGP, 1024 VGPR prefill occupancy. Reported decode is 85% of roofline on a Radeon 890M iGPU. CI has no RDNA GPU.
- MI210 gfx90a portability: none of the RDNA specifics apply (wave64 MFMA, 64 KB LDS, 104 CUs, no WMMA). A last-WG atomic merge would in principle work on gfx90a. It needs a global atomic on a zeroed per-(seq, head) counter, a release fence before the increment and an acquire fence after it, and L2 is coherent within one device. Without MI210 evidence this is a design note only. The fork's existing CUDA-path fattn uses stream-K plus separate fixup kernels (`fattn-common.cuh` ~1111, 1195), which already avoid atomics.
- Action: DECLINE porting. If a merge is needed, read the ROCm vllm `csrc/rocm` RDNA attention source directly.

Stage-2b expansion: only https://github.com/ggml-org/llama.cpp/pull/32461.
