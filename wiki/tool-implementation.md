# Tool Implementation

**Category**: `tool_implementation`
**Confidence**: verified

## Latest source review — 2026-10-07

The canonical registry-banner and undeclared environment-override fixes are source proposals, enrolled prospectively for full compiler/environment/diagnostic/embedder compatibility capture. The diagnostic proposal reports expired or wrong-PID overrides with restore hints while preserving existing coverage; canonical registry banners distinguish the disposable view from its master. SW-5/SW-6 and SCG-ENVOVR-EXPIRED remain unchecked pending original native proof and integration. Fake process environments and temporary records establish no live `/proc`, reload or runtime change. ([Registry refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [stack-change governance](../handoffs/active/stack-lifecycle-program.md), [prospective controls](../handoffs/active/vidya-belief-substrate-program.md))

## Source synthesis — advertised tools and bounded shared exploration

A tool path has separate advertisement, validation, dispatch and effect boundaries. The static rendering map describes what each pinned route forwards or templates; the later opt-in DTAP contract adds public case-specific schemas, explicit endpoint mode, allowed-call validation and trace-bound catalog/schema identity. It supersedes the earlier static statement that DTAP did not advertise schemas for that opt-in path. Legacy requests retain their original bodies. Fake transport exercises the response parser and refuses malformed or unauthorized calls, but it does not execute the finance, mail or other native service effects or establish model task success.

DTAP's additive failure ledger preserves the original typed case/arm/seed outcome and timeout authority beside aggregation. Missing verifier, repair or valid-call events remain unmeasured. Complete successful-response token pairs support a partial usage report; failed requests and unobserved retries prevent a total-attempt cost claim. Optional arm comparisons require explicit unique arms and matching case/seed units, retaining missing pairs and null values rather than inferring a comparator or a new grading ladder. Repair-helper logging similarly minimizes one disclosure surface: it records outcome, digest and byte count with an explicit encoding policy, while parser behavior, counters and bounded refusal echo keep their existing authority.

The shared exploration source closes a duplication seam before exposing a larger catalog. A standalone MCP process cannot infer REPL task scope from a stamped session ID; absolute paths and global indexed search need explicit admission. The prepared core uses an explicit root, bounded reads/search and compatible adapters, preserving REPL character paging and no-file context behavior rather than pretending those are actor line ranges. Outline must accompany the shared utilities because existing actor prompts and fallback text refer to it. Source acceptance covers the core and REPL adapters; MCP registration, actor catalog removal and deployment remain behind P6's two-rerun catalog-growth gate.

### Source References

- [Static rendering map](../docs/reference/tool-rendering-source-map.md) and [native advertisement](../docs/reference/dtap-native-tool-contract.md) — dated route state and opt-in schema changes.
- [Native failure ledger](../docs/reference/dtap-native-failure-ledger-contract.md) — outcomes, pairing and partial cost.
- [Repair log content](../docs/reference/tool-repair-log-content-contract.md) — bounded helper disclosure.
- [Shared exploration contract](../docs/design/hs4-p6-shared-exploration-source-contract-20261006.md) and [current source acceptance](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — explicit-root core versus active catalog.

### The unresolved request-budget contract

The [max_tokens decision package](../docs/design/hs-od-4-max-tokens-decision-prep-20261006.md) corrects the current route description: default text REPL maps max_tokens to one through five turns while each generation receives 1024; direct and client-tool paths use the supplied generation cap, and explicit unsupported image controls already return 422. The recommendation is one budget across all model generations, with unknown usage stopping further generation rather than counting as zero. That would change omitted-field behavior and still would not cap tool-derived rendered answer text. Refusing explicit caps is the interim alternative. This is an unresolved operator contract choice, without an API behavior change.

## Source References

- [Static rendering map](../docs/reference/tool-rendering-source-map.md)
- [native advertisement](../docs/reference/dtap-native-tool-contract.md)
- [Native failure ledger](../docs/reference/dtap-native-failure-ledger-contract.md)
- [Repair log content](../docs/reference/tool-repair-log-content-contract.md)
- [Shared exploration contract](../docs/design/hs4-p6-shared-exploration-source-contract-20261006.md)
- [current source acceptance](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- [max_tokens decision package](../docs/design/hs-od-4-max-tokens-decision-prep-20261006.md)

## Summary

Tool implementation in the EPYC orchestrator spans two dimensions: the REPL tools that coding agents use during task execution (file operations, grep, tests, shell commands), and meta-tooling that provides codebase intelligence to improve those agents' effectiveness. The most significant finding from the research is that **precomputed dependency graph intelligence can replace 5-8 exploratory REPL turns with a single context injection**, reducing both token cost and wall-clock time per coding task. This is not a theoretical claim -- GitNexus is installed, all 4 EPYC repos are indexed (epyc-orchestrator: 12,187 symbols, 33,049 edges, 686 clusters, 300 execution flows), and the integration path is specified down to line numbers in the orchestrator source.

GitNexus implements an 8-phase indexing pipeline: file/folder tree extraction, tree-sitter AST parsing across 13 languages, cross-file import resolution with path normalization, function call tracking with confidence scores (0.3-0.9), inheritance/interface mapping, Leiden community detection for functional clustering, entry point detection with execution flow tracing, and hybrid search indexing (BM25 + snowflake-arctic-embed-xs semantic embeddings + HNSW). The resulting KuzuDB property graph stores symbols, files, folders, clusters, and processes connected by typed edges (CONTAINS, IMPORTS, CALLS, EXTENDS, IMPLEMENTS, DEFINES, MEMBER_OF, STEP_IN). Seven MCP tools expose this graph: `query` (process-grouped hybrid search), `context` (360-degree symbol view), `impact` (blast radius analysis at 3 depth tiers), `detect_changes` (pre-commit impact mapping), `rename` (coordinated multi-file refactoring with dual-confidence), `cypher` (raw graph queries), and `list_repos`.

The key architectural insight from the integration assessment is that **context injection beats tool calling**. The model currently discovers dependencies through trial-and-error grep cycles, each costing a full REPL turn (~5-10s + tokens). A single GitNexus context query returns the same information in <100ms and zero tokens. For a function like `_execute_turn` (7 callers, 30+ callees, 3 process flows), this replaces 5-8 grep turns with one injected context block. The recommended integration path (Option 3) auto-injects codebase intelligence into the prompt at `helpers.py:1276-1327`, after `_auto_gather_context()` but before prompt build, behind a `gitnexus_context_injection` feature flag.

The broader tool ecosystem includes the LLM-Wiki pattern (intake-269, intake-277) for maintaining compiled knowledge bases accessible to coding agents -- now integrated as the project's own wiki system. AST-based code review (intake-330) achieves 8.2x token reduction over full-file review by analyzing semantic diffs rather than raw text. Production agent skill engineering patterns (intake-337) document workflows for building and testing agent skills in production environments.

A recurring 2026-07-05 finding cuts across the project's monitoring tool surfaces: **dashboards built as liveness instruments do not answer "is this loop producing value?"** The loops-and-dashboards audit found both the AutoPilot dashboard (:8000) and the new project hub (:8100) well-engineered on freshness/liveness but blind on outcome KPIs (promotions, keepable rate, wasted-eval rate) and offering zero steering affordances (28 GET endpoints, 0 POST). The remediation pattern — outcome KPI + escalation rule per telemetry addition — is now the design bar for any new monitoring surface. Separately, the project gained a second first-class dashboard tool: a dependency-free stdlib hub on :8100 (handoff kanban, git-seeded progress timeline, kernel-R&D results page) run as an `orchestrator_stack.py` managed service, with the boundary rule *live orchestrator in-process state → :8000; artifact/file-backed and project-wide → :8100*. **That transport-based boundary was superseded on 2026-08-10 by the plane rule** — data contracts live with their subsystem, pages/nav/registry live with the hub — see the 2026-08-10 compiled update at the end of this page.

A 2026-04-17 deep dive (intake-398) investigated Magika, Google's AI-powered content-type detector (ICSE 2025, Apache 2.0, PyPI magika 1.0.2). The model is a 1 MB shallow byte-embedding MLP — not a CNN as commonly described — using three 512-byte windows (beginning, middle, end), 128-dim byte embeddings, two dense GELU layers, and global max-pooling over 200+ content types. Per-class confidence thresholds are calibrated to fix precision at 99% and maximize recall; below-threshold predictions fall back to `txt` or `unknown`, which explains the 99% F1 headline while synthetic OOD classes score 84–94%. Live measurements on the EPYC host showed 225 ms cold-start (onnxruntime init) and 2.8 ms/file amortized, with a confirmed JSON→JSONL misclassification. The deep dive concluded Magika is **not_applicable** to EPYC: the document-ingestion pipeline operates on a five-format, already-labeled corpus (arXiv PDF, GitHub MD, HTML, HuggingFace MD, user-uploaded PDF) where format is declared by URL pattern, HTTP Content-Type, or extension. No existing pipeline stage requires generic filetype detection, and adding ~80 MB of onnxruntime dependencies for zero measurable accuracy gain is pure negative value. Magika is worth reconsidering only if the pipeline begins ingesting truly arbitrary binary corpora.

### New Findings (2026-07-16 — harness cooperation is now part of the tool-surface contract)

- **Tool-output compression still lives at the orchestrator boundary, but its end-to-end value now depends on the harness not competing with its own compaction layer.** The new harness-selection index makes the boundary explicit: candidate user-facing harnesses can run their own prompt-cache, compaction, and subagent-spawn logic, which can partially negate Orch-side tool-output compression unless they defer. That is an implementation concern because it changes how much of the compression win survives to the model. Sources: [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md), [progress 2026-07-16](../progress/2026-07/2026-07-16.md).

- **The MCP wrapper makes compression a reusable tool surface, not just a hook-side experiment.** Phase 4 now has a direct MCP-tool wrapper path for compression, which means the implementation can be consumed by tool-aware harnesses as a first-class tool rather than only as a shell hook. That keeps the compression path compatible with an open harness that defers to the Orch's policy layer. Sources: [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression), [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration).

## Key Findings

### New (2026-07-03, corpus-augmented prompt lookup revalidation)

- **Tool-use exploration now has a planner-visible control surface instead of relying on downstream handlers.** The existing tool-use sentinel lane, native-tool schema work, and REPL/delegate contracts were not enough by themselves because the AutoPilot planner prompt was not refreshed from StrategyStore each turn. Orchestrator `4b9e1fd0` adds a bounded `StrategyStore Planner Hints` block to the controller prompt when `AUTOPILOT_PLANNER_HINTS=1`; live smoke over the current store puts `v6 tool activation` and `tool-use sentinel lane` first, with identifiers such as `tools`, `repl`, `react_mode`, and `tool_use_sentinel_lane`. This makes tool-use exploration schedulable by the planner in the live daemon after the 2026-07-03 current-code restart, while keeping archival/completion writes operator-governed. Sources: [tool-use eval contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract), [autopilot continuous optimization](../handoffs/active/autopilot-program.md), [progress 2026-07-03](../progress/2026-07/2026-07-03.md).
- **The 651G local code corpus is not dead weight yet, but online benefit is unproven.** A10 repaired the high-blast-radius `build_corpus_context()` path by loading corpus retrieval settings through the live registry loader, requiring both global corpus enablement and per-role `acceleration.corpus_retrieval=true`, and emitting structured `corpus_retrieval` log evidence for disabled, injected, slow-query, and error outcomes. Current live parsing enables prompt-stuffing for `frontdoor` and `coder_escalation`; `worker_general`/architect/long-context roles remain disabled, and native llama prompt lookup/static-cache flags are still off. A forced offline probe against `/mnt/raid0/llm/cache/corpus/v3_sharded` returned `6/6` successful queries, `17` snippets, average `2.83` snippets/query, p50 `0.331 ms`, p95 `298.016 ms`, and `usable_for_online_prompt_injection=true` under the 5s health threshold; the later preflight `corpus_quality_preflight_20260704T164539Z.json` injected `6/6` prompts with `3` snippets each. This proves the index is alive and searchable, not that it improves code writing. The next clean-window A/B must test `coder_escalation` and `worker_general` if the worker still handles code/refactor tasks. `scripts/corpus/build_static_ngram_cache.py` can now plan bounded static-cache builds around llama.cpp's `llama-lookup-create`/`llama-lookup-merge`, but large corpus-derived cache builds should wait for code-writing value evidence or explicit operator approval for a throughput-only experiment. Sources: [corpus lookup handoff](../handoffs/completed/corpus-augmented-prompt-lookup-revalidation.md), [progress 2026-07-03](../progress/2026-07/2026-07-03.md), `/mnt/raid0/llm/epyc-orchestrator/orchestration/reports/corpus_health_probe_20260703T112521Z.json`.

### New (2026-07-05, Fable week-run harness repairs)

- **The current Fable run resumed on a repaired harness, with failure surfaces narrowed to replayable candidate generation rather than tool plumbing.** Orchestrator `4400df02` constrains broad legacy `numeric_trial` blacklists so stale unscoped rows no longer exhaust W8 candidate-generation surfaces; `8be68732` fixes the forced-REPL tool-sentinel prompt contract so sentinel tasks ask for executable `TOOL("get_eval_secret", ...)` code instead of contradictory plain-text / no-code output; `6a0d60af` normalizes planner-friendly numeric params like `{"keep_ratio": 0.5}` to the applicator's `{"kv.keep_ratio": 0.5}`; and `854eff06` converts unreplayable W8 deferrals into numeric-trial fallback actions unless a sequential due-action owns the turn. Live state after `854eff06`: PID `2935890` is still on forced baseline-reference trial `1185` and correctly reports `code_stale=true` until a boundary restart activates the guard. Sources: [progress 2026-07-05](../progress/2026-07/2026-07-05.md), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract).
- **Tool use is now a real prompt-shape contract, not a text-only aspiration.** The live tool-sentinel lane still depends on the REPL path, but the prompt now requires executable tool calls, and the structured tool-output envelope is already in place. That keeps the remaining work focused on driving a nonzero `total_tool_calls` signal in a real trial rather than debugging schema plumbing. Sources: [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).

### New (2026-07-14, gate-3 tool telemetry and fail-closed web research)

- **The tool sentinel lane is now validated against a hard pass/fail boundary rather than optimistic logging.** Gate-3 hard-passed against the orchestrator PID under test: `get_eval_secret` returned `7/7` success rows, no-tool isolation passed, and the API reload plus authority-daemon recycle kept the live lane on `AUTOPILOT_TOOL_SENTINELS=1`. That confirms the implementation contract is active in the running loop, not just in the prompt template. Sources: [orchestration robustness audit](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [Progress 2026-07-14](../progress/2026-07/2026-07-14.md).

- **`web_research` now fails closed on bad evidence instead of surfacing a soft success.** The sentinel path reports `web_research result failed (search_failed)` for the degraded search lane, while a forced probe after reload still recovered a relevant Python.org result through DDG fallback and preserved `success:true`. That is a better tool contract: search quality is explicit, fallback is explicit, and a poisoned search no longer counts as a successful completion. Sources: [orchestration robustness audit](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [HALO Spike Results](../research/deep-dives/halo-spike-results-2026-07-14.md).
- **The tool-sentinel lane went from env-gated code to verified-live activation over 2026-07-04/05, with a dedicated telemetry gate proving the contract end-to-end.** Activation required syncing the env across BOTH the AutoPilot daemon and the API workers — a strict Fable report caught the split state (`api_env_missing_AUTOPILOT_TOOL_SENTINELS`) and an API-only reload under the `gate3-tool-telemetry` profile closed it; all sampled parent/worker processes now carry `AUTOPILOT_TOOL_SENTINELS=1` + `ORCHESTRATOR_STRUCTURED_TOOL_OUTPUT=1`. The hard verdict from `scripts/autopilot/gate3_tool_telemetry.py` was PASS: `get_eval_secret` counted 7-8 tool calls across runs, all secret-timing rows succeeded, and the no-tool isolation request inherited zero tools (`tools_called=[]`). Tool-use regressions are now visible to the safety gate as a suite signal — trials `1151`/`1154` were reverted partly on `suite_tool_use` regressions of `-3.000`. A soft `web_research` probe passed telemetry but exposed a separate post-tool architect formatting error (`AttributeError: 'str' object has no attribute 'output'`), tracked apart from the hard tool contract. Orchestrator `c7590be6` also folds journaled tool total/rate/name buckets into default-off BSV observe signatures with `process_signal_sources` provenance. Sources: [progress 2026-07-04](../progress/2026-07/2026-07-04.md), [progress 2026-07-05](../progress/2026-07/2026-07-05.md), [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract).

### New (2026-07-05, project dashboard hub :8100 + AutoPilot dashboard live-tps repair + loops-and-dashboards audit)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. Test counts and endpoint behavior are verified (unit tests, live endpoint checks); throughput/backlog/spend figures are journal/log-derived OBSERVATIONS with no protocol id.

- **epyc-root now owns a project dashboard hub — a dependency-free stdlib web server on :8100, managed via `orchestrator_stack.py`.** Boundary decision: anything needing live orchestrator in-process state/SSE stays on the orchestrator dashboard (:8000); artifact/file-backed, project-wide views go to the hub. Pages shipped: a handoff kanban (Active/Blocked/Completed/Archived from `handoffs/` directory state, live 30s-TTL scan, card modal with rendered checklist), a git-history progress timeline (`scripts/handoffs/build_handoff_timeline.py` reconstructs from `git log -M -p`, preferring in-file self-reported dates over commit dates so charts reach true origin 2026-01-05 instead of bunching at the 2026-02-25 monorepo-split import), an outstanding-backlog snapshot (132 handoffs / 488 open tasks at build time), and a kernel-R&D Phase-3 page (`/kernel`) that renders the MI210 loop's export contract with OBSERVATION discipline front and center **[SUPERSEDED 2026-08-30 — `/kernel` is now a 301 redirect and `dashboard/static/kernel.html` is deleted; the single surviving kernel surface is `/loop`, titled Kernel R&D. See *Agent Architecture*, compiled update 2026-08-30.]** — the hub only *reads* `kernel_store.py export` JSON owned by `epyc-inference-research`. Two adversarial-review workflows (18+9 agents) confirmed 15 defects, all fixed with regression tests (32 initial + 18 follow-on = 50 stdlib-unittest tests passing). Sources: [progress 2026-07-05-dashboard-hub](../progress/2026-07/2026-07-05-dashboard-hub.md), [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05).
- **"The board feels stale" was a sort-key artifact, not a broken hook — and the fix defines a reusable card-recency pattern.** The post-commit hook and 45s polling were healthy; cards *looked* frozen because Active/Blocked columns sorted by frontmatter `Updated`, which 85 of 134 active handoffs lack. The fix computes per-card `activity = max(frontmatter updated, git last-touch from a timeline-emitted file_activity map, mtime-if-git-dirty) → created`, labelled by `activity_source ∈ {updated,git,wip,created}`; 133/134 active cards now date and sort by real git activity. Blocked-column routing was similarly too literal (only `Status:` *starting with* "BLOCKED" matched); the widened `_is_blocked_status()` with negative guards ("does not block", "blocker … resolved") moved 5 genuinely blocked/parked/pending-operator handoffs out of Active while trap cases stayed put. Hook installation now wires `post-commit` + `post-merge` + `post-checkout` idempotently — but `.git/hooks` is not version-controlled, so fresh clones must run `install_timeline_hook.sh` (open item: wire into `clone-repos.sh`/session init). 50/50 tests pass including against the merged-into-main worktree. Sources: [progress 2026-07-05-dashboard-recency](../progress/2026-07/2026-07-05-dashboard-recency-and-blocked-routing.md), [progress 2026-07-05-dashboard-hub](../progress/2026-07/2026-07-05-dashboard-hub.md).
- **Three AutoPilot-dashboard regressions (frozen live stream, missing completed-task tok/s, no live per-role tok/s) all traced to ONE origin: the incomplete migration off v6's gutted `/slots`.** After the 2026-06-26 v6 cutover dropped `prompt`/`content` from `/slots`, the dashboard's live features half-moved to the structured tap: live tap rows never opened the per-token SSE and re-rendered from a 1 MB tail parse of a ~400 MB tap file (a single request's chunks slide out of the window — 20 requests observed at `response_len=0` despite 1507 chunks); `scan_orchestrator_tasks` dropped `tokens_generated`/`generation_ms` present in every `task_completed` event; and `topology_activity` derived rate only from terminal `timings` events, so no mid-generation rate existed. Fixes: chunk-span rate `tps_live = (chunk_count-1)/(last_ts-first_ts)` for running requests (self-correcting under tail truncation), carrying token/timing fields through terminal events, per-role `live_tps` aggregation, and prefix-dispatching `tap_` ids in `task_stream` to a reverse-grep resolver that recovers the full growing body (verified: 2438-char body recovered where the SSE previously idle-timed-out). Deployed via `orchestrator_stack.py reload orchestrator`. Root causes were confirmed by primitive data observation + a 4-agent adversarial verification workflow before any edit. Sources: [progress 2026-07-05-orchestrator-dashboard-live-tps](../progress/2026-07/2026-07-05-orchestrator-dashboard-live-tps.md), memory `project_v6_slots_no_prompt_content`.
- **A progress metric is only as live as the discipline feeding it: the hub's backlog % counts checkbox state only, and a full day of agent work (90+ handoff commits across 5+ sessions) moved it zero because every session recorded progress as prose, not `[ ]`→`[x]` flips.** Diagnosed 2026-07-05 evening (second consecutive false "board is stale" report — the board was live both times; the *input signal* was missing). Two-sided fix (epyc-root `ea561387`): instrument side — the board payload now carries `activity_today` (handoff commits / files touched / boxes checked / boxes added since local midnight, from `git log --since=midnight -p`) and the banner names the failure mode explicitly ("prose-only updates; no checkboxes flipped, so the % above cannot move"); discipline side — a required checklist-sync gate in `/wrap-up` (both Claude and Codex skill copies) plus an always-loaded CLAUDE.md rule that binds autonomous checkpoint commits, with a pre-commit verification count (`git diff HEAD -- handoffs/ | grep -cE '^\+\s*[-*] \[[xX]\]'`). Design lesson for any artifact-derived KPI: when the metric can silently starve, surface the *input-signal rate* next to the metric and name the starved state in the UI, rather than letting "frozen" and "no input" render identically. Sources: [progress 2026-07-05-dashboard-hub](../progress/2026-07/2026-07-05-dashboard-hub.md), [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05).
- **Static dashboard explainers should not be toggled from cross-cadence live counters.** The topology panel explainer flicker was not a DOM rebuild bug: a static `#inflight-explainer` sibling was being shown/hidden every poll from `slotsActive` and `inflight.length`, two fields sourced from different producers at different cadences. The fix was deliberately simple: after the first snapshot, leave the small explanatory legend visible rather than debouncing an incoherent same-instant comparison. General rule: when UI text explains panel semantics rather than live state, render it as stable chrome; reserve live counter comparisons for explicitly stale-badged data rows. Source: [2026-07-05-dashboard-topology-explainer-flicker.md](../progress/2026-07/2026-07-05-dashboard-topology-explainer-flicker.md).
- **The loops-and-dashboards audit's central tooling lesson: both dashboards are liveness instruments, not value instruments — "any fix that adds telemetry without adding an outcome KPI + escalation rule deepens the pathology."** Audit-observed dashboard defects: :8000 computed `baseline_promotions` server-side but never rendered them; exposed 28 GET / 0 POST endpoints (no pause/rewind/promote from the UI — steering lives in shell tribal knowledge); read only the frozen base journal shard for trial-duration panels; still executed dead v6 `/slots` prompt/content reads at 2 Hz; left 5 rendered panels outside the freshness registry; and wrapped GEPA/Pareto updates in bare `catch{}` so frozen panels masqueraded as data. :8100's kernel freshness badge classified on export-file mtime (a cron re-export reads "fresh" forever — should classify on `max(runs[].ts)`), and the backlog banner is "a count, not a steering instrument." Phase-1 fixes already landed include outcome KPIs on the dashboard API/frontend (`45c118b8`: keepable rate, wasted-eval rate, learning-excluded rate, current-code health) and journal-derived outcome blockers in `phase_health_report.py` (`18c71bcc`, advisory by default, `--require-outcome-progress` strict). Remaining tail: hub outcome card, steering affordances (guarded POST or copy-exact command chips), freshness-registry completion. Sources: [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **Planner provider tooling gained a local tier and an enforced spend breaker** — `7036630c` adds an OpenAI-compatible `LocalPlannerProvider` (calls the orchestrator `/v1/chat/completions` with `x_orchestrator_role` + `x_disable_repl=true`; launcher default `AUTOPILOT_PLANNER_PRIMARY=local_ingest`), and `03dfac45` turns the previously status-string-only planner budget into a circuit breaker that forces local-local planning when projected spend exceeds threshold. This closes the open-source-only-policy gap where routine trial drafts went to metered cloud models. Full gate/statistics remediation detail belongs to the AutoPilot page; noted here as a tool-provider surface change. Sources: [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05).

### New (2026-07-06, dashboard coherence and local planner provider contract)

- **The regions-lock panel must distinguish ownership from inference activity.** The dashboard coherence regression was not only a stale-render problem: the frontend collapsed real `/proc` CPU-region holders, live structured tap requests, tap-inferred activity, and slot-inferred activity into one `activeLockCount`, then labelled the summary as `/proc holder instance(s)`. Orchestrator `ea47f672` separates the counts and wording: the lock panel now reports real `/proc` holders separately from live tap requests, tap-inferred active streams, and slot-inferred active instances. This reconciles the panel with Live Inference without pretending every active request holds a process lock. Sources: [loops-and-dashboards audit](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), [progress 2026-07-06](../progress/2026-07/2026-07-06.md).
- **Local planner provider contracts now apply to critique calls, not just drafts.** The first frontdoor-draft canary produced clean action JSON, but local ingest critique ignored the existing critique prompt's JSON-only instruction and emitted long prose. Orchestrator `8464986e` adds a local critique wrapper that requires exactly one `json:autopilot_critique` fenced block and changes the default local critic to `local_worker`, while leaving Claude as fallback. This keeps the fully-local path testable without removing the independent critic escape hatch. Sources: [loops-and-dashboards audit](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), [progress 2026-07-06](../progress/2026-07/2026-07-06.md).

### New (2026-07-06, tool-use smoke follow-up)

- **Tool-use activation is env-ready, but the current local REPL behavior still fails on executable tool turns.** A five-way parallel Gate-3 smoke on PID `981677` confirmed the orchestrator API still carries `AUTOPILOT_TOOL_SENTINELS=1` and `ORCHESTRATOR_STRUCTURED_TOOL_OUTPUT=1`, and the batch fan-out itself worked, but all five sentinel requests still returned repeated no-progress nudges / comment-only REPL output with zero `get_eval_secret` calls. The no-tool isolation request remained clean, while the soft `web_research` probe bucketed as `INFRA_FAIL` for the same model-behavior reason. The remaining blocker is therefore prompt/runtime execution quality on the REPL path, not flag wiring. Sources: [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract), [progress 2026-07-06](../progress/2026-07/2026-07-06.md).

### New (2026-07-05, repo-readiness scorer: portfolio Autonomous/L5, passive pickup wired into launcher)

- **The deterministic repo-readiness scorer drove the portfolio from Documented (L2, 2026-06-13) to Autonomous (L5, 2026-07-03/05) in three weeks, with the remediation queue shrinking 49 → 24 → 13 open items.** Current 2026-07-05 artifacts: `epyc-root`, `epyc-orchestrator`, and `epyc-inference-research` are Autonomous/L5; `epyc-llama` remains Standardized/L3 with six blocking L4 workflow-surface gaps (`incremental_validation`, `generated_docs`, `health_automation`, `analysis_reports`, `security_audit`, `replay_analysis`) — all P0 in the queue. The closeouts were real maintained surfaces, not placeholders: per-repo `make security-check` tracked-file audits, generated-docs/analysis-report index lanes with `--check` staleness failure, no-inference health checks, exploit-path-gated security-review skills, and the root `scripts/validate/candidate_eval_gate.sh` bundling validators + PII fixture eval + scorer tests as `L5.auto_eval_gates`. Sources: [repo-readiness-scorer.md](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer), [repo-readiness-2026-07-05](../progress/2026-07/repo-readiness-2026-07-05.md), [repo-readiness-remediation-2026-07-05](../progress/2026-07/repo-readiness-remediation-2026-07-05.md).
- **The authority boundary held under pressure — twice.** A parallel audit *rejected* crediting the passive repo-readiness pickup artifact as `L5.self_optimizing_loop` (a scorer test now pins that guardrail), keeping the honest gap open for root and llama. And the live-consumption path stays explicitly non-authoritative: `start_fable_authority_daemon.py` now injects the newest passive pickup JSON into future AutoPilot launches unless `AUTOPILOT_REPO_READINESS_PICKUP` overrides, but the artifact carries `mode=advisory_only` / `authority_gate=false` and the default-off planner bridge renders it as planning context that cannot override owning handoffs, GitNexus impact checks, or measurement gates. The design lesson generalizes: a deterministic scorer can *seed* an agent improvement queue, but promotion to authority requires a separate protocol and operator gate. Sources: [repo-readiness-scorer.md](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **Operational blocker recorded: the `epyc-llama` GitNexus index is broken** — rebuild attempts repeatedly timed out on large backend translation units then crashed in the Node/NAPI parser. Per the handoff, do not edit the llama fork until the index is repaired (likely by narrowing `.gitnexusignore` for parser-hostile generated/backend files); this directly blocks the six P0 llama remediation items. Source: [repo-readiness-scorer.md](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer).


### New (2026-06-22, context-assembler + stack-change guard tooling cross-refs)

- **Two governance/assembly tools advanced.** The DCP context-assembler (`src/context_assembly.py`: budget-bounded iterative file discovery → AST codemap → token verify → slicing, with injectable ColGREP + file-reader backends) reached its first live A/B and recorded `hold` on a latency regression; see [context-management.md](context-management.md). The stack-change guard validator now enforces 27 rules across 13 consumer surfaces via the canonical `stack_change_pipeline.py check --run-promotion-gate` (174 tests pass, no waivers); see [knowledge-management.md](knowledge-management.md). Both are inference-free. Sources: [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [standardized-stack-update-pipeline-finalization.md](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization).

- **Session closeout is now codified as a local Codex skill.** The `/workspace/.claude/commands/wrap-up.md` routine has a Codex skill mirror at `/home/node/.codex/skills/wrap-up`: update progress reports, handoffs, handoff indices, relevant docs, README freshness warnings, wiki compilation, agent log, and per-repo local commits, then report hashes for manual push. The project command remains the source of truth when present; the skill makes "wrap up", "checkpoint", and `/wrap-up` phrasing durable across Codex sessions. [progress 2026-05-27](../progress/2026-05/2026-05-27.md)
- **GitNexus remains the required pre-edit blast-radius tool, but markdown/log/progress targets are usually not indexed symbols.** During the 2026-05-27 wrap-up, `gitnexus impact` on documentation targets returned `UNKNOWN` / `0 impacted`; that is expected for unindexed prose surfaces. For code changes, high/critical impact still requires explicit warning and scoping before edits. [progress 2026-05-27](../progress/2026-05/2026-05-27.md)
- **GitNexus provides single-query answers to dependency questions that currently cost 5-8 REPL turns.** When the coder modifies `_execute_turn()` in helpers.py, it has no awareness that 7 node classes call it, that it depends on 15+ helper functions, or that changing its return signature would break the entire graph. The `impact` tool answers this in one call with confidence-scored edges. Import-resolved calls score 0.90, same-file calls 0.85, fuzzy single-match 0.50, fuzzy multi-match 0.30. Tools default to `minConfidence=0.7` to exclude guesses, letting the agent distinguish "definitely calls X" from "might call X." [gitnexus-codebase-intelligence.md](../research/deep-dives/gitnexus-codebase-intelligence.md)

- **Context injection is strictly superior to tool calling for dependency awareness.** Five integration options were assessed, ranked by ROI: (1) MCP tool server -- zero Python code, 20 lines of config; (2) REPL tool wrappers -- 120 lines, follows existing registry pattern; (3) auto-inject context into prompts -- 150 lines, highest impact on code quality, feature-flagged; (4) pre-commit validation -- 50 lines, safety net for blast radius; (5) KuzuDB direct Python queries -- 200 lines, sub-millisecond queries, no Node.js runtime dependency. The recommended order is 2, then 3, then 4, then 5. Option 3 (auto-injection) represents the highest value because the model gets dependency context before it writes code, matching the "front-load intelligence" pattern analogous to prefix caching. [gitnexus-orchestrator-integration.md](../research/deep-dives/gitnexus-orchestrator-integration.md)

- **Confidence-scored edges enable graduated trust in refactoring.** The `rename` tool distinguishes graph-resolved edits (high confidence, apply automatically) from AST-search edits (lower confidence, flag for review). This graduated trust model maps directly to the orchestrator's cascading tool policy, where different trust levels govern different tool categories. [gitnexus-codebase-intelligence.md](../research/deep-dives/gitnexus-codebase-intelligence.md)

- **Leiden clustering on the call graph produces functional areas that can auto-generate skill files.** Each cluster gets cohesion and separability scores plus member symbols ranked by call density. The `--skills` flag generates SKILL.md files per cluster -- targeted context per functional area. This could replace manual agent role descriptions with data-driven ones that update automatically as code evolves. [gitnexus-codebase-intelligence.md](../research/deep-dives/gitnexus-codebase-intelligence.md)

- **Hybrid search (BM25 + semantic + RRF) with process grouping organizes results by execution flow.** The agent sees "MainREPLLoop: route -> validate -> fetchUser -> createSession" instead of 4 disconnected functions. Reciprocal Rank Fusion (k=60) merges BM25 keyword and semantic embedding results, then 1-hop graph expansion adds CALLS/IMPORTS neighbors. This pattern is directly applicable to the episodic memory retrieval, which currently uses FAISS alone -- adding BM25 lexical matching would improve retrieval for exact function/class name queries. [gitnexus-codebase-intelligence.md](../research/deep-dives/gitnexus-codebase-intelligence.md)

- **AST-based code review achieves 8.2x token reduction** over full-file review (intake-330). By analyzing AST diffs rather than raw text diffs, only semantically meaningful changes are reviewed. This is applicable to the autopilot's code mutation validation, where PromptForge proposes changes that need efficient review.

- **The LLM-Wiki pattern is now integrated.** The Karpathy-inspired pattern of structured knowledge compilation (intake-269, intake-277) has been adopted as the project's own wiki system, demonstrating the loop from research intake to implementation. [intake-269, intake-277, intake-321]

- **Tool output compression provides 60-90% token reduction per tool invocation.** Seven command handlers (pytest, cargo test, git status, git diff, git log, ls, build compilers) compress outputs before they enter the context window, layering before the existing `_spill_if_truncated()` mechanism. Feature-flagged as `tool_output_compression`. [tool-output-compression.md handoff]

- **Production agent skills require structured engineering workflows.** Intake-337 documents patterns for building agent skills in production: hypothesis-driven development, incremental deployment, structured testing, and version-controlled skill definitions. This aligns with the project's existing `.claude/skills/` and `agents/` architecture.

- **Integration test infrastructure for graph execution uses "real REPL, mock LLM" pattern.** 61 integration tests (2026-04-13) cover graph execution loop, node-level paths, observability, and API endpoints using a `GraphRunContext` factory fixture that assembles real `REPLEnvironment` (executing actual Python) with `MockLLMPrimitives` returning canned responses. `StubFailureGraph` and `StubHypothesisGraph` are real in-memory implementations (not `MagicMock`) to exercise the full protocol surface. Key design lesson: mock LLM responses must be wrapped in markdown code blocks to prevent `auto_wrap_final` or prose rescue from converting them to FINAL answers. This pattern enables testing the full orchestration loop independently of inference servers. [integration-test-coverage.md]

- **Risk-weighted coverage classification drives test prioritization.** The 100%-feasibility audit (2026-04-14) classified uncovered branches as must-test (recovery paths, parsing fallbacks, context-size selection) vs acceptable-gap (import fallbacks, portability branches). Staged floor raises follow test tranches rather than forcing blanket 100%. This methodology achieved 100% on all 10 seeding benchmark modules and all 7 enforced orchestrator slice files through 12 targeted tranches (A-L) with zero runtime behavior modifications. [integration-test-coverage.md, progress/2026-04-14]

- **Crawl4AI provides self-hosted deep page scraping for LLM consumption.** Async Playwright-based crawler (51K+ stars, Apache-2.0) with BM25 content filtering, local LLM extraction via Ollama, browser pool management, and Docker deployment. Selected over Firecrawl (108K+ stars) due to open-source-only infrastructure policy -- Firecrawl's cloud-first SaaS model and credit-based pricing conflict with self-hosted philosophy. Complements SearXNG (search aggregation) by handling JS-heavy pages and complex PDFs that WebFetch cannot process. Evaluation gated on post-AR-3 WebFetch failure rate data. [searxng-search-backend.md]

- **A server-side delegate primitive already exists in the orchestrator — provider-hosted "subagent" tools (OpenRouter intake-705) are a packaging of a pattern we have shipped, not a missing capability.** OpenRouter's `subagent` server tool lets a model delegate a self-contained task to a cheaper/faster worker mid-generation, with the nested call run server-side: the worker is pinned at configure time (model, instructions, nested server tools, `max_tool_calls` 1-25, `max_completion_tokens`, temperature, reasoning effort), isolated from the parent conversation (sees only `task_description`, keeps no memory between tasks), and bounded by a per-request task-execution cap. Our `src/api/routes/chat_delegation.py` (47 KB) already implements the same shape for the architect→specialist path: configure-time role pinning (`_valid_delegate_roles`, `_normalize_delegate_role`), per-request loop caps (`max_delegate_turns`, specialist time budget), and a re-entrance guard (`_get_delegation_depth`, `reentrant_depth`, max-loop reduction when a specialist escalates back to the architect). The genuine remaining delta to feature-mine is a **cost-aware capable→cheaper-worker delegation mode** — our delegation is capability-driven (architect→specialist by role), not cost-driven (expensive parent offloading to a cheaper worker to save tokens/latency). [confidence: verified — code-read of chat_delegation.py; OpenRouter SaaS = external] [intake-705, chat_delegation.py]

- **The child-LLM structured-return contract is SHIPPED for both batched fan-out and single-delegate REPL paths.** OpenRouter's subagent tool returns **free text with no JSON-Schema return contract** — exactly the gap intake-693 (RLM structured-output) flagged. The orchestrator first closed this for the fan-out path in epyc-orchestrator commit `18b5ceb` ("Validate batched child LLM schemas"): `combined_ops.py::_batch_llm_query` now accepts `schema=`, renders a per-child JSON-Schema contract preamble (`_render_child_schema_preamble`), validates each child response, and retries-with-errors (`_render_child_schema_retry_prompt`, `max_retries` capped to 2). Commit `6426dd4` then closed the single-delegate REPL path: `delegate(..., schema=...)` is opt-in, preserves raw string behavior without a schema, validates with the same `FINAL` answer helper, retries with explicit validation errors, and returns a JSON envelope carrying `valid`/`response`/`raw_response`/`attempts`. Parallel delegation still rejects `schema=` for now. Remaining work is native-tools sentinel/parity and cost-aware capable-to-cheaper delegation, not another child-schema patch. [confidence: verified — commits 18b5ceb/6426dd4, combined_ops.py + REPL tests] [intake-705 deep-dive, tool-use-eval-contract.md]

- **OpenRouter Fusion (intake-712/714) contributes three backend-agnostic tool-contract patterns worth porting even though the SaaS panel itself is unrunnable on EPYC.** Fusion packages Mixture-of-Agents (parallel panel → judge → outer-model synthesis) as a model-invoked server tool. The MoA mechanism is already covered (intake-601 OptiLLM, documented as degraded on llama.cpp for lack of `n` multi-sample), and the frontier-panel cost model is the opposite of EPYC's RAM/BW constraints — so the panel does not port. What ports cleanly: (1) a **typed judge schema** that does comparative analysis rather than concatenation (`consensus` / `contradictions` / `partial_coverage` / `unique_insights` / `blind_spots` as structured JSON); (2) **model-discretionary invocation** with a `tool_choice: "required"` override to force it; (3) **recursion-depth bounding** (one fusion call per turn, panel/judge cannot recursively re-invoke fusion, tracked via an `x-openrouter-fusion-depth` header). These are the right shape for an escalation/ensemble-aggregation tier feeding the gated P21.B method-selection axis. [confidence: external — OpenRouter SaaS docs, no published quality/latency/cost numbers] [intake-712, intake-714]

- **The model-stack single-source update pipeline is itself a tool surface: structured truth is compiled into generated contracts that every consumer reads, and launch/AutoPilot-resume/benchmark interpretation fail-closed on drift.** Stack-specific facts (shared models, HOT/WARM status, memory footprints, context windows, launch ports, q_scorer costs, role labels) are edited once in structured truth, compiled into generated model descriptors + `orchestration/derived/stack_priors.yaml`, then projected to ~13 consumer surfaces (27 scanner rules). The canonical entry point is `scripts/registry/stack_change_pipeline.py check [--run-promotion-gate]`; consumers keep generated priors primary with explicit, manifest-owned degraded fallbacks. Notable hardening: AutoPilot system-card rendering now **fails closed** (it refuses to fall back to a checked-in stale `system_card.md`, instead marking live role/port/tier/throughput facts unavailable and forbidding historical docs/memories/logs as stack truth) — the tooling enforces the measurement-trust-boundary rule that stale numbers must not gate decisions. [confidence: verified — stack_change_pipeline.py, validator commits 471a4d2/523cb02] [model-stack-single-source-update-pipeline.md, standardized-stack-update-pipeline-finalization.md]

- **Magika (intake-398, ICSE 2025, Apache 2.0) is a 1 MB byte-embedding MLP that outperforms libmagic on text-format discrimination, but is not_applicable to EPYC's pipeline.** Contrary to reviews describing it as a CNN, the model is a shallow MLP: three fixed 512-byte windows (beginning, middle, end) are embedded at the byte level into 128-dim vectors, reshaped, passed through two 256-d Dense+GELU layers, global max-pooled for size invariance, and classified over 200+ content types with per-class thresholds calibrated for 99% precision. Training set grew from 24 M to ~100 M samples (GitHub + VirusTotal). The threshold mechanism causes abstention (falls back to `txt`/`unknown`) when confidence is below per-class calibration point — this is how the paper reports 99% F1 without claiming that accuracy on all inputs. Cold-start on the EPYC host measured 225 ms (onnxruntime init dominates); amortized per-file latency is 2.8 ms (better than the paper's 5.77 ms, consistent with the hardware). libmagic is 5-8x faster per file and has <1 ms cold-start, but struggles with text-format discrimination (Python vs Ruby vs JS). **Not applicable to EPYC**: the orchestrator's document-ingestion corpus is a five-format, already-labeled set (arXiv PDF, GitHub MD, HTML, HuggingFace MD, user-uploaded PDF) where format is declared by URL pattern, HTTP Content-Type header, or file extension. No pipeline stage (`pdf_router.py`, `document_preprocessor.py`, `fetch.py`, `research.py`) requires generic filetype detection. A trivial extension-plus-4-byte-magic check has essentially zero false-positive rate on this corpus. Live measurement confirmed the JSON/JSONL confusion documented in external reviews: Magika classified a `.json` file as `jsonl` (JSONL is line-delimited JSON, a distinct format). Integration cost would be ~80 MB of transitive dependencies (onnxruntime) and 225 ms cold-start with no accuracy gain. Reconsider only if the pipeline begins ingesting truly arbitrary binary corpora (malware, forensic dumps, archives with unknown extensions). [confidence: verified — magika-filetype-detection.md deep dive, 2026-04-17]

## 2026-06-13 Update — Review And Governance Tools

- **Security-review is now a first-class skill scaffold.** The v1 skill uses STRIDE, OWASP Web/API Top 10, OWASP LLM Top 10 2025, and supply-chain checks, but only emits findings after exploit-path validation. This is the same anti-false-positive discipline as the eval tower: attacker capability, reachability, trust boundary, vulnerable sink, mitigation analysis, concrete impact, fix, and file/line evidence all have to pass. CI and slash-command wrappers remain deferred. Source: [security-review-skill.md](../handoffs/completed/security-review-skill.md).
- **External-source quarantine is now tooled, not only policy.** Root policy, safety-reviewer guardrail, research-intake rendering convention, warn-mode validator, and a synthetic canary landed. The orchestrator `web_research` path also wraps source-derived synthesis in `SOURCE-QUARANTINE` blocks with URL/retrieved/SHA metadata. Source: [frontier-f5-intake-injection-hardening.md](../handoffs/completed/frontier-f5-intake-injection-hardening.md).
- **Repo-readiness scoring gives agents a deterministic improvement queue.** The v1 scorer checks 45 criteria across 5 levels and 9 pillars using concrete artifacts. It should feed remediation planning only after humans decide which criteria matter; deterministic presence checks do not prove quality. Source: [repo-readiness-scorer.md](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer).

## Actionable for EPYC

### High Priority (immediate value)
1. **REPL tool wrappers for GitNexus** (Option 2) -- add 3 tools (`codebase_impact`, `codebase_context`, `codebase_changes`) to `orchestration/tool_registry.yaml` that shell out to `gitnexus` CLI. ~120 lines, integrates with existing registry pattern. Saves 3-5 REPL turns per coding task by front-loading dependency context.
2. **Auto-inject codebase context into prompts** (Option 3) -- when `_execute_turn()` builds the coder prompt, query GitNexus for target symbol context and inject alongside `gathered_context`. ~150 lines, feature-flagged behind `gitnexus_context_injection`. Highest single impact on coding agent quality.

### Medium Priority
3. **Pre-commit validation** -- wire `detect_changes` into the generation monitor. After the coder produces code, check blast radius against the graph before accepting. ~50 lines. Catches unintended side effects.
4. **BM25 + semantic hybrid search for episodic memory** -- the RRF fusion pattern from GitNexus is applicable to the FAISS-only episodic retrieval. Adding BM25 lexical matching via `rank_bm25` would improve retrieval for exact function/class name queries.
5. **Skill generation from clusters** -- run `gitnexus analyze --skills` on the orchestrator to generate data-driven skill files per functional cluster. Evaluate whether these can replace or supplement manual agent role descriptions.
6. **AST-based code review** (intake-330) -- integrate AST diff analysis into autopilot code mutation validation for more efficient review of PromptForge proposals.

### Lower Priority
7. **KuzuDB direct Python queries** (Option 5) -- eliminate Node.js subprocess overhead with native Python bindings to the GitNexus-built graph. ~200 lines, sub-millisecond queries. Pursue if subprocess latency (~50-500ms) becomes a bottleneck.
8. **Cross-repo graph** -- index all 4 EPYC repos into one graph to capture cross-repo dependencies (orchestrator -> llama.cpp binary paths, research -> orchestrator registry references).
9. **Re-indexing automation** -- add GitNexus re-indexing to `session_init.sh` with a HEAD sha staleness check. Current indexes go stale as code changes. Incremental re-indexing takes 2-5s.
10. **Crawl4AI deployment (post-AR-3, gated on WebFetch failure data)** -- if web_research sentinel data shows significant JS-heavy page fetch failures, deploy Crawl4AI Docker container alongside SearXNG. Apache-2.0, no API keys, local LLM extraction via Ollama. Evaluate as fetch backend for ColBERT reranker S5 pipeline.

### Known Issues
- `gitnexus impact` has a known segfault (exit 139) on some queries due to a KuzuDB native binding issue. `gitnexus context` is reliable. All calls must be wrapped in try/except with timeout.
- GitNexus license is PolyForm Noncommercial 1.0.0 -- fine for personal/research use, not for commercial distribution. If licensing becomes a constraint, the core patterns (tree-sitter + leidenalg + kuzu, all with Python bindings) can be reimplemented in ~500-800 lines.
- Disk usage: ~50MB per indexed repo (KuzuDB + HNSW index). All 4 repos total ~200MB.

## Crawl4AI — Self-Hosted Web Crawler for LLMs

Crawl4AI (intake-372, 51K+ GitHub stars, Apache-2.0) is a self-hosted async web crawler designed for LLM consumption. It fills the deep page scraping role that WebFetch cannot handle for JS-heavy pages and complex PDFs, complementing SearXNG which handles search aggregation.

Key capabilities: async Playwright-based crawling with browser pool management, BM25 content filtering for relevance, LLM extraction with local models (Llama 3, Mistral via Ollama integration), HTML-to-markdown conversion for LLM-ready output, and Docker deployment with no API keys required.

**Integration path**: Deploy as a Docker container alongside SearXNG. In the web_research pipeline, SearXNG finds URLs via search aggregation, Crawl4AI extracts page content for JS-heavy or dynamic pages where the current `WebFetch` tool fails. Also a candidate for the ColBERT reranker fetch step (colbert-reranker-web-research.md S5) where fetched pages need reliable content extraction.

**MCP integration**: Crawl4AI can be exposed as an MCP tool for Claude Code sessions, following the same pattern as the mcp-searxng bridge (intake-361). This provides an alternative to direct Python integration for agent workflows that need deep page scraping.

**Policy context**: Selected over Firecrawl (intake-364/365, 108K+ stars) due to the open-source-only infrastructure preference. Firecrawl's cloud-first SaaS model, credit-based pricing, and reduced self-hosted feature parity conflict with the project's self-hosted philosophy. Crawl4AI evaluation is gated on post-AR-3 web_research sentinel data: if WebFetch succeeds on >90% of pages, neither tool is needed short-term.

> Source: [SearXNG Search Backend](/workspace/handoffs/active/knowledge-pipelines.md#track-searxng-search-backend) -- intake-364/365/372, Crawl4AI Docker deployment, MCP integration, open-source-only policy

## 2026-06-15 Update — Tool Surfaces Became More Explicit

- **Security review is now a dedicated tool surface, not just an implied code-review habit.** The new skill scaffold runs STRIDE, OWASP, and supply-chain checks, but only records findings after exploit-path validation succeeds. Sources: [security-review-skill.md](../handoffs/completed/security-review-skill.md).
- **External-source quarantine is now enforced in tooling, not just policy prose.** The intake/rendering path now wraps source-derived synthesis in `SOURCE-QUARANTINE` blocks with provenance metadata and a warn-mode validator. Source: [frontier-f5-intake-injection-hardening.md](../handoffs/completed/frontier-f5-intake-injection-hardening.md).
- **Token-compression middleware now extends the existing tool-output pipeline.** The downstream MCP wrapper/compressor path landed as a token-reduction layer on top of the current tool registry rather than a behavior change, so the implementation principle remains "compress outputs before they enter context." Source: [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression).

## Open Questions

- Is the Node.js runtime dependency acceptable long-term, or should core patterns be reimplemented in Python? tree-sitter, leidenalg, and kuzu all have Python bindings. Estimated effort: ~500-800 lines.
- What is the right re-indexing cadence? Options: manual after major changes, session_init.sh at session start (recommended), post-commit hook (2-5s incremental).
- How should GitNexus context interact with the existing `gathered_context` in `_execute_turn()`? Additive injection (simplest) vs competitive replacement of grep-based gathering (more efficient but riskier).
- Can the Leiden cluster skill files replace manual agent role descriptions, or are they too granular for routing decisions?
- How does tool output compression interact with the Omega problem? If compressed tool outputs are more information-dense, they may improve REPL-mode accuracy on suites where tools currently hurt.
- What is the JS-heavy page failure rate with WebFetch in production web_research sessions? This determines whether Crawl4AI deployment priority should be elevated.
- Should the existing capability-driven `chat_delegation.py` gain a cost-aware mode where a capable parent offloads to a cheaper worker on token/latency grounds (the OpenRouter subagent delta)? What signal would gate the decision to delegate — predicted token cost, observed parent latency, or a routing-classifier confidence threshold?
- Should parallel delegation eventually accept `schema=` too, or is the current batched-query plus single-delegate coverage sufficient until a fan-out-heavy eval shows a remaining typed-return gap?
- Can a self-hosted, n-free escalation tier reuse Fusion's typed judge schema (consensus/contradictions/blind-spots) without the parallel-panel MoA cost model — e.g. a sequential judge over a small set of local-model candidates feeding P21.B?
- Should generated-contract fail-closed behavior (stack-summary unavailability rather than stale fallback) be generalized to other agent-facing context surfaces beyond the AutoPilot system card?
- How should dashboard steering affordances close the 28-GET/0-POST gap safely — guarded operator POST endpoints, or minimally copy-exact command chips (SIGTERM/pause/rewind) that keep execution in the operator's shell? Which actions, if any, are safe to expose behind a UI at all given the trust-boundary rules?
- Now that three of four repos score Autonomous/L5 on deterministic presence checks, what is the follow-on instrument that measures *quality* of those surfaces (the scorer explicitly certifies existence, not quality) — and should `L5.self_optimizing_loop` for epyc-root stay open until a loop with real promotion evidence exists?

## Related Categories

- [Agent Architecture](agent-architecture.md) -- tool implementation is a subsystem of the orchestrator's coding agents
- [Routing Intelligence](routing-intelligence.md) -- tool availability (e.g., web_search) can attenuate factual-risk scores in routing decisions
- [Memory Augmented](memory-augmented.md) -- hybrid search pattern (BM25 + semantic + RRF) applicable to episodic memory retrieval
- [Context Management](context-management.md) -- tool output compression is an upstream compression layer complementary to session-level context folding
- [Search & Retrieval](search-retrieval.md) -- Crawl4AI complements SearXNG search aggregation with deep page content extraction

## Source References

- [GitNexus codebase intelligence](../research/deep-dives/gitnexus-codebase-intelligence.md) -- 8-phase indexing pipeline, 7 MCP tools, hybrid search (BM25+semantic+RRF), Leiden clustering, confidence-scored edges, process-grouped results
- [GitNexus orchestrator integration](../research/deep-dives/gitnexus-orchestrator-integration.md) -- 5 integration options ranked by ROI, context injection > tool calling insight, re-indexing strategy, KuzuDB direct query path
- [corpus-augmented-prompt-lookup-revalidation.md](../handoffs/completed/corpus-augmented-prompt-lookup-revalidation.md) -- 2026-07-03 A10 registry-loading repair, role-level corpus gate, structured evidence logging, and offline health-probe result for the local code corpus
- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) -- 7-handler output compression (60-90% savings), feature-flagged, layered before spill mechanism
- [repl-turn-efficiency.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency) -- frecency file discovery, combined operations, contextual suggestions for REPL efficiency
- [intake-269](https://github.com/nvk/llm-wiki) nvk/llm-wiki -- Claude Code plugin for LLM-compiled knowledge bases (adopt_patterns, high relevance)
- [intake-277](https://github.com/NousResearch/hermes-agent/pull/5100) Hermes Agent PR#5100 LLM Wiki Skill -- Karpathy pattern for structured knowledge compilation (already_integrated)
- [intake-321](https://github.com/forrestchang/andrej-karpathy-skills) Karpathy-Inspired Claude Code Guidelines -- CLAUDE.md plugin pattern (already_integrated)
- [intake-330](https://github.com/tirth8205/code-review-graph) code-review-graph -- AST-based code review with 8.2x token reduction over full-file review (worth_investigating)
- [intake-337](https://github.com/addyosmani/agent-skills) Agent Skills -- production engineering workflows for AI coding agents (worth_investigating)
- [intake-340](https://github.com/Kohei-Wada/taskdog) Taskdog -- task management with schedule optimization (not_applicable)
- [Integration Test Coverage](/workspace/handoffs/active/engineering-hygiene-backlog.md#track-integration-test-coverage) -- 61 integration tests with real REPL + mock LLM pattern, GraphRunContext factory, risk-weighted coverage classification
- [Progress 2026-04-14](/workspace/progress/2026-04/2026-04-14.md) -- Coverage tranches A-L (sessions 2-20), 100%-feasibility audit methodology, seeding control-plane characterization
- [SearXNG Search Backend](/workspace/handoffs/active/knowledge-pipelines.md#track-searxng-search-backend) -- intake-372 Crawl4AI (self-hosted web crawler, Apache-2.0, Docker deployment, MCP integration path), intake-364/365 Firecrawl (deferred: cloud-first SaaS)
- [pi-agent-core deep-dive](../research/deep-dives/pi-agent-core-stateful-ts-runtime.md) -- 2026-04-26 (intake-473). `beforeToolCall` / `afterToolCall` hook surface with field-replace semantics and throw-isolation: composable middleware for tool-output post-processing without each layer knowing about the others. Maps to `tool-output-compression.md` Phase 3d (compression as middleware) and `handoffs/completed/meta-harness-optimization.md` (code-mutation safety gates). Per-tool `executionMode` override + batch-falls-back-to-sequential rule for mixing exclusive-access tools with concurrent ones. Terminate-unanimous-batch rule for clean early-exit semantics. Verdict: adopt_patterns.
- [Magika deep dive](/workspace/research/deep-dives/magika-filetype-detection.md) -- intake-398; Google AI content-type detector (ICSE 2025, Apache 2.0); byte-embedding MLP architecture; 225 ms cold-start, 2.8 ms/file on EPYC; not_applicable — no pipeline stage requires generic filetype detection on EPYC's five-format corpus
- [intake-705](https://openrouter.ai/docs/guides/features/server-tools/subagent) OpenRouter Subagent server tool -- provider-hosted nested-model delegation: configure-time worker pinning, stateless scoped task isolation, per-request execution cap, free-text returns (no schema). adopt_patterns; SaaS = external. Maps to the orchestrator's existing `chat_delegation.py` server-side delegate; remaining delta = cost-aware capable→cheaper-worker mode
- `src/api/routes/chat_delegation.py` (epyc-orchestrator) -- existing server-side delegate primitive: configure-time role pinning (`_valid_delegate_roles`/`_normalize_delegate_role`), per-request loop caps (`max_delegate_turns`, specialist time budget), re-entrance guard (`_get_delegation_depth`, `reentrant_depth`). [confidence: verified — code-read]
- epyc-orchestrator commits `18b5ceb` "Validate batched child LLM schemas" and `6426dd4` "Add schema validation for single delegates" -- `combined_ops.py::_batch_llm_query` and `delegate(..., schema=...)` now cover the batched and single-delegate REPL child-return contracts; parallel delegation still rejects `schema=`. [confidence: verified — code + tests/unit/test_combined_ops.py / REPL tests]
- [intake-712](https://openrouter.ai/fusion) / [intake-714](https://openrouter.ai/docs/guides/features/server-tools/fusion) OpenRouter Fusion server tool -- model-invoked Mixture-of-Agents (panel→judge→outer); portable backend-agnostic patterns = typed judge schema (consensus/contradictions/partial_coverage/unique_insights/blind_spots), model-discretionary invocation with `tool_choice:required` override, recursion-depth bounding (`x-openrouter-fusion-depth`). adopt_patterns; SaaS frontier panel = external; MoA itself already covered by intake-601 OptiLLM
- [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) -- 2026-07-05 week-run repair: REPL-pinned tool-sentinel prompt contract now asks for executable tool calls; numeric-param normalization and structured skip outcomes keep the harness from silently no-oping
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- 2026-07-05 live state: planner-turn StrategyStore hints remain active, W8 is still the remaining blocker, and the repaired harness is running current code at PID `2370903`
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [standardized-stack-update-pipeline-finalization.md](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization) -- structured-truth → generated-contract → consumer-validation → fail-closed-on-drift tooling; `scripts/registry/stack_change_pipeline.py check [--run-promotion-gate]`; AutoPilot system-card fail-closed (523cb02); ~13 consumer surfaces / 27 scanner rules
- [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05) -- 2026-07-05 audit of both control loops + both dashboards: liveness-vs-outcome verdict, 28-GET/0-POST steering gap, dead v6 `/slots` reads, freshness-registry gaps, phased remediation roadmap with Phase-1 fixes landed (outcome KPIs `45c118b8`, phase-health outcome blockers `18c71bcc`, `LocalPlannerProvider` `7036630c`, enforced spend breaker `03dfac45`)
- [2026-07-05-dashboard-hub.md](../progress/2026-07/2026-07-05-dashboard-hub.md) -- project dashboard hub build: stdlib server :8100 as managed service, handoff kanban, git-seeded timeline, backlog snapshot, kernel-R&D Phase-3 page reading the `kernel_store.py export` contract; 15 adversarial-review defects fixed, 32 tests
- [2026-07-05-dashboard-recency-and-blocked-routing.md](../progress/2026-07/2026-07-05-dashboard-recency-and-blocked-routing.md) -- card-recency `activity = max(updated, git, wip) → created` pattern, widened `_is_blocked_status()` routing (Blocked 0→5), post-commit/merge/checkout hook installer; 50/50 tests
- [2026-07-05-orchestrator-dashboard-live-tps.md](../progress/2026-07/2026-07-05-orchestrator-dashboard-live-tps.md) -- v6 `/slots`-cutover migration completion on :8000: chunk-span `tps_live`, completed-task tok/s carried from `task_completed` telemetry, per-role `live_tps`, `tap_` SSE prefix dispatch with reverse-grep body recovery
- [repo-readiness-scorer.md](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer) -- full scorer lifecycle 2026-06-13 → 2026-07-05: L2→L5 portfolio trajectory, remediation queue 49→13, passive pickup non-authority contract, launcher injection, llama GitNexus-index blocker
- [repo-readiness-2026-07-05.md](../progress/2026-07/repo-readiness-2026-07-05.md) / [repo-readiness-remediation-2026-07-05.md](../progress/2026-07/repo-readiness-remediation-2026-07-05.md) -- current generated artifacts: portfolio Autonomous/L5, epyc-llama L3 with six P0 L4 gaps, 13-item advisory queue
- [progress 2026-07-04](../progress/2026-07/2026-07-04.md) -- tool-sentinel activation telemetry: `gate3_tool_telemetry.py` hard PASS (`get_eval_secret=7`, no-tool isolation clean), API/daemon env-sync gap and reload fix, StrategyStore planner-tool boundary verification, BSV observe tool-evidence fold-in (`c7590be6`)
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- 2026-09-14 noninf sweep (RTG-02): the `ToolRegistry._invocation_log` contract — process-global, bounded diagnostic ring, `get_invocation_log()` off-limits to request-scoped modules, `clear_invocation_log()` explicitly not a per-request mechanism
- [progress 2026-09-14 (noninf backlog)](../progress/2026-09/2026-09-14-noninf-backlog.md) -- session record for the registry change, the `ast` guard and its four pre-fix call sites
- `epyc-orchestrator` `d65a4e93` / `b69bda61` -- registry ring bounding + re-documentation, request-local `REPLEnvironment._invoked_tools` telemetry, idempotent work sanitization. [confidence: verified — code + 25 new unit tests]

## markdownfs (mdfs) — agent-shaped MCP workspace as ETD candidate environment (2026-04-30)

**TL;DR**: intake-520 (subramanya1997/markdownfs, MIT) ships an in-memory concurrent markdown VFS in Rust with MCP server, Git-style versioning, and multi-user permissions. **NOT a substrate change for the EPYC stack** (we already have Git + KB-RAG + GitNexus over the same markdown corpus), but it is **exactly the shape of MCP-tool ecosystem the agent-world ETD species (AW-1) is meant to discover**.

### Tool surface

Ten MCP tools span four categories:

| Category | Tools |
|----------|-------|
| FS ops | `read`, `write`, `delete`, `move` |
| Directory ops | `list`, `create` |
| Search | `grep`, `glob` |
| Version control | `commit`, `log`, `revert`, `status` |

Complete tool surface with a clear verifiable-reward axis: versioned state + permission checks. Commit hashes + permission errors are deterministic ground truth — well suited to `agent-world-env-synthesis.md` AW-3 difficulty-band tagging.

### Key technique

Agent-shaped MCP workspace with content-addressable Git semantics and explicit `addagent` user class for user-to-agent permission delegation. `tokio Arc<RwLock<DbInner>>` single concurrent core fronted by CLI / REST / MCP. Atomic bincode persistence.

### Caveats (revised post-deep-dive 2026-04-30)

- **MCP server runs as `uid=0` root with NO per-user authentication** (documented in the project's own `docs/mcp-guide.md`: *"All MCP operations run as root (uid=0, gid=0). There is no per-user authentication within the MCP protocol — the agent has full access"*). The wheel/agent-token/chmod permission model is HTTP-only. The "user-to-agent permission delegation" framing in the project README is aspirational at the MCP boundary; the project's own `docs/demo-readiness.md` lists "agent-scoped MCP auth" as a known follow-up, not a feature.
- **Single-writer per `state.bin`**: CLI + HTTP + MCP cannot share a workspace concurrently — multi-process must funnel through the HTTP server. The "shared durable memory across agents" framing is not implemented as advertised.
- **The "~102.8× speedup over native FS" headline IS reproducible** (real 1,035-line `tests/perf_comparison.rs`) but methodologically biased: native FS in the bench uses `std::env::temp_dir()` which is `/tmp` = tmpfs (RAM) on Linux, so both sides are RAM. The number measures kernel VFS + syscall overhead saved (per-call dentry/inode/syscall round-trip vs in-process `BTreeMap` mutation), NOT in-memory-vs-disk. Per-op character: hot-cat 100–1000×, touch/stat 50–500×, large writes 2–5×, grep/find 3–20×. **Irrelevant for any LLM-inference-bound workload** — FS syscalls are nowhere near saturated at agentic cadence.
- **Pivot history visible in commit log**: 2026-04-29 commits removed the "remote workspace stack" and "Cloudflare deployment path" 24h after they landed. 8 commits total, 17 days old, single author, no published releases, MIT in README but absent from `Cargo.toml`. Active scope-finding from cloud product to local agent workspace.
- Hard ceilings: 10 MB max file, 1 M max inodes, 256 max depth, 5 s / 100-write auto-save crash window.
- Engineering quality is unusually HIGH for a 17-day single-author project — 239 tests, 4.76 s release-mode perf suite, 17.5 KB self-audit doc (`docs/verification-report.md`) caught 1 bug + 6 doc/reality mismatches and fixed each in-tree. Above the typical solo Rust toy quality bar; not enough on its own to flip adoption-risk.

### Patterns worth borrowing — independent of mdfs adoption

The deep-dive surfaced three patterns from `mdfs/docs/` that have value for EPYC even though we will not adopt mdfs as a dependency.

- **Pattern A — `/runs/<run-id>/` markdown artifact bundle** (from `docs/execution-roadmap.md`): per-run reserved directory of `prompt.md` / `command.md` / `stdout.md` / `stderr.md` / `result.md` / `metadata.md` / `artifacts/`. Clean human-reviewable companion to our JSONL journals for autopilot AR-3 trial bundles, env-synth-coordinator outputs, or HALO trace artifacts. Schema-only borrow.
- **Pattern B — "filesystem truth + derived vector index" with on-write/on-commit/on-revert reindex** (from `docs/semantic-index.md`): independently corroborates `internal-kb-rag.md` K1–K7 architecture. Heading-aware chunking, FS-canonical with derived vector DB, breadcrumb-shaped retrieval results. De-risks our retrieval design — we are not on a private architectural branch.
- **Pattern D — typed Agent identity with `addagent` + token-once-shown-then-SHA256-hashed**: cleaner identity model than our current implicit-trust pattern. Note that mdfs's own implementation of this is incomplete (does not extend to MCP); the pattern is portable, the implementation is not.

### Do NOT do

- **Do NOT adopt as substrate** for `wiki/` or `handoffs/` corpus — that role is already filled by Git + the planned ColBERT KB-RAG (`internal-kb-rag.md`). Single-writer constraint + single-author project + just-pivoted scope make adoption strictly net-negative.
- **Do NOT cite the 102.8× number as a perf prop** for EPYC use cases — the framing is misleading for any LLM-inference-bound workload.

### Concrete (non-blocking) actions

- When `agent-world-env-synthesis.md` AW-6 bootstrap runs the 48-hour discovery sweep, include `mdfs-mcp` as a candidate MCP endpoint. Tasks against a versioned markdown VFS with permissions are inherently verifiable (commit hashes are deterministic ground truth) — well suited to AW-3 difficulty-band tagging. Note the MCP-as-root caveat in AW-4 SafetyGate scoring.
- Treat `docs/semantic-index.md` as Pattern B corroboration in `internal-kb-rag.md` design notes.

### Watch signals (would lift relevance)

- Per-user MCP auth landing in mdfs (the project's own demo-readiness doc lists it as imminent) → relevance to medium.
- AWS S3 Files / mdfs / similar tools consolidating into a recognizable "agent workspace" product category → implications for `hermes-outer-shell.md` positioning.
- First published release / second contributor / run-records phase landing → adoption-risk improves.

### Sources

- [intake-520](https://github.com/subramanya1997/markdownfs) markdownfs (mdfs) — Rust, MIT, v0.2.0, 17 days old
- [Deep dive](../research/deep-dives/markdownfs-rust-mcp-vfs.md) — full source-and-docs read with corrections
- [`handoffs/active/benchmark-suites.md`](../handoffs/active/benchmark-suites.md#track-agent-world-env-synthesis) — Research Intake Update 2026-04-30 (markdownfs) and deep-dive integration

## DeepSeek-TUI snapshot store — subprocess-only git port recipe (2026-04-30)

**TL;DR**: intake-508 (Hmbown/DeepSeek-TUI, Rust, closed-API-only) ships a snapshot/rollback mechanism worth lifting as a Python port (~30 LoC, subprocess-only). See [agent-architecture.md § DeepSeek-TUI vocabulary + snapshot-store port recipe](agent-architecture.md) for the full pattern. Highlights for tool-implementation:

- **Storage layout**: `~/.deepseek/snapshots/<project_hash>/<worktree_hash>/.git`. Two-tier FNV-1a path hash strips `.worktrees/<name>` so sibling worktrees share a snapshot project while branches stay isolated.
- **Init**: `git init --quiet <parent_dir>`. Not a clone, not a hardlink, not a worktree-add.
- **Per-call invariant**: every `git` invocation passes both `--git-dir` and `--work-tree` → immune to cwd surprises, forecloses accidental `.git` mutation. Cleaner than a shadow clone.
- **Workspace-only**: snapshots are workspace-files-only. Conversation/session state persists separately. If we promise users "session rollback", we MUST also serialize and restore conversation state.
- **Port recipe**: `subprocess.run(["git", "--git-dir", g, "--work-tree", w, "add", "-A"])` then `write-tree`/`commit-tree`/`update-ref`/`checkout`. Language-agnostic.

### Sources

- [intake-508](https://github.com/Hmbown/DeepSeek-TUI) DeepSeek TUI (Rust)
- [`handoffs/completed/hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) Research Intake Update 2026-04-30 — full pattern audit

## Cross-runtime SKILL.md installer pattern is the going default (2026-04-30)

**TL;DR**: intake-509 (mattpocock/skills, MIT) is the second cross-runtime SKILL.md installer collection in our index after intake-450 (veniceai/skills). Both distribute via `npx skills@latest add ...` targeting multiple coding-agent runtimes from one source repo. **Confirms the pattern is the going ecosystem default, not a one-off.**

### Pocock-specific patterns worth lifting

- **`/setup-matt-pocock-skills`** — per-repo bootstrap config skill that records issue-tracker, label vocabulary, and docs paths the other skills consume. Concrete reference for the `scripts/hermes/skills/` per-repo configuration story.
- **`/write-a-skill`** — meta-skill codifying progressive disclosure and bundled-resource conventions for new skills. Pairs with veniceai's authoring rubric for a unified `SKILL TEMPLATE.md` we've been planning.

### Action

Adopt the `/setup-X-skills` per-repo config-bootstrap shape when we wire `scripts/hermes/skills/`. Calibrated for TypeScript app development, not CPU inference — runtime guidance does not transfer; pattern shape does.

### Sources

- [intake-509](https://github.com/mattpocock/skills) Skills For Real Engineers
- intake-450 — veniceai/skills (sibling cross-runtime SKILL.md authoring rubric)
- [`handoffs/completed/hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) Research Intake Update 2026-04-30 — installer pattern adoption note

## GitNexus CLI-only operational posture (2026-05-22)

**TL;DR**: Fresh agent sessions chronically struggled to use GitNexus because the CLI was not on PATH, `CLAUDE.md` referenced MCP tool names (`gitnexus_impact({...})`) with no MCP server registered, and the skill SKILL.md files were nested one level too deep for the Skill-tool discovery scanner. Settled on **CLI-only posture with `<!-- gitnexus:keep -->` bloat protection + a `--skip-skills` analyze wrapper** across all 5 repos (epyc-root, epyc-orchestrator, epyc-inference-research, llama.cpp, llama.cpp-experimental). MCP integration deliberately declined — the team's `Bash(gitnexus:*)` permission shows the CLI was always the intended path.

### Diagnosis (3 compounding causes)

- **No CLI on PATH.** `which gitnexus` exited 127. Only ephemeral `npx` caches existed under `~/.npm/_npx/` and one (`5e786f48223a616c`) was corrupted with an `ENOTEMPTY` rename error on `brace-expansion`. Fix: `npm install -g gitnexus@1.6.5` → `/usr/local/share/npm-global/bin/gitnexus` (already on PATH).
- **MCP-syntax in agent files with no MCP server registered.** The auto-generated `CLAUDE.md` and `AGENTS.md` gitnexus blocks instructed agents to call `gitnexus_impact({target, direction: "upstream"})`, `gitnexus_detect_changes()`, `gitnexus_query({query})`, `gitnexus_context({name})`, and `gitnexus_rename(...)` — none of which exist as Claude Code tools unless `.mcp.json` includes a `gitnexus` MCP server. None of the repos had one.
- **Skill SKILL.md nested one level too deep.** Upstream's `installSkills()` writes to `.claude/skills/gitnexus/<name>/SKILL.md`. The Skill-tool discovery scanner reads `.claude/skills/<name>/SKILL.md` (one level deep), so the 6 `gitnexus-*` skills never surfaced in the available-skills list.

### Bloat protection via upstream's `<!-- gitnexus:keep -->` marker

`gitnexus analyze` rewrites the `<!-- gitnexus:start --> ... <!-- gitnexus:end -->` block in both `CLAUDE.md` and `AGENTS.md` to a 43-line MCP-style template on every run (epyc-inference-research's pre-fix block had grown to 77 lines from prior hand-customization). Source-code inspection of the installed package (`/usr/local/share/npm-global/lib/node_modules/gitnexus/dist/cli/ai-context.js`) revealed an upstream-supported escape hatch: if `<!-- gitnexus:keep -->` is present on its own line inside the block, upstream preserves the user-authored content and only refreshes the stats line (regex `^Indexed as \*\*name\*\* \(...\)`). Adopted across the 3 active code repos; CLAUDE.md blocks now ~22 lines, AGENTS.md blocks now ~18 lines.

### Skill layout: flat + `--skip-skills` wrapper

Flattened `.claude/skills/gitnexus/gitnexus-*/SKILL.md` → `.claude/skills/gitnexus-*/SKILL.md` so all 6 skills (`gitnexus-cli`, `gitnexus-debugging`, `gitnexus-exploring`, `gitnexus-guide`, `gitnexus-impact-analysis`, `gitnexus-refactoring`) auto-surface in the Skill tool list. Upstream `gitnexus analyze` would re-nest them on next run, so each repo now ships `scripts/gitnexus-analyze.sh` wrapping `gitnexus analyze --skip-skills "$@"` — this is the canonical re-index entry point. The lean CLAUDE.md/AGENTS.md text explicitly warns: *"`scripts/gitnexus-analyze.sh` — NOT bare `gitnexus analyze`."*

### Verification

Ran the wrapper twice on epyc-root (stale at `17e43ca`, head at `00d2c80`). Block remained lean, stats line refreshed (`19925 → 19967 → 19966` symbols), nested `.claude/skills/gitnexus/` did not re-appear. Skill list confirmed all 6 `gitnexus-*` skills surfaced. Behavior identical for CLAUDE.md and AGENTS.md.

### Patterns worth re-using

- **`<!-- gitnexus:keep -->` as a template invariant.** Any upstream-managed block that supports a keep-style escape hatch is the right place to land project-specific lean text without forking the tool. Worth checking other auto-managed blocks (linters, formatters, generated docs) for similar mechanisms before fighting their default output.
- **Wrapper scripts as the canonical CLI entry point.** When the upstream binary has multiple subtly-wrong defaults (re-nesting skills, re-bloating templates, fetching when offline), the cheapest fix is a `scripts/<tool>.sh` wrapper that hardcodes the safe flags + a doc line in CLAUDE.md that warns against the bare command. Easier than vendoring the tool, easier than hooking the post-tool-use phase.
- **Skill auto-discovery's one-level rule is load-bearing.** When the harness's Skill tool list determines whether a skill is even reachable, the on-disk layout MUST match the scanner — vendor bundles that nest a level deeper (`.claude/skills/<vendor>/<name>/`) silently disappear from the agent's available actions. Flatten on install or symlink.
- **Bloat protection requires a 3-layer fix, not just one.** (a) Mark the block as user-owned (`keep` marker). (b) Make the canonical re-run wrapper carry the safe flags. (c) Document in agent files that the wrapper is the canonical command. Skipping any layer = re-bloat on the next session.

### Sources

- [`progress/2026-05/2026-05-22.md`](../progress/2026-05/2026-05-22.md) Session 4 — full diagnosis, verification, and per-repo commit table
- `memory/feedback_gitnexus_bloat_protection.md` — operational rule: never bypass the wrapper, never strip the keep-marker
- `memory/project_gitnexus_cli_only_setup.md` — full setup notes (global install, flat skills, wrapper, posture rationale)
- Upstream source: `/usr/local/share/npm-global/lib/node_modules/gitnexus/dist/cli/ai-context.js` — `upsertGitNexusSection` keep-marker logic (lines ~174–200)

## Understand-Anything — code-intelligence cohort entry (2026-05-27)

**TL;DR**: intake-625 ([Lum1104/Understand-Anything](https://github.com/Lum1104/Understand-Anything), MIT) is a multi-IDE plugin (Claude Code / Cursor / Copilot / Codex) that converts codebases + markdown corpora into interactive knowledge graphs via a hybrid Tree-sitter + LLM pipeline. It directly overlaps with **GitNexus (intake-151, in production)**, **code-review-graph (intake-330)**, and **Repo Prompt CodeMaps (intake-573)**. After a full-clone audit at commit `26edf61`, the verdict is `worth_investigating` — **adopt three deterministic patterns as design references, do NOT install the plugin, do NOT swap GitNexus.**

### What the plugin is, mechanically

- 9 specialized agents (README says 5) orchestrated by an 844-line `SKILL.md` running 7 phases: SCAN → BATCH → ANALYZE → ASSEMBLE-REVIEW → ARCHITECTURE → TOUR → REVIEW → SAVE.
- 10 first-class Tree-sitter languages (TypeScript, JavaScript, Python, Go, Rust, Java, Ruby, PHP, C/C++, C#); regex-fallback for PowerShell / Bash / Batch / Swift / Kotlin.
- Louvain community detection on the import graph batches files (`MAX_COMMUNITY_SIZE=35`, `MIN_BATCH_SIZE=3`); 5 concurrent `file-analyzer` subagents dispatch per batch.
- Incremental update via `git diff <lastCommitHash>..HEAD --name-only` + fingerprint-based change detection (cheap steady-state).
- TypeScript implementation: 16 340 LOC prod / 13 034 LOC tests (0.80 ratio, 44 test files).

### Patterns worth lifting (as design references, not as code dependency)

- **A. LLM-annotation layered on Tree-sitter structural truth.** `agents/file-analyzer.md:15` enforces a strict two-phase split: deterministic `extract-structure.mjs` (334 LOC) produces functions/classes/imports/exports/size/complexity *first*; the LLM then annotates the **skeleton + source** with summary, tags, semantic edges. A `merge-batch-graphs.py` canonicalizer normalizes IDs and drops orphans after the LLM. Application target: KB-RAG chunking — feed skeleton to the annotator, not raw source. Cheaper, less drift.
- **B. Dependency-ordered guided-tour generation.** `agents/tour-builder.md` Phase 1 is a deterministic graph-topology script: fan-in / fan-out rankings, explicit entry-point scoring rubric (`README.md` at root = +5, `main.{ts,py,go,rs,...}` = +3, root/one-deep = +1, high-fan-out top-10% = +1, low-fan-in bottom-25% = +1), BFS-with-depth-bands from the top entry point, bidirectional-cluster detection. The LLM only writes narrative around the computed topology. Application targets: handoff-index reading order; query-time context expansion over the `[[wiki-link]]` graph.
- **C. Code → business-domain mapping schema.** `agents/domain-analyzer.md` ships a `domain → flow → step` 3-level hierarchy with `flow_step.weight` as monotonic ordering in [0,1] and `step.filePath + lineRange` as round-trip anchor. Schema is well-specified; caveat — UA leaves the anchor as a soft prompt rule. If lifted, enforce at write time.

### Why not adopt UA itself (4 gates, 0 currently met)

- **Sustainability gate fails.** 547 commits / 30 contributors in 10 weeks, but Lum1104 = 83% (377+58+18 across two email aliases); second-largest contributor = 9 commits (1.6%). No CHANGELOG. Commit-rate tapering 60→8/wk over the last six weeks reads as one person's enthusiasm curve, not a maintained team.
- **Stability gate fails.** No API/schema-stability commitment for `knowledge-graph.json` / `domain-graph.json`.
- **Empirical gate fails.** Zero third-party-published full-rebuild + incremental benchmarks on >1k-file repos. 39 127 ★ in 10 weeks = novelty hype, not measured value (memory: `feedback_credibility_from_source_not_readme`).
- **Cost characterization.** Full rebuild on ~500-file repo ≈ 33 file-analyzer dispatches × 5 concurrent → low-hundreds to low-thousands of cents per full index. GitNexus is zero-LLM on both full and incremental, seconds-to-minutes regardless of size.

### Patterns NOT worth lifting

- **The 9-agent decomposition itself.** No published ablation comparing 1-agent vs 9-agent quality; reads as natural-LLM-style framing of orthogonal concerns. The repo's own count is unstable (README says 5, repo ships 9).

### Revisit-trigger (earliest 2026-08)

Requires **all four** of: (1) internal pull from `internal-kb-rag.md` for guided-onboarding or code→domain mapping that current K1–K10+K11 doesn't cover; (2) sustained second-committer ≥30 commits / ≥60 days; (3) CHANGELOG.md + written schema-stability commitment; (4) third-party-published full-rebuild + incremental benchmark on >1k-file repo.

### Sources

- [`research/deep-dives/2026-05-27-understand-anything-vs-gitnexus.md`](../research/deep-dives/2026-05-27-understand-anything-vs-gitnexus.md) — full audit + adoption thesis vs four user statements
- [`research/intake_index.yaml`](../research/intake_index.yaml) intake-625 — entry with deep_dive cross-link, refined verdict_justification, contradicting_evidence
- [`handoffs/active/knowledge-pipelines.md`](../handoffs/active/knowledge-pipelines.md) Research Intake Deep-Dive — 2026-05-27 section — gated lift-not-fork shopping list for Patterns A+B
- [`handoffs/completed/meta-harness-optimization.md`](../handoffs/completed/meta-harness-optimization.md) Research Intake Update — 2026-05-27 — explicit do-not-lift record for the 9-agent decomposition

## Wrap-up and index-hygiene guardrails (2026-05-27)

The manual `$wrap-up` routine is the controlled cadence for broad index pruning. Active indices track outstanding TODOs only, but pruning should happen during wrap-up rather than mid-campaign so status changes are reviewable and logged. The 2026-05-27 hygiene audit also tightened the archive rule: a handoff cannot be archived unless it is not a live reference target and its acceptance criteria are met as written.

Practical patterns:

- Prefer dereference/trim over archive when open work remains; move completed chronology into progress logs.
- If a direct domain index would otherwise hide a pending trim, add a short hygiene note in the affected index or handoff until the trim lands.
- Never mark flag-implemented work complete if the behavioral default in the acceptance criteria is still pending operator decision.
- Separate owner-refresh queues from direct edits: stale handoffs needing owner judgment should be logged, not silently rewritten.

Sources: [`handoffs/completed/handoff-backlog-hygiene-audit.md`](../handoffs/completed/handoff-backlog-hygiene-audit.md), [`handoffs/completed/launcher-numa-mode-gating.md`](../handoffs/completed/launcher-numa-mode-gating.md), [`progress/2026-05/2026-05-27.md`](../progress/2026-05/2026-05-27.md).

## Split-repo validator and wrap-up tool updates (2026-05-28)

The root governance validators now reflect the split-repo layout instead of assuming all code lives under epyc-root. `validate_doc_drift.py` resolves `epyc-orchestrator` through `repos/epyc-orchestrator`, `/workspace/repos/epyc-orchestrator`, or `EPYC_ORCHESTRATOR_REPO`, reads `PORT_MAP` from `scripts/server/stack_manifest.py`, and only requires a Makefile when root `CLAUDE.md` actually documents `make` targets. `validate_agents_references.py` no longer scans the archived `agent-files-refactor-complete` handoff as if it were active, and the CLAUDE accounting helper now requires only the root `CLAUDE.md` governed baseline.

The wrap-up command and Codex wrap-up skill were updated together so handoff compaction behavior is consistent across Claude and Codex surfaces. The important tooling semantics: compaction is manual-wrap-up-only; the trigger is first-screen readability, not line count; partial splits create or extend a sibling while editing the active handoff in place; repeat compactions update the newest sibling's date stamp; and wrap-up output must include a `## Index pruning / handoff compaction` table when any split/prune/archive happened.

Sources: [`scripts/validate/validate_doc_drift.py`](../scripts/validate/validate_doc_drift.py), [`scripts/validate/validate_agents_references.py`](../scripts/validate/validate_agents_references.py), [`wrap-up.md`](../.claude/commands/wrap-up.md), [`progress/2026-05/2026-05-28.md`](../progress/2026-05/2026-05-28.md).

## Incremental Update — 2026-10-05: Tested shell and API contracts

The reviewed `/v1` implementation now admits before streaming: capacity denials return HTTP 503
with constant 5000 ms retry headers, residual SSE denial text is retryable, and upstream faults
retain 502. The actual pinned SDK and OpenCode retry implementation exercise both retry paths.
MCP chat runs asynchronously with cancellation and monotone progress; a virtual 90-second call
survives the client's 60-second reset-on-progress timeout. Enabled templates require at least
125000 ms. Session end signals and the existing idle TTL release state with distinct provenance.

Image requests explicitly refuse unsupported non-null sampling controls with 422 before dispatch.
Direct requests with REPL disabled refuse tools requiring its executor; client-executed tools remain
valid. Explicit kernel paths avoid eager production-store discovery, and fresh graph imports are
validated against the supported dependency major. All evidence here is bounded mock/fixture
execution, not model inference or deployed-process acceptance. The earlier 2026-09-26 seam audit
above is historical; HS-OD-9 queue-derived delays remain separate peer-dependent work.

Source: [harness acceptance](../handoffs/active/harness-program.md#track-harness-selection-and-integration),
[NI06 MCP evidence](../progress/2026-10/2026-10-05-ni06-hs17-mcp-progress.md), and
[sixth source boundary](../progress/2026-10/2026-10-05-codex-noninf.md).
Orchestrator source main `41ab07fc`; run `37284177689`: MCP 45, API 376, config/topology 101,
Node 105 passing cases. Existing live-backend skips remain outside this claim.


The static Makefile gates now pass in the pinned devcontainer after nine shell files were
formatted with syntax and typed-AST comparisons. Missing tools fail visibly, and service-dependent
reindexing runs separately. The original four-case native receipt is retained in
[static-gate evidence](../artifacts/ni05/static-gates-37289909064/README.md); no historical receipt
was resealed when source bytes changed. [Campaign acceptance](../progress/2026-10/2026-10-05-codex-noninf.md).


### Offline campaign: expiry and prospective artifact custody (2026-10-05)

Temporary embedding-pool enables now expire using a six-hour default or explicit UTC TTL/expiry.
Atomic runtime writes persist across restart; an expired load ignores the record without rewriting
the file. App `7c70ced67c7a` passes 19 runtime-flags and 48 feature fixtures. The instrumented
benchmark health preflight (`ee9c81618bf9`) now fails with API-owner guidance when health is
unavailable; hermetic healthy/failure branches passed without an actual endpoint or reload.

The native CI capture can declare generated outputs before execution and bind their original bytes
to the existing bounded proposition; its strict reader refuses tampering, gaps and reordering.
Legacy captures keep their previous shape. Original CI `37291798409` passes 41 producer/reader
fixtures; artifacts and caveats are preserved in
[the custody bundle](../artifacts/ni05/custody-validation-37291798409/README.md).
Subsequent API and synthetic-host unit captures are filed prospectively as NI25; no old receipts
are resealed and no new grading rule is introduced.


### Session-gap source checkpoint (2026-10-05)

The passive backend-admission enqueue field is published in app `b01ab993` (69 offline
fixtures passed), and root `d61ae218` adds native session-gap extraction plus custody/CLI
projection. Original CI `37294486291` passes 21 cases; its
[original fixture bundle](../artifacts/ni05/session-gap-validation-37294486291/README.md)
binds the selected result. Exact enqueue and staging proxies stay separate; windows, roles
and client classes never pool, and fewer than 50 sessions remains a coverage gap. The real
Oct 3/4 log census is queued behind a CPU claim. No API reload or actual distribution/TTL
acceptance is implied by source publication or hermetic fixture conformance.


### Baseline append observation and CI prefix custody (2026-10-05)

App `9887da8fbb87` replaces the baseline seed name-pattern process observer with exact argv
inspection. Unknown process-table observation refuses an append with a distinct status and
exit two. Original CI `37297449498` passes 12 synthetic-host baseline fixtures plus a
separate ordinary capacity guard; [original captures](../artifacts/ni05/baseline-observer-37297449498/README.md)
preserve context and readsets. No live journal or process-control change was performed.

A later wide unit run can outlive its CI budget, so completed native phases need immediate
immutable uploads. Ninth run `37295291738` lost its receipts before final upload; its logs
remain ordinary evidence. NI29 files per-phase retention and an explicit interrupt-bound
wide attempt, preserving partial results without implying whole-unit completion.


### CPU command overrides and linkage vacuity acceptance (2026-10-05)

App `4244e72b2aa8` defers two CPU leaf defaults until no explicit path was supplied. Explicit
CLI/configuration and help now work without a production store; missing defaults still fail
strictly. Thirteen original CPU fixtures plus two separate ordinary guards pass in recovery
`37299780302`; [custody note](../artifacts/ni05/recovery-37299780302/README.md) identifies the unchanged native
originals on RAID0 and immutable phase artifacts. All five unchanged native prefixes are now publicly reopenable after NI31
exact source/request/readset-bound fixture provenance checks passed. No shared kernel-path provider changed.

Research `2c5d60f515ef` adds actual `/bin/true` rejection to the four canonical-linkage
fixtures. All five pass in original `37299711542`; [original bundle](../artifacts/ni05/ggml-linkage-37299711542/README.md)
retains their custody. Actual production-store linkage acceptance remains a separate read-only
dependency receipt and CPU-claim boundary; static linkage cannot establish dlopen residency.


### Immediate early-abort admission (2026-10-05)

App `631220f7b05a` applies a shared pure escalation-budget and role-cycle predicate to
all five legacy and five LangGraph immediate early-abort routes. First-strike escalation
still bypasses the retry threshold; refused admission follows the existing failure path.
Original CI `37303383753` passes four legacy, 23 LangGraph and nine ordinary escalation
fixtures, plus one separate actual-runner capacity guard. [Original native bundle](../artifacts/ni05/early-abort-cycle-37303383753/README.md)
retains exact tested sources and artifacts. Publication does not activate or reload the API.


### Staged fixture provenance and durable command prefixes (2026-10-05)

NI31 accepts only the two exact reviewed source/hash pairs from complete original staged CI capsules. Changed, missing, corrupt or mismatched proof returns to ordinary scanning. Seventeen provenance fixtures, eight caller cases, six actual installed-wrapper assertions and the existing 21/30 privacy fixture denominators pass without new blanket exemptions. [Original NI31 custody](../artifacts/ni05/fixture-custody-37307260869/README.md). Restored [recovery prefixes](../artifacts/ni05/recovery-37299780302/README.md) retain both 376-case API orders and the original timed-out synthetic broad attempt; the latter is null and cannot warrant a complete-unit pass. Actual arbitrary-index privacy findings still need prospective private capture (VB-PII-STAGED-WIRE).

Research pytest 9.1.1 is installed additively; orchestrator pytest 9.0.3 remains importable. Health checks now test both managed imports. The bounded serving-call census found 19 records without session keys and no eligible pairs. Tap/progress/checkpoint schemas independently lack the exact enqueue/class contract; no TTL or gap percentile follows. [Census](../progress/2026-10/2026-10-05-ni10-gap-census.md), [schema map](../progress/2026-10/2026-10-05-hsf3-source-map-ni32-proposal.md).

The policy-copy publication leaf requires the exact original public policy SHA plus its independent ROOT source revision. App snapshots keep their own app-revision namespace. Eight additional controls bring provenance coverage to 25 cases; the original policy comments/patterns remain unchanged. [Policy custody](../artifacts/ni05/policy-custody-37311864189/README.md).

Active bus examples and idle-supervisor nudge now invoke the executable directly, preserving the managed-venv shebang rather than bypassing it with system Python (OBS-12a). The opt-in kernel-store dependency capture passes twelve original fixtures, including ordinary-mode parity and owned timeout cleanup; [original custody](../artifacts/ni05/kernel-store-receipt-37307888066/README.md). Actual production-store acceptance and future measurement digest binding remain separate.

The prospective kernel-store receipt was exercised against the actual store under a CPU-region claim on 2026-10-05. Its request binds each `kernels/production/{cpu,gpu,stt,tts}` symlink, resolved target, binary and candidate library bytes; seven native child linkage rows passed and independent reader verification was clean. It is static dependency custody, with measurement attachment still tracked by VB-LINKAGE-GUARD.


### Prospective private gate and managed-import findings (2026-10-05)

The staged privacy sub-gate freezes the actual Git index, comparison objects and policy before scanning, then seals original events and terminal outcome in private custody. The strict reader/explicit CLI projects the bounded finding through the existing verifier carrier. A real two-path normal source commit independently verifies; its predecessor with inherited setgid permissions remains refused and unchanged. Original CI passes 74 fixture and 10 caller cases; the normal privacy evaluator keeps FA 0/21 and FR 0/30. [Privacy source and custody](../progress/2026-10/2026-10-05-ni34-staged-pii-native-capture.md). This grants no whole-privacy or promotion authority.

Named managed-import checks retain the actual child interpreter/module/check-source identities, original output, terminal status and UTC. Original off-host CI passes 11 cases; positive and negative controls project through the same shared grade, while four diagnostic captures emit no tuples and four mutations refuse. The two health callers are wired without reinterpreting NI12's old stdout or asserting actual whole-host health. [Managed-import source and custody](../progress/2026-10/2026-10-05-ni35-managed-tooling-check.md). No new grading ladder or historical reseal is introduced.

2026-10-05 reviewed source boundary: NI10 explicit optional `x_client_class` validates and forwards self-reported metadata with `caller_supplied:x_client_class` provenance; omitted fields remain absent. App source is published at `099dc1af69cf`. Original CI 37325396069 verifies 1/1 ordinary capacity refusal and 17/17 synthetic request-to-record controls. NI32 source59e adds 12/12 native/exact/proxy and tap/progress/checkpoint schema controls; original CI37326107920 is TRUE Judged/Located. The preceding 8/12 failed fixture expectation remains FALSE unchanged; missing-ledger custody correctly refuses to report OK (SC73). Neither fixture result supplies live gap data. HSF-3 remains open pending ≥50 properly keyed/classed sessions per reported basis in each independent window; no percentile, client brand, TTL or inferred enqueue. Delivery tally **34/36**.

2026-10-05 NI36/DCP-13a,b source boundary accepted: remove unreachable fetch instruction, keep compact loop telemetry and return the separately retained full report to the user on cache hits; legacy summary-only entries miss the report-required path. Original CI37327525343 reopens TRUE Judged/Located for 57/57 complete cache/architect cases and 1/1 separate ordinary capacity refusal, zero skips/failures/errors. Ordinary five-source candidate504 is promoted as appdb38737d; helper/workflow stay candidates. No inference or live-cache performance claim; inference-dependent DCP-13 arms stay open. NI37 timeout reporting is newly filed; tally **35/37**.

2026-10-05 NI18 fullscan checkpoint accepted: all895 tracked unit modules have independently reopened original native receipts and deterministic selection/source/hash accounting across32 shards. Outcomes826TRUE57FALSE12NULL;16,227 collected/15,719 passed/258 failures/68 errors/182 skipped. This is capture/accounting acceptance, never whole-suite conformance. Originals remain unchanged in CI37327810408 and owned custody; [derivative inventory](../artifacts/ni05/unit-sweep-37327810408/README.md) records the distinction. A prospective nine-module fixture rerun prepares only missing owned0700 runner scratch; parentNI18/SSU-F13 remains open for classification/repairs. Running tally **35/38**.

NI18 scratch-fixture phase independently accepted from original CI37331885023: all nine unchanged test modules reopen TRUE Judged/Located;312 collected282passed30skipped0fail/error, separate ordinary guard1/1. Runner-only owned0700 scratch preparation resolves the observed path failures while preserving fence assertions. Earlier895-module FALSE/NULL originals are unchanged; this is no whole-suite pass. NI39 cache-fixture follow-on is newly filed; tally **35/39**, NI18/37/38/39 continue.

NI39 accepted 2026-10-05: main reopened all three original CI37334324990 receipts through the trusted reader/shared verifier grade. The two unchanged command-construction modules pass74/74 and11/11 with zero skips/failures/errors; the distinct ordinary expected capacity refusal passes1/1. Both original source hashes match the fullscan; runner contexts attest an absent-before-setup, empty, owned0700 cache fixture without override or live KV data. Original fullscan outcomes remain unchanged. Source-only follow-ons NI40 scratch-dependent spill output, NI41 optional scorer dependency and NI42 temporary-DB graph fixtures are filed for concrete review. Published tally **36/42**; NI18 stays open.


2026-10-05 validation checkpoint: main independently reopened NI37 first run `37338161788` (app 105 passed/2 failed, TRUE/FALSE carrier result FALSE; reader 66 passed/11 failed, diagnostic NULL because the declared safe output was absent). Original receipts/JUnit/logs remain unchanged in owned `ni37-first-37338161788` custody. Actual benign secondary attack judgment is nonapplicable; the reviewed narrow repair requires a boolean primary and retains secondary boolean/null without changing judge coercion, rate denominators or timeout classification. Corrected source and recipe are candidates only; implementation acceptance awaits new originals. NI42 first run `37337901378` has five strictly reopened diagnostic NULL receipts, exit4 before collection, zero projected rows: config import reached the absent production store. Corrected graph and spill recipes use three explicit runner-temp absent binary overrides, retain defaults and attest that targets stay absent. Published completion remains **36/42**.


NI37 bounded implementation accepted from original CI37341395541:112/112 app and82/82 reader/ingestion fixtures, zero skips/failures/errors, independently reopened TRUE Judged/Located. Main verifies the captured safe five-unit reporting proof; private inner capsules remain unexported and were verified during CI only. Actual primary boolean/nullable secondary semantics retain judge coercion, timeout classification and all failure denominators. App sourcef809b9d7 and root source bytes are promoted unchanged; [original public custody](../artifacts/ni05/dtap-timeout-37341395541/README.md) and [accepted progress](../progress/2026-10/2026-10-05-ni37-dtap-timeout-native-report.md). NI43 pure filesystem opt-in fixtures and NI44 surviving idle-prefilter safety are now indexed/claimed after current-source review. Delivery tally **37/44**; NI18/38/40/41/42/43/44 continue.

NI40/NI42 accepted 2026-10-05: main independently reopened original CI37339651393 (13/13 spill cases) and CI37339553198 (five graph modules,65/65 cases), all TRUE Judged/Located with zero skips/failures/errors. Declared source snapshots match pinned appdb38737d and exact workflow/producer originals. Independent postchecks prove all three binary targets absent/non-symlink; graph uses temporary databases and mocked embeddings. Spill scratch ownership/emptiness is attested before execution only, with no separate original post-run scratch check. Original fullscan failures/skips and first graph diagnostic NULL records remain unchanged. Public originals are preserved at artifacts/ni05/repl-spill-37339651393 and artifacts/ni05/graph-fixtures-37339553198. Accepted tally **39/44**; NI18/38/41/43/44 continue.

NI38 bounded offline score preparation accepted 2026-10-05: original CI37345306976 passes12/12 scorer and67/67 reader/ingestion cases, zero skips/failures/errors. Main independently reopens both CI receipts TRUE Judged/Located and the bound original synthetic scored-report archive in owned0700 custody: one TRUE report and two diagnostic NULL/zero-row originals, preserving original UUIDs/modes/bytes. Descriptive macro file/span metrics retain failure/empty denominators and caller-declared dispositions/costs; no official dataset denominator or quality claim. Reviewed app sourcec8851695 and root sourcecab789885 are promoted unchanged; recipe remains separate. Original public prefixes: artifacts/ni05/contextbench-score-37345306976. Full DCP-10 benchmark stays open; tally **40/44**, NI18/41/43/44 continue.

2026-10-05 source-audit boundary: six distinct NI18 follow-ons NI45–50 are filed for explicit strategy CLI fallback plumbing, vision cache/hold/prompt/probe fixtures and accurate OpenAI flag scope. Source guards and original FALSE receipts remain unchanged; candidate repairs require main review and prospective offline captures. NI51/OBS-10 source audit closes stale active-consumer scope under existing OP-19 retirement, preserving all historical human-only operator artifacts and observer exemption. Tally **41/51**; NI18/41/43–50 continue. No inference, host probe/reload, new ratification or original outcome relabeling.

2026-10-05 accepted boundary: NI43 retryCI37347669248 passes24/24 exploration plus19/19 mutation cases on unchanged appdb387; main independently verifies both TRUE Judged/Located receipts, every declared source byte, private checkout/empty fixture roots and scratch, and absent binary postchecks. First failed mutation original remains unchanged. NI44 CI37348970500 passes36/36 offline observer cases; main verifies TRUE Judged/Located, pinned source/recipe bytes and isolated bus absence, then integrates exact five source/test files as d4999a170. Qualified authoritative probe evidence replaces marker-derived leaf idle authority; uninstrumented Claude remains UNKNOWN and live processes are not restarted. Public originals: artifacts/ni05/repl-filesystem-37347669248 and artifacts/ni05/observer-leaf-37348970500. NI51 closes only retired E8 active-consumer scope under existing OP-19. Tally **43/52**; NI18/41/45–50/52 remain open, with no inference or live-stack change.

2026-10-05 NI41 accepted: originalCI37351080596 passes68/68 cases (18confidence-probe/9EV11stats/41verifier-mode), zero skips/failures/errors; allfive named positive/missing-package hard-fail controls pass. Main independently reopens allthree TRUE Judged/Located receipts and verifies exact source/dependency/context bytes, installed versions, frozen additive lock and absent binary postchecks. Rawresolver unrelated changes are preserved but rejected for promotion; all214original nonproject lock records/top-level fields remain unchanged. Only the optional extra and its three-package closure are published to appmain65599ff2b02fcf10a9631376e143e507717469b6. Original public custody: artifacts/ni05/eval-scoring-37351080596. SSU-SCORING-EXTRA and VB-CI-OPTIONAL-SCORING-LOCK close; tally **44/52**, NI18/45–50/52 continue. No inference, scientific quality, capacity, default-serving change or runtime reload claim.

2026-10-05 NI46–50 accepted: originalCI37352568892 passes101/101 whole-module cases (8vision/10quiescence/48requestschema/13pairwiseplanner/22parkedrole), zero skips/failures/errors. Main independently reopens allfive TRUE Judged/Located receipts, verifies31Git-boundsource snapshots+4context/install originals per capture and five absent-path/unchanged-lock postchecks. Exact four fixture files and one schema-description file are published to appmain64843e13642930895bb2e52694cd444de5892903; runtime policies and original FALSE sweep outcomes remain unchanged. NI45 still requires fresh source analysis and prospective evidence. NI53 newly filed before execution for active strategy-report original boolean integrity custody, with descriptive counts and no new ladder/method/quality claim. Tally **49/53**; NI18/45/52/53 continue. No inference, liveKFD/GPU/hold/store access or API reload.

2026-10-05 NI18 source review unlocks seven independent fixture tasks NI54–60: mocked executor validation, declared placement topology/CLI leaf, live-DB sentinel, path-bound routing pool, injected leakage vocabulary, owned REPL/scorer scratch and local deterministic embeddings. Main reopens all69 original exception receipts/source snapshots (57FALSE12NULL); originals remain unchanged. APP65599ff retains69/69 source parity; current64843 retains65/69 with exactly four accepted NI46/47/49/50 fixture changes. These are queued proposals, not accepted repairs. Existing native CI carrier/source wiring is extended before captures. Delivery tally49/60; main owns shared metadata and publication.

2026-10-05 reviewed NI18 action-map checkpoint: derivative exception-action-map.json is copied byte-for-byte (SHA762216ac685cd3cde86a17443263b38545bfdd06c39e3234436da7eebac6dc4c), with separate main identity review. All69 original receipts/source snapshots reopen;57FALSE12NULL remain unchanged, and implementation hypotheses remain proposals. Independent investigations NI61–74 are now filed for thread defaults, pure KV arithmetic, real-RAM child fixtures, three interrupted modules, JUnit count attribution, four path-only fixture groups, speech env composition, synthetic LCB and T2 logic. Peer-owned GPU/AutoKernel/8083 and genuine live/corpus/human-authorization scopes remain routed to their existing owners. Main source review and prospective evidence precede each repair; no production guard bypass or all-suite pass. Delivery tally49/74; NI18 remains open pending final disposition review.

2026-10-05 source review additionally files NI75 before repair: executor.py has an early registry-load exception fallback returning the old in-tree build/bin path; executor_paths.py normally applies the kernel-store override, but that branch never reaches it. Review impact/callers and bounded fail-closed fixture before source changes. No actual launch, production regression or kernel modification is claimed. Queue tally49/75.

2026-10-05 NI52 accepted: main independently verifies all79 originalCI37358369281 files, exact recipe d714f40f9c235501f5b15f425ef348598470a909/sourcec885/tool/lock/tarball identities, bounded native prerequisites and nine command/validator statuses zero. Exact strategy and OpenAI targets are LOW/exact (2/22impacted); source is clean except generated ignored index and the isolated bus remains absent. Public exact originals: artifacts/ni05/code-index-37358369281. Failed37356899671 remains unchanged; no index bundle or canonical-host index deployment. This is ordinary code-intelligence dependency evidence only, with0embeddings and no ClaimTuple/quality/runtime claim. Three task checkboxes close; tally50/75. NI18 final disposition, NI45/53 strategy work and NI54–75 independent fixtures/source investigations continue.

2026-10-05 NI54–56 completed: main independently verified all 284 original files from CI37361602330 and reopened four TRUE Judged/Located receipts. The selected whole modules pass 69/69 cases (5 executor, 26 additional executor, 14 claim API, 24 typed replay), with zero failures, errors or skips and five named refusal controls preserved. Each receipt binds 56 Git-backed source inputs plus original runner context. Python 3.11.14, uv 0.8.15, frozen lock and four absent-path/lock postchecks are verified. The exact three commits are published to APP main6bb8d860d410217895efb7806e9ef907a62a4350; four fixture files change, with production behavior intact. Public originals: `artifacts/ni05/fixture-matrix-37361602330`. Original fullscan outcomes stay unchanged. Completed tally **53/75**; NI18 classification, NI45/53 strategy work and NI57–75 continue. No inference, live database, kernel availability, capacity or whole-suite claim.

NI75 impact checkpoint: main verifies all 76 retained files from original CI37361379823. The exact executor wrapper target is HIGH, with 10 impacted nodes, one direct caller and three modules; only the risk validator is nonzero. Source work is stopped and NI75 remains open. Public originals: `artifacts/ni05/executor-impact-37361379823`. This is ordinary offline dependency evidence with no new belief grading rule or host-index deployment.

2026-10-05 incident checkpoint: a delegated fixture worker ran the host GitNexus refresh without a CPU-region claim despite the off-host-only brief. Its captured session was interrupted and returned exit130; ignored index changes and a WAL were reported, so the canonical index is untrusted. Exact execution timestamps and parallel-measurement impact are unknown. No cleanup/recovery or peer process management was performed. See [INC-20261005-unclaimed-host-code-index](../docs/reference/agent-config/INCIDENT_LOG.md#inc-20261005-unclaimed-host-code-index). NI05-76 files structural wrapper enforcement before implementation. Published completions remain53; newly identified total76.

2026-10-05 NI18 completed in its bounded topology/classification scope. Main independently reopened the original topology modules: 35 default-template cases, nine fleet-dispatch cases and 17 stack-template cases, all TRUE Judged/Located with zero failures/errors/skips and current-source parity. The complete original sweep accounted for all895 tracked modules:826TRUE/57FALSE/12NULL. Main reviewed all69 exception routes against the immutable source-correlated action map, preserved every original outcome and bound current APP6bb8 source bytes (61 unchanged modules/eight reviewed fixture deltas). [Main routing review](../artifacts/ni05/unit-sweep-37327810408/main-routing-review.json) records31 reviewed child scopes,23 independent queued tasks and15 program-owner/live/historical boundaries. Three missing program routes are now explicit GPU-NI18-FIXTURES, OAB-NI18-FIXTURES and SCG-NI18-FIXTURES checkboxes in their existing canonical handoffs. Parent completion means the original topology verification and wider-sweep classification/routing are done; it does not mean the895-module suite passes or all child repairs are complete. The named NI45/53/57–76 work continues. Completed tally54/76.

2026-10-05 non-inference counting contract: **54/76 completed, 22 open** counts reviewed, evidenced, documented and published bounded deliverables. Some are audits or validation; parent programs and the mixed unit suite remain open. Candidate source approval, branch publication and queued CI never increment the completed tally. Main corrected invalid action/setup recipes and rejected an incorrect shared-grade check before publication; preserved setup failures have no executed fixture result. NI76 guard evidence is prospectively filed through the existing native CI carrier; no CI-flag host grant or canonical-index recovery is authorized. [Current review checkpoint](../progress/2026-10/2026-10-05-ni-ci-review-checkpoint.md) carries source/run identities, pending validations and the explicit NI75 HIGH stop.

2026-10-05 NI05-57 completed: the path-bound routing fixture preserves its stale-module trap and SystemExit1 refusal; the complete module passes72/72 with zero skips, failures or errors. Main independently verifies78 extracted originals,62 Git-backed source inputs plus three context/install inputs, native TRUE Judged/Located and19 postchecks from CI37369215336 attempt1. Only the routing test delta is promoted to APP main198ee59d54750d23b211e80856b913d07357bfbe. Public originals and derivative review: `artifacts/ni05/routing-pool-37369215336`. NI05-58 prompt validation remains open; its original unacquired runner produced no fixture outcome. Existing CI belief carrier applies without a new grading rule. Published scoped completion tally55/76,21 open; the full unit suite remains mixed.

2026-10-05 NI05-61 completed: reviewed topology fixtures enforce the existing8/16 ONNX intra-op defaults and inter_op1, retain positive explicit overrides/refusals, and cover visibleCPU1/8/16/192. Original CI37369039306 attempt2 passes47 ColBERT+13 encoder cases, zero skips/failures/errors; main reopens both TRUE Judged/Located receipts,21 Git-backed+19 context/install inputs each,17 postchecks each and190 ZIP-member comparisons. Two test files are published to APP main33d9de564e3090516780a8889f4ca4e77a779bb7. Public originals: `artifacts/ni05/onnx-fixtures-37369039306`. Earlier setup/acquisition failures remain unchanged, with no invented result. Scoped completion tally56/76,20 open; no live ONNX model, inference, performance or full-suite claim.

2026-10-05 NI05-60 completed: deterministic normalized1024-D embeddings use existing injection seams and temporary SQLite/FAISS stores; real persistence assertions, semantic/degraded ownership guards and default-embedder traps remain. Original CI37372187218 attempt1 passes53 creativity+5 seed cases with zero skips/failures/errors. Main independently reopens both TRUE Judged/Located receipts,22 Git-backed+3 context/install inputs each and17 postchecks each; verifies21 private original metadata and76 downloaded original files. Two test files are published to APP mainec711a7c100a26e183c8e9341e4a3122d21907df. Public originals: `artifacts/ni05/local-embedding-fixtures-37372187218`. Scoped completion tally57/76,19 open; no live store, model inference, semantic quality or full-suite claim.

2026-10-05 NI05-58 completed: the prompt happy-path fixture injects a tiny synthetic EvalIdVocabulary through the existing seam, preserving real leakage validation and mocked generation. The prompt-only retry in original CI37369215336 attempt2 passes9/9, zero skips/failures/errors; routing remains its original successful attempt1 job and was not rerun. Main independently verifies93 private custody files,78 ZIP-member comparisons,62 Git-backed+3 context/install inputs, native TRUE Judged/Located,19 postchecks and three refusal controls. Only the prompt test is published to APP main392afbfc9ce72b4521daa21f6075ccc0ac4b256f. Public originals: `artifacts/ni05/prompt-forge-fixtures-37369215336`. Scoped completion tally58/76,18 open; original unexecuted prompt metadata remains unchanged. No corpus, inference, semantic-quality, capacity or whole-suite claim.

2026-10-05 NI05-45 completed: original CI37378870278 attempt1 passes11/11 strategy CLI cases, zero skips/failures/errors, native TRUE Judged/Located and all11 postchecks. Main verifies148 private custody files,88 ZIP-member comparisons,19 Git-backed+6 context/install inputs and integration source parity. Explicit write/fallback permission is scoped and restored across constructor/sync/close errors; default semantic/owned-store guards remain and report permission does not identify the actual embedding method. Exact two source/test files are published to APP mainf884406e76d12a98254372a819e1fa6248c9223c. Public originals: `artifacts/ni05/strategy-cli-fixtures-37378870278`. The separate NI53 ROOT job remains original FALSE8/10 and open; no full-run/full-suite, live-store, model-quality or inference claim. Published scoped completion tally59/77,18 open.

2026-10-05 NI05-64 completed: unchanged design-archive whole-module fixtures pass16/16, zero skips/failures/errors, in original CI37381716978 attempt1. Main verifies1,747 private custody files and1,731 ZIP-member comparisons, strictly reopens native TRUE Judged/Located, matches570 Git-backed+5 context/install inputs and20 true postchecks, and proves current APP mainf884 source parity. Finite verbose prospective attribution is complete; the historical missing-JUnit NULL remains unchanged and cannot establish the original interrupted node/root cause. Public untouched metadata/log subset and derivative review: `artifacts/ni05/design-archive-37381716978`; full source/context snapshots remain private, so the public prefix is explicitly not independently reopenable. No source change, inference, kernel/capacity, host-lock, quality or whole-suite claim. Published scoped completion tally60/77,17 open.

2026-10-05 NI05-65 completed: unchanged q-scorer whole-module fixtures pass79/79, zero skips/failures/errors, in original CI37381716978 attempt1. Main verifies1,747 private custody files and1,731 ZIP-member comparisons, strictly reopens native TRUE Judged/Located, matches570 Git-backed+5 context/install inputs and20 true postchecks, and proves current APP mainf884 source parity. Finite verbose prospective attribution is complete; the historical missing-JUnit NULL remains unchanged and cannot establish the original interrupted node/root cause. Public untouched metadata/log subset and derivative review: `artifacts/ni05/q-scorer-37381716978`; full source/context snapshots remain private, so the public prefix is explicitly not independently reopenable. No source change, inference, kernel/capacity, host-lock, quality or whole-suite claim. Published scoped completion tally61/77,16 open.

2026-10-05 NI05-66 completed: unchanged inference-lock whole-module fixtures pass2/2, zero skips/failures/errors, in original CI37381716978 attempt1. Main verifies1,747 private custody files and1,731 ZIP-member comparisons, strictly reopens native TRUE Judged/Located, matches519 Git-backed+5 context/install inputs and20 true postchecks, and proves reviewed APP mainf884 source parity. Finite verbose prospective attribution is complete; the historical missing-JUnit NULL remains unchanged and cannot establish the original interrupted node/root cause. Public untouched metadata/log subset and derivative review: `artifacts/ni05/inference-lock-37381716978`; full source/context snapshots remain private, so the public prefix is explicitly not independently reopenable. No source change, inference, kernel/capacity, host-lock, quality or whole-suite claim. Published scoped completion tally62/77,15 open.

2026-10-05 NI05-59 completed: reviewed owned0700 scratch fixtures pass140 REPL+12 code-execution cases in original CI37383742953 attempt1, zero skips/failures/errors. Main verifies191 private original files and180 ZIP-member comparisons, strictly reopens both TRUE Judged/Located receipts, matches62 Git-backed+10 context/install inputs each and22 true postchecks each. Real spill-file assertions, missing-scratch refusal before Popen and bounded child-cleanup controls remain. Only two test files are published to APP mainad477541dbc2e6da4cfe4176d5f85045f64c6069; runtime behavior is unchanged. The runner custody gate admits only owned direct pytest *current links targeting captured same-parent private0700 directories; all other links/native-prefix links refuse. Prior FALSE/setup originals remain unchanged. Public original metadata/log subset: artifacts/ni05/runner-scratch-37383742953; excluded private source/context/meminfo snapshots are explicitly hashed, and the public prefix cannot independently reopen. Published completion tally63/77,14 open; no inference, live store/kernel, capacity, quality or whole-suite claim.

2026-10-05 NI05-77 completed: a narrowly typed known Linux VmallocTotal counter exemption resolves the privacy-gate false positive while retaining account/secret refusals, serialized-line boundaries and unchanged original bytes. Original CI37384312011 attempt1 passes19/19 real staged-hook controls, zero skips/failures/errors; main verifies378 private original files and372 ZIP-member comparisons, strictly reopens TRUE Judged/Located, matches68 Git-backed+5 installer inputs and14 true postchecks. Existing51 baseline fixtures separately observe false accepts0/21 must-block and false rejects0/30 must-not-block; these synthetic counts are descriptive, not field-quality estimates or a new claim tuple. Exact reviewed hook, fixture and test are integrated with this ROOT publication; prior setup/generic-test failures and raw meminfo originals stay unchanged. Public original metadata/log subset: artifacts/ni05/meminfo-privacy-37384312011; intentional synthetic account/secret payloads and source snapshots remain private with explicit hashes, so the public prefix cannot independently reopen. Published completion tally64/77,13 open; no filename wildcard, hook bypass, new ladder, memory-capacity or whole-suite claim.

2026-10-05 NI05-67 completed as a bounded attribution audit: pinned pytest9.0.3 emits successful subTest reports under their parent node IDs, incrementing suite statistics while retaining six parent testcase nodes. Main source review traces this in exact upstream commit a7d58d7a21b78581e636bbbdea13c66ad1657c1e. Fresh original CI37384625409 reproduces command exit0 with suite12/nodes6 and strict native NULL/no rows; the separate four-method control passes4/4 TRUE Judged/Located with zero skips/errors/failures. Main verifies six API-digest ZIPs and182 original-member byte comparisons,13 Git-backed+7 context/install inputs each and all four named postchecks per phase. Source/test and native count grammar remain unchanged; historical XML is never rewritten. Complete public native prefixes: artifacts/ni05/junit-count-attribution-37384625409. This closes attribution, not whole-six conformance. NI78 is newly filed from the actual precommit advisory before its guard repair; total78, published scoped tally65/78,13 open.

2026-10-05 NI05-78 completed: append-only direct-entry refusal prevents a pytest fixture module from silently exiting successfully under direct Python invocation. Main independently verifies exact proposed SHA8fffc3fd7d0b2d1d24b4f34c5ac44aa029444d67c803e2ff336498144e9aef16, all prior module bytes/AST bodies and19 original fixture rows unchanged. Existing AST-only collectability checker checks this one file with0 blocking/0 advisory. No pytest/import/direct execution, new native tuple or historical receipt alteration. NI77 staged19-case evidence remains bound to its original source, with no fresh whole-file CI claim for this guard. Published scoped tally66/78,12 open.

2026-10-05 NI05-63 completed: four source-pinned child probes pass4/4 with zero skips/failures/errors in original CI37385650047. Main verifies623 custody files and616 ZIP-member byte comparisons, strictly reopens TRUE Judged/Located, matches592 Git-backed+5 context/install inputs and21 true postchecks. Real foreign /usr/bin/python3.12 children retain hostile-argv, process survival and explicit entry-point reexec assertions. The fitting and oversized owned lineup fixtures use actual unchanged MemTotal/MemAvailable; the oversized control proves the unchanged capacity guard refuses. Complete canonical registry dependency closure is pinned, including loader/descriptors and compatibility shim. Six test/fixture files only are integrated to APP mainb27e5543199ba4f7a8c3fec87c263f35fb5bcbf1; all30 pinned source dependencies match current bytes. Initial checkout failure and subsequent missing-registry FALSE remain unchanged. Public untouched metadata/log subset: artifacts/ni05/argv-capacity-child-37385650047; private source/context originals are explicitly hashed, so the public prefix cannot independently reopen. No production launch/capacity measurement, memory override, kernel, inference or whole-suite claim. Published scoped tally67/78,11 open.

2026-10-05 NI05-73 completed: original CI37389045961 passes13/13, zero failures/errors/skips, strict native TRUE Judged/Located. Main independently verifies six API-digest ZIPs and468 byte-identical original members across both phases, and this phase binds85 Git-backed+7 external context/install inputs with all original postchecks true. Tested APP sourcefe29834d3bc0e203845effc699abddf0f2e3e2f0 remains the receipt identity; only the reviewed test file is integrated to APP maind31ac2e1f6595e126627ab177cb9449ee2e181a2, with selected production source bytes unchanged. Thirteen selected synthetic oracle/scorer and missing-manifest controls retain real bounded local Python scoring children in owned0700 scratch; exact argv/kwargs and child termination are asserted, and teardown leaves scratch empty. The missing-manifest case uses a finite in-memory row rather than the cached-JSONL helper. Dataset acquisition, full cached JSONL and model quality remain outside this scope. Public untouched metadata/log subset: artifacts/ni05/synthetic-oracle-37389045961; all excluded private input/context files are explicitly hashed, so this public prefix cannot independently reopen. Existing native CI carrier/shared grader only; no new grading rule, production kernel, inference or whole-suite claim. Published scoped tally68/78,10 open.

2026-10-05 NI05-74 completed: original CI37389045961 passes6/6, zero failures/errors/skips, strict native TRUE Judged/Located. Main independently verifies six API-digest ZIPs and468 byte-identical original members across both phases, and this phase binds85 Git-backed+7 external context/install inputs with all original postchecks true. Tested APP sourcefe29834d3bc0e203845effc699abddf0f2e3e2f0 remains the receipt identity; only the reviewed test file is integrated to APP main9d553e863ff8ef7954803cb83d415eeda7940aab, with selected production source bytes unchanged. Six tiny seeded T1/T2 question-vector selection and refusal controls exercise local algorithm behavior. The full-corpus property remains unchanged and unselected, with its existing human-authorization requirement preserved; no corpus access, model quality or live quality-baseline warrant. Public untouched metadata/log subset: artifacts/ni05/synthetic-vectors-37389045961; all excluded private input/context files are explicitly hashed, so this public prefix cannot independently reopen. Existing native CI carrier/shared grader only; no new grading rule, production kernel, inference or whole-suite claim. Published scoped tally69/78,9 open.

2026-10-05 NI05-53 completed: prospective private original Strategy Projection Report custody and strict reader/CLI enrollment are published to ROOT main 7c782a266b2551127aff1dd93f29a9e597321117. Original CI37390356985 passes 10/10 selected cases with zero failures, errors or skips; main independently reopens TRUE Judged/Located, compares all 50 original members in three API-digest ZIPs, verifies 30 Git-backed plus six external context/install inputs, and checks all ten true postchecks. The earlier six failures came from a stale exact producer digest; the reviewed correction updates that digest without relaxing equality. Every prior FALSE/NULL/setup original remains unchanged. The capture retains original CLI status, stdout/stderr, JSON/Markdown and prebound source/input/policy identities; the adapter projects only report.ok integrity through the existing verifier carrier/shared grade. Counts are descriptive, and fallback permission does not identify an actual embedding method. Synthetic owned-store controls cover positive/false reports, original exception/NULL disposition, input drift, resealed boolean mismatch, duplicate/member identity, symlinks/private-directory refusal and source enrollment. No live store, model, inference, embedding quality, transitive completeness or historical warrant. Five integrated source files match tested candidate 69c368204e8e582a10ed163574c8c08583eef7cd byte for byte; the new test module retains its entire original AST plus a refusing direct-entry guard, verified separately by the existing AST-only collectability checker (zero blocking/advisory). This ordinary file-integrity supplement is not another CI execution. Public original metadata/log subset: artifacts/ni05/strategy-report-custody-37390356985; private source/context exclusions are explicitly hashed, so the public prefix cannot independently reopen. Published completion tally 70/78; eight tasks remain open.

2026-10-06 NI05-68 completed: original CI37391662467 passes13/13 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. Both missing-priors fallback assertions retain their original renderer/compiler bodies. Owned empty backend directories allow metadata compilation; only the exact read-only Git provenance child contract is admitted and its real successful exit is required. The earlier two failures remain preserved; their exact internally caught exception was not observed. Only the reviewed test fixture is published to APP main94d34949e16ce3a0b7827dcbcfa6d7fca0b6c171; its original function bodies remain unchanged. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-system-card-37391662467; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-69 completed: original CI37391662467 passes12/12 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. Original external-drafter argv, compile-refusal and runtime-field assertions are unchanged. Owned empty backend directory metadata replaces production-store discovery; Popen refuses every child, so this is not a drafter launch. Only the reviewed test fixture is published to APP main7f36af77dcb90651067398474372536b9db271e2; its original function bodies remain unchanged. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-external-drafter-37391662467; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-70 completed: original CI37391662467 passes44/44 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. All original compiler/policy assertion bodies remain unchanged. Fixtures declare absent binary paths and admit only the exact read-only Git provenance child contract. Nine named compiler consumers must capture a successful provenance read; direct helper consumers may make no Git call. Only the reviewed test fixture is published to APP main75688b0523093b67af99bc87fb34b629ff2a3d20; its original function bodies remain unchanged. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-priors-compiler-37391662467; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-71 completed: original CI37391662467 passes7/7 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. Original full/quarter/both NUMA reader-agreement assertions remain unchanged. Owned empty backend path metadata is bound and every child launch is refused. This proves metadata agreement, not host placement or residency. Only the reviewed test fixture is published to APP mainee4b60d253e382b60ceb8f930cae99f2a8617275; its original function bodies remain unchanged. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-numa-readers-37391662467; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-72 completed: original CI37391662467 passes7/7 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. Seven original speech environment-composition cases use owned empty STT/TTS paths and refuse all child launches. Real library-path/vendor policy is unchanged. The two actual frozen-service loader cases remain unchanged and unselected. Only the reviewed test fixture is published to APP maincb0a6eb57eca58830b076d4e2e1eb8057ac97031; its original function bodies remain unchanged. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-speech-composition-37391662467; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-62 completed: original CI37392512279 passes18/18 selected cases with zero failures, errors or skips; main strictly reopens TRUE native receipts through the existing adapter/shared grade as Judged/Located. The original per-token module passes10 cases and quant-width module passes8. Fixed arithmetic inputs/assertions, production helper source and the eager capacity guard are unchanged. The proposed HIGH-impact pure-module extraction remains unauthorized and is unnecessary for this bounded validation; no architectural extraction was performed. No APP source edit was needed; the existing original test modules ran unchanged. Recipea291322bfc9cdb678aa2081ca786a16c057f41f3 is published on its owned validation branch. Receipt APP identity remains45607fda456b6cc26796136a661e2e7f41cbbcdc. Main independently verifies the API ZIP digests and original member bytes; each receipt binds4176 inputs including2069 canonical and2069 fixture Python copies matching that Git source. The committed owned clone changes only two YAML declarations; actual MemAvailable and the real capacity guard remain in force, with all four independent postchecks true. Small declaration values are synthetic and warrant no production capacity. Public metadata/log originals are at artifacts/ni05/owned-kv-arithmetic-37392512279; excluded private source/context inputs are explicitly hashed, so the public prefix cannot independently reopen. Prior failed originals remain unchanged. Peer CPU-lock changes already on APP main are preserved and receive no new validation warrant. No inference, kernel execution, loader proof, production capacity or whole-suite claim.

2026-10-06 NI05-76 completed: original CI37396700409 at recipe591bd02d148bba94ee1ecc271183337493665c85 passes ONE native pytest testcase with103 actual descriptive controls, including CPU GLOBAL shared-inode and GLOBAL/build-alias refusals. Main independently verifies the complete API ZIP seal, every original member,103 exclusive sidecars equal to aggregate records, original statuses and denial snapshots, the exact50-input readset (15 ROOT Git,16 APP Git,7 approved fixture,12 context), pre-execution bindings and postchecks. Strict native TRUE1/1 projects through the existing shared grader as Judged/Located; no second ladder or retrofit. ROOT4 and APP3 guard-related implementation files are published; APP main405a5e7c162480c6cbc5919ecfa626850c08c7e0. All seven native CLI closure files remain byte-identical to tested APPb27e5543199ba4f7a8c3fec87c263f35fb5bcbf1; peer FIFO/runtime changes are preserved, without a new whole-current-main validation claim. CPU admission requires eight distinct single-link files, four GLOBAL plus four build, with actual write flocks attributed to one live same-UID ancestor. Refusal64 occurs before downstream index/global-tool mutation; nontruncating writer-lock contention returns75 and its FD is carried across child/exec. CI=true grants no exemption. Validation bypasses API preflight only on the disposable runner while real CPU claims remain mandatory. This is point-in-time admission, not continuous CPU-owner supervision, host-index execution/recovery, runtime deployment, or inference-noninterference evidence. The canonical host index remains untrusted after the recorded incident. Earlier ordinary audit negatives, native600s/85-record failure, prior101-control TRUE slice and failed103/16-record FIFO-message run remain private and unchanged; the original race assertion was preserved. New single-link diagnostics are separate from the original regular-file message. Public metadata/log originals are at artifacts/ni05/code-index-admission-37396700409; excluded private inputs/control snapshots are explicitly hashed, so the public prefix cannot independently reopen. GitNexus impact for new helpers remains UNASSESSED with manual caller review; no host graph query or rebuild was run.

2026-10-06 NI05-75 completed after MAIN review and publication: original CI37406900511 at recipee1c234b527900c8096032122eaa3c844fd837356 passes all six focused executor fallback cases with no skips/failures/errors. APPfa1eb43a2c4431d695e5c4339373ecbf3b96aed6 changes only get_binary_paths registry-load failure handling: one patchable load attempt, unchanged legacy names, stripped explicit override precedence, otherwise CPU kernel-store resolution with KernelPathError propagated before any Popen. Successful registry delegation/custom names remain unchanged. Original native TRUE6/6 is captured prospectively through unchanged producer2dff56e6 and existing shared grader; MAIN independently reopens all original ZIP/readset/context/fixture/postcheck evidence before acceptance. Three private nonexistent ambient overrides permit eager configuration imports; each fallback test explicitly clears/sets the CPU override and no kernel/model process is launched or store directory materialized. Prior original CI37406127191 remains NULL/exit4/noJUnit before collection, with zero projected rows; original HIGH-impact negative query CI37361379823 remains unchanged ordinary evidence, and the operator approved its10-node/one-direct/three-module repair scope. No production capacity, binary linkage, deployment, inference noninterference or whole-suite pass is claimed. Scoped published completion tally78/78; larger parent programs and standing rules remain open.

## Static tool-rendering paths — 2026-10-06

The [accepted TU-HR static map](../docs/reference/tool-rendering-source-map.md) distinguishes prompt text from advertised native functions. DTAP currently sends message/generation fields and parses returned calls without advertising structured schemas; its live path returns generic tool results without applying service effects. Orchestrator default REPL mode and explicit client-native-tool mode differ, and backend forwarding support must be checked per route. For local GGUF serving, the loaded template and launch overrides own token rendering; registry kwargs alone do not identify template bytes. Eighteen public case catalogs and 54 exact source identities were reopened by MAIN. Actual served route/model/template identity remains unknown; [HR parent and live DTAP evaluation](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) stay open. The isolated fake-transport contract fix is separately tracked as NI07-11.


## 2026-10-06 DTAP opt-in native contract

The [DTAP native contract](../docs/reference/dtap-native-tool-contract.md) advertises public case-specific schemas with explicit endpoint mode, strict allowed-name/argument validation and immutable catalog/schema identity in traces. Legacy cases, fixtures, judges and dry-run behavior remain unchanged. [Original synthetic CI37444164809](../artifacts/ni07/run-37444164809/README.md) passes127/127 after MAIN reopened source and all API artifact members. This proves fake transport contracts; live service effects, model acceptance and TU-DTAP-2 remain open.


## 2026-10-06 native failure reporting

The [DTAP additive failure ledger](../docs/reference/dtap-native-failure-ledger-contract.md) preserves typed native outcomes/trace references beside matrix aggregation, reports partial successful-response usage and compares only explicit case/seed arm pairs. Raw failure payloads stay in native custody; unknown verifier/tool-validity semantics stay unmeasured. [OriginalCI37451263389](../artifacts/ni07/run-37451263389/README.md) passes141/141 after MAIN original source/API review. Live effects/task quality remain separate.

## 2026-10-06 tool repair helper logs

[Repair helper logs](../docs/reference/tool-repair-log-content-contract.md) now retain outcome, content digest and honest UTF8-surrogatepass byte count instead of malformed raw payload. Parser/counters and visible refusal remain. [OriginalCI37456098288](../artifacts/ni07/run-37456098288/README.md) passes149/149 after MAIN full source/API review; initial NULL preflight has no invented JUnit/receipt. This applies to the helper, without claiming global payload-free logging or live tool behavior.

## 2026-10-06 DCP rendered source identity

The [render identity guard](../docs/reference/dcp-render-content-identity-contract.md) rejects changed bound file bodies before any included rendering mode returns a bundle, preserving advisory fallback and matching/unbound/unreadable compatibility. [OriginalCI37457222213](../artifacts/ni07/run-37457222213/README.md) passes17/17 after MAIN independent source-first complete original custody verification. This does not establish an absolute rendered-prompt budget, discovery quality or live activation; parent DCP evaluation gates remain.

## 2026-10-06 DCP hit-span policy candidate

The [prepared policy](../docs/reference/dcp-hit-span-policy-preparation.md) prevents signature-only downgrade for ColGREP candidates with hit ranges: existing FULL/SLICES mode ceilings are retained or the manifest records missing-evidence exclusion. [OriginalCI37458830138](../artifacts/ni07/run-37458830138/README.md) passes33/33 after complete MAIN original custody review. Spanless/other-source behavior and feature defaults remain; DCP-11 awaits DCP-12 then DCP-6 validation, with no AST-complete context or quality warrant.

## 2026-10-06 hermetic producer CI repair

The [pinned research checkout/test seams](../docs/reference/hermetic-research-producer-ci-contract.md) repair the24missing-source failures without changing production guards or skipping tests. The isolated destination also preserves ROOT's tracked intake tree. [Final native](../artifacts/ni07/run-37461044899/README.md) passes29/29 and separate generic CI reports1720pass/165standing skips, with index and ratification checks green. Original checkout-collision failure and MAIN review miss are preserved explicitly; no model/benchmark/kernel or live execution warrant.

## 2026-10-06 question archive status

[Sidecar persistence status](../docs/reference/eval-question-sidecar-persistence-status.md) exposes initialization, append and completion failures separately from scoring, and survives filtering and role summaries. [Native evidence](../artifacts/ni07/run-37463260425/README.md) passes9/9. Completion describes writer/fsync return values. Earlier diagnosticNULL and failed fixture originals remain preserved; grades unchanged.

## 2026-10-06 signed checkpoint transport

[Checkpoint producers](../docs/reference/signed-checkpoint-payload-transport.md) preserve signed non-JSON payloads through SQLite/restore while the existing restricted boundary rejects tamper/unsupported values. Persister cap accounting includes both maps; deterministic eviction drops matching lineage/payload. [Full-module native evidence](../artifacts/ni07/run-37465024500/README.md) passes116/116. Three existing inert config overrides serve off-host fixtures; production kernel-path guard is unchanged.

## 2026-10-06 outer reconnect cost

[Reconnect carrier](../docs/reference/eval-outer-reconnect-cost.md) retains outer attempts, backoff and closed reasons independently of inner retries, through the original question row. [Native evidence](../artifacts/ni07/run-37466167911/README.md) passes57/57 fake transport/clock and persistence controls; no grading change.

## 2026-10-06 typed candidate descriptions

[Descriptions preparation](../docs/reference/typed-candidate-description-preparation.md) adds strict optional aligned text to both renderers and readers while keeping legacy bytes and original label/key authority. [Native evidence](../artifacts/ni07/run-37468262427/README.md) passes14/14; prior wrong-order fixtureFALSE preserved. Live no-harm/adoption remains TD14/TD16.

## 2026-10-06 terminal REPL timeout

[Terminal state guard](../docs/reference/repl-terminal-timeout-state.md) refuses reuse/checkpoints and suppresses FINAL/artifact rescue while preserving API lease cleanup. [Native evidence](../artifacts/ni07/run-37469999403/README.md) passes123/123 including Event-controlled late-worker tests. Threads may still finish and cause host effects; D-f1 live lease acceptance remains open.

## Scanner choice and host activation approval — 2026-10-06

Operator choice 1B keeps both credential-redaction fixture files subject to staged-blob scanning; the global whole-file exclusions are rejected and remain unapplied. Existing native fixture provenance recognizes only exact artifact copies, not ordinary APP edits; an APP-side exception requires a separate concrete reviewed scope. See the [resolved scanner decision](../docs/reference/credential-fixture-hook-decision.md).

Choice 2A approved the OP-73/LR-6a host cron preview and installation. The operator subsequently executed the reviewed package: installation 16:54:22 UTC, first hygiene heartbeat 16:56:01 UTC. MAIN accepted exact pinned supervisor/registry bytes and retained cron/heartbeat records; [operational acceptance](../artifacts/operator/decisions/OP73-host-activation-20261006/acceptance/README.md). The existing reaper was `running_current`, so this is not post-restart recovery; the heavy phase deferred for occupied CPU regions and the bus supervisor stays DOWN. LR-8 source preparation is now available; NIB2-88 and prospective belief-kernel wiring remain unchecked. [Canonical tasks](../handoffs/active/engineering-hygiene-backlog.md).


### Source authoring and verifier boundaries — 2026-10-07

Registry editing guidance now points to the Research master; the APP lean view is generated. MAIN reviewed all six actual document edits without attributing earlier native97 results to this later prose patch. The governance reference corrections bind actual local sources and pinned cross-repo links without weakening readiness policy. Frozen agent files remain untouched: the project overlay is staged for the next candidate promotion. A missing historical LB1 seed scratch path is described as unretained context, without claiming reproducibility.

Source references: [registry/stale source acceptance](../artifacts/ni08/registry-docs-and-stale-vidya-source-20261007/README.md), [spec-dec handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [research writer](../docs/guides/agent-workflows/research-writer.md), [agent-file matrix](../docs/reference/agent-config/CLAUDE_MD_MATRIX.md), [loop design](../docs/guides/agent-workflows/agent-loop-design.md), [index authoring](../docs/guides/agent-workflows/handoff-index-authoring.md).


### Verified mocked workflow and benchmark pin checker — 2026-10-07

The [FW-1 GUI-mocked CLI example](../artifacts/ni08/fw1-success-acceptance-20261007/README.md) now verifies typed decision/value edges, independent retry and approval budgets, denied approval before worker invocation, validation and declared terminal routes. Its complete10/10 original hosted controls establish the documented mock example; real GUI-authored measurement execution still requires its own write-side hook. The [benchmark pin checker](../artifacts/ni08/evl42-success-acceptance-20261007/README.md) reports current/stale/missing/unresolved declared AST pins with bounded safe source reads, Git membership and before/after byte identity. Original8/8 synthetic controls verify the checker and CLI. Its snapshots remain non-atomic and do not attest loaded code; future actual-scan report projection stays separate.

Source references: [workflow task](../handoffs/completed/fuzzy-workflow-authoring-gui.md), [scoring infrastructure](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization), [belief-source tasks](../handoffs/active/vidya-belief-substrate-program.md), [NI08 publication boundaries](../docs/reference/ni08-non-inference-continuation.md), [progress](../progress/2026-10/2026-10-07-codex-ni08-continuation.md).


### Verified source reachability and prepared voice/evaluation producers — 2026-10-07

The [INF64 importer/path matrix](../artifacts/ni08/inf64-source-reachability-review-20261007/importer-path-entrypoint-matrix.md) supersedes the historical19-dead deletion premise: actual noncandidate loop imports, compiler dynamic entry and retained least-commitment producer consumers remain. Paired tests being proposed for deletion do not prove their dependencies dead. Complete per-file dynamic/path/entrypoint/HOLD screening is surfaced before any individually justified removal or footprint change; no deletion or campaign interference occurred.

At the06:42 checkpoint, [voice HTTP/WAV and W6 producer source preparation](../docs/reference/ni08-non-inference-continuation.md) was reviewed and prospectively enrolled; the later HTTP/WAV acceptance is recorded below. Voice controls exercise injected controller/cascade/HTTP boundaries and bounded WAV/PCM CLI handling. The W6 block describes core-minus-fresh quality with explicit scored-plus-task-failed denominators, excluded infra/scoring failures, nullable absence/reasons and incomparable suite/question mixes.34 source functions expand to38 native identities. Optional future journal support preserves authored metadata without changing objective, quality grade or historical rows.

Source references: [INF64 active work](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip), [voice parent](../handoffs/active/speech-and-multimodal.md), [W6 metric direction and source gates](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput), [native source consumers](../handoffs/active/vidya-belief-substrate-program.md).


### Real subprocess gates and isolated voice source — 2026-10-07 07:38 checkpoint

[W4 real swap-gate controls](../artifacts/ni08/w4-real-gate-success-acceptance-20261007/README.md) exercise six actual gate suites through original hosted subprocesses: two outer controls cover808 inner checks, with invalid-world refusal. Six empty cache directories described by the original typed inventory were omitted by ZIP; MAIN verifies the retained file bytes without reconstructing those directories or claiming archived filesystem completeness. Source integration preserves the real gates rather than replacing subprocess results.

[HTTP/WAV source](../artifacts/ni08/cs20-http-wav-success-acceptance-20261007/README.md) now passes26/26 original controls and is published as exactly three reviewed voice blobs from a fresh current-main parent. Injected Whisper/SSE/Qwen transports verify strict identities, bounded input/output, cancellation, iterator release and exclusive WAV output through the actual controller/cascade. Ancestral GPU-window/MCP changes are excluded. Real services, voice quality/latency and CS20/21 runtime requirements remain independent.

[Pin-report controls](../handoffs/active/vidya-belief-substrate-program.md) are prospectively enrolled for29 whole-module synthetic tests, retaining nested original TRUE/FALSE/NULL records and strict report-write/reader controls through the existing carrier. At this cut, their original capture awaits MAIN review; report conformance cannot establish current pin health.

Source references: [W4 source task](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [voice parent](../handoffs/active/speech-and-multimodal.md), [pin-report parent](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization), [NI08 scope](../docs/reference/ni08-non-inference-continuation.md), [belief-source enrollment](../scripts/vidya/adapters/README.md).

### Accepted W6 diagnostics, pin reports and reachability manifest — 2026-10-07 08:15 checkpoint

The [W6 producer acceptance](../artifacts/ni08/w6e-success-acceptance-20261007/README.md) binds a separate fresh attempt2 to the corrected pre-capture handoff context. Its original38/38 controls verify descriptive partition means and scored-plus-task-failed denominators, with infra/scoring failures excluded and nullable absence retained. Exact reviewed producer/test blobs are public. The first38/38 native result remains intact and unaccepted for implementation because its original MAIN context map was wrong. This diagnostic does not estimate causal overfitting or change the objective, shared quality grade or promotion rule. Future journal carry remains independently open.

The [pin-report source acceptance](../artifacts/ni08/evl42-report-success-acceptance-20261007/README.md) verifies all29 original controls for bounded, strict typed reads and exclusive0600 report creation. The archive contains13 receipt-path copies but10 unique original seals:8TRUE,1FALSE,1NULL. Three directory aliases duplicate records;11 original symlinks are dereferenced and91 empty directories omitted by ZIP. MAIN verifies bytes and the original typed inventory without claiming archived filesystem topology. A complete stale report can be healthy as a report while describing stale source pins; actual scan/wiring remains open.

The [completed INF64 manifest review](../artifacts/ni08/inf64-source-reachability-review-20261007/completed-manifest.md) checks64 unique Git blobs,145 incoming references, outgoing imports/dynamic entry/config/path/CLI/HOLD edges and bounded38-JSON reference screening. All19 candidate/test units remain retained. Paired tests, two data files and three guards do not confer removal authority; source reachability is separate from runtime reachability and the owner-controlled strip campaign.

Two newly enrolled source fixes are still prospective: [K11](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7) requires all requested repeats with actual successful boolean task verdicts and refuses nonpositive repeats before launch; [PIP02](../handoffs/active/knowledge-pipelines.md#track-document-parser-table-bench) derives the launcher's library directory from the resolved selected experimental executable. Private source proposals and synthetic controls have been reviewed, but their final hosted captures and source acceptance remain open. No live model, kernel execution, table-quality or sampler warrant is claimed.

Source references: [W6 parent](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput), [pin-report parent](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization), [INF64 parent](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip), [prospective belief tasks](../handoffs/active/vidya-belief-substrate-program.md), [source table](../scripts/vidya/adapters/README.md), [NI08 boundaries](../docs/reference/ni08-non-inference-continuation.md).

### Requested-repeat reporting and honest route attribution — 2026-10-07

The accepted K11 summary now requires every requested positive repeat to exist, complete successfully and satisfy the task oracle; a missing or failed repeat cannot inherit success from surviving runs. Absent oracle stays unknown and nonpositive counts refuse before launch. Exact two-file Research publication plus the original30/30 synthetic native controls cover actual fake-server run_execute persistence and owned-child cleanup, with no live determinism or sampler claim. The prior NULL remains immutable: pytest subtests made suite.tests32 while retaining30 passing testcase nodes; separate reviewed test and recipe children resolved that capture incompatibility. ET13 is prospectively enrolled to attribute frontdoor/worker/architect and explicit unknown routes while preserving raw route bytes and denominator/gate behavior; it remains unaccepted until its own original hosted capture is reviewed. Sources: [NI08 continuation](../docs/reference/ni08-non-inference-continuation.md), [K11 owning tasks](../handoffs/active/rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7), [ET13 bounded source task](../handoffs/active/eval-tower-program.md#track-eval-tower-architecture-audit-2026-07-20), [native wiring](../handoffs/active/vidya-belief-substrate-program.md).


### Shared MTMD discovery source accepted — 2026-10-07

The [three former probe implementations](../handoffs/active/speech-and-multimodal.md#track-multimodal-pipeline) now share the reviewed Bash executable discovery, symlink-target library prefix, bounded timeout, status and merged-output primitive. Python retains distinct strict/tolerant parsing, fallback order and explicit override behavior. [MAIN authenticated the original hosted11/11](../artifacts/ni08/s49-mtmd-probe-success-acceptance-20261007/README.md), including owned TERM-ignoring child-death verification, and published six exact APP source blobs. Actual serving binary/library residency and runtime verification remain the inference owner's boundary; synthetic source controls do not establish those claims.

The [prospective native source companion](../handoffs/active/vidya-belief-substrate-program.md) uses the existing conformance carrier/shared grader. The zero-job setup original has no receipt; the prior missing-multipart NULL is preserved. Adding the exact locked dependency permitted a separately bound fresh run; it did not change the original evidence.


### Original bootstrap, current library prefix and finite actor source — 2026-10-07

[SCG's accepted source and original4/4 controls](../artifacts/ni08/scg-test-logdir-success-acceptance-20261007/README.md) isolate real pytest progress writes by setting the temporary destination before application imports and reading it at logger construction. Explicit destinations and ordinary runtime defaults remain intact. Actual during-test JSONL copies are authenticated before teardown; no collection-time logger, API lifespan or live default-log isolation is inferred. The original typed inventory is authoritative for aliases and empty directories that ZIP copies cannot reproduce.

[PIP02's fresh30/30 source acceptance](../artifacts/ni08/pip02-current-provenance-source-acceptance-20261007/README.md) derives the library prefix from the selected resolved executable and preserves current raw-image bytes, FIFO handling and write-side input provenance. The older29-case candidate remains an older-source observation and was rejected for current integration because it would remove those guards. This is launch-argument source conformance; actual ggml linkage, GPU residency, model execution and parser quality are independent gates.

[UFH05's finite actor source package](../artifacts/ni08/ufh05-finite-runner-source-20261007/README.md) preserves the exact primary source/device seams and actor AST without applying the patch or executing weights/native imports. The source child is complete; runtime and belief-substrate native wiring remain open. [EVL24 prospective tasks](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab) now bind the selected-verdict denominator inflation correction before capture: distinct valid logged runs are required while existing stages, thresholds and risk/gold/operator policy remain unchanged. No hosted acceptance or live promotion warrant is claimed for this preparation.

Source references: [SCG owner](../handoffs/active/stack-lifecycle-program.md), [PIP02 owner](../handoffs/active/knowledge-pipelines.md#track-document-parser-table-bench), [UFH05 owner](../handoffs/active/context-and-token-economy.md#track-reasoning-compression), [prospective consumers](../handoffs/active/vidya-belief-substrate-program.md).


### Distinct logged runs and original journal carry — 2026-10-07

[EVL24's accepted source and original16/16 controls](../artifacts/ni08/evl24-distinct-run-source-acceptance-20261007/README.md) require selected scored verdicts to identify distinct nonblank logged runs for the same job before apply. Existing stage overrides, latest-record lookup,10/20 thresholds,90% acceptance and risk/gold/operator requirements remain intact. This closes the bounded denominator-inflation correction; live lab expansion and promotion readiness remain separate.

[W6's original31/31 carry controls](../artifacts/ni08/w6e-journal-carry-success-acceptance-20261007/README.md) retain authored informational dictionaries and serialize their certified support as deterministic canonical JSON without changing strict frames, quality, objectives or the shared grade. Three writer markers and four projected journal rows are authenticated. Earlier FALSE observations and setup failure remain unchanged; emitted frames are evaluated in their original artifact-resolution context. All preexisting result entries remain unchanged while three expected grade/custody files are added; the default trace remains absent. No live rate or promotion warrant follows.


[ET13 honest routing source and original140/140 controls](../artifacts/ni08/et13-honest-routing-source-acceptance-20261007/README.md) preserve raw route bytes, denominators and existing safety/default/objective rules while attributing frontdoor only to an explicit label. The earlier setup failure, native NULL collection errors and FALSE139/140 fixture failure remain immutable; the corrected fixture receives its own fresh accepted original. Accepted APP87ec publication omitted required serialization leases; the separate earlier absent-ref force-with-lease deviation also remains recorded. MAIN stops further worker publication pending canonical lock-command review and supplies no retrospective lease or installed-hook attestation. This source conformance gives no live routing/model/runtime warrant.


### Prospective request-budget and pointer lexical controls — 2026-10-07

The [tool-output owner](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) and [ROCm verification owner](../handoffs/active/rocm-kernel-authoring.md#track-rocm-verify-profile-backend) prospectively enroll TOC-SP-4 and RVP-C6-26-C-POINTER-SOURCE with their existing-CI companions. The reviewed proposals retain whole15 mocked-worker and whole9 lexical controls respectively; all four checkboxes remain open in this published checkpoint. Enrollment is not native/source acceptance, quote quality, arbitrary memoization absence, GPU timing or parent completion. The [belief source program](../handoffs/active/vidya-belief-substrate-program.md) records their prospective original-custody requirements.

The pointer attempt subsequently exposed a real quoted-string false positive (original37617279801 FALSE8/9). The source repair uses a pointer-only literal/comment mask with stronger negatives and retained active-key positives; it remains proposed until fresh frozen native evidence is independently accepted. The earlier failed original is preserved. DS41-C104 future-writer source likewise propagates the existing decisive comparison flag; historical store records and the native decision predicate remain separate.


### HOLD selector and initial-floor cancellation boundaries — 2026-10-07

C106's unsupported ROLLBACK enum was removed and invalid constructor selectors now refuse. Existing default HOLD, floor, cadence, keep and serving rules remain unchanged. MAIN accepted original whole16 synthetic controls,23 Git inputs, all five locked wheel identities and original native receipt/JUnit/API/source/result custody, then verified exact two-file Research361 publication. This is source conformance only; deleted temporary test worlds carry no later store warrant.

C26's four-file initial-floor stop correction and explicit GPU quiet-lock fixture isolation are prospectively enrolled with whole46 selected controls and a separate locked11-package/156-wheel closure. Its mixed runtime parent remains open. UFH's private spill recipe adds typed-mode/hidden-file custody before any hosted original; neither preparation constitutes an accepted run or source closure.

Source references: [C106 original/publication](../artifacts/ni08/c106-hold-source-acceptance-20261007/README.md), [DS41 source and parent](../handoffs/active/deepseek-v41-flash-evaluation.md), [prospective belief consumers](../handoffs/active/vidya-belief-substrate-program.md), [NI08 progress](../progress/2026-10/2026-10-07-codex-ni08-continuation.md).

## Native registry description projection — 2026-10-07 accepted source boundary

**Confidence: verified for source/output custody and exact publication.** The supported registry writer now regenerates the retired-policy description into APP main `01db99c`. MAIN accepted the actual output, generated banner and hidden cache from the corrected original capture; its typed delta is solely the historical retired-field prose scalar. The first original upload remains partial because it omitted hidden cache bytes. Complete custody and exact product publication close the two enrolled source/document checks while operative selection policy and runtime remain unchanged. This document operation stays ungraded, with native receipt/JUnit/ClaimTuple absent; neither the custody completeness nor successful publication creates a performance or inference claim.

Source references: [original output and publication](../artifacts/ni08/inf50-native-writer-product-acceptance-20261007/README.md), [source owner and remaining runtime probes](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh), [belief-source association](../handoffs/active/vidya-belief-substrate-program.md), [NI08 progress](../progress/2026-10/2026-10-07-codex-ni08-continuation.md).

## Reviewed sparse-index preflight — 2026-10-07

**Confidence: verified for source-view custody.** Read-only Git checks refreshed the private index cache’s inode/mtime/ctime. MAIN approved an explicit comparison projection for those three auxiliary fields while retaining original snapshots and exact raw-index/semantic-stage/source/configuration checks. Three guarded sparse-set checkpoints preserve the eleven retained source files and committed originals. Prior refusal journals and large source/index backups remain private KEEP dependencies; no C26 or UFH native task closes through this bookkeeping operation. [Original guarded custody](../artifacts/ni08/three-source-view-sparse-custody-20261007/README.md), [running source scope](../docs/reference/ni08-non-inference-continuation.md).

## Inert experience-data contract — 2026-10-07

**Confidence: verified for the authored source contract only.** RTG-39 now has a13-field provenance contract separating recorded observations from generated targets, a frozen teacher from a trainable student, and packing lineage from verifier evidence. It carries masks, splits, licenses and source identities without creating records, training a model or producing a ClaimTuple. The reviewed paper does not show a KL advantage over sampled next-token targets; prompt improvement, same-task retention and OOD transfer retain separate metrics and budgets. Its unspecified checkpoint sizes and absolute training costs remain unsized. Broader distillation and domain choice retain their existing gates.

Source references: [authored contract](../docs/design/experience-distillation-data-contract.md), [RTG-39 source findings and gates](../handoffs/completed/swarm-dataset-distillation.md), [MAIN published acceptance](../artifacts/ni08/rtg39-source-contract-acceptance-20261007/README.md), [official paper](https://arxiv.org/html/2607.21051v1).


## 2026-10-07 — UFH source checkpoint and dated campaign evidence

The UFH12 spill-summary change makes the 4,000-character request limit include labels, bounded prior summary, and at least one character from the new tail. Acceptance is tied to the published exact-source APP product and original mocked-worker control, with typed custody projected through the existing CI carrier and shared grade. This is a source/API boundary result, not a finding that generated summaries are correct or evidence-complete; TOC-SP-3 and inference/runtime/deployment gates remain separate. [Source handoff](../handoffs/active/context-and-token-economy.md#prospective-bounded-spill-summary-request-correction--2026-10-07) · [Original acceptance record](../artifacts/ni08/ufh12-spill-summary-source-acceptance-20261007/README.md).

### Bounded CI source controls and remaining runtime boundary — 2026-10-07

EVL42 preserves the original actual-wrapper attachment path and 44 synthetic controls; its source-bound checker result is incomplete (rc=1; 1 current, 3 missing, 3 stale, 41 unresolved). The accepted carrier supports fixture conformance only and does not establish healthy or repaired pins. [Original source and custody](../artifacts/ni08/evl42-actual-pin-scan-source-acceptance-20261007/README.md).

C26’s accepted source/native pair covers a mocked stop-cancellation control surface. The original hosted run passed all 46 selected JUnit cases and its full source/readset/typed-result custody is accepted. This does not test the mixed runtime parent, physical serving floor, actual cancellation during inference, quality or performance. The `0858` NULL and `aad7`/`17f` FALSE outcomes are retained as separate originals. [C26 scope and custody](../artifacts/ni08/c26-current-source-acceptance-20261007/README.md) · [DS41 owner handoff](../handoffs/active/deepseek-v41-flash-evaluation.md).

TD-29.M0a.S0 remains a prospective source-control child: 119 AST definitions are proposal-time inventory only; the original JUnit determines actual collected cases. No original native capture or product publication is established at this checkpoint. Keep its independent sidecar/runtime parent and dependency gate open. [TD-29 source task](../handoffs/active/routing-program.md#track-typed-decision-plane).


## HG5 force control and TD29 fixture preparation — 2026-10-07

HG5’s bounded five-file force-mode patch has MAIN structural acceptance only. It adds one explicit `architect_general` consultation to eligible completed direct/frontdoor answers, preserves the default-off feature flag and old default/off goldens, and retains the original answer with bounded actual accounting when the consultant fails or returns empty/error output. REPL finals, tool/image/role-override and empty/error initial answers remain ineligible. Four focused whole-module controls and source publication must still be accepted before closing HG5; no flag or runtime activation is implied.

TD29’s private current-tip APP130a and ROOT46e9 recipe commits are reviewed, with the ordinary installed ROOT hook passing. The original122-control off-host event and product publication are still pending in this cut. Package refusals preserve their original evidence and require corrected fresh MAIN-bound approval; they do not create a new operator decision. Source-only conformance never establishes runtime prefill speed or the parent’s three-arm sidecar evidence.

Sources: [HG5 owning task](../handoffs/active/reviewer-control-plane.md#track-reviewer-escalation-and-human-gate-policy), [prospective fixture/source tasks](../handoffs/active/vidya-belief-substrate-program.md), [MAIN continuation](../docs/reference/ni08-non-inference-continuation.md), [dated progress](../progress/2026-10/2026-10-07-codex-ni08-continuation.md).


## HG5 and TD29 source-control boundary — 2026-10-08

HG5's exact five-file opt-in force source commit and four-module recipe are reviewed; its 87 prospective identities are unexecuted. Publication and original mocked controls remain the next source boundary. TD29's original off-host attempt at recipe `278545e` stopped during conftest import because FastAPI was absent: exit 4, NULL receipt and no JUnit results. Its correction expands the existing lock selection to 64 packages and all 905 wheel hashes, preserving the 119 definitions and 122 prospective identities. Source review, dependency preparation and a failed setup each retain their own meaning; none closes a source task or proves runtime behavior.

Sources: [MAIN source checkpoint](../docs/reference/ni08-non-inference-continuation.md#periodic-full-checkpoint--2026-10-08-reviewed-source-and-capacity-boundaries), [original acceptance custody](../artifacts/ni08/periodic-full-governance-20261008/README.md), [daily progress](../progress/2026-10/2026-10-08-codex-ni-main.md).


### SC55 source-owned graph-profiler provenance — 2026-10-08

The Research capture contract records immutable pre/during-run facts and seals original artifacts after closure. It binds source/binary/compiled knobs, graph identity, thread/filter/IQK/window/evaluation semantics and native metric labels. The strict reader refuses malformed, ambiguous or changed custody; missing labels never become invented tuples. Original offhost source controls passed43/43; the later normal-ingest source event passed all48 whole-module controls with original JUnit and custody accepted by MAIN. The five Research files are published on main c722 and ROOT strict seal-file custody wrapper, dispatcher Source and CLI choice are published on main bf7901. Missing native labels produce no tuple, and projection uses the unchanged shared measurement ladder. These are synthetic source-conformance results only. The live measurement parent stays open pending an owner-controlled fresh capture.

Sources: [accepted source contract](../artifacts/ni08/sc55-source-contract-20261008/README.md), [SC55 tasks](../handoffs/active/vidya-belief-substrate-program.md), [source-table enrollment](../scripts/vidya/adapters/README.md).


### HG5 original87 source controls and dashboard counting — 2026-10-08

MAIN accepted original push run37721932296, attempt1, at source e54175d: all87 expected synthetic cases passed with zero failures, errors or skips. The existing shared CI carrier records Judged/Located TRUE and preserves2,229 original input hashes. This establishes source/fixture conformance only; model quality, efficacy, live inference and runtime activation are outside the result. Earlier FALSE and NULL originals remain unchanged. The source child closes only through MAIN’s canonical task integration.

Dashboard completion means checked tasks, not every card’s generic done scalar. The latest retained response contains6324 checked tasks of9811 (64.5%), with active/blocked3700 of6109 (60.6%). Another180 done scalars are prose✅marker chips on39 completed/archived cards with total0. Adding them yields6504 but does not create more completed tasks. The previous FULL186 raw6500/9810 sum likewise mixed6320 checked tasks with180 markers; its acceptance originals are preserved. Use the checkbox-filtered ratio in future summaries and retain markers separately. These dashboard counts include inference/gated work and are distinct from the scoped NI08 tally.

Sources: [reviewer source-control task](../handoffs/active/reviewer-control-plane.md#track-reviewer-escalation-and-human-gate-policy), [MAIN task integration and scope](../handoffs/active/engineering-hygiene-backlog.md), [dated original-results review](../progress/2026-10/2026-10-08-codex-ni-main.md), [checkbox counting axiom](../agents/shared/SESSION_LIFECYCLE.md#two-axioms-canonical-statements--cite-dont-restate).

### Ingestion and HG5 source-contract refinements — 2026-10-08

The HG5 force source child is now integrated and published in ROOT `79ac2e0`, following APP main `76624a91` and the accepted original 87-case run. This closes one scoped source task and brings the campaign tally to 188; the HG-5 runtime/H3 parent remains open. The force mode remains default off, preserves request-owned cleanup and frontdoor fallback, and makes no activation or efficacy claim. Sources: [HG5 owning handoff](../handoffs/active/reviewer-control-plane.md#track-reviewer-escalation-and-human-gate-policy), [campaign continuation](../docs/reference/ni08-non-inference-continuation.md).

The ROOT79ac dispatcher review found45 registered Source names and one contract mismatch: `odl-unlimited-ocr-run` is registered but absent from the CLI's literal choices. The graph-profiler and ODL adapters also lack named coverage in the whole-module fixture builder/exemption union. MAIN enrolled VB-INGEST-CONTRACT-SYNC to restore those existing references before the next whole-ingestion source controls. The task requires preserving current Source registrations and assertions; it does not add a measurement class or grading ladder. SC54-WRITE/READ remain separate prospective quality-capture tasks, with their 42+60 selected cases unexecuted.

The accepted HG5 request-event source contract covers completed explicit-plan post-answer interventions. An upstream failure before that boundary emits no event, so the record cannot support an all-request denominator. Observed outcome and nullable counter status are separate fields; producer-side source context does not attest which revision was loaded at runtime. Its 31 writer cases remain unrun; validation will include the current integrated TD/HG source, and no live correctness, efficacy, or historical backfill claim follows.

Sources: [source registry and prospective contract](../scripts/vidya/adapters/README.md), [open source tasks](../handoffs/active/vidya-belief-substrate-program.md), [checkpoint review](../progress/2026-10/2026-10-08-codex-ni-main.md).

### TD-29.M0a.S0 current-source controls — 2026-10-08

MAIN accepted the original ROOT recipe at `11f1b00ae478a76544eb3b649f4b0d9af199095a` and hosted run `37729628899` attempt 1: all 209 original JUnit cases passed across seven whole mocked modules (TD122 plus unchanged HG87), with zero failures, errors or skips. The 175 AST definitions are source inventory; JUnit is the executed-case authority. The existing native CI carrier yields only the current Judged/Located source-control observation. This result establishes neither live prefill behavior nor model quality, inference, performance, runtime activation or the three-arm sidecar. Earlier FALSE and NULL originals remain distinct; TD-29.M0a, TD-29.M4 and parent inference gates stay open. The paired VB companion is one scoped child, not a second completion.

Sources: [original acceptance and custody](../artifacts/ni08/td29-current-source209-acceptance-20261008/README.md) · [TD-29 source/control handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) · [VB companion handoff](../handoffs/active/vidya-belief-substrate-program.md) · [adapter source contract](../scripts/vidya/adapters/README.md).

### HG5 request-event writer source acceptance — 2026-10-08

APP main `974cb4017791a5d500269fd44f7d9903528e1d5d` contains the default-off request-event writer. The original push run `37734573366`, attempt1 at ROOT recipe `5e653b10f2bf2853f4f8f40c69eb24c91f877837`, passed all240 whole-module source controls (TD122, HG87, TAP31), zero failures/errors/skips. MAIN independently accepted source, publication, original artifact/receipt/JUnit/readsets and the ordinary APP-main fast-forward. Exactly one scoped writer child is complete. Its event scope begins at the completed explicit-plan post-answer boundary; initial upstream failures emit no event, nullable counters and loaded-origin unknowns remain unknown. The strict reader is newly available non-inference work, while runtime/H3 and efficacy gates remain with their owners.

Sources: [writer source acceptance](../artifacts/ni08/hg5-request-event-writer-source240-20261008/README.md), [writer/reader contracts](../handoffs/active/vidya-belief-substrate-program.md), [dated progress](../progress/2026-10/2026-10-08-codex-ni-main.md).

### Published source controls and prospective dry planning — 2026-10-08

ROOT main `11649e2a` publishes the reviewed SC54, MF and M12h source integration. SC54’s original 102 controls validate the quality writer, strict reader and whole ingestion module; the earlier 97/101/101-control failures remain immutable. MF’s original four controls validate default-off scalar instrumentation published on APP main `a4cc85eb`, with runtime origin still unknown. M12h’s original eight controls validate deterministic match preservation on Research main `daa1855a`; no LLM judge was invoked. These source controls establish neither live quality or rates nor runtime activation or parent completion.

The newly enrolled `VB-EVL49-S04-V10-DRY-PLAN` will validate three model-free E5 planning controls. Its prospective profile binds the six-source import closure, 31 manifests and native context before invocation; these controls remain unexecuted. Enrollment authorizes no execute/operator-grant flag, affinity preflight, server, model weights or claim of current host readiness. NI08 remains at 206 scoped completions: 133 existing checkbox closures and 73 completed scoped children.

Sources: [source integration custody](../artifacts/ni08/sc54-mf-m12h-source-integration-20261008/README.md), [prospective source task](../handoffs/active/vidya-belief-substrate-program.md), [source registry](../scripts/vidya/adapters/README.md), [publication review](../progress/2026-10/2026-10-08-codex-ni-main.md).

### Model-free dry planning and dependency correction — 2026-10-08

Prospective Tulving SRS comparison controls are enrolled on ROOT main `90f1787` before their first native event. The actual scorer proposal records populated-bin identities and refuses mismatched comparisons; its 32 whole-module controls remain pending. This source gate does not establish equal difficulty across books, improve scores or ratify a metric construction.

MAIN accepted EVL49 v5's three original model-free dry-planning controls with 77 readset entries and all 16 generated outputs, including harness argv, stdout, stderr and exits. Their 11/8/12-cell manifests remain non-decision-grade; 75 declared input paths are unchanged. The v3 NULL and v4 TRUE originals remain separate, and later evidence does not fill missing historical streams. The complete capture task closes while source-runbook integration and actual benchmark admission remain separate.

M12j closes through correction of the historical dependency claim. Dated metadata shows Research pandas 3.0.3 / pyarrow 25.0.1 and APP pandas 3.0.2 without pyarrow distribution METADATA. Research minimum requirements are satisfied by those metadata versions, but its reviewed lock resolves pyarrow 24.0.0. No imports, native linkage, replay or environment mutation were performed. M12i therefore still needs an owned replay/runtime closure. [Original evidence and limits](../artifacts/ni08/evl49-m12j-source-closure-20261008/README.md), [durable dependency correction](../docs/reference/tulving-offline-scoring-dependency-correction-2026-10-08.md).

HG5 version2's original APP and ROOT source-control envelopes are NULL because JUnit suite counts include subtests beyond their named case inventories. The ROOT log also records two meaningful failures: the new adapter lacks the identifier required by the actual ingest Source constructor. These originals remain unchanged; fixes and a new source iteration are being prepared. No deployed runtime or intervention efficacy follows from source publication.

Sources: [owning source-capture tasks](../handoffs/active/vidya-belief-substrate-program.md), [source registry](../scripts/vidya/adapters/README.md), [M12 handoff](../handoffs/active/memory-program.md), [current progress](../progress/2026-10/2026-10-08-codex-ni-main.md).

## Native CI source custody and normal lineage reconciliation — 2026-10-21

**Confidence: verified engineering source/custody findings; bounded source conformance only.**

The original copied-proposal capture at ROOT `9ed97e6efb044a91c4ed51ec0febaf518efe084e` preserves hosted 63/26 fixture cases. The S05 capture at `8168cb17089e60c098ffa8b9a501440e1435ebaf` preserves native TRUE outer 1/1, the corrected saved-E1 33-manifest roster, two W1/W4 unchanged-harness dry plans, 48 generated outputs and 2,764 native input entries. These are source-conformance observations through the existing `ci-fixture-conformance` carrier and shared Judged/Located ladder, not quality, performance, current-pool readiness or owner-window observations.

The corrected saved-E1 grid is pinned by ordered roster SHA-256 `c577e45a0d37682b1d536df5c12ce86fe43807b9f25fd08e0ae74d312a96ef2e`; source generation and W1/W4 dry planning are achieved findings. Saved planning inputs do not prove today's 1.35 GB pool, placement or an owner observation window. Public metadata excludes the complete 2,764 input members and 48 generated-output members; retained original ZIP custody is required to reopen the complete native receipt. No historical tuple is reconstructed.

The four reviewed commits are reconciled in normal isolated merge `e44e5f47d4abb6cf125c64d7a9538d13eded7d50`, parents `9075c7a9302b8eeff774c8fc00b14e92035c7b48` and `5821eb145377354e12f00162e843804a7d75d5c5`, exact 14-path tree `e5f69298a5b412c3f4c36567cd1774cbd483173b`. MAIN independently accepted all 117 original command records, source bytes and four-commit ancestry. The first attempt's refusal is retained: only Git config origin presentation differed (`file:.git/config` versus `file:/workspace/.git/config`); values never changed. The successful second attempt used separately bound exact normal ROOT/OWN snapshots. The reconciliation was reviewed before publication; governance receipts record the actual subsequent run.

Six focused source-capture tasks passed **200 controls** with zero skips: [NIB83](../artifacts/ci/nib83-native-source-20261021/README.md) seven, [PII metadata](../artifacts/ci/pii-native-metadata-source-20261021/README.md) 52, [CJ10](../artifacts/ci/cj10-prompt-source-20261021/README.md) 59, [S05 observer](../artifacts/ci/s05-observer-source-20261021/README.md) eleven, [CJ14](../artifacts/ci/cj14-redundancy-source-20261021/README.md) 44 and [CJ5/6/7](../artifacts/ci/cj567-fixture-source-20261021/README.md) 27. These are execution units across six tasks. The unchanged existing reader projects original native receipts and grades them Judged/Located; source conformance does not establish judge quality, model performance, a post-E17 cohort, a live owner window or a measurement warrant.

Completeness requires reading the original case dispositions: CJ10's first native TRUE retained five missing-PyArrow skips; a fresh hash-pinned environment with mandatory imports executed all 59 controls without altering those old results. CJ5/6/7's first custodian timed out downloading a successful run's archive; a separately recorded acquisition recovered the same API-digest-bound bytes without rerunning or resealing native execution. PII disambiguation covers typed CI fields and the supplied owned-operation metadata context, while refusal controls remain load-bearing; it is not a privacy guarantee. Public custody bundles are explicitly nonportable metadata subsets, with complete archives and raw readsets retained in private KEEP custody.

### Source References

- [Proposal original source capture](../artifacts/ci/proposal-native-fixtures-20261008/README.md).
- [S05 roster, original custody and public exclusions](../artifacts/ci/evl49-s05-native-source-20261008/README.md).
- [MAIN original reconciliation acceptance](../artifacts/ci/native-source-reconciliation-20261021/README.md).
- [Current source registry](../scripts/vidya/adapters/README.md).

## Incremental synthesis — 2026-10-21: verify fusion engagement before interpreting parity

A fused MoE up+gate path initially appeared numerically exact because its graph predicate never matched: the gate and up `MUL_MAT_ID` nodes are siblings consumed by SWIGLU, not a linear chain. The zero NMSE therefore compared the unfused path with itself. The corrected predicate checks that sibling topology, shared routing inputs and single-use constraints; per-cell engagement markers now guard the comparison. A barrier also protects the unfused fallback when the IQK kernel fails after writing scratch data. CPU reference checks passed for MUL_MAT_ID (815/815), MUL_MAT_ID_FUSION (13/13) and SWIGLU (24/24), plus 27 switch checks. This establishes tested path engagement and CPU correctness for the recorded cases, not a speedup: the T3 screen remains unrun, and the Qwen3.6 MTP model's gate/up experts are separate, so this fusion applies to the frontdoor.

Sources: [CH-19 implementation and test record](../progress/2026-10/2026-10-21-ch19-fix.md); [CH-19 owner handoff and remaining speed gate](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate); [workspace-f8 progress and work boundary](../progress/2026-10/2026-10-21-workspace-f8.md).

### Advisory staged-shell SIGPIPE check

The versioned pre-commit extras call a staged-blob checker for producer pipelines using `grep -q` while pipefail is active. Early consumer exit can give the producer SIGPIPE and turn a successful match into a failed pipeline. The checker recommends a consuming safe form and stays warn-only, including scan errors. Original hosted run39617059382 at source56b782ebf20a88b356057983bf73594b5e22a907 passed all11 named checker controls. Source inspection covers installer wiring; the controls do not establish live installed-hook activation. [Native evidence](../artifacts/ci/lint-sigpipe-source-20261021/README.md).

## FM2 and FM4 native diagnostic context acceptance — 2026-11-18

The official retained-native FM2 coordinator entrypoint canary selected one original diagnostic with no refusals or reliance; the official FM4 shared-reader canary selected both original terminal-dispatch receipts with no refusals or task-gate claims. Both completed allocator rc0 and preserved the existing Judged/Located harness scope. FM4 task outcomes remain null. These results establish diagnostic context assembly; genuine coordinator review and suitable oracle/task-accuracy acceptance remain separate. See [FM2 findings](../docs/findings/fm2-native-source-control-20261118.md) and [FM4 findings](../docs/findings/fm4-native-dispatch-projection-20261118.md).

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-11-19 (wrap-up: code-mode C3 results, import bug, MCP session contract, P6 catalog capture). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-09 (workspace-f2 / pipeline-mgmt compile). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): typed-decision plane TD-29.M4 cache pairs (12/18 valid, INCOMPLETE), request-source/RTE source, ThinkPRM verifier plumbing, thinking-budget flag, TD-15a. Earlier: 2026-10-23 (wrap-up sweep 18, workspace-f8: the 4-arm turn-1 grammar run: no grammar beats legacy, default off; LB3.3 and LB11.1 counters). Earlier: 2026-10-23 (wrap-up sweep 17, workspace-f8: a swallowed exception disabled the turn-1 grammar; the code extractor now strips `<think>`). Earlier: 2026-10-22 (wrap-up sweep 10: loop guards, trajectory producers, repeat-call decision). Earlier: 2026-10-22 (wrap-up sweep 7: structured-output abort, repair telemetry, trajectory artifact). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-10-06 (root final wrap-up; incremental synthesis appended); previous compile record:  (orch prior-art intake: `/v1` backpressure is 502 with no Retry-After; the HS-OD-8/9, HS-16 and HS-17 fixes; no dependency on MCP sampling); previous: 2026-09-25 (main-ak-seat wrap-up compile: file-backed context needs retrieval budgets; live preflight must enforce COR/anchor identity; interrupted actor calls remain typed evidence); earlier: 2026-09-24 (speech-lane wrap-up compile: a byte-identical tool-output cache keyed on argv plus input identity (R4 precursor); TOC-RD-1b PII hook over-blocks perf periods in table cells); earlier: 2026-09-19 (TD-12..TD-15 one-call tool + argument arm from intake-1493's operation × conditional-target heads; tool-args wiring behind `typed_decisions_tool_args`; id_only native default); 2026-09-18 (backlog-churn-2 sweep: the OpenCode reaper on three-state liveness with `unobservable` withholding VACUUM; the daemon stale-inode class (NIB2-81) and why the static census cannot see an instance; `x_force_role`/422 contract; TD-1d contested at n=4); 2026-09-17 (wrap-up sweep: TD-1d id-only cue bench, TD-4 closed-set 18/18 vs free-form 6/18, HS-15 capability contract, the reviewer-truncation and dead `/chat` tool-field fixes, the trace pairing-key producers, dashboard token provenance, and the stale-next-action reporter); 2026-09-17 (doc audit: FastMCP 3 refuses an undeclared argument — P0.3 finding reversed; the four-layer `/v1` structured-output record and the Harness Cards get standing homes; three seam residuals recorded; the typed-decision native arm fails closed on non-tokenized candidates → TD-1b; installed-pin vs Dockerfile drift); earlier 2026-09-17 (research-intake delta: the typed-decision call path (TD-1/TD-1a), closed-set tool arguments (TU-TD-1), the fuzzy/deterministic GUI build posture (FW-2), and the PAW compile spike tooling; evening: NIB2-79 dead registry entries removed; NIB2-78a one-line degrade and the `close()` lock-release fix; root `.mcp.json` on the venv); earlier 2026-09-17 (afternoon: OP-9 resolved as a pinned host cron, with a single documented hub lifecycle; two dead startup surfaces filed); earlier 2026-09-17 (later pass: the closure audit's triage counts and clean cite-check are recorded, and a hub manifest naming a stopped store is reverted; earlier: the hub readiness deploy question is resolved with the deployed read-only origin/main view; earlier incremental: closure audit proves ticks true, readiness rendered on the backlog graph, re-point reasons and promote-vs-inline rule, hub served from a read-only origin/main view, container-aware supervision cron); earlier: 2026-09-14 (noninf sweep addendum: the `ToolRegistry` invocation-log contract is now explicit — process-global, a bounded `deque(maxlen=1000)` diagnostic ring with `ORCHESTRATOR_TOOL_INVOCATION_LOG_MAX`, `get_invocation_log()` guarded by an `ast` test against request-scoped callers, and `clear_invocation_log()` documented as not a per-request mechanism; per-request tool telemetry reads `REPLEnvironment._invoked_tools` instead — `d65a4e93`); same day: the silent-contract-mismatch family: six REPL/tool paths emitted an instruction, pointer or argument that another component of the same runtime rejected, ignored or ran without — `FINAL('done')`, `{}` tool arguments, spill-footer argument order, a never-matching output regex, an unreachable `fetch_report`, an unredacted compressor — fixed with executing tests; plus measure-first rows for verify-before-stop, announced-action nudges and reasoning runaway); previously 2026-08-24 (the hub wrong-checkout incident: a dashboard process launched from a frozen worktree checkout certifies its own staleness, the watchdog cannot see it, and /proc cwd comparison is an unreliable probe here); previously 2026-08-23 (evening tier-1 pass: the two-valued-health-check family gets its enforcement pass — OBS-3/4/5/7 all converted to three-state checks where unobservable ≠ clear: an unreadable MemAvailable now fails the inference guard instead of degrading to all-clear, `autopilot_running()` is three-valued via the singleton flock with only a confirmed `stopped` licensing a shadow launch, the bench preflight's `unobservable` FAILS in strict and advisory modes, and the committed `sudo pkill -f claude` in emergency_cleanup.sh is DELETED; earlier 2026-08-13 note: a research-intake round on agent-fleet failure grading found an Apache-2.0 trace-annotation tool (AdaMAST) that runs against our own Claude Code / Codex transcripts with no success/failure oracle required, superseding an unlicensed predecessor (MAST) — see below; earlier 2026-08-12 note (the plane rule gets its first enforcement pass and a matching failure mode: a **two-valued health check cannot say "I cannot tell"**, and three separate supervisors were found resolving that ambiguity into a confident restart, a confident kill, or a confident green. Plus a registry probe moved from transport to semantics, and a stale-source check wired only into the mode nobody runs — see below; earlier 2026-08-10 note: the dashboard plane rule — data contracts with their subsystem, pages/nav/registry with the hub — **supersedes** the 2026-07-05 transport-rule boundary recorded below; plus the shared nav registry, the absence-is-loud rendering discipline, and the one-assembly-path rule)

### Compiled Update — 2026-11-09: churn tooling defects and install-closure rule

- **Installed-copy defects.** `churn_up.sh` `start_bg` wrote a wrapper pid to the janitor pidfile (box PIPE-EVE-CHURN-UP-PIDFILE), and `bin/churn/reclaim_row.py` expects the repo `scripts/` tree so its imports fail from the installed copy (box PIPE-EVE-BIN-CHURN-MODULES). Rule recorded: an installed script's import closure is part of what the install list must cover. Pipeline filed results with the repo `file_result.py --no-reclaim --verdict-json` because the installed copy lacks `row_worktree` / `worktree_gate` / `keep_tail`; 107 results were unfiled. Sources: [backlog-churn-runbook](../docs/guides/agent-workflows/backlog-churn-runbook.md), [pipeline-mgmt progress](../progress/2026-11/2026-11-09-pipeline-mgmt.md).
- **Guards landed (workspace-f2):** worktree_gate per-repo bases, first-push / update-ref / regen guards, `close-lane` with token-boundary ticket match and idle floor (LR-11), NIB2-98 job-fence RAM admission gate (20 tests plus negative control, ac89176ab; opt-in until Pipeline injects `--need-ram-gib`; grant checks still use a 64 GiB margin against the ratified 100), NIB2-99 workspace-clone-drift alarm, PII-NM-OFFSET narrow nm-row rule, LR-10 orchestrator age-based eviction (the Fable audit also fixed a cache-eviction race, 02af4bda). Sources: [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md), [workspace-f2 progress](../progress/2026-11/2026-11-09-workspace-f2.md).
- **PII hook bypass.** The Fable audit found a bypass through the nm size field (0d4658ad1). Source: [workspace-f2 progress](../progress/2026-11/2026-11-09-workspace-f2.md).
- **Backup tooling.** The host owner corrected a first handoff that had real errors (crontab owner, restore-test parsing, unsafe retention): ai-sessions keep 2, opencode keep 3 per store, loop-state 04:45; restore test 24 DBs PASS, chain_ok PASS. Same source.

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **agent-browser** (intake-257#00) Apache-2.0 Rust browser-automation CLI emitting accessibility-tree snapshots for LLMs. Not applicable as filed; possible tool-layer reference.
- **OpenAI Privacy Parser** (intake-452#01) Inverse of the Privacy Filter: returns PII spans over an 8-label taxonomy with regex, 1.5B model (0.733 F1, ~500 ms CPU) and hybrid backends. Adopt patterns for CPU-side PII span detection.
- **MultiKernelBench** (intake-667#00) 285 kernel-generation tasks in 14 categories with a pluggable Backend interface. Dive (2026-08-10) narrowed the premise: upstream now ships its own HIP backend, so adopt the harness component for gfx90a kernel generation.
- **text-to-cad CAD Skills** (intake-915#record) MIT library of 11 model-agnostic skills, STEP-first artifacts and build123d-default sources with mandatory visual review. Dive found no fabricated performance claims; adopt as a skill-packaging pattern.
- **Qwen-MM-Plugins tracker** (intake-1101#record) Issue #7 on pluggable search is open; none of serper, exa or tavily is self-hostable, but the maintainer plans an API-key-free core with search split out, resolving our policy blocker by removal. QMP_REF pinning is not an effective supply-chain mitigation for most harnesses.
- **omp.sh landing and distribution endpoint** (intake-1149#record) Canonical claim surface and install endpoint for oh-my-pi; verified inside the a related entry dive and nothing overturned (the Stage-1 decline was reversed per operator "deep dive all").
- **The Bitter Lesson of Tool Calling** (intake-1124#record) Selected as a free-lunch interface change but does not survive the primary source: programmatic tool calling underperforms JSON by an absolute 14.1% on average in parallel categories. Verdict superseded; keep JSON tool calling for local models.
- **AsyncFC future-based async function calling** (intake-1119#record) Execution-layer-only async calls reach 1.26x on BFCL v4 Web Search and 1.44x on SWE-bench Lite. The dive deflated the headline: the model does not reason over an unresolved future when later decoding depends on the result. Relevant to the orchestrator tool loop.
- **skydiscover repo: EvoX/AdaEvolve implementations** (intake-1453#record) Apache-2.0 code: EvoX as a hot-swappable EvolvedProgramDatabase with score formula matching the paper; AdaEvolve intensity defaults 0.1/0.7 (shipped config 0.15/0.5), UCB C=1.41; 12 --search choices (4 external wrappers). Repro issue #57 (plateau 2.5414 vs 2.629) closed as a missing scipy extra. Installable artifact for autokernel search experiments.
- **CORAL companion code** (intake-1455#record) Shared state in .coral/public (atomic attempt JSON, notes with claim/evidence frontmatter, skills, heartbeat); manager polls every 5 s with defaults reflect=1, consolidate=10, pivot=5. Runtimes include claude_code, codex and opencode, and OpenAI-speaking ones can target the local orchestrator /v1. The paper's best-of-4 control arm is not shipped and multi-island defaults to count=1.
- **system-one-adapter-python (LLM-backed TypeSafeClient)** (intake-1473#02) Drop-in replacement scoped to the system_one evaluation call, backed by OpenAI or Anthropic APIs or custom OpenAI-compatible endpoints; the output schema is built per request with msgspec.defstruct (intake-1473#02) and the score is (max_prob - uniform)/(1 - uniform) (intake-1473#05). Corrections: normalization is off by default and discrete mode collapses confidence to 1.0. A pattern for pointing a typed-decision client at our local orchestrator /v1.
- **SakanaAI/ShinkaEvolve framework** (intake-1596#01) Runnable Apache-2.0 local/Slurm framework with asynchronous proposal and evaluation; 41 targeted mechanism tests passed. Implements a capped archive, island sampling, parent policies, novelty filtering and optional migration (intake-1596#01), but is configuration-sensitive and has drifted from paper-era code; main cannot replay the AIME, ALE or MoE results.
- **SakanaAI/ALE-Bench evaluator** (intake-1599#01) Benchmark and generic evaluation toolkit for score-based AHC tasks, explicitly not officially supported by Sakana or AtCoder (intake-1599#00). The one-private-evaluation budget is a software workflow rule, not a sealed grader (intake-1599#01); private seeds live in same-process state. The complete ALE-Agent and paper trajectories are absent; the toolkit includes an MCP surface.
- **SakanaAI/drq minimal implementation** (intake-1602#00) Minimal pure-Python DRQ loop with prompts, a CPU simulator, OpenAI client and 317 human warriors (intake-1602#00). Overturned: it cannot reproduce paper aggregates, since discovered-warrior data and analysis are absent. No official ROCm or llama.cpp path, but the AsyncOpenAI client can be redirected via OPENAI_BASE_URL to a local llama.cpp server; simulator license metadata conflicts (CC BY-NC-SA vs MIT).
- **sakana-ai-reproduction-uni-siegen repo** (intake-1608#00) Singularity/Slurm scaffolding, a modified AI Scientist tree, KNN and SGD templates and reviewer-decision utilities (intake-1608#00). Only five generated PDFs are top-level result artifacts and no ledger of attempted/failed runs exists (intake-1608#01), so aggregates cannot be reconstructed; root license unspecified.
- **Population DRQ implementation and result subset** (intake-1613#00) MIT repo releases external benchmark summaries, ten champion files, two battle traces and a toy ecology summary (intake-1613#00). Prompts, completions and trajectories for the 40 campaign replicates are absent despite the paper saying they were logged (intake-1613#01), narrowing reproducibility.
- **DEI asynchronous QD implementation** (intake-1615#00) Supports Linux vLLM (NVIDIA only), macOS MLX and remote APIs (intake-1615#00), but the tree has no paper outputs or run manifests, no documented ROCm path and no root license (intake-1615#01 scope). Component adoption declined (not applicable) on that basis.
- **LMCA mutation-chain analysis toolkit** (intake-1617#00) Apache-2.0 code, configs, notebooks and tests for neutral mutation-chain diagnostics (intake-1617#00). The paper's result CSV/JSON and trajectory archive are omitted and reruns need provider keys (intake-1617#01), so published measurements cannot be reconstructed.
- **SWE-bench canonical harness** (intake-1684#00) Docker-based evaluation harness for GitHub issue patching, now a v5-era CLI under the renamed canonical owner; materially newer than the harness pinned by DGM. Adopt as eval component after pinning version.
- **sums-and-differences-of-sets evaluator** (intake-1689#00) Repo gives an exact 3-argument evaluator and a 5-argument floating-point bounded search computing theta = 1 + (log|U-U| - log|U+U|)/log q(U); a comparator for GHR theta, not one-set C(A). Verifier for search-produced constructions.
- **Monty Python sandbox** (intake-1850#00) Pydantic's Rust Python sandbox with pooled persistent sessions and suspend/resume snapshots; host capabilities explicit but callbacks run with host authority and need validation. Static verification only; candidate REPL sandbox.
- **Monty Rust Python sandbox** (intake-1864#00) MIT-licensed Python 3.14-subset sandbox in Rust with explicit host functions and mounts (intake-1864#01). The full Monty server is closed-source, distributed as a private container (intake-1864#02). EPYC: candidate sandbox for REPL tool execution, with the closed server excluded.

### Compiled Update — 2026-10-23 (wrap-up sweep 18, workspace-f8): the 4-arm turn-1 grammar run, and the default is now off

**Confidence: verified** for the pass rates and timings (30/30 cells, task-cluster bootstrap); the gain is being confirmed on a larger task set (UFH14-LB3.4).

- **Result.** On a private frontdoor-shaped server (Qwen3.6-35B-A3B MTP Q8_0), 30 cells per arm: `off` passed 66.7% at 17.8 ms/token on turn 1, `legacy` 40.0% at 23.6, `call` 36.7%, and `lazy-legacy` 3.3% at 54.8. Off vs legacy: +26.7 pp (95% CI +10 to +46.7).
- **Why lazy lost.** `lazy-legacy` forced an immediate FINAL on every task (1.0 turns) and PATTERN-trigger grammar evaluation was about 2x slower per token on this server. The measured result supersedes the 2.1% lazy-cost figure from the synthetic window. GRAM-LAZY-1 is closed and the lazy branch was not landed ([speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh)).
- **Decision.** The operator set the turn-1 grammar default to off (orchestrator main `93055064`; opt back in with `ORCHESTRATOR_TURN1_GRAMMAR=legacy|call`). It goes live at the next API reload, together with `a498ffba`, `96c30079` and `a73af3cc` ([agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) UFH14-LB3.1/1b/1c).
- **The silent-failure path is closed (UFH14-LB3.3, orchestrator main `f3ab78b2`).** The turn-1 grammar block's blanket `except` now warns once per exception type, bumps `diag_counters["turn1_grammar_error"]` and writes a `turn1_grammar` parse_event, so the sweep-17 defect (a grammar that never applied, with no trace) cannot recur unseen.
- **Fence-cut thinking turns are now counted (UFH14-LB11.1, same commit, flag-off).** A `turn_ended_in_unclosed_think` counter and a `think_fence_cut` parse_event are always on; one bounded continuation of a fence-cut turn sits behind `REPL_THINK_FENCE_CONTINUE` (default off, byte-identical). Dropping the fence stop was rejected because it brings back repetition loops. Next: read the counter on live traffic after the reload ([agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)).
- **What still needs the grammar work.** XGRAMMAR-A2 remains relevant for opted-in grammars and for json_schema structured output, which is eager by construction, but no longer for the frontdoor default.

#### Source References (2026-10-23 wrap-up sweep 18, workspace-f8)

- [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) (UFH14-LB3.1b/1c, LB3.3, LB3.4, LB11.1)
- [speculative-decoding-mtp-refresh](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh) (GRAM-LAZY-1 closed, XGRAMMAR-A2 reconciled)
- [workspace-f8 progress, 2026-10-23 midday](../progress/2026-10/2026-10-23-workspace-f8.md)


### Compiled Update — 2026-10-23 (wrap-up sweep 17, workspace-f8): a swallowed exception disabled the turn-1 grammar, and the code extractor now strips `<think>` blocks

**Confidence: verified** (orchestrator main commits `a498ffba` and `96c30079`, their tests, and the KPF-LB1.1 run artifacts).

- **UFH14-LB3.2: the turn-1 grammar was dead code for a day.** A conditional function-local `import os` in `_execute_turn` made `os` a local name. The `os.environ.get` added by UFH14-LB3 then raised `UnboundLocalError` on every first turn, and `except Exception: pass` hid it.
  - Fixed on orchestrator main `a498ffba`, with an AST regression test that refuses a local `import os` there.
  - It was found by the mock proof of the 4-arm grammar run, not by any test or log.
  - UFH14-LB3.3 makes that `except` log and count ([agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)).
- **UFH14-LB11: `extract_code_from_response` now strips Qwen3 `<think>...</think>`.** Before the fix, reasoning prose containing `=` was swept into the code candidate and `ast.parse` failed. The extractor returned `''`, the "all comments" nudge fired, and after 3 nudges the graph raised "Max nudges (3) reached".
  - Fixed on orchestrator main `96c30079` (160 prompt_builders tests pass). Complete and empty blocks are removed, an unclosed `<think>` drops everything after it, and a stray `</think>` drops everything before it.
  - Exposed roles: those with thinking on and the raw `/completion` lane, i.e. `architect_critic`, `coder_escalation` and `ingest_long_context` while `thinking_roles_chat_lane` is off.
  - It was found when KPF-LB1.1's capture came back INCOMPLETE ([kv-prefix-fork-and-paged-attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention)).
  - Open follow-up UFH14-LB11.1: the `"\n```\n"` stop sequence can still cut a turn inside an unclosed `<think>`.
- **Both defects fail into a plausible outcome, not an error.** One produced "no grammar", the other an empty code block plus nudges. Neither is live yet: both go live at the operator's next API-only reload, together with `exec_write_flags`.

#### Source References (2026-10-23 wrap-up sweep 17)

- [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) (UFH14-LB3.2, LB3.3, LB11, LB11.1, LB10 reload box)
- [kv-prefix-fork-and-paged-attention](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention) (KPF-LB1.1 run 1 INCOMPLETE)
- [workspace-f8 progress, 2026-10-23 morning](../progress/2026-10/2026-10-23-workspace-f8.md)


### Compiled Update — 2026-10-22 (wrap-up sweep 10): constrained output stays unguarded, the producers of the trajectory artifact are wired, and repeat-call steering is not worth building

**Confidence: verified** for the landed code and the offline measurements named below (orchestrator commits, test counts, sample sizes); **inferred** for what the live API will show, because most of it goes live only at the next API reload and the 14-day parse-event window has not started.

- **Loop guards: the existing L2 detector stays best, and constrained output stays unguarded (HIL-LB1, orchestrator `258ce2d7`).** Locals' token-period and paraphrase detectors, a 1,024-token grace window and an in-grammar variant were ported and scored on the Who&When Pro injected loops (N=53 of 6,257, all ALFWorld): the existing L2 detector P 0.264 / R 0.623 / F1 0.371; Locals token-period P 0.318 / R 0.132; paraphrase and in-grammar+grace fire on none because the 30-line window and grace exceed whole trajectories; repeated-call >=1 gives R 1.0 / P 0.113. A test-after-edit exemption (a verifying call repeating an identical call after a mutating one) changes no verdict on 150 natural coding sessions (2 exempt of 11,376 calls). Decision: no loop guard on constrained output (`n_predict` bounds a runaway; in-grammar+grace cuts legitimate repetitive arrays past about 1,400-1,600 tokens and fires on 0 of 649 recorded JSON-shaped replies); the free-form guard is rejected because it reproduces the earlier TD-1d.2 cut. Reopen trigger: a census finds a constrained reply ending at the token limit with a periodic tail.
- **A side finding is unproven, not a bug (HIL-LB1a).** Replayed at the recorded chunk boundaries, the live free-form streaming repetition guard fires on 26 of 649 JSON-shaped tap replies (16 end exactly at the firing chunk; only 8 of 26 parse as JSON). The tap never stored the request grammar, so the flag cannot be recovered retroactively; inferred from the call-site template, 575 of 649 replies come from sites that pass `json_schema`, and all 26 firing replies fall in that inferred-constrained class. If those requests were constrained in production the guard was inactive for them and the replay firing is not a live cut. The tap now records `request_constraints`; the claim stays an inference until a post-hook tap shows it.
- **Trajectory-artifact producers are wired (orchestrator `9eeb7ba8`).** Rendered-history changes (summary refresh, two-level consolidation, escalation compression) now count as `prefix_cache_invalidations`; session compaction is deliberately NOT a producer because `TaskState.context` is never rendered into a prompt. Shell compaction arrives as a control-only `/v1` packet `x_session_compacted` (no inference) forwarded by the OpenCode plugin `session.compacted` hook, with the caveat that turns that do not run the graph produce no trajectory. Error-turn tool calls (baseline-diffed exploration calls) reach the trajectory artifact only, because the session-log record's `tools:[...]` renders into the prompt and adding them would change prompt bytes.
- **Repeat-call steering is not wired (TOC-SP-LB1, decided).** Consecutive identical (name, args) calls: qwen-gpu 1/3,383 (0.03%), qwen-local 0/918, cloud deepseek 1/2,745 (0.04%), Claude vault 77/32,179 (0.24%; 83% result-equal), Codex vault 28/7,107 (0.39%; polling tools excluded). Neither the result-equality notice nor the one-reply tool ban pays back its tokens and prompt surface at one repeat in 4,301 local calls; if a trigger fires, build the notice, not the ban (the one sizeable pattern is a cloud-agent `Edit` retried with an identical failing argument). Reopen above a 1% local repeat rate over at least 5,000 local calls.
- **Structured-output and serving-record observability.** `parse_events.v1` (orchestrator branch, since reported landed on main) records finish_reason, n_tokens, max_tokens and site per parse, with truncation tri-state (never folded into "malformed"); the 14-day classification needs merge, reload and time. The `serving_calls` recorder is the sharper lesson: the shared clone held 75 records and zero `method=infer`, against 4,739 `llama POST ... start` lines from the non-stream path, and the writer swallowed every exception, so nothing said it was dead. The cause is not reproduced offline; the fix counts recorded/skipped/failed writes (`health()`) and `record_http_call` now wraps worker_pool `/completion`, schema repair and both VL calls (`d0e0e477`); four call sites remain unwrapped and restoration is unproven until a post-reload infer-record to log-line ratio near 1.
- **Turn-1 grammar has a shape defect (proposal, default unchanged).** The grammar's tool-call shape is `TOOL("name", ...)` while the REPL's stop regex and `_call_tool` path use `CALL("name", ...)`; of 81 grammar-enforced March frontdoor rows 4 (4.9%) called any tool vs 26/685 (3.8%) non-enforced, pass 27/81 (33%) vs 311/685 (45%), confounded by suite mix. The flag `ORCHESTRATOR_TURN1_GRAMMAR=legacy|call|off` and raw turn-1 logging (`d0e0e477`) are in; the A/B (about 60 min CPU, ABA-alternated, rule predeclared) is open.
- **Frozen-build crash class closed on the experimental line, not in production.** The `%llguidance` GGML_ABORT now throws a request error (server answers 400 and keeps serving) on `experimental/locals-kernel-fixes-20261022`, build and test passed (server pytest 3/3); production stays frozen and protected by the orchestrator guard until the fold (UFH14-LB1.1). A new side finding: a client echoing a call's invalid-JSON `arguments` into history makes `workaround::func_args_not_string` throw, plausibly a 500 poisoning every later turn of that conversation (UFH14-LB4.1, untraced).
- **Re-tokenization is not a source of tool-call prefix divergence (UFH14-LB9/LB9.1).** Plain-text replies re-tokenize with a one-token excess (EOS) in 85/87 (97.7%) and one extra token in 2/87 (2.3%); rendering logged tool-call turns through each role's GGUF template gives 444 of 450 exact (98.7%), with Flash-Next 2 of 150 at +1 token and the two longer-than-generated rows being logging effects. So the 17.8% of follow-on turns diverging inside the previous output is not explained by tool-call arguments.

#### Source References (2026-10-22 wrap-up sweep 10)

- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-harness-improvement-loop) — HIL-LB1 scoring and decision, HIL-LB1a
- [progress/2026-10/2026-10-22-hil17-lb1-writes.md](../progress/2026-10/2026-10-22-hil17-lb1-writes.md) — LB1a labelling result
- [handoffs/active/context-and-token-economy.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — TOC-WRITER producers, TOC-SP-LB1
- [progress/2026-10/2026-10-22-a1-orch-code.md](../progress/2026-10/2026-10-22-a1-orch-code.md) — compaction-is-not-invalidation finding
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) — parse events, serving_calls, grammar, LB1/LB4.1/LB9
- [progress/2026-10/2026-10-22-workspace-f8.md](../progress/2026-10/2026-10-22-workspace-f8.md) — Locals packet D and locals-a results

### Compiled Update — 2026-10-22 (wrap-up sweep 7): structured-output and trajectory artifact

**Confidence: verified** for the trajectory-artifact writer and `tool_output` layout block (orchestrator `e9cf0949`, 44 tests passed, flag-off byte identity in three cases); **inferred** for UFH14-LB1..LB10 and TOC-WRITER-* (filed, not run).

- **Structured output is observed blind.** Repair counters are in-process only and no event records `finish_reason`; UFH14-LB2 persists finish_reason, n_tokens, max_tokens and call site per parse event, then after 14 days splits parse failures into length-truncated vs malformed. UFH14-LB4 tests five crafted strings (native tool call cut by max_tokens, non-partial parse failure) for invalid-JSON arguments and HTTP 500. UFH14-LB3 replays turn-1 `grammar_enforced` REPL outputs, since the code-line rule admits any line.
- **Per-call serving records have decayed:** `serving_calls` holds 19 records since 2026-10-05 despite a live hook (UFH14-LB6); the fix extends records with finish_reason and stream inter-token gap p99/p99.9/max/stall count, and a p99.9 gap is never reported without its sample and stall-arrival counts.
- **Trajectory artifact writer landed (default off):** one append-only JSONL per task with a `turn` event per REPL turn (prompt chars, server prompt/cached/completion tokens, null when unobserved, `n_ctx`, retrieval-vs-execution split, spill-ledger fields). TOC-SP-5 stays open because no run has emitted artifacts. Two producer gaps filed: TOC-WRITER-HOOKS-1 (`note_history_rewrite`/`note_shell_compaction` have no callers, so `prefix_cache_invalidations` is always 0) and TOC-WRITER-TOOLCALLS-1 (error-path turns pass no tool_calls, undercounting the retrieval split).
- **TOC-SP-LB1** measures consecutive identical (name, args) tool calls in the conversation stores before choosing between a result-equality repeat notice and model-voiced steering with a one-reply tool ban.

#### Source References (2026-10-22 sweep 7)

- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes)
- [handoffs/active/context-and-token-economy.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression)
- [progress/2026-10/2026-10-22-rte-toc-writers.md](../progress/2026-10/2026-10-22-rte-toc-writers.md)
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency)

### Compiled Update — 2026-09-25: control retrieval, validate live state, and preserve interrupted calls

**Confidence: verified** from the OAB-9 two-pair A/B and the run-9 refusal/stop records. The A/B is small
(`n=2`, inline-first), so it establishes the failure mode rather than a universal ranking.

- **A file-backed context tool needs an explicit retrieval budget.** The file arm cut first-step context from
  40.6k to 19.1k tokens, then the model read every withheld section and explored more source. Its wall time,
  steps, tool calls, decoded tokens and peak context were worse in both pairs. The interface should count the
  exact sections and bytes returned, enforce caps, and let orchestrator-side scouts select evidence when the
  model does not pull precisely. Moving bytes behind `read` is not itself an efficiency feature.
- **Record efficiency beside the closed call record.** `epyc.autokernel.actor_call_metrics.v1` carries steps,
  tool calls by name, compactions, prompt/decoded/cache tokens and first/max context, while `actor_call.v1`
  remains closed and self-hashed. Metrics errors are data and do not fail the call. The OAB-9 artifacts show
  why this belongs on the write path: they distinguish a smaller initial prompt from greater total work.
- **Dry-run preflight must exercise identity checks used by the live runner.** Run 9's dry run succeeded, but
  live execution refused because the store's champion of record did not equal the requested anchor. A useful
  preflight checks that exact invariant before an expensive off-hours window, along with the resolved target,
  serving generation, and evidence store identity.
- **Termination should leave a typed negative result.** TERM during a live planner call reaped the runner and
  opencode, released the CPU locks, and emitted `actor_call.v1` with rc −15. This makes an interrupted call
  distinguishable from a missing record. Calibration owns a different child process path and needs a separate
  stop/reap test.

#### Source References (2026-09-25)

- [`autokernel-orchestrator-actor-backend.md`](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) —
  OAB-7/OAB-9/OAB-12 and the actor-call metrics contract.
- [`deepseek-v41-flash-evaluation.md`](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C24,
  DS41-C25, DS41-C27, and DS41-C28.
- [`agent-loop-design.md`](../docs/guides/agent-workflows/agent-loop-design.md) — operational and tool-interface
  form of the run-9 and context-placement findings.
- [`2026-09-25-main-ak-seat.md`](../progress/2026-09/2026-09-25-main-ak-seat.md) — measurements and process
  observations.

### Compiled Update — 2026-09-24 (speech-lane wrap-up): a byte-identical tool-output cache, and a PII hook that changed a fixture's bytes

**Confidence: verified** for the cache timing and the hook trip, both measured on real artifacts. **inferred** for
the premise check.

- **Cache a deterministic tool's output on its exact argv plus its input's identity.** The research build is
  `f4a5d240`, a seat-side precursor of R4. The identity is the realpath, size, `mtime_ns`, a content hash (first
  and last 1 MiB) and the memoized tool version. Add a build-id when an input is rewritten in place at a stable
  path. A hit is then literally the bytes of a prior run.
  - Keep client-side knobs such as `limit` out of the key. They never reach the tool, so one report serves every
    limit.
  - Keep the cache beside an integrity-checked directory, never inside it.
  - Measured on the run-7 profile (25.7 MB, 114K samples): `perf report` went from 1.283 s to 0.0012 s, and the
    output was byte-identical.
- **Before building a speed fix, check it against the loss it claims to fix.** At 1.3 s per call, perf-tool time
  cannot explain the bounded seat's ~12-minute loss in C20c. The plain seat does not use these tools at all. The
  per-call metrics (see [agent-architecture](agent-architecture.md)) are the instrument that says where the time
  goes. Measure first.
- **TOC-RD-1b: the root PII pre-commit hook over-blocks `perf` sample periods in markdown table cells.**
  - The `account_number` rule (`\b[0-9]{12,19}\b`) tripped on 12–13-digit periods in 7 cells of a real DS41
    planner-prompt fixture. The author redacted them, so the committed fixture's bytes differ from the real
    prompt.
  - Inline mode's byte-for-byte fidelity was therefore shown against the copy recovered from the opencode store,
    whose sha equals the call record's, and not against the committed fixture. A fidelity claim has to name the
    copy it was checked against.
  - The candidate exemption is a digit run in a `|`-delimited cell whose header or row names a perf field, with no
    account/card/customer/iban/routing/ssn token on the line.
  - The exemption has to ship with a must-block negative control (an account number in a markdown table) in the
    same change. This surface is already flagged for being tuned on its own over-blocks (see
    [formal-verification](formal-verification.md), the PII-hook exemption surface).

#### Source References (2026-09-24 speech-lane)

- [agent-loop-design.md](../docs/guides/agent-workflows/agent-loop-design.md): *Tool-output caching*.
- [autokernel-orchestrator-actor-backend.md](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend): *Techniques learned in the opencode seat* §3 (key, placement,
  premise check).
- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression): TOC-RD-1b.

### Compiled Update — 2026-09-19: one call for the tool and its arguments — the operation × conditional-target pattern (TD-12..TD-15)

**Confidence: verified** for the filings and the dive-verified intake mechanics; nothing below is implemented or measured on this host yet (TD-12..TD-15 are open).

#### Key findings

- **The pattern: ask the operation and a speculative target head per operation in one typed call, consume only the chosen operation's head.** intake-1493 (browser-use/jev-ultrafast, MIT, dive-verified @ `1231850a`; 31/31 offline tests pass) does this per browser step — one request carries CLICK/TYPE_TEXT/SELECT/SCROLL/WAIT/DONE/BLOCKED plus one target question per operation, and "unused target heads cannot cause an action" (`model.py:94-133`). Its vendor-authored comparison (3 alternating pairs, one task; the authors' sign-test p = 0.25, not a reliability benchmark) splits the median gain roughly in half between fewer decision requests (~1.0 s of 2.36 s, from fewer stale invalidations) and less browser/wait time (~1.1 s). ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [session record](../progress/2026-09/2026-09-19-intake-jev-ultrafast.md))
- **TD-12 carries it to tool calls:** one call choosing over `ToolRegistry.list_tools(role)` plus one argument-head set per candidate tool (instructions naming the tool they assume), consuming only the chosen tool's heads, compared against the current tool-then-arguments path (TD-4, closed-set 18/18 vs free-form 6/18 — see the 2026-09-17 section below) on exact tool+argument correctness and wall time. **A required code change**: today any failed head rejects the pass (`tool_args_integration.py:197-198`); a failed head for an UNUSED tool must not. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-13 gates TD-12 on contamination between sibling heads.** The local flip-rate receipts (TD-2 6.25%/37.5%, TD-3b 87.5% agreement) cover flat catalogues only; TD-13 answers the chosen tool's heads alone vs batched with the unused tools' heads and reports the top-answer flip rate for the worker model before the heads are trusted as independent. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-14: options become describable.** `Question` options are a bare label list today (`types.py:66-68`, rendered `candidates: a | b`); an optional per-option description, rendered by both JSON and native arms, grounds tool or element tables without stuffing the shared state. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-15 is conditional and may close as not-needed:** only if TD-12 needs more candidates than the TD-9 code map's 36 symbols (`routing_replay.py:153`) or the 128 `n_probs` cap (`native.py:259`) — hierarchical codes or chunked tables. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Two landings the 2026-09-17 section below predates:** closed-set tool arguments are wired into the orchestrator tool path (`src/repl_environment/context.py` `_dispatch_tool`) behind `typed_decisions_tool_args`, default off, fail-open to the model's own arguments; and `id_only` is now the native default (TD-6). The 11.98x figure that section records is contested (9.60x at n=4, per decision 6.40x); the TD-1d.1 blocker still stands — `/v1` forwards neither `grammar` nor `json_schema`, so no typed arm deploys through `LLMPrimitives` yet. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [re-measurement](../progress/2026-09/2026-09-18-td1d-remeasure.md))
- The same pattern is the design core of the dormant interactive-browser stub — see [agent-architecture](agent-architecture.md).

#### Open questions

- Does one-call tool+argument selection beat TD-4's two-step path on the worker, or does sibling-head contamination (TD-13) eat the saving?
- Do the role's tool catalogues stay under 36 candidates, closing TD-15?

#### Source References (2026-09-19)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-12..TD-15, the tool-args wiring policy, TD-6, TD-1d.1.
- [2026-09-19-intake-jev-ultrafast.md](../progress/2026-09/2026-09-19-intake-jev-ultrafast.md) — the intake-1493 dive outcome.
- [2026-09-18-td1d-remeasure.md](../progress/2026-09/2026-09-18-td1d-remeasure.md) — the contested speed figure.
- [intake-1493] Jev Ultrafast (browser-use/jev-ultrafast) — operation × conditional-target heads; dive-verified, `research/intake_index.yaml`.

### Compiled Update — 2026-09-18: a destructive branch gated on certainty, and the daemon that never received its own fix

**Confidence: verified** — code landings with tests, and a read-only `/proc` census with pids and inodes recorded. Session record: [`progress/2026-09/2026-09-18-backlog-churn-2.md`](../progress/2026-09/2026-09-18-backlog-churn-2.md); census: `tmp/daemon-staleness-20260917/report.md`.

#### Key findings

- **NI-OC-a: the reaper's VACUUM gate moved from a bare name probe to `observer_guard.sh` three states, mapped so only certainty permits destruction** (root `49e85ab7`). `pgrep -x opencode` was two-state, and a drifted argv read a LIVE process as ABSENT — the state that *permits* rewriting the operator's live `opencode.db` under an exclusive lock. Now `present` → withhold; **`unobservable` → withhold plus an alarm breadcrumb that clears on the next sighting**; `absent` → permit, only when every channel that could speak agrees. Two read-only channels, neither a kill target: `proc_scan` matches `"opencode "` *with the trailing space* (so the reaper's own argv and `opencode.db` cannot self-match) and `db_fd` walks `/proc/*/fd` for an open descriptor on the DB — argv-independent, and the thing VACUUM cares about. A missing DB is `unavailable`, never `absent`; channel disagreement is `unobservable`. The unlucky case now defers a VACUUM by one cycle and says so, instead of guessing. `observe` subcommand for inspection; registry row adopted at contract v1; a test asserts no bare name probe survives. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md))
- **NIB2-81: a long-running daemon executes the script inode it was launched with, so a committed fix never reaches it — and the census that said OK cannot see an instance.** The same night NI-OC-a landed and "census OK (17 observers)" printed, the live reaper (pid 2873259, started 09-08) was executing a 1,802-byte lane copy under `worktrees/mains/ak-rebuild-20260828` — 461 iterations, 39 VACUUMs on the two-state code. Mechanism: bash holds `fd/255` for life; git never writes in place, so each commit moves the PATH to a new inode; no cron in the container, so daemons are hand-launched with the launcher's cwd, and an abandoned lane never advances. Three live shapes: **stale-and-diverged** (the reaper), **orphaned inode** (hub and bus supervisors show `(deleted)`, orphaned by a `git reset --hard origin/main`; identical content today, diverging silently on the next commit), **orphaned tree** (a `:8101` hub from a worktree that no longer exists — no registry row, pidfile or probe). `observer_census.py` is static by design (Rule A/B over `git ls-files`; its runtime battery uses a sandboxed stand-in, never a live pid): it certifies the FILE and has no notion of an INSTANCE. `check_lane_worktree.py` looks the other way; `/api/health` folds data freshness, not code provenance. The one loop that works is the bus supervisor's H-4 tree-divergence check, which restarted the coordinator daemon at 23:34. Recommended: startup self-attestation (own `fd/255` inode vs `HEAD:<relpath>`) + registry `runtime:{pidfile,expected_path}` + `observer_census.py --live` into the fleet alarm; generalising H-4 is the proven follow-through. Restart identity comes from the daemon's own pid record, never a name. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md))
- **`x_force_model` never forced a model; the seam is role-keyed end to end, so the field was renamed to what it is and the old name deprecated, not deleted** (HS-OD-3/7, orchestrator `2a609f5c`): `x_force_role > x_force_model > x_orchestrator_role > model`; unservable values (registry model names, typos, `Role` members with no server) are a 422 naming the field, where before they died at `server_urls.get(role, "")` with no diagnostic. Detail and the operator ruling: [agent-architecture](agent-architecture.md).
- **TD-1d's "11.98x" below is contested**: re-measured at n=4 alternated it is 9.60x (bar not cleared), and the disagreement is the single-sample JSON baseline; per decision 6.40x. See [benchmark-methodology](benchmark-methodology.md).

#### Open questions

- Which of the three NIB2-81 remedies lands first — self-attestation is one line per daemon with no kill path; the `--live` census is the only one that sees an unregistered stray?
- Should `hub_supervisor`/`bus_supervisor` be restarted at a quiet boundary now, or ride until the class fix moves them?

#### Source References (2026-09-18)

- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NI-OC-a, NI-OC-a.1, NIB2-81.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-OD-3..7.
- [2026-09-18-backlog-churn-2.md](../progress/2026-09/2026-09-18-backlog-churn-2.md) — the judgement calls.

### Compiled Update — 2026-09-17 (wrap-up sweep): the native arm gets its cue, closed-set tool arguments win exactness, and the cooperation contract drops field names

**Confidence: verified** for the local fixture numbers and the code landings; **external** for intake figures.

#### Key findings

- **TD-1d accepted: the id-only cue recovers 11.98x at parity.** Cue sweep on the worker (Qwen3.6-35B-A3B, MI210, same 24-question fixture, one run each): JSON 19.3 s / 1,354 tok; native full 7.3 s (2.66x) / 523 tok; short 3.2 s (6.0x) / 239 tok; **id_only 1.6 s (11.98x) / 112 tok** — all three native styles 15/16 agreement and 15/16 accuracy on the overlap. Adopting `id_only` as the native default after review (keeping `full`/`short` selectable) is TD-6, still open. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-4 closed-set tool arguments: 18/18 exact vs 6/18 free-form.** 18 deterministic cases across 3 tool schemas: closed-set 18/18 exact-match (0 failures) vs free-form 6/18 (12 failures — parse/schema failures, not merely wrong values), per-argument exact 66 vs 24, at 116.6 s vs 11.4 s (10.2x wall for the free-form arm). Exact tool use is the closed-set arm's to win; coordinate with `tool-use-eval-contract` TU-TD-1. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Native parity was a prompt-cueing bug, not a decoding one.** TD-1b fixed token identity (candidates resolved through the server `/tokenize` seam, exact-token grammar terminals `<[id]>`, probability rows matched by token id), but agreement was 11/16. TD-1c root-caused the 5/16 disagreement: only the first answer was grounded on the prompt; later positions were conditioned on prior answer tokens, collapsing `noul` answers to false. Replaying each question's cue as tokenized grammar terminals restored 15/16. **The fail-closed shape is the one to keep**: the original native failure surfaced as typed `native_unknown_candidate` errors, never as wrong answers. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **HS-15: the cooperation contract is a capability, not a field name.** Restated as *config-declarable arbitrary top-level body keys on the openai-completions path, on the call verb the harness actually uses*, with all three qualifiers load-bearing, and the five names it ships under listed (`extra_body`, `compat.extraBody`, `Model.samplingParams`, `chat.params` → `options`, `provider.<id>.models.<m>.options`). Two forks of one repository grew the same primitive under different names on different objects, so a name-keyed contract mis-scored candidates twice in one batch. Step 1 of the [client surface audit](../docs/reference/harness-candidates/client-surface-audit.md) now tells the auditor to grep for the capability rather than a known name. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **Scoring-infra 1c-fix (b)/(d) closed** (orchestrator `9a7181f2`): reviewer truncation replaced by `ArchitectReviewService.condense_output()` — head 60% + tail 40% with an explicit elision marker naming the elided character count (budget config `review_output_max_chars`, default 4000; `quick_mode`'s silent `[:200]` routed through the same helper). The old 500-char prefix cut fed `all_approved` → memrl reward, so it was a latent scoring bias as much as a readability defect. And dead `ChatRequest.tools`/`tool_choice` are **deprecated, deliberately not removed** — they are part of a published `/chat` schema whose model sets `extra="ignore"`, so removal would swallow them silently; `/chat` now logs when a caller sets them. ([scoring-infra-standardization](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization), [backlog churn](../progress/2026-09/2026-09-17-backlog-churn.md))
- **The trace pairing keys now have producers** (unified-trace UTM-P1a / P1a.2, orchestrator `9a7181f2`/`7887e7ae`): the review plane stamps `harness`/`task_key`/`turn_ordinal` (and rejects `subtask_id` as a key — "S1" recurs across unrelated tasks, so a fabricated key pairs unrelated runs), and replay + delegator add the second harness. Unset keys stay NULL = "never captured". Real-data reachability (separate stores, no shared ids, turn alignment) is UTM-P1a.3, compute-gated. ([unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service))
- **Dashboard data plane: measured and estimated prompt tokens are no longer indistinguishable.** The inference tap stamps `prompt_tokens_source="server_terminal"` and cards render `↑ N tok` only for that source, while the chars fallback renders as `prompt Nc` — an estimate and a measurement can no longer wear the same label. Declared (not observed) node substrate now carries `substrate_source` = `process | role-kind | manifest`; an unknown role declares nothing rather than guessing. ([dashboard-architecture-restructure](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure))
- **Handoff-index authoring gained its staleness reporter.** `scripts/handoffs/stale_next_action.py` flags a row only when **every** task id its `Next action` names resolves to a ticked box — the well-formed≠still-needed gap `index_state.py --check` cannot see. Measured on introduction (2026-09-17): 7 stale rows, one naming a task ticked five weeks earlier. It is a reporter, not a gate. ([handoff-index-authoring guide](../docs/guides/agent-workflows/handoff-index-authoring.md))
- **FW-2 placement is decided and VB-FW-1 files the write-side hook at design time.** The workflow document schema, executor and `/dashboard/api/workflows/*` contract live in `epyc-orchestrator`; the authoring page, registry row, probe and freshness envelope live on the hub `:8100`; nothing in the shell. The first GUI-authored run emits one ClaimTuple carrying the document hash, executed node types, each fuzzy node's model pin and catalogue, and per-gate outcomes. ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md), [vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md))
- **NIB2-78/79 closed zero-inference** (orchestrator `61793b38`, `0c03e658`): the graph layer's missing-`kuzu` path is one WARNING line (operator ruled kuzu stays uninstalled), every graph class `close()` now releases its Kuzu file lock, and the four dead `archive_*` tool-registry entries were removed with a test that gates every registry handler. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md))

#### Open questions

- Does the id-only lead reproduce on a second run and a different model, or is it a single-run artifact?
- Do the closed-set tool arguments hold under the fleet's template diversity (the TU-HR-1 native-convention audit is the standing constraint)?
- Should `/v1` reject unknown `x_*` keys once the typed set is stable?

#### Source References (2026-09-17 wrap-up sweep)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1b/1c/1d, TD-4, TD-5, TD-6.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) and [client-surface-audit.md](../docs/reference/harness-candidates/client-surface-audit.md) — HS-15 capability contract and the call-verb check.
- [scoring-infra-standardization.md](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization) — 1c-fix (b)/(d) and the reviewer-truncation bias.
- [unified-trace-memory-service.md](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — UTM-P1a/P1a.2 pairing-key producers.
- [dashboard-architecture-restructure.md](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure) — prompt-token provenance and declared substrate.
- [handoff-index-authoring.md](../docs/guides/agent-workflows/handoff-index-authoring.md) — the stale-next-action reporter.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md), [vidya-belief-substrate-program.md](../handoffs/active/vidya-belief-substrate-program.md) — FW-2 placement and VB-FW-1.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-78/79.

### Compiled Update — 2026-09-17 (typed-decision round 2): token identity fixes the native failure, but speed is not semantic parity

**Confidence: verified** for the recorded local MI210 fixture and focused tests. The 18.9x timing is for the tested 24-question fixture on Qwen3.6-35B-A3B, not a general tool-use speedup.

- TD-1b now asks the server `/tokenize` for candidate IDs, builds exact-token grammar terminals and matches probability rows by token ID. The previous 23/24 `native_unknown_candidate` failures fell to zero; 8/24 candidates are explicitly unsupported because they tokenize to multiple tokens and fall back to JSON. On the 16 native-resolved questions, timing was 1.03 s versus 19.4 s for JSON, but native/JSON agreement was only 11/16 and native accuracy 68.8% versus JSON's 91.7% on the overlap. The native arm therefore remains non-authoritative; TD-1c owns semantic parity before a speed claim can guide routing.
- TD-5 is a bounded, default-off shadow at the routing review gate, not an enforcement route. A live smoke produced one record with incumbent, typed decisions, confidences and prompt/state hashes. The next evidence is a labeled window to assess agreement and calibration; the smoke alone cannot license a gate.
- The longer fan-out run measured 3.22x wall/serial improvement for three 40k-character states on the same worker, but its catalogue was content-neutral, so agreement is uninterpretable. TD-3b asks for the real 24-question catalogue. Closed-set tool arguments still await their free-form-path live pilot (TD-4).

Sources: [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) and [intake implementation record](../progress/2026-09/2026-09-17-intake-jev-sageattn.md). The earlier compiled section below is the historical first-run state; its TD-1b question is superseded by this update.

### Compiled Update — 2026-09-17 (doc audit): FastMCP 3 refuses an undeclared argument, the `/v1` structured-output record gets a standing home, and the typed-decision runner's native arm fails closed

**Confidence: verified** for source facts at the cited commits and the executed tests; **verified** for the MI210 runner results (first measurement, one fixture).

#### Key findings

- **FastMCP 3 refuses, it does not drop — and the 2026-09-16 P0.3 finding is reversed.** The orchestrator pins `fastmcp>=3,<4`; a stamped call carrying an undeclared `session_id` is rejected, proven by `tests/unit/test_mcp_undeclared_args_refused.py`. The earlier shard had read `mcp` 1.27.0's `ArgModelBase` (no `extra="forbid"`) and concluded "silently drops". The tool-side requirement is the same under either behaviour — every session-aware tool declares `session_id: str = ""` and forwards it (`ChatRequest.session_id` already exists) — and every `@mcp.tool()` in `src/mcp_server.py` now does (orch `54b6439d`). If the P2 memory tools ship as a separate MCP server, that server needs the same declares-and-refuses tests (`HS-4 P2 carry`). Rule: a dependency's behaviour is read from the pinned version, never from whichever copy is on the path ([sub-hs4-p03 correction](../progress/2026-09/2026-09-16-sub-hs4-p03.md), [harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration)).
- **The structured-output capability record is now a standing reference, four layers read together** ([`v1-structured-output-capability.md`](../docs/reference/v1-structured-output-capability.md)). Kernel (frozen v9 `0db32c06e`): `response_format` `json_object[+schema]` / `json_schema` → grammar; any other non-`text` type → `invalid_argument`. Orchestrator internal: `LLMPrimitives.llm_call(json_schema=…)` threads `json_schema`/`grammar` into the backend body — grammar-constrained; live consumers are native `/chat` direct mode and consultations. Native `/chat` REPL mode: **not** constrained — schema in the prompt, `FINAL()` parse-and-retry, and only when `final_schema_validation` (default off) is on. `/v1` seam (`:8000`): any `response_format` other than `text` → **422 naming the field, by decision** (HS-OD-1); `max_completion_tokens` honoured as alias. Quoted alone, either half misleads: a harness using OpenAI JSON mode gets a 422 today although the kernel could serve it; wiring is a small direct-path mapping, but REPL-mode consumers stay parse-and-retry. **Kernel-doc defect, no action on the frozen tree:** `README.md:1239` puts `schema` at the top level while the code reads `response_format.json_schema.schema` (`server-common.cpp:947-949`), so the README's form yields an empty schema and *silently unconstrained* JSON — the silent-no-op class applies to servers, not only clients.
- **Two Harness Cards have a consumer outside the handoff that wrote them**, which is why they moved to [`harness-card.md`](../docs/reference/harness-candidates/harness-card.md): `agents/shared/HARNESS_RUN_POLICY.md` requires a run report to name "the applicable Harness Card". The editable-vs-code-owned card answers *what can be changed without code*; the conformant ETCSOVG card answers *what configuration produced a score* and is conformant *because* it names its 13 undisclosed/unfixed fields (no REPL/scorer isolation, no eval-wide network-off, auto-approve, …). Re-publishing rule: a model or freeze change refreshes the conformant card before a result is called re-targetable.
- **Three `/v1` seam residuals recorded, none fixed here.** `src/api/models/openai.py` describes `x_max_escalation` as capping escalation while `/v1` only records it (one-line description fix filed as `HS-4 P4-pre`; enforcement is P4). Unknown `x_*` keys outside the typed set are still silently ignored (`extra="ignore"`). `/v1` B2 compression still fails open to the unfolded history.
- **The typed-decision runner: the JSON arm works, the native arm fails closed for a reason that is a tooling fact.** `src/typed_decisions/` (epyc-orchestrator, flag `typed_decisions` default off, no route wired, 87 tests) ran the 24-question fixture 24/24 clean in 36.7 s on the 27B via `response_format json_schema` with corrective retry. The TD-1a native candidate-scoring arm (enum-constrained single-token readout with `n_probs`) resolved 1/24 and raised 23 typed `native_unknown_candidate` failures: the emitted tokens were `'fal'`/`'set'`, because the candidate strings had been presumed single-token without tokenizer access. Fix (TD-1b): obtain each candidate's token id(s) from the server's `/tokenize` before building the grammar, and make multi-token candidates fall back to JSON mode *explicitly*. The failure surfaced as a typed error rather than a wrong answer — the fail-closed shape is the one to keep. TD-4's closed-set tool-argument mapping (`src/typed_decisions/tool_args.py`, 19 tests) landed; its live pilot against the free-form path is the remaining step. Measurement receipts ride through `scripts/vidya/adapters/typed_decisions_measurement.py` (CLI ingest; a bench report is refused as a non-measurement; the producer's `metric_direction` gap was fixed on the write side) ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [intake session](../progress/2026-09/2026-09-17-intake-jev-sageattn.md)).
- **Installed-tool pins live in two places, and only one survives a rebuild.** `opencode-ai@1.18.31` was installed under `/usr/local/share/npm-global` to match the audited pin `350c726a`, but `.devcontainer/Dockerfile` installs no OpenCode, so a container rebuild silently reverts to whatever the host has (`1.18.18`). The P0.4 runner's `plan` preflight checks the pinned version, so the drift is caught at run time; the Dockerfile pin is the standing fix ([harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration)). The same shape holds for the orchestrator MCP server: root `.mcp.json` now launches it on the project venv, and that path resolves only inside the container.
- **FW-2 is no longer a build-posture question.** The fuzzy-workflow GUI's data contract (workflow document schema, executor, `/dashboard/api/workflows/*`) lives in `epyc-orchestrator`; the authoring page, registry row, `health_path` probe and freshness envelope live on the hub `:8100`; nothing lives in the shell — HS-4 §2 plus the dashboard plane rule answer it. GUI-authored workflows on `/v1` wait for the P0.4 freeze (HS-5b) ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md)).

#### Open questions

- TD-1b: after tokenizer-aware candidates, does the native arm reproduce the JSON arm's argmax (≥20/24) and show a speedup on the same server?
- Should `/v1` move from `extra="ignore"` to rejecting unknown `x_*` keys once the typed set is stable, and what does that do to the eval tower's golden-pinned REPL bridge?

#### Source References (2026-09-17 doc audit)

- [v1-structured-output-capability.md](../docs/reference/v1-structured-output-capability.md) — the four-layer record and the kernel-README defect.
- [harness-card.md](../docs/reference/harness-candidates/harness-card.md) — both cards and the re-publishing rule.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — P0-MCP-b, P2 carry, P4-pre, the Dockerfile pin follow-up.
- [2026-09-16-sub-hs4-p03.md](../progress/2026-09/2026-09-16-sub-hs4-p03.md) — the appended FastMCP correction.
- [2026-09-17-harness-doc-audit.md](../progress/2026-09/2026-09-17-harness-doc-audit.md) — the residuals list.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane), [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the runner, the native-arm failure, TD-1b.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md) — FW-2 placement.

### Compiled Update — 2026-09-17 (research-intake delta: the typed-decision call path and closed-set tool arguments)

**Confidence: verified** for the filings; **external** for the intake figures. Nothing here is implemented beyond the stubs; TD-1…TD-5 are open.

Two implementation surfaces arrive from the intake batch, both aimed at the orchestrator's schema/tool-call layer: a local one-pass typed-decision call path over frozen v9, and closed-set tool arguments.

#### Key findings

- **TD-1 — implement the local typed-decision call path over frozen v9.** Per-request JSON-Schema generation from declared questions (`choice`/`score`/`noul`), one chat completion with `response_format json_schema`, client-side decode + validation with corrective retry, expected-value scoring, fixed local confidence formulas, and a per-call diagnostics record. Acceptance: an ≥20-question fixture returns schema-valid typed answers with per-question probabilities and the retry path is exercised. Open question: whether v9's `json_schema`→GBNF converter accepts the nested probability-map schemas the adapter generates. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-1a — the actual speed lever is the native candidate-scoring fast path**: enum-constrained single-token readout with `n_probs`/`completion_probabilities` over a shared prompt prefix with prompt-cache reuse. It is benchmarked against TD-1 on wall time, output tokens, argmax agreement, and cache-reuse drift.
- **TD-4 / TU-TD-1 — closed-set tool-argument selection.** Map tool arguments to closed sets (Literal→Choice, list[Literal]→multi-choice, bool→Noul) with per-argument confidence; score exact-match argument correctness against the current free-form tool-call path. ([tool-use-eval-contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract))
- **FW-2 — the fuzzy/deterministic authoring GUI's build posture is an operator decision against HS-4.** HS-4 settled on a thin OpenCode shell with Hermes features inside the orchestrator; FW-2 asks whether the GUI is an orchestrator page, a harness plugin, or deferred. FW-3 is a ≤1-day prior-art survey (Dify/LangFlow-class flow UIs; the PAW playground). ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md))
- **PAW-2 — self-hosted compile spike tooling.** Prove one end-to-end compile producing a modern GGUF-ZIP `.paw` using the unofficial MIT compile server with pinned weights, then one local call; measure compile wall time, peak RAM and disk; document the Compact GPT-2 canonicalization caveat and CPU-only workability before MI210. ([paw-compiled-specialists](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists))
- **The audit discipline is part of the tooling.** The independent audit of the reference implementation found the shipped shuffled-context control defective (informed-vs-blind lift ~25 points after correction, intake-1490); expect the same class of control defect in a first local implementation.

#### Open questions

- Does the frozen v9 server accept the generated schemas, and how much of the JSON-schema generation path can TD-1a's enum readout avoid?
- Does the closed-set arm beat free-form tool arguments on exact-match correctness at our fleet's template diversity (the TU-HR-1 native-convention audit is the standing constraint)?

#### Source References (2026-09-17 research-intake delta)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1/TD-1a fast path, TD-4 pilot, the converter question.
- [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) — TU-TD-1.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md) — FW-2 build posture, FW-3 prior art.
- [paw-compiled-specialists.md](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists) — PAW-2 compile spike and its measurements.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — session record.

### Compiled Update — 2026-09-17 (evening): the dead registry entries never existed, and a lock that `close()` never released

**Confidence: verified**: `git log -S`, negative-control test runs and venv-isolated tests. No production venv
was modified.

#### Key findings

- **NIB2-79: the four `archive_*` registry entries were dead from the day they were added (orchestrator
  `0c03e658`).**
  - **Evidence.** `git log -S` shows them added in `882d97d4` (2026-01-26), already pointing at
    `src.services.archive_extractor.archive_*`. No commit ever defined those functions. They were the only 4
    of 45 python handlers that did not resolve.
  - **Why they were removed rather than repointed.** The real tools are REPL builtins. They keep
    opened-archive state per session and apply `_validate_file_path`, and a stateless module-level handler
    would lose both.
  - **Test.** `tests/unit/test_tool_registry_handlers_resolve.py` requires every handler to import and be
    callable, and fails 6 tests against the old YAML.
  - [sub-nib2-7879](../progress/2026-09/2026-09-17-sub-nib2-7879.md)
- **NIB2-78a: startup noise became one line, and a real resource bug surfaced (orchestrator `61793b38`).**
  - `graph_backend.py` gains a `find_spec` probe, a lock-contention classifier and `close_kuzu_handles`.
  - Every graph class's `close()` had been a no-op, so the Kuzu file lock was never released in-process,
    including after canvas export.
  - Tests: 117 passed in a throwaway venv with kuzu 0.11.3, which read prod site-packages through a
    `.pth` file and never wrote to them. 148 passed and 7 skipped in the prod venv without kuzu.
  - [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md)
- **The HS-4 MCP launcher is fixed on both sides.** The operator applied the root `.mcp.json` edit, which
  points the `orchestrator` server at the project venv (root `ed1dfd57`). The venv interpreter resolves only
  inside the container. [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)

#### Source References (2026-09-17 evening)

- [sub-nib2-7879](../progress/2026-09/2026-09-17-sub-nib2-7879.md): NIB2-79 evidence, NIB2-78a changes and tests.
- [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md): NIB2-78a/79 ticks.
- [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration): P0-MCP-a.
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md): the evening landing table.

### Compiled Update — 2026-09-17 (afternoon): the watchdog's watchdog runs a pinned copy, and the hub lifecycle is written down once

**Confidence: verified**: installer code and tests, the cron log, and the API startup log.

#### Key findings

- **OP-9 option B: the host cron runs an immutable, pinned supervisor.** It never runs the mutable shared
  clone, and never the view, which is force-checked-out every 180 s. `install_supervision_cron_20260916.sh --all`
  works in three steps:
  - it `git archive`s the supervisor closure (`hub_supervisor.sh`, `hub_launch_spec.py`,
    `refresh_hub_view.sh`) into `/mnt/raid0/llm/ops/hub-supervisor/<sha>/`;
  - it checks each file byte for byte and makes the copy read-only;
  - it writes a `*/2` cron line that runs `once` (`cadf0cb5`; test 40/40).

  Single instance needed no change, because `once` and the daemon share one flock. After the operator
  installed it, the cron log shows "another supervisor already holds" while the daemon is alive.
  [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph)
- **One lifecycle story, four layers.** The layers are: the launch spec (manifest `handoff_dashboard`), the
  managed service (`orchestrator_stack.py`), the watchdog daemon, and the pinned cron. The story now lives in
  [`dashboard/README.md`](../dashboard/README.md) → *Lifecycle and supervision*, which closes the RTG-47
  supervision task. [dashboard-architecture-restructure](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure)
- **Registry entries that resolve nowhere fail at every start, quietly.** Four `archive_*` entries in
  `tool_registry.yaml` name functions that `src.services.archive_extractor` does not define; the working
  versions are the REPL mixin methods. Separately, `kuzu` is absent from the venv, so `GraphEnhancedRetriever`
  falls back on every start (474 log hits). Both are filed as NIB2-79 and NIB2-78.
  [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md)

#### Source References (2026-09-17 afternoon)

- [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph): OP-9 ruling and install verification.
- [dashboard-architecture-restructure](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure): the supervision task closure.
- [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md): NIB2-78/79.
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md): Afternoon section.

### Compiled Update — 2026-09-17: well-formed is not true — the closure audit, the readiness graph, and a hub that serves a read-only main view

**Confidence: verified.** These are code, test and git facts from the 2026-09-16 lanes. Everything here was merged to root `main`: RTG-46 via `e0a600a5`, the closure-audit tool with the sub-closure-fix work, and the supervisor rework via `86be4a5e`. The hub view deploy sequence is recorded, not independently re-observed here.

The 2026-09-16 governance-tooling work shares one theme. `index_state.py --check` proves an index is **well-formed**, but it cannot tell whether a ticked box is **true**, whether a node is actually workable, or whether the hub renders the repo that was pushed. Each of those questions now has its own instrument. The closure audit checks ticked boxes against `origin/main`. The graph builder's `readiness` field is now rendered on the hub. And the :8100 hub is served from a marked, read-only clone of origin/main instead of a lane worktree.

#### Key findings

- **Closure audit: a checker for whether ticks are true (`scripts/handoffs/closure_audit.py`).** For every `- [x]` in `handoffs/active/`, it extracts backticked identifiers, paths and 7–40-hex SHAs. It resolves them against `origin/main` of root, orchestrator and research using git plumbing only; `--fetch` touches remote-tracking refs only. Unresolved references go through six fallbacks: branch tips, `log --all -S`, kernel trees, local clones, a same-subject commit, and a fuzzy definition match. Each is then classed `a` (off-main), `b` (on no ref), `c` (renamed), `d` (external) or `e` (evidence path). A raw `b` is only a candidate: most `b` SHAs are upstream pins, digests or garbage-collected cherry-picks, so every box must be read. The first audit checked 3,359 ticked boxes. It found five that asserted code on no ref (RC-9, E1a, UTM-M7, UTM-M8 and a SQLite exporter), **all ticked by one commit, `4762625d`**. Manual triage of the 265 unresolved references (210 boxes) sorted them into 3 true on-no-ref items (1 in the main table, 2 from the cohort sweep) plus the already-remediated UTM-M7/M8, 28 off-main, 15 renamed, 3 external, 25 same-subject-on-main and 193 false positives — a phantom rate of about **0.15%** (5 of 3,359), one cohort rather than a diffuse habit. The belief kernel's `cite-check` read 1,468 citations across 122 active handoffs the same day and exited 0 (no refuted, conflicted or dangling), so no intake or belief entry rests on a refuted box. [sub-closure-audit](../progress/2026-09/2026-09-16-sub-closure-audit.md), [handoff-closure-audit guide](../docs/guides/agent-workflows/handoff-closure-audit.md), [sub-closure-fix](../progress/2026-09/2026-09-16-sub-closure-fix.md)
- **Performance: one tokenizing pass instead of thousands of grep patterns.** The first strict run timed out. `git grep -w -F -f` with about 2,200 patterns ran for over 20 minutes on the root tree alone. Word search is now a single tokenizing pass over `cat-file --batch`, and branch tips are scanned only over the files changed since their merge-base. The full `--strict-idents` sweep then took 63 minutes and exited 0: 3,374 checked boxes, 270 flagged. It found **one new phantom**, `token_observed_turns` (tool-output-compression "Instrument TOTAL tokens", ticked by `08e9d60d`), which was reopened. The other 96 new class-b identifiers were triaged as false positives: file-stem test names (the tool now resolves these), memory-file names, about 40 external symbols, design prose and run ids. The triage file (`closure_audit_triage.json`) holds 407 override keys, all without line numbers because line numbers drift and ref text does not. Unmatched rows are marked `UNTRIAGED`, which becomes the next audit's work queue. [sub-closure-fix](../progress/2026-09/2026-09-16-sub-closure-fix.md), [handoff-closure-audit guide](../docs/guides/agent-workflows/handoff-closure-audit.md)
- **What to do with a confirmed phantom depends on why it is phantom.** A box whose code never existed is unticked, keeps its text, and gets a dated reopen note ("exists on no ref" plus the checked ref). Code that was built and later deleted is **not** a reopen: DAR-6.3/6.4 stay ticked and are labelled SUPERSEDED/REMOVED, citing `771348c8`, and the dependent DAR-6.5 gets a note. Boxes owned by a live session get only a factual note. Local-only commits are preservation risks for their owner, for example Hermes `532a49f1`, which exists only on a local `main` whose sole remote is upstream. [sub-closure-fix](../progress/2026-09/2026-09-16-sub-closure-fix.md), [handoff-closure-audit guide](../docs/guides/agent-workflows/handoff-closure-audit.md)
- **Backlog graph: readiness is rendered, still derived only in the producer (RTG-46, `ec7dfaf7`).** The `index_graph.v2` derivation had landed earlier (`457abd40`), but `dashboard/static/handoffs.html` never read it; its `n.blocked` was the blocked-*checkbox* count. The page now shows blocked nodes with a hatch, `no_open` nodes faded and ready nodes solid. The legend uses the producer's `readiness_counts`, and the tooltip names `blocked_by`. The page computes nothing, and a v1 sidecar renders no hatch and says so. There are 5 tests, including `loadGraph` executed under node with a v1 mutation pair; the test was verified to fail when the hatch is removed. Live sidecar at tick time: 29 blocked / 135 ready / 9 no_open. [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph), [sub-rtg46](../progress/2026-09/2026-09-16-sub-rtg46.md)
- **Graph layout: the lattice look is gone in the numbers; the human check is still open (`4cd106c2`).** A pure `packBands()` now places nodes with a staggered seed, a deterministic FNV-1a per-id jitter of 0.3 cell, and a push-only relax. On the live 173-node graph, row-aligned nodes fell from 98% to 6% and column-aligned from 89% to 0%, with 0 overlaps; SVG height grew from 603 to 669 px. The parent box stays open because "does it still read as a lattice" needs a human look at :8100. [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph), [sub-rtg46](../progress/2026-09/2026-09-16-sub-rtg46.md)
- **Re-point history is now recoverable (`a0700b2a`).** A check found that `build_handoff_timeline.py` tracked only checkbox lines, never index rows, so the reason a `Next action` was abandoned was lost. It now emits `next_action_repoints` (from, to, reason, reason_source) into `data/handoff_timeline.json`. The reason comes from a `Repoint-Reason: <ID>: <why>` commit line, or falls back to the commit subject. Over real history it recovered **370 re-points, all sourced from commit subjects** (no commit carried the new line yet). The sidecar grew from 52 KB to 243 KB. [handoff-index-authoring guide](../docs/guides/agent-workflows/handoff-index-authoring.md), [sub-rtg46](../progress/2026-09/2026-09-16-sub-rtg46.md)
- **Promote or inline: a rule measured on our own backlog.** Over 1,635 open top-level boxes in 173 active handoffs, box length in lines was p50 3, p90 11, p99 32, max 160. The rule: ≤ 11 lines inline; 12–31 is the ambiguous band (136 boxes), decided by named signals; ≥ 32 promote (18 boxes in 11 handoffs). Under uncertainty the tie-break is **promote**, the reverse of intake-1309#record's rule. The reason is visibility: an inlined item has no graph node, so a wrong inline fails silently. A separate failure-isolation criterion promotes an item at any size if it can block on something its parent does not. The guide rejects intake-1309#record's 10/40 constants as unmeasured. Reproduce with `scripts/handoffs/row_size_distribution.py`. [handoff-index-authoring guide](../docs/guides/agent-workflows/handoff-index-authoring.md), [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph)
- **The 2026-08-24 wrong-checkout class recurred, and was fixed structurally.** A replacement supervisor (pid 996612) ran with `EPYC_ROOT` set to lane `autokernel-unified-20260908`. Its deploy-sync wrote origin/main dashboard files into that lane's working tree on 09-10, 09-11, 09-14 and 09-15. Serving the lane was *intended* by orchestrator `f5476148`. The actual defects were that the supervisor hard-coded `cwd=EPYC_ROOT` instead of reading the manifest, and that deploy-sync wrote into a lane. Rework `034dccbe` + `31d95ad8` (merged as `86be4a5e`, marker `HUB_SUPERVISOR_MANIFEST_LAUNCH_V1`) makes four changes: the supervisor launches from the manifest; a failed restart no longer aborts the loop under `set -e`; a kill requires two failed `/health` probes; and `once` runs the same sequence as `loop`. **This supersedes the 2026-08-24 fix recorded below** ("relaunch the supervisor from the canonical repo"): the hub source is now whatever the manifest names. [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph), [progress 2026-09-16](../progress/2026-09/2026-09-16.md)
- **The hub now serves a read-only origin/main view.** The lane was 141 commits behind origin/main, so pushed progress never appeared on :8100. `/mnt/raid0/llm/views/epyc-root-main` is a standalone `--reference` clone, never a linked worktree, detached at origin/main and carrying the marker `.epyc-view-readonly`. `refresh_hub_view.sh` refuses (exit 3) any tree that is unmarked, not a git top-level, or a linked worktree. It then fetches, runs `update-index --refresh`, and runs `checkout --detach --force`. Refreshing the stat info first means only a real content change moves `dashboard/*.py` mtimes, so the stale-source check restarts the hub on a code change and never on a handoff-only refresh. The supervisor runs its **own** sibling copy of the refresher every 180 s, because the refresher overwrites the view's files while bash may still be reading a running script. Tests: `test_hub_view_refresh.sh` 42/42, `test_hub_manifest_launch.sh` 38/38. [sub-hubview](../progress/2026-09/2026-09-16-sub-hubview.md), [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph)
- **Supervision must run inside the container; the 2026-08-24 cron line would not have.** Everything runs in the devcontainer `epyc-root`, which has private `/tmp` and no cron. The 2026-08-24 host crontab line would have taken a host `/tmp` lock the container daemon cannot see, and started a hub under a host uid that container sessions cannot signal. The joint OP-9 + FW-3 package therefore uses `docker exec … epyc-root`. It also records that `fleet_watch.sh` had been **dead for about 29 days**: its last log write was 2026-08-18T12:54:29Z, with no "stopping" line, matching the container restart. `--once` cannot serve as the restart primitive because it raises nothing; the bare launch can, because its `flock` sits in the bind-mounted `logs/`. The operator approved this on 2026-09-16 via `install_supervision_cron_20260916.sh`: `--fleet-watch-only` can be installed now, and `--all` only after the canonical relaunch. Pass 2 relaunched the supervisor canonically (pid 820799, launching the hub from the manifest). [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md), [handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph), [progress 2026-09-16](../progress/2026-09/2026-09-16.md)
- **A hub manifest change that named a stopped store was reverted (`e7bfc62b` → `0329ab10`).** Its premise was wrong: v12 had been stopped, and aku12a is the live store. [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)
- **Fan-out measurement: citation form fixed; no new data.** FM-6's reconnection rule now cites intake-1299#05. The measured figures are unchanged: orphan rate 35.0%, and measured width 928 against a declared 1,187 (−21.8%). [fleet-fanout-measurement](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement)

#### Open questions

- **Hub readiness deploy: RESOLVED 2026-09-16.** The handoff box that still said "hub deploy pending" is superseded: `:8100` now serves the read-only origin/main view `/mnt/raid0/llm/views/epyc-root-main` (root `87152356`, merged `d66e125c`; orchestrator `3e967e27`) and renders the hatch from it. The human "does it still read as a lattice" verdict remains open. ([handoff-index-and-backlog-graph](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph))
- Nothing yet writes `Repoint-Reason:` lines (0 of 370). Is the fallback to commit subjects good enough, or should a commit hook require the line when an index row changes?
- Should `next_action_repoints` feed "rejected path" beliefs in the belief kernel? sub-rtg46 flagged it as a verified-history record, not a measurement, so no adapter row was filed.
- Is the `--all` cron line installed yet? The supervisor was relaunched canonically, which was the stated precondition.

#### Sources

- [docs/guides/agent-workflows/handoff-closure-audit.md](../docs/guides/agent-workflows/handoff-closure-audit.md): the tool's reference extraction, fallback order, class table, triage-key rules and phantom-handling policy.
- [docs/guides/agent-workflows/handoff-index-authoring.md](../docs/guides/agent-workflows/handoff-index-authoring.md): the `Repoint-Reason:` convention and the measured promote-or-inline rule.
- [handoffs/active/coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph): RTG-46 ticks, the layout sub-box, the joint OP-9 + FW-3 package, and dashboard fix A.
- [handoffs/active/coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md): FW-3, `fleet_watch.sh` dead for about 29 days, and why `--once` cannot restart it.
- [handoffs/active/coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement): FM-6 citation form, with figures unchanged.
- [progress/2026-09/2026-09-16-sub-closure-fix.md](../progress/2026-09/2026-09-16-sub-closure-fix.md): reopened phantoms, the tool rewrite and the strict-sweep triage.
- [progress/2026-09/2026-09-16-sub-closure-audit.md](../progress/2026-09/2026-09-16-sub-closure-audit.md): the audit's scope, class table, triage counts and the cite-check result.
- [progress/2026-09/2026-09-16-sub-rtg46.md](../progress/2026-09/2026-09-16-sub-rtg46.md): readiness rendering, re-point capture, the row-size distribution and layout metrics.
- [progress/2026-09/2026-09-16-sub-hubview.md](../progress/2026-09/2026-09-16-sub-hubview.md): the read-only view, the refresher's refusals, restart semantics and tests.
- [progress/2026-09/2026-09-16-sub-integrate.md](../progress/2026-09/2026-09-16-sub-integrate.md): merge SHAs (`e0a600a5`, `86be4a5e`) and test totals for the merged tooling.
- [progress/2026-09/2026-09-16.md](../progress/2026-09/2026-09-16.md): the OP-9 + FW-3 approval, the canonical supervisor relaunch and hub restart, and the supervisor-rework caveat.

### Compiled Update — 2026-09-14: the runtime told the model to do things the runtime itself would not accept

**Confidence: verified.** The code facts are file:line records from a dive against `epyc-orchestrator@5a9442d3`.
The fixes are nine commits merged to orchestrator main `35b05fde` (pushed to origin
2026-09-14), and the merged tree passed 1,856 tests with 52 skipped. External failure rates are OBSERVATION-grade
and only motivate local measurement.

A research-intake audit of external harness-search write-ups turned up one defect **family** in our own REPL
and tool layer. One component emits an instruction, pointer or argument. A second component of the same
runtime rejects it, ignores it, or runs without it, and nothing errors. Each instance looked correct from
either end alone:

| Path | Emitter said | Receiver did | Fix |
|---|---|---|---|
| Finish instruction (MF-FIN-1) | loop-guard HALT and interleaved-edit rider: finish with `FINAL('done')` | status-message guard rejects `"done"`, burning nudges toward `MAX_CONSECUTIVE_NUDGES` | `0b261dde`: a turn-local sanction flag, set only where that rider/HALT was injected; every other status phrase and normal mode still rejected |
| Tool-call arguments (TU-TC-1) | model emits malformed JSON `arguments` | parser substitutes `{}` and **runs the tool with no arguments**; tagged payloads failing `json.loads` silently skipped | `b32f683c`: deterministic repair only when `json.loads` fails, else a visible `[ERROR: tool call … NOT executed]` result plus repair counters |
| Spill footer (TOC-SP-1) | `peek("{path}")`, `grep("{path}", pattern)` | signatures are `_peek(n, file_path)`, `_grep(pattern, file_path)`; the file was never read | `1e2a6315`: keyword arguments, same fix in `suggestions.py`; the test **executes** the emitted calls on a real spill |
| Output classifier (CF-RX-1) | REPL wraps output in `<<<END_TOOL_OUTPUT>>>` | regex looked for `<<<\/TOOL_OUTPUT>>>`; a `">>>"` fallback hid the miss | `090c63d9`: regex built from the `types.py` delimiter constants |
| Report handle (DCP-13) | synthesis prompt advertises `fetch_report` | the architect decision loop breaks on turn 0 in every branch, so the tool is unreachable; D\|Approved and timeout returns could hand the user handle+summary text | `2bffb45b` removes the advertisement; `57ceb7d5` returns full reports on user-facing returns; `a2af42ad` skips `worker_summarize` on rescued reports |
| MCP bash compressor (TOC-RD-1) | compressor returns output to the client | no redaction ran | `118b65e5`: redact before and after compression; PEM rule also covers truncated keys |

A related coverage gap was closed alongside (DCP-10a, `982ca87c`): the task-root discovery whitelist had no
`.c/.cc/.cpp/.h/.hpp/.go/.rs/.java`.

**The lesson is about tests.** A test that checks the emitter's string, or the guard's rejection, in
isolation cannot see a mismatch between them. The regression tests that close this family run the emitted
artifact through the real receiver. This is the same trap as the HS-1g "silent no-op" check for harness
levers: establish which code path actually consumes a field before trusting the field.

**Residuals, filed rather than claimed:**

- TU-TC-1a: a refusal's raw echo could contain `FINAL(` / `file_write_safe` text and count as loop-guard
  progress.
- DCP-13a: handle text still says "Use fetch_report(…)".
- DCP-13b: delegation-cache hits on non-rescued runs still return the short form.
- TOC-RD-1a: the root PII pre-commit hook misses `OPENSSH`/`ED25519` headers and blocks any edit to the
  credential-fixture test file. Widening the pattern and adding a reviewed fixture allow-list together is
  an operator decision.

**Repair is hygiene, not a solve-rate lever, and the next rows measure before they build:**

- **Tool-call repair.** Never running a tool with `{}` is a correctness property whatever it does to scores.
  But externally, stock OpenCode on GPT-OSS-20B at low reasoning logged 0 malformed-call rejections in
  1,798 tool calls. On a model with ~98% first-try-valid calls, four repair commits produced 0 net solves.
  Rank any further repair work by our own telemetry.
- **MF-VBS-1, verify-before-stop.** Measure how often FINAL follows `file_write_safe` with no later
  execution, including the "delegates execution to the user" variant. The external prior: 110 of 248
  voluntary stops (44%) came right after an unexecuted edit.
- **MF-NDG-1, announced action.** The empty/comment-only nudge says "Call FINAL now", which steers a
  prose-announced action toward stopping. Measure how often empty-code turns announce an action before
  rewording the nudge to "execute it".
- **MF-RR-1, reasoning runaway.** When a turn hits the token cap without code, retry with thinking off and
  a single-concise-action prompt. Externally this was the largest single promoted step (+5 of 38 tasks) in
  a determinism-gated search. That was a single run with train/eval overlap, so measure the local
  cutoff-without-code rate first.

#### The `ToolRegistry` invocation log is a diagnostic ring, not per-request state (2026-09-14, noninf sweep)

**Confidence: verified** — code read at `epyc-orchestrator` `origin/main` `35b05fde`, fixed in `d65a4e93`.
A sibling of the family above: the registry exposed one thing and four consumers read it as another.

The registry contract, stated here so a future caller does not repeat the mistake.
`ToolRegistry._invocation_log` is **process-global** — one registry per API process — and it is now a bounded
`deque(maxlen=1000)`, override `ORCHESTRATOR_TOOL_INVOCATION_LOG_MAX` (`<= 0` disables the ring entirely).
`get_invocation_log()` returns a snapshot for **tests and process-level diagnostics only**; an `ast` guard test
forbids any request-scoped module from *calling* it, and run against `origin/main` it fires on all four pre-fix
call sites. `clear_invocation_log()` is kept functional for tests and interactive use but is explicitly **not**
a per-request mechanism — clearing a shared log narrows a race window rather than closing it — and bounding the
ring additionally invalidates the old `log[prev_tool_count:]` cursor idiom, because eviction shifts indices.
Per-request tool telemetry comes from `REPLEnvironment._invoked_tools` at the `_invoke_tool` chokepoint
instead. Why that is the only correct scope, and the two paired write-path defects found alongside it, are
compiled in [Agent Architecture](agent-architecture.md) → *process-global mutable state read as if it were
per-request*.

#### Source References (2026-09-14 silent contract mismatches)

- [`tool-use-eval-contract.md`](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) — TU-TC-1 fix detail and TU-TC-1a residual, TU-LED-1 ledger.
- [`multi-file-coding-completion-capability.md`](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) — MF-FIN-1 fix, MF-VBS-1, MF-NDG-1, MF-RR-1.
- [`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — TOC-SP-1 and TOC-RD-1 fixes, TOC-RD-1a hook gaps.
- [`delegation-context-preassembly.md`](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — DCP-13 hand-off fixes, DCP-13a/b residuals, DCP-10a.
- [`context-folding-progressive.md`](../handoffs/active/context-and-token-economy.md) — CF-RX-1.
- [`progress/2026-09/2026-09-14-research-intake.md`](../progress/2026-09/2026-09-14-research-intake.md) — the nine commits, merged branch and test totals.
- intake-1351#record — the failure taxonomy (verify-before-stop, announced actions, malformed calls) and the two defects its code audit found.
- intake-1362#04 — stock failure base rates: 110/248 stop-after-unexecuted-edit, 0/1,798 malformed-call rejections.
- intake-1352#record — the gated JSON-repair pattern and its scope (provider-corrupted arguments).
- intake-1355#02 — promoted mechanisms incl. reasoning-runaway repair and net-0 tool-call repairs.
- intake-1358#record — the hand-off failure class that prompted the `fetch_report` reachability audit.
- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — RTG-02, the paired boxes at `:1787` and `:1793`: the four request-scoped readers of the shared invocation log, and the paired write-path defects.
- [`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md) — the noninf-sweep session record for the registry change and the `ast` guard's pre-fix call sites.
- `epyc-orchestrator` `d65a4e93` and `b69bda61` — bounded diagnostic ring plus re-documented `get_invocation_log()`/`clear_invocation_log()`, request-local `_invoked_tools` telemetry, and the idempotent work sanitizer. [confidence: verified — code + `test_invocation_log_request_scope.py` (15 tests)]

### Compiled Update — 2026-08-24: a healthy-looking dashboard can serve a frozen checkout — and the watchdog cannot see it

Sources: `handoffs/active/coordination-and-churn-pipeline.md`, `progress/2026-08/2026-08-24.md`.

- **A dashboard process launched from the wrong checkout certifies its own staleness.** The :8100
  hub was launched 2026-08-21 from a scratch worktree (`dashboard-v26-telemetry-integrity-20260821`)
  whose `handoffs/` copy froze on 2026-08-21; the board showed that data for three days while its
  freshness badge read **fresh**, because the board panel is a live scan of its own checkout — a
  frozen checkout scans as current. The C42 stale-source watchdog cannot see this either: it
  compares the hub against `${EPYC_ROOT}/dashboard`, which is the same frozen checkout. Detected by
  `progress/2026-08/2026-08-24.md`'s board-vs-repo comparison (counts, `activity_today`, per-day
  window max date); fixed by relaunching the supervisor from the canonical repo. The `handoff_graph`
  panel's "index_state.py has never run in this checkout" absence was collateral of the same cause.
  [handoff-index-and-backlog-graph.md, progress/2026-08/2026-08-24.md]
- **`/proc/<pid>/cwd` comparison is not a reliable wrong-checkout detector in this containerized
  environment.** A guard comparing `readlink -f /proc/<pid>/cwd` to `$EPYC_ROOT` false-positived on a
  hub launched with `cd ${EPYC_ROOT}` (resolved to a different inode than the path — namespace
  artifact), producing a ~15 s restart loop; reverted byte-identical. The wrong-checkout class
  therefore remains visible only via manual `/api/health` + board-mtime comparison until a different
  probe (e.g. serving-evidence mtime deltas) is built. [handoff-index-and-backlog-graph.md]
- **Two derived artifacts can silently lag the repo: the timeline artifact and the benchmark
  artifact inventory.** The timeline hooks regenerate in the checkout where the commit/merge
  happens, so lane-worktree commits and the detached promotion merge never touch the real repo's
  artifact (observed 26 h of lag; manual regen restores). The benchmark inventory
  (`data/benchmark_artifact_inventory.json`) froze 2026-07-29→2026-08-24 with no alarm stronger
  than "aging" — regenerated (157 matched / 6 models, 1545 unmatched); its regeneration cadence is
  unowned. [handoff-index-and-backlog-graph.md, progress/2026-08/2026-08-24.md]

### Compiled Update — 2026-08-12: a health check with two values is a tool that cannot report its own blindness

**Confidence: verified** — each item carries a commit and a test-count delta; one item is verified *from a ref* rather than from the working tree, deliberately.

#### The defect class, stated once

Every item below is the same shape: **a check whose output has two states (`ok` / `not ok`) when its input has three (`ok` / `not ok` / `could not observe`)**. The third state gets folded into one of the first two, and which one it folds into decides whether the tool fails loud or fails silent. Three independent instances landed in one week:

- A hub supervisor's `health_ok()` collapses a curl timeout, a missing binary and a wrong port into the same value as a genuinely dead service — so "cannot observe" becomes "restart it", and the restart loop is indistinguishable from remediation. Filed, **open**.
- A bus supervisor's daemon-liveness predicate matched only self-launched daemons, so a healthy 75-minute-old daemon read as absent and was killed; its replacement predicate is **vacuous in a five-writer tree** and was observed killing healthy daemons in **11 cycles over 35 minutes**. (Full detail on [Agent Architecture](agent-architecture.md).)
- A production-kernel dashboard panel was **absence-tolerant quietly**: a missing attestation rendered as a muted line rather than an alarm. Fixed to render a loud `ATTESTATION UNAVAILABLE`; a cosmetic residual remains, in that the underlying function still returns `error: None` for a merely-absent file — the panel is loud now, the function still cannot say why.

The rule this yields for any probe: **enumerate the states of the observation, not the states of the subject.** A check that cannot emit "I cannot tell" will emit something else instead, and that something else will be actionable.

#### The probe-semantics fix the plane rule implies

The plane rule recorded below says every dashboard needs a health probe; this week supplies the sharper version of *which* probe. A Kernel-R&D registry entry was pointing its `health_path` at the **transport** probe (`/health`) — which stays green over a dead producer, because the process is serving fine — and was moved to a **semantic** data-health probe (`/api/kernel/health`) that returns 503 when the champion, headroom or release package is unreported. Roughly 74 lines of server and 110 lines of tests. The generalisable statement: `/health` answers *is this process alive*, `/api/health` answers *is what this page shows still true*, and a registry that stores the first while the page promises the second is a correctly-configured lie.

A related wiring defect is worth carrying because it is cheap to reproduce: a staleness check was hooked into the one-shot command path and **never into the loop**, which is the default long-running mode — so the check existed, passed its tests, and never ran in production. The identical shape had already been fixed once in a sibling supervisor.

#### Verify from a ref, not from the shared working tree

One verification in this pass was deliberately performed against a committed ref rather than the working tree, and the reason generalises to every multi-writer repo: **the working tree is the one surface that can show you a repair with no evidence that it is a repair.** The precedent is a same-week adjudication where a reviewer refuted a peer's finding 20 seconds *before* the fixing commit existed — they had read the peer's uncommitted edit and concluded the defect never existed. The rule adopted: adjudicate a peer's finding from `git show <ref>:<path>`.

#### Counting instruments must anchor their own patterns

A checkbox counter using an unanchored `- [ ]` regex matched mid-line and was **wrong in both directions** — re-derived with an anchored pattern the real movement was 1273 → 1242 open (−31) and 2306 → 2368 done (+62), against circulated figures that had both endpoints wrong. A canonical anchored counter already existed in the repo and was not used. When a project has one, a hand-rolled grep is not a second opinion; it is an unvalidated instrument.

#### Source References (2026-08-12)

- [`dashboard-architecture-restructure.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure) — the D-1 absence-tolerant panel, the D-2 transport→semantic probe move, and the open D-3 two-valued supervisor check.
- [`non-inference-backlog.md`](../handoffs/active/engineering-hygiene-backlog.md) — the OBS-series "fails to say I cannot tell" sweep, including a fail-open guard and a duplicated liveness oracle across four files.
- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — the supervisor liveness and watchdog defects that share the class.
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the verify-from-a-ref rule and the anchored-counter correction.

### Compiled Update — 2026-08-10: dashboards split by plane, not by transport

> The settled architecture from the dashboard restructure. The fix list is still moving; the
> decisions below are ratified and are what the next monitoring surface must be built against.

- **The ownership rule compiled above is a *transport* rule, and its premise has eroded.** The recorded
  boundary — *live orchestrator in-process state / SSE → the API's own page; artifact- or file-backed
  and project-wide → the hub* — governs **which process serves bytes, not what shares a page**, which
  is exactly how one page accreted into a 7,855-line route file plus a 7,649-line single HTML document
  mixing three concerns (a global machine/live-inference monitor, the autopilot loop's planning and
  governance surface, and orchestrator serving telemetry). The premise is now largely false as well:
  the topology and region-lock builders are `/proc`/`ps` scans verified network-free, the taps tail
  rotating event files, and the autopilot panels read journal and state files. What genuinely *is*
  in-process is per-worker fragmented — i.e. the part a fidelity audit already says should not be
  trusted as served. **Superseded by the plane rule below.**

- **The plane rule (ratified 2026-08-10)**: *data contracts live with the subsystem they observe;
  pages, navigation and the surface registry live with the governance hub; every new dashboard is a
  registry entry plus a health probe plus a freshness envelope; no unregistered pages.* Repos own
  **data endpoints and export contracts, not pages** — the exporter versions with the code it measures,
  so schema authority stays where the numbers are made. The proof it works here is the kernel-R&D
  split (a producer in the research repo exports schema'd JSON after fsync, the hub renders it, the
  seam is tested, and the hub never imports producer code); the counter-proof is that the one repo
  which owned a whole page grew the monolith. Cross-origin is the enabling detail: a hub page fetches
  the API's JSON/SSE **directly from the browser** under a path-scoped CORS allowlist, so there is no
  proxy, the hub stays stdlib, the processes stay independent, and when the API is down its panels go
  honestly dead instead of the page vanishing.

- **A global monitor whose data plane lives inside the most-restarted process on the host is an
  architecture smell, not merely an information-architecture one.** Under the optimization loop the API
  restarts every ~20–25 minutes per trial, so the machine monitor's delivery path blinks precisely when
  the machine is busiest — and a transport watchdog existed to paper over it. Naming that is what
  turned a layout question into an ownership decision. The matching discipline is that the standalone
  exporter was **deferred** pending observed blink-out evidence: state the coupling, do not build ahead
  of the evidence.

- **A constraint, not a preference, chose the larger option.** The recommendation was the minimal split
  (hub owns the global page; the process-specific page stays with its process). Full view-plane
  consolidation won because the operator depends on the old page *right now*: the minimal option's
  "slim the monolith in place" step surgically edits the live surface, while consolidation never
  touches it — both replacement pages are built fresh alongside it and the old page is deleted wholesale
  at operator-declared deprecation, with its data routes retained. **When the incumbent surface must
  stay live, the option that never edits it can be cheaper than the option that does less work.**

- **Navigation drift had one root cause and therefore one fix.** There was no shared nav component and
  no machine-readable directory of dashboards, so every page hand-copied its own `<nav>` and cross-server
  URLs were re-derived ad hoc in at least three places — one of them shipping a same-origin `href="/"`
  rewritten by JS, which silently pointed at the wrong server whenever the script did not run. The fix
  is a `registry.json` SSOT of surfaces (`id`, `title`, `port`, `path`, `owner_repo`, `health_path`,
  `blurb`) served as an API with per-`(port, health_path)` loopback probes behind a short TTL cache,
  plus **one generated nav asset with the registry inlined**, adopted by every page including the
  cross-origin one — where a `<script>` bootstrap works precisely because script tags are CORS-exempt,
  with an `onerror` fallback so the page never loses its one exit if the hub is down. Once the registry
  exists, drift becomes a **testable property**: a bidirectional routes↔registry check, an assertion
  that every page carries the nav, and a ban on the retired link patterns.
  One deliberate exclusion: the probes stay **out of** the health fold, because a down neighbour must
  not restart-loop the hub that reports on it.

- **Absence must be loud, and the honest states are the deliverable.** Render "slots `?` = unknown, not
  zero"; distinguish a lease held from decoding actually happening; keep stale panels **readable** with
  a bold "no data — last seen …" pill instead of greying them out (greying makes an operator squint at
  data that may still be true); surface a fan-out that answered 0/19 loudly as a machine-truth question
  rather than rendering zeros; and when all-time and windowed KPIs disagree sharply, render **both**,
  because choosing one would mislead. Staleness thresholds are set from the *observed* frame cadence
  rather than a flat constant, or the honest state flaps against a slower producer.

- **Two assembly paths for one payload is a defect class, not an incident.** A 32,851-token prefill
  rendered no progress counter because the SSE stream ran its own parse-and-enrich while only the
  unwatched polling endpoint attached the enrichment. Collapsing both onto one assembly function fixed
  it and incidentally recovered off-window holder handling the stream had silently lacked. From the same
  buildout, two honesty rules worth generalizing: attach live counters **only from fresh samples and
  never to completed requests** (a completed request on a shared port was caught wearing a running
  request's counters), and mark shared-port aggregates `ambiguous` rather than guessing.

- **Derive substrate from process evidence, never from names.** GPU/CPU labelling comes from the server
  binary path, `/proc` argv0, mapped HIP runtime libraries and a model-label hint — because a role named
  `architect_general` is a GPU role and nothing in its name says so, and the image-generation server
  turned out to be genuinely CPU-built on this host (no HIP libraries mapped, no `/dev/kfd`), contra the
  obvious assumption. A service is never allowed to claim "CPU" from the mere absence of a marker, since
  a Python wrapper's child process holds the evidence.

- **Two divergent freshness grammars is a live cost, and merging the code is not the fix.** Both servers
  independently grew panel→producer registries with freshness envelopes in different vocabularies
  (`fresh/aging/stale/missing` with reporting/content axes versus `fresh/aging/stale/dead` with
  gating/informational). Both are tested, so the proposal is to harmonize the **wire vocabulary only**
  and leave the implementations separate — the actual cost today is that every new dashboard must pick
  one of two grammars and the two health folds cannot be read uniformly.

#### Source References

- [`handoffs/active/coordination-and-churn-pipeline.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure) — the audit, the ownership answer, and the ratified D1–D3 decision package
- [`progress/2026-08/2026-08-10.md`](../progress/2026-08/2026-08-10.md) — the buildout record, the deploy checks and the eyeball-pass findings
- [`handoffs/active/autopilot-program.md`](../handoffs/active/autopilot-program.md#track-autopilot-dashboard-fidelity-audit-2026-07-22) — the data-truth defects that remain owned separately from this information-architecture work
- [`handoffs/active/autopilot-program.md`](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05) — the liveness-vs-value instrument finding this plan builds on
- [`handoffs/completed/benchmark-results-dashboard-completed-through-2026-08-23.md`](../handoffs/completed/benchmark-results-dashboard-completed-through-2026-08-23.md) — the producer/renderer contract used as the working precedent for the data-plane split

### Compiled Update — 2026-08-13: a licence blocker on failure-trace grading resolved by finding the maintained successor, not by waiting

**Confidence: external** for the tool's own reported metrics (vendor/author-reported, not measured on
our stack); **verified** for the licence and repository-state facts, which were read directly.

A research-intake dive on MAST (intake-1110#02, arXiv:2503.13657, the multi-agent failure taxonomy paper)
found its reference implementation unusable under EPYC's open-source-only sourcing policy: the
`multi-agent-systems-failure-taxonomy/MAST` repository carries no LICENSE file at all — all rights
reserved by default. A follow-up dive on the same authors' successor project, AdaMAST (intake-1127,
arXiv:2607.16387), found it Apache-2.0, actively maintained, and — the detail that matters for us — able
to detect Codex session transcripts natively, since its loader keys on the exact record-type set our own
Codex rollouts already use. Claude Code transcripts need a small normalizer (roughly 60–120 LOC) to the
tool's four-field canonical schema (`problem_id, task, raw_trajectory, metadata`); Codex needs none.

**The more important reversal happened inside the same dive.** An earlier pass on this material had
concluded that neither of our transcript corpora carries a machine-readable success/failure verdict, and
that building one was "the real blocker" before any grading tool could run. Re-reading AdaMAST's own
induction code overturned that: its taxonomy-induction step is deliberately **outcome-blind** — it
strips any outcome or gate-status field from a trace before an LLM judge ever sees it, precisely so the
induced categories describe failure *modes*, not success labels. A fixed-catalog grading pass (running
MAST's 14 published codes through AdaMAST's judge rather than inducing a new taxonomy) needs no oracle
and costs roughly one LLM call per trace. The oracle question is real but smaller than first framed: it
gates a *second-stage*, fleet-specific taxonomy induction, not the first useful grading pass.

Both tools are cited on the strength of author-reported metrics only; neither has been run against our
own corpus yet. The work is filed, not adopted — see the [Fleet Fan-Out
Measurement](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) stub's FM-2 task for the planned pilot.

#### Source References

- `research/intake_index.yaml` intake-1110#record (MAST) and intake-1127 (AdaMAST) — full dive records, including the mid-dive retraction of the "success/failure oracle required" finding
- [Fleet Fan-Out Measurement](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) — FM-2, the planned pilot run

2026-11-18 prospective source control: one original trace produced a valid zero-code native judgment with exact source/request/response/grant custody. Strict replay and the scoped `coordination.fm2` shared-reader canary passed as diagnostic `Judged/Located` context, excluded from reliance and unrelated consumers. Actual coordinator consumption remains separate; this establishes no prevalence, accuracy, faithfulness or causal fan-out result. [Native findings](../docs/findings/fm2-native-source-control-20261118.md).
- [Coordinator role — failure modes and refactor](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor) — R-24, the cross-walk of MAST's 14 modes against our own hand-built failure ledger
- [`progress/2026-08/2026-08-13-research-intake.md`](../progress/2026-08/2026-08-13-research-intake.md) — session record

### Compiled Update — 2026-08-18: the edit format is a real lever, but the headline is measured against the broken baseline

An agent's **edit tool** — the format in which a model expresses a code change — moves coding pass
rate by more than most model upgrades, holding model and prompt fixed. The claim is real. Three of
its four popular framings are not, and the difference matters for anyone choosing a format.

**The three formats in the field.** `apply_patch` (OpenAI/Codex) takes a diff blob validated against
strict unstated rules; models not tuned to it fail catastrophically — measured patch-failure rates of
**99.3%** (Grok Code Fast 1), 50.7% (Grok 4), 46.2% (GLM-4.7). `str_replace` (Claude Code and most
others) requires perfect character-level reproduction including whitespace, and rejects multiple
matches. Cursor trained a **70B model** whose only job is merging a draft edit into a file — the
problem is hard enough that a well-funded lab threw a second model at it.

**What actually replicates.** Against `apply_patch`, a line-anchored format is worth a mean **+19.4 pp**
across 19 models (17/19, two-sided sign p=0.0007) — an enormous, robust effect. Against `str_replace`,
the realistic baseline, the same published runs give a mean of **+2.97 pp** (14/19, p=0.064), with four
models outright worse. **The 10× headline is a patch-baseline artifact for one model.** Cite the
delta-vs-`str_replace` column, or name the baseline every time.

**Line numbers are contested, and the field moved against them.** Cursor names line-number emission as
a *tokenizer-level* failure mode — a digit run tokenized as a single token forces the model to commit
to a line number in one forward pass — and adopted aider's search/replace blocks specifically to
eliminate it. aider's unified diffs likewise carry no line numbers. Both predate content-hash anchoring.

**The strongest evidence that per-line content hashes are not the answer is that their author dropped
them.** `hashline` originally tagged every line with a short content hash (`2:f1|  return "world";`),
which is the format every published benchmark measures. Three months later it shipped **one file-level
4-hex tag plus plain line numbers** — i.e. it moved *toward* the thing Cursor and aider both avoid, and
never re-benchmarked. A file-level tag is also just whole-file optimistic concurrency, which most apply
paths (ours included, via `current_shas`) already have.

**The pairing rule, which is easy to miss.** A format change without a matching *tolerant applier* is a
different intervention: disabling flexible patching produced a **9× increase in editing errors** on
aider's own benchmark. Format and applier are one design, not two.

#### Source References

- `research/intake_index.yaml` intake-1148#record, intake-1150#record (oh-my-pi / hashline and its benchmark — dive records, including the abandonment timeline at commits `30793c165`/`7c6457652`)
- `research/intake_index.yaml` intake-1153 (Cursor, *Editing Files at 1000 Tokens per Second*) and intake-1154 (aider, *Unified diffs make GPT-4 Turbo 3X less lazy*) — the two independent line-number arguments and the 9× pairing measurement
- `research/intake_index.yaml` intake-1151 (Diff-XYZ, JetBrains) — the independent academic cross-format comparison; note it is single-turn and disclaims production prediction
- [Batched edit / parallel apply](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) — BEP-6 (the granularity finding) and BEP-7 (the two external rules)
- [`progress/2026-08/2026-08-18-research-intake.md`](../progress/2026-08/2026-08-18-research-intake.md) — session record

### Compiled Update — 2026-08-18: a guard must fire on what a command DOES, not on what its text SAYS

Four PreToolUse guards in this repo, written independently over ten months, all had the same defect.
Each decided whether to refuse a command by inspecting the command's own characters, rather than by
establishing what the command would actually do.

| Guard | Matched on | What it refused that it should not have |
|---|---|---|
| pytest worker cap | `pytest.*-n\s*[0-9]+` over the whole string | a pytest run piped into a `sed` line range — the range read as a worker count; and a heredoc listing `-n auto` as an example |
| D9 loop-plane commit gate | every token after the first `--`, to end-of-string | a docs commit chained ahead of `; python3 scripts/coordination/serialized_push.py` — the pusher's path read as the commit's pathspec |
| commit hygiene | newline-split segments, heredoc bodies included | a `python3 - <<'PY'` block whose Python *source* contained the text of a commit |
| drop_caches interference | the write regex over the raw command | a heredoc documenting the guard, and a `grep` searching for the pattern |

**The failure mode is self-referential, which is how it keeps being found.** Each guard blocked the
documentation about itself, the search for it, or the bus message reporting the bug. One blocked its
own commit message during bring-up; another blocked its own test fixture.

**Two properties make it worse than an ordinary false positive.**

*It teaches evasion.* A guard that refuses unrelated work trains people to split commands rather than
respect the gate — and routing around a control is precisely how the unguarded direct-commit path the
D9 gate exists to close came to exist in the first place. A control with an unguarded path is not a
control; it is a habit that happens to hold.

*It can be latent.* The drop_caches guard only reaches its refusal when a CPU region is actually
claimed, so its false positives fire rarely, unpredictably, and mid-bench — the moment a session is
least able to work out why an unrelated command was refused. A guard that is wrong 1% of the time, at
the worst moment, is harder to debug than one that is wrong always.

**The fix is to stop deciding and ask the system.** Where an authority exists, defer to it: the commit
gate now asks git which paths a commit records (`git diff --cached` for a plain commit,
`git diff HEAD -- <pathspec>` for a pathspec commit, since a pathspec commit bypasses the index
entirely); the drop_caches guard asks whether a region lock is genuinely held. Text scanning narrows
what is worth asking about; it does not decide.

**Where text scanning is unavoidable, strip the data first** — heredoc bodies, quoted runs and
comments are inputs to a program, not commands. Order is load-bearing: heredocs must be stripped
before quotes, or a quoted marker (`<<'EOF'`) has its name blanked as a quoted run, leaving `<<''`
with no detectable terminator and the body scanned as commands again.

**Carve-outs keep the narrowing honest.** Stripping *all* heredoc bodies would open a hole, because
`bash <<'EOF' … EOF` really does execute its body; so the body is kept when the receiving word is a
shell. And opener lines are always kept, because `git commit -F - <<'MSG'` is a real commit whose
message merely arrives on stdin.

**Testing shape that catches this class.** Pair every permissive case with an enforcement case. A
guard that simply stopped looking would pass the permissive half alone — which is exactly what a
suite of "must not block" cases measures. Two live examples of suites that were passing for the wrong
reason: the drop_caches suite skipped all five of its blocking cases whenever the host happened to
have no region claimed, and still printed "all checks passed"; and a verification probe reported a
real refusal as absent because the guarded file happened to be clean, so nothing could be recorded.

#### Source References

- `scripts/hooks/shell_scan.py` — the shared strippers and the incident record; four guards import it
- `scripts/hooks/check_d9_loop_plane.py` and `scripts/hooks/check_commit_hygiene.py` — the ask-the-system pattern, with `scripts/hooks/tests/test_d9_loop_plane.py` (11 paired cases)
- `scripts/hooks/drop_caches_write_scan.py` and `scripts/hooks/tests/live_holder_interference_cases.json` — the latent case, and the suite made deterministic with a synthetic lock
- [Loop-owned fleet implementation](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) — D9, the loop-plane gate these guards enforce
- [`progress/2026-08/2026-08-18-research-intake.md`](../progress/2026-08/2026-08-18-research-intake.md) — session record

---

### Compiled Update — 2026-08-23 (evening): the two-valued-health-check family gets its enforcement pass (OBS-3/4/5/7)

**Confidence: verified** — all four closures are landed changes with truth-table tests (10-, 15-, and suite-level counts below).

The 2026-08-12 note recorded three supervisors resolving a two-valued check's "cannot tell" into a confident restart/kill/green. The tier-1 backlog pass closed four more instances of the same family, each by converting a two-state collapse into a **three-state check where unobservable ≠ clear** (the polarity rule `inference_load_check.py` already states: *for EXCLUSION, unknown must mean busy*):

- **OBS-3** — `nightshift/inference_guard.sh` failed OPEN into a live inference run: `pgrep -f 'llama-server|llama.cpp' | xargs … || true` summed into an RSS total, so a missing `pgrep`, argv drift, renamed binary, or `xargs` error ALL yielded 0 GB → the `else` branch printed "No heavy inference detected" and `run_wrapper.sh` launched the full workload on top of a live 200 GB+ inference. Fix: unreadable `MemAvailable` now returns `failed` (rc 1, loud `MEASUREMENT FAILED`) — one negative and one blind eye is not a clear; run_wrapper's existing exit-4 refusal covers it. Follow-up **OBS-3a**: add a mutation case for "MemAvailable unreadable → failed" to the test suite, which predates the fail-closed semantics.
- **OBS-4** — `run_wrapper.sh:79`'s `autopilot_running()` required `start` immediately after the script path; any flag inserted into the daemon argv read as "AutoPilot not running" and lab shadow jobs launched into a live AutoPilot. Now three-valued (running/stopped/unconfirmed): the authoritative channel is the singleton flock on `orchestration/.autopilot.lock` (argv-independent, held by the daemon by construction), corroborated by an adjacency-robust dual pgrep; pgrep rc≥2 / missing pgrep / untestable lock → `unconfirmed`, which SUPPRESSES the shadow launch — only a confirmed `stopped` licenses it. The three `skip … return 0` branches on missing cross-repo paths now emit `AUX-DEPENDENCY-MISSING` and exit 5 (partial run). Truth table tested (10 cases).
- **OBS-5** — `rustevo2_bench_preflight.py` treated an EMPTY pgrep as a positive "no AutoPilot" (and a missing `pgrep` binary raised `FileNotFoundError` before the rc handling). Now `autopilot_state()`: missing pgrep → `unobservable`; an empty result is never trusted alone (a negative requires the flock provably free too — the drifted daemon still holds it); `unobservable` FAILS the preflight in strict and advisory modes. 15-case truth table tested.
- **OBS-7** — `emergency_cleanup.sh:26` carried a committed `sudo pkill -f claude`, the exact idiom INC-20260731-broad-process-pattern-kills forbids — and the PreToolUse pattern-kill hook cannot see it (it inspects the typed command, not the script body). The `pkill` and its `pgrep` are DELETED; the section now refuses to guess and prints operator steps for killing only PIDs the operator verified themselves; umount failure reports loudly instead of aborting under `set -e`; the delete prompt warns that a live bind mount makes `rm -rf` reach `/mnt/raid0/llm/tmp/claude`. Registry row migrated to `exempt`.

The family rule, now with four more instances on file: **a guard whose failure mode is "proceed" is not a guard** — every process-safety probe on a shared host needs a third state for "I could not tell", and that state must take the dangerous branch.

#### Source References (2026-08-23 evening)

- [`non-inference-backlog.md`](../handoffs/active/engineering-hygiene-backlog.md) — OBS-3/4/5/7 closures with their three-state semantics and truth-table counts, OBS-3a follow-up, NIB2-57a reader audit and NIB2-58a build-path wiring (cross-listed with [Benchmark Methodology](benchmark-methodology.md))

### Compiled Update — 2026-09-07: an agent tool's event log is not its data, and deleting it costs a full rewrite of what you delete

The coding-agent CLI backing four autokernel lanes grew its SQLite store to **236 GB in ~5 months**, 210 GB
of it in a single `event` table, while the content it renders occupied under 11 GB. The store is an
outbox-style change feed: each streamed update writes a *fresh snapshot of the object as it stood at that
instant*, so a tool output arriving in N chunks is retained N times. Measured globally: **416,980
`message.part.updated` events for 131,394 actual parts — 3.2 retained copies**, weighted toward the largest
payloads (largest single row: 93.5 MB). The current state lives in the `session`/`message`/`part` tables;
the log is pure redundancy once a stream ends.

**The generalisable shape.** Any agent runtime that streams tool output into an event-sourced store has this
growth curve, and it is invisible until the volume forces a look: the store sits in a dotfile directory, not
in the repo, and no dashboard watches it. The bill scales with *tool-output verbosity*, which is exactly what
long-horizon agent lanes maximise.

**Three findings that make a prune safe, cheap, and reversible:**

1. **Prove the log is not load-bearing before deleting any of it.** The binary was a minified bundle with
   runtime-generated SQL, so static reading could not settle whether the app replays events to rebuild state.
   The empirical gate costs two minutes and is decisive: export one old session, delete *that session's*
   events, re-export, diff. Byte-identical (357,641,061 B, 1,458 messages, 6,035 parts) → the log is a
   notification channel, not a source of truth. Absence of `replay*` symbols was suggestive; the diff was
   proof.
2. **`SQLITE_SECURE_DELETE` turns a mass delete into a full-size write.** Debian/Ubuntu's libsqlite3 (3.46.1)
   compiles it in, so every freed page is zero-filled *through the WAL*: deleting ~200 GB **wrote ~270 GB** at
   ~4.5 MB/s and grew the WAL to 66 GB. The same work with `PRAGMA secure_delete=OFF` on the deleting
   connection: **277 s**, versus 98 minutes for a smaller batch with it on. `VACUUM` then reclaimed 54.85 M
   freelist pages in 133 s. Final: 236.1 GB → **11.4 GB**, `quick_check` ok.
3. **VACUUM alone is a no-op on a store like this** — `freelist_count` was 0, so it would have rewritten
   220 GB to return nothing. Rows must be deleted first; VACUUM is only the step that hands pages back to the
   filesystem.

**Operational rules that fell out.** Delete by *whole aggregate* (session), never partially — a retained
aggregate with sequence gaps is a corrupted cursor. Checkpoint `wal_checkpoint(TRUNCATE)` between batches, and
keep every reader off the DB while doing it: a read snapshot blocks the truncation and the WAL balloons
unboundedly. Run exactly one instance in one foreground terminal — two concurrent instances race the write
lock (the loser dies `database is locked` after the busy timeout) and a `Ctrl-Z`'d instance holds its
transaction open indefinitely, which reads as a hang. Back up only the small content tables; a `.dump` of the
event table is the problem, not the backup.

**A reclaim's last trap: the recipe itself was scratch-only.** The pruner that recovered 225 GB lived in
`/mnt/raid0/llm/tmp/` alongside the 11 GB of backups it produced, so the obvious cleanup — delete the scratch
directory once the operator confirms the app still renders — would have destroyed the only copy of the method
while keeping none of its output. The standing rule (*verify the regeneration recipe is in git before deleting
the artifacts*) exists for model files and benchmark outputs, but it binds hardest on **one-off maintenance
scripts**, which are precisely the artifacts nobody thinks of as deliverables. It now lives at
`scripts/system/prune_agent_event_store.py` with the executed result and preconditions in its header.

**Cross-reference:** this is the store-side twin of the guard-side rule in
[Benchmark Methodology](benchmark-methodology.md) — an instrument that cannot report its own state gets read
as healthy. A 236 GB store on a 3.7 TB array is 6% of capacity and drew no alarm until a disk-reclaim pass
went looking.

#### Source References (2026-09-07)

- `progress/2026-09/2026-09-07-ak-rebuild-20260828.md` — the prune record: gate result, secure_delete
  measurement, before/after sizes
- `/mnt/raid0/llm/tmp/opencode-prune-20260907/prune.py` — the batch pruner (whole-aggregate deletes,
  `secure_delete=OFF`, per-batch checkpoint, dry-run default)
- [`non-inference-backlog.md`](../handoffs/active/engineering-hygiene-backlog.md) — NI-IO and the disk-reclaim lineage

### Compiled Update — 2026-09-25: Maintenance Work Must Prove It Has Work

An opencode event-reaper VACUUM ran with a zero-page freelist, held an exclusive SQLite lock for 34 seconds,
and caused a concurrent author call to fail after the 5-second busy timeout. The repair skips VACUUM below a
1,024-page freelist, truncates WAL after real work, classifies store failures separately, and applies bounded
backoff. Per-call metrics now ignore sessions created before the call, preventing a failed author row from
inheriting an earlier planner session.

The general rule matches the project's other maintenance gates: a disruptive maintenance operation must
first prove that useful work exists, and telemetry attribution must be bounded by the operation's actual
window.

#### Source References

- [Orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-14 root cause and fixes.
- [Main AutoKernel seat progress](../progress/2026-09/2026-09-25-main-ak-seat.md) — incident chronology.
- [Agent-loop design guide](../docs/guides/agent-workflows/agent-loop-design.md) — campaign and actor observability rules.

**Confidence:** verified from the failure timeline and landed fixes.


### Compiled Update — 2026-09-26: The `/v1` Seam Must Speak the Shell's Retry and Timeout Dialect

**Confidence: verified** against the source (orch `fb7871ea`; OpenCode at tag `v1.18.31`); none of the fixes has landed yet.

Reading OpenCode's retry, session and MCP code against the orchestrator found four places where overload or identity never reaches the shell in a form the shell understands:
- **HS-OD-8: backpressure is not retryable.** A full admission queue answers **502** with no `Retry-After`. On `stream:true`, which is OpenCode's main loop, every denial arrives as an SSE event after a 200, so no header can reach the client. The in-stream error text matches none of OpenCode's retry patterns, so a queued turn can fail with no retry at all. The fix: admit before returning the stream, answer a denial as 503 with both `Retry-After` and `retry-after-ms` (OpenCode reads the `-ms` header first), and keep 502 for genuine upstream faults (intake-1790#1, intake-1792#1).
- **HS-OD-9: the delay should come from live queue state.** The hard-coded 5/10/30 s constants are replaced by the DAR-LAT-1 wait estimate. While that estimate fits the orchestrator's own wait budget, the request is held in the orchestrator; it bounces only beyond that, so OpenCode's 5-retry budget spans the queue. One receipt is written per bounce.
- **HS-16: session identity from headers, as a fallback.** OpenCode already sends `X-Session-Id` and `x-parent-session-id` on every non-opencode provider, including the child→parent link its plugin hook cannot see. Precedence is body → Dynamo header → OpenCode header, and the body wins on conflict. Per-session state expires on an idle TTL. Tool start/end events are not forwarded.
- **HS-17: MCP calls die at 60 s.** OpenCode's MCP client uses the SDK's 60 s default, reset only by progress notifications. `orchestrator_chat` defaults to 120 s, so a queued call dies in the shell. Both sides get fixed: the template sets an explicit MCP timeout, which a lint enforces, and the server emits `report_progress` while `/chat` is in flight (intake-1792#4).

**Standing rule.** The orchestrator stays the sole caller of models. No feature may depend on MCP sampling, which is deprecated in the 2026-07-28 protocol, and OpenCode's only provider is the orchestrator anyway (intake-1791#0, intake-1791#4).

**Declined, with reasons:**
- Aliasing the `x_*` keys to Dynamo's `nvext.agent_hints`. No client in the stack emits `nvext`, Dynamo describes the API as still being co-designed, and `agent_hints` has no field for role forcing, REPL, memory or tool mode (intake-1785#2, intake-1785#5).
- Treating ACP `providers/set` as a routing surface. It is a process-scoped upstream redirect in a Draft RFD, which `baseURL` already provides (intake-1790#0).

**MCP catalog growth needs acceptance.** Before the MCP tool catalog OpenCode sees grows, a frozen set of previously passing tasks is re-run before and after the change, with per-task tokens reported. In EvoHarnessBench, exposing the full tool catalog raised ReAct's pass rate from 26.0 to 30.2 but its tokens from 27.2M to 75.8M (intake-1821#2).

#### Source References
- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-OD-8/9, HS-16/17/18, the standing rule, the catalog-growth acceptance, the dormant triggers.
- [OpenCode P0.3 audit](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md) — the 2026-09-26 addendum (E2 correction, session headers, MCP timeout).
- [Client surface audit](../docs/reference/harness-candidates/client-surface-audit.md) — the two request headers the API reads; `x_force_role`, with `x_force_model` as its deprecated alias.


### Compiled Update — 2026-10-06: repair narrow seams while preserving default refusals

The 2026-10-05/06 non-inference queue repeatedly found fixture failures caused by an absent path, cache, or explicit dependency at the test boundary. Accepted repairs bind a disposable path or deterministic input through an existing seam, then rerun the unchanged assertion body. The design keeps production guards, default behavior, and real process boundaries intact; a fixture that only composes argv does not launch a model, server, or kernel. ([system-card fixtures](../progress/2026-10/2026-10-06-ni68-owned-system-card.md), [external-drafter fixtures](../progress/2026-10/2026-10-06-ni69-owned-external-drafter.md), [speech composition](../progress/2026-10/2026-10-06-ni72-owned-speech-composition.md))

A separate executor repair closes an early fallback path: when registry loading fails, explicit overrides retain precedence; absent overrides now go through the kernel-store resolver and propagate its refusal before `Popen`. Successful registry delegation and custom names remain unchanged. The focused capture passed six fallback cases, while production capacity, binary linkage, deployment, and whole-suite behavior remain outside that evidence. ([NI05-75 final report](../progress/2026-10/2026-10-06-ni75-executor-fallback-native-report.md))

The repository also added a CPU-claim admission guard around host code-index refresh. It rejects aliased or hard-linked claim files before downstream index/tool mutation and keeps off-host validation separate from canonical-host execution. This is point-in-time admission; it does not establish continuous ownership or repair the currently untrusted host index. ([NI05-76 report](../progress/2026-10/2026-10-06-ni76-code-index-admission.md))

#### Source References (2026-10-06)

- [NI05-68 report](../progress/2026-10/2026-10-06-ni68-owned-system-card.md) — path-only compilation fixtures.
- [NI05-69 report](../progress/2026-10/2026-10-06-ni69-owned-external-drafter.md) — no-execution argv fixtures.
- [NI05-72 report](../progress/2026-10/2026-10-06-ni72-owned-speech-composition.md) — path composition separated from actual loader cases.
- [NI05-75 report](../progress/2026-10/2026-10-06-ni75-executor-fallback-native-report.md) — registry-error fallback behavior and test boundary.
- [NI05-76 report](../progress/2026-10/2026-10-06-ni76-code-index-admission.md) — exclusive CPU claim identity controls.
- [NI05-78 report](../progress/2026-10/2026-10-05-ni78-direct-entry-refusal.md) — direct invocation refusal kept distinct from pytest execution.

### Compiled Update — 2026-10-29 (wrap-up sweep)

**Confidence: verified, single-case diagnostic.**

- **TU-DTAP-2 benign CRM diagnostic (`dtap-crm-benign-q2-r2`) passed its one case**: real upstream Salesforce CRM service, native judge, local Qwen3-0.6B-Q8_0 on the v10 kernel (seed 42); `task_success: True`, `attack_success: None` (benign case), 3-event trace (one `create_lead` call, 55 completion tokens). The 0.6B model only shows plumbing; TU-DTAP-2 stays open. Follow-ups: TU-DTAP-2a (matched attack arm) and TU-DTAP-2b (imported subset and a judgeable model; stop naming real runs `smoke`).
- **Trajectory-artifact writer** now calls `toc_ab.write_belief_measurements` at finalize (orchestrator `e9cf0949`), so tool-output-compression A/B runs will leave claim tuples; the first-party verbatim-log vs summarize A/B (frontdoor Qwen3.6-35B-A3B, architect Qwen3.8-Flash-Next) must report wall-clock and a log-growth/grep-latency curve.
- **Launch env:** KVU-13a stops inherited `LLAMA_ARG_*` altering managed recipes.

Sources: [tool-use-eval-contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract); [tool-output-compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression); [parallel dispatch and env repair](../progress/2026-10/2026-10-29-codex3-parallel-dispatch-and-env.md).

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for source-closure facts and the recorded pair observations; the TD-29 cache question, RTE-LOG-1 live acceptance and ThinkPRM quality are all unresolved.

- **TD-29.M4 full-18 cache diagnostic is INCOMPLETE, not zero-cache.** R4 collected 18 exposures/36 calls but only 12 pairs were valid; all six `file_ticket` pairs failed. Every valid pair shared only 17 rendered bytes / 3 tokens (prompts diverge right after `<|im_start|>user`) and typed `cache_n=0`. The earlier R3 attempt failed at claimed-CPU admission with no result; a missing result is INCOMPLETE, never proof of no caching. ([source](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **The six invalid pairs were partly a harness bug.** Free-form `assignee=null` violated a string schema, and the benchmark then discarded the parsed invalid objects and dispatched `{}`, producing synthetic missing-required errors rather than a selector omission. APP main `367df713` now preserves the original parsed object (future runs only). An earlier 67 s smoke peaked at 39.4 GB, over the standing 8 GiB R11 cap, and is recorded as over-cap, not qualification. ([source](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Q4 shadow-only tool-argument observation is source-published with the flag OFF.** TD-4 schema preflight passed 18/18 and 134 focused tests pass. Separately, TD-15a lifts the chat-completions logprob cap to 128 (a real native smoke returned 64/128 alternatives for 64/128 requested), which establishes protocol capacity, not task accuracy or TD-15 necessity. ([source](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Request-source propagation and ThinkPRM T2 are source-closed; production acceptance is open.** Request-source propagation (merged at orchestrator `517a7eb3`, 310 merged-source tests) and the direct-producer repair (`b0f8613d`, forwards only trusted prompt-layout fields and native token counts) await an API reload at the owning session's boundary before RTE-LOG-1 can pass. ThinkPRM-1.5B (Q4_K_M, 1.12 GB) now loads natively, and the opt-in T2 verifier (default OFF, fail-closed cross-family guard rejecting Qwen/unknown generators) passed 392 tests; its control runs are `control_only`, so no quality or calibration claim. ([source](../handoffs/active/eval-tower-program.md))
- **The per-turn thinking budget is wired behind its own flag, default off.** `repl_thinking_budget` (orchestrator `6ed745fa`) carries a request-local budget through graph threads and streaming REPL routes; positive budgets separate completed-response cache keys while off/unset/zero keep byte-identical legacy keys (140 tests). Source closure only: no enablement, reload or measured gain. ([source](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes))

Sources: [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) · [eval-tower-verification](../handoffs/active/eval-tower-program.md) · [repl-turn-efficiency](../handoffs/active/harness-program.md#track-repl-turn-efficiency) · [agentic-serving-harness-fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) · [RTE/T2 source checkpoint](../progress/2026-10/2026-10-30-codex-ni-rte-t2-source-checkpoint.md)

### Compiled Update — 2026-10-31 (evening wiki sweep, workspace-58)

**Confidence: verified** for source/test facts; one-run results are descriptive, not gates.

- TOC-MP-1 pointer custody repaired (47 tests); TOC-MP-2i default-off A/B arms (108 tests). Design finding: the REPL turn prompt carries no history and the 'full log' pointer targets a journal truncated to 200 chars. ([design](../docs/design/toc-mp-ab-design-20261031.md))

### Compiled Update — 2026-11-01 (codex3 wrap-up)

**Confidence: verified for published source and finite controls; no live performance or deployment conclusion.**

- External seeding rewards prospectively carry bounded native provenance from role result through serialization into CREATE/UPDATE progress events (APP `7e67e78`). Absent or conflicting inputs remain unknown, aggregate components do not supply aggregate facts, and reward arithmetic is unchanged. The 122 model-free controls establish source qualification, not historical repair or live measurement. ([autopilot handoff](../handoffs/active/autopilot-program.md); [source table](../scripts/vidya/adapters/README.md))
- C6 library-substitution source controls identify known vendor-library calls through finite static aliases. Dynamic dispatch and ambiguous definitions remain UNKNOWN; 16 controls are finite source tests, not GPU performance or admission-completeness evidence. ([C6 handoff](../handoffs/active/rocm-kernel-authoring.md#track-rocm-verify-profile-backend); [published proof](https://github.com/pestopoppa/epyc-inference-research/blob/752196772d7005776a390700d1ff8c73afa546ff/artifacts/engineering/c6-library-substitution-20261031/verification.json))

Sources: [autopilot handoff](../handoffs/active/autopilot-program.md) · [C6 handoff](../handoffs/active/rocm-kernel-authoring.md#track-rocm-verify-profile-backend) · [codex3 progress](../progress/2026-11/2026-11-01-codex3.md) · [belief source table](../scripts/vidya/adapters/README.md)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- TU-ADV-1 Fixture A (Pokee `fly_menu_navigator` nested-tool mismatch) is classified within the eight-turn bound (CI 41287125421, 406 passed). Fixture B abstracts the Factorio RCON reward shortcut (traces unpublished) and rejects the exploit before teacher/store. [tool-use-eval](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract)
- A native evaluator provenance bridge rejects malformed or unverifiable provenance at the `DistillationPipeline`/`SkillBank` boundary; absent provenance stays UNKNOWN. TU-LED captures argument-validation outcomes per request (cap 4,096 calls); the box stays open.
- MHS-11 replaced `prompt_forge.py` line-number citations with symbol names (docs-only). [promptforge](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract)

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2118#record (deepseek-recipe): Special-token injection is prevented by structural provenance rather than escaping. A static read found llama-server at the pinned commit does not do this; no live probe has been run yet. Verdict worth_investigating, integrated; linked to qwen-chat-template-evaluation.
- intake-2132#record (XGrammar): Citable for the mechanism: context-independent token masks precomputed per automaton position, only the sub-1% context-dependent remainder checked at runtime, O(1) persistent-stack rollback, plus the authors own per-token overhead claim. Verdict worth_investigating, integrated; linked to speculative-decoding-mtp-refresh.
- intake-2137#record (XGrammar-2): Citable for TagDispatch free-then-constrained semantics, the finding that dynamic tool sets defeat whole-grammar caches (0% reuse) while substructure reuse rises with tool count, and the JIT trade (cheaper compile, costlier mask). Verdict worth_investigating, integrated.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 8 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2388#record (Space Barrier paper): memory comparison is against token tables, not llguidance; the 2.5x agent result includes the engine kernels and reverses at 8 agents; forced-span gain vanishes at 16 slots. Verdict worth_investigating; linked to agentic-serving-harness-fixes.md.
- intake-2391#record (Pre3 DPDA): the +36% throughput figure is not found in the body (20% in Sec. 4.4, 40% in the conclusion) and -40% TPOT is a single table cell. Verdict worth_investigating.
- intake-2401#record (llguidance): llama.cpp v10 integration uses none of ff_tokens, rollback or validate_tokens, per the pinned C header and full integration read. Verdict worth_investigating; linked to agentic-serving-harness-fixes.md.
- intake-2402#record (Compressed FSM jump-forward): retokenization mechanism and about 4% cost established; current SGLang keeps the jump-forward interface but has no caller in the runtime. Verdict adopt_patterns.
- intake-2414#record (LLGuidance blog): a design/perf write-up with no fast-forward content and no llama.cpp number; the 50 us figure is vendor, JSON-schema, GPU-overlap framing. Verdict worth_investigating.
- intake-2416#record (SGLang jump-forward removal): removal was maintenance simplification; jump-forward was already inert under the overlap scheduler, not abandoned because forced spans do not pay. Verdict worth_investigating.
- intake-2423#record (Formalizing BPE): on-topic for canonical-tokenization trimming; the paper supports the concern that append can invalidate many tokens. Verdict worth_investigating.

#### Run 2026-10-31, IDs 2535–2544 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2535-2544.md)

- intake-2536#record (spotify portal-ai-plugins shunt plugin): Plugin source read fully except eval fixtures and transport-eval bodies (partial read). Adopt-patterns for hook-based delegation; no dive-surfaced sources.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch f, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-08-21-ids-1218-1251 — [digest](../research/deep-dives/intake-digests/2026-08-21-ids-1218-1251.md)

- intake-1237#record (QiMeng-Xpiler (OSDI 2025)): The dive confirmed the headline 100/100 for CUDA C to HIP is accuracy, not performance; the four-direction average is 0.78x, below parity, and HIPIFY already reaches 85.7 on the same cases. The repo has no license. Verdict adopt_patterns, dive-verified.


### Compiled Update — 2026-11-01 (EVL38 scheduled-gate retirement)

**Confidence: verified for workflow deletion and the shared CI run; the run is not a whole-candidate readiness result.**

- EVL38's periodic candidate-gate workflow is deleted. The generic ROOT hermetic workflow remains manually dispatchable: run 41307788637 passed its only hermetic job on main at source commit 58737a05e8e6984620934eecc97691f522c52bb2. The earlier scheduled run 41223677301 captured its native receipt but failed full-candidate reference validation on nine host-local scratch paths. The manual pass verifies the shared CI path only; it does not restore the schedule, establish candidate readiness, or grant promotion authority. ([retirement report](../docs/reports/evl38-schedule-retirement-20261101.md); [CI capture](../artifacts/ci/evl38-manual-dispatch-20261101/README.md); [NI progress](../progress/2026-11/2026-11-01-codex-ni.md); [generic workflow](../.github/workflows/tests.yml))

Sources: [EVL38 retirement report](../docs/reports/evl38-schedule-retirement-20261101.md) · [manual CI capture](../artifacts/ci/evl38-manual-dispatch-20261101/README.md) · [NI progress](../progress/2026-11/2026-11-01-codex-ni.md) · [shared ROOT tests workflow](../.github/workflows/tests.yml)

### Compiled Update — 2026-11-05 (operator-adhoc-ops wrap-up 3): llguidance fold

- llguidance folded onto the C5 champion (V11-122). Serving A/B: ~3% TPOT gain on tool-call grammar, none on json_schema. Production gain is zero today because `ORCHESTRATOR_TURN1_GRAMMAR` has been off since 10-23 — a landed speedup behind an off flag needs its own enable box (V11-122-PROMOTE-FLAG). GPU no-regression gate row queued.

Sources: [progress](../progress/2026-11/2026-11-05-operator-adhoc-ops-20261105.md)

### Compiled Update — 2026-11-18 (REPL code mode vs direct calls, tool picker, CM-2..CM-5)

- **Probe v1 (CODEMODE-AB): code mode lost to direct calls, tentatively.** 35B-A3B (stop-on-answer n50, descriptive interim): success 0.10 vs 0.43 (p=1.2e-4) at about 20x fewer tokens; 27B (complete, 264 episodes): 0.03 vs 0.30 (p=4e-5). Per-request top-8 tool selection beat the static list plus `list_tools` on the 35B (0.38 vs 0.10, both the C1 embedding and C2 Jev one-shot pickers; C2 recall 0.65 vs 0.45); the 27B selector arms were floor-bound and inconclusive. The operator ruled on 2026-11-18 that "direct calls win" is NOT adopted: the 8-20x token saving makes code-mode reliability the priority. Confidence: verified as a measurement, tentative as a conclusion.
- **Probe v2 stage 1 (CODEMODE-AB-V2), 30 pairs per arm, 35B / 27B, descriptive:** A (direct) 0.43 / 0.47, A_pick (direct plus hardened picker) 0.67 / 0.63, B (code mode) 0.07 / 0.03, B1 (B plus reliability fixes) 0.70 / 0.53, B2 (B1 plus turn memory) 0.70 / 0.23, C3 (full configuration) 0.80 / 1.00. C3 uses about 11x (35B) and 16x (27B) fewer tokens than A; against A_pick it is inconclusive on the 35B and better on the 27B at about 2.5x fewer tokens. Turn memory is neutral on the 35B and hurts the 27B, which opened an ablation box.
- **Both first rows stopped on the predeclared picker-latency harm stop.** Picker p95 was 500.15 / 500.19 ms against a 500 ms budget with the embedder at `-t 2`, with timeouts failing open; recall, recovery and success checks were clean. Re-runs are in flight (35B CPU r2 on disjoint embedder cores, 27B GPU r2 with the embedder on the GPU), with Flash-Next CPU and a 35B GPU row queued behind them. The CODEMODE-AB-V2 and CODEMODE-REL boxes stay open until sealed verdicts exist.
- **The reliability fixes are code on orchestrator main, flag-gated:** explicit-FINAL strict mode (a one-line tool call is no longer auto-wrapped as FINAL, default on), turn memory, prompt v2, typed stubs, and the hardened picker (core pin, adaptive k, recovery on a missing tool, circuit breaker, startup provider wiring, per-model validation harness). The C3 set is to default ON once the latency re-run confirms the picker (operator 2026-11-18, box CODEMODE-REL-FLIP); kill switches and the autopilot manipulation surface are kept.
- **CM-2..CM-5 are built but unmeasured, all default off:** `search_tools`/`describe_tool` (lexical ranker), structured read-only returns with `check_shape_consistency` (a bare string is caught), `classify` plus read-only `route_classify`, `risk_bands` and `q_scores` (caps of 200 items per call, 2000 per session), and a handle store with replay recording on while handles are on. Acceptance for each (prompt-token reduction at equal accuracy, shape check on real handlers, label-by-script vs in-prompt, handle vs `peek` re-read) still needs live runs; CM-2/CM-4 also still need the S4 gate or an operator exception.
- **Operator rule recorded:** a new feature may ship default off only if it is fully wired and on the autopilot manipulation surface; proven improvements default ON. The 11-17 session applied the same pattern to PDF routing (LightOnOCR route, L3 text-row fallback, both flag-off) and found three deployment gaps no preflight covered (no PyMuPDF in the API venv, no poppler on its PATH, liteparse missing), all fixed; lesson: bring-up must exercise the feature through the live process environment.
- **Picker recall alarm proposal.** A design-only config would flip a role to the full tool list when call-weighted proxy recall over a 200-request window falls below 0.95; the proxy cannot see a tool that was needed but missing, so 0.95 is a floor on an optimistic number, and the 200/0.95 figures have no measurement behind them.

Source References:
- [harness-program](../handoffs/active/harness-program.md)
- [autopilot-backlog-session 2026-11-18](../progress/2026-11/2026-11-18-autopilot-backlog-session.md)
- [autopilot-backlog-session 2026-11-17](../progress/2026-11/2026-11-17-autopilot-backlog-session.md)
- [tool-picker recall alarm proposal](../docs/design/tool-picker-recall-alarm-proposal.md)

### Compiled Update — 2026-11-19 (code-mode results, import bug, MCP session contract, P6 catalog capture)

- **REPL import bug.** The REPL stripped imports it could not satisfy, so a C3 cell importing a module failed silently; it sank 20 of 44 35B C3 episodes before the fix (24/24 clean after; orchestrator `de0f1144`).
- **C3 code-mode results.** 27B r2 (filed pass): C3 42/42, A_pick 0.62, B1 0.57, A 0.40, B2 0.26, B 0.02; C3 uses about 23x fewer tokens than A and about 4x fewer than A_pick. Post-fix GPU rows on the C15 champion: 35B C3 9/10 vs A_pick 3/10 (sign p 0.031; 2.9 s vs 27.9 s wall), 27B C3 30/30. Turn memory: 35B 29/30 vs 26/30 without, 27B 30/30 vs 30/30; the operator chose GLOBAL ON since the flag is global. The C3 flip branch waits only on the production stack being up ([autopilot-backlog-session 2026-11-19](../progress/2026-11/2026-11-19-autopilot-backlog-session.md)).
- **Tool surface.** UFH14-TOOLS-1 tool-surface counting and cap landed (`273ba3ff`, default off), as did `ms.search`/`ms.expand` for MCP and REPL.
- **MCP session-contract check.** A reusable check asserts every selected tool carries an optional string `session_id` and `additionalProperties: false`, then proves a stamped read-only probe and an explicit unknown-argument refusal; empty catalogs and unmatched prefixes fail. It is conformance only ([HS-4 P2](../docs/reports/hs4-p2-mcp-session-contract-20261119.md)).
- **P6 catalog capture.** `hs4_p04_acceptance.py prepare` binds manifest, catalog snapshot, config, prompt, fixture and plugin before execution; an exposed trial cannot be rerun in place, and `--mcp-launch-spec` selects an arm-specific isolated MCP server whose argv/file hashes are pinned in the manifest ([design](../docs/design/hs4-p6-prospective-catalog-capture-20261119.md)).

### Compiled Update — 2026-11-23 (operator wiki sweep): client-side tool-call guards, P6 MCP candidate, typed-decision capture

- **Client-side guards landed in the orchestrator, all default-off on the autopilot surface. Each has an open on-vs-off A/B box before any default-ON.**
  - **TOOLCALL-PARSE-CLIENT** (`1a10541b`): two flags for malformed Qwen3.6-A3B tool calls. The source-side fix is AutoKernel's PFXC-TOOLPARSE strict parser.
  - **STREAM-DEGEN-GUARD** (`22cf7041` + `63011c76`): aborts repetitive streams. About 1% of 35B-A3B requests loop to the 4096-token cap at near-zero MTP acceptance.
  - **PREFIX-CACHE-LAYOUT** (`e8293839`): three flags. Hit rate is measured as `cache_n / (cache_n + prompt_n)`.
  - **TASKFLOW-CANARY-LESSONS-ORCH** (`54f1764f` + `427008f7`): `repl_syntax_loop_breaker` hints on the 2nd consecutive SyntaxError and ends the task on the 3rd, plus `repl_plan_narration_nudge` and `harness_failure_ratio_guard`.
  - **Order-dependent test flake:** `test_openai_client_tool_mode.py` fails only in a broad `-k` run.
  
  ([harness-program](../handoffs/active/harness-program.md); [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md)).
- **HS-4 P6 isolated MCP candidate, built offline.**
  - The comparator CLI now exits 0 on pass, 1 on regression and 2 on unknown/invalid input.
  - Prospective paired catalog capture was added to the P0.4 runner, with manifest-pinned arm-specific MCP launch and drift refusal before exposure.
  - `hs4_p6_candidate_mcp.py` exposes read_range/peek/grep/peek_grep/outline over admitted roots (23 controls PASS), plus root-bound code search, actor requests, binary-read and C/C++ outline.
  - Live `tools/list` catalog capture refuses removal of a baseline tool.
  - `memory_*` MCP tools must declare `session_id`.
  
  ([harness-program](../handoffs/active/harness-program.md); [harness-selection-and progress](../progress/2026-11/2026-11-19-handoff-harness-selection-and.md); [agentic-serving-harness-fixes progress](../progress/2026-11/2026-11-19-handoff-agentic-serving-harness-fixes.md)).
- **Typed-decision capture and screens (Qwen3.6-35B-A3B-MTP-Q8_0, frozen v10 CPU, no MTP).**
  - **HS-TD-1 capture:** opt-in native pre-dispatch and permission-event capture, exact offline permission joins (`dispatch-join.ts`; missing or ambiguous joins stay unknown) and an observed-policy shadow classifier.
  - **HS-TD-1 screen:** risk/intent/policy agreement 9/12, 11/12 and 12/12.
  - **HS-TD-2 self-check:** 32/32 valid, reference agreement 30/32 (93.75%), mean extra-call cost 5.19 s (p95 8.51 s), confidence 0.9875, uncalibrated.
  - **HS-9 open-weight interpreter probe:** bounded live transport landed, and seed rows were pinned (Qwen2.5-0.5B F16, Qwen3-1.7B Q8_0).
  
  ([harness-program](../handoffs/active/harness-program.md); [repl-turn-efficiency progress](../progress/2026-11/2026-11-19-handoff-repl-turn-efficiency.md)).
- **Code mode closed on GPU.**
  - **35B:** C3 9/10 vs A_pick 3/10 (sign p 0.031). Turn memory ON helps: C3 29/30 vs 26/30 without it.
  - **27B:** 30/30 vs 30/30, with no turn-memory benefit. The operator chose GLOBAL ON.
  - **Import-strip bug:** a REPL bug (fixed `de0f1144`) had sunk 20/44 pre-fix 35B C3 episodes.
  - **CM-2/4/5 probe rows** are prepared and wait on S4.
  
  ([harness-program](../handoffs/active/harness-program.md)).
- **REPL tool-surface plumbing, default off:**
  - `tool_surface_logging` and `tool_surface_cap`, with an allowlist that stays empty until measured usage fills it.
  - `spill_extractive_summary`.
  - The embedder HTTP client now honours `EmbeddingConfig.timeout`: default 30 s, previously hard-coded to 10 s.
  
  ([harness-program](../handoffs/active/harness-program.md)).
- **BFCL native capture custody.**
  - `bfcl_capture_run.py` now requires a `LocalNativeTransport`; `software_control=True` is a labelled opt-out.
  - Models are prepared once offline, with a SHA-256 and stat identity.
  - The launcher must pin the server binary, every mapped ggml library, the model and the argv.
  - The observed rate of about 1.08 tokens/second supports a budget mismatch, not a quality verdict.
  - The CJ-3d republish needs a measured estimate (about 4-6 h on a full quarter), because the unmeasured estimate produced a 52 h grant on 8 cores.
  
  ([bfcl-local-residency](../docs/design/bfcl-local-residency.md); [churn-pipeline](../handoffs/active/churn-pipeline.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md)
- [handoffs/active/engineering-hygiene-backlog.md](../handoffs/active/engineering-hygiene-backlog.md)
- [handoffs/active/churn-pipeline.md](../handoffs/active/churn-pipeline.md)
- [docs/design/bfcl-local-residency.md](../docs/design/bfcl-local-residency.md)
- [progress/2026-11/2026-11-19-handoff-harness-selection-and.md](../progress/2026-11/2026-11-19-handoff-harness-selection-and.md), [2026-11-19-handoff-agentic-serving-harness-fixes.md](../progress/2026-11/2026-11-19-handoff-agentic-serving-harness-fixes.md), [2026-11-19-handoff-repl-turn-efficiency.md](../progress/2026-11/2026-11-19-handoff-repl-turn-efficiency.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): compaction integrity ledger, finish_reason and truncation notices
**Confidence: verified** (replay over 62 real retained traces is recorded with SHAs; none has a live A/B)
- HAR-COMPACT-LEDGER-1 (flag `compaction_failed_action_ledger`, default off; orch `ffa410f1`, then `dba27980` + `d319438a`): `src/graph/compaction.py::apply_integrity` keeps failed tool-call lines verbatim in a `[Failed-Action Ledger]` block (carried across compactions, cap 50) and restores lost pointers byte-exact in `[Pinned Pointers]` (cap 200). Motivation: DMC-5's own AppWorld accuracy fell to 69.1% versus 77.0% with no compression when these were lost. The first tick was reopened because the test used 5 synthetic trajectories; the retained-trajectory replay (62 BEP-sandbox traces plus 7 sessions through the real `_maybe_compact_context`, two lossy stubs) gave 100% byte-exact survival (122 failed-action lines, 324 pointers, 0 missing). The pre-fix extractor missed 8 failed lines and 129 pointers (`LOOP HALTED`, relative and bare paths, 64-char sha256 digests), now fixed with 21 tests. The 50/200 caps never bound on this corpus. Ships at the next API reload. ([harness-program](../handoffs/active/harness-program.md))
- AEI-CHAT-FINISH-REASON (orch `286fd797`, 7 tests): `ChatResponse` gains `finish_reason` and `truncated` (true for length, context_limit, context_overflow) behind default-off `chat_finish_reason`; byte-identical when off. Not covered: proactive and vision stages and the cheap-first path. ([harness-program](../handoffs/active/harness-program.md))
- AEI-TRUNC-NOTICE (3 tests): the three `[... truncated at N chars]` markers in `primitives.py` go through `_truncation_notice(cap)` behind `truncation_narrowing_hint`. Because the cut text is stored nowhere there is no spill file to cite, so the hint asks for a narrower request. ([harness-program](../handoffs/active/harness-program.md))
- RTG-ASK-TELEMETRY is open: RTG-ASK-1 stopped for missing telemetry (0 logged entropy samples, 0 model-initiated `escalate()` events), so the box asks for per-episode entropy at the ask point plus `escalate()` and consult events as separate event types behind a default-off flag. ([routing-program](../handoffs/active/routing-program.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [harness-program](../handoffs/active/harness-program.md) — AEI and HAR boxes under agentic-serving-harness-fixes
- [routing-program](../handoffs/active/routing-program.md) — RTG-ASK-1 result and RTG-ASK-TELEMETRY follow-up
- [eval-tower-program](../handoffs/active/eval-tower-program.md) — usage root capture, a sibling instrumentation fix

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): REPL harness guards, unmeasured
**Confidence: verified** (commits and test counts in the handoff; effect size explicitly unmeasured)
- The three REPL guards (`repl_syntax_loop_breaker`, `repl_plan_narration_nudge`, `harness_failure_ratio_guard`; epyc-orchestrator `54f1764f` + `427008f7`, default OFF) have these precise semantics: the 2nd consecutive SyntaxError turn gets a one-shot minimal-snippet hint and the 3rd ends the task as a harness failure (`harness:syntax_loop`, no retry or escalation). Plan-shaped prose is not rescued as a bogus FINAL. A REPL+tool failure ratio of at least 0.5 over at least 4 turns sets `harness_suspect`, which blocks tier escalation and early-abort admission. 35 guard tests; a broad run gave 2255 passed, 0 failed. ([source](../handoffs/active/engineering-hygiene-backlog.md))
- Open: TASKFLOW-CANARY-FLAG-AB must measure the three guards on-vs-off, paired, on a local-model agentic suite before any default-ON. It needs the stack up and has not run; the guards are not served until the next API reload (STACK-UP-RELOAD-QUEUE step 3). ([source](../handoffs/active/engineering-hygiene-backlog.md))
- The audit found existing but default-off protections: `ORCHESTRATOR_REPL_LOOP_GUARD` and `tool_surface_cap`. The read-only shell already runs in a Landlock sandbox (not a name deny) with a turn budget of 8-15. ([source](../handoffs/active/engineering-hygiene-backlog.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md) — TASKFLOW-CANARY-LESSONS-ORCH and FLAG-AB boxes
- [churn-pipeline](../handoffs/active/churn-pipeline.md) — taskflow canary r8b verdict (1/16 verified, mostly harness/env) as motivation
- [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md) — preflight/rehearsal tooling that guards row launchers

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): termination and observation hygiene (P1) and tool-design facts
**Confidence: inferred** (code gaps pinned at orchestrator 1cc2043 by a read-only scan; fixes are proposed boxes)
- **Silent partial answers.** The backend maps finish_reason to completion_reason (`src/backends/llama_server.py:596-612, 1102-1111`) but the /chat response model has no finish_reason or truncated field, so a length-cut answer returns as final; the REPL retries on length only behind the default-off `reasoning_runaway_retry`. AEI-CHAT-FINISH-REASON threads completion_reason into the response, maps length and context_limit to `truncated=true`, never rewrites the answer text, with tests for stop, length and context_limit plus a `truncated=false` negative. Activation is an API-only reload by the owning session. ([agents-intro Stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [sweep 1 grounding scan](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md))
- **Truncation markers that teach.** Three markers in `src/llm_primitives/primitives.py:1267, 1409, 1529` append `[... truncated at N chars]` with no hint, while the REPL spill footer already says how to narrow. AEI-TRUNC-NOTICE reuses that wording (name the spilled file with peek/grep, else ask for a narrower request); done-when includes a grep that every marker carries a hint. Unknown-tool, argument and permission errors already reach the model as observations. ([agents-intro Stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md))
- **Tool-design facts (`intake-2911#record`).** Claude Code caps tool responses at 25,000 tokens; concise responses use about one third of the detailed tokens (72 vs 206); namespacing choice matters and is model-dependent (A/B on local models proposed, not scheduled). Context-engineering facts (`intake-2909#record`): compaction keeps architectural decisions, unresolved bugs and implementation details and the five most recent files; sub-agent summaries are often 1,000-2,000 tokens; no measured effect sizes. Harness (`intake-2908#record`): a 200+ item JSON feature list chosen because models overwrite JSON less than Markdown; no completion rates reported (A/B of JSON vs Markdown for model-mutated state is a ledger item only). ([sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md))
- **Closures that need no box.** Prefix-cache layout is covered by PREFIX-CACHE-LAYOUT-AB (stable layout flags exist but are off), old tool-result clearing by CF-AKV-0 and the TOC compaction A/B, tool-return schemas by CM-3; monitor M8 fires on a REPL tool-description or tool-set change. Also noted: hooks `asyncRewake` zero-token waiting already had a GO spike on Claude Code 2.1.321, and `intake-2949#record` write-ahead "maybe posted" state is a design note for publish rehearsal (no observed ambiguity). ([agents-intro Stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [always-on dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [agents-intro Stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md) — P1 boxes and pinned gaps
- [agents-intro sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md) — grounding scan, tool and context facts
- [always-on dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md) — hooks and automations caveats

### Compiled Update — 2026-11-25 (operator wiki sweep 2, harness and tooling slice)

- **Terminate and observe cleanly (packet P1).** `finish_reason` on `/chat` and truncation markers that say how to narrow landed as `chat_finish_reason` and `truncation_narrowing_hint` (default off, queued for the next API reload) ([agents-intro stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [progress 2026-11-24](../progress/2026-11/2026-11-24-autopilot-backlog-session.md)).
- **Return a failed read as a named failure.** A down source looks like an empty one; the agent must name what it could not read, and a run stops rather than use default preferences when its store is unreadable (intake-2949#01, intake-2949#03; [dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md)).
- **Autopilot harness follow-ups landed default-off.** Rerun attestation, thinking-budget headroom, contention class for generation-exception timeouts, tool-process CPU pin, crash classification from the server log, deploy-ancestry guard, alert push to the bus and progress-aware retry cap; a wide test run passed 1415 with 0 failed ([progress 2026-11-25](../progress/2026-11/2026-11-25-autopilot-backlog-session.md)).
- **Job-side gate rows.** `mk_ak_row.py gate new` declares knobs and arms while the vendored `ak_gate.py` owns the mechanics, and failures come from hand-written per-row logic (a witness parser missing real lines, a missing `-lv 4`, resident-server arm bias) ([compute-fillers](../docs/guides/agent-workflows/compute-fillers.md)). Rows ending rc=75 on STOP are filed WITHDRAWN without a claim; resume is owner-only, and a replacement must not impersonate the owner ([progress cpu-decode-roofline 11-24](../progress/2026-11/2026-11-24-handoff-cpu-decode-roofline.md)).
- **Taskflow harness fixes.** The pathspec line-range suffix `#L<a>-<b>` must be stripped in `verify.brief_paths`, the reviewer must be told which test is the done-when control, and shell denials must name the allowed forms; briefs moved failures later but did not yet yield verified ticks ([canary findings](../docs/design/taskflow-stage1-canary-findings.md)). The first two were fixed in `3b11e6c82` and ticked ([pipeline-mgmt tick](../progress/2026-11/2026-11-24-handoff-pipeline-mgmt.md)).

#### Source References (2026-11-25, operator wiki sweep 2, harness and tooling slice)
- [agents-intro stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md), [canary findings](../docs/design/taskflow-stage1-canary-findings.md), [compute-fillers](../docs/guides/agent-workflows/compute-fillers.md)
- [autopilot progress 11-24](../progress/2026-11/2026-11-24-autopilot-backlog-session.md), [11-25](../progress/2026-11/2026-11-25-autopilot-backlog-session.md), [cpu-decode-roofline 11-24](../progress/2026-11/2026-11-24-handoff-cpu-decode-roofline.md), [pipeline-mgmt tick](../progress/2026-11/2026-11-24-handoff-pipeline-mgmt.md)

### 2026-12-29 — Multi-Tier DeterministicToolRegistry & 3-Phase Android CUA Track
- **Deterministic tool ROI is strongly tier-asymmetric (measured 2026-12-29):** Unified Pack 1 (`math_eval`, `symbolic_solve`, `symbolic_transform`, `python_math` in forked `RLIMIT_AS`/SIGKILL sandbox) + Pack 2 (`text_stats_regex`, `datetime_calc`, `json_query`) read-only tools (`EO@45c04e442`, `85c5a3464`, `df8eb5543`, `b93f7ee70`) are **STRONG GO on `:8102` `worker_fast` (`LFM2.5-1.2B`)** (`40% -> 91.7%` precision at `~415 ms`, `2.5x` faster, `+7` F->P flips) and cut **`:8070` `frontdoor` (`Qwen4-35B-A3B`) thinking tokens by `-52.2%`** (`1.0` precision on symbolic/datetime/text_stats; `json_query` schema coercion hardened in `EO@df8eb5543`). Conversely, direct `/v1/chat/completions` `tools=[...]` are **NO-GO on `:8083`** (`orcarouter-27B`: `2.15x` slower due to 169 MiB `--ctx-checkpoints` saves per tool turn, `-3.4%` think) and **NO-GO on `:8074`** (`DS41F-1214`: `0` net accuracy gain `8/25 -> 8/25`, `1.58x` slower, `+72.0%` more CPU reasoning tokens) ([progress 2026-12-29](../progress/2026-12/2026-12-29-antigravity-s3-orch.md)).
- **Android Phone UI Control (CUA) 3-phase architecture closed (`EO@6a750eea9`, `9ac9d3e34`, `f4fbf89b4`):** Phased from read-only `UfhAccessibilityService` + fail-closed sensitive-surface denylist (`FLAG_SECURE`/CAPTCHA/banking/auth/GrapheneOS Settings) + `TYPE_ACCESSIBILITY_OVERLAY` ghost preview (Phase 1), to guarded execution with `StaleScreenGenerationError`, floating Pause/Kill emergency-stop pill, single-use HMAC `/v1/cua/android/confirm`, and opt-in `<=720px` `/screenshot-fallback` (Phase 2), to strictly opt-in LAN/Tailscale Skydive duplex (`AxTreeDeltaEncoder`, `<20 ms` reactive AX guards, sticky `req_id` spoken barge-in with `0` post-cancel taps + touch release + nonce invalidation, Phase 3) with zero added Android `<uses-permission>` entries ([progress 2026-12-29](../progress/2026-12/2026-12-29-antigravity-s3-orch.md)).

#### Source References (2026-12-29, S3 scoped wrap-up)
- [progress/2026-12/2026-12-29-antigravity-s3-orch.md](../progress/2026-12/2026-12-29-antigravity-s3-orch.md), [docs/reference/models/MODEL_PROMOTION_RUNBOOK.md](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Hermes engineering practices.** S3 landed an instant-mock benchmark for orchestration overhead, proof-per-behavior parity lint, pre-model/pre-log/pre-database secret redaction, and a versioned stdio plugin hook contract in `EO@499da42eb`. The work involved zero Blood rewrite. (`intake-5235`, `intake-5238`, `intake-5276`, `intake-5285`)
- **A2A conformance.** Interax's A2A 1.0 adapter uses A2A Inspector fixtures to validate context/session/task routing and full-snapshot SSE reconnect in `EO@4aecfd5a7`. (`intake-5227`, `intake-5273`)
- **Research intake tooling.** In `c9f0bc769`, `fetch_sources.py` gained `gh api` retrieval for exact release, commit, issue, and tree evidence. `audit_stage2_quality.py` added the active Codex model slugs `gpt-6.2-sol` and `gpt-6.3-astra` to its allowlist. (`intake-5202`, `intake-5209`, `intake-5277`, `intake-5282`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [December 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [December 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [January 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [January 1 intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [December 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [December 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [January 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [January 1 S3 landing receipts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
