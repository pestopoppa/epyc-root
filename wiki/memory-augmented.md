# Memory-Augmented Systems

**Category**: `memory_augmented`
**Confidence**: verified
**Sources**: 72 (68 + 4 added 2026-11-19) native document references (source review 2026-10-07); sweep 2 (2026-10-20) added sources listed in the first Compiled Update

## Compiled update — 2026-11-27: Content-verified harness replay and raw-episode retrieval

- **HoMe and ReMe.** Versioned harness candidates and session-boundary snapshots let the evaluator locate failures in construction, maintenance, retrieval, or answer use. ReMe verifies the reviewed archive SHA-256 for reuse, compares shared case/query IDs, and reports coverage separately. The default BEAM split can overlap training and the reported independent BEAM-1M comparison requires explicit split selection. The paper's held-out LongMemEval-S score rose from 0.888 to 0.916 while raw query tokens fell from 43.9K to 17.9K. Those counts omit search economics and KV-cache accounting. [intake-3015#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3015.md), [intake-3022#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3022.md).
- **MGMem.** Mention incidence supports traceable retrieval of original episodes, with embedding and parsing costs even when indexing uses zero generative calls. The paper's overall LongMemEval-S score trails its lexical and hybrid controls. The public release uses a first-mention subject heuristic and scores whole-pool similarity before subject prioritization. Derived provenance is episode-level and its spaCy path leaves parse timing unset, which the caller stores as 0.0. The filed replay keeps answer budget fixed and measures wall time, all-gold evidence recall, evidence provenance, and temporal errors. [intake-3018#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3018.md), [intake-3024#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3024.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Latest source review — 2026-10-07

## Source References

