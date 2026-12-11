# d07: Nemotron-Cascade and Activation Contexts

lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f · date 2026-12-11
Sources: intake-3887 (arXiv 2512.13607v2), intake-3888 (project page), intake-3891 (arXiv 2612.15697v1). Pins: lane c887004f4, llama.cpp fdfabc802.


## intake-3887: Nemotron-Cascade: Scaling Cascaded Reinforcement Learning for General-Purpose Reasoning Models

Verdict `adopt_patterns`, read PARTIAL. Do not queue a Cascade RL replication. Treat it as a recipe reference: stage-wise RL with per-stage regression tables; the 74.6 vs 73.3 claim is a code-only, avg@8 result.

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | Nemotron-Cascade-14B-Thinking scores 74.6 on LiveCodeBench v6 against 73.3 for DeepSeek-R1-0528 (avg@8). | CONFIRMED | Table 1/9. The lead is code-only: the teacher is ahead on AIME25 (87.5 vs 83.3), MMLU (89.9 vs 85.1) and SWE-bench Verified (57.6 vs 43.1, different scaffold footnote applies to Gemini). (Table 9; §4.6.3) |
| 1 | Cascade order is RLHF, IF-RL, Math RL, Code RL, SWE RL, each a sequential domain-wise GRPO stage. | CONFIRMED | §4.1. (§4.1) |
| 2 | Later stages rarely degrade earlier benchmarks. | PARTIAL | Per-stage tables show IF-RL costing AIME 2025 2.8 and ArenaHard 3.6 on 8B/14B columns, Math RL GPQA 2.6 (14B), Code RL IFEval 2.5 (14B); RLHF drops IFEval by up to 20.8. Final scores recover on most. (§4.3.3 Table 4) |
| 3 | Forgetting is mitigated by on-policy RL, disjoint prompts and general-to-specialised ordering. | PARTIAL | §4.1.1 is an argument; no joint/mixed-prompt RL control arm was found in the sections read, so superiority over blended RL is not isolated. (§4.1.1) |
| 4 | RLHF alone raises 14B LiveCodeBench v6 to 72.3 (+9.2 over SFT). | CONFIRMED | Table 4. Most of the 11.5-point SFT-to-final gain comes from this first stage. (Table 4) |
| 5 | The compute budget is reported only as an example of 8 DGX H100 nodes for Code RL; no total GPU-hours. | PARTIAL | GPU-hours NOT-FOUND-IN-SOURCE. 8 DGX H100 = 64 H100 is derived from the node SKU. (§4.6.2) |

Contradicting evidence: Text vs appendix disagree: RLHF/IF-RL batch 128 (§4) vs 256 (Tables 15/16); unified IF-RL steps 2000+1000 (§4.4) vs 2300+800 (Table 16).

## intake-3888: Nemotron-Cascade project page (NVIDIA)

Verdict `adopt_patterns`, read FULL. Companion page only; cite intake-3887 for numbers. Do not assume a Code RL dataset or a licence.

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | The project page lists three checkpoints (8B, 8B-Thinking, 14B-Thinking). | CONFIRMED | Open Source section. (Open Source) |
| 1 | The page lists SFT, RLHF, IF-RL, Math RL, SWE RL and reward-model datasets but no Code RL dataset. | CONFIRMED | The enumerated Data list has no Code RL item, although page and paper speak of releasing the full collection. (Data list; Open Source / Data) |
| 2 | Weight and dataset licences are not stated in the page text. | NOT-FOUND-IN-SOURCE | Only a bare 'License' link label survives extraction; check the HF model cards before any reuse. (Header) |

## intake-3891: Harness/Model Co-Design at the Architectural Level via Programmable Latent Context

Verdict `worth_investigating`, read FULL. Do not assume AC drops into our stack: it needs a trained encoder per reader, residual or KV writes, and KV mode excludes the hybrid Qwen3.5/3.8 family.

