# Stage-2 dive w0m — run intake-20261225-dec25 (policy stage2-quality/v1)

Grounding views: epyc-orchestrator-main @ 64cabac49, epyc-root-main @ 1cccfaf3c. Taken together, the three entries describe one memory stack: write-time structure (MemoraX W1), test-time programmatic retrieval (Hatchery RLM), and transport-level context compression (lean-ctx).

<!-- ENTRY: intake-4590 -->
## intake-4590 — Hatchery: Generating retrieval algorithms at test time (RLM over raw logs)

**Verdict:** adopt_patterns · **Relevance:** high · **Verification:** dive-verified (HTML anchor)

**Mechanism.** The essay follows up the author's earlier argument that agents should run SQL over raw, uncompressed logs instead of relying on eagerly compressed memory stores. Here the SQL tools are replaced by a recursive-language-model (RLM) interface. Both arms read the same SQLite file. It holds an `events` table (48,105 rows, ~46.5M tokens, 800 sessions) with an FTS5 index and a sqlite-vec 1024-d cosine index (Qwen3-Embedding-0.6B), plus a `sessions` table of 2–3-sentence gpt-oss-120b summaries with its own FTS5 and vector indexes. The vanilla arm calls `log_query`/`log_search`/`log_vec_search`, and the raw rows land in the root context. The RLM arm instead gets one `execute` tool into a stateful JS REPL. That REPL has `threads.query(sql)`, `infer.run(prompt,{schema})` (schema-constrained structured output from a Hydrogen sub-model) and a persistent `state` dictionary. The important change is the distillation boundary: rows are sliced by deterministic code and compressed by parallel `Promise.all` sub-calls before anything reaches the root window.

**Results.** On Letta Frontier Memory (15 transfer-heavy tasks; 12 deterministic verifiers and 3 rubric judges; binary scoring; 45 trials per arm over 3 runs), mean Pass@1 rises by 8.9 points for Hydrogen (55.6→64.4), 15.6 for Opus 5.5 (55.6→71.1) and 6.7 for Neon (68.9→75.6). Per-task cost stays essentially flat ($0.80→$0.81, $7.71→$7.70, $2.67→$2.60), so this is a pure frontier shift rather than buying accuracy with spend. Root-context memory tokens fall 40%, 20% and 35% respectively, while 96.8K–1.56M median tokens are staged off-context. A median of 23 sub-calls does the distillation. The two qualitative wins show the "algorithm emerges at test time" thesis concretely. Neon learned that the user states cross-repo rules in wrap-up messages and then issued style-shaped synthetic vector queries. Opus split prior sessions into accepted and rejected runs and diffed their final steps.

**Caveats.**
- With only 15 tasks, one task flip is worth about 6.7 points. The Neon gain is exactly one task-equivalent, and the whiskers are wide.
- The RLM system prompt explicitly coached map-reduce with `state` and `Promise.all`, and no prompt-swap ablation is reported, so some of the gain may come from the coaching rather than the architecture.
- Hydrogen and Neon costs are token counts priced at Gemini 4 list rates, not billed cost.
- The quoted "median of 37.3K tokens" does not reconcile cleanly with the per-model root medians in figure-10. I marked that claim PARTIAL.

**Stack mapping.** Our orchestrator already owns every primitive:
- `LLMPrimitives.llm_batch` takes a shared `json_schema` (the analog of infer.run with a schema plus Promise.all).
- REPL state and `result_handle_store` hold off-context intermediates.
- `src/trace/store.py` creates an `event_fts` FTS5 table over trace events.
- `orchestration/repl_memory/raw_log_hybrid.py` already implements FTS5 plus dense retrieval with RRF k=60, reranking, and tombstone/abstention semantics.

What is missing is the composition. There is no read-only programmatic SQL handle over the trace store inside the REPL namespace, and no session-summary tier for coarse-to-fine narrowing. This is a wiring and evaluation job, not a new subsystem.

