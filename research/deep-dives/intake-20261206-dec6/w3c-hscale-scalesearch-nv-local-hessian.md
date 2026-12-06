# w3c-hscale-scalesearch-nv-local-hessian (H-Scale, ScaleSearch, NVIDIA Local-Hessian)

Lane: `/home/user/epyc-intake-dec06` @ 5d731fe. Sources on disk: `hscale` (arXiv 2608.28113v1, Qwen Team/Alibaba), `scalesearch` (arXiv 2605.12464v1, Together AI/Cornell et al., MLSys 2026), `nvlocalhessian` (live announcement page; entry URL is a dead PR-preview, 404), plus pinned code: `nvlocalhessian-code`, `nvlocalhessian-ggml`, `nvlocalhessian-changelog` (NVIDIA/Model-Optimizer @ d63def425b15f7f2a158617acf74a6b030bbc066) and `nvlocalhessian-llamaq` (llama.cpp ggml-quants.c @ 4f96610ea3b7). JSON: `out/hscale.json`, `out/scalesearch.json`, `out/nvlocalhessian.json`.

## 1. H-Scale (title confirmed; Qwen Team, Alibaba)
| Claim | Verdict | Evidence |
|---|---|---|
| Diagonal-Hessian-weighted search over 16 neighbouring E4M3 scales per 16-wide group, RTN codes | CONFIRMED | Eq. 5-13, Alg. 1 |
| "Most of the oracle gain" | CONFIRMED, narrowed | 32.5% vs oracle 40.8% layer-output error reduction (80%); unweighted search 12.6%. Oracle is a scale-only gradient fit, not a full-Hessian code+scale solver. One model (Qwen3-4B), one run |
| End-task gains | CONFIRMED, narrowed | +0.4 to +2.0 avg points on reasoning suites, weight-only W4; per-task noise 0.8-3 points; no PPL/KLD |
| Hessian vs identity weighting | PARTIAL | Table 5: identity search hurts 4over6/ArcQuant but beats baseline under GPTQ (64.39 vs 63.90; with H 64.50); baselines inconsistent across tables (4over6 +H 64.65 vs 64.53) |
| Cost | CONFIRMED | 4over6 0.2 -> 0.4 h, GPTQ 9.6 -> 9.9 h on one H200 |

Honest answer to "diagonal gives most of full-Hessian gain": the paper never compares against a full Hessian. Its only upper bound is a scale-only continuous oracle. So the figure that exists is "diagonal-weighted discrete scale search recovers about 80% of scale-only-oracle layer-output improvement on one 4B model", on a max-abs baseline. Its diagonal statistic is the same E[x^2]-type column energy that llama.cpp imatrix uses, and its unweighted control is the pre-imatrix behaviour.

## 2. ScaleSearch (Together AI)
| Claim | Verdict | Evidence |
|---|---|---|
| Unweighted MSE search over UE4M3 offsets [-2,+6] around max-abs scale | CONFIRMED | Alg. 1, Sec 4.1 |
| 27% NVFP4 MSE reduction | PARTIAL | Synthetic Gaussian simulation (text also says about 25%; the sentence "0.0990 to 0.0066" is self-inconsistent); MXFP4 8%, MXFP6 11%; shrinks with block size (Fig 7, qualitative) |
| Weight PTQ +15 points MATH-500 | PARTIAL | Qwen3-8B ScaleSearch 88.1 vs NVFP4 73.1 vs BF16 72.8: quantized beats BF16 by 15 points, unexplained; other tasks 0-8 points, std up to 5.5; no PPL |
| Wikitext-2 PPL | CONFIRMED, narrowed | Simulated FP4 attention-path (Q,K,V,P), not weights: -0.17 (Llama-8B), -0.06 (70B), -0.005 (Qwen3-8B) |
| Cost | CONFIRMED | 1.27x-1.74x of a GPU quantize kernel on a 2048x2048 Gaussian (0.0258 -> 0.0449 ms); no LLM end-to-end quantizer time |

Scale-only published gain is therefore a block-MSE number (about 25-27% for NVFP4 g=16), not an accuracy number. It is also exactly the "MSE scale" arm in NVIDIA's table below.

## 3. NVIDIA Model-Optimizer Local-Hessian
Entry URL is dead; page is dated Sept 9, 2026. What it computes: per NVFP4 block (16 weights) a 16x16 local Hessian X_b X_b^T, block-diagonal approximation, 126-candidate FP8 sweep, RTN codes, Triton kernel; layerwise calibration (fake-quantized predecessors), batch size 1; published recipe 512 x 2048 tokens (Nemotron post-training v3). Not diagonal-only, not full.

| Claim | Verdict | Evidence |
|---|---|---|
| Qwen3.5-9B W4A4 NVFP4: avg drop 5.10 (max) -> 3.87 (MSE) -> 3.10 (LH); PPL 10.08 -> 9.98 -> 9.90 (BF16 9.20) | CONFIRMED, narrowed | single run, no CI; GSM8K 76.72 -> 80.89 drives most of avg drop; PPL margin LH over MSE is 0.08 of 0.88 gap |
| +GPTQ 2.94 vs 3.10 | CONFIRMED | Table 2; worse on Qwen3.8-27B so shipped LH-only |
| GGML support | CONFIRMED (new) | ggml/local_hessian.py: IQ1_S/IQ1_M/IQ2_XXS/IQ2_XS/IQ2_S only (registry also has Q8_0, which has no choices); full 256-column block Hessian per super-block, ridge 0.3 x mean diag (undamped picks overfit), 2 refinement sweeps over groups; changelog: helps most at IQ2_XXS/IQ2_XS, "matches or beats llama.cpp's own imatrix quantizer in most" tests (KL; no numbers read) |