| # | Claim | Verdict | Evidence & locator |
|---|---|---|---|
| 0 | The main (reader) model stays frozen in all four workloads, but the inputs are trained: an LoRA-adapted LM encoder with projection heads, or encoder-free per-document values. | CONFIRMED | §1, §2.4, Tables 2-5. 'Frozen' does not mean training-free. (Abstract) |
| 1 | LongHealth: 79.5% (matching the 60k full context) with 10x fewer tokens, 81.5% after 1M training tokens. | PARTIAL | Holds only for encoder-free non-uniform All-Layer KVs trained offline on Qwen3-4B; input-only reaches 46.8% and input+residuals 58.0% after 2.3M. 81.5 vs 79.5 is 8 of 400 questions, one sampled pass. (Abstract; §3.2) |
| 2 | Retrieval QA uses 9-19x fewer tokens at matching or better accuracy. | PARTIAL | 1.3k vs 12.1k at k=100 (58.0 vs 54.4); 19x compares against text at k=200. With ideal recall, AC only ties text (7.2-9.5x fewer tokens). (§1) |
| 3 | Time to first token improves. | PARTIAL | 1.9x at k=200 with a 2B encoder; in the short-context ablation a 4B encoder is slower than text (114-117 ms vs 81 ms). VRAM overhead NOT-FOUND-IN-SOURCE. (§3.5) |
| 4 | A frozen reader is enough with Input Embeddings alone. | OVERTURNED | §3.5: Input Embeddings with a frozen reader stall near 20% (no-context floor); they need reader adaptation there (73.5%). (§3.5) |
| 5 | Multi-agent synthesis picks a correct run 86.6% vs 76.5-77.2% for text synthesis. | CONFIRMED | §3.4, Mixed problems only; reader-LoRA reference is 88.3%. (Abstract) |
| 6 | Compaction is 5.6x faster than text summarisation and preserves full-context information. | PARTIAL | 1.09 s vs 6.16 s; solve rate 69.5% vs summary 70.5%; the gain is continuation tokens (17.6k vs 21.1k). (Abstract; §3.3) |
| 7 | All-Layer KVs require a pure-attention reader. | CONFIRMED | §2.3; hybrid readers (Qwen3.5 family) carry recurrent state that KVs cannot set. (§2.3) |

Contradicting evidence: Own ablation: frozen-reader Input Embeddings fail (~20%), which is the only mode llama.cpp supports for arbitrary text models without graph work.

## Cascade compute and Colab transfer
Table values for the 14B (Tables 15-20), as rollouts = steps x batch x group: RLHF 900x256x8 = 1.84M (max 12K tokens); IF-RL 920x256x8 = 1.88M; Math 220x128x8 = 225k (28K-40K); Code 64x128x8 = 65.5k (56K); SWE 120x128x16 = 246k (16K). These use the appendix batch sizes (the body says 128 for RLHF/IF-RL).
My estimate, not a source number: Code RL alone at 20-30K mean tokens is 1.3-2.0G generated tokens; at an assumed 2-5k tok/s aggregate on one H100-class GPU that is 70-270 GPU-h before training passes, against ~110 H100-h per month. A smaller 8B, short-length (<=8K), few-hundred-step single-domain pilot could fit in checkpointed 20 h sessions, but would not test the Cascade claim. The reward models (72B for RLHF, Kimi-Dev-72B for SWE) add further cost.

## Hardware principles extraction
Neither paper contributes kernel, tiling, LDS or quant-packing rules. The relevant constraints are data layout:
- AC write modes. MI210 and Zen 5 alike: input embeddings are cheapest; residuals add one m x d tensor per selected layer (every 4th); non-uniform KVs need per-layer cell counts plus a per-entry attention bias.
- AC encoder cost is a second model's prefill. On EPYC this is a CPU prefill of the full input, so the token saving only pays when the AC is cached and reused. This is my inference; the paper times GPUs only (H200, GH200, RTX PRO 6000).
- Cascade RL: CUDA/verl training on DGX H100. No MI210 port assessed as worthwhile while local training is deferred; it is not declined for CUDA alone.

