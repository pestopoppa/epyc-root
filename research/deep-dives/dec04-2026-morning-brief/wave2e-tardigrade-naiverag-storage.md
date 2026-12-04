# Wave 2E — Agent Memory Runtime, Dataset & Naive-RAG Controls (Dec 4, 2026)

Shard: `wave2e` · lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · JSON: `/mnt/raid0/llm/tmp/dive-dec04-2026/wave2_shards/wave2e.json`
All 31 claim anchors pass `check_quote.py` (found=true, numeric_ok=true, sha256 matches what the CLI prints).

| Entry | Source | Read depth | Verdict | Relevance |
|---|---|---|---|---|
| intake-3486 | clavia-labs/tardigrade README + code audit @`12818f8` | FULL (README + key code files) | adopt_patterns | medium |
| intake-3487 | HF dataset card clavia-labs/agent-memory-benchmarks | FULL (card only; archives not fetched) | worth_investigating | medium |
| intake-3488 | arXiv 2610.30755, Naive RAG vs agentic memory | PARTIAL (main body plus key appendices; A.2–A.5, C, D.1–D.6, E, G only skimmed with grep) | adopt_patterns | high |
| intake-3489 | arXiv 2605.04897, Storage Is Not Memory (True Memory) | FULL | adopt_patterns | high |

## intake-3486: Tardigrade code audit (bears_on intake-3443)
- **OpenAI chat-completions / llama-server: unverified.**
  - The `openai-chat-completions` protocol maps to provider `openai-compat` (`packages/model/src/providers/directory.ts:44`). The implementation is the external package `@tardie/ai-openai-compat 4.1.2-clavia.0`, from the clavia-labs Effect fork. It is not in this repo.
  - The repo never mentions llama, ollama, vllm or local servers.
  - The only route to a local server is a configurable `baseUrl` / `apiUrl` (`model/src/host.ts:64-65`).
- **SQLite/FTS5 schema: confirmed** (`platform/src/shared/log-search.ts`).
  - The search index is a virtual table `experimental_log_search_v2_<digest(actor,tokenizer)>`, created as `fts5(type UNINDEXED, text, tokenize=unicode61|porter unicode61|trigram)`.
  - It is built lazily and incrementally from `experimental_events(actor,seq,event)`: batch size 64, at most 4096 events per call. Progress is kept in `experimental_log_search_index`.
  - Results are ranked by `bm25()`, and snippets are capped at 64 tokens (the FTS5 limit).
  - Default log policy: 20 results, 4096 characters per record, 24 snippet tokens.
  - Read-only SQL recall runs in a WASM SQLite sandbox with `query_only`, `trusted_schema=OFF`, an authorizer and a `sqlite3_stmt_readonly` gate.
- **"Log compaction" is narrowed: it is context compaction.**
  - `agent/src/atoms/compact.ts` requests an LLM summary once estimated tokens reach 0.8× the context window. It estimates at 4 characters per token, re-anchored to the provider's reported usage when available.
  - It keeps a tail of at most 0.5× the window and only cuts where no tool call is left unanswered. Tool output is clipped at 10k tokens; at most 512 messages are kept.
  - **The raw journal is never compacted** and stays searchable.

## intake-3487: AMB dataset (bears_on intake-3443)
- The card lists predictions, grades, token/cost logs and tool-call trajectories (licence MIT).
- **The premise is narrowed:** the card has no precomputed tool-hop counts or token budgets. Both have to be derived from the trajectories (`audit/`, `query_traces/`) and the usage logs.
- `base_journals/` (SQLite) and the raw reader prompts are excluded, so retrieval cannot be replayed.

## intake-3488: Raw-RAG (bears_on intake-3457)
- Raw-RAG is first in 6 of 7 benchmark–model settings, beating the best agentic memory system by 0.13–5.53 points. The margins are within noise on LoCoMo and LongMemEval and real on MemoryAgentBench.
- **Mem0 mutation audit:** switching Mem0 to append-only ADD/NONE (no UPDATE/DELETE) raises LoCoMo from 67.36% to 69.42%.
- **Retrieval design:** 256-token windows with 32-token overlap, dense top-128, then a cross-encoder picks the top 15.
  - Removing the reranker costs 3.92 points (p_Holm = 0.0012). It is the only component with a significant effect.
  - Chunk sizes from 128 to 1024 and final k from 5 to 60 make no significant difference.
- **Memory-management add-ons all hurt:** atomic facts −19.62, summaries −5.81, graph expansion −5.78.
- **Why it works:** Raw-RAG has the highest evidence coverage (45.29% / 76.35%), and complete transformed stores still trail raw evidence by 7.58–29.38 points.
- **Caveats:**
  - Dense retrieval only, with no BM25/FTS5 arm.
  - Results depend heavily on the reader: GPT-4o-mini gets 1.83% on MEME cascades versus 82.32% for DeepSeek-V4-Flash.
  - Run on a laptop (i9-13900HX + RTX 5070 Ti) with API readers.
  - Offline conversational QA only.

