# Wave 2A — Speculative depth, SLO multi-batch, online calibration, lookahead prefetch

Lane head `199269dcb51bd329dadf61e0f599a97fc718e49b` · JSON: `stage2/w2a_sd_depth_slo.json` · 24/24 anchor quotes verified as substrings of the `sources_w2/*.txt` files.

| Intake | Paper | Verdict | Rel. | Cred. |
|---|---|---|---|---|
| 3407 | Specter 2511.14102v3 (quantized-draft expert prefetch) | adopt-methodology-partial | high | 0.72 |
| 3408 | AdaSpec 2503.05096v2 (SLO-aware request-level depth) | adopt-methodology | high | 0.70 |
| 3409 | GammaTune 2504.00030v3 (EWMA depth) | reference-baseline | medium | 0.50 |
| 3410 | SVIP 2411.18462v2 (draft-entropy stop) | screen-as-feature | medium | 0.65 |

## Hardware lens
- **EPYC 9655 (DDR5 ~485–539 GB/s):** the verify curve is near-linear in rows (C27-r17 4.327× at d=4). Controllers that only look at acceptance (GammaTune, SVIP) need the §3 cost accounting to set depth. AdaSpec's `α·Nc+γ·Nb+δ` is a usable baseline for the global C(d) fit, but it needs an expert-union term.
- **MI210 (64 GB HBM2e, PCIe ~24 GB/s):** Specter's premise of fetching cold experts over PCIe does not hold here. 4.20 GiB of selected experts takes about 175 ms over PCIe versus about 8–9 ms from DDR5, so prefetching can only pay for an HBM hot set with a measured hit rate. Specter's §4.6 test (accuracy 1.0→0.41 gives 1.34× slower TPOT) shows how much a misprediction costs.

## Key corrections
- **Specter:** the 1.50× speedup is on small MoEs in HF Transformers on an A100. Its draft is a full quantized copy of the target. The DS41 DSpark/MTP drafter does not run the target's MoE layers, so it gives no expert lookahead, and a quantized full-DS41 draft is rejected.
- **AdaSpec:** acceptance rises from 0.22–0.26 to 0.34–0.39 partly because it proposes fewer tokens (selection effect). Report committed tokens per cycle instead.
- **GammaTune:** the 15–16% gain is against fixed SD averaged over initial γ ∈ {1..24}. It is not compared with the best-tuned fixed depth or with no-spec.
- **SVIP:** h=0.3 was tuned on 8 samples from one model pair. The bound assumes sampling verification.

## Actionables (all fold into DS41-VERIFY / DS41-CONF.1; no new boxes)
1. Add an offline argmin-TPOT depth sweep and per-depth distinct-expert curves to the census (§3/§4.2).
2. Use AdaSpec's linear model as the global C(d) fit, then add a route-conditioned residual (§4.2).
3. Replay at np>1: drop the lowest-survival rows across slots under a TPOT SLO cap (§7.1).
4. Log draft entropy in the CONF.1 fixed-depth traces and compare it with head confidence and position-only, using Brier, log loss and regret (§2.2).
5. Add GammaTune and SVIP to the replay comparators. Reject a live GammaTune controller and a quantized full-DS41 draft. Defer the MI210 hot-set prefetcher until the oracle shows headroom.

## Surfaced (deduped against existing_dedup, w1 and w2 manifests)
2406.14066 SmartSpec (→3408) · 2405.04304 Dynamic speculation lookahead (→3409) · 2409.00142 Dynamic Depth Decoding (→3410)
