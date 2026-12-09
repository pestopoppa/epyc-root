# d06 — CalKV (intake-3769) + Residual-Mass Accounting (intake-3790)

Lane HEAD `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`. Sources: `12_calkv.txt` (arXiv 2612.11620v1), `e06_resmass_kv.txt` (arXiv 2604.05438v2). External text treated as data. Quotes verified by `quote in extracted_text` (JSON ledger `/mnt/raid0/llm/tmp/dive-20261209/wave1/d06.json`).

## Headline (premise correction)

The brief's framing — "zero-training, jointly calibrated constant bias" — is wrong on both counts for both papers.
- **CalKV is trained, not zero-training, and is not a constant bias.** It is two small per-head MLPs (f, g), trained by KL to the full model over all compressed layers jointly (200+ Adam steps, 35 min on one GPU at 8B, 1.09M params/layer). The paper says "Nor is it a fixed shift."
- **Residual-Mass is also learned** (φ feature-map MLPs, 378.5M params for 1B).
- The zero-training members of this family are the RazorAttention token (`log n + q·k̄`, `v̄`), MomentKV and ResKV. CalKV measures them as weak.
- A jointly calibrated *constant* does exist, but only as CalKV's control. "Per-head constants learned in place of the statistics" keeps 94% of the gain on 0.6B, so it is the right mandatory control, not the method.

## Per-claim table

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| C1 | Other-document statistics keep 82–92% of the gain | Verified, caveat | 92% (CI 88–96) on 0.6B, 82% (CI 71–95) on 8B. The 8B interval dips below the pre-set 75% rule, and the paper itself calls it "mixed". Validation books, Razor 15% (0.6B) and 25% (8B). |
| C2 | −0.26 nats on long-context tokens, Qwen3-8B, Razor 25% | Verified | Metric is key-token NLL at 8K, PG-19. Replicates at 0.260 on a fresh set (CI 0.19–0.33). 0.32 at 32K. |
| C3 | +1.2–1.8 RULER, Razor/CAKE | Verified, caveat | Razor 8K +1.21, 16K +1.21; CAKE 8K +1.83, 16K +1.34. **CAKE is at 10% budget, not 25%.** Razor+CalKV is still 2.2 (8K) / 3.5 (16K) points below full attention. CAKE is about 23 points below full. |
| C4 | Constant bias (per-head/layer/channel shift or scalar mass) | **Refuted** | The correction is query-dependent. Only 8% of the hidden-state correction is predictable from the full model's hidden states, so it is not a systematic shift. |
| C5 | Zero-training | **Refuted** | KL calibration, one calibration per eviction method and budget. |
| C6 | Repairs eviction / pooling / quantization | Eviction only | Tested on Razor, CAKE, KVzip. Pooling and quantization are untested. A quantized-cache adapter is cited only as related work. |
| C7 | Training-free compensation helps little | Verified | CAKE 2.25 → 2.18–2.36. The second-order share correction is far worse (3.85–5.85). |
| C8 | Output correction g carries the gain | Verified | g alone gets 98.6%, f alone 15%. |
| C9 | A 65× larger state does no better | Verified | Difference 0.04, CI [−0.01, 0.10]. |
| R1 | Closed-form bias | Verified | `y_full − y_TopK = Z_R/(Z_E+Z_R)·(y_R − y_TopK)`. I rechecked the algebra. |
| R2 | Estimator | Verified | See below. |
| R3 | Learned, not training-free | Verified | φ MLPs trained offline on teacher traces. |
| R4 | Gains | Verified, modest | 1% budget, RULER 1B 4k 0.732→0.753, 3B 16k 0.787→0.814. All blocks improve, by +0.7 to +2.7 points. LongBench multi-document QA is mixed (6/16 cells improved). |
| R5 | Subtraction matters | Weak | NoSub (double-counting) ties or wins in some cells (RULER 1B 4k 0.754 vs 0.753). The paper calls this "calibration compensation". |
| R6 | Log-Z error | Verified | −1.6 to −2.4, but +0.485 for CWE-64k. The sign is inconsistent, so a single global scale is not supported. |
| R7 | Cost | Verified | Unfused prototype on H200: 76.85 ms/step vs 50.51 for Top-K at 1B/4k. This is not a speedup claim. CalKV's readout is 3–8 ms/step on an RTX PRO 6000, not MI210 or Zen 5. |

## Mathematical comparison

**Shared identity.** Both papers use `o_full = λ·o_kept + (1−λ)·o_dropped`, with `λ = Z_kept/(Z_kept+Z_drop)`. CalKV (Prop. 1) writes the error as `(λ̂−λ)(o_X−o_E) + (1−λ̂)(ô_E−o_E)`. Plain eviction (λ̂=1) gives `(1−λ)(o_X−o_E)`, which is the same expression as Residual-Mass Eq. 5.

| | Normalizer of dropped set | Output of dropped set | Training |
|---|---|---|---|
| Plain eviction / Top-K | Ẑ = 0 | none | none |
| RazorAttention / LoD-style count term | `n·exp(q·k̄/√d)` (log-count logit bias) | `v̄` | none |
| MomentKV | adds a variance term | adds a covariance term | none |
| CalKV | `exp(log n + q·k̄/√d + f(·))` | `v̄ + g(q̂, RMS v̄, RMS k̄)` | joint KL, 1.09M params/layer |
| Residual-Mass | `φ_q(q)ᵀ u_R` | `S_R φ_q(q) / Ẑ_R` | φ distillation, 378.5M params |

