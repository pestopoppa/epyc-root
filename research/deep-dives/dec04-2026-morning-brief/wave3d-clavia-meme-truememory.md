# Wave 3D: Clavia patches, MEME evolving memory, TrueMemory README (Dec 4, 2026)

Lane head: `5c00afcea55ad5593770f39084647bcb210fd2de` · wave `wave3` · shard `wave3d` · JSON: `/mnt/raid0/llm/tmp/dive-dec04-2026/wave3_shards/wave3d.json`

All 23 claim anchors pass `check_quote.py` (found=true, numeric_ok=true).

| Entry | Source | Read | Verdict | Relevance | Bears on |
|---|---|---|---|---|---|
| intake-3500 | clavia-labs/effect `CLAVIA_PATCHES.md` (base effect@4.1.2 `506eef143b`) | FULL | adopt_patterns | medium | intake-3486 |
| intake-3501 | arXiv 2605.12477v3, MEME (full HTML including all appendices) | FULL | adopt_patterns | high | intake-3488 |
| intake-3502 | TrueMemory README (main) | FULL | worth_investigating | medium | intake-3489 |

## intake-3500: Clavia provider patches (bears_on intake-3486)
- **Confirmed openai-compat behaviour:**
  - If the stream sends `[DONE]` with no prior `finish_reason`, the call fails with a retryable `NetworkError`.
  - `n≠1` is rejected before the request is sent (`InvalidRequestError`). A streamed choice index other than 0 fails with `InvalidResponseError`.
  - If a tool call's arguments do not parse, no `tool-call` part is emitted. On a `length` finish the error is dropped; otherwise it is raised after the finish part, so usage is still recorded.
  - Tool messages carry text only. Files in a tool result are moved into a user message that follows the tool-result batch.
- **Overturned premise:** this document does not settle llama-server compatibility.
  - It contains no mention of llama-server or any local server. `grep llama` returns 0 hits, and the one "local" hit is Bedrock's "Local request validation".
  - Its validation is unit tests only.
  - D4-W2E-02 therefore stays open.
- **Takeaway:** the failure semantics are good to copy into our own client hardening. A length-truncated tool call being silently dropped is a hazard worth logging.

## intake-3501: MEME (bears_on intake-3488)
- **Setup:** six systems across three paradigms. 100 DAG-generated episodes of about 35K tokens each, 684 questions. gpt-4.1-mini is used for both memory operations and answering. Cascade, Absence and Deletion are scored with a trivial-pass filter.
- **Dependency reasoning collapses:** average Cascade 0.03, Absence 0.02. BM25 scores ER 1.00 but Del 0.27, Cas 0.02, Abs 0.00. The best Overall is MD-flat at 0.42.
- **Where it fails:**
  - The rule is retrieved in 100% of knew-but-failed cases, so every retrieval-side loss is a missed change event.
  - At k=20/40, 45% of Cascade failures and 83–86% of Absence failures are answering failures.
- **Interventions that do not fix it:**
  - Prompt optimisation (SIMBA).
  - A larger top-k.
  - Sonnet 4 as the answering model (Cas 0.03→0.02).
  - Removing filler.
- **Only partial closure:** MD-flat with Opus 4.7 as its internal model reaches Cas 0.32 and Abs 0.60.
  - It writes explicit `Contingency:` entries.
  - On an upstream change it applies the rule (Strategy A). With no rule, it removes dependents and flags them for reconfirmation (Strategy B).
  - Costs: ER drops 0.95→0.60, Tracking 0.70→0.20, and cost is 23.5× baseline.
  - A three-seed rerun with a Sonnet 4.6 answerer gives Cas 0.38±0.11 and Abs 0.43±0.02.
- **Tasks are solvable:** the gold-facts ceiling is 0.91 overall with Opus 4.7. For gpt-4.1-mini the ceiling is only Cas 0.74 / Abs 0.37.
- **Correction to wave2e:** the figures "GPT-4o-mini 1.83% vs DeepSeek-V4-Flash 82.32% on MEME cascades" do not come from MEME. MEME never tests those readers.
  - They come from intake-3488's own rerun.
  - 82.32% is far above every raw-retrieval Cascade score in MEME (≤0.04 at every k), so the protocols must be reconciled (D4-W3D-05).

