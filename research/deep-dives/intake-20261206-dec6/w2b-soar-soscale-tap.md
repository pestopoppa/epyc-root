# w2b-soar-soscale-tap (SOAR intake-3606, SoScale intake-3607, TAP intake-3610)

Lane: `/home/user/epyc-intake-dec06` @ 5d731fe. Sources: `ax-2605.12245` (arXiv v1), `ax-2611.16426` (v1), `ax-2512.07419` (v3, HTML main text only; appendices absent), plus CHALICE `ax-2612.04850` for cross-checks. Machine-readable results: `out/soar.json`, `out/soscale.json`, `out/tap.json`.

## 1. SOAR (intake-3606)
| Claim | Verdict | Evidence |
|---|---|---|
| Objective is weight-space MSE, data-free | CONFIRMED | Eq. 4; Sec 4.1 "calibration data-free"; Sec 5 lists activation-aware as future work; CHALICE Sec 5 agrees (identity Hessian) |
| Closed-form alternating alpha / Delta_i refit given fixed FP4 codes, plus DSS (quantization scale searched 0.50-1.50 step 0.01, stored dequant scale = 2 nearest E4M3) | CONFIRMED | Eq. 5-8, Alg. 1, App B.3; Delta^q not stored (Sec 4.4) |
| Table 1 gains | CONFIRMED, narrowed | W4A4, 5 zero-shot tasks: +0.66 (Llama-3.1-8B-Inst) to +1.93 (Qwen3-8B) over NVFP4; margin over RaZeR 0.04-0.81; no PPL for data-free SOAR |
| Weight-only (Table 6) | CONFIRMED, narrowed | Llama-3.1-8B 73.32 -> 73.42, below 4over6/RaZeR (73.97/73.96) |
| With GPTQ | CONFIRMED | +0.08 to +0.40 avg, PPL unchanged (Table 3) |
| Cost / code | CONFIRMED | 6.7-36.5 min per model on A800 (Table 8); repo URL promised, not verified |

Principles and hardware: (a) closed-form scale refit given fixed codes: works on MI210 and Zen 5 (offline tensor math); GGUF analog already exists in llama.cpp least-squares scale/min fitting. (b) Decoupled quantization vs stored scale: no GGUF analog needed (sub-scales are integers stored once); blocked only by absence of an NVFP4 type, irrelevant for our formats. No FP4 hardware on either device; not a reason to decline since the solver is plain math.

### Cross-check (1): SOAR own numbers vs CHALICE
CHALICE's SOAR rows are its own port (CHALICE Sec 4.1: baseline "keeps its own search procedure and objective; only the verifier is replaced"). Only shared model-format: Llama-3.1-8B NVFP4, weight-only. Shared tasks, SOAR-minus-RTN: HellaSwag +0.16 (SOAR Table 6) vs -0.20 (CHALICE Table 2); ARC-E -0.21 vs +1.43; PIQA -0.43 vs -0.76; ARC-C +0.42 vs +0.34. Two of four differ in sign, all under 1.5 points. BF16 refs differ on ARC-E (SOAR FP16 82.87, CHALICE 79.75) though HS/PIQA/ARC-C match within 0.25, so harness or model variant differs (CHALICE does not say; NOT-FOUND-IN-SOURCE). Perplexity is not comparable: SOAR GPTQ Wiki2 6.57 (Table 3) vs CHALICE BF16 7.11. No Qwen3.5, 35B, 125B, 70B or MXFP4-full-SOAR number exists in SOAR (it only runs DSS on MXFP4, Table 5), so CHALICE's SOAR rows there are not attributable to SOAR's paper. No arithmetic mismatch found. CHALICE Table 4 vs Table 1 (Qwen3.5-9B NVFP4 RTN 9.283 vs 8.40, GPTQ 9.114 vs 8.30; Table 4 Avg about 43 vs Table 1 Avg about 70) is NOT explained by SOAR or SoScale; the different Avg scale suggests a different evaluation set, undisclosed.

## 2. SoScale (intake-3607)
| Claim | Verdict | Evidence |
|---|---|---|
| Hessian-weighted per-block scale-code search (block-local H_b, small offset window around default code) interleaved with GPTQ propagation | CONFIRMED, narrowed | Eq. 7-13, Alg. 1. Not scale-only: weights change via compensation |
| Calibration 128 x 2048 WikiText, H = X^T X per layer | CONFIRMED | Setup |
| Qwen3-8B/14B only, W4A4, 7 tasks, best variant tops all 6 groups by 0.21-0.77 | CONFIRMED, narrowed | Table 2; no PPL, no CI |
| Ablation: scale search vs Hessian vs recovery | CONFIRMED | Table 4 |
| GPTQ nearly ties on MXFP4/HiF4 | CONFIRMED | 0.7089 vs 0.7092; 0.7289 vs 0.7295; NVFP4 GPTQ 0.7257 < RTN 0.7262 vs SoScale 0.7356 |
| Cost, window size, limitations, code | NOT-FOUND-IN-SOURCE | none reported |

