# Wave 2D — Learned expert-activation prediction, cross-layer gates, graph-compatible offloading

Lane head: `199269dcb51bd329dadf61e0f599a97fc718e49b`. Scope: full-text Stage-2 review of intake-3417..3420 from local `sources_w2/` snapshots only (no web, code or benchmarks). All 31 quotes in the JSON were checked by script as exact substrings of the raw .txt. Draft context: §6.3, §7.2 R2/R3/R4.

## Bottom line

- **None of the four proves a DS41 speedup.** All are batch-1 GPU-offload systems on 60–256-expert models; DS41F is 40L × 384E top-6, and verify unions span d+1 rows.
- **Dynamic PCIe prefetch is horizon-infeasible for DS41 on MI210** (ExpertFlow formula: ~2.4 layers lookahead for one row, ~8 for a 5-row union, vs 1–3 layer cross-layer accuracy window). This supports draft §6.2: static hot set + CPU cold path.
- **Fate's next-gate-on-current-input** is the cheapest admissible R4 baseline (one extra router GEMV; zero training). Its 97.15% needs 16x over-fetch on 384E, so measure exact recall@6/@9 instead.
- **SeqMoE** gives the most transferable artifacts: (a) fixed-base slot pool + expert_id→slot LUT + device-resident metadata for HIP-graph-safe per-expert residency (§6.3); (b) a causal, history-only cross-step forecaster as an R3 candidate.
- **MoE-Beyond / ExpertFlow:** reject. Their headline metrics are per-bit accuracies inflated by class imbalance; add an evaluation rule banning that metric in §7.2.

## Hardware lens

HW lens: 96T EPYC 9655, 12ch DDR5-5600 = 537.6 GB/s theoretical; MI210 64 GB HBM2e behind ~24 GB/s PCIe Gen4. DS41F (per draft §6.1): 40 trunk layers x 384 routed experts, top-6, 268.95 GiB experts => ~17.93 MiB (18.8 MB) per expert (uniform-size approximation). Top-6 per token-layer = 112.8 MB: ~0.21 ms at DDR5 theoretical vs ~4.7 ms over PCIe (~22x); a fully-missing token over PCIe = ~188 ms (≈5.3 tok/s ceiling), worse than the draft's 12.78 tok/s C24 static arm. Verify rows (d+1) enlarge the union further.

| Predictor | Training | Runtime cost (DS41 lens) | Reported accuracy | DS41 transfer |
|---|---|---|---|---|
| Fate cross-layer gate | none | 1 router GEMV (hidden×384)/layer/row ≪ 112.8 MB expert read | 78.79% exact top-k (60E/64E); 97.15% at ≥75th pct (~3.75x over-fetch) | R4 baseline; percentile over-fetch = 96 experts/layer ≈ 75 ms/layer on PCIe → reject |
| MoE-Beyond transformer | ~48 A100-h for a 16B model | ≈13–14M params (derived), non-causal window; on CPU lane it uses decode cores | 97.55% "acc" (imbalance), 86.18% macro-F1, simulator only | reject |
| SeqMoE Mamba2 | 45K traces | 3.46% of exec time; 223 MB (DSV4) | recall@(k+3) 85.81% DSV4 (256E) | R3 offline screen |
| ExpertFlow RF | trace logs | CPU RF over 15,360-bit prev_act for DS41 | per-bit accuracy 60–65% asymptote | reject |

## intake-3417 — ExpertFlow (2510.26730) — credibility 2/5

**Verdict:** reject_mechanism; adopt_concept (lookahead-horizon budget formula + stall/overfetch counters as R4 horizon sizing only)  
**Novelty:** low — adaptive lookahead step-size + learned pre-gate delta correction; components (pre-gate, two-tier LRU, cache-aware token priority) all have prior art (ProMoE, Eliseev&Mazur, HOBBIT)  
**Relevance:** low-medium — only the bandwidth/compute lookahead formula and stall/overfetch feedback counters transfer to DS41-VERIFY §6.3/§7.2 R4; predictor and evidence do not