## intake-3502: TrueMemory README (bears_on intake-3489)
- **Overturned premise:** the README has no FTS5 or sqlite-vec DDL, no RRF weights and no per-stage latency (grep CREATE/fts5/sqlite-vec/rrf = 0). Its only latency figure is an aggregate "under 200ms".
- **New relative to intake-3489:**
  - Tier sizes: Edge uses an 8 MB embedder and a 22M reranker; Base and Pro use a 600 MB embedder and a 149M reranker.
  - BEAM-10M scores 65.0%.
  - The eval uses GPT-4.1-mini to answer and a GPT-4o-mini judge with 3× majority vote.
  - Telemetry is on by default (opt out with `TRUEMEMORY_TELEMETRY=off`).
  - Licence is AGPL-3.0, so we can reuse patterns only, not code.
- **No comparison possible yet.** Our side, `strategy_store.py` (epyc-orchestrator `0c9aea3e`), uses:
  - an FTS5 index with `content=''`, `tokenize='porter unicode61'`, ranked by BM25 `rank`;
  - FAISS;
  - RRF with k=60.

  TrueMemory's side needs source and docs (D4-W3D-06).

## Performance principles and dual-hardware fit
| Principle | EPYC 9655 (Zen 5, AVX-512, NPS4) | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4) |
|---|---|---|
| Treat a stream that ends without `finish_reason` as a retryable transport failure (Clavia) | Client-side; catches mid-stream llama-server crashes | Same; catches HIP/OOM aborts mid-stream |
| Propagate at maintenance time into consolidated state (MEME K.2) | Retrieval (FTS5/FAISS) is CPU-trivial. Consolidation is prefill-bound: about 223K input tokens per 35K-token episode for MD-flat×Opus (Table 6) | Good home for a batched consolidator model off the critical path (bf16, 64 GiB HBM) |
| Trivial-pass filter in memory evals | Eval hygiene, independent of hardware | Same |
| Cross-encoder reranker, 149M (TrueMemory) | Feasible with VNNI int8/bf16, but competes with decode for DDR5 bandwidth | Better fit for top-100 pair scoring in bf16 (matches D4-W2E-05) |
| SQLite FTS5 / sqlite-vec single file | Bound by single-thread latency; pin to a quarter-box | Not applicable |

No kernel, tiling or quantisation content appears in any of the three sources.

