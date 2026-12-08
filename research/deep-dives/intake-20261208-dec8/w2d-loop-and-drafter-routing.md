# Loop models and drafter routing

Intake: intake-3746, intake-3747, intake-3748, intake-3749
Sources: https://arxiv.org/abs/2609.17184v1, https://arxiv.org/abs/2610.21594v2, https://arxiv.org/abs/2609.29812v2, https://arxiv.org/abs/2505.15141v2
lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5  |  date: 2026-12-08

1. Can online selection improve end-to-end decode time enough to justify drafter switching?
2. Can loop pipelining, sparse updates and observed-reward selection transfer to MI210 and Zen 5?
3. Would unequal arm costs, switching overhead, quality loss or hardware utilization overturn the reported gains?

## Source verification

| Claim | Verdict | Exact locator & evidence |
|---|---|---|
| intake-3746: Training-free LoopSpec drafts from early recurrent states and pipelines future drafting with verification. | CONFIRMED | Abstract / method: “LoopSpec extracts draft tokens from early recurrent states and operates in a pipelined manner, overlapping draft generation of future tokens with target verification of the current token.” |
| intake-3746: A gated deeper second proposal is used with lossless greedy and sampling decoding. | CONFIRMED | Abstract / results: “To improve draft accuracy without excessive compute overhead, we introduce a selective second proposal from deeper recurrent depth while ensuring lossless decoding under both greedy and sampling regimes.” |
| intake-3746: The authors report up to 6.83x decoding speedup on looped models. | CONFIRMED | Ablation / limitations: “Across reasoning and coding benchmarks, LoopSpec achieves up to 6.83 × \times inference speedup across diverse Looped Transformers.” |
| intake-3747: A trained lookahead drafter uses early loop states while deeper feedback schedules branches. | CONFIRMED | Abstract / method: “A lightweight lookahead drafter (LAD) predicts multiple future tokens with early-loop states, and deeper-loop feedback helps decide which draft branches to continue and which to pause, while the full-depth model makes the final token decisions.” |
| intake-3747: Full-depth verification makes final token decisions. | CONFIRMED | Abstract / results: “LoopAhead achieves up to 7.82 × \times decoding speedup over autoregressive decoding while preserving the target model’s output distribution.” |
| intake-3747: The authors report up to 7.82x decoding speedup against autoregressive decoding. | CONFIRMED | Ablation / limitations: “LoopAhead currently requires model-specific adaptations in drafter training and scheduling.” |
| intake-3748: FlashLoop combines token-sparse updates, sparse attention and cross-loop KV residual quantization. | CONFIRMED | Abstract / method: “Building on these observations, we introduce FlashLoop , a training-free inference framework that reduces cross-loop redundancy through token-sparse updates, sparse attention, and KV-residual quantization.” |
| intake-3748: The authors report up to 1.64x end-to-end speedup and 6x KV memory reduction. | PARTIAL | Abstract / results: “Across several Looped Transformers models, FlashLoop delivers lossless accuracy while achieving up to 1.64 × \times end-to-end speedup and up to 6 × \times KV-cache memory reduction, substantially improving the practical” |
| intake-3748: KV residual quantization produces a small accuracy drop in the component ablation. | CONFIRMED | Ablation / limitations: “KV residual quantization introduces a small accuracy drop, while the full FlashLoop configuration still maintains performance comparable to the original model.” |
| intake-3749: BanditSpec uses online bandits to select speculative configurations from observed history. | CONFIRMED | Abstract / method: “This paper proposes a training-free online learning framework to adaptively choose the configuration of the hyperparameters for speculative decoding as text is being generated.” |
| intake-3749: UCBSpec and EXP3Spec analyze stopping-time regret under stochastic and adversarial assumptions. | PARTIAL | Abstract / results: “Furthermore, two bandit-based hyperparameter selection algorithms, UCBSpec and EXP3Spec , are designed and analyzed in terms of a novel quantity, the stopping time regret .” |
| intake-3749: Draft-model experiments use a single A100 and batch size one. | CONFIRMED | Ablation / limitations: “The experiments are conducted on a single A100 and set the batch size to 1 1 .” |