Stock llama.cpp Q4_K (read at 4f96610ea3b7): per 32-wide sub-block, weights qw*sqrt(sigma2+x^2) into make_qkx3_quants (37 steps of weighted least squares for scale and min); then make_qp_quants quantizes the eight scales and eight mins to 6 bits (weighted by sub-block weight sums) and codes are re-rounded nearest-int to the quantized scales. So the diagonal-weighted search the papers advocate is already there. The only slack visible in the code: (a) the 6-bit rounding of sc/m and fp16 d/dmin is selected by a heuristic weighted fit, not by exact output error, and codes are not revisited afterwards; (b) off-diagonal (within 32 or 256 columns) correlations are ignored.

## Performance principles and hardware (MI210 / Zen 5)
| Principle | MI210 | Zen 5 | Port cost |
|---|---|---|---|
| Score discrete scale choices by layer-output error with a local Hessian | works (PyTorch path; Triton kernel on gfx90a untested) | works (per-super-block 256x256 or per-sub-block 32x32, row-independent) | C++/numpy reimplementation, a few hundred lines, no model changes |
| Damp the Hessian (0.3 x mean diag) against calibration overfit | works | works | trivial |
| Exact-error acceptance of scale moves (verifier) | works | works | needs X capture on host |
| NVFP4 E4M3 scale-grid walk | no FP4 hardware, no format in GGUF | same | irrelevant for Q4_K (6-bit integer scales); solver math ports |
Output stays a standard Q4_K/IQ4_XS block, decodable by existing MI210 and CPU kernels, bytes identical by construction.

## Operator-facing answers
1. Does diagonal capture most of the full-Hessian gain? Not established anywhere in these three sources. H-Scale: about 80% of a scale-only oracle at layer level (one model). NVIDIA: block-local 16x16 beats unweighted MSE by 0.08 PPL (W4A4, one run); NVIDIA's own GGML work needed the full 256 block Hessian plus damping to beat imatrix, only at 2-bit. Headroom for Q4_K/IQ4_XS over make_qkx3_quants-style weighted search: the papers predict none directly; NVIDIA's "helps most at IQ2" implies it shrinks toward 4 bits (inference). Lane evidence on the noise floor: switching the imatrix corpus moved Q4_K/IQ4_XS masked KLD by -8.7% to +3.0% with z<2 (NARIQ-IMX-1, handoffs/active/quantization-and-low-bit.md:L264 @ 5d731fe), so a scale refit effect under a few percent KLD is not detectable at that sample size. Cheapest test: held-out exact layer-output error of stock vs refit on one tensor, no KLD run (below).
2. NVIDIA implementation: above. Accuracy deltas: above (W4A4 NVFP4, Qwen3.5-9B; GGML KL tables not read).
3. ScaleSearch: about 25-27% block MSE (synthetic NVFP4), 1.27-1.74x quantizer time; end-task numbers unreliable (quantized above BF16).
Verdict on the Q4_K scale-refit probe: SHRINK. Drop the end-to-end build; keep one CPU one-tensor layer-error test with a stop rule.
Single best arm design (CPU only, one tensor): arms A0 stock imatrix Q4_K (control), A1 imatrix-weighted exact-error re-fit of sc/m/d/dmin (isolates slack in make_qp_quants), A2 damped 256x256 block-Hessian re-fit. Same bytes. Metric: held-out ||X dW^T||_F^2 on a disjoint calibration split (never the fitting split). Kill rule: A2 under 3% relative improvement over A0 on held-out X, or A2 gain collapses held-out vs in-sample. Only if it survives, spend a KLD run via GGUF-RECIPE-SCORER.

## Ledger
1. nvlocalhessian: Q4_K one-tensor scale-refit layer-error test, task, owner `handoffs/active/quantization-and-low-bit.md#GGUF-RECIPE-SEARCH` (L297-L300 @ 5d731fe); needs host run (activation capture, fork quantizer for A0).
2. hscale: reporting template only, knowledge-only.
3. scalesearch: none (not applicable).

## Dive-surfaced sources
- https://nvidia.github.io/Model-Optimizer/announcements/20260909-local-hessian.html : live URL of the entry; decline (already read; fix entry URL).
No other sources surfaced. The ModelOpt GGML IQ local-Hessian tests/docs (repo files, already cloned at d63def425b15) are worth reading on the host if the probe passes; they are part of the same entry.

## Adversarial pass
Two searches (H-Scale replication/critique; llama.cpp Q4_K Hessian requantize). No independent replication or critique of H-Scale, ScaleSearch or Local-Hessian; hits were other PR-preview copies of the NVIDIA page (same content, restatement) and generic imatrix docs. Provisional. Credibility: H-Scale 2 (recent +1, major lab +1, not peer reviewed); ScaleSearch 3 (MLSys 2026 +2, recent +1; major-lab 0; unexplained BF16-exceeding number noted separately, not scored); NVIDIA blog null.

SOURCE-QUARANTINE: no excerpt longer than a sentence quoted (nvlocalhessian sha256 5e58e02a8d18; hscale 6d429786886b; scalesearch 536e1c2899d5).

Artifact audit: clean