**Hardware analysis.** The economics only work if sub-calls are cheap and highly parallel. On our box the analog of Hydrogen is a small local model. On the EPYC 9655 (96 Zen 5 cores, AVX-512 VNNI, ~460 GB/s across NPS4), a 1–4B INT8/Q4 worker batch can run as NUMA-pinned instances, one per quadrant, so 23 fan-out calls of a few thousand tokens each become a prefill-bound burst that the CPU can absorb without touching the GPUs. The root model stays on the 2× MI210 (gfx90a, BF16/FP16 MFMA, 64 GB HBM2e each). Cutting root-context memory tokens by 20–40% directly shortens prefill on the GPU, where attention cost scales with context. SQLite FTS5 and sqlite-vec queries over tens of millions of tokens are I/O- and cache-bound, so they fit comfortably on NVMe RAID0 plus the page cache. The REPL fan-out therefore maps onto CPU workers in parallel with GPU root decode, which is the CPU+GPU split we already run experimentally.

**Actionables.**
- **W0M-A1 (high):** expose a read-only SQL handle over the trace SQLite inside the REPL. Run an RLM map-reduce arm (`llm_batch` with `json_schema`) against the direct trace MCP tools on convention-transfer tasks mined from our own session traces. Measure pass rate, root-context memory tokens and wall time.
- **W0M-A2 (medium):** add a session-summary tier arm to `run_local_memory_eval`.
- **Wave-1 expansion:** the published frontier-memory setup, which lets us check the prompts and port the harness.

<!-- ENTRY: intake-4591 -->
## intake-4591 — MemoraX W1: dedicated memory writers (arXiv 2612.37536)

**Verdict:** worth_investigating · **Relevance:** medium · **Verification:** stage1-unverified (retained PDF, unanchored custody). I quote numbers verbatim from the PDF text for traceability, but they are not to be promoted into plans as verified proof.

**Mechanism.** W1 turns memory writing into a dedicated model task on Qwen3.5-9B. Each record has five fields:
- `bucket_type` — the semantic category.
- `subject_key` — the entity, which guards against misattribution.
- `predicate_key` — the relation.
- `text` — a self-contained fact with its temporal and conditional qualifiers kept.
- `source_ids` — provenance pointing at the evidence message ids.

The protocol is add-only. The writer sees `history_turns` plus `current_turn`, emits only increments grounded in the current turn, and never overwrites, deletes, deduplicates or reads the existing bank; lifecycle is pushed above the writer. Training has two stages:
1. Full-parameter SFT (Eq. 1, response-token cross-entropy) on multi-route, history-aware windows, including empty targets so the model learns when not to write.
2. Two sequential GRPO phases with one composite reward. A frozen answer model reads a single candidate memory set and answers that chunk's hidden questions. A frozen judge scores the answers in [0,1]. A length penalty relative to the source chunk length is subtracted. The first phase relaxes the penalty (Quality Writer); the second, starting from Quality, strengthens it (Efficient Writer).

The reward questions are built carefully. Retention questions cover details (W1), attribution (W2) and state/time (W3). Omission questions get paired present/removed checks. Any question that earns credit against an *empty* memory is discarded as leakage.

**Results.**
- **Internal sets (298 chunks, 600 questions):** SFT scores 76.68 QA at 32.2% storage, Quality 92.49 at 100%, and Efficient 89.36 at 47.9%. That is −52.1% storage for −3.13 QA, about 0.6 QA points per 10 points of storage saved. Figure-6 shows that compressing after expanding beats growing from a short SFT model at equal storage. Schema/source-ID format validity stayed above 99%.
- **Private MemBench:** Quality 75.54 and Efficient 71.78, against 56.54 for the base model on the same harness and 64.99 for the best external system (EverMemOS). Compression hurts multi-hop (−5.19) and temporal (−6.85) first and leaves personalization intact. ICL & rules is the weakest category for every system.
- **Public benchmarks:** Quality leads six of eight and Efficient leads Travel and Shop. Margins are thin on BEAM-1M and Shop, where the base writer is already competitive.
- **Small writer:** a 0.8B writer reaches about 90.4% of the 9B writer's overall score.
- **Single-model unification:** directional DPO followed by dual-teacher distillation gives one model that switches modes by prompt; prompting alone could not change output length.
- **Weights:** not released; access is through API credits only.

**Caveats.** MemBench is private and was used for model selection. Every result is a system-level score under one fixed answer model and judge. Exact reward weights, group size and KL coefficient are not disclosed.

