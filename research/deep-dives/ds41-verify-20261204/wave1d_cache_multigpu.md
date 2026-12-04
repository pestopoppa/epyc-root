# Wave 1D — Cross-Precision Expert Caching & Multi-GPU Adaptive Offloading

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b` · Maps to DS41-VERIFY §6.1–6.3 · Machine record: `stage2/w1d_cache_multigpu.json`
Both sources read in full from arXiv HTML v1 text on disk (sha256 per fetch manifest). 13 claim anchors (6 + 7) verified as exact substrings after whitespace collapse. Supersedes the 23:52 draft of these files, which did not match the required schema (missing `url`, `source_revision`, `claim_corrections`, `depends_on`, `notes`; anchors lacked `claim_index`).

## Hardware frame used throughout (illustrative, unmeasured)
- **EPYC 9655**: 1 socket, 12ch DDR5-5600 ≈ 538 GB/s peak. **1× MI210**: 64 GB HBM2e, PCIe4 ≈ 24 GB/s effective H2D. DDR:H2D ≈ 22:1, far more CPU-favourable than either paper's testbeds (PagedMoE: 2ch DDR5-6400 ≈ 102 GB/s; AdaOffload: 16–64 GB/s per link).
- Uniform-size DS41 expert ≈ 268.95 GiB / (40 × 384) ≈ **17.9 MiB** → ≈ 0.78 ms H2D vs ≈ 0.04–0.05 ms to stream from DDR on CPU. Demand-fetching a weight is a loss unless an expert carries ~30+ rows, which decode/verify never reaches. This is consistent with C24 (dynamic 36 GiB cache 9.32 vs static 12.78 tok/s).

## intake-3400 · PagedMoE (2611.03173v1) — worth_investigating (low), cred 3
**Mechanism.** SSD-resident experts with a DRAM cache, batch-1, on a Ryzen 9950X + RTX 5090 box. Each expert is stored once as a tree codebook (sorted 1-D k-means to 8 bits) plus expert-level bitplanes, so every 1–8-bit prefix is a valid expert. A pre-I/O allocator minimises Σ g_i²·ε_{e,b} using PAVA-corrected marginal-gain greedy. A fused AVX-512 bitplane GEMV runs without materialising BF16.

**Numbers** (Qwen3.5-397B, 24 GiB cache):
- Uniform4 5.71, Dyn Avg2.5 Independent 6.67, PagedMoE 8.89 tok/s.
- Byte hit rate 47.94 → 68.50%; SSD reads 1.14 → 0.69 GiB/token.
- Direct vs Materialize: 3.94–8.79×.
- CPU expert call 0.095 ms vs pinned H2D 0.114–0.121 ms.

**Corrections.**
- There is no SSD tier in DS41, so the headline gains are not transferable.
- The 3.58× vs ik_llama.cpp is a whole-runtime comparison (checkpoint, mmap and memory manager all differ), not a mechanism result.
- Quality is lm-eval accuracy/PPL only, with no KLD. Avg2.5 is lossy (PPL 3.240 vs BF16 3.171).

**Transfer to DS41.**
- (a) **Adopt:** restate RT-7 h(k) as a byte-weighted hit before using the §6.2 1/(1−h) ceiling. Object and byte hit rates diverge by 5–20 points in this paper.
- (b) **Adopt:** add a CAFE-7 criterion that the MI210 MXFP4 kernel consumes packed weights directly, with no BF16 staging.
- (c) **Defer to quantization-and-low-bit:** dynamic and nested precision is approximate. It violates §6.2 exactness and the no-Q4-on-key-roles rule.

**Lens.**
- 9655: CPU-direct execution is even more favoured here.
- 1× MI210: the analogue is static HBM residency; per-request staging loses.
- 2× MI210: the paper says nothing.

## intake-3401 · AdaOffload (2611.10219v1) — adopt_component, cred 3
**Mechanism.**
- Eq. 2: T_MoE ≈ max(T_exec,c, T_exec,g + U_f·S_e/HtoDBW). Per-device cost is driven by load L and unique-expert count U.
- Lookup tables T_CPU(L,U), T_GPU(L,U) and T_fetch(F|Lc,Uc) are **profiled with all workers running concurrently**, because DMA and CPU compute contend for DDR.
- 4-point linear-in-L regression: 1.99% WAPE.
- Heterogeneous TP: CPU TP = NUMA nodes × profiled intra-NUMA degree, decoupled from GPU TP.
- A single knob q (fraction of misses fetched) reaches 94.8% / 99.2% of best fixed-q at C = 1 / 8.
- Prefill switches to full next-layer prefetch at 300–400 tokens.
- L4 scaling: 28.5 → 90.8 tok/s from 1 to 8 GPUs.

**Corrections.**
- The manifest lists 6 authors; the paper lists 12. Fixed in the JSON.
- The abstract's "five platforms / 1.9–15.5×" does not cover its own 2×B200 appendix (17.98× / 22.17×).
- The paper's DS-V4.1-Flash footprint (475 GiB FP4) does not match our 268.95 GiB expert pool. Do not import it.
- All evaluation is CUDA, DS-V4-Flash, C = 1/4/8. There is no spec-verify workload.

**Transfer to DS41.**
- (a) **Adopt for §6.2:** the offline hot-set scorer is Eq. 2 with U_f = 0, i.e. max(T_cpu_cold, T_gpu_hot + activation copy). Feed it DS41 (L,U) tables from RT-10 verify unions, profiled while CPU and GPU run concurrently. Use the 4-point regression and report held-out WAPE.
- (b) **Adopt for §6.3:** profile intra-NUMA shard width for cold experts within the 16T/24T/48T/96T re-anchor.
- (c) **Reject for single MI210:** online q / demand fetch during decode/verify. The expected optimum there is q ≈ 0.
- (d) **Defer:** a 2× MI210 HTP arm, only after single-GPU evidence. Measure root-port topology first; aggregate H2D only doubles on separate switches (paper Table 2: 50.8 vs 103.2 GB/s). Allreduce runs over PCIe, so expect sub-linear scaling.
- (e) **Defer (low priority):** full-layer prefill prefetch. That is ≈ 6.7 GiB/layer at 24 GB/s, so the switch point would sit far above 300–400 tokens.
- Spin-polling to cut stragglers conflicts with host thread hygiene. Measure it before adopting.

## Surfaced sources (dedup-checked; none in existing_dedup.json)
- **arXiv:2608.21240 SPICE:** speculative prefetch with exact CPU recovery; may bear on §7.
- **Any-Precision LLM (arXiv:2402.10517) and MatQuant (arXiv:2502.06786):** both IDs are from memory and need confirming before intake.
- **D2MoE, HybriMoE, CoX-MoE:** no IDs in the sources; resolve by title.
- **Skipped as already ingested:** FreeToken 2608.16157 (intake-1318), HOBBIT 2411.01433 (intake-1200), ProMoE 2410.22134 (intake-1193), Mixtral-offloading 2312.17238 (intake-3218).

## Net effect on §6
Neither paper changes the §6.2 direction: static per-expert HBM residency with a CPU cold path and no demand transfer. Both strengthen it:
- AdaOffload supplies a ready-made, contention-aware form for the cost model and scorer.
- PagedMoE supplies the byte-vs-selection hit-rate correction and the no-materialisation kernel criterion.
