# d10 — CoVeR layer pruning (intake-3942) + OPQSpec drafter quantization (intake-3948)

Read depth FULL on both (main body + the appendix passages cited). Sources: `fetched/intake-3942.txt`, `fetched/intake-3948.txt`. The OPQSpec repo (`github.com/whucs21Mzy/OPQSpec`) was not cloned, so code is not inspected.

## 1. CoVeR (intake-3942) — verdict: reject the Colab pilot, reference only

**Mechanism.** Four metrics (cosine, Taylor, iterative PPL, magnitude ratio) become rank percentiles. The most reliable metric is the "primary". The others are combined through a Clayton copula (θ from Kendall τ) into a veto signal: `s = p* + (1-w_pri)(c_veto - p*)`. Each pruned layer group gets a non-linear low-rank residual `ΔX ≈ (α/r)·σ(X A)B`, with `B=0` at init and total rank R=512 allocated by group difficulty. Training is KL + cosine against the teacher on 5,000×2,048 WikiText-2 tokens.

**Numbers (Table 2, Qwen3-8B).**

| Pruning | Avg accuracy | Trainable params |
|---|---|---|
| Dense | 68.00 | — |
| 20% (7/36 layers) | 63.78 (−4.22 pp) | 5M |
| 40% (14/36 layers) | 55.02 | 4M |
| 60% (22/36 layers) | 42.43 | 5M |

- CoVeR is best in 7 of 9 settings by the authors' own count.
- At 20% on Qwen3-8B, CoVeR (63.78) leads Linear Patch (61.72) by 2.06 pp and Shortened LLaMA (61.34) by 2.44 pp. On LLaMA2-7B at 20% it is slightly behind Linear Patch (60.42 vs 60.64).
- Post-prune, a plain magnitude ratio beats CoVeR on Qwen3-8B at 40% (46.53 vs 45.48) and 60% (39.79 vs 39.33). The copula's benefit shows up only after recovery ("recoverability" claim, Appendix C.6 cross-ablation).
- The paper reports no GPU-hours. The "~1–2 G4-h" figure is our estimate: ~10M tokens through an 8B teacher plus student is plausible, but it is not paper-stated.
- The authors write: "more suitable for offline model compression".

**Why a Colab pilot is not worth it. Kill criteria, stated honestly.**

(a) *Runtime blocker.* llama.cpp has no graph node for "replace a layer group with a non-linear low-rank residual". Qwen3.8 and Qwen4 are MoE and hybrid linear/full-attention stacks. Deleting contiguous blocks also breaks the recurrent-state and KV layer maps. The DF2-TARGET-KV-CONTRACT audit already found three ABI bugs on that boundary. A pilot can only produce a PyTorch checkpoint we cannot serve. So there is zero deployable output until a runtime row exists, and no such row is justified (see (b)).

(b) *Baseline gap.* Our default weights are Q4_K_M, IQ4_XS and Q8_0.
- Q4_K_M and IQ4_XS are roughly 3.5–4.5× smaller than BF16 and are gated on KLD/EAR. For example, Q8_0 KV gives EAR 97.6% and the target-precision control (Q8_0 vs Q4_K_M DFlash2) found `NO_PRECISION_EFFECT`.
- Layer pruning at 20% buys at best ~1.25× on decode (the BW-bound ceiling: Zen 5 539 GB/s, MI210 ~1.6 TB/s) and costs 4.22 pp of average accuracy. HellaSwag drops 74.92→66.48 and PIQA 77.69→71.76.
- Quantization gets a larger byte cut for much less loss. The only unexplored axis is prune+quant composition. Its loss would compound on a model we have not tested (MoE, hybrid) and fails the "no regress against the champion" posture.

(c) *Model mismatch.* Evidence is dense 7–13B (LLaMA2, Qwen3-8B) with 8 easy lm-eval tasks, WikiText-2 calibration only, and no long-context or agentic evaluation. Our serving tasks are agentic and long-context.

