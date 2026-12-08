# Wave 2 (w2c): CPTC decode cost, sliding-window attention training, abliteration deception

- Intake IDs: intake-3743 (expanded from intake-3687), intake-3744 (from intake-3714), intake-3745 (from intake-3703)
- Sources: https://arxiv.org/abs/2611.22019v1 · https://arxiv.org/abs/2502.18845v2 · https://arxiv.org/abs/2608.17202v3
- lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5 · date: 2026-12-08

## Framing questions
1. What decision could change? Whether the D04 decline of a CPTC decode kernel on MI210 (A-D04-2) still stands, and whether D07 validation must score correctness apart from refusal.
2. What transfers to MI210 / Zen 5? Decode ALU operations per value against the memory roof; a fixed window as a bounded KV ring.
3. What could overturn the headline? A measured gfx90a kernel at or above INT4 speed; SWAT's gain coming from one anomalous column; Fool's Gold failing outside its judge and attack scope.

## Verification

Read depth: 3743 PDF pp. 5-6, 12-14, 34-38 (PyMuPDF text; quotes checked by hand). 3744 §2-7 (part of §3.1 skipped). 3745 abstract to §IV-D, §V-B-D, §VI-A, §VII-A, §VII-F, §VII-J, part of §IX. All three are PARTIAL.

### intake-3743 CPTC
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Decoder is two 16-bit multiplies, shifts, add, 64-byte table | CONFIRMED | Alg. 1, §3.1: Q=6, 127 entries mirrored into 64 bytes |
| CPU decode runs at INT4 pace at 4 bits | PARTIAL | Table 5/25: 13.6 vs 13.3 ms on 64-core Zen 4, batch 1, weight stream, Q=5 INT8 table. The Q=6 folded format takes 14.1 ms (0.94x) |
| GPUs run it as fast as INT4 | OVERTURNED if read generally (the paper does not claim it) | Table 23: L40S 0.98x; H100 0.62x two-multiply, 0.79x state table. §6: ALU-bound where bandwidth is plentiful |
| Native-format throughput | PARTIAL | §5.1: Trainium 4 hardware decode unit only |
| Lowest KL at every bit width vs QTIP codebooks | NOT checked | Abstract; quality tables were not read. §6 limits evidence to Llama 3.1 8B/70B and one preliminary Qwen3.8-27B run |

### intake-3744 SWAT
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Sigmoid + balanced ALiBi + RoPE, trained from scratch with a window | CONFIRMED | §3.2, Eq. 5 |
| SOTA on average over eight benchmarks | PARTIAL | Table 1: 51.85 vs Titans 51.56 at 760M. The winner is SWAT(-), one-sided slopes; balanced SWAT(-+) scores 51.01, below Titans. Wiki ppl 23.41 vs 20.04 |
| Window training holds up at longer evaluation lengths | CONFIRMED in scope | Table 2, 80k steps. At 4,096 on PG-19, Vanilla C (4.4366) still beats Sliding B (4.5107) |
| Sigmoid sliding is far better than softmax sliding | PARTIAL, weak | Table 3 No.3 vs No.8 averages 4.92 vs 2.51, but OpenOrca is 6.97 vs 0.17. OpenWebText is slightly worse (3.0140 vs 3.0486); PG-19 is better (4.7839 vs 4.3103). The OpenOrca scale is unexplained |
| Linear cost | CONFIRMED (analytic) | §3.3, N·ω; no wall-clock measurement in the sections read. §7: reach bounded by window x depth |

### intake-3745 Fool's Gold
| Claim | Verdict | Locator and evidence |
|---|---|---|
| Behaviour stays dormant until ablation | CONFIRMED (harmless-marker control) | §IV-D: 0.55% clean vs 99.98% attacked |
| 7 of 8 models pass; 51-90% judged fatal flaws after attack | CONFIRMED as reported, judge-dependent | §VI-A, Table I. §IX(3): expert recalibration roughly halves the attributable gain |
| Resists extraction | PARTIAL | Consensus rebuilds 8.3% (Qwen3-14B) but 0.625 of prompts on Qwen3.5-27B. A public clean twin voids the defence (§III) |
| Survives fine-tuning | PARTIAL | §VII-F: fatal 0.834→0.424 after 3,000 benign steps and still falling; true-element share stays flat |
| Behaviour under quantization | NOT-FOUND-IN-SOURCE | No "quantiz" or "GGUF" string in the fetched text |