**Stack mapping.** This is the write-side complement to Hatchery's read-side argument. Hatchery says to keep raw logs and generate retrieval at test time. W1 says that when you do write distilled memories, give them a subject/predicate structure and `source_ids` so a retriever can jump back to raw evidence. Our `memory_record.build_work_payload` has no provenance or subject/predicate keys. `RawLogHybridStore` already supplies the tombstone and cascade lifecycle that W1 leaves out of scope.

**Hardware analysis.** Running a 9B writer offline is trivial on one MI210: BF16 weights are about 18 GB of the 64 GB of HBM2e, the hardware lacks FP8 but doesn't need it, and the second card can take the frozen answer/judge role during a local GRPO replication. The 0.8B result is more interesting. It is a CPU-resident writer: on Zen 5 with AVX-512 VNNI INT8, a sub-1B model writes asynchronously on a few pinned cores per NPS4 node without contending with GPU serving. A training replication fits Colab (A100-80GB or RTX PRO 6000 at 102 GB) within the 24-hour cap for the 0.8B scale; the 9B scale with group rollouts and an external judge is the costlier option, but cost is not grounds to decline.

**Actionables.**
- **W0M-A3:** prototype five-field records with `source_ids` set to trace event ids, validated before write.
- **W0M-A4:** extend the MEME eval with retention and omission questions plus the empty-memory leakage filter.
- **Monitor:** a GRPO small-writer run, gated on A3 and A4 existing to supply the reward signal, or on MemoraX releasing weights.

<!-- ENTRY: intake-4592 -->
## intake-4592 — lean-ctx (oplane fork of yvgude/lean-ctx)

**Verdict:** monitor · **Relevance:** medium · **Verification:** dive-verified (raw README anchor), with the GitHub page and LICENSE extras inspected.

**Mechanism.** lean-ctx is a single Rust binary that interposes between an agent and the repo/CLI along two paths. A shell hook rewrites noisy command output using 90+ per-tool patterns. An MCP server exposes 49 `ctx_*` tools, including 10 read modes (`full`, `map`, `signatures`, `diff`, …), cached re-reads that return a short reference (the README says about 13 tokens), a CCP session store that persists tasks, facts and decisions across chats, and an HTTP mode (Streamable HTTP MCP plus `/v1/tools/call`). It is Apache-2.0 with MIT-origin portions, and telemetry is off by default. The fetched page shows a small fork (45 stars, 4 forks) of the upstream yvgude project.

**Claims assessment.** The headline 60–95% reduction (99% on cached reads) is a vendor range; the supporting BENCHMARKS.md was not in the fetched artifacts, so I graded it PARTIAL. The steering note's "tree-sitter AST compression across a fixed language count" does not appear in the README, the GitHub page raw or the LICENSE, so it is NOT-FOUND. It may be described in ARCHITECTURE.md, which would need an upstream expansion.

**Stack mapping.** Most of the value proposition is already native:
- `src/tool_output/compress.py::compress_tool_output` implements per-command compressors for pytest, git and builds. It claims 60–90% and is wired into both the Claude Code PostToolUse hook and the REPL pipeline before spill.
- `src/tool_output_compressor_mcp.py` exposes a compressed-bash MCP surface.
- `EpisodicStore` plus REPL `remember()` cover cross-session state better than CCP.

Adding lean-ctx as a second layer would stack two compressors on the same stream and make savings attribution impossible. The two genuinely new mechanisms are (a) skeleton/signature read modes for source files, which have no counterpart in the REPL file tools (`code_search` is lexical, `FrecencyStore` only ranks), and (b) content-hash re-read elision.

**Hardware analysis.** Compression here saves tokens at prefill. On the MI210 root model, each 10K tokens removed from a coding turn removes the matching attention and KV-cache work in HBM. On CPU-served workers, prefill is the dominant cost on Zen 5, so map-mode reads benefit CPU lanes most. The tool itself is a native Rust binary with negligible CPU cost. The `curl | sh` installer is a hygiene issue rather than a blocker: build with `cargo install` from source inside the sandbox.

**Actionables.**
- **W0M-A5 (low):** sandboxed A/B of map and signatures read modes against full reads on epyc-orchestrator tasks, measuring tokens and task success. Build a native skeleton read mode only if the savings survive without regressions.
- **Recheck:** upstream source for the tree-sitter/language claim if the fork diverges.
