# w1b — LExI: layer-wise MoE active-expert budget

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- intake: intake-4007 (discovered_via: expansion, expanded_from: intake-3977)
- source revision: https://arxiv.org/html/2509.02753v1 (arXiv 2509.02753v1, 2 Sep 2025, Argonne)

## Mechanism
Static per-layer top-k under a global budget B (sum of k_l). Stage 1: Monte Carlo Frobenius perturbation of each layer's MoE output for each k in 1..k_base on synthetic N(0,1) inputs (weights only, no dataset). Stage 2: evolutionary search minimizing sum of per-layer proxy losses with budget/min/max constraints. Data-free and training-free, but not search-free (cheap, no model load). Contrast: uniform expert pruning (inter/intra, NAEE/MoE-I2, calibration-based) and NAEE dynamic skip (top-2 only).

## Claim audit
| # | Claim | Status | Evidence |
|---|---|---|---|
| 1 | LExI statically assigns a different top-k to each MoE layer under a total active-expert budget B, rather than uniform pruning or uniform top-k reduction; it is data-free (uses only weights, no calibration set). | CONFIRMED | Abstract: "we introduce LExI , a data-free optimization technique that determines the optimal number of active experts per layer in a pretrained MoE model" |
| 2 | Pipeline is two-stage: Monte Carlo Frobenius-norm perturbation profiling on synthetic N(0,1) inputs per layer/top-k, then an evolutionary search over the sum of per-layer proxy losses; no model load or gradients needed for the search. | CONFIRMED | Sec 4 Stage 2: "The second stage employs a low-cost evolutionary search algorithm leveraging these sensitivity values as efficient proxies" |
| 3 | Search space is integers 1..k_baseline per layer, i.e. reduction only (r<=k_train); no r>k_train. | CONFIRMED | Sec 3 setup: "The top- k k search space in our paper includes every integer from 1 up to the baseline pretrained top- k k" |
| 4 | Reported: OLMoE-1B-7B at B=100 matches 50% intra-pruning throughput with +10% accuracy and beats 50% inter-pruning by +15%; Qwen1.5-MoE +5.1% throughput and +0.5 accuracy over pruning. | CONFIRMED | Sec 5 LM-Eval: "On OLMoE-1B-7B (Figure 4 a), LExI with the active expert budget" |
| 5 | All throughput is measured on 4x/2x NVIDIA H100 with vLLM FusedMoE, batch 16, tensor-parallel; no CPU or AMD evidence. | CONFIRMED | Sec 3 Hardware: "All inference performance evaluations are conducted on NVIDIA H100 GPUs with 80GB of HBM memory per GPU" |
| 6 | LExI reduces compute but not memory footprint; inapplicable to top-1 models. | CONFIRMED | Sec 6: "First, it does not reduce the memory footprint of the MoE model." |

Results (H100, vLLM, batch 16, TP): OLMoE B=100 same throughput as 50% intra-pruning, +10% acc, +15% vs 50% inter; Qwen1.5-MoE +5.1% throughput, +0.5 acc; Qasper F1 35.5 @~4.1k vs 34 @~3.9k (inter) vs 30 @~3.75k (intra); Mixtral C4 ppl ~23 @~2.4k. Models: Mixtral-8x7B, Qwen1.5-MoE-A2.7B, OLMoE-1B-7B, MiniCPM-MoE-8x2B, DeepSeek-V2-Lite, DeepSeekVL2-Tiny. Baselines: inter/intra pruning only (no uniform top-k reduction baseline, no NAEE skip) — a notable gap: the fair control for us is uniform r at equal sum.

## llama.cpp v13.1@b50185a54 support
Not scalar-only. `src/llama-hparams.h:98` `n_expert_used_arr`, `:406` `n_expert_used_il(il)`; `src/llama-model.cpp:1264` loads `LLM_KV_EXPERT_USED_COUNT` as scalar or array via `get_key_or_arr`, with `n_expert_used` = max over layers. Consumers of `_il`: `src/models/inkling2.cpp:569`, `nemotron-h.cpp:255`. Not wired: `qwen3moe.cpp:143`, `qwen35moe.cpp:619,814`, `qwen3next.cpp:550` pass global `n_expert_used` to `build_moe_ffn`. Note `llama-graph.cpp:2962` aggregation already uses `_il`, so aggregation with a smaller per-layer k would need the Qwen call sites changed or the add loop would read views beyond routed columns — verify before any test. (Not run; source read only.)

## Hardware applicability
- EPYC 9655 Zen 5, batch-1 decode: bandwidth-bound; routed-expert bytes per token scale with k_l, so mean k below k_train cuts traffic roughly proportionally. Paper has no CPU data. Qwen4-35B-A3B, Qwen3.8-Flash-Next, DS41F: not examined here; sensitivity profiles are model-specific (paper shows opposite patterns across Mixtral/Qwen/DeepSeek).
- MI210 gfx90a: batch-1 decode HBM-bound, same argument; no FP8 dependence; paper's load-imbalance finding is about batched vLLM and does not apply to batch 1.
- Composition with intake-3977: LExI chooses r_l; token alpha corrects the norm overshoot per layer at r_l. Paper does not consider renormalization overshoot, so naive LExI on renormalizing models (Qwen) may inherit the failure token alpha fixes. Token alpha is destructive on Gemma4.

## Tier-2b adversarial pass
Single-group paper, authors' own benchmarks, no independent replication seen. Proxy-quality claim rests on end-to-end accuracy plots only (figures not machine-readable here, so exact numbers beyond the text are unverified). H100-only throughput. Credibility 3.

## Derived-Actionables Ledger
- W1B-A1 (cheap-screen-now): Cheap screen: wire n_expert_used_il into qwen3moe/qwen35moe builders in an experimental branch and run a hand-set non-uniform top-k GGUF array vs uniform r at equal sum, with and without token alpha, KLD vs baseline. Owner: handoffs/active/cpu-decode-roofline-program.md. Loader and hparams already support per-layer arrays; only graph call sites need il, and uniform path stays unchanged.
- W1B-A2 (monitor): Replace LExI's synthetic-Gaussian Frobenius proxy with a KLD/real-activation per-layer sensitivity sweep before the evolutionary/greedy allocator. Owner: handoffs/active/cpu-decode-roofline-program.md. Weight-only proxy unvalidated on fine-grained Qwen3-class MoE; our evidence rules require KLD vs A/A floor.
- W1B-A3 (knowledge-only): Treat LExI as the allocation layer and token alpha as the correction layer in one combined arm; test only on Qwen-family renormalizing models, not Gemma4. Owner: handoffs/active/cpu-decode-roofline-program.md. Compose rationale only; gate on A1 outcome.
- W1B-A4 (decline): Adopt LExI throughput numbers as expectations for our hardware. Owner: none. H100 vLLM batch-16 tensor-parallel evidence; no transfer to batch-1 CPU or MI210 decode.

## Dive-Surfaced Sources List
None. No new URLs or arXiv IDs were directly observed in the fetched file beyond the paper itself.

Artifact audit: clean