## Per-claim ledger
| Entry | # | Claim (short) | Status | Correction |
|---|---|---|---|---|
| 3500 | 0 | Two packages, four providers patched | CONFIRMED | unaffected |
| 3500 | 1 | `[DONE]` without finish_reason → retryable NetworkError | CONFIRMED | unaffected |
| 3500 | 2 | n≠1 rejected; choice index ≠0 fails | CONFIRMED | unaffected |
| 3500 | 3 | Deferred tool-parse errors, dropped on `length` | CONFIRMED | unaffected |
| 3500 | 4 | Text-only tool messages; files moved to user message | CONFIRMED | unaffected |
| 3500 | 5 | Unit tests only; no llama-server run | CONFIRMED | narrowed (the llama-server question remains open) |
| 3501 | 0 | Cas 3% / Abs 2% average | CONFIRMED | unaffected |
| 3501 | 1 | BM25 ER 1.00, Del 0.27, Cas 0.02, Abs 0.00 | CONFIRMED | unaffected |
| 3501 | 2 | Rule retrieved in 100% of failures | CONFIRMED | unaffected |
| 3501 | 3 | MD-flat×Opus Cas 0.32 / Abs 0.60 | CONFIRMED | narrowed (20 episodes; seed rerun Abs 0.43) |
| 3501 | 4 | ER 0.95→0.60, Tr 0.70→0.20, about 23× cost | CONFIRMED | unaffected |
| 3501 | 5 | Gold ceiling 0.91 with Opus 4.7 | CONFIRMED | unaffected |
| 3501 | 6 | Task-specific prompt fixes answering-stage failures only | CONFIRMED | unaffected |
| 3501 | 7 | Absence would inflate to 0.63 without the trivial-pass filter | CONFIRMED | unaffected |
| 3501 | 8 | Answering-model swap: Cas 0.03→0.02 | CONFIRMED | unaffected |
| 3502 | 0 | Pro LoCoMo 93.0 / LME 92.0, AGPL | CONFIRMED | unaffected |
| 3502 | 1 | GPT-4.1-mini answers, GPT-4o-mini judge with 3× vote | CONFIRMED | unaffected |
| 3502 | 2 | Embedder 8 MB / 600 MB | CONFIRMED | unaffected |
| 3502 | 3 | Reranker 22M / 149M | CONFIRMED | unaffected |
| 3502 | 4 | BEAM-10M 65.0% | CONFIRMED | unaffected |
| 3502 | 5 | Only an aggregate <200 ms; no DDL, RRF or per-stage figures | CONFIRMED | overturned (the wave2e surfacing premise) |
| 3502 | 6 | Telemetry on by default | CONFIRMED | unaffected |
| 3502 | 7 | Base is the strongest offline tier; HyDE needs an API key | CONFIRMED | unaffected |

## Derived actionables
| ID | Action | Disposition | Owner |
|---|---|---|---|
| D4-W3D-01 | Audit the orchestrator's streaming client for the two Clavia failure semantics: a stream with no `finish_reason` should be retryable, and `length`-truncated tool calls should be logged as a distinct outcome | monitor | orchestrator-client-robustness |
| D4-W3D-02 | Keep D4-W2E-02 open: run a live llama-server smoke test of `@tardie/ai-openai-compat` | monitor | intake-3486 follow-up |
| D4-W3D-03 | Add a MEME Del/Cas/Abs slice (with the trivial-pass filter) to the intake-3457 eval, run with local readers | monitor | intake-3457 REPL retrieval eval |
| D4-W3D-04 | strategy_store design note: store dependency rules as their own rows; on a change, re-derive dependents, or flag them for reconfirmation when there is no rule | knowledge_only | autopilot strategy-store |
| D4-W3D-05 | Reconcile intake-3488's 82.32% MEME-cascade figure with MEME's protocol | immediate | research-intake dec04 |
| D4-W3D-06 | Fetch TrueMemory's source, `docs/architecture.md` and `BENCHMARK_RESULTS.md`, then diff its DDL, RRF and latency against `strategy_store.py` | monitor | intake-3457 REPL retrieval eval |

## Dive-surfaced sources
| Source | Bears on | Recommend | What it settles |
|---|---|---|---|
| github.com/clavia-labs/effect `packages/ai/openai-compat` + `ProviderStreams.test.ts` | 3486 | ingest-and-dive | How SSE `tool_calls` deltas are accumulated, which decides llama-server compatibility |
| seokwonjung-jay.github.io/meme-eval | 3488 | ingest-and-dive | The scoring harness, needed to reproduce MEME locally and reconcile the 82.32% figure |
| github.com/coleam00/claude-memory-compiler | 3501 | decline | Worst file agent (Overall 0.10, $1.39/ep); nothing to transfer |
| TrueMemory `docs/architecture.md` | 3489 | ingest-and-dive | Layer definitions, fusion weights, DDL |
| TrueMemory `benchmarks/locomo/BENCHMARK_RESULTS.md` | 3489 | ingest-and-dive | Per-query latency to check the <200 ms claim |

**What not to overclaim**
- Clavia has not been verified against llama-server.
- MEME's partial closure comes from one model on a 20-episode, synthetic, English-only DAG, and it costs verbatim recall.
- The TrueMemory README says nothing about its schema or fusion weights, and "<200 ms" is not a measurement broken down by stage.

Artifact audit: clean
