# d09-quantforge-chalice (operator item 13, QuantForge and CHALICE parts)

Lane: `/home/user/epyc-intake-dec06` @ 5d731fe. Sources: `ax-2609.34680` (arXiv v3, HTML) and `ax-2612.04850` (arXiv v1, HTML). Read depth: CHALICE full; QuantForge main text, tables, App. B.1-B.4, D.1-D.3, D.6, E.1, E.7 read; App. A, B.5, C, D.4-D.5, E.2-E.6, E.8 skimmed only.

## 1. QuantForge (intake-3589)

### Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| Search space is multi-stage strict-MXFP4 W4A4 PTQ programs (entire quantizer script editable) | CONFIRMED | App. B.1: seed is GPTQ or RTN with no transform, activation rule or recovery; "no algorithm code was written by hand" (B.3) |
| Paired BF16 twin + local counterfactual controls | CONFIRMED | Sec 3.2 Eq. 4-5; controls: freeze W or A at BF16, toggle 4-bit grid, swap stale/fresh activations, random legal edit; measured as shift in local output error L_real on a small calibration batch; controls chosen by min-cost discriminating set; predictions frozen before running (App. B.2) |
| Residual re-measured after each stage | CONFIRMED | Eq. 3 and Alg. 1: after installing D*T, rerun calibration; after attention fit, collect fresh (g,u) before SwiGLU fit |
| HiRes lowest C4 PPL on 7/7 | PARTIAL | True (Tables 13-19) but margins 0.011 (3B), 0.015 (4B), 0.074 (32B, 13.045 vs 13.119; BF16 12.689); WT2 5/7 |
| "-41% on Qwen3-32B vs WUSH" | PARTIAL | It is MeanDamage 0.0133 vs 0.0224 (Table 22). Fit-7 is 0.0274 vs 0.0365 (-25%, Table 19). Not a PPL figure |
| 6/8 vs 3/8 | CONFIRMED, narrowed | Against ReflectMem (also 3/8; TextMem 3/8, Score-only 1/8), RTN-seeded, 240 evaluator calls, held-out Llama-3.1-8B WT2 PPL <= 8.00 (BF16 6.24), search sees Qwen3-4B WT2 only; medians 7.80 / 8.09 / 9.20 / 10.03 (Tables 47, 49) |
| Search cost | CONFIRMED | 240 calls = 141 candidates + 69 controls + 30 probes (E.1); est. A100 search 73.0 h vs 109.8 h (-35.7%) from a timing model, not logs (E.7); production run 56 rounds, 174 recorded calls (B.4), GPU-hours and LLM spend not reported (NOT-FOUND-IN-SOURCE) |