- [Engram conditional memory](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) — sweep 2 (2026-10-20)
- [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) — sweep 2 (2026-10-20)
- [Conversation stack](../handoffs/active/speech-and-multimodal.md) — sweep 2 (2026-10-20)
- [Checkpoint transport](../docs/reference/signed-checkpoint-payload-transport.md)
- [REPL maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity)
- [UTM conformance](../docs/reference/utm-synthetic-conformance-contract.md)
- [trace owner](../handoffs/active/memory-program.md#track-unified-trace-memory-service)
- [Episodic memory integrity](../handoffs/active/memory-program.md)

## Source References

- [Unified Trace / Memory Service](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — UTM-V1…V6 shadow schema, verifier, distiller, credit, and lifecycle matrix
- [Context-Folding](../handoffs/active/context-and-token-economy.md) — CF-AM-1 matched parallel-gist versus folding/raw-evidence comparison
- [REPL Session Memory](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) — durable session ownership and uncertain-side-effect recovery requirements
- Intakes 1008/1015, 1017/1018, and 1022/1023 in [the research index](../research/intake_index.yaml) — Cognitive Workspace, ActiveMem, VerMem, Mem0, and Memory-R1 claim ledgers

## Summary

Memory-augmented systems are the learning infrastructure that allows the EPYC orchestrator to improve across requests and sessions. The project implements a 3-store memory architecture: an episodic store (FAISS+SQLite) that records per-request outcomes with Q-value weighted retrieval for routing decisions, a strategy store (FAISS+SQLite) that holds LLM-distilled insights from autopilot trials for species proposal guidance, and a skill bank that accumulates reusable task-solving patterns with Q-value weighted selection. These stores are backed by MemRL -- a reinforcement learning system that trains routing Q-values from 3-way evaluation comparisons, updates reward signals based on task outcomes, and uses MLP+GAT classifiers trained on accumulated memories once 500+ entries exist.

The deep-dive research reveals a fundamental design tension in agent memory systems. MemAgent (intake-156, ByteDance/Tsinghua) demonstrates that RL-trained compaction can maintain 70-80% accuracy across 437.5x context extrapolation (8K training to 3.5M test) using a fixed 1,024-token memory buffer with complete overwrite at each segment. The key mechanism is Multi-Conversation DAPO training, where K segments produce K independent conversations but reward comes only from the final answer, with advantage broadcast uniformly. The 14B MemAgent beats 32B QwenLong-L1 at all context lengths, proving that learned memory management can substitute for raw context capacity. However, the sequential processing bottleneck (K inference calls, no parallelism) makes direct adoption infeasible on CPU: a 100K document would take ~24 minutes at EPYC 9655's inference speed, and 3.5M would take ~14 hours.

The broader research landscape (15 intake entries) maps a rich design space for agent memory. The foundational tension is between raw storage (lossless but inert -- all messages verbatim, no curation) and derived storage (compact but drifting -- LLM extracts and summarizes, introducing information loss and semantic drift). Neither works alone. The nine-axis design space from intake-316 provides the analytical framework: write triggers (every turn vs threshold vs explicit), storage backend (flat file vs SQLite vs vector DB vs knowledge graph), retrieval mode (always-injected vs hook-driven vs tool-driven), curation policy (append-only vs LLM-curated vs rule-based), forgetting policy (none vs recency vs importance-weighted), and four more axes. The EPYC system occupies a distinctive position: derived storage with RL-trained curation (Q-value weighting), FAISS vector retrieval with keyword fallback, importance-weighted forgetting via Q-value decay, and hook-driven injection at routing and proposal time.

Two high-relevance entries point toward concrete next steps. MemPalace (intake-326) achieves 96.6% LongMemEval R@5 -- the highest published result for zero-cost offline memory -- using a hierarchical palace architecture (wings for projects/people, rooms for topics, drawers for raw verbatim content) with ChromaDB semantic search on unsummarized text. The key finding: metadata filtering by wing/room provides 34% retrieval improvement over flat search, suggesting that the EPYC strategy store would benefit from hierarchical organization (by species, by optimization target, by model tier) rather than flat FAISS search. Lossless Claw (intake-140) and CMV (intake-141) both demonstrate DAG-based context management that preserves all messages verbatim while providing compact active contexts through hierarchical summarization -- a pattern directly applicable to the orchestrator's context folding pipeline.

The connection between memory and the autopilot is especially significant. Before the strategy store and Evolution Manager were implemented, species operated statelessly: Seeder never read past trial outcomes, NumericSwarm used only Optuna's internal state, PromptForge built mutation prompts without past mutation outcomes, and StructuralLab did not consult experiment history. The experiment journal existed but was passive -- consumed only by the Controller's prompt template as flat text (last 20 entries). EvoScientist's finding that memory-augmented proposals dramatically outperform memoryless ones (ablation: -45.83 gap without evolution) motivated the strategy store implementation. Species now retrieve relevant past insights before making proposals via semantic search against the strategy store.

## Key Findings

### New Finding (2026-07-28) — An internally-consistent store can be completely wrong; the fix is a standing assertion, not a repair

- **The 22-day lesson is codified: nothing checked the store, so it rotted invisibly.** `check_episodic_integrity.py` now asserts the four properties the incident actually violated — index/id_map sync, `embedding_idx` round-trip, vector diversity per **distinct objective** (a row denominator flags healthy benchmark replay as collapse), and the decisive **semantic self-match** (re-embed a row's own objective, cosine against its stored vector — the one check internal consistency cannot fake: 0.9956 healthy vs 0.5505 during the incident). Wired into `health_check.sh` §6 (metadata-only, 0.23 s) and AutoPilot `cmd_start` as a fail-closed gate that retries through an embedder boot window then refuses. Validated against deliberately-broken stores — injected mis-resolution reproduces the incident signature (cosine 0.4372). Sources: [episodic-memory-integrity.md](../handoffs/active/memory-program.md) M-17, [progress 2026-07-28](../progress/2026-07/2026-07-28.md). `verified`
- **Fail-open embedder fallbacks are a store-poisoning class, and the guard belongs at the index boundary.** `use_fallback=True` is the default everywhere and every live site builds a bare `TaskEmbedder()`, so a BGE outage silently writes SHA-256 pseudo-vectors — measured 89.0% all-zero (float32 norm overflows to inf), 2.8% NaN (FAISS scores −inf, permanently unretrievable), 8.1% well-formed-but-meaningless. The well-formed slice defeats every metadata check and its only detector needed the embedders that were down. Guarantee now sits at `FAISSEmbeddingStore.add()` — the single function every vector passes to reach ANY index (episodic, SkillBank, StrategyStore) — plus exact hash-fallback detection at text-bearing chokepoints (a 0.99-cosine detector had a 45% false-positive rate; exact comparison has 0 over 3,000 live vectors). Sources: [episodic-memory-integrity.md](../handoffs/active/memory-program.md) M-17e-i/M-18. `verified`
- **The `distill_skillbank` autopilot surface never worked once** — wrong constructor kwargs plus a sync call of async `run()` meant every invocation since the action existed returned `{"status": "error"}`; separately its embed call used a nonexistent method, so even a working pipeline would have stored every skill unindexed, and it embedded a different text convention from what retrieval queries. Repaired, unified on one canonical `skill_embedding_text()`, smoke-tested zero-inference (MockTeacher: distill → dedup → store → indexed). Teacher policy: Claude CLI autonomous default, one-env-line shift to local. First real run is gated on fresh trajectories (readiness probe in the handoff; note **0 of 58,655 rows carry a `work` payload** — write sites never pass it, filed M-11a2). Sources: [episodic-memory-integrity.md](../handoffs/active/memory-program.md) M-11a. `verified`

### New Finding (2026-07-29) — Semantic integrity must be live, and health status must expose absent declared dependencies

- **The decisive semantic assertion is now a live, fail-closed health contract rather than a test-only repair.** The health path runs with the repository interpreter and requires a real semantic self-match; it cannot silently skip the check because an unrelated shell lacks dependencies. External Q-score updates also reject fallback/degenerate embeddings and require an exact normalized `(objective, task_type, action)` identity after FAISS candidate lookup. The live post-reload check reported `ntotal=id_map=58,749`, desync `0`, mapping round-trip `500/500`, and mean self-match cosine **0.9824** over 8 samples. This is strong integrity evidence, not a retrieval-value claim; the memory-on/off A/B remains open. Sources: [episodic-memory-integrity.md](../handoffs/active/memory-program.md) M-17j, [autopilot decision-plane audit](../handoffs/active/autopilot-program.md#track-autopilot-decision-plane-audit-2026-07-22), and [2026-07-29 progress](../progress/2026-07/2026-07-29.md). `verified`
- **A health view that omits a declared but state-missing service is a false negative.** The stack status now reconciles active manifest-declared non-optional services against launch state and emits `state-missing` with its observed healthy/unavailable condition; inactive warm roles remain excluded deliberately. Optional auxiliary services retain an explicit `unavailable_optional` row. This closes the audit's service-disappearance residual without claiming that an unavailable service is healthy or changing the production lineup. Sources: [episodic-memory-integrity.md](../handoffs/active/memory-program.md) M-17k, [2026-07-29 progress](../progress/2026-07/2026-07-29.md), and [Inference Serving](inference-serving.md). `verified`


### New Finding (2026-06-21) — Evidence-pruned reconstruction (MRAgent) is a second instance of the parked two-pass-retrieval pattern, not a new workstream

- **MRAgent's "active reconstruction" is the same evidence-conditioned retrieval family already parked on the KB-RAG handoff, approached from the pruning side.** MRAgent (intake-698, arXiv:2606.06036, Ji/Li/Hooi) replaces static "retrieve-then-reason" with a Cue-Tag-Content associative memory graph traversed by interleaving LLM reasoning with retrieval — iteratively exploring and pruning retrieval paths on intermediate evidence rather than fetching a flat top-k. This is the same self-correcting two-pass pattern recorded from agent-oss (intake-610): "evidence incomplete → gap-query → re-retrieve at a lower threshold," but realized as path-pruning instead of re-retrieval. It is logged as a **comparative datapoint** against `internal-kb-rag.md`'s parked note, and stays **deferred-pending-a-consumer-that-emits-an-incompleteness-signal** — no new K-track, no plan delta.
- **MRAgent's only transferable lever is token-cost discipline, not its accuracy headline.** Reported token consumption is ~118k vs 245k–3.3M for baselines, with LoCoMo/LongMemEval gains — but all numbers are **cloud-LLM-bound (Gemini-2.5-Flash / Claude-Sonnet-4.5) with NO CPU/local/quantized results**, and MRAgent actually **loses to Mem0 on LoCoMo multi-hop F1 (43.69 vs 45.17)**. Under EPYC's token-budget constraints, the reusable idea is evidence-pruned traversal's cost behavior; the accuracy figures are observations (per MEASUREMENT.md), never decision-gating. Routing note: do NOT attach this to `delta-mem-reproduction.md` (its open gates are GPU-bound accuracy reproduction, not retrieval token-cost). Sources: [internal-kb-rag.md](../handoffs/active/knowledge-pipelines.md) (2026-06-20 MRAgent RIU), [intake-698](https://arxiv.org/abs/2606.06036). `external (preprint, cloud-bound)`

### New Finding (2026-06-21) — DecentMem dual-pool structure transfers; its LLM-judge reweighting conflicts with autopilot policy

- **Only the decentralized dual-pool STRUCTURE of DecentMem maps onto the autopilot strategy store — the per-stage LLM-judge reweighting must be dropped.** DecentMem (intake-715, arXiv:2605.22721, Hao/Long/Zhao) gives each agent its own dual-pool memory — an *exploitation* pool of consolidated past trajectories plus an *exploration* pool of LLM-generated candidates for unseen contexts — reweighted online by stage-wise LLM-as-a-judge feedback, with a claimed O(log T) cumulative regret bound matching the stochastic-bandit lower bound. The exploitation/exploration split is a clean comparative datapoint for the `autopilot-continuous-optimization.md` strategy_store (the real per-agent evolutionary-memory home), alongside queued HCC tiered-memory + staleness work — but it is **not new scope**.
- **DecentMem's judge-reweighting collides head-on with two standing autopilot decisions.** The per-stage LLM-as-judge reweighting conflicts with autopilot **AP-27 ("state matching, not LLM-as-judge")** and with the 2026-06-12 **P17.BT-4 KILL of judge-model scoring on cost grounds** — and on CPU-only EPYC every extra per-stage judge call is a real token/latency cost. So the dual-pool structure transfers; the reweighting mechanism does not. Confidence is low: no released code, results use cloud-favorable small backbones (Qwen3 4B-14B, Gemma4 E2B/E4B) on AutoGen/DyLAN/AgentNet frameworks we do not run, so the regret bound and +23.8%/+52.5% accuracy / 49% token-reduction claims are hypotheses pending reproduction. The shipped B1 user-modeling (M.1-Prefix) already occupies the slot delta-mem aims to replace; `unified-trace-memory-service` is read-only by charter and is NOT an exploitation-pool source. Sources: [intake-715](https://arxiv.org/abs/2605.22721), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md). `external (preprint, no code)`

### New Finding (2026-06-20) — K-MEM Tulving baseline corrected to mixed recall with weak chronology

- **The Tulving episodic-memory benchmark is complete for the first `ingest_long_context` baseline, but it is not a memory-routing promotion signal.** Research run `20260619_141212` used production/default GGUF expert settings (`--skip-moe-reduction`); raw artifacts were packaged in `epyc-inference-research` commit `b6edc64`, and corrected score artifacts landed in `9e63af0` after fixing Tulving ground-truth parsing. The corrected scorer covered `456/456` questions with no missing ground truth, avg F1 `0.4309`, Simple Recall **`0.5684`** (scorer v2, over the 366 `get=="all"` questions; the `0.5530` figure was v1, computed over all 456), Chronological Awareness `0.1593` — kept, with the caveat that 37/45 tau questions now fail closed for partial coverage and 30/45 carry <2 ground-truth items — and avg decode `17.27 t/s`; the benchmark log ended `448 completed, 8 skipped, 0 errors` because the corrected resume reused the first 8 rows. Failure shape: lexical entity/time/location recall is usable, event-content/full-detail retrieval and chronology are weak, and zero-answer hallucination checks fail. This clears the throughput-sensitive K-MEM lane and creates a targeted follow-up task, not a change to episodic retrieval/write behavior. Sources: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [research-evaluation-index.md](../handoffs/active/research-evaluation-index.md), [progress 2026-06-20](../progress/2026-06/2026-06-20.md). **M-12e re-score 2026-09-14** — research `dcb769c1`, artifact `benchmarks/results/runs/20260619_141212/tulving_score_rescored_20260914.json`; the original `tulving_score.json` is untouched, and `SCORER_VERSION = 2` now rides in every scored artifact so v1 and v2 figures cannot be compared by accident.

### New Finding (2026-06-28) — Sequential evidence is cutover-ready but still default-off

- **Sequential verdict authority has cleared the W4/W6 evidence-volume gates, but the authority flip is still a deliberate restart-boundary decision.** The W4/W6 path journals per-question sequential evidence, failed-trial seq blocks, and action-local seq gate checks behind `AUTOPILOT_SEQ_VERDICT`; as of the 2026-06-28T21:35Z reboot wrap-up, strict readiness is green with sequential trusted vectors `193 / 120`, seq shadow rows `116 / 30`, W6 trusted audited rows `32 / 30`, no W6 gaming alarm, and archive alignment through journal trial `1050`. Baseline fold readiness is also green, but `baseline_authority_enabled=false`, so future agents should rerun strict readiness after reboot and only then make the explicit authority cutover decision. Sources: [evidence-plane-ledger-and-sequential-verdicts.md](../handoffs/active/autopilot-program.md#track-evidence-plane-ledger-and-sequential-verdicts), [evidence-plane-instrument-repair.md](../handoffs/active/autopilot-program.md#track-evidence-plane-instrument-repair), [progress 2026-06-28](../progress/2026-06/2026-06-28.md).

### New Finding (2026-07-05) — Exact episodic FAISS health is now observable and current

- **The episodic mirror health check now reports the exact indexed-memory invariant, not just a coarse routing count.** Orchestrator `a0148edd` makes the indexed FAISS diagnostic exact: `orchestrator_stack.py status` now reports `526,729/526,729` indexed vectors, matching `id_map.npy` and `reembedded.npz`, with `100.0%` live overlap and `0` missing/stale IDs. The same repair path sits on top of the stale-snapshot hardening from `8af5fa6e` and the earlier lock-aware FAISS/id-map protections, so the live status is a real health signal rather than a best-effort estimate. Sources: [progress 2026-07-05](../progress/2026-07/2026-07-05.md), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md).
- **The current AutoPilot state is healthy but still W8-bound, so memory repair is not the remaining blocker.** The same 2026-07-05 repair session relaunched AutoPilot on the canonical Fable launcher as PID `2370903`; phase health reported `trial 1168`, `planner_invoke`, `code_stale=false`, and `blockers []`. The handoff-level current state now treats W8 candidate generation as the live blocker, not episodic-memory corruption. Sources: [progress 2026-07-05](../progress/2026-07/2026-07-05.md), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md).

### New Finding (2026-06-19) — Strategy compression now honors folded-journal quarantine

- **Derived strategy promotion now reads strategy rows through the same evidence quarantine used by planner retrieval and mutation context.** The first gap was `StructuralLab.mdl_compress_strategies()`, which selected raw `StrategyStore` rows directly; orchestrator commit `b5e71f8` routes MDL compression through `StrategyStore.strategy_rows_for_compression()`. The follow-up gap was `KnowledgeDistiller` raw-to-pattern and pattern-to-convention promotion; orchestrator commit `c9871a8` adds `StrategyStore.strategy_entries_for_distillation()` and lets distillation receive a folded journal or explicit exclusion set. Refuted evidence can no longer be reintroduced through derived compression or distillation patterns when the caller supplies journal context. Remaining W6 work is final W1 ledger-keyed strategy-view integration. Sources: [evidence-plane-event-sourcing-and-narrative.md](../handoffs/active/autopilot-program.md#track-evidence-plane-event-sourcing-and-narrative), [progress 2026-06-19](../progress/2026-06/2026-06-19.md).

### New Finding (2026-06-03) — FAISS episodic-memory durability repair

- **FAISS-backed episodic memory must treat index assignment as a cross-process critical section, not a local write-behind detail.** The 2026-06-03 repair found `episodic.db` current while `reembedded.npz`, `embeddings.faiss`, and `id_map.npy` were stale by six days; DB rows had many duplicate `embedding_idx` values because multiple long-lived `EpisodicStore` instances assigned from stale local FAISS `ntotal` state. The fix reloads the durable FAISS/id-map under an exclusive file lock, assigns the next vector index, saves immediately, then writes SQLite metadata. Rebuilding with temporary BGE servers restored routing-memory coverage from 31.9% to 93.4% (163,444 FAISS vectors / IDs for 174,932 routing memories). [2026-06-03 progress log](../progress/2026-06/2026-06-03.md) `verified`

- **RAM drift from llama-server residency is observability/recycle territory, not page-cache remediation.** The same session found day-over-day RAM growth dominated by llama-server private-dirty KV/context arenas and mlocked model pages. `drop_caches` cannot reclaim that class of memory. Host-health telemetry now surfaces llama-server PSS, Private_Dirty, Locked, and system Mlocked as advisory signals to the planner; automatic role-aware idle server recycling remains the next implementation step. [2026-06-03 progress log](../progress/2026-06/2026-06-03.md) `verified`

### New Finding (2026-05-25) — Track A measured outcome

- **n-gram-augmented MoE inference is viable on CPU at production-relevant rates, but the only available open-weight checkpoint (LongCat-Flash-Lite Q4_K_M) is dominated by our deployed worker on both speed and quality.** Three-way head-to-head on EPYC 9655: LongCat-Lite at 37.08 t/s decode and 53.8% on the 39-question sentinel suite vs gemma4-26B-A4B Q4_K_M MTP (the deployed worker_general) at ~76.5 t/s decode and 66.7% sentinel. Suite-level: LongCat loses math 0/6 vs 4/6 (genuine reasoning failure, confirmed by re-running at 4× token budget — `4^3 = 16` arithmetic error mid-chain despite Meituan's published MATH500 = 96.8%); wins hotpotqa 3/4 vs 1/4 (the n-gram-augmented input embedding plausibly helping literal multi-hop retrieval); ties at agentic 1/3 (both weak, VitaBench 7.0 concern validated for the family). The 31.4B-param n-gram embedding table fits fully resident in our 1.1 TB DDR5 with room to spare; the bandwidth math from the CXL follow-up paper (arxiv:2603.10087, ~10 KB/token at FP8 = <0.2% of DDR5 aggregate) holds in practice. **Track A closed as NEGATIVE** in `engram-conditional-memory.md`. Track B (frozen-backbone retrofit research bet) is unaffected — different architecture (paper-faithful, not LongCat-simplified-input-only) and different optimization (training own model, not adopting an existing checkpoint). [longcat-flash-lite-engram-cpu-poc.md](../research/deep-dives/longcat-flash-lite-engram-cpu-poc.md) `verified`

### New Finding (2026-05-24)

- **Parametric n-gram memory (Engram) is an architectural axis orthogonal to MoE/KV/spec-dec that targets exactly our hardware shape.** DeepSeek + Peking University (arxiv:2601.07372, intake-599) propose a deterministic-lookup memory module where 2-3-token suffix n-grams are hashed via multiplicative-XOR (K=8 heads per order, distinct prime moduli) and the retrieved vector is added through a scalar sigmoid gate + zero-init depthwise causal Conv1D at early Transformer layers (best ablation: [2, 6] of 30). The "Sparsity Allocation Law" says 25% of sparse-param budget → Engram, 75% → MoE under iso-FLOPs. Engram-27B reports +5.0 BBH, +3.7 ARC-C, +2.4 MATH, NIAH 84.2 → 97. The CXL follow-up paper (arxiv:2603.10087, intake-600) gives the only published bandwidth figure: **~10 KB/token total at FP8, 0.7 GB/s at 70k tok/s — <0.2% of EPYC 9655's DDR5 aggregate**. The technique is a near-perfect fit for our 1.1 TB single-socket regime but is **architectural, not a runtime knob** — the paper releases code-as-demo only (no weights, no training loop, no offload kernels), and DeepSeek V4 production line does NOT ship Engram per V4 architecture writeups (research-track only). [engram-conditional-memory.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) `verified`

- **LongCat-Flash-Lite (Meituan) is the only deployed Engram-family open-weight checkpoint but it is architecturally simpler than the paper.** 68.5B total / 2.9-4.5B active, ~31.4B in n-gram tables, MIT-licensed. Critical deviation from paper Engram: injection at the input embedding only (NOT per-layer mid-stream), no gate, no conv, just additive + /13 normalization. Polynomial rolling hash (not multiplicative-XOR), 4 hash heads per order (not 8), n ∈ {2,3,4} (paper {2,3}), custom 131k tokenizer with no canonicalization. A working GGUF (`InquiringMinds-AI/LongCat-Flash-Lite-GGUF` Q4_K_M = 37.4 GB) and a non-upstreamable llama.cpp fork (Claude-Code-generated, violates ggml-org AI policy; fine for local research) already exist; ik_llama.cpp has zero LongCat code. Upstream PRs #19167 / #19182 stalled in draft for 4+ months. **No CPU performance number for LongCat exists anywhere — we would be the first benchmarkers.** A successful LongCat CPU POC validates the n-gram-lookup family, not the paper's specific gating-and-conv architecture. [intake-502, intake-504, engram-conditional-memory.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) `verified`

- **Frozen-backbone retrofit of paper-faithful Engram is a research bet, not a port.** The paper provides NO direct evidence for retrofit feasibility — its closest result (§6.3 post-hoc Engram suppression) shows the co-trained backbone has learned to *delegate* to Engram, which means the frozen-backbone setting has structurally less headroom. Zero-init conv is gradient-compatible (no backbone shock at step 0), which is the architectural reason to hope. The deepseek-ai/Engram repo is 422 LoC single-file demo: module clean (~250 LoC of substantive logic, Apache-2.0, vendorable), but training loop / dataloader / freeze hooks / KV-cache / offload all absent — maintainer disengaged after day 3 (2026-01-14), 20 issues open with zero answers. The DeepSeek-V3 vocab canonicalization map P (~23% reduction) is also not released and must be rebuilt for any non-DeepSeek tokenizer. Estimated effort: ~400 LoC new glue + ~280 LoC vendored, single-week single-GPU proxy spike. Phase 0 derisk gate: frozen-Engram must recover ≥30% of co-trained-Engram gain on a 1.5B proxy (SmolLM-1.7B or TinyLlama) before committing GPU-weeks to Qwen3.6 or gemma4 surgery. [engram-conditional-memory.md](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) `verified`

### New Finding (2026-04-21)

- **Memory Transfer Learning's four-tier abstraction (Trajectory → Workflow → Summary → Insight) is a concrete template for EPYC's strategy store.** MTL (arxiv:2604.14004, intake-425) empirically shows cross-domain memory transfer gains +3.7% on coding benchmarks, but **only when stored at the Insight level** (title + description + generalizable content, no task-specific details). Concrete traces induce negative transfer. Notable size-vs-quality result: MTL's 431 curated Insights beat AgentKB's 5,899 raw memories by +1.7% — curated abstraction beats raw accumulation. Simple embedding retrieval (cosine on `text-embedding-3-small`) outperforms LLM reranking, validating EPYC's FAISS-based strategy_store. The negative transfer taxonomy (domain-mismatched anchoring, false validation confidence, misapplied best-practice transfer) is directly actionable for PromptForge safety gates. Worth noting: the "Memory Transplants" ICLR 2026 Workshop caveat — architecture transfer is system-dependent and weaker solvers benefit most, so the +3.7% may not scale to stronger base models. [autopilot-continuous-optimization.md 2026-04-21 update] `verified`
- **Strategy-store configuration epoch hashes now follow the live worker prompt file.** `orchestration/repl_memory/strategy_store.py` fingerprints `worker_general.md` instead of the legacy worker prompt path, so AP-28 validity checks stay aligned with the canonical worker prompt used elsewhere in the stack. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `orchestration/repl_memory/strategy_store.py`.

- **RL-trained compaction can maintain near-flat accuracy across 437.5x context extrapolation.** MemAgent's 14B model achieves 84.4% at 28K and 78.1% at 3.5M on RULER-HotpotQA, with only 5.47pp degradation. All baselines (QwenLong-L1-32B, Qwen2.5-14B-1M, DS-R1-Distill-32B) collapse beyond 224K. The mechanism is surprisingly simple: a fixed 1,024-token memory buffer completely overwritten at each 5,000-token segment, trained with Multi-Conversation DAPO where reward from the final answer broadcasts uniformly across all segment conversations. However, the approach has critical failure modes: irreversible information loss from overwrite, memory capacity ceiling at 1,024 tokens, single-question bias (must reprocess entire document for a different query), and no streaming or backtracking. [memagent-rl-memory.md](../research/deep-dives/memagent-rl-memory.md)

- **MemAgent is not viable for direct CPU inference adoption but its concepts are extractable.** Per-segment overhead on EPYC 9655 (Qwen2.5-14B at Q4_K_M, ~14 t/s) is ~73 seconds per segment. A 100K document (20 segments) takes ~24 minutes; 3.5M (700 segments) takes ~14 hours. The sequential chain allows no parallelism. For the orchestrator's 32K-128K native windows, YaRN RoPE scaling is the right tool. MemAgent concepts worth extracting: RL-trained compaction quality (train compaction model where reward = downstream task success), fixed-size memory buffer (target fixed token budget rather than percentage-based compaction), question-guided compaction (guide by relevance when task type is known), and multi-conversation advantage broadcasting (applicable to MemRL routing training). [memagent-rl-memory.md](../research/deep-dives/memagent-rl-memory.md)

- **The raw vs derived storage tension is the foundational design question.** Raw storage preserves everything but retrieval over inert text is unreliable. Derived storage is compact and semantically organized but drifts from ground truth as LLM extraction introduces errors. MemPalace (intake-326) sidesteps this by storing raw verbatim content in "drawers" while organizing via semantic metadata in a hierarchical structure -- achieving 96.6% LongMemEval R@5, the highest published zero-cost offline result. Mem0 (intake-346#00, $24M funded) achieves ~85% with derived LLM extraction. The EPYC system uses derived storage (Q-value weighted, LLM-distilled strategy insights) which risks drift but enables compact retrieval. [intake-316, intake-326, intake-346#01]

- **Hierarchical memory organization provides 34% retrieval improvement over flat search.** MemPalace's palace architecture (wings/rooms/drawers) with metadata filtering by wing/room demonstrates that hierarchical organization is not just organizational convenience -- it materially improves retrieval accuracy. The EPYC strategy store currently uses flat FAISS search. Adding hierarchical organization (by species, by optimization target, by model tier) as metadata filters would improve retrieval relevance when species query for past insights. [intake-326](https://github.com/MemPalace/mempalace)

- **DAG-based context management can be structurally lossless.** Lossless Claw (intake-140) implements an immutable store (all messages verbatim) plus an active context (summaries + recent messages) with deterministic three-level compaction escalation. CMV (intake-141) extends this with version-controlled state using DAG structure -- snapshot/branch/trim primitives and three-pass structurally lossless trimming that removes mechanical overhead while preserving all user/assistant content. Both are directly applicable to the orchestrator's context folding pipeline, which currently uses summarization that loses information. [intake-140, intake-141]

- **Agent-native memory (LLM as curator) eliminates external infrastructure dependency.** ByteRover (intake-267) uses the LLM itself to curate, structure, and retrieve knowledge through a Hierarchical Context Tree (Domain to Topic to Subtopic to Entry) with importance scoring and recency decay. No external vector DB or graph DB required. While less scalable than FAISS-backed stores, this pattern could be useful for per-session working memory where the LLM maintains a structured scratchpad of current task state. [intake-267](https://arxiv.org/abs/2604.01599)

- **In-context RL can internalize skills into model parameters.** Skill0 (intake-261) presents the first RL framework where agents internalize external skills (documentation, examples) into model weights during training, then operate without skill access at inference. The Helpfulness-Driven Dynamic Curriculum adjusts skill exposure based on demonstrated competence. Applicable to the orchestrator's SkillBank: if skills could be internalized via fine-tuning, the SkillBank's context overhead would be eliminated. Blocked on GPU access for training. [intake-261](https://arxiv.org/abs/2604.02268)

- **Optical self-compression is a novel approach to agent history management.** AgentOCR (intake-262) converts observation-action histories to compact rendered images for token reduction, with segment optical caching via hashable decomposition. While exotic, the compression quality threshold finding (c_t <= 1.2 = "free zone" where compression has no task impact) is applicable to the context folding pipeline's compaction quality evaluation. [intake-262](https://arxiv.org/abs/2601.04786)

- **The strategy store closes the "memoryless optimizer" gap.** Before implementation, the experiment journal was comprehensive but passive -- consumed only by the Controller as flat text. Seeder never read past trial outcomes, NumericSwarm used only Optuna internal state, PromptForge built mutation prompts without past outcomes. EvoScientist's ablation (-45.83 gap without evolution) motivated the strategy store. Species now retrieve relevant past insights before proposals, and the Evolution Manager distills knowledge every 5 trials. [evoscientist-multi-agent-evolution.md, autopilot-continuous-optimization.md]

- **Long-term conversational memory remains an unsolved problem.** The intake-316 survey identifies nine axes of the design space and concludes that no existing system adequately handles all of them. The most promising approaches combine raw and derived storage (MemPalace's drawers + rooms, EPYC's episodic + strategy stores). Forgetting policies are the least explored axis -- most systems either never forget or use simple recency, while the EPYC system uses Q-value decay which is more principled but still simplistic. [intake-316](https://x.com/chrysb/status/2043020014035570784)

## Actionable for EPYC

### High Priority
1. **Hierarchical strategy store organization** -- add species, optimization_target, and model_tier metadata to strategy store entries. Filter by metadata during retrieval (MemPalace finding: +34% retrieval accuracy). Low effort: metadata already partially present in JournalEntry; needs FAISS index partitioning or pre-filter.
2. **Fixed-size compaction target** -- replace percentage-based compaction trigger (current: 60% of context window) with a fixed token budget for the compacted summary (MemAgent insight). The target budget should vary by role: worker context is more expendable than architect context. Aligns with context-folding-progressive.md Phase 2.
3. **Question-guided compaction** -- when task type is known (coding, QA, review), guide compaction by task-type relevance rather than generic summarization. The difficulty_signal.py classifier already produces task type; feed this to the compaction model. [memagent-rl-memory.md]

### Medium Priority
4. **Hybrid retrieval for episodic/strategy stores** -- add BM25 lexical matching alongside FAISS semantic search, using Reciprocal Rank Fusion (k=60) as demonstrated by GitNexus. Improves retrieval for exact function names, model names, and configuration keys that semantic search handles poorly.
5. **RL-trained compaction quality** -- train a compaction model (could reuse existing worker_general Qwen2.5-7B) where the reward signal is downstream task success, not just summary quality. MemAgent's DAPO training achieves this for segment reading; the same principle applies to session compaction. Depends on having a fast evaluation loop.
6. **DAG-based session history** -- evaluate Lossless Claw/CMV patterns for the session_log. An immutable store (all turns verbatim, stored to disk) plus active context (summaries + recent turns) would enable lossless recovery of any prior turn while keeping the active context compact. Currently, compacted turns are lost.
7. **Strategy store cross-species fertilization** -- when a PromptForge insight is relevant to NumericSwarm's parameter search (e.g., "higher temperature helps creative tasks"), the strategy store should surface it. Currently, retrieval is species-scoped.

### Lower Priority
8. **Multi-conversation advantage broadcasting for MemRL** -- MemAgent's DAPO training pattern (broadcast final-answer reward uniformly across all segment conversations) is applicable to MemRL routing training, where a single task outcome should inform routing decisions at multiple points in the escalation chain.
9. **Per-session working memory via LLM curation** -- ByteRover's agent-native memory pattern (LLM maintains structured scratchpad) could replace or supplement the current in-memory TaskState for long-running REPL sessions. Lower priority because TaskState already serves this role.
10. **Skill internalization research** -- Skill0's ICRL framework for internalizing SkillBank entries into model weights via fine-tuning. Eliminates SkillBank context overhead at inference. Blocked on GPU access.

### Blocked
11. **RL-trained compaction** -- requires fast eval loop + GPU for training. Possible via RLVR formalization of eval tower (AP-27).
12. **Skill internalization** -- requires GPU for fine-tuning.

## Open Questions

- What is the optimal forgetting policy for the strategy store? Current Q-value decay is simple but may preserve outdated strategies that were optimal under old configurations. Should strategies have a "staleness" field that increases when the underlying config changes?
- How should the raw vs derived tension be resolved for episodic memory? Currently fully derived (Q-value weighted summaries). Adding a raw layer (verbatim request/response pairs) would enable post-hoc re-analysis but increases storage. MemPalace's approach (raw in drawers, derived in room structure) is a viable hybrid.
- Can MemAgent's multi-conversation DAPO training be adapted for MemRL routing training without GPU access? The training requires multiple conversation rollouts per sample, which is expensive on CPU.
- What is the right compaction quality threshold for "free zone" compression? AgentOCR (intake-262) found c_t <= 1.2 has no task impact. Does this transfer to text summarization, and does it vary by task type?
- Should the context folding pipeline adopt DAG-based management (Lossless Claw/CMV) or continue with the current summarization approach? DAGs preserve information but add complexity. The context-folding-progressive.md handoff explores multi-tier condensation as a middle ground.
- How does memory capacity interact with the Omega problem (REPL tools hurting accuracy)? If episodic memory provides better tool-use strategies from past successful sessions, it could guide more effective tool use rather than naive exploration.

## Related Categories

- [Agent Architecture](agent-architecture.md) -- memory stores are a core subsystem of the multi-agent orchestrator
- [Routing Intelligence](routing-intelligence.md) -- MemRL episodic memory provides Q-value signals that train routing decisions
- [Autonomous Research](autonomous-research.md) -- strategy store and Evolution Manager are the autopilot's learning infrastructure
- [Context Management](context-management.md) -- session compaction and context folding are the interface between memory and active context
- [Tool Implementation](tool-implementation.md) -- BM25+semantic hybrid search pattern applicable to memory retrieval

## Source References

- [MemAgent deep dive](../research/deep-dives/memagent-rl-memory.md) -- fixed-size buffer with complete overwrite, Multi-Conversation DAPO training, 437.5x extrapolation, O(N) complexity, CPU infeasibility analysis, extractable concepts (RL-trained compaction, fixed-size budget, question-guided compaction)
- [EvoScientist deep dive](../research/deep-dives/evoscientist-multi-agent-evolution.md) -- Evolution Manager's three knowledge distillation channels, strategy store motivation, ablation evidence (-45.83 gap without evolution)
- [Paperclip & AgentRxiv deep dive](../research/deep-dives/agent-architectures-paperclip-agentrxiv.md) -- retrieval-augmented iteration (AgentRxiv: plateau without retrieval, continued improvement with N=5), knowledge accumulation protocol
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- strategy store implementation, Evolution Manager species, species retrieval integration
- [context-folding-progressive.md](../handoffs/active/context-and-token-economy.md) -- multi-tier condensation, compaction quality evaluation methodology, RL-trained compaction roadmap
- Hermes Agent: [pinned session search](https://github.com/NousResearch/hermes-agent/blob/369cc6b07f26f4454f56555f1001ea9eb7d8d948/tools/session_search_tool.py#L1-L12) uses database retrieval without LLM calls; [memory snapshots](https://github.com/NousResearch/hermes-agent/blob/369cc6b07f26f4454f56555f1001ea9eb7d8d948/tools/memory_tool.py#L1-L12) enter the prompt at session start. The corrected intake-117#record replaces the earlier FTS5-plus-LLM-summarization description; periodic mutation is not an established outcome benefit.
- [intake-140](https://github.com/martian-engineering/lossless-claw) Lossless Claw -- DAG-based hierarchical summarization, immutable store + active context, deterministic three-level compaction (worth_investigating)
- [intake-141](https://arxiv.org/abs/2602.22402) CMV -- DAG-based context versioning with snapshot/branch/trim, three-pass structurally lossless trimming (worth_investigating)
- [intake-144](https://github.com/langchain-ai/deepagents) Deep Agents -- automatic conversation summarization, sub-agent isolation with separate contexts (worth_investigating)
- [intake-156](https://arxiv.org/abs/2507.02259) MemAgent -- segment-based reading with memory overwrite, Multi-Conversation DAPO, 437.5x extrapolation (worth_investigating)
- [intake-261](https://arxiv.org/abs/2604.02268) Skill0 -- in-context RL for skill internalization, helpfulness-driven dynamic curriculum (worth_investigating)
- [intake-262](https://arxiv.org/abs/2601.04786) AgentOCR -- optical self-compression, segment optical caching, compression quality threshold c_t <= 1.2 (worth_investigating)
- [intake-265](https://arxiv.org/abs/2604.01007) Omni-SimpleMem -- autoresearch-guided memory framework discovery, 23-stage autonomous pipeline (worth_investigating)
- [intake-267](https://arxiv.org/abs/2604.01599) ByteRover -- agent-native memory, hierarchical context tree, importance scoring with recency decay (worth_investigating)
- [intake-291](https://github.com/rowboatlabs/rowboat) Rowboat -- knowledge graph as persistent memory, Markdown+backlinks (Obsidian-compatible) (worth_investigating)
- [intake-316](https://x.com/chrysb/status/2043020014035570784) Long-Term Memory survey -- nine-axis design space, raw vs derived tension, unsolved forgetting policies (worth_investigating, high relevance)
- [intake-326](https://github.com/MemPalace/mempalace) MemPalace -- 96.6% LongMemEval R@5, palace hierarchical architecture (wings/rooms/drawers), +34% from metadata filtering (new_opportunity, high relevance)
- [intake-346#00](https://mem0.ai/blog/state-of-ai-agent-memory-2026) Mem0 -- $24M funded, ~85% LongMemEval, LLM-based extraction (worth_investigating). **Corrected 2026-08-07 dive:** it is **not cloud-only** — the Apache-2.0 repo supports self-hosting, Ollama, LiteLLM, configurable OpenAI-compatible endpoints and local vector stores; the $249/mo managed tier is one option, not the only path. "Cloud memory platform" describes the managed tier alone, so Mem0 is **not** disqualified by the self-hosted-only sourcing policy
- [intake-698](https://arxiv.org/abs/2606.06036) MRAgent ("Memory is Reconstructed, Not Retrieved") -- Cue-Tag-Content associative graph + active reconstruction (LLM-reasoning-in-the-loop, evidence-conditioned path-pruning); ~118k tokens vs 245k-3.3M baselines; cloud-LLM-bound (Gemini-2.5-Flash / Claude-Sonnet-4.5), no CPU/local results, loses to Mem0 on LoCoMo multi-hop F1 (43.69 vs 45.17). Logged as a comparative datapoint against internal-kb-rag's parked two-pass retrieval; transferable lever = token-cost discipline (adopt_patterns)
- [intake-715](https://arxiv.org/abs/2605.22721) DecentMem ("Self-Evolving Multi-Agent Systems via Decentralized Memory") -- decentralized per-agent dual-pool memory (exploitation + exploration) with online LLM-judge reweighting + claimed O(log T) regret bound; only the dual-pool structure transfers to the autopilot strategy_store, the per-stage judge-reweighting conflicts with AP-27 + the P17.BT-4 KILL; no released code, cloud-favorable small backbones on frameworks we don't run (adopt_patterns)
- [progress 2026-07-05](../progress/2026-07/2026-07-05.md) -- exact episodic FAISS health (`526,729/526,729`, `100.0%` overlap, `0` missing/stale IDs) and current AutoPilot live state after the Fable restart
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- current-state banner for the live AutoPilot PID, W8 blocker, and exact FAISS diagnostic summary
- [rao-redel-substrate-spike.md](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike) -- the episodic store's 5-sub-decision labelling axis (landed 2026-05-19, column/index/backfill/29 tests, zero producers per the 2026-08-03 audit) and the SkyRL rollout-tree accounting design (scoped 2026-07-29, independent review required, no code change)
- [2026-05-19-rao-rlm-cluster.md](../research/deep-dives/2026-05-19-rao-rlm-cluster.md) -- the intake-548 stopping-decision gap / 5-sub-decision taxonomy, the intake-547#01 model-dependent depth caveat, ReDel substrate viability
- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) -- RTG-15 EPD-3: the canonical `MemoryRecord.embedding_text()` with no live callers, the three drifted production writers, the corpus-pinned golden plus delegation guard (EPD-3-R2/R3), and the inference-gated `priority` drop (EPD-3-R1). Landed as `epyc-orchestrator` `9096a600`
- [progress/2026-09/2026-09-14-noninf-backlog.md](../progress/2026-09/2026-09-14-noninf-backlog.md) -- the noninf sweep: the per-writer embedding-drift table, the M-12e Tulving re-score attribution split (subset-only 0.5755 / bin-only 0.5402 / both 0.5684), and the CAS-validity counts (37/45 partial, 30/45 with <2 ground-truth items)
- [intake-408#record](../research/intake_index.yaml) -- the Tulving episodic-memory benchmark record; its shipped per-question results file settled the Simple Recall subset by counting rather than by reading the paper prose. Scorer fixes and `SCORER_VERSION = 2` in `epyc-inference-research` `dcb769c1`


## Updates — 2026-04-28

This update records two Flywheel patterns from intake-492 — the wikilink learning-loop scorer (deferred) and the read-side `memory(action=brief)` token-budgeted assembler — both as design references, not adopt_component.

### Flywheel wikilink learning-loop scorer pattern (intake-492, K8 deferred)

Per [`internal-kb-rag.md`](../handoffs/active/knowledge-pipelines.md) K8:

- **Pattern**: auto-wikilink suggestion uses accept/reject feedback to update a graph-edge scorer over time. Scorer combines alias matching + co-occurrence statistics + graph topology + semantic context. Each accepted suggestion increments the edge weight; each rejected suggestion decrements. Over time the scorer learns the project's actual link conventions.
- **Adapted use**: for `wiki/INDEX.md` compilation pipeline, weight cross-document links by validation feedback. When the linter or user rejects a cross-link suggestion, the scorer learns to suppress similar suggestions; when accepted, it learns to surface them.
- **Deferred** until KB-RAG K1–K7 ships and measured wiki-cross-link quality gaps emerge. No point training a scorer when the underlying retrieval pipeline is in flux.
- **Harness is Node/MCP-specific.** Python re-implementation non-trivial: Flywheel's scorer lives inside the Obsidian-coupled MCP runtime. The pattern is portable; the code is not.

### Flywheel `memory(action=brief)` token-budgeted assembler with confidence decay (intake-492)

- **Read-side**, NOT promote-to-persistent. Earlier framing was inaccurate (corrected in `wiki/context-management.md` 2026-04-28 Updates).
- **What it does**: assembles a query-scoped brief from already-persisted vault content within a token budget. Confidence decay weights older entries lower; budget cap prevents unbounded growth.
- **Why useful as design reference for memory-augmented systems**: shows how a folded-summary side-car *should be queried*. Not "give me everything tagged X"; instead "give me the highest-confidence brief for query Q within token budget B." This shape applies to the EPYC strategy-store and skill-bank as a future query-API upgrade.
- **NOT a write primitive.** Persistence in Flywheel happens via separate write tools.

### Sources

- [`handoffs/active/knowledge-pipelines.md`](../handoffs/active/knowledge-pipelines.md) — K8 wikilink learning-loop scorer (deferred)
- intake-492 (Flywheel) — wikilink scorer pattern + read-side `memory(action=brief)` assembler

## Frozen-backbone persistent memory cluster (2026-05-19)

Two May 2026 papers bracketing the design space for attaching trained persistent-memory modules to frozen LLM backbones — directly addressing the open question of how to give the orchestrator cross-session memory without retraining 26-30B production models.

**δ-mem** (intake-539, arxiv:2605.12357, Lei et al. — declare-lab) — lightweight delta-rule online associative memory sidecar to a frozen full-attention backbone. Historical context compressed into a compact online state matrix (e.g. 8×8) updated via delta-rule; low-rank corrections injected into attention. **Released code + adapter checkpoint**: [github.com/declare-lab/delta-Mem](https://github.com/declare-lab/delta-Mem) CC-BY-4.0 with Qwen3-4B-Instruct-2507 adapter. Reported 1.10× avg over frozen backbone, **1.31× MemoryAgentBench, 1.20× LoCoMo**. Validation cost: 3-day reproduction is the cheapest first-week validation in the May 2026 batch.

**Six-topology comparative study** (intake-568, arxiv:2603.16413) — catalogues six topologies for attaching memory to frozen Flan-T5-XL: M.1 Prefix, M.2 XAttn (parallel cross-attn), M.3 KV Extension, M.4 Hebbian (outer-product, 1.0M params — direct ancestor of δ-mem), M.5 Gated, M.6 Slot (top-k sparse). Headline empirical: **no single winner — capacity is the design knob**. M.2/M.6 win at low capacity; M.4 wins at high capacity / long-lag. No code released.

**Falsified baseline finding** — the cluster deep-dive identifies that our shipped B1 User Modeling (SQLite snapshot of user_conclude/user_profile injected into the system prompt per `orchestrator-conversation-management.md` completed handoff) is **functionally M.1 Prefix**, which intake-568 measures collapsing to **~0% at low capacity**. The orchestrator User Modeling slot is the natural integration target for δ-mem (online) or M.4 Hebbian (long-lag).

**Easiest llama.cpp integration path**: **M.3 KV Extension** (4.2M params) needs zero custom GGML ops — just prepend learned K/V vectors to the cache at decode start. Estimated **~3 engineer-weeks** for a first prototype against gemma4 worker_general. δ-mem path is ~5-6 weeks but shares kernel scaffolding with the active `log-linear-gated-deltanet-readiness.md` handoff (delta-rule primitive is shared with DeltaNet).

**Spike ladder** at [`delta-mem-reproduction.md`](../handoffs/active/model-evaluation-queue.md#track-delta-mem-reproduction): Phase 1 (3 days) reproduce released δ-mem Qwen3-4B adapter on EPYC; Phase 2 (3 weeks) ship M.3 KV-Extension adapter for gemma4 wired into B1 User Modeling data path; Phase 3 (6 weeks) full δ-mem GGML port + cross-session persistent bank combined with M.4-style Hebbian for long-lag retention.

**Sources**: [intake-539](https://arxiv.org/abs/2605.12357) δ-mem · [intake-568](https://arxiv.org/abs/2603.16413) Six-topology comparative study · [Deep-dive](../research/deep-dives/2026-05-19-frozen-memory-cluster.md) · [Reproduction spike](../handoffs/active/model-evaluation-queue.md#track-delta-mem-reproduction)

### Phase 1 reproduction result (2026-05-20, EPYC CPU)

The δ-mem Phase 1 reproduction landed on EPYC CPU on 2026-05-20 with the released `declare-lab/delta-mem_qwen3_4b-instruct` adapter against the released `Qwen/Qwen3-4B-Instruct-2507` base. Gates 1 + 4 PASS, Gate 3 PASS directionally, Gate 2 deferred:

| Gate | Spec | Result | Verdict |
|---|---|---|---|
| 1 | Adapter loads cleanly on Qwen3-4B-Instruct-2507 | 4.028B base + 2.5M delta-mem params, loads in **1.7 s** on CPU/fp32 | ✅ PASS |
| 4 | CPU inference within ≤2× of baseline | baseline 1.56 t/s, with adapter 1.48 t/s = **−5% overhead** | ✅ PASS (20× margin) |
| 3 | LoCoMo F1 ratio within ±20% of 1.20× (i.e. 0.96-1.44×) | base 0.324 / delta 0.533 = **1.65× at N=5** (1 conv × 5 q × 2 arms) | ✅ PASS directionally, magnitude inconclusive at small N |
| 2 | MemoryAgentBench F1 ratio within ±20% of 1.31× | INFEASIBLE on CPU — smallest source is 65K-ctx prefill (~22 min/sample at fp32; full eval 12-24+ h) | ⏸ DEFERRED until GPU |

**Per-question LoCoMo F1 (delta arm)**: 0.44, 0.0, 0.22, **1.0, 1.0** — the +1.65× ratio comes from two questions where δ-mem cleanly lifts from {0.67, 0.29} to {1.0, 1.0}. Two questions stayed flat (0.44, 0.22), one stayed 0.0 (a question the model is confidently wrong on regardless of memory).

**Operating cost reality check**: 1.5 h wall for 10 LoCoMo task-pairs at fp32 CPU eager attn. Extrapolating to the full LoCoMo benchmark (10 conv × ~200 q × 2 arms ≈ 4000 task-pairs) = **600 h ≈ 25 days on CPU**. Gate 3 magnitude reproduction is GPU-only realistic even at ±20% tolerance. Phase 1 conclusion: directional gate passes are enough to clear the "kill the spike" threshold; Phase 2 (M.3 KV-Extension on gemma4 worker_general) remains viable.

**Phase 1 artifact**: `/mnt/raid0/llm/epyc-inference-research/data/research/2026-05-20-dmem-locomo-smoke/results.json` + `.jsonl`.

**Model-agnostic caveat (2026-05-20)**: the M.3 topology is **not gemma4-specific** — it learns K/V vectors matching any frozen backbone's cache geometry (head_dim × num_heads × num_layers). Gemma4 is just the target Phase 2 will be tested against because worker_general is the highest-traffic role; the same recipe applies to frontdoor (Qwen3.6-35B), coder, or ingest_long_context with per-backbone param counts that scale with cache geometry.

### REPL session memory: what our checkpoint/restore actually persists (2026-07-27)

The orchestrator's cross-turn REPL state is a **third memory surface**, distinct from the episodic /
strategy / skill-bank trio above: it carries a single session's *working set* (variables, artifacts,
exploration log) across turns and requests, rather than learned signal across sessions. A 2026-07-27
comparison against `fast-rlm` (intake-901, dive-verified) established what it does and does not hold.

**Two persistence tiers, plus an explicit third bucket:**

| Tier | Mechanism | What it holds |
|---|---|---|
| JSON | `_is_json_serializable` gate in `src/repl_environment/state.py` | plain data — dicts, lists, scalars, strings |
| Signed pickle | `src/repl_environment/safe_pickle.py`, allowlisted + HMAC'd + 5,000,000-byte cap | numpy arrays/scalars, collections, datetime/Decimal/Fraction |
| Unavailable | reported, never silently dropped | REPL-defined functions/classes, pandas DataFrames, open handles, anything failing the allowlist |

**The design rule that matters: report what is missing, not only what survived.** `restore()`
reconciles against the **live namespace** rather than trusting the checkpoint payload, and
`get_state()` renders a `## Not Restored` section so the model is told which names are gone and why.
Before this, a variable dropped at restore time (an engine-builtin name collision) was reported as a
successful restore in telemetry — the count came from what the checkpoint *claimed*. The general
lesson generalizes past the REPL: **a memory system that reports only its hits cannot be debugged**,
because the consumer silently references state that is not there.

**Deserialization is a trust boundary, not a serialization detail.** The objects being persisted are
authored by model-written REPL code, so any pickle path is deserialization of untrusted input inside
the orchestrator process. `pickle` is listed in `ASTSecurityVisitor.FORBIDDEN_MODULES` precisely for
this reason. The boundary that made it acceptable has four layers — a `find_class` allowlist of inert
data types (load-bearing), an HMAC (tampering at rest only — it cannot establish content safety when
*we* are the ones pickling model-authored objects), a size cap, and an AST rule refusing REPL code
that binds a serialization hook. Two failure modes found during review are worth remembering
generally: a library-internal **nested unpickle** (numpy's object-dtype `multiarray.scalar` calls
plain `pickle.loads` on its data buffer, escaping any outer guard), and a **key-provisioning race**
that briefly published a zero-length HMAC key file readable as an empty, guessable key.

**Contested-claim status.** Whether carrying prior REPL *code* into a resumed prompt is cheaper than
re-deriving state is **not settled for our workloads**. The one published measurement (fast-rlm,
n=1 per arm, synthetic corpus, maintainer-measured) reports ~2.6× fewer input tokens, but its own
caveat says the saving holds only when follow-ups add a line or two of new code — "a session where
every query does heavy multi-step work is the case to watch", which is our regime. Measurement was
deliberately moved off a synthetic replication arm and onto real T3 hard-workflow/tool-use/REPL
traffic.

**Sources**: [intake-901](https://github.com/avbiswas/fast-rlm) fast-rlm REPL memory (dive-verified
2026-07-27) · [intake-783](https://github.com/avbiswas/fast-rlm) fast-rlm re-review ·
[Handoff](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) · [Progress](../progress/2026-07/2026-07-27.md)

### The 2026-07-05 vector-resolution corruption: a two-file publish that could not be atomic

The episodic store's vector lookups were silently wrong store-wide for three weeks. The mechanism is
worth recording because it is a general hazard for any index-plus-sidecar persistence scheme, not a
quirk of this codebase.

**`FAISSEmbeddingStore.save()` published two files with two separate renames.** POSIX cannot rename a
pair atomically, so a crash between them *always* leaves a mismatch. The only real choice is **which**
mismatch — and the two directions are not equally recoverable:

| published first | crash leaves | recoverable? |
|---|---|---|
| index | index ahead of id_map — trailing vectors have no id | **No.** `_load()`'s "truncate id_map to match index" is a silent no-op in this direction. |
| id_map | id_map ahead of index — trailing ids have no vector | **Yes.** `_load()` drops them. Self-healing. |

The old order was index-first. Worse, `add()` then took its position from `index.ntotal` while
appending the id at `len(id_map)`, so once the two diverged **every subsequent write inherited the
offset and persisted it into the metadata table**. Drift accumulated at +1 per interrupted publish
and reached 42; 57,721 of 57,960 rows ended up with a wrong `embedding_idx`. 19.7 GB of orphaned
`.tmp` files were the fossil record — including a 0-byte id_map temp beside a 2.79 GB index temp.

**Three generalizable rules this produced:**

1. **When two artifacts must agree and cannot be published atomically, choose the publish order so a
   crash lands in the self-healing direction** — then make the loader actually heal it, and log the
   unrecoverable direction as an error rather than pretending a no-op repaired it.
2. **Derive an append position from the structure you look up through**, not from a parallel one.
   Here `id_map` is what resolves a memory to a vector, so `len(id_map)` is the only defensible
   position; taking `index.ntotal` let the two disagree by construction.
3. **Fail closed on detected inconsistency.** Writing into a desynced store is what turned a
   recoverable outage into permanent data corruption.

**Repair was exact, not inferred.** `id_map` is a list of memory ids, so a row's true position is its
index in that list — a reverse lookup, no offset model, no re-embedding. Worth checking for before
reaching for a statistical alignment fit.

**Two measurement traps encountered while diagnosing this**, both of which produced confident wrong
findings:

- **Never compare embeddings with a byte hash.** float32 sub-ULP jitter changes the bytes but not the
  vector; 16 concurrent embeddings of one text hashed to different values while agreeing at pairwise
  cosine **1.0000**. This produced a false "the embedding server is non-deterministic" finding twice.
- **When classifying a store by field presence, check every key that could carry the field.** Two
  writer paths stored the same task text under `objective` and `task_description`; a classifier
  checking only the first read half the store as contentless and produced a false "half the store is
  telemetry" finding.

Sources: `handoffs/active/memory-program.md`, `orchestration/repl_memory/faiss_store.py`,
`scripts/maintenance/repair_faiss_id_map.py`, `progress/2026-07/2026-07-27.md`.

### Terminal reseed acceptance (2026-07-28)

The exact id-map repair restored pointer consistency but could not repair the separate
id-map-position-to-vector offset. The live store was therefore rebuilt from its task text under a
strict no-fallback BGE embedding contract. Receipt `20260727T220715Z` re-embedded **58,281** task
memories; the published FAISS/id-map pair is `58,281/58,281`, with `desync=0` and no metadata row
resolving to the wrong id.

The acceptance test deliberately re-embedded a sampled row's own text and compared it with the
published vector by cosine, not by byte hash. All **12/12** samples exceeded 0.9 and the mean was
**1.0000000496705372**, clearing the pre-registered `>0.95` gate; the same test before reseed was
mean `0.5505`, 0/12 above 0.9. This proves that the new vectors belong to their metadata rows, not
merely that the rebuilt index is structurally self-consistent. The API-only reload after publication
returned service health to `6/6` without changing the lineup.

The repair is a clean baseline, not recovery of historical trajectory fidelity: 41,057 source
objectives were already truncated to 200 characters, and answers/tool calls/reasoning were never
stored. New fixed-contract writes are required to accumulate richer trajectory data.

Sources: [episodic-memory integrity handoff](../handoffs/active/memory-program.md),
[2026-07-28 progress](../progress/2026-07/2026-07-28.md),
[`dry-run.log`](../artifacts/episodic-memory-reseed-20260727/dry-run.log),
[`apply.log`](../artifacts/episodic-memory-reseed-20260727/apply.log), and
[`cosine-acceptance.log`](../artifacts/episodic-memory-reseed-20260727/cosine-acceptance.log).

### The canonical embedding builder had no live callers (2026-09-14, noninf sweep)

**Confidence: verified** — local code read plus unit tests against `origin/main`; no inference, no
benchmark.

The reseed above put the whole corpus on one convention, `MemoryRecord.embedding_text()`, and that
held for exactly as long as nothing wrote to the store. The 2026-07-27 audit's finding was that the
episodic vector encoded *which writer produced the row* (writer-path ROW-AUC 0.906–0.940) across at
least four conventions; the remedy was the canonical builder plus the corpus reseed. What the remedy
never acquired was a caller. `embedding_text()` was reached only by the reseed tool and the
degeneracy guard — both offline — while all three production writers re-spelled the convention in
their own words and had each already drifted from it:

| Writer | Drift on `origin/main` |
|---|---|
| `embedder.TaskEmbedder._serialize_task_ir:243` | keys on field **presence**, not truthiness (`priority: None` emits the literal `priority:None`); no `.strip()`, no 2000-char cap, extra `constraints:` / `input_types:` segments |
| `scripts/benchmark/seeding_injection._precompute_embedding:65` | hard-codes `type:chat` for every suite, so a `math`/`coder`/`hotpotqa` row's vector describes a convention its own stored context contradicts |
| `orchestration/repl_memory/seed_loader.py:470` | embeds the raw task string with no prefix at all — the shape all 94 post-reseed `seed` rows carry |

So the published format was correct only between a reseed and the next write, and the *next* reseed
would have re-published the drift as the new canonical corpus. This is the same shape as the
desync above with the polarity flipped: there the artifact was wrong, here the artifact is right and
the path that was supposed to produce it is bypassed.

**Why the existing convention test could not see it.** `tests/unit/test_memory_record.py:89` compares
two `MemoryRecord`s with identical fields — a property of the builder, which every writer that
bypasses the builder satisfies trivially. The same hole had already appeared one box earlier
(EPD-3-R4): the standing integrity gate hand-built `type:{t} | objective:{o}` for its self-match
probe, and so spent its margin cosine-ing stored vectors against a string that was never embedded.

**Two enforcement layers, and the second is the one that lasts.** (1) A golden pinned to the
**corpus**, not the code: build each writer's text from a row lifted verbatim out of the live store
and assert equality with `record_from_legacy_context(stored_context).embedding_text()` — a golden
captured from the builder alone proves the writers agree with each other, not with what was
published. (2) A **delegation guard**: monkeypatch the canonical builder and assert each writer entry
point *calls* it. Output equality is necessary and not sufficient, because a re-spelling that happens
to agree today passes every golden and drifts on the next edit. Assert about the call, not the
string.

**The query-path corollary is the expensive half.** `_serialize_task_ir` is both a write and a
**query** serializer, so drift there does not merely mislabel new rows — live queries search a
different convention than the corpus was published in, costing recall with no error anywhere.
Dropping `priority` from the canonical text (still present, still leaking the writer path on 45.4%
of rows) is EPD-3-R1 and is gated on an inference window: the recipe change and the re-embed must
flip together, or live queries mismatch 100% of the store instead of today's 45.4%.

Sources: [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller) — RTG-15
EPD-3-R2/R3 (the delegation guard and corpus-pinned golden) and EPD-3-R1 (the `priority` drop, still
inference-gated); [`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md)
— the sweep entry with the per-writer drift table; `epyc-orchestrator` `9096a600` — the canonical
builder's enforcement layers as landed.

## 2026-10-06 synthetic structural conformance

The [UTM conformance contract](../docs/reference/utm-synthetic-conformance-contract.md) characterizes eight native store categories and separates five typed-parser batches/six attempts. [Original off-host CI37444684189](../artifacts/ni07/run-37444684189/README.md) passes2/2 with generated readout captured at execution and custody reopened by MAIN. Existing store acceptance of a record does not establish privacy, source resolution or semantic correctness; all six axes remain unassessed and gold accuracy is null. Human semantic calibration and UTM-M9 remain open.

## QScorer construction settings

Each QScorer now snapshots the existing write-enable and match-k environment keys at construction, so later fixture/configuration changes do not alter existing instances. Defaults and reward/score semantics remain unchanged. [AP-60 source and original115/115 hosted conformance](../artifacts/ni08/ap60-instance-settings-source-20261007/README.md); no live memory or quality outcome is claimed.

## Work-payload capture wiring

The existing shared policy and completion producers carry bounded/redacted work through progress JSONL into routing/external episodic first writes. [M-11a2b source closure and existing end-to-end native case](../artifacts/ni08/m11-work-capture-source-20261007/README.md). The July28 zero-payload count is historical; current corpus prevalence and the benefit of re-distilling real trajectories remain unmeasured.

### Bounded work-payload marker source correction — 2026-10-07

The sanitizer now bounds the prefix and decimal metadata before trusting a truncation marker; oversized forged markers cannot bypass the cap through the idempotence path. Legitimate redaction-shortened prefixes remain idempotent. MAIN accepted [exact source and hosted41/41 controls](../artifacts/ni08/m11-work-cap-source-20261007/README.md), APP31185ca5, with unchanged original native custody and shared grade. This is synthetic source conformance, not live-population, privacy or semantic-quality evidence.


### Tulving trace backend source conformance — 2026-10-07

The [existing chapter-Event/SQLite/FTS/navigation backend and original23/23](../artifacts/ni08/utm-b4-tulving-source-20261007/README.md) are source-accepted, including the four formerly skip-prone trace controls. Actual dataset/model/embedding and retrieval-quality comparison remain separate.


### Session transcript and incremental-summary source — 2026-10-07

[Source and original31/31](../artifacts/ni08/cs15-conversation-store-source-20261007/README.md) accept additive session-keyed SQLite messages, retained history, fenced deletion and monotonic summary-frontier mechanics. The summary callback consumes prior state plus all unseen messages; overflow/failure never silently discards history. Model summary quality, live migration and voice consumers remain separate.


### Prospective BEAM ingest identity — 2026-10-07

[Source and original21/21](../artifacts/ni08/utm-b3-beam-provenance-source-20261007/README.md) bind all-role source order, indexed range and pair-chunk granularity prospectively. A silent role filter or chunking choice is now visible in future artifacts; real BEAM/model/retrieval-quality acceptance remains open.


### Voice streaming/controller source — 2026-10-07

[Published source and original276/276](../artifacts/ni08/cs14-voice-stream-source-20261007/README.md) cover request-scoped real chunks, async stream/cancel ownership, bounded injected controller/cascade and successful-turn persistence for the original declared inputs. [MAIN later correction](../artifacts/ni08/cs14-import-manifest-correction-20261007/README.md) reopens the native verifier: eight existing imported source files were omitted, so full import closure awaits a prospectively bound rerun. HTTP speech clients, WAV harness and typed speech/preserve/retain decisions remain implementation work; real audio/model/timing acceptance is separate.


### Read-only trace MCP registrar — 2026-10-07

[Published source and original5/5](../artifacts/ni08/utm-b1-read-only-mcp-source-20261007/README.md) accept explicit ms.search/ms.expand registration through existing navigation and synthetic SQLite/FastMCP controls. The default catalog is unchanged; model-facing activation and real-data retrieval remain separate acceptance work.


## Incremental checkpoint — 2026-10-07: registration proof and activation

**Update confidence**: verified for synthetic registration and source publication.

The [read-only MCP registrar](../artifacts/ni08/utm-b1-read-only-mcp-source-20261007/README.md) has five original passing FastMCP/navigation controls and a normally published APP source. It exposes the existing search/expand implementation through an explicit caller-owned registrar with a fixed store path. Default catalog growth, actual model-selected consumers and real-data retrieval acceptance stay open in the [unified service handoff](../handoffs/active/memory-program.md#track-unified-trace-memory-service). Existing BEAM ingest provenance and Tulving routing companions retain their separate accepted source records; the [continuation](../docs/reference/ni08-non-inference-continuation.md) does not turn those synthetic outcomes into retrieval-quality evidence.

### Source References

- [MCP source and original custody](../artifacts/ni08/utm-b1-read-only-mcp-source-20261007/README.md).
- [Unified service](../handoffs/active/memory-program.md#track-unified-trace-memory-service).
- [NI08 continuation](../docs/reference/ni08-non-inference-continuation.md).


### Typed voice payload and owner-pinned turn choice — 2026-10-07

[Original31/31 and published APP source](../artifacts/ni08/cs16-18-success-acceptance-20261007/README.md) cover explicit normal/verbatim/display contracts, protected text before emission/persistence/TTS, typed retain/cancel choice and replacement-turn cleanup. [Corrected276/276](../artifacts/ni08/cs14-corrected-acceptance-20261007/README.md) restores the voice verifier after prospectively adding omitted import inputs; historical maps remain unchanged. Each review binds467Git+5generated inputs and484 authenticated original ZIP members. Synthetic source conformance supports these bounded implementations; real speech quality, audio realization and latency still need their own evidence.

Source references: [conversation stack](../handoffs/active/speech-and-multimodal.md), [native source consumers](../handoffs/active/vidya-belief-substrate-program.md), [NI08 published boundaries](../docs/reference/ni08-non-inference-continuation.md), [progress](../progress/2026-10/2026-10-07-codex-ni08-continuation.md).

### Tulving SRS comparison workflow controls — 2026-10-08

Research main `72832ef6` supplies the opt-in `--compare-srs-to` gate before JSON, Markdown or fixture capture, and labels populated bins/counts. SRS/CAS arithmetic remains unchanged. The original whole-module CI passed all32 controls (27 scorer cases plus five helper cases), with zero failures, errors or skips. MAIN verified the original JUnit identity multiset, receipt seal, all27 carrier readsets and unchanged source snapshots. ROOT retains the exact six tested recipe blobs; its integration commit does not redefine the original event's source. [MAIN evidence and limits](../artifacts/ni08/tulving-srs-workflow-controls-20261008/README.md), [owning handoff](../handoffs/active/memory-program.md), and [dated progress](../progress/2026-10/2026-10-08-codex-ni-main.md). These are model-free source controls with the existing shared grade. M-12f human metric construction and M-12i prospective offline replay remain separate; no model-quality, protocol-ratification or historical tuple warrant follows.

### Tulving historical replay source-first custody — 2026-10-08

The Tulving SC67 writer and strict reader remain the only measurement path for future arms. The current M12i source/document enrollment preserves one prospective, model-free replay of the frozen June responses as a separate historical diagnostic. Before any scorer invocation, the exact owned runtime, scorer/native and import sources, original raw responses, gold, output custody and original process streams must be bound. The replay must preserve both reports and compare only named deterministic components; the existing reader must return zero native rows for both directories when neither has a sidecar. No sidecar writer, arm reconstruction, tuple, grade, model-performance repetition or protocol ratification is part of this task. The task remains open until the source-first enrollment is published and a separate original replay custody record is accepted.

Sources: [prospective M12i task and Tulving source-row boundary](../handoffs/active/vidya-belief-substrate-program.md), [durable replay custody runbook](../docs/reference/tulving-historical-offline-replay-custody-m12i.md), and [2026-10-08 progress boundary](../progress/2026-10/2026-10-08-codex-ni-main.md).


### Prospective metric choices and copied-proposal fixture custody — 2026-10-08

The [M12f versioned EPYC composite proposal](../artifacts/operator/decisions/M12f-EPYC-v3-20261008/README.md) separates a human metric-construction choice from its63 synthetic source controls. Excluding gold sizes below2 while assigning eligible incomplete retrieval zero tau would be an EPYC coverage-penalizing variant; it is not the paper's conditional-full-match metric. Existing v2 and June reports remain unchanged, and SC67 admission is separate. The [cleanup-hook proposal](../artifacts/operator/decisions/D9-AUD10-clean-only-20261008/README.md) likewise has26 bounded fake controls and awaits the shared-setting/steward decision. Past ordinary CI records are never resealed; future copied-proposal captures are prospectively enrolled into the existing native CI class.

[Current local BEAM judge source](../artifacts/ni08/cme-judge-current-source-20261008/README.md) records malformed replies as typed, unjudged failures. It does not turn an unusable reply into a zero score. The historical upstream prompt/provenance question and live output-schema reliability remain separate from this source-only clarification.

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-19 (wrap-up: MCP session contract, UTM-B1, CAS v3 default, dripreview12 futility). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-09 (Tulving CAS scoring validity). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): bounded graph-snapshot retention, CF monitor checkpoint persistence, pointer-only resume monitor. Earlier: 2026-10-28 (owner-scope full-wrap delta): CME7T-v2 native diagnostic denominator and artifact-seal limits. Earlier: 2026-10-27 (operator wiki sweep, workspace-58): M-27(d) live episodic recall is dominated by seed rows and cannot separate interactive from autopilot writes. Earlier: 2026-10-24 (wrap-up sweep 22, 3c4ca599 delta): distill_skillbank escalation counts come from native memory metadata. Earlier: 2026-10-24 (wrap-up sweep 9). Earlier: 2026-10-23 (wrap-up sweep 18, workspace-f8: HS-PROF-1 BEAM profile admission arm: no measurable difference). Earlier: 2026-10-22 (wrap-up sweep 10: HS-PROF-1 BEAM reader repaired, CME-7 cache gate accounting). Earlier: 2026-10-22 (wrap-up sweep 7: CME-7 smoke runnable, live-recall job built). Earlier: 2026-10-20 (wrap-up sweep 2: see the first Compiled Update). Earlier: 2026-10-20 (delta compile of 18 changed sources). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-09-26 (D-d shared-notes acceptance: verbatim grounding gate first, ≤1 extra call per note, prefix-stable notes block); previous: 2026-09-19 (M-12a RUN: retrieval 0.6069 vs full-book ceiling 0.6086 five-bin Simple Recall, memory-OFF 0.1893; bin 0 abstention inverts the ranking if split out; three run defects); earlier 2026-09-17 (research-intake delta: M-19 files typed decision records with a calibration-sourced confidence gate, blocked on TD-2; evening: D-f3 graph snapshots persist in their own fenced table; OP-KUZU ruled A; v10 episodic re-pin RATIFIED); earlier 2026-09-17 (afternoon: the live episodic store lost exactly the 4 leaked memories; the graph retriever has never been live because kuzu is missing; a fenced cross-process session lease; cross-harness trace pairing keys); earlier 2026-09-17 (later pass: the dead `/v1` `recall()` is fixed and its open item closed; earlier incremental: M-12 zero-compute blockers closed (B1 silent id collision), BEAM "100K" runs to 191K tokens, OP-42 readiness package, CME-1/CME-4 closed, Hermes-vs-orchestrator memory verdict MIXED, dead `/v1` recall(), UTM-M7/M8 phantom tick re-implemented, trace bm25 fix); earlier: 2026-09-08 (the never-run memory-on/memory-off A/B acquired instruments and an operator gate — M-12's protocol admits BEAM 128K and Tulving 200ch/100K under OP-42 (M-12a Tulving first, M-12b BEAM second, one inference window, eval-pool registration a separate decision), the CME-1..4 adapter rows and BEAM harness-defect note are filed as the EVL-50 stub, the scorer's two prerequisites (M-12e) flag this page's own SRS/CAS paragraphs for offline re-scoring, the trace/memory read surface was corrected from "zero consumers" to exactly one (UTM-B1) and became the retrieval backend for both arms (UTM-B2/B4), and the memento/context-folding riders banked the sawtooth correction with its accuracy-per-second axis; earlier: 2026-08-25 (rao-redel substrate sweep — the episodic store's decision-labelling axis landed structurally with zero producers, the SkyRL rollout-tree accounting design was scoped behind an independent review, and the halo RLM-trace-loop deep-dive was re-checked and found already compiled on Agent Architecture; see the bottom section; earlier 2026-08-08 note: K-MEM/Tulving measurement context plus the 2026-06-28 W4/W6 reboot-readiness checkpoint)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **Cognee agent-memory engine** (intake-135#00) Open-source knowledge engine combining vector search and graph DBs (add/cognify/memify/search pipeline). Not applicable: EPYC's KB is ColBERT retrieval over markdown, not a KG.
- **KG-LLM interface tuning** (intake-136#01) Hyperparameter tuning of chunking/graph construction/retrieval/prompting inside Cognee on HotPotQA, TwoWikiMultiHop, MuSiQue. Dive re-read (2026-07-25) confirms correctly filed: no architecture novelty and no transferable result.
- **Omi wearable AI** (intake-400#record) Capture/transcription product with backend hard-bound to Firebase and no local-model path. Dive: correctly filed not_applicable.
- **PersonaVLM** (intake-435#00) Turns a general MLLM into a personalized assistant via proactive memory extraction, multi-turn reasoning and personality-aligned generation across long interaction. Worth investigating for persistent-user-memory patterns.
- **Letta trajectory-v1** (intake-887#record) Versioned JSON-schema, deliberately lossy transcript format with eight harness adapters, meant for agent memory formation. Dive: adopt_component has no artifact; the package is not on PyPI and shims a vendored Node 20 CLI.
- **PRO-LONG programmatic memory** (intake-919#record) Agent searches a lossless append-only interaction log programmatically, with gains on tasks needing history that summarization discards. Dive withdrew two Stage-1 flags (the WorldModeler "mis-cite" is explained by footnote 1); adopt patterns.
- **ReasoningBank** (intake-930#record) Distills reasoning strategies from both successful and failed trajectories, with MaTTS test-time scaling. Dive: verdict stands but four of eight claims were overturned because Stage 1 read the v1 HTML; current v2 (16 Mar 2026) adds a code release.
- **SkillOS skill curation** (intake-935#record) An RL-trained Qwen3-8B curator beats a Gemini-2.5-Pro prompt-only curator; prompt-only SkillOS-base reaches only 63.6% on ALFWorld. Dive: reachability confirmed on ALFWorld but overturned on WebShop.
- **MemHarness** (intake-938#record) Memory must be reconstructed, not replayed; Mem0+GRPO scores 52.0 and SimpleMem+GRPO 54.5 versus plain RL. Dive overturned load-bearing points: the correct comparator for generic reconstruction is "w/o memory"; mechanism description survives.
- **PRO-LONG repository** (intake-1011#record) Append-only local log plus a search skill so the agent inspects history via shell/Python rather than an embedding index. Dive (2026-10-21) overturned the no-license finding: the dived SHA has a root MIT LICENSE.
- **Cognitive Workspace PoC** (intake-1015#record) Tiered active-memory sketch whose 8K/64K/256K buffers are item-count deques and default embeddings are padded MD5 vectors. Superseded; usable only as a negative measurement fixture, headline efficiency results are artifacts.
- **ActiveMem** (intake-1017#record) Planner with a ten-step history plus sixteen parallel 4B Memorizers and a central Operator for gist reuse. Verified as a task-local parallel gist design; direct runtime adoption unsupported, and it is centrally orchestrated rather than decentralized.
- **Verifiable Memory (VerMem)** (intake-1018#record) One learned policy controls long-term, short-term and episodic memory with frozen DeepSeek-V3.2 local/global verifiers; 32,000 HotpotQA SFT states then three GRPO phases. Strong evaluation design; overturned as a reproducible semantic-verifier release.
- **Mem0** (intake-1022#record) Asynchronous-summary plus last-ten-message fact extraction with top-ten conflict retrieval, Mem0g graph variant, and an Apache-2.0 self-hostable repo supporting Ollama and OpenAI-compatible endpoints. Practical local comparator; accuracy and cost gains narrower than the headline.
- **Kumiho AGM belief revision** (intake-1033#record) Proves AGM postulates (rejecting Recovery) for a Redis+Neo4j versioned agent memory with immutable revisions and mutable tag pointers. Dive: all claims confirmed except AnalyzeImpact, downgraded to a depth-bounded advisory over-approximation.
- **Eywa provenance-grounded memory** (intake-1055#record) Immutable tier-0 evidence rows before LLM processing, deterministic LLM-free read path (weighted RRF k=20, 148-200 ms on a 6,320-fact store), and 90.19% LoCoMo on C1-C4 with adversarial C5 excluded; the comparison is literature context, not head-to-head.
- **NeuSymMS TMS anti-pattern** (intake-1057#record) Genuine TMS usage but retraction destroys history (in-place soft-delete, no replay or as-of) and no quantitative evaluation on a 7-page paper. Kept as an anti-pattern to avoid; verdict not_applicable.
- **Hindsight four epistemic networks** (intake-1058#record) Memory partitioned by stance (World, Experience, Opinion, Observation) with tri-temporal fields. Correction: confidence scoring is Opinion-network-only, and affiliation is Vectorize.io + Washington Post + Virginia Tech.
- **esper append-only belief ledger** (intake-1059#record) ~440-line SQLite ledger with no UPDATE/DELETE path where belief is a pure function of (event set, query time) via logit-weighted, decayed contributions. Dive overturned the Stage-1 sibling-repo attribution (three unrelated authors); closest model for the as-of Bayesian fold.
- **AgentMemoryRepo spec** (intake-1965#00) Format is a short MEMORY.md entry point, topic files and root-relative links, with optional bullet metadata. Correction: source/date are recommended, not required keys (intake-1965#00 narrowed). Opt-in two-session local trial excludes automatic startup and scheduled Dreaming (intake-1965#record).
- **VibeMemBench** (intake-1968#00) 111 executable repo coding targets from 90 repositories and 3,634 trajectories. Frozen-experience transfer on five held-out solvers gives +0.0, +2.4, +4.5, +3.6, +1.1 pp with every bootstrap interval crossing zero (intake-1968#02); 11 of 12 memory-system/solver pairings are at or below memory-off (intake-1968#03). Cautionary evidence for memory-augmented coding agents.
- **ReHarness recurrent harness** (intake-1999#record) Adds a backward revision step: after each instance, retrieved reflections are rewritten using the new trajectory, strictly online with top-5 retrieval (intake-1999#record). Reports the highest overall normalized gain of 0.2400 against Mem0, RBank, DoT, ACE, GEPA-Online (intake-1999#02); weak on noisy-reward tasks (poker).
- **COUNT standard-transformer checkpoints** (intake-2020#00) Baseline released: seven OLMo-core ladder sizes 60M-1B at 10/20/40 tokens per parameter (1B steps 8134/16268/32537, batch 1,572,864) on Dolma 3. Matched on tokens and batch with the COUNT repo table (intake-2020#01). Checkpoint and n-gram tables exist, so the Engram Track B COUNT arm needs no pretraining to start (intake-2020#03).

### Compiled Update — 2026-10-24 (wrap-up sweep 22, 3c4ca599 delta): distill_skillbank escalation counts come from native memory metadata

**Confidence: verified** (run records and predeclared rules in the cited sources).

- **M-26 closed at source scope.** The counter was always zero because `structural_lab.distill_skillbank` built every trajectory with `"escalations": []`; orch commit `96dc99c9` emits an escalation marker only when the native `MemoryEntry.action_type` indicates one. Verified on fake memory records and mocked store/pipeline only (3 focused tests, q1 13:11Z, rc 0); no real database read, teacher call or pool census. The follow-on VB-M26-DISTILL-POOL-WRITE (an immutable receipt of selected memory ids before the teacher call) is open.

Sources: [episodic-memory-integrity](../handoffs/active/memory-program.md), [m26-fix](../progress/2026-10/2026-10-24-codex-ni-m26-fix.md)

### Compiled Update — 2026-10-23 (wrap-up sweep 18, workspace-f8): the ProfileStore admission schema made no measurable difference on BEAM

**Confidence: verified** for the run (80 items per arm, 0 errors, cloud judge); **inferred** for any memory-quality reading, since no threshold was predeclared.

- **HS-PROF-1 result.** Admission schema vs the current `PREF [category]` format: instruction_following +0.0125 (3 wins / 2 losses / 35 ties, sign p=1.00), preference_following -0.0104 (4/7/29, sign p=0.55). With no predeclared threshold, the reading is "no measurable difference" and nothing stronger ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)).
- **What comes next.** HS-PROF-1-RULE records an explicit adoption rule (a minimum paired delta and sign bound, or "keep opt-in") before HS-4 P2 wires profile injection. The rule decides whether a larger or longer-context BEAM arm is worth a window. The harness scope bug (all 64 registry roles read instead of one) is fixed, and preflight now requires exactly 1 role x 1 suite. The research branch is merged and the table's claims are in the belief ledger.

#### Source References (2026-10-23 wrap-up sweep 18, workspace-f8)

- [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) (HS-PROF-1, -MERGE, -RULE, -SCOPE, -BELIEF)
- [3c4ca599 progress, 2026-10-23](../progress/2026-10/2026-10-23-3c4ca599.md)
- [workspace-f8 progress, 2026-10-23 midday](../progress/2026-10/2026-10-23-workspace-f8.md)


### Compiled Update — 2026-10-22 (wrap-up sweep 10): the BEAM profile-arm reader produced nothing for two runs, and the CME-7 cache gate missed on layout and accounting

**Confidence: verified** for the defects and fixes (logs and recorded artifacts); **inferred** for every memory-quality claim: HS-PROF-1 and CME-7S have no valid score yet.

- **HS-PROF-1 (BEAM profile arms) failed twice before producing a score, for four distinct reasons.** Run 1: the arm script defaulted to an interpreter without pyarrow, and a shared library reassigned `RESEARCH` after the pin check so the shared (older) clone ran. Run 2: the Qwen3.6-35B-A3B reader derived preferences with thinking on, spent its whole 1024-token budget reasoning (`n_decoded` 854-919 per request) and returned empty content for 20/20 conversations, and the benchmark runner's CPU llama-bench tripwire fired inside a GPU-only grant. The BEAM answering path was already correct (thinking off via the chat path); only the derive step was wrong. Fix at research `b513efb36`: derive uses `enable_thinking=false`, refuses all-empty derivations and all-empty snapshots, and a preflight phase checks BEAM extraction (400 questions over 20 conversations), module resolution and the real chat payload.
- **The judge is now the Claude CLI cloud judge.** The previous pinned local judge was retired and deleted, and the operator chose the subscription cloud judge (not the API): `judge_beam_run.py --judge-backend cloud --cloud-judge sonnet-low`, with a one-call preflight that blocks if the CLI is missing or unauthenticated; the registry is a frozen copy so the job's judge pin cannot drift. 24 tests (file-scoped).
- **CME-7 (CL-Bench poker smoke) is complete and valid on its second run, and the prefix-cache gate missed.** Run 1 failed on a pydantic `json_invalid` because thinking consumed the token budget. Run 2 gave `hit_ratio_reusable` 0.7948 (103,933 of 130,762) against a 0.95 gate, raw cached/input 0.7346, 26,829 reusable tokens re-prefilled. Causes: the schema instruction was attached only to the outgoing last user message, so the previous user message changed at its tail (14,058 tokens, 52.4%; client layout, fixed so the instruction is appended once to the stored message and each request extends the last byte for byte); previous generated tokens counted reusable by the CME-5 rule though a hybrid server never reuses them (11,028, 41.1%); a parse-retry rollback (1,743, 6.5%); slot misrouting 0.
- **Mechanism for a recurrent-model slot.** It can resume only from a context checkpoint (made at the last user-message start and at prompt end minus 4), so when the next prompt's longest common prefix ends inside the previous user message the end-minus-4 checkpoint is rejected and the user-start one is used, re-prefilling one user message (380-460 tokens in all 38 steady-state calls). This step is inferred from arithmetic and source; the run logged at INFO, so CME-7S reruns at `-lv 4` to read it directly. The 0.95 bar stays; the gated basis moved to prompt-prefix (recorded smoke 0.868, projected about 0.99 after the layout fix, unconfirmed).
- **Instrument-validity read-through for memory evals.** All three local serving roles are recurrent hybrids, so any prefix-reuse claim for them is checkpoint-bound, not plain-LCP-bound.

#### Source References (2026-10-22 wrap-up sweep 10)

- [progress/2026-10/2026-10-22-hsprof1-reader-fix.md](../progress/2026-10/2026-10-22-hsprof1-reader-fix.md) — run-1 defects
- [progress/2026-10/2026-10-22-hsprof1-reader-fix2.md](../progress/2026-10/2026-10-22-hsprof1-reader-fix2.md) — empty derivation and the preflight tripwire
- [progress/2026-10/2026-10-22-hsprof1-claude-judge.md](../progress/2026-10/2026-10-22-hsprof1-claude-judge.md) — cloud judge backend
- [progress/2026-10/2026-10-22-3c4ca599.md](../progress/2026-10/2026-10-22-3c4ca599.md) — CME-7 outcome and judge-pin decisions
- [progress/2026-10/2026-10-22-workspace-f8.md](../progress/2026-10/2026-10-22-workspace-f8.md) — hybrid-role finding (RTE-PFX-LB1)

### Compiled Update — 2026-10-22 (wrap-up sweep 7): CME-7 smoke, live recall

**Confidence: verified** for the CME-7 smoke harness fix (research `76f5143d9`, `2e479ee01`; clbench quick_test against a FAKE endpoint only); **inferred** for the live runs (not armed).

- **CME-7 smoke is runnable but has produced no memory score.** Env `/mnt/raid0/llm/tmp/clbench-venv` (python 3.13.7, `clbench doctor` passes); the runner passed underscore flags (`--system.base_url`, `--system.max_context_tokens`) that clbench's argparse rejects (hyphens required), fixed; the poker quick_test ran against a fake endpoint only. Still needs the M-12 server on :8199 and the CME-5 sizing decision.
- **Episodic recall (M27 live-recall) is a window-ready job** (`m27_job.sh`: subprocess embedder, no ports, real-embedding proof), bundled in `s5-stackup-bundle` and not armed.
- **Memory-lesson mining caveat:** observation masking remains the default compaction; LLM-mediated memory consolidation must show a paired accuracy-per-cost win over a BM25 baseline before adoption.

#### Source References (2026-10-22 sweep 7)

- [handoffs/active/conversational-memory-eval-instrument.md](../handoffs/completed/conversational-memory-eval-instrument.md)
- [handoffs/active/memory-program.md](../handoffs/active/memory-program.md)
- [progress/2026-10/2026-10-21-queue-builders-3.md](../progress/2026-10/2026-10-21-queue-builders-3.md)

### Compiled Update — 2026-10-20 (wrap-up sweep 2): memory-augmented — where Engram stands, and what an embedder swap does to the memory stores

**Confidence: verified** for the recorded gate outcomes and the prepared-not-applied migration; **inferred** for the MemHarness/EvolveR-cluster reading, which rests on intake records.

- **Engram is a single open path.** Track A (LongCat-Flash-Lite CPU probe) closed negative on 2026-05-25 and stays closed: the model ran at production-relevant CPU rates (Q4_K_M decode 37 t/s, verified in the handoff's decision log) but scored 21/39 on the sentinel set against 26/39 for the deployed gemma4-MTP worker, and is slower than that worker. The family verdict is that n-gram-augmented MoE inference on CPU is technically viable; the checkpoint simply loses to what is already tuned here. The only live item is Track B Phase 0b (frozen-vs-cotrained proxy, roughly $50-150 of GPU time, gate B0 = 30% recovery ratio). Phase 0a (identity-at-step-zero, 36/36 CPU unit tests) is done. An agent asked to "make progress on Engram" should not restart Track A.
- **COUNT is parked behind that same gate.** The non-learned n-gram table family (already summarised below) is a monitor with a trigger, not a checkbox: it starts only when Phase 0b is authorized, and its pairing (paper-recipe table versus the cheaper off-recipe one) must be labelled.
- **The 2026-08 memory-cluster reading is a design lead, not a result** (`inferred`). The highest-value zero-training leads are a gradient-free principle-distillation-plus-retrieval arm, post-hoc reflection-redundancy (computable over traces that already exist) and programmatic feedback extraction. The 2026-10-06 source qualification stands: the memory-wipe comparison used unequal trial budgets and does not isolate write-side from read-side failure, so the "fourth mechanism" framing is not established. See `intake-989#record`.
- **Retrieval-side consequence for the episodic, skill and session stores.** The 2026-10-20 operator decision to adopt EmbeddingGemma 2 for REPL retrieval (see [search-retrieval](search-retrieval.md)) is gated to ship with the next production kernel, and it changes embedding dimension relative to the 1024-d stores in `faiss_store.py`, `memrl.py` and `sqlite_store.py`. A mismatched `session_embeddings.npy` is currently unlinked on load, so the prepared work is a refuse-and-keep fix plus a copy-then-swap re-embedding tool with rollback (dry-run only; never run on live stores). Rule for memory work: an index belongs to ONE embedding model, and any dimension change is an explicit migration, never a silent reload.
- **Voice-session memory has a fixed contract.** The accepted conversation-store source keeps every unseen message behind a monotonic summary frontier, refuses overflow rather than dropping history, preserves the prior summary on summarizer failure and respects session lease fences (synthetic SQLite controls only; no live store). See [multimodal](multimodal.md).

Open: Phase 0b authorization (operator/budget); real-trace re-check of the retrieval verdict (REPL-EMB-2.8) before any embedding-dimension change in a store.

#### Source References (2026-10-20 sweep 2, memory-augmented)

- [Engram conditional memory](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) — Track A closure, Track B Phase 0b, COUNT arm trigger, 2026-08-03 cluster.
- [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) — store-migration follow-ons and the one-model-per-index invariant.
- [Conversation stack](../handoffs/active/speech-and-multimodal.md) — session-keyed store and summary frontier source acceptance.

### Compiled Update — 2026-10-07: transporting state and characterizing storage do not validate memory meaning

**Confidence: verified** for bounded source contracts; semantic memory evaluation remains unassessed.

Signed non-JSON globals now pass through both checkpoint constructors into SQLite and restore under the existing restricted pickle boundary. Persister caps count JSON and signed envelopes together, and oldest-first eviction removes both representations. This repairs transport of already-supported values; it adds neither a broader pickle allowlist nor an aggregate chat cap. The separate sticky-timeout repair prevents reuse and persistence of a late-mutating environment, without claiming that its worker or host effects were terminated. ([Checkpoint transport](../docs/reference/signed-checkpoint-payload-transport.md), [REPL maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity))

UTM fixtures characterize eight store categories and five typed-parser batches with their own denominators. Accepted retention labels, unresolved source IDs and overwrite behavior are implementation facts, not semantic safety. Gold accuracy remains null and all six semantic axes unassessed. The existing Tulving chapter-Event/SQLite/FTS/navigation path now has accepted full synthetic coverage, while read-only MCP registration remains prospective source work. BEAM ingest provenance is now accepted after original 21/21 synthetic controls: future artifacts expose all-role source order, indexed range and pair-chunk granularity, without a real BEAM/model result. No new live memory-quality comparison follows. ([UTM conformance](../docs/reference/utm-synthetic-conformance-contract.md), [trace owner](../handoffs/active/memory-program.md#track-unified-trace-memory-service))

#### Source References (2026-10-07 memory boundaries)

- [Signed checkpoint transport](../docs/reference/signed-checkpoint-payload-transport.md) — original state round-trip and cap scope.
- [REPL maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) — terminal timeout versus worker cancellation.
- [UTM conformance](../docs/reference/utm-synthetic-conformance-contract.md) — structural/parser counts versus semantic gold.
- [Trace/memory owner](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — accepted Tulving backend and prospective consumers.

M19 now has an accepted diagnostic record specification carrying per-question confidence, honest typed/untyped provenance, unresolved states and immutable opaque value receipts. That completed specification implements no writer, calibrated threshold or enforcement; the writer is separately filed and its confidence gate still needs catalogue/model-specific calibration. [Episodic memory integrity](../handoffs/active/memory-program.md).

### Compiled Update — 2026-09-19: M-12a has run, and retrieval reaches the full-book ceiling

**Confidence: verified**: three scored arms, 686 questions each, ingested into the belief kernel. All figures are from [episodic-memory-integrity](../handoffs/active/memory-program.md) (M-12a, 2026-09-18).

#### Key findings

- **M-12a ran on 2026-09-18, the first memory-on vs memory-off A/B.** The operator waived the recipe's "the operator runs everything" rule for this window and freed the GPU. The handoff records this so a later reader sees the rule was waived on purpose, not skipped. Reader: `qwen3.6-35b-a3b-q8-gpu-mtp-longctx196k-np4` on the champion build, linkage PASS, 4 slots × 196,608 ctx. Variant `Udefault_Sdefault_seed0`, `book_sha16 afa5379c27e83459`, 196 chapters, 0 missing ground truth. Each arm's `context_mode_by_prompt` confirms that it ran the arm it claims.
- **Prefix reuse fired, which answers an open question below.** `SMOKE_PREFIX_REUSE: PASS`. The 104,698-token book costs 89.6 s cold. A follow-up reuses 102,650 tokens in 3.2 s. The book keeps its prefix **after an intervening 191,447-token BEAM conversation**, which is what the four slots are for. They are not there for throughput.
- **Headline: five-bin Simple Recall, bin 0 included.** memory-OFF **0.1893** (avg F1 0.2487, 7 truncated). memory-ON (`retrieved`) **0.6069** (F1 0.6432, 5 truncated). CEILING (`full` book) **0.6086** (F1 0.6189, 13 truncated). Retrieval is **within 0.3% of the ceiling** and ahead of it on avg F1. FTS5 chapter retrieval over the trace store buys essentially everything that putting the whole book in context buys.
- **The per-bin results carry the finding, and averaging hides it.** Per-bin avg F1 (OFF / ON / CEILING):
  - bin 0: 0.927 / 0.853 / 0.760
  - bin 1: 0.001 / 0.623 / 0.685
  - bin 2: 0.002 / 0.664 / 0.531
  - bin 3-5: 0.007 / 0.534 / 0.509
  - bin 6+: 0.010 / 0.360 / 0.558

  Bin 0 is the unanswerable set, where the correct answer is `"None"`. memory-OFF is excellent at declining and knows nothing else. The handoff treats that plain "I don't know" as a property worth keeping. The **full book is the worst arm at declining**: more context makes fabrication more likely there, but it helps most on the hardest 6+ bin. Reporting bin 0 separately would invert the ranking, which is why the headline keeps it.
- **Chronological Awareness (diagnostic only, pending the M-12d tau fix):** 0.109 OFF / **0.344** ON / 0.290 CEILING.
- **Caveat.** CEILING truncated 13 rows against memory-ON's 5, so the ceiling is slightly understated. 13/686 truncations could cover the 0.3% gap. **"Retrieval matches the ceiling" is established. "Retrieval beats the ceiling" is NOT.** Raising the `full` arm's answer budget would settle it.
- **Belief-kernel write side is wired.** Each arm's scorer emits `belief_measurements.jsonl` beside its artifact, ingested via `cli.py ingest tulving`: 3 units matched, 3 projected, 0 declined, 0 refused, 6 rows, 18 frames. The rows carry `metric_direction=higher_better`, `reps` (548 recall / 138 chronological) and `protocol_id epyc.vidya.tulving_episodic_capture.v1`. Artifacts: `artifacts/m12/run_20260918/`.
- **Three defects found during the run:**
  1. The recipe's §7 command omits `--model`, so `run_benchmark.py` enumerates all 71 models / 80 roles. It sent Tulving questions to the resident 35B reader **labelled as the embedder role**, a silent mis-attribution. Fix: add `--model qwen36_35b_a3b_mtp_q8_local` to the documented line.
  2. The belief sidecar path follows `--out-json`. Scoring every arm into one directory makes each arm overwrite the previous sidecar and silently lose rows. Fix: score each arm into its own run directory and check the row count per arm.
  3. Every result row has `prompt_tokens: null`, so per-question context cost (no-book vs 104K-token arm) cannot be recovered from the results file. This is adjacent to RTG-47.

#### Open questions

- Does "retrieval beats the ceiling" on avg F1 survive a `full` arm with a larger answer budget?
- Does the bin-0 abstention gap (retrieval 0.853 vs full book 0.760) carry to BEAM (M-12b), where abstention is excluded from the headline?

#### Source References (2026-09-19)

- [episodic-memory-integrity.md](../handoffs/active/memory-program.md): M-12a run, per-bin results, truncation caveat, belief-kernel ingest, and the three run defects.

### Compiled Update — 2026-09-17 (research-intake delta: typed decision records and a calibration-sourced confidence gate)

**Confidence: verified** for the filing and the measured calibration hazard; the record-design rationale below is analysis (**inferred**). The intake measurement is external (dive-verified, not this host).

#### Key findings

- **M-19 — typed decision records + confidence gate design: record spec dispatchable now; the live gate needs a calibration record.** TD-2 landed 2026-09-17 and was never the unlock (handoff corrected 2026-09-26): the gate threshold needs a calibration record for the memory-write catalogue on its model pin, with TD-2 as the method. Specify a memory-write record carrying per-question probabilities and a caller-computed confidence statistic; the gate threshold must come from that calibration record, **never from candidate softmax** — the intake measured 65% of a 7B's wrong fields above 0.90 confidence (intake-1474). Owner stub `typed-decision-plane.md` (RTG-56). ([episodic-memory-integrity](../handoffs/active/memory-program.md))
- **Why the record needs per-question probabilities at all** (inferred): the public typed-decision contract calls confidence an undisclosed statistic (intake-1472) and the local candidate-softmax readout is uncalibrated (intake-1474). A record that stores only the chosen value cannot be re-graded when a later calibration changes which answers were trustworthy.
- **Order effects are part of the record's truth conditions.** The independent rerank reproduction shows **24.7% order sensitivity** (intake-1486) — the same batching that makes the write cheap is the contamination axis TD-2 must measure, so the record should carry enough context (question order / batch shape) to audit it.
- **Write-side wiring precedes the first measurement run.** VB-TDP-1 requires one self-hashed ClaimTuple per TD-2/TD-3/PAW-3 run at the vidya source table — a tuple invented on read cannot gate a decision. ([vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md))
- **Operator steering names episodic-memory writes as a first-class target** for the one-pass call ("may also be relevant for fast routing and episodic memory writing"), which is why the memory record — not just the routing path — is in scope. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))

#### Open questions

- Which confidence statistic survives local calibration well enough to gate a memory write, and is it per (model, schema) or per question class?
- Does the record need to carry question order explicitly, or is batch-shape provenance enough to reproduce the contamination check?

#### Source References (2026-09-17 research-intake delta)

- [episodic-memory-integrity.md](../handoffs/active/memory-program.md) — M-19 (record spec open; the live gate waits on a calibration record).
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — the typed-decision contract and the calibration constraint.
- [vidya-belief-substrate-program.md](../handoffs/active/vidya-belief-substrate-program.md) — VB-TDP-1 write-side rule covering RTG-56.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — session record.

### Compiled Update — 2026-09-17 (evening): graph snapshots finally persist, kuzu stays uninstalled, and the v10 re-pin is ratified

**Confidence: verified**: orchestrator commits, focused tests and the root ratification commit. No
inference ran, and the production `kuzu_db` files were only copied, never opened in place.

#### Key findings

- **D-f3 is fixed (orchestrator `f853764f`).**
  - **The defect.** Both graph snapshot writers had been losing every snapshot. They called
    `save_checkpoint` with keyword arguments the store never accepted, and the `TypeError` was swallowed
    at DEBUG.
  - **Why the snapshots do not go into `checkpoints`.** `get_latest_checkpoint()` is the REPL restore
    source, so a snapshot row would shadow the real globals checkpoint.
  - **The fix.**
    - A new append-only `graph_snapshots` table is written by `save_graph_snapshot(run_id, data,
      snapshot_type, *, session_id, fencing_token)`.
    - A session-scoped write runs D-f's `check_fence` inside the insert transaction.
    - `_execute_repl` sets the session id and token only while the turn holds the lease. Otherwise the
      snapshot is run-scoped.
    - Both error paths now log at WARNING.
  - **Tests.** 9 cases, 8 of which fail on the old code. They include an AST guard over every
    `save_checkpoint` call in `src/`.
  - **Follow-up (D-f3a).** Nothing reads the table, and with `STATE_HISTORY_SNAPSHOTS` on it grows by one
    row per turn.
  - [sub-df3-etr](../progress/2026-09/2026-09-17-sub-df3-etr.md),
    [repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity)
- **The graph layer stays dormant: the operator ruled OP-KUZU = A.**
  - **Code changes (orchestrator `61793b38`).** A missing kuzu is now one WARNING line with no traceback,
    and so is lock contention from another process. The `[graph]` extra pins `kuzu==0.11.3`.
  - **A pre-existing bug.** Every graph class's `close()` was `pass`, so the file lock was never released
    in-process.
  - **What the on-disk graphs hold** (read from copies). The failure and hypothesis graphs have the schema
    and 0 rows. The routing graph has 7 LLMRole, 17 QueryCluster and 17 TaskType nodes.
  - **Why A was recommended.**
    - Kuzu takes an exclusive per-file lock even for `read_only=True`. Of 6 uvicorn workers, only the first
      would get graph scoring, so routing would depend on the worker.
    - Upstream kuzu was archived on 2025-10-10.
  - **What remains.** NIB2-78c, a single-owner graph process, applies only if the layer is revived.
  - [sub-nib2-7879](../progress/2026-09/2026-09-17-sub-nib2-7879.md),
    [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md)
- **The v10 episodic re-pin is RATIFIED (root `810a6a82`), which closes MHS-3d.**
  `multitier_v10_20260810/checkpoint_meta.json` now pins the purged files. `memory_count` went from 63925 to
  63921, and `checkpoint_sha256` from `a604276f` to `3b457d98`. The eval-leak cleanup is therefore complete on
  the live, offline and pinned production_best stores.
  [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)

#### Source References (2026-09-17 evening)

- [sub-df3-etr](../progress/2026-09/2026-09-17-sub-df3-etr.md): D-f3 defect, design and tests.
- [repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity): D-f3 tick and D-f3a.
- [sub-nib2-7879](../progress/2026-09/2026-09-17-sub-nib2-7879.md): kuzu dependents, lock behaviour, decision package.
- [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md): NIB2-78/78a/78b/78c.
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md): the v10 ratification and OP-KUZU ruling.
- [ratify_v10_episodic_repin_20260917.json](../artifacts/operator/ratify_v10_episodic_repin_20260917.json): the ratification record.

### Compiled Update — 2026-09-17 (afternoon): four memories out, and a retriever layer that was never on

**Confidence: verified**: purge receipt, `--verify` integrity output, and the API log.

#### Key findings

- **The eval-leak purge removed exactly 4 HumanEval/55 task memories from every store that held them.**
  - The signature was 190 leak shingles plus anchors. It flagged 4 ids and nothing else: 0 false positives
    across about 5.7k generic Fibonacci rows.
  - The live store went from 64,208 to 64,204 entries. The post-purge integrity check is HEALTHY:
    `id_map` in sync, 500/500 round-trips, and a vector diversity ratio of 1.187.
  - [sub-episodic-leak](../progress/2026-09/2026-09-17-sub-episodic-leak.md), [promptforge-mutation-safety-contract](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract)
- **The pinned production_best (v10) store is purged too**, but its manifest still pins the old digests
  until the MHS-3d re-pin is ratified. A v10 rewind no longer restores the memories.
  [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)
- **`GraphEnhancedRetriever` has not been running in the production API.** `kuzu` is neither installed nor
  declared, so every start falls back to `TwoPhaseRetriever`, and the failure-graph and hypothesis-graph
  stores (`model_registry.yaml:212-217`) are inert. Any past reading that credits graph-enhanced retrieval
  describes code that did not run. The decision is filed as NIB2-78.
  [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md)

- **Session state needed a cross-process lease with fencing, not a mutex (D-f, orchestrator `0d6d1dd2`).**
  uvicorn runs 6 API workers. Two `/chat` turns for one session on different workers restored the same
  checkpoint, and the later save erased the earlier turn.
  - A `session_leases` row carries holder, host, boot id, PID and `/proc` start ticks, plus a monotonic
    fencing token. It is acquired under `BEGIN IMMEDIATE`.
  - The lease can be taken over only on expiry or when the owner is proven dead. Session, checkpoint and
    delete writes check the token inside their own transaction. A refused write returns 409.
  - Measured in real forked processes: 6 × 8 leased read-modify-writes kept 48 of 48 updates. The
    **negative control without the lease kept 8 of 48**.
  - Found on the way (D-f3): the graph snapshot writers call `save_checkpoint` with a signature it never had,
    and the `TypeError` is swallowed at debug level, so those snapshots are silently dropped.
  - [sub-lease-etr4](../progress/2026-09/2026-09-17-sub-lease-etr4.md),
    [repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity)
- **Trace events can now pair runs across harnesses (UTM-P1, `dd24ed10`).** Schema v2 adds nullable
  `harness`, `seed`, `turn_ordinal` and `task_key`, plus a per-row `schema_version`, via an additive migration
  with no back-fill. A NULL version means the keys were never captured. `paired_runs()` groups by turn and
  harness, and pre-v2 content keys stay byte-identical. No live producer stamps the keys yet (UTM-P1a).
  [sub-utm-epd](../progress/2026-09/2026-09-17-sub-utm-epd.md),
  [unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service)
- **One embedding-segment assembler (EPD-3-R8, `d3f6062c`).** It is byte-identical to the old serializers
  over 3,000 randomized cases, except that texts over 2,000 chars are now capped and a None-valued failure key
  no longer embeds `None`. No re-embed is needed. `seed_memory` now raises after flushing a partial load (R6).
  [learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller)

#### Source References (2026-09-17 afternoon)

- [sub-lease-etr4](../progress/2026-09/2026-09-17-sub-lease-etr4.md)
- [sub-utm-epd](../progress/2026-09/2026-09-17-sub-utm-epd.md)
- [sub-episodic-leak](../progress/2026-09/2026-09-17-sub-episodic-leak.md)
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)
- [promptforge-mutation-safety-contract](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract)
- [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md)

### Compiled Update — 2026-09-17: M-12 is run-ready except for the GPU window, Hermes memory is complementary in data but competing in mechanism, and a budget primitive ticked in July never existed

**Confidence: verified** for the instrument code, tests, blocker closures and source-read Hermes
facts (pinned `hermes-agent@532a49f1`, orchestrator `0329ab10`); **inferred** for the GPU fit and
wall-clock estimates, which come from planning fits (the prefill figures are bench-class, and
anything beyond 32K is extrapolated). The memory-on/off A/B **still has not run**: the operator
deferred the M-12 GPU window on 2026-09-16.

Every zero-compute blocker in front of M-12 was closed on 2026-09-16, and both instruments now
express their arms. A token-level readiness pass then changed one premise of the 2026-09-08 section:
**BEAM's "100K" split does not fit a 128K context on our tokenizers.** Its median prompt is about
128K tokens and its longest about 191K. The package therefore sizes the run at 196,608 tokens per
slot with no truncation. Separately, a source-only audit of Hermes found no data overlap with the
orchestrator's episodic memory, but it did find extra un-overridden LLM traffic generated by Hermes'
memory machinery. And a July tick for the budget-conditional retrieval primitive turned out to
describe code that was never committed.

#### Key findings

- **Prompt lengths, measured with each model's own GGUF tokenizer (no forward pass).**
  - BEAM 100K vanilla (400 prompts), Qwen3.x tokenizer: p50 128,526, max **191,456**, with 160
    (40 %) above 131,072. On gemma-4, 200 (50 %) exceed 131,072.
  - Tulving 200ch full arm: 686 prompts, all about **104.7K**, sharing one book prefix. The memory-off
    arm is ≤ 72 tokens; the retrieved arm (top-5 chapters) is about ≤ 4.1K.
  - Every candidate's trained context is 262,144, so the binding limit is the configured server
    context ([OP-42 readiness](../progress/2026-09/2026-09-16-sub-op42-readiness.md)).
- **Recommended reader and run plan (option A, an estimate).**
  - Reader: Qwen3.6-35B-A3B-MTP-Q8_0 at np=4 × 196,608. It fits in about 54–55 GiB and prefills
    about 2.5× faster than the 27B proxy.
  - Budget: about 10 h of MI210 time plus a 10-minute checkpoint-reuse smoke.
  - **Prefix reuse decides whether the run fits.** Without it, the Tulving CEILING arm needs about
    18 h (35B), and 27B cold prefill of the full arm alone is about 45 h. Reuse works only through
    context checkpoints; that comes from reading the code and has not been observed.
  - The M-12 claim is a within-reader delta, so no CPU role is required. It will not be comparable
    to the June CPU `ingest_long_context` SRS, which used a different model and a 20ch book
    ([OP-42 readiness](../progress/2026-09/2026-09-16-sub-op42-readiness.md),
    [episodic-memory-integrity](../handoffs/active/memory-program.md)).
- **B1 was a silent wrong-ground-truth defect, now closed.** The 200ch set could not be selected
  (`get_adapter` builds `cls()` with the 20-chapter default), and question ids collided: **all 456
  20ch ids also appear among the 686 200ch ids, with different prompts.** A 200ch run scored before
  the fix would have graded 456 answers against the wrong questions. After the fix:
  - `TULVING_CHAPTERS` drives both the producer and the scorer;
  - the stored June run re-scores identically with `--chapters 20` (456/456 rows
    `legacy_prompt_verified`);
  - `--chapters 200` refuses all 456 rows.

  B2 (BEAM `rag` and `trace` arms), B3 (explicit budgets: Tulving max_tokens 1024, BEAM 2048, with
  temperature 0, `enable_thinking=false` and `cache_prompt: true`) and B5 (eval recipes plus
  `smoke_prefix_reuse`) also landed, merged to research `main` at `cfbfa448`. B3 also exposed a
  latent defect: `/completion` hard-coded `cache_prompt:false`, which would have defeated prefix reuse.
  B4: the judge is gemma-4-26B-A4B-it-ORIG-Q8_0 (operator 2026-09-16). B7: the research `.venv`
  still lacks pandas ([m12-blockers](../progress/2026-09/2026-09-16-sub-m12-blockers.md)).
- **CME-1 and CME-4 closed.**
  - The BEAM judge now calls the model once per nugget (`judge_beam_run.py`). Unjudged questions are
    listed rather than scored 0.0, and the fold refuses to run while any remain. A resume bug that
    exited 3 forever was fixed in `194a83a9`.
  - BEAM data is staged at HF rev `3205395e`.
  - The Tulving adapter gained `context_mode` ∈ {none, retrieved, full}. `full` reproduces all 456
    stored June prompts byte for byte. `retrieved` searches a private trace store, and on the 19ch
    book with top_k=3 its prompts average 8.2k chars against 50.9k for full.
  - Both scorers refuse an `--arm` that contradicts the recorded prompt headers or
    `context_mode_by_row`
    ([CME instrument](../handoffs/completed/conversational-memory-eval-instrument.md),
    [sub-memeval](../progress/2026-09/2026-09-16-sub-memeval.md)).
- **M-12e re-verified.** The June Tulving run re-scores to SRS 0.5530 under the pre-fix scorer and
  0.5684 (366 questions) under v2. Historical CAS v1/v2 is 0.1593; approved EPYC
  **CAS v3 is 0.0704** (15 eligible, 7 eligible partials at zero, 30 short-gold
  exclusions; [definition and evidence](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md)). The fresh v2 summary is
  byte-identical to the committed rescore, and three leftover unannotated 0.5530 quotes in
  bulk-inference-campaign were corrected. One finding weakens the SC67 doctrine: all 456 stored
  prompts carry the `Book narrative:` header, so the arm *is* recoverable from producer-authored
  data, even though the run still emits zero belief rows ([sub-memeval](../progress/2026-09/2026-09-16-sub-memeval.md)).
- **Hermes vs orchestrator memory (HS-4 input): MIXED.**
  - **Complementary in data.** Hermes remembers the *user*: MEMORY.md and USER.md, capped at 2,200
    and 1,375 chars and frozen into the system prompt at session start. The orchestrator's episodic
    store holds *routing* Q-tuples. The two share no store, and the `/v1` endpoint reads and writes no
    orchestrator memory.
  - **Competing in mechanism.** Four Hermes memory paths send LLM calls that reach `:8000` without
    the session's overrides: `flush_memories`, compaction, and two paths HS-1g missed. One is
    `session_search` summarisation. The other is the background review agent, which runs every 10
    turns with a fresh session id and re-sends the whole conversation.
  - **Compaction re-keys the session id**, so any trace ingest must follow `parent_session_id`.
  - **Recommendation.** Partition option (c) if Hermes is chosen; reject routing Hermes memory into
    the orchestrator store (b) or adopting Hermes memory instead (d). Every measured run uses option
    (a), with all Hermes memory disabled. M-12 is fenced today because its trace arms build private
    per-run stores ([Hermes memory](../progress/2026-09/2026-09-16-sub-hermes-memory.md)).
- **Two latent defects found in that audit.** `/v1` builds its REPL without a retriever, so
  `recall()` falls back to `EpisodicStore().search_similar(...)`. That method does not exist, and the
  exception is swallowed, so **`recall()` is silently dead for every `/v1` client.** Also,
  `hermes-config.yaml` declares a `mempalace:` block that Hermes never reads, so the claimed "H-8
  MemPalace memory" is not wired ([Hermes memory](../progress/2026-09/2026-09-16-sub-hermes-memory.md)).
  **Both are fixed (orchestrator `83c7ed2f`, root `91d56181`):** `/v1` REPLs now receive the shared
  retriever and `hybrid_router`, and the legacy fallback calls the real `embed_exploration` +
  `retrieve_by_similarity` instead of the non-existent methods; a failure logs at ERROR and returns
  `status:"unavailable"`, so an empty result is distinguishable from a broken one, and `STUCK()` skips
  unavailable payloads. The inert `mempalace:` block is commented out, because MCP servers are read
  only from `mcp_servers:`. The `/v1`-should-have-recall decision is **yes** — `recall()` is a tool of
  the orchestrator's own REPL, not client access to the store
  ([sub-recall](../progress/2026-09/2026-09-16-sub-recall.md)).
- **UTM-M7/M8 were a phantom tick, now fixed.** The 2026-07-29 ✅ said `select_budgeted_records()`
  existed in `src/trace/navigation.py`. `git log --all -S` finds it on no orchestrator or research
  ref. The text arrived as a staged-file ride-along in an unrelated commit. The function was
  re-implemented to spec (orchestrator `74418b3c`, merged `d748b4c7`; 44 trace tests pass). It is
  still pure, default-off and has no callers. No wiki or belief claim relied on it, but the KB-RAG
  manifest indexed the false text until the next rebuild. **This corrects** any earlier statement on
  this page that the primitive landed in July
  ([UTM handoff](../handoffs/active/memory-program.md#track-unified-trace-memory-service),
  [sub-utm-m78](../progress/2026-09/2026-09-16-sub-utm-m78.md)).
- **Trace text search ranked by recency, not relevance.** `query(text=...)` said bm25 but ordered by
  `ts_utc DESC`, so a limited search kept the newest matches, and RRF fused a recency rank. Fixed in
  `6302b381` (merged `21172688`): bm25 is now applied before LIMIT, and `order="recency"` is
  available explicitly. No recorded result was affected
  ([sub-trace-bm25](../progress/2026-09/2026-09-16-sub-trace-bm25.md)).

#### Open questions

- Does context-checkpoint prefix reuse actually fire on the champion for single-message M-12
  prompts? The smoke test is ready (`a6491b9e`) but waits on the deferred GPU window.
- M-12f and M-12i retain CAS construction and prospective offline replay work. M-12g now gates explicit SRS comparisons by source/gold/bin compatibility; matching bins alone do not establish equal book difficulty.
- UTM-M9, the no-memory control arm in the eval tower, remains an operator-gated trust-boundary ask.
- The precedence rule is still undecided: does an explicit `x_*` override beat Hermes profile prose?
  (The dead `/v1` `recall()` half of this item is closed — see above.)

#### Sources

- [episodic-memory-integrity](../handoffs/active/memory-program.md): the M-12 blocker status, M-12a/b command changes, M-12e re-verification, M-12j progress
- [conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md): the CME-1 and CME-4 closures and the BEAM arm gate
- [unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service): the UTM-M7/M8 re-implementation and the bm25 note
- [2026-09-16-sub-recall.md](../progress/2026-09/2026-09-16-sub-recall.md): the `/v1` recall fix, its tests and the inert `mempalace:` block
- [2026-09-16-sub-op42-readiness](../progress/2026-09/2026-09-16-sub-op42-readiness.md): token statistics, KV/GPU fit, prefill estimates, blockers B1–B7, OP-42 options A–D
- [2026-09-16-sub-m12-blockers](../progress/2026-09/2026-09-16-sub-m12-blockers.md): the B1/B2/B3/B5 fixes, B1 verification, review fixes
- [2026-09-16-sub-memeval](../progress/2026-09/2026-09-16-sub-memeval.md): M-12e re-score, the SC67 recoverability finding, CME-1/4 detail
- [2026-09-16-sub-hermes-memory](../progress/2026-09/2026-09-16-sub-hermes-memory.md): the Hermes and orchestrator memory inventories, interaction analysis, options and verdict
- [2026-09-16-sub-utm-m78](../progress/2026-09/2026-09-16-sub-utm-m78.md): the phantom-tick forensics
- [2026-09-16-sub-trace-bm25](../progress/2026-09/2026-09-16-sub-trace-bm25.md): the trace ordering bug and its callers

### Compiled Update — 2026-09-08: the memory A/B that never existed now has instruments, an operator gate, and a do-not-copy checklist

**Confidence: verified for every filed/landed state below** (rows read from the handoffs, commits
`945c8820`-era landings referenced where closed). **The A/B runs themselves remain compute-gated and
have not run**; the instrument admission is an operator decision currently queued, not a ratified
one. External reference numbers are quoted as floors/sanity checks only, per the rows that filed
them.

#### M-12 — the protocol is written; the instruments sit behind OP-42 in the operator queue

M-12 ("run the memory-on vs memory-off A/B that has never existed in either repo") is the only thing
that will answer "does episodic retrieval help" with evidence. Filed 2026-09-07 via research-intake,
the protocol is **two instruments, in order, judge/scorer held fixed across every arm**, and the
admission itself is an **operator decision (OP-42, queued)**: admit BEAM 128K and Tulving 200ch/100K
and grant one inference window — M-12a (Tulving) first, M-12b (BEAM) second; eval-pool registration
is a separate decision from adoption as an instrument (CJ-GATE precedent; MEASUREMENT.md is
human-amendment-only). Rows are compute-gated: filed, never run.

- **M-12a — Tulving 200ch/100K first.** Variant `Udefault_Sdefault_seed0`, chapters=200 (the
  adapter already resolves this to the 196ch parquet on disk). Three prompt-matched arms:
  memory-OFF (question + answer contract, no book), memory-ON (`src/trace` retrieval fills the
  context), CEILING (full book — what the adapter does today). **Headline on the five-bin Simple
  Recall Score WITH bin 0 included** — the hallucination bin is the point. Chronological Awareness
  is reported separately as a diagnostic until the tau fix (M-12d/M-12e) lands; Entities/Times/
  Spaces are reported separately from Event-contents/Full-details; identical list-only + "If none,
  say 'None'" contract on every arm; deterministic scorer, no LLM judge.
- **M-12b — BEAM 128K second, abstention EXCLUDED from the headline.** BEAM's Vanilla column =
  memory-off, its `pair_chunk` RAG column = the naive-memory control, our trace/navigation surface =
  the only new arm. Headline on the five-ability discriminating core; instruction-following,
  preference-following and event-ordering reported separately. Prompt-match all arms — do NOT give
  the memory arm a closed-book instruction the memory-off arm lacks.
- **M-12c — the pre-run do-not-copy checklist, seven items**, each traceable to a site in MemPalace
  issue #125: (1) report BEAM's own fold, never a binarised micro-average; (2) ingest BOTH roles,
  never user turns only; (3) no synthesis `max_tokens` below what the highest-nugget ability needs;
  (4) judge model != reader model, held FIXED across arms; (5) no SSL bypass — stage under
  `/mnt/raid0/llm/data/eval/` with a verified digest; (6) identical retrieval budget AND chunking
  for control and arm; (7) prompt-match all arms, closed-book instruction included.
- **M-12d — external reference curves are floors and sanity checks, never targets.** Tulving: the
  authors' shipped 12-arm results (548 rows × 12 arms on disk) — chapter-chunk RAG beats full 100K
  in-context for all four published models. BEAM: issue #125's Raw ChromaDB arm (49.0% author fold /
  55.7% BEAM fold at 100K) is a **sanity floor** — far below it means a configuration bug, not a
  finding; it is NOT a target (that run discarded assistant turns and capped answers at 512 tokens).
  Harness caveat: upstream BEAM's published evaluator passes `probing_question` to all ten
  evaluators but omits it from the judge prompt; in its 100K split, all 40 abstention prompts use a
  one-item refusal rubric. This reference therefore does not measure question-conditioned
  responsiveness or multi-criterion abstention ([judge source](https://github.com/mohammadtavakoli78/BEAM/blob/b2da22eac88bb0874c64665f13457eb99835774a/src/evaluation/compute_metrics.py),
  [100K prompt files](https://github.com/mohammadtavakoli78/BEAM/tree/b2da22eac88bb0874c64665f13457eb99835774a/chats/100K)).

#### M-12e — DONE 2026-09-14: THREE scorer defects, fixed, and this page's quoted numbers refreshed

**Done 2026-09-14** (research `dcb769c1`). There were **three** defects, not two, and all three were
settled by counting against the benchmark authors' own shipped artifacts rather than by reading prose.
In `score_tulving_run.py`: (i) the unconditional `simple_inputs.append(scored)` (at `:121`) now fires
only when `get_style == "all"`, so Simple Recall is computed over the 366 recall questions as the paper
defines it — the subset is settled by counting (`result_lenient_all_book_200.csv` has 548 rows; the
196-chapter `df_qa.parquet` has 548 `get=="all"` rows of 686); (ii) `chronological_tau` (def at `:51`)
now returns 0.0 unless the matched set covers the FULL ground truth, with
`chronological_tau_detail()` reporting coverage, the uncovered `tau_raw` as a diagnostic, and a
per-question status. (iii) **Found in the same scope**: the five Simple Recall bins keyed on
ground-truth ITEM count, but the paper bins on matching EVENTS — reproducing the authors'
`bins_items_correct_answer` column matches 686/686 on `n_chapters_correct_answer` and only 629/686 on
`n_items_correct_answer`; `nb_events` now rides in the prompt metadata and the `nb_gt` fallback is
reported, never silent. The scorer reads stored responses — no model loads — so run `20260619_141212`
was **re-scored offline** to
`benchmarks/results/runs/20260619_141212/tulving_score_rescored_20260914.json`, leaving the original
`tulving_score.json` untouched. **SRS 0.5530 → 0.5684** (subset fix alone 0.5755, bin fix alone
0.5402); **CAS 0.1593 → 0.1593**, unchanged only because no partial-coverage question on this run
matched ≥2 items — so the tau defect is real and **latent**, not harmless. The paragraphs on this page
and in [benchmark-methodology.md](benchmark-methodology.md) / [context-management.md](context-management.md)
that quoted SRS 0.5530 have been refreshed accordingly, and `SCORER_VERSION = 2` now rides in every
scored artifact so a v1 and a v2 figure cannot be compared by accident.

#### M-12e rider — the scorer version is a write-hook gate, and CAS stays a diagnostic (2026-09-14, noninf sweep)

**Confidence: verified** — offline re-score of stored responses plus the benchmark authors' shipped
artifacts; the scorer loads no model and opens no socket, so nothing here consumed an inference
window. Three durable consequences of M-12e that the numbers above do not carry on their own:

- **`SCORER_VERSION` is enforced, not advisory.** A v1 and a v2 Tulving figure are different
  quantities under one name, so the belief-kernel write hook (`tulving_episodic_capture.py`, SC67)
  **refuses** any row with `scorer_version < 2`. Re-scoring an old run does not promote it either:
  run `20260619_141212` never recorded which arm it was (memory-off / retrieved / full book), so it
  stays pre-hook and emits zero claim rows. The corrected numbers are compiled knowledge on this
  page; they are deliberately *not* belief-kernel claims.
- **EPYC Chronological Awareness v3 remains diagnostic on the 20ch set.** OP-M12F
  (2026-11-11) selects gold≥2 and zero credit for eligible partial retrieval.
  CAS v3 is **0.0704**: latest F1 0.4075, order -0.2667 over 15 eligible questions
  (7 partial at zero, 8 fully scored), excluding 15 empty and 15 singleton gold
  lists. Historical v2 CAS 0.1593 included all 45 ordering questions and is
  superseded for prospective EPYC reporting. Paper equivalence is unverified.
  The ROOT scorer payload defaults to v3; research deployment and SC67 admission
  remain separate. [Scoring note and reproducible diagnostic](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md).
- **Why the attribution split above is load-bearing rather than bookkeeping**: the two fixes move the
  headline in *opposite* directions on run `20260619_141212` (20 chapters / 456 QA) — the subset fix
  raises SRS, the bin-basis fix lowers it — so quoting either one in isolation, or reporting only the
  net, misstates the correction. avg F1 stays a diagnostic over all 456 questions and is unaffected by
  either.

The underlying **defect class** — a composite metric folded over the wrong population, invisible in
every per-question artifact because each row's `f1` was correct — is compiled on
[benchmark-methodology.md](benchmark-methodology.md); it is not restated here.

Sources: [`episodic-memory-integrity.md`](../handoffs/active/memory-program.md) — EVL-10
M-12e, the three scorer defects and the SC67 write-hook refusal;
[`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md) —
the re-score entry with the attribution split and the CAS-validity count;
`epyc-inference-research` `dcb769c1` — `SCORER_VERSION = 2`, `chronological_tau_detail()` and the
`20260619_141212` rescored artifact; [intake-408#record](../research/intake_index.yaml) — the Tulving
benchmark record whose shipped per-question results settled the subset by counting.

#### CME-1..4 (EVL-50) — the two adapters M-12 needs are filed with their harness defects attached

The EVL-50 stub owns the instrument work: a BEAM 128K/100K adapter and a `context_mode` axis on the
existing Tulving adapter — the two pieces our five-suite long-context roster lacked. Adapter
authoring is pure code; compute-gated work is filed, never run.

- **CME-1** — `BEAMAdapter` registered at the five enumerated points of the intake-1330#record dive
  (`_get_long_context_adapter`, `ADAPTER_SUITES`, the `get_adapter` dispatch, `ROLE_SUITE_MAP`);
  loads `Mohammadta/BEAM` 100K (20 rows; `probing_questions` is a STRING needing
  `ast.literal_eval`); emits `scoring_method: "llm_judge"` with the nugget list in `scoring_config`
  so the served-judge path scores per-nugget, not per-answer.
- **CME-2** — the FOLD as an explicit tested contract: per-question mean of three-valued nugget
  verdicts, per-ability mean, unweighted headline mean; rubric micro-average and binarised counts
  only as labelled secondary diagnostics; the unit test a synthetic all-0.5 run scores **0.500, not
  1.000** — the exact mutation that catches a `>= 0.5` binarisation regression.
- **CME-3** — the **BEAM harness-defect note must ride wherever a BEAM number is quoted, ours or
  anyone's**: the judge never sees the probing question (all ten `evaluate_*` functions accept
  `probing_question` and discard it, against a prompt that mandates a responsiveness check), and
  all forty reviewed 100K abstention rubrics are single-item refusal templates. Both are properties of the PUBLISHED
  artifact and apply retroactively to Table 1 and every third-party quote.
- **CME-4** — `context_mode {none, retrieved, full}` on the Tulving adapter's `_row_to_prompt`
  (:582), `retrieved` routed through the FTS5 + `navigation.py` surface. Load-bearing detail: the
  `"context"` key the adapter already emits at :637 is **INERT** — `run_benchmark.py` never reads it
  — so each arm must be expressed in the prompt itself.

#### UTM-B1..B4 — the trace/memory read surface is the retrieval backend for both arms — and it was mis-described before

The 2026-09-07 update corrects the bearing text's "zero consumers": the `src/trace` read surface
(`navigation.py`: `search_records`, `search_conversation`, `get_records`, `get_conversation`,
allowlisted `read_file`, pure RRF k=60 — no ingest, no schema mutation, no embedding call) has
**exactly one non-test consumer, `src/trace/cli.py:22`** — the gap is registration (UTM-B1:
`ms.search`/`ms.expand` model-facing tools), not construction. UTM-B2 exposes that surface as the
BEAM memory backend — embarrassingly parallel by construction (one retriever/prefix reused across
all 20 questions, no cross-question accumulation); UTM-B3 makes the ingest FILTER a first-class
experimental parameter (a silent role filter or chunking choice moves the score more than the
retrieval algorithm); UTM-B4 routes the Tulving `retrieved` arm through the same surface — the
backend half of CME-4. UTM-M9's mandatory no-memory control arm stays an operator-gated
MEASUREMENT.md trust-boundary ask; M-12a/M-12b satisfy its intent and **UTM-M9 must not be ticked**.

#### Riders from the same wave: the memento correction, the REPL digest boundary, and BEAM as CF-3c corroboration

- **Memento (2026-09-07) — the sawtooth/duplicate-processing argument is banked for the summarize
  family WITH the correction that inverts the naive reading**: the axis on which prefix+sliding
  beats a summarize/last-k family is **accuracy-per-second and GPU utilisation, NOT raw
  throughput** — last-k is 1.54× FASTER in tok/s at 32K. Filing it without the correction would
  propagate an error into a GPU-gated decision. Relevant to Memento Failure Mode 1 (excessive
  generation) and the reasoning-compression Tier-3+ comparison.
- **REPL session memory (D-h/D-i) — the namespace digest is NOT a rendering job**: `variable_lineage`
  records name, type, provenance and tier but never **shape** (`state.py:450-462`, re-verified
  2026-09-07), so a digest built from lineage alone would silently lie about shape — and lineage is
  written only for checkpoint-surviving variables, omitting exactly the un-picklable ones most worth
  naming. Companion row D-i: enumerate and BOUND every kernel-to-context channel and make
  auto-rendering of the cell final expression opt-IN — do NOT adopt "make `print` the sole egress"
  (the source has seven channels and auto-prints the final expression; the model must opt OUT).
- **BEAM Table 8 corroborates the CF-3c masking anchor from a different group**: removing working
  memory BEATS the full system at 100K–1M (0.327 vs 0.311 at 100K) — a self-published negative
  result (the paper's own abstract contradicts it) that independently supports the masking anchor
  context-folding already mandates. Full context-folding compilation lives on [Context
  Management](context-management.md), not here. Harness caveat: the published judge omits the probing question; the 100K abstention fixtures use one refusal criterion. These figures remain harness-limited observations. [MAIN source review](../artifacts/ni08/beam-caveat-source-20261007/README.md).

#### Source References (2026-09-08 memory-instruments compile)

- [`episodic-memory-integrity.md`](../handoffs/active/memory-program.md) — the M-12
  protocol block (M-12a/b/c/d/e) filed 2026-09-07 with its intake anchors and the OP-42 pointer.
- [`conversational-memory-eval-instrument.md`](../handoffs/completed/conversational-memory-eval-instrument.md)
  — the EVL-50 stub: CME-1..4, the fold contract test, and the BEAM harness-defect note.
- [`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — the
  2026-09-07 update: UTM-B1..B4, the one-consumer correction, and the UTM-M9 operator-gate note.
- [`master-handoff-index.md`](../handoffs/active/master-handoff-index.md) — OP-42 (queued):
  instrument admission and the single inference window, M-12a before M-12b.
- [`memento-block-reasoning-compression.md`](../handoffs/active/context-and-token-economy.md#track-memento-block-reasoning-compression)
  — the 2026-09-07 sawtooth correction (`intake-1315#04`).
- [`repl-session-memory-maturity.md`](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) — D-h/D-i:
  the shape-capture-before-digest boundary and the kernel-to-context channel enumeration.
- [`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) — the BEAM
  Table 8 CF-3c corroboration row.

### Compiled Update — 2026-08-08: memory operations need provenance, calibrated verification, and a no-memory control

**Confidence: verified for artifact scope and local design routing; external for reported benchmark gains.**

The new memory sources agree on a useful operation vocabulary but not on evidence quality. VerMem's
paper defines versioned `ADD|UPDATE|DELETE|RETRIEVE|FILTER|SELECT_EPISODE|SUMMARIZE|NOOP` actions and
reports a material semantic-verifier ablation, while its released repository supplies only structural
and lexical rules—not the load-bearing DeepSeek semantic judges or a complete durable runtime. Mem0
adds practical local scoping, conflict retrieval, mutation history, and manual update/delete, but its
current default extraction path has drifted to ADD-only and the paper's efficiency figures omit memory
construction/write cost. Memory-R1 usefully separates a manager from an answer-time distiller and
applies downstream outcome credit, but releases no training implementation and shows non-uniform gains.

Two negative controls bound the design. Cognitive Workspace's apparent reuse advantage is structurally
forced by a zeroed RAG control, a truthy match predicate, cumulative counter leakage, and dependent
statistics; it is a regression fixture, not evidence for a memory system. ActiveMem's parallel gist
workers are worth comparing, but its memory is task-local, the runtime is unreleased, and raw content
can become unrecoverable unless every gist retains a resolvable evidence pointer.

The EPYC design consequence is a default-inert shadow layer over immutable raw events: append-only
operation envelopes, source references, actor/scope, before/after versions, rollback links, tombstones
that are explicitly distinct from physical erasure, separately calibrated structural and semantic
verification, and independent answer-time distillation. Evaluation must include no-memory/full-context,
raw append-log retrieval, Context-Folding, shadow mutation proposals, and gist extraction under
restart, cross-session, conflict, staleness, poisoning, deletion, rollback, and raw-source recovery.

### Compiled Update — 2026-08-25: the episodic store gains a decision-labelling axis (landed, unpopulated) and a rollout-accounting design (scoped, not landed)

**Confidence: verified** for the schema/landing facts (test counts, column/index/backfill
state read from the RAO/ReDel spike and the 2026-08-03 episodic-store audit) and for the
"scoped, not implemented" status of the rollout accounting (2026-07-29). The cluster-level
depth evidence (`max_depth` direction-of-effect, the escalation-prediction surface) is
compiled on [Agent Architecture](agent-architecture.md) and [Routing Intelligence](routing-intelligence.md)
(N17) and is pointed to, not restated.

#### The 5-sub-decision labelling axis: the schema landed, no producer ever wrote it

The orchestration-trace survey (intake-548) identified the **stopping-decision gap** — no
published RL method trains the *stopping* decision — and proposed the five-class taxonomy
`{when-to-spawn, whom-to-delegate, how-to-communicate, how-to-aggregate, when-to-stop}` as a
labelling axis over stored events. That axis was wired into the episodic store on 2026-05-19 as
step-3 pre-work of the RAO/ReDel substrate spike (`rao-redel-subdecision-taxonomy` branch,
commit `8bf985c`, never pushed): an `OrchestrationSubDecision` enum with
`DEFAULT_SUBDECISION = None` — deliberately the **opposite polarity** to `assigned_role`'s
worker-default — so unknown input normalises to None and never coerces; a `sub_decision`
column plus index on `MemoryEntry` with idempotent `ALTER TABLE` migration; a
substring-heuristic backfill script (`backfill_sub_decision.py`, dry-run-safe); and 29 tests
(9 taxonomy / 3 migration / 6 writer-round-trip / 7 classification-heuristic / 4 backfill),
all passing alongside the pre-existing episodic-store suites (79 total).

**The load-bearing follow-up is that nothing ever populates it.** The 2026-08-03 episodic-store
audit (compiled on [Agent Architecture](agent-architecture.md)) found `sub_decision` with a
column, an index, a dataclass field, a `store()` parameter, an INSERT binding, a passing test,
and a **written-but-never-run backfill script — and zero producers**. The earlier rationalisation
that "NULL *means* not a sub-decision" was **retracted** in that audit: like `assigned_role`
(0/59,337 rows), a column that is 100% NULL across the store is a capability that does not
exist. The writer wire-in was always deferred to the ReDel step-3 phase A (behind
`RLM_USE_REDEL=1`), which never ran. **Rule carried from the audit: the store's decision axes
are dead until a producer writes them; count rows, not columns.**

#### Rollout-tree accounting: the SkyRL design is scoped, requires review, and is NOT the sub_decision label

SkyRL's `examples/train/rlm` (intake-868, Apache-2.0, dive-verified 2026-07-21) contributes a
training formulation whose parent/child **rollout-tree bookkeeping** — `parent_rid` / `depth` /
`child_index` with reward propagation — is reusable as an *accounting model* for nested
sub-agents without adopting any RL. Scoped 2026-07-29 onto the episodic store as an **additive
SQLite migration, deliberately making no code change**:

- **Minimal data contract:** nullable `rollout_id` (one root-to-leaf execution), immediate
  `parent_memory_id` (the direct parent — never a model/task id), non-negative `depth`,
  non-negative `child_index`; roots carry NULL parent and depth 0; existing rows stay NULL on
  all four fields.
- **Reward semantics:** retain each event's observed `q_value`; any parent/child credit
  aggregation is computed read-only or in a separately named derived report — never written
  back over parent or child rewards.
- **Compatibility surface:** extend `MemoryEntry`, the `store()`/`store_immediate()` keyword-only
  inputs, and every projection used by `retrieve_by_similarity`, `get_by_id`,
  `get_all_memories`; idempotent DDL; index only `(rollout_id, depth, child_index)` after a
  query-plan justification.
- **Required independent review before implementation** (graph index classifies
  `EpisodicStore` HIGH blast radius: 77 upstream, 27 direct): verify DDL, writer/read
  projections, FAISS/SQLite consistency and concurrent migration; add
  fresh/migrated/legacy/round-trip tests.

Do not conflate the two axes: `sub_decision` labels *what kind of decision an event was*;
the rollout fields link *which tree the event belongs to*. The 2026-07-29 scoping note is
explicit that the existing label is not rollout accounting.

#### The depth evidence that motivates both axes — carried by pointer

The direction-of-effect caveat is the reason a decision axis exists at all: RLM depth-1 *lost*
on Kimi K2 OOLONG (86.6 → 60.0) but *rescued* a total failure on DeepSeek OOLONG (0.0 → 42.1),
so depth must be gated on predicted base-attempt failure rather than pinned (compiled as
Routing Intelligence N17, whose training data — the "will frontdoor fail?" surface, 10,528 pos /
56,457 neg, status Ready — is exactly what the store's labels were meant to feed). The missing
local instrument — OOLONG, absent from every suite — is recorded as the blocker for a
first-party depth-0-vs-depth-1 A/B on the spike. All three belong to the routing/eval planes;
this page's ownership is the store schema they depend on.

#### Source References (2026-08-25)

- [`rao-redel-substrate-spike.md`](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike) — the 5-sub-decision taxonomy step-3 pre-work (files, LoC, 29 tests, polarity caveat), the Step 1/2 substrate results (depth-0 on every natural sample; forced-delegation arm-A truncation finding), the SkyRL rollout-tree accounting scope with its minimal data contract and review requirement, and the OOLONG adoption consideration.
- [`2026-05-19-rao-rlm-cluster.md`](../research/deep-dives/2026-05-19-rao-rlm-cluster.md) — the cluster source: intake-548's 5-sub-decision taxonomy and stopping-decision gap, intake-547#01's model-dependent depth direction, and the RAO/ReDel substrate framing.
- [`meta-harness-optimization.md`](../handoffs/completed/meta-harness-optimization.md) — the RLM-pattern coverage baseline (≈80%, R1–R6) that the taxonomy work extends and the Tier-3 in-house fallback the spike arbitrates.
- [intake-868](https://github.com/volcengine/verl) in [`research/intake_index.yaml`](../research/intake_index.yaml) — SkyRL `examples/train/rlm`: the parent/child rollout-tree accounting model (rollout_id / parent / depth / child_index) adopted as the accounting shape; `intake-547#01` for the depth direction-of-effect.
- [Agent Architecture](agent-architecture.md) — the RAO + RLM substrate cluster and the 2026-08-03 episodic-store audit that retracted the "NULL is correct" framing and counted the zero producers.

### Compiled Update — 2026-08-03: the useful half of the memory literature does not need gradients

**Confidence: inferred — single-ablation results on small models, no CIs, no seed variance reported.
Recorded as a strong lead, not a settled result.**

The most stack-relevant number in this cluster sits in an ablation table that the paper citing it never
reports: on a 3B model, **principle distillation + retrieval with RL DISABLED scores 0.357, beating the
same system's RL-only arm at 0.325**, and reaching **93.5% of the full system's 0.382**. The citing
paper presents that work as its exhibit for "memory + RL is harmful"; the work's own ablation shows its
memory machinery *without gradients* outperforming pure RL.

**Why this matters here specifically**: we cannot train. A literature whose headline results all require
RL is one we can read but not use. This result says most of the value is on our side of the line.

Two further portables, both zero-training and both computable over traces we already have:

- **A redundancy metric over stored reflections** (`SequenceMatcher ≥ 0.85`) — pure log post-processing,
  no inference cost, and **computable retroactively** rather than needing new capture.
- **Programmatic feedback extraction**: parse tool output for the concrete failure fact instead of asking
  the model to self-diagnose. Measured effect on entity grounding: **0/121 → 134/156 (86%)** correct
  target-object mentions. The *mechanism* and the *metric* transfer; the rates are largely a weak-model
  artifact at n=2 environments and do not.

#### Three methodological traps this cluster illustrates

1. **A "(reproduced)" baseline can reproduce nothing.** One paper's reported baseline for a cited system
   is labelled reproduced — but that system **never evaluates on those benchmarks at all**; the metric
   name appears zero times in it. There was no original to diverge from, and the label asserted fidelity
   to something that does not exist. *Check that the original number exists before treating a delta from
   it as a finding.*
2. **Reported decimals can rule out the stated denominator.** No common per-category denominator ≤200
   reproduces one paper's six reported cells; the minimum consistent denominators imply ~2,045 episode
   outcomes. **Recomputing the implied denominator from published decimals is a cheap integrity check**
   that needs no access to anything.
3. **The arm you want to port may be the weakest effect in the paper.** The test-time memory effect —
   exactly the gradient-free piece a port would target — is **+2.2 pp at z ≈ 1.94 on one seed with no
   CI**, while the effects that survive sampling noise are the training-time ones we cannot use. *Check
   the significance of the specific arm you intend to adopt, not the paper's headline.*


### Compiled Update — 2026-07-29: agent-experience memory — store shape, budget-conditional retrieval, and the curve nobody has measured

**Confidence**: the design conclusions are **verified** in the sense of resting on
convergent independent evidence plus a first-party falsification precedent; every
external number is **observation-grade** under MEASUREMENT.md and gates nothing.
Note that these items were filed by a single session across four handoffs — the
corroboration is between the *external sources*, not between our own records.

#### Store shape: append-only, raw trajectory retained alongside the derived item

The strongest design signal in the batch is a convergence from opposite
directions: one external system arrives at "keep the raw trajectory alongside the
derived `{title, description, content}` item" **by construction**, and our own
prior work arrives at it **by falsification**. This settles a previously open
question in the autopilot distiller: **promotion must NOT remove raw
trajectories from L1.** The dual-layer experience bank is therefore scoped as an
**additive upper layer** over the existing per-case store (SQLite + FTS5); what
is missing is pattern distillation and similarity retrieval, and since FTS5 is
lexical this needs an embedding column (BGE servers already resident on
`:8090-8095`). The reference design leaves its own retrieval parameters and
eviction policy undefined — those are our decisions, and an unbounded bank is a
real hazard for a long-running autopilot.
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M1, §UTM-M2

**Auditable `delete` is the structural differentiator.** A three-verb write API
(`insert` / `update` / `delete`) plus a mandatory "When NOT to Use" section on
every stored record maps onto the existing `APPEND`/`CREATE`/`UPSERT` surface;
the missing verb is the **auditable delete**, and first-class deletion rather
than implicit decay is what separates the systems that worked in these
comparisons from the heuristic-management systems that underperformed.
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M3

#### Retrieval: k is a measured parameter, and it must be budget-conditional

Do not port cosine-top-1. Two convergent facts: the k-ablation **loses half the
benefit by k=4** (49.7 / 46.0 / 45.5 / 44.4), and the one independent 35B
replication **failed specifically at the retriever** after an embedder swap —
which is exactly the substitution we would make with local BGE. Any sweep needs
**k=1** and **episodic-only** control arms.
[`engram-conditional-memory.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) §Research Intake Update 2026-07-29

More consequentially, **k must be a fraction of remaining window budget, not a
fixed integer**. An independent third-party benchmark on a different backbone
finds **six of fifteen memory methods scoring BELOW the no-memory baseline at a
128K budget** (worst: −7.0pp), with the count of sub-baseline methods running
3 / 4 / 3 at 16K / 32K / 64K and **doubling at 128K**. The mechanism is
**context-budget competition** — injected memory displacing live history — and it
**must not be conflated** with our own recorded late-decay-from-store-growth
failure. Two different diseases; conflating them produces the wrong fix. Design
consequences: inject retrieved items only while live history occupies more than a
fraction of the window and **inject nothing once the untruncated history fits**;
cap injection as a fraction of remaining budget; and add a **no-memory control
arm** to every memory A/B — six published methods lose to no-memory at 128K and
**would have shipped undetected without one**.
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M6–M9;
[`engram-conditional-memory.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) §budget-conditional rider

#### Budget the write gate DOWN, not up

The admission judge in one system measures at **72.7% accuracy** and the paper's
own simulation shows ground-truth labels buy only **+4.8pp of a 13.4pp effect**,
with judge accuracy in the **70–90% band forming a plateau**. Therefore the
distiller's write gate should use the **cheapest adequate local judge** — not an
eval-tower call, not a frontier model. A second system reinforces this: its
advantage comes from the auditable three-verb write API, not from an expensive
admission judge. **Contrast**: in a third system the admission test *is*
load-bearing. The two gate different things, so do not generalize one budget to
the other.
[`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) §AP-29a

#### Correction — do not carry "best overall" forward

An independent benchmark places the memory system whose **schema** we are
adopting **LAST of 13** on Cross-Episode Knowledge (Easy split); the earlier
"second behind ACE" reading recorded in this repo was **wrong**. It *is* best
among memory methods on In-Episode Execution at 16K/32K/128K — but even there a
**plain long-context baseline beats all fifteen methods**. Keep the store-shape
adoption; drop the ranking claim wherever it appears. (The same source carries an
unflagged defect of its own: one table's 64K column duplicates a different
table's progress-score column, invalidating that paper's 64K conclusions — so
even the corrected ranking is quoted only at the budgets that survive.)
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M10;
[`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) §dive table

#### The measurement that does not exist — an EPYC-original deliverable

**No paper in this set reports a per-window (non-cumulative) success-rate versus
store-size curve** — and one of them concedes the gap in its own Future Work. The
published figures are **cumulative**, and a cumulative curve is *structurally
incapable* of showing late decay: the per-window curve can fall while the
cumulative curve still rises. Building that instrument is blocked on no external
dependency and is required in any memory A/B before an adoption decision.
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M5

#### Retrieval alongside grep, not instead of it

A widely-relayed reading of an agent-retrieval paper — "14.92 / 9.84 / 8.33"
treated as retrieval scores — is wrong: those are **counts of grep/rg/find shell
invocations**, and the same paper's Table 2 has the **dense retriever winning**
(90.0/86.0 vs 89.0/83.0). The transferable finding is **behavioural
substitution**: it argues for retrieval *alongside* grep, not against an
embedding index.
[`internal-kb-rag.md`](../handoffs/active/knowledge-pipelines.md) §2026-07-29 dive corrections

#### Source References

- [`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — UTM-M1..M10: store shape, additive layering over `src/trace/`, three-verb write API, the missing per-window instrument, 128K context-budget competition, and the ranking correction
- [`engram-conditional-memory.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) — utility-aware retrieval over the adopted schema; k-ablation and the replication that failed at the retriever; budget-conditional k
- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — AP-29a write-gate budget and the judge-accuracy plateau; the CORE contrast
- [`internal-kb-rag.md`](../handoffs/active/knowledge-pipelines.md) — corrected retriever reading (call counts, not scores)
- [`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) — dive-outcome table incl. the duplicated-column defect in the ranking source


### Compiled Update — 2026-09-26: Shared Notes Need a Grounding Gate and a Prefix-Stable Block Before They Exist

**Confidence: verified** for the source readings (DeLM, Proxifield and EvoHarnessBench were dived); no shared-notes block exists in the lane yet, so none of this is measured here.

The curation-layer row (D-d in the REPL session-memory handoff) gained two acceptance criteria. Both are for whatever first creates a notes block shared across delegated or REPL workers.
- **Admission is gated deterministically first.** A note's cited span must appear verbatim in its source, and a note that claims a result must reference an execution present in the session record. An optional worker-tier semantic check may follow; admission is never routed to the architect. The only component DeLM ablates is admission verification (60.1 → 55.2 on LongBench-v2 without it, one model), and its cheapest form is a verbatim reference check (intake-1803#6, intake-1803#4).
- **Cost bound.** Notes are written on events, not on every step. The verbatim check runs against the writer's own tool output at 0 LLM calls, and each admitted note may cost at most one extra model call. Compression and LLM faithfulness stages stay off unless an A/B on a fact-pooling workload shows they pay. The one independent cost curve for a synchronous every-agent-every-step board runs 10.8–12.6× the no-communication cost at every N, and its only win is fact pooling (intake-1820#1, intake-1820#3, intake-1820#4).
- **The notes block is a prefix by construction.** It is rendered append-only, byte-identical across viewers, and placed before any per-worker, per-step or tool content. The check is a static test plus a reuse reading from `/slots` `n_prompt_tokens_cache`. DeLM argues for prefix reuse but never measures it, and its released prompts break the prefix conditions; this criterion guards against exactly that failure (intake-1803#2).

#### Source References
- [REPL session memory maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) — the D-d acceptance (added 2026-09-26).
- [Orchestration prior-art Stage-3 plan](../docs/research-intake/orch-prior-art-stage3-plan-20260926.md) — P1-F and P4-12.


### Compiled Update — 2026-10-20: COUNT is a non-learned memory family, held as an Engram Track B arm behind Phase 0b

**Confidence: verified** for what the Engram handoff files; the paper claims (`intake-1988#record`, `intake-1989#record`) are external and are restated only as the handoff reports them.

COUNT is a parameter-free corpus-statistics memory: a frozen host-RAM table maps each n-gram history (orders 1-6) to its top-32 next tokens with 8-bit scores, and the input embedding adds the score-weighted sum of the model's own unembedding rows. The handoff's reading is deliberately narrow. The measured gains are for models pretrained with COUNT at 1B or below, nothing in the source shows the input embedding helping a model not trained with it, and the abstract headline (57%) is not reconciled with the body (46-89% compute-equivalent). It informs Engram as a non-learned alternative to hashed learned tables and is not a deploy action.

The filed consequence is a monitor, not a checkbox. Trigger: Track B Phase 0b is authorized to start. Then add one proxy arm: the released standard 1B plus a COUNT table, the COUNT input behind a zero-init scalar gate, train the gate only, and compare the recovered fraction of the COUNT-pretrained gain with the hashed-Engram frozen retrofit at the same 30% recovery gate. The pairing must be stated exactly: the paper recipe uses the COUNT-trained 1B with the 797.5 GB table, so the 17 GB table with the standard 1B is an off-recipe cheaper variant and must be labelled so. The gate-only retrofit is an untested design, the released examples are CUDA/H200 OLMo-core code, and an MI210 port is not assessed. Track A (LongCat-Flash-Lite CPU probe) stays closed negative and Phase 0b remains gated on a cloud or GPU budget decision.

#### Source References (2026-10-20 memory delta)

- [Engram conditional memory](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) — COUNT intake update and the Track B arm trigger.
- [Delegation context pre-assembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — VibeMemBench note: dive the released harness before adopting a coding-agent memory comparison.
- [Vidya belief-substrate program](../handoffs/active/vidya-belief-substrate-program.md) — write-side rules any future memory measurement must follow.

### Compiled Update — 2026-10-21 (sweep 3): memory-lesson revision, SkillBank readout and CL-Bench instrument specs

- UTM-R1 specifies (design only, no run) a lesson-revision A/B: arm B revises retrieved lessons after a labelled outcome using only the lesson's source trajectory plus the outcome, as append-only supersession on the existing `superseded` retention state and `previous_event_id`; arm A is forward-only reflection; both keep a raw-trace baseline and a no-memory control, run under P-AB-1 with N >= 100 per arm. UTM-M9 stays operator-gated. ([UTM handoff](../handoffs/active/memory-program.md#track-unified-trace-memory-service), 2026-10-20)
- M-23 supersedes the pooled-mean go/no-go for SkillBank: the readout is per cell (role plus model pin as served), skill-on minus skill-off with a task-level bootstrap 95% CI and the share of negative role-domain cells, never one pooled delta. It is gated on M-11a populating a bank (the bank is empty today). M-24 is an advisory-only literal-constant lint for distilled skills; M-25 makes the first re-distil an arm-labelled, composition-reported pool. K3 records the sign prior (SkillsBench -1.3, SkillGenBench about 0, SkillLearnBench +20.3; 37 of 150 cells negative). ([episodic-memory-integrity](../handoffs/active/memory-program.md), 2026-10-20)
- CME-5 specs a thin registered CL-Bench system that sends each turn to the orchestrator /v1 endpoint (CL-Bench routes via LiteLLM with no `api_base` through the ICL/notepad path); CME-6 recomputes paired stateful-minus-stateless gain from shipped run files with zero inference. For memory features the HIL checklist also requires logging whether the retrieved entry was present in the prompt and whether the response used it. ([conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md); [HIL design](../docs/design/harness-improvement-loop-design-20261006.md))

Sources: [unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service); [episodic-memory-integrity](../handoffs/active/memory-program.md); [conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md); [harness-improvement-loop design](../docs/design/harness-improvement-loop-design-20261006.md).

### Compiled Update — 2026-10-21 (sweep 4): cache-friendly injection and the conversational-memory eval results

**Confidence: verified for code and recorded results; the payoff of block packing is unmeasured until RTE-LOG-1 and B7-LOG-1 produce real chunk logs.**

- **Block packing for reusable injections.** `reusable_blocks.py` (orchestrator `fc02209d`) renders canonical text and packs SkillBank `format_for_prompt` and `build_routing_context` output into content-addressed blocks of at least 256 tokens with stable delimiters, behind `ORCHESTRATOR_CACHE_FRIENDLY_INJECTION` (default OFF; 18 new tests, 290 caller tests). Follow-ups: CFI-1 and CFI-2 (episodic memory), REPL-EMB-CFI, B7-LOG-1 (wire the block records into the request log).
- **Conversational-memory eval (M-24, M-25, CME-6, DCP-14, CT-13; zero inference).** CME-6's recomputed gain differs from the paper's Table 1 by -1.8 points (GPT-5.4) and -1.4 (Sonnet 4.6) with overlapping intervals; a literal-lint and pool labelling in `distill_skillbank` landed (orchestrator `3d31fa0b`); DCP-15, CT-14, CT-15, M-26 and WP-15.2 follow.
- **Why chunk-level KV reuse is infrastructure rather than a bet.** The REPL retrieval path re-retrieves the same 256-token chunks across turns after different text each time, and episodic memory and SkillBank put a small heavily reused library into many requests, while coding-agent traffic is append-ordered and already about 99 percent prefix-cacheable (see kv-cache.md, sweep 4).
- **Dead path.** The corpus retriever fails per request against an index deleted on 2026-07-04; RTE-CORPUS-1 cleans it up after the operator runs the registry flag-off ratifier.

Sources: [Episodic memory integrity](../handoffs/active/memory-program.md), [REPL turn efficiency](../handoffs/active/harness-program.md#track-repl-turn-efficiency), [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval), [Conversational memory eval instrument](../handoffs/completed/conversational-memory-eval-instrument.md), [Progress cachefriendly-inject](../progress/2026-10/2026-10-21-cachefriendly-inject.md), [Progress noninf-memeval](../progress/2026-10/2026-10-21-noninf-memeval.md)

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **HS-PROF-1-RULE proposed: keep admission-schema profile writes opt-in.** Adopt as default only if mean paired delta >= +0.03 on the target ability and >= -0.01 on the other, with an exact one-sided sign test p <= 0.025. Applied to BEAM 100K (80 items/arm, n = 40 per ability): IF +0.0125 (3/2/35, sign p 1.00), PF -0.0104 (4/7/29, p 0.55), so the outcome is KEEP OPT-IN; `PREF [category]` stays the default.
- **The null is uninformative about small effects.** Sign-test power at n = 40 is 0.06-0.15 (15% non-ties) or 0.19-0.46 (30% non-ties); n = 160 reaches 0.42-0.99 and n = 320 0.77-1.0.
- **HS-4-PB-TRUNC:** `build_architect_investigate_prompt` truncated the question to 2,000 chars and evidence to 3,000, hitting 99.5% of `hotpotqa` and all `longbench` pool prompts on the delegated path; the fix is ticked, with the DCP-6 long-prompt latency check waiting on an architect window.
- **CME-TRV-DOC:** the Tulving retriever docstring was stale; `order="relevance"` (bm25 before LIMIT) has been the default since 2026-09-16.

Sources: [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [Conversational memory eval instrument](../handoffs/completed/conversational-memory-eval-instrument.md)

### Compiled Update — 2026-10-27 (operator wiki sweep, workspace-58)

**Confidence: verified** (descriptive composition, no predeclared threshold).

- **M-27(d) live recall, 8 fixed queries, k=10, real 1024-d embedder.** Pooled top-80: seed 53 (66%), eval_or_external 13 (16%), pre_label_legacy 8 (10%), autopilot 6 (7.5%). Five of the 8 queries return 10/10 seed. "extract fields from a csv file" returns 8/10 eval_or_external, and "escalate after repeated failure" returns 0 seed. `interactive_label_available: false`: the write path has no interactive/cron label. ([episodic-memory-integrity](../handoffs/active/memory-program.md) M-27d; [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md); `/mnt/raid0/llm/tmp/fillers-3c4ca599/out/m27-live-recall.json`)
- **Next (M-27d.1):** add an interactive/cron source label at write time and re-run. Deciding whether eval/external rows stay in the default pool or go behind a `context.source` filter is a retrieval change, and it needs a flagged A/B, not a silent filter. ([episodic-memory-integrity](../handoffs/active/memory-program.md))
- **CME-7S** passes the prompt-prefix cache gate (0.9977); see [kv-cache](kv-cache.md). ([conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md))
- **The D-RI preview comparator has no result** (90/90 `bad_final`); see [benchmark-methodology](benchmark-methodology.md). ([repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity))

Sources: [episodic-memory-integrity](../handoffs/active/memory-program.md), [conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md), [repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity), [2026-10-27 harvest](../progress/2026-10/2026-10-27-workspace-58.md)


### Compiled Update — 2026-10-28 (CME7T-v2 records the diagnostic denominator; efficacy remains unanswered)

**Confidence: verified for the native record fields directly inspected; the closed-run digest seal remains pending.** No measurement warrant is reconstructed from the readout.

- CME7T-v2's source repair separates a failed v1 baseline hand from the diagnostic accounting, retaining worker, hand, interaction, attempt, response ID, validation, token and finish events. The native readout inspected eight workers and supports 20/20 scheduled hands completed, 57 response events, one invalid schema response followed by a recovered retry, and no length events.
- This cohort is diagnostic under its own predeclaration and a different experimental build from historical CME-7S. It does not establish bounded-rationale efficacy or justify a comparison with the historical kernel. The strict closed-run SHA-256 verifier has not been rerun; the readout explicitly does not claim digest verification. Existing response-source reader and planning canary remain open; no new grading ladder was introduced.

Sources: [conversational-memory instrument handoff](../handoffs/completed/conversational-memory-eval-instrument.md); [native repair packet checkpoint](../progress/2026-10/2026-10-27-native-repair-packets-2255.md); [launcher repair and enrollment progress](../progress/2026-10/2026-10-28-launcher-repair-and-enrollment.md); [Vidya belief substrate program](../handoffs/active/vidya-belief-substrate-program.md). Native read-only audit: `/mnt/raid0/llm/tmp/refactor-01a16fc3/cme7t-native-readout/READOUT.md`.

### Compiled Update — 2026-10-29 (wrap-up sweep)

**Confidence: verified descriptive composition; no predeclared threshold.**

- **M-27(d) live recall ran** (8 fixed queries, k=10, real 1024-d embedder with `use_fallback=False`). Pooled top-80: seed 53 (66%), eval_or_external 13 (16%), pre_label_legacy 8 (10%), autopilot 6 (7.5%). Pollution is concentrated: 5 of 8 queries return 10/10 seed rows; "extract fields from a csv file" is 8/10 eval_or_external. Box M-27 stays unticked.
- **M-27d.1 filed:** the store cannot separate interactive from autopilot writes; adding a `context.source` label and any recall-side filter needs a flagged A/B, not a silent filter.
- **M-12e-a:** the Tulving adapter's dataframe load now fails loudly (research `ccc41d4b`), with pyarrow/pandas present in the research venv.
- **UTM-P1b** (Hermes ingest stamping) dropped from scope since Hermes was not selected.

Sources: [episodic-memory-integrity](../handoffs/active/memory-program.md); [unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service); [conversational-memory-eval-instrument](../handoffs/completed/conversational-memory-eval-instrument.md).

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for unit-level source behavior (focused suites pass); **unmeasured** for live-service volume and any recall-quality effect.

- **Graph snapshots are now bounded.** Orchestrator `0151a3db` makes `save_graph_snapshot` keep the newest 100 run IDs and 100 rows per retained run (configurable, positive-integer validated), pruning oversized legacy history on the next write inside the existing fenced transaction; 23 tests cover ties, cross-session scope, stale-fence refusal and rollback. Checkpoints and results are untouched; D-f3a stays open until live API volume is confirmed with D-f1. ([repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity))
- **Context-folding quality monitor survives restarts.** `CompactionQualityMonitor` is serialized into the LangGraph checkpoint projection (orchestrator `30aa952e`) and restored from plain checkpoint data; a durable SQLite test reopens a fresh saver and restores the values (153 focused tests). Existing feature flags are unchanged. ([2026-10-30 progress](../progress/2026-10/2026-10-30.md))
- **Pointer-only cross-session resume is a monitored variant, not a plan.** Mainplane-style resume (one sentence plus the old log path) differs from our summary-plus-findings resume and our session search being unreachable from the REPL; trigger to file an arm is D-c1 numbers plus TOC-MP-4 showing pointer-only recall at least matching summary+pointer. No result exists for either. ([repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity))
- **DeltaMem R13 is a partial native attempt.** The first repaired GPU run stopped at its deadline with 16/500 base source rows (eventqa 11/16, 0.6875 recall, F1 0.813) and no DeltaMem rows, so there is no Gate 2 comparison. ([delta-mem-reproduction](../handoffs/active/model-evaluation-queue.md#track-delta-mem-reproduction))

Sources: [repl-session-memory-maturity](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) · [delta-mem-reproduction](../handoffs/active/model-evaluation-queue.md#track-delta-mem-reproduction) · [episodic-memory-integrity](../handoffs/active/memory-program.md) · [2026-10-30 progress](../progress/2026-10/2026-10-30.md)


### Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- A renewed 75-second GPU native smoke exercised one retrieval question and writer with cleanup; it is launcher qualification only, not the full INF-12 quality outcome. [Source](../handoffs/active/model-evaluation-queue.md#track-delta-mem-reproduction)
- Explicit probe tags suppress immediate and replay episodic scoring; one literal matching row had 8,641 updates but historical request provenance is unknown. External rewards are outside this filter. Recall is seed/import/explicit-write scoped, not automatic live exploration learning; M-20 efficacy remains open. [Source](../handoffs/active/memory-program.md)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- Programmatic feedback extraction is done: a parser pulls concrete failure facts from tool output instead of model self-diagnosis (APP `1b988feb`, CI 41280199807, 214 passed). Reflexion v2 (intake-989#03) is itself parser-plus-LLM, and its object-mention gain is paper-specific, not a local rate. [engram](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory), [progress](../progress/2026-11/2026-11-01-ni-programmatic-feedback.md)
- REPL-EMB-5.1: a SEARCH primitive for OAB-8 scouts delegates to the existing `ContextSearchIndex`, preserves pointer provenance and builds no index (48 tests). INF-78 owns wiring; no retrieval-quality claim. [repl-embedding-retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval)
- `query_memory` maps ACM-style recall onto existing spill pointers: default off, session-scoped, exact-quote only, refuses artifacts over 12,000 characters (APP `233338749`, 79 passed). No efficacy claim. [progress](../progress/2026-11/2026-11-01-query-memory.md)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- Qwenputer (intake-2550#record, intake-2574#record; [w1_mem](../research/deep-dives/ws58-20261031/dives/w1_mem.yaml)) compiles a RISC-V RV32IM CPU, with no training, into 11 GDN-type layers prepended to Qwen3.5-4B; RAM, registers and PC live in their recurrent state (alpha=1, beta=sigmoid(128), one-hot l2-norm keys). The "RAM" is in compiler-built layers, not Qwen's pretrained GDN state, so it is not evidence that a served model's own recurrent state is exact.
- Benchmarks are author-reported at n=40 per set (one problem = 2.5 points): div_big base/Qwenputer/tool 72.5/97.5/95.0, mul_big 55.0/97.5/100, so a tool matches in-weights execution. The blog's "NUPA 48.6% to 100%" belongs to the earlier CHIP-8 model, not this one (intake-2550#record).
- Numerics (intake-2574#record): bf16 is bit-exact against the IR on fla chunk and fused-recurrent kernels (18 runs); fp32 gives 0 wrong tokens but 70-400 dims per run are not bit-exact.
- Derived: MEM-1 (cheap screen, autokernel champion) adds a one-hot RAM oracle to GATED_DELTA_NET tests on an experimental branch, bit-exact for power-of-2 cases; MEM-2 (cheap screen, KPF) hashes recurrent state before/after checkpoint restore or fork, targeting KPF-18.0b item 2 (1 of 12 CPU pairs not bit-exact); MEM-3 declines an in-weights calculator for serving (~1.6-2x weight bytes per token for accuracy a tool already matches), flagged for operator review.
- Open-ontologies certificate pattern (intake-2558#record): an untrusted Rust reasoner emits a per-triple certificate and an independent Lean-4 checker sharing no code re-checks it. Derived MEM-4/MEM-6 (vidya): a standalone `scripts/vidya/cert_check.py` verifier of the gate certificate, binding to frontier and as_of, non-hard until a month of zero false refusals.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2178#record (Evo-Harness): Independent-ish evidence that LLM self-judged outcomes poison harness evolution (Table 4) and that small/open solvers gain little from evolved skill libraries; Table 1 effect sizes are not cited. Verdict adopt_patterns, integrated; linked to episodic-memory-integrity.
- intake-2182#record (AutoSkill): Design reference only for SkillBank maintenance (query-only extraction, add/merge/discard against the nearest existing skill, versioned merge, abstain-below-threshold retrieval); it carries no evidence of benefit. Verdict adopt_patterns, integrated.
- intake-2190#record (Raw Experience to Skill Consumption study): A fourth, structurally different datapoint making skill benefit a distribution over (domain, consumer, extractor) cells: mean about +2 pp, a quarter of cells negative, local Qwen consumers worse. Verdict adopt_patterns, integrated; linked to episodic-memory-integrity.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 18 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-21, IDs 2214–2340 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2214-2340.md)

- intake-2237#record (Honcho memory infrastructure): Usable as a source of prompt and schema wording for HS-4 section 3.1 profile memory, not as evidence of memory quality since its performance claims are vendor-only. Adopt-patterns; linked to unified-trace-memory-service.
- intake-2249#record (SkillClaw): Aggregates session trajectories across users, groups them by referenced skill and runs an LLM evolver to update skills; dive was PARTIAL (sections 1-5, tables). Worth-investigating, monitor; linked to episodic-memory-integrity.md.
- intake-2251#record (SkillGraph): Citable as a design reference for typed skill dependencies and maintenance-threshold vocabulary only; the graph-vs-flat margin is not evidence because the flat control matches. Adopt-patterns; linked to episodic-memory-integrity.md.
- intake-2259#record (Coalition-Aware Skill Reliability): Knockout audits of MemSkill banks show 'coalition pollution' where an outcome gate admits a skill that hurts when paired; the arXiv v1 PDF has no appendix. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2289#record (SkillsVote): Couples pre-task agentic search of a structured skill library with post-task decomposition of trajectories into skill-linked subtasks; extended tables and prompts not read. Worth-investigating, monitor; linked to episodic-memory-integrity.md.
- intake-2301#record (Demystifying Agent Skills): Skills built from the same trajectories beat direct workflow memory by +6.06 pp (CI [+0.76, +11.36]) but skill versus raw is +2.84 pp with a CI spanning zero; narrows the wave-2 characterisation. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2311#record (MemSkill): A shared bank of memory-operation skills (Insert, Update, Delete, Skip) with a PPO-trained controller choosing a top-K subset; the acceptance rule was confirmed as a best-so-far comparison. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2318#record (Agentic Skills in the Wild): On SkillsBench (84 tasks, 3 runs per condition) Claude Opus 4.6 pass rate falls from 55.4 force-loaded to lower as the setting becomes realistic, confirming retrieval-setting dependence. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2333#record (Managing Procedural Memory in LLM Agents): Static skills raise full-pass accuracy by +2.8 points on average across 13 models, measured as best of handcrafted or LLM-generated skill minus no skill. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2337#record (SWE-Skills-Bench): Across 49 public SWE skills (~565 tasks, Claude Code with Haiku 4.5), 39 skills change the pass rate by zero and the mean gain is +1.2 points (89.8 to 91.0 percent). Adopt-patterns, integrated; linked to episodic-memory-integrity.md.

#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2395#record (Measure Before You Manage): paper concerns task-local working memory, not cross-session lessons; protocol history read from Appendix F. Verdict adopt_patterns; linked to dev-harness-trace-mining.md.
- intake-2396#record (Agent Memory Distillation): headline gains use same-benchmark memory; the paper own disjoint re-run retains most but not all (BFCL about two-thirds), one student, single run. Verdict adopt_patterns; linked to dev-harness-trace-mining.md.
- intake-2408#record (Agent Memory characterization): a cost characterization of QA-recall memories with no evidence that memory content changes agent behaviour; transferable content is cost discipline. Verdict adopt_patterns; linked to dev-harness-trace-mining.md.
- intake-2410#record (ERL): the one source in its group running a held-out A/B of injected lessons; supplies a design template (disjoint split, pass^3, random-k and reward-free controls). Verdict adopt_patterns; linked to dev-harness-trace-mining.md.
- intake-2431#record (Self-generated in-context examples): exemplar injection helps on held-out tasks (+4 to +16 pts) under strict split, with GPT-4o-mini on 3 benchmarks and no token-cost measurement. Verdict adopt_patterns; linked to unified-trace-memory-service.md.
- intake-2432#record (Environment test-time adaptation): exploration-time environment knowledge rather than lessons from the agent own trajectories; closer to a pre-task probe than ERL. Verdict worth_investigating.

#### Run 2026-10-30, IDs 2529–2534 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2529-2534.md)

- intake-2530#record (MemGPT): Confirmed that summary, searchable full history and agent-initiated recall shipped in 2023 with a summary-vs-search evaluation, setting the novelty of intake-2522#record to LOW. Adopt-patterns; handoff tool-output-compression.

#### Run 2026-10-31, IDs 2535–2544 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2535-2544.md)

- intake-2542#record (SWE Context Bench): The abstract's "reduce runtime and token cost" was overturned for the controlled setting. Worth investigating; memory-infrastructure repos (Mem0, OpenViking, LangMem, Supermemory) declined at the two-wave cap.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch f, workspace-58)

**Confidence: verified** — 5 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-08-03-ids-938-990 — [digest](../research/deep-dives/intake-digests/2026-08-03-ids-938-990.md)

- intake-988#record (EvolveR): The dive found a gradient-free ablation (principle distillation plus retrieval) that beats the paper's own RL-only arm, portable to an inference-only host and similar in shape to the adopted ReasoningBank baseline. Correction: it never evaluates on ALFWorld or WebShop; it is a multi-hop QA paper. Verdict adopt_patterns, dive-verified; handoff engram-conditional-memory.

#### Run 2026-08-21-ids-1218-1251 — [digest](../research/deep-dives/intake-digests/2026-08-21-ids-1218-1251.md)

- intake-1228#record (KernelBlaster): The dive found a persistent CUDA knowledge base of state/optimization/score entries queried on unseen tasks, with reported geomean speedups of 1.43x/2.50x/1.50x; the Level 3 subset size is never stated, the repository was never shipped, and the system is CUDA/Nsight-bound. Verdict adopt_patterns, dive-verified; handoff autokernel-research-loop.
- intake-1229#record (KernelSkill): The dive's load-bearing correction: the long-term memory is hand-curated by the authors before any run and never written to by the system. Code is a CUDA/NCU pipeline with no license; the typed skill-record schema (bottleneck-to-method mapping) is the narrow takeaway. Verdict adopt_patterns, dive-verified; handoff autokernel-research-loop.
- intake-1230#record (EvoKernel): The dive found value-driven, stage-conditioned memory retrieval (Q-values per memory item) lifting correctness from 11.0% to 83.0%, with the 3.60x median speedup measured over initial drafts, not PyTorch. No code is released and the toolchain is Ascend C. Verdict adopt_patterns, dive-verified; handoff autokernel-research-loop.
- intake-1231#record (KernelEvolve (Meta)): The dive found the most reusable idea in the family is a knowledge base partitioned by epistemic type (constraints, guidance, and more), but the paper provides no ablation of its memory components. Verdict worth_investigating, deliberately weaker than its siblings for evidential reasons; dive-verified; handoff autokernel-research-loop.

### Compiled Update — 2026-11-09 (Tulving CAS scoring validity, M-12f)

- On run 20260619_141212 (scorer v2, 456 rows) 30 of 45 chronological questions are structurally tau 0.0 (`nb_gt` < 2), 7 are `partial`, 8 fully scored. CAS as committed 0.1593 (tau -0.0889); excluding `nb_gt` < 2: 0.0704 (tau -0.2667); fully scored only: -0.0462 (tau -0.5000). Latest-State F1 is 0.4075 throughout. The headline is inflated by the zero-fill because defined tau values are negative (0.0 x7, -1.0 x6, +1.0 x2). Do not publish CAS from the 20ch set; report defined/partial counts or the legs separately. Paper convention unverified; code unchanged. Offline re-score protocol (M-12i) is a protocol result, never a back-filled claim tuple ([tulving-scoring-validity](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md)).

Sources: [tulving-scoring-validity](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md)

### Compiled Update — 2026-11-18 (REPL state lanes: containment, Monty, handles)

- **Containment became the default for REPL session state.** `exec_containment` defaults ON after 8 flag-on test failures proved to be test assumptions (unwrapped launch shape; a scratch HF_HOME is intended); containment and fence suites 194 passed with the flag on and off. The opt-in child lane keeps SQLite, signing and fenced persistence in the parent, validates typed JSON state and carried defs/classes in the parent, and revalidates the session lease so a mid-cell loss kills the child (D-RI-CONTAIN-T2, orchestrator e66ac1a9..072d1583). The parent box stays open on T3: the host does not delegate cgroup memory and pids controllers, so RLIMIT_AS is the only memory cap.
- **Monty slice (D-RI-MONTY-SLICE): GO as opt-in, NO-GO as default.** 12 of 12 cases kept their assertions, 11 byte-identical to CPython (syntax-error wording differs); the adapter adds about 0.1 ms per warm cell; JSON checkpoint resume, worker kill and memory trips were verified. Evidence is 12 unit-test snippets, not a corpus.
- **Corpus share (D-RI-MONTY-T1), with the precondition unmet.** This host stores no worker-role REPL cells, so the worker-role share could not be measured. On 98 unique tap cells (2592 executions) and 112 role-labelled eval cells, 37.2% of non-fixture tap cells ran unchanged under the bridge-limited adapter (62.7% across all tap cells); the bridged-callable class was the dominant gap. The tap is now role-, request- and task-labelled so a later corpus can be stratified by role.
- **Lane wired (D-RI-MONTY-T2), default off.** With the full callable bridge, a static screen with CPython fallback and a worker pool, a replay of the 210-cell corpus routed 74.8% to Monty (75.5% of non-fixture tap cells, up from 37.2%); 2.5% of screened-in cells fell back, there were 0 cells where CPython succeeded and the lane failed, and 209 of 210 were byte-identical (the difference is a random spill directory name). Suite parity with the flag forced on: 458 passed, 6 xfailed, 0 failed. Warm cell about 0.5 ms vs 0.2 ms for CPython; first cell about 36 ms median. pydantic-monty 1.6.0 was installed in the API venv with operator approval and kept by `uv sync --extra monty`.
- **Result handles (CM-5) are the new memory-adjacent surface:** a named, size-capped JSON store written only on successful cells and replayed along the session branch, flag default off, with replay recording on while handles are on. Unit-tested at the REPL level only; surviving a real branch checkpoint and restore in the live session store, and handle reference vs `peek` re-read (tokens, success), are unmeasured.
- **Limit.** The 74.8% share is a replay of a tap and eval corpus, not of worker-role traffic, and no belief tuple exists for it (a native record is pending wiring row VB-MONTY-LANE-WIRE).

Source References:
- [memory-program](../handoffs/active/memory-program.md)
- [harness-program](../handoffs/active/harness-program.md)
- [autopilot-backlog-session 2026-11-18](../progress/2026-11/2026-11-18-autopilot-backlog-session.md)

### Compiled Update — 2026-11-19 (MCP session contract, trace-navigation tools, CAS v3 default, REPL rendering fixture futility)

- **Memory MCP session contract (HS-4 P2).** No separate memory MCP server exists in the orchestrator config; the default server exposes 11 tools, none `memory_`-named, and candidate `ms.search`/`ms.expand` accept `session_id` but are not in the default catalog. A reusable check requires an optional string `session_id` plus `additionalProperties: false` on each selected tool and proves an unknown argument is refused; the current catalog passed (FastMCP 3.3.1). It does not validate session isolation, writes, retrieval quality or deployment, and an absent server is not a pass ([HS-4 P2](../docs/reports/hs4-p2-mcp-session-contract-20261119.md)).
- **Trace-navigation tools landed (UTM-B1), default off.** `ms.search`/`ms.expand` exist for MCP and REPL behind `trace_navigation_tools`; MCP `ms.*` take their session from the server (`ORCHESTRATOR_MCP_SESSION_ID`), refuse a foreign client `session_id` and fail closed when unbound. No launcher sets the id yet (open box UTM-B1-MCP-SESSION). The M-12k memory-off switch (`episodic_routing_lookups`, `episodic_lookups`) and the M-27d.1 `episodic_source_label` flag also landed ([autopilot-backlog-session 2026-11-19](../progress/2026-11/2026-11-19-autopilot-backlog-session.md)).
- **Tulving CAS v3 is now the scorer default; v2 is historical-only.** Stored-row diagnostic of run 20260619_141212: CAS v3 0.0704, latest F1 0.4075 over 45, order -0.2667 over 15 eligible; SRS unchanged at 0.5684 over 366. No inference or historical tuple emitted; SC67 admission remains gated ([episodic-memory-integrity progress](../progress/2026-11/2026-11-19-handoff-episodic-memory-integrity.md), [scoring validity](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md)).
- **Composite REPL rendering fixture stopped for futility.** At 20 paired episodes, all-seven-fields-correct was current 0/20, bounded_k3 2/20, half_first25 2/20 (`FUTILITY_NO_GAP`); no equivalence claim. Early FINAL dictionaries can use Q1/Q2 keys rather than oracle field names, a diagnostic lead only ([dripreview12](../docs/reports/dripreview12-futility-20261119.md)).

### Compiled Update - 2026-11-19 (M-12k GPU smoke FAIL: routing past the frontdoor, plan-review probe write)
**Confidence: verified** (smoke FAIL artifact and the custody report read; no answer-quality result exists).
Sources: [memory-program M-12k](../handoffs/active/memory-program.md), [custody report](../docs/reports/m12k-plan-review-custody-20261119.md), [autopilot-backlog-session progress](../progress/2026-11/2026-11-19-autopilot-backlog-session.md).

- **A frontdoor-only row cannot measure M-12k.** Row `m12k-gpu-frontdoor-memory-ab-20261119` failed smoke (rc 3): all 4 requests returned 502/504/429 in both arms because the API routed the MC items to architect_general, architect_critic and coder_escalation, which were not served. The memory A/B needs those roles up (STACK-UP-RELOAD-QUEUE).
- **The UNSERVED detector missed it.** It matched only HTTP 200 with an in-band `[ERROR`; non-200 failures were not voided (new box M-12k-UNSERVED-DETECT).
- **Probe requests still wrote one episodic row (64,514 to 64,515).** The writer is `_store_plan_review_episode` via `score_external_result`, which bypasses the task-outcome probe exclusion; identification closed M-12k-CUSTODY, the guard and a passing unchanged-store smoke remain before republishing.
### Compiled Update — 2026-11-23 (operator wiki sweep): CAS v3, BEAM receipts, M-12k custody, UTM envelope, REPL rendering fixtures

- **M-12f: chronology scoring excludes ground truths with fewer than 2 items.**
  - **Sources:** paper v1 Appendix B.3.3 (p. 34) and the upstream `evaluation_wrapper.py`.
  - **M-12f-V3-APPLY:** the ROOT scorer now defaults to v3, and 65 tests pass, including the SC67 refusal.
  - **Offline diagnostic on stored rows:** CAS v3 0.0704, with 15 eligible ordering questions (7 partials at zero) and 30 short-gold exclusions.
  - CAS headlines are re-labelled v3. Earlier unlabelled headlines are historical.
  
  ([memory-program](../handoffs/active/memory-program.md); [episodic-memory-integrity progress 2026-11-19](../progress/2026-11/2026-11-19-handoff-episodic-memory-integrity.md); [repl-session-memory-maturity progress](../progress/2026-11/2026-11-19-handoff-repl-session-memory-maturity.md)).
- **BEAM receipts (M-12c).**
  - The receipt writer `run_beam_reader.py` landed on 2026-11-19.
  - Completed-run admission `admit_beam_runs.py` landed on 2026-11-20 and rejects incomplete or inconsistent artifacts before the eight-item checklist. 41 offline tests pass, 27 of them artifact-defect cases.
  
  ([memory-program](../handoffs/active/memory-program.md); [episodic-memory-integrity progress 2026-11-20](../progress/2026-11/2026-11-20-handoff-episodic-memory-integrity.md)).
- **M-12k frontdoor memory A/B: the GPU smoke FAILED, and three repairs followed.**
  - The memory-off switch landed (`f644f5f7`, `episodic_lookups`). A strict paired reducer has 24 fixture tests.
  - The GPU smoke `m12k-gpu-frontdoor-memory-ab-20261119` ended rc 3: all 4 /chat requests got 502/504/429 in both arms, and episodic rows went from 64514 to 64515.
  - **Custody:** the write came from `_store_plan_review_episode` → `score_external_result`, which bypassed the probe exclusion.
  - **Fixes:** a source-bound plan-review write guard (6 offline tests, 80 diagnostic exclusions, 24 unchanged ordinary payloads), and an UNSERVED detector that now voids non-200 pairs.
  - The rerun waits on the stack-up reload.
  
  ([memory-program](../handoffs/active/memory-program.md)).
- **UTM-V1 memory-operation envelope is source-complete.** `memory_operations.py` (orchestrator 446c1e0b) covers 8 operation types, versioned UPDATE, tombstone DELETE, rollback, fencing and erasure state, with 29 tests. UTM-V1-STORE replay is gated on M-12k showing memory-on >= memory-off.
- **UTM-B1 `ms.search`/`ms.expand`.** The MCP tools now take their session from the server (`ORCHESTRATOR_MCP_SESSION_ID`, orchestrator `c1df9962`), refuse a foreign `session_id`, and fail closed when no session is bound. No launcher sets that variable yet (UTM-B1-MCP-SESSION); the REPL path works today. The `episodic_source_label` flag is default off ([memory-program](../handoffs/active/memory-program.md)).
- **REPL rendering fixtures.**
  - **D-RI-PREVIEW-1.2:** the composite fixture pilot scored 30/30 with the full rendering vs 0-2/30 history-only.
  - **D-RI-PREVIEW-1.3 diagnosis:** 48/60 episodes ended on a noncanonical FINAL before Q7 revealed the schema.
  - **D-RI-PREVIEW-1.4:** repaired the progressive FINAL contract and published a distinct predeclared variant.
  - **M-27:** lint classes and probes are on main (5a92ea4c).
  
  ([memory-program](../handoffs/active/memory-program.md); [episodic-memory-integrity progress 2026-11-19](../progress/2026-11/2026-11-19-handoff-episodic-memory-integrity.md)).
- **Audit finding:** `memories.sub_decision` is 0 / 59,337 and has no producer anywhere (W-25) ([autopilot-program](../handoffs/active/autopilot-program.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [handoffs/active/memory-program.md](../handoffs/active/memory-program.md)
- [handoffs/active/autopilot-program.md](../handoffs/active/autopilot-program.md)
- [progress/2026-11/2026-11-19-handoff-episodic-memory-integrity.md](../progress/2026-11/2026-11-19-handoff-episodic-memory-integrity.md), [2026-11-20-handoff-episodic-memory-integrity.md](../progress/2026-11/2026-11-20-handoff-episodic-memory-integrity.md), [2026-11-19-handoff-repl-session-memory-maturity.md](../progress/2026-11/2026-11-19-handoff-repl-session-memory-maturity.md)

### Compiled Update — 2026-11-25 (operator wiki sweep 2, agent-memory slice)

- **Memory is what the agent works out and writes down.** Strategy, plans and tested rules exist only if written; state readable each turn need not be stored. For stronger models, freedom to judge salience beat fixed rules set in advance (one run per model, so anecdotal) (intake-2946#00, intake-2946#04).
- **The injected top layer stays small.** Claude Code loads only the first 200 lines or 25 KB of MEMORY.md; the threshold is stated, not measured. Our memory index was checked at 97 lines and 20,039 bytes, inside the window (intake-2946#01; [dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md)).
- **Wikis help only paired with search.** Dreaming-built wikis raised graded criteria from 13% to 48% over 2 to 128 sessions on 25 questions, but search plus wiki scored 54% to 61% versus 53% for search alone, with no gain where one document sufficed; one wiki grew larger than its raw files (intake-2946#03).
- **One writer per page.** Concurrent writers to one shared page lost facts (41 of 57 survived); one writer per page kept 57 of 57 (intake-2946#05). Dreaming can correct a wrong note against the original transcript, shown on one anecdotal scenario (intake-2946#02).
- **Sleep-time compute is already indexed** as intake-819; not re-ingested ([dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md), [digest 2942-2955](../research/deep-dives/intake-digests/2026-11-24-ids-2942-2955.md)).

#### Source References (2026-11-25, operator wiki sweep 2, agent-memory slice)
- [dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md), [always-on stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [digest 2942-2955](../research/deep-dives/intake-digests/2026-11-24-ids-2942-2955.md)

### Compiled Update — 2026-12-06 (intake Dec 5 + Dec 6 dives): notebook-writer RL, n-gram table fact edits
**Confidence: inferred.** Author-reported; the GGUF overlay probes are designed, not run.
- **NoteTaker's 33.6 to 53.8 is a per-benchmark trained writer, not a generic memory gain.** `intake-3526`: 33.6 is the untrained 9B notebook model in the authors' minimal harness (prior harnesses AWM 32.1, ReasoningBank 36.5, ACE 34.5), one writer trained per benchmark, single seed, about 70 h on 8 H200 per benchmark; the transferable idea is causal suffix-return credit (ablation 20.8 to 24.6) and that a 9B writer cannot create notes without SFT. `intake-3540` ships training code only; its README (16 steps of 256) and the paper (eight steps of 512) disagree. `intake-3556` (Notes to Self) was read at abstract level only and is not NoteTaker. Do not schedule an SFT+RL run. ([w1f-notetaker-codejudge-carat](../research/deep-dives/intake-20261205-dec5/w1f-notetaker-codejudge-carat.md), [w2c-asyncgrpo-rollout-allocation-notes](../research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md))
- **Mubit's n-gram patch is not table-only, and its evidence is the card's.** `intake-3598`: 9.74 MB patch = 6,144 BF16 delta rows ([6144,128] = 12 rows x 512 facts) plus four dense [2048,512] tail deltas (8 of 9.73 MiB), so the 100% canonical recall is not table-only. Card (1x H200, BF16): k=512 100% canonical, 90.5% rephrase, retention 6/6, 50-fact unlearn 0.25 ms with 0 drift; denominators for rephrase and retention are not published, no fact list or loader is released. EngramEdit `intake-3623` (LongCat-Flash-Lite only; CounterFact Eff 99.5 / Gen 97.0 / Spec 85.2; 2,000-5,000 edits) makes table-only additive edits plausible and revertible but does not validate Mubit; the addressed-memory study `intake-3627` (GPT-2 testbed; 132/132 first-token top-1 on Qwen3.8-Flash-Next-FP8) shows row-only writes transfer weakly (natural-question hits 5.3%) and unwritten same-relation entities intrude 68.7-81.3%. An independent check must score full-answer decode, at least two paraphrases per fact, intrusion controls and a k-sweep with KLD on the 10,240-token run. ([d12-mubit-harness-board-sampling](../research/deep-dives/intake-20261206-dec6/d12-mubit-harness-board-sampling.md), [w4a-kernelmutate-sound-oracles-addressed-memory](../research/deep-dives/intake-20261206-dec6/w4a-kernelmutate-sound-oracles-addressed-memory.md), [w3d-harnesslens-engramedit-mi200-denormals](../research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [w1f-notetaker-codejudge-carat](../research/deep-dives/intake-20261205-dec5/w1f-notetaker-codejudge-carat.md) — dive write-up cited above
- [w2c-asyncgrpo-rollout-allocation-notes](../research/deep-dives/intake-20261205-dec5/w2c-asyncgrpo-rollout-allocation-notes.md) — dive write-up cited above
- [d12-mubit-harness-board-sampling](../research/deep-dives/intake-20261206-dec6/d12-mubit-harness-board-sampling.md) — dive write-up cited above
- [w4a-kernelmutate-sound-oracles-addressed-memory](../research/deep-dives/intake-20261206-dec6/w4a-kernelmutate-sound-oracles-addressed-memory.md) — dive write-up cited above
- [w3d-harnesslens-engramedit-mi200-denormals](../research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md) — dive write-up cited above


### Compiled Update (2026-12-29, intake-20261229-dec29)

- **Closed-book regime and evidence matching.** Add a `closed_book` reader control to `memdelta_controlled_matrix.py`. Use 15% and 50% accuracy cutoffs for instance-specific, mixed, and parametric-friendly regimes, and mark the regime uncertain when the Wilson interval crosses a cutoff. Compare random evidence, BM25 (`k1=1.2`, `b=0.75`), and `doc_order` under the same reader, prompt, and judge. Match each question’s final evidence block to the system’s evidence budget with the reader’s tokenizer and invalidate the exact-budget comparison if token counts are unavailable. (`intake-4995`, `intake-5024`)
- **Total-token amortization.** Keep equal-evidence and equal-total-token results visible. In the total-token tier, credit the flat baselines with query-time auxiliary tokens and extraction/summarization tokens amortized over the declared reuse rate. Require complete trace attribution. ProvGauge’s LoCoMo case illustrates why this matters: Mem0 led by 14–16 points at equal evidence, then trailed by 6–7 points at equal total tokens under the study’s reuse rate. (`intake-4995`, `intake-5024`)
- **Paired decisions and grading.** Use exact McNemar tests for direction, Holm adjustment across all client-versus-baseline comparisons, and paired score intervals for the five-percentage-point equivalence margin. Require the interval to lie within the margin against every baseline for equivalence. Run a multi-provider Grader Audit on the same saved answers, reporting per-judge accuracy, pairwise kappa, and per-arm disagreements, with disputed reference keys queued for human review. P11 targets ≥9/12 fixture verdicts with zero wrong-direction flips and a 100-question CPU local-judge smoke that emits Markdown and JSON with input SHA-256s. (`intake-4995`, `intake-5024`)

#### Source References (2026-12-29, intake-20261229-dec29)

- [stage3-plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [k0_hapc_slaucb_provgauge](../research/deep-dives/intake-20261229-dec29/k0_hapc_slaucb_provgauge.md)
- [k1_hapc_slaucb_prov](../research/deep-dives/intake-20261229-dec29/k1_hapc_slaucb_prov.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Hindsight benchmark.** The published comparison evaluates deepseek-1214, glimmer and nemochonk as backends for the same agent-memory system. Treat the results as backend comparisons within Hindsight’s harness. (`intake-5095`)
- **Supermemory Learner-1.** The Dec 31 Qwen memory-writer LoRA pilot passed the verifier’s four mutation classes and the prior-role retention guard, earning GO for local follow-up. (`intake-5112`)
- **Memory Self-Play.** The approach learns write and retrieval policies from raw conversations. The Dec 30 local training pilot closed DROP, leaving Learner-1 as the remaining memory-writer training track. (`intake-5113`, `intake-5114`)
- **Interax durable work.** S3 landed SQLite receipts keyed by inbound message ID for idempotent work and fenced cancellation. Harness Conjugacy’s checkpoint envelope supports recovery after stream loss or process restart. (`intake-5160`, `intake-5223`, `intake-5224`, `intake-5272`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [Jan 1 research intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [Jan 1 S3 closeouts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
- [Dec 31 S4 Colab results](../progress/2026-12/2026-12-31-s4-colab.md)