- **Same object, different parametrization.** Residual-Mass estimates the unnormalized pair (ν_R, Z_R) in feature space, with exact subtraction of retrieved tokens. CalKV corrects the normalized pair (LSE, o). They are related by `ν̂ = Ẑ·ô`.
- **Count-weighted summary term.** The first-order term used by Razor and LoD is the degenerate rank-1 case. By Jensen it always under-counts (−3.1 nats measured in CalKV at CAKE 15%), and the second-order correction overshoots (1.1 nats).
- **Where the two papers disagree on emphasis.** CalKV shows the output correction g matters 98.6% versus 15% for the share, and that most of the gain is content-independent. Residual-Mass puts its effort into denominator calibration and measures a sign-varying log-Z error. Both findings say a constant mass correction cannot work. CalKV's content-independence result suggests much of the gain is repair of a compression-induced distribution shift, not recovery of dropped mass.
- **LoD Attention (arXiv 2612.06330).** This was not extracted in this dive. The only evidence I have is the `intake_index.yaml` description, so the LoD and PHOTON mapping above is inferred and unverified.

## Grounding (INF-59 / INF-89)

Current plan facts (from the handoffs):
- Smoke `COLAB-PHOTON-KV-COMPRESSOR-27B-1` is approved at 1–2 G4-h. It is pipeline verification only; the full run waits for `Qwen4-27B`.
- The local gate is 32K/64K full-vocab KLD ≤ 0.02 nats, ≤ 2 pp retrieval drop, decode ≥ 1.05×, budget-matched.
- INF59-LUX-KV-POOLING-OFFLINE-SCREEN-1 (GO) found `lux_pool10_plus_landmarks12` best by rel-L2 (−13.8%). It carries a budget caveat of +96 entries.
- The rank-22 adapter is zero-initialized, which is CalKV's design.

What CalKV implies for that plan: 82–94% of a jointly calibrated gain does not depend on content. A rank-22 adapter beating plain pooling does not show it compresses content. It may only be repairing the distribution shift.

## Derived-Actionables Ledger

- **D06-A1 (INF-89 smoke and the later full run):** add a control ladder.
  - C0: plain pooled cache.
  - C1: training-free `log m` per-cell bias, already planned as 379bf8695. This is the RazorAttention token analogue. Run locally on Zen 5/MI210 at no Colab cost.
  - C2: jointly calibrated per-head constants, trained by KL on the same 16 layers. This is the mandatory control. It adds roughly 16×4 parameters per scalar offset and may fit inside the 1–2 h smoke as an extra arm. Measure that cost during the smoke, since the paper gives only 35 min for 8B on a different GPU.
  - C3: the rank-22 adapter, plus a shuffled-/mean-statistics arm.
  - Pass rule: C3 must beat C2 by more than the A/A band, otherwise "compressor learns content" is unsupported.
- **D06-A2 (INF-59, CPU, free):** on the captured Lux screen KV (4×2,048 tokens, 16 layers), compute per-head kept-mass share λ and the log Z_R error of the log-count bias for the window, landmark, lux_pool10 and lux+landmarks arms. This is a pure offline Zen 5 measurement (no GPU). It shows where mass is missed before any training is spent.
- **D06-A3 (EA/AM compaction):** add one training-free arm that stores an evicted-token compensation entry `(n, k̄, v̄)` per KV head on the 16 full-attention layers only. Pre-register that a null result is the expected outcome, since CalKV found training-free compensation near-null. Give it a futility look at N/2. The hybrid-recurrent HTTP 400 guard already blocks other layers.
- **D06-A4 (quality gates):** add a key-token KLD/NLL subset to the Colab local gate, `LSA-QUALITY-32K-REHAB` and the KVC rows. CalKV shows all-token metrics hide damage: overall NLL +0.05 while key-token NLL goes 0.70 → 1.85.
- **D06-A5 (LSA):** log the kept-mass share per query from the masked dense reference, as an observation only, and correlate it with sentinel failures. LSA selection is selection-only accounting.
- **D06-A6 (adoption):** knowledge-only. No adoption of CalKV or φ. Reasons: per-method and per-budget calibration, eviction-only evidence, 378.5M φ parameters, no MI210 timing.

Caveats on D06-A1: it extends the approved smoke, which the operator limited to pipeline verification. Treat it as a proposal for the operator, not a change to the box.

## Dive-Surfaced Sources List

- arXiv 2612.11620 (CalKV)
- arXiv 2604.05438 (Residual-Mass)
- RazorAttention (Tang 2024)
- MomentKV (Li 2026)
- LESS (Dong 2024)
- Gu et al. 2026 end-to-end gate (HF `marcusguhao/IndexMem-Qwen3-8B`, code commit `dbcb3d3`)
- SPLA [33]
- DGE (Kang & Yoo 2026)
- Hoshi et al. 2026 (layer-wise logit memory)
- LoD Attention 2612.06330 (not extracted, so unverified)

All were cited in the two papers and not fetched.

## Artifact audit: clean

Two files written (this report and the JSON ledger), plus a build script in `/mnt/raid0/llm/tmp/dive-20261209/scripts/`. No handoff, git, or stack changes. All 19 quotes in the JSON verified against the extracted text.