## Hardware and local grounding

**CPTC on MI210 (my inference, not measured).**
- LDS is not the blocker for the computed decoder. The table is 64 bytes (63 FP16 entries is 126 bytes), far under 64 KB. The 128 KiB figure belongs to the H100 state-table variant. That variant would not fit gfx90a as laid out.
- This narrows the stated reason in A-D04-2 ("table layout exceeds LDS"). It does not apply to two-multiply CPTC.
- ALU is the blocker. At about 104 CU x 64 lanes x 1.7 GHz = 11.3e12 lane-ops/s and 1.6 TB/s peak HBM (3.2e12 4-bit values/s), the budget is about 3.5 ops per value. The paper's arithmetic variants use 4.5-5.5 (§D.1). Expect H100-like ALU limiting. The decline stands on this ground until a microbenchmark says otherwise.
- Port cost: the CUDA kernel decodes into tensor-core fragments and uses a warp shuffle. A wave64 MFMA layout would need its own fixed permutation. Bank conflicts for a 64-lane gather are unmeasured.

**CPTC on Zen 5.**
- The AVX-512 VBMI kernel does 64 values in about 15 instructions. Zen 4 single-core INT8 output is 25.3e9 values/s (Q=5) from an L2-resident stream.
- At an assumed 0.5 TB/s over 96 cores, 4-bit needs about 10e9 values/s per core, so decode should hide under DRAM. 2-bit needs about 21e9, which is marginal.
- These results are for weights at batch 1. A KV cache needs online Viterbi encode, which the paper leaves to future work (§6) and does not time on CPU.

**SWAT.** A fixed window gives a constant-size KV ring on both targets. The local llama.cpp (@32a68f07a) already has window masking (`src/llama-hparams.h:476`, `src/llama-kv-cache-iswa.cpp`). `ggml_flash_attn_ext` (`ggml/include/ggml.h:2480`) takes no sigmoid option, so a SWAT model would need a new attention path on HIP and AVX-512. There is no frozen-model retrofit: the paper trains 340M/760M models from scratch.

**Fool's Gold and D07.**
- An ablated checkpoint can comply fluently and still be wrong. Refusal rate alone would then report a "successful" ablation. This supports A-D07-6 (score correctness, refusal, premise rejection and tool format separately).
- The §V-B acceptance gates are a usable template: refusal ≤0.2, degeneracy ≤0.25 on harmful and benign probes, genuine compliance, and both thinking modes.
- OP-D1 (A) and the eval-tower exclusion of ablated packs from production are unchanged.
- No hazardous-content evaluation is proposed. No decoy or attack artifact is needed.

## Derived Actionables Ledger
| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W2C-1 | intake-3743 | quantization-and-low-bit | Amend the A-D04-2 reason: ALU budget, not LDS size. Keep the decline for MI210 | MI210 |
| A-W2C-2 | intake-3743 | quantization-and-low-bit | Monitor; if CPTC weights are pursued, microbenchmark AVX-512 decode against INT4 unpack at 96 cores first | Zen 5 |
| A-W2C-3 | intake-3744 | UNASSIGNED | Decline runtime work: from-scratch architecture, no served model | both |
| A-W2C-4 | intake-3745 | eval-tower-program.md | Fold into A-D07-6: any ablation validation reports benign correctness and degeneracy in both thinking modes, never refusal alone | eval only |

## Dive-Surfaced Sources
| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| arXiv:2406.11235 | intake-3743 | QTIP baseline kernel and codebook cost | decline |
| arXiv:2409.04431 | intake-3744 | Whether sigmoid attention is sound independently of SWAT's tables | decline |
| arXiv:2412.07097 | intake-3745 | How to evaluate safeguard durability under re-derived attacks | decline |

Artifact audit: clean
