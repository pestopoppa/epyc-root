# Wave 1G — FAISS contrib/e_means · Hatchery bitter lesson · Agent Memory Benchmarks · Letta Filesystem

Stage-2 dive, 2026-12-04. lane_head `5c00afcea55ad5593770f39084647bcb210fd2de`. JSON: `/mnt/raid0/llm/tmp/dive-dec04-2026/wave1_shards/wave1g.json`.
Anchor check: all 21 anchors give `found=true, numeric_ok=true`. **Note:** the `check_quote.py` named in the spec does not exist on disk. I used an equivalent script that imports `normalized_quote` and `numeric_agreement` from `scripts/vidya/machine_anchor.py`/`canonical.py` and does an exact-substring check against the source `.txt`.

| Entry | Verdict | Novelty/Relevance | Cred |
|---|---|---|---|
| intake-3441 faiss contrib/e_means | worth_investigating | medium / low | 4 |
| intake-3442 Hatchery "bitter lesson" | adopt_patterns | medium / high | 3 |
| intake-3443 clavia agent-memory-benchmarks | adopt_component | medium / high | 3 |
| intake-3444 Letta filesystem/LoCoMo | superseded (by 3442) | low / medium | 2 |

## intake-3441 — e-means (code audit of `repos/faiss_e_means`, no .git SHA)

**Corrections to intake-3271 (overturned):**
- The code *does* ship spherical mode. `spherical=True` works in `NumpyEmeans`, `Emeans` and `QuantizedEmeans`. `e_means_spherical.normalize_into` projects centroids, and `e_means.py:L418-424` calls `faiss.knn(..., METRIC_INNER_PRODUCT)`.
- It is *not* CuTe-only. It has Triton, native PyTorch and NumPy/faiss CPU backends.

**Narrowed for MI210:**
- Under HIP, `torch_backend.py:L699-700` sets capability to `(0,0)`, so `cuda=False` and Triton/CuTe are never auto-selected.
- The README says AMD needs native FP32 via `QuantizedEmeans(quantizer=None)`, which is the unfused distance+argmin path.
- `triton_assignment.py:L1512-1525` uses PTX inline asm (`fma.rn.f32`, `mul.rn.f32`). There are HIP branches (`_NUM_STAGES=2`, `allow_flush_denorm`), but the auto-selector never reaches them.

**Blocker found locally:** the orchestrator venv has faiss-cpu 1.13.2. It lacks `faiss.accumulate_removal_stats`, `accumulate_cluster_sums` and `faiss.contrib.e_means` (`hasattr=False`), so NumpyEmeans cannot run without a newer faiss build.

**Operator Q(a): drop-in for clustering and IVF (embedders unchanged)**
- **Current code.** `routing_graph.py:L252-320@ab2f9aa` runs sklearn `MiniBatchKMeans(k=max(5,min(20,n//10)), batch=min(256,n), seed 42)` on float64 embeddings for each task_type.
- **Drop-in.** Use `NumpyEmeans(d,k,spherical=True,seed=42)` on L2-normalized FP32 rows, then call `em.assign(X)` for exact labels. The labels from the last training pass are not the same as nearest-final-centroid labels.
- **What it gains.** The cosine objective matches the `IndexFlatIP` geometry; Euclidean MiniBatchKMeans only approximates it. Speed gains nothing: with n·k ≪ 1e10 both finish in milliseconds on EPYC.
- **IVF.** If `faiss_store.py:L240-245` moves off IndexFlatIP, train the IVFFlat coarse quantizer with spherical e-means (k=nlist). This only pays above about 1e6–1e7 vectors. At 256-d, a flat IP scan of 1e5 vectors is about 100 MB and takes about a millisecond with AVX-512.
- Balanced e-means is Euclidean-only: `NumpyEmeansBalanced` raises an error on `spherical`.

**Operator Q(b): token-embedding layers and VQ compression**
- **Why e-means cannot replace learned embeddings.** e-means minimizes distortion over a *given* set of vectors. A token-embedding table is a set of supervised LM parameters with no vectors to cluster before training, so no clustering objective reproduces the LM gradient.
- **What it can do.** It can only *compress* an existing table, by training VQ/PQ codebooks.
- **e_means_quantized is not an embedding compressor.** It lowers the precision of the operands in the nearest-centroid search (BF16/FP16/FP8/INT8) and keeps centroids and sums in FP32. FP8 and INT8 are CUDA-only.
- **Qwen4-35B-A3B PLE table.** From `qwen4_config.json`: `ngram_vocab_size_base=10,000,000 × ple_embed_dim=2048`. That is about 20.5B parameters, or about 41 GB in BF16, which is consistent with the 111 GB BF16 GGUF.

  | Encoding | Bytes per row | Table size |
  |---|---|---|
  | BF16 | 4096 B | ~41 GB |
  | Q4_K (~4.5 bpw) | — | ~11.5 GB |
  | PQ, M=256 sub-vectors × d=8, 256 centroids | 256 B | ~2.6 GB (16× smaller than BF16) |