**Pre-registered kill for any future pilot.** Only reopen if all of these hold:
1. A llama.cpp row for a "residual-adapter layer-group replacement" op exists.
2. A target is a dense-attention model.
3. The pilot hits ≥ 1.2× decode at ≤ 1 pp loss on our KLD/EAR panel against the quantized baseline.

Under those rules, an 8B pilot (~1–2 G4-h) would stop at the first look if the recovered model is > 2 pp below the Q4_K_M baseline on the same panel.

**Hardware principles.** CoVeR has no kernel-level content. The only hardware-relevant fact is `R_a`, "round the rank to a hardware-friendly multiple". That helps MFMA tiles (MI210, 16×16×16 wave64) and AVX-512 (16 lanes), but the module would be a separate dense GEMM pair (d×r, r×d). At r ≈ 512/N it is tiny, and decode is launch- or BW-bound, so there is no hardware lever worth building.

Related negative evidence from OPQSpec Appendix E: SLEB depth pruning of a *draft* gave +1.12× draft speed but −12.9% E2E, because acceptance fell.

## 2. OPQSpec (intake-3948) — verdict: investigate (no-training, GGUF-only), monitor pre-verification

**Mechanism.**
1. Score each attention/MLP sublayer's quantization candidate against the FP draft on WikiText-2: activation-weighted MSE (α=1.5), feature-softmax KL (τ=10) and cosine, weighted 0.6/0.1/0.3.
2. Allocate bit-mixtures under a bpw budget (exponent p∈[1.5,3.5], simulated annealing) with GPTQ-style reconstruction (EXL2/EXL3 engine).
3. Optional post-quantization distillation (PQD) of scales.
4. Pre-verification: verify the first M = ⌊E[L]⌋ proposals (clamped to [1, γ−1]) while the draft continues the suffix. Cancel on rejection and reset both KV caches.

**What the evidence supports.**
- Same-engine, equal-bit gains are modest. At 4 bpw, MAT goes 3.01→3.16 and E2E 2.67×→2.87×. At 3 bpw, E2E goes 2.70×→2.89×.
- A narrow bit window matters. CodeLlama 7B→13B gets 0.54× at 2.5 bpw and 2.73× at 3 bpw.
- Pre-verification gain with fixed weights is +17.7%, but on a pipeline-split 70B target (8×3090) with a dedicated draft GPU.
- On our own model family (EAGLE-4 for Qwen3.8-27B), the quant-attributable gain is small. Conditional MAT is 3.099→3.123, and throughput is +1.7% against the original draft with Ring enabled. The headline +11.4% mostly reflects the NCCL→Ring setting.

**Direct comparison against our INF-50 lane.**