## intake-3489: True Memory, an SQL/FTS5 raw-log arm (bears_on intake-3457)
- **Design:** one SQLite file holds the messages verbatim, an FTS5 (BM25) index and a 256-d sqlite-vec index. Results are fused with RRF (k=60) and reranked with a cross-encoder (top-100 → top-10). The Pro tier adds HyDE query expansion (+1.0 pp).
- **LoCoMo:** 93.0% (3-run mean). This uses a lenient semantic-match judge, so only the rankings are comparable across systems. It equals 99.9% of the full-context oracle at about one-fifth the cost per correct answer.
- **BM25 alone scores 80.45%**, below dense RAG at 86.17%. FTS5 should be one leg of a fused pipeline, not the only retriever.
- The 56-configuration grid spans only 3.2 pp, and the ablations ran on v0.4.0 while the headline result is v0.6.0.
- **Unmeasured parts:** the encoding gate is disabled in all benchmarks, and the L0/L4/L5 layers are never ablated individually.
- **Weak spots:** event ordering scores 19.5% on BEAM-1M and 5.0% on BEAM-10M.

## Performance principles and dual-hardware fit
| Principle | EPYC 9655 (Zen 5, AVX-512, NPS4) | MI210 (gfx90a wave64, 64 KB LDS, no FP8/FP4) |
|---|---|---|
| FTS5/BM25 lexical arm, append-only journal | Native: single-threaded SQLite per query, pinned to a quarter-box core set, not bandwidth-bound | Not applicable |
| Dense ANN over 256-d vectors (sqlite-vec / flat) | Native: an AVX-512 dot product over at most 1e5 windows is sub-millisecond | Possible, but PCIe round-trips outweigh the gain; keep on CPU |
| Cross-encoder rerank of 128 candidates (MiniLM 22M → Qwen3-Reranker-4B) | Edge-size models are fine; a 4B reranker is compute-bound | **Best fit:** bf16 MFMA, one batch per query, fits easily in 64 GiB |
| HyDE expansion / compaction summary (generator call) | Possible with small CPU models | Preferred: a small fast-decode model |
| No FP8 or FP4 path is needed anywhere | — | No penalty from the missing FP8/FP4 MFMA |

## Per-claim ledger
| Entry | CONFIRMED | PARTIAL | OVERTURNED |
|---|---|---|---|
| 3486 | 0, 1, 3, 4 | 2 (context compaction, not log compaction) | none; the brief's llama-server premise is unverified (not one of the key claims) |
| 3487 | 0–4 | none (the hop-count/budget premise is narrowed in the corrections) | none |
| 3488 | 0–8 | none | none |
| 3489 | 0, 1, 3–9 | 2 (lenient judge) | none |

## Derived actionables
| ID | Action | Disposition |
|---|---|---|
| D4-W2E-01 | Prototype a raw-session-log recall arm: SQLite journal, lazy FTS5 index with bm25, and a read-only SQL tool (Tardigrade pattern) | monitor |
| D4-W2E-02 | Test `@tardie/ai-openai-compat` tool-calling against llama-server before any reuse | monitor |
| D4-W2E-03 | Fetch the AMB archives and derive tool-hop and token-spend distributions for intake-3443 | monitor |
| D4-W2E-04 | Make Raw-RAG (256/32, top-128 → rerank top-15) and an FTS5/BM25 variant mandatory baselines in the intake-3457 / REPL-retrieval eval, reporting coverage and utilization | immediate |
| D4-W2E-05 | Place the reranker on MI210 (bf16) and keep the index/FTS5 on EPYC | knowledge_only |
| D4-W2E-06 | Add a hybrid FTS5 + dense, RRF k=60, rerank arm, with HyDE ablated separately | monitor |

## Dive-surfaced sources
| Source | Bears on | Recommend | What it settles |
|---|---|---|---|
| github.com/clavia-labs/effect `CLAVIA_PATCHES.md` | 3486 | ingest-and-dive | Whether openai-compat tool-calling works with llama-server |
| tardigrade.sh/notes/bitter-lesson-agent-memory | 3487 | ingest-and-dive | The headline claims these archives back |
| arXiv 2608.12888 (ReFind) | 3457 | ingest-and-dive | Agent-driven lexical search over raw logs vs dense + rerank |
| arXiv 2605.12477 (MEME) | 3488 | ingest-and-dive | How well local readers reconstruct state (deletes, cascades) |
| github.com/buildingjoshbetter/TrueMemory | 3489 | ingest-and-dive | Exact DDL, RRF weights and per-stage latency |

**What not to overclaim.**
- Tardigrade has not been shown to work with llama-server.
- Its compaction is context summarisation, not log compaction.
- Raw-RAG's win is limited to offline QA with strong readers.
- True Memory's absolute 93.0% comes from a lenient judge, and its cognitive layers are unablated.
- BM25 alone trails dense retrieval.

Artifact audit: clean