- **What compression buys.** Residency only (fitting in the MI210's 64 GiB, or freeing DDR5). Decode bandwidth does not change, because each token only gathers a few rows.
- **Risks:**
  - d=8 is below e-means' fitted regime.
  - Centroid means are unweighted, so n-gram frequency is ignored.
  - llama.cpp has no PQ `get_rows` type, so dequantizing at load saves nothing.
- **Gate.** KLD against the A/A floor, versus Q4_K/Q8_0 PLE baselines.

## intake-3442 — Hatchery: raw logs + agentic FTS5/SQL

**Verified results:**
- **DolphinBench.** 85.7% at **$4.73** vs Mem0 70.7% at **$96.21**. The brief's ".73/6.21" are truncations, and both figures are total run cost.
- **LongMemEval V1.** 94.6% on S and 92.2% on M.
- **BEAM-10M.** Rises from 53.2 to 67.0 between the weakest and strongest model.
- **Wiki consolidation on CL-Bench.** It helps Sonnet 5.5 (+0.227), Haiku (+0.134) and Luna (+0.118). It is within run-to-run spread on Sol (+0.039) and slightly negative on Terra (−0.004) and Opus (−0.011).

**Narrowed:**
- The gain is non-monotone in model capability, and Sonnet's raw-log base (.407, n=3 runs) is anomalously low.
- Every model tested is a frontier API model.
- The L0/L1/L2 hierarchy is a proposal with no implementation or results.

**For a local Qwen4-35B-A3B:**
- The blog's own trend predicts consolidation still helps. This has to be measured (D4-W1G-04).
- The substrate already exists: `strategy_store.py:L383-402` has SQLite FTS5 fused with FAISS via RRF (AP-28).
- The gap is closed-loop tool exposure, meaning agent-callable read-only `search`/`query` tools.

## intake-3443 — clavia agent-memory-benchmarks (code audit @69d7a69, 2026-12-03)

- **Provider support only partly generic.** The README says it works with "vLLM, Ollama, or any proxy", but only three runners use the generic `createModelLayer`: `beam/log.ts`, `lme-v1/sessions.ts` and `cl-bench/sessions_sidecar.ts`.
- **Hard-coded runners.** `dolphinbench/log.ts`, `dolphinbench/icl.ts`, `beam/icl.ts` and `cl-bench/sessions_helper.ts` hard-code `openai-responses` with `OPENAI_BASE_URL`/`OPENAI_API_KEY`.
- **Context window.** `contextWindowTokens` is hard-coded to 1,050,000 in every runner.
- **Mock tests.** The mock only serves `*/responses`, so the chat-completions path is never tested offline.
- **Session tools.** FTS5 uses `bm25`/`snippet`, and the DBs are opened `readonly:true`.
- **Tuned prompts.** BEAM-100K, 500K and 1M use `--prompt-v2`, tuned on 20 BEAM-100K questions (`beam/log.ts:L92`).
- **Graders.** They need OpenAI judges (BEAM default `gpt-4o-2024-08-06`). LongMemEval V2 uses a Qwen3.5-9B reader via OpenRouter.

## intake-3444 — Letta filesystem (Aug 2025)

- **Semantic search is enabled.** Files are automatically parsed and embedded, and `search_files` (vector search) is the mandatory first call under the tool rules. Grep is alongside it.
- So the 74.0% vs 68.5% LoCoMo result shows that *iterative agent retrieval* beats one-shot top-k. It does not show that a filesystem beats vectors.
- **Comparison to MemRL.** The episodic store (IndexFlatIP over BGE/EG2) plus strategy_store FTS5+RRF already gives the same hybrid mechanism. The difference is control: whether the model can iterate over it. I did not verify that MemRL retrieval is agent-iterative.
- This post is superseded as evidence by 3442.

## Dual-HW applicability

| Item | EPYC 9655 (Zen 5) | MI210 gfx90a |
|---|---|---|
| e-means clustering (routing_graph/IVF) | Fits (faiss.knn FP32, AVX-512); needs a new faiss build | Native FP32 PyTorch only, unfused; no reason to use it |
| PQ codebook training for the PLE table | Feasible (10M rows × 256 subspaces, CPU) | Residency beneficiary (a ~2.6 GB table fits easily); needs a PQ gather op |
| Raw-log FTS5/SQL memory | SQLite costs almost nothing; extra hops cost bandwidth-bound decode plus snippet prefill | A3B-class model at high concurrency makes multi-hop search cheap |
| AMB harness | Bun + SQLite, light on CPU | Point it at a llama-server endpoint after patching (D4-W1G-06) |

## Claim ledger

| Entry | Claim | Status |
|---|---|---|
| 3441 | 0 ~10× fewer epochs | PARTIAL (author claim, wrong regime for us) |
| 3441 | 1 faiss.knn FP32 CPU; GPU when n·k>1e10 | CONFIRMED |
| 3441 | 2 AMD = native FP32 PyTorch | CONFIRMED |
| 3441 | 3 spherical mode ships | CONFIRMED (overturns 3271) |
| 3441 | 4 balanced: 25 passes, Euclidean only | CONFIRMED |
| 3442 | 0 no encoding/consolidation; SQL+FTS5 | CONFIRMED |
| 3442 | 1 DolphinBench 85.7% $4.73 vs Mem0 70.7% $96.21 | CONFIRMED |
| 3442 | 2 LME V1 94.6/92.2 | CONFIRMED |
| 3442 | 3 BEAM-10M +13.8 (53.2→67.0) | CONFIRMED |
| 3442 | 4 wiki +0.227/+0.134/+0.118 on weaker tiers | PARTIAL (non-monotone, noisy) |
| 3442 | 5 L0/L1/L2 unevaluated | CONFIRMED |
| 3443 | 0 generic provider support | PARTIAL (3 runners only) |
| 3443 | 1 tardigrade pin 593ca911 | CONFIRMED |
| 3443 | 2 offline mock smoke | PARTIAL (Responses protocol only) |
| 3443 | 3 BEAM prompt-v2 tuned on 20 Qs | CONFIRMED |
| 3443 | 4 Qwen3.5-9B reader / OpenAI judge | CONFIRMED |
| 3444 | 0 LoCoMo 74.0% vs 68.5% | CONFIRMED (Mem0's number is self-reported) |
| 3444 | 1 semantic search enabled | CONFIRMED |
| 3444 | 2 tool rules force search_files first | CONFIRMED |
| 3444 | 3 Mem0 MemGPT numbers unexplained | CONFIRMED |
| 3444 | 4 agent capability > mechanism | PARTIAL (not ablated) |

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D4-W1G-01 | Spherical NumpyEmeans vs MiniBatchKMeans A/B in routing_graph (scratch venv, faiss from main) | monitor | routing-program.md |
| D4-W1G-02 | PQ (e-means codebooks) vs Q4_K/Q8_0 on the Qwen4 PLE table, KLD-gated; needs a PQ get_rows op | monitor | memory-program.md (re-home) |
| D4-W1G-03 | Correct intake-3271 contradicting_evidence (spherical and Triton/PyTorch/NumPy backends exist; AMD = native FP32) | immediate | integrator |
| D4-W1G-04 | Local CL-Bench database_exploration: Qwen4-35B-A3B stateless vs raw-log vs raw-log+wiki; futility look at episode 20 | immediate | memory-program.md |
| D4-W1G-05 | Expose strategy_store FTS5 + episodic log as read-only agent tools (closed loop) | monitor | memory-program.md |
| D4-W1G-06 | Patch AMB: all runners via createModelLayer, configurable ctx, chat-completions mock, canary on local llama-server | immediate | memory-program.md |
| D4-W1G-07 | Do not gate on LoCoMo; add Letta's search-first tool rule as a weak-model arm in W1G-04 | knowledge_only | memory-program.md |

## Dive-surfaced sources

| Source | Settles | Bears on | Recommend |
|---|---|---|---|
| github.com/facebookresearch/faiss/tree/main/benchs/e_means | Whether the 10× claim holds at small n/k | 3441 | decline |
| github.com/pgasawa/continual-learning-bench | Reward and schedule for W1G-04 | 3442 | ingest-and-dive |
| arXiv 2504.13171 (Letta Sleep-time Compute) | When consolidation beats test-time search | 3442 | ingest-and-dive |
| arXiv 2510.27246 (BEAM) | Grader/rubric dependence | 3442 | decline |
| github.com/clavia-labs/tardigrade | Chat-completions tool-calling; how compaction uses ctx | 3443 | ingest-and-dive |
| HF clavia-labs/agent-memory-benchmarks | Hop/token counts, for sizing local runs | 3442 | ingest-and-dive |
| github.com/letta-ai/letta-leaderboard | Framework-held-constant ranking of memory capability | 3444 | decline |

Artifact audit: clean
