# Context Management

**Category**: `context_management`
**Confidence**: verified

## Archived context, suffix reuse and approval after compaction

Compare model-selected range collapse and retrieval with the current compactor on the same held-out tool histories. Score recovery of original evidence, acceptable task completion, token use and compactor calls together. Whole-tool-response eviction in SideQuest can save KV reads, but early failed tasks can also appear cheap. Independently trace authenticated user turns from ingress through compaction, delegated calls and resumed approval. Verify the original content, order and completeness with inert fixtures before activating a new policy. [Model-managed context](../research/deep-dives/intake-nov28-gdn-serving/intake-3041.md) [SideQuest](../research/deep-dives/intake-nov28-gdn-serving/intake-3049.md) [Authorization integrity](../research/deep-dives/intake-nov28-gdn-serving/intake-3042.md)

Approximate suffix reuse has a different fidelity requirement from retaining a causal prefix. Identical suffix token IDs can carry stale K/V after an earlier edit. The reported NOOA saving was 4–15% of prefilled input tokens per request. On histories with material reusable suffixes, compare full recomputation, exact prefix hits and approximate suffix repair, including reversed request order, cold-cache controls, answer quality and elapsed time. [NOOA suffix experiment](../research/deep-dives/intake-nov28-gdn-serving/intake-3041.md) [Cache-history comparison](../research/deep-dives/intake-nov28-gdn-serving/intake-3050.md) [KV-cache owner](../handoffs/active/kv-cache-program.md)

## Offline archive replay and original-turn authority

- **Exact evidence recovery under a common budget.** Tagged archive lookup and the incumbent's targeted registered-file read each recovered all 16 scripted probes byte for byte across three frozen histories and two budgets. Whole-file reads and no-collapse controls passed all eight probes at the 80% boundary and exceeded the harder cap on all eight. The replay preserved the historical accepted and rejected artifact digests. It used a word-and-punctuation token estimate and zero model calls. Model-selected retrieval, new task correctness, native token usage and serving latency remain unmeasured. [Archive round-trip](../docs/reports/ctx-archive-roundtrip-20261129.md).
- **Compaction preserves text at the audited boundary.** Inert compaction and SQLite resume tests preserved the supplied prompt and the configured approval outcome. An authenticated original-turn archive and authority checks for exact content, order and completeness remain missing or unverified, including the production interrupt binding and turn-derived delegation. The static tool policy now expands `group:all` denies across the registry and prevents later allows from restoring the denied tools. [Compaction authority audit](../docs/reports/hr-compaction-authority-20261129.md).

### Source References

- [Offline archive range round-trip](../docs/reports/ctx-archive-roundtrip-20261129.md)
- [Compaction and authorization boundary audit](../docs/reports/hr-compaction-authority-20261129.md)
- [Local harness audit closeout](../progress/2026-11/2026-11-29-local-harness-audits.md)

## W66 prompt rendering and continuation latency

- **Compare rendered tokens across a resume.** All 140 native W66 light receipts reconciled. For OFF 55→56, all 114 prior message objects carried over, but the newly appended user turn changed how the template rendered prior reasoning. The pair shared only 5,962 leading tokens, and the server reused 4,334. A vocabulary-only control with preservation enabled for both requests retained all 110,761 preceding tokens. An independent control removing the appended user turn did the same. The exact cause of the remaining 1,628-token gap between the historical rendered prefix and native reuse is unknown. [Serving trace](../docs/reports/autopilot-w66-trace.md).
- **Track phase overlap separately from prefix reuse.** OFF 56 spent 138.240 seconds on prefill for 107,912 fresh tokens. Native logs place that prefill within the peer's long decode, which accelerated at the transition out of prefill. The serving trace localizes the observed slowdown to mixed phases. The closest short uncached A3B benchmark used a different workload and supplies no matched estimate of excess time. [Serving trace](../docs/reports/autopilot-w66-trace.md).
- **Measure time and accepted repair independently.** Two reversed CPU pairs on a synthetic user-turn transition increased cached reuse from 282 to 9,839 tokens and reduced target wall time by 5.65 and 9.14 seconds. All four targets returned the required READY response. In the real CPU W66 continuation from the same saved inspection state, preservation changed first delivered output from 410.05 to 6.22 seconds and fresh prompt tokens from 75,542 to 96. The preservation-on arm used the saved time to produce an in-scope partial, which failed by accessing the pair object before initialization. The off arm made no edit. This pair establishes the latency effect for that checkpoint while leaving accepted repair quality unresolved. [Synthetic CPU prefix pairs](../docs/reports/autopilot-w66-cpu-prefix-q012.md), [real CPU continuation](../docs/reports/autopilot-w66-cpu-quality-q012.md).

### Source References