## Local EPYC grounding (can llama.cpp take latent input?)
| Need | llama.cpp state @ fdfabc802 | Port estimate (mine) |
|---|---|---|
| Input embeddings | `llama_batch.embd` in `include/llama.h` (struct L269-L280); graph input `src/llama-graph.cpp:L2998-L3070`; llama-server reaches it through mtmd (`tools/server/server-context.cpp:L1465`). No raw-embedding JSON field seen in a grep of server-task/server-context. | Small: a server route or mtmd-style chunk type. |
| Per-position hidden residuals | Partial precedent: deepstack widens the input embedding and adds slices at the first layers (`src/models/qwen3vl.cpp:L147-L150`). `llama_adapter_cvec::apply_to` (`src/llama-adapter.cpp:L22-L29`) adds one vector per layer, not per position. | Medium: per model graph, add at every 4th layer. |
| All-layer KV | State set APIs (`include/llama.h` `llama_state_seq_set_data*`) move serialized state; no synthesized-KV API identified. Non-uniform per-layer cells unsupported by the paper's own account of engines. | Large: KV writer, per-cell bias, logical vs physical positions. |
| Encoder | Qwen LM + LoRA + custom heads; heads are not a llama.cpp object. | Medium: export plus a small head runner. |

Handoff grounding: `handoffs/active/long-context-program.md:L247-L251 @ c887004` records that production v10 and the then champion had no Attention Matching code and that a faithful AM port is staged (AM-PORT-1..4). `handoffs/active/colab-training-program.md:L46 @ c887004` describes a 27B KV compressor restricted to the 16 full-attention layers with recurrent GDN untouched, which is the same hybrid constraint AC's KV mode hits. `handoffs/active/context-and-token-economy.md` holds the text-compaction A/B rows (TOC-CMP-*, L21-L42).

## Derived-actionables ledger
| ID | Posture | Owner | Action | Reason |
|---|---|---|---|---|
| D07-A1 | monitor | handoffs/active/long-context-program.md | Record AC next to the Attention Matching track: gradient refinement of an AM non-uniform fit beat the closed form (81.5 vs 75.3 LongHealth). Consider only after AM-PORT-4 returns KEEP. | Needs non-uniform per-layer KV counts; reader Qwen3-4B; our 27B is hybrid. |
| D07-A2 | decline | handoffs/active/context-and-token-economy.md | No AC arm in the compaction A/B. | Requires a trained encoder and residual injection; text summary matched solve rate (70.5 vs 69.5). |
| D07-A3 | decline | handoffs/active/colab-training-program.md | No Cascade RL replication row. | Source uses multi-node H100; budget is ~110 H100-h single GPU; no total compute disclosed; local training deferred. |
| D07-A4 | monitor | handoffs/active/colab-training-program.md | If an RL row is ever unblocked, reuse 0%/100% dynamic filtering and require a per-stage regression table. | Cheap method patterns; Qwen4 own-harness RL is currently BLOCKED. |

## Dive-surfaced sources
| URL | Bears on | Would settle | Rec | Reason |
|---|---|---|---|---|
| https://huggingface.co/collections/nvidia/nemotron-cascade | intake-3887 | Licences and whether Code RL data is released | decline | No planned reuse; check cards only when reuse is proposed. |
| https://arxiv.org/abs/2405.13792 | intake-3891 | One-token-per-document latent RAG baseline | decline | Same stack barrier (trained projector). |
| https://arxiv.org/abs/2404.07979 | intake-3891 | Offline latent corpus compression with LoRA | decline | Covered by AC and AM comparisons. |
| https://arxiv.org/abs/2401.03462 | intake-3891 | Activation Beacon compression | decline | Needs trained compressor; no current owner. |
| https://arxiv.org/abs/2510.03215 | intake-3891 | Cache-to-cache inter-model communication | decline | Cross-model KV is parked behind AM-PORT/DS-F1. |

Artifact audit: clean