Key claims:
- 0: S = Ne·Es/(Cs·Tl) sets cross-layer lookahead from predicted expert count, expert size, link bandwidth and per-layer compute; stall/overfetch counters nudge S by ±1 at runtime.
- 1: Predictor is a scikit-learn RandomForestRegressor on CPU over [mean random token embedding, S, layer, prev_act ∈{0,1}^(L·M)], chosen to avoid GPU contention.
- 2: "Accuracy" is per-bit agreement over all M expert bits (dominated by true negatives), not top-k recall.
- 3: Predictor improves this accuracy by 21.79% avg (max 30.36%) over pre-gate; fitted asymptotes 63.44/65.31/60.45 vs 26.43/33.29/29.61.
- 4: "Cache-aware routing" reorders token scheduling toward resident experts; it does not change router outputs.
- 5: All results under an artificial 20 GB GPU cap on A6000/H20/910B with DeepSeek-V2-Lite, Qwen1.5-MoE, Qwen2-MoE; latency units unstated.

Dive corrections:
- Abstract says stall time < 0.1% of baseline; §4.2 says combined waiting+miss latency reduced 98.5% on average; Table 3→4 H20 Qwen2 is 1.16→1.0176 (~12%), so the headline is not uniform across cells.
- §5.1 attributes "cutting GPU memory usage by 93.72% and boosting throughput by 9.99×" to ExpertFlow while citing He et al. (2024) — appears to be a misattributed number from another system; not counted as evidence.
- Per-bit accuracy with M=64 experts and k≈6 is inflated by negatives; for DS41 (k=6 of 384) a predict-nothing baseline already scores ~98.4% per-bit. Metric is unusable for DS41 gating.
- No end-to-end tok/s, no quality check, no predictor latency number; "latency" tables carry no units.

