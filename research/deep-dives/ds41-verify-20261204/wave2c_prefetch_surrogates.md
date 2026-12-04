# Wave 2C — Speculative expert prefetching, low-rank surrogates and exact CPU recovery

Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b`.
Scope: Stage-2 full-text review of intake-3414/3415/3416 against draft DS41-VERIFY §6.2 and §7.2 R2/R3/R4. All quotes were checked as exact substrings by Python (26 anchors, 0 failures).

## Bottom line

- **PCIe prefetch does not beat CPU cold execution on this box.** Expert size from draft §6.1 (268.95 GiB / 40x384) = 18.8 MB avg. EPYC 9655 DDR5-5600 stream at 485–539 GB/s: 35–39 us/expert. MI210 over PCIe Gen4 at ~24 GB/s: 783 us/expert, so fetching costs 20–22x more than the CPU reading the same weights once. All routed experts for one token (40x6) = 4.51 GB: 188 ms over PCIe vs 8.4–9.3 ms of DDR5 streaming. For an exact miss, moving the weights only pays back after about 21 GPU uses before eviction. Per-token or per-step speculative weight prefetch therefore cannot beat CPU cold execution on this hardware; only static or epoch residency (no transfer on the critical path) can. Activation rows are KB-scale (us-scale link time); per-transfer sync latency is the real cost and is unmeasured.
- So the useful ideas reduce to: (a) an exact CPU residual path, (b) a cost-gated fetch-vs-all-CPU decision used as an **offline oracle** (it should return "no fetch" at verify shapes), and (c) static/epoch hot residency, which is already draft §6.2.
- **Exact routing preserved:** SPICE LoRE/shared-expert substitution and all SpecMD drop/substitute/precision-cascade/cache-aware-routing policies are rejected. Only CPU-exact recovery, placement and prefetch *hints* survive.
- **R2/R3/R4 mapping:** both learned predictors (SPICE draft rollout, LayerScope LLaPor) read the *current target layer* state, so they are **R4-only** (overlapped prefetch inside verification). They cannot choose the initial depth (R1/R2). LayerScope’s ≥94% "Top-4" is lenient (Top-4 ⊂ true Top-6); use strict set/byte metrics.

## Per-paper verdicts

| Intake | Paper | Cred | Verdict |
|---|---|---:|---|
| intake-3414 | 2608.21240 SPICE: Speculative Prefetching with Low-Rank Expert Surrogat | 2 | adopt_exact_subset_only |
| intake-3415 | 2509.23638 LayerScope: Predictive Cross-Layer Scheduling for Efficient  | 3 | adopt_cost_model_offline |
| intake-3416 | 2602.03921 SpecMD: A Comprehensive Study On Speculative Expert Prefetch | 3 | reference_only |

### intake-3414 — SPICE: Speculative Prefetching with Low-Rank Expert Surrogates and Heterogeneous Orchestration for MoE Inference Acceleration (2608.21240v2)

adopt_exact_subset_only — keep the CPU-exact residual path, the cost-gated fetch-vs-all-CPU split and the bounded low-priority copy queue; REJECT LoRE/shared-expert surrogate substitution (it changes target outputs)

Key claims (anchored):
- 0: The CPU recovery path is exact (same target weights, no route change).
- 1: Low-confidence misses are replaced by shared expert + LoRE: no transfer and no exact execution.
- 2: The headline system loses quality: −3.0 to −3.5 pp GSM8K, −2.3 to −3.9 HumanEval Pass@1.
- 3: Scheduler picks a GPU-fetch count only if it beats all-CPU by a safety margin.
- 4: Speculative copies go through a bounded-depth, low-priority queue.
- 5: The predictor is anchored on the current target layer hidden state (intra-step, layer-ahead).
- 6: Table 2 reports 3.0% fallback and 54.7 GB H2D over 256 steps (−28% traffic vs AdapMoE).
- 7: Exact-residual ablation: 172.5 ms TPOT, 23.9% better than the best partial variant.
- 8: §5.2 gives two inconsistent speedup ranges (2.04–2.70x and 2.44–3.12x).

Corrections:
- [1/incompatible_execution] Forbidden by DS41-VERIFY §6.2/§7 (no approximate expert replacement). Every miss must execute exactly; the only part that carries over is the exact residual.
- [2/scope_restriction] Quality loss is measured with surrogates on. No quality table exists for the exact-residual setting, and the speedups come from the approximate configuration.
- [3/adopt_pattern] On DS41/MI210, fetch costs ~780 us vs ~35–39 us on CPU, so this rule should almost always pick all-CPU. Use it as an offline oracle check, not as a live mechanism.
- [5/r4_only] The target hidden state at layer l exists only inside verification. Valid only for R4 overlapped prefetch, never for choosing the initial depth. Algorithm 1 also runs target attention plus LoRE in the rollout, which is non-trivial CPU work.
- [8/internal_inconsistency] Speedup is defined as TPOT_method/TPOT_AdapMoE with "higher is better" (inverted), and the two ranges disagree. Code is on an anonymous repo; NVIDIA only (5090/4060/A800), PCIe 4.0 x8/x16.
- Speedup formula in the Fig. 7 caption is inverted relative to "higher is better"; abstract/§5.2 ranges are inconsistent.
- The Table 2 config says Top-K=8 with a 512-slot cache, but the table does not say which model/GPU (DeepSeek-V2-Lite is not top-8).
- LoRE fits E_e(h)−S(h) on calibration tokens routed to e; DS41 has a shared expert, but substituting it violates exact target routing.

### intake-3415 — LayerScope: Predictive Cross-Layer Scheduling for Efficient Multi-Batch MoE Inference on Legacy Servers (2509.23638v2)

adopt_cost_model_offline — the PreSched cross-layer GPU-vs-CPU cost inequality and the prefetch-gain term ξ are the right shape for the §6.2 partition oracle; LLaPor is an R4 (current-layer-state) candidate only; its lenient accuracy metric must not be reused

Key claims (anchored):
- 0: LayerScope claims exactness (no accuracy sacrifice).
- 1: CPU expert cost grows ~linearly with token count; GPU and PCIe costs are flat.
- 2: Core decision: on-demand load vs CPU compute that saves the link for next-layer prefetch.
- 3: Prediction uses current-layer inputs to predict upcoming layers.
- 4: "Top-4 hit ≥94%" uses a lenient metric: counted correct if the predicted Top-4 falls in the true Top-6.
- 5: Predictor forward takes 0.12–0.48 ms per pass.
- 6: Single-expert transfers already reach 66–80% of PCIe peak; I/O is modelled as serial.
- 7: Eval regime: batch 4–64, 512-token input, 64 output, 24 GB cap on V100/A100.
- 8: Baselines were given LayerScope’s async transfer path and hot-expert table.

Corrections:
- [1/regime_shift] On EPYC 9655 at verify shapes (m≈1–4 rows per expert), CPU MoE is weight-bandwidth-bound: t_c≈C (one ~19 MB read) and β·m is small until compute-bound. Measure β, C per layer; do not import the Xeon 6230R slope.
- [2/adopt_pattern] With t_io≈780 us ≫ t_c≈35–39 us, T_G<T_C essentially never holds for dynamic loads, so the model collapses to static residency + CPU cold path (= draft §6.2). ξ is still useful if a slow epoch-update path is ever priced.
- [3/r4_only] Current-layer target state exists only during verification. R4 overlapped prefetch only; it cannot feed R1/R2 pre-verify depth choice.
- [4/metric_lenient] Report strict top-k set recall, Jaccard and byte-weighted union error (§7.2); “Top-4 within Top-6” inflates accuracy.
- [7/scope_restriction] Throughput includes prefill; batch ≥4 multi-request; NVIDIA + Intel; GPU artificially capped at 24 GB. Not a single-stream spec-verify forecast.
- The manifest/file label says "PreScope", but the v2 title is LayerScope (ICS ’26); same arXiv ID 2509.23638.
- Headline 141%/74.6% is vs Klotski (a GPU-only baseline); vs the CPU–GPU HybriMoE it is 70.8%/42.1%.
- Online fine-tuning (1.8 ms, triggered at >10% error) adds drift-dependent cost; a DS41 predictor version must stay tied to the target quant and drafter hash (§7.2).

### intake-3416 — SpecMD: A Comprehensive Study On Speculative Expert Prefetching (2602.03921v1)

reference_only — evaluation lessons only (accuracy≠speed; layer-position-aware eviction); dynamic caching is not the DS41 default and every quality-trading miss/routing policy is forbidden

Key claims (anchored):
- 0: Standard routing keeps 100% routing fidelity; the other routing policies change it.
- 1: Higher prediction accuracy does not imply better cache speed.
- 2: Bandwidth is emulated at ~5 GB/s on an A100.
- 3: Least-Stale gives 10.7–34.7% TTFT improvement on OLMoE.
- 4: Prefetch is next-layer only.
- 5: With large experts, bandwidth limits the benefit of dynamic prefetch.
- 6: Drop policies cost Qwen at 4-bit 25–30% of performance.
- 7: Abstract claims up to 85x collision reduction vs LRU.

Corrections:
- [1/adopt_eval_lesson] Matches §7.2: high recall without wall gain is not success. Score prefetchers by wall/critical-path saved, not precision/recall.
- [3/scope_restriction] Metric is TTFT (prefill-heavy), not decode/verify TPOT. 5 GB/s emulation on A100, int4/int8 bitsandbytes; not DS41/MI210/MXFP4.
- [6/incompatible_execution] Drop, substitution, precision cascade and cache-aware routing all violate exact target routing/weights; forbidden.
- [7/internal_inconsistency] Body gives 2.6–8.6x vs LRU at 5% capacity and the conclusion 3–9x; the 85x figure is not tied to a reported setting in the body.
- Least-Stale only matters if a dynamic expert cache exists; C24 DS41 dynamic 36 GiB lost (9.32 vs 12.78 tok/s), so it is a contingency tool, not a plan item.
- The Fetch-Priority “Pareto” wins rely on low-precision fallback copies; for DS41 that changes the arithmetic of the target expert, so it is excluded.

## Derived actionables

- **DS41-VERIFY §6.2** (proposed_offline_screen): Encode the SPICE/LayerScope fetch-vs-all-CPU comparison as an offline oracle over RT-10 verify unions with real MemoryBill per-expert bytes; expected result: dynamic fetch set ≈ empty at d≤4.
- **DS41-VERIFY §7 preamble** (ledger_entry): Add LoRE/shared-expert substitution to the forbidden-mechanisms ledger.
- **DS41-VERIFY §6.2 / §5.1** (proposed_offline_screen): Measure per-layer CPU t_c(m)=β·m+C for DS41 MXFP4 experts at m=1..8 on 96T EPYC (NUMA-pinned) and GPU t_g, t_io on MI210; plug into a PreSched-style oracle over RT-10 traces.
- **DS41-VERIFY §7.2 R4** (deferred): Evaluate layer-group-specific R4 heads (shallow at input/output layers, deeper in the middle) with strict metrics, only after R0/R1 show headroom.
- **DS41-VERIFY §6.2 bullet 5** (contingency): If any dynamic-cache arm is ever reopened, use layer-position-aware (stale-first) eviction and a bounded copy queue that is never on the critical path; exact fetch/CPU only.

## Surfaced leads (dedup-checked; reference-only, not read)

- `https://anonymous.4open.science/r/SPICE` ← intake-3414: Anonymous code release; not read in this wave.
- `CG-MoE: Huang, Lin, Lee, "Efficient CPU-GPU collaborative inference for MoE-based LLMs on memory-limited systems", ASP-DAC 2026 (no arXiv ID in text)` ← intake-3414: The exact fetch-vs-CPU baseline SPICE beats; closest prior art for the §6.2 partition. Reference-only.
- `2503.09716` ← intake-3415: MoE-Gen: module-based batching on a single GPU; relevant to the verify-union row-batching analogy. Reference-only.
- `2404.16914` ← intake-3415: Prediction is all MoE needs: expert load stabilization; prior for R0 statistics-based baselines. Reference-only.
- `2508.18983` ← intake-3416: Importance-driven expert scheduling on the edge (Zhu et al.): source of score-based prefetch and substitution; anti-pattern reference. Reference-only.
- `2412.00099` ← intake-3416: Mixture of cache-conditional experts (Skliar et al.): router-logit bias toward cached experts; explicit forbidden-mechanism reference.

Skipped as already surfaced: 2410.22134, 2505.05799, 2509.01229, 2312.17238, 2411.01433, 2410.17954, 2401.14361, 2502.05370, 2502.12224.