Hardware: weight-side, offline; works on both devices (Hessian build on MI210 or Zen 5; candidate scoring is batched small GEMV). FP4 formats themselves have no hardware or GGUF support on either; for Q4_K/IQ4_XS the candidate set is 6-bit integers.

### Cross-check (2): is it scale-only, and how much does scale-only capture?
SoScale itself: no (scale search plus GPTQ recovery). Its Table 4 isolates scale-only arms on Qwen3-8B (7-task average): MXFP4 RTN .6971 -> MSE scale search .7056 -> +recovery .7061 -> SoScale .7092; so MSE scale-only search is 70% of SoScale's gain; NVFP4 .7262 -> .7281 -> .7270 -> .7356, only 20%; HiF4 .7211 -> .7242 -> .7263 -> .7295, 37%. In CHALICE (Table 4, Qwen3.5-9B NVFP4) the Hessian-aware closed-form per-region scale solve with fixed codes (ScaleSolve, "runs no search at all") gives Wiki2 9.283 -> 9.159, Avg +0.40 of 1.50 total, layer loss 3.82 -> 3.43 (0.39 of 0.69 total). Conclusion: a Hessian-weighted scale-only solve captures about 57% of CHALICE's layer-loss reduction, about 27% of its Avg gain and about 26% of its Wiki2 gain over RTN, with unusual non-monotone behavior later (GMP rung worsens PPL to 9.387). Scale-only is therefore a legitimate cheap first probe, but not sufficient.

## 3. TAP (intake-3610), PARTIAL read
| Claim | Verdict | Evidence |
|---|---|---|
| LLM writes proxy code; evolutionary loop; fitness = Spearman(proxy, quantization error) + accuracy; "DPO" = template-probability reweighting | CONFIRMED, narrowed | Sec 3.1-3.3, Eq. 6-8 |
| Models | CONFIRMED, narrowed | ResNet-18/50, MobileNetV2, ViT-B, DeiT-B, Swin-B only; 2/4/8-bit; no LLM |
| Results | CONFIRMED, narrowed | margins 0.02-1.1 points vs EMQ/OMPQ; 16 vs 64 calibration samples |
| Numeric rank correlation of final proxy | NOT-FOUND-IN-SOURCE | only as fitness term; appendices absent |
| Internal consistency | CONFIRMED problems | proxy uses ||W|| and activation entropy while text forbids tensors; ResNet-18 FP 73.09 vs 71.08 |
| Cost | CONFIRMED | 0.5 GPU-h (RTX 3090), 0.0133 s proxy eval, 10-40% non-executable early candidates |

### Cross-check (3)
Discovered proxy: weight norm x activation entropy x exp(-depth/L). Quality: Spearman fitness, no reported rho. Families: CNN/ViT only. Transfer to per-tensor GGUF allocation with KLD ground truth: untested; cannot be inferred. Worth testing only as a cheap screen after GGUF-RECIPE-SEARCH produces labels; hardware-neutral.

## Operator-style answer: cheapest decision-changing probe
Ranked: (1) Scale-only Hessian refit of Q4_K sub-block scales (and d/dmin) on one tensor, verified by exact ||X(W-W_hat)^T||^2, same bytes by construction; arm B adds GPTQ-style compensation (SoScale-like) and arm C full CHALICE-like joint code moves. No model forward needed, only X capture on the host. (2) SOAR-style weight-MSE refit is a control arm only; llama.cpp already does this. (3) TAP proxy: monitor.

## Ledger
1. SoScale-derived Q4_K scale-refit probe: task, `handoffs/active/quantization-and-low-bit.md#GGUF-RECIPE-SEARCH` (lane L297-L300 @ 5d731fe; no existing full-Hessian requantizer item; imatrix items L258-L269 are diagonal source comparisons). Needs host run.
2. SOAR control arm: knowledge-only.
3. TAP proxy screen: monitor, after SEARCH yields 20+ labelled candidates.

## Dive-surfaced sources
- https://arxiv.org/pdf/2605.12464 (ScaleSearch, local-MSE baseline): ingest-and-dive (search result).
- https://arxiv.org/pdf/2608.28113 (H-Scale diagonal Hessian NVFP4 scales): ingest-and-dive (search result).
- https://nvidia.github.io/Model-Optimizer/pr-preview/pr-2570/announcements/local-hessian.html (vendor local-Hessian scale selection): ingest-and-dive (search result).
- https://arxiv.org/pdf/2307.10554 (EMQ): decline.

## Adversarial pass
Three searches. No independent reproduction or critique of any of the three; hits were aggregator summaries (restatement, not corroboration). Related independent-ish work (H-Scale, ModelOpt local-Hessian) suggests direction is shared but gives no replication of these papers. Provisional. Credibility: SOAR 2 (recent +1, university/Tencent co-author 0, not peer reviewed, no corroboration), SoScale 2 (recent +1, Huawei +1), TAP 1 (recent +1, commercial LLM-API use no bias; internal inconsistencies).

Artifact audit: clean