Notes:
- Illustrative horizon on MI210: Ne=6, Es=18.8 MB, Cs=24 GB/s, Tl≈1.96 ms (78.25 ms/token at the draft's 12.78 tok/s ÷ 40 layers; end-to-end, not per-layer measured) ⇒ S≈2.4 layers at 100% accuracy for one row; a 5-row verify union of ~20 experts ⇒ S≈8 layers — beyond the 1–3 layer window where cross-layer predictors stay accurate (SeqMoE §2.2). Dynamic PCIe prefetch for DS41 is horizon-infeasible; supports draft §6.2 static placement + CPU cold path.
- CPU-only lane: experts already in DDR5; prefetch value reduces to NUMA/L3 scheduling hints, and RF/feature cost lands on the same cores.

Actionables:
- [proposed_offline_screen → DS41-VERIFY §6.2/§6.3] Use S = Ne·Es/(Cs·Tl) with measured per-layer Tl and verify-union Ne to prove/disprove any dynamic-prefetch arm before building it.

## intake-3418 — SeqMoE (2609.12978) — credibility 3/5

**Verdict:** adopt_patterns — runtime disciplines for HIP-graph static hot-expert partition; offline R3 screen of history-only sequence forecaster on RT-10 traces; do not adopt dynamic per-token cache  
**Novelty:** medium-high — cross-step sequence model (Mamba2) over full-stack activation history + matroid/JSD prefetch + probabilistic Belady + graph-capturable offload runtime; evaluated on DeepSeek-V4-Flash  
**Relevance:** high for §6.3 (graph-compatible slot/LUT placement, sync-free device-resident tables) and medium for §7.2 R3 (cross-step route forecasting from causal verified-route history); dynamic offload itself conflicts with draft §6.2 default

Key claims:
- 0: Expert activation is recast as next-step sequence prediction over a full-layer-stack activation vector; Mamba2 backbone, ranking+KL loss, scheduled sampling.
- 1: Recall@(k+3): 90.90/88.39/90.76/85.81% (QW3/QW36/GPT/DSV4); 8-step recursion costs ~3.58 pp on average.
- 2: Predictor costs 3.46% of execution time on average; footprints 120/228/112/223 MB (DSV4=223 MB).
- 3: Shared global slot pool [num_slots,dim0,dim1] at a fixed base + expert_id→slot LUT keeps fused MoE kernels and CUDA Graph capture intact.
- 4: At 45% residency (40% QW36), batch 1, 128–1,024 tokens: 84.82/75.69/79.20/76.65% of FullLoad.
- 5: Main evaluation is batch-size-one edge serving on RTX 4090/5090/PRO 6000 (PCIe 4.0/5.0).
- 6: Miss loading is device-initiated: a custom kernel copies from mapped pinned host memory, keeping the path graph-capturable.

Dive corrections:
- Recall is measured at k+3 candidates (9 of 256 for DSV4), not exact top-k; this is a 1.5x over-fetch budget. For DS41 (384E) the equivalent screen must report recall@6 and @9 plus byte-weighted false positives.
- Paper lists DeepSeek-V4-Flash as 6/256 experts per layer; DS41F per draft is 384 experts — results do not transfer numerically.
- Single-stream prediction: the predictor input is one step's activation; DS41 verify needs the union over d+1 rows. Multi-request rows in Fig. 6 are reported only qualitatively in text.
- No public code pointer in the text; CUDA-only implementation (cudaHostAllocMapped, CUDA Graphs). HIP Graph portability is asserted by §2.4 category listing only, not tested.

Notes:
- Predictor overhead vs DS41: DSV4 footprint 223 MB is ~0.3% of 64 GB HBM — affordable; but a history-only forecaster used for SpecFit must be cheaper than the cost it saves (draft §7.2: "saves 1 ms but spends 2 ms is a failure").
- Verify relevance: SeqMoE conditions only on past target activations — causal and admissible for R3 (previous verified routes are known before the next verify). Its Seq-8 recursion is the closest published analogue to predicting a d-row union.
- Belady-F8 eviction is a dynamic-cache tool; draft forbids per-token LRU by default. If a slow-epoch static map is recomputed, use forecast-weighted scores only at idle epoch boundaries.

Actionables:
- [proposed_offline_screen → DS41-VERIFY §7.2 R3] Offline: train/evaluate a tiny history-only (EWMA → linear → small SSM) forecaster on RT-10 traces; report recall@6/@9, union-byte error and depth-choice regret vs R0.
- [proposed_design_input → DS41-VERIFY §6.3] Design the HBM hot-expert partition as a fixed-base slot pool + expert_id→slot LUT with device-resident metadata and zero host syncs in the captured graph.

Surfaced (reference-only, deduped):
- 2606.15453: ST-MoE: spatio-temporal expert prefetching (cross-step conditional statistics); SeqMoE's main cross-step comparator. Reference-only lead, not read.

## intake-3419 — MoE-Beyond (2508.17137) — credibility 2/5

**Verdict:** reject — do not port; adopt only the metric lesson (report F1/recall, not accuracy)  
**Novelty:** low — per-token transformer multi-label expert classifier from token embeddings; simulation-only  
**Relevance:** low — batch-1, simulator-only, one-layer lookahead, 64E backbone; serves mainly as a negative/metric lesson for §7.2 R3

Key claims:
- 0: A 4-layer, 8-head, d=512 transformer encoder over token embeddings + learned layer IDs predicts 64-way multi-hot expert sets for DeepSeek-V2-Lite.
- 1: Headline: 97.5% accuracy, 86.6% F1 (abstract) vs 97.55%/86.18% (Table 1); accuracy dominated by 6:58 class imbalance.
- 2: Simulated GPU cache hit 17%→72% at 10% expert capacity vs MoE-Infinity heuristic.
- 3: Limitations: batch size one only; retraining ~48 A100 GPU-hours per backbone; one-layer lookahead.

Dive corrections:
- Accuracy is defined as exact set match but starts at 96% and is attributed to class imbalance — consistent only with per-bit accuracy. Selection is described both as top-6 and as sigmoid>0.5. Metric is internally inconsistent.
- Dataset size stated as ~100M trace points (Contribution 2) and 66M training samples elsewhere.
- Conclusion calls 17%→72% a "prediction hit rate"; §4.2 reports it as GPU cache hit rate. Only MoE-Infinity's simulator is described; no wall-clock, no predictor latency, no quality check.
- Encoder masking is described only as padding masking; causality of the sequence window is not stated, so future-token leakage cannot be ruled out from the text.

Notes:
- Vs DS41F: 384E output head per layer x 40 layers; 64E→384E expands the label space 6x with the same k=6. Retrain cost on DS41 (284B-class) traces would far exceed the 48 A100-h reported for a 16B model; no AMD path described.
- Only takeaway: token-embedding-only features carry some signal (DS41 hash-routed layers are already exact per draft §7.1; learned layers need hidden/DSpark latents).

Actionables:
- [proposed_eval_rule → DS41-VERIFY §7.2 Evaluation] Mandate recall@k / F1 / byte-weighted union error and chronological holdout in every R2/R3 report; ban per-bit accuracy.

Surfaced (reference-only, deduped):
- 2305.19414: Cited by MoE-Beyond as "ProMoE: Proactive Mixture-of-Experts with Expert Activation Prediction" (title/ID pairing unverified; differs from ProMoE 2410.22134 = intake-1193). Reference-only lead, not read.

## intake-3420 — Fate (2502.12224) — credibility 3/5

**Verdict:** adopt_concept_offline_only — measure next-gate-on-current-input top-6 recall per DS41 layer as R4 baseline; reject INT2 misprefetch fallback and percentile over-fetch  
**Novelty:** medium — training-free cross-layer gate: run layer i+1 gate on layer i gate input on CPU; shallow-favoring cache; popularity-aware INT2/INT4 transfer  
**Relevance:** medium-high for §7.2 R4 as a zero-training baseline (cheap, exact-router-preserving if used only as a hint); low for transfer/quantization parts

Key claims:
- 0: Cloning Gate_in_i to CPU and applying gate_{i+1} predicts next-layer experts at no GPU cost.
- 1: Decode prefetch accuracy 78.79% with exact top-k; 97.15% when fetching all experts above the 75th-percentile score.
- 2: Caching all experts of layers 0–3 gives 99.08% expert hit rate (shallow layers have flatter routing).
- 3: On misprefetch the low-end PC path loads the INT2 expert — a quality-altering substitution.
- 4: Hardware: RTX 3090 on PCIe 3.0 x16 (16 GB/s) and 1080Ti on PCIe 1.0 x16 (4 GB/s).
- 5: Models: DeepseekMoE top-6 of 64; Qwen1.5-MoE top-4 of 60.
- 6: Up to 14 tok/s decode for Qwen1.5-MoE; up to 4.1x/2.2x decode vs LoD/EAP.

Dive corrections:
- "Prefetch accuracy" is never formally defined; the 97.15% figure buys recall by fetching every expert above the 75th percentile (≈15 of 60 for Qwen1.5 ≈ 3.75x over-fetch).
- The 99.08% hit rate is a "simple experiment" caching every expert in layers 0–3, not a measured property of the full policy under a fixed budget.
- End-to-end speedups bundle prefetch, cache and INT4/INT2 quantization; ablation shows quantization gives the largest share. Quality: avg −1.8 MMLU points on low-end PC; INT2 fallback is not lossless.

Notes:
- Predictor overhead vs DS41: one extra router GEMV (hidden x 384) per layer per row — orders of magnitude below a 112.8 MB expert read, so overhead is negligible on both CPU and MI210; accuracy, not cost, is the open question.
- Comparison to MoE-Beyond: Fate needs zero training and no backbone-specific retrain; MoE-Beyond needs ~48 A100-h and is batch-1 only. For DS41 Fate-style next-gate hints are the strictly cheaper R4 baseline.
- Prerequisite: RT-10 records route IDs; Fate-style evaluation needs per-layer gate inputs (or recomputation) on held-out prompts.

Actionables:
- [proposed_offline_screen → DS41-VERIFY §7.2 R4] Offline: compute per-layer top-6/top-9 recall and byte-weighted union recall of gate_{l+1}(Gate_in_l) on DS41 verify rows (d=0..4), chronological holdout.
- [proposed_offline_screen → DS41-VERIFY §6.2] Check shallow-vs-deep routing entropy on RT-7/RT-10 to inform static HBM allocation across layers.

## Exactness boundary
All adoptions are hints for scheduling and placement only. The true DS41 router, its top-6 and its mixing weights always execute. Excluded: Fate's INT2 fallback when a prefetch misses, any changes to routing or experts, and dynamic per-token caching by default (draft §6.2).
