# D12: StepJEPA latent reasoning (intake-3946/3947) + TransLatent residual frame (intake-3950/3951)

Date 2026-12-12. Read depth FULL (paper HTML bodies, project page, README, repo src/tests/pyproject).

## Verdicts
| ID | Verdict | Relevance |
|---|---|---|
| 3946 StepJEPA paper | monitor | low |
| 3947 StepJEPA page | reference_only | low |
| 3950 TransLatent paper | reference_only | low |
| 3951 TransLatent repo | reference_only | low |

## StepJEPA: claim check
- Mechanism: one causal transformer plays encoder/predictor/decoder/readout roles; each logical step is pooled to K=2 latent vectors; JEPA loss (stop-grad target, SIGReg anti-collapse) + halting head (p_done>0.5); <1% extra params; LoRA on GPT-2 124M / Llama-3.2-1B-Instruct; 19-48M SMDM-AR from scratch. Requires step-segmented traces (own Limitations).
- 19M from-scratch ProntoQA: groks over 5 seeds, baselines at chance. CONFIRMED (synthetic deduction).
- "+25 pts over CoT at 1B": CONFIRMED but narrow. It is iGSM-Small 8-step (80.5 vs 55.5, 3 seeds, ±3.5). At 10-step the gap is +7.6 (39.3 vs 31.7). CoT wins Sym. Deduction 7-8 hop (99.9 vs 85.3) and 9-10 hop, ProsQA-Hard, and holds +15.3 on 1B multi-digit GSM8k. Authors attribute this to a K=2 working-memory bandwidth limit (K 1->4 gives 2.9x at 19M).
- "3.2x fewer forward passes": CONFIRMED at 124M GPT-2 GSM8k only (NFE 9.9 vs 31.3, 14x fewer tokens), CoT 3.1 pts more accurate; 2.9x/2.4x wall-clock at B=1/B=64 on A100-40GB fp32. Adaptive compute: NFE 6.6 (SVAMP) to 11.1 (GSM-Hard).
- Scale: trained up to 1B only; no 27B-468B evidence, no real reasoning benchmark beyond GSM8k-Aug.

### Relevance to thinking-budget research
Conceptually a learned per-problem budget (halting) with decodable latent steps. Not actionable for the deployed stack: needs retraining with segmented traces (own-harness RL stays blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO; Colab INF-89 only for off-host jobs), code unreleased, and no served-model result. Decode of latent steps is sequential KV-cached passes (same bandwidth-bound roofline as normal decode). Monitor for code release and any >=7B result. No task proposed.

## TransLatent: claim check
- 20 models/10 families/135M-72B, widths 576-8,192; one orthogonal map per model via generalized Procrustes (M maps vs M(M-1)); 6 core + 14 held-out attached. CONFIRMED.
- Pooling five sources into a receiver's mid-depth state recovers 93.5% of the next-token loss gap vs mean-state baseline (92.4% for loss-trained stitch); single-source 89.9%. CONFIRMED. This is loss-gap recovery, not task accuracy.
- Steering 97% of within-model (supervised), 120% unsupervised. CONFIRMED.
- Plato's Key (intake-3534, Dec 5 dive): the authors call it concurrent/most similar, reimplement it independently (0.418 swap vs 0.40 reported) and show web-document-fitted rotation matches fact-fitted; ridge variants beat rotation on a few pairs. iKey (Dec 9, D09): same orthogonal-frame family (ICA concept axes + Procrustes, unpaired); TransLatent adds a unified M-map frame, pooling, shared SAE. Complementary, no conflict.
- Serving relevance: low confirmed. Replaces mid-depth states with another model's forward pass; no gain for ggml/MI210/EPYC decode. Fitting is a d x d SVD (CPU-trivial).

## Hardware principles
Neither paper offers kernel/layout principles. MI210: rotation is a dense GEMM per token (MFMA-friendly, fp16/bf16 fine) but needs two models resident, so extra HBM traffic; no FP8 dependence. EPYC 9655: SVD fit and offline translation trivial in AVX-512; online use is bandwidth-bound. StepJEPA: K-slot latent steps are decode-like passes, bandwidth-bound on both.

## Local overlap
No latent-reasoning or residual-frame mechanism in llama.cpp (fdfabc802 / 3443d45ce) or ref-orch; no prior box dropped these.

## Surfaced sources / tasks
None worth adding; no tasks proposed.

Artifact audit: clean (TransLatent src/tests: no network/subprocess/eval/exec/obfuscation/injection; MIT; deps lower-bounded not pinned, optional `paper` extra includes openai; StepJEPA code unreleased, no artifact to audit).
