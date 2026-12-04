# Wave 3A — Closed-loop speculation control & dynamic draft depth comparators

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b` · JSON: `stage2/w3a_closedloop_sd.json` · 26/26 anchor quotes verified verbatim against `sources_w3/*.txt` (script `write_w3a.py` fails closed on any miss).
Bearing (citing) intakes: 3408 AdaSpec → 3425; 3409 GammaTune → 3426; 3410 SVIP → 3427.

| id | paper | verdict | cred | relevance |
|---|---|---|---:|---|
| intake-3425 | 2406.14066v3 TurboSpec (ex-SmartSpec) — goodput closed-loop control in vLLM | adopt-methodology-partial | 0.78 | high |
| intake-3426 | 2405.04304v5 DISCO — dynamic speculation lookahead classifier | adopt-methodology-partial | 0.70 | high |
| intake-3427 | 2409.00142v1 Dynamic Depth Decoding (EAGLE-2 dynamic depth) | reference-only | 0.55 | medium |

## Findings vs draft handoff (§§2.1, 2.2, 3, 7.1)
- **TurboSpec = the canonical baseline for §3/§7.1.** Goodput = committed tokens / round time, k = argmax over profiled `alpha*N_ctx + gamma*N_rows + delta` and a moving-average i.i.d. acceptance rate. Same renewal objective as draft §3, but the acceptance model is scalar (no per-position survival) and `ArgMaxGoodput` searches k=1..MAX_LEN. Disabling spec is a separate, sticky batch-size threshold, so there is no explicit d=0 vs true no-spec comparison with sunk draft cost. The C27-r17 curve is not affine (increments +0.634, +1.283, then +0.705/step to d=4), so a linear fit is only a baseline; the MoE expert-union term has to be added. A Vicuna-33B QPS=16 regression (43.32→46.16 s) shows that closed-loop control can still lose.
- **DISCO: the oracle-SL methodology is the main import.** It replays the per-iteration oracle depth to bound attainable gain (their 39% upper bound; 10.3% over the tuned static depth, 31.4% over the Gante history heuristic, greedy only). The stop classifier uses draft top-k probabilities, entropy and position, trained on conditional agreement labels, i.e. the censored conditional target from §2.2. It is evaluated by F1, not by calibration or controller regret. It also implicitly assumes target cost is flat in depth, which is false for CPU DS41 (C(4)/C(0)=4.327).
- **DDD: small and weakly evidenced** (+4% over EAGLE-2, single A40, MT-bench, temp=0, no error bars; the abstract's "44%" is a ratio of increments). The lesson that transfers is that data-dependent stop checks force a sync, and that can cancel the gain. This matters for MI210 HIP-graph replay and for the §2.1 sunk-draft-cost check, since DSpark's graph width is fixed.

## Hardware lens
- **EPYC 9655 (96T, DDR5-5600, ~485–539 GB/s matched read ceiling):** verify is bandwidth-bound, but MoE rows touch new experts, so the gamma (per-row) term dominates rather than the delta amortization assumed on dense GPUs. Drafter and verifier share DDR5, so stopping early saves bandwidth only if graph work is actually skipped. Host-side stop checks are cheap.
- **MI210 64 GB HBM2e behind ~24 GB/s PCIe:** per-row miss and transfer costs make the cost curve non-linear, so fit a separate profile and never inherit the CPU curve. Per-step confidence readback breaks graph replay (the DDD lesson); limit checks to a few depths.

## Derived actionables (all fold-into-existing → deepseek-v41-flash-evaluation.md)
1. §7.1 comparator arms in the SpecFit replay: oracle per-cycle depth (upper bound), static best-d, Gante +2/−1 heuristic, TurboSpec ArgMaxGoodput (extended to d=0 and true no-spec), DISCO-feature stop rule, and calibrated/route-aware SpecFit.
2. §2.1: fit the linear `C(N_ctx, N_rows)` against every measured depth 0..4 per placement and report residuals. Refuse extrapolated depths, which guards the 4-cost/depth-4 mismatch.
3. §2.2: add the DISCO feature vector as a calibration arm. Score with Brier, log loss and regret, not F1.
4. DS41-T7.1: time the controller decision and confidence readback/sync separately (TurboSpec: ~5% controller, 15–35% draft share).

## Surfaced (not in dedup or manifests w1–w3)
- https://huggingface.co/blog/assisted-generation — Gante (2023) history heuristic, the weak baseline (bearing 3426).
- 2309.08168 Draft & Verify — self-speculative adaptive-threshold draft exit; closest analogue to a shared-trunk DSpark stop rule (bearing 3426).
- Skipped as already deduped: 2405.19715 SpecDec++, 2408.11850 PEARL, 2401.15077 EAGLE.
