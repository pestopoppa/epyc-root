# Wave 3B: SpecForge DFlash2 head, fused losses, and the GTO repo

Lane head: `5c00afcea55ad5593770f39084647bcb210fd2de`. Sources: SpecForge @ `2dadea10`, plus the `hsj576/GTO` README @ main. All three were read in full. All 17 claim anchors pass `check_quote.py`.

## Summary
- **intake-3495 (dflash2.py)** · adopt_patterns · relevance high · credibility 4.
  - **Architecture:** DFlash2 is the DFlash backbone plus two additions:
    - an identity-initialised grouped dynamic depthwise conv around every attention and MLP sublayer;
    - a low-rank `CandidateSelector`: a vocab×rank predecessor/successor codebook plus a `Linear(hidden, rank)`. It adds a bilinear transition score to the target head's top-k unary logits.
  - **Init:** the successor codebook is zero-initialised, so a fresh selector is numerically identical to unary DFlash. This answers the wave2c "bit-identical" question.
  - **Overturned as a code fact:** "selector_rank 256 / selector_top_k 16" does not appear in the code. Both are required config ints with no defaults.
  - **NarrowSpec stays blocked:** unary logits are `target.lm_head(draft_hidden)`.
- **intake-3496 (fused_loss.py)** · adopt_patterns · relevance medium · credibility 4.
  - `teacher_l1 = Σ|p−q| = 2·TV = 2(1−α)`. That is the acceptance surrogate. It is exact under rejection sampling and only a proxy under greedy verification.
  - The CE/L1 coefficients are **not** in this file. Attribute them to the trainer.
  - Losses stream through online softmax and never build a `[T,V]` tensor. HIP halves `num_warps` (wave64). LK hybrid uses η=3.0.
- **intake-3497 (GTO README)** · worth_investigating · relevance medium · credibility 3.
  - Apache-2.0, EAGLE-based code. Five checkpoints, including Qwen3-8B.
  - Headline is 5.6× vs vanilla and 7% vs EAGLE-3, with no setting stated.
  - **No tree-scoring overhead figure.** The reward is training-only, so serving should cost the same as EAGLE-tree decoding (an inference, not stated). There is no DFlash/block-drafter support.

## Dual-HW applicability
| Principle | MI210 gfx90a | EPYC 9655 Zen 5 | ROI |
|---|---|---|---|
| Top-k bilinear lattice rescoring (DFlash2 selector) | K×K×r MACs per slot. That is about 65k at K=16, r=256, which are config values (unverified). Negligible next to the lm_head. About 150 MB of bf16 codebooks (derived estimate) fit HBM | Gathers only K rows, so it is latency-bound and the arithmetic is trivial on AVX-512 | High if our serving path currently skips the selector |
| Identity-init grouped dynamic conv | Shifted FMA that is bandwidth-trivial. The Triton path needs a power-of-two group size and ROCm Triton | Trivial | Comes with the checkpoint |
| Streaming online-softmax TV/LK losses | Training only. Wave64 `num_warps` fix present; the CE/L1 private kernel was not read | Eager reference builds `[B,T,V]` fp32, so use it only for validation | Medium (drafter training) |
| GTO tree reward | Zero serving cost. Training an 8B model fits 64 GiB | A 60+ token tree verify hurts a bandwidth-bound CPU | Medium. Needs an EAGLE-3 lane |

## Claim ledger
| Entry | Claim | Status |
|---|---|---|
| 3495 | 0 conv + selector architecture | CONFIRMED |
| 3495 | 1 identity-init conv | CONFIRMED |
| 3495 | 2 codebooks; zero successor ⇒ no-op at init | CONFIRMED |
| 3495 | 3 rank/top-k required config, values not in code | NOT-FOUND-IN-SOURCE (premise narrowed) |
| 3495 | 4 target lm_head + greedy path; SGLang K×K lattice | CONFIRMED |
| 3495 | 5 Triton fused-conv gating | CONFIRMED |
| 3496 | 0 CE + L1, TV = L1/2 | CONFIRMED |
| 3496 | 1 α = 1−d_TV acceptance surrogate | CONFIRMED (narrowed: proxy at T=0) |
| 3496 | 2 coefficients applied by caller | CONFIRMED (0.1/0.9 reattributed to trainer) |
| 3496 | 3 no `[T,V]` intermediate | CONFIRMED |
| 3496 | 4 HIP wave64 `num_warps` //2; ROCm claimed | CONFIRMED (code-asserted) |
| 3496 | 5 LK hybrid, η=3.0 | CONFIRMED |
| 3497 | 0 public Apache-2.0 implementation | CONFIRMED |
| 3497 | 1 5.6× / 7% | CONFIRMED (narrowed: setting unstated) |
| 3497 | 2 five checkpoints incl. Qwen3-8B | CONFIRMED |
| 3497 | 3 phase I optional | CONFIRMED |
| 3497 | 4 EAGLE base; no overhead figure | PARTIAL |

## Derived actionables
| ID | Action | Disposition |
|---|---|---|
| D4-W3B-3495-01 | Read the Qwen4 DFlash2 `dflash_config` (intake-3435). Check whether llama.cpp's DFlash2 path runs `CandidateSelector`/greedy_path or only takes unary top-1 | immediate |
| D4-W3B-3495-02 | Close NarrowSpec × DFlash2 width folding | knowledge_only |
| D4-W3B-3496-01 | Add a ROCm parity test of `fused_ce_l1_loss` vs `ce_l1_loss` to the MI210 SpecForge smoke | monitor |
| D4-W3B-3496-02 | Record that L1 = 2(1−α); measure argmax agreement for T=0 serving | knowledge_only |
| D4-W3B-3497-01 | If llama.cpp serves EAGLE-3, A/B GTO-qwen3-8B vs EAGLE-3 on MI210 | monitor |
| D4-W3B-3497-02 | GTO × DFlash2/DDTree is research-only; keep D4-W2C-3481-02 gated | knowledge_only |

## Dive-surfaced sources
| Source | Bears on | What it settles | Recommend |
|---|---|---|---|
| SGLang DFlash2DraftModel serving | 3495 | Greedy vs lattice decode rule; selector cost | ingest-and-dive |
| SpecForge `_fused_logits_loss_triton.py` @2dadea10 | 3496 | Whether the CE/L1 kernel is wave64-safe | ingest-and-dive |
| arXiv 2602.23881 (LK Losses) | 3496 | Measured gains of TV/LK over CE/KL | ingest-and-dive |
| HF `husj576/GTO-qwen3-8B` | 3497 | Draft format and whether it converts to GGUF | ingest-and-dive |

Artifact audit: clean
