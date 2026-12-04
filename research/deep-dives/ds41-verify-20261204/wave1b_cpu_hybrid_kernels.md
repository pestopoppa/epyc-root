# Wave 1B — CPU/Hybrid MoE Kernels, Placement-Invariant Parity & Coalesced Execution

- Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b` · Date: 2026-12-03 · Read depth: FULL (all three, incl. tables/algorithms/references)
- Sources: arXiv HTML snapshots per `fetch_manifest_w1.json` (IsoMoE 2611.27604v1, HiNa-MoE 2610.05123v1, CoX-MoE 2605.17889v2)
- JSON: `stage2/w1b_cpu_hybrid_kernels.json` (16 claim anchors, each machine-checked as an exact substring of the source txt)
- Draft handoff context: DS41-VERIFY §§5.1, 5.2, 6.2, 6.3

## Hardware lens (applies to all three)

| | EPYC 9655 (Zen5, NPS4) | MI210 (gfx90a) |
|---|---|---|
| Bandwidth | ~485–539 GB/s at 96T (≈5–5.6 GB/s/thread); ~118–125 GB/s per 24T quarter | ~1.6 TB/s HBM2e (advertised); PCIe Gen4 ~24 GB/s, so DDR5 is ~20× PCIe |
| Matrix ISA | AVX-512 BW/VNNI/BF16/VBMI, **no AMX** | wave64 MFMA, **no FP8/FP4 MFMA**; `v_dot4_i32_i8` |
| DS41F | MXFP4 experts, 40L × 384E top-6, hash-routed early layers | §6.2 static hot set target |

All three papers use Intel Sapphire Rapids–class hosts with NVIDIA GPUs. Two of them (HiNa, CoX) depend on AMX. Their compute kernels don't transfer to our hardware, but several of their ideas do.

## 1. IsoMoE (intake-3394) — verdict: adopt_patterns, relevance HIGH, credibility 4/5

**What it shows.** Hybrid engines change their greedy outputs when expert placement changes. For example, llama.cpp moving 12 layers to the GPU left only 5/56 outputs unchanged. Rounding noise in 87/128 experts flips **15.8%** of routing decisions with a BF16 router and **13.5%** with an FP32 router. The fix has three parts:
- The GPU replays the CPU arithmetic bitwise: the `vdpbf16ps` pair order becomes two `fma.rn.ftz` calls, with the same BF16 rounding points and a 64K-entry activation LUT.
- The CPU returns per-expert `d_j` (k=1, weight 1.0), and the GPU merges them in routing order.
- Micro-batches are padded to the whole-batch shape so that GPU kernel selection doesn't change the low bits.

Result: 160/160 outputs and 56/56 outputs under 49,712 online swap-ins are bitwise identical, with no measurable speed cost (1.02× / 0.97×).

**Intersection with DS41-VERIFY §6.2 (bullet 1).** This is direct empirical support for the handoff's warning that "moving a weight tensor to HBM does not itself guarantee bitwise equal arithmetic". Expect free-route CPU↔MI210 parity to **fail** unless the GPU replays the CPU arithmetic. DS41's hash-routed early layers are immune. The learned top-6/384 layers likely have at least as many near-ties as Qwen3's top-8/128.

For DS41F, the parity surface is smaller than in the paper. MXFP4×Q8 block dot products are integer and order-free (`vpdpbusd` ↔ `v_dot4_i32_i8`). What remains to replay:
- the order of the per-block float scale FMAs,
- Q8 activation requantization rounding,
- SwiGLU/expf: the input is FP32, so the LUT trick doesn't apply and ggml's polynomial has to be replayed op-for-op,
- the order of the weighted top-6 + shared-expert accumulation.

On MI210 this requires `-ffp-contract=off` or inline asm `v_fma_f32`, and a denormal mode matched to the CPU's MXCSR.

**Does not transfer.** The lossless 12-bit codec is BF16-only, and DS41F experts are already MXFP4. The invariance is scoped to "same hardware, software, and batch": it is placement-invariant, not batch-invariant. Whether AMD's and Intel's `vdpbf16ps` behave identically is not established.

**Cost on our link.** Merging in routing order ships `4·k_cpu·H` bytes per row per layer instead of `4·H`, up to 6× more. That has to be priced at ~24 GB/s × 40 layers, against the §6.2 critical path `max(CPU, GPU+copy)`.

**Corrections.** Most of the speedup comes from the 12-bit format plus extra GPU slots (Table II: 1.20× → 1.35×), not from exactness. The baseline set includes the paper's own fast mode.

## 2. HiNa-MoE (intake-3395) — verdict: adopt_patterns (NUMA partition only), relevance MEDIUM, credibility 3/5

**What it shows.**
- The AMX micro-kernel transforms the small gathered activation matrix instead of the weights, so weights stay in their general layout.
- **Page-periodic task partitioning** under plain `numactl --interleave=all`: `f(x,y)=(x·K+y) mod (2048·N_numa)` has a small period, so each node computes only on its local segments and partial sums are aggregated afterwards. Remote-DRAM misses are about zero.
- Reaches 96% of local peak bandwidth.
- FFN latency is flat for 1–16 tokens per expert.
- Kernel speedups: average 1.73×/1.68× (max 3.37× vs IPEX). End-to-end vs KTransformers is only 1.22× on average.

**Fit with §5.2.** The NUMA partitioning keeps our proven 96T interleave anchor, needs no 269 GiB duplicate, and gives local-first execution. It needs adapting first:
- Use bytes instead of BF16 elements.
- MXFP4 blocks are 17 B per 32 weights, so they straddle 4 KB pages.
- The mmap page cache and THP mean the period must be derived from the **measured** page→node map (`move_pages`/`numa_maps`), not from the formula.

**Caveat.** All of HiNa's evidence is cross-socket (local/remote ratio 2.3–5×). NPS4 within one socket has a much smaller penalty, and RT-6 suggests imbalance, not locality, dominates. So measure the remote-fill fraction first and close the lever if it is below about 5% of step time. Aggregating partial sums across nodes also changes the reduction order, which matters if IsoMoE-style replay is pursued.

**Does not transfer.** The AMX micro-kernel (no AMX on Zen5). GQA MV→MM attention is not relevant to §5–6, because DS41 uses MLA.

## 3. CoX-MoE (intake-3396) — verdict: reference_only, relevance MEDIUM, credibility 2/5

**What it shows.**
- In a bandwidth-bound regime, micro-batching re-streams shared experts: halving the micro-batch nearly doubles expert latency. Their fix is to run experts over the whole batch.
- A roofline cost model, `T = T_PCIe + max(T_cpu, T_gpu)`, with experts split into resident, migrated and CPU sets.
- Expert-Aware Stratification: cluster, sample prototypes, probe with prefill only, then statically preload hot experts. About 40% better hit ratio than random.
- 1.7–2.4× over MoE-Lightning at B=1024. The ablation steps are incremental: 1.51 × 1.26 × 1.05 ≈ 2.03× cumulative.

**Regime mismatch.** These are throughput batches (B=512–1024) with AMX GEMM offload. There's no code and no variance reported. Hot sets are chosen by raw frequency from prefill probing, which is neither bytes-weighted nor validated on decode routes.

**What transfers.**
1. The coalescing lesson is the counterweight to IsoMoE's dual micro-batch: measure expert-union overlap before splitting verify rows.
2. Our PCIe:DRAM ratio (~20×) is worse than theirs (~10×). That reinforces a static CPU-cold path over dynamic loading, consistent with the C24 loss (9.32 vs 12.78 tok/s).
3. Eq. 7–9 is a ready template for the §6.2 estimator.

## Derived actionables (consolidated, by handoff section)

| § | Action | Src | Pri |
|---|---|---|---|
| 6.2-b1 | Split CAFE-7 parity into (A) route-pinned per-expert `d_j` ULP/bitwise diffs and (B) free-route route-flip rate plus greedy prefix. Pre-register that (B) is expected to fail. KLD-vs-A/A is the default gate; bitwise is an optional exact lane. | IsoMoE | P1 |
| 6.2-b4 | Merge contract: per-(row, expert) `d_j` merged in routing order on a single device with a fixed FMA order. Price the 4·k_cpu·H payload. Merge on whichever side holds fewer selected experts. | IsoMoE | P1 |
| 6.2-b2 | Estimator = CoX Eq.7–9 + per-layer sync, scored by bytes-weighted critical-path time saved per HBM byte (not frequency). | CoX | P1 |
| 5.2 | New placement-replay arm: interleave + page-periodic local-first partition from the *measured* page→node map. Gate it with a remote-fill PMC ceiling check first. | HiNa | P1 |
| 5.1/6.3 | Before any micro-batch or slot split, compute the extra DDR5 bytes from shared experts on real verify traces. Reject the split if it isn't paid for. | CoX + IsoMoE | P1 |
| 6.3 | If overlap is tried: pad to the whole-batch shape and commit swap-ins at a fixed per-layer point. | IsoMoE | P2 |
| 6.2/6.3 | Feasibility spike for an MI210 replay of the champion MXFP4×Q8 path (int dot + pinned FMA order + expf replay). Gate: per-layer output hash on 1k route-pinned rows. | IsoMoE | P2 |
| 5.1 | Flat 1–16 tokens/expert prior: judge weight-once by the unique-byte floor. Test streaming-load hints (prefetchnta) at m=1..4. | HiNa | P2/P3 |
| 6.2-b5 | Use exact mode as a test oracle: any epoch change must reproduce static-placement outputs bitwise. | IsoMoE | P3 |
| 6.2 | Keep HBM hot-set bytes identical to the host layout (no forked repack). Validate prefill-probed hot sets against decode/verify hot sets. | HiNa, CoX | P3 |

## Dive-surfaced sources (14; 4 with new arXiv IDs, deduped against `existing_dedup.json`)

Skipped as already indexed: FreeToken 2608.16157 (intake-1318), HybriMoE 2504.05897 (intake-1813), Fiddler 2402.07033 (intake-1811), Hobbit 2411.01433 (intake-1200), DFloat11 2504.11651 (intake-817), DeepSeek-V3 2412.19437 (intake-621).

- **2609.25624** Cooper et al. — mitigating nondeterminism across GPU architectures (method for CPU↔MI210 parity)
- **2502.19405** Verde — refereed-delegation reproducibility
- **2511.13764** Thangamani et al. — compiler-composed nanokernel matmul (small-M CPU kernels)
- **2401.14361** MoE-Infinity — activation-aware expert offload/caching
- No arXiv ID in the source text (dedup by title needed): **LLM-42** (SOSP'26, determinism via verified speculation, high thematic overlap), Hawkeye (MLSys'26), Yuan et al. (NeurIPS'25 nondeterminism), NyoomFloat12 (NeurIPS'26), Glyd (GitHub), LIA (ISCA'25), Klotski (ASPLOS'25), FlexInfer (MLSys'25), MoE-Lightning (ASPLOS'25), Kim et al. AMX (IEEE CAL'24).