### What HiRes does (Sec 4, App. C)
Stage I: Block32 transform T = H32 * G * Pi_ref (WUSH-style two-sided whitened reference chart with condition cap 8, plus a K correction from one anchor encoding pass's error cross-moments, gated for stability) and a re-encoded diagonal balance D=2^s accepted only if loss J under the active quantizer does not worsen. Stage II: fresh calibration in transformed coordinates, GPTQ, then a one-code activation refinement (at most one E2M1 code per 32-block changed, via G_Q = W^T W and K_Q = W^T(W - W_hat); about 2% of A4 elements changed). Stage III: ~20 FP32 scalars per layer outside the GEMMs: per-KV-head affine (a,b) fit after A4 encoding, then 3 SwiGLU scalars fit on remeasured post-attention gate/up outputs. Stage ablation Table 3 (Qwen3-8B Fit-3): RTN .202 -> .078 -> .065 -> .033.

### Performance principles and hardware assessment
| Principle | MI210 | Zen 5 | Note |
|---|---|---|---|
| Paired reference + per-stage residual re-measurement (orchestration) | works | works | Python/eval-hook level; cost is two forward passes |
| Local counterfactual controls (freeze W vs A, grid toggle) | partial: weight-only GGUF has no E_X, so only weight/stale-cache/random-edit controls remain | same | W4-A4 cross-cancellation and one-code A4 rule are void without activation quantization (llama.cpp CPU path does quantize activations to Q8 in dot products; my inference, effect untested) |
| HiRes Stage I Hadamard/whitening transform | works with change (fold into weights; online activation side needs kernel work) | same | the lane already tracks rotations under QUANT-ROT-1 (`handoffs/active/quantization-and-low-bit.md:L173-L175` @ 5d731fe) |
| Stage III off-GEMM affine/SwiGLU scalars | blocked for GGUF as-is: SiLU gate shift is not foldable; per-head V scale foldable; needs graph change | same | port cost: fork graph edit, unmeasured |
| MXFP4 E2M1/E8M0 format | blocked: no FP4 hardware, no format in GGUF | same | paper times only decoded-BF16 simulation on A100 |

### Operator's "Specifically" (QuantForge part)
A paired full-precision twin with per-stage re-measurement is a diagnostic discipline for searching over quantizer programs, not a ready-made GGUF recipe-search signal. The paper's own evidence is LLM program search, 4-8 seeds, one proposer family in the headline. For recipe search (finite per-tensor type choice) the usable part is a cheap local proxy; smallest probe in the ledger. W4A4-only assumptions that do not apply: activation error and cross-cancellation, E8M0 power-of-two scales, the A4 one-code rule, Block32 online transforms, +1.87-2.61% storage and +4% simulated latency, E2M1 grid.

### Ledger
1. GGUF-RECIPE-SEARCH: per-layer output-error proxy vs scorer KLD on first 20 candidates (Spearman >= 0.8), needs host run. Disposition: task. Lane grounding: REFTRACES (open, L287), SCORER (done, L293), SEARCH (open, L297-L300), all @ 5d731fe; no duplicate of a local twin proxy found.
2. Knowledge-only: scalar-PPL-only controls lost 4/4 vs targeted controls.

### Dive-surfaced sources
QDA closed-loop LLM quantization design (https://arxiv.org/pdf/2611.23388): ingest-and-dive. TAP (https://arxiv.org/pdf/2512.07419): ingest-and-dive. Both seen only as search results.

### Adversarial pass
Four searches: no independent reproduction or critique found; hits were restatement pages (deeplearn.org, roboticscenter.ai), not corroboration. Provisional. Credibility 1 (not peer reviewed 0, recent +1, university 0, no corroboration).

SOURCE-QUARANTINE (url https://arxiv.org/abs/2609.34680v3, retrieved 2026-12-06T10:04:43Z, sha256 7d38765b06f8): none quoted beyond one sentence.

## 2. CHALICE (intake-3590)

### Claim table
| Claim | Verdict | Evidence |
|---|---|---|
| Frozen quadratic layer-output objective | CONFIRMED | Eq. 1-2: F = ||W_hat X_c - Y_ref||^2 via H_raw = X_c X_c^T (full, 64 MiB at n=4096), R_raw, c_ref; WikiText-2 train, T in {1024,2048,4096}; symmetric uses FP input, asymmetric uses quantized-predecessor input; MoE uses per-expert statistics. Weights only |
| Jointly optimizes codes, stored scales, global multiplier | CONFIRMED, narrowed | Global multiplier exists only for NVFP4 (FP32 per tensor); solved per candidate by Corollary 1 (compare the two legal FP32 values bracketing N/D, bracket in alpha not 1/alpha). MXFP4 optimizes codes + E8M0 scales |
| "Hardware-legal" | CONFIRMED | Every proposal is legalized onto E2M1 / E8M0 / E4M3 / admissible multiplier sets before scoring; proposals from GPTQ/SOAR are only candidates |
| Exact incremental verifier | CONFIRMED | dF = 2<d,v_i> + d H_SS d^T, O(|S|^2); v_i = w_hat_i H - r_i updated by d H on accept; equals direct recomputation in exact arithmetic; accept uses recomputed Phi (float drift); single-code optimum q* = Pi(q - v/(sigma H_jj)) (Eq. 8); epsilon-local optimality on declared neighborhood, Theorem 1 bounds dropped coupling edges |
| 8 of 10 blocks within 0.09 PPL | CONFIRMED | Misses: Llama-3.1-70B NV 4.487 vs SOAR 4.358, MX 5.376 vs SOAR 5.128 |
| +2.6 AIME25 | PARTIAL | Qwen3.5-9B NVFP4: 61.35 vs RTN 58.80 (+2.55); vs GPTQ 57.40; BF16 73.80. AIME avg@64. Best Avg in 4 blocks; both MoE blocks trail |
| Ablation 9.28 -> 8.81 | CONFIRMED, flagged | Table 4 (9.283 -> 8.805; loss 3.82 -> 3.13). GMP rung alone worsens PPL 9.159 -> 9.387. Table 4 baselines (RTN 9.283, GPTQ 9.114) differ from Table 1 for the same block (8.40, 8.30): unreconciled |
| Runtime cost | CONFIRMED | 3.2-5.3x GPTQ per layer on one H20; 9B 233 vs 43.8 s/layer (2.07 vs 0.39 GPU-h); 125B 77.3 vs 22.7 GPU-h; 3 sweeps production (235 s/layer; 8 sweeps 756 s with layer loss 7.03% but PPL unchanged within 0.05) |

Limits stated or visible: no FP4 hardware used; guarantee is epsilon-local on the declared neighborhood, not global; routed-expert statistics under-determined (ICC 0.65-0.70, gate Hessians below full rank in 99% of cells at 2048 tokens); "PPL is decided within 0.1"; accuracy band +-0.9 points; no code released that I found.

### Principles and hardware assessment
| Principle | MI210 | Zen 5 |
|---|---|---|
| Full-Hessian layer-output objective instead of per-region or diagonal | works (BF16 forward capture on GPU, solve on either) | works (dense fp32, AVX-512) |
| Exact incremental ΔF verifier with maintained half-gradient | works; batched GEMV per row | works; row-independent when global field is per super-block; v update reads B x n floats of H (about 0.5 MB for B=32, n=4096), memory-bound |
| Closed-form per-candidate global multiplier | NVFP4-specific | analog: Q4_K has fp16 d and dmin per 256-super-block, a 2-parameter least squares per super-block, row-local |
| Coupled sweep over scales and codes with legality guard | works | works |
| NVFP4/MXFP4 alphabets | no hardware either side; irrelevant to solver | same |

### Operator's "Specifically" (CHALICE part): Q4_K / IQ4 applicability
Format check (my knowledge of ggml, not from the sources; confirm in the fork): Q4_K super-block of 256 = 8 sub-blocks of 32, fp16 d and dmin, 6-bit sc and m packed into 12 bytes, 4-bit codes, w = d*sc*q - dmin*m. IQ4_XS: 256, 8 sub-blocks, 6-bit scale per sub-block (split low/high), fp16 d, 4-bit index into the fixed non-uniform kvalues_iq4nl grid, no mins. Both are linear in (codes, scales) for the objective, so Eq. 7 verifier applies unchanged; the legal alphabet is sc, m in 0..63, d, dmin in fp16, codes 0..15 (or the 16 kvalues), and the file stays byte-identical in size and decode path. Drop-in re-quantizer: yes, bytes and kernels unchanged, so equal-bytes comparison is automatic. Differences from the paper: affine (mins) means two global-like parameters per super-block; the super-block fp16 d is row-local so no tensor-wide coupling (simpler than NVFP4); needs the full per-input H rather than llama.cpp's diagonal imatrix (new capture needed; q/k/v share one H, gate/up share one H, so 4 distinct H per layer).

CPU prototype estimate (mine, derived from App. C complexity, not measured): one 4096x4096 tensor, T=4096: forming H costs n^2 T = 6.9e10 MAC; initial v = W H costs m n^2 = 6.9e10 MAC; scoring per sweep about 2e9 MAC; accepted-move updates B n = 1.3e5 MAC each, perhaps 5e5 moves over 3 sweeps = 7e10 MAC. Total roughly 3e11 MAC, a few seconds to a minute on 96 Zen 5 cores if parallelized by row in C++; a numpy-only first cut is plausibly 10-100x slower (minutes to an hour per tensor). A 4096-wide dense layer has about 200M weights; the paper's own GPU rate (233 s per 9B-model layer on H20) is the only measured anchor and is not transferable to CPU. A MoE per-expert H is under-determined for cold experts (paper's own warning). Expected benefit: paper-scale end-to-end gains are small; gate with the lane's existing KLD protocol.

### Ledger
1. CPU Q4_K re-quantizer probe (task), owner `handoffs/active/quantization-and-low-bit.md#GGUF-RECIPE-SEARCH`, after SEARCH picks recipe; needs host run. Lane check: no existing item for full-Hessian requantization (grep GPTQ/hessian in the lane returns none related; imatrix items NARIQ-IMX-1/Q38FN L258-L269 are diagonal imatrix source comparisons).
2. Monitor SOAR 2605.12245, ScaleSweep 2606.07618, SoScale 2611.16426, OSFP4 2610.08231.

### Dive-surfaced sources
SoScale (https://arxiv.org/pdf/2611.16426) and SOAR (https://arxiv.org/pdf/2605.12245): ingest-and-dive; seen in search results only.

### Adversarial pass
Searches for the CHALICE name returned nothing; related FP4 scale-search papers only. No replication. Credibility 2 (recent +1, major lab +1).

SOURCE-QUARANTINE (url https://arxiv.org/abs/2612.04850v1, retrieved 2026-12-06T10:04:46Z, sha256 803860dd2989): no long excerpts.

Artifact audit: clean