- [W66 light serving attribution](../docs/reports/autopilot-w66-trace.md)
- [CPU prefix retention on q0–q2](../docs/reports/autopilot-w66-cpu-prefix-q012.md)
- [Real W66 continuation quality on q0–q2](../docs/reports/autopilot-w66-cpu-quality-q012.md)
- [Taskflow local acceptance and bounded correction](agent-architecture.md#compiled-update--2026-11-28--taskflow-local-acceptance-and-bounded-correction)

## Research intake note — 2026-10-31: retrieval over compaction is not new

**Retrieval over compaction — prior art and our position (research intake 2026-10-30, intake-2522#record..2534).** Keeping the full session record and letting the agent search it is not new: MemGPT (2023, intake-2530#record) kept every message in searchable recall storage beside a recursive summary; Cursor (2026-01-06, intake-2524), Claude Code and OpenClaw (intake-2534) keep a summary and hand the agent the full transcript. Our REPL already does the same: old context is written to a file with a `read_file` pointer (`src/graph/compaction.py`), long outputs spill with `peek` pointers, and the session-log block carries the summary plus `Full log: peek(...)`. The only new element in Mainplane (intake-2522#record, intake-2523) is dropping the summary entirely; its evidence is one session's hand-off cost (n=1) with no task-accuracy measurement. Measured evidence that summaries lose execution state is TRACE (intake-2527#record) and PCC (intake-2528#record); evidence that literal search is what makes recall easy is NoLiMa (intake-2531). The deciding experiment is the first-party A/B in tool-output-compression.md (TOC-MP-1..4).

Source: research intake session intake-mainplane-20261030, plan sha256 525849605518c57ce866f299b686116b6686df9efb457f4af9fc5f0866ffe097.

## Latest source review — 2026-10-07

## Source synthesis — context identity and the evidence for compression

Context preparation now distinguishes selecting material from preserving the identity of the selected material. DCP refuses changed bound readable file content before FULL, SLICES or CODEMAP rendering returns a seed; its advisory caller may fall back. The separate hit-span policy candidate prevents nonempty ColGREP ranges from silently becoming signature-only context, retaining a mode ceiling or explicitly excluding missing evidence. Neither establishes an absolute rendered-prompt budget, AST-complete coverage, live discovery quality or feature adoption. DCP remains default-off pending its owning quality and latency gates.

The fresh privacy-bounded usage audit separates cache-read, cache-creation and uncached input under an all-input-components denominator. Its explicitly bounded stable/conservative cohorts supersede using historical transcript figures as if they described the current cohort. Those aggregates still cannot identify coordination purpose or a completed-task quality/time trajectory under a fixed judge. Purpose needs native write-time labels, not later transcript classification; aggregate token intensity is not a billing or coordination-share result.

The HarnessFactory survey contributes a design catalogue with four common memory/planning/action/tool-policy interfaces. Its eleven shipped implementations differ in memory selection, folding, summarization, scheduling and workspace handling despite their common signatures; ordinary tool exposure is broadly an all-tools baseline. This is source structure, without execution, copied code or local efficacy. The reviewed JIT code's license scope remains distinct from benchmark data and the original AgentFold/ReSum repositories, discussed as intake-155#record and intake-157#record.

Historical rationale needs two corrections. The RLM reproduction's large latency ratio compares Base with depth two; it is not the marginal depth-one-to-depth-two cost, and the source does not isolate RoPE as its cause or establish uniform depth-two accuracy degradation. Likewise, upstream BEAM's published evaluator omits the probing question from its judge prompt and the reviewed 100K abstention rubrics do not test multiple criteria. Preserve these source limitations alongside the mandatory masking/truncation anchor; neither external result can silently become a local compaction warrant.

### Source References

- [DCP handoff](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — render identity, hit spans and usage limits.
- [Progressive folding](../handoffs/active/context-and-token-economy.md) — BEAM caveat and source survey.
- [HarnessFactory comparison](../docs/reference/harnessfactory-source-comparison-20261006.md) — shared interfaces and structural contrasts.
- [Completed folding ledger](../handoffs/completed/context-folding-progressive-completed-through-2026-05-28.md) and [meta-harness ledger](../handoffs/completed/meta-harness-optimization-completed-through-2026-05-28.md) — corrected historical attribution and rationale.

### Later source acceptance and experimental invalidation

The [October 7 continuation](../docs/reference/ni08-non-inference-continuation.md) now records published conversation transcript/summary storage and prospective BEAM ingest provenance, superseding their earlier proposal state. The synthetic controls establish storage and identity contracts; consumers, voice/model timing, semantic summary quality and real retrieval quality remain separate. BEAM's prospective counts, ranges and granularity do not re-author a historical run.

The later [workspace-ec record](../progress/2026-10/2026-10-07-workspace-ec.md) invalidates pre-fix above-native hybrid Jet-Long results: the experimental hybrid input class did not initialize its Jet-Long inputs or block inappropriate reuse. A corrected-build prefix/checkpoint save-restore observation supersedes the earlier blanket statement that hybrid prefix reuse had never been observed, within that record's exact tested conditions. GPU windows were not completed. These are source-reported experimental boundaries, not production deployment or a new comparative measurement adopted by this synthesis.

### Incremental clarification — 2026-10-07: preserve selected evidence through packing and rendering

DCP now verifies a bound file-body hash again before rendering FULL, SLICES or CODEMAP_ONLY; changed readable content refuses the bundle and the advisory caller falls back to base context. Unbound manual candidates remain compatible. Ranged ColGREP hits also retain their FULL/SLICES ceiling instead of downgrading to CODEMAP_ONLY; if no allowed mode fits, they are excluded with a missing-evidence reason. These are source/body and packing-policy checks, not AST-complete context or an absolute serialized budget: headers remain outside planning cost, and DCP-12/ON-versus-current quality gates remain separate. ([Render identity](../docs/reference/dcp-render-content-identity-contract.md), [hit-span preparation](../docs/reference/dcp-hit-span-policy-preparation.md))

## Source References

- [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) — sweep 2 (2026-10-20)
- [Conversation stack](../handoffs/active/speech-and-multimodal.md) — sweep 2 (2026-10-20)
- [Vidya belief-substrate program](../handoffs/active/vidya-belief-substrate-program.md) — sweep 2 (2026-10-20)
- [DCP handoff](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly)
- [Progressive folding](../handoffs/active/context-and-token-economy.md)
- [HarnessFactory comparison](../docs/reference/harnessfactory-source-comparison-20261006.md)
- [Completed folding ledger](../handoffs/completed/context-folding-progressive-completed-through-2026-05-28.md)
- [meta-harness ledger](../handoffs/completed/meta-harness-optimization-completed-through-2026-05-28.md)
- [October 7 continuation](../docs/reference/ni08-non-inference-continuation.md)
- [workspace-ec record](../progress/2026-10/2026-10-07-workspace-ec.md)
- [Render identity](../docs/reference/dcp-render-content-identity-contract.md)
- [hit-span preparation](../docs/reference/dcp-hit-span-policy-preparation.md)

## Summary

Context management is the most research-dense area in the EPYC knowledge base, driven by a fundamental constraint: CPU inference on the EPYC 9655 makes every context token expensive. Prefill cost scales linearly with sequence length, KV cache pressure limits effective concurrency, and the multi-turn REPL sessions at the core of the orchestrator grow context unboundedly unless actively managed. This is not a theoretical concern -- it determines whether a 15-turn debugging session completes in 3 minutes or 20.

Six independent research papers, spanning four institutions and three continents, converge on a shared empirical finding: agent trajectories are 80-92% redundant. The redundancy breaks into three categories: mechanical overhead (tool outputs, formatting, metadata -- 20-86% of session tokens per CMV analysis), stale observations (superseded by later tool calls, validated by "The Complexity Trap" showing observation masking matches LLM summarization), and verbose reasoning chains (less than 10% of reasoning tokens carry meaningful information per SEER's compression analysis). The research validates aggressive compression with one critical caveat: compression quality matters far more than compression aggressiveness. ReSum's central finding is that an untrained 30B model produces summaries that are *worse* than keeping raw history, while a specialized 3B-active SFT model matches 671B general-purpose models. Quality gates are mandatory.

The research landscape is converging on a spectrum from text-level to KV-level compression. On the text side, AgentFold demonstrates 92% context reduction via proactive two-level folding (granular per-turn blocks plus deep consolidation at boundaries). Context-Folding's FoldGRPO proves that structured compression within a 32K window outperforms uncompressed ReAct at 327K by 8 percentage points -- empirical proof that more context is not always better. On the KV side, Memento's dual information stream reveals that KV cache states carry implicit information beyond what summary text captures, creating a fundamental ~15pp accuracy ceiling for text-only approaches on hard reasoning tasks. Between these extremes sit latent compression methods like CoLaR (2-5x chain reduction by replacing token sequences with continuous embeddings) and iterative reasoning approaches like InftyThink and Accordion-Thinking (sawtooth memory patterns with periodic summarization).

The EPYC orchestrator implements a 5-layer context management stack that predates much of this research but aligns well with the emerging consensus. Active development is upgrading it to a multi-tier condensation system informed by AgentFold (two-level architecture), ReSum (compaction timing), CMV (structural trimming), and the Memento cluster (KV-retaining compression). The implementation is phased: Phase 0 (compaction trigger raised to 75%) and Phase 1 (two-level condensation) are complete, Phase 2 (summarizer quality evaluation) is substantially done, and Phase 3 (process reward signals) is in design.

### New Findings (2026-07-16 — harness-local compaction became a load-bearing context-management caveat)

- **A candidate user-facing harness can double up with or fight Orch-side compression if it runs its own compaction, prompt-cache management, or sub-agent spawning.** The new harness-selection index makes that collision explicit: the orchestrator's compression/context-folding stack only pays off end-to-end when the harness cooperates rather than inventing a second context policy. This is the concrete "layer-B needs harness cooperation" case, and it is why the harness choice is now an open-source gate rather than a hardcoded frontend detail. Sources: [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md), [progress 2026-07-16](../progress/2026-07/2026-07-16.md).

- **Tool-output compression remains the right layer, but only at the Orch boundary.** The compression module still shrinks tool outputs before they hit context, and the MCP wrapper path now exists, but a harness that also compacts or fan-outs can erase part of that win. The current contract is therefore split: the Orch owns tool-output compaction; the harness is evaluated on whether it defers to that policy instead of competing with it. Sources: [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration).

## Key Findings

### New (2026-06-22, DCP seed-bundle first live A/B regressed latency → hold)

- **Delegation-context pre-assembly (DCP) reached its first live A/B and recorded `hold`: it cut tokens but worsened latency and quality was unscored — it is NOT yet enabled.** The budget-bounded context pre-assembler (`src/context_assembly.py`: task analysis → file discovery → AST codemap → token verify → file slicing; ColGREP + file-reader injectable backends) wires an advisory seed-bundle attach into `chat_delegation._maybe_dcp_seed_context()` (DCP-4, 2026-05-26) while keeping reactive discovery fully enabled; bundle modes are {full, slices, codemap_only}. Offline replay (2026-06-12) validated task-root/file-selection/budget correctness, and DCP-6a (`2e2e0d3`) fixed shallow-slice content depth plus manifest freshness hashes. But the first live A/B (2026-06-19, n=3/arm) showed zero errors and fewer tokens ON-vs-OFF yet p50 latency worsened 20.2s→32.6s; the artifact recorded `decision.status=hold` (latency_not_improved + quality_not_scored). Enablement requires a larger sample plus a quality-scored falsification. This is the advisory-default-off DCP referenced as the production seed-bundle path. Source: [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly). Related: [tool-implementation.md](tool-implementation.md).

### New Finding (2026-06-21)

- **Amortized KV-cache compaction enables iterative compaction over a long-horizon trajectory — the streaming-context residency angle.** Still (intake-708, arXiv:2606.07878) trains a small per-layer Perceiver once against a frozen base model that synthesizes compact keys/values in a single forward pass. Because compaction is a forward pass rather than per-context gradient descent (the Cartridges regime), the same compactor can be applied **iteratively/chunked over a trajectory**, which is the property that matters for context management here: a multi-turn REPL or streaming long-horizon session can re-compact its KV residency in-flight without a re-optimization step per context. This is the KV-mechanism cousin of the text-side folding/compaction this page tracks — it manages the *KV residency* of long-context rather than the text summary. Primary KV-mechanism home is [kv-cache.md]; readiness tracking lives in [summary-token-attention-readiness.md](../handoffs/active/model-evaluation-queue.md#track-summary-token-attention-readiness). [intake-708](https://www.arxiv.org/html/2606.07878v1) `external`

- **Still is a GPU-CPT-gated watch-item, not a deployable context-management lever today.** Adoption requires a one-time GPU forward-KL distillation per base model (the same gating domain as the KSA/GSA summary-token cluster), and there is NO public code or compactor weights for a served family (Qwen/Gemma) as of 2026-06-05. On the BW-bound EPYC CPU regime the added per-layer Perceiver forward pass is extra decode-time compute, so net benefit vs the deployed Expected-Attention/TriAttention compactor is unmeasured. Tracked as a monitoring target in [summary-token-attention-readiness.md](../handoffs/active/model-evaluation-queue.md#track-summary-token-attention-readiness); trigger = public code OR released compactor weights for a served family, then gate on CPU compute-overhead-vs-quality. [intake-708](https://www.arxiv.org/html/2606.07878v1) `external`

- **Position-free compaction (inverse-RoPE) lets compacted entries be placed independent of original positions.** Still removes RoPE, positions in a latent space, then re-rotates, so a synthesized compact KV block is not pinned to the source-token positions it summarizes. For long-horizon residency management this decouples *where* compacted history is placed in the cache from *when* the underlying tokens arrived — relevant to any future folded-summary side-car that needs to re-inject consolidated state at an arbitrary cache position rather than appending. Reported: beats KV-Distill by 8-22 pts in 16/18 RULER cells across 8x-200x compression and 8k-128k context (vendor/GPU; H200, no llama.cpp integration). [intake-708](https://www.arxiv.org/html/2606.07878v1) `external`

### New Finding (2026-05-27)

- **Delegation context pre-assembly is now an advisory seed bundle, not a hard firewall.** DCP-4 wires budget-bounded context assembly into the live specialist delegation path behind default-off `features().dcp_pre_assembly`: `chat_delegation._maybe_dcp_seed_context()` calls `assemble_delegation_bundle(...)`, renders the selected files/slices/codemap material, appends it to the specialist context, and falls back to the original reactive-discovery context on any assembly failure. This preserves the key context-management safety invariant: pre-assembly can reduce discovery latency and top-up count, but it must not remove the model's ability to discover missing context. DCP-6 remains the inference gate for whether this actually improves delegation latency/quality. [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-05-27](../progress/2026-05/2026-05-27.md) `verified`

### New Finding (2026-04-21)

- **Claude Code's five-layer compaction pipeline provides an external taxonomy for EPYC's L1-L5 tiers.** "Dive into Claude Code" (arxiv:2604.14228, intake-426) documents Anthropic's own production compaction pipeline: **budget reduction → snip → microcompact → context collapse → auto-compact**. Each layer operates at a different timescale and granularity. This is directly comparable to our 5-layer stack and worth mapping one-to-one to identify coverage gaps. The paper's caveat matters more than the taxonomy: Anthropic's own harness-design blog observes "context anxiety" in Sonnet 4.5 where compaction alone became insufficient — compaction silently discards provenance and load-bearing intermediate conclusions. Context resets (hard clears) are sometimes the right tool. This is a data point for EPYC's Phase 3 quality-monitoring work: detect and log the kind of provenance loss that triggered Anthropic's context-reset fallback. [context-folding-progressive.md 2026-04-21 update] `external`

- **Claude Code five-layer compaction pipeline mapped against EPYC's L1-L5 tiers.** Budget Reduction (gap -- we have no equivalent), Snip ~ Phase 0 hard preview limits, Microcompact ~ Phase 1+ tool output compression, Context Collapse ~ Phase 2 deep consolidation, Auto-Compact ~ Phase 1 deep consolidation at boundaries. The mapping reveals a concrete coverage gap: Budget Reduction enforces per-message output size caps, replacing oversized tool outputs with content references before they enter context. EPYC has no equivalent mechanism -- tool outputs are truncated after generation, not capped during generation. [intake-426]

- **Budget Reduction gap identified as a new optimization target.** Claude Code replaces oversized tool outputs with content references (file paths, summaries) at the output generation layer, preventing large payloads from ever entering the context window. EPYC's spill-and-truncate operates post-hoc -- the model has already generated the full output and it is truncated before the next turn. A pre-generation size budget (analogous to `--max-tokens` but for tool output) would reduce wasted generation compute. [intake-426]

- **Simple embedding retrieval outperforms LLM reranking for memory-augmented context -- validates FAISS approach.** Memory Transfer Learning (arxiv:2604.14004, intake-425) shows that cosine similarity retrieval with N=3 candidates on `text-embedding-3-small` outperforms both LLM-based reranking and adaptive rewriting for cross-domain memory retrieval. This directly validates the FAISS-based retrieval in `strategy_store.py` over more complex retrieval pipelines. The finding reinforces the "simple retrieval, curated content" principle: 431 curated insight-format memories outperform 5,899 raw memories by +1.7%. [intake-425]

### Compression Architecture

- **92% context reduction achievable**: AgentFold demonstrates proactive two-level folding (granular per-turn plus deep at boundaries) keeping context at ~7,000 tokens at turn 100 versus ~91,000 for ReAct baseline, with sub-linear growth that sometimes decreases as dead-end branches are pruned. A 30B-A3B model matches proprietary o3 on WideSearch (62.1% vs 60.0%). [agentfold-proactive-context.md](../research/deep-dives/agentfold-proactive-context.md)

- **32K beats 327K with structural compression**: Context-Folding's FoldGRPO, trained on Seed-OSS-36B, proves that call-stack-style folding within 32K outperforms uncompressed ReAct at 327K by +8pp on BrowseComp+. The key mechanisms are learned branch/fold operations where the model decides when to spawn sub-trajectories and when to collapse them. Training increases tool calls from 12.9 to 19.2 per task -- the model explores more within less context. [context-folding-foldgrpo.md](../research/deep-dives/context-folding-foldgrpo.md)

- **Two compression levels serve different functions**: AgentFold's granular condensation (fold only latest interaction into fine-grained summary) preserves maximum resolution and accumulates without re-processing. Deep consolidation (fuse multiple summary blocks into single coarse summary) prevents linear context growth. The combination yields sub-linear growth because only deep consolidation is lossy -- granular blocks are exempt from re-processing, avoiding the information survival decay (36.6% at step 100 under full re-summarization). [agentfold-proactive-context.md](../research/deep-dives/agentfold-proactive-context.md)

### Compaction Timing and Quality

- **Compaction timing is critical -- not too early, not too late**: ReSum confirms that at 64K context, summarization yields +5 P@1 on BrowseComp-zh. At 128K, the benefit drops to +0.9 because the raw history is mostly usable at that window size. The production implication: compaction should trigger at 70-80% of the context window, not on a fixed turn count. Our trigger was raised from 60% to 75% based on this finding. [resum-context-summarization.md](../research/deep-dives/resum-context-summarization.md)

- **Summarizer quality is the single most important variable**: ReSum shows an untrained Qwen3-30B (3B active params) achieves 6.9% on BrowseComp-zh -- *worse* than no summarization at 8.2%. A specialized SFT-trained 3B-active model (ReSumTool-30B) matches DeepSeek-R1-671B (13.7% vs 13.0%). Quality dominates scale by an order of magnitude. Our Phase 2a evaluation confirmed 30B-A3B as minimum viable summarizer (3.0/3.0 retention score), with L3 compression as the sweet spot: 82% compression at 2.84/3 retention. [resum-context-summarization.md](../research/deep-dives/resum-context-summarization.md)

- **MEM1's constant-window approach destroys structured reasoning**: ReSum's comparison shows MEM1 (training-free fixed-window consolidation) drops GAIA accuracy by 11.7 P@1 -- too aggressive for tasks requiring structured reasoning chains. ReSum's full-context-reset approach preserves structured reasoning at the cost of ~2x token overhead from re-searching known information. [resum-context-summarization.md](../research/deep-dives/resum-context-summarization.md)

### Mechanical Bloat and Structural Trimming

- **20-86% of session tokens are mechanical overhead**: CMV's analysis of 76 Claude Code sessions shows tool-heavy sessions (those with 15%+ tool result bytes) average 39% reduction from structural trimming alone, with peaks at 86%. The key insight: raw tool outputs are consumed once by the model and synthesized into assistant responses. Keeping both the raw output and the synthesis is redundant -- CMV keeps the synthesis and stubs the raw output. [cmv-structural-trimming-repl.md](../research/deep-dives/cmv-structural-trimming-repl.md)

- **Simple observation masking matches LLM summarization**: intake-274 (The Complexity Trap, arXiv:2508.21433) finds that stripping older tool outputs achieves the same performance as expensive LLM-based summarization for agent context management, at 50% of the cost. The hybrid approach (masking plus summarization) yields only 7-11% further gains. This directly validates our pattern-based tool output compression architecture. [intake-274](https://arxiv.org/abs/2508.21433)

- **Tool output compression achieves 60-90% per command type**: Our Phase 2 native compression module implements 7 command-specific handlers (pytest, cargo test, git status/diff/log, ls, build compilers), each applying domain-appropriate strategies -- failure-focus for test runners, stats extraction for git status, error-focus for compilers. This layers upstream of the existing spill-and-truncate mechanisms for multiplicative benefit. [tool-output-compression handoff](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)

- **Progressive-disclosure retrieval is the right pattern for compressed tool outputs**: Claude-Mem (intake-395) implements a 3-layer retrieval stack (search → timeline → get_observations) with hybrid FTS5+Chroma over AI-summarized observations, claiming ~10x token savings via batched-ID full-detail fetch only after index filtering. The architectural pattern -- index filtering before bulk fetch -- directly parallels the existing truncation+peek() architecture. The component itself is not adopted (AGPL-3.0, Bun/Node stack). [tool-output-compression handoff](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)

- **Durable-workflow and snapshot-resume patterns address tool output loss on disconnect**: Open Agents (intake-397) uses Vercel Workflow SDK step persistence with stream-reconnect so tool outputs belong to sandbox state rather than agent context -- outputs survive disconnects and compaction. The pattern (control-plane / execution-sandbox separation, snapshot-based hibernate/resume) is architecturally analogous to the spill-to-file + peek() mechanism but makes sandbox state durable across long-horizon sessions. Pattern-only relevance (TS/Vercel stack). [tool-output-compression handoff](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) [repl-turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency)

- **Minimal atomic tool surfaces reduce per-turn context inflation**: GenericAgent (intake-399) operates with 9 atomic tools and a <30K context budget, using dynamic tool creation via `code_run` rather than growing the tool surface. Layered L0-L4 memory replaces full-context scanning. The design principle -- prefer lazy-loaded tool outputs and skill crystallization of repeat tasks -- reinforces the existing compression-first architecture and the REPL turn efficiency goal. [tool-output-compression handoff](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) [repl-turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency)

### Reasoning Chain Compression

- **Reasoning chains are 90%+ filler**: SEER's GPT-4o compression analysis reveals most CoT content is padding. DeepSeek-Qwen-7B retains only 5.71% of tokens as meaningful reasoning. QwQ-32B retains 9.36%. gpt-oss-20b retains 31.11% -- models with lower filler ratios are also the most accurate. Failed outputs are consistently ~1,193 tokens longer than successful ones across 7B, 14B, and 32B scales. [reasoning-compression-s3cot-adaptive.md](../research/deep-dives/reasoning-compression-s3cot-adaptive.md)

- **SEER's MAD-based filtering doubles naive compression**: Best-of-N sampling (N=3, which saturates -- marginal returns beyond 3 are negligible) combined with Median Absolute Deviation outlier filtering achieves 39.8% compression versus 18.2% for naive BoN, while matching or exceeding accuracy. The MAD approach is more robust than mean/stddev because it handles skewed length distributions. Loop elimination is dramatic: 73-97% of n-gram repetition loops removed. [reasoning-compression-s3cot-adaptive.md](../research/deep-dives/reasoning-compression-s3cot-adaptive.md)

- **S3-CoT discovers a latent "length direction" in activations**: A Variable-Length Direction (VL-D) emerges in the residual stream around layer 8-14 (model-dependent). Steering this direction with moderate alpha values produces shorter reasoning traces suitable for self-distillation training data. Combined with progressive compression curriculum, Qwen2.5-7B achieves 37% token reduction on GSM8K with +1.3pp accuracy. The approach is architecturally incompatible with quantized GGUF serving and Qwen3.5 hybrid SSM. [reasoning-compression-s3cot-adaptive.md](../research/deep-dives/reasoning-compression-s3cot-adaptive.md)

### Latent and KV-Level Compression

- **CoLaR compresses reasoning 2-5x via continuous embeddings**: At compression factor c=2, reasoning chains shrink 53.3% with only 4.8% accuracy drop on grade-school math. The 1/sqrt(c) scaling (not mean pooling) for embedding compression is critical -- it preserves activation variance, outperforming mean pooling by 2-3%. However, latent generation is fundamentally incompatible with speculative decoding (no rejection sampling in continuous space), only tested at 1B-1.5B scale, and requires ~1,200 LOC of llama.cpp C++ changes with no pre-trained GGUF models available. [colar-latent-compression.md](../research/deep-dives/colar-latent-compression.md)

- **KV-retaining approaches are fundamentally superior to text compression**: Memento's ablation shows recomputing KV states without block context drops AIME24 accuracy from 66.1% to 50.8% -- a 15.3pp gap from identical summary text. Probing confirms the mechanism: information from masked blocks propagates through memento KV chains at 23-27% recovery rate, concentrating in deeper layers. This is architectural (confirmed on toy transformers), not learned. Text-level compression has a ceiling that KV masking does not. [memento-iterative-reasoning-cluster.md](../research/deep-dives/memento-iterative-reasoning-cluster.md)

- **Context rot degrades performance non-linearly with length**: intake-273 (Chroma research) confirms LLMs do not process context uniformly. Performance degrades as input length increases, with distractors (topically related but incorrect content) amplifying degradation more than random content. Semantic similarity between question and context modulates the effect -- high-similarity distractors are worst. This validates aggressive pruning of stale but topically related context. [intake-273](https://research.trychroma.com/context-rot)

## Actionable for EPYC

### Implemented (Production)

- **5-layer context management stack**: (1) Hard preview limits at 1500/500 chars for output/error, (2) stale tool output clearing keeping 2 most recent blocks, (3) session log summarization every 2 turns via worker model, (4) context externalization at 75% threshold writing full context to disk with structured index, (5) solution file persistence to external storage with peek-on-demand.
- **Output spill with retrieval pointers**: `_spill_if_truncated()` writes full content to `/mnt/raid0/llm/tmp/` and appends `peek()` instruction when output exceeds preview limits. Gives the model agency to retrieve full output on demand. Feature-flagged, 9 tests.
- **Tool output compression**: 7 command-specific handlers achieving 60-90% reduction. Layers upstream of spill-and-truncate for multiplicative benefit. Feature-flagged `tool_output_compression`.
- **Tool definition compression**: 55% reduction in `DEFAULT_ROOT_LM_TOOLS` (647 to 290 words), instruction token ratio from 29.8% to 16.0%. Removed duplicates, merged related tools, flattened verbose sections.
- **Compaction trigger raised to 75%**: Configurable via `ORCHESTRATOR_SESSION_COMPACTION_TRIGGER_RATIO`. Validated by ReSum (compaction at 70-80% is optimal) and AgentFold (delay preserves critical context).
- **N-gram loop detection**: `detect_think_block_loop()` in `quality_detector.py` catches repetition loops within reasoning traces. SEER parameters inform threshold calibration.

### In Progress

- **Two-level condensation** (Phase 1 complete): Granular per-turn blocks accumulate without re-summarization (deterministic formatting from structured turn data, no LLM call). Deep consolidation fires at escalation boundaries, sub-task completion, or when 15+ blocks accumulate, using 7B model for a single bounded-window LLM call. Feature-flagged `two_level_condensation`. Replaces the previous every-2-turn full re-summarization.
- **Compression quality evaluation** (Phase 2a/2b done): 30B-A3B validated as minimum viable summarizer (3.0/3.0 retention). 5-level compression ladder tested: L3 is the sweet spot at 82% compression with 2.84/3 retention. L5 and Phase 3c (process reward signals) pending.
- **Segment retention scoring**: ConsolidatedSegment with access_count, importance_score (accumulates +3 per access, +5 per update, decays at 0.995 per turn delta), and maturity tiers (draft at creation, validated at score 65+, core at 85+, demotion below 35/60).
- **K-MEM Tulving episodic-memory baseline**: `epyc-inference-research` run `20260619_141212` completed on `ingest_long_context` with production/default GGUF expert settings (`--skip-moe-reduction`). Raw artifacts were packaged in research `b6edc64`; corrected score artifacts landed in research `9e63af0` after fixing Tulving ground-truth parsing. The deterministic scorer covered `456/456` questions with avg F1 `0.4309`, Simple Recall **`0.5684`** (scorer v2, over the 366 `get=="all"` questions; the `0.5530` figure was v1, computed over all 456), Chronological Awareness **v3 `0.0704`** (15 eligible ordering questions, 7 eligible partials at zero; 30 zero/single-item questions excluded; historical v2 was `0.1593`) — diagnostic only, per [OP-M12F scoring note](../docs/reference/tulving-scoring-validity-m12f-2026-11-09.md) — and avg decode `17.27 t/s`. Treat this as a mixed measurement baseline, not a context-management feature change or memory-routing promotion. Source: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-06-20](../progress/2026-06/2026-06-20.md). **M-12e re-score 2026-09-14** — research `dcb769c1`, artifact `benchmarks/results/runs/20260619_141212/tulving_score_rescored_20260914.json`; the original `tulving_score.json` is untouched, and `SCORER_VERSION = 2` now rides in every scored artifact so v1 and v2 figures cannot be compared by accident.
- **Memento KV block masking feasibility**: Confirmed 2026-04-13 that `llama_memory_seq_rm()` can serve as the block eviction primitive in llama.cpp. Mid-sequence removal works; position gap semantics are correct (RoPE phases preserved). Training script for OpenMementos-228K ready with two-stage LoRA design. Blocked on model fine-tuning compute.
- **REPL turn efficiency: S6 bug fixes + observability (2026-04-16, done)**: Three systemic bugs accounting for ~25% wasted specialist REPL turns (810/3227 calls) fixed: (a) `extract_code_from_response` dropping bare `"""` lines causing 473 NameErrors; (b) `CALL("run_python_code")` routing through registry instead of REPL globals causing 182 ValueErrors; (c) dedup guard `continue → break` causing 63 wasted turns. Added `repl_turn_errors` tracking and `specialist_repl_errors` anomaly signal. Added `web_search()` REPL global and role-aware specialist prompts. S4 (A/B benchmark) and S5 Gap 1-3 implementations (workspace_scan, STUCK signal, llm_batch combined-op) remain pending inference. [repl-turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency)

### SEAL Control Vector Multi-Role Results

- **SEAL control vectors validated for MoE and dense models, blocked on SSM-hybrid**: Multi-role regression test (2026-04-13) trained a conciseness control vector on Coder-32B Q4_K_M (production quant). Worker 30B-A3B Q4KM: -7.5% tokens with NO accuracy regression (7/7 preserved). Coder 32B Q4KM: +2.2% tokens (neutral), NO regression. Frontdoor 35B SSM-hybrid: BLOCKED -- heterogeneous block architecture (alternating SSM/attention blocks, loader expects uniform). REAP 246B: deferred (too slow for cvector training). The experiment was parked in favor of AM KV compaction which delivers 5x compression at zero degradation on factual/science prompts. [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression)
- **Branching density as compression quality signal**: intake-378 identifies Propose step ratio as a quantitative metric for evaluating which reasoning traces to compress vs keep. Convergent traces (deduction-heavy, 74.6% Deduce steps) should be preserved; divergent branches (33.3% Propose steps in R1 traces) are safe to prune. Random 10% step deletion from R1 data causes minimal/no degradation, directly validating TrimR and inference-time reasoning pruning. [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression)

### Planned

- **Error trace intelligence** (P2): Parse Python tracebacks to extract line number and exception type before truncation. The last frame plus exception line is almost always the actionable information. ~40 lines.
- **Structured tool result stubs**: When clearing stale tool outputs, preserve metadata (tool name, key arguments, approximate size) instead of bare `[Tool result cleared]`. ~15 lines.
- **Process reward signals** (Phase 3): FoldGRPO-style penalties for unfolded tokens, out-of-scope branching, and tool call failures. Position-weighted advantage broadcasting from ReSum. Requires RL infrastructure not yet in production.

### Not Actionable

- **CoLaR latent reasoning compression**: Requires model training, tested only at 1B-1.5B scale, incompatible with speculative decoding, no GGUF ecosystem. Revisit when providers release CoLaR-trained variants of 7B+ models.
- **S3-CoT activation steering via llama.cpp**: VL-D extraction requires full-precision activations; quantization transfer is unvalidated. Incompatible with Qwen3.5 hybrid SSM architecture (Mamba2 blocks lack standard residual streams). ~2-3 weeks C++ work.
- **Context-Folding FoldGRPO training**: Requires verl framework, vLLM rollout infrastructure, and GPT-5-nano as out-of-scope judge. Research-grade approach we can approximate via SFT on simpler fold triggers.

## Open Questions

- Does the ~15pp accuracy ceiling from text-only compression (vs. KV-retaining Memento) apply to non-reasoning workloads (code generation, general QA), or is it specific to competition math where reasoning chains carry dense information?
- What is the quality threshold for our 7B `worker_general` as a session summarizer? ReSum shows even 30B untrained models fail. Can prompt engineering compensate, or is SFT specialization mandatory?
- How does segment retention scoring interact with observation masking? intake-274 suggests masking old observations is equivalent to high recency weight -- should we collapse these into a single mechanism?
- Bullet-list vs. narrative consolidation format: intake-273 (context rot) finds shuffled content outperforms structured content for retrieval tasks, but this may reverse for reasoning. A/B test needed.
- What is the break-even point for multi-layer compression stacking (KV quantization + block masking + compaction)? Each pair tested independently; quality cliff under triple stacking is the key unknown. Theoretical combined: up to 120x; conservative estimate: 40x.
- Can AgentFold's two-level approach be replicated with prompt engineering alone (no SFT), or does the model need fine-tuning to reliably produce structured folding directives?
- Does the progressive-disclosure retrieval pattern from intake-395 (Claude-Mem) apply to tool-output retrieval in our spill-to-file architecture? The FTS5+Chroma index-before-fetch design could reduce peek() round-trips when models need to scan multiple spilled outputs.
- S6 fixed ~25% wasted REPL turns via bug fixes (S6a-c). After these fixes, does the Omega metric (7/10 suites show tools hurt accuracy) change materially, or does the fundamental direct-vs-REPL accuracy gap persist even with correct tool routing?

## Related Categories

- [Context Extension](context-extension.md) -- Fundamental methods (RoPE scaling, YaRN, sparse attention) that determine the raw context budget within which management techniques operate
- [Cost-Aware Routing](cost-aware-routing.md) -- Routing decisions determine which models handle compression and how much context each tier receives; difficulty bands modulate compression aggressiveness
- [LLM Prompting](llm-prompting.md) -- Conciseness prompting is a zero-cost context reduction technique; CoT controllability research bounds its effectiveness on RL-trained reasoning models

## Source References

- [Reasoning Chain Compression (S3-CoT + SEER)](../research/deep-dives/reasoning-compression-s3cot-adaptive.md) -- VL-D activation steering, SEER MAD-based filtering, n-gram loop detection, progressive compression curriculum
- [Context-Folding / FoldGRPO](../research/deep-dives/context-folding-foldgrpo.md) -- Branch/fold call-stack architecture, 32K beats 327K finding, process reward signals for folding quality
- [ReSum Context Summarization](../research/deep-dives/resum-context-summarization.md) -- Compaction timing (70-80% trigger), summarizer quality threshold, diminishing returns at 128K, MEM1 failure mode
- [CoLaR Latent Compression](../research/deep-dives/colar-latent-compression.md) -- Latent reasoning embeddings, 1/sqrt(c) scaling, KV cache implications, llama.cpp ~1200 LOC estimate
- [AgentFold Proactive Context](../research/deep-dives/agentfold-proactive-context.md) -- Two-level condensation architecture, 92% context reduction, sub-linear growth, information survival analysis
- [CMV Structural Trimming](../research/deep-dives/cmv-structural-trimming-repl.md) -- Three-pass trimming algorithm, synthesis-over-raw principle, gap analysis vs EPYC 5-layer stack
- [Memento Iterative Reasoning Cluster](../research/deep-dives/memento-iterative-reasoning-cluster.md) -- Dual information stream, 15pp KV vs text ceiling, block masking feasibility, quad-stack KV compression
- [intake-273](https://research.trychroma.com/context-rot) Context Rot (Chroma) -- Performance degradation with input length; semantic similarity modulates distractor impact
- [intake-274](https://arxiv.org/abs/2508.21433) The Complexity Trap (arXiv:2508.21433) -- Observation masking matches LLM summarization at 50% cost; validates tool output compression
- [intake-259](https://github.com/rtk-ai/rtk) RTK Rust Token Killer -- 60-90% token reduction across 100+ commands; security concerns preclude direct adoption
- [intake-301](https://axi.md/) AXI Agent Experience Interface -- TOON format achieves ~40% token savings; progressive disclosure mirrors truncation+peek architecture
- [intake-302](https://arxiv.org/abs/2603.29919) SkillReducer -- 48% tool description compression via adversarial delta debugging; complements output compression
- [context-folding-progressive handoff](../handoffs/active/context-and-token-economy.md) -- Multi-phase production implementation: Phase 0-1 complete, Phase 2a/2b done, Phase 3 in design
- [tool-output-compression handoff](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) -- 7 command handlers, 60-90% reduction, Phase 3 definition compression done; 2026-04-17 update: intake-395 (Claude-Mem progressive-disclosure), intake-397 (Open Agents durable workflow), intake-399 (GenericAgent minimal tool surfaces)
- [memento-block-reasoning-compression handoff](../handoffs/active/context-and-token-economy.md#track-memento-block-reasoning-compression) -- llama.cpp block masking feasibility confirmed, SFT training design complete
- [Reasoning Compression handoff](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- SEAL multi-role regression results, branching density metrics from intake-378, training data strategy synthesis
- [repl-turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency) -- S1-S3/S5-S6 done; S6 fixed 3 bugs causing ~25% wasted specialist REPL turns (810/3,227 calls); 2026-04-17 update: intake-397 (durable-reconnect patterns), intake-399 (minimal tool surface design pressure)
- [intake-395](https://github.com/thedotmack/claude-mem) Claude-Mem -- 3-layer progressive-disclosure retrieval (FTS5+Chroma, ~10x token savings); pattern applicable to tool-output retrieval surfaces
- [intake-397](https://github.com/vercel-labs/open-agents) Open Agents -- durable workflow + stream-reconnect + control-plane/sandbox separation; patterns for long-running tool output survival
- [intake-399](https://github.com/lsdefine/GenericAgent) GenericAgent -- 9 atomic tools + <30K context + L0-L4 memory; design pressure toward minimal tool surfaces and lazy-loaded outputs
- [intake-413](https://arxiv.org/abs/2601.10402) HCC Cognitive Accumulation -- L1/L2/L3 tiered distillation for agent memory; 56.44% MLE-Bench medal rate. Deep dive: maps to AutoPilot strategy_store upgrade (adopt_patterns)
- [intake-414](https://github.com/mibayy/token-savior) Token Savior Recall -- RRF hybrid retrieval (BM25+FAISS), content-hash staleness detection, MDL convention promotion, progressive disclosure. Deep dive: 4 extractable patterns for strategy_store.py (adopt_patterns)
- [intake-415](https://github.com/mksglu/context-mode) Context Mode -- subprocess sandbox (99% output reduction), 5KB threshold gating, FTS5 indexing, PreCompact session snapshots. Deep dive: solves PostToolUse hook limitation, 30-50% context reduction (adopt_patterns)
- [intake-418](https://arxiv.org/abs/2604.08224) Externalization in LLM Agents -- survey: weights→context→harness era progression; validates meta-harness optimization thesis (worth_investigating)
- [intake-425](https://arxiv.org/abs/2604.14004) Memory Transfer Learning -- simple embedding retrieval (cosine, N=3) outperforms LLM reranking; 431 curated insight-format memories beat 5,899 raw memories; validates FAISS-based strategy_store approach
- [intake-426](https://arxiv.org/abs/2604.14228) Dive into Claude Code -- five-layer compaction pipeline (budget reduction → snip → microcompact → context collapse → auto-compact); Budget Reduction gap identified for EPYC; "context as scarce resource" design principle
- [intake-708](https://www.arxiv.org/html/2606.07878v1) Still: Amortized KV Cache Compaction in a Single Forward Pass -- per-layer Perceiver synthesizes compact KV in one forward pass (vs per-context optimization); iterative/chunked compaction over a trajectory for streaming/long-horizon residency; position-free via inverse-RoPE; needs one-time GPU forward-KL distillation per base model, no public code as of 2026-06-05. Context-management angle here; primary KV-mechanism home is [kv-cache.md](kv-cache.md)
- [summary-token-attention-readiness.md](../handoffs/active/model-evaluation-queue.md#track-summary-token-attention-readiness) -- learnable-compaction readiness tracker; Still added as a GPU-CPT-gated monitoring target alongside the KSA/GSA summary-token cluster
- [intake-732/746/747](https://arxiv.org/abs/2606.23595) SPIRAL + recursive self-aggregation -- training-free parallel-trace + prompted-aggregation pattern (aggregation-trace generalization of short-m@k); worker/coder-tier-only fan-out; mandatory same-compute self-consistency control (see 2026-07-05 update; handoff home [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression))
- [gpu-cot-scaffold-sidecar.md](../handoffs/active/model-evaluation-queue.md#track-gpu-cot-scaffold-sidecar) -- scaffold-injection falsification: reasoning context does not transplant capability; format-native reasoning-slot injection as the surviving cross-model context primitive (routing story in [cost-aware-routing.md](cost-aware-routing.md))
- [progress 2026-07-05 (CoT falsification + MTP)](../progress/2026-07/2026-07-05-cot-falsification-and-mtp.md) -- narrative + evidence index for the scaffold close; verifier/selector pivot
- [progress 2026-07-05 daily](../progress/2026-07/2026-07-05.md) -- `dcp_for_consult` flag landed (orchestrator `4183522f`), default-off, reuses `_maybe_dcp_seed_context()`

## Updates — 2026-04-28

This update consolidates progressive folding L1–L4 status, corrects two earlier framings (SLIDERS as parallel architecture not folding evolution; Flywheel `memory(action=brief)` as read-side assembler not promote-to-persistent), and confirms pi-agent-core's `transformContext` / `convertToLlm` two-stage pattern as the boundary where progressive folding belongs.

### Progressive folding L1–L4 status (consolidated)

Per [`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md), the consolidated status as of 2026-04-28:

- **Phase 0 (compaction trigger raised to 75%) — done.** Configurable via `ORCHESTRATOR_SESSION_COMPACTION_TRIGGER_RATIO`. Validated by ReSum 70-80% optimal range and AgentFold delay-preserves-context evidence.
- **Phase 1 (two-level condensation) — done.** Granular per-turn blocks (deterministic formatting, no LLM) plus deep consolidation at boundaries (single bounded-window LLM call). Feature-flagged `two_level_condensation`.
- **Phase 1+ (segment dedup) — code complete.** Cosine-similarity dedup on consolidated segments; gated behind feature flag pending production rollout decision.
- **Phase 2c (quality evaluation) — done.** 30B-A3B validated as minimum viable summarizer (3.0/3.0 retention). 5-level compression ladder tested; L3 sweet spot at 82% compression with 2.84/3 retention.
- **Phase 3a/3b — code done.** Maturity tiers (draft/validated/core), importance scoring with decay, demotion thresholds.
- **L5+ scope deferred.** L5 (cross-session synthesis) and L6+ are out of scope until L4 production data emerges.
- **Phase 3c (process reward signals) — deferred.** FoldGRPO-style penalties for unfolded tokens, out-of-scope branching, tool-call failures. Requires RL infrastructure not yet in production.

### SLIDERS as parallel architecture, NOT folding evolution (intake-494)

Earlier intake framing positioned SLIDERS as a "L5+ candidate" for the progressive-folding pipeline. **This was inaccurate.**

- **SLIDERS targets cross-document aggregation** via DB+SQL — the workload is "aggregate facts across N documents into a single answer" (typical N = 3.9M-36M tokens per corpus).
- **Progressive folding targets cross-turn compression** — the workload is "fit M turns of conversation into a fixed context budget."
- The two share the *aggregation bottleneck framing* but the **failure regimes are different**. Folding fails on summarizer drift and context-rot under semantic similarity. SLIDERS fails on schema mismatch and join cost.
- **Track SLIDERS as parallel architecture** for the cross-source aggregation problem (cross-link to `wiki/rag-alternatives.md`). NOT as a folding-pipeline upgrade. Closure-inflation note: the earlier "L5+ candidate" framing would have absorbed an unrelated architecture into the folding category, hiding the actual cross-source aggregation gap from the project map.

### Flywheel `memory(action=brief)` correctly framed as read-side assembler (intake-492)

Earlier intake framing positioned Flywheel's `memory(action=brief)` as a "promote to persistent memory" action. **This was inaccurate.**

- `memory(action=brief)` is **read-side**: token-budgeted brief assembly with confidence decay, over already-persisted vault content. It assembles a query-scoped brief from existing storage; it does NOT write anything new.
- Persistence in Flywheel happens via separate write tools (vault append, atomic-undo write contract). The `brief` action consumes those persisted entries.
- **Portable pattern for progressive-folding**: token-budgeted brief-assembly with confidence decay, applied as a *read-side query API over already-folded summaries*. NOT a promotion primitive. Useful as design reference for how a folded-summary side-car could be queried by per-turn `transformContext` (see next).

### Pi-agent-core `transformContext` / `convertToLlm` two-stage pattern (intake-473)

Per the pi-agent-core deep-dive, the two-stage message pipeline is exactly the boundary where progressive folding belongs:

- **`transformContext`** runs every turn at the **agent-message level**. Custom types are still in scope here (TaskState, ConsolidatedSegment, ToolResultMetadata). This is where folding/condensation logic should sit — it has access to typed segment objects, importance scores, and maturity tiers.
- **`convertToLlm`** runs after `transformContext` and produces the **LLM-strict** `user|assistant|toolResult` payload. By this point, all custom typing has been collapsed into the strict three-role schema. Folding decisions cannot be made here without losing fidelity.
- **Boundary lift, not code port.** The factoring is the value: separating *decide what context to keep* (typed, agent-level) from *coerce to LLM payload* (strict, prompt-level) prevents the bug class where folding logic accidentally reads strings that have already lost their provenance metadata. Naming + factoring lift; no TypeScript code is being ported.

### Sources

- [`handoffs/active/context-and-token-economy.md`](../handoffs/active/context-and-token-economy.md) — L1-L4 status consolidated, L5+ deferred, Phase 3c deferred
- intake-494 (SLIDERS) — parallel architecture, cross-link to `wiki/rag-alternatives.md`
- intake-492 (Flywheel) — read-side `memory(action=brief)` token-budgeted assembler with confidence decay; corrected from earlier "promote-to-persistent" framing
- [intake-473](https://github.com/badlogic/pi-mono/tree/main/packages/agent) pi-agent-core — `transformContext` / `convertToLlm` two-stage pattern as boundary for folding logic

## Latent / Abstract Chain-of-Thought cluster — Soft Thinking is the Tier-1 win (2026-05-19)

Five papers occupying distinct cells in a (training-required, representation-type) matrix. Deep-dive verdict: **Soft Thinking is the only training-free entry and the highest-priority prototype candidate; quant interaction is the load-bearing pre-gate; headline numbers got worse on closer reading**.

**Soft Thinking** (intake-562, arxiv:2505.15778, Zhang et al.) — **only training-free entry**. Replaces argmax/sampling with a probability-weighted mixture of top-k token embeddings, fed back as next input. Cold-stop heuristic exits the soft phase before answer emission. Up to **+2.48pp pass@1 AND 22.4% token reduction** on math + coding benchmarks vs standard CoT. Tested on DeepSeek-R1-Distill-Qwen, Qwen2.5-Instruct. EPYC implementation: ~150 LoC decoder patch in our llama.cpp fork (mix top-k embeddings before next forward pass). **Quant pre-gate is load-bearing**: paper tested only fp16/bf16 on H100; convex combinations of Q4_K_M dequantized embedding rows accumulate per-row noise the model never saw during training. Pre-adoption gate per user 2026-05-19: sweep **Q4_K_M + Q8_0 only** (drop F16 and Q6_K; F16 not deployed; Q6_K is interpolation).

**Abstract CoT** (intake-545, arxiv:2604.22709, Ramji/Naseem/Astudillo — IBM Research) — discrete reserved-vocabulary CoT. Up to 11.6× fewer reasoning tokens. Recipe: policy-iteration warm-up (SFT from verbal CoT + self-distillation under constrained decoding) → warm-started RL. Emergent power-law over the codebook. **Measurable regressions on hard reasoning** the seed paper itself reports: AIME'25 24.4% vs SFT+RL 25.6% (−1.2pp); GPQA-Diamond 50.5% vs 51.5% (−1.0pp). Compression is real but **not free** at the high-difficulty tail.

**Token Assorted** (intake-561, arxiv:2502.03275, DiJia Su et al. — Meta) — **closest cousin** to Abstract CoT. VQ-VAE-learned discrete codebook replaces the early planning portion of the CoT; later steps stay verbal. Random-mix training enables fast adaptation when the latent vocabulary changes. Preserves standard autoregressive decoding (no engine changes). Both discrete-codebook entries (Abstract CoT + Token Assorted) become a head-to-head when fine-tuning infra lands.

**Coconut** (intake-559, arxiv:2412.06769, Hao/Sukhbaatar/Su/Li/Hu/Weston/Tian — Meta/UCSD, COLM 2025) — **foundational continuous-latent reference**. Last-layer hidden state fed back as next input embedding. ProsQA 97.0% vs 77.5% verbal CoT (FLOPS-matched). **GSM8K regression −8.8pp** under fair training; curriculum collapses to 14.4% without it. Tier-4 reference-only.

**CODI** (intake-560, arxiv:2502.21074, Shen et al.) — self-distillation alternative to Coconut. Matches explicit CoT at 3.1× compression at GPT-2 scale. Architecturally cleaner (no curriculum) but unvalidated at >7B scale.

## Adaptive Thinking + speculative-decoding concurrency cluster (2026-05-19)

**CGR** (intake-566, arxiv:2509.07820, Nogueira/Sun/Silva/Zumot) — concrete model-agnostic no-train Adaptive Thinking implementation. Periodically probes answer-token certainty during the thinking trace; terminates early once a threshold is reached. AIME2025 reported baseline accuracy preserved with millions of tokens eliminated aggregate, BUT closer read shows **5% token reduction at 3pp accuracy loss** — much worse than initial intake implied. Still attractive as low-risk integration (~150-280 LoC sampling-loop patch in `epyc-llama`), but spike A/B **must measure tokens AND pass@1 AND abstention rate jointly**. Failure modes documented elsewhere: adaptive thinking is bimodally brittle (arxiv:2505.15400 — under-thinks hard questions, over-thinks easy ones); probability-on-answer-tokens noisy on hard problems.

**ECHO** (intake-567, arxiv:2604.09603) — sparse confidence gating for speculative decoding at high concurrency. Vanilla EAGLE-3 falls below baseline at bs=128 (corroborates the @ZenMagnets reply to the jun_song thread). ECHO's super-tree scheduler recovers up to 5.35× walltime speedup; integrated into SGLang. **NOT actionable for EPYC** (single-user bs≈1 workload; SGLang-only impl), but useful as evidence supporting `project_slot_promotion_shelved` decision.

**@jun_song (Super-Tune) X-post** (intake-542) — Korean practitioner direction-setting signal: after testing most viral X "speed tricks", only SFT-duplicate-suppression + Adaptive Thinking verified as quality-preserving at 100k+ context. @ZenMagnets reply: spec-dec hurts high-concurrency throughput. Both signals partially corroborated by academic papers (CGR + ECHO) but with caveats: bimodal brittleness for adaptive thinking; scheduler-level fixes recover spec-dec at concurrency.

**Sources**: 62 native document references (source review 2026-10-07); sweep 2 (2026-10-20) added sources listed in the first Compiled Update

## Context PRE-assembly: the *assemble* side, vs folding's *evict* side (Repo Prompt, 2026-05-25)

The Repo Prompt deep dive (intake-605) surfaced a context philosophy this page had only covered from one direction. Everything above is the **evict** side — compaction/folding of an already-large context. Repo Prompt's Context Builder is the **assemble** side: build a curated bundle that *provably fits* a token budget *before* the model runs, rather than letting the model accrete context reactively and then compact it.

- **Two philosophies.** Ours = *reactive discovery* (the Root LM runs REPL grep/read/ColGREP/GitNexus mid-reasoning, pulling context in as it goes). RP = *proactive pre-assembly* (task analysis → file discovery → codemap → token-verify → iterative add/drop/slice → emit a non-prescriptive handoff prompt).
- **Per-file inclusion modes.** Each file tracked `full | slices | codemap_only`; reads auto-promote to slices; overlapping/adjacent line ranges auto-merged. A 10k-line file contributes only its relevant ~200 lines, or just signatures.
- **CodeMaps as a separate budget class.** Signature-only API skeletons (classes/functions/references, no bodies) injected distinctly, reserving budget for files actually under edit. GitNexus (42.6K symbols on epyc-orchestrator) can already produce this; nothing currently exposes an "architecture snapshot" sized to a budget for prompt injection — **analyzed-not-wired**.
- **CPU lens (the load-bearing reframe).** RP's 60k default is GPT-5 Pro's *cloud* paste ceiling. On our BW-bound CPU regime the underlying principle — never spend a token that doesn't earn its place — is *sharper*, not weaker: every unearned context token is DRAM bandwidth paid at decode, and a bloated bundle's prefill is pure latency. Budget-bounded pre-assembly for delegation is plausibly a double win (less prefill latency + less context contamination → better quality).
- **Where it lands.** The *assemble* side is missing from production. New handoff [`delegation-context-preassembly.md`](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) (DCP-1..6) scopes it for *delegation* specifically — package a bundle when handing a sub-task to worker/coder, instead of each role rediscovering from scratch. Must share segment-importance heuristics with folding (this page's evict side). The closed-source GUI is not deployable, but the feature set is a spec to mine — the open-source-only rule governs *deploy*, not *analyze* (see `feedback_feature_mine_closed_source_competitors`).

**Sources**: [intake-605](https://repoprompt.com/) Repo Prompt — Context Builder + CodeMaps (feature-mined via official blog + open-source `w-winter/dot314` MCP wrapper source) · cross-ref [intake-330] code-review-graph (~8.2× AST token reduction), [intake-151] GitNexus, [intake-295] fff.nvim · [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) · [batched-edit-parallel-apply](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) · intake_index.yaml intake-605 `deep_dive`

### Consult context packaging reuses DCP (2026-05-31)

The internal interaction-lifecycle handoff makes DCP a shared context-packaging substrate for both delegation and consult, but not the owner of consult lifecycle. P2 consult reuses the existing `_maybe_dcp_seed_context()` ranking/rendering path behind `features().dcp_for_consult` (requiring `dcp_pre_assembly`), and preserves the DCP invariant that pre-assembly is advisory only: reactive discovery/top-ups remain available. This avoids a parallel context packer and keeps the assemble-side scoring/ranking decisions in one place.

**Sources**: [`delegation-context-preassembly.md`](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) dependency note · [`internal-interaction-lifecycle.md`](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) P2-4 · [`progress/2026-05/2026-05-31.md`](../progress/2026-05/2026-05-31.md)

## Updates — 2026-07-05

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. GPU numbers referenced below are observations (single MI210, serial, seed=42, no protocol citation), never decision-gating.

### Recursive self-aggregation joins the multi-trace management toolbox (2026-07-02 intake)

SPIRAL (arXiv 2606.23595) trains one model to jointly emit parallel CoT traces plus a learned aggregation trace via "set RL." The trained aggregator is GPU-RL and not deployable here, but the **training-free inference pattern is minable**: sample N parallel traces, then run a *prompted* aggregation trace, optionally recursively (intake-746 arXiv 2509.26626; intake-747 arXiv 2503.04104). From the context-management angle this is a *managed multi-trace* pattern — the aggregation trace is a structured compression of N sibling traces into one, the aggregation-trace generalization of short-m@k's majority vote already tracked on this page (Latent/Abstract CoT cluster).
- **Feasibility bound**: full parallel generation is infeasible on the architect tier (`-np 1`); scoped to the worker/coder tier (`-np ≥ 2`) on NUMA-concurrent multi-instance serving.
- **Mandatory control**: any test must include a same-inference-compute majority-vote/self-consistency baseline — aggregation gains often reflect ordinary sample-count scaling and can *degrade* with correlated errors; SPIRAL's gains are math/verifiable-only and may not transfer to largely non-verifiable production traffic.
- Related training-side pointer: Poly-EPO (arXiv 2604.17654) / Polychromic RL (arXiv 2509.25424) are the training-time answer to the diversity-collapse bound (inference-time interventions cannot recover training-time diversity loss) — Tier-3, HW-gated, filed as forward reference only.
- Cross-link: multi-sample generation + aggregation/selection is the same family as the verifier/selector best-of-N pivot now tracked in [cost-aware-routing.md](cost-aware-routing.md) — the selector is the aggregation step done by a separate (GPU) model.

### Reasoning context does not transplant capability — the injection ceiling (2026-07-05)

The GPU CoT-scaffold experiments (full story in [cost-aware-routing.md](cost-aware-routing.md)) produced a finding that bounds this page's compression thesis from the *other* direction: injecting a pre-made reasoning trace into a model's context — whether as system-context advisory or as a format-native reasoning-slot prefix — **does not transplant the generating model's capability** (falsified in both generator≈beneficiary and generator>beneficiary regimes; literature consensus: "amplifier, not substitute," arXiv:2605.28913). The context-management implication: reasoning tokens carried in context are only as valuable as the *receiver's* ability to exploit them, which strengthens the case for aggressive reasoning-chain compression (this page's SEER/<10%-informative finding) — most of a reasoning trace is not load-bearing even for a capable consumer, and for a differently-capable consumer even the load-bearing part may not help. One mechanical result stands: **format-native injection matters** — a literal foreign `<think>` tag injected cross-family broke the receiver's generation-boundary handling and caused over-generation to the cap, while the same content delivered into the target's own reasoning slot was clean (+11pp, 0 regressions, at 1.7-2.7× tokens). Any future folded-summary or scaffold re-injection must render into the *consumer's* native template slots, not the producer's.

### DCP-for-consult flag landed in code (2026-07-04/05)

The consult-reuses-DCP design recorded above (2026-05-31) is now implemented: orchestrator commit `4183522f` adds a default-off `dcp_for_consult` feature flag (requires `dcp_pre_assembly`) under which `consult()` reuses the existing `_maybe_dcp_seed_context()` packer rather than growing a second context packer. Behavior-preserving unless a caller supplies `code_search_fn` and both flags are enabled; the DCP advisory-only invariant (reactive discovery stays available) is preserved. Note the parent DCP seed-bundle A/B is still at `hold` (2026-06-22 finding above), so both flags remain default-off.

**Sources**: [`reasoning-compression.md`](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) 2026-07-02 intake update · [`gpu-cot-scaffold-sidecar.md`](../handoffs/active/model-evaluation-queue.md#track-gpu-cot-scaffold-sidecar) G2/rescue-rate results · [`progress/2026-07/2026-07-05-cot-falsification-and-mtp.md`](../progress/2026-07/2026-07-05-cot-falsification-and-mtp.md) · [`progress/2026-07/2026-07-05.md`](../progress/2026-07/2026-07-05.md) (dcp_for_consult `4183522f`)

### New (2026-07-21, rot trades against non-termination, and the CF-3c instrument was inverted)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **"Context rot" and "no-answer" are substitutes, so a give-up-rate target without a non-termination counter optimizes into agents that never finish.** In arXiv:2606.29718 (GAIR/SJTU, verified against the paper's Table 4 for Qwen3.5-397B-A17B on BrowseComp) plain ReAct has NA = 0.0 while every summarization arm has NA = 37-49%. Summary(Turn) reports a rot rate of 1.8% while **38.4% of its trajectories never produce an answer at all**; Keep-Latest NA 4.2 rises to 17.6 once summarization is added, roughly quadrupling unfinished trajectories. The paper's headline "rot 53.4% → 16.2%" is therefore partly a relabeling of failure rather than a removal of it. This is the durable transferable finding, independent of the contested policy ranking. Sources: [context-folding-progressive.md](../handoffs/active/context-and-token-economy.md), [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [progress 2026-07-21](../progress/2026-07/2026-07-21.md).

- **Observation-dropping carries most of the benefit; proactive summarization is a small, sign-inconsistent residual.** From the same table: ReAct 35.0 → Discard 44.6 → Keep-Latest 43.8 → Keep-Latest+summary 48.2, so dropping stale observations delivers ~9pp of the 13.2pp headline and summarization adds 3.6-4.4pp *in the single most favorable cell*. Averaged across all six model×dataset cells the summarization delta is **+1.55pp and positive in only 4 of 6** (GLM/BrowseComp-Plus −1.1, GLM/xbench −0.6). Table 9 reports ±2.5-3.8 SD over 5 repeats on a 100-question split, so the Discard→KL+sum gap is not distinguishable from noise. This converges with arXiv:2508.21433 (The Complexity Trap), which found observation masking matching or beating LLM summarization on SWE-bench across five configs — two domains, same shape, with both papers' actual winner being a bounded trim+summarize hybrid rather than trimming alone. Sources: [context-folding-progressive.md](../handoffs/active/context-and-token-economy.md), [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression).

- **Our CF-3c compaction-quality instrument was measuring the inverse of its stated purpose, and was switched off besides.** `CompactionQualityMonitor` (`src/graph/session_log.py:563`) is gated behind `role_aware_compaction` AND `helpfulness_scoring`, both `FeatureSpec(..., False, False, ...)` (`src/features.py:152,154`), so zero production telemetry existed. Worse, compaction overwrites the segment in place (`session_summary.py:276`, `seg.consolidated = f"[Compacted] {first_sentence}"`) and the reference-miss check then extracted identifiers **from that surviving stub** — so it could only fire for content compaction KEPT and never for content compaction DESTROYED, which is the entire failure mode it exists to detect. Fixed 2026-07-21 to compare identifiers present in `seg.granular_blocks` (retained for audit) but absent from the stub, with two regression tests that fail against the previous behavior in both directions (missed loss, and false positive on preserved content). Sources: [context-folding-progressive.md](../handoffs/active/context-and-token-economy.md), [progress 2026-07-21](../progress/2026-07/2026-07-21.md), `src/graph/session_summary.py`.

- **Our production history is already more aggressive than any policy the paper tested, which reframes the open question.** `build_granular_summary` retains a **60-character** output preview per turn — raw observations are never kept — and `src/context_compression.py` already implements a keep-latest-8-with-summary hybrid (`TOOL_OUTPUT_AGE_THRESHOLD = 8`, protected-zone first-3/last-5, errors preserved verbatim). So a seven-policy bake-off would largely re-derive a committed design; the decision-relevant question is narrower: does the protected-zone LLM-summary half earn its keep over stub-only trimming, and what is the right age threshold. Note also the paper's cost framing does not transfer — its expensive arms are threshold-triggered whole-trajectory compaction (21.7 → 53-69 tool calls), whereas the hybrid's real cost is unfinished trajectories, so summarization should be judged against `repl_max_turns` rate rather than token spend. Sources: [context-folding-progressive.md](../handoffs/active/context-and-token-economy.md), [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [repl-turn-efficiency.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency).

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-11-29 (offline archive replay and original-turn authority). Earlier: 2026-11-28 (W66 prompt rendering and continuation latency). Earlier: 2026-11-19 (wrap-up: HS-TD-3 context selection, CF-3c binding qualification failure, prefix-rewrite and DCP-10 protocols). Earlier: 2026-11-18 (wrap-up sweep b: CF-3c task-suite capture failure, CMP-4 boundary-terminal proposal, CMP-3 evaluator parked). Earlier: 2026-11-18 (wrap-up sweep: CF-3c, TOC-CMP-2/3/4, TOC-MP-4, TOC-SP-5 results). Earlier: 2026-11-09 (TOC-CMP-4 pre-registration, compaction Enable decision re-posed). Earlier: 2026-11-06 (wrap-up sweep, intake-ydnlc). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): Mainplane retrieval-over-compaction intake becomes TOC-MP A/B plan; compaction monitor checkpointing. Earlier: 2026-10-22 (wrap-up sweep 7: prompt-layout producers closed, prefix probes made runnable). Earlier: 2026-10-20 (wrap-up sweep 2: see the first Compiled Update). Earlier: 2026-10-20 (delta compile of 18 changed sources). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-09-25 (OAB-9 paired context placement result); 2026-09-24 (speech-lane wrap-up compile: context as files on the opencode seat (INF-78 OAB-7s); a 79% smaller planner prompt); earlier: 2026-09-24 (late operator wrap-up compile: OP-49 decided — the Claude Code bash-compressor MCP surface is DROPPED; an MCP shell tool sits outside every PreToolUse guard, which match `Bash` only); earlier: 2026-09-24 (wrap-up compile: UFH-07 — the tool-output compressor's P4e observation window never accrued because the tool is never CALLED; 0 `mcp__*` tool_use blocks across all 1,092 retained transcripts, while registration and the write path verify clean; the gate collapses into its own experiment and becomes operator choice OP-49); earlier: 2026-09-17 (incremental: TOC-SP-2 exact spill recall landed; the per-episode total-token telemetry closure is false and reopened; OCC-1 scoping/harness hardening); earlier: 2026-09-17 (OCC-1 closed NEGATIVE: bitmap frames save 48–67% of billed tokens but lose 35–53 F1 points on the served Qwen3-VL reader); earlier: 2026-09-14 (code that feeds an edit is sliced, never summarised; compression cost shows up as re-fetches, not completion; spill-footer, output-regex and compaction-trigger corrections); earlier: 2026-08-25 (the OCC-2 provider image-billing claims are verified against (prefix-stable prompt rendering and cache counters landed default-off, but the current synthetic A/B cannot authorize enablement)

### Compiled Update — 2026-11-18 (wrap-up sweep b): the CF-3c task-suite shard failed on a capture guard, CMP-4 awaits a boundary-terminal ruling, the CMP-3 evaluator lineage is parked

**Confidence: verified** for recorded outcomes and identities; **observation** for everything about adoption (all runs are CANDIDATE diagnostics on synthetic or four-task fixtures, no deployment claim). Delta over the 2026-11-18 compile below.

- **CF-3c-T2 first official shard: instrument FAIL, 6 of 24 cells.** The native graph child exited `1`, `RESULT.json` was absent, and `PARTIAL.json` recorded seven cells attempted (one instrument `UNKNOWN`) and 17 unattempted. The seventh attempt (`task-06`, `longcot_mini_18/r0/A0`) died on frontdoor REPL turn 2 with `selected history missing from native request`. Cause: the capture guard required the full untrimmed history render as a substring of the native request, but the pinned streaming chat adapter calls `user_content.strip()` (`src/backends/llama_server.py:1881` at orchestrator `12afe2858`), and the history ended in newlines after `Error:`. This is an instrument defect, not a model or policy result. All six completed cells came from the first task and each arm scored 1/1 with zero policy activations, so no arm ranking, scaling-futility call or adoption conclusion follows ([failure record](../docs/research/cf3c-task-suite-failure-20261118.md)).
- **Repair keeps the refusal power.** The guard now accepts only the exact outer-whitespace transformation at the message boundary and still rejects changed substantive or internal-whitespace history (18 offline tests, including a real serializer MockTransport). The failed native tree, sealed packet and qualification receipts were copied to a `prior-failed-attempt` directory before filing; the successor `cf3c-task-suite-r2-20261118` repeats the frozen tasks and seeds with changed capture instrumentation, passed publisher smoke at 15:07:27Z, and its observations must stay separate from, not pooled with, the failed partial. Official `completed >= 24` is still open ([task-suite protocol](../docs/design/cf3c-task-suite-protocol-20261118.md), [progress](../progress/2026-11/2026-11-18-handoff-delegation-context-preassembly.md)).
- **What the task-suite shard can and cannot show (design).** Four frozen text tasks, one seed each, six arms (A0, A1 k=4/8/12, A2, A3) = 24 cells; 48 text cases at four repeats are frozen only as custody for a later review. Four task blocks give a smallest possible observed accuracy step of 25 percentage points, so no comparison at this size can resolve the parent's 1-point margin. At this graph seam A3 is a control-equivalent (the history stores code, output and error, with no reasoning carrier, so A3 is recorded inactive). Futility rule: if all 24 are observed and no A1 or A2 change reaches a sent native request, mark scaling futility for this profile. Missing outcomes are `NA` (a miss in the eligible cohort), unavailable graders `grade_unavailable`, and instrument faults `UNKNOWN`.
- **CF-3c-P2 and T1 official readings (equal-length and stateful diagnostics, each 18/18).** P2 (ten archived interactions, target in an old tool tail, an old tool head, or only in historical reasoning): A0 and A3 recovered 2/3, each A1 threshold and A2 1/3; A0 abstained on the reasoning-only target while A3 supplied an incorrect value there; A1 kept reasoning-only evidence but lost old tool receipts. T1 (inspect/release tool task): A0, A2, A3 correct 2/3, each A1 threshold 1/3 with one incorrect release submission each; mean live tokens A0 6,141 versus 4,786.33 for the A1 thresholds (about 22% lower) and 5,253.67 for A2. Costs exclude scripted archive construction. Three synthetic tasks each: mechanism and custody evidence only ([active and task results](../docs/research/cf3c-active-and-task-results-20261118.md), [P2 protocol](../docs/design/cf3c-active-evidence-protocol-20261118.md)).
- **TOC-CMP-4: successive instrument repairs, then a boundary-terminal question for the operator.** r2 ended rc=1 (0/96, 10 dropped) because native turn-one context exhaustion was misclassified as a transport failure; the repair accepts a zero-generation outcome only when adapter, tokenizer, budget-exhaustion flags and trajectory all agree. r3 ended rc=75 (0/96, 9 dropped, all on one MBPP point, with a verified boundary-turn terminal that has no post-boundary action denominator). BAPS for such a run is UNKNOWN, never zero, and cannot complete eligible coverage. A default-off candidate and a proposed (not registered) §7a addition would exclude the whole paired point across all arms and repeats and replace it from the seeded same-stratum reserve; the proposal itself states this is selection after treatment, so the result could not establish an unbiased arm effect over the original pool. The alternative keeps §7a unchanged and leaves the 96-eligible predicate possibly unattainable. Approval is outstanding; no r4 inputs, publication or inference are authorized ([proposal](../docs/design/toc-cmp-4-boundary-terminal-proposal-20261118.md), [pre-registration](../docs/design/toc-cmp-4-preregistration-20261109.md)).
- **CMP-3 evaluator lineage PARKED after three failed qualifications; the final-request gate has no observed allowed-dispatch path.** Qualification attempts: 4B first smoke 0/2 (list-shaped judgments, reference-only citation); r2 4B 1/2 (paraphrase passed, but a repeated bank-verification assertion was treated as its own independent support); r3 Qwen3.6-35B 0/2 (an `artifacts` field entailed with empty evidence). No retries; the four controls had been reused adaptively, so even a pass would only be in-sample calibration. In the final assembled-request screen (3/3 coverage) all three evaluator responses failed strict validation on out-of-range `verbatim_task` citations, so every dispatch was blocked, including the preserved control, and the positive path is unobserved. The production-tenant canary protocol therefore stays prospective: one owned native session at its first eligible boundary (no replay, fixtures or forced boundaries), each session moving the fraction by 100 points, with a separately qualified evaluator among its admission requirements ([evaluator protocol](../docs/design/toc-cmp-3-evaluator-qualification-protocol-20261118.md), [final-request protocol](../docs/design/toc-cmp-3-final-request-protocol-20261118.md), [production-tenant protocol](../docs/design/toc-cmp-3-production-tenant-protocol-20261118.md)).
- **TOC-MP-4 recall screen: cohort ended inconclusive, a repaired cohort needs a new pre-registration.** The design is 20 cases with random 24-character values, two seeds, three arms (`summary_only`, `summary_pointer`, `pointer_only`) = 120 trajectories at C=16,384, exact-final-answer grading only, no replacement. One cell was recorded (UNKNOWN: `private_source_confinement_unverified`, because the tail witness was sampled only inside REPL execution while a 128-token-capped boundary-turn response contained no code), so at most 119 eligible grades were reachable and the frozen cohort could not meet the 120-eligible rule. The fixture now snapshots at boundary-turn generation start (11 offline tests pass); the operator was asked to choose a separately pre-registered repaired cohort or close inconclusive, and no answer is recorded ([protocol](../docs/design/toc-mp-4-needle-protocol-20261118.md), [results](../docs/research/toc-mp-4-results-20261118.md)).
- **Delegation-context pre-assembly side probes.** DCP-12 prepared a four-task, identical-seed A0 repeatability pilot (baseline plus two reruns = 12 cells, DCP flags verified off): four independent pairs give 25-point flip-rate increments, so it supplies a planning input with severe uncertainty, not a floor for the DCP-6 population ([protocol](../docs/design/dcp12-calibration-protocol-20261118.md)). DCP-10 ContextBench lexical-discovery shards (zero-decode, 3 tasks each): shard 1 macro file/line recall 0.722222/0.024534; shard 2 file R/P/F1 0.177778/0.083333/0.111888, discovery-line and all 2k/4k/8k packed overlap metrics zero; the packer-custody refusal remains, with no accepted verifier tuple or population quality claim. TB-SEM-1a sealed three native chat prompts (budget omitted, budget 8, thinking disabled) for the historical thinking-budget Step 3 question; official outcomes pending.

#### Source References (2026-11-18, sweep b)
- [CF-3c task-suite failure](../docs/research/cf3c-task-suite-failure-20261118.md)
- [CF-3c task-suite protocol](../docs/design/cf3c-task-suite-protocol-20261118.md)
- [CF-3c active-evidence protocol](../docs/design/cf3c-active-evidence-protocol-20261118.md)
- [TOC-CMP-4 boundary-terminal proposal](../docs/design/toc-cmp-4-boundary-terminal-proposal-20261118.md)
- [TOC-CMP-3 evaluator qualification protocol](../docs/design/toc-cmp-3-evaluator-qualification-protocol-20261118.md)
- [TOC-CMP-3 final-request protocol](../docs/design/toc-cmp-3-final-request-protocol-20261118.md)
- [TOC-CMP-3 production-tenant protocol](../docs/design/toc-cmp-3-production-tenant-protocol-20261118.md)
- [TOC-MP-4 needle protocol](../docs/design/toc-mp-4-needle-protocol-20261118.md)
- [DCP-12 calibration protocol](../docs/design/dcp12-calibration-protocol-20261118.md)
- [Handoff-delegation progress 2026-11-18](../progress/2026-11/2026-11-18-handoff-delegation-context-preassembly.md)

### Compiled Update — 2026-11-18 (wrap-up sweep): compaction governance results, CF-3c continuation pilots, and three instruments that stopped UNKNOWN

**Confidence: verified** for what each record states; all are CANDIDATE/descriptive (small fixtures, simulated tools, no deployment claim).

- **TOC-CMP-2 (60/60 sessions):** rules kept intact (full history, intact rule) gave 11/12 confirmed compliance; degraded residue (predicate loss or category substitution) fell to 8/24 with 13 confirmed violations. Retention of the rule text, not summary fluency, drives compliance. [CMP-2](../docs/research/toc-cmp-2-governance-results-20261118.md)
- **TOC-CMP-3 contract (36/36):** a deterministic summary that omits the governing rule gave 2/12 simulated compliance at baseline, 11/12 with the six-field contract plus pinned governance, 12/12 with the contract plus omission manifest; both contract arms kept every pinned rule verbatim. [CMP-3 contract](../docs/research/toc-cmp-3-contract-results-20261118.md)
- **CMP-3 isolated REPL screen:** the contract was delivered verbatim in all four contract-on sessions; manifest sessions made zero summary requests. The one contract-summary failure (teal) was a REPL `NameError`, not a delivery failure. [live](../docs/research/toc-cmp-3-live-results-20261118.md)
- **CMP-3 runtime gate:** followed the evaluator verdict in 3/3 cases but allowed continuation on an unverified external-state assertion that should be UNKNOWN. The semantic screen produced no admissible judgments (evaluator cited text absent from the request); the final-request screen blocked 3/3 after invalid citations. LLM-judge citation validity is the binding weakness. [runtime](../docs/research/toc-cmp-3-runtime-semantic-results-20261118.md)
- **CF-3c continuation pilots:** with the target receipt exposed, all 14 prompts matched exactly; the four that lost it answered `UNKNOWN` cleanly. A1 thresholds cut tokens 14-28% (A2 32%) but lost observation-case recoveries; in the task window every A1 threshold lost both observation-case successes and gained the reasoning case, with mean A1 tokens 22.1% below A0. Token savings are paid for in lost evidence. [pilot](../docs/research/cf3c-pilot-results-20261118.md) · [active and task](../docs/research/cf3c-active-and-task-results-20261118.md)
- **TOC-MP-4 exact-value recall: UNKNOWN.** 1 of 120 cells recorded, 0 eligible; the tail witness was sampled only inside REPL execution, so confinement was unverifiable. The fixture now snapshots at boundary-turn generation start and the assessor marks `finish_reason=length` as UNKNOWN. [MP-4](../docs/research/toc-mp-4-results-20261118.md)
- **TOC-CMP-4 r3 pilot: incomplete** (rc=75, 0/96 complete, 9 MBPP runs dropped on missing post-boundary fields). Missing outcomes stay UNKNOWN, never zero; broadening reserve replacement to boundary-turn terminals needs a prospective amendment. [CMP-4](../docs/research/toc-cmp-4-incomplete-pilot-20261118.md)
- **TOC-SP-5 corpus gates:** the 62-file BEP cohort records no `prompt_tokens` or served `n_ctx`, so window occupancy and spill-follow rates are blocked on the TOC-SP-6 artifact build (conditional bound 0-58.06% for `coder_escalation`). [SP-5](../docs/research/toc-sp-5-corpus-gates-20261118.md)

#### Source References (2026-11-18)
- [TOC-CMP-2 governance](../docs/research/toc-cmp-2-governance-results-20261118.md)
- [TOC-CMP-3 contract](../docs/research/toc-cmp-3-contract-results-20261118.md)
- [TOC-CMP-3 live](../docs/research/toc-cmp-3-live-results-20261118.md)
- [TOC-CMP-3 runtime/semantic](../docs/research/toc-cmp-3-runtime-semantic-results-20261118.md)
- [CF-3c pilot](../docs/research/cf3c-pilot-results-20261118.md)
- [CF-3c active/task](../docs/research/cf3c-active-and-task-results-20261118.md)
- [TOC-MP-4](../docs/research/toc-mp-4-results-20261118.md)
- [TOC-CMP-4 incomplete](../docs/research/toc-cmp-4-incomplete-pilot-20261118.md)
- [TOC-SP-5](../docs/research/toc-sp-5-corpus-gates-20261118.md)

### Compiled Update — 2026-11-06 (wrap-up sweep: "You don't need long context", three dive waves)

**Confidence: verified** for the dived entries; each claim below is anchored in its intake entry.

- **Compaction preserves benchmark accuracy only where ground truth is external.** intake-2628#00 (arXiv 2611.05306v1, NVIDIA): EoCC at 48K/36K down to 16K/12K keeps frontier-model accuracy within -3.7 to +5.6 ppts (Opus 4.5) and -3.3 to +4.4 ppts (GPT 5.6 Sol) across six long-horizon benchmarks; the dive narrowed the claim because the FRAMES floor is real and the 5-of-22 count is per model. intake-2630#01: the benchmark class is compaction-friendly by construction — fixed objective, progress on disk; its 160K-380K sweep covers only 16-38% of a 1M window.
- **The local-model counter-result is the load-bearing one for EPYC.** intake-2628#04: Qwen 3 Coder Next falls 53.0 -> 3.6 on SWE-bench Verified at 16K/12K; Gemma 4 31B 65.2 -> 58.0; Step 3.7 Flash 70.0 -> 56.6; Qwen 3.6 27B 68.6 -> 65.0.
- **Governance, not task score, is the failure class.** intake-2631#01: compacted runs that retain the rule violate it 2.6x more often (8.1% -> 21.1%), and deletion is rare (3.0% absent). intake-2636#01: pooled violation 0% -> 30% after one compaction, with soft organisational policies decaying 8.3x more than hard safety norms. intake-2637#02: open-weight compactors retain only 6.06% of injected side constraints (the 17% headline includes GPT-5.4-mini).
- **A presence check is not a safety check.** intake-2639#00: a degraded residue disarms at 43% (Qwen) and 88% (Llama) vs 9% and 31% for an intact rule; intake-2638#00 shows provenance can be destroyed before the summariser, laundering a forged `[User]:` label into user authority in 87-100% of trials across five flattening harnesses (0% for role-typed ones). Our orchestrator path is structurally safer (structured previews, control-token neutralisation, summary appended to the prompt), but our OpenCode build is untested — filed as UFH-21.
- **One defence survives every source: keep high-stakes rules out of the compactable surface.** intake-2636#02 Constraint Pinning restores 0% violation across seven models for ~47 pinned tokens; intake-2637#03 restatement alone cuts 30% -> 13% and does not eliminate it.
- **Compaction-damage magnitude, for probe sizing.** intake-2629#01: 5-64% of full-history successes damaged across 14 summarisers; the 79.1% "mechanical" figure is the scoring reference, not a deployable method (intake-2629#02 narrowed). intake-2527#02: +0.108 blocked/error actions at the first action after a boundary over 590 boundaries, and the paper gives no power analysis.
- **Short context is a serving-speed lever on this host.** Depth alone costs -55% decode / -60% prefill by 128k on EPYC CPU, and MI210 np8 L64k shows a decode collapse (26.71 -> 10.18 tok/s, occupancy unresolved). Filed as DEPTH-ENV-1 so a compaction budget is chosen from measured speed, not the paper's cloud-cost ratio (intake-2628's x-fold savings are retail-API interpolation, not FLOPs).

Sources: [run README](../research/deep-dives/ydnlc-20261106/README.md) · [plan](../research/deep-dives/ydnlc-20261106/PLAN.md) · [digest](../research/deep-dives/intake-digests/2026-11-06-ids-2628-2640.md) · [context-and-token-economy handoff](../handoffs/active/context-and-token-economy.md)

### Compiled Update — 2026-11-04 (operator wiki sweep, main-inf22): EXP-09 verified-quote spill summaries read EXPAND at 0.868 vs 0.804, but the 96-cell expansion is stuck on the disk floor

**Confidence: inferred** (exploratory pilot; not a product or statistical gate).

- **Answer budget fix.** The original pilot (rc75, 37/48 cells) had 5 answers capped at 256 tokens, so it was REVISE. R2 with a 1024-token budget completed 48/48 cells, all parsed below the cap: verified-quote 0.8681 vs control 0.8035 (shape-header 1.000, pointer-only 0.264), 12/12 planted quote mismatches rejected. Disposition EXPAND, with the native `mechanism_fired=false` / `capture_complete=false` flags retained because aggregation used score-only objects.
- **R3 expansion (24 distinct failing logs, 96 cells).** Interrupted at the disk floor with 24/96 cells (all control, seed SHA-256 `59b4358c...`); R4, R5 and R6 each stopped rc75 one second after grant with no treatment cell. R7 continues from the preserved seed; treatment will run in a separate server execution, so comparisons must disclose the split. No served-latency claim.

Sources: [delegation-context-preassembly progress](../progress/2026-11/2026-11-04-handoff-delegation-context-preassembly.md) · [context-and-token-economy handoff](../handoffs/active/context-and-token-economy.md)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **Recursive Language Models deep dive** (intake-537#record) RLMs pass context by reference via a persistent REPL, with FINAL(variable) outputs. Already integrated; dive recovered the article's open-source RLM system prompt (sub-LLM input ~100K characters) as portable constants.
- **RLMs: the paradigm of 2026** (intake-803#01) Persistent-REPL context management with parallel llm_batch sub-LLM calls. Already integrated; dive correction adds the omitted negatives: RLM turns compute-bound prefill into bandwidth-bound decode (adverse on EPYC) and increases wall-clock time in every reported environment.
- **Metacognitive Reuse (behaviors)** (intake-897#record) Distills recurring reasoning into named behaviors, cutting reasoning tokens by up to 46% at matched accuracy. Dive caveat: 46% is a best case, output tokens only; the added input cost of retrieved behaviors (k=40) is admitted but never measured, which matters for CPU prefill.
- **ACM agentic context management** (intake-914#record) Agent-decided compression via explicit tools with archived context kept retrievable, supervised by a teacher on timing. Dive: central finding is that no masking/truncation baseline was run (ReAct/ReSum/ACON/ACE only), so the claimed gain is not against simple masking.
- **Coding agents as long-context processors** (intake-925#00) Externalizing long context into executable file-system operations beats prior SOTA on five benchmarks; native grep/ripgrep/Python beats BM25 and dense retrievers. Dive withdrew the 17.3% integrity flag (relative improvement over prior SOTA) and overturned the retriever reading.
- **Context length alone hurts** (intake-1118#00) Length alone degrades reasoning 13.9%-85% even at perfect retrieval, persisting under attention masking (at least 7.9% at 30K masked tokens) and not a lost-in-the-middle effect. Two claims narrowed in the dive; argues for shorter contexts on local models.
- **LensVLM: selective context expansion over compressed text images** (intake-1582#00) Paper v1 specifies compressed-page rendering, sequential Expand(k), synthetic tool traces, SFT and DAPO RL (intake-1582#00); the public release omits training and conflicts with the paper on parent checkpoint. Authors report 68.9 average QA at 4.3x effective compression vs 72.4 full text, and 62.1/52.1 at 7.4x/10.1x; near-full-text is qualitative with no noninferiority margin or CI. Relevant to long-context handling on the MI210 if a VLM stack is added.
- **Harness design for coding agents** (intake-1991#00) 176 matched settings isolate planning, action space and context management. Context management matters more as windows shrink (intake-1991#01); rule-based elision of stale tool observations is the cheapest effective strategy and a recall tool gave no accuracy gain (intake-1991#02). Correction: component isolation only at T4/128k and "cheapest" is among managed tiers (T0 cheaper at wide windows).

### Compiled Update — 2026-10-22 (wrap-up sweep 7): prompt-layout producers

**Confidence: verified** for the layout producers (orchestrator `e9cf0949`, `0226a4c6`; tests green); **inferred** for the RTE-PFX-2 run, the live check and RTE-PFX-LB1 (not run; the stack was DOWN).

- **RTE-LOG-1 producer gaps closed:** `prompt_layout.rebase_layout` runs after the final `_ct_neutralise`, shifting block starts onto the sent prompt (a `cot_prefix` no longer breaks the head match), ending `layout_chars` at the builder-covered span and counting riders in `tail_chars`; if escalation compression rewrote the builder text no blocks are emitted and all count as unlocated. `## Last Output`/`## Last Error` is carved as kind `tool_output` without overlap.
- **Still unproven live:** `prompt_layout_live_check.py` exits 0/1/2 and zero records is not a pass; it needs a restarted stack and `ORCHESTRATOR_REQUEST_SOURCE` set in autopilot/benchmark launchers. The main RTE-LOG-1 box stays open.
- **RTE-PFX-2 stagger probe is armed** as filler `s5-rtepfx2-stagger` on its own server (:18971, no stack): registry-derived frontdoor shape, Qwen3.6-35B-A3B-MTP-Q8, `-np 4`, `--cache-ram 32768`, metric = uncached-token counts. RTE-PFX-LB1 adds a guard: read the role's GGUF architecture first; on a recurrent hybrid add a `message_delimiters` checkpoint arm at the stable/volatile boundary so a missing junction checkpoint cannot make a false negative.
- **Idle-slot penalty is a pre-prefill stall, not re-prefill:** turns.jsonl shows TTFT minus prompt_ms median 43.5 s ON vs 1.0 s OFF over 15 turns (one rep); UFH14-LB7 attributes it with `-lv 4` on a scratch server and notes explicit `id_slot` reuse overwrites the victim unsaved while only `id_slot=-1` LRU reuse demotes to cache-ram. Opencode session aggregates show qwen-gpu at 0.880 token-weighted prefix hit (LB8 baseline).
- **Compaction default unchanged:** observation masking stays the default; LLM-mediated consolidation needs a paired accuracy-per-cost readout vs BM25.

#### Source References (2026-10-22 sweep 7)

- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency)
- [handoffs/active/context-and-token-economy.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)
- [progress/2026-10/2026-10-22-rte-toc-writers.md](../progress/2026-10/2026-10-22-rte-toc-writers.md)
- [progress/2026-10/2026-10-21-queue-builders-2.md](../progress/2026-10/2026-10-21-queue-builders-2.md)

### Compiled Update — 2026-10-20 (wrap-up sweep 2): context-management — pointers beat summaries, but only grep has proven it

**Confidence: verified** for the offline recall numbers and the landed flag-expiry behavior (both scoped below); **inferred** for the design consequences.

- **Search over spilled context returns pointers.** The REPL retrieval design holds four invariants: results are `(source, line range, score, snippet)` only; reads still go through `get`/`peek` so pull accounting and print caps hold; no hash-vector fallback (degrade to lexical and label it); one index per embedding model. `context.search` landed 2026-10-01 as a per-request opt-in arm (default off, requires `context_bundle`, byte-identical output when off, separate `context_pulls.search` accounting). The synchronous spill summary (a 512-token worker call, estimated ~12 s on the CPU frontdoor) is still in place; replacing it (REPL-EMB-3.1/3.2) is open and waits on the retrieval decision.
- **The offline evaluation makes grep the baseline to beat.** On the primary set (n = 346; floors n >= 120 and trace >= 75 met) the lexical baseline is grep at recall@5 0.538, ahead of BM25 at 0.451. Hybrids with the incumbent BGE-large arm fell below grep, and Granite hybrid was +0.055 (CI above zero but under the pre-registered 0.10 margin), so the registered kill rule fails: default behavior does not change. Only the extension arm EmbeddingGemma 2 clears the margin (details in [search-retrieval](search-retrieval.md)). Lesson for context tooling: a dense retriever must be measured against grep over the actual spill/bundle distribution, not assumed to improve on it.
- **Distribution caveats govern how far this transfers.** The trace stratum was agent code/doc navigation plus synthetic spills written by LLMs (their queries share vocabulary with the source span, which flatters lexical arms); the primary set drops rows that name the answer verbatim, which lifted lexical recall by about 21 points when included. No persisted real REPL spill traces exist yet; REPL-EMB-2.8 re-runs the frozen rule once >= 75 accrue.
- **Experiment-arm flags now expire.** A runtime `POST /config` enable used to persist in `orchestration/runtime_flags.json` across restarts and reboots, so `repl_embedding_pool` came back ON after a host reboot against its OFF default. The fix (REPL-EMB-4.5, CI-passed fixtures) gives enables a six-hour default expiry or explicit UTC expiry; an expired record loads as the spec baseline without rewriting the file. After any restart still check `/config/attest`.
- **Voice contexts carry typed disposition.** Accepted source scopes: explicit normal/verbatim/display response fields with exact protected-value buffering (missing strings fail before emission or persistence) and a typed retain/cancel disposition for an active turn. These are synthetic-control acceptances only: no phrase-accuracy, latency or live-service claim.

Open: spill-summary replacement (3.1/3.2), the real-trace re-check (2.8), live voice acceptance.

#### Source References (2026-10-20 sweep 2, context-management)

- [REPL embedding retrieval](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) — invariants, 2.1 rule, 2.2 result, 4.1/4.5.
- [Conversation stack](../handoffs/active/speech-and-multimodal.md) — CS16/CS18 voice payload and disposition sources.
- [Vidya belief-substrate program](../handoffs/active/vidya-belief-substrate-program.md) — retrieval-eval write side that records the run.

### Compiled Update — 2026-09-25: moving planner context to files raised total work on the 27B seat

**Confidence: verified** for the two paired runs on one Qwen3.8-27B Q8_0 `-kvu` server. The result is scoped to that seat and inline-first order.

- Moving the lossless bundle into files cut first-step context from 40.6k to 19.1k tokens. Across the two pairs, file mode took 54.4/33.6 minutes versus 37.6/28.7 inline, made 54/35 tool calls versus 25/26, and reached 163k/118k peak context versus 104k/92k. All four replies were schema-valid and none compacted.
- The file-mode planner read every file-only section and then explored more source. A smaller initial prompt therefore did not reduce total work here. Keep inline as this seat's current baseline; the next comparison requires a changed pull policy, scout, or slot condition. The September 24 section below records the *pre-A/B* prediction and should be read historically.

#### Source References (2026-09-25)

- [AutoKernel actor backend handoff](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-9 setup, paired measurements, and limits.
- [September 25 AutoKernel seat progress](../progress/2026-09/2026-09-25-main-ak-seat.md) — run chronology and checked predictions.
- [Agent loop design guide](../docs/guides/agent-workflows/agent-loop-design.md) — implementation and the same scoped A/B result.

primary sources with the staleness caveat demonstrated; edit-format rules from hashline/aider/Cursor

### Compiled Update — 2026-09-24 (speech-lane wrap-up): context as files on the opencode seat — a 79% smaller planner prompt, built but not yet A/B'd

**Confidence: verified** for the token counts and the losslessness check. Both were measured with the 27B
tokenizer on real DS41 prompts. **inferred** for any effect on model behaviour: the live A/B (INF-78 OAB-9) has
not run, and the code (research `ce5800cb`) is unmerged.

- **An append-only agent conversation keeps every inlined byte in every step until compaction.** A large
  context bundle is therefore paid for once per *step*, not once per call. The seat-side build writes the bundle
  to a per-call directory **beside** the working tree. It must never go inside the tree, because a file there
  rides into the authored diff. The bundle holds sections, per-key JSON, an `INDEX.md` with sizes, and a manifest
  bound to the prompt's sha256. The prompt itself carries the index plus a small inline set.
- **Measured:** the run-8 planner prompt went from 26,293 to 5,510 tokens (−79%), and the run-7 pre-diet prompt
  from 32,917 to 5,629 (−83%).
- **Choose the inline set from evidence, not taste.** Inline what past replies actually cited: run 7's one
  complete hypothesis copied `target_symbol` verbatim from the profile/hotspot section. Also inline the scope
  directives and this turn's instruction blocks. Everything else goes to files: the target JSON, the program,
  shared history and serving observations.
- **Tokenize, never estimate.** chars/3.5 undercounted this prompt by about 30%. The target JSON is mostly hex
  digests at 2.46 chars/token, which made it 37% of prompt tokens while being nearly useless to the planner.
- **Budget the fixed overhead separately.** About 13.2k tokens of every call are opencode's system prompt, its
  tool schemas and the working tree's `AGENTS.md`, which alone is ~2.5–3k tokens of contributor guidance. No
  prompt change removes that overhead.
- **Lossless and reversible by construction.** The section files concatenate back to the inline text byte for
  byte, and each JSON block implodes to the identical object. A bundle that cannot be written falls back to
  inline and says so. So an inline/variable pair differs only in *where* the context sits, not *what* it holds,
  and any A/B claim has to be scoped that way.
- **Files outlive compaction.** The planner re-read `INDEX.md` after compacting. The design depends on that
  property.
- **The tool surface decides the design.** A bare `opencode run` seat has no MCP server, only native
  `read`/`grep`/`glob`/`bash`, so files are the only "variable" it can inspect. Reads outside its `--dir` work
  only because `--auto` approves opencode's `external_directory: ask` default. A read-only critic gets no
  `--auto`, so it stays inline. Grant out-of-tree reads explicitly rather than through blanket approval.
- **A manifest records what was OFFERED, never what was READ.** Reads have to come from the export's tool parts
  (OAB-12). The belief-kernel join is VB-AK-CTX-1; see [knowledge-management](knowledge-management.md).

**Open (only the OAB-9 A/B answers these):** Does the 27B read the required files without being prompted? Does
critic acceptance change? Does it just read everything anyway? The predictions are not results: first-step context
39.5k → ~18.7k tokens, peak 93.5k → ~79k, and 0 compactions instead of 1.

#### Source References (2026-09-24 speech-lane)

- [agent-loop-design.md](../docs/guides/agent-workflows/agent-loop-design.md): *Context as files, per-call metrics, tool-output caching*.
- [autokernel-orchestrator-actor-backend.md](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend): *Techniques learned in the opencode seat* §1 (numbers,
  inline-set rationale, predictions).
- [opencode-p03-audit-20260916.md](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md): row 8 (no MCP on a bare seat; `--auto` out-of-tree reads).

### Compiled Update — 2026-09-24 (late): the bash-compressor MCP surface is dropped (OP-49)

**Confidence: verified**: this is an operator decision, applied and checked in both repos.

- **The decision.** The operator chose option C, drop, for P4e. `bash-compressor` is gone from both `.mcp.json`
  files (orch `fd4f49cc`, root `778a491f`) and from the local `enabledMcpjsonServers`. The module, its tests and
  the top-up analyzer stay in the tree, unregistered. The compressor library and the orchestrator-side
  `TOOL_COMPRESSION` path are unchanged.
- **What decided it was found while writing the options, not by the telemetry.**
  - All 8 PreToolUse guards are matched on `Bash` only. That covers filesystem containment, the name-pattern kill
    guard, commit hygiene, pytest safety and live-holder interference. An MCP tool that runs shell commands is
    therefore checked by none of them, and promoting it would have given every session a way around the guards.
  - Its allowlist is not read-only. `python`, `sed -i`, `find -exec` and `awk` can all write files or run code.
  - It has no shell, so no pipes, and builds and bench commands aren't allowed. It could only compress the
    commands whose output is already small, and Claude Code already caps Bash output.
- **The general lesson.** A tool that duplicates a guarded built-in inherits none of that built-in's guards.
  Hooks are keyed by tool name, not by what the tool does. Any future Claude Code output compression has to act
  on the `Bash` tool's own path, where its hooks apply, not through a parallel MCP shell.

#### Source References (2026-09-24 late)

- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) P4e (decision record)
- [progress/2026-09/2026-09-24-td21.md](../progress/2026-09/2026-09-24-td21.md) Late (4)
- `.claude/settings.json` PreToolUse matchers (`Bash`, `Write|Edit`), read 2026-09-24

### Compiled Update — 2026-09-24 (wrap-up compile): the tool-output compressor's observation window never accrued because nothing ever calls the tool

**Confidence: verified** — the write path was exercised end to end and the call census is a complete scan
of the retained transcript corpus.

#### Key findings

- **P4e was never blocked on telemetry volume; it was blocked on zero invocations.** Across **all 1,092
  retained Claude Code transcripts (2026-08-24 → 09-24)** there are **0 `mcp__*` tool_use blocks of any
  kind** and 0 ToolSearch queries for the compressor. The 2026-09-14 observation that
  `logs/tool_compression_monitor.jsonl` did not exist on disk was therefore the symptom, not the defect.
  ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) P4e / UFH-07)
- **Everything except the trigger is correct, and that was proven rather than assumed.** Registration is
  right in both `.mcp.json` files and in `enabledMcpjsonServers`; a real FastMCP in-memory
  `call_tool("run_bash_compressed", {"command": "git status"})` wrote a **full P4c row with every follow-up
  field populated**; 19/19 unit tests pass. The gap is that MCP tools surface as **deferred** tools and no
  agent file or skill points a session at `run_bash_compressed` — so the capability exists and is
  unreachable in practice.
  ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) P4e;
  [2026-09-24 non-inference Tier-2](../progress/2026-09/2026-09-24-noninf-tier2.md) UFH-07)
- **A deferred capability that nothing advertises is indistinguishable from a broken one, and the usual
  diagnosis goes to the wrong layer.** The three months of "telemetry is underpowered" readings all measured
  a sink with no producer. The general rule: before debugging a write path, count the calls.
- **The gate has collapsed into its own experiment.** The data P4e needs can only be collected by directing
  agents at the tool — which **is option (i), promote-to-default, in effect**. So the decision gate is no
  longer data-driven; it is an operator choice, filed as **OP-49** with three options: direct agents to the
  tool (option (i) by another name), a **tagged canary** whose rows stay out of the top-up-rate
  calculation, or drop the tool. The canary is the only one of the three that preserves the top-up-rate
  measurement the gate was designed around.
  ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) P4e)

#### Open questions

- OP-49 is with the operator. Until it is answered, `top_up_rate` has no denominator and the
  `min_compressed_calls=100` threshold cannot be reached by any passive means.
- If the canary option is chosen, the exclusion of canary rows from the top-up-rate calculation has to be
  built — today the analyzer has no notion of a tagged row.

#### Source References (2026-09-24 wrap-up compile)

- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — P4e, the UFH-07 root cause,
  the verified write path, and the three OP-49 options.
- [2026-09-24-noninf-tier2.md](../progress/2026-09/2026-09-24-noninf-tier2.md) — the UFH-07 row and the
  OP-49 filing.

### Compiled Update — 2026-09-17: spilled output can now be recalled exactly, and the "total tokens per episode" telemetry never existed

**Confidence**: verified. Both findings rest on code and git evidence: a merged commit with tests, and a
`git log --all -G` search that found nothing.

Two changes to the tool-output compression track. First, **TOC-SP-2 landed**. The 2026-09-14 section below
lists it as a pattern still to port: `peek` read from byte 0, spills kept only the head, and spill names
were overwritten. All three gaps are now closed on orchestrator main. Second, **a claimed closure turned out
to be false**. The 2026-07-29 tick for per-episode total-token telemetry in `src/graph/session_log.py` does
not exist on any ref, and the handoff box is reopened. That **supersedes two statements on this page**: the
2026-08-12 section says "the related telemetry primitive — total tokens per episode, not peak — landed
earlier and stands", and *Instrument TOTAL tokens per episode, not peak* implies the instrument exists. The
rule is still right, but no instrument implements it yet. Any compression A/B that needs total tokens per
episode is blocked until the primitive is actually built. The 2026-09-14 finding that compression cost shows
up as re-fetches makes that gap more costly.

#### Key findings
- **TOC-SP-2 is done (2026-09-16).** Orchestrator commit `af89c864`, merged in `370dc715` and pushed in
  `753343f5`.
  - `peek(n, file_path=None, offset=0)` pages by character offset, and a negative offset counts from the
    end. It reads with `newline=""`, so offsets are exact on CR/CRLF files. At offset 0 the behaviour is
    unchanged.
  - `_spill_if_truncated` now returns head + tail, with an executable `peek(..., offset=<head_len>)` marker
    between them, and the result stays within `max_chars`.
  - Spill files are named `{task}_{label}_{sha256[:16]}.txt`, written atomically and never overwritten.
    Legacy `_t{turn}` files still resolve.
  - `tests/unit/test_output_spill.py` has 13 tests, and 50/50 pass together with the peek and spill suites.
    GitNexus rates the impact LOW.
  - Still open: the `root_lm_system.txt` peek doc, which is a prompt change left to its owner.

  [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)
- **The total-token telemetry closure is false (reopened 2026-09-16).**
  - The `closure_audit.py --strict-idents` sweep found no per-turn `input_tokens`/`output_tokens` in
    `session_log.py` on orchestrator `origin/main` @ `88a2902d`.
  - It also found no `total_tokens`/`token_observed_turns` aggregation and no matching test.
  - No commit on any branch ever added them.
  - The false tick came from root `08e9d60d`, part of the same "2026-07-29" codex-lane closure wave as
    RC-9/E1a. This is another example of closure inflation.

  [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)
- **OCC-1 scoping chose GPU-only.** It was chosen before the run reported in the next section down.
  - The reader was the served Qwen3-VL-30B-A3B, not a larger model: Qwen3.8-Flash-Next + mmproj (88–92 GB)
    does not fit the 64 GB MI210, and the gemma-4 models have no mmproj on disk.
  - An "OCR → text" arm was left out of scope because it cannot save billed tokens.
  - Predicted tokens per chunk: text ~8,732, 6x10 2,401 (~0.31), 8x8u 3,430 (~0.42), 8x13 4,165 (~0.50),
    12x12u 5,831 (~0.68). These predictions ran slightly optimistic: measured ratios were 0.326, 0.437 and
    0.516, against 9,286 text prompt tokens.

  [sub-occ1 progress](../progress/2026-09/2026-09-16-sub-occ1.md), [optical-context-compression](../handoffs/completed/optical-context-compression.md)
- **The OCC-1 harness was hardened in Fable review** (research `e2c48c13`).
  - Pre-registration drift VOIDs the run: `report` grades with `plan.json`'s `prereg`.
  - A malformed 200 body is retried once. If it is still unrepaired, the run is VOID.
  - `pillow==12.3.0` is pinned and recorded, and a mismatch refuses the run.
  - GPU residency is sampled in flight. Proof needs at least 2 samples ≥16 GiB above the baseline plus a
    KFD context for the server pid.
  - Re-planning left the fingerprints unchanged (`261d8ac1eaed`, `e4cbd4448e91`).
  - These guards are why the NEGATIVE verdict below is admissible.

  [sub-occ1 progress](../progress/2026-09/2026-09-16-sub-occ1.md)

#### Open questions
- Who builds the real per-episode total-token primitive, and when? It gates every compression A/B.
- TOC-SP-3 (a verified-quote receipt for the spill summary) and the `root_lm_system.txt` peek doc update
  are still open.

#### Sources
- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — the TOC-SP-2 evidence and tests, and the reopen note for the false total-token closure.
- [2026-09-16-sub-occ1.md](../progress/2026-09/2026-09-16-sub-occ1.md) — the OCC-1 GPU-only scoping, the predicted token table and the Fable review hardening.
- [optical-context-compression.md](../handoffs/completed/optical-context-compression.md) — the measured prompt-token ratios and the closure note.

### Compiled Update — 2026-09-17: optical compaction is NEGATIVE on the reader we serve (OCC-1 closed)

**Confidence: observation (`Judged/Located`)**. The run was pre-registered, paired, residency-proven and not
VOID. No OCC protocol is codified under `measurement/protocols/`, so its belief rows cannot grade above
`Judged/Located` (SC85b). Evidence: `epyc-inference-research@84dc568d`
(`data/occ1-optical-compression-20260916/`: summary, digests and residency record, no SQuAD text) and
root `844a0502`. The operator closed the track 2026-09-17.

**Result.** Rendering history into pixel-font frames (the `@oh-my-pi/snapcompact` idea, see
intake-1159#record and the 2026-08-18 section below) saves billed tokens but costs far more recall than
it saves.

- **Claim, in MEASUREMENT.md grammar.**
  - Reader: Qwen3-VL-30B-A3B-Instruct Q4_K_M + F16 `qwen3vl_merger` mmproj, champion build
    `b10301-ef81196d5`, MI210, n_ctx 16384, 1 slot.
  - Fixture: SQuAD v1.1 dev, suite `261d8ac1eaed`, 39 chunks of 40,716 chars, 1,165 paired questions per arm.
  - Billed tokens: server `usage.prompt_tokens`, with the prompt cache off (0 cache hits).
  - Recall: SQuAD F1, with the CI from a chunk-clustered bootstrap.
  - Run date: 2026-09-16, 15:41–16:16Z.

| arm | F1 | billed-token ratio vs text | ΔF1 vs text [95% CI] | verdict |
|---|---|---|---|---|
| `text` (baseline) | **0.888** (EM 0.786, 9,286 prompt tok/req) | 1.00 | — | — |
| `img-6x10-bw` | 0.455 | 0.326 | −0.433 [−0.460, −0.407] | NOT_NONINFERIOR |
| `img-6x10-color` | 0.456 | 0.326 | −0.432 [−0.462, −0.402] | NOT_NONINFERIOR |
| `img-8x8u-bw` | 0.364 | 0.437 | −0.524 [−0.556, −0.489] | NOT_NONINFERIOR |
| `img-12x12u-bw` | 0.363 | 0.437 | −0.525 [−0.556, −0.495] | NOT_NONINFERIOR |
| `img-8x13-bw` | 0.536 | 0.516 | −0.351 [−0.375, −0.327] | NEGATIVE_COST |

Frames cut billed tokens by 48–67% and lose 35–53 F1 points. Every EM McNemar p is below 1e-100, and the
3-chunk pilot was also NEGATIVE. The legibility control (12x12) did no better than 8x8, so bigger glyphs
alone did not help on this reader. The published frame-shape table targets hosted frontier readers
and **did not transfer** to this reader. For a local reader, billed input tokens are only a proxy anyway:
the real cost is compute, not a provider invoice (see the OCC-2 record in
[cost-aware-routing](cost-aware-routing.md)).

**Pre-registered rule** (`run_occ1.py::PREREG`, frozen into `plan.json` at plan time; `report` grades
with the plan's copy, so a later threshold edit cannot change a verdict):

- An arm is **POSITIVE** if its token ratio is ≤ 0.50 **and** the lower bound of its 95% CI on the paired F1
  delta is > −0.05. The CI is a percentile bootstrap over whole chunks, 10,000 iterations, seed 0.
- Otherwise an arm is **NEGATIVE_COST** (ratio > 0.50) or **NOT_NONINFERIOR**.
- OCC-1 is POSITIVE if any arm is POSITIVE, and that arm would have seeded OCC-3 (re-deriving the shape
  table for our readers). No arm was POSITIVE, so OCC-3 was closed SUPERSEDED.
- **VOID** conditions: text F1 < 0.60, an incomplete run, unrepaired transport or body errors, any
  prompt-cache hit, a server-identity mismatch, suite/frame/Pillow drift, pre-registration drift, or
  unproven GPU residency. None fired. Residency: 1283/1283 in-flight samples were high and in KFD, with a
  peak rise of +20.5 GiB.

**Harness** (`epyc-inference-research` `scripts/benchmark/occ1/`, on research `main`; the README there is the
recipe):

- `run_occ1.py plan|run|report`.
- `fixture.py` handles SQuAD flow and EM/F1, and `render.py` does BDF/HEX glyph blitting. Both are adapted from
  snapcompact under MIT.
- `costs.py` is the Qwen3-VL `smart_resize` token predictor, and `stats.py` does the bootstrap and McNemar.
- `launch_reader.sh` is the GPU-only reader on test port 18431.
- The tests use a mocked server and need no inference.
- The run driver `occ1_gpu_driver.py` is on the unmerged research branch `sub/gpu-runner-20260916`.

**Re-running with a better vision reader.** The negative result is about *this reader*, not about the
idea. A re-run is a new measurement with a fresh plan directory, never a resume of the 2026-09-16 run.
Steps:

1. Point `launch_reader.sh` (`MODEL`, `MMPROJ`, `BIN_DIR`, and `-c` if the prompts differ) and the constants
   `EXPECTED_MODEL` / `EXPECTED_BUILD` in `run_occ1.py` at the new reader. `--expect-build` overrides the
   build at run time. The identity check otherwise refuses the run.
2. If the new reader's vision encoder uses a different patch size, merge factor or token bounds, add a
   `ReaderGrid` to `costs.py`. Then re-check that the arm frame sizes are multiples of its alignment, so
   the frames are not resampled. For Qwen3-VL the alignment is 16×2 = 32 px.
3. Re-set `MIN_VRAM_RISE_GIB` to the new reader's resident size. Otherwise residency either cannot be
   proven or is proven vacuously.
4. Keep `PREREG` unchanged, so the verdicts stay comparable. Run `plan` into a new `--out`, then the
   3-chunk pilot, then the full `run` and `report`, exactly as in the README. Take the GPU region claim,
   record the VRAM baseline first, and kill only your own server PID.
5. Consider codifying the OCC protocol (SC85b) first, so the new rows can grade above `Judged/Located`.

**Belief rows.** `report` wrote 22 rows to `belief_measurements.jsonl`, and they were ingested with
`python3 scripts/vidya/cli.py ingest occ1 --path <run dir>` (adapter pair
`scripts/vidya/adapters/occ1_optical_compression{,_capture}.py`, SC85):

- Per arm, SQuAD F1 and EM: 12 rows. The text arm is BASELINE and the image arms are CANDIDATE.
- Per image arm, the paired F1 delta with CI, McNemar p and verdict, plus the billed prompt-token ratio
  (lower is better): 10 rows.
- Every row carries the suite fingerprint, the `/props` serving identity and the pre-registration digest
  `85d5d29e…6a58`. The locator is the run, never a question.
- `protocol_id` is empty, which caps the grade at `Judged/Located`.

#### Source References (2026-09-17 OCC-1)

- [`optical-context-compression.md`](../handoffs/completed/optical-context-compression.md) — the OCC-1 result
  block, OCC-3's SUPERSEDED closure, and the OCC-2 billing record.
- `epyc-inference-research` `data/occ1-optical-compression-20260916/summary.md` and
  `scripts/benchmark/occ1/README.md` — the run summary and the recipe.
- [`scripts/vidya/adapters/README.md`](../scripts/vidya/adapters/README.md) — the OCC-1 source row.
- [`vidya-belief-substrate-program.md`](../handoffs/active/vidya-belief-substrate-program.md) — SC85 and SC85b.

### Compiled Update — 2026-09-14: code that feeds an edit should be sliced, never summarised, and a compression A/B that logs only completion cannot see its cost

**Confidence: verified** for orchestrator code facts (file:line as recorded against `epyc-orchestrator@5a9442d3`
in the handoffs) and for the defect fixes, which were merged with tests to orchestrator main `35b05fde` and
pushed to origin 2026-09-14. External results come from dive-verified intake records and are
**priors, not gates**.

**Three external sources point the same way on code-bearing context.** Each has its own limits:

- On behavioural questions about real classes, ~180-token summaries answered 4/45 whether written by a
  frontier or a 3B model. Signature+docstring answered 6/45, and source answered 27/45. Cells moved by up to
  3 between runs.
- Once the edit site was given (oracle localization, one cloud model, Python), rendering the rest of the
  edited files as skeletons/signatures did no better than name-only placeholders (23/70 vs 25/70, exact
  McNemar p = 0.754, 10 discordant pairs).
- A learned segment keep/drop compressor that keeps selected AST segments verbatim and replaces the rest
  with "N lines omitted" gained **+2.0 to +4.6 pp absolute** at ~6x compression (the paper's "+5.0–9.2%" is
  relative). That was a single run with unpaired p ≈ 0.14–0.52. Token-level compression (LLMLingua-2, ~3x)
  ranged from −7 to +6 instances against full context, and no fine-tuned weights were released.

The durable reading is a **representation rule**, not an effect size. It is now standing policy in the
tool-output-compression handoff: never LLM-summarise code-bearing tool output that feeds an edit; slice or
mask verbatim instead. DCP-11 applies the rule to the delegation packer. Today a file holding ColGREP hit
line-ranges can be downgraded to `codemap_only` under the 2000-token seed budget, which renders the edit site
itself as signatures, the worst-rated representation above. The planned change keeps hit segments verbatim
with omitted-line placeholders, or excludes the file with a "missing evidence" manifest entry. It is to be
validated as a DCP-6 arm only after the DCP-12 flip floor is measured.

**Compression's cost shows up in re-fetches, not in completion.** A synthetic 24-turn planning environment
had state that could be re-queried. There, compression raised retrieval tool calls in all 6 model×regime
cells (5 significant after Holm) while completion changes were non-significant in every cell. Execution calls
stayed flat, so the extra calls were reacquisition. At an equal 5x budget, a fact-preserving extractive
digest kept tool calls near full context (39.0 vs 37.4), while sliding deletion roughly doubled them (71.4).
In ALFWorld, where state is re-observable, no surge appeared, so the magnitudes do not generalise. **The
instrument is what transfers.** The CF-3c compaction A/B now requires a per-task re-fetch count as a
co-metric. The trajectory-artifact schema must carry `spill_pointer_follows` and a retrieval-vs-execution
split. Our spill/peek path records no re-fetch counter today, though one is derivable from checkpointed
`peek` events.

**Corrections to earlier statements on this page and in its sources:**

- **Spill pointers were not followable as written.** The 2026-08-12 section below is right that the live
  `peek`/`grep` is the file-capable pair. But the spill footer emitted `peek("{path}")` / `grep("{path}",
  pattern)` against signatures `_peek(n, file_path)` / `_grep(pattern, file_path)`, so the pointer never
  read the file. `1e2a6315` fixed the footer and the matching `suggestions.py` hint templates. Its test
  executes the emitted calls against a real spill (TOC-SP-1).
- **`_REPL_OUTPUT_RE` never matched.** It looked for `<<<\/TOOL_OUTPUT>>>`, but the real end marker is
  `<<<END_TOOL_OUTPUT>>>`, and a `">>>" in content` fallback masked the miss. `090c63d9` builds the regex
  from the `types.py` constants. This changes `classify_tool_output` inside the default-off
  `context_compression` path (CF-RX-1).
- **"Keep-latest-8" overstates retention.** `context_compression.py` stubs **all** middle-zone tool outputs
  once ≥8 of them sit in the middle zone.
- **"No LLM summariser" holds only for `ContextCompressor` / `openai_compat.py`.** The graph compaction index
  (`graph/compaction.py`) and the REPL spill summary do invoke an LLM.
- **DCP's "explicit budget bands" are manifest-only.** Only `output_reserve` is honoured in code, the live
  seed call passes no bands, and `codemap_only` is a greedy downgrade rung.
- **The P4e observation window is not accruing.** The compressor monitor JSONL does not exist on disk, and
  the "True in production" default for `output_spill_to_file` must be re-verified.

**Patterns to port from SoL-Pi, not numbers.** Several patterns fit our REPL layer. For spilled output
(TOC-SP-2): content-hashed spill files with exact offset-paged recall and a head+tail excerpt. Today `peek`
reads from byte 0, the spill is head-only, and spill names overwrite. For log summaries (TOC-SP-3): a
receipt gate that byte-verifies quotes against the full log, requires exit-status agreement and failure
evidence inside quote content, and fails open to head/tail. Today's spill summary reads only the last 4,000
characters and is accepted unverified. For compaction (CF-PB-1): a plan-boundary trigger priced by
break-even. On llama.cpp the price of rewriting history is re-prefill of every later token, so SoL-Pi's
12.5 cache ratio does not port. Our `len(state.context) > 12000` OR-trigger already dominates the 0.75
ratio, and step progress must be passed into the summary request, the very defect SoL-Pi's own open issue
#42 describes. Its mechanisms are not production-hardened: the relevant fixes sit in unmerged PRs, and its
receipt shows quotes exist, not that nothing was omitted. Never enable its hosted reducer route.

#### Source References (2026-09-14 code-context and compression)

- [`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — the standing no-LLM-summary rule, TOC-SP-1/2/3, TOC-RD-1, anchor corrections and the absent P4e sink.
- [`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) — CF-PB-1, CF-RX-1, the CF-3c re-fetch co-metric and the in-place corrections.
- [`delegation-context-preassembly.md`](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — the DCP-2 band correction, DCP-7 priors and DCP-11 packer rendering.
- [`progress/2026-09/2026-09-14-research-intake.md`](../progress/2026-09/2026-09-14-research-intake.md) — defect-fix commits and merged-tree test totals.
- intake-1357#01 and intake-1357#03 — skeleton-vs-placeholder null and the 4/45 vs 27/45 behavioural probe.
- intake-1365#01 and intake-1365#02 — segment keep/drop absolute gain and token-level compression results.
- intake-1359#00 and intake-1359#02 — re-fetch surge with flat completion; extractive digest vs sliding deletion.
- intake-1350#02, intake-1350#03 and intake-1350#04 — ObservationPack, the evidence-preserving reducer and the break-even compaction trigger.

### Compiled Update — 2026-08-13: prefix-stable rendering landed default-off; its current A/B is not faithful

**Confidence: verified for implementation and static audit; no live cache/semantic verdict.**

The REPL prompt audit verified a cache-hostile ordering and landed two safe implementation pieces: v9 cache telemetry now reads `timings.cache_n` and `/slots` prompt-token fields, and `ORCHESTRATOR_PREFIX_STABLE_ORDER` offers a legacy-byte-preserving, default-off reorder. The focused orchestrator slice passed 353 tests. This is implementation evidence only; enabled task behavior is deliberately unratified.

The current A/B script does not replay the live frontdoor. It uses the default structured builder instead of the live minimal builder, hard-codes state, feeds generated model content instead of executed REPL output, repeats corpus after turn one, omits gathered/workspace/session/budget riders, shares one pinned slot across ordered arms, and catches failures while exiting successfully. Those defects bias cache reuse and sever the semantic link to real turns.

Repair must therefore precede compute: use live builder/state/execution semantics, first-turn-only corpus and all dynamic suffixes, independently reset each arm, map v9 `is_processing`, and fail closed on missing metrics or arm errors. Then report cached/processed tokens and prefill latency together with turns/task, tokens/task, and accuracy. The default stays off unless both cache benefit and neutral-or-better behavior pass.

#### Source References (2026-08-13 prefix audit)

- [`repl-turn-efficiency.md`](../handoffs/active/harness-program.md#track-repl-turn-efficiency) — implementation checkpoints, harness defects, and live semantic gate.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — independent primary-source audit and test rerun.
- [`benchmark-methodology.md`](benchmark-methodology.md) — production-faithful, mutable-state-isolated A/B rule.

### Compiled Update — 2026-08-12: spill pointers are followable today, and the hazard is a flag away

**Confidence: verified** — read from the committed REPL module chain and the feature registry.

> **Corrected 2026-09-14:** the implementation finding stands (the live `peek` is file-capable), but the pointer the spill footer actually *emitted* passed its arguments in the wrong order and never read the file until `1e2a6315` (TOC-SP-1). See the 2026-09-14 section above.

The verbatim-trajectory-log program was gated on an audit question: *which `peek`/`grep` implementation is actually live?* Two exist — a **file-capable** pair that accepts a `file_path`, and a **context-only** pair that does not. If the context-only pair were live, every `peek(…, file_path=…)` pointer emitted by the truncation-spill path would be **unfollowable**, and the spill machinery would be writing pointers into nothing.

**Answered: the file-capable implementation is live.** The standard REPL environment composes the file-tools mixin over the file-exploration mixin and binds `peek` into the model namespace directly. **Spill pointers are followable today.** The context-only variant sits behind a **doubly dormant** path: its feature flag defaults false *and* the sandboxing library it requires is not installed on this host, so the import-guarded path falls back regardless.

> **Latent hazard, worth one line in whatever builds on this**: installing that library and flipping the flag **silently swaps in a `peek` with no `file_path` parameter**, and every spill pointer already written becomes unfollowable. The build should either port `file_path` into the restricted variant or make the restricted environment **refuse loudly at construction** while spill pointers exist. A capability regression behind a feature flag is invisible until someone follows a pointer.

**What the audit did not close, and why.** The verbatim-log build still needs one design input first: **the artifact's event schema is owned by the A/B that will consume it** — what must the grep-latency curve grep for, code/output/error only, or prompt plus per-event token counts? The hook point is already known (the untruncated output/error/code are in hand before the compression block; the spill path is *not* the seam, since it fires only on truncation). **Wrong schema means re-running the A/B**, so the requirements come before the code. The related telemetry primitive — total tokens per episode, not peak — landed earlier and stands.

#### Source References (2026-08-12)

- [`handoffs/active/context-and-token-economy.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — the resolved audit half, the latent flag hazard, and the named schema prerequisite
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the module-chain verification
- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — the surrounding audit lane and its dead-code taxonomy (see [Autonomous Research](autonomous-research.md))

### Compiled Update — 2026-08-25: the OCC-2 provider image-billing claims are verified against primary sources — and the staleness caveat is now demonstrated, not hypothetical

**Confidence: verified as verification results** — each claim was checked against the provider's
own current documentation on 2026-08-25 (Google Cloud docs mirror because ai.google.dev is
unreachable from this host; OpenAI platform vision docs; Anthropic vision docs; Kimi API docs). The
billing facts themselves remain `external` and dated — this is a point-in-time verification of a
moving target.

The per-provider billing asymmetry compiled 2026-08-18 above was audited claim-by-claim (RTG-53 /
OCC-2, documentation-only):

| Provider claim | Status |
|---|---|
| Gemini 3.x fixed per-image budget at any pixel size | **VERIFIED** — bills by `media_resolution` level only (ULTRA_HIGH 2240 / HIGH 1120 / MEDIUM 560 / LOW 280 / default 1120 tokens), independent of pixel dims; pre-Gemini-3 is Pan-and-Scan 258 tokens/image. Page marked Preview/Pre-GA, updated 2026-08-24. |
| OpenAI patch billing area-proportional | **VERIFIED** — 32×32 px patches, tokens = patch count × model multiplier, per-model patch budgets (1,536 / 2,500 / 10,000) cap cost by downscaling; gpt-5.6 `original`/default is raw patch count, no cap. |
| Anthropic high-res larger frames under a visual-token cap | **VERIFIED with material drift** — current docs: ⌈w/28⌉×⌈h/28⌉ visual tokens, area-proportional under hard caps (high-res tier 2576px/4784 tokens; standard 1568px/1568). The old 768px-tile @1600-token formulation is **gone** from current docs — the staleness caveat is now demonstrated. |
| Kimi downscales past 1792px | **PARTIAL** — billing shape verified (dynamic, resolution-proportional); the exact 1792px figure is not in current Kimi API docs and is likely from the open-source Kimi-VL model card, not an API billing source. |

No claim was contradicted. The one material drift (Anthropic's tile model replacement) is exactly
the failure mode the 2026-08-18 section warned about ("pinned to provider pricing, so it can go
stale silently"). The consumer surface for any future routing use is
[`decision-aware-routing.md`](../handoffs/active/routing-program.md) DAR-4b (the `ω_cost`
preference vector + cost-scaling τ at the retriever selection score) — not a GPU-residency cost
lever.

#### Source References (2026-08-25 OCC-2)

- [`progress/2026-08/2026-08-25-mainA-rtg53.md`](../progress/2026-08/2026-08-25-mainA-rtg53.md) —
  the four-claim verification table with primary-source citations, the Anthropic drift finding, and
  the DAR-4b consumer pointer.
- [`optical-context-compression.md`](../handoffs/completed/optical-context-compression.md) — the OCC-2
  owning handoff section this record was drafted for (text prepared; main thread applies).
- [`decision-aware-routing.md`](../handoffs/active/routing-program.md) — DAR-4b, the live
  cost-aware-routing surface the billing facts feed.

### Compiled Update — 2026-08-25: edit-format rules, the trajectory-artifact shape, and the query_memory↔spill-pointer key mismatch

**Confidence: verified** for the first-party code/audit facts (hashline source reads, the
`_spill_if_truncated` location and key shape, the shipped tests); **external** for the aider/Cursor
benchmark figures, which are carried with their scope limits and decision-relevant magnitudes.

#### BEP-6 — the hashline granularity gap is overturned, and two leniency details are worth keeping

The Stage-1 premise that hashline is line-granularity optimistic concurrency (vs our
file-granularity `current_shas`) is **overturned** (2026-08-18): current hashline validates **one
4-hex xxHash32 of the whole normalized file** (`packages/hashline/src/format.ts:112-121`) and
addresses lines by plain number; per-line hashes were removed in May 2026
(`30793c165`/`7c6457652`). That is the same property `current_shas` already gives us. Two leniency
details to remember if the path is ever revisited: the hash normalizes away trailing whitespace (a
stale file differing only in trailing whitespace is **accepted**), and a 16-bit tag misses a stale
edit ~1 in 65,536. **No change to our apply path is proposed.**

#### BEP-7 — if an edit-format change is ever proposed, two external rules bind it

(a) **Pairing rule** (intake-1154, aider): a format change without a matching *tolerant applier* is
a different intervention — disabling flexible patching produced a **9× increase in editing errors**
on aider's own benchmark. (b) **Line-number tension** (intake-1153, Cursor): line-number emission
is named as a tokenizer-level failure mode — a digit run tokenized as one token forces a
single-forward-pass commit — which is why Cursor adopted search/replace blocks. The decision-relevant
magnitude: against `str_replace`, hashline's measured mean is **+2.97 pp** (14/19 models, sign
p=0.064) — inside the benchmark's own 3.75 pp median test-retest spread — while the +19.4 pp
headline is against `apply_patch`, a baseline the source itself calls broken. Resolve by
measurement, not authority.

#### The query_memory↔spill-pointer mapping has a key-shape mismatch to resolve before implementing

The 2026-07-29 compile above recorded that ACM's archive-query API "maps directly onto the existing
`_spill_if_truncated()` pointer machinery". The 2026-07-29 auditor scoping finds **one mismatch
that blocks the thin-read framing**: the existing spill has **no integer key and no index — the
filesystem path IS the key** (a triple `(task_id, label, turn)` encoded as
`/mnt/raid0/llm/tmp/{safe_task_id}_{label}_t{turn}.txt`, model-facing pointer
`[... N chars truncated; full {label}: peek(99999, file_path="…")]`), while ACM's model — and the
row's wording — is "verbatim JSON archived by **integer key**". Three options were scoped: (a) a
per-task manifest mapping `int → spill path` written at spill time (recommended: smallest change,
keeps the path as truth, invalidates no pointer already emitted); (b) renaming spills to a
monotonic integer per task (breaks existing pointers in transcripts); or (c) `query_memory(task_id,
label, turn)` — no integer key at all, matching what exists. Left unimplemented deliberately: this
is a new agent-facing read API, not a fix, and it wants that decision made first. Reference
correction that travels with it: `_spill_if_truncated` lives at `src/graph/file_artifacts.py:47-73`;
`helpers.py` only re-exports it (`:39-42`) and calls it (`:727`, `:730`) — `helpers.py:320-355` is
unrelated `<<<TOOL_OUTPUT>>>` block-matching code.

#### The trajectory-log schema question has two external reference shapes

The event-schema design input named on this page (2026-08-12/13: the verbatim trajectory log's
schema is owned by the consuming A/B) has two concrete references worth lifting before authoring:

- **markdownfs `/runs/<run-id>/` bundle** (intake-520, Pattern A): `prompt.md` / `command.md` /
  `stdout.md` / `stderr.md` / `result.md` / `metadata.md` (agent_id, start/end, exit code,
  workspace, source commit) / `artifacts/` — human-reviewable, diff-able, grep-able and committable
  as one tree, explicitly contrasted with JSONL journals that are machine-friendly but
  human-illegible at scale. It is a schema choice, usable under git without adopting anything.
- **pi-agent-core two-stage pipeline** (intake-473, already compiled 2026-04-28) plus its
  **`afterToolCall` hook** (new to this page): field-replace semantics (`content` — what the LLM
  sees — replaced without touching `details` — what the UI sees — or vice versa, no deep merge) and
  **throw-isolation** (a throw inside one `afterToolCall` becomes an error result for that tool
  call only; the batch continues — CHANGELOG #3084 was a deliberate fix of the abort-whole-batch
  bug). That is the named composition surface where output compression, redaction, audit metadata
  and compaction stack without knowing about each other — the concrete hook shape for the "the Orch
  owns tool-output compaction" contract on this page.

#### Source References (2026-08-25 edit-format + memory-surface)

- [`batched-edit-parallel-apply.md`](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) — BEP-6
  (hashline granularity overturn, the two leniency details) and BEP-7 (aider pairing rule, Cursor
  line-number tension, the +2.97 pp / 3.75 pp magnitudes).
- [`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — the 2026-07-29
  auditor scoping of the query_memory key mismatch with options (a)/(b)/(c), the
  `_spill_if_truncated` reference correction, and the 2026-04-26 intake-473 note carrying
  `afterToolCall` field-replace/throw-isolation.
- [`research/deep-dives/markdownfs-rust-mcp-vfs.md`](../research/deep-dives/markdownfs-rust-mcp-vfs.md)
  — the `/runs/<run-id>/` markdown artifact schema (Pattern A) and the FS-truth + derived-vector-index
  corroboration (Pattern B) of the KB-RAG shape.
- [`research/deep-dives/pi-agent-core-stateful-ts-runtime.md`](../research/deep-dives/pi-agent-core-stateful-ts-runtime.md)
  — `afterToolCall` semantics and throw-isolation (agent-loop.ts:617-642, :503-515), steering vs
  follow-up naming, and the `one-at-a-time`/`all` queue modes.
- [`research/deep-dives/veniceai-skills-cross-runtime-authoring.md`](../research/deep-dives/veniceai-skills-cross-runtime-authoring.md)
  — the OpenAPI→SKILL.md drift-detector pattern generalizing to the `x_*` override API → hermes
  skills, applicable if tool-semantics skills (peek/grep combined ops, compressed output) are ever
  authored.

### Compiled Update — 2026-08-25: memory-operation envelopes and a serving-evidence retention hole

**Confidence: verified** for the landed code and the audit facts; **external** for the third-party
evaluation figures.

#### UTM-V1..V6 — verifiable memory operations are scoped behind an append-only envelope, shadow-first

The 2026-08-07 intake cluster (intake-1008#record/1015/1017/1018/1022/1023) scopes the next memory-store
layer: typed `ADD|UPDATE|DELETE|RETRIEVE|FILTER|SELECT_EPISODE|SUMMARIZE|NOOP` proposals over the
existing raw-event authority, every operation carrying operation/session/actor ids, immutable
source-event references, before/after value hashes, version and supersession links, an
applicability boundary, proposer/verifier versions and a
`proposed|validated|committed|rejected|rolled_back` state — with `UPDATE` creating a new version,
soft `DELETE` a tombstone that preserves history, and physical privacy erasure a separate explicit
state never claimed from a tombstone (UTM-V1). The write side is a **local scoped proposer, not an
authoritative writer**, recording actor versus subject so one model's inference cannot silently
become another actor's fact, run in shadow on recorded traces first (UTM-V2). UTM-V6 folds it into
a full evaluation matrix with a **mandatory no-memory control arm** — the direct consequence of the
128K finding compiled 2026-07-29 (six of fifteen published memory methods score below no-memory).
None of this is wired to runtime; it is scoped design plus the landing order.

#### Serving evidence: a nine-day retention hole made a correctness question unanswerable — the covered window was clean

The llama-server log-retention audit (2026-08-21, intake-1279#record) is the observation-window discipline
applied to long-context serving: a correctness question about production (upstream #27442,
disclosed 2026-08-20) **could not be answered from retained evidence** — no llama-server or
orchestrator log on disk is newer than 2026-08-11. Where the frontdoor log *does* cover, it is
clean: 11,670 timing lines, zero instances of the failure signature, six healthy requests at ≥16K
including one at **64,019 prompt tokens** — a genuine negative, but only for its window. The
`empty_generation` detector is **active** at its 30 s default and its channel is retained; because
the failure occurs on a cold full prefill (minutes of CPU at 17K+ tokens), the threshold is
comfortably exceeded — so the detector's silence is meaningful and the gap is retention, not
instrumentation. The fix (retention for `epyc-orchestrator/logs/llama-server-*.log`) is filed on
the instrument-repair handoff.

#### Source References (2026-08-25 memory + evidence)

- [`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — the
  UTM-V1..V6 scoping (2026-08-07) with the append-only envelope, actor-vs-subject proposer, and the
  no-memory control arm in the UTM-V6 matrix.
- [`evidence-plane-instrument-repair.md`](../handoffs/active/autopilot-program.md#track-evidence-plane-instrument-repair) —
  the 2026-08-21 intake-1279#record log-retention finding, the covered-window negative, and the
  `empty_generation` detector's active status.
- [`intake-1279#record`](../research/intake_index.yaml) — the retention-gap record with the
  detector-mechanism analysis.

### Compiled Update — 2026-07-29: the masking anchor, verbatim-log-plus-grep, and total-token accounting

**Confidence**: verified for the first-party code-surface audit (which store
truncates, which does not, and which `peek`/`grep` variant is live);
**observation-grade** for all external compaction figures — every arm in both
source papers is a closed frontier model, so the transfer question is entirely
ours.

#### An observation-masking arm is the mandatory anchor, and neither source ran one

Neither of the two agentic-compaction papers driving this batch ran a masking or
truncation baseline — verified in both papers **and in one of their released
codebases**. Without that anchor **no learned-compression result is
interpretable**, including any we produce, and our own prior intake already holds
that masking carries most of the benefit. This is now a hard precondition on the
CF-3c arm set rather than a nice-to-have.
[`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) §CF-3c

#### Agent-initiated compaction is four pieces, not a tool schema

Scoping the agent-triggered arm as "add two tools" understates it. It requires:
(1) `manage_context` / `query_memory` JSON schemas; (2) a memory-tools system
prompt; (3) an in-band **`[CURRENT CONTEXT TOKEN: N]` meter injected into the last
tool message each turn**; and (4) a summarizer/querier call path. **Without the
meter the agent cannot self-trigger at all** — the trigger signal has to be in
the context, not in the runtime. A further unreported ablation exists in the
released code (disabling the archive query) that would isolate the value of the
lossless archive from the compression policy; the authors implemented it and
omitted the result.
[`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) §CF-3c

#### Instrument TOTAL tokens per episode, not peak

The reported compaction win is a **peak** figure, while the same system raises
tool calls **1.6–2.4×** and adds a summarizer call per compression plus a
full-archive-ingesting querier call per retrieval. On a **prefill-bound CPU
host**, flatter peaks at twice the calls may be a net throughput **loss**. Any
compression A/B here reports total tokens per episode and wall-clock.
[`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) §2026-07-29

#### The compaction-default question: verbatim append-only log + grep vs summarize-and-compact

Both sources argue for a verbatim, append-only trajectory log read back with
`grep`/Python in place of threshold-triggered summarize-and-compact. The
first-party A/B must run on our own models, must report **wall-clock** (neither
paper reports latency), and must include a **log-growth / grep-latency curve** —
the axis both papers assert ("tractable for logs over 100k+ lines") and neither
measures. The scoring axis is deterministic-replay eligible.

**The gap is not verbatim storage.** Audited: the episodic memory store is
*already* untruncated and recently hardened (`memories` table; `action` /
`context` / `outcome` as plain `TEXT`; no truncation at the write chokepoint).
What truncates is the REPL processing journal (`output_preview[:200]`,
`error_message[:300]`, `tool_calls[:5]`). What is **missing** is any single
chronological artifact spanning a whole trajectory that a `grep` can walk. A
second half of the same audit matters for the read side: one `peek`/`grep`
implementation is **file-capable** while another is **context-only** (no
`file_path`), so if the latter sits on a live path the spill pointer we already
emit is **unfollowable there**. The archive-query API itself needs **no embedding
model, no vector index and no chunking** — verbatim JSON archived by integer key,
read back by one recall call — which maps directly onto the existing
`_spill_if_truncated()` pointer machinery.
[`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) §2026-07-29

#### Long-context memory injection competes with the conversation

A distinct failure mode, filed here because it changes compaction policy rather
than store design: at a **128K** budget, six of fifteen memory methods score
**below** a no-memory baseline, and the mechanism is **context-budget
competition**, not store growth. The compaction-side consequence is that
retrieval injection must be **budget-conditional** — inject nothing once the
untruncated history fits the window — and capped as a fraction of remaining
budget rather than a fixed k. Detail in
[Memory-Augmented Systems](memory-augmented.md).
[`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) §UTM-M6–M8;
[`engram-conditional-memory.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) §budget-conditional rider

#### Two hygiene rules this batch forced

- **A non-termination counter is mandatory in any compaction arm.** One source
  reports none; the other structurally cannot — budget exhaustion silently
  returns the highest-confidence answer instead of an NA, so failures are scored
  as answers.
- **Cite compaction sources by arXiv ID, never by title.** A *different* paper
  from the same week carries a near-identical title to one of the two anchors,
  and anyone re-fetching by title lands on the wrong one.

[`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) §CF-3c, §Dedup hazard

#### Source References

- [`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) — mandatory masking anchor; the four pieces of agent-initiated compaction; the unreported archive-query ablation; non-termination counter; ARC-AGI-3 provenance downgrade; the title-collision dedup hazard
- [`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — verbatim-log vs summarize-and-compact A/B design; total-vs-peak token instrumentation; the truncation audit (episodic store vs REPL journal) and the file-capable vs context-only `peek`/`grep` split
- [`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — 128K context-budget competition and its budget-conditional injection consequences
- [`engram-conditional-memory.md`](../handoffs/completed/model-architecture-readiness-completed-20261107.md#track-engram-conditional-memory) — k as a fraction of remaining window budget rather than a fixed integer

### Compiled Update — 2026-08-18: optical compaction is shipping, and more context is not monotonically better

**Optical (bitmap-frame) compaction exists as a working implementation, not just a paper idea.**
`@oh-my-pi/snapcompact` serializes discarded conversation history and **rasterizes it into dense PNG
frames of pixel-font glyphs** that vision-capable models read back directly as image blocks. The entire
pass is **local, deterministic, and inference-free** — no LLM call, no API key, no latency beyond
rendering. That is the interesting property: every compaction approach we run is LLM-mediated, so it
costs a model call, adds latency, and is nondeterministic.

**It exploits a real billing asymmetry.** Frame geometry is chosen *per provider* against actual image
pricing: Gemini bills a **fixed per-image budget at any pixel size**, so larger frames are free
characters; OpenAI's patch billing is area-proportional, so larger frames cannot help; Anthropic's
high-res lines get larger frames under a visual-token cap. This asymmetry is worth knowing for
cost-aware routing whether or not anyone renders a frame — and it is pinned to provider pricing, so it
can go stale silently.

**The claim ships without its evidence.** The upstream docs state the frame-shape table came from
200k-token evals "where bitmap frames preserved QA recall at lower billed-token cost than raw text".
The package contains ~70 experiment scripts (SQuAD harness, 22 numbered experiments, logit-lens and
occlusion probes) and **zero committed results**. Every published shape targets a hosted frontier vision
reader. So the technique is a candidate, not a finding — and the costs are real: rasterized history
cannot be grepped, diffed or partially quoted, and OCR-through-the-model failure is silent and
content-dependent rather than loud.

**Independently: more context can make a model worse.** EDIT-Bench varied context level across seven
models (code only / +highlighted code / +highlight +cursor position). Highlighting helped 5 of 7 and
**hurt 2** (o3-mini −3.70 pp, qwen3-coder −2.59 pp); adding cursor position on top cost glm-4.6
**−8.15 pp**. The abstract's "up to 11%" is that one model's within-model range, not a typical effect —
typical is 2–4 pp. **A relevant-looking context field can be per-model negative**, which is a caution
for any budget-driven context assembly that assumes relevance implies benefit.

#### Source References

- `research/intake_index.yaml` intake-1159 (`@oh-my-pi/snapcompact`) — mechanism, per-provider billing table, and the missing eval results
- `research/intake_index.yaml` intake-1152 (EDIT-Bench, arXiv:2511.04486) — the context-ablation table quoted above
- `research/intake_index.yaml` intake-1148#record (oh-my-pi) — the parent harness whose compaction pipeline this serves
- [Optical context compression](../handoffs/completed/optical-context-compression.md) — OCC-1, the decisive measurement on a reader we serve
- [`progress/2026-08/2026-08-18-research-intake.md`](../progress/2026-08/2026-08-18-research-intake.md) — session record

### Compiled Update — 2026-09-25: Direct Context Variables Satisfy the Retest Trigger

The failed file-backed context experiment established that moving bytes out of the initial prompt is not
enough when a model reads them back into an append-only conversation. The orchestrator implementation now
changes that precondition: the context bundle lives in a REPL variable, pulls are counted and capped, and
only bounded previews reach the root prompt. On the DS41 control prompt, first-turn context fell from
30,106 to 7,810 tokens, and a sentinel proved that pulled material did not leak into subsequent prompts.

This satisfies the recorded trigger for a new comparison, but it does not establish superiority. The next
OAB-4 arm must compare end-to-end wall time, decoded tokens, steps, tool calls, compactions, schema validity,
and scout cost against the plain seat under the same server generation and KV mode.

#### Source References

- [Orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-7 implementation and measurement.
- [DeepSeek V4.1 Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41 comparison boundary.
- [Agent-loop design guide](../docs/guides/agent-workflows/agent-loop-design.md) — context and campaign lifecycle guidance.
- [Main AutoKernel seat progress](../progress/2026-09/2026-09-25-main-ak-seat.md) — same-day chronology.

**Confidence:** verified for prompt-size and non-leakage checks; end-to-end benefit remains prospective.

### Compiled Update — 2026-10-20: source-linked diagnostics in delegated context stay a trigger, not a build

**Confidence: verified** for the recorded trigger; no new DCP measurement was taken.

DCP remains default-off after its unfavorable first live J7 A/B, and DCP-4 seed bundles are still built from code search and file reads only. The handoff now records an owned trigger (no checkbox): when a quality-scored DCP-6 run produces a non-hold decision and its failure analysis attributes at least one miss to an absent repo-resident diagnostic (a script, query or wiki page), add one held-out task class for that case to DCP-6. Until then the injection is not built just to measure it. A companion note says a coding-agent memory benchmark whose dataset looked empty at the 2026-10-07 dive now has scripts and a public dataset per a plan-time (not dive-verified) check; dive the released harness before adopting it, since the paper's matched memory-on/off design is already DCP-6's.

#### Source References (2026-10-20 context delta)

- [Delegation context pre-assembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — the diagnostics trigger and the benchmark note.
- [Harness improvement loop](../handoffs/active/harness-program.md#track-harness-improvement-loop) — HIL-7 matched-budget gate that applies to any context-feature loop.
- [Multimodal pipeline](../handoffs/active/speech-and-multimodal.md#track-multimodal-pipeline) — a parallel owned-trigger pattern for embedder screens.

### Compiled Update — 2026-10-21 (sweep 3): compression A/B requirements and the error-output rule

- Every elision, masking or LLM-compression arm must report (A/B-COST) compressor wall time per episode, extra model turns, the SUM of input tokens over all turns, prefix-cache reuse and invalidation counts, and summary placement; (A/B-TRIG) the trigger fraction against the named window denominator at two or more fractions (0.25 and 0.5) so context rot is separable from overflow avoidance; (A/B-STRAT) accuracy per arm per evidence-span stratum and per `terminal_state`. HIL item 8 adds overflow failures reported separately, a no-management control at every window, a fixed/broken transition table, and a wording-only control. ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), TOC-SP-7; [HIL design](../docs/design/harness-improvement-loop-design-20261006.md) item 8, 2026-10-20)
- The UFH-07 trajectory artifact gains `terminal_state` in {finished, context-exhausted, turn-exhausted, killed} (turn exhaustion is today only the string `[Max turns (N) reached]`), prompt tokens and served `n_ctx` per turn, spill-ledger fields, an evidence-span covariate, and a request id joining the inference tap (TOC-SP-6). ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))
- Design-only arms CF-AB-1 (A3 staged elision-then-summarize, A4 age-tiered half-life elision, A5 hard mask) are not to be run until TOC-SP-5 shows binding windows at a role (peak prompt above 0.60 for more than 10 percent of trajectories). TOC-SP-8 (not yet implemented, default-off): error-bearing output keeps head+tail and is never worker-summarised or aged out; today `_spill_output` is purely length-triggered. ([context-folding-progressive](../handoffs/active/context-and-token-economy.md); [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))
- Regime caveat: component and context-policy value depends on served model and budget (K2); the Phase 3d "drop observations before LLM summarisation" bias carries a 2026-10-20 regime caveat and the script-ownership boundary (`compress_tool_output.py` has no model dependency). ([tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))

Sources: [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression); [context-folding-progressive](../handoffs/active/context-and-token-economy.md); [harness design](../docs/design/harness-improvement-loop-design-20261006.md); [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly).

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for the source change and plan contents; the retrieval-vs-summary question is a plan only, with zero inference run.

- **Dropping the summary is the only new idea in the Mainplane intake, and its evidence is n=1.** MemGPT, Cursor, Claude Code and OpenClaw already keep the full transcript searchable beside a summary, and our REPL already emits read_file/peek pointers. The approved plan (TOC-MP-1..4) does not adopt pointer-only; it tests it. ([source](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))
- **The first step is a zero-inference pointer-readability proof.** Session-log, compaction and spill pointers all point under `tmp_dir`, but `_validate_file_path` admits only the task root or request-scoped read roots, so a pointer can be dead in task-root or request-scope modes. TOC-MP-1 emits each pointer kind in all three modes and fixes any denial; this is a possible latent defect, unconfirmed until the test runs. ([source](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))
- **The planned A/B has five arms and stricter reliability rules.** Arms are summary-only, summary plus pointer (today's production shape), pointer-only, no-summary pruning with placeholder pointers, and full history; requirements include pass^k with a per-task estimator, post-boundary blocked actions, retrieval misses and probes stratified by literal recoverability. TOC-MP-4's rule is fixed in advance: pointer-only exact recall of a 24-character needle at least matching summary-plus-pointer keeps it in the full A/B, otherwise M-MP2 fires. ([source](../handoffs/active/context-and-token-economy.md#track-tool-output-compression))
- **`CompactionQualityMonitor` now survives checkpointing.** Orchestrator `30aa952e` serializes it through the LangGraph state projection and the existing `AsyncSqliteSaver` writer, restoring into a fresh TaskState (153 tests). Feature flags remain off; no live telemetry or measured effect. ([source](../handoffs/active/context-and-token-economy.md))

Sources: [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) · [context-folding-progressive](../handoffs/active/context-and-token-economy.md) · [2026-10-31 progress](../progress/2026-10/2026-10-31.md)


### Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- The new CF-AKV-0 is a proposed zero-inference trace screen; the KV-drop probe is conditional on the specified 40% resident-old-tool-results and 20% above-48k thresholds. No outcome is reported. [Source](../handoffs/active/context-and-token-economy.md)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- Compaction quality dimensions: "uncertain-incorrect rate" was declined (production has no correctness label); give-up and no-answer/max-turns rates join compaction state via existing anomaly detectors (APP `df5645e9`, 109 tests). A bounded audit could not establish resident old-tool token shares or per-decode occupancy, so the >=40%/>=20% trigger stays unknown and no KV-drop probe fired. [context-folding](../handoffs/active/context-and-token-economy.md)
- TOTAL-tokens-per-episode is instrumented through a request-local usage ledger spanning REPL creation through FINAL repair, with cache replay separate (APP `44fa7f7d`, ROOT `a50cb6e8`; 24 + 54 controls). No A/B or performance claim. [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [progress](../progress/2026-11/2026-11-01-total-episode-tokens.md)
- DCP-8 (paired descriptive/lazy instruction axis, intake-1157#record) is done as a conformance instrument; DCP-11 (Packer stops downgrading edit-site files with ColGREP hits) is implemented (hosted run 41282077353, 299 passed); its policy effect is still a proposed DCP-6 arm. [DCP](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly)
- Voice stack: CS-16 (spoken form/display payload) implemented, APP `ee58e839`; Nemotron 3.5 Q8 STT English WER auto/forced (%): R0 14.410/13.234, R3 12.749/12.276, R6 12.033/11.875, R13 12.482/11.451 over 1,437 utterances per setting (selection-only, no paired baseline). [conversation-stack](../handoffs/active/speech-and-multimodal.md), [progress](../progress/2026-11/2026-11-01-nemotron-tc-validation.md)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- Tool-surface size (intake-2565#record; [w1_agent](../research/deep-dives/ws58-20261031/dives/w1_agent.yaml)): vendor guidance says tool choice degrades past 30-50 definitions. Locally the REPL exposes ~55 globals plus 55 deferred registry tools, and only 4/81 enforced and 26/685 non-enforced frontdoor REPL rows called any tool in a turn-1 replay. Proposed AGENT-2: a reduced-surface arm, promoted only if a role advertises >50 tools and tool-call rate rises with pass rate not lower.
- Local constraints for any KV-fusion path (AGENT-6): state serializes per layer in cache dtype (so f16, not q8_0), V layout depends on v_trans/flash-attn, and hybrids write only attention-layer cache. Resin's slab pool restores attention, SWA and recurrent state at one aligned boundary (AGENT-10 compares llama.cpp `seq_cp`).
- Looped models: PLT shares first-loop KV across loops while the Ouro port keeps one KV entry per loop and layer, so KV grows R times (intake-2571#record, intake-2585#record; [w1_loop](../research/deep-dives/ws58-20261031/dives/w1_loop.yaml)).

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 8 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2150#record (ACON): A procedure for tuning an LLM compaction prompt from paired success/fail trajectories, validated only on hosted gpt-4.1-class agents with peak-token proxies. Usable for the tuning loop and contrastive-pair measurement. Verdict adopt_patterns, integrated; linked to tool-output-compression.
- intake-2151#record (VISTA latent context managers): Exposing per-block size, age and status to the agent with byte-exact file recovery beat fixed masking and clearing on a 1M-token tool benchmark (50.7 vs 28.0/26.7). It refines rather than contradicts an earlier intake finding. Verdict adopt_patterns, integrated.
- intake-2152#record (LCM): A vendor design paper whose only evidence is OOLONG aggregation, where the gain over Claude Code comes from out-of-context map operators. It does not test agent recovery of compacted content. Verdict adopt_patterns, integrated; linked to delegation-context-preassembly.
- intake-2153#record (Yuj harness repository): Gives exact reusable constants for age-tiered tool-result elision and public per-task outcomes reproducing the paper arithmetic, but the data is the author own. At HEAD the stall detector is only an equal-observation check. Verdict adopt_patterns, integrated; linked to context-folding-progressive.
- intake-2157#record (Masking Stale Observations): Observation masking is a regime-dependent, turn-increasing, token-saving intervention: large gain for mid-accuracy models with good evidence, near zero or negative for strong models, with extra turns paid in every regime. Verdict adopt_patterns, integrated; linked to context-folding-progressive.
- intake-2158#record (Active Context Compression (Focus)): A small N=5 feasibility demonstration of agent-initiated checkpoint-and-prune; its own text shows the cadence had to be externally mandated. Value is as a named baseline. Verdict worth_investigating, integrated; linked to tool-output-compression.
- intake-2172#record (AgentSwing): Citable for the eta/rho failure decomposition and the finding that routing without lookahead is no better than a good static strategy. BrowseComp numbers are not evidence for any EPYC role. Verdict adopt_patterns, integrated; linked to tool-output-compression.
- intake-2189#record (AgentLongBench): A fixed-bucket static long-transcript QA suite (32K to 4M) with a useful difficulty notion (ACL); it does not generate lengths on demand and does not run a policy inside the agent loop. Verdict adopt_patterns, integrated; linked to tool-output-compression.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 19 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2063–2115 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2063-2115.md)

- intake-2096#record (llama.cpp checkpoints across slot save PR): supersedes the earlier recorded status: PR #26004 is now merged (2026-10-08), where the earlier dive read it as open. Verdict worth_investigating; linked to autokernel-champion-aggregate.md.
- intake-2098#record (llama.cpp chat split-by-role PR): closed unmerged; its role-span idea is superseded by merged template-autoparser message-span work from PR #22929. Verdict superseded.

#### Run 2026-10-21, IDs 2214–2340 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2214-2340.md)

- intake-2241#record (Y-Combinator for LLMs (lambda-calculus)): A design contrast, not evidence of gains for this stack: fixed-plan chunk-map-reduce is a legitimate cheap arm against open-ended REPL for long-input aggregation. Worth-investigating; linked to repl-turn-efficiency.md.
- intake-2258#record (Chain of Agents): Cite for the sequential-chain mechanism and the authors' ablations with their scope (2024 API models, temperature 0, single runs); 'sequential beats parallel' is not a general result. Worth-investigating; linked to delegation-context-preassembly.
- intake-2273#record (LLMxMapReduce): Cite for the typed per-chunk record and recursive collapse as design candidates and the direction of the schema ablation, scope-limited (Llama3-70B, InfiniteBench, single run). Worth-investigating; linked to delegation-context-preassembly.
- intake-2276#record (Manus context engineering): Reports KV-cache hit rate as the key production-agent metric (~100:1 input:output, vendor-reported without method) and prescribes a stable prompt prefix. Dispositioned knowledge, integrated; linked to repl-turn-efficiency.md.
- intake-2282#record (PRISM): Two design rules are usable: emit diffs to a typed state, and keep the state append-only so the prefix cache holds; its retrieval-task quality claims are not. Worth-investigating; linked to delegation-context-preassembly.
- intake-2284#record (SRLM uncertainty-guided RLM): A best-of-K selector over REPL programs bought with K-fold parallel compute; the 22 is points not percent and equal wall-clock, not equal tokens, so not a free improvement. Worth-investigating; linked to repl-turn-efficiency.md.
- intake-2306#record (Are Long-LLMs A Necessity?): Cite the action-space idea (retrieve or scan, append or merge, null to skip) and the token-cost caveat (112% on summarization); 'long-LLMs are not necessary' is not established. Worth-investigating; linked to delegation-context-preassembly.
- intake-2308#record (LongAgent): Cite only the mechanism: answer clustering then pairwise chunk-sharing is a cheap deterministic way to adjudicate conflicting chunk readers, and members hallucinate when a chunk lacks the answer. Worth-investigating; linked to delegation-context-preassembly.

#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2409#record (Memory condensation study): useful as a second independent-harness data point that heuristic observation masking is the cheap safe condenser; says nothing about 100+ event horizons. Verdict adopt_patterns; linked to harness-improvement-loop.md.

#### Run 2026-10-30, IDs 2522–2528 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2522-2528.md)

- intake-2522#record (Mainplane "Compaction is a mistake"): Numbers confirmed verbatim but scope narrowed to n=1, hand-off cost only, no accuracy; novelty is LOW since summary-plus-pointer already ships in Claude Code and Cursor and our orchestrator writes old context to REPL files. Adopt-patterns; handoff tool-output-compression.
- intake-2524#record (Cursor dynamic context discovery): Confirmed as the summary-plus-pointer hybrid that Mainplane argues against, published earlier; our orchestrator already implements the same hybrid (summary with a Full log peek pointer). Already integrated; handoff tool-output-compression.
- intake-2525#record (Addressable Recall Compaction paper): Retrieval benefit is real but narrow (synthetic lookup, Qwen3 only, no code released, CC BY-NC-ND); serving-cost claims are a roofline replay on a modeled H200. Usable patterns: content-addressed spill stubs. Handoff tool-output-compression.
- intake-2526#record (Beyond Compaction: Structured Context Eviction): Evidence concerns eviction under a budget, not retrieval; implications for our A/B are logging re-fetch cost per arm and prefix-cache invalidation on CPU prefill. Agent-authored episode annotation declined for small workers. Handoff tool-output-compression.
- intake-2527#record (Towards Reliable Context Compression for Long-Horizon Agents): v2 read: single benchmark (AppWorld, 168 tasks), 2 runs per task, 4,096-token window, no pointer/grep arm. Adoptable: Pass^2/Pass@2 reliability metrics and a post-boundary blocked-action count. Handoff tool-output-compression.
- intake-2528#record (Parallel Context Compaction paper): One claim (monotonic block-size gain) was overturned by the paper's own Fig 4a and the parallel speedup narrowed. Best quantified evidence that summaries are unstable run to run and compaction can dominate wall time on small models. Handoff tool-output-compression.

#### Run 2026-10-30, IDs 2529–2534 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2529-2534.md)

- intake-2534#record (OpenClaw session pruning and compaction): Confirmed as another shipping harness that keeps the full transcript on disk beside a summary; docs are unpinned and may differ from the read commit, and some compaction.md sections were not read. Adopt-patterns; handoff tool-output-compression.

#### Run 2026-10-31, IDs 2535–2544 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2535-2544.md)

- intake-2544#record (SWE-Pruner): Headline token cut narrowed to the Table 1 figure of -23.1%. Worth investigating; history/observation compression sources declined, owned by the tool-output-compression lineage.

### Compiled Update — 2026-11-07 (handoff art, measured)

- **Structured handoff is not measurably better than a free-form summary.** On AndroidWorld-style takeovers the structured arm is +4.4 pp against a summary's +5.0 pp, at 660k vs 602k prompt tokens - structure costs 9.6% more. Adopt the field list for inspectability, not for a measured win.
- **Validation evidence is the highest-value field; changed files is the lowest.** Handoff points carrying "what was run and what it returned" gain +14.7 pp; failure evidence +16.1 to +19.4 pp; the changed-files list +4.0 pp (the successor can `git diff` it for free). CF-AB-1 A6 now carries the measured 7+7 schema and an events-per-solved-task co-metric.
- **Handoffs are a budgeted selection with pointers, not an agent-written summary.** t3code's transfer record is created cheaply and resolved lazily at first dispatch; raw trace buys the largest solved-rate gain but costs 37-256 s of CPU cold prefill per takeover on our measured rates.
- **Filed work**: CTX-HO-1 and CTX-HO-3 in [context-and-token-economy.md](../handoffs/active/context-and-token-economy.md).

Sources: [Handoff Debt dive](../research/deep-dives/harness-inference-20261106/intake-2653.md) · [t3code dive](../research/deep-dives/harness-inference-20261106/intake-2650.md)

### Compiled Update — 2026-11-07 (compaction-governance work filed from the 2611.05306 intake waves)

**Confidence: inferred** (synthesis of filed box text; no measurement has run yet).

- **A detector bug is filed first**: TOC-CMP-1 notes the orchestrator summary path's reference-miss detector is inverted (it reads the compacted text instead of `seg.granular_blocks`), so a destroyed identifier cannot fire. The fix requires a unit test whose only passing outcome is the destroyed-identifier case firing.
- **Governance retention is to be measured as a ceiling, compliance as the result** (TOC-CMP-2): 5-8 EPYC rules with hard/soft/prose enforcement classes and a sibling-target control, four arms (full history, intact rule, degraded residue, rule absent).
- **Compaction contract and reproducibility** (TOC-CMP-3/4): a six-field execution brief, a pinned-governance buffer exempt from folding, and a verbatim_manifest arm; the A/B pre-registers a minimum detectable effect of 0.10 blocked actions per step, >= 30 paired compaction points per model with 8-12 repeats, three arms (raw tail, summary, FIFO) and Pass^3 reporting.
- **Role-boundary regression** (TOC-CMP-5): hostile tool output containing `[User]:` or `<|im_start|>` must not survive `build_consolidation_prompt` as an un-neutralised boundary. DEPTH-ENV-1 (cpu-decode-roofline-program) will assemble the prefill/decode envelope at 16K/32K/48K/128K from existing runs for the launch-flag session.

Sources: [context-and-token-economy](../handoffs/active/context-and-token-economy.md) · [cpu-decode-roofline-program](../handoffs/active/cpu-decode-roofline-program.md) · [kernel-champion-and-promotion](../handoffs/active/kernel-champion-and-promotion.md)

### Compiled Update — 2026-11-09 (night: checkpoint resume_state landed, compaction shadow flag built)

**Confidence: verified** (commit content on origin/main; the compaction shadow is built default-off and unvalidated).

- **The /log checkpoint envelope now carries a `resume_state` block.** On origin/main as `7a44e1202`: latest validation command and its observed exit and output, remaining uncertainty, rollback note, continuation state (done, resumable or blocked) and non-source artifacts; absent evidence renders the literal `unknown`, never empty. Tests cover a populated block from an executed validation and the all-unknown case. A box can be wrongly reported as "not on main" when a cherry-pick changes the SHA; check by file content.
- **RTG-08 option C is built, not validated.** A default-off `compaction_shadow` flag computes role-aware compaction and helpfulness and records hypothetical reference misses against the would-be stub without touching `seg.consolidated`; it still needs `two_level_condensation` on to be reached.

Sources: [context-and-token-economy CTX-HO-3 box](../handoffs/active/context-and-token-economy.md) · [apr2 compaction-shadow progress](../progress/2026-11/2026-11-09-apr2-compaction-shadow.md) · [apr2 rtg08 progress](../progress/2026-11/2026-11-09-apr2-rtg08-evl47-pip04-code.md)

### Compiled Update — 2026-11-09 (TOC-CMP-4 pre-registration and the compaction Enable decision)

- **TOC-CMP-4 pre-registered (option (a), operator-chosen).** Primary endpoint blocked actions per step (BAPS, first 5 post-boundary actions, lower better), derivable from existing per-turn `blocked` fields. Arms `summary_only`, `pointer_only`, `prune_pointer`; 30 frozen paired points per model, 8 repeats (pilot of 8 points x 3 arms x 4 repeats first); boundary-stratified bootstrap (10,000), MDE 0.10 BAPS needing per-point paired SD <= 0.196, Holm over 3 contrasts, Pass^3 secondary; 720 runs per model; futility-only interim looks. Points whose trajectory ends before the boundary are voided and replaced from a seeded reserve ([preregistration](../docs/design/toc-cmp-4-preregistration-20261109.md)).
- The 30-point list is frozen (sha256 `9de7e3bad1714675d1550421aa920840dc7ab7ff2ccb22dded16b853bad2655a`) with a runner built; operator booked the 720-run cell at low rank, needing a live frontdoor :8070 stack ([context-and-token-economy](../handoffs/active/context-and-token-economy.md)).
- **Enable decision re-posed:** the "monitor-only, no behaviour change" premise for `two_level_condensation`/`role_aware_compaction`/`helpfulness_scoring` was false (the branch destroys segment text beyond the first sentence). Recommendation C, built as default-off `compaction_shadow`. The inverted reference-miss detector (TOC-CMP-1) was already fixed in `921f71d1` ([context-and-token-economy](../handoffs/active/context-and-token-economy.md)).
- Arm vocabularies across CF-3c, CF-AB, TOC-MP-2, TOC-CMP-4 and `context_arm_ab.ARMS` collide (e.g. `A2`, `A3`); a mapping table now disambiguates them ([context-and-token-economy](../handoffs/active/context-and-token-economy.md)).

Sources: [toc-cmp-4-preregistration](../docs/design/toc-cmp-4-preregistration-20261109.md) · [context-and-token-economy](../handoffs/active/context-and-token-economy.md)

### Compiled Update — 2026-11-19 (typed context selection, CF-3c binding qualification, DCP-10 and prefix-rewrite protocols)

- **Typed context selection (HS-TD-3).** On 12 authored integer-configuration questions, a selector picked the exact file set 12/12 and both answer arms scored 12/12 (0/0/12 paired). Answer-context bytes fell 62.81% (5101 to 1897), but selector calls cost 67.3 s, so answer-plus-selector call wall is 3.261x baseline (92.5 s vs 28.4 s). The bytes metric counts only answer-call context, so it does not show lower total prompt traffic; tasks are at the accuracy ceiling and not live coding tasks ([HS-TD-3](../docs/reports/hs-td3-context-selection-20261119.md)).
- **CF-3c binding candidate not qualified.** `cf3c-binding-20261119` failed publisher smoke on the A1-k12 cell: the active receipt changed six observations and the log was retained, yet the model answered incorrectly with zero retrieval calls and zero log follows (3,429 prompt + 18 completion tokens, 127.3 s). The official 24-cell schedule did not run; the failure stays visible, the task is not replaced, and any changed probe needs a new profile/version. CF-3c-B2 stays open ([qualification](../docs/research/cf3c-binding-qualification-20261119.md), [continuation protocol](../docs/design/cf3c-binding-continuation-protocol-20261119.md)).
- **Prefix-rewrite pricing (CF-PB-1 input).** A prospective local diagnostic prices replacing a warm prefix (1,024 and 4,096 token prefixes, three repetitions, slot 0, native `cache_n + prompt_n` accounting) against retaining it; it adopts no plan-boundary trigger and tests no answer quality ([protocol](../docs/design/cf-plan-boundary-protocol-20261118.md)).
- **DCP-10 diagnostics.** A fixed three-task native ColGREP cohort and a direct stored-edge GitNexus control (stored confidence at least 0.9, both endpoint files named) are specified; three tasks can move macro recall by a third each, so they are instrument diagnostics, not quality claims ([ColGREP](../docs/design/dcp10-colgrep-native-protocol-20261118.md), [GitNexus controls](../docs/design/dcp10-gitnexus-controls-protocol-20261118.md)).

### Compiled Update — 2026-11-23 (operator wiki sweep): CF-3c binding, plan-boundary rewrite cost, TOC-CMP-4 v2 and the non-prose tally

- **The CF-3c binding qualification FAILED (`cf3c-binding-20261119`).** It produced one A1-k12 generation: a wrong turn-one answer with zero retrieval calls, 3,447 tokens and 127.3 s per task. No official cells ran. The v2 probe smoke failed with `KeyError: repeat` (rc=1, zero wire requests). The repaired `cf3c-binding-probe-v1-r2-20261119` packet was sealed with 23 passing tests and published, but it has no verdict yet. Earlier, CF-3c-T2 (`cf3c-task-suite-r2-20261118`) scored 1/4 correct on all six arms with zero active interventions. The scaling-futility rule therefore keeps the 1,152-cell extension idle. TOC-CMP-15 absorbs the seven-policy bake-off into a CF-3c A/B with arms A0 to A3, where masking is the mandatory anchor. Sources: `handoffs/active/context-and-token-economy.md`, `progress/2026-11/2026-11-19-handoff-tool-output-compression.md`.
- **The plan-boundary prefix rewrite never pays in the observed range (CF-PB-1a, `cf-plan-boundary-20261118`, PASS 6/6, cache witness valid).** The rewrite increased four-request cost in every pair: by 3,384-3,657 ms at 1,024->256 tokens and by 15,009-15,746 ms at 4,096->1,024. The extrapolated break-even is 39-282 and 60-78 requests, and none was observed. CF-PB-1 stays open. Source: `handoffs/active/context-and-token-economy.md`.
- **DCP-10 retrieval lineage.** The lexical/graph shards scored near zero: discovery F1 was 0.13 on rank three and 0 on rank four. All 72 cost candidates rendered FULL, and the match-anchor replay turned 10 Python candidates into AST slices. ColGREP native r1 failed with thread-spawn EAGAIN. The r2 run with a thread fix passed with a valid comparison. The GitNexus build row was parked after 3 Docker rc125 qualification failures. Source: `handoffs/active/context-and-token-economy.md`.
- **The per-operator context-budget trace cannot calibrate budgets.** Of 347 pairs, 61 were retained, 230 were later-parent fallbacks and 56 were truncated. 172 worker calls have no parent prompt. Source: `handoffs/active/context-and-token-economy.md`.
- **Thinking budget.** With the budget omitted, thinking exhausted 128 tokens (finish_reason=length). Budget 8 closed at 12 completion tokens. TB-SEM-1b still exhausts 1,024 tokens with outcome UNKNOWN and no auto-expansion. The new row TB-MULTIBUDGET-1 cites intake-2728#record. Source: `handoffs/active/context-and-token-economy.md`.
- **TOC-CMP-4 v2 preregistration amendment filed (2026-11-21).** It sets a pre-filter of k=3, a matched budget of B = min(25, ceil(1.5 x reference median)) and IRC retention matching. It also opens TOC-CMP-ARM-PROSE-FROZEN. TOC-CMP-JUDGE-SHIM landed in epyc-inference-research `4d7ad111b`: the Slipstream V2-Fast prompt is pinned, the output is a constrained 0-10 GBNF, and 10 offline tests pass. TOC-CMP-SMALL-JUDGE adopts a judge iff kappa >= 0.6 (intake-2779#record). Source: `handoffs/active/context-and-token-economy.md`, `docs/design/toc-cmp-4-preregistration-20261109.md` §11.
- **The non-prose share of the frontdoor context is small (TOC-CMP-NONPROSE-TALLY, intake-2761#record).** The tally covered 71 trajectories and 142 turns, 248,501 tokens. Non-prose content is 7.6%. Prose is 92.4%: 87.5% initial prompt, 4.9% model output and 0.1% retrieval. The sample is too thin to size a long-horizon share. Queue-time summarisation stays a monitor item unless head-blocked share reaches >= 50%. Source: `handoffs/active/context-and-token-economy.md`.
- **The A7 / lossless-log follow-ups are open and gated.** These are CF-AB-A7-SURFACE, CF-AB-A7-PROBE and UTM-B2-{GREP-HISTORY, VERBATIM-WITH-COMPACTION, RECOVERY-POINTERS}. Source: `handoffs/active/context-and-token-economy.md`.

#### Source References (2026-11-23, operator wiki sweep)
- [context-and-token-economy handoff](../handoffs/active/context-and-token-economy.md)
- [tool-output-compression progress 11-19](../progress/2026-11/2026-11-19-handoff-tool-output-compression.md)

### Compiled Update — 2026-11-23 (operator wiki sweep): agent working-context compaction (intake 2761, 2762, 2770, 2778, 2779, and 2786)

- **CompAct-Bench (`intake-2762#record`)**: 12 frontier compactors reach only 46.0-68.5% (mean 56.7%) on 200 instances that were all solved 3/3 before compaction, at a calibrated 10% retention ratio with a fixed executor. The failure taxonomy is six overlapping LLM-annotated types, not a clean omission/distortion split. Persistence control: continuing coding tasks from the reconstructed repository state with NO summary scores 66.7/58.1/71.9%, so much of coding "compaction quality" is environment persistence. The project page (`intake-2778#record`) links no dataset, code or prompt, so a local run protocol must be rebuilt from paper text ([CompAct dive](../research/deep-dives/ak-intake-20261121/2611.25673v1.md), [project page dive](../research/deep-dives/ak-intake-20261121/compact-page.md)).
- **Aggron (`intake-2761#record`)**: headline serving gains (P99 -27% to -31%, 1.34-1.40x throughput) are simulator outputs; most of the gain comes from the small 4K prose cap itself, which a plain synchronous cap reproduces. Accuracy is "within run-to-run noise" (+-7 to +-20 pp bands). The portable part: summarise only prose tool output, keep file/shell/SQL/test output verbatim, and freeze summaries append-only so the KV prefix stays valid ([Aggron dive](../research/deep-dives/ak-intake-20261121/2611.26435v1.md)).
- **Slipstream (`intake-2770#record`, code `intake-2779#record`)**: async compaction with a judge gate; the MIT code covers SWE-bench Verified only. On reject the code discards the async summary and re-summarises synchronously, not a targeted update as the paper-derived dive framed it. The V2-Fast judge uses only /v1/chat/completions with a 0-10 constraint, so a llama-server shim (grammar/json_schema for guided_choice) is feasible ([Slipstream dive](../research/deep-dives/ak-intake-20261121/2605.08580v1.md), [Slipstream repo dive](../research/deep-dives/ak-intake-20261121/slipstream-repo.md)).
- **CompactionBench / APEC (`intake-2786#record`, stage1-unverified, partial read)**: asynchronous progressive compaction appends indexed summaries to a stable prefix. Aggron's simulated "APEC" compacts the whole context at 60K, which is not this design, so Aggron's gains over "APEC" are not evidence about it. The prefix-preserving append is the shared idea between APEC and Aggron ([CompactionBench dive](../research/deep-dives/ak-intake-20261121/compactionbench.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [digest 2026-11-21 ids 2752-2787](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md)
- [CompAct-Bench](../research/deep-dives/ak-intake-20261121/2611.25673v1.md), [CompAct project page](../research/deep-dives/ak-intake-20261121/compact-page.md), [Aggron](../research/deep-dives/ak-intake-20261121/2611.26435v1.md), [Slipstream](../research/deep-dives/ak-intake-20261121/2605.08580v1.md), [Slipstream repo](../research/deep-dives/ak-intake-20261121/slipstream-repo.md), [CompactionBench](../research/deep-dives/ak-intake-20261121/compactionbench.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, intake-kspec-1125 slice): trained compaction

- **RECAP's gains are real but narrower than headline.** Its compaction trains with the agent policy and the full-context policy as self-teacher; the +4.6 BrowseComp-Plus / +4.3 SWE-bench Verified over GRPO at 32K rest on 150 held-out questions, one training run per method, and a SWE lambda picked from four values near test (others 46.3-49.8 vs 51.1). The summary-reward term alone is -1.5 on BCP; the on-policy self-distillation term carries most of the gain. It also uses fewer tool calls and tokens (intake-2968#record) ([dive M2](../research/deep-dives/intake-kspec-1125/dive-M2-recap-effort-topk.md)).

#### Source References (2026-11-25, intake-kspec-1125 slice)
- [dive M2](../research/deep-dives/intake-kspec-1125/dive-M2-recap-effort-topk.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): A8 digest-unfold plumbing and judge-shim specifics
**Confidence: verified** (code commits and test counts stated in the handoff; no measurement was run)
- The A8 arm of the fold A/B (CF-AB-1 addendum, 2026-11-24) is text-complete and its plumbing landed in epyc-orchestrator `87ac9115`. It sits behind the default-off flag `context_fold_digest`, with arms `digest_unfold` and `digest_unfold_compressor`. The addendum records the digest format, unfold surface, budget, the TOC-SP-5 binding-window precondition and the unfold-recorder gap. 189 unit tests pass; it ships on the next API reload. Nothing is measured yet. ([source](../handoffs/active/context-and-token-economy.md))
- The TOC-CMP-4 v2 amendment is wired in code: orchestrator `52df680d` makes the scheduler's `resolve_arms` accept `persistence_floor` and `prose_only_frozen_append` and refuse the blocked or unknown arms. The `prose_only_frozen_append` arm is scheduled but refused at runtime until TOC-CMP-ARM-PROSE-FROZEN is implemented (4,096-character segments, summaries appended after an unchanged prefix, never rewritten). The async-judge arm is BLOCKED on kv-prefix-fork P1. The contrast family is five arms = ten contrasts, 1,200 runs per model, stated before booking. ([source](../handoffs/active/context-and-token-economy.md))
- The judge shim (`4d7ad111b`) is built to fail closed. It runs `cache_prompt` false so a judge call never touches a served slot's cache. The GBNF is `root ::= "10" | [0-9]`, `enable_thinking=false` is asserted on every request, and the shim returns UNKNOWN on transport failure, unparseable output or non-empty `reasoning_content`. The four retained CMP-3 summaries yield 12 fixtures: 4 accept, 4 firm reject, 4 weak reject. The weak rejects are read-only probe replays, so a faithful judge may legitimately accept them; TOC-CMP-SMALL-JUDGE should score the firm rejects as the contradiction test. Model agreement (small judge vs main, Cohen's kappa) is still unmeasured. ([source](../handoffs/active/context-and-token-economy.md))
- Nonprose tally caveat: the 7.6% non-prose share is entirely "untallied" (trajectory events retain no text, so a turn with output but no call tally counts as non-prose). Only frontdoor (71 trajectories, 142 turns) has volume; the other role present has 2 trajectories. The share therefore cannot size a long-horizon prose-only arm. The handoff adds a second table from 8 retained 27B F12 agentic calls (617,979 tokens) in which the user task prompt is 47.4% and model prose 25.3%. ([source](../handoffs/active/context-and-token-economy.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [context-and-token-economy](../handoffs/active/context-and-token-economy.md) — A8 digest-unfold, TOC-CMP-4 v2 code wiring, judge shim, tally caveat
- [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md) — context for the FM-8b and flag-gated plumbing conventions
- [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md) — default-off flag convention for the REPL guards


### Compiled Update (2026-12-29, intake-20261229-dec29)

- **OCC-4B trace navigation.** Screen the released 2.59 GB IQ4_XS and Q8_0 GGUFs against Qwen3.5-4B on local MI210 (v14.2.1, GateSight off) and Cool-48T. Freeze 24 development and 24 held-out multi-hop `ms.search`/`ms.expand` cases. Check Qwen tool-template conformance, effective Instruct mode, exact tool IDs and result turns, and session-scope enforcement. Report paired correctness, failures, all-attempt token cost, and throughput before considering search-worker routing. K2 records the unanchored OCC report PDF as fallback custody, with the anchored model card, GGUF card, and repo covering the screen. (`intake-4999`, `intake-5000`, `intake-5001`)
- **Qwen4 effort budgets.** Compare the released offline-merged Qwen4-35B-A3B-dsh-adapted Q8_0 GGUF with base Q8_0 on the same local setup. Cross `low`, `high`, and `xhigh` template effort with three fresh server token caps, including an uncensored upper cell. Use E-2/E-4 to report all-attempt accuracy and token cost alongside paired common-success cost, completion/censoring, and throughput. The publisher’s BF16/vLLM results motivate the screen, with local GGUF quality and savings still open. Own-harness RL remains blocked after `HARNESS-ADAPTER-LOCAL-PILOT-1` returned NO_GO at −8.00 percentage points. (`intake-5012`, `intake-5013`, `intake-5044`)

#### Source References (2026-12-29, intake-20261229-dec29)

- [stage3-plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [k0_occ_4b](../research/deep-dives/intake-20261229-dec29/k0_occ_4b.md)
- [k0_tilda_qwen4dsh](../research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Gate mapped prefill on end-to-end cost.** PreCogKV can map document KV from a smaller model into a frozen target, then let the target process the request suffix. The intake sets a local prefill-ratio gate of at least 1.5× before wiring the path into routing. (`intake-5097`, `intake-5098`, `intake-5099`, `intake-5100`)
- **Keep restore points across branches.** llama.cpp #36375 retains spaced prompt checkpoints as long subagent branches extend a common prefix. The #36351 branch-and-return case exercises reuse when the main conversation resumes on hybrid Qwen GDN. (`intake-5241`, `intake-5258`, `intake-5259`)
- **Compare memory writers by failure mode.** Memory Self-Play learns from raw conversations with writer, question-proposer, and solver roles, and the local pilot closed DROP. Supermemory Learner-1 trains an auxiliary writer on typed memory operations, with verifier mutation tests gating the local pilot. Hindsight evaluates retention, consolidation, and deduplication separately, exposing duplicate accumulation across sessions. (`intake-5095`, `intake-5112`, `intake-5113`, `intake-5114`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [Dec 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [Dec 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [Jan 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [Jan 1 intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [Dec 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [Dec 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [Jan 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
