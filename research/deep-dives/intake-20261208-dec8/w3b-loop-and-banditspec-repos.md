# Wave 3b: Loop and BanditSpec repositories

Intake: intake-3753 https://github.com/kaist-flexml-lab/loopspec, intake-3754 https://github.com/zixuan264/LoopAhead, intake-3755 https://github.com/Superone77/FlashLoop, intake-3756 https://github.com/sail-sg/BanditSpec
lane_head: 204d5bb540ca46a5484b8304b159790418ef9de5 · date: 2026-12-08

1. Which scheduling, caching, or drafting decision could improve local throughput without unacceptable quality loss?
2. Which recurrence reuse and cost-aware selection principles transfer to MI210 and Zen 5?
3. Would output divergence, slower end-to-end execution, memory overhead, or unstable reward estimates overturn the headline?

## Verification

| Source / claim | Verdict | Exact locator & evidence |
|---|---|---|
| intake-3753: Pipeline drafts and verification using recurrent states with no separate draft model or training. | PARTIAL | Captured GitHub README: “LoopSpec drafts upcoming tokens while verifying earlier ones, reusing work across recurrent steps. Use existing checkpoints. No training or separate draft model required.” |
| intake-3753: README claims lossless greedy and sampling and up to 6.83× decoding speedup. | PARTIAL | Captured GitHub README: “Supports lossless greedy decoding and sampling. Run through SGLang. Includes an inference server, a streaming demo, and benchmark scripts. LoopSpec achieves up to 6.83× decoding speedup .” |
| intake-3754: A lightweight lookahead drafter uses feedback-guided scheduling. | PARTIAL | Captured GitHub README: “LoopAhead combines a lightweight lookahead drafter with feedback-guided scheduling for looped language models.” |
| intake-3754: Trained heads and calibration files are supplied; target weights are separate. | PARTIAL | Captured GitHub README: “Trained LoopAhead heads, vocabularies, and calibration files are included in assets/heads/ , along with the Raven residual heads used in the appendix. Only LoopAhead weights are included.” |
| intake-3754: Decode throughput excludes prefill time. | PARTIAL | Captured GitHub README: “Throughput is total decode tokens divided by total decode time, excluding prefill. For full evaluations, prepare all five tasks and omit --limit .” |
| intake-3755: Training-free lazy updates combine token sparsity, sparse attention and residual KV quantization. | PARTIAL | Captured GitHub README: “A training-free inference framework that reduces cross-loop redundancy through token-sparse updates, sparse attention, and KV-residual quantization.” |
| intake-3755: README reports up to 1.64× end-to-end speedup and 6× KV-cache reduction. | PARTIAL | Captured GitHub README: “Across the evaluated Looped Transformer variants, FlashLoop achieves up to 1.64× end-to-end speedup and up to 6× KV-cache memory reduction .” |
| intake-3755: Optimized CUDA uses packed int4; the reference uses fake quantization. | PARTIAL | Captured GitHub README: “flashloop Optimized CUDA inference Physically packed int4 cache with custom readers flashloop_torch Readable algorithm reference and quality experiments Fake quantization with materialized tensors” |
| intake-3756: BanditSpec uses bandit algorithms for speculative decoding. | PARTIAL | Captured GitHub README: “This repository implements BanditSpec , a speculative decoding framework that adaptively balances exploration and exploitation using bandit algorithms to accelerate autoregressive generation in large language models (LLMs).” |
| intake-3756: generate_utils.py implements decoding and inference_length.py benchmarks throughput. | PARTIAL | Captured GitHub README: “generate_utils.py : Implements core decoding strategies including BanditSpec. inference_length.py : Main script to run throughput benchmarking across different batch sizes and strategies.” |
| intake-3756: The README lists batch size, gamma and best/worst-arm comparisons. | PARTIAL | Captured GitHub README: “Different batch sizes Various gamma values Baselines like Best Arm , Worst Arm , and fixed gamma” |

BanditSpec at `4e6dd869a3a1677ca62ee8055713cec439f26ccc`: [`generate_utils.py:186-190,222,243-249`](https://github.com/sail-sg/BanditSpec/blob/4e6dd869a3a1677ca62ee8055713cec439f26ccc/generate_utils.py#L186) measures synchronized round wall time and averages `correct_len.sum()/elapsed` for gamma arms; `correct_len` includes the bonus token. [`generate_utils.py:361-394`](https://github.com/sail-sg/BanditSpec/blob/4e6dd869a3a1677ca62ee8055713cec439f26ccc/generate_utils.py#L361) updates per-sequence batch-arm means with accepted-plus-bonus length, without cost normalization. Both use a shared scalar exploration bonus based on total calls, not per-arm counts; initialization divides by zero in the batch path and mask/index behavior needs testing. No Exp3 implementation found in this file. The benchmark selects length UCB for LLaMA and batch-mask UCB for Qwen. These are code observations, not measured outcomes.

## Hardware & Local Codebase Grounding

At `204d5bb`, `scripts/fillers/v11/v11_driver.py:572-577` submits deterministic generation and captures tokens and accepted draft count, a starting point for exact-output and acceptance comparisons; throughput, round timing and recurrent-model support still need instrumentation.

- MI210 gfx90a: map sparse token compaction and packed int4 residual reads to wave64; budget 64 KB LDS and registers, account for indexing and synchronization, and use BF16 or supported integer paths instead of assuming native FP8/FP4. Recurrent execution and packed KV readers require implementation; compare HBM traffic and end-to-end latency.
- Zen 5 EPYC 9655: evaluate AVX-512 BF16/VNNI and packed int4 unpacking, cache locality and irregular gather overhead across NPS4 placement; bandwidth-bound decode may favor fewer KV bytes, but compaction and per-loop scheduling can erase gains. Measure local versus interleaved placement with threads, context, batch, workload and sample count recorded.
- Start with correctness or quality and small smoke gates, then compare fixed baselines at matched model, batch, context and decode workload. No speedup is inferred from upstream claims.

## Derived Actionables Ledger

| Actionable ID | Source | Owning Handoff | Proposed Task / Probe / Decline | Hardware Target |
|---|---|---|---|---|
| A-W3B-1 | intake-3753 | INF-50 (proposed) | Probe recurrent-depth drafting against autoregressive output and decode throughput. | MI210 and Zen 5 |
| A-W3B-2 | intake-3754 | INF-50 (proposed) | Compare trained lookahead head and feedback scheduling to LoopSpec using matched checkpoints. | MI210 and Zen 5 |
| A-W3B-3 | intake-3755 | INF-50 (proposed) | Prototype packed residual KV and sparse-loop update separately; measure quality, actual memory and end-to-end latency. | MI210 and Zen 5 |
| A-W3B-4 | intake-3756 | INF-50 (proposed) | Replay fixed gamma, throughput-reward UCB and accepted-length batch UCB, measuring wall time and exact output. | MI210 and Zen 5 |

## Dive-Surfaced Sources

| URL/ID | Bearing Entry | What It Would Settle | Recommend |
|---|---|---|---|
| https://arxiv.org/abs/2609.29812 | intake-3755 | Quality and kernel details of residual KV and lazy updates. | ingest-and-dive |
| https://github.com/SafeAILab/EAGLE | intake-3756 | Drafter interface and model compatibility. | ingest-and-dive |

Artifact audit: clean