FlashLoop’s abstract calls accuracy lossless, but its component ablation reports a small accuracy drop. This supports benchmark-level preservation, not bitwise equivalence. LoopSpec reports Blackwell BF16 decode-only results; LoopAhead uses A40, one request per GPU, and separately trained drafters. FlashLoop’s A100 decode timing samples 16 tokens after warmup. These maxima are not projected EPYC gains.

## Hardware & Local Codebase Grounding

A hidden-state probe is not required for a non-contextual bandit: choose an arm, observe its committed tokens and elapsed cost, and update it. This is a feasibility inference, not proof it will win. BanditSpec’s best-fixed-arm stopping-time analysis targets accepted tokens per subroutine call; unequal draft, verification and switching costs make it insufficient for wall-clock optimality. Stationary mean acceptance can fail as a request changes phase; short outputs may not repay exploration. It does not demonstrate lookup/suffix versus DFlash/MTP switching on this stack.

At orchestrator ab2f9aa3, `src/inference/model_server.py:123` exposes per-request speculative n_max; `src/backends/llama_wire/payloads.py:133` applies it, and `src/backends/llama_wire/results.py:147` reads accepted counts. `src/backends/spec_canary.py:105` records request-level timings and acceptance; `src/inference/model_server.py:387` configures draft model at command construction and `:403` configures prompt lookup. These inspected surfaces do not establish live per-round drafter-type switching, a suffix arm, or DFlash/MTP interchangeability. Separate preloaded endpoints could permit request-level arm selection if model, sampler, tokenizer and output guarantees match; per-round switching needs server support and KV/state transfer. Measure routing and cold/warm costs, queueing and concurrency, and avoid counting accepted tokens alone as speed.

MI210 gfx90a: prototype wave64 loop-batching and coalesced KV layout with 64 KB LDS budget; compare register pressure, HBM traffic, occupancy and branch compaction; use supported BF16/FP16 paths, not assumed native FP8/FP4. Zen 5 EPYC 9655: test AVX-512 BF16/VNNI where applicable, vectorized KV packing, NPS4 placement, memory traffic and 96T/192T choices. Sparse gather, dequantization and scheduling may outweigh saved FLOPs on either target. No local benchmark validates these estimates.

Proposed gated evaluation: first establish compatible loop model and bit-exact greedy / distributional sampling correctness for speculative paths; separately assess FlashLoop task quality and numerical drift. Microbenchmark primitives, then backend tests, then bounded paired A/B against plain decoding and each fixed arm. For the bandit use committed tokens / elapsed decode time including exploration and switching, plus end-to-end latency and p95 under concurrency; log request length, context, threads, slots, workload and sample count. Compare non-contextual cost-aware UCB or discounted bandit to fixed arms and a no-probe heuristic; stop for correctness failure or when uncertainty excludes a useful gain. Model-specific training, persistent states and endpoint capacity are explicit build costs.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W2D-1 | intake-3746 | INF-50 (proposed) | Prototype loop pipeline after confirming an eligible loop model and exact verification. | MI210 + Zen 5 |
| A-W2D-2 | intake-3747 | INF-50 (proposed) | Measure drafter overhead and branch pruning against LoopSpec on a loop model. | MI210 + Zen 5 |
| A-W2D-3 | intake-3748 | INF-50 (proposed) | Test sparse/residual primitives for accuracy and bandwidth before full port. | MI210 + Zen 5 |
| A-W2D-4 | intake-3749 | INF-50 (proposed) | Run request-level cost-aware bandit baseline without hidden-state probe; measure switching overhead and output equivalence. | MI210 + Zen 5 |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://github.com/kaist-flexml-lab/loopspec | intake-3746 | Reference pipeline and KV management implementation | ingest-and-dive |
| https://github.com/zixuan264/LoopAhead | intake-3747 | Drafter training and branch scheduling costs | ingest-and-dive |
| https://github.com/Superone77/FlashLoop | intake-3748 | Sparse kernels and residual KV representation | ingest-and-dive |
| https://github.com/sail-sg/BanditSpec | intake-3749 | Reward implementation and arm controls | ingest-and-dive |

Artifact audit: clean