| Our lane (`speculative-decoding.md`) | OPQSpec relevance |
|---|---|
| DFlash2 drafters already shipped as Q4_K_M and Q8_0 (Checkpoint #8): d1k Q4 30.01 vs Q8 34.08 t/s (smoke), d26k 17.93 vs 17.88 | A real acceptance/bytes tradeoff at short context and none at 26k. This is the headroom a mixed drafter could capture. |
| Target precision (BF16/Q8_0/Q4_K_M) has `NO_PRECISION_EFFECT` on DFlash2 acceptance | Target quantization is not the lever. Drafter quantization is separate and still open. |
| MTP draft step is 675.4 MB with Q6_K `output.weight` at 521.47 MB (NARIQ-BANDHEAD-1) | The head dominates the step. Banded head and 32k sub-head work (DRAFT-HEAD-SVD-WIRE, MTP-DRAFTVOCAB) is the same mixed-precision-the-expensive-part idea. OPQSpec adds a scoring method for the sublayers. |
| Drafter SVD/vocab-head variants, AsymSpec window, 2-bit head screen | Mostly closed negatives or opt-ins. |

**Applies without training?**
- *Mixed-precision drafter GGUF: yes.* `llama-quantize --tensor-type-file` exists at `fdfabc802` (`tools/quantize/quantize.cpp:124,150`). Sensitivity can be ranked by per-tensor KLD of the drafter's output distribution against its own Q8_0, plus the imatrix. Then assign Q8_0 to outlier sublayers (output/embd, early/late blocks, attn_q/o) and Q4_K or IQ4_XS to the bulk. No PQD and no EXL2 are needed. This is the proposed task `DRAFTER-MIXED-QUANT-TENSORTYPE-AB-1`.
- *Pre-verification: not directly.* It needs genuinely concurrent draft and verify.
  - Zen 5: draft and target both draw on the same 539 GB/s of DDR5, so there is no idle resource to overlap. Expect ~0.
  - MI210: only if the drafter runs on a different device or stream than the target. Our dual-MI210 target (DS41F 468B) already uses both devices, so there may be no idle GPU. This overlaps monitor M1 (PaPaSpec). A grep of `common/speculative.cpp` and `tools/server` at `fdfabc802` found no PEARL-style async drafter. The `zos2_pre_verify` struct at `server-context.cpp:1677` is a different mechanism, not examined. Proposed `SPEC-PV-WINDOW-DUALMI210-AUDIT-1` is audit-only first.

**Hardware principles (both devices).**

| Principle | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4) | Zen 5 EPYC 9655 (AVX-512, 539 GB/s, 1 MiB L2, 32 MiB L3/CCD) |
|---|---|---|
| Lower-bit drafter ⇒ proportional step speedup (paper eq. 3: ideal η = 16·ΣN/ΣNb) | Weak. Drafter step is small and launch/latency-bound (HIP-graph territory), so fewer bits give little. Dequant is on VALU/MFMA INT8 paths, which are fine. | Strong. Drafter step is BW-bound, so bytes ≈ time. Q8_0→Q4_K cuts bytes ~1.9×, but only partially L3-resident (L3 is per-CCD, not unified). |
| Acceptance-calibrated precision per sublayer (outliers kept high) | Available as per-tensor GGUF types. HIP MMQ/dequant kernels exist for Q8_0/Q4_K/IQ4_XS. | Same. AVX-512 VNNI Q8_0 and Q4_K kernels exist. Mixed types cost no kernel work, only per-tensor dispatch. |
| Marlin-style packed kernels (paper Fig. 4) | No. Marlin is NVIDIA mma; no equivalent claim for gfx90a, so paper draft-speed numbers do not transfer. | n/a. |
| Pre-verification overlap | Needs a second idle device/stream (see above). | No idle bandwidth. |
| 3-bit/2.5-bit cliff | We have no sub-4-bit drafter formats we trust on these devices. Stay at Q4_K/IQ4_XS and Q8_0. | Same. |

**Caveats.**
- Their baselines are EXL2/AWQ/GPTQ on 3090/A800, not llama.cpp k-quants, which already carry per-block scales and an imatrix.
- Draft/target pairs are 7B drafts of 13B–70B targets. Our drafters are tiny heads or small blocks, where quantization of "bulk layers" is a smaller share than the head.
- PQD is training, so it is out of scope for the S1/S2 hold. Calibration also uses WikiText-2 rather than agentic traces.
- The paper reports mean accepted tokens, but our gate is acceptance, tok/s and exact greedy SHA on production prompts.

## 3. Proposed tasks
- `DRAFTER-MIXED-QUANT-TENSORTYPE-AB-1` (epyc-inference-research, S2, no training). Gate: ≥ +3% over the best uniform arm at d1k with acceptance within 1 pp of Q8_0 and exact SHA. Futility look at block 2 of 4.
- `SPEC-PV-WINDOW-DUALMI210-AUDIT-1` (epyc-llama, S1, audit-only). Drop unless a separate-device draft is feasible and the projected gain is > 10%.
- Nothing for Colab. INF-89 hours are not spent on CoVeR.

Artifact audit: clean (text-only arXiv HTML extracts, CC BY 4.0, no install scripts or embedded instructions; OPQSpec GitHub repo not fetched so unaudited).
