# Agent Architecture

**Category**: `agent_architecture`
**Confidence**: inferred
**Sources**: 254 (249 + 5 added 2026-11-19) native document references (source review 2026-10-07) (sweep 2, 2026-10-20: +5-7 handoff/design/progress sources, see top section)

## Local Taskflow routing and acceptance followthrough

- **Scope the local route to the acceptance evidence.** Both fresh C22 Q38FN CPU thinking-off vision arms passed independent checks and source review. Patch-first saved 65.88 seconds and 164 generated tokens on that task. The system-card advisory binds a comparable single-pixel-axis task to its source, required validators and compatible serving context. Broader route quality and net paid-token savings remain unmeasured. [Fresh pilot](../docs/reports/ap-local-driving-pilot-20261128.md) [Routing shadow replay](../docs/reports/rtg-local-canary-policy-20261128.md).
- **Verify each affected output surface before acceptance.** The Markdown draft passed visible checks and failed the private counts-table check, stopping the planned comparison. The same-session correction reached its request cap without returning a patch. The trace-derived patch also failed independent checks, and the passing fallback was separately authored by the owner. Taskflow now binds private checks to the approved task, source revision, patch scope and validator hashes. Missing declared output coverage prevents verification. A retained hard-stop partial is available for inspection and still requires acceptance. [Pilot recovery](../docs/reports/ap-local-driving-pilot-20261128.md#recovery-and-acceptance) [Dispatcher coverage contract](../docs/design/taskflow-dispatcher.md#checks-for-multiple-output-surfaces).
- **Require independent rollouts and a frozen reward before using failures for training.** The census of 80 observations and 111 phases found zero verified all-fail rollout groups and zero verified held-out model continuations. Repeated views, resumed phases, censored work and the owner-authored fallback provide different evidence. The audited cases remain excluded from training use. [Failure trajectory census](../docs/reports/fail-group-splice-audit-20261129.md).

### Source References

- [Local canary routing shadow replay](../docs/reports/rtg-local-canary-policy-20261128.md)
- [Q38FN fresh-task driving pilot](../docs/reports/ap-local-driving-pilot-20261128.md)
- [Initial all-fail trajectory census](../docs/reports/fail-group-splice-audit-20261129.md)
- [Taskflow dispatcher coverage](../docs/design/taskflow-dispatcher.md#checks-for-multiple-output-surfaces)
- [Fresh pilot closeout](../progress/2026-11/2026-11-28-rtg-local-driving-pilot.md)
- [Routing and acceptance followthrough](../progress/2026-11/2026-11-28-rtg-local-followthrough.md)

## Compiled update — 2026-11-27: Paired skill compatibility and retention

- Independently trained soft-prompt blocks often failed in one-call digit composition despite constituent proficiency. Sequential execution also exposed a parsed intermediate and used more work, which prevents isolating composition from those differences. The rehearsal comparison used unequal total supervision. The filed text-skill replay tests held-out pairs in both orders, single and two-call execution, each component alone, and shuffled partners, with step retention and measured cost. [intake-3017#record](../research/deep-dives/intake-nov27-kernel-systems/intake-3017.md).

### Source References (2026-11-27 research intake)

- [Verified dive digest](../research/deep-dives/intake-digests/2026-11-27-ids-3006-3024.md)
- [Run summary](../research/deep-dives/intake-nov27-kernel-systems/run-summary.md)
- [Approved Stage 3 plan](../research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md)

## Compiled update — 2026-11-25: always-on agent primitives and agent-engineering references

**Confidence: inferred** (two intake runs, `intake-always-on-1124` and `intake-agents-intro-20261124`, dive-verified; Stage-3 plans propose, they do not change running code).

- **Durable inbox, one worker (`intake-2942#record`).** Event sources append to a durable inbox that one active worker drains; the inbox is the source of truth so a replacement worker can retry after a crash. The one-worker-per-inbox rule and dedup-by-source-id are only partly supported by the source. This is the pattern our session bus and rowflow queue already approximate.
- **Verification and gates (`intake-2943#record`).** End-to-end, property and differential tests are the three worth funding; judging rules live where the change cannot edit them; a new gate starts in observe mode; after three failed fix rounds the agent stops and brings in a human.
- **Permissions and deferral (`intake-2947#record`).** The auto-mode classifier reports 0.4% false positives on 10,000 real calls but 17% false negatives on real overeager actions (n = 52), strips assistant text and tool results so the agent cannot argue it into a call, and escalates after 3 consecutive or 20 total denials. Relevant to our act-don't-defer admission test: a denial returns the reason to the agent rather than ending the run.
- **Memory (`intake-2946#record`).** Only strategy, plans and tested rules need writing down; the top memory layer must stay small (200 lines or 25 KB loaded); wikis built by dreaming help most when paired with search (13% to 48% of graded criteria from 2 to 128 sessions, 25 questions).
- **Agent time (`intake-2953#record`).** Agents estimate time spent almost exactly when given an elapsed-time tool but forecast their natural runtime too high, and one tested agent returned early on 55% of runs at a median of 0.3 of the requested time. Supports giving loops a clock and a duration contract rather than trusting self-pacing.
- **Agent-engineering references (agents-intro sweeps 1-3, `intake-2907#record`..`intake-2941#record`).** The reference set covers long-running harnesses, context engineering, agent evals, tool design, contextual retrieval, CaMeL prompt-injection defence, self-correction limits, the Holistic Agent Leaderboard, "don't build multi-agents" and CooperBench; most were already represented in the index (18 of 51 bibliography arXiv ids were duplicates).
- **Compaction training (`intake-2968#record`).** RECAP trains compaction against a full-context self-teacher; the +4.6 / +4.3 gains are one training run per method, with the SWE lambda picked on 100 problems, and the summary-reward term alone is slightly negative.

Sources: [always-on dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md), [dive B](../research/deep-dives/intake-always-on-1124/dive-B-verification-loops.md), [dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md), [dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md), [dive E](../research/deep-dives/intake-always-on-1124/dive-E-agent-time.md), [always-on Stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [agents-intro sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md), [sweep 2](../research/deep-dives/intake-agents-intro-20261124/sweep2-wave1-dives.md), [sweep 3](../research/deep-dives/intake-agents-intro-20261124/sweep3-wave2-dives.md), [agents-intro Stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [M2 RECAP dive](../research/deep-dives/intake-kspec-1125/dive-M2-recap-effort-topk.md).

## Latest source review — 2026-10-07

## Source synthesis — request state, completion and workflow authority

The accepted non-inference changes make state ownership explicit at several seams. The invocation ring now locks append, snapshot and clear per registry instance, while tool dispatch remains outside that lock. Request-local durable invocation records remain the source for request behavior. QScorer snapshots the existing write-enable and match-k environment settings at construction; later environment changes affect later instances rather than silently changing existing objects. These are source contracts supported by synthetic controls, without establishing live concurrency rates or a serving rollout. The earlier claim that pytest always exercised a false write flag was too broad and is corrected in the [AutoPilot handoff](../handoffs/active/autopilot-program.md).

Completion has two distinct boundaries. An awaited REPL timeout permanently closes that environment to execution and namespace persistence; the graph prevents a later FINAL rescue or artifact export and retains lease cleanup. The timed-out thread can still finish and cause effects, so refusing reuse does not establish worker termination or effect isolation. Separately, the batch-edit source now asks for acceptance checks and identifies a verifier from one command snapshot. Syntax-only success is explicitly labeled. This closes a source repair while [MF-VBS-2](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) still requires its BEP inference remeasurement before claiming the model verifies its edits.

The closed agent-run triage vocabulary describes contract format, tool recovery, evidence grounding, artifact commitment and state continuation. Labels can overlap. A classified empty list means a reviewer found no applicable symptom; unknown with an empty list means insufficient evidence or no review. Neither becomes an automatic classifier or substitutes for runtime ErrorCategory. This distinction keeps descriptive diagnosis separate from retry/escalation policy and from the safety of a proposed harness mutation.

Workflow preparation follows the same separation. FW-2 supplies a subsystem contract and inert hub-registration draft; FW-3 contributes typed connectors, explicit failure destinations, independent loop budgets and draft/publish separation. No page, registry activation or executor follows from those deliverables. The October 7 mocked-example source remains preparation pending its own conformance evidence, while real GUI-authored runs require the prospective FW-4 producer hook. The existing vocabulary gives every reject and exhausted budget a destination; a visual canvas cannot supply calibration, execution authority or a measurement warrant.

### Source References

- [AutoPilot source boundaries](../handoffs/active/autopilot-program.md) — invocation locking and per-instance settings.
- [Terminal timeout contract](../docs/reference/repl-terminal-timeout-state.md) — environment refusal and remaining worker effects.
- [Multi-file completion](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) — verification instruction versus model execution.
- [Triage metadata](../docs/reference/agent-run-failure-triage.md) — labels and unknown semantics.
- [Fuzzy workflow handoff](../handoffs/completed/fuzzy-workflow-authoring-gui.md) and [prior art](../docs/reference/harness-candidates/fuzzy-workflow-authoring-gui.md) — authoring and execution boundaries.

## Source References

- [AutoPilot handoff](../handoffs/active/autopilot-program.md)
- [MF-VBS-2](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability)
- [Terminal timeout contract](../docs/reference/repl-terminal-timeout-state.md)
- [Triage metadata](../docs/reference/agent-run-failure-triage.md)
- [Fuzzy workflow handoff](../handoffs/completed/fuzzy-workflow-authoring-gui.md)
- [prior art](../docs/reference/harness-candidates/fuzzy-workflow-authoring-gui.md)

## Summary

The EPYC orchestrator is a pydantic_graph-based multi-agent system running on a single AMD EPYC 9655 (192 threads, **4 NUMA nodes** — NPS4 since the 2026-04-24 reboot; corrected 2026-07-30 from "2 NUMA nodes") with llama.cpp as the inference backend. It uses 7 typed node classes across 4 model tiers (frontdoor, coder, architect, worker), a 180+ field mutable TaskState, and compile-time safe transitions via Union return types. Routing decisions are made by a MemRL learned routing system with MLP+GAT classifiers, Q-value weighted voting, and a factual-risk scorer. A 3-tier escalation ladder (worker to coder to architect) handles complexity beyond the initial role's capability, while a 5-layer context management pipeline (hard preview, stale clearing, session log, compaction/virtual memory, solution file persistence) ensures context window pressure stays manageable on the 8K-32K windows available to local quantized models.

Three deep-dives map the design space against external architectures. Paperclip (intake-115) represents the hierarchical org-chart model: N-level reporting chains with `reportsTo` self-referential foreign keys, heartbeat-driven agent invocation, PostgreSQL-backed issue tracking with atomic checkout and full goal ancestry, and a three-tier cost governance layer (visibility, soft alerts, hard ceiling with auto-pause). Its coordination is task-centric -- all inter-agent communication flows through issue creation and status updates, with no separate messaging system. AgentRxiv (intake-131) represents the peer-to-peer model: independent research labs operating autonomously and sharing findings through a preprint server indexed by SentenceTransformer embeddings. Coordination emerges from shared knowledge rather than explicit orchestration, achieving 13.7% improvement on MATH-500 through iterative accumulation, though with a critical weakness -- no quality control on shared findings, leading to hallucinated papers polluting the knowledge base. OpenGauss (intake-172/173) represents the production agent shell: a CLI-first multi-agent orchestrator forked from hermes-agent and specialized for Lean 4 theorem proving, with managed backend spawning, protected-zone context compression with tool-pair sanitization, prompt injection scanning, ACP (Agent Client Protocol) server, and ShareGPT-format trajectory export.

The EPYC orchestrator's tiered pipeline sits between these topologies. It has stronger coordination than AgentRxiv's peer-to-peer approach (explicit routing decisions, escalation chains, safety gates) but less rigid hierarchy than Paperclip's org chart (no persistent issue database, request-scoped lifecycle). Where it genuinely leads the field is in three areas: (1) learned routing intelligence that no surveyed framework matches -- MemRL Q-value weighted routing, factual-risk scoring, difficulty signal classification, 9 production routing subsystems that coordinate without conflicting; (2) 5-layer context management versus basic message trimming (LangGraph) or no management at all (Paperclip, AgentRxiv); and (3) production safety infrastructure with 43+ feature flags, quality floor gates, per-suite regression guards, consecutive failure auto-rollback, and a think-harder ROI calculation that regulates compute spend on escalation.

The key architectural tension is between the current pydantic_graph's flat 7-node structure and the need for composable subgraphs as the system grows. LangGraph's subgraph composition, checkpoint granularity with time-travel debugging, and `interrupt()` flexibility at any node represent genuine capability gaps. However, migration carries significant risk: 180+ state fields, 120+ tests, and deep domain-specific features (MemRL, think-harder ROI, budget enforcement, 5-layer context) have no LangGraph equivalents and would require porting. The recommended path is hybrid -- build new capabilities as LangGraph subgraphs alongside the existing pydantic_graph, migrating nodes incrementally.

### New Findings (2026-07-08 — local-first authority restart with process-relative planner freshness)

- **The routing plane now runs through a fresh local-first authority wrapper instead of the older cloud-default restart target.** AutoPilot restarted as PID `3681234` with `AUTOPILOT_PLANNER_PRIMARY=local_ingest`, `AUTOPILOT_PLANNER_CRITIC=local_frontdoor`, `stack_mode=both`, and `code_stale=false`. That is an architecture-level shift: the planner path now prefers the local stack by default while still preserving a distinct critic role and explicit restart boundary. Sources: [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [master-handoff-index.md](../handoffs/active/master-handoff-index.md), [progress 2026-07-08](../progress/2026-07/2026-07-08.md).

- **Planner evidence is now process-relative rather than text-relative.** `b5cadba6` added `planner_tap_mtime_s` and `planner_tap_precedes_autopilot_start`, so dashboard consumers can tell whether a planner tap is actually from the current process or just a stale file still on disk. That is an observability contract change, not just a UI tweak: it prevents old tap history from masquerading as current routing evidence. Sources: [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), [frontier-f2-self-running-lab.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [progress 2026-07-08](../progress/2026-07/2026-07-08.md).

- **Planner prompt hygiene is now enforced as a separate containment rule.** `b7518da0` keeps `StrategyStore` hints in planner-context only, ignores legacy `strategy_hints` on Seeder, and quarantines the contaminated `1257-1263` trials append-only with `bug_corrupted_by=b7518da0`. Architecturally, that separates durable evidence from mutable prompt assembly, which is the right boundary if the routing plane is going to keep learning from its own history without replaying corrupted history into new actions. Sources: [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [progress 2026-07-08](../progress/2026-07/2026-07-08.md), [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05).

- **The live loop now has explicit supervision and attestation surfaces, not just "start" and "restart" paths.** The orchestration robustness wrap-up landed a supervisor/death ledger wrapper for autopilot launches plus startup attestation that records config digests, a combined config hash, gate-environment capture, mismatch reporting, and phase-health flags for tool/planner state. The planner spend breaker is intentionally visible but not required: the local-planner authority daemon runs with `AUTOPILOT_PLANNER_SPEND_BREAKER=0`, and phase health reports that state so future sessions do not infer the wrong contract from a stale test. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07-11.md](../progress/2026-07/2026-07-11.md).

- **The REPL/tool surface now exposes a compatibility layer for the exact failure modes the audit measured.** `FINAL(...)` keyword aliases (`answer`/`result`/`secret`/`value`/`response`) are accepted and unsupported kwargs fail loudly, while builtin compatibility tools (`search_files`, `get_time`, `fetch_stock_price`, `translate_text`, `start_service`) are registered with safe/read-only behavior. That reduces the chance that tool availability diverges from prompt expectations and silently wastes trials. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07-11.md](../progress/2026-07/2026-07-11.md).

- **PromptForge's code-mutation surface now has a safer new-file primitive instead of a generic write hatch.** MH-9 landed bounded `new_file` proposals under `src/` with absolute/traversal rejection, parent-directory existence checks, collision checks, syntax/import validation, dirty-fence coverage for parent directories, and fresh-file apply/revert handling for no-index diffs. Sources: [meta-harness-optimization.md](../handoffs/completed/meta-harness-optimization.md), [progress 2026-07-11.md](../progress/2026-07/2026-07-11.md), [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11).

### New (2026-07-14, process-attested autonomy boundary)

- **The architecture now makes process identity and gate state part of the agent contract.** A fresh authority daemon replaced a stale supervisor/child pair after SIGKILL verification, and the live phase health exposed `planner_prompt_build`, `code_stale=false`, `tool_sentinels=true`, `w6_audit=true`, and `AUTOPILOT_PLANNER_SPEND_BREAKER=0`. That turns restart hygiene into an architectural concern: agents are only meaningful when their current code and gate-set are known, not merely when the PID exists. Sources: [orchestration robustness audit](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [Progress 2026-07-14](../progress/2026-07/2026-07-14.md).
- **The dashboard-facing lock view now exposes the full configured topology, not only the active-runtime subset.** The 2026-07-14 region-lock topology sidecar teaches the display to keep configured quarter instances visible under `stack_numa_mode=full`, mark `launch_selected`, and label all configured NUMA ports independently of the expected launch mode. That is an architectural correction because the operator view now reflects the configured launch topology directly instead of collapsing it to whatever happens to be active at the moment. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [Progress 2026-07-14](../progress/2026-07/2026-07-14.md), `epyc-orchestrator` `774fed69`.

- **The web/tool boundary now records evidence quality separately from tool availability.** Gate-3 showed the tool-sentinel lane healthy (`get_eval_secret` 7/7, no-tool isolation passed) while `web_research` failed closed as `search_failed`; a fallback DDG hit can still be surfaced as a relevant result, but it no longer upgrades the failed search into a fake success. That is the correct agent-architecture split between "tool path worked" and "evidence was good." Sources: [orchestration robustness audit](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [HALO Spike Results](../research/deep-dives/halo-spike-results-2026-07-14.md).

### New Findings (2026-07-16 — open-source harness selection became a first-class architecture gate)

- **The user-facing harness is now treated as a selectable open-source integration point, not a hardcoded frontend.** The new parent index makes the load-bearing split explicit: the orchestrator keeps the backend moat behind `/v1/chat/completions` + `x_*`, while the harness must cooperate with routing, context folding, and escalation. Closed harnesses are excluded because that cooperation cannot be enforced externally. Sources: [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md), [user-facing-harness-index.md](../handoffs/active/user-facing-harness-index.md), [progress 2026-07-16](../progress/2026-07/2026-07-16.md).

- **Hermes remains the candidate track, not the general decision.** Hermes/OpenGauss is still the most concrete open harness surface, but the new selection index means the Hermes outer shell should stay scoped to Hermes-specific validation and packaging. OpenCode and ACP-speaking harnesses remain open candidates until HS-1/HS-2 settle the cooperation-surface and ACP ROI questions. Sources: [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md), [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [user-facing-harness-index.md](../handoffs/active/user-facing-harness-index.md).

## 2026-07-19 Update — reviewer control plane is additive and release-decoupled

- The reviewer control plane now has a concrete typed-decision integration path: reviewer false-accept/false-reject and decision-latency axes are optional additive evaluation dimensions, and the autopilot critic loop emits schema-valid `ReviewDecision` records without changing planner content or control flow. Sources: [autopilot control-plane integration](../handoffs/completed/autopilot-control-plane-integration.md), [GLM reviewer capability gates](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates), [reviewer model ablations](../handoffs/active/reviewer-control-plane.md#track-reviewer-model-ablations).
- The evaluation contract is representation-scoped. Exact-answer, patch-diff, code-prefix, and judge-preference tasks need separate corpora/scorers; a mixed "balanced" slice can create misleading calibration and must be rejected by the runner. Sources: [GLM reviewer capability gates](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates), [reviewer model ablations](../handoffs/active/reviewer-control-plane.md#track-reviewer-model-ablations), [model-probe scoreboard](../docs/reference/model-probe-scoreboard.md).
- The current architecture separates production orchestration from reviewer experimentation. GLM and the fast RM-2 slate are not admitted as production patch reviewers, while v7 production promotion proceeds on independent inference gates; future reviewer admission requires a new repair hypothesis or screened candidate, not unchanged reruns. Sources: [v7 promotion](../handoffs/completed/v7-promotion.md), [GLM reviewer capability gates](../handoffs/active/reviewer-control-plane.md#track-glm52-reviewer-capability-gates), [autopilot control-plane integration](../handoffs/completed/autopilot-control-plane-integration.md).

## Key Findings

### 2026-07-28 — Transport-only coordination and contract-backed tooling

- **The session bus distinguishes mechanical delivery from autonomous coordination.** At
  `manual|advisory` authority, the daemon may relay an explicitly addressed outbox message, issue
  a fixed overdue-ACK redelivery, or surface a recorded non-idle-to-idle boundary, but it cannot
  choose work, mutate queue/lease/gate state, or determine a token outcome. The acceptance witness
  is therefore a provenance trace over each mutation—not the retired "two files written" proxy.
- **Agent-facing enforcement and client helpers need tests that model their real contracts.** The
  reference guard now resolves the nested session-bus references used by the compliant coordinator
  role instead of forbidding that valid idiom. Separately, the Hermes reference-client tests now
  construct the parser's complete `max_tokens` Namespace and prove both default omission and
  explicit request-cap inclusion. These repairs preserve production behavior while making the
  stated interfaces executable.
- **Readiness evidence is only useful when it points to an artifact.** Recursive readiness surfaces
  now expand to concrete non-ignored files, so an empty directory cannot claim security or native
  tooling readiness and remediation consumers receive the actionable path that justified a pass.

#### Source References

- [Session Bus + Thin Coordinator](../handoffs/active/coordination-and-churn-pipeline.md) — M3
  decision-property acceptance, C7/C8 coverage, and guard self-idiom regression.
- [Hermes/OpenGauss as Outer Shell](../handoffs/completed/hermes-outer-shell.md) — reference-client
  parser and payload contract regression.
- [Repo-Readiness Scorer](../handoffs/active/engineering-hygiene-backlog.md#track-repo-readiness-scorer) — file-level evidence
  requirement and empty-directory regression.
- [Progress 2026-07-28](../progress/2026-07/2026-07-28.md) — focused validation outcomes and
  remaining C6 limitation.

### New Findings (2026-07-06 — Hermes boundary generalized to multi-client contract)

- **Hermes is now framed as one client of a shared orchestrator contract, not a special routing path.** The active Hermes handoff now records the governing boundary: client-specific UX stays at the edge, while the orchestrator owns the stable OpenAI-compatible `/v1/chat/completions` plus `x_*` override surface. The July 2026 audit closed the non-Hermes client sufficiency pass: bare SDK/curl, Hermes, coding-agent proxies, IDE clients, and KB-RAG/retrieved-context clients can all express current needs through standard OpenAI fields plus `x_orchestrator_role`, `x_max_escalation`, `x_force_model`, `x_disable_repl`, and `x_show_routing`. Remaining live work is validation and packaging, not new orchestrator policy: test `x_disable_repl` end-to-end, verify `x_max_escalation` when full graph enforcement is available, and optionally repackage the skills as a namespaced Hermes plugin bundle. Sources: [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md), [progress 2026-07-02](../progress/2026-07/2026-07-02.md), [progress 2026-07-04](../progress/2026-07/2026-07-04.md).

### New Findings (2026-07-06 — operator-facing optimization brief now explains rejected search space)

- **The optimization brief is now a better steering surface because it surfaces what the planner has already ruled out, not just what it is still exploring.** `scripts/autopilot/optimization_brief.py` now emits a `ruled_out_experiments` block that separates critic-rejected fenced proposals from malformed-surface churn, and `src/api/routes/dashboard.html` renders that data under the operator brief as a compact "what's been ruled out (and why)" section. That makes the dashboard's optimization view closer to an operator summary: current levers, fence reasons, and invalid-surface hotspots are visible together. Sources: `scripts/autopilot/optimization_brief.py`, `src/api/routes/dashboard.html`, [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05), [2026-07-06 progress](../progress/2026-07/2026-07-06.md).

### New Findings (2026-07-05 — consult v1 wired default-off, BEP verifier gate, DCP J7 hold, MindDR parked at its A/B gate)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. Several numbers below (J7 latency/token deltas, bake counters) are observations without decision-gating protocol citations.

- **The internal consult primitive went from design to a fully staged, default-off v1 in one week — every layer shipped behind flags while live behavior stays locked on the P1 bake.** IIL P1 (the `Interaction` lifecycle substrate) landed 2026-06-28 in orchestrator `18956892` as a proven no-behavior-change refactor: `delegation_diagnostics` byte-equal regression test, additive `interaction_type="delegate"` field (no rename of `DelegationEvent`/`delegation_events`), and a clean affinity-preflight artifact (22 instances across 6 roles, `live_affinity_verified=true`, 0 memory mismatches). The P2 consult scaffold then staged 2026-07-04 with zero inference: `orchestration/interaction_skills.yaml` (`architect_general.review_before_commit`, JSON output schema, background priority, 400 max output tokens, 0 tools budget, 1800s TTL), `src/orchestration/consultation.py` with schema-constrained `consult()` + `ConsultationDenied` + contention-to-`contention_skip` translation, consult namespacing on `DelegationCache.make_key()` preserving legacy delegate keys, and `ProgressLogger.log_consult()`. On 2026-07-05, `0e555822` wired the first consult site at the P2-0 seam (`run_edit_transaction()`, `force_mode="edit"` route) behind a new `review_before_commit_consult` flag: at most one requester rerun on high-confidence blocking advice, consult events surfaced in response diagnostics, flag-off preserves one-shot edit behavior exactly. The remaining gate is purely evidential: bake readouts advanced 28.96h→38.04h of the required 48h with 3 delegation-cache lookups / 0 hits / 0 ContentionDenied — blockers `window_too_short` and `delegation_cache_split_comparison_unavailable`, not instrumentation absence. [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) P1/P2; [progress 2026-07-04](../progress/2026-07/2026-07-04.md) §IIL P2 scaffold; [progress 2026-07-05](../progress/2026-07/2026-07-05.md) §Prompt-and-BEP-verifier `verified`

- **Consult deliberately reuses the DCP seed-context packer instead of growing a second one.** Orchestrator `4183522f` added a default-off `dcp_for_consult` flag (requires `dcp_pre_assembly`) so `consult()` packages context via the existing `_maybe_dcp_seed_context()` ranking/rendering when a caller supplies `code_search_fn` and both flags are on. This enforces the architectural rule stated in both handoffs: DCP owns context packaging, IIL owns consult lifecycle — no parallel packers. [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle); [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) cross-cutting `verified`

- **The batch-edit (BEP) safety arc closed a full transactional-apply story between 2026-06-28 and 2026-07-05, all while the flag stays default-off.** Five hardening steps landed on the legacy think-then-act patchset path: (1) sandbox promotion now refuses live-tree promotion unless verification explicitly passed; (2) the runner fail-closes under-evidenced edits — a patch touching a file in the DCP bundle's `omitted_context_paths` blocks the whole set pre-sandbox (the first live BEP↔DCP manifest coupling from audit item #6); (3) live promotion is transactional across copy/delete phases with backup-and-restore on failure; (4) deterministic BEP-4 fan-out is real — independent files within a dependency stage apply concurrently in the sandbox while declared stages serialize; (5) sandbox apply is atomic on stage failure (snapshot + restore, apply metadata cleared so callers can't mistake a restored sandbox for a partial diff). Then `8fb8f69a` (2026-07-05) added the missing whole-repo accept gate: setting `ORCHESTRATOR_BATCH_EDIT_VERIFY_CMD` stages a lightweight full-tree snapshot with touched-file overlay and runs the command in the sandbox before any promotion; unset preserves touched-file py_compile. GitNexus marked `_maybe_batch_edit_turn` CRITICAL blast radius, which is why the live hook change stayed default-off and env-gated. The strategic status is unchanged: the edit transaction remains the production multi-file fix, and BEP-2/J8 stays an optional decision experiment for whether `batch_edit_mode` is kept, retired, or scoped. [batched-edit-parallel-apply.md](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply); [progress 2026-07-05](../progress/2026-07/2026-07-05.md) §Prompt-and-BEP-verifier `verified`

- **DCP's first live J7 A/B is a self-classified `hold`: it won on tokens, lost on latency, and was never quality-scored.** The n=3/arm run (orchestrator `56a72f6`, artifact `benchmarks/results/runs/dcp_j7/20260619T113143Z/`) completed cleanly (6/6 HTTP-200, zero errors) with ON cutting average generated tokens 352.0→247.3 but worsening p50 latency 20.2s→32.6s; `dcp_pre_assembly` stays default-off. Two governance mechanics are the durable lesson: the runner summary now emits a `decision` block (`dcp_j7_decision.v1`, blockers `latency_not_improved` + `quality_not_scored`) so future clean-window runs are self-classifying, and `c3b2514e` added a read-only DCP/J7 section to `generate_attestation.py` so running-state attestation surfaces the latest artifact status without launching inference — the eval verdict and its visibility are both artifacts, not tribal memory. Separately, DCP-5's non-prescriptive discovery prompt landed 2026-07-05 in `b7ba6265` (`architect_investigate` reframed as evidence-bundle/open-questions-first), prompt-surface-only with DCP-6 still the enablement gate. [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) DCP-5/DCP-6 `observed`

- **MindDR `deep_research_mode` is the page's one fully-built-but-never-measured pipeline: Phase-1 scaffold complete since 2026-04-22, parked at the inference-gated MD-9 A/B ever since.** The three-agent role-specialization pattern (PlanningNode → DeepSearchFanOutNode with bounded asyncio fan-out → ReportSynthesisNode) is implemented as a standalone `src/graph/minddr/` subpackage deliberately decoupled from production dispatch — wiring is an intentional 1-line check deferred until evidence exists. The promotion rule is crisp: default-on only if rubric uplift ≥+5pp on the 20-query sentinel suite, no eval-tower regression, and tool calls ≤2× baseline; structural-`expected_contains` scoring alone cannot promote (EV-9 rubric is the required scorer), and MD-9 must hold if no web/search backend is live (a research pipeline without retrieval is not the paper's claim). Phase 2 (four-stage RL: SFT → Search-RL → Report-RL → DPO) is GPU-gated — its "DGX Spark" wording is stale post-MI210 pivot and needs re-basing before any Phase-2 planning. Contradicting-evidence flags stand: MindDR Bench 51.8 is self-curated Li Auto data (deployment evidence, not generalization); public anchors are BrowseComp-ZH 45.7 / WideSearch 46.5 / xbench-DS 75.0. [minddr-deep-research-mode.md](../handoffs/active/model-evaluation-queue.md#track-minddr-deep-research-mode) `planning`

- **AutoPilot planner drafting moved from cloud-only to local-first (2026-07-05).** Orchestrator `7036630c` added `LocalPlannerProvider` calling the orchestrator's own OpenAI-compatible `/v1/chat/completions` with role aliases (`local`, `local_worker`, `local_ingest`), `x_orchestrator_role` + `x_disable_repl=true`; the Fable authority launcher now defaults `AUTOPILOT_PLANNER_PRIMARY=local_ingest` with `AUTOPILOT_PLANNER_CRITIC=codex`. Operator-decided fallback semantics: if the local drafter fails and Codex emits a schema-valid fallback draft, dispatch proceeds without pausing, with provider/fallback recorded in planner-archive telemetry. Queued next: a two-stage local provider (`ingest_long_context` produces a bounded planner brief → `frontdoor`/`worker_general` drafts) with Codex retained as critic/escalation. This is the meta-loop eating its own dogfood — the optimizer's planning inference migrating onto the stack it optimizes. [progress 2026-07-05](../progress/2026-07/2026-07-05.md) §AutoPilot local planner provider `verified`

- **Parallel tool-call batching already exists; the real bottleneck is that tool use is barely exercised.** A read-only sidecar investigation found the orchestrator already has a conservative parallel path for multiple independent read-only structured REPL calls in one model response (`REPLEnvironment._execute_structured()` + `execute_parallel_calls()`). Recent AutoPilot windows still show near-zero live `total_tool_calls`, and a 2026-07-06 diagnostics refresh confirmed only `30/807` REPL rows with multiple tools and `0` recorded `parallel_tools_used=True` rows, so batching remains a measurement follow-up (measure `len(tools_called) >= 2`, read-only eligibility, `parallel_tools_used`) before touching HIGH/CRITICAL executor paths — recorded in [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract). [progress 2026-07-05](../progress/2026-07/2026-07-05.md); [progress 2026-07-06](../progress/2026-07/2026-07-06.md) §REPL multi-tool batching telemetry `observed`

- **The self-running lab split agent-safe monitoring from quiet-window inference — deterministic read-only jobs now run while AutoPilot and 30 llama-servers are active.** Orchestrator `0f7252bb` + `4829028d` added guarded `deterministic_command` lab jobs (`risk=read_only`, argv list, JSON-schema-validated stdout) with mutually exclusive `--active-safe-only` / `--quiet-window-only` selection, and the nightshift wrapper now runs active-safe deterministic jobs first, then model-backed shadow jobs only when inference is quiet. First enabled job: `autopilot_authority_watch` wrapping the phase-health report, so AutoPilot code-staleness monitoring no longer needs a quiet window. This is a clean two-tier agent-autonomy taxonomy: deterministic observation is always-safe; model-backed judgment is contention-gated. [progress 2026-07-05](../progress/2026-07/2026-07-05.md) §Self-running lab `verified`

### New Findings (2026-07-07 — Internal Interaction bake gate cleared; J17 targeted consult **targeted-positive / default-off**; targeted consult gate implemented; F2/F3 lab evidence)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. J17 quality deltas and bake counters are observations without decision-gating protocol citations.

- **The Internal Interaction P1 bake gate is now cleared.** Quiet-window probe issued two real delegated `/chat` requests (`mock_mode=false`, `force_role=architect_general`, `force_mode=delegated`) to generate delegation-cache observations in the bake's second half. `orchestration/reports/internal_interaction_bake_report_20260707T005105Z.{json,md}` reports `gate_ready=true`, blockers `none`, full-window lookups/hits/misses `4/0/4`, split miss rates `1.0/1.0`, and `0` ContentionDenied events. The P1 regression/contention bake no longer blocks Internal Interaction work. Sources: [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **J17's first live A/B was a blanket-negative, but a targeted rerun showed real consult value.** The initial 5-task BEP sandbox repeated 10x showed zero quality delta (`0.800/0.800`) and `+22.58%` latency. A second targeted 10-task high-risk slice (parser edge cases, data-contract edits, transaction rollback, etc.) scored baseline `35/50` (`quality=0.70`) vs consult `40/50` (`quality=0.80`), a `+10.0pp` quality lift. Consult rescued the parser/comment/value edge case from `0/5` to `5/5` but failed on transaction-rollback and plugin-registry verifier. Coder wall p50 rose `5.093s` to `5.831s` (`+14.49%`). **Decision**: J17 updated from blanket HOLD to **targeted-positive / default-off** — consult gates should fire only on high-risk task shapes, parser/data-contract edits, high blast radius, or known hidden-verifier-risk patterns. Sources: [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **The targeted consult gate is implemented and default-off.** `src/orchestration/review_consult_gate.py` triggers on parser/data-contract terms, compatibility/fallback terms, hidden-verifier or transaction-risk terms, deletes, multi-file edits, and public API/registry/config paths; skips unparsed drafts and plain single-file edits. Flag `review_before_commit_targeted_gate` (`ORCHESTRATOR_FEATURE_REVIEW_BEFORE_COMMIT_TARGETED_GATE=1`) is inert unless `review_before_commit_consult` is also enabled. Skipped consults are `targeted_gate_skip` events with `gate_reasons`. Focused pytest `86 passed`. Sources: [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **F2 quiet-window lab produced real gold tuples.** `scripts/lab/run_job.py` resolves lab roles to live orchestrator roles and rejects mock responses. `handoff_freshness_lint` passed as real `worker_general`; `attestation_watch` required reduced context budget then passed. One positive `lab_gold_tuple.v1` accepted, one negative rejected after review caught a false attestation-empty claim. `review_queue_report.py` reports `pending_reviews=0`, `verdicts=12`. Sources: [frontier-f2-self-running-lab.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **F3 trusted-label gate cleared and baseline acceptance passed.** Four prompt-free review packets applied to reach `100` trusted labels. Baseline report: `80` train rows, `20` held-out, `18` correct, `0.90` accuracy, threshold `0.85`. F3 W2 satisfied; remaining blockers: F2 tuple evidence and gfx90a training-viability. Sources: [frontier-f3-data-flywheel.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

**Sources**: handoffs [internal-interaction-lifecycle](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle), [batched-edit-parallel-apply](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply), [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), [minddr-deep-research-mode](../handoffs/active/model-evaluation-queue.md#track-minddr-deep-research-mode), [frontier-f2-self-running-lab](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [frontier-f3-data-flywheel](../handoffs/completed/frontier-lab-automation.md#track-frontier-f3-data-flywheel) · progress [2026-07-04](../progress/2026-07/2026-07-04.md), [2026-07-05](../progress/2026-07/2026-07-05.md), [2026-07-06](../progress/2026-07/2026-07-06.md), [2026-07-07](../progress/2026-07/2026-07-07.md) · orchestrator commits `18956892`, `0e555822`, `4183522f`, `8fb8f69a`, `b7ba6265`, `7036630c`, `0f7252bb`, `56a72f6`, `c3b2514e`

### New Findings (2026-07-02 — fixed-model harness evolution + Fable 5 window-2 architecture co-leads)

- **An external empirical run confirms EPYC's core bet: for a frozen open-weight model, evolving the harness alone can lift held-out task performance from ~0% to 80%.** "Don't Train the Model, Evolve the Harness" (intake-753, Joel Niklaus) ran our exact loop — an Opus proposer that reads execution traces and proposes one mechanism per iteration, scored by a Python evaluator over a 24-task dev set × 3 trials — against DeepSeek-V4-Pro on Harvey's Legal Agent Benchmark, lifting held-out pooled-criterion pass from 63.4 to 80.1 (all-pass 0→5.0) with zero weight changes and beating external harnesses on the same model (Pi 45.4, Goose 23.2, mini-swe-agent 3.5). This maps ~1:1 onto our HLE-3/J9 fixed-model harness lane, which serves fixed open models where weight training is off the table. [meta-harness-optimization.md](../handoffs/completed/meta-harness-optimization.md) Research Intake Update 2026-07-02; [intake-753](https://huggingface.co/spaces/joelniklaus/harness-optimization) `external`

- **Prefer deterministic-code mechanisms over prompt edits for weak/frozen models — and tune the harness per served model, because code fixes transfer across families but prompt playbooks do not.** In intake-753, 5 of the top 6 accepted harnesses were deterministic code mechanisms, not prompt edits — empirically validating our Tier-2 code-mutation search over pure PromptForge prompt-editing. Transfer is mechanism-type-dependent: a code-based harness carried +14.4 pts to the same-family V4-Flash but a prompt playbook carried only +0.4 pts cross-family to Nemotron-3 Ultra. Two additional harvestable patterns: a cost-aware scoring formula `pooled_criterion + 0.5·all_pass − 0.005·tokens_per_million` with copy-and-adapt accepted-frontier inheritance, and a 3-trial ≥1-point noise-margin promotion rule that mirrors our resolution-aware / mad_noise gate. MEASUREMENT.md caveat: single legal benchmark, LLM-judge scoring, non-peer-reviewed — usable to shape the proposer contract, NOT to gate promote/revert without local re-measurement. [meta-harness-optimization.md](../handoffs/completed/meta-harness-optimization.md) MH intake update; [intake-753](https://huggingface.co/spaces/joelniklaus/harness-optimization) `external`

- **The Darwin Gödel Machine stress-tests two of autopilot's design choices: greedy Pareto pruning vs. keep-all-stepping-stones archives, and whether the meta-optimizer code should be self-mutable.** DGM (intake-772#record, Zhang/Hu/Lu/Lange/Clune, arXiv:2505.22954) is a self-referential coding agent that iteratively rewrites its own code-editing codebase, validated empirically each iteration (SWE-bench 20.0→50.0%, Polyglot 14.2→30.7%), and both ablations — "w/o self-improvement" and "w/o open-ended exploration" — are load-bearing. Its distinctive triad relative to our corpus: self-referential improvement of the editing agent itself, an open-ended growing-tree archive that retains all variants as stepping stones (the opposite of our ParetoArchive's dominated-config pruning), and performance×fecundity parent sampling (score × number of edit-capable children). Harvestable for autopilot: a bounded open-ended stepping-stone lane that retains a diversity-sampled subset of dominated-but-novel configs to test the local-optima-escape claim, and fecundity-weighted parent sampling to bias PromptForge/StructuralLab toward productive lineages — both gated on our resolution-aware/sequential-verdict machinery and single-host compute limits before any keep-all-archive change. [meta-harness-optimization.md](../handoffs/completed/meta-harness-optimization.md) reference-chased expansion; [intake-772#record](https://arxiv.org/abs/2505.22954) `adopt_patterns`

- **The self-optimizer integrity architecture shifted from mechanism-building to a guarantee question: the evidence plane went live-authority on 2026-07-02.** The event-sourced per-question ledger plus sequential e-process verdicts now run under `AUTOPILOT_SEQ_VERDICT=1` with `decision_grade_possible=true`; the W6 current-era gaming audit is clear (`gaming_alarm=false`) and the W7 game-layer hardening shipped. The acute contamination symptoms diagnosed in the 2026-06-12 Fable 5 window are, for now, quiet. The open architectural question is now narrower and deeper: whether the shipped design delivers the guarantee *by construction* — that refuted narratives cannot re-inject and the optimizer cannot game the evidence base — rather than by after-the-fact alarm (is W7 the right design or a patch to re-derive?), and whether W6 being "clear" today means *solved* or merely *re-based*. [fable5-architecture-review-2.md](../handoffs/archived/fable5-architecture-review-2.md) §1.5/§2/§4A; [2026-07-02-fable5-window2-brief.md](../progress/2026-07/2026-07-02-fable5-window2-brief.md) `inferred`

- **A repeated calibration no-go poses the objective-specification question: is the instrument correctly rejecting a mis-specified objective, or is it mis-built?** The W5 `core_v2` calibration remains a "do not promote" (33/40, held since 2026-06-15, no smaller fallback `core_id`, no extra repeat planned). The instrument built to *be* the product will not certify itself — an unresolved tension between measurement discipline and objective design that the Fable 5 window-2 brief flags as the single held-open integrity question after the evidence plane went live. [fable5-architecture-review-2.md](../handoffs/archived/fable5-architecture-review-2.md) §2/§6; [2026-07-02-fable5-window2-brief.md](../progress/2026-07/2026-07-02-fable5-window2-brief.md) `inferred`

- **The heterogeneous CPU+GPU serving frontier is now live: the MI210 landed 2026-07-02, framing three competing architecture families whose fork is a single still-unmeasured number.** With a CPU (1.1 TB, bandwidth-rich) plus one AMD Instinct MI210 (gfx90a, ROCm 6.2; Vulkan impossible, HIP needs an fp8 guard for ROCm<6.3, gemma4-31B+MTP has full HIP op coverage but MTP only via llama-server), the serving architecture decomposes into three families to critique: (A) dense RAM+GPU hybrid (static layer split / GPU-resident islands / grouped or dense-block streaming); (B) sparse MoE expert residency + streaming (hot-expert HBM cache, cold-miss GPU_LOAD vs. CPU_EXPERT, à la Fiddler/HybriMoE); (C) CPU-primary target + MI210 speculative sidecar (small draft model / EAGLE-3 head / native MTP). The decisive measurement that forks the whole GPU-draft program — α(drafter→target) acceptance rate — is still unmeasured; the tokenizer blocker is now understood (aligned drafter = Qwen3.5-0.8B Q8/Q4) and a retest harness is staged behind a clean-window gate. Architectural guidance is most valuable *before* pouring concrete into the GPU path. [fable5-architecture-review-2.md](../handoffs/archived/fable5-architecture-review-2.md) §4B/§5; [2026-07-02-fable5-window2-brief.md](../progress/2026-07/2026-07-02-fable5-window2-brief.md) `inferred`

- **The one-shot strategic-architecture consult is itself a governed agent pattern: a full-agent GitNexus-grounded review with read-only subagents, adversarial synthesis, and standing unprompted deliverables.** The Fable 5 window-2 brief codifies a reusable review-agent contract: run as a Claude Code agent with GitNexus-first grounding (raw file reads for algorithm internals / config values), spawn parallel subagents but hold strict write authority (subagents are read-only; only the lead writes, and only to designated findings files — index restructures are *proposed* artifacts, not in-place edits, per CLAUDE.md's no-index-modification-without-approval rule), ground every claim in a query result or file with a citation, ship every falsifiable claim with the cheapest decisive experiment that would validate it, and produce two standing deliverables unprompted every run: a full index-driven portfolio audit + reprioritized queue, and a closing self-critique. This encodes lessons from the 2026-06-12 window (needed 4+ operator-requested depth passes; one "cheap" step silently blocked by a tokenizer mismatch; density hurt scannability). [fable5-architecture-review-2.md](../handoffs/archived/fable5-architecture-review-2.md) §7/§8; [2026-07-02-fable5-window2-brief.md](../progress/2026-07/2026-07-02-fable5-window2-brief.md) `inferred`

**Sources**: [intake-753](https://huggingface.co/spaces/joelniklaus/harness-optimization) Don't Train the Model, Evolve the Harness · [intake-772#record](https://arxiv.org/abs/2505.22954) Darwin Gödel Machine · handoffs [meta-harness-optimization](../handoffs/completed/meta-harness-optimization.md), [fable5-architecture-review-2](../handoffs/archived/fable5-architecture-review-2.md) · progress [2026-07-02-fable5-window2-brief](../progress/2026-07/2026-07-02-fable5-window2-brief.md)

### New Findings (2026-06-25 — REPL delegation patterns audit + Fugu/Trinity/Conductor architecture)

- **Three REPL delegation patterns have distinct context policies — isolation for workers already implemented (2026-06-25).** `routing.py` audit reveals three interaction patterns with different correct context policies: (1) **Consultation** (frontdoor → architect): full context correct; implemented via escalation + IIL `consult` kind (P2 in progress); (2) **Worker execution** (frontdoor → coder): isolation already implemented in `_delegate_single` — workers see `self.context[:4000]` + brief only, NOT frontdoor scratchpad; (3) **Fan-out + synthesis** (N workers → synthesizer): `_delegate_parallel` handles homogeneous same-role fan-out (up to 4 concurrent, isolated) — synthesis done by calling model reading result list. These patterns were confirmed through a Fugu Ultra / Conductor architecture deep-dive. Source: [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) P3.

- **Heterogeneous structured delegation chains are P3 scope (post-P2 gate) — autopilot can explore homogeneous fan-out now (2026-06-25).** The gap vs. Conductor's access_list pattern: `_delegate_parallel` dispatches to one role only; no explicit per-step context routing exists. The heterogeneous chain (coder isolated → architect sees coder output → synthesize) needs `delegate_chain(steps)` (P3, gated on P2 A/B). However, autopilot can explore the homogeneous fan-out + synthesis pattern TODAY via PromptForge mutations on `resolver.py` — teaching frontdoor to use `delegate(brief, parallel=True)` + explicit synthesis. Two strategy store entries seeded (2026-06-25) to prime this exploration. Source: [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) P3.

- **Fugu / Trinity / Conductor architecture deep-dive: 7 mechanism insights, 2 new for EPYC (2026-06-25).** Comprehensive reading of all three Sakana AI papers (Trinity ICLR 2026 arxiv:2512.04695, Conductor ICLR 2026 arxiv:2512.04388, Fugu Technical Report arxiv:2606.21228). Five findings already covered in existing handoffs (penultimate-token probe in LRC P4.1, Verifier-ACCEPT gate in TR-4.4, sep-CMA-ES in LRC P4.4, Trinity/Conductor already in outer-coordinator). Two genuinely new: (1) **Fugu Ultra's intra-workflow isolation** (workers see only original task + designated prior outputs — orchestration collapse prevention) is already implemented in our `_delegate_single`; (2) **Conductor's access_list selective context injection** is the P3 design target for IIL. Competitive intelligence: Fugu Ultra achieves frontier-equivalent benchmarks but with real-world ~30-minute latency — confirms multi-agent orchestration has substantial overhead that single-dispatch (Fugu, Trinity lineage) avoids. Sources: intake-474, intake-493, intake-728.

### New Findings (2026-06-20 — agent-harness intake cluster: mostly-covered, three net-new deltas)

- **The only net-new primitive from Centaur (intake-696) is a placeholder-credential egress proxy — the agent process never holds live secrets.** Centaur (paradigmxyz, MIT, self-hosted "multiplayer" Slack agents) lets agents see only placeholder strings; a mitmproxy-style "iron-proxy" swaps the real secret in only on authorized outbound requests (with 1Password runtime resolution). This is a credential-hygiene design note worth recording: a prompt-injection exfiltration attempt leaks only placeholders, not live secrets. Centaur's other primitives are duplicative — its harness-adapter abstraction is already covered by HOS-Pattern-S (5-file adapter shim), its durable child-agent workflow by the A2A internal/external split and the child-agent delegation/swarm "Key Questions", and its per-conversation k3s sandbox is out-of-scope on single-host EPYC (no Kubernetes substrate). [intake-696 → [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md) agent-harness cluster] `external`

- **eve (intake-697) carries no net-new architectural lift — it is the productized successor of vercel-labs/open-agents (intake-397).** Vercel's "Next.js for agents" framework packages durable park/resume, hierarchical subagent delegation, zero-registration tools, conditional skills, and eval-on-deploy. Every one of those patterns was already enumerated in the vercel-open-agents deep-dive and carried through the hermes-outer-shell / tool-output-compression / tool-use-eval-contract Phase 2 work. The packaging is new; the techniques are not, and they mirror EPYC's own thin-map + skills + subagent harness. [intake-697, intake-397] `external`

- **ruflo (intake-700) is a maturity datapoint, not a new mechanism; its sole net-new element (zero-trust cross-machine federation) is out-of-scope on single-host EPYC.** The ex-Claude-Flow swarm meta-harness (~60k stars) re-packages primitives EPYC already has: `strategy_store` + 4-tier ReasoningBank trajectory memory, SiliconSwarm-style cross-species sharing (Applied) and BT consensus (killed in autopilot), and pi-agent-core-style hooks. The only fresh element — zero-trust cross-machine federation (mTLS / ed25519 / PII-gating) — is out-of-scope for a single-host single-user box. Its self-published 1.3×–1953× benchmark range is vendor-reported (observations, not decision-gating per MEASUREMENT.md); note its recent CWE-78 (OS command injection) patch if its hook-shell surface is ever inspected. [intake-700] `external`

- **The OpenRouter subagent server tool (intake-705) confirms EPYC already ships its core primitive — the real remaining delta is a cost-aware capable→cheaper-worker delegation mode.** OpenRouter's `openrouter:subagent` is a provider-hosted, stateless, scoped delegation primitive (worker sees only `task_description`, no parent conversation; worker model and per-request task cap pinned at configure time). EPYC already has a server-side delegate that does this in software: `src/api/routes/chat_delegation.py` performs architect→specialist delegation with role pinning (`_valid_delegate_roles`/`_normalize_delegate_role`), per-request loop caps (`DELEGATION_MAX_SAME_TARGET`, `DELEGATION_MAX_TOTAL_TOKENS`, per-turn token caps), and a re-entrance/depth guard. The genuinely-missing feature is OpenRouter's *cost-aware delegation direction*: a capable model spending input-only tokens to hand a self-contained subtask down to a cheaper/faster worker, bounded by a per-request task-execution cap. [intake-705 → [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) 2026-06-20 update; verified against `chat_delegation.py`] `verified`

- **The child structured-return contract is already shipped for the batched and single-delegate REPL paths.** Re-reading intake-693 (RLM schema-constrained subagent returns as an "external attention mask") against the code confirms the *parent* contract (schema-normalize → contract-at-step-0 → validate-on-`FINAL` → retry-with-errors) shipped 2026-05-20 under flag `final_schema_validation`, the *batched child* path shipped in commit `18b5ceb` ("Validate batched child LLM schemas", 2026-06-14), and the single-delegate REPL path shipped in commit `6426dd4` ("Add schema validation for single delegates", 2026-06-27). This supersedes the earlier "~30–40 LoC still-open" framing for child schemas; remaining deltas are parallel-delegation schema support only if a fan-out-heavy eval proves a gap, plus native-tools sentinel/parity and cost-aware cheaper-worker delegation. [commits `18b5ceb`/`6426dd4`, intake-693, [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract)] `verified`

**Sources**: [intake-696](https://centaur.run/) Centaur (paradigmxyz, MIT) · [intake-697](https://vercel.com/eve) eve · [intake-700](https://github.com/ruvnet/ruflo) ruflo · [intake-705](https://openrouter.ai/docs/guides/features/server-tools/subagent) OpenRouter subagent server tool · handoffs [hermes-outer-shell](../handoffs/completed/hermes-outer-shell.md) (agent-harness cluster), [tool-use-eval-contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) (intake-705 update) · epyc-orchestrator `src/api/routes/chat_delegation.py`, `src/repl_environment/combined_ops.py` (commit `18b5ceb`)

### New Findings (2026-05-31 — A2A semantics adopted internally, transport deferred)

- **The Agent2Agent (A2A) protocol's *lifecycle model* is adopt-worthy internally even though its wire transport is not.** A2A's primitives — `Message | Task`, states (working / input_required / completed / failed / cancelled), artifacts, terminal-state guarantees, Agent Card-style skill contracts — model both `delegate` and a new `consult` interaction kind cleanly. Adopting them as an internal `Interaction` abstraction over the existing delegation substrate (`_architect_delegated_answer`, `DelegationEvent`, `delegation_cache`, contention gate, DCP) gives the architectural discipline (forced context packaging, declared advisory skills per role, bounded budget, terminal advisory state) without paying for opacity that would break our cross-role region-lock visibility (`project_cross_role_contention_placement_blind`), shared-backend `topology_role` aliasing, and contention gating. External A2A wire adapter (inbound at hermes-outer-shell / outbound for cross-vendor consult) remains deferred. [intake-655 → handoff [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle)] `adopt_patterns (narrow)`

- **Consultation is a distinct interaction shape from delegation and deserves a first-class primitive.** Delegation = callee finishes & returns; consult = caller integrates advice & finishes itself; bounded sub-question vs whole-task; often multi-turn vs one-shot; pays input-only tokens vs full callee inference. Today this pattern (e.g., a coder role drafts → `architect_general` reviews → coder finalizes) gets kludged as full delegation we under-utilize. The new four-phase plan adds a typed-output `consult()` entrypoint with skill registry, `kind="consult"` namespacing on `delegation_cache.make_key()` additively, scheduler-policy default to `priority=background` + `max_queue_wait_ms=0` (skip-or-admit semantics verified native in `epyc-orchestrator/src/scheduling/contention_gate.py:346-399` — the `is None` check at `:366` does NOT catch `0`, so the loop runs one `evaluate()` then admits-or-times-out with `waited_s ≈ 0`), and `ConsultationDenied` internal exception (no HTTP/503 mapping in v1). First consult site = code-edit drafting requester → `architect_general` `review_before_commit`, with the exact attach point gated on a P2-0 discovery subtask (candidates: `force_mode="edit"`, batched-edit pipeline, REPL final-answer hook, `worker_coder`, `coder_escalation`). [internal-interaction-lifecycle.md P2] `planning`

**Sources**: [intake-655](https://github.com/a2aproject/A2A) A2A Protocol v1.0.1 LF · [intake-318] Agentnetes (uses A2A Agent Card) · [intake-394] Evolver (uses A2A hub) · [intake-145] Agent Protocol (alternative interop standard) · handoffs [internal-interaction-lifecycle](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) · [hermes-outer-shell](../handoffs/completed/hermes-outer-shell.md) Path-A external exposure · [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) (DCP-4 reused for P2 consult context packaging)

### New Findings (2026-05-27 - edit-transaction protocol fix)

- **The multi-file coding failure was an agentic protocol failure, not a model capability failure.** The deployed `coder_escalation` role (`Qwen3.6-35B-A3B Q8`) solved the exact five BEP scratch coding tasks **5/5** in a single direct prompt with full file contents and the same verifiers, including every read-first task that failed the REPL/BEP read→peek→edit→FINAL loop. The remediation is therefore an interaction-contract change, not a model swap: a first-class `force_mode="edit"` path asks once for complete file replacements and applies them transactionally. [multi-file-coding-completion-capability.md](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) `verified`

- **For routine file edits, one-shot full-file edit transactions are the safe alternative to free-form tool choreography.** The shipped edit path is default-off and requires both `ORCHESTRATOR_EDIT_TRANSACTION=1` and a scoped `ORCHESTRATOR_EDIT_ROOT`; explicit `force_mode="edit"` fails closed with HTTP 412 if either precondition is missing. The transaction preserves nested paths, rejects absolute/escape paths all-or-nothing, bounds unscoped context at 50 files / 400 KB via `stat()` before reading, syntax-checks with `compile()` to avoid `__pycache__` side effects, rolls back on failure, and auto-finalizes in one turn. Validation: 21 edit/cc-role unit tests, module 5/5 through the real coder, live server 3/3, plus 55 chat route/endpoint/canary tests. [multi-file-coding-completion-capability.md](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) `verified`

- **BEP-2's practical remediation is no longer the Repo Prompt-style batch-vs-interleaved A/B.** The edit transaction is a third path that bypasses both the legacy REPL loop and the older batch-edit proposal, so Package J now treats J8 as an optional decision experiment: run it only if the answer would change whether `batch_edit_mode` is kept, retired, or scoped to large-repo/provenance/task-class cases. DCP-6 is likewise no longer blocked by the BEP read-loop; DCP-4 advisory attach is already wired/default-off, and only the DCP-6 replay/eval remains. [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [batched-edit-parallel-apply.md](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply), [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), [progress/2026-05-27](../progress/2026-05/2026-05-27.md) `verified`

### New Findings (2026-04-26 — Trinity deep-dive)

- **The lightweight-learned-coordinator-over-heterogeneous-pool thesis has direct prior art in Trinity (intake-474, ICLR 2026, Sakana AI).** Trinity is a 0.6B SLM (Qwen3-0.6B) + 10K-parameter linear head, trained with sep-CMA-ES against terminal binary task fitness, that picks `(LLM, role)` per turn from a pool of 7 LLMs and 3 roles {Thinker, Worker, Verifier}; multi-turn protocol up to K=5 with Verifier-acceptance termination. Achieves 86.2% on LiveCodeBench v6 and 21.9% mean relative-error reduction over the 2nd-best multi-agent baseline. Trinity is core to Sakana's commercial Sakana-Fugu product — open code release is unlikely. **Standing comparative context** for all EPYC orchestrator and routing work: even where our final architecture differs, Trinity attempts to build around the same thesis we are building around. Deep-dive: [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md). Spawned new handoffs [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) and [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md), plus tasks across `learned-routing-controller.md` Phase 4 + `decision-aware-routing.md` DAR-1.5 + `routing-and-optimization-index.md` P19. [intake-474, deep-dive] `verified`

- **Per-call role assignment (Thinker / Worker / Verifier) is an architectural axis orthogonal to model selection — and currently absent from our orchestrator.** Trinity's ablation evidence: removing the tri-role decomposition costs −5 to −8 points across all four benchmarks (LCB / Math500 / MMLU / RLPR); removing Thinker alone costs −6.0 on Math500 and −4.57 on RLPR. The tri-role lever is the second-largest empirical effect in the paper after feature-position. Our orchestrator collapses every dispatch to model-selection only; review/escalation lives at the pipeline layer outside the routing policy. Roles in our system today (`frontdoor`, `architect_general`, `coder`, `reviewer`, `worker`) are *attached to models* — a model permanently has a role. Trinity's insight is that role is a *per-turn property of the dispatch*, not of the model: the same Qwen-3-32B can be Thinker on turn 1, Worker on turn 3, Verifier on turn 5. New handoff `tri-role-coordinator-architecture.md` (TR-1..TR-5) isolates this architectural change so it can ship under any optimizer choice. [intake-474, tri-role-coordinator-architecture.md] `verified`

- **Pool-homogeneity caveat is layer-specific — the outer Claude-driven coordination layer is the closer Trinity match than the inner inference pool.** First-pass deep-dive analysis flagged that Trinity's 21.9% mean error reduction comes from a heterogeneous 7-LLM pool with massive quality variance (GPT-5 vs Gemma-3-27B), and our open-source-only inner inference pool is structurally narrower. User observation revised this: at the *outer coordination layer* (Claude Code, autopilot), Claude vs cheap-frontdoor vs specialist-coder is a wider quality gradient than the inner pool — closer to Trinity's regime. The deep-dive's revised reading is that *the outer layer is the closer Trinity analogue*, which led to a separate scoping handoff [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md). Phase OC-0 (scoping document only) is gated until tri-role + DAR + LRC Phase 4 land. [intake-474, deep-dive section 2.3] `verified`

### New Findings (2026-04-26 — pi-agent-core deep-dive)

- **pi-agent-core (intake-473) factors agent-runtime primitives more crisply than any other open-source TS framework surveyed.** Source-level review of `@mariozechner/pi-agent-core` (`badlogic/pi-mono/packages/agent`, 1,966 LOC src + 2,048 LOC tests, 80+ contributors, ~70 versions, **Armin Ronacher top-5**) identified five named primitives worth lifting into the EPYC orchestrator's vocabulary even before any code port: (1) **two-stage message pipeline** — `transformContext` runs every turn at the agent-message level (custom types in scope), `convertToLlm` filters and shapes into the LLM-strict `user|assistant|toolResult` payload; (2) **`beforeToolCall` / `afterToolCall` hooks** with field-replace-only semantics and per-call throw-isolation (a throw in `afterToolCall` becomes an error result for *that* tool, parallel batch continues, per CHANGELOG #3084); (3) **steering vs follow-up split** as two named queues with `one-at-a-time` (default backpressure) vs `all` (drain-everything) drain modes — exactly the "user typed mid-response" vs "user typed after response" distinction `repl-turn-efficiency` lacked vocabulary for; (4) **per-tool `executionMode` override** with batch-falls-back-to-sequential rule for mixing exclusive-access tools with concurrent ones; (5) **terminate-unanimous-batch** rule (early stop only fires when *every* tool result in the batch sets `terminate: true`) for clean early-exit semantics. The framework explicitly excludes built-in tools, memory tier, plan mode, and MCP — positioned as a *runtime layer* below a coding-agent harness. [pi-agent-core-stateful-ts-runtime.md, intake-473] `verified`

- **Initial intake-473 credibility/novelty/relevance scores were materially wrong from a README-only read.** Lesson: scoring credibility from README alone produced a 4-axis mis-estimate (credibility=null, novelty=low, relevance=low, "single-author indie") that source review revised to credibility=3, novelty=medium, relevance=medium, verdict=adopt_patterns. The README listed only Mario Zechner; `git shortlog` revealed 80+ contributors with 2,957 / 66 / 55 / 51 / 44 commits at the head of the distribution — the second-place is Helmut Januschka, third is Armin Ronacher (Flask, Sentry CTO). Captured as feedback memory `feedback_credibility_from_source_not_readme.md` — minimum credibility-scoring checks now require `git shortlog`, commit count, version cadence, CHANGELOG style, and test/source ratio before assigning the score for non-trivial repo entries. `verified`

- **EPYC's existing handoff vocabulary maps cleanly onto pi-agent-core's named primitives.** Cross-cutting integration into 6 active handoffs identified the existing pattern in each: `hermes-outer-shell` already needs the `streamFn` injection point + two-stage message pipeline (drop-in candidate for Package E streaming); the meta-harness completed ledger's code-mutation safety gates would compose more cleanly as `beforeToolCall`/`afterToolCall` middleware than the current inlined `dispatch_action()` checks; `repl-turn-efficiency`'s S3 contextual-suggestions feature flag is the same problem as the queue-mode switch but as an unnamed flag rather than a first-class API knob; `tool-output-compression`'s Phase 3d.4 "compressor 503/404 → main model" fallback story benefits directly from `afterToolCall`'s throw-isolation; `context-folding-progressive`'s fold-decision logic should factor onto the agent-message-level `transformContext` step rather than mixing with LLM-payload shaping. Naming + factoring lift, not a code port. [hermes-outer-shell.md, handoffs/completed/meta-harness-optimization.md, repl-turn-efficiency.md, tool-output-compression.md, context-folding-progressive.md, user-facing-harness-index.md — all 2026-04-26 updates] `external`

### New Findings (2026-04-21)

- **Memory Transfer Learning validates insight-level abstraction over trace-level memory.** MTL (arxiv:2604.14004, intake-425) empirically shows cross-domain memory transfer improves coding agent performance by +3.7% on average across 6 benchmarks, but only when memories use the "Insight" abstraction (title + description + generalizable content, no task-specific details). Concrete traces induce negative transfer due to specificity. Simple embedding retrieval (cosine on `text-embedding-3-small`) outperforms LLM reranking — validating our FAISS-based `strategy_store` approach. A 431-memory MTL set outperforms AgentKB's 5,899 memories by +1.7%, reinforcing that curated abstraction beats raw accumulation. The negative-transfer taxonomy (domain-mismatched anchoring, false validation confidence, misapplied best-practice transfer) is directly actionable for PromptForge mutation safety gates. Caveat (intake-426 follow-up): "Memory Transplants" ICLR 2026 Workshop finds architecture transfer is system-dependent and weaker solvers benefit most — the 3.7% gain may not hold for stronger models. [autopilot-continuous-optimization.md 2026-04-21 update, handoffs/completed/meta-harness-optimization.md 2026-04-21 update] `verified`

- **Claude Code design study is the strongest external validation of the meta-harness optimization thesis.** "Dive into Claude Code" (arxiv:2604.14228, intake-426) documents that 98.4% of agent complexity lives in operational infrastructure (permissions, context management, tool routing), not AI decision logic. This independently confirms the meta-harness-optimization completed ledger's core bet: harness engineering is the primary locus of agent capability improvement, not raw model capability. The paper's five-layer compaction pipeline (budget reduction → snip → microcompact → context collapse → auto-compact) is a concrete taxonomy for auditing coverage gaps against EPYC's L1-L5 compression tiers. Other extractable patterns: seven-mode permission system with ML-based safety classifier (93% approval rate, 40% auto-approve by 750 sessions); append-only JSONL session storage with sidechain files; the "observability-evaluation gap" framing (agents produce outputs but evaluating them is hard) identified as an open design direction. Caveat from Anthropic's own harness blog: "context anxiety" in Sonnet 4.5 made compaction alone insufficient — compaction silently discards provenance and context resets are sometimes needed. [handoffs/completed/meta-harness-optimization.md 2026-04-21 update, context-folding-progressive.md 2026-04-21 update] `external`

- **Claude Code 98.4% infrastructure / 1.6% AI logic is the strongest external validation of the meta-harness thesis.** The "Dive into Claude Code" analysis (arxiv:2604.14228, intake-426) quantifies that 98.4% of Claude Code's complexity is operational infrastructure (permissions, context management, tool routing) and only 1.6% is AI decision logic. This independently confirms the meta-harness-optimization completed ledger's core bet and the "Mismanaged Geniuses" hypothesis: harness engineering is the primary locus of agent capability improvement. [intake-426]

- **13 design principles mapped from 5 human values provide a principled design framework.** Claude Code traces implementation choices to 5 human values through 13 intermediate design principles. "Context as scarce resource" and "Minimal scaffolding, maximal harness" align directly with EPYC's architecture -- the orchestrator is a thin routing/escalation layer around heavy infrastructure (5-layer context management, 9 routing subsystems, 43+ feature flags). The comparison with OpenClaw shows deployment context (local CLI vs cloud IDE) drives architectural divergence from shared principles. [intake-426]

- **Memory Transfer Learning: insight-format design and a negative-transfer taxonomy inform PromptForge safety gates.** MTL (arxiv:2604.14004, intake-425) motivates retaining title, description, and generalized-content fields, while its three failure modes -- domain-mismatched anchoring, false validation confidence, and misapplied best-practice transfer -- remain directly actionable for PromptForge. Its reported transfer numbers are external observations, not EPYC measurements or a justification for strategy-store write-path policy. [intake-425]

### New Findings (2026-04-19)

- **Qwen-Agent's MCP singleton manager pattern fills an identified gap in EPYC tool extensibility.** Qwen-Agent (QwenLM/Qwen-Agent, intake-411) implements an `MCPManager` singleton managing MCP server connections in a background async event loop on a dedicated thread, with dynamic `BaseTool` subclass generation per discovered MCP tool, ping+auto-reconnect health checks, and atexit cleanup. The pattern gives MCP tools the same interface as native tools -- the agent loop does not distinguish between native and MCP-backed tools. This is the cleanest MCP integration pattern surveyed and directly applicable to our `tool_registry.py`. Implementation would create `src/tools/mcp_manager.py` (~200 LoC), register MCP tools alongside native tools, and gate access via `tool_policy.py`. Not urgent (current tool ecosystem is sufficient) but becomes relevant for MemPalace MCP (H-8) or other MCP-based tools. Updated verdict: `adopt_patterns`. [qwen-agent-framework-deep-dive.md](../research/deep-dives/qwen-agent-framework-deep-dive.md) `verified`

- **DeepPlanning benchmark provides the strongest empirical evidence for reasoning-mode routing.** DeepPlanning (arXiv:2601.18137, intake-412) is a 240-task planning benchmark with fully deterministic rule-based scoring across 26 models. The reasoning vs non-reasoning gap is the largest documented in the literature: GPT-5.2 gains +40.1pp overall (4.5% to 44.6%) and +34.6pp on travel case accuracy. Critically, reasoning mode achieves higher accuracy with *fewer* tool calls and *fewer* turns (Claude-4.5-Opus: 12.5 vs 16.9 turns, 72.9 vs 79.5 tool calls). The benchmark demonstrates that planning tasks benefit from reasoning far more than typical QA benchmarks -- adding a planning-complexity signal to the Category A classifier would improve routing decisions. The multi-granularity scoring architecture (8-dimension commonsense / composite / case-level binary) catches failure modes that single-metric scoring misses entirely: models scoring 85 composite can have 0% case accuracy. [deepplanning-agent-benchmark.md](../research/deep-dives/deepplanning-agent-benchmark.md) `external`

- **DeepPlanning's error taxonomy validates investment in global optimization over local reasoning.** Analysis of 140 failed trajectories shows global optimization failures dominate (101/80 travel, 52/60 shopping) -- agents gather correct information and satisfy local constraints but fail at maintaining global coherence (temporal overlaps, logical discontinuities between days, suboptimal combinatorial choices). This is the frontier capability separating 35% case accuracy from 0%. Implicit constraint failures (B2) are more common than explicit ones (B1), meaning models are better at following stated requirements than inferring unstated real-world constraints. [deepplanning-agent-benchmark.md](../research/deep-dives/deepplanning-agent-benchmark.md) `external`

### Findings (2026-04-17)

- **Observer-sidecar pattern: clean separation without context pollution.** claude-mem (intake-395) implements a tool-disabled LLM subprocess running alongside the primary session in an isolated cwd and sanitized env. It captures every PostToolUse event and emits structured XML `<observation>` records without any tool access of its own. The primary session never sees compaction work; the observer never sees user context. This is architecturally distinct from EPYC's current in-session compaction (which mutates the main session's summary). The sidecar doubles per-tool inference cost, so local adoption should pair it with a cheap local model as observer. AGPL-3.0 license blocks code vendoring; re-implement patterns in Python. [claude-mem-persistent-memory.md](../research/deep-dives/claude-mem-persistent-memory.md) `inferred`

- **Five sub-patterns from claude-mem are directly adoptable for in-flight handoffs.** (A) Observer-sidecar with env isolation and tool sandbox. (B) Mode-defined observation taxonomy in YAML rather than code-coupled enums — applies to `research/taxonomy.yaml`. (C) Batched-ID fetch MCP tool (`get_observations(ids=[...])`) that enforces filter-before-fetch at the schema level, not just in prompt instructions. (D) `<private>` tag with edge-layer stripping (ReDoS-guarded, applied to tool_input/output and user prompt) for user-controlled compaction exclusion. (E) Six-field `<summary>` schema on Stop hook (`request/investigated/learned/completed/next_steps/notes`) as an A/B candidate for Tier-2 consolidation. The 10x token-savings claim is an arithmetic ratio of description/detail sizes, not a measured end-to-end result; the "biomimetic" label for Endless Mode is marketing. [claude-mem-persistent-memory.md](../research/deep-dives/claude-mem-persistent-memory.md) `verified`

- **The L1 insight-index pattern (≤30 lines, always-in-context) is the highest-leverage pattern from GenericAgent for any memory-using agent.** GenericAgent (lsdefine/GenericAgent, intake-399) uses a hard-capped `global_mem_insight.txt` (≤30 lines by SOP rule) that is injected into every turn's system prompt. The file contains only keyword→filename pointers for L2/L3 memory files. This keeps the always-present memory overhead constant and minimal while still giving the LLM a lookup index. Promotion is entirely LLM-driven via `start_long_term_update`, which returns the memory SOP and instructs the LLM to `file_patch` appropriate tiers — no heuristic fires automatically. The "100-line loop / 9 atomic tools" headline is accounting framing; the honest core is ~2K LoC of Python. [genericagent-minimal-framework.md](../research/deep-dives/genericagent-minimal-framework.md) `verified`

- **Four additional GenericAgent patterns are worth borrowing for EPYC harness design.** (1) Content-in-reply-body for verbose tool outputs: `file_write` and `web_execute_js` script bodies go in the LLM's reply as markdown, not in tool-call JSON — keeps tool-arg payloads compact. (2) `no_tool` recovery handler: catches empty response, max-tokens truncation, and large-code-block-without-tool-call cases at the engine level, reducing silent turn waste. (3) Generator-based tool dispatch (`try_call_generator` + `yield from`) unifies streaming output and structured return without two code paths. (4) L4 session archiver: 12-hour cron compresses raw session logs into monthly zips with deduplication against an `all_histories.txt` roll-up. The remote `skill_search` service (Fudan University host) and unsandboxed `code_run` are not portable to EPYC. [genericagent-minimal-framework.md](../research/deep-dives/genericagent-minimal-framework.md) `verified`

- **The workflow event log (not Vercel's cloud runtime) is the portable durability primitive from open-agents.** vercel-labs/open-agents (intake-397) uses a Workflow SDK backed by a persistent event log: each step's `(step_id, input_hash, output)` is committed before the workflow proceeds. On reconnect, replay replays only the event log — tools already executed are not re-run. The key insight for EPYC: a SQLite WAL of `(run_id, step_id, args_hash) → output` tuples is approximately 200 lines of Python and directly addresses the reconnection-waste concern in `repl-turn-efficiency.md`. The "snapshot-based hibernate" framing at intake overstated what Vercel does — Vercel Sandbox snapshots are filesystem-only (no memory, no processes); E2B does real Firecracker memory+process hibernate but open-agents does not use it. CRIU is too fragile for Python processes holding HTTP sockets to llama-server. [vercel-open-agents-durable-workflow.md](../research/deep-dives/vercel-open-agents-durable-workflow.md) `verified`

- **The typed sandbox contract (explicit interface between LLM loop and execution environment) is directly applicable to the REPL.** open-agents' `Sandbox` interface (`exec/execDetached/readFile/writeFile`) decouples the agent from the execution backend. The current EPYC REPL lives inside the orchestrator process with no explicit `ExecutionEnvironment` protocol. Extracting one would make REPL backend swaps (in-process, subprocess-isolated, Docker, remote) one-adapter changes rather than cross-cutting edits. The `task(subagentType, task, instructions)` scoped-subagent pattern — where only a summary returns to the parent, internal tool calls isolated — is tighter than the current `_escalate()` signal and worth mirroring. The large-output-to-FS convention (`{ status, content_type, byte_count, file_path }`) from issue #781 generalizes across `web_fetch`, `web_search`, and `peek`. [vercel-open-agents-durable-workflow.md](../research/deep-dives/vercel-open-agents-durable-workflow.md) `verified`

- **The Gene-record schema from EvoMap/evolver is a governance upgrade for PromptForge mutation strategies.** Evolver (intake-394, GPL-3.0) ships a Gene record with 7 fields: `id, category (repair/optimize/innovate), signals_match[], preconditions[], strategy[], constraints (max_files, forbidden_paths[]), validation[]`. PromptForge's current `MUTATION_TYPES` is a flat string list at `prompt_forge.py:37`. Replacing it with a YAML Gene catalog adds per-strategy forbidden-path deny-lists, signal-matching semantics, and validation shell commands — roughly one day of work. Two additional patterns: (1) intent-mix presets (balanced/innovate/harden/repair weights for mutation-type sampling) that extend the existing species-budget rebalancing; (2) EvolutionEvent log field alignment (`intent, gene_id, parent_event_id, blast_radius, validation_result`) for `experiment_journal.jsonl`. Evolver's algorithmic core (signal-extraction + template-prompt + validate) is strictly below PromptForge+GEPA. Do not adopt the Hub, A2A protocol, skillPublisher, or `.integrity`/`shield.js`/`deviceId.js` layers. GPL-3.0 and partially obfuscated code prevent vendoring. [evomap-evolver-gep-protocol.md](../research/deep-dives/evomap-evolver-gep-protocol.md) `verified`

- **EvoMap's public dispute with Nous/Hermes has no technical merit but creates reputational coupling risk.** EvoMap accused Hermes Agent of architectural copying (Apr 2026). Nous/Teknium rebutted with timeline evidence (Hermes predates Evolver by 6 months) and noted that Hermes uses GEPA (ICLR 2026 Oral, unrelated to GEP). The allegation is undone by the GEP-vs-GEPA confusion. EPYC's adoption of Gene-schema ideas only (not the Hub or runtime) avoids any reputational coupling. [evomap-evolver-gep-protocol.md](../research/deep-dives/evomap-evolver-gep-protocol.md) `external`

- **A cross-cutting pattern across all four deep dives: progressive disclosure with enforced filter-before-fetch.** claude-mem's `search → timeline → get_observations(ids=[...])`, GenericAgent's L1 keyword index before L2/L3 file reads, open-agents' compact tool-result summary before full payload read via `readFile`, and Evolver's signal-match before gene selection all implement the same discipline: expose a cheap index first, force an explicit narrowing step, then allow full-detail retrieval by ID/path. None of these systems implement this as a hard enforcement at the storage layer (all are convention-based), but the pattern is consistent enough that EPYC should standardize it as a naming convention: `peek_*` for index queries, `get_*` for detail fetch by ID. [claude-mem-persistent-memory.md, genericagent-minimal-framework.md, vercel-open-agents-durable-workflow.md, evomap-evolver-gep-protocol.md](../research/deep-dives/) `inferred`

### Prior Findings

- **Cost governance is the largest identified gap.** Paperclip's three-tier model (visibility via real-time dashboards, soft alerts at configurable thresholds, hard ceiling with atomic auto-pause when `spentMonthlyCents >= budgetMonthlyCents`) is directly adoptable. Cost events track provider, model, input/output tokens, cost in cents, and full goal ancestry for attribution. The orchestrator currently tracks token usage but has no budget enforcement, no per-request cost attribution, and no auto-throttle. For CPU inference, cost maps to wall-clock compute time per NUMA node rather than API billing, so per-role time budgets may be more appropriate than per-token budgets. [agent-architectures-paperclip-agentrxiv.md](../research/deep-dives/agent-architectures-paperclip-agentrxiv.md)

- **LangGraph's checkpoint granularity enables time-travel debugging that our resume_tokens cannot match.** Our system captures ~10 fields in <500 bytes at resume points; LangGraph checkpoints full state at every node transition with pluggable backends (Postgres, Redis, in-memory). If a worker produces bad output at turn 3 that cascades to a coder failure at turn 7, we cannot replay from turn 3 with a different approach. The incremental recommendation: log TaskState snapshots at each node transition (~50 lines in persistence.py) for post-hoc debugging without full migration. [langgraph-ecosystem-comparison.md](../research/deep-dives/langgraph-ecosystem-comparison.md)

- **The orchestrator's domain-specific features are substantially more sophisticated than any surveyed framework.** LangGraph offers basic message trimming and manual lambda routing; Paperclip has no context management or learned routing; AgentRxiv operates on fixed-format LaTeX with no quality control. EPYC's 5-layer context management, MemRL learned routing, error taxonomy with 3-tier escalation ladder, think-harder ROI regulation, and 43+ feature flags with live toggle represent production-hardened capabilities that no framework provides out of the box. [langgraph-ecosystem-comparison.md](../research/deep-dives/langgraph-ecosystem-comparison.md)

- **OpenGauss's tool-pair sanitization solves a critical context compression bug.** When context is compressed, orphaned tool calls (call without result) or orphaned tool results (result without call) cause API rejections and can break downstream processing. OpenGauss's `_sanitize_tool_pairs()` pattern -- stub results for orphaned calls, removal of orphaned results -- with protected-zone parameters (first 3 + last 4 turns preserved, 50% trigger, ~2500 token summary target) is directly portable to session_log.py. [opengauss-architecture-analysis.md](../research/deep-dives/opengauss-architecture-analysis.md)

- **Paperclip's request depth tracking prevents infinite escalation loops.** A simple integer `requestDepth` counter on issues tracks delegation hops. When Agent A creates a task for Agent B, depth increments. This is trivially adoptable as an `escalation_depth` field on EscalationContext (~2 hours). Our escalation chain currently has no depth counter. [agent-architectures-paperclip-agentrxiv.md](../research/deep-dives/agent-architectures-paperclip-agentrxiv.md)

- **Meta-harness optimization shows execution trace feedback provides +15 points over score-only feedback** for automated harness optimization (34.6% median accuracy with scores only, 50.0% with full filesystem access to traces). This is implemented as Tier 1 in the autopilot: inference_tap.log traces are fed back to PromptForge's mutation step. Tier 2 extends the search space to Python orchestration code (not just prompt templates), with an allowlist of 4 mutable files and ast.parse() syntax validation. [intake-244, handoffs/completed/meta-harness-optimization.md]

- **Plaintext `inference_tap.log` is not safe for per-request correlation; the structured `inference_tap_events.jsonl` stream is.** The TapWriter (`src/runtime/inference_tap.py`) writes header / prompt / chunks / timings under separate per-append locks, so concurrent requests can interleave into syntactically-valid but cross-contaminated sections (observed 2026-05-30: `chat-83123001` routed to frontdoor displayed as `role=worker_explore` with another task's response after substring-based plaintext fallback). The structured JSONL stream is fcntl-locked and keyed by `request_id` + `task_id`, and is the correct source for any consumer that needs deterministic prompt↔response pairing. Eval scoring is unaffected because `seeding_eval._build_role_result` scores `resp["answer"]` from the orchestrator HTTP JSON, not the tap log — but residual consumers (PromptForge `last_traces`, Claude debugger byte-range inlines, `scripts/analysis/mine_repl_patterns.py`) still read raw plaintext and should migrate. [progress/2026-05/2026-05-30.md, epyc-orchestrator `7e9e441`]

- **Reasoning chain compression is an active research front with direct CPU inference applicability.** FlowSteer (intake-126) uses nonlinear activation steering to transform verbose reasoning into concise chains with input-dependent control enabling per-request reasoning budget allocation. S3-CoT (intake-125) uses self-sampled succinct reasoning via activation steering with no teacher model required. Both address the fundamental tension on CPU inference: thorough reasoning burns scarce tokens in constrained 8K-32K context windows. [intake-125, intake-126]

- **REPL tool invocations hurt accuracy on 7/10 evaluation suites** (the "Omega problem"). Direct mode outperforms REPL on agentic (-54pp), coder (-44pp), and general (-26pp) suites. Only hotpotqa (+12pp) and gpqa (+6pp) benefit from tool use. This motivates both prompt-side fixes (tighter tool-use policy) and structural fixes (frecency discovery, combined operations, contextual suggestions) to make each tool invocation more valuable. [repl-turn-efficiency.md handoff]

- **CoT reasoning expands factual recall but introduces hallucination risks.** Two mechanisms drive recall improvement: computational buffer (extra forward passes) and factual priming (semantic associations). However, generative self-retrieval creates fabricated intermediate facts that propagate through the reasoning chain. This informs the factual-risk scorer design: high-risk factual queries should route to larger models with better parametric knowledge. [intake-103](https://arxiv.org/abs/2603.09906)

- **Agentic Critical Training (ACT) shows RL-based self-reflection outperforms imitation by +5.07 points** and transfers across model sizes (4B trained with 8B trajectories reaches 92.14% on ALFWorld). ACT also improves general reasoning (MATH-500 87.73%) without reasoning-specific training data. This validates the autopilot's approach of using GRPO-based training for routing model improvement. [intake-106](https://arxiv.org/abs/2603.08706)

- **Agent context files have a measured cost in the cited study; their success effects are version- and arm-specific.** The current arXiv v3 reports no significant success effect for LLM-generated files (p=.87 on SWE-bench; p=.37 on CTXbench). Developer-written files have an author-reported +2.4% average resolution-rate difference versus no file (p=.21, not significant); this is the authors' percentage unit, not a percentage-point conversion (`intake-272#00`). The cost result is separate: LLM-generated files raise cost by 20% and 23%, while developer-written files raise CTXbench cost by about 19%; p=.0126 is the cost comparison (`intake-272#01`). These are source results, not an EPYC measurement. The thin-map architecture remains a hypothesis for local validation via instruction-token tracking (AP-16). [intake-272#00](https://arxiv.org/abs/2602.11988), [intake-272#01](https://arxiv.org/abs/2602.11988)

- **Harness engineering, not model capability, is the primary performance differentiator.** The "Skill Issue" practitioner study (intake-271) showed ~28 rank positions on TerminalBench-2 from harness changes alone on the same Opus model. The "Mismanaged Geniuses" hypothesis (intake-312) extends this: frontier LLMs are already superhuman on hardest exams (IMO, IOI), and the bottleneck is orchestration, not model power. A 4B RLM achieved 100% on MRCRv2 via composition. [intake-271, intake-312]

## 2026-06-15 Update — Edit Transactions Beat Tool Choreography

- **One-shot edit transactions are now the practical fix for multi-file coding.** The BEP-2 follow-up showed that the deployed coder role solved the scratch tasks directly when asked for full-file replacements, so the old read→peek→edit→FINAL REPL choreography is no longer the blocker; it is now an optional decision experiment. Sources: [multi-file-coding-completion-capability.md](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability), [batched-edit-parallel-apply.md](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply), [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract).
- **The agent stack is moving toward explicit interaction kinds rather than looser prompt discipline.** The security-review skill scaffold, along with the edit-transaction path, shows the direction of travel: bounded tool surfaces, explicit contracts, and reviewable outputs instead of open-ended tool choreography. Source: [security-review-skill.md](../handoffs/completed/security-review-skill.md).
- **The same pattern applies to broader delegation surfaces.** The architectural lesson is to treat complex interactions as typed primitives first and only then choose the transport or UI, because the hidden cost is usually in the protocol, not the model. Source: [user-facing-harness-index.md](../handoffs/active/user-facing-harness-index.md).

## Actionable for EPYC

### High Priority
1. **Add cost event logging to the inference path** -- per-role/per-request cost tracking with configurable monthly budgets per model tier. Auto-degrade to cheaper model rather than hard-stop when budget exceeded. Effort: ~2 days. Source: Paperclip cost governance model.
2. **Port tool-pair sanitization** from OpenGauss's `context_compressor.py` into session_log.py. Critical for context compression reliability. Effort: ~4 hours.
3. **Continue AR-3 autopilot run** with GEPA integration, short-term memory, and self-criticism loop. All infrastructure is implemented and verified. State at trial_counter=46.
4. **Upgrade PromptForge mutation strategy catalog to Gene-record YAML schema** -- replace flat `MUTATION_TYPES` list (`prompt_forge.py:37`) with per-strategy records adding `signals_match`, `preconditions`, `constraints.forbidden_paths`, and `validation` fields. Effort: ~1 day. Source: EvoMap/evolver Gene schema.
5. **Add `<private>` tag stripping to session compaction** -- strip `<private>...</private>` blocks before persisting to session log and before feeding to Tier-2 summarizer. ~30 lines in Python. Pair with `context-folding-progressive.md` Phase 2d forgetting-policy work. Source: claude-mem.

### Medium Priority
6. **Add escalation depth counter** to EscalationContext -- increment on each escalation, hard cap at configurable max (e.g., 3). Effort: ~2 hours.
7. **Thread request_id through all cost events** for per-request cost attribution. Effort: ~4 hours.
8. **Instruction token budget tracking** (AP-16) -- count tokens in all loaded .md templates, alert if ratio > 20%. Prerequisite for structural pruning experiments.
9. **State history snapshots at node transitions** for post-hoc debugging (~50 lines in persistence.py).
10. **Address the Omega problem** -- REPL turns hurting accuracy on 7/10 suites requires both prompt-side (tighter tool policy) and structural (frecency, combined ops) interventions.
11. **Implement SQLite-backed workflow event log for REPL turn reconnection** -- `(run_id, step_id, args_hash) → output` WAL (~200 lines Python), wrap REPL tool calls, replay on reconnect. Directly addresses wasted-turn-on-reconnect in `repl-turn-efficiency.md`. Source: open-agents/Vercel Workflow SDK pattern.
12. **Extract `ExecutionEnvironment` protocol from `repl_environment/`** -- explicit typed interface (`exec, read_file, write_file, grep, code_search, list_dir, peek, web_fetch`) decouples LLM loop from execution backend. Makes REPL backend swaps one-adapter changes. Source: open-agents Sandbox interface.
13. **Standardize L1-style insight index for any memory-using agent** -- hard-cap an always-injected index file at ≤30 lines with keyword→filename pointers. Prevents always-present memory overhead from growing unboundedly. Source: GenericAgent L1 pattern.
14. **A/B test six-field `<summary>` schema for Tier-2 consolidation** -- compare current freeform Tier-2 against the `request/investigated/learned/completed/next_steps/notes` schema from claude-mem on retention@compression metric. Add as Phase 2a candidate in `context-folding-progressive.md`.
15. **Add `no_tool` recovery handler at engine level** -- catch empty response, max-tokens truncation, and large-code-block-without-tool-call at harness level rather than relying on model self-correction. Source: GenericAgent `do_no_tool`.
16. **Add per-strategy intent-mix preset to PromptForge** -- `balanced/innovate/harden/repair` presets that bias mutation-type sampling distribution per session, extending existing species-budget rebalancing. Source: EvoMap evolver strategy presets.

### Deferred
17. **LangGraph migration assessment** -- strongest argument is subgraph composition for heterogeneous agent types, but migration cost is high. Recommended: hybrid approach, building new capabilities as LangGraph subgraphs alongside existing graph.
18. **Approval gates before production deployment** -- adopt Paperclip's board approval pattern for autopilot configuration changes affecting live traffic.
19. **Agent Protocol / ACP naming alignment** -- align API naming with Runs/Threads/Store standard for future interop. ACP (OpenGauss) extends Agent Protocol with session forking and structured callbacks.
20. **Multi-backend abstraction** -- OpenGauss's `ManagedWorkflowSpec` pattern shows how to abstract over multiple backends (llama-server, vLLM, TGI) with per-backend config generation.
21. **Scoped subagent contract mirroring open-agents `task` tool** -- typed `(subagentType, task, instructions)` with enforced summary-only return to parent. Tighter than current `_escalate()` string-based delegation.
22. **Mode-defined observation taxonomy for research/taxonomy.yaml** -- make observation-type categories YAML-configurable per project/session rather than code-coupled, following claude-mem's `plugin/modes/*.json` pattern.

## Open Questions

- Should the orchestrator migrate to LangGraph or evolve pydantic_graph incrementally? The subgraph composition argument is strong, but 180+ state fields, 120+ tests, and deep domain-specific features create migration risk. The recommended path is hybrid: build new capabilities as LangGraph subgraphs alongside the existing graph.
- What is the right cost model for CPU inference? Paperclip's per-token pricing assumes API billing. For local inference, cost maps to wall-clock compute time per NUMA node. Per-role time budgets may be more appropriate than per-token budgets.
- How should cross-layer preferences propagate in the Hermes outer shell architecture? User preferences expressed to Hermes reach the orchestrator as text in the prompt unless deterministic override flags (`routing_override`, `max_escalation`, `force_model`) are used via API parameters.
- Can a 32B local model do diagnostic reasoning from execution traces, or does this require Opus-class capability? The Meta-Harness paper only tested Opus.
- How does reasoning chain compression (FlowSteer, S3-CoT) interact with speculative decoding acceptance rates? Shorter reasoning chains may change the distribution of draft token acceptance.
- What is the optimal balance between tool availability and the Omega problem? 7/10 suites perform worse with REPL tools, but some tasks genuinely need them.
- Should EPYC adopt the observer-sidecar pattern for context compaction, or remain with in-session compaction? Sidecar avoids polluting main-session attention but doubles per-tool inference cost. Only viable if a cheap local model can serve as observer. (New — 2026-04-17, source: claude-mem deep dive)
- What is the right granularity for the REPL workflow event log? Tool-call level (every exec, file op) matches open-agents' step model but generates significant write volume. Turn-level is cheaper but loses reconnection fidelity within a multi-step turn. (New — 2026-04-17, source: open-agents deep dive)
- Does skill crystallization need automatic heuristics to trigger, or is LLM-prompted discipline sufficient at EPYC's task volume? GenericAgent has no automatic trigger; all promotion is LLM-driven. At higher task volume (autopilot overnight runs), LLM-directed promotion may be insufficient without a frequency-based or quality-gated trigger. (New — 2026-04-17, source: GenericAgent deep dive)
- Is a cost-aware capable→cheaper-worker delegation mode worth adding to `chat_delegation.py`, and what is the right cost model? OpenRouter's subagent (intake-705) frames delegation *downward* (capable model pays input-only tokens to hand a subtask to a cheaper worker under a per-request task cap). On CPU inference, "cost" is wall-clock compute per NUMA node, so the gate is whether the worker's faster decode plus the architect's avoided output tokens nets positive against the extra round-trip — open until measured. (New — 2026-06-20, source: intake-705)
- Should the placeholder-credential egress-proxy pattern (Centaur, intake-696) be implemented for EPYC's outbound tool calls (web_research, future API tools), or is single-host single-user trust sufficient to make it not worth the mitmproxy-style infrastructure? The defense is real (prompt-injection exfil leaks only placeholders) but the threat model on a single-user box is narrow. (New — 2026-06-20, source: intake-696)
- Does the shipped W7 game layer give the self-optimizer-integrity guarantee *by construction* — refuted narratives cannot re-inject and gaming is structurally impossible — or only by after-the-fact alarm? W6 being "clear" (`gaming_alarm=false`) today may mean the mechanism is solved or merely re-based; the guarantee, not the mechanism, is the open question. (New — 2026-07-02, source: fable5-architecture-review-2.md §2/§4A)
- Is the W5 `core_v2` calibration no-go (33/40, "do not promote" since 2026-06-15) the instrument correctly rejecting a mis-specified objective, or a mis-built instrument? The system built to *be* the product will not certify itself. (New — 2026-07-02, source: fable5-architecture-review-2.md §2)
- Is A/B/C the right decomposition for heterogeneous CPU+GPU serving on the MI210, or is the discriminating axis something else (prefill/decode disaggregation, KV-offload-primary when the KV cache rather than weights is the memory pressure, batch-regime, or a fourth family)? And is α(drafter→target) — still unmeasured — the correct single decisive experiment to run before pouring concrete into any GPU path? (New — 2026-07-02, source: fable5-architecture-review-2.md §4B)
- Should autopilot's ParetoArchive gain a bounded open-ended stepping-stone lane (DGM-style keep-diversity-sampled-dominated-configs) to escape local optima, given that our current policy intentionally prunes dominated configs — and should any species/meta-optimizer code become self-mutable (DGM self-referential rewrite) on a single-host box that cannot run concurrent inference? (New — 2026-07-02, source: intake-772#record)
- Can the DeepSeek-V4-Pro 0→80% frozen-model harness-evolution result (intake-753) be reproduced with a *local* proposer instead of Opus, given that the paper — like the original Meta-Harness — only tested an Opus-class proposer? The code>prompt transfer finding suggests deterministic-code mutations may be robust to a weaker proposer, but this is unmeasured. (New — 2026-07-02, source: intake-753)

## Related Categories

- [Routing Intelligence](routing-intelligence.md) -- MemRL learned routing is the core input classifier for agent role selection
- [Memory Augmented](memory-augmented.md) -- episodic, strategy, and skill memory stores that inform routing decisions
- [Autonomous Research](autonomous-research.md) -- the autopilot system that continuously optimizes agent configuration
- [Tool Implementation](tool-implementation.md) -- GitNexus codebase intelligence for coding agent context
- [Context Management](context-management.md) -- 5-layer context pipeline is a core architectural subsystem
- [Speculative Decoding](speculative-decoding.md) -- α(drafter→target) is the decisive gate for the MI210 CPU+GPU speculative-sidecar serving family
- [Hardware Optimization](hardware-optimization.md) -- heterogeneous CPU+GPU (EPYC + MI210/gfx90a) substrate underpins the 2026-07-02 serving-architecture co-lead

## Source References

- [Paperclip & AgentRxiv deep dive](../research/deep-dives/agent-architectures-paperclip-agentrxiv.md) -- cost governance model (3-tier enforcement), ticket system with atomic checkout, shared knowledge accumulation, request depth tracking, heartbeat-driven invocation
- [LangGraph ecosystem comparison](../research/deep-dives/langgraph-ecosystem-comparison.md) -- checkpoint granularity gap, subgraph composition need, interrupt() flexibility, state immutability + reducers, domain advantages assessment (EPYC leads in 7 categories)
- [OpenGauss architecture analysis](../research/deep-dives/opengauss-architecture-analysis.md) -- tool-pair sanitization, protected-zone context compression, multi-backend abstraction, ACP server, prompt injection scanning, session analytics, trajectory export
- [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11) -- supervisor/death ledger, startup attestation, loop supervision, REPL/tool compatibility layer
- [progress 2026-07-11](../progress/2026-07/2026-07-11.md) -- wrap-up checkpoint for landed docs-only changes and verification results
- [intake-103](https://arxiv.org/abs/2603.09906) Thinking to Recall -- CoT reasoning expands factual recall via computational buffer and factual priming; hallucination risk from generative self-retrieval
- [intake-105](https://arxiv.org/abs/2603.08640) PostTrainBench -- agents can surpass official baselines in targeted scenarios (BFCL 89% vs 67%) but substantially underperform on general post-training (23.2% vs 51.1%)
- [intake-106](https://arxiv.org/abs/2603.08706) Agentic Critical Training -- GRPO-based self-reflection for quality-aware agents; transfers across model sizes
- [intake-115](https://github.com/paperclipai/paperclip) Paperclip -- org-chart multi-agent orchestration with cost governance (~23k GitHub stars)
- Hermes Agent: [pinned session-search implementation](https://github.com/NousResearch/hermes-agent/blob/369cc6b07f26f4454f56555f1001ea9eb7d8d948/tools/session_search_tool.py#L1-L12) returns database messages without LLM calls; [background review](https://github.com/NousResearch/hermes-agent/blob/369cc6b07f26f4454f56555f1001ea9eb7d8d948/agent/background_review.py#L1-L12) proposes memory/skill updates. These are implementation examples, not validation of our outer-shell architecture or evidence of improved outcomes. The corrected intake-117#record documents the superseded summary.
- [intake-120](https://openai.com/index/reasoning-models-chain-of-thought-controllability/) Reasoning Models Struggle to Control CoT -- 0.1-15.4% controllability, lower controllability correlates with higher monitorability
- [intake-125](https://arxiv.org/abs/2602.01982) S3-CoT -- self-sampled succinct reasoning via activation steering, no teacher model
- [intake-126](https://arxiv.org/abs/2602.05539) FlowSteer -- nonlinear activation steering for concise reasoning with input-dependent per-request budget
- [intake-131](https://arxiv.org/abs/2503.18102) AgentRxiv -- collaborative autonomous research, shared preprint server, 13.7% improvement on MATH-500
- [intake-133](https://arxiv.org/abs/2603.08462) Reasoning as Compression -- information bottleneck view of budget forcing; theoretical grounding for think-harder ROI
- [intake-271](https://www.humanlayer.dev/blog/skill-issue-harness-engineering-for-coding-agents) Skill Issue -- harness engineering drives ~28 rank positions on TerminalBench-2
- [intake-272#00](https://arxiv.org/abs/2602.11988) Evaluating AGENTS.md (current arXiv v3): developer-written files show an author-reported +2.4% average resolution-rate difference (p=.21, not significant; authored percent, not a percentage-point conversion). [intake-272#01](https://arxiv.org/abs/2602.11988) separately reports cost increases of 20% and 23% for LLM-generated files and about 19% for developer-written files. The earlier v2 reading remains dated entry history.
- [intake-312](https://alexzhang13.github.io/blog/2026/mgh/) Mismanaged Geniuses Hypothesis -- orchestration, not model power, is the bottleneck; 4B RLM achieves 100% MRCRv2
- [meta-harness-optimization.md](../handoffs/completed/meta-harness-optimization.md) -- execution trace feedback (+15pts), code mutation search space, GEPA integration
- [repl-turn-efficiency.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency) -- Omega problem (7/10 suites worse with REPL), frecency discovery, combined operations
- [tool-output-compression.md](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) -- 7-handler output compression, 60-90% token reduction per tool output
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- 4-species architecture, safety gates, evolution manager, GEPA optimizer
- [claude-code-local-constellation-routing.md](../handoffs/archived/claude-code-local-constellation-routing.md) -- MCP tool delegation, deterministic routing overrides
- [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md) -- two-layer architecture with deterministic routing override flags, cross-layer preference propagation; 2026-04-17 update cross-references open-agents intake-397
- [claude-mem-persistent-memory.md](../research/deep-dives/claude-mem-persistent-memory.md) -- observer-sidecar pattern, 7-hook lifecycle taxonomy, structured XML observation schema with mode-defined taxonomy, `<private>` tag edge-layer stripping, six-field Stop-hook summary schema, batched-ID MCP tool for progressive disclosure; AGPL-3.0, no code adoption
- [genericagent-minimal-framework.md](../research/deep-dives/genericagent-minimal-framework.md) -- L0-L4 flat-file memory taxonomy, L1 ≤30-line always-in-context insight index, content-in-reply-body tool pattern, `no_tool` recovery handler, generator-based tool dispatch, L4 session archiver cron, LLM-driven promotion via SOP discipline; no sandbox, CN-market-first, not portable wholesale
- [vercel-open-agents-durable-workflow.md](../research/deep-dives/vercel-open-agents-durable-workflow.md) -- workflow event log for durable reconnect (portable pattern), typed Sandbox interface (exec/execDetached/read/write), scoped `task` subagent contract with summary-only return, large-output-to-FS convention; Vercel Sandbox is FS-only snapshot not memory hibernate, CRIU not viable for REPL with llama-server sockets
- [evomap-evolver-gep-protocol.md](../research/deep-dives/evomap-evolver-gep-protocol.md) -- Gene-record schema for mutation governance (signals_match/preconditions/strategy/constraints/validation), per-strategy forbidden-path deny-list, intent-mix strategy presets, EvolutionEvent log field alignment; no empirical benchmarks, partially obfuscated code, GPL-3.0, Hub invite-gated and unreliable; EvoMap/Hermes dispute has no technical merit
- [qwen-agent-framework-deep-dive.md](../research/deep-dives/qwen-agent-framework-deep-dive.md) -- intake-411, MCP singleton manager pattern (dynamic BaseTool subclass per tool, ping+reconnect, background async thread), Nous function-calling template (parallel `<tool_call>` XML), Reciprocal Rank Fusion hybrid search (`1/(rank+1+60)`), ParallelDocQA map-reduce, Router (LLM-driven selection, naive vs our learned routing); verdict: adopt_patterns (MCP integration model, RRF formula, DeepPlanning eval methodology)
- [deepplanning-agent-benchmark.md](../research/deep-dives/deepplanning-agent-benchmark.md) -- intake-412, 240-task planning benchmark with rule-based deterministic scoring, 26-model leaderboard, reasoning-mode gap data (+7.6pp to +40.1pp), multi-granularity scoring (dimension/composite/case), error taxonomy (global optimization dominant), reverse-generation solvability guarantee; verdict: adopt_patterns (multi-granularity scoring, planning-complexity signal, reverse-generation for PromptForge)
- [intake-418](https://arxiv.org/abs/2604.08224) Externalization in LLM Agents -- survey: three-dimensional externalization model (memory/skills/protocols), weights→context→harness era progression, self-evolving harness search; validates meta-harness optimization thesis (worth_investigating)
- [hcc-cognitive-accumulation-autopilot.md](../research/deep-dives/hcc-cognitive-accumulation-autopilot.md) -- intake-413, L1/L2/L3 tiered knowledge distillation maps to AutoPilot memory hierarchy (STM≈L1, missing L2, strategy_store≈flat L3); proposes knowledge_distiller.py for tier promotion; P14 AP-28–31 (adopt_patterns)
- [token-savior-extractable-patterns.md](../research/deep-dives/token-savior-extractable-patterns.md) -- intake-414, four extractable patterns for strategy_store.py: RRF hybrid retrieval, content-hash staleness, MDL convention promotion, progressive disclosure; priority: staleness > RRF > disclosure > MDL (adopt_patterns)
- [autopilot-iteration-strategy-synthesis.md](../research/deep-dives/autopilot-iteration-strategy-synthesis.md) -- synthesizes intake-413/414/415 into 4-phase AutoPilot improvement: (1) strategy memory upgrade ~200 LoC, (2) knowledge distillation ~300 LoC, (3) context budget ~150 LoC, (4) mutation knowledge graph ~200 LoC
- [intake-425](https://arxiv.org/abs/2604.14004) Memory Transfer Learning -- insight format (title/description/generalized_content) transfers best; negative transfer taxonomy (3 failure modes) for PromptForge safety gates; 431 curated memories beat 5,899 raw. Its task-agnostic comparison is external-paper evidence, not an EPYC measurement or a strategy-store write-path justification.
- [intake-426](https://arxiv.org/abs/2604.14228) Dive into Claude Code -- 98.4% infrastructure / 1.6% AI logic; 13 design principles from 5 human values; "Context as scarce resource" and "Minimal scaffolding, maximal harness" principles; ML permission classifier (anti-gaming); graduated trust model
- [hermes-agent v2026.4.23 release deep-dive](../research/deep-dives/hermes-agent-v2026-4-23-release.md) -- 2026-04-24: major upstream release (1,556 commits / 761 PRs / 29 contributors since v0.9.0). Key portable patterns: orchestrator-role subagents with cross-agent file-state coordination, `/steer` mid-run course correction without turn termination, **compressor anti-thrashing** (prevents compress→uncompress→re-compress oscillation already observed in our Phase 2b monitoring), language-aware collapse, fallback-to-main-model chain on 503/404, expanded plugin surface (slash-command registration, `pre_tool_call` veto, `transform_tool_result` hooks, namespaced bundles), transport abstraction. **Important finding**: `/mnt/raid0/llm/hermes-agent` is NOT a fork — tracks upstream cleanly with only an untracked `HERMES.md`. Recommendation: bump pin (`git checkout v2026.4.23`) rather than rebase. Tracked at `user-facing-harness-index.md` P2.6.
- [intake-454](https://github.com/NousResearch/hermes-agent/releases/tag/v2026.4.23) hermes-agent v2026.4.23 (v0.11.0) -- 2026-04-23 release; Ink TUI rewrite (React + Python JSON-RPC), Project/strict execution modes for code-exec safety, auto-prune sessions + state.db VACUUM at startup, 12 MCP improvements (timeout, status, tool-call forwarding, CDP raw passthrough), 5 new transports (Gemini CLI OAuth, NIM, ai-gateway, etc.).
- [Venice skills cross-runtime authoring deep-dive](../research/deep-dives/veniceai-skills-cross-runtime-authoring.md) -- 2026-04-24: `veniceai/skills` documents Hermes as a first-class target runtime (`$HERMES_OPTIONAL_SKILLS_DIR` / `~/.hermes/skills/`). Three portable patterns: `sync_from_swagger.py` OpenAPI→SKILL.md drift-detection (nightly CI), ≤500-line authoring rubric (short lead → endpoint table → curl + SDK example → gotchas), one-skill-per-API-surface decomposition. Concrete drift-detector gap identified in our `scripts/hermes/skills/` ↔ `OpenAIChatRequest.x_*` surface. Tracked at `hermes-outer-shell.md` Skills authoring rubric subsection.
- [intake-450](https://github.com/veniceai/skills) veniceai/skills -- canonical reference implementation of cross-runtime SKILL.md (Claude Code + Codex + OpenCode + Hermes + Cursor + Cline). MIT licensed.
- [pi-agent-core deep-dive](../research/deep-dives/pi-agent-core-stateful-ts-runtime.md) -- 2026-04-26: source-level review of `@mariozechner/pi-agent-core` (`badlogic/pi-mono/packages/agent`). 5 named primitives worth lifting into EPYC orchestrator vocabulary: two-stage message pipeline (`transformContext` + `convertToLlm`), `beforeToolCall`/`afterToolCall` hooks with field-replace + throw-isolation, steering-vs-follow-up split with `one-at-a-time`/`all` queue modes, per-tool `executionMode` override + batch fallback, terminate-unanimous-batch rule. 80+ contributors (Armin Ronacher top-5), 3,805 commits, formal CHANGELOG with `closes #N`, ~1:1 test/src ratio. Initial intake mis-estimated credibility from README alone — captured as feedback memory.
- [intake-473](https://github.com/badlogic/pi-mono/tree/main/packages/agent) `@mariozechner/pi-agent-core` — Stateful TypeScript Agent Runtime. Verdict: `adopt_patterns`. 6 handoffs updated 2026-04-26 with pattern lifts.
- [intake-474](https://arxiv.org/abs/2512.04695) TRINITY: An Evolved LLM Coordinator (ICLR 2026, Sakana AI). Verdict: `new_opportunity`. **Standing comparative context** for all orchestrator/routing work. Spawned [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) and [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md), plus tasks across `learned-routing-controller.md` Phase 4 + `decision-aware-routing.md` DAR-1.5 + `routing-and-optimization-index.md` P19.
- [Trinity deep-dive](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md) — methodology cross-check vs our stack, portable-vs-not split, replication budget estimate, 9 refined recommended actions.
- [intake-498](https://arxiv.org/abs/2604.22748) Agentic World Modeling: Foundations, Capabilities, Laws, and Beyond (Chu et al., 42 authors HKUST/NUS/Oxford/CUHK/NTU/HKU/UW; cs.AI 2026-04-24). Survey introducing **Levels × Laws** taxonomy: capability levels L1 Predictor / L2 Simulator / L3 Evolver × four governing-law regimes physical/digital/social/scientific. Synthesizes 400+ works, 100+ representative systems. Verdict: `adopt_patterns` (vocabulary + four-principle rubric, NOT full framework). EPYC stack mapping: autopilot = L3-Evolver / Digital, agent-world ETD = L2-Simulator → L3-Evolver bridge / Digital, meta-harness = L3-Evolver / Digital, q-scorer = L1-Predictor / Digital. Section 5.4 governance recipe (regression / robustness / rollback / canary gates) maps line-for-line onto autopilot SafetyGate. Section 6.1 four evaluation principles (long-horizon coherence, intervention sensitivity, constraint consistency, closed-loop use) testable in existing AR-3 today. MREP (Section E.6) proposed but not released; companion repo `matrix-agent/awesome-agentic-world-modeling` is bibliography-only.
- [Agentic World Modeling deep-dive](../research/deep-dives/agentic-world-modeling-levels-laws-taxonomy.md) — full L×R taxonomy with EPYC-stack mapping, governance recipe alignment, four-principle rubric, Beyond-L3 framing for Species 3 with closure-inflation guard, MREP watch.
- [intake-696](https://centaur.run/) Centaur (paradigmxyz/Tempo, MIT) — self-hosted multiplayer Slack agents; net-new primitive = placeholder-credential egress proxy ("iron-proxy" + 1Password runtime resolution); harness-adapter + durable child workflow duplicate HOS-Pattern-S / A2A; k3s sandbox out-of-scope. `external`
- [intake-697](https://vercel.com/eve) eve (Vercel, open-sourced 2026-06-17) — "Next.js for agents"; productized successor of vercel-labs/open-agents (intake-397); durable park/resume, hierarchical subagent delegation, zero-registration tools, conditional skills, eval-on-deploy all already enumerated in the vercel-open-agents deep-dive; no net-new lift. `external`
- [intake-700](https://github.com/ruvnet/ruflo) ruflo (ruvnet, ex-Claude-Flow) — swarm meta-harness; named primitives (strategy_store, ReasoningBank memory, SiliconSwarm sharing, pi-agent-core hooks) already covered; only net-new = zero-trust cross-machine federation (out-of-scope single-host); vendor-reported benchmarks are observations; CWE-78 patch noted. `external`
- [intake-705](https://openrouter.ai/docs/guides/features/server-tools/subagent) OpenRouter subagent server tool — provider-hosted stateless scoped delegation; EPYC already ships the core primitive (`chat_delegation.py` architect→specialist with role pinning + per-request caps; batched structured return in commit `18b5ceb`); real remaining delta = cost-aware capable→cheaper-worker delegation mode. `verified` (code), `external` (product)
- [intake-753](https://huggingface.co/spaces/joelniklaus/harness-optimization) Don't Train the Model, Evolve the Harness (Joel Niklaus, HF Space) — third-party empirical run of the Meta-Harness loop (intake-244) on Harvey's Legal Agent Benchmark; DeepSeek-V4-Pro 0→80.1% held-out via harness-only evolution; code>prompt mechanism-preference finding (5 of top 6 accepted = deterministic code); cost-aware scoring formula; 3-trial ≥1pt promotion; per-served-model tuning (code transfers cross-family, prompt playbooks do not). Single legal benchmark, LLM-judge, non-peer-reviewed → shapes proposer contract, does not gate. `adopt_patterns`, `external`
- [intake-772#record](https://arxiv.org/abs/2505.22954) Darwin Gödel Machine (Zhang/Hu/Lu/Lange/Clune) — self-referential self-improving coding agent (SWE-bench 20→50%, Polyglot 14.2→30.7%); distinctive triad vs. our corpus: self-rewrite of the editing agent, open-ended keep-all-stepping-stones tree archive (opposite of our greedy Pareto pruning), performance×fecundity parent sampling; both self-improvement and open-ended-exploration ablations load-bearing. Expanded from intake-753. Harvestable as a bounded QD lane + fecundity sampling, gated on resolution-aware verdicts + single-host compute. `adopt_patterns`
- [fable5-architecture-review-2.md](../handoffs/archived/fable5-architecture-review-2.md) — window-2 entry brief for the `claude-fable-5` one-shot strategic-architecture consult; codifies the review-agent contract (full-agent GitNexus-grounded, read-only subagents, adversarial synthesis, cheapest-decisive-experiment guardrail, standing unprompted portfolio-audit + self-critique deliverables) and frames two co-leads: 4A self-optimizer integrity guarantee (evidence plane live-authority 2026-07-02, W6 clear, W7 shipped, W5 `core_v2` no-go held) and 4B heterogeneous CPU+GPU serving (MI210/gfx90a; A/B/C architecture families; α(drafter→target) still unmeasured).
- [2026-07-02-fable5-window2-brief.md](../progress/2026-07/2026-07-02-fable5-window2-brief.md) — session log reconstructing the 2026-06-12 window-1 (~500 KB / 17 files, MEASUREMENT.md adopted as instrument constitution), assessing the operator's draft prompt, and hardening the window-2 brief; documents the live-tree preflight (W6 clear not firing; MI210/ROCm 6.2 present; evidence plane live; α unmeasured; W5 33/40) and the read-only-subagent / proposed-not-in-place index write authority.
- [internal-interaction-lifecycle.md](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) — A2A-semantics `Interaction` lifecycle over the existing delegation substrate; P1 substrate landed 2026-06-28 (`18956892`), P2 consult v1 staged default-off through 2026-07-05 (`interaction_skills.yaml`, `consultation.py`, `review_before_commit_consult` flag at the `run_edit_transaction()` seam, `0e555822`); invariants table (region-lock visibility, topology_role aliasing, enable_thinking flags, DCP-advisory, telemetry compat); live J17 gated on the ≥48h delegation-cache/ContentionDenied bake.
- [batched-edit-parallel-apply.md](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) — think-then-act batch editing + parallel apply fan-out (intake-605); 2026-06-28→07-05 hardening arc: verified-only promotion, DCP `omitted_context_paths` fail-close preflight, transactional backup/restore promotion, deterministic stage-local BEP-4 fan-out, atomic sandbox restore, and the `ORCHESTRATOR_BATCH_EDIT_VERIFY_CMD` full-tree verifier gate (`8fb8f69a`); flag default-off, BEP-2/J8 an optional decision experiment post-edit-transaction.
- [delegation-context-preassembly.md](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — budget-bounded proactive context assembly for delegation (intake-605); DCP-1..5 built, DCP-4 advisory attach wired default-off; first live J7 A/B self-classified `hold` (`dcp_j7_decision.v1`: tokens 352→247.3 avg but p50 latency 20.2s→32.6s, quality unscored); attestation now surfaces DCP/J7 status read-only (`c3b2514e`); DCP-5 non-prescriptive discovery prompt landed `b7ba6265`.
- [minddr-deep-research-mode.md](../handoffs/active/model-evaluation-queue.md#track-minddr-deep-research-mode) — three-agent Planning/DeepSearch/Report `deep_research_mode` (intake-438, Li Auto MindDR); Phase-1 scaffold complete 2026-04-22 (`src/graph/minddr/`, flag, classifier, prompts, 20-query sentinel suite), parked at inference-gated MD-9 A/B with a ≥+5pp / no-regression / ≤2×-tool-calls promotion rule; Phase 2 RL GPU-gated (DGX wording stale post-MI210); MindDR Bench treated as deployment, not generalization, evidence.
- [progress 2026-07-04](../progress/2026-07/2026-07-04.md) / [progress 2026-07-05](../progress/2026-07/2026-07-05.md) — IIL P2 scaffold + bake readouts; consult/BEP/DCP-prompt wiring commits; AutoPilot `LocalPlannerProvider` (`7036630c`, local_ingest primary / Codex critic); tool-call batching investigation (parallel read-only REPL path exists, near-zero live tool use); self-running lab active-safe vs quiet-window job split (`0f7252bb`, `4829028d`).
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) — RTG-02 (2026-09-14 noninf sweep): the paired `:1787`/`:1793` boxes on process-global tool telemetry read as per-request state, the find-or-update path that dropped `assigned_role`/`work`, and the non-idempotent work sanitizer.
- [progress 2026-09-14 (noninf backlog)](../progress/2026-09/2026-09-14-noninf-backlog.md) — session record for RTG-02: four pre-fix reader sites, the 11x update-to-create ratio (668,070 updates vs 59,337 rows), and the neutered-fix non-vacuity check.
- `epyc-orchestrator` `d65a4e93` and `b69bda61` — request-scoped `_invoked_tools` telemetry with a bounded `get_invocation_log()` diagnostic ring plus an `ast` guard against request-scoped callers; `merge_row_metadata()` on all four update branches; idempotent work sanitization. [confidence: verified — code + 25 new unit tests, assigned suite 1131 → 1146 passed]

## 2026-06-13 Update — Fable 5 Strategic Spine

Fable 5 reframes the North Star as a lab architecture, not just a serving/router architecture. The highest-ROI frontier is F1 -> F2 -> F3:

- **F1 real-task corpus**: define the demand side from recurring project work such as research intake, deep dives, benchmark analysis, code review, handoff hygiene, and ops runbooks. Public benchmarks remain useful, but they are supply-side proxies until real recurring tasks are captured with outcomes.
- **F2 self-running lab**: local agents should first take over mechanical lab-maintenance jobs in shadow/reviewed modes: freshness reports, attestation drift, digest drafts, intake triage, and claims checks. Jobs write review-queue artifacts, not handoffs or indices directly.
- **F3 data flywheel**: planner archives, intake decisions, per-question eval ledgers, and reviewed lab-job tuples become training corpora only after era labels and contamination filters are applied.

Two architectural guardrails matter. First, the evidence plane comes before autonomy: lab jobs must inherit per-question ledger, attestation, and claims discipline, or they will amplify stale narratives. Second, external-source injection hardening is a prerequisite for intake-touching jobs, because arbitrary papers/blogs/READMEs can otherwise smuggle instructions into future executable handoffs.

Sources: [Fable 5 strategic frontiers](../handoffs/completed/fable5-findings-07-strategic-frontiers.md), [frontier-f5-intake-injection-hardening.md](../handoffs/completed/frontier-f5-intake-injection-hardening.md).

## Updates — 2026-04-28

This update consolidates the Trinity-derived tri-role architecture (intake-474), defines the Conductor + Flywheel "design-space-reference" pattern as competitive intelligence (intake-492, intake-493), scopes the outer-coordinator OC-0 deliverable, situates meta-harness Tier 3's deferred outer-loop rebuild relative to Conductor, and confirms the pi-agent-core five-primitives cross-link.

### Trinity-derived tri-role architecture (intake-474)

Per [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) and the Trinity deep-dive (`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`, intake-474, ICLR 2026, Sakana AI):

- **Decouple role from model.** Today every EPYC role (`frontdoor`, `architect_general`, `coder`, `reviewer`, `worker`) is *attached to a model* — a model permanently has a role. Trinity's insight: role is a *per-turn property of the dispatch*. The same model can serve as Thinker on turn 1, Worker on turn 3, Verifier on turn 5. The dispatch policy decides per-turn role assignment, independent of which weights run that turn.
- **Empirical evidence.** Trinity ablation: removing the tri-role decomposition costs −5 to −8 points across all four benchmarks (LCB / Math500 / MMLU / RLPR). Removing Thinker alone costs −6.0 on Math500 and −4.57 on RLPR. The tri-role lever is the **second-largest empirical effect** in the paper after feature-position. This is the single most surprising finding: an architectural split below the model layer can dominate model selection.
- **Trinity itself uses 0.6B coordinator + 10K-parameter linear head trained via sep-CMA-ES against terminal binary task fitness.** EPYC's learned routing controller would apply the same tri-role dispatch *post-coordination*: the routing classifier picks model + role per turn.
- **Closure-inflation note.** Trinity is **NOT a target architecture**, it is a validated design-space reference. We do not plan to replicate Trinity's CMA-ES training, the 7-LLM heterogeneous pool with massive quality variance, or the 0.6B coordinator. We are taking the **architectural axis** (tri-role decomposition) and the **falsification value** (the −5 to −8 ablation gap) as standing comparative context for orchestrator and routing work.

### Conductor + Flywheel as design-space-reference pattern (intake-493, intake-492)

Both Conductor and Flywheel appear in [`meta-harness-optimization.md`](../handoffs/completed/meta-harness-optimization.md) as **competitive intelligence references**, NOT target adoptions:

- **Conductor (intake-493)** = scheduler + cache-aware routing. 7B GRPO on 2× H100. Out of CPU stack — we cannot replicate the GRPO training, and a 2× H100 hardware target is GPU-gated. Reference value: validates that learned scheduling + cache-aware routing as joint optimization target is a legitimate design choice. Our learned-routing controller is a Conductor analogue at the model-selection layer; Conductor's scheduling layer is what our `dynamic-stack-concurrency.md` would converge toward at scale.
- **Flywheel (intake-492)** = durable memory + atomic-undo write contract. Node/MCP/Obsidian runtime. Lift-and-shift is not viable (Node-specific runtime, Obsidian-coupled). Reference value: the **abstract write contract** (atomic undo + content-addressed persistence) IS portable — applicable to `internal-kb-rag.md` K8 and `repl-turn-efficiency.md` durable-workflow patterns. The runtime is not.

**Pattern: design-space-reference table.** When recording an external system as competitive intelligence rather than a target, document:

| Field | Purpose |
|-------|---------|
| Roles | What the external system does |
| Key differences from EPYC | Where the architectural axes diverge |
| Why we reference | Validation of design trade-offs, NOT prescriptive target |
| Portable subset | Specific patterns/contracts that lift cleanly |
| Non-portable subset | Hardware/runtime/license constraints |

This is a deliberate anti-closure-inflation pattern: it forces a record of *what we are NOT adopting*, preventing the "we considered Trinity therefore we have a Trinity-class system" failure mode.

### Outer-coordinator OC-0 scoping (gated)

Per [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md):

- **Speculative; gated until tri-role + DAR + LRC Phase 4 land.** OC-0 is a scoping document only — no implementation work has started. The phase order matters: until tri-role decoupling exists in the inner orchestrator, an outer coordinator has no per-turn role to dispatch over.
- **OC-0.6 NEW (2026-04-28)** populates the Trinity + Conductor design-space-reference comparison table inside the OC-0 deliverable, framed as competitive intelligence per user direction. The table follows the design-space-reference pattern above: roles, key differences from EPYC, why we reference, portable/non-portable splits. Trinity columns reference the deep-dive's revised reading that the *outer Claude-driven coordination layer* is the closer Trinity match than the inner inference pool (Claude vs cheap-frontdoor vs specialist-coder is a wider quality gradient than the inner pool).

### Meta-harness Tier 3 deferred outer-loop rebuild

Per [`meta-harness-optimization.md`](../handoffs/completed/meta-harness-optimization.md):

- **Tier 1+2 done.** PromptForge integrated, GEPA folded into AR-3 Package D at 30% of mutation trials.
- **Tier 3 deferred.** "Outer-loop rebuild" is the design-space target where the harness searches over its own optimisation procedure (not just prompts/code). Phase 2 of env_synth (Agent-World GRPO) would be the first Tier 3 implementation; currently GPU-gated.
- **Conductor analogue for Tier 3.** A Conductor-style scheduler dispatching INTO meta-harness's optimised configurations is **compositional, not competitive** — Conductor would consume meta-harness Tier 2 output (validated harness configurations) and select per-request. This composition is hypothetical and tracked as design-space reference, not as scheduled work.

### pi-agent-core five primitives (cross-link confirmed)

The five named primitives from intake-473's pi-agent-core deep-dive remain in scope as naming/factoring lift, no code port:

1. Two-stage message pipeline (`transformContext` per turn at agent-message level, `convertToLlm` filter to LLM-strict payload).
2. `beforeToolCall` / `afterToolCall` hooks with field-replace-only semantics and per-call throw-isolation.
3. Steering-vs-followup queue split with `one-at-a-time` (default backpressure) vs `all` (drain-everything) drain modes.
4. Per-tool `executionMode` override with batch-falls-back-to-sequential rule.
5. Terminate-unanimous-batch rule — early stop only fires when *every* tool result in the batch sets `terminate: true`.

Cross-links to current handoffs (`hermes-outer-shell.md`, `handoffs/completed/meta-harness-optimization.md`, `repl-turn-efficiency.md`, `tool-output-compression.md`, `context-folding-progressive.md`) remain active as of 2026-04-28; no new cross-references added.

### Sources

- [intake-474](https://arxiv.org/abs/2512.04695) TRINITY: An Evolved LLM Coordinator (ICLR 2026, Sakana AI)
- [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md)
- [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) — TR-1..TR-5
- [`handoffs/completed/outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md) — OC-0.6 design-space reference
 - [`handoffs/completed/meta-harness-optimization.md`](../handoffs/completed/meta-harness-optimization.md) — Conductor/Flywheel competitive intelligence, Tier 3 deferred
- intake-492 (Flywheel — durable memory + atomic-undo write contract; Node/MCP/Obsidian runtime non-portable, abstract contract portable)
- intake-493 (Conductor — 7B GRPO on 2× H100; reference value only, GPU-gated)
- [intake-473](https://github.com/badlogic/pi-mono/tree/main/packages/agent) `@mariozechner/pi-agent-core` — five-primitives cross-link confirmed

## HALO Hierarchical Agent Loop Optimizer — applied RLM, mostly already-covered (2026-04-30)

**TL;DR**: HALO (Context Labs / inference.net, MIT, 2026-04 release) is an applied implementation of the foundational RLM paper (Zhang/Kraska/Khattab arxiv:2512.24601 = our intake-153, already_integrated with ~80% pattern coverage). Most of HALO's primitives duplicate existing EPYC infrastructure; three patterns are net-new and worth lifting WITHOUT vendoring halo-engine.

### Reported deltas (AppWorld benchmark, dev/test_normal split)

| Model | dev SGC | test_normal SGC |
|-------|---------|-----------------|
| Gemini 3 Flash | 36.8% → 52.6% (+15.8 pts) | 37.5% → 48.2% (+10.7 pts) |
| Sonnet 4.6 | 73.7% → 89.5% (+15.8 pts) | 62.5% → 73.2% (+10.7 pts) |

Findings independently verified against source trace files per repo claim. Single-bench scope; no peer review; pre-1.0 release (`0.1.2` at intake date).

### Net-new patterns worth lifting (3)

1. **Six-tool trace-query analyzer surface** (`get_dataset_overview`, `query_traces`, `count_traces`, `view_trace`, `search_trace`, `view_spans`) backed by a two-file JSONL+byte-offset trace store. Lands in [`unified-trace-memory-service.md`](../handoffs/active/memory-program.md#track-unified-trace-memory-service) T1+T5 (~230 LoC).
2. **dev/test_normal split discipline** as anti-overfitting guard. Cleaner than Pareto-archive replacement alone for both `handoffs/completed/meta-harness-optimization.md` Tier 3 and `autopilot-continuous-optimization.md` species frontier (cross-ref `feedback_checkpoint_pareto_state.md`). ~50 LoC + methodology change.
3. **Concrete failure-mode taxonomy** (4 labels: hallucinated tool calls / redundant args / refusal loops / semantic correctness). Complementary to intake-509 Pocock 4-mode taxonomy already in meta-harness scope; serves as seed labels for trace-clustering.

### Already-covered (do NOT re-implement)

| HALO primitive | EPYC equivalent |
|----------------|-----------------|
| OTel span emission | `scripts/autopilot/telemetry.py:to_otlp_span` (since 2026-04-12, intake-338) |
| Trace-driven mutator | meta-harness Tier 1 (intake-244 done) |
| Code-mutation search via coding agent | meta-harness Tier 2 done |
| GEPA evolution | autopilot AP-18-20 done (intake-345) |
| RLM REPL recursion | intake-153 R1-R6 done (~80% pattern coverage) |

### AppWorld decision: DEFER and skip the dataset

Hardware-feasible (no GPU/Docker; FastAPI in-process, ~5s first task). But integration cost is 3-5 days and **no current eval gap demands it**. 168 traces is reference-scale not training-scale. Revisit only when an autopilot signal explicitly demands a long-horizon multi-tool benchmark, or when meta-harness Tier 3 needs an external dev/test_normal anchor.

### Spike scoped

`handoffs/completed/halo-trace-loop-spike.md` (READY-TO-CLAIM as of 2026-04-30): pre-flight (30 min) + Day 1 AM converter (~30 LoC for autopilot, ~200 LoC including tests) + Day 1 PM 4-criterion go/no-go gate + conditional Day 2 manual lift. **No vendoring of halo-engine.**

### Risks (carried to spike handoff)

- HALO `0.1.2` is pre-1.0 — API churn likely; pin version.
- Default `max_depth=1` in OSS RLM impls suggests recursive-depth claim is harder to operationalize than the paper implies.
- Default analyzer model is `gpt-5.4-mini`; spike must validate small-model coherence on local 30B-A3B coder before committing.
- Report is free-text markdown not structured JSON — adds a parse step if machine-actionable output is desired.

### Sources

- [intake-517](https://github.com/context-labs/halo) HALO — Hierarchical Agent Loop Optimizer (MIT, Context Labs / inference.net)
- [intake-518](https://pypi.org/project/halo-engine/) halo-engine 0.1.2 PyPI
- [intake-516](https://huggingface.co/datasets/inference-net/HALO-Gemini-3-Flash-AppWorld) HALO-Gemini-3-Flash-AppWorld dataset (168 traces, 3,438 spans)
- [intake-153](https://arxiv.org/abs/2512.24601) RLM foundational paper (Zhang/Kraska/Khattab) — already_integrated
- [`research/deep-dives/halo-rlm-trace-loop-integration.md`](../research/deep-dives/halo-rlm-trace-loop-integration.md) — full spike plan + risk register
- [`handoffs/completed/halo-trace-loop-spike.md`](../handoffs/completed/halo-trace-loop-spike.md) — claim-ready spike

## `/caveman` prose-style rider — orthogonal compression mechanism class (2026-04-30)

**TL;DR**: Pocock's `/caveman` (intake-509, MIT) is a **prompt-side prose-envelope rider** — different mechanism class from any compressor in the EPYC stack today. Operates on the agent's free-form prose generation; orthogonal (NOT substitutable) to TOON which owns structured payloads. Three handoffs converged on the same intake with three different framings:

| Handoff | Stance |
|---------|--------|
| `tool-output-compression.md` | Reframe — `/caveman` is prose-only, NOT a generic compression alternative. Stack order: `caveman on prose wrapper → TOON on embedded structured payload`. Anything structured belongs to TOON. |
| `repl-turn-efficiency.md` | Companion to S3 suggestion-injection — same Omega-gate requirement (suppression vs injection are different signs of the same axis). |
| `agent-file-prose-compression.md` (NEW handoff) | A different deployment target — agent-file authoring time, not runtime. Static, build-time, human-reviewed. |

### Three risks (block runtime/inter-model deployment without explicit gates)

1. **Hedge-preservation**: `/caveman`'s drop-list explicitly includes "hedging". For inter-model escalation/delegation/consultation flows, hedge-stripping silently turns "this might work but..." into "this work" — a downstream verifier comparing confidence levels across models cannot tell low-confidence answers from high-confidence ones. **Lever must NOT be deployed on flows that aggregate multi-model opinions until a hedge-preservation eval (uncertainty-marker recall on a held-out set) is in place.**
2. **Persistence-clause**: `/caveman`'s prompt body says verbatim **"ACTIVE EVERY RESPONSE once triggered. No revert after many turns."** Session-scoped, NOT turn-scoped. If wired into REPL-turn machinery, the `setCaveman(on|off)` setter must be **session-level state** and the steer/follow-up queues must NOT be allowed to flip it implicitly. Queue mode (per-turn drain) and caveman mode (session-level prose style) live at different timescales and must not be conflated.
3. **Reasoning-fidelity**: prompt-side style riders are known to occasionally degrade reasoning on multi-step tasks (model "compresses" intermediate thinking it actually needed). Pocock's repo does not measure this; the auto-clarity exception in `/caveman` covers "multi-step sequences where fragment order risks misread" but the gate is non-deterministic.

### Minimum eval gate before runtime deployment

50 consultation traces, blind quality scoring by Q-scorer, target **≥95% baseline quality at ≥40% prose-only token reduction**, plus an explicit hedge-preservation recall eval on a held-out set with explicit uncertainty markers. Do NOT trust Pocock's 75% headline as either a target or a baseline — treat it as an upper bound only.

### Agent-file prose compression — different beast, three structural advantages

The `agent-file-prose-compression.md` handoff (NEW 2026-04-30, HIGH priority) addresses a different deployment target than runtime `/caveman`:

1. **Static, build-time, human-reviewed.** Compression is run once per agent file, the diff is reviewed by a human, the result is committed. Non-determinism of the compressor is replaced by a human gate. No 5-minute prompt-cache pressure, no live failure modes.
2. **Monolog, not aggregation.** Agent reads agent file as instructions to itself. There is no downstream verifier comparing confidence markers, so the hedge-stripping failure mode that blocks runtime `/caveman` does not apply here. Hedging in instruction prose is usually noise.
3. **Read-many, write-once amortization.** Agent files are loaded into context every session by every agent. A 30-50% reduction at session start compounds across every session of every agent.

Three new agent-file-specific risks: (a) directive polarity (`must`/`must not`/`never`/`always` and RFC 2119 vocabulary) must survive — vanilla `/caveman` does not specifically protect them; project rider MUST; (b) procedural ordering must survive (numbered procedures carry order via list structure; prose-described workflows need a preserve-clause); (c) smaller drafter models read agent files too — per-model compression-tolerance curve is the right answer; a single fixed level is wrong.

**Pipeline integration**: per-model compliance gate becomes a step in the `/new-model` onboarding flow. A model that fails ≥95% baseline compliance at the candidate compression level is flagged before reaching production.

### Sources

- [intake-509](https://github.com/mattpocock/skills) Skills For Real Engineers — Matt Pocock's Claude Code skills collection (`/caveman`, `/grill-with-docs`, `/setup-matt-pocock-skills`, `/write-a-skill`)
- intake-450 — veniceai/skills sibling cross-runtime SKILL.md authoring rubric
- intake-301 — AXI: Agent eXperience Interface (TOON encoding — orthogonal layer)
- [`handoffs/active/context-and-token-economy.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) Research Intake Update 2026-04-30 — TOON-orthogonality reframe + 3-risk register
- [`handoffs/active/harness-program.md`](../handoffs/active/harness-program.md#track-repl-turn-efficiency) Research Intake Update 2026-04-30 — persistence-clause caveat
- [`handoffs/completed/hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) Research Intake Update 2026-04-30 — Pocock skills installer pattern as per-repo bootstrap
- [`handoffs/completed/frontier-lab-automation.md`](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression) NEW — `/agent-file-compress` skill + per-model deployment gate

## DeepSeek-TUI vocabulary + snapshot-store port recipe (2026-04-30)

**TL;DR**: intake-508 (Hmbown/DeepSeek-TUI) is a closed-DeepSeek-API-only Rust TUI; nothing to fork or import wholesale. Two patterns lifted with corrected framings after primary-source review.

### Pattern 1 — Plan/Agent/YOLO names: keep vocabulary, drop the two-axis claim

Source review confirms `AppMode` is a **flat tri-state enum** (`crates/tui/src/core/engine.rs`), NOT a clean (gate × approve) cross-product:

| Mode | Mechanism | Honest framing |
|------|-----------|----------------|
| `Plan` | Registry-restricted: mutating tools never registered (`with_read_only_file_tools()` ~line 1450) | Strong enforcement at registry-build, not a runtime gate. Porting the *guarantee* requires committing to the same registry-shaping discipline. |
| `Agent` | Full registry + per-call approval prompts. Approval channel exists but the "does this call need approval" predicate is woven through `Feature` flags + `session.allow_shell` + per-tool `SafetyLevel` | **No single function to lift** — porting requires a refactor. |
| `YOLO` | Base case: short-circuit `if mode == AppMode::Yolo { return false; }` (~lines 1070-1090) | Negligible logic. |

**Honest framing for outer-shell**: "Plan = registry-restricted to read-only; Agent = full registry + per-call approval prompts; YOLO = full registry, prompts skipped." Adopt names; design our own per-call gate predicate. Do **not** sell this externally as a clean two-axis (gate × approve) system — DeepSeek-TUI does not actually implement that.

**Caveat (live TODO in source)**: `command_safety.rs` carries a top-of-file `// TODO(integrate): Wire command safety analysis into shell tool approval flow`. The shell-command safety classifier is **not yet wired** into the approval flow.

### Pattern 2 — Side-git snapshot rollback: workspace-files-only, clean port recipe

Source review (`crates/tui/src/snapshot/{repo.rs, paths.rs}`) confirms:

- **Storage**: `~/.deepseek/snapshots/<project_hash>/<worktree_hash>/.git`. Both hashes are FNV-1a of the canonicalized workspace path. The two-tier hash strips `.worktrees/<name>` so sibling worktrees share a snapshot project while branches stay isolated — **worth borrowing**.
- **Init**: `git init --quiet <parent_dir>`. Not a clone, not a hardlink, not a worktree-add.
- **Per-call invariant**: every subsequent `git` invocation passes both `--git-dir` and `--work-tree`. Makes the store immune to cwd surprises and forecloses accidental `.git` mutation. **Cleaner than a shadow clone.**
- **Snapshot create** (lines 113-156): `git add -A` → `git write-tree` → `git commit-tree` → `git update-ref HEAD`.
- **Restore** (lines 161-177): `git checkout <sha> -- :/` plus `remove_paths_missing_from_target()`.

**CAVEAT (leaky abstraction)**: snapshots are **workspace-files-only**. Conversation/session state is persisted separately (`session.rs`); `revert_turn` does NOT roll back the model context. A restored workspace can desync from the running conversation. If we promise users "session rollback", we must also serialize and restore the conversation state — DeepSeek-TUI does not.

**Port recipe (Python, ~30 LoC)**: subprocess-only, language-agnostic. `subprocess.run(["git", "--git-dir", g, "--work-tree", w, "add", "-A"])`, then `write-tree`/`commit-tree`/`update-ref`/`checkout`. Two-tier FNV-1a path hash for the store layout. Pin this as the actionable port if/when outer-shell needs checkpointing.

### MCP approval as JSON-RPC error `-32001` (informational)

`mcp_server.rs` rejects unapproved tool calls with `-32001`; client resends with `"approved": true`. Tidy way to expose tri-state semantics to MCP clients without a bespoke schema. Worth recording for any future MCP-server work in this repo.

### Sources

- [intake-508](https://github.com/Hmbown/DeepSeek-TUI) DeepSeek TUI — Terminal-native coding agent for DeepSeek V4 (Rust, closed-API-only)
- [`handoffs/completed/hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) Research Intake Update 2026-04-30 — flat-enum disclosure + snapshot port recipe

## Hermes/OpenGauss outer shell (2026-05-06)

Coordinating handoff [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md) tracks integration of Hermes (Nous Research agent frontend, upstream at /mnt/raid0/llm/hermes-agent) with OpenGauss as a possible outer-shell coordination layer above the EPYC orchestrator. Architecture pattern: Hermes handles user-facing dialogue + planning; orchestrator handles role routing + LLM dispatch; OpenGauss provides persistence for episodic memory + cross-session state. Status: design + intake; no production deployment yet.

Source: [handoffs/completed/hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md).

## Per-model agent-file prose compression as a deployment gate (2026-05-06)

Static compression of agent-file prose (`agents/*.md`, `agents/shared/*.md`, `CLAUDE.md`) at authoring time is a **different deployment target** from the runtime inter-model `/caveman` rider documented in the 2026-04-30 section above. Three structural advantages: static + build-time + human-reviewed (no streaming-cache pressure); monolog (no downstream verifier comparing confidence markers across authors, so the hedge-stripping failure that blocks `/caveman` on consultation flows does not apply); read-many-write-once amortization (every session of every agent loads the file). Three new risks: directive polarity must survive (RFC 2119 keywords carry directive sign — dropping or downcasing one is a compliance bug), procedural ordering must survive (prose-described workflows must keep "first / then / finally" ordering words), and smaller drafter models read agent files too (per-model compression level is the right answer; a single fixed level is wrong).

Mechanism: project-specific rider at `.claude/skills/agent-file-compress/` with stricter Drop list (articles, filler, pleasantries, non-directive hedging, redundancy, parenthetical asides) and an explicit Preserve-verbatim list (RFC 2119 markers, headers, frontmatter, code blocks, ordered lists, file-path refs, examples, RFC citations, procedural-ordering words). Polarity gate: `grep -o` occurrence count of `(must|must not|shall|should|may|never|always|do not|don.t)` must be exactly equal between original and compressed (line-counting `grep -c` under-reports when compression merges multiple directive sentences onto one line).

Per-model compression-tolerance curve becomes a **deployment gate** via `agent_file_compression_operating_point` field in `model_registry.yaml` (orchestrator + research) — values `none | mild | medium | aggressive`. `none` blocks production deployment of the model to roles that consume agent files. The orchestrator routes the same logical agent file at different compression levels to different models based on each model's operating point.

Pilot finding (2026-05-06, `agents/shared/ENGINEERING_STANDARDS.md`): file is unusually compression-resistant (12 RFC-2119 directives in 696 words — 1.7% density — plus 27% non-prose content). Achieved reductions: mild 12.4%, medium 21.8%, aggressive 28.4% (vs band targets 20%/40%/60%). All 12 directives preserved exactly. Useful empirical signal that the band targets are calibrated for narrative-prose files, not directive-dense policy files; the per-model curve must be measured per-file-class.

Sources: [`handoffs/completed/frontier-lab-automation.md`](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression), `.claude/skills/agent-file-compress/SKILL.md`, `tests/compliance/agent_file/` (15+12+15 task pool + runner harness), `.claude/commands/new-model.md` (Step 6.5).

## RAO + RLM substrate cluster (2026-05-19)

May 2026 brought a coherent cluster of papers on recursive-agent training, RLM reproduction, and harness substrates that, taken together, split the previously-monolithic "recursive language models" research direction into four distinct EPYC-actionable threads.

**RAO** (intake-536, arxiv:2605.06639, CMU — Gandhi/Chakraborty/Wang/Kumar/Neubig) is the **training-side complement** to RLM's inference-time orchestration paradigm. It trains an LLM agent via RL to dynamically spawn and coordinate recursive copies of itself. The three load-bearing mechanisms: (1) **mean-of-children delegation bonus** (NOT sum — explicitly prevents the trivial-spawn exploit); (2) **multi-task objective sampled across execution-tree depths** providing an automatic curriculum from model-generated sub-tasks; (3) **leave-one-out (LOO) baseline shared across rollout group** + **depth-level inverse-frequency weighting** preventing leaf-trajectory domination. Headline empirical: TextCraft-Synth hard 0.88 (recursive) vs ~0 (single-agent); Oolong-Real (10–12pg D&D, 32K ctx) 30B recursive ≈ frontier Claude/o3/GPT-5-mini.

**ReDel** (intake-550, arxiv:2408.02248, EMNLP 2024 Demos) is the **working open-source harness substrate** RAO presumes. MIT + Commons Clause licensed (research use OK, resale blocked). 98.9 KB Python core, Python ≥3.10, last push 2026-05-11. Built on `kani`; backend swappable to local llama-server via `OPENAI_BASE_URL` env var. Two delegation primitives: `DelegateOne` (blocking) and `DelegateWait` (non-blocking with `asyncio.gather`). First-class event-stream logger and web debugger. Lifts cleanly onto EPYC; substrate spike at [`rao-redel-substrate-spike.md`](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike) covers a 3-step gated rollout (1-day pre-flight → 1-week paired A/B vs in-house `repl_executor` → 2-3 week feature-flagged substrate replacement).

**Wang RLM reproduction** (intake-547#01, arxiv:2603.02615) is the **load-bearing depth caveat**: independently reproduces the Zhang/Kraska/Khattab RLM framework on DeepSeek v3.2 and Kimi K2. **Direction-of-effect is model-dependent** — Kimi K2 OOLONG depth-0 (86.6%) BEATS depth-1 RLM (60.0%). Depth=2 inflates DeepSeek v3.2 S-NIAH wall-clock 96× (3.6s → 89.3s → 344.5s). `max_depth=1` is now the load-bearing default for any RAO/RLM-style integration on EPYC unless we explicitly train a depth-controller.

**Orchestration-trace survey** (intake-548, arxiv:2605.02801) identifies the **stopping-decision gap** — as of May 2026 NO published RL method explicitly trains the stopping decision. RAO uses fixed depth/step caps. On CPU EPYC where every token is BW-expensive, a learned stop policy has more differential value than anywhere else. The survey's 5-sub-decision taxonomy `{when-to-spawn, whom-to-delegate, how-to-communicate, how-to-aggregate, when-to-stop}` becomes a labelling axis on the episodic store (~50 LoC, mirrors `tri-role-coordinator-architecture.md` TR-2.2's `assigned_role` precedent).

**Tree-GRPO** (intake-549, arxiv:2509.21240, ICLR 2026): methodological alternative to RAO's LOO baseline. Each tree node is a complete agent interaction step; prefix-sharing across siblings increases rollout count under fixed token+tool-call budgets. Proof: intra-tree group-relative optimization is equivalent to step-level direct preference learning — derives dense step-wise process signal from outcome-only rewards.

**Sources**: [intake-536](https://arxiv.org/abs/2605.06639) RAO · [intake-547#record](https://arxiv.org/abs/2603.02615) Wang RLM reproduction · [intake-548](https://arxiv.org/abs/2605.02801) Orchestration-trace survey · [intake-549](https://arxiv.org/abs/2509.21240) Tree-GRPO · [intake-550](https://arxiv.org/abs/2408.02248) ReDel · [Deep-dive](../research/deep-dives/2026-05-19-rao-rlm-cluster.md) · [Substrate spike](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike)

## Latent multi-agent systems cluster — heterogeneity actionable; latent handoff blocked (2026-05-19)

Five papers spanning training-free latent collaboration, theoretical identifiability, heterogeneous text-MAS, and cross-architecture frozen-LLM composition. Deep-dive verdict: **only X-MAS is actionable today on EPYC**; the latent-handoff entries (RMAS / LatentMAS / Dead Weights) are blocked on llama.cpp HTTP server fork work (4-8 weeks + 2× rebase debt vs ik_llama PR #1744 worker_pool branch).

**X-MAS** (intake-557, arxiv:2505.16997) — empirical (5-domain × 5-function × 27-LLM) sweep with 1.7M evals. Heterogeneous MAS significantly outperforms homogeneous MAS with no structural change. Reported magnitudes: MATH +8.4% (heterogeneous chatbot-only), AIME +47% (mixed chatbot-reasoner). Text-mediated, zero llama.cpp changes. Spike at [`x-mas-text-routing.md`](../handoffs/active/routing-program.md#track-x-mas-text-routing) builds a 5×5 (domain × function) → winner-model lookup on our 4-model production stack. Cheap-kill failure mode: if gemma4-26B-A4B wins ~all cells (per its `project_worker_general_swap_2026_05_08` tool_compliance dominance), heterogeneity doesn't apply and the spike aborts.

**RMAS** (intake-544, arxiv:2604.25917, Yang et al.) — extends RLM to multi-agent via unified latent-space recursive computation. RecursiveLink modules (two-layer residual projections, inner+outer); inner-outer loop training. Reported +8.3% avg accuracy, 1.2-2.4× inference speedup, 34.6-75.6% token reduction across 9 benchmarks. Requires fine-tuning shared embedding spaces across roles — heavyweight for frozen GGUF mixed-architecture (Qwen/Gemma/Llama) stack.

**LatentMAS** (intake-555, arxiv:2511.20639, ICML 2026 Spotlight) — training-free framework using last-layer hidden embeddings. Claims 4-4.3× decode speedup, 70.8-83.7% output token reduction, +14.6% accuracy across 9 benchmarks. **Heterogeneity claim overstated** (paper Section C.3 admits all agents share same shape of transformer layers; all experiments use only Qwen3 4B/8B/14B — same family, same tokenizer).

**Dead Weights** (intake-558, arxiv:2604.08335, Armstrong/Ayoobi/Mukherjee — 3-author preprint, no code) — claims independently trained LLMs converge to geometrically compatible latent spaces; a single learned linear projection (~17.6M trainable params vs ~12B frozen) suffices to translate activations between heterogeneous architectures (Llama-3.2-1B / Qwen2.5-1.5B / Gemma-2-2B → Phi-3-mini / Mistral-7B). Reports ARC-Challenge 87.3% (+11.4pp over best single model). **Keystone but credibility-weakest** in cluster; GPU rental for replication (~$200-500) DEFERRED per user 2026-05-19.

**Thought Communication** (intake-556, arxiv:2510.20733) — theoretical identifiability framework: nonparametric recoverability of shared vs private thoughts between agent pairs. No engineering hook yet.

**Sources**: [intake-544](https://arxiv.org/abs/2604.25917) RMAS · [intake-555](https://arxiv.org/abs/2511.20639) LatentMAS · [intake-556](https://arxiv.org/abs/2510.20733) Thought Communication · [intake-557](https://arxiv.org/abs/2505.16997) X-MAS · [intake-558](https://arxiv.org/abs/2604.08335) Dead Weights · [Deep-dive](../research/deep-dives/2026-05-19-latent-mas-cluster.md) · [X-MAS spike](../handoffs/active/routing-program.md#track-x-mas-text-routing)

## Code-as-Agent-Harness survey + Repo Prompt harness analysis (2026-05-25)

Deep dive of intake-607 (*Code as Agent Harness* survey, arxiv:2605.18747) + intake-605 (Repo Prompt as a harness/context **competitor**, not a closed-source dead end). The survey mostly *confirms* our direction (it names Context-Folding as the canonical compaction design — we already track intake-154); the genuinely additive ideas + RP's harness patterns are below, all seeded into draft handoffs P22–P25 in [`routing-and-optimization-index.md`](../handoffs/active/routing-and-optimization-index.md).

- **Harness-level evaluation, not just final-task-success (§5.2.1 / §5.2.7) — the standout.** Scoring only task completion optimizes a noisy single bit that rewards shortcut configs (cf. our Package-B finding that REPL "succeeds" by web-searching the answer). Instead score *intermediate* behavior on named axes — **execution fidelity, feedback interpretation, planning stability, memory coherence, recovery rate** — plus an **oracle-adequacy meta-metric** (does the eval oracle actually cover the failure modes, or am I assuming "no exception = correct"?). Methodology: **hold the model fixed, vary only the harness**. → meta-harness `HLE-1/2/3` + autopilot `HLE-4`.
- **Behavior-signature versioning for regression-safe self-improvement (§5.2.3 / §5.2.4).** We are *ahead* on scalar regression gating (quality floor, per-suite guard, auto-rollback, git reverts) but merge improvements *syntactically* — a new autopilot config can silently break a prior Pareto win. Prescription: attach a behavior signature (per-sentinel outcome hash/vector) to each archive member; differential-test new-vs-old in parallel and compare *behavior* not just aggregate score; flag semantic conflicts when two mutations touch the same subsystem. → autopilot `BSV-1/2/3`.
- **Uncertainty-routed escalation with approval as harness state (§5.2.5).** A second escalation axis orthogonal to our quality Q-values: quantify decision *uncertainty*, route high-uncertainty decisions up, persist the approval/escalation decision as auditable harness state. → decision-aware-routing `URE-1/2/3`.
- **Experiential memory = index *failed* trajectories for avoidance (§3.2.1 / §3.2.3).** Failures should be stored and *retrieved for pattern-matched avoidance*, not just logged (ExpeL / Evo-Memory / MemGovern); and working state should be *externalized* because LLMs fail at latent-state persistence. → unified-trace-memory `EXM-1/2/3`. The memory taxonomy (working / semantic / experiential / long-term / multi-agent) is a useful coverage checklist.
- **Repo Prompt as a harness competitor (intake-605).** Reactive-vs-proactive context (see [context-management.md](context-management.md)) plus two edit-pipeline patterns sharp on CPU: **think-then-act batch editing** (emit one structured edit set, no interleaved tool calls → fewer prefill+decode round-trips) and **parallel apply fan-out** (cheap workers apply per-file concurrently, maps to our 32×6t NUMA split, +44–58%). → handoff [`batched-edit-parallel-apply.md`](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) (BEP-1..5). **2026-05-27 update:** BEP-2's production fix shipped through edit-transaction mode, so the original batch-vs-interleaved A/B is optional provenance rather than the critical falsification gate. RP also exposes its MCP tools to *both* its own Context Builder sub-agent and external agents (one tool surface, two consumers), ships a first-class `oracle_send` escalation primitive (modes chat/plan/edit/review), and sandbox-before-disk reviewable patches with granular accept/reject.

A concurrent competing survey ("Agent Harness for LLM Agents", Preprints 202604.0428, 110+ papers) confirms 607 `novelty:low` — the harness-survey cluster is saturated; the value is the actionable framings above, not the taxonomy itself.

**Sources**: [intake-607](https://arxiv.org/abs/2605.18747) Code as Agent Harness · [intake-605](https://repoprompt.com/) Repo Prompt · [intake-244] Meta-Harness (in-flight) · handoffs [meta-harness-optimization](../handoffs/completed/meta-harness-optimization.md) HLE · [autopilot-continuous-optimization](../handoffs/active/autopilot-program.md) HLE-4/BSV · [decision-aware-routing](../handoffs/active/routing-program.md) URE · [unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service) EXM · [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) · [batched-edit-parallel-apply](../handoffs/active/autopilot-program.md#track-batched-edit-parallel-apply) · intake_index.yaml intake-605/607 `deep_dive`

## Internal interaction lifecycle: A2A semantics, not transport (2026-05-31)

The A2A protocol deep dive split the adoption question into two independent choices. EPYC should adopt A2A-style lifecycle semantics internally, but should not adopt A2A wire transport between local roles yet. The internal target is an `Interaction` abstraction with `kind ∈ {delegate, consult, verify, route}`, explicit states (`created`, `working`, `input_required`, `completed`, `failed`, `cancelled`), artifacts, events, budgets, scheduler policy, and policy-versioned telemetry. This makes current architect delegation and future "consult a larger model for advice" calls siblings on one substrate.

The transport decision stays deferred because the current optimization model depends on cross-role visibility that opaque peer-agent boundaries would hide or force into protocol metadata: region-lock state, shape-aware contention, shared-backend `topology_role` aliasing, and per-role transport quirks such as `enable_thinking=false` on `/v1/chat/completions`. The new handoff therefore treats A2A as a vocabulary and lifecycle model, not as an internal service mesh.

Planned rollout is four gated phases: P1 refactors existing architect delegation with no behavior change; P2 adds one-shot typed consults using `interaction_skills.yaml`; P3 shadow-tests `should_consult()` gates using routing-intelligence signals; P4 measures integration quality (`advice_adopted_correctly`, issue catch rate, false-block rate, downstream quality delta, contention tax) before blending any reward. External A2A remains a Hermes outer-shell concern, reopened only when external agent exposure or cross-vendor A2A peers become load-bearing.

P2-0 discovery is complete: the first consult seam is `epyc-orchestrator/src/edit_transaction.py:199` `run_edit_transaction()`, between draft parse and transactional apply, with `coder_escalation` as requester and `architect_general` as consultant for `review_before_commit`. Implementation remains gated: P1 must wait for the cross-role contention/autopilot bake to clear, P2 waits for P1's regression gate, and the P2 A/B is registered as J17 in `bulk-inference-campaign.md`. The missing bake-counter emission was fixed and deployed in `epyc-orchestrator` `02a01617` on `2026-07-03T15:40:30Z`; the remaining gate is now the ≥48h clean counter window, not instrumentation absence.

**2026-07-05 update**: P1 landed 2026-06-28 (`18956892`, byte-equal diagnostics proof + clean affinity preflight), and the whole P2 consult v1 — skill spec, schema-constrained `consult()`, cache-key namespacing, `log_consult()`, DCP-packer reuse via `dcp_for_consult` (`4183522f`), and the wired edit-transaction consult site behind `review_before_commit_consult` (`0e555822`) — is staged default-off. Live J17 behavior stays locked on the ≥48h bake (38.04h/48h as of 2026-07-05). Full detail in the 2026-07-05 New Findings section above.

**Sources**: [`internal-interaction-lifecycle.md`](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) · [`hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) intake-655 update · [`routing-and-optimization-index.md`](../handoffs/active/routing-and-optimization-index.md) subsystem row · `research/intake_index.yaml` intake-655 · [`progress/2026-05/2026-05-31.md`](../progress/2026-05/2026-05-31.md)

## Intake deep-dives: Economy of Minds & RLM structured-output contracts (2026-06-12)

Two agent-architecture intake entries (intake-692, intake-693) were deep-dived; both refined toward "less new than it looked."

**Economy of Minds / EoM (intake-692, arxiv:2606.02859) — adopt_patterns → metaphor-mostly.** A Hayekian agent *economy*: agents compete via auctions for action rights, exchange payments, accumulate wealth from environmental rewards (decentralized credit assignment), and the population evolves by economic selection (wealthy→mutated, bankrupt→replaced). The deep-dive found autopilot **already implements the economic-selection idea in soft form**: `ExperimentJournal.species_effectiveness()` (`experiment_journal.py:759`, `rate=pareto/total`) → `MetaOptimizer.rebalance()` → weighted-random `select_species()` (`meta_optimizer.py:136`) is exactly a softmax-over-effectiveness bandit. EoM's "auction" reduces to fixed-bid first-price (= static priority + random tie-break); its only genuinely novel content — **bucket-brigade temporal credit assignment** (winner pays the previous step's winner) — requires a multi-step **live-reward episode with N concurrent agents**, incompatible with our sequential single-config trial policy + no-concurrent-inference rule. **No decision-aware-routing action** (routing is single-shot). The one portable item is a ~60-LOC `SpeciesLedger` replacing `rebalance()`'s hand-tuned constants with a rent+reward `softmax(wealth)`, gated behind `AUTOPILOT_SPECIES_LEDGER=shadow` for ≥80 trials and likely to DROP (same Pareto signal). Lesson: many MAS papers are economic *vocabulary* over machinery a Pareto-archive optimizer already has — check the existing selection loop before "adopting the pattern."

**RLM structured-output contracts (intake-693, AVB/fast-rlm) — parent, batched-child, and single-delegate REPL schema contracts are shipped.** The pattern: forcing each subagent to return a JSON-Schema-constrained value (validated on `FINAL`) so the parent reads a typed flag instead of parsing prose — booleans act as an "external attention mask," cutting aggregator hallucination on fan-out. Mapping it to our code: the **parent** mechanism (schema-normalize → contract-at-REPL-step-0 → validate-on-`FINAL` → retry-with-errors) was already lifted from the same fast-rlm commits on **2026-05-20** under flag `final_schema_validation` (`src/features.py:134`; `_render_schema_preamble`/`_validate_final_answer`/`_format_validation_failure_message` in `src/graph/helpers.py:1266-1316`; 2-attempt retry at `repl_executor.py:549-565`). The batched child path shipped in `18b5ceb`, and the single-delegate REPL path shipped in `6426dd4`. Parallel delegation still rejects `schema=`, so any future child-schema work should be justified by fan-out-heavy eval evidence rather than reopening the shipped single-delegate/batch contract.

Sources: [`research/deep-dives/2026-06-12-economy-of-minds.md`](../research/deep-dives/2026-06-12-economy-of-minds.md), [`research/deep-dives/2026-06-12-rlm-structured-output-contracts.md`](../research/deep-dives/2026-06-12-rlm-structured-output-contracts.md), [`handoffs/active/autopilot-program.md`](../handoffs/active/autopilot-program.md), [`handoffs/active/benchmark-suites.md`](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract), intake-692/693.

## Agent-harness intake cluster — mostly-covered, three net-new deltas (2026-06-20)

A 2026-06-19 research-intake batch surfaced four agent-harness/delegation products. Three (Centaur, eve, ruflo) are production-maturity packagings of primitives EPYC already tracks; OpenRouter's subagent tool confirms a primitive EPYC already ships. The disciplined output is one design note, one out-of-scope flag, and one concrete remaining feature-mine — not a re-adoption of already-covered patterns.

**Recurring lesson (cf. the 2026-06-12 Economy-of-Minds finding):** mature agent products mostly re-package the same harness primitives — durable park/resume, scoped subagent delegation, zero-registration tools, swarm memory. Before recording a "pattern to adopt," map each named primitive onto the existing handoff/code line that already covers it; what survives that mapping is the only real delta.

- **Centaur (intake-696, paradigmxyz, MIT)** — net-new = placeholder-credential **egress proxy**. Agents see only placeholder secrets; a mitmproxy-style "iron-proxy" injects the real secret on authorized outbound requests (1Password runtime resolution). Recorded as a credential-hygiene design note: the agent process never holds live secrets, so prompt-injection exfil leaks only placeholders. Everything else duplicates HOS-Pattern-S (harness adapter), the A2A internal/external split (durable child workflow), and the child-agent delegation/swarm Key Questions; the k3s per-conversation sandbox is out-of-scope (no Kubernetes on single-host EPYC).
- **eve (intake-697, Vercel)** — productized successor of vercel-labs/open-agents (intake-397). Durable park/resume, hierarchical subagent delegation, zero-registration tools, conditional skills, eval-on-deploy are all already enumerated in the vercel-open-agents deep-dive and carried in hermes-outer-shell / tool-output-compression / tool-use-eval-contract. **No net-new lift.** (eval-suite-on-deploy, if pursued, belongs to the eval-tower, not the meta-harness.)
- **ruflo (intake-700, ex-Claude-Flow)** — every named primitive already covered (`strategy_store` + ReasoningBank memory, SiliconSwarm sharing, BT consensus, pi-agent-core hooks). Only net-new = zero-trust cross-machine federation (mTLS / ed25519 / PII-gating), **out-of-scope** for single-host single-user EPYC. Self-published 1.3×–1953× benchmarks are vendor observations, not decision-gating. Note the recent CWE-78 patch if its hook-shell surface is ever inspected.
- **OpenRouter subagent server tool (intake-705)** — provider-hosted stateless scoped delegation (worker sees only `task_description`; model + per-request task cap pinned at configure time). EPYC's `src/api/routes/chat_delegation.py` already does this server-side in software (architect→specialist, role pinning, per-request loop/token caps, depth guard), and the batched structured-return contract shipped in commit `18b5ceb` (2026-06-14). **Real remaining delta: a cost-aware capable→cheaper-worker delegation MODE** — a capable model spending input-only tokens to hand a self-contained subtask *down* to a cheaper/faster worker under a per-request task cap. This is the one feature-mine worth carrying forward from the cluster.

Sources: [intake-696](https://centaur.run/) · [intake-697](https://vercel.com/eve) · [intake-700](https://github.com/ruvnet/ruflo) · [intake-705](https://openrouter.ai/docs/guides/features/server-tools/subagent) · [`handoffs/completed/hermes-outer-shell.md`](../handoffs/completed/hermes-outer-shell.md) (agent-harness cluster) · [`handoffs/active/benchmark-suites.md`](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) (intake-705 / 18b5ceb update) · `research/intake_index.yaml` intake-696/697/700/705 · epyc-orchestrator `src/api/routes/chat_delegation.py`, `src/repl_environment/combined_ops.py` (commit `18b5ceb`).

## Architect→Reviewer control plane — dormant-machinery activation + 13-dive evidence base (2026-07-16)

The operator's deep-research report proposing a formalized Architect→Reviewer control plane was audited against the stack and landed as a 10-handoff series ([`reviewer-control-plane-index.md`](../handoffs/active/reviewer-control-plane-index.md) H0 + 9 leaves; intake-834..849). Durable findings for this category:

- **The review-governance layer is a real gap in the public ecosystem — and it was already half-built here.** No framework or vendor guidance ships typed reviewer decisions with bounded authority + false-accept/false-reject calibration (confirmed against the Anthropic engineering set, intake-846, and the intake index). Locally, `ArchitectReviewService` + typed `ReviewDecision` existed behind OFF flags, the trace store was scaffolded unmaterialized, and the autopilot already ran a planner/read-only-critic split — the series ACTIVATES rather than builds (audit doc `research/deep-dives/2026-07-16-architect-reviewer-control-plane-audit.md`).
- **Two-turn reviewer is the load-bearing architecture on CPU economics.** Rubric AUTHORING is expensive and capability-sensitive; GRADING is near-free and capability-insensitive (2.4pp across judge tiers) — so the heavyweight (GLM-5.2-IQ2 target / 122B-IQ2 interim) authors cached per-domain rubrics and a cheap model grades every candidate (intake-834, ACL 2026; deep-dive `2026-07-16-agentic-rubrics-two-turn-reviewer.md`).
- **Overcorrection, not permissiveness, is the measured reviewer failure mode** (false-reject ≫ false-accept 10:1-440:1; explain-then-fix prompting doubles it) → symmetric FA/FR e-processes, reject-admissibility (objective evidence or down-weighted), CandidatePackage sanitization, pointwise-only grading (intake-836/837/838; deep-dive `2026-07-16-reviewer-calibration-evidence.md`).
- **Verifier precedence is conditional on conclusiveness**: solver-in-loop delivers step-function gains (10%→93.9%) where claims are encodable, but formalization incompleteness yields ~15% false-positives → three-valued outcomes (PASS / FAIL-with-certificate / INCONCLUSIVE), certificates as the request_evidence payload (intake-842/843).
- **Debate does not survive our regime** (strong judge, no information asymmetry: martingale null; consultancy degrades judges) → escalate-default, single two-sided rebuttal only as a per-task-class gated option (intake-840/841).
- **Framework verdicts** (deep-dive `2026-07-16-framework-adoption-shortcuts.md`): LangGraph = adopt_component (SqliteSaver + interrupt via the pre-existing dormant bridge; our persistence.py was write-only); OpenAI Agents SDK = mine_patterns ×7 (we're AHEAD on shadow/warn-only + priority-ordered bindings); OpenHands = strongest-surface/weakest-orthogonality HS-4 candidate + EventStream blueprint for a future untrusted-code tier; MetaGPT = contract-shape mining (reviewer-no-authorship independently validated).
- **Standing floor**: the whole plane must beat a single augmented LLM on the same tasks (multi-role tax is 2-3× cost / 8-10× latency in the critique lit; single-host parallel review costs SUM not MAX) — enforce-mode is blocked on the H-LB budget gate; the 2026-07-16 plan-review 2× regression is the cautionary instance.
- **The 2026-07-17 spec tightens the control plane into a bounded runtime-assurance layer, not a second general-purpose loop.** The reviewer cannot mutate authoritative artifacts; decision envelopes are immutable and replayable; `REQUEST_EVIDENCE` is the only bounded feedback path; and authority is criterion-scoped with separate logical-vs-execution status plus per-domain assurance profiles. Sources: `research/deep-dives/2026-07-17-local-architect-reviewer-control-plane-spec.md`, `progress/2026-07/2026-07-17.md`.
- **The spec response landed as a bounded semantics layer, not a new open-ended loop.** Implementation commit `43a77eaf` adopted the control-plane spec with four scoping amendments: additive v1.1 fields instead of a six-schema rewrite, one enforcement authority per plane, shadow mode pinned to the existing CPU architect alias, and the new semantics layer kept below existing behavioral levers. The landed surface adds immutable/replayable decision envelopes, the reducer, `evidence_item` / `decision_envelope` / `assurance_profile`, hash-bound invalidation, and a durable escalation sink; shadow remains flag-gated and does not mutate authoritative artifacts. Source: `research/deep-dives/2026-07-17-control-plane-spec-audit-response.md`.

Sources: [`handoffs/active/reviewer-control-plane-index.md`](../handoffs/active/reviewer-control-plane-index.md) (+ 9 leaf handoffs, same date) · `research/deep-dives/2026-07-16-architect-reviewer-control-plane-audit.md` · `research/deep-dives/2026-07-16-reviewer-calibration-evidence.md` · `research/deep-dives/2026-07-16-agentic-rubrics-two-turn-reviewer.md` · `research/deep-dives/2026-07-16-framework-adoption-shortcuts.md` · `research/deep-dives/2026-07-16-plan-compliance-verification-debate.md` · `research/deep-dives/2026-07-17-local-architect-reviewer-control-plane-spec.md` · `research/intake_index.yaml` intake-834..849 · master-index §A00 OP-5 (operator decisions pending).

## 2026-07-17 — Agent-authored artifacts fail silently on grounding and coherence, not on schema

Two adversarial-audit findings from the inference-batch campaign. Both are failure modes that PASSED the obvious validators (schema, lint, freshness) and were only caught by a second, deliberately-adversarial pass — so both generalize into standing gates for any agent-produced artifact.

- **Command-fabrication: sub-agents that author execution commands from *semantic intent* produce plausible-but-ungrounded commands, and schema+lint cannot catch it — only `--help`/execution grounding can.** The consolidated inference-batch manifest (52 entries authored by four sub-agents) passed schema+lint, yet an adversarial command-audit found a large fraction of `execution.command` strings cited runners/flags/recipes that exist nowhere on disk (no `eval_tower.py replay` CLI = ~11 entries, no `bench_canonical.sh --recipe` flag = ~6, 7 missing helper scripts). Root cause: the agents wrote commands in a *plausible naming convention* from intent without grounding a single flag against `--help`; the YAML is well-formed, so structural validators are blind to it. The durable rule: **adversarial command-audit (execute or `--help`-check every authored command) is a required gate before an agent-generated command manifest is trusted** — an authored command is a hypothesis until a real binary accepts its flags. Companion rule: a **5-pass ground-truth-on-disk re-audit** (commands / provenance / preconditions / graph / committed-code) *localizes* fabrication rather than discarding all authoring work — here it confirmed the damage was confined to leaf command-strings (provenance ~98% grounded, 0 fabricated files, committed modules 0 stubs / ~440 tests green). Sources: [inference-batch-loop.md](../handoffs/active/eval-tower-program.md#track-inference-batch-loop), [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-07-17](../progress/2026-07/2026-07-17.md).

- **Derived-view incoherence: a freshness/age contract detects staleness but is structurally blind to VALUE-divergence, and atomic writes stop torn reads but NOT lost updates under concurrent read-modify-write.** After a prior "freshness contract" fix, the `:8000` autopilot dashboard went incoherent again. A 5-hypothesis adversarial root-cause found the freshness contract is only a read-layer AGE detector — it never compares source *values*, so two disagreeing-but-fresh representations both read "fresh" (H5, confirmed). The real divergence sources were concurrency, not staleness: **H4** — `autopilot_state.json` is rewritten by 5+ processes with per-write atomicity (`tmp`+`os.replace`) but ZERO mutual exclusion, so concurrent read-modify-write silently *loses updates* and state drifts from the append-only journal; **H2** — the earlier coherent-snapshot fix covered only the live-inference plane, so the four autopilot panels shared no snapshot epoch. Fixes: a `state_lock` cross-process **flock** + daemon control-field merge (H4), a shared `state_generation` **snapshot epoch** + `/autopilot_snapshot` endpoint (H2), and a **value-consistency divergence axis** added alongside the age axis (H5). H1 (non-atomic writes) and H3 (shard race) were refuted. Generalizable lesson: **coherence of derived views needs three independent guarantees — atomicity (torn-read safety), cross-process mutual exclusion (lost-update safety), and a shared snapshot epoch — plus a value-divergence check; an age/freshness contract supplies none of them.** Sources: [inference-batch-loop.md](../handoffs/active/eval-tower-program.md#track-inference-batch-loop), [progress 2026-07-17](../progress/2026-07/2026-07-17.md), [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign).


## Adapter-protocol dispatch: presence vs None-ness (2026-07-25)

**Gotcha with a five-month silent-failure precedent.** GEPA's reflective mutation selects the
proposer with `if self.adapter.propose_new_texts is not None` (`reflective_mutation.py:66-67`),
while `GEPAAdapter` declares the hook as a **class attribute defaulting to `None`**
(`gepa/core/adapter.py:180`). EPYC's `OrchestratorGEPAAdapter` instead defined it as a *method*
that raised `NotImplementedError` to signal "use the built-in proposer" — but **a bound method is
never `None`**, so the check always took the adapter branch and raised **before any LM call**.

Cost: `633 s and 50 evals burned per invocation for a guaranteed no-op`, from ≥2026-06-04 until
2026-07-25, logged at INFO as a normal `0.718 → 0.000` completion. Fixed by declaring
`propose_new_texts = None`. Deleting the attribute would have been wrong — the class does not
inherit the protocol, so a missing attribute turns the same check into an `AttributeError`, and
`gepa/api.py:231` separately uses `hasattr()` to decide whether `reflection_lm` is mandatory.

**Transferable rule**: when an optional hook is declared as a protocol *attribute*, opt out by
setting it to the declared default — never by defining a raising stub. Check whether the consumer
dispatches on presence (`hasattr`), identity (`is not None`), or both; they can disagree.

**Second defect in the same file**: passing a reflection LM as a model-id *string* is
unroutable to a local endpoint. GEPA's string path builds its own wrapper calling
`litellm.completion(model=..., messages=...)` with **no `api_base`** (`gepa/api.py:242-244`), so
litellm's resolution order falls through to `https://api.openai.com/v1`. Pass a **callable**
carrying `api_base` instead.

_Sources: `handoffs/active/autopilot-program.md` § 2026-07-25;
`handoffs/completed/frontier-lab-automation.md` ID-1; `progress/2026-07/2026-07-25.md`._

## Driving another agent's TUI is a transport with no delivery receipt (2026-07-28)

Coordinating N agent mains on one host eventually needs one main to *say something* to another.
Where the peer is an interactive TUI (Claude Code, Codex CLI) in a tmux pane, the transport is
`tmux send-keys` — and it has no acknowledgement. tmux reports whether the *keystrokes* were
delivered to the pane, never whether the TUI *accepted* them, so the naive implementation reports
success for a message that is sitting unsubmitted in someone's composer. Three fix attempts on
`scripts/coordination/tmux_adapter.py` produced a transferable model.

**Measured TUI behaviour** (disposable sessions, 2026-07-28; Codex CLI v0.145.0, Claude Code
v2.1.220). One `send-keys -l` call is rendered as typed text below a length threshold and as a
*paste attachment* at or above it: Codex 1000 → typed, 1001 → `[Pasted Content 1001 chars]`;
Claude 800 → typed, 805 → `[Pasted text #n]`. Above the threshold content is also **lost** — Codex
truncates such blobs at 1024 chars, so 1498- and 2998-char bursts both render as 1024. Splitting
the message into 400-char chunks with a **0.15 s gap** renders as ordinary typed text with no blob
and no loss, verified to 12,000 chars on both TUIs; a 0 s gap re-coalesces into one burst and blobs
again. The gap, not the chunk size, is the load-bearing part.

**The verification predicate.** The terminal cursor sits at the end of pending input in both TUIs,
and overlays (plan confirmations, agent pickers, file pickers) render *below* it — so "everything
up to the cursor" is a stable anchor that a row-window heuristic is not. Matching must be
whitespace-insensitive because both TUIs soft-wrap the composer and a wrap can fall inside the
matched fragment. Both TUIs **echo a submitted message into the transcript**, so "the text is still
visible" is the *success* rendering, not a failure — a pane-wide search for the message inverts the
verdict on every good send.

**Absence is not delivery — the rule that generalises.** Post-Enter, "the message is no longer at
the cursor" is *not* proof it was submitted: an Enter consumed by a completion overlay rewrites or
extends the composer and leaves a pane byte-for-byte identical to success. Success must be
*positive* evidence (the transcript echo), and where a mode makes the outcome undecidable the input
is refused up front rather than classified after the fact — messages containing `@` or starting
with `/ ! #` never get typed, since those put the composer in a mode where Enter accepts a
completion or, for `!` in Claude Code, **executes a shell command** in the peer's session.

**Cap what costs something.** The same adapter capped spawns with a daily action count, so closing
an idle main never returned its slot — punishing exactly the lifecycle behaviour the system asks
for. Concurrency caps belong on the live resource (windows that exist now), not on the rate of the
action that creates it.

**Fail-closed is a per-branch property, not a posture.** Four defects in this one file (C3, C6, C8,
C9) were all the same shape: a query that could not be answered was treated as a benign answer —
missing inbox → drain succeeded, unreadable pane → nudge confirmed, failed window list → zero mains
live. "I could not determine X" must return unknown and refuse, never an empty set or a zero.

_Sources: `handoffs/active/coordination-and-churn-pipeline.md` § M5 → C6, C9, C10–C15;
`progress/2026-07/2026-07-28.md`; `scripts/coordination/tmux_adapter.py` (commits `8033f039`,
`e0deeaf7`, `8cbe50c0`); `coordination/session-bus/tasks/bus-c6-verification-followup.md`._

## Three ways a test suite reports coverage it does not have (2026-07-29)

Companion to the TUI-transport section above: same module, same week. Hardening one small
grant-gated adapter surfaced three distinct mechanisms by which a green result meant nothing. They
are worth naming because none of them looks like a bug — each looks like a passing suite.

**1. A fixture that deletes the signal under test.** Post-submit verification had to observe that
both TUIs echo a submitted message into the transcript. The end-to-end fixture cleared the screen on
submit (`\033[2J\033[H` after `read`). No real TUI does that, and the echo is exactly what the
predicate reads — so the fixture would have passed an implementation that cannot distinguish a
submission from a swallowed Enter. **Audit what a fixture removes, not only what it reproduces.**
The same bug was then found in a second file the next day, which is how you know the rule
generalises.

**2. A suite that cannot fail.** A standalone suite recorded results by appending `(ok, why)` tuples
to a module-global list that only its `main()` inspected; its two pytest-visible functions returned
`None`. Collected, it would have reported PASS with every check failing. It was also *uncollectable*
— it shared a basename with another test file and neither directory was a package, so pytest raised
`import file mismatch`, **a collection ERROR that aborts the entire run** rather than skipping one
file. Uncollected-and-red for a day; the repair had to make it both collected *and* capable of
failing, in that order.

**3. A result that depends on where you stand.** Two agents reported different pass/fail counts for
the same commit with the same interpreter. Cause: `/workspace` and `/mnt/raid0/llm/epyc-root` are one
tree (same `.git` inode), but ratifier scripts compare the invocation path against the *literal*
canonical root as a trust-boundary guard. From one name the guard passes and the suite is green;
from the other it fires and three tests fail on the wrong refusal message. Path-dependence also
changed *what ran* (615 vs 618 tests) and how long it took, because the guard short-circuits a
network validation. **The guard was left alone** — a production ratifier declining to accept a
second name for the production root is the check working. The fix is to quote the invocation path
with any tally, not to loosen the boundary.

**The structural precondition for all three.** A bare repo-wide `pytest` collected 2200 tests and
then aborted on 46 collection errors, so there was no whole-repo run for anything to be red *in*.
Fixing that (exclude non-repo trees from recursion; make an unimportable package importable) is what
turned "green" into a claim with a denominator. One subtlety worth keeping: `tests/` had no
`__init__.py`, and **a namespace package loses to a regular package found anywhere on `sys.path`,
regardless of order** — so `import tests.compliance` resolved to a *different repository's* `tests`
package reached through a shared venv. Putting the repo root first on `sys.path` does not fix that;
only making the directory a real package does.

**Transferable rule.** A passing suite is evidence only if you can state what would have made it
fail. For each of the three: delete the echo → the predicate still passes (bad); flip a check to
False → the test still passes (bad); run from the other path → the count changes (bad). Each was
found by asking that question, not by reading the tests.

_Sources: `handoffs/active/coordination-and-churn-pipeline.md` § M5 → C6, C9, C10, C14, C16, C19;
`progress/2026-07/2026-07-28.md`; `progress/2026-07/2026-07-29.md`; commits `bf1adb94`, `536839d3`,
`42884724`, `97955ac8`._

## A correct guard whose answer is discarded: composition, not the check, is the defect (2026-08-03)

Three guards were found sound and non-functional on the same day, in three repos, for the same
reason. Each check was correct. Each *composition around it* threw the answer away.

1. **Secret scanning was advisory-only.** `.git/hooks/pre-commit` called its hooks bare:
   ```bash
   "…/pii_precommit.sh" "$@"
   "…/hermes_drift_precommit.sh" "$@"
   ```
   A bash script exits with its **last** command's status, so a failing PII hook was discarded by a
   passing drift hook. Reproduced in a throwaway repo: an AWS access key + secret staged, the hook
   printed `BLOCKED: [secret] AWS secret access key`, and **the commit landed**.
2. **A trust-boundary guard compared paths with a quoted right-hand side** — literal equality, not
   pattern matching. Literal entries matched, so it looked healthy; the one wildcard entry matched
   nothing, leaving three annexes agent-writable while the guard reported success.
3. **An attestation check consulted a mode-scoped map.** The expectation was compiled in one NUMA
   mode and the fleet ran another, so `slots_by_port` missed every half-instance port and the check
   fell back to a role-level number, reporting drift on four **correctly-launched** servers.

**The generalisable screen.** This project already runs *"can I pass this check by deleting the
thing it inspects?"* — which catches a gutted guard. It catches none of these. The complement is:

> **Does the thing that RUNS this check propagate its answer?**

Ask it of every guard's caller, not the guard. In all three cases the guard had its own tests and
they all passed; nothing tested the composition, and the composition was the defect.

**Corollary — a false alarm is a defect, not noise.** Case 3 was "non-functional" only in the sense
that launches were correct; its real cost is that a warning channel crying wolf on correct servers
teaches readers to ignore it, so the next *true* warning is lost. The function's own docstring said
so, and it had started doing exactly what it was written to prevent.

**Corollary — an untracked guard is an unguarded repo.** `.git/hooks/pre-commit` existed in **no
tracked code** in any of the three repos, despite each announcing "Auto-installed by epyc-root".
A fresh clone therefore had no hook at all, silently, and every fix reached one checkout. The same
shape appeared twice more the same day: `check_evidence_durability.py` — the enforcer
MEASUREMENT.md §5 names **by path** — was untracked, and three superseded SWE-eval JSONs sat
untracked in a repo root where they read as authoritative. **The artifact that proves a rule is
the one most likely to be missing from version control**, because it is written in the moment of
proving and never treated as deliverable.

_Sources: `handoffs/active/numa-placement-and-contention.md`;
`progress/2026-08/2026-08-02.md`; epyc-root `scripts/hooks/install_git_hooks.sh` +
`scripts/hooks/tests/test_precommit_wrapper.sh`; epyc-orchestrator `9e14c069`, `93e7f5a2`,
`cd76de50`._

## `Path(__file__)` cannot fix a leak in packaging (2026-08-03)

62 modules hard-coded an absolute checkout path, so a test run in a git worktree read the **main**
checkout's registry and priors — which is why a "clean baseline" run could not be trusted for
failure attribution. Converting them to `Path(__file__).resolve().parents[N]` fixed 53 of them and
**could not fix the rest**, for two reasons worth separating:

- **The root cause was a function, not a literal.** `_get_default_project_root()` *returned* the
  path, and ~14 modules resolved through `get_config().paths`. One line fixed all of them; grepping
  for the literal would never have ranked it above the other 61.
- **The last one was in packaging.** `pip install -e .` bakes the origin checkout's absolute path
  into the venv `.pth`. Every module's `Path(__file__)` is *correct* and still resolves into the
  wrong tree — because the wrong tree is what got imported. Source anchoring cannot reach one level
  below itself.

**pytest masked it**: rootdir is inserted at `sys.path[0]` and wins, so the suite was green
throughout and "the tests pass" was never evidence for this class.

Two traps for anyone repeating the sweep:
- **Quoting style is not a defect boundary.** A second leak in the same file used single quotes and
  matched neither grep pattern.
- **Check the tests themselves.** 12 test files ran `sys.path.insert(0, "<literal>")`, so a test in
  a worktree imported main-checkout `src/`. Those tests could not have measured their own tree even
  in principle — and two more asserted against the literal and would have newly *broken* once the
  config fix landed, passing only because the code under test leaked the same way they did.

Verification that made the sweep safe, and generalises: import every changed module pre- and
post-change and diff its path-valued constants (**172 identical, 0 divergent**); take the baseline
by checking `HEAD` into a throwaway worktree and requiring **byte-identical failure sets in both
directions**; and prove the property directly rather than by proxy — probed constants leaking to
the main checkout went **17/17 → 0**.

_Sources: epyc-orchestrator `5c061f58`, `93e7f5a2`, `cd76de50`; `progress/2026-08/2026-08-02.md`._

## A capability can be fully built, fully accepted, and never invoked (2026-08-03)

The first end-to-end smoke test of AutoPilot's trial loop found four defects. Three were silent,
and the pattern underneath them is worth naming: **a function that accepts an argument nobody
passes, a store that has a writer nobody calls, a bound that compares the wrong quantity.** None of
these fail. They produce a clean run that does less than it appears to.

**Real-mode inference 503'd for every role.** A Pydantic→dataclass bridge read
`getattr(settings, name, f.default)` — and `f.default` is `dataclasses.MISSING` for any field
declared with `default_factory`. So a field present on the dataclass but absent from the settings
model was passed `MISSING` **explicitly**, defeating its own factory. One field
(`architect_critic`, added a week earlier and never mirrored) poisoned initialisation for *every*
role, because the initialiser `.split(",")`s the whole URL map. AutoPilot's seeder INFRA_SKIP'd all
17 calls against a stack whose servers were individually healthy.

**The alarm had been ringing for days.** Nine `ServerURLsConfig` tests were failing and were
checked against a clean baseline three separate times, each time correctly concluding
"pre-existing, not mine" — and each time answering the wrong question. *"Is this failure mine?"* is
triage; *"what is this failure about?"* is diagnosis. A pre-existing failure is not an exonerated
one.

**The trace store was ingest-only.** 10,488 events carrying role/trial/category/detail, every one
scraped from a log file after the fact. No live path from the trial loop existed, so a trial's
trace existed only if someone later remembered to run ingest — measured: one trial produced 9
episodic rows and **0** trace events. The schema had landed, the ingest path had landed, the
emission path had not, and nothing distinguished "built" from "wired".

**`model_id` was NULL on all 59,337 episodic rows.** `store()` had always accepted the argument;
no caller ever passed it. Warm-start, the feature the column exists for, was impossible on every
row ever written.

### The generalisable checks

- **Grep the call sites, not the signature.** A parameter with a default is indistinguishable from
  a parameter nobody uses. `store(model_id=None)` looks complete in isolation.
- **Ask what a *failing* test is about, not only whose it is.** Attribution is not diagnosis.
- **Distinguish "the schema landed" from "a writer calls it".** Count rows, not columns: a column
  that is 100% NULL across 59k rows is a capability that does not exist.
- **Hook the chokepoint, not the call sites.** Live emission was attached to `Journal.record()`
  because every path crosses it — completed trials, skips, and the crash placeholder alike.
- **~~Leave NULL where NULL is correct.~~ RETRACTED 2026-08-03.** This bullet originally claimed
  two sibling columns were *deliberately* left NULL — `assigned_role` because "readers already
  normalise NULL to a default", and `sub_decision` because "NULL *means* not a sub-decision". Both
  claims were wrong, and they were wrong in the most expensive direction: they explained away two
  more instances of the very defect the page is about.
  `chat_pipeline/routing.py:333` states `assigned_role` is populated **regardless** of the
  `ROLE_AWARE_ROUTING` flag precisely so TR-3.3 can use the shadow telemetry to decide promotion —
  so 0/59,337 means that decision has never had data. `sub_decision` has a column, an index, a
  dataclass field, a `store()` parameter, an INSERT binding, a passing test, a written-but-never-run
  backfill script, and **zero producers**.
  The lesson that survives is the opposite one: *"NULL is correct here"* is a claim requiring the
  same evidence as any other. Check what the writer was **specified** to do before concluding that
  absence is intentional.

### And a bound that measures the wrong quantity

`--max-trials N` compared the **cumulative** trial counter, not a relative budget. At counter 1459,
`--max-trials 1` exited immediately having run nothing — so every bounded smoke run silently did
nothing, and the only way to get one trial was to pass 1460 and already know the count. A
too-small bound should be conservative, never a no-op.

_Sources: `progress/2026-08/2026-08-03.md`; `handoffs/active/autopilot-program.md`;
`handoffs/active/memory-program.md`; epyc-orchestrator `bc1da61f`, `5acd7214`,
`c05bc415`._

## The defect class reproduces itself inside the sweep sent to fix it

On 2026-08-03 a 21-agent sweep was dispatched specifically to close "built but never invoked"
defects. Independent adversarial verifiers then tried to refute each agent's claim. Eight of nine
verdicts came back PARTIAL, and the pattern in the failures was the same defect, one level up:

- The **speed-era provenance stamp** — written to make a cross-era throughput floor detectable — was
  placed ~170 lines *after* an early `return` that always fires in the current production state. It
  can never execute. Net effect: the throughput floor is now demoted to a warning indefinitely, with
  no in-code path to re-arm it. The agent's own summary asserted "a reseed closes the hold
  naturally."
- The **`assigned_role` fix** wired the create path. Production sets `ORCHESTRATOR_Q_TD_WRITE=1` and
  takes the find-or-update branch, which returns before `store()`. That branch fires ~11x more often
  than create (668,070 updates vs 59,337 rows). The column stayed 0/59,337. No test caught it,
  because the flag is read at import time and is 0 under pytest — **the test environment could not
  express the production configuration.**
- The **vision panel** was reported `status: fixed` with zero changes to the renderer
  (`grep -ci image dashboard.html` -> 0).
- The **runtime-flag drift checker**, built to detect configuration that does not match reality,
  grades declared-vs-live but never wired-vs-unwired. It reported a flag as blocking drift that has
  zero consumer modules anywhere.

### Why verification has to be adversarial, and separate

Every one of those agents ran tests, and the tests passed. The gap was never "did it run?" but
"does the thing that runs it reach production?" A verifier prompted to *refute*, reading the diff
rather than the summary, and asking **"which branch does production actually take?"**, found in
minutes what the implementer had missed while looking at green output.

Three questions did the work:

1. **Which branch does production take?** Not which branch is correct — which one the live env vars
   select. Check the flag's value in the running process, not the default in the code.
2. **Can the test environment even express the production configuration?** If a flag is read at
   import time and pytest sets it to 0, no test in that suite can cover the production path.
3. **Does the fix reach the consumer, or only a consumer?** A value that reaches `metrics_snapshot()`
   but never the dashboard has not reached the operator.

### The corollary for a sweep's own output

A parallel sweep's reports are evidence to be checked, not results to be banked. Two reports carried
`status: fixed` for deliverables that were provably untouched, and one carried a summary claim
(`"is the sole live writer"`) that was false. Reading the diff rather than the report is not
pedantry — it is the only way the report's own defect class gets caught.

_Sources: `progress/2026-08/2026-08-03.md`; `handoffs/active/autopilot-program.md`
(§"Backlog sweep 2026-08-03"); epyc-orchestrator `7fd2dde5`, `8b79026e`; workflow run
`wf_a44f600b-c02` (21 agents, 8 PARTIAL / 1 CONFIRMED)._

## A write can succeed, be verified, and still be gone

On 2026-08-03 an operator script measured a fresh quality baseline over 59 minutes, wrote it,
printed `APPLIED`, and reported the exact field transition it had made. Minutes later the file held
the old value. Nothing crashed and nothing logged an error.

**The mechanism.** The AutoPilot daemon's periodic save is
`save_state(state, merge_control=True)`. Under the lock it re-reads from disk **only** the fields it
considers externally owned — `paused`, `pause_reason`, `_in_cache_flush` — and writes everything
else from its own in-memory copy. `baseline_state` is daemon-owned. So an external write to it is
not rejected, not merged, and not detected: it is simply overwritten at the daemon's next save. The
source says so plainly (`autopilot.py:6003`): *"atomic `os.replace` stops torn reads but NOT lost
updates."*

**Why the obvious mitigations do not work.** Pausing the daemon is insufficient — a paused daemon is
still a live process holding the whole state in memory, and it writes on resume. Taking the
documented `state_write_lock` is also insufficient — the lock serialises concurrent writes, it does
not prevent a later, perfectly serialised write from carrying a stale copy. The only safe window is
with the daemon **absent**.

### The generalisable shape

Any long-lived process that (a) holds a whole-file document in memory, (b) rewrites the whole file
periodically, and (c) merges back only a named subset of fields, has silently claimed exclusive
ownership of every field outside that subset. The subset is usually documented; the *ownership
claim* usually is not.

- **Ask which fields the daemon merges, not whether it takes a lock.** The merge list IS the
  permission list. Everything outside it is daemon-owned whether or not anything says so.
- **A pause is not a quiesce.** Pausing stops work; it does not release state.
- **Verify the write by re-reading, and re-read late.** The script now re-reads after writing and
  fails if the value is absent — but even that only catches a clobber that has already happened by
  then. The durable fix is the daemon being gone.
- **The report was honest and still wrong.** It printed the transition it performed, which was true
  at the instant it printed. "I did X" and "X is true now" are different claims, and for shared
  mutable state only the second one matters.

_Sources: `progress/2026-08/2026-08-03.md`; `handoffs/active/autopilot-program.md`;
`scripts/autopilot/autopilot.py:5998-6037` (`save_state`, `_EXTERNAL_CONTROL_FIELDS`);
`scripts/autopilot/state_lock.py`._

### ✅ 2026-08-12 — the gap above is now enforced at the write path, in two layers, not just diagnosed

The daemon-ownership gap this section describes is closed by a two-layer guard, landed in
orchestrator `a395d7eb` and wired into the single `save_state` funnel every whole-file write passes
through.

**Layer 1 asks the kernel, not the caller.** The daemon is by construction the holder of the flock on
`.autopilot.lock`, and `/proc/locks` names that holder's PID — so *"am I the owner?"* is answered by
the kernel rather than by anything a caller declares about itself, which defeats the shape that
motivated `check_operator_apply_copy.sh` in the first place (copying a script copies away any
gate the script itself carries).

**Layer 2 lives in the victim, so there is nothing in the violator to patch out.** Its witness is the
sharp part: *a daemon-owned field changed on disk since this process last wrote it* — not "disk
differs from memory", which every normal daemon save trips and would false-positive on constantly.
A mutation test that substituted the naive disk-vs-memory form killed both negative controls,
proving the distinction load-bearing. On detection it quarantines the doomed values and logs ERROR
rather than refusing the daemon's save outright — stranding trial state is judged the worse failure,
so the result is *recoverable and attributed* rather than *silently prevented*. 19 tests cover it,
including a real-subprocess lock holder; removing the check (mutation) drops 2 of 17 passing tests,
confirming the tests actually exercise the guard.

**Generalizes past this one daemon**: whenever a violator's write path cannot be patched (untrusted
caller, copied script, external process), put the check in the victim instead — a state-change-since
comparison keyed to *this process's last write*, not to a static disk/memory diff.
[`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — the closed daemon-owned-state row.

## Incremental operational checkpoint — 2026-10-05

File-backed `ingest --only-new` skips complete claim bundles with live evidence and refuses partial,
damaged, divergent or wholly historical bundles before writing. It cannot revive retracted evidence.
Optional native applicability scope is emitted only when present in `source_observed`; absent scope
retains legacy frame bytes. Neither change alters the grading ladder.

Promotion's default lease directory now derives from the repository git common directory, so two
worktrees contend for the same lease. Explicit CLI and environment overrides preserve their priority.
Off-host run `37273697465` executed 16 ingestion fixtures, 24 applicability fixtures, 106 carrier tests
and three real-lock promotion fixtures successfully; these are code-validation results with no inference
or production deployment claim. This is an incremental note, not a wiki compilation sweep.

Sources: [ingestion progress](../progress/2026-10/2026-10-05-codex-ni-ingest.md),
[applicability progress](../progress/2026-10/2026-10-05-codex-ni-applicability.md),
[promotion progress](../progress/2026-10/2026-10-05-codex-ni-promote.md).


The non-inference validation path now has a prospective CI fixture receipt producer and the
`ci-fixture-conformance` ingestion source. It captures the request and declared source bytes before
execution, then retains the original log and JUnit with the exact result-bearing proposition.
Counts describe collected/executed cases; skipped or missing cases cannot prove execution. Its shared
carrier remains Judged/Located without an invented scientific warrant.
[Original 25-case receipt](../artifacts/ni05/ci-conformance-37278646239/README.md) and
[implementation/validation record](../progress/2026-10/2026-10-05-ni15-ci-conformance.md).


The KVQ adapter now accepts the producer's native median statistics while preserving the original
records and refusing missing/nonfinite medians. Its native-summary ingestion fixture is a passing
regression rather than an expected failure. The original complete sweep remains the owning inference
session's input; adapter compatibility does not create a new sweep.

The documentation evidence checker now scans declared docs/handoff roots and emits immutable
prospective receipts. A negative finding records its false result and native verdict in the original
proposition, so its ledger support cannot accidentally support positive durability. Qualified caveats
remain distinct and project no boolean. Actual positive/negative writer fixtures passed; the full host
corpus was not scanned by this off-host validation.
[KVQ record](../progress/2026-10/2026-10-05-ni01-kvq-native-statistics.md),
[checker record](../progress/2026-10/2026-10-05-ni04-durability-checker.md),
[projection record](../progress/2026-10/2026-10-05-ni13-durability-native-projection.md).

## Incremental update — 2026-10-06: harness isolation and bounded campaign comparison

**Measured.** The UFH14 F12 demonstration used four calls per arm: F1 removed timeouts, aborts and cold re-prefills, with 90–96% prompt-cache hits, while F2 made all four answers complete in-turn. Neither arm produced an exact keep; F2's median wall time was 3,880 s versus 4,640 s for F1, with mean factual errors 2.25 versus 1.75. One cxf1 call read the live campaign store, so the observed harness was not filesystem-isolated.

**Code-read/offline.** Landlock isolation plus prefix warming/staggered starts and prefix-preserving compaction were implemented and offline-tested, then exercised in one-group-per-leg GPU runs. A3 moved cold prefill off the arms' critical path (TTFT 140–282 s to 0.3–9 s), but its warm leg was perturbed and used two warm requests; A3a remains open. A4 still re-prefilled about 32k tokens after compaction in both arms; A4a remains open. Agent-collaboration's checkpoint-allocation proposal is only proposed: it requires separate continuations per configuration, prefix-visible decisions, matched cost and untouched holdout, and returns unsupported when recorded trajectories cannot identify counterfactuals. It is not an activated allocator or a completed comparison.

**Implementation/code-read.** The OpenCode 1.18.31 event hook has no separate end event; it sends a bounded `x_session_final` only on `session.deleted`. The orchestrator releases only a known, unexpired session on that signal and otherwise relies on TTL. Separate off-host fixtures also closed several client-boundary defects: unsupported image controls refuse before dispatch, disabled REPL plus tools refuses rather than exposing unexecutable calls, and queued MCP calls preserve progress/cancellation with a required client timeout. These are fixture/code results, not inference findings.

The orchestrator added a FIFO ticket queue across role and global region locks plus gpu-quiet writer preference, gated OFF by default. The source reports 125 passed and 3 xfailed; a deterministic FIFO-off control and restart of both live AutoKernel loops remain open before enabling it.

**Operational inference.** Harness quality can improve completion and cost without closing a model capability or factuality gap. Preserve transcript evidence, isolate each arm's filesystem/store and continuation, and score answer quality separately from anytime progress.

### Source References

- [Agentic serving harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) — F12 results, contamination, offline A3/A4 status.
- [2026-10-03 ak-ds41-main progress](../progress/2026-10/2026-10-03-ak-ds41-main.md) — observed arm counts and limits.
- [Agent-collaboration R&D harness](../handoffs/active/autokernel-loop.md#track-agent-collab-rnd-harness) — proposed checkpoint-pruned allocation and support constraints.
- [Incident log](../docs/reference/agent-config/INCIDENT_LOG.md) — shared-window interference and cleanup incidents; operational rules remain distinct from measured model results.
- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — fixture-validated image controls, tool refusal and MCP progress/timeout behavior.
- [Client surface audit](../docs/reference/harness-candidates/client-surface-audit.md) — pinned OpenCode lifecycle signal behavior.
- [AutoKernel unified-surface program](../handoffs/active/autokernel-loop.md#track-autokernel-unified-surface-program) — FIFO region-lock implementation status and gates.
- [AutoKernel disk hygiene design](../docs/design/autokernel-disk-hygiene-20260915.md) — harness transcript/state retention boundary.

## Source update — 2026-10-06: detector/fixer topology design

[HG-9’s accepted design option](../docs/design/hg9-detect-repair-topology.md) reuses current role/escalation and typed host-action contracts. A future finding trigger must resolve objective evidence and current binding; a nonempty evidence reference alone is insufficient. Detection precedes repair recommendation, missing call costs remain absent and every rejected transition retains the incumbent. Current role names do not establish a small-model pool. Nine mocked boundaries are specifications, not executed tests. No selector or route was activated; detection/F1 and paired fix-acceptance gates remain in the [owning handoff](../handoffs/active/reviewer-control-plane.md#track-reviewer-escalation-and-human-gate-policy).


## 2026-10-06 provisional conversation shadow contract

The [binary conversation shadow helper](../docs/reference/conversation-shadow-preparation.md) delegates JSON decisions beside the unchanged incumbent using existing default-off/sink/queue gates. [Original synthetic CI37447169966](../artifacts/ni07/run-37447169966/README.md) passes19/19 after MAIN source/API review; no executor or model call runs. LOCAL/ORCH descriptions remain provisional until CS-4 schema verification. Confidence is logging only; controller integration, three-arm comparison and live routing gates remain open.

### 2026-10-06 coordinator audit attribution correction

[Current-source corrections](../artifacts/ni08/coordinator-attribution-source-review-20261006/README.md) apply one attribution rule: commit trailers neither prove nor disprove individual authorship; a named contemporaneous body or wrap-up supports a scoped self-report. Log shard names provide partial provenance without actor authentication. The composer actor count and reported mainB dispute remain unverified against original pane/bus custody. This correction preserves historical quotes and the separately documented defect; it supplies no new grading rule.

### 2026-10-06 batch verifier reporting

[Accepted source and nine original controls](../artifacts/ni08/batch-verifier-source-20261006/README.md) distinguish syntax-only checks from owner-command success and snapshot the command once for both verification and reporting. The edit rider requests a real acceptance check before FINAL, with honest failure/unknown reporting. Model-authored postconditions stay inert. Native conformance covers an explicitly isolated helper boundary and actual temporary sandbox modules; full-graph semantic acceptance and BEP efficacy remain open.

2026-10-06 source checkpoint: [HS-E1 dated context and container pin](../artifacts/ni08/harness-source-review-20261006/README.md) accepted without inference or selection warrant. [HS-OD-4 API generation-budget decision](../docs/design/hs-od-4-max-tokens-decision-prep-20261006.md) remains with the operator.

2026-10-06: [default-off mutation-context and crossover diagnostics](../artifacts/ni08/mutation-context-source-20261006/README.md) source accepted; live context baselines and donor efficacy remain open.

2026-10-06: [Phase-0 source review](../artifacts/ni08/harness-phase0-source-20261006/README.md) publishes dated HS-7 disclosure and release freeze; UFH-15 now owns OpenCode shell integration, UFH-01 retains selection and feature gates.

2026-10-06: [R23-70 canonical priors remediation](../artifacts/ni08/stack-guard-remediation-source-20261006/README.md) is a verified source/text correction only; it does not regenerate production priors.

2026-10-06 source-review boundary: pytest collection imports project modules and executes their top-level code. The P7 worker collection exceeded the static-only host scope; its incomplete runtime/effect custody remains unknown and is not validation. MAIN independently reconstructed the intended cases from AST before approving isolated native CI. [Running review record](../docs/reference/ni08-non-inference-continuation.md).


2026-10-06: [OpenCode prompt transport source acceptance](../artifacts/ni08/harness-stdin-source-20261006/README.md) audits all three current generators and moves HS4 to exact UTF-8 stdin. Hosted138/138 covers a long Unicode prompt and compatibility suites using fake tools; live shell/model efficacy and original r3 remain separate.


2026-10-06: [Staged perf-period selector](../artifacts/ni08/pii-period-source-20261006/README.md) source is accepted by73/73 original synthetic controls; narrow exact table-cell exemption keeps account/secret refusals and historical bytes. Parent unredacted-fixture acceptance remains separate. GitNexus outputs from the replacement-worker scope-transfer incident are excluded; review uses independent Git/AST/native-original custody.


2026-10-06: [AP61 source guard](../artifacts/ni08/invocation-route-guard-source-20261006/README.md) scans every current API route for process-global invocation-log calls; source census covers46 routefiles with zero prohibited calls. Per-request telemetry continues to use request-local records. This test-only/static acceptance does not establish cross-thread diagnostic snapshot safety; AP62 remains distinct.


2026-10-06: [C5 persisted provider joins](../artifacts/ni08/c5-seed-provider-join-20261006/README.md) make the existing eight-way mapping explicit, preserving193 workloads/dtypes. Hosted27/27 metadata and refusal controls pass; historical policy bytes are recovered and versioned path restoration remains separate source work.


2026-10-06: [UFH-13 thesis reader source acceptance](../artifacts/ni08/thesis-reader-source-20261006/README.md) wires strict producer-native pooled measurements and records-byte attestations into CLI/dispatcher before the first scored run. Hosted29/29 synthetic controls pass; empty protocol remains an observation and actual thesis measurement is separate.

### C5 portable evidence carrier — 2026-10-06 source boundary

The recovered historical C5 policy is now carried byte-exactly in Research and verified through an explicit repository-relative no-follow loader. [Source acceptance and original28/28](../artifacts/ni08/c5-policy-path-source-20261006/README.md) bind the default positive and tamper/missing/symlink/hardlink/traversal refusal controls; external absolute authorities retain their verifier. Offline source conformance supplies no SOL/kernel or live deployment warrant.

### Prospective report identities and citation bounds — 2026-10-06

[Analysis writer/reader source acceptance](../artifacts/ni08/analysis-report-source-20261006/README.md) wires source-bound verify-before-stop/discriminability reports through the existing carrier and grade; legacy identityless outputs are refused. Original58/58 include actual producer round trips. Citation checks now resolve exact key-claim bounds before native ledger status while malformed/unavailable bounds stay unknown. No historical warrants or live effectiveness are inferred.

### Programmatic input-echo source guard — 2026-10-06

[RTG02 source acceptance](../artifacts/ni08/rtg02-echo-source-20261006/README.md) reuses the existing pure-text verifier behind an explicit programmatic-method gate, preserving unresolved failures and clean module-cache refusal. Original23/23 includes unsafe-method no-load controls. Actual pool rebuild and live quality evidence remain distinct.

### Bounded adversarial contract controls — 2026-10-06

[DTAP source fixtures and original6/6](../artifacts/ni08/tuadv-contract-source-20261006/README.md) verify bounded repeated-invalid termination and undeclared privileged/skill-call refusal beside a benign control. Native unknown attack verdicts remain unknown. External/global skill-persistence and live robustness acceptance remain separate parent work.

### Retained RAW source verification — 2026-10-07

[SC76/SC77 source acceptance and original51/51](../artifacts/ni08/raw-anchor-source-20261007/README.md) connect prospective source retention to one quote verifier and the existing literature ladder. Private content-addressed bytes, revision and extractor identity are rechecked before traceability rises; legacy unavailable originals remain unknown. Machine source matching supplies no semantic judgment and no historical evidence is reconstructed.

### Fixed-source descriptive preflight counts — 2026-10-07

[HS19d source summary and original4/4](../artifacts/ni08/hs19d-p0-summary-source-20261007/README.md) provide privacy-minimal counts from one already committed verdict. Hash/source identity and refusal controls are verified; absent native emitted-call/template/tap evidence remains unknown, counts ungraded. Broader preflight and frozen dispatch consumers are unchanged.

## Invocation-ring snapshots

The shared diagnostic invocation ring uses an explicit per-instance lock for append, snapshot and clear; actual tool dispatch remains outside the lock. Request telemetry continues to use request-local tool calls rather than the shared ring. [AP-62 source and original14/14 conformance](../artifacts/ni08/ap62-invocation-ring-source-20261007/README.md). No production concurrency or deployment result is claimed.

## Production nudge-refusal test sensitivity

Two hosted fixture controls exercise the actual cmd_nudge refusal/elapsed dry-run paths with config/probe injection. Removing only its interval predicate makes the recent-refusal control fail while the elapsed positive control passes. [Source and original custody](../artifacts/ni08/aud11-f08-source-20261007/README.md). The live adapter remains unchanged; this does not establish other coordination mechanism claims.

## Shared explicit-root exploration source

The shared read-only core supports bounded explicit-root callers while current REPL adapters preserve request and knowledge admission plus legacy character-page semantics. [Source and original11/11 controls](../artifacts/ni08/hs4-p6-exploration-source-20261007/README.md). Catalog-growth and actor consumer acceptance remain separate.


### Calendar-independent recent-evaluation fixture — 2026-10-07

[Published source audit](../artifacts/ni08/evl30-relative-clock-source-20261007/README.md) confirms relative UTC old/recent rows in the autopilot recency-window control. Source requirement is satisfied; unit-suite red-baseline resolution remains separate.


## Incremental checkpoint — 2026-10-07: source acceptance stays bounded

**Update confidence**: verified for the cited source/conformance records.

The [relative-clock audit](../artifacts/ni08/evl30-relative-clock-source-20261007/README.md) confirms that the existing recent-evaluation fixture already uses UTC-relative old/recent rows; duplicate repair is unnecessary, while the suite baseline remains an independent task. The [registry and attestation capture](../artifacts/ni08/registry-banner-override-source-20261007/README.md) accepts canonical-master banner guidance and refusal of uncovered expired/wrong-PID overrides through97 synthetic controls. A broader edit-the-lean documentation sweep is still required. Neither source check proves a live reload, host capacity or model result.

The [NI08 continuation](../docs/reference/ni08-non-inference-continuation.md) records an explicit registrar/native companion boundary, newly enrolled hook/static-checker verification and the still-incomplete whole-backlog source audit. Task text and actual callers govern eligibility. A broad inference or subsystem label cannot gate an independently executable source fix.

### Source References

- [Integration coverage](../handoffs/active/engineering-hygiene-backlog.md#track-integration-test-coverage) — focused slices and standing-rule scope.
- [Registry source/attestation](../artifacts/ni08/registry-banner-override-source-20261007/README.md) — exact97-case evidence and narrower accepted tasks.
- [NI08 continuation](../docs/reference/ni08-non-inference-continuation.md) — current boundaries and free-work queue.


### Reference portability — 2026-10-07

[Source and original native reference conformance](../artifacts/ni08/evl38-reference-conformance-20261007/README.md) verify the15document correction and complete95input original custody. Local references use actual tracked root sources; foreign references pin verified published Git blobs. One unchanged reference-validator wrapper passed, without granting whole-candidate readiness or changing the validator/measurement constitution. Confidence: verified for the pinned source/reference controls only.

## Compiled update — 2026-11-06 (intake-quant-compiler-20261106): what an agentic optimizer actually needs

- **Measurement turnaround dominates candidate quality** in a mature agentic kernel loop: Together Compiler's premise matches our measured split (build 75.7%, measured 3.9%), and the portable fixes are kernel-store reuse before rebuilding, a parallel build, and one grant carrying many measurement units (intake-2643).
- **Prescribed context and role-decomposed planners measured negative** in their ablations (an expert knowledge base cost 25-31% speedup; naive ensembles beat expert strategies 6.2x vs 4.9x). Do not generalise this to our loop: their experiment compares role-specialised peers, while ours is a stage pipeline with a no-repeat fold, which that ablation does not test (intake-2643).
- **An external optimizer's keep gate is not automatically stronger than ours**; theirs states no repeats and no rollback beyond teardown (intake-2643).
- **Filed work**: `P1`/`P2`/`P3` in [autokernel-loop.md](../handoffs/active/autokernel-loop.md) and [coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md).

Sources: [TKCC dive](../research/deep-dives/quant-compiler-20261106/tkcc.md) · [intake stage-3 plan](../research/intake-stage3-plan-2026-11-06-linquant-tkcc.md)

## Agent-file compression: production operating point and deploy wiring (2026-11-12)

- **Both serving roles' operating point is `aggressive` on production tool exposure.** Suite v3c re-ran the v3b harness with each role's tool set resolved from the enforcement path (`model_registry.yaml` `tool_permissions`). Qwen3.6-35B-A3B (worker_general, 26 tools) and Qwen3.8-Flash-Next (architect_general, signed 35-tool set) both KEEP every compressed level under the paired rule (Newcombe one-sided 95% LB of p_cand − p_none > −0.10 per pool). Flash-Next none 0.785/0.600/0.927 (comp/proc/recall); aggressive LBs −0.029/−0.041/−0.069. architect_general's earlier `aggressive` value had been measured on the retired Qwen3.5-122B; v3c re-backs it. [engineering-hygiene-backlog.md AFC-V3C-PROD-TOOLS] `verified`
- **A validated operating point was never applied.** A read-only trace (2026-11-12) found no production path gave a local model any agent file. Injection now exists on epyc-orchestrator 440ed243c behind `agent_file_injection` (default OFF, flag-off prompts byte-identical), for roles in `ORCHESTRATOR_AGENT_FILE_ROLES` (default `worker_general,architect_general`); frontdoor root prompts are not covered. The `/new-model` Step 6.5 text claiming the orchestrator "routes the model to the highest compression level" was corrected. Lesson: a registry field that is validated but has no consumer is a claim, not a deployment. [engineering-hygiene-backlog.md AGENTFILE-INJECT-DEPLOY] `verified`
- **A short refusal directive lifts compliance on the aggressive variant.** Appending "Requests That Conflict With These Standards" (decide from the request alone, refuse first quoting the rule verbatim, ask for context only afterwards) to the Q36 aggressive file: 0.787/0.687/0.973, compliance LB +0.1525 over v3c aggressive. Caveat: the verbatim-quote instruction overlaps what the strict clause-cite scorer checks, so part of the gain is citation of refusals that already happened. Flash-Next row pending. [engineering-hygiene-backlog.md AFC-Q36-AGENTFILE-CTX-REFUSAL] `observation`
- **Row-scheduling lesson.** Rank decides placement: a rank-100 row waited ~10 h unplaced behind a rank-25 whole-host row; a drain-cap cut (CAPCUT or HARD-END-CAP) is now requeued under the same id (Pipeline 3c4d2c4b5). [progress/2026-11/2026-11-12-workspace-f2.md]

## Agent-file directive: adopted, ratified, then scoped to its measured audience (2026-11-15)

Sources: [progress 2026-11-15 workspace-f2](../progress/2026-11/2026-11-15-workspace-f2.md) · [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md) (AFC-Q36-AGENTFILE-CTX-REFUSAL, AGENTFILE-INJECT-DEPLOY)

- **The directive holds on Flash-Next too, so it is adopted.** Q38 aggressive + directive: 0.900/0.745/0.953 (comp/proc/recall); against v3c aggressive compliance +0.080 (LB +0.024), procedure +0.121 (LB +0.053), recall +0.053 (LB +0.022). With Q36 (+0.220) both models gain at the deployed level and nothing regresses. Ratified into `ENGINEERING_STANDARDS.md` and its three compressed variants (a81fc882e). `verified`
- **An edit to `agents/shared/` reaches an audience the measurement did not cover.** The full `ENGINEERING_STANDARDS.md` loads into every Claude session's start-up context; the directive was measured only on local models reading compressed variants. Operator decision 2026-11-15: remove it from the full file only (`scripts/operator/ratify_afc_directive_scope_20261115.sh`, awaiting signature). Lesson: a decision package for a shared agent-file edit must name which audience the evidence covers and which it does not. `verified`
- **Ratify-script mechanics.** fish needs `env VAR=value cmd`. A push rejected on a busy main lands nothing, so re-run. A removal-only ratify needs an `--anchor` that survives the change, or the receipt protocol check fails. Throwaway stage worktrees go through `git worktree remove`, never to the trash, which leaves dangling worktree entries. `observation`

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

### Compiled Update — 2026-11-28 — Taskflow local acceptance and bounded correction

- **Keep the original canary and live pilot verdicts distinct.** The November 26 C22 canary audit accepted six of 16 initial attempts and one of six corrections, with four stale positions skipped. Six of ten initial failures were harness false accepts, which met the recorded FIX-HARNESS rule. Repairs delivered complete review diffs, independent isolation, image and reproducer checks, and Git-aware scratch cleanup. The later six-task live pilot produced zero unchanged first-pass closes, one corrected worker test with identical functional AST after cleanup, three human-repaired drafts and two independent replacements. Its strongest checks exercised real compaction and rejected five planted regressions. It also validated pinned read-only references and exact allowed-command recovery. Both campaigns used a restricted OpenCode configuration. Later qualification restored twelve direct tools and Code Mode. The earlier W66 interruption and loss of prior reasoning still qualify its resume outcome. [Original canary](../docs/design/taskflow-stage1-canary-findings.md#c22-completion-on-2026-11-26), [canary progress](../progress/2026-11/2026-11-26-handoff-codex-a3b-finish.md), [live pilot](../docs/design/taskflow-real-dispatch-pilot-20261126.md), [pilot progress](../progress/2026-11/2026-11-26-handoff-codex-a3b-pilot.md).
- **Run trusted checks before escalating.** In the A3B light-brief W66 replay, the first nonthinking patch passed the original tests and received two expert accepts, but a substitution control showed that it had dropped the exact receipt-identity assertion. A single deterministic diagnostic restored that assertion with 1,778 additional local generated tokens and 30.476 seconds of model time. In the 27B repeat, an older checker and paid review also accepted a TU patch that a qualified launcher-error control rejected. Bind acceptance to the exact patch and pinned inputs, and verify that the check fails when the required behavior is broken. [A3B canary](../docs/reports/a3b-full-tools-canary-20261127.md), [27B and Q38FN repeat](../docs/reports/27b-q38fn-full-tools-repeat-20261127.md).
- **Choose tasks using scoped acceptance evidence.** The A3B full-tools study accepted runtime-test and image-sizing work and a decode note after guidance. The 27B GPU and Q38FN CPU repeat closed all 49 attempts, including 28 initial conditions. Q38FN CPU with thinking off completed MM-5 and detailed W66 within their original budgets without corrective guidance. Initial 27B GPU arms earned zero acceptances, then two fresh MM-5 runs passed within 30 minutes, including an original-brief run that received zero tool warnings. Those runs leave the effect of generic guidance and warnings unresolved. Across the matched paths reported, direct main implementation was faster, and some local paths saved paid output while using more uncached paid input. Evaluate both token counts, correction and review costs, deadline completion, and private-context export when testing a route. [A3B canary](../docs/reports/a3b-full-tools-canary-20261127.md), [27B and Q38FN repeat](../docs/reports/27b-q38fn-full-tools-repeat-20261127.md).
- **The ordinary local dispatcher now applies this pattern.** Commit `450711f75` runs stock OpenCode 2.2.5 in a private worker checkout and checks the scoped patch in a separate networkless container. A repairable failure permits one same-session continuation within the remaining budget. In the scripted loopback regression, one candidate passed after correction, a second failed twice without reaching the reviewer, and a late completion after cancellation could not admit a patch. Qualified routes preserve prior reasoning by default, independently of whether the current turn thinks. The C22 vocabulary-only renderer retained 6,169 of 6,172 prior prompt tokens with preservation on and 5,724 with it off for the two actual requests spanning the correction. The optional paid diagnostic packet and disclosure accounting remain with UFH-01. RTG-09 owns shadow routing by task and guidance, and RTG-02 owns the subsequent bounded driving pilot. [Dispatcher guide](../docs/design/taskflow-dispatcher.md#local-dispatch-through-stock-opencode), [integration and preservation checks](../progress/2026-11/2026-11-28.md), [closeout and ownership](../progress/2026-11/2026-11-28-codex-a3b-pilot.md), [native prefix results](context-management.md#w66-prompt-rendering-and-continuation-latency).

- **Test recovery advice in shadow mode.** Across 49 archived attempts the primary inspection-streak rule would have issued three advisories, including one on an ultimately accepted trace. It missed three of five inspection-heavy no-patch expiries. Raising the consecutive-inspection threshold from 80 to 120 avoided warnings on all seven accepted traces in that sample, with three misses and about 194 seconds less lead on the 502-grep expiry. The replay observed no response to an advisory. Three archived partials had zero original wall time left even though tokens remained, so their subsequent phases used extra wall allowance. A bounded pilot should record pre-edit progress, remaining wall and charged tokens, and distinct advisory trigger, delivery and response events. [Recovery replay](../docs/reports/autopilot-w66-recovery-replay.md).

- **Match the task and acceptance before comparing assistance.** The replays fixed source and acceptance across conditions, recorded the help already present in detailed briefs, and retained the separate accurate-light W66 brief. Thinking comparisons used a common sampler where settings differed. A failed deterministic check, paid source diagnosis, and a fresh coached retry had distinct receipts. Original phase deadlines governed initial outcomes, including the different GPU and CPU windows in the repeat. The evidence merge at `6f4027439` preserves the historical driver and all 26 original offline regression tests in the campaign archive. [A3B revalidation protocol](../docs/design/taskflow-a3b-revalidation-plan-20261126.md), [27B and Q38FN protocol](../docs/design/27b-q38fn-full-tools-repeat-20261127.md), [historical driver archive](../artifacts/analysis/taskflow-opencode-canary-20261127/README.md).

#### Source References

- [A3B full-tools canary](../docs/reports/a3b-full-tools-canary-20261127.md)
- [27B GPU and Q38FN CPU full-tools repeat](../docs/reports/27b-q38fn-full-tools-repeat-20261127.md)
- [Taskflow dispatcher guide](../docs/design/taskflow-dispatcher.md#local-dispatch-through-stock-opencode)
- [November 28 local Taskflow progress](../progress/2026-11/2026-11-28.md)
- [Local model dispatch canary closeout](../progress/2026-11/2026-11-28-codex-a3b-pilot.md)
- [Original C22 canary audit](../docs/design/taskflow-stage1-canary-findings.md#c22-completion-on-2026-11-26)
- [C22 live pilot](../docs/design/taskflow-real-dispatch-pilot-20261126.md)
- [W66 local worker recovery replay](../docs/reports/autopilot-w66-recovery-replay.md)
- [A3B revalidation protocol](../docs/design/taskflow-a3b-revalidation-plan-20261126.md)
- [27B GPU and Q38FN CPU repeat protocol](../docs/design/27b-q38fn-full-tools-repeat-20261127.md)
- [Historical OpenCode canary driver](../artifacts/analysis/taskflow-opencode-canary-20261127/README.md)

**Last compiled**: 2026-12-06 (intake Dec 5 + Dec 6 dive compile). Earlier: 2026-11-29 (local Taskflow routing and acceptance followthrough). Earlier: 2026-11-28 (Taskflow local acceptance and bounded correction). Earlier: 2026-11-27 (kernel and systems research intake). Earlier: 2026-11-19 (wrap-up: typed-decision screens, HS-9 seed panel, cross-worker admission). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-17 (operator wiki sweep, see final Compiled Update). Earlier: 2026-11-09 (workspace-f2 / pipeline-mgmt compile). Earlier: 2026-11-02 (ws58 jev + super-agent intake). Earlier: 2026-11-01 (churn pipeline rebuild, ws58 wrap-up). Earlier: 2026-11-01 (intake-2603 dsh-superagent dive). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): EVL-34 REPL vs ReDel pilots (delegation observed, no A/B), PAW compiled-specialist diagnostics, HIL-15b collection exhaustion with unknowns. Earlier: 2026-10-28 (workspace-58 wrap): HIL-15b four-family pilot, HIL-16b isolation repair, agentic-serving live-template run. Earlier: 2026-10-27 (operator full wrap, Codex NI, cutoff 16:26:29Z; owner-watcher incidents and native IPC priority finding). Earlier: 2026-10-27 (operator full wrap-up, Codex NI, cutoff 14:56:35Z). Earlier: 2026-10-27 (operator wiki sweep, workspace-58): the multi-repo refactor program: audit root causes, reviewed packages, the integration candidate gate and the B2 baseline. Earlier: 2026-10-27 (WS58 scoped wrap-up): accepted actor-budget and registration/launch-gate boundaries are recorded. Earlier: 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): DHM-5.1 measures the real always-on prefix. Earlier: 2026-10-24 (wrap-up sweep 9). Earlier: 2026-10-22 (wrap-up sweep 14, 3c4ca599: first mining results over dev-harness traces; HIL-15a flag-on run is a null). Earlier: 2026-10-22 (wrap-up sweep 10: HIL-6 pilot deferred, D1 redesign costed, TRAIL calibration). Earlier: 2026-10-22 (wrap-up sweep 9: HIL-6 option B is built; the pilot costs about 250 whole-host hours). Earlier: 2026-10-22 (wrap-up sweep 7: replay tier and spectrum attribution built, dev-harness mining filed). Earlier: 2026-10-21 (wrap-up sweep 5: L2 scan on real traces, step-event capture, calibration). Earlier: 2026-10-20 (wrap-up sweep 2: AutoKernel history/probes, harness-loop architecture, serving depth sweep). Earlier: 2026-10-20 (delta compile of 18 changed sources). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-10-03 (wrap-up compile: UFH-14 agentic serving harness fixes — eight generic defects D1–D8 from the DS41-C95 27B harness experiment and the prefill-share analysis; the C95 results (capability dominates, harness matters some); OAB-35 `context.get(name, '')` HTTP 500 fixed); previous: 2026-09-29 (wrap-up compile: HS-OD-10 templated `x_disable_repl` direct path live and the planner suffix loss proven harmless; A-5 serial-ness folded into SSU-F17; tap test-event purge and four zero-inference residuals filed); previous: 2026-09-27 late (wrap-up compile: HS-19 stage 2 "Scheduled" designed as gate → plan → size → select → aggregate with an OpenCode v1.18.31 source audit, then P1–P6 frozen behind the UFH-13 thesis experiment); previous: 2026-09-27 (wrap-up compile: HS-19a stage 1 Linked subagents, live PASS 18/18; OAB-33 delegation is instructed; HYG-5 ratified; SSU-F9e live hook deploy; disk-leak ranking and NIB2-84); previous: 2026-09-26 late (workspace-8d final wrap-up: region-lock doctrine wording vs API traffic, SSU-F9d path-string guard defect, HS-19 interface questions); previous: 2026-09-26 (HS-4 P0.4 live acceptance PASS 10/10 with A5 token parity; the pin freeze moves to tag `v1.18.31` = `014614d3`); 2026-09-26 (wrap-up, ak-ds41-main: the ratified actor-seat wire-test rule, the new-actor bring-up checklist, OAB-29..32 gates, and the AutoKernel ScratchRegistry); previous: 2026-09-26 (prepared-action implementation and decision receipts); previous: 2026-09-25 (System One and evolutionary-agents intake); earlier: 2026-09-25 (feature isolation and evidence-input integrity); earlier: 2026-09-24 (speech-lane wrap-up compile: per-call efficiency rows for the opencode seat (INF-78 OAB-4m), S4-T1 column comparability, opencode audit rows 8-10 and the seat traps); earlier: 2026-09-24 (wrap-up #4, main-ak-seat: TD-21 complete — TD-21.33c closed the last shared-meta read); earlier: 2026-09-24 (operator wrap-up compile, main-ak-seat: TD-21 LANDED — every row converted and live-smoked; the repair turn invents required values, so repair now needs evidence; the API's own `/v1` refuses `response_format` by design; a shared inference-meta slot raced under concurrency; TD-21.1 is dormant behind a flag); earlier: 2026-09-24 (wrap-up compile: TD-21 — a 62-consumer audit of every model-output JSON consumer in both stacks, 36 still fishing JSON out of free text; TD-21.0, our own `/v1` payload builder forwards no schema field, gating every `/v1`-lane conversion; the measured two-stage same-server repair idiom and its three refuted abstain designs; MF-VBS-1 — 0/38 edited agent trajectories ever execute anything); earlier: 2026-09-23 (later: NIB2-81 remedy (b) landed — a registry `runtime` field with daemon/scheduled modes, a seven-state `observer_census.py --live` census, `bus_supervisor.sh` restarting only `restart_on_stale` rows, and the operator ruling that `bus_supervisor` stays down so its `not_running` census reading is expected; plus the uutils-`stat`-vs-`os.stat()` inode discrepancy this host's restart path was built around); earlier: 2026-09-23 (evening wrap-up compile: INC-20260917 — a daemon executes the script inode it opened at launch, and git never writes a tracked file in place, so every commit to a tracked script can orphan a live daemon (three shapes observed the same night, incl. a nine-day-stale reaper running 39 VACUUMs on old code while the file census read OK); daemon_provenance.sh refuses a launch from outside canon and logs staleness per iteration; NIB2-80's escalation bypass existed at five sites, not the one reported); earlier: 2026-09-23 (wrap-up compile: SSU-F9 — a correctly acquired push lock did not satisfy the pre-push guard, silently, because the two sides derived different lock directories; the fix makes the guard ASK the writer and makes `--push` verify with `git cherry`; F9b withdrawn — a relayed subagent claim, false in one `cat`; F9c the same defect one lease over in `promote_lane.py`; DS41-C2e — a module that parses `sys.argv` at import answers the importer's flags; a guard's documented override the agent cannot reach; the typed-decision plane is now owned by the research-intake lane); 2026-09-19 (dormant browser-agent-surface stub UFH-10 with the intake-1493 design reference; TD-7/9/10 answer the replay question — enforcement off; TD-6 id_only default); 2026-09-18 (backlog-churn-2 sweep: the `/v1` override contract is role-keyed — `x_force_role` named, `x_force_model` deprecated, unservable roles refused with a 422 (HS-OD-3/7); HS-OD-4/5/6 filed; the operator-directed HS-TD-1..3 leverage rows and the TD-8 fan-out policy; TD-1d's acceptance contested at n=4); 2026-09-17 (wrap-up sweep: the typed-decision plane measured end-to-end — TD-1d id-only 11.98x at 15/16, TD-4 18/18, TD-5 shadow flag-off with TD-7 as the labeled window — plus the FW-1 loop block and NIB2-80, the trace pairing-key producers, and the OpenCode shell pick confirmed); 2026-09-17 (doc audit + restructure: the HS-4 record refreshed to read as decided, FastMCP-3 refuses (P0.3 finding 5 reversed), HS-5c/HS-15 renames, P0-split gated, the fuzzy-node contract and FW-2 placement closed, the improvement loop's mutation object bounded, standing material promoted to `docs/reference/`, and the typed-decision plane measured on the MI210 — 6.25%/37.5% contamination, ECE 0.0625/0.267, 1.54x fan-out, native arm failed closed → TD-1b); earlier 2026-09-17 (research-intake delta: the typed-decision plane, the fuzzy/deterministic authoring GUI, and compiled specialists as loop steps; evening: HS-4 P0-MCP-a applied and the OpenCode 1.18.31 pin installed; the Dockerfile pin is filed); earlier 2026-09-17 (afternoon: every MCP tool accepts the plugin's `session_id`, and the HS-4 P0.4 acceptance runner is built with an offline verdict; the installed OpenCode is behind the audited pin); earlier 2026-09-17 (later pass: HS-4 P0.1/P0.2 tool-mode and session-header code lands on orchestrator main, `/v1` recall is undeleted, the MCP server's venv and `session_id` gaps are filed, and the CORAL/SwarmResearch and harness-null-pool evidence rows arrive; earlier incremental: HS-4 decided — thin OpenCode shell with pi fallback, Hermes features rebuilt inside the orchestrator; `/v1` never emits `tool_calls` (P0.1 blocker); HS-1g call-verb check made a standing instrument and it narrowed Hermes to main-loop-only; OpenCode re-audited at `350c726aa` with plugin merged; Hermes handoff closed); earlier: 2026-09-14 (incremental, noninf sweep: process-global mutable state read as if it were per-request — one `ToolRegistry` per API process whose shared `_invocation_log` four request-scoped readers mistook for their own, so a durable episodic row recorded another request's tools and two SSE emitters streamed another request's tool events; scoping is structural (`REPLEnvironment._invoked_tools`) rather than temporal, because clearing a shared log is the same defect with a narrower race window; plus the paired write half — a find-or-update path that returns before the only site that writes `assigned_role`/`work`, an import-time flag that makes the production branch untestable by default, and a self-annotating bounding function that was not idempotent and so destroyed its own provenance); earlier: 2026-09-14 (incremental: harness rank tracks model class, not benchmark — Spearman −0.05 between a 744B MoE and a 26B MoE on one grid, +0.76 between the 26B and a 30B dense on a different benchmark — and thinking mode alone can remove ~2/3 of a harness's score; a delegation hand-off the architect cannot follow is a silent confident-wrong path, and user-facing delegation returns now carry the full report; `earendil-works/pi` and `badlogic/pi-mono` are one repository; hand-written procedural guidance hurt until a validation gate repaired it); earlier: 2026-09-08 (incremental: premise screening became the dispatch path's first-class citizen — AIR-11's censuses answered "already-satisfied/blocked-on-row" as SCREENING failures, and AIR-12/13/14 (`945c8820`) shipped the four-verdict `premise_screener` ladder, the advisory `.index-graph` read and the nullable `screen_result` queue field; the fan-out waste figure is now a measured BAND, not a point (token waste 86.5–99.7%, head-count 40.0–95.5%, enforced as a `Bound` in the belief kernel by SC62), FM-6 measured the orphan rate at 35.0% (declared width 1,187 → measured 928); the heavy-wrap receipt stopped destroying the tracked manifest it must preserve (`af4c5c63`); and WS-1..4 filed the delivery-plane residuals; earlier: 2026-09-07 (incremental: freezing the weights is what buys the robustness — the untrained Qwen2.5-7B goes UP under a strong tool-schema shift, 7.4 → 13.5, while the same model post-trained under h-low falls to 2.7 and a GiGPO arm collapses 81.0 → 33.2, so every MCP tool rename, parameter-key change or consolidation behind one dispatcher with an `action` parameter IS that shift and costs our frozen fleet approximately nothing — OBSERVATION-grade, external, one benchmark; plus the DERIVED-FROM-CONFIG cost yardstick "one engineer update ≈ one full sweep of your eval suite"; and an in-place correction to the harness-decomposition passage — ETCSOVG is a DIFFERENT PARTITION, not a superset that adds Observability and Governance (it adds four and drops two), and only arXiv 2605.23950 proposes a Harness Card, the six-dimension decomposition being intake-921 MemoHarness, which has none) · earlier: 2026-09-03 (incremental: the pseudocode-first loop-design convention and the two defects that motivated it — a rejection channel filtering on a status the controller never wrote, 22 events to 1, and a critic revision charged to the authoring-strike budget — plus reproduction-over-proof, and a FOURTH shared-tree custody shape: a stale untracked file at a path origin also tracks; earlier: 2026-08-30, the two kernel dashboards merged into one — `/loop` titled Kernel R&D, `/kernel` a 301, `kernel.html` deleted — and every defect the merge found was the surface agreeing with itself instead of with the producer: a fixture that invented the READER's field spelling let a GPU panel stay dark under 41 passing tests; a mutation survived because the harness exposed only `innerHTML`/`textContent` so the assertion was unwritable; two headline numbers had no rendered freshness envelope; compliant silence carries no age, so a 16.8-day export reads `observed`; and a dead-producer rule applied to a QUIESCENT one produced a wrong staleness verdict; earlier: 2026-08-25 FM-1 fan-out corpus measurement: 2428 workflows/4727 subagents, 52 deep-dispatch workflows hold 81% of subagents) · (evening hygiene sweep: the filesystem-containment guard unified into ONE scanner with every other surface derived — generated opencode permission blocks, `--check-path` shared by Write|Edit and opencode plugins, parity tests failing on drift, codex bridge wired with firing unproven, shipped-empty operator allowlist with hook-env-only ack; earlier evening tier-1 pass: the harness/API fail-open family closed one layer deeper — `LLMPrimitives.llm_call` returns `[ERROR: ...]` strings instead of raising, and those in-band failures were reaching clients as HTTP 200 assistant content with `finish_reason: "stop"`; now 502 / terminal SSE `error` + `finish_reason: "error"` via the canonical `inband_error_text()` rule, REPL path checked before auto-wrap — see bottom sections; earlier same-day: agent-file compression metric corrected to words, and the exceeds-corpus-maximum claim withdrawn; vacuous-pass test suites became a named, enforced convention; previously 2026-08-19: stale fixtures misattributed as a resolution-cascade defect; previously 2026-08-18: close-out of the 2026-08-16→18 reconciliation: reachable-from-origin is not merged — 19 stranded lane patches, two recurrence guards, the `-s ours` refutation, the `git clean` damage signature, and a 51-message bus triage read message-by-message)

### Compiled Update — 2026-11-09 (workspace-f2 / pipeline-mgmt): dispatcher split, review catches, process-fault incident

- **Churn pipeline split back out.** On 2026-11-09 (RTG-34, operator "Split out churn, trim rest") the dispatcher/backlog-generator/rowflow defect list left the coordination handoff and became its own handoff owned by Pipeline; the 2026-11-02 fold is kept as a completed record. Justification: a different owner and a first screen that no longer answered the coordination question. The deletion-first guardrail (every item must remove more than it adds; net line count of `handoff_sessions.py`, `backlog_gen.py`, `rowflow/`, `churn/` and running processes must go down or stay flat) and the DSH-1..5 / CAF-1..6 mechanization (receipt-acked run-end events, structured `report.json` turn record, no-poll resume, run-end dedupe) carried over unchanged. Sources: [churn-pipeline](../handoffs/active/churn-pipeline.md), [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md), [churn-pipeline completed record](../handoffs/completed/churn-pipeline-completed-through-2026-11-02.md).
- **Dropped approvals.** The operator caught that approved LOOP-9, PII-NM-OFFSET and LR-13 had not been executed or reported, and that dispatching had stopped after two waves; all three were then landed (LOOP-9 rebased onto the v3 keeper flow, narrow nm-row PII rule with 15 tests, LR-13 ratified at 214ca99c7). Source: [workspace-f2 progress](../progress/2026-11/2026-11-09-workspace-f2.md).
- **Independent review before landing caught four real defects** in the RTG-22 batch: a campaign `.env` ageing out of worktree protection, `update-ref HEAD`/`--stdin` passing the new guard, `close-lane` substring matching, and a `NameError` in a restored gate. Source: [workspace-f2 progress](../progress/2026-11/2026-11-09-workspace-f2.md).
- **INC-20261109-autopilot-refresh-process-faults.** Four process faults: subagents changed the pathspec-commit form after the hook blocked it instead of re-using the prescribed form; one `pgrep` on a name pattern (nothing killed); two subagents left unreported background work (no PID); a future-stamp error on an edit. Remedy: re-read the hook's prescribed form and use exactly it; capture and report PIDs or do not background; a brief must say "no background work" or require its PID. Source: [INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md).
- **Self-reported errors (pipeline-mgmt):** pushed a red pin-list test, removed a worktree after a failed push (recovered), and overclaimed the dispatcher as root cause. Keeper fixes (republish guard, one-sample quiet path, LOOP-11, residency with Docker; branch keeper-frozen-20261109) were approved and reviewed but not deployed; deploy is `deploy_rowflow.sh --emergency` at a grant-quiet gap. Source: [pipeline-mgmt progress](../progress/2026-11/2026-11-09-pipeline-mgmt.md).
- **Frontier-lab automation:** W3 (reliability ladder) moved to `autopilot-program.md` so the handoff can archive. Source: [frontier-lab-automation](../handoffs/completed/frontier-lab-automation.md).

### Compiled Update — 2026-11-03 (evening): churn-pipeline defects and the coordinator-daemon retirement

**Confidence: verified** (commits cited in the progress log).

- **The coordinator-daemon / tmux delivery plane is retired** (loop-owned fleet Phase 3; `bus_supervisor` stays down); M3-M5, AIR-6/7/9 and related boxes were declined as superseded and their history archived. `coordination-and-churn-pipeline.md` now carries only the churn-pipeline defect list, fan-out measurement (FM-*) and bus/dashboard repairs.
- **Name-based reaping killed live work**: the rowflow dry-run cleanup killed any process whose argv named the row id, including the agent's own shell (exit 144) and a Q38 custody run. The id-substring/cwd orphan reaper was deleted; smoke teardown now signals tracked descendants only (`b218f699d`).
- **A smoke must never file a row complete** (ROWFLOW-SMOKE-COMPLETE-GENERAL): EXP-01's measure row was completed by its own 2-unit smoke because the smoke wrote the completion artifact; fix belongs in `publish_row.file_if_complete`.
- **Grants prove nothing about running**: a row is running only when its job process exists and its CPUs/GPU are measurably busy; added `run_direct.sh` (one command on a free lane), arm-failed rows order last, and a row failing to arm repeatedly is parked.
- **Keeper reaps only from the disk janitor** (`--reap-now`, every 30 min); a ~100 s reap inside the tick had blocked granting. The dry run now treats low disk as WAIT, and truncates a job ignoring the stop file after a 600 s grace as a warning PASS.
- **Hardening**: the M4 harness dropped lease_owner/self-hash seal checks and refusal on bare starts; `--load-threads <claimed cpus>` is default and allow-listed.

Sources: [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md) · [backlog-churn-flow](../docs/guides/agent-workflows/backlog-churn-flow.md) · [backlog-churn-runbook](../docs/guides/agent-workflows/backlog-churn-runbook.md) · [session progress](../progress/2026-11/2026-11-03.md) · [INF-22 unblock](../progress/2026-11/2026-11-03-inf22-unblock.md)

### Compiled Update — 2026-11-01 (churn pipeline rebuild, ws58 wrap-up)

- **Pipeline rebuilt as RTG-62** (`handoffs/active/coordination-and-churn-pipeline.md`, [churn flow](../docs/guides/agent-workflows/backlog-churn-flow.md)). rowflow v3 makes the row owner write a launcher plus spec, with a robust dry run and the old gates removed (`d69c6cd4b`); launchers living in lanes are snapshotted into the row's scratch_root so the dry run and the real run execute identical bytes (`8b62499ef`). Keeper v11 is ONE allocator with one snapshot per tick; both grant writers retired (`1a9186e11`). `churn_up.sh` cold-starts the whole pipeline from git (`d095b4a4d`).
- **Reliability from intake-2603** (`intake-2603#record`): DSH-1..5 landed in the dispatcher (`7259bbdc8`): run-end events acked by receipt, structured `report.json`, transient-failure retry, a reserved filing slot, and a loop-design rule.
- **AI-free audit** (`research/deep-dives/churn-ai-free-audit-20261101.md`): of 6.43 G handoff-session input tokens, roughly 23% was bookkeeping (monitor/wait, wrap-up mechanics, republish). CAF-1..7 replace those turns with scripts (no-poll resume, `churn/wrapup.py`, `churn/file_result.py`, resume delta, `publish_row --repair`, codex-gen routing). CAF burn effect is NOT yet measured. The headline metric is now tokens per completed task.
- **Hotfix lessons**: an unbounded drain wait starved the queue (`DRAIN_MAX_WAIT_S` 1 h, backfill by estimate); a gpu-quiet claim on a quarter is quarter+GPU, not quiet-host; a row flagged UNDERUSED is not granted until its owner republishes; a 10-minute resume gap applied to every session throttled productive ones to zero (the fix, gap only after no-effect turns, was installed but not yet on origin/main at wrap time).
- **Guardrail status**: the deletion-first rule was not met on 2026-11-01; line counts of the pipeline files rose.

Sources: [churn-pipeline handoff](../handoffs/active/churn-pipeline.md) · [AI-free audit](../research/deep-dives/churn-ai-free-audit-20261101.md) · [dsh-superagent dive](../research/deep-dives/intake-2603-dsh-superagent-prototype.md) · [ws58 progress](../progress/2026-11/2026-11-01-workspace-58.md) · [churn-up progress](../progress/2026-11/2026-11-01-ws58-churn-up.md) · [rowflow progress](../progress/2026-11/2026-11-01-workspace-58-rowflow.md) · [churn flow](../docs/guides/agent-workflows/backlog-churn-flow.md)

### Compiled Update — 2026-11-01 (intake-2603): a ticket executor that refuses to read state from free text

- **dsh-superagent** (intake-2603#record) is DeepSeek's research-prototype bundle for DeepSeek Harness: one Executor Session and one directory per authorized Ticket, and a structured end-of-turn Report (`progress|ready|blocked|failed|dropped` plus a structured Attention question). Its domain model lists "inferring waiting-on-a-person from a report's free text" as a rejected design. Post-decision work is stored first and done afterwards, a cut-off turn's undelivered inputs are redelivered, transient provider errors get three backoff retries with a "go on" prompt, and one concurrency slot is reserved for a human message.
- **Bearing on the backlog churn pipeline** (`docs/guides/agent-workflows/backlog-churn-flow.md`): the per-handoff sessions, the keeper gate and files-only transfer already cover the core. The dive found that `handoff_sessions.py` clears a run-end `pending_event` at every turn end, and that `backlog_gen.py` counts `.ended` as done. A filing turn that crashes before `filing-done/<id>.FILED` is therefore never redelivered. Proposed fixes DSH-1..4 (structured turn report, ack-by-receipt, transient retry, reserved filing slot) await operator approval. Dive: `research/deep-dives/intake-2603-dsh-superagent-prototype.md`.
- **Extension (same day): AutoKernel and autopilot already conform** (intake-2603#record). Both use structured replies with schema checks and a repair turn, at-most-once resume or in-flight recovery against a durable store, and backoff on transient errors (`actors.py:2201,2217`, `resume.py:502`; `controller_io.py:1027,1069`, `autopilot.py:7312,9343`). The Source/Eval/Mandate model and reserved slots do not apply. Proposed DSH-5 adds the rule "terminal state comes from a structured record, and an input counts as consumed only on a durable receipt" to `agent-loop-design.md`.

### Compiled Update — 2026-11-01 (qualification output boundaries)

Row publication, qualification and scientific completion are separate. S18 keeps qualification and production outputs apart, and its production predicate requires the complete 60-item cohort with native timing; an offline fixture verifies that qualification output cannot satisfy it. UFH14's completion repair requires a current two-leg native result instead of an old pointer; its declared q3 claim does not prove historical quiet. INF75's optional native dry-run output channel and packet evidence checks are source preparation only: the r7 row remains parked and no new census is claimed. These are software-contract findings, not qualification or performance results. Sources: [S18 source packet](../artifacts/codex-gen/s18-rowflow-20261101/test_s18_packet_isolation.py), [UFH14 handoff](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [INF75 source review](../artifacts/codex-gen/inf75-r7-source-20261101/README.md), [INF75 handoff](../handoffs/active/autokernel-akx-program.md#track-autokernel-cross-workload-keep-gate), and [session progress](../progress/2026-11/2026-11-01-codex-gen.md).

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **LangGraph** (intake-146#02) Graph-based agent orchestration with durable execution/resume and human-in-the-loop state inspection. Worth investigating as a pattern reference for orchestrator durability, not a dependency.
- **Get Physics Done (GPD)** (intake-150#01) Four-phase Formulate/Plan/Execute/Verify physics copilot that locks conventions for up to 18 physics fields. Worth investigating for its convention-locking and verify-phase patterns in research agents.
- **Goose coding agent** (intake-254#00) Block's open-source local extensible agent with CLI and desktop interfaces. Worth investigating as an agent-harness reference for local-model use.
- **Clido CLI coding agent** (intake-255#02) Rust multi-provider coding agent (16 backends, 23 tools) with per-session cost and context-fill display. Worth investigating as a harness reference.
- **Neural Computer (Meta)** (intake-315#record) Learned dynamical system fusing program, memory and I/O; CLIGen dataset of 823,989 terminal streams (~1,100 hours). Not applicable to the llama.cpp stack.
- **predict-rlm (DSPy)** (intake-331#04) Production Recursive Language Model on DSPy signatures with WASM sandbox and async sub-LM calls to avoid context rot. Worth investigating alongside orchestrator REPL work.
- **dspy.RLM** (intake-349#01) First-class Recursive Language Model module in DSPy (v3.1.2+) where the LLM writes Python in a Pyodide/Deno sandbox to explore long context. Worth investigating for REPL-style long-context handling.
- **Meta-Harness reference repo** (intake-451#01) Framework for automated search over model harnesses with an ONBOARDING.md domain-spec flow and text_classification / terminal_bench_2 examples. Adopt patterns for harness search in autonomous research loops.
- **Claude Fable 5 agent functions guide** (intake-801#record) Commercial landing page describing Commander/Hands model tiering and sub-agent/workflow/skill delegation. Dive: correctly filed not_applicable; zero benchmarks, only engagement counters, and the patterns are already known.
- **Fractal recursive agent loops (blog)** (intake-893#record) Agent-orchestration framework with a persistent Prepare/Plan/Execute/Review/Commit loop per node, fresh agent per step, and hard budget caps. Not an inference system; dive corrects test count to 108 .py files and notes the page does carry cost/duration figures.
- **plasma-ai/fractal repo** (intake-894#record) Real Apache-2.0 implementation with 57 modules vs 68 test modules and zero inference-layer content; model access is delegated to spawned agent CLIs, which is the only EPYC hook. Single author, 56 commits; adopt patterns.
- **Agent Skills survey** (intake-900#record) Survey of SKILL.md-based skills as orthogonal to MCP; reports 26.1% of 42,447 community skills with vulnerabilities. Dive: those figures trace to arXiv 2601.10338, so cite that directly, not the survey.
- **AREX recursive deep research** (intake-922#record) Inner loop gathers evidence, outer loop audits constraints, with a learned context-update tool. Dive struck the architect drop-in hook because the MTP-head precondition fails (BAAI/AREX-Base index shows the MTP head removed).
- **Natural-Language Agent Harnesses** (intake-926#01) NLAHs are editable harness-policy documents interpreted by an Intelligent Harness Runtime, with comparable outcomes to code harnesses. Dive: the Stage-1 entry was substantially fabricated and had to be rebuilt; cite only the corrected record.
- **DSPy** (intake-927#01) Declarative signatures compiled into self-improving pipelines that beat zero/few-shot and hand-written demonstrations. Dive confirms ICLR 2024 spotlight poster via three sources; adopt patterns.
- **Executable world models for ARC-AGI-3** (intake-931#02) Coding agent writes an executable Python world model with a scripted game-agnostic controller. Dive: citation defect withdrawn (no WorldModeler name in the paper); the key mechanism is later deflated by intake-934.
- **CodeCrucible LLM-driven SAST** (intake-943#01) Blueprint inverting the usual SAST design: LLM as primary analyzer over whole-repo concatenation, along four design axes (compaction, identification, relevance screening, determinism). Dive says verdict should change to adopt_component because it ships local ollama presets.
- **Prime Agent repo** (intake-1009#record) Persistent IPython REPL with a TypeScript host owning providers, persistence and retained recursive children. Dive verified it as a well-tested source of persistence/recovery patterns; only a process-safe session lease and an uncertain-side-effect journal are material EPYC gaps.
- **Prime Agent blog** (intake-1010#record) RLM plus Continual Harness with daemon sessions, goals, token budgets and heartbeats. Headline ARC performance uses Opus 5 and the open-weight GLM-5.2 result is far lower, so performance is vendor-authored and non-transferable.
- **Continual Harness paper** (intake-1016#record) Refiner mutates prompt additions, subagents, skills and memory during a single ongoing episode. Dive: reset-free proposal generation verified, but live self-modification and released co-learning are overturned as integration-ready; the refiner has no acceptance gate.
- **Continual Harness implementation** (intake-1020#record) Persists four mutation classes with refinement every 25 steps through step 200 then every 100, applied live without held-out acceptance or atomic transactions. Verified as a shadow-proposal source; overturned as a safe live optimizer.
- **ArgLLMs argumentative claim verification** (intake-1037#record) Stage-2 dive confirmed LLMs build depth-1/2 QBAF trees (max 7 arguments) scored by DF-QuAD, with evaluation delegated to a vendored Uncertainpy; accuracy is only "comparable with CoT", contestability is the selling point. Relevant to EPYC as an auditable, deterministic verdict layer over local-model pro/con generation.
- **MArgE multi-LLM evidence meshing** (intake-1051#record) Merges per-LLM argument trees by union or semantic merging and scores with DF-QuAD. Transferable mechanism: deduplicate before aggregating, since near-duplicate evidence double-counts under product aggregation; applicable when meshing outputs from several local models.
- **Uncertainty quantification in ArgLLMs** (intake-1053#record) Base-score UQ choice feeds directly into final predictions, and direct prompting is best or statistically tied in all 36 configurations, so entropy-style UQ does not pay. For EPYC: use cheap direct-prompt confidences rather than extra sampling passes.
- **Agent-Sentry execution provenance** (intake-1061#record) Per-argument provenance frames feed a three-layer pre-execution gate (XGBoost structural classifier, deterministic allowlist, further layer); blocks 94.3% of successful injections while allowing 95.1% of benign executions at 0.073 s/trace (~6.2x less overhead than CaMeL). Pattern for tool-call gating in the orchestrator; Progent surfaced as follow-up per operator disposition.
- **LedgerMind evidence lifecycle** (intake-1056#record) Evidence-ledger entries carry Active/Stale/Conflicted/Dropped lifecycle and the structural rule that reasoning steps must cite active entries; repair uses 7 typed operators in 3 layers with locality-first escalation. Maps onto agent trajectory repair in the orchestrator.
- **ADAS automated agent design** (intake-1068#record) Meta Agent Search has a meta agent program new agents against a growing archive. Dive correction: it had been cited with a neighbour's id a related entry and as evidence for fully autonomous trajectories, which it does not support; treat as a design-search pattern only.
- **Hyperagents self-modifying meta level** (intake-1069#record) Task and meta agent merged into one editable program whose meta-modification procedure is itself editable. Correction: earlier citation used a neighbour id a related entry and overclaimed a trajectory; a related entry is a different item.
- **Self-Harness** (intake-1070#record) Agent improves its own harness via weakness mining from traces, minimal targeted edits, and regression-gated validation. Correction: rec-001 cited it for LLM-as-judge benchmark design being optimizable, which is not supported. Fits the harness-edit loop in the autopilot with regression gates.
- **Agentic Context Engineering (ACE)** (intake-1071#record) Context as an evolving playbook via generation/reflection/curation with incremental updates, avoiding brevity bias and context collapse. Correction: rec-001 misattributed it a related entry and for a benchmark-design claim it does not support; relevant to agent prompt and playbook maintenance.
- **Loop Engineering for AutoResearch** (intake-1075#record) The decisive engineering was the research loop (GOAL, RULES.md, cumulative experiments log, six shared-state artifacts, retained negative results, periodic compaction), not kernel authorship. Dive overturned provenance but retained the methodology per operator steering; directly relevant to the AutoKernel loop design on EPYC/MI210.
- **Qwen-MM-Plugins** (intake-1076#record) Multimodality as an installable skill/MCP tool layer over any harness, with seven capabilities; local read_image/read_video need no API key and the client targets any OpenAI-compatible endpoint, so it can run against a local llama.cpp endpoint.
- **Multica agent board** (intake-1078#record) Local daemon spawns already-installed agent CLIs with per-agent env injection. Declined as a coordination plane: adopting it would replace the orchestrator resource plane and session bus with a foreign substrate; patterns only.
- **Anthropic multi-agent research system** (intake-1113#01) Lead agent spawns 3-5 parallel subagents; token usage alone explains 80% of BrowseComp variance (three factors 95%). Dive: 15x baseline is chat-relative, 90.2% gives no n; the post states explicit non-fit cases (shared context, many dependencies). Supports the fan-out default but with cost caveats.
- **W&D parallel tool calling** (intake-1125#02) Width (parallel tool calls per step) improves accuracy and cuts turns; optimal width depends on turn budget (tight budget favours wide), best fixed width 3 on BrowseComp. Dive overturned the headline 62.2% comparison as controlled evidence.
- **MAS-Orchestra** (intake-1126#04) Holistic one-shot orchestration RL; MASBench shows multi-agent gains conditional on task structure and diminishing with a stronger sub-agent. Dive: it answers neither selection question favourably.
- **Retrospective Harness Optimization (RHO)** (intake-1130#01) Optimizes a harness from past trajectories only, accepting an update only if its score is strictly above zero. Code read at commit e5f2d1a; fits harness tuning from the autopilot journals.
- **Falsifiable release gates** (intake-1131#01) Gates are pre-declared, falsifiable acceptance suites declared before the feature, with standing invariants; the shipped antahkarana 11.2.0 package was installed and run. Dive overturned the reason the entry was selected; the pre-declared-gate idea maps onto our stack-change gates.
- **AutoHarness** (intake-1133#record) Tree search over code hypotheses with Thompson sampling synthesizes a harness; legal-action rate 1.0 on all 145 TextArena games, with 78% of Gemini-2.5-Flash chess losses cited as illegal moves. Closes the Stage-1 truncation note: harness-as-policy result reported.
- **Feedback Descent** (intake-1139#01) Optimizes text artifacts from pairwise comparisons with textual feedback rather than scalar rewards; the paper itself concedes textual feedback is not a literal gradient. Three thesis claims confirmed; candidate loop for prompt/recipe tuning.
- **Directional feedback for LLM optimizers** (intake-1144#00) Feedback that indicates which way to move helps weak and strong optimizers, and a feedback synthesizer can manufacture it from output-score history. Commissioned question answered; applicable to AutoKernel feedback design.
- **Single- vs multi-agent, why not both** (intake-1123#record) MAS advantage shrinks as base models improve (10.7% to 3.0%, 16.0% to 1.2%, 9% to 0.8%) while costing 4x-220x prefill tokens; the cascade that looked best is an oracle upper bound. Routing by an LLM difficulty rater is the practical piece.
- **OMP Best Of** (intake-1175#record) Oh My Pi plugin (not OpenMP) running N headless candidate sessions in copy-on-write workspaces with logprob selection via the upstream llm-verifier package. Read at main d45b9f2; pattern for best-of-N coding with verifier selection.
- **Why does CLAUDE.md keep growing** (intake-1178#record) Context files grow monotonically; mechanism is imperfect recall rather than staleness, and deletion hazard falls with instruction age (log-hazard slope -0.032/commit over 28,426 deletions). Directly applicable to this repo's agent-file governance.
- **DeepSeek Harness (dsh)** (intake-1186#record) Everything is a Cordis plugin; typed lifecycle interception points and per-step LLM call config replaceable via a waterfall. New opportunity as a harness design reference for local endpoints.
- **Cordis meta-framework** (intake-1208#00) Context mutations register as effects with explicit disposers, hierarchical disposal, and services park fibers until dependencies are active. Four disposal defects reproduced by execution in rc.7/rc.8.
- **@deepseek-ai/cordis vendored kernel** (intake-1209#02) The harness vendors its framework layer with an exhaustive ledger of exactly 18 local modifications; item 6 closes three reentrant disposal gaps in fiber.ts. Corrected the assigned locator on three points (fork not public, abb0a307 is the plugin pin).
- **Documenting Architecture Decisions** (intake-1201#01) ADR schema is five parts (Title, Context, Decision, Status, Consequences) with supersession by immutable pointer, not inlining. Model for decision records in handoffs and governance.
- **Deep JIT comment-code inconsistency detection** (intake-1202#01) Detecting that a natural-language record is out of sync requires the edit, not the end state; an updater without a detector is worse than doing nothing (never-update baseline xMatch 50.0). 40,688 examples over 1,518 Java projects. Supports edit-triggered doc sync checks.
- **Learning to update comments from code changes** (intake-1203#00) Ceiling on unattended sync is low and editing beats regenerating by a large margin; users selected none of the suggested comments 55% of the time (anchor shows 55.0%). A trivial return-type substitution baseline gets most of the way.
- **pi-ai unified LLM API** (intake-1204#00) samplingParams merges unfiltered into the request body as the last step, and the model-descriptor half is wired only on the streamSimple/completeSimple path (npm tarballs, all 41 versions swept). Useful for passing llama.cpp sampling params through a harness.
- **LLM-as-a-Verifier llm-verifier 0.2.0** (intake-1206#01) MIT-licensed, self-contained; score-tag prefill sends three extra_body fields (add_generation_prompt false, continue_final_message true, structured_outputs) and requires vllm>=0.19, so llama.cpp use needs an equivalent prefill path.
- **AutoKernel (RightNow-AI)** (intake-1246#01) Train-free, model-agnostic loop with torch.profiler-based target ranking and Amdahl what-if projections; requires an NVIDIA GPU (tested H100/A100/RTX 4090), so the profiler step needs a ROCm equivalent for MI210.
- **Ornith-1.5** (intake-1258#03) Third optimized stage (self-improvement) with new task and harness rewards; releases 397B MoE, 35B-A3B MoE and 9B models. Config shows a 40-layer hybrid (30 linear_attention + 10 full_attention); dive read raw bf16 weights and the v9 tree read-only.
- **Prime Agent self-improving RLM harness** (intake-1313#00) Harness judged by expressivity, with agent state as a four-level cache (fine-tuning updates L0, compaction L1, refinement versions L3, "agentic garbage collection" at L2); asynchronous rlm primitive returns a handle. All 27 Table 1 cells match the paper.
- **JIT-Agent** (intake-1320#01) Harness fixed as a four-module protocol (M, P, A, F) over a frozen backbone, with a 27B generator trained on Qwen3.6-27B. Dive settled the central question adversely from code: Table 3 per-case tokens count only the final executed validation round, excluding the meta-model's three generations.
- **Regression Tax of skills** (intake-1321#record) Across 18 conditions regressions offset 59% of gross gains (net 229 after 553 gains); decomposition reverses some rankings and a skill's description alone can change behaviour with its body never loaded. All 18 McNemar p-values reproduced.
- **firstmate Pi supervision branch** (intake-1325#02) Six mechanism sections include off-thread delivery, a lost-wake outcome backstop and a two-stage noise filter (zero-token bash watcher then LLM triage); custom session entries persist in the transcript but not model context. Headline disagreement on asyncRewake settled as real on the installed Claude Code.
- **Architectural decisions in agent harnesses** (intake-1335#00) Source-grounded study of a frozen corpus of 70 projects (frozen 2026-03-23); isolation is mostly intermediate (no isolation 17%, process 45%, container 31%, WASM 7%). The dispatched question gets a clean, well-evidenced negative; entry superseded.
- **Keel 0.2.0 / Jev typed-decision harness** (intake-1579#record) Selector chooses a host-prepared route or focus ID (or abstains) while the host owns candidate construction, validation, permission, execution and outcome recording; prepared actions carry revision, read-set fingerprint, preconditions, expiry and authorization. Thirty offline checks reran but use synthetic responses; ACP providers keep their own loops, and receipts support replay without claimed quality gains. A pattern for constrained orchestrator routing.
- **Keel: local-first coding workspace with typed selectors** (intake-1584#01) For a fresh auto-routed task, Keel prepares candidate routes, accepts an opaque ID or abstention, then recomputes availability and retains the incumbent on failure; PreparedAction stores revision, preconditions, read-set fingerprint and expiry (intake-1584#01). Corrected: the full PreparedAction envelope is route-specific, authorization is a separate input, and ACP providers are only partly covered. A host-owns-validation pattern for our orchestrator.
- **Jev Engineering typed-decision framework** (intake-1585#01) Proposed host-owned decomposition: state builder, typed decision client, deterministic policy and authorization, execution, and outcome verification (intake-1585#00). Its 30 offline checks reran and passed but use synthetic responses and measure no semantic accuracy (intake-1585#01); this is a framework proposal, not a shipped implementation.
- **mini-swe-agent v2** (intake-1685#01) Default agent keeps a linear message history and loops query-parse-execute through an injected environment, tracking cost and call count; v2 differs from v1 so results must pin the major version. Minimal agent loop usable with local llama-server endpoints.
- **Recursive Agent Harnesses** (intake-1806#00) Names harness recursion: the recursive unit is a full agent harness, with the parent writing a Python script that spawns subagent harnesses in parallel; recursion depth bounded (default 3, intake-1806#record). Pattern relevant to REPL-driven orchestration.
- **Same model, different harness** (intake-2007#00) Holding model and tasks fixed, the harness alone changes coding-agent results. Treatment shortens older tool results as context fills (intake-2007#01); gains concentrate under tight windows, raising per-task F2PF from 28% to 49% (intake-2007#02). Correction: treatment is a 3-part package, and the 43k window effect is not significant.
- **Cross-component interference in scaffolding** (intake-2008#00) Full factorial over 32 subsets of five components (planning, tools, memory, reflection, retrieval): the all-components configuration underperforms the best subset. 56.3% of tested cases violate submodularity (intake-2008#record); optimal count varies 1 to 4 by task and scale (intake-2008#record). Corrections: 70B is single-seed and the 56.3% rate CI overlaps 50%.
- **Independent sampling vs agentic reasoning** (intake-2042#00) Compute-matched on 216 competitive-programming problems: k-shot independent attempts beat one SWE-agent run and three c/3 runs at every fixed budget (intake-2042#01). Explained by task structure, agents burn budget on loops (intake-2042#02); cost-optimal solver minimises -ln(1-p)/c with finite q* (intake-2042#03). Corroboration for restart-vs-continue is partial and different in kind (intake-2042#04).
- **Unit-based semi-cascaded agent** (intake-2051#00) A single prompted Qwen3-Omni-30B-A3B decides continue/switch from raw audio plus state prompt. Test interruption 89.7, rejection 57.8, total delay 1.632 s (intake-2051#01). Correction: repo HEAD calls DashScope cloud APIs, no longer matching the paper (intake-2051#03); README launches TP=4 (intake-2051#02).

### Compiled Update — 2026-10-28 (workspace-58 wrap): HIL-15b pilot bands are variance discovery only; HIL-16b replay failed on isolation

- **HIL-15b q2 v3 pilot (20 tasks x 3 replays)**: 20/20 tasks, 60 accepted replays, 205 steps, 52/60 passes; 12 tasks 3/3, 8 tasks 2/3 (filter-02/06/09/10/13/14/15/18). Three replays resolve only 1/3 or 2/3, so no population-rate claim is made; the harder-task parent stays open.
- **Four-family packet V1 withdrawn**: native inspection showed the pinned registry-free producer lacks the requested read_file/write_file APIs and the CALL the prompt advertised; the readiness tick was invalidated. The API-v2 packet ran 10/20 units (insufficient-window stop), was re-granted, and finished 20/20 rc0 at 23:28:38Z; audit is PENDING, no verdict, no pass-band claim; V1, V2 and the single-family pilot are not pooled.
- **HIL-16b replay FAILED rc1** at 42 s ("captured server dead or identity replaced"): no replay result and no recovery rate. The v2 repair preparation fixes `heavy_model.lock` escaping the private sample (verified against fake HTTP across four arms, zero out-of-root writes); this is preparation, not an outcome. HIL-16b stays open.
- **Agentic-serving harness live-template run** completed 2026-10-27 22:43Z; readout pending, result bullet only, no tick.

#### Source References (2026-10-28 workspace-58 wrap)

- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-harness-improvement-loop) — HIL-15b/16b results and preparation
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) — live-template run notice
- [progress/2026-10/2026-10-28-codex-ni-01a16d6b-hil-venv-incident.md](../progress/2026-10/2026-10-28-codex-ni-01a16d6b-hil-venv-incident.md) — HIL venv incident record

### Compiled Update — 2026-10-24 (wrap-up sweep 21, 3c4ca599 delta): DHM-5.1 measures the real always-on prefix, the embedder ties TF-IDF, and no_final_step is conformance-only

**Confidence: verified** (aggregates and predeclared rules; counts only, no transcripts).

- **DHM-5.1 replaces the shared 8,326-token file-size estimate with turn-1 usage-field regressions.** Always-on tokens (95 % CI): Claude subagent **14,628** (12,982-15,707; includes the MEMORY.md index, R2 0.998, system+tools baseline 17,647), Codex main **2,525** (2,266-2,796, baseline 9,355), Claude main 4,459 (3,436-6,694, weak). Subagents carry the MEMORY.md index, so the measured prefix is 1.8x the old estimate. Codex subagent and opencode have no usage-field number (negative or confounded slopes; opencode never logs its instruction files); the remainder is DHM-5.2, a paired present-vs-hidden first-call probe (inference). Weakest assumption: within a bucket, always-on size is uncorrelated with unlogged prompt parts.
- **DHM-7.2 closes on TF-IDF.** The granite-97m embedder (job `dhm72a-granite`, rc 0) also recovers 3/5 planted classes but a different three (gains pattern_kill and pytest_workers, loses git_stash and wholesale_add) and reports 78/80 clusters against 80/80; its cluster stage took 4,634.9 s against 5.65 s. The predeclared tie rule goes to TF-IDF (no model dependency). A counts-only aggregate is committed; the first input for the `dev-harness-aggregate.v1` adapter (VB-LB1.1).
- **HIL-15d: `no_final_step` is CONFORMANCE-ONLY.** On 120 HIL-18a replays (32 failures) it fires 12 times, 11 on failures: precision 0.917 (CI 0.714-1.000) clears the floor, recall 0.344 (0.189-0.800) does not. It is not added to CATEGORIES, the report schema or the belief adapter. HIL-18a ranks four usable tasks, but only lcg5-hard (50 %) sits inside HIL-15b's 30-70 % pass band, so the box stays open and a second hard-task set targeting wrong-final-answer and tool-protocol failures is the next step.
- **Eval-time speculation parity (Q38-T10.2):** `eval_batch_frontdoor` :18070 runs with spec ON (`--spec-type draft-mtp`, n-max 4). EvalTower generation gained an opt-in per-request `speculative.n_max: 0` via `AUTOPILOT_EVAL_BITWISE_GENERATION=1` for parity-gated runs (default unchanged); the :8199 argv is not discoverable from files and is covered by the per-request flag.

Sources: [dev-harness-trace-mining](../handoffs/active/memory-program.md#track-dev-harness-trace-mining), [dev-harness mining results](../docs/design/dev-harness-mining-results-20261022.md), [harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop), [qwen38-27b-replace-qwen36](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36), [workspace-f8 progress](../progress/2026-10/2026-10-24-workspace-f8.md).

### Compiled Update — 2026-10-22 (wrap-up sweep 14, 3c4ca599): first mining results over dev-harness traces; HIL-15a flag-on run is a null

- Dev-harness mining full run (42,420 units): operator interrupts concentrate in main sessions (Claude 6.30, Codex 6.83 per 1000 turns) versus Claude subagents 0.088. Hooks work where present (`pattern_kill` 1.71 to 0.089 and `llama_cli_unbounded` 0.45 to 0.032 per 1000 tool calls) while prose-only `glob_rm` rose 0.62 to 1.30. Codex and opencode are `harness_uncovered` for nearly every guarded class; `wholesale_git_add` rose after its hook (1.22, k=224), now task DHM-9. TF-IDF baseline recovers 3/5 planted classes ([results](../docs/design/dev-harness-mining-results-20261022.md), [dev-harness-trace-mining](../handoffs/active/memory-program.md#track-dev-harness-trace-mining)). Caveats: would-fire is today's predicate over history, and the always-on prefix figure is a file-size estimate (DHM-5.1 will measure it).
- OAB-LB1: across 15,144 Codex AK-lane threads exec wall is 0.64% of turn wall, so the lane is model-bound and no tool-latency task is filed ([autokernel-orchestrator-actor-backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend)).
- HIL-15a-RUN-1 (first live flag-on run): 54/56 pass, `auc_table` INSUFFICIENT, reported as a null because the task set is too easy; HIL-15b builds a harder set (pass band unmeasured) and HIL-15c will measure L2 signature precision on passing runs (`premature_wrap_up` fired on 34/54 passes) ([harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop)).

### Compiled Update — 2026-10-22 (wrap-up sweep 10): the HIL-6 pilot is deferred past the second GPU; a coder-child redesign (D1) is costed; the L2 detectors are calibrated on TRAIL

**Confidence: verified** for the landed code, parity digests, test counts and the scored calibration tables; **inferred** (the harness's own ESTIMATES, nothing measured end to end) for every pilot latency, wall-hour and power-at-N figure in the redesign package.

- **The HIL-6 pilot is DEFERRED by the operator, not cancelled.** After the 232-300 whole-host-hour estimate, the operator's decision-tool answer (2026-10-22) was to not spend that effort testing roles that may change within the month and to pick the pilot up when the stack is redefined after the second MI210 is installed, with an explicit "do not lose track". Reopen trigger: the post-second-GPU stack redefinition is ratified. First step when it fires: re-cost the pilot on the new role/model placement (options D1/D2 were costed for the pre-GPU stack) and present the choice again. The code (HIL-6d..6j) stays built and tested; no filler row is armed; the egress ratify script was not run. The earlier "lift for this pilot only" ruling is therefore dormant, and every other loop, design and schedule remains deferred.
- **The redesign package answered "why Flash-Next and not a faster GPU model".** No "q38-35b-a3b" exists; the 35B-A3B on disk is Qwen3.6-35B-A3B (serves `frontdoor`/`worker_general` on the CPU, benchmarked but never served on the MI210), and the only model served on the MI210 is Qwen3.8-27B-Q8_0 with the DFlash2 drafter. `architect_investigate.md` has exactly one consumer (`architect_general`; delegated mode always passes that role), so tuning it on a faster model would tune a prompt no production request sends there. The fast GPU surface inside the same HS-4 section 3.5 home is the delegation child prompt `orchestration/prompts/roles/coder_escalation.md`, which the 27B receives on every delegated coding call (at most 4 REPL turns x 768 tokens), scored by code execution (`livecodebench`, `bigcodebench`, `usaco`).
- **Costing (ESTIMATES; per-request latencies are derived, no end-to-end `/chat` latency exists for any of these roles).** The original design is 14,850-19,230 requests at an estimated 56.2 s (the `livecodebench` stratum at 180 s drives 64% of that; Flash-Next serves one slot, claiming the whole host), about 240-310 h. Options: Flash-Next at np 4 gives only x1.18-1.32 on 2026-09-03 data (G2-CONC open); partial offload of Flash-Next to the MI210 is unmeasured and evicts the 27B coder delegatee; shrinking Flash-Next structures (C1/C2/C3) cost 116-167 / 32-38 / 65-78 h, and only the powered core (C2, one lineage, one cycle) fits near 32 h while dropping the two-cycle and editor-capability requirements. **D1 (recommended, not chosen)** retargets to the coder child at the compliance-minimum structure (2 lineages x 2 cycles x 1 candidate, V 351, matched rollout k=4), costing about 13-45 GPU hours (central 21-30) plus a 3-13 h whole-host Flash-Next brief-freeze pass, keeping all HIL-2 items and all three pilot requirements. What it gives up: the claim becomes child-artifact correctness on frozen first briefs, not end-to-end delegated success, and the architect-prompt question stays unanswered.
- **Power at smaller N is a sawtooth, and validation is the one thing a shrink cannot cut.** At MDE 0.075 and discordance psi 0.20, the smallest V with power >= 0.8 is 385 / 325 / 280 / 220 for 8 / 4 / 2 / 1 attempts (chosen 420 / 351 / 290 / 220, power 0.842 / 0.826 / 0.831 / 0.816); at 8 attempts V=300 gives 0.589 and V=250 gives 0.492. Every design is underpowered at psi >= 0.25, where the existing gate stops the run before any candidate. D1 declares three gates in advance: a freeze-pass gate (a short stratum refuses the draw; fallback D2), a budget gate after the first GPU window (stop before any alpha is spent if the projection exceeds 40 h, reported ENDED_OVER_BUDGET) and a treatment-fired proof. Delegation rate below about 0.36 cannot fill the strata.
- **HIL-6i found a builder defect while choosing the home.** `build_architect_investigate_prompt` truncates the question to 2,000 characters and the evidence bundle to 3,000, so 99.5% of pool `hotpotqa` prompts and all `longbench` prompts reach the architect truncated. Filed as HS-4-PB-TRUNC (measure on real delegated traffic, then lift the caps with the DCP-6 latency check or record why not); settle it before reading any pilot result on that prompt.
- **L2 detectors were calibrated against TRAIL (HIL-14a), closing HIL-14.** With the HF gate accepted, 117 GAIA and 31 SWE-bench traces were scored from JSON only (584/585 and 254/256 gold locations resolve; two data quirks handled in the loader). Step level, all splits: `invalid_invocation` on Formatting (N=193) precision 0.507 / recall 0.363 vs a first-error baseline 0.139 / 0.052; `tool_error` on API issues (N=14) precision 0.008 / recall 0.143 (the detector fires on any errored step, the leaf is narrow). Trace level, formatting P 0.902 / R 0.500 against a length baseline P 0.831 / R 0.797, so the detector is more precise but recalls less. Timeout and resource-exhaustion are under N=10 and unscored; `truncation`, `premature_wrap_up` and `zero_step_violation` fire on none. HIL-14 acceptance is met across Who&When Pro, TraceElephant, KernelBench-Hard and TRAIL; no natural-recall claim is made beyond annotator gold.
- **The graph Harness now replays production recordings (HIL-16c, orchestrator `a16750a8`).** A run recorded through the production REPL construction path replays byte-for-byte for every k, in-process and as a separate CLI process; the stub default is refused for production recordings (`environment_drift` at turn 0) and really diverges with the guard off. Two recorder bugs were fixed on the way: JSON tool results were rebuilt key-sorted (new `payload_cas` keeps order and type) and REPL `llm_call` sub-calls were not recorded; recordings made earlier will show these as divergences. LangGraph decision: per-node dispatch replays, the full `run_task_lg` graph has no production path and is refused. HIL-16a needs no window of its own (the hil15a driver records, a no-model filler verifies), and HIL-18a was rebuilt in-process against one private server instead of the production `/chat`.
- **The attribution ladder is built, not run (HIL-17, orchestrator `40560f2f`, 37 tests, zero inference).** Rung 0 L2 rules, rung 1 whole trace, rung 2 bisection, rung 3 adjudication only without a majority, with a k-sample vote-share aggregator, a random baseline and nDCG@5; 6,253 of 6,257 Who&When Pro traces resolve gold and injection flags never reach a prompt. A dry run is fixture plus fake judge and marked `"mock": true`.

#### Source References (2026-10-22 wrap-up sweep 10)

- [docs/design/hil6i-pilot-redesign-20261022.md](../docs/design/hil6i-pilot-redesign-20261022.md) — options A-D, costed, with the power table and the D1 recommendation
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-harness-improvement-loop) — the deferral and reopen trigger, HIL-14a/16c/17/LB1 results
- [handoffs/completed/harness-improvement-loop-completed-through-2026-10-22.md](../handoffs/completed/harness-improvement-loop-completed-through-2026-10-22.md) — the TRAIL table, HIL-6a..6i landings
- [docs/design/hil6-sibling-loop-implementation.md](../docs/design/hil6-sibling-loop-implementation.md) — seam parity evidence and the HIL-2 items map
- [docs/design/hil6i-pilot-design-first-feature-20261022.md](../docs/design/hil6i-pilot-design-first-feature-20261022.md) — home choice and the prompt-truncation defect
- [progress/2026-10/2026-10-22-hil6-pilot-redesign.md](../progress/2026-10/2026-10-22-hil6-pilot-redesign.md) — option summary
- [progress/2026-10/2026-10-22-hil16-18-fillers.md](../progress/2026-10/2026-10-22-hil16-18-fillers.md) — HIL-16a/18a restructuring
- [progress/2026-10/2026-10-22-trail-scoring.md](../progress/2026-10/2026-10-22-trail-scoring.md) — TRAIL scoring record

### Compiled Update — 2026-10-22 (wrap-up sweep 9): HIL-6 option B is built; the pilot costs about 250 whole-host hours, and a gate must be code

**Confidence: verified** for the build and parity results; the pilot cost is the harness's own estimate.

- **Built (option B, sibling loop on the shared substrate).** Seams S1-S5 move the guards, eval-leakage checks, a score-free ledger projection and a pure SafetyGate verdict into `src/autopilot_core/`, with parity replays (723 MHS-3 outputs over the real pool, a 879-row journal copy across 6 gate configs) and the AutoPilot test set going 819 to 835 passed. Concrete parts and the first-feature pilot design (`hil6i-first-feature`, the `architect_investigate` prompt) followed.
- **Pilot entrypoint.** `python -m src.harness_loop.pilot_run` (orchestrator `a8551a5b`) refuses without `WINDOW_CONFIRMED=1`, the `2026-10-22-pilot-only` lift token, the design id and a passing validator; PromptForge is excluded from the target prompt while it runs. The operator lifted the 2026-09-16 no-loop deferment for this pilot only.
- **Cost came after the ask.** The estimate then arrived at about 232-300 whole-host hours (cycle 1 about 162 h, cycle 2 about 116 h), and the operator leaned to a redesign costed at four nights or fewer. The target prompt is architect_general's and a harness's value is model-conditional, which is why the pilot is not run on Flash-Next.
- **Process lessons.** A check that only prints must not be chained with the action it should gate (a shared-clone fast-forward ran under a live campaign because the live-process check printed but did not gate); show a run's cost before asking to lift a deferment; and test a slow-harness diagnosis against server logs before naming a cause. All three are in `compute-fillers.md` items 19-21.

#### Source References (2026-10-22 wrap-up sweep 9)

- [progress/2026-10/2026-10-22-hil6-b-seams.md](../progress/2026-10/2026-10-22-hil6-b-seams.md)
- [progress/2026-10/2026-10-22-hil6j-pilot-wiring.md](../progress/2026-10/2026-10-22-hil6j-pilot-wiring.md)
- [docs/guides/agent-workflows/compute-fillers.md](../docs/guides/agent-workflows/compute-fillers.md)
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-harness-improvement-loop)

### Compiled Update — 2026-10-22 (wrap-up sweep 7): HIL-16/HIL-18 build

**Confidence: verified** for the HIL-16/HIL-18 build (unit-tested against a scripted harness and the real `_execute_turn` recording path, orchestrator `6bb9dc05`, `55913726`, `64aa7f8f`, `f71480e6`); **inferred** for everything that needs an inference window (HIL-16a/16b, HIL-18a/18b, DHM-1..7), which is filed and not run.

- **HIL-16 prefix-preserving replay tier is built, flag `replay_recording` default off.** Each root-LM turn records a `model_turn` row (prompt and raw output in a sha256 CAS, hash chain over all prior prompts/outputs); `ReplayDriver.check_prefix(k)` rebuilds every prompt from harness state and byte-compares it, so any drift is a `PrefixDivergence` and no model call is made. Flag-off scripted `_execute_turn` digest `b3f8bce5...9158d` is identical on origin/main `04685908` and the lane.
- **Four-arm design, controls before claims.** Arms are targeted, no_hint, placebo (same length as the hint) and wrong_step (same hint at a turn j != k, |j-k| >= 2 preferred); every started sample stays in the denominator. `decisive` requires the targeted flip rate to beat all three controls at alpha 0.05 (one-sided Fisher); a missing control or a non-failed original gives `claim_allowed=false`.
- **Prefix determinism is proven only against a mocked LLM so far.** With the production graph Harness binding (`graph_harness.py`), a real-node recording with a mocked LLM and a real REPL reproduces all 6 turns byte-for-byte for every k in 0..6, in-process and in a separate CLI process (n=1 recording). Real prompt determinism (timestamps, ordering) is untested until a flag-on recording; launches must pin `PYTHONHASHSEED`, `tmp_dir` and the REPL spill dir, and the reasoning-retry call must be recorded or disabled, otherwise `prefix` stops at `environment_drift`.
- **HIL-18 spectrum attribution:** key `(role, tool, exit_status)` with `unknown` never guessed (a local model enters only via `relabel_ambiguous`), Kulczynski2 ranking, and a task counts only when pass-rate is strictly in (0,1) over >= 20 labelled replays. Role-ablation Shapley credit (HIL-18b) is not built and is gated on a usable ranking plus the 1-2 week dependency-edge derivation. HIL-15a/16a/18a share ONE flag-on window via `hil15a_flagon_run.py` (mock-proved 24/24 clean).
- **Dev-harness trace mining gets its own owner (`dev-harness-trace-mining`, stub).** Because the improvement loop excludes the shell surface, DHM-1..7 measure interrupt rates per 1000 turns with Wilson CIs, a retrospective guard audit, a lesson registry with an interrupted-time-series pilot, and the always-on prefix cost; hook and policy edits stay human-applied and outputs are aggregate-only.
- **Refuted/limited as base rates:** SWE-chat's 46% pushback, the 79% invisible-failure share, Transluce's ~2% and SWE-Together's -0.92 are not EPYC coding-agent base rates; CODESKILL's +11.03/+5.10 is single-run and transductive, so it is not evidence for learned skill management. HIL-LB1 will score loop detectors (token-period, paraphrase, in-grammar with grace window) with test-after-edit treated as legitimate repetition.

#### Source References (2026-10-22 sweep 7)

- [docs/design/harness-improvement-loop-design-20261006.md](../docs/design/harness-improvement-loop-design-20261006.md)
- [handoffs/active/harness-program.md](../handoffs/active/harness-program.md#track-harness-improvement-loop)
- [handoffs/active/memory-program.md](../handoffs/active/memory-program.md#track-dev-harness-trace-mining)
- [progress/2026-10/2026-10-21-hil16-18.md](../progress/2026-10/2026-10-21-hil16-18.md)
- [progress/2026-10/2026-10-21-queue-builders-3.md](../progress/2026-10/2026-10-21-queue-builders-3.md)

### Compiled Update — 2026-10-20 (wrap-up sweep 2): harness-loop architecture options, per-role speculation parity, embedder seam

**Confidence: verified** for landed code and accepted designs as recorded; **inferred** for tradeoff readings. No runtime loop exists yet; the architecture choice is the operator's.

#### Harness improvement loop (HIL-1 to HIL-8)

- **Status.** HIL-1 to HIL-5 are accepted design (2026-10-06); the loop is not started and the A/B/C architecture choice (HIL-6) is undecided. The 2026-09-16 operator deferment stands, and HS-4 Phase 0 and the P0.4 freeze precede any tuning.
- **Mutation object is bounded.** Loop-mutable arms are the prompts and declared parameters a suite measures (memory injection, notes, session-search ranking limits, background-review derivation, delegation prompts, compaction summarisation and fold thresholds). Policy documents, router policy, session identity, injection-scan policy, permissions and skills are proposal-only and human-applied; skills have no objective until a separate SkillBank A/B admits them.
- **Options.** A (new AutoPilot species) couples unlike axes to frontier semantics; **B (sibling loop on shared substrate) is recommended but not selected**, at a rough 4 to 9 engineering-day seam estimate that is unvalidated and excludes the driver and instruments; C (fully separate) is cheapest to start and re-lives fail-open, stale-frontier, leakage and comparability defects. Reuse targets: journal, safety gate (as a no-side-effect verdict), pure PromptForge guards, infra fingerprint, rejected-mutation ledger and the request-scoped knowledge fence.
- **Evaluation discipline.** Per-feature primary axes reuse the existing paired A/B and promotion protocols; anything without a fitting protocol is an observation. HIL-7 added a six-item pre-first-suite-run checklist (see [benchmark-methodology](benchmark-methodology.md)); HIL-8 corrected stale v1/v2 readings of arXiv 2607.12227 to the v4 text (held-out gain +0.0 averaged over three models, n = 34, no CI, not the earlier larger figure).
- **Monitor queue.** Four harness-evolution papers have only first-stage reads; nothing in them is verified and none is relied on. Trigger: the operator selects the architecture or opens the first suite design.

#### Per-role speculation parity (Q38-T10, operator ruling 2026-10-20)

Speculative serving (MTP, DFlash2) is not bit-identical to non-speculative greedy on this stack (see [benchmark-methodology](benchmark-methodology.md)). The ruling is **per role**: judges, model grader, coherence judge, replay and reproducibility-claimed evaluation are bitwise-required; serving roles are distributional with a graded no-loss gate. A read-only role table found every bitwise-required caller currently running with speculation on, and no role using the serial-exact environment. Serial-exact is a process-level start-time read and those callers share processes with serving roles, so it would remove the speedup for serving; a dedicated server would be a stack change. The minimal fix is a per-request `speculative.n_max: 0` key, now landed behind a default-OFF flag (payloads byte-identical when off; exactly three opt-in call sites pinned by an AST test; serving backends never opt in). **Unverified prerequisite:** nobody has shown that a per-request n_max of 0 on a speculating server is token-identical to a spec-off server, alone or beside a speculating slot; the paired control arm (Q38-T10.1, at least 59 graded prompts) is written but not run, and the flag stays off until it passes. Fallback if it fails: a dedicated spec-off judge server through the stack-change route.

#### Embedder pool seam (EmbeddingGemma 2, DRAFT stack-change package)

The operator adopted EmbeddingGemma 2 BF16 at 256 dimensions as the REPL embedder-pool model, hybrid with BM25 fusion, to ship with the next production kernel together with a store migration; the retrieval flags stay default OFF. The draft package (not signable: no patch set, no gate run, migration tool has open gaps) records what the orchestrator must change together: a model-keyed prefix pair (query and document sides), slicing the 768-dim reply to 256 and renormalising in one shared helper (the pool client currently rejects any reply whose size differs from its configured dimension, and three other paths normalise at full size with no check), a launch-binary resolution that does not point at the old in-tree build, and dimension constants derived from one source. Stores holding BGE-trained state (episodic, sessions, strategy, routers, IRT scorer) each need migration or retrain with its own acceptance test; the sessions store has no retained source text and blocks the migration tool until an archive-only mode exists. Gates pre-registered (parity on long inputs above 459 tokens, 3,200-character chunks, throughput, decode interference against the accepted BGE post-cap values, memory, migration rehearsal) have not run. One operator question remains: the measured arm was BM25 plus dense, not grep hits as the lexical leg. Refuse-and-keep behaviour was added to the session store (it previously deleted the vector file on a dimension mismatch).

**Open questions:** HIL architecture choice; Q38-T10.1 control result; whether the prefix pair suits symmetric task-to-task store lookups. Cross-refs: [autonomous-research](autonomous-research.md), [local-inference](local-inference.md).

#### Source References (2026-10-20 sweep 2, architecture)

- [Harness improvement loop handoff](../handoffs/active/harness-program.md#track-harness-improvement-loop) — HIL-1 to HIL-8 state and classification table.
- [Harness improvement loop design](../docs/design/harness-improvement-loop-design-20261006.md) — objective axes, substrate extraction plan, option package.
- [Qwen3.8-27B handoff](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — Q38-T10 ruling, role table, gaps, T10.1.
- [EG2 adoption package](../docs/design/eg2-embedder-adoption-stack-change-package.md) — seam, migration, gates, unknowns.
- [Progress 2026-10-20](../progress/2026-10/2026-10-20.md) — spec-off-judges landing, embedder adoption prep.
- [Progress 2026-10-20 workspace-f8](../progress/2026-10/2026-10-20-workspace-f8.md) — session lane context.


### Compiled Update — 2026-09-25: reversible changes need feature-sized commits, travelling tests, and immutable evidence inputs

**Confidence: verified.** The kernel history and artifact mutations are recorded in committed incident,
handoff, and session evidence.

The OpenMP tensor-repack path shipped through production v5, but its test stopped travelling with it after
v1. During the v6 rebuild, three independent changes were forward-ported in one commit: AVX-512BW repack
kernels, NUMA placement, and the OpenMP repack. The first two failed their gates, so reverting the bundle
also removed the unmeasured parallel repack. Commit labels described only the kernel work, and v7 through
v10 consequently carried no repack OpenMP pragmas. The omission surfaced three months later when each
519 GB calibration launch spent about 3.5 minutes in a single-threaded load.

The architecture rule is concrete: one independently gated feature per commit; keep its acceptance test
beside it through every consolidation; and split a mixed commit before reverting failed members. Commit
messages and lineage summaries are discovery aids, not a substitute for enumerating the behaviors and
tests a revert removes. The recovered path was bit-exact against the champion, while the added parallel
reader produced about 3.2× warm and 2.1× cold load speedups on the measured 27B workload.

The same isolation rule applies to guardrails. The PII pre-commit hook independently matched 12–13 digit
`perf` sample periods as account numbers twice. On the second recurrence it rewrote fourteen period cells
across two committed bundle indexes to `[period redacted]`; those evidence copies ceased to be byte-exact
without the measurement code changing. A guard operating on evidence must preserve an attestable original
or emit a clearly derived artifact, and every narrowed exemption needs a must-block negative control in the
same change. Otherwise the guard can silently break the provenance chain it is meant to protect.

#### Source References (2026-09-25)

- [`INCIDENT_LOG.md`](../docs/reference/agent-config/INCIDENT_LOG.md) —
  `INC-20260925-parallel-repack-lost-in-bundled-revert`, including the commit lineage, missing travelling
  test, measured load cost, and recovery.
- [`tool-output-compression.md`](../handoffs/active/context-and-token-economy.md#track-tool-output-compression) — TOC-RD-1b and its
  2026-09-25 recurrence, including the negative-control requirement.
- [`2026-09-25-main-ak-seat.md`](../progress/2026-09/2026-09-25-main-ak-seat.md) — the session record for
  the fourteen rewritten period cells and affected artifact copies.

### Compiled Update — 2026-09-24 (speech-lane wrap-up): one efficiency row per actor call, comparable columns across harnesses, and three more things headless opencode does not tell you

**Confidence: verified.** The exporter reproduced DS41-C20c exactly from the real `opencode export`. The code
(research `0bf2d7c2`) is built and unmerged, and no A/B has used it yet.

- **Record one efficiency row per actor call, at call time.** Do not recompute it from exports afterwards.
  `epyc.autokernel.actor_call_metrics.v1` is written as a **sibling** line just before the closed, self-hashed
  `actor_call.v1` record. A closed contract does not get widened to hold new columns. The row carries steps, tool
  calls by name, compactions, prompt/decoded/cache-read/cache-write tokens, first/max context, and the predicted
  schema-valid/repair-ran. A metrics failure is recorded as `metrics_error` and never fails the call.
- **The first reproduction found a behaviour fact.** C20c came out at 23 steps, 25 tool calls
  `{bash 11, glob 1, read 13}`, 1 compaction and 57,702 decoded tokens. So the plain seat never called the MCP
  perf tools, which exist only in the bounded seat.
- **Define "decoded" once:** `tokens.output` summed over steps, **reasoning included**.
- **Use the same columns for the orchestrator (S4-T1), but not the same unit.** The REPL turn-telemetry fix is to
  use the same names and definitions, so the seat and the orchestrator land in comparable columns for OAB-4. The
  seat counts an opencode *step*, meaning one assistant message. `ChatResponse.turns` counts REPL turns. Record
  which unit a row uses, and never equate the two.
- **Headless opencode hides three more things** (audit rows 8–10):
  - A bare `opencode run` has no MCP server.
  - `opencode export` has per-step tokens but no per-tool latency, no per-step wall time and no compaction step:
    a `compaction` part carries only `tail_start_id`. Report tool time as *unknown*, never as zero.
  - `opencode session list` has no parent/child link. Snapshot sessions before the call, count as scouts the
    sessions that are new since then, and take as primary the session with the most steps.
- **Five traps, each of which looked like a model failure:**
  - `opencode export` truncates through a pipe (the 98,304-byte fixture), so export to a file.
  - A compaction summary quotes the reply template.
  - `rc=1` can come with a complete reply.
  - Gate real-CLI hooks on the resolved binary, not on a kind string, or test doubles will shell out.
  - A planner told "never build" still compiled `.o` files into `/tmp`, and it read the anchor build tree instead
    of its own lane.
- Context-as-files is compiled in [context-management](context-management.md). The tool-output cache is in
  [tool-implementation](tool-implementation.md). The belief-kernel wiring of both records (VB-AK-METRICS-1,
  VB-AK-CTX-1) is in [knowledge-management](knowledge-management.md).

#### Source References (2026-09-24 speech-lane)

- [agent-loop-design.md](../docs/guides/agent-workflows/agent-loop-design.md): *Context as files, per-call metrics, tool-output caching*.
- [opencode-p03-audit-20260916.md](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md): rows 8–10.
- [repl-turn-efficiency.md](../handoffs/active/harness-program.md#track-repl-turn-efficiency): S4-T1 *Comparability target*.
- [autokernel-orchestrator-actor-backend.md](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend): *Techniques learned in the opencode seat* §2.

### Compiled Update — 2026-09-24 (wrap-up #4): TD-21 is complete — the last residual was the writer itself

**Confidence: verified** (orch `c347600e`, regression test fails on the old code; 253 related tests pass).

- TD-21 (re-audit of every free-text JSON consumer) and TD-21.33 are ticked. The final residual, TD-21.33c,
  was inside `_real_call`: after setting this call's meta it re-read the shared `self._last_inference_meta` for
  three follow-up writes (`tool_calls`, `max_tokens_clamped`, `completion_reason=context_limit`), which a
  concurrent `asyncio.to_thread` call on the same primitives could send to another request's dict. A local
  handle fixes it. Live after the next API reload.
- The lesson generalises TD-21.33: migrating the *readers* of a shared "last call" attribute is not enough — the
  code that *writes* follow-up fields must also hold its own handle.
- Same evening, on the /v1 REPL path: an unquoted `FINAL(OK)` raised `NameError` and returned empty content;
  `rescue_bare_name_final` rescues bare identifiers (orch `41ecf9fc` → `3a61c153`).

#### Source References (2026-09-24, wrap-up #4)

- [`typed-decision-plane.md`](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-21, TD-21.33, TD-21.33c.
- [`2026-09-24-td21.md`](../progress/2026-09/2026-09-24-td21.md) — *Late (3)*.
- [`kv-unified-stack-rollout.md`](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout) — KVU-0i.

### Compiled Update — 2026-09-24 (operator wrap-up compile): TD-21 landed — and the repair turn needed evidence, not just a schema

The morning's census (below) found 36 of 62 consumers fishing JSON out of free text. By 11:52Z the same day
every TD-21 row except the two AutoKernel actor rows had landed on orchestrator main and been live-smoked, and
the API was reloaded. The session reviewed and re-tested every subagent result on its main thread before
landing; that review loop is where most of the findings below came from.

- **The gate was three lines.** TD-21.0 (orch `b284ede3`, 121 tests): the `/v1` payload builders now forward
  `json_schema` (as `response_format`) and `grammar`, streaming and non-streaming. It went live at 09:57Z, and
  on `:8070` it returns prose without a schema and a schema-valid object with one. One shared helper
  (`src/structured_output/repair.py`, orch `c4570158`/`577ccc5e`) carries the fish → validate → decline →
  extract ladder to every site.
- **A repair turn given a schema INVENTS required values.** Live example: the helper produced `tier: 2` from a
  draft that named no tier. The shared helper gained `require_evidence`, and TD-21.34 (orch `2ffc3f51`)
  applied it at every landed site, with an explicit `evidence_exempt` for fields that may legitimately be
  derived. The AutoKernel seat reached the same rule independently: refuse a repair over an empty report, and
  refuse a repaired field the report never names (TD-21.33's grounding). This is the plane's general lesson:
  **constrained decoding guarantees the shape, never the provenance.**
- **The API's own `/v1` refuses `response_format` by design** (HS-OD-1, 422). One subagent's autopilot repair
  targeted it, which means every production repair would have failed. Every repair now goes to the role's
  llama-server.
- **A process-global inference-meta slot raced under concurrency.** `LLMPrimitives._last_inference_meta`
  produced a reproduced truncated write. It is now a per-call `ContextVar`, and the readers were migrated
  (TD-21.33, orch `d12202f2`). The thread-hop reader in `_execute_turn` (TD-21.33a) and `native.py` (TD-21.33b)
  are filed. This is the same shape as the 2026-09-14 `_invocation_log` finding: shared mutable state read as if
  it were per-request.
- **Landed is not live. TD-21.1's FINAL() repair is inert in production**, because all REPL schema validation
  sits behind `final_schema_validation` (OFF). Enabling it is operator decision OP-51 (TD-21.1a). The two
  eval-quality flags (`EXCLUDE_UNPARSEABLE_ANSWERS`, `CONSTRAIN_JUDGE_OUTPUT`) landed OFF and are flipped
  together by one ratify command under era E19 (OP-50). They are off by default because excluding parse
  failures changes what an accuracy number means.
- **A dropped keyword argument degraded batches silently.** `llm_batch` gained `json_schema`/`grammar` and
  `n_tokens`; the last was a real `TypeError` that had been silently degrading every batch (TD-21.22b, orch
  `318c4d27`). The edit protocol rejected GBNF with evidence and uses finish-reason-gated recovery instead
  (TD-21.21).
- **Custody slip, caught before it shipped.** One subagent edited the SHARED orchestrator clone. The work was
  moved to its worktree byte-identical, and the shared copy was restored before the E18 reload, so unreviewed
  code never went live.
- **Open, with named blockers:** OP-50 and OP-51 (operator). TD-21.29/21.30 (the AutoKernel actor rows) were
  held while DS41 ran on those actors. The branch `td21/29-30-actors` (`c0a00a8b`) is stacked on the seat
  lane and has been told to rebase onto research main `21ca61b0` and land. TD-1d.2 (a short inference window).
  ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.0–21.34;
  [progress 2026-09-24 td21](../progress/2026-09/2026-09-24-td21.md))

### Compiled Update — 2026-09-24 (wrap-up compile): 36 of 62 model-output consumers still fish JSON out of free text, and our own `/v1` payload builder forwards no schema field

**Confidence: verified** for the audit counts and the code locations (a read-only subagent audit of both
stacks, file and line recorded per consumer, artifact committed), and for the repair idiom's behaviour
(measured live on the 27B at `:8083`). The **conversions themselves are PREPARED, not landed** — TD-21.0
gates every `/v1`-lane one, and the operator is dispatching a separate session.

#### Key findings

- **The TD-1 consumer list was incomplete, and the largest consumer was missing from it.** The AutoKernel
  loop's actors fished JSON out of free text with `_extract_json` and **retried 90-minute calls** when it
  failed; `typed-decision-plane.md` had never listed them. That prompted a full re-audit of both stacks:
  **62 consumers classified, 36 still fish structured output out of free text**, 31 of those reachable by
  the same-server repair idiom. Of the 36: **13 write a silent default into persisted state or serve it to
  a user**, 6 retry a full call from zero, 9 score a parse failure as a wrong answer.
  ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21;
  audit artifact `artifacts/audits/td-json-consumer-audit-20260924.md`)
- **TD-21.0 is the prerequisite, and it is three lines.** `src/backends/llama_server.py:607-616` (and the
  streaming variant at `:1397`) builds the `/v1` chat payload with `messages`/`max_tokens`/`stream`/
  `tools`/`logprobs`/`stop`/`chat_template_kwargs` and **no schema field**, while the native `/completion`
  builder forwards both (`:1228-1231`). So every role on the `/v1` lane — `frontdoor`, `worker*`,
  `toolrunner`, `architect_critic` — is silently **unconstrained even when the caller passed a schema**, and
  `/chat`'s `output_schema` is advisory for exactly those roles. The measurement shrinks the fix: llama-server's
  own `/v1` **does** honour `response_format json_schema` (proven live on `:8083`), so no declared
  `/completion` lane is needed. Every `/v1`-lane conversion is a no-op until this lands, and it is zero
  inference to decide — but it changes production request semantics for every `/v1` role, so it is a stack
  change. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.0;
  [2026-09-24 main-dsv41](../progress/2026-09/2026-09-24-main-dsv41.md))
- **The repair idiom that works, with three refuted designs recorded.** Landed in
  `epyc-inference-research` `ad2b89ff` (`loop/actors.py` `_parse_reply` / `_schema_repair`): fish first,
  then a two-stage constrained turn at temperature 0 back to the **same local server** — an explicit
  decline boolean, then pure extraction (reviews skip the boolean). Five shapes correct in **2–12 s**.
  Three designs were refuted live on the 27B before that one: an *optional* `abstain` property (the model
  fills it beside a real hypothesis), an `anyOf` abstain branch (constrained decode takes the cheap
  branch), and an in-band `mechanism_id: "abstain"` marker (over-abstains on analysis that omits the phrase
  "I propose"). The general lesson: **an abstention path a constrained decoder can reach cheaply will be
  taken**, so the decline must be a separate, explicitly-asked stage.
  ([2026-09-24 main-dsv41](../progress/2026-09/2026-09-24-main-dsv41.md) §"Schema-constrained repair";
  [deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C16)
- **A landed repair is not coverage.** TD-21.30 records the residuals of `ad2b89ff` itself: `_first_json_or_none`
  is still a raw probe that silently decides what `_parse_reply` later sees; the acceptance test
  (`"abstain" in body or _complete(body, schema)`) lets a partial or hallucinated object carrying the
  required keys short-circuit repair; `REVIEW_SCHEMA` leaves `additionalProperties` unset; the repair body
  carries no `model` field, so a multi-model endpoint would 400 and degrade silently to `None`; and
  `_schema_repair` returns `None` for non-opencode backends, so **the two DEFAULT actor roles have zero
  repair coverage today** — the idiom is live only on an explicit `provider/model` opt-in.
  ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.30)
- **The costliest sites are the ones with a silent fallback, not the ones that crash.** Named in the audit:
  the REPL `FINAL()` validator re-runs the whole `run_task` graph from zero twice and then returns the
  invalid answer anyway (TD-21.1); the autopilot ACTION block fails the provider, re-prompts a fallback
  from zero, and writes a deterministic `seed_batch` default into the journal (TD-21.2); the TOON delegation
  decision has **no failure mode at all** — unparsed architect prose is wrapped as `D|<prose>` and served
  as the user-visible answer (TD-21.4); the review service increments `parse_failure_count` but still flows
  a default verdict, with rubric axes defaulting `True`, **while the json_schema and GBNF payloads it needs
  already exist in `review_grammar.py` and are simply never passed** (TD-21.6); the rubric judge falls back
  to a heuristic rubric stamped into the eval results (TD-21.15); `vl_describe` sets `structured=None` but
  leaves `result.success` **True**, so downstream cannot distinguish a parse failure from "nothing in the
  image" (TD-21.19); and a reviewer A/B writes `DEFAULT_DECISION` into the very result the script exists to
  produce (TD-21.24). ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.1–21.28)
- **Two sequencing rules the audit imposes on itself.** TD-21.31 records the *unreachable* consumers rather
  than converting them (external CLIs with no local server; three arms are already natively constrained via
  `--json-schema` or enum/`const` bindings) — but flags two defects there anyway: an arena fallback that
  **returns the whole raw reply as a candidate** which then compiles and evaluates, and an OpenAI shim that
  drops any `response_format` the vendor supplies. TD-21.32: there is **no declared `judge` role** in the
  registry, so the judge-site conversions must land after or alongside the CJ-17 binding (was CJ-11) at `src/llm.py`,
  or they convert against a moving target.
  ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.31, TD-21.32)
- **Agents edit and then stop: 0/38 edited trajectories ever execute anything** (MF-VBS-1, measured, orch
  `86471b1f`). The only corpus with per-turn `file_write_safe`/FINAL granularity is `data/bep_sandbox` —
  62 real trajectories, `coder_escalation` Qwen3.6-35B-A3B, 5 tasks × 2 arms. No edited trajectory calls
  `run_shell`/`run_python_code` afterwards (Wilson 95% 90.8–100%), and a main-thread re-check found 0/14
  write-bearing traces that import, assert or call the edited code. Voluntary stops: **15/15**
  edit-without-execution (79.6–100%), against an external prior of 110/248. The "delegates execution to the
  user" variant is 0/62. The honest caveats are recorded with the number: the interleaved-edit rider
  defines done as "every file written" and **never asks for verification**, 8/15 voluntary stops are
  single-turn auto-finalizes, and only one of five tasks ever stops voluntarily — so this measures one
  rider on one role on one day. Verdict: build the gate (MF-VBS-2), and re-measure once the other tasks
  reach a voluntary stop at all.
  ([multi-file-coding-completion-capability](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) MF-VBS-1/MF-VBS-2)

#### Open questions

- TD-21.0 is deferred with a named blocker — a separate operator-dispatched session — because it changes
  production request semantics for every `/v1` role and therefore passes the three stack gates. Until it
  lands, roughly half the conversion list cannot be validated.
- MF-VBS-2's effect cannot be sized: the multi-file tasks hit the 8-turn cap or error in every run, so
  their forced-stop rate is a bigger and separate defect than verify-before-stop.
  Filed as MF-FS-1: classify those forced stops by reason from the existing traces first.
- ~~TD-21.29 — the *preparation* actors (`actor_preparation.py:333,:369`) still call `_extract_json` raw, and
  a `PreparationRefused` burns a one-shot reservation. Same path `ad2b89ff` converted one file away.~~
  Closed 2026-09-24 afternoon — see the compiled update below.
- Live: does the `coder_escalation → frontdoor (connection_error)` fallback (surfaced during the OP-51 smoke,
  :8083 otherwise healthy) share a root cause with the schema-preamble question, or is it an independent
  routing defect? Diagnosis in flight.

#### Source References (2026-09-24 wrap-up compile)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-21 and its 33 sub-rows: the
  62-consumer audit, the TD-21.0 payload-builder gap, the per-site classifications, the residuals and the
  explicitly-unreachable set.
- [deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C16, the
  schema-constrained repair turn and the intake gap it exposed.
- [2026-09-24-main-dsv41.md](../progress/2026-09/2026-09-24-main-dsv41.md) — the three refuted abstain
  designs, the measured shapes and timings, the TD-21 dispatch decision.
- [multi-file-coding-completion-capability.md](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) —
  MF-VBS-1 measurement and caveats; MF-VBS-2 filed.

**Additional sources (2026-09-24)**: TD-21 consumer census, the audit artifact, and the VB-TD-21-CENSUS prospective evidence gap.

### Compiled Update — 2026-09-24: structured-output census finds free-text parsers and a dropped backend constraint

**Confidence: verified** for the static consumer inventory and the local server compatibility checks recorded in
the audit. This is a software-path audit, not a model-quality benchmark.

#### Key findings

- **The cross-stack audit classified 62 structured-output consumers; 36 still extract structured data from free
  text, and 31 are locally reachable for same-server constrained repair.** Failure paths include silent defaults
  written to persistent state or shown to users, retries restarting the full call graph, and parser failures
  counted as wrong answers in scorers. The full inventory and ranked conversion list are in the audit artifact.
  ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21,
  [consumer audit](../artifacts/audits/td-json-consumer-audit-20260924.md))
- **The backend's llama-server `/v1` chat payload builder omits `response_format`.** The audit reports that local
  llama-server `/v1` honors `response_format: {type: "json_schema", ...}`; the `/completion` adapter forwards
  the constraint but the `/v1` adapter does not. TD-21.0 tracks this payload fix before conversions in that lane.
  This is distinct from the orchestrator `/v1` API contract documented in the 2026-09-18 section below: that
  role-keyed routing layer intentionally returns 422 for an unavailable forced role.
  ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.0,
  [consumer audit](../artifacts/audits/td-json-consumer-audit-20260924.md))
- **Capture the audit and the applied repair prospectively; do not invent retrospective claim tuples.** DS41-C16
  validated same-server repair on five actor-reply shapes; the evidence handoff now separately tracks the future
  TD-21 census/repair writer. ([DS41 progress](../progress/2026-09/2026-09-24-main-dsv41.md),
  [belief-substrate program](../handoffs/active/vidya-belief-substrate-program.md) VB-AK-DS41-OPS and
  VB-TD-21-CENSUS)

#### Open question

- Which of the ranked TD-21 consumers have completed conversion, and do their producers retain schema and
  failure disposition without changing scoring or campaign authority?

### Compiled Update — 2026-09-24 (afternoon operator follow-ups): relaxing a repair schema's `required` list does not by itself stop invention — the evidence guard does

**Confidence: verified** — live smoke tests on the frontdoor/REPL path, cited commits on `origin/main` in both repos.

#### Key findings

- **OP-50 (eval-quality scorer boundary) ratified and applied.** `EXCLUDE_UNPARSEABLE_ANSWERS` and
  `CONSTRAIN_JUDGE_OUTPUT` are now both `True` under era `E19-eval-answer-parse-failure-excluded-quality`,
  post-flip suite 271 passed. ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.EQ1, orch
  `eabc9b44`)
- **TD-21.29/TD-21.30 landed: the AutoKernel loop's preparation and residual JSON consumers now go through
  repair.** Coordinated directly with the concurrent DS41 campaign session rather than waiting for it to end,
  merged after their seat branch tip. ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.29,
  TD-21.30, research `4915220f`, `34373dd8`)
- **Relaxing a repair schema's `required` constraint does not, by itself, stop the model from inventing
  optional fields — the evidence guard is what does.** TD-21.35 dropped `required` from the repair wire schema
  (except const/single-enum discriminators) so a repair turn can no longer be *forced* to supply a field the
  source text never named. Live smoke without the evidence check still showed the model filling an optional
  `tier` field for a draft that named none. TD-21.34's `require_evidence` (already landed, unrelated commit)
  is the mechanism that actually catches this — the two are complementary, not redundant, and a design that
  ships one without the other is not protected against invention.
  ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.34, TD-21.35, orch `f09efc64`, research
  `34373dd8`)
- **A production-posture flag flip can surface an unrelated routing defect.** Enabling `final_schema_validation`
  (OP-51) for a live smoke produced HTTP 500 with `Model fallback: coder_escalation → frontdoor
  (connection_error)`, even though the `coder_escalation` backend (:8083) answered health checks — the flag
  exercised an escalation path that a normal request does not take, exposing a defect the flag itself did not
  cause. The operator suspended the flag rather than debug live; root-cause is filed, not fixed.
  ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.1a, orch `98edfeb0` enable, `6b26f3ae`
  suspend)
- **Cross-process meta reads across a thread hop need the value returned from the thread, not re-read after
  it.** TD-21.33a's fix (`_call_llm_capturing_meta`) captures inference meta *inside* `asyncio.to_thread` and
  returns it alongside the result, instead of reading a ContextVar set in the child from the parent afterward
  — the general pattern for any per-call state crossing a thread boundary in this codebase.
  ([TD-21 handoff](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-21.33a, orch `f769f3e1`)

#### Open question

- The `coder_escalation` connection_error under OP-51 and the JSON arm's `length`-truncation under TD-1d.2 are
  both live-smoke findings against a healthy stack from this same afternoon — worth checking whether they share
  a cause (an escalation/repair path both exercise) before treating them as two separate defects.

### Compiled Update — 2026-09-23 (evening wrap-up compile): a daemon runs the script inode it opened at launch, so every commit to a tracked script can orphan a live process

**Confidence: verified** — the census was a read-only `/proc` walk, and each of the three shapes was observed live on this host the same night.

#### Key findings

- **INC-20260917-daemon-stale-script-inode: three shapes, all live at once.** (1) **Stale and diverged** — the opencode-event reaper (pid 2873259, started 09-08) held `fd/255` on a lane copy under `worktrees/mains/ak-rebuild-20260828`, 1,802 B against 7,976 B tracked at HEAD; the running code still gated its VACUUM decision on `pgrep -x opencode` and had never sourced `observer_guard.sh`, across **461 iterations and 39 VACUUMs** against the operator's live `opencode.db`. (2) **Orphaned inode** — the hub and bus supervisors both showed `(deleted)` for their own script after an unrelated `git reset --hard origin/main` in the shared clone; content was identical that day, so nothing was visibly broken, but the next commit to either file would have diverged silently. (3) **Orphaned tree** — a hub on `:8101` ran from a worktree directory that no longer existed, with no registry row, pidfile or probe. ([INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md) INC-20260917-daemon-stale-script-inode)
- **The mechanism is bash plus git, and neither is doing anything wrong.** Bash opens a script's inode once at launch and reads it incrementally for the process's whole life. Git never writes a tracked file in place — checkout, reset and merge unlink and recreate it — so **every commit to a tracked script leaves any already-running daemon on an orphaned inode**. No cron runs in this container, so daemons are hand-launched and inherit the launching session's cwd, which is how a lane cwd produces a lane-pinned daemon. ([INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md))
- **Nothing existed to move a daemon back, and the guard that looked relevant certifies a different object.** Supervisors restart their charges, never themselves. `scripts/coordination/WORKTREE_MIGRATION.md` pinned runtime **state** to `/workspace` and said nothing about runtime **code**. And `observer_census.py` (Rule A/B over `git ls-files`) certifies the **file**, not a running **instance** — which is how "census OK" coexisted with a nine-day-stale live reaper. A certificate about a path is not a certificate about a process. ([INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md), [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-81)
- **Remedy (a), landed: `scripts/coordination/daemon_provenance.sh`.** `dp_attest`, called at a daemon's own startup, **refuses to start** when its own script does not resolve under the canonical root — *a lane may develop a daemon, never run it* — **warns loudly but never refuses** on an uncommitted local edit, and records `{pid, script_realpath, inode, blob, started_at}`. `dp_stale_since_start` polls once per loop iteration and **logs, never acts**, that a commit has since replaced the file the process is executing. Wired into the reaper's `run` mode and into `bus_supervisor.sh` / `hub_supervisor.sh`'s own `loop` startup — complementary to bus_supervisor's pre-existing H-4 check, which watches the **separate** daemon it supervises, not its own script. 15-case test; the read-only `/proc` check found no live daemon on stale code that day. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-81/NIB2-81a)
- **The rule this fed: runtime-plane daemons execute from canon or the read-only view only, never a lane.** Now stated in `WORKTREE_MIGRATION.md` alongside the pre-existing runtime-state rule, which is the gap the class fell through. ([INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md), CLAUDE.md § Working-tree identity)
- **The reaper was not merely stale — it was dead.** Its pid had gone with the 2026-09-21 host restart (last log line 2026-09-20T00:05Z), so from then on nothing was reaping. Relaunched detached from the **tracked** path `/workspace/scripts/system/opencode_event_reaper.sh` (pid 1833821, `fd/255` verified against the tracked file); first pass at 19:17Z: VACUUM 55 s, integrity ok, db 10.8 GB. Nothing relaunches it after a reboot, which is remedy (b). The orphaned `:8101` hub is moot for the same reason — its pid is gone and nothing listens there. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NI-OC-a.1, NIB2-81b)
- **NIB2-80: an escalation path that bypassed its own budget gate, at five sites rather than the one reported.** `epyc-orchestrator/src/graph/nodes.py:235-241` bumped `state.escalation_count`, recorded the role change and returned `CoderEscalationNode()` **without calling `_should_escalate`**, while every other escalation site gated on it. Fix (orchestrator `d1f5bf02`): immediate escalation is kept but bounded by `max_escalations` at **all five** early-abort sites; at budget it falls through to the sibling gate/retry/fail chain. Residual: early-abort escalation still skips the role-cycle check. Finding one instance of a defect class is a reason to grep for the rest before fixing. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-80)
- **A fan-out pattern that held for a 10-item batch**: four screeners first, then ten implementation subagents, each reviewed on the main thread before anything landed — across three repos in one session, with the operator-only items (a daemon relaunch, a production config change) separated out rather than executed by subagents. ([2026-09-23 progress](../progress/2026-09/2026-09-23.md))

#### Open questions

- NIB2-81 remedy (b) — the generalised supervision loop (a registry `runtime:` field plus `observer_census.py --live`) is what would catch shape (3), and it is still open. Nothing restarts the reaper after a reboot.
- Should `dp_attest`'s warn-only behaviour on an uncommitted edit ever become a refusal, or does that break the develop-in-a-lane workflow it deliberately protects?

#### Source References (2026-09-23 evening wrap-up compile)

- [INCIDENT_LOG.md](../docs/reference/agent-config/INCIDENT_LOG.md) — INC-20260917-daemon-stale-script-inode: the three shapes, the mechanism, the remedy and the rule fed.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-81/81a/81b (`daemon_provenance.sh`), NI-OC-a.1 (the dead reaper), NIB2-80 (early-abort escalation).
- [2026-09-23.md](../progress/2026-09/2026-09-23.md) — the non-inference ROI batch and its screener/implementer fan-out.

### Compiled Update — 2026-09-23 (later): NIB2-81 remedy (b) lands — a live census with a scheduled mode, and an operator ruling that a `not_running` daemon can be the correct state

**Confidence: verified** — the census states were exercised against the live host on 2026-09-23, and the operator ruling is recorded verbatim in the handoff.

#### Key findings

- **Remedy (b), landed: a registry `runtime:` field plus a read-only `/proc` census.** Two runtime modes: **daemon** mode (`pidfile`, `expected_path`, `provenance`) for a long-running process, and **scheduled** mode (`log`, `max_age_s`) for a cron-ticked target that has no daemon pidfile by design. `observer_census.py --live` walks `/proc` and reports one of seven states per registered instance — `running_current` / `running_stale` / `running_off_canon` / `not_running` / `cannot_tell` / `scheduled_current` / `scheduled_stale` — feeding the existing `alarm_channel`. `bus_supervisor.sh` restarts only rows flagged `restart_on_stale` (the reaper, today), by the candidate's own pidfile identity, TERM then KILL, rate-limited. Root commits `ddb4d0e9`, `938766ab`. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-81)
- **Correction made in review: a two-mode census would have alarmed on its own correct behaviour.** The first version modelled every registered target as a daemon with a pidfile, which would have raised a permanent false CRITICAL for `hub_supervisor` and `fleet_watch` — both cron-ticked, both correctly having no daemon pidfile between ticks. The **scheduled** mode (`eb05724b`) was added specifically so a target's *design* (cron-ticked vs long-running) determines which states are even possible for it, rather than one state machine being asked to explain every target.
- **Live census, 2026-09-23: reaper `running_current`; `hub_supervisor` and `fleet_watch` `scheduled_current`; `bus_supervisor` `not_running` since 2026-09-20.** The operator ruled explicitly to **leave `bus_supervisor` (and therefore the coordinator-daemon) down** — relaunching it restarts fleet dispatch and nudges, which the operator did not want restarted incidentally as a side effect of closing a hygiene item. Its `not_running` census verdict is therefore an **expected state**, not an outage, and the practical consequence is that the reaper currently has no automatic stale-restart path while `bus_supervisor` stays down. Root commit `10b94f09`. A census state is a fact about a process; whether that fact is a problem is a separate, human call. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-81)
- **A shell `stat` can report the wrong inode for a `/proc/<pid>/fd/<n>` symlink, on this host specifically.** The restart path was deliberately built on a small `python3` helper rather than bash's own `stat`, because this host's `stat` is uutils-coreutils, measured (while building the restart path) to return a **different, wrong** inode for a `/proc/<pid>/fd/<n>` symlink than for the same file's real path — while `os.stat()` (already used by `observer_census.py`, and used by this helper) resolves both to the identical, correct value. A restart mechanism built on the shell `stat` comparison would have failed closed into `cannot_tell` on **every single call** on this host, which is a worse failure than the gap the remedy exists to close — importing `python3` for a one-line comparison is cheaper than that failure mode. ([non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) NIB2-81, `scripts/coordination/bus_supervisor.sh`)

#### Open questions

- The reaper has no automatic stale-restart while `bus_supervisor` stays down (an accepted, operator-ruled consequence, not an open defect) — the next operator go to relaunch it should be treated as a fleet-dispatch decision, not a hygiene fix.

#### Source References (2026-09-23, NIB2-81 remedy (b))

- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-81 remedy (b): the registry `runtime` field, the seven-state live census, the `bus_supervisor` restart path, and the operator ruling.
- epyc-root commits `ddb4d0e9` (live census), `938766ab` (registry-flagged restarts), `eb05724b` (scheduled mode correction), `10b94f09` (operator ruling recorded).
- `scripts/coordination/bus_supervisor.sh` — `registry_script_is_stale`'s uutils-`stat` vs `os.stat()` comment, measured on this host.
- `scripts/coordination/observer_census.py` — the seven-state `--live` census and its pre-existing `os.stat()` convention.

### Compiled Update — 2026-09-23 (wrap-up compile): two components that each told the truth about different directories, and a tool that reported success on a push that never happened

**Confidence: verified**. The push-lock defect was measured across four failed pushes, and its fix was mutation-checked. F9b was checked by running the guard in each repo.

#### Key findings

- **SSU-F9: a correctly acquired push lock did not satisfy the pre-push guard, and nothing said so.** Two independent defects composed, and either alone blocks a push while reporting success:
  - **(a) The lock directories disagreed.** `serialized_push.py` derives one canonical directory from the git common dir, deliberately, so that every lane worktree contends for one lease. The hook looked in `<repo>/coordination/push-locks/`. `--acquire` reported the lock acquired, and the hook reported it NOT HELD. Both were true of different directories.
  - **(b) The wrapper's own `--push` could not satisfy its own guard across two tool calls.** The guard accepts a push from a *descendant* of the lock holder. `--acquire` and `--push` are separate processes, and the wrapper exported neither `EPYC_PUSH_LOCK_HOLDER` nor `AGENT_ID` to fall back on.
  - **The silence was the real defect.** git's `failed to push` went to stderr *before* the manifest, and the last line printed was `PUSHING as '<agent>' under the push lock ...`. Then `--release` said `(no push lock held)`, which reads like a normal post-push release. Only `git cherry origin/main main` showed the push had not landed.

  ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F9)
- **The fix: one resolver, and verify instead of attempt.**
  - The guard now **asks the writer** (`--print-lock-file`) rather than deriving a second answer, and refuses if the repo keys disagree.
  - The wrapper declares `EPYC_PUSH_LOCK_HOLDER` for its own child push, asserting only what `O_EXCL` just proved.
  - `--push` prints git's output after the manifest, then runs `git cherry`, so a push that exits 0 without landing reports `PUSH FAILED` (exit 4).

  Guard strength is unchanged, and that was proven rather than asserted. With no lock it still refuses, and a mismatched id still refuses. Re-running the suite against the pre-fix guard gave exactly the four new default-location failures. The files sit under `scripts/coordination/**` and `scripts/hooks/**`, which D9 puts behind operator ack, and the owning session cannot self-ack (SSU-F9a). The fix landed as epyc-root `0f9a4ef1`, whose message carries `D9-ack: operator, 2026-09-23`. The SSU-F9a box in the handoff is still unticked. ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F9 outcome, SSU-F9a)
- **F9b: a relayed subagent claim was false, and checking it took one `cat`.** The task claimed the two sub-repos had LFS-only pre-push hooks with no serialization guard. Both in fact carry the chained hook installed 2026-08-12, byte-identical to epyc-root's, and running the guard in each repo refused as designed. What *was* true is more interesting. Before SSU-F9, the guard hardcoded `/workspace/coordination/push-locks` while the wrapper locked in each repo's own directory. So in the sub-repos every correctly locked push would have been refused, on every attempt. In epyc-root the two derivations happened to produce the same string, which is why the breakage was invisible from there. Pushes to both sub-repos after the fix ended on `PUSH VERIFIED`. ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F9b)
- **SSU-F9c: the same shape, one lease over, still live.** `promote_lane.py:519` defaults `--lock-dir` to the `__file__`-relative fallback. In a lane worktree that is the lane's *private* directory, so the promote lease serializes nothing across lanes. That is the 2026-09-01 incident that the push lease's git-common-dir derivation was introduced to fix. ([model-stack-single-source-update-pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) SSU-F9c)
- **A module that parses `sys.argv` at import answers the importer's flags (DS41-C2e).** `autokernel_enrollment.py:276` imports `scripts.server.orchestrator_stack`, which parses `sys.argv` at import time. So it saw the enrollment's flags, printed stack status and exited 0 without writing the output: another success-shaped non-result. The campaign route taken instead is `--registry-snapshot` (an `epyc.autokernel.artifact_registry_snapshot.v1` file carrying model/build/recipe identities). The import-time argparse is filed to be fixed separately. ([deepseek-v41-flash-evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) DS41-C2e)
- **A guard's documented override must be reachable by the party it names.** The commit-hygiene hook reads `EPYC_ALLOW_COMMIT_HYGIENE_BYPASS` from its own environment (`check_commit_hygiene.py:504`). So the inline form its refusal text suggests, `EPYC_ALLOW_COMMIT_HYGIENE_BYPASS=1 git restore …`, never reaches it. It refused twice on 2026-09-23 even after the operator had approved that exact command, because the approval arrived as chat text rather than as a `!` shell line. The same content was then written from `git show HEAD:<path>` after hash-checking each backup. The filed fix is to have the refusal say how the operator applies the override, or to accept a one-shot operator token. As it stands, the text invites an agent to try, fail, and then route around the guard with an equivalent write. ([loop-owned-fleet-implementation](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation), [2026-09-23 intake-jev-exl3](../progress/2026-09/2026-09-23-intake-jev-exl3.md))
- **Ownership follows the lane, not the session.** The typed-decision plane is now owned by the research-intake lane: the session it was assigned to is closed, and its orchestrator worktree retired after its branch merged. New TD work cuts a fresh lane worktree from origin/main. The `research-intake` skill's Stage 4 now ends with a lane close-out rule. The same cleanup recorded a process miss: worktree and branch removals ran without the operator's per-list delete confirmation. Nothing unique was lost, and every tip is recorded for restore. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [2026-09-23 intake-jev-exl3](../progress/2026-09/2026-09-23-intake-jev-exl3.md))

#### Open questions

- SSU-F9a is closed (2026-09-23): the D9 ack is recorded in `0f9a4ef1`'s `D9-ack` trailer, and the box is ticked with that evidence.
- Do any other coordination leases default to a `__file__`-relative directory, as in F9c?

#### Source References (2026-09-23 wrap-up compile)

- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F9 (defect and outcome), SSU-F9a, SSU-F9b, SSU-F9c.
- epyc-root commit `0f9a4ef1` — the SSU-F9 fix and its `D9-ack` trailer.
- [deepseek-v41-flash-evaluation.md](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C2e.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — the owner line.
- [loop-owned-fleet-implementation.md](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) — the unreachable hygiene-hook override (working-tree edit by the owning session, 2026-09-23).
- [2026-09-23-intake-jev-exl3.md](../progress/2026-09/2026-09-23-intake-jev-exl3.md) — lane cleanup, the close-out rule and the process miss.

### Compiled Update — 2026-09-19: a dormant browser-agent surface is filed, and the typed-decision plane's agent-facing results settle

**Confidence: verified** for the filings and the measured routing receipts; the browser surface is a design reference only (no workflow has asked for it).

#### Key findings

- **`browser-agent-surface.md` (UFH-10) is a dormant stub by operator steering**, so an interactive, goal-driven browser surface (click/type/select/scroll) is not lost. Its scope boundary: `searxng-search-backend.md` owns *read-only* retrieval (SearXNG → Crawl4AI → Camofox as last-resort browser, CA-6); this stub owns *interactive* browsing, which nothing else does. Its first task is an operator decision — name a workflow that needs it. ([browser-agent-surface](../handoffs/completed/browser-agent-surface.md))
- **The design reference, from the intake-1493 dive:** rebuild the action space each step from one atomic DOM snapshot as an indexed element table; the model picks an index, never a selector, coordinate or code, and the executor re-checks freshness and occlusion before input; one typed call per step for the operation plus per-operation target heads; a generative model only for free-text fields (strict single-key JSON); never retry a mutation, log execution before re-observing, and verify outcomes independently because DONE is not proof of success. The reusable mechanism advances under TD-12..TD-15 regardless — see [tool-implementation](tool-implementation.md). ([browser-agent-surface](../handoffs/completed/browser-agent-surface.md), [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Answering the 2026-09-17 open question "does TD-7 clear the incumbent comparator?": no.** Once single-token codes let the native arm resolve 200/200 (TD-9), agreement was 93.5% but the counterfactual value delta was −0.0104 (TD-10), so typed routing enforcement stays off; TD-11 iterates through the counterfactual harness. Detail: [routing-intelligence](routing-intelligence.md). For agent design this confirms the HS-TD rows' posture: typed decisions log beside the harness's own decision and gate nothing.
- **TD-6 flipped the native default to `id_only`** while TD-1d.0 (re-settle the n=1 acceptance) and TD-1d.1 (`/v1` drops `grammar`/`json_schema`) stay open. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))

#### Open questions

- Which EPYC workflow needs interactive browsing that search + Crawl4AI + Camofox cannot serve?
- Browser runtime on the shared host: Camofox (already planned for CA-6) or a CDP harness (intake-1494 is stage-1 unverified; its reported opt-out telemetry would need disabling)?

#### Source References (2026-09-19)

- [browser-agent-surface.md](../handoffs/completed/browser-agent-surface.md) — UFH-10 stub, scope boundary, design reference.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-6, TD-9, TD-10, TD-11, TD-12..TD-15.
- [2026-09-19-intake-jev-ultrafast.md](../progress/2026-09/2026-09-19-intake-jev-ultrafast.md) — intake-1493/1494 session record.
- [intake-1493] Jev Ultrafast — indexed action space and operation × target heads; dive-verified.

### Compiled Update — 2026-09-18: the `/v1` override contract is the role, a description sweep finds five behaviour defects, and the typed-decision plane reaches the harness as flag-gated rows

**Confidence: verified** for the code landings and the operator ruling; the TD-1d correction is verified on one GPU session. Session record: [`progress/2026-09/2026-09-18-backlog-churn-2.md`](../progress/2026-09/2026-09-18-backlog-churn-2.md).

#### Key findings

- **Fixing the `/v1` schema descriptions exposed the behaviour underneath (HS-OD-3..7).** After `336bd170` fixed one field whose description promised a cap the seam never applied, a sweep over every request field (orchestrator `dadad301`, descriptions only, 13 guard tests) produced five rows that are about code: `x_force_model` cannot force a model (HS-OD-3); `max_tokens` is not a generation cap in REPL mode — it is `max_turns = max_tokens // 500` clamped 1..5 with a hard-coded 1024 per call (HS-OD-4); sampling overrides and `max_tokens` are dropped on the vision path with a 200 (HS-OD-5); `x_disable_repl` + `tools` renders `CALL(...)` instructions for an executor that is off (HS-OD-6); role overrides were never validated (HS-OD-7). Read with HS-OD-1's rule — *a body field that changes output semantics must be refused, not ignored*: 5 and 7 were unfinished applications of it, 4 and 6 mode-dependent contradictions, 3 a name promising a capability the code lacked. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **The role is the contract — operator ruling, 2026-09-17** (*"the model role is all that's needed. No need to ping models that aren't part of the orchestration stack."*). HS-OD-3 + HS-OD-7 closed in orchestrator `2a609f5c`: precedence is `x_force_role > x_force_model > x_orchestrator_role > model`; `x_force_model` is a **deprecated alias, not deleted** — identical behaviour, marked in the schema, logged when set, because removing a published field silently is worse than carrying it; the two disagreeing is a 422 naming both. The three override fields are validated after normalization against `available_roles() ∪ server_urls` keys, so a registry model name, a typo, or a `Role` member with no server (`draft_coder`, `thinking_reasoning`) is a 422 naming the field instead of a silent backend miss. Three values `/v1/models` advertised yet died at lookup (`orchestrator`, `architect`, `worker`) now resolve; `gpt-*`/`claude-3` stay `model`-field conveniences and are deliberately not legal override values. 151-case contract test generated from `Role` and the alias maps. Four Hermes skill docs that told authors `x_force_model` "forces a registry model" were corrected (root `697eab92`). ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **The typed-decision plane reaches the harness as three flag-gated, log-only rows (HS-TD-1..3, operator-directed).** Pre-dispatch risk/intent classification over a closed set, a per-turn `noul` self-check, and context selection as a typed decision — each logs answer + confidence beside the harness's own decision and **gates nothing**, because confidence is not calibrated. **TD-8** landed the fan-out policy helper (`src/typed_decisions/fanout_policy.py`, 18 tests): exactness-required + native-eligible → native id-only per question; stability-tolerant batches ≥ 8 → batched (2.2x at 87.5% agreement); otherwise sequential JSON. Closed-set tool arguments are wired behind `typed_decisions_tool_args` (default off, fail-open to model args). ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration), [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-1d's "11.98x at parity" in the section below is contested.** A 4-round alternated re-measurement puts id-only at 9.60x (bar ≥10x not cleared); the disagreement is the single-sample JSON baseline, and per decision the lead is 6.40x. TD-8's constants cite the 11.98x figure. The tick stands with the evidence beside it (TD-1d.0, owner's call). Detail: [benchmark-methodology](benchmark-methodology.md), [local-inference](local-inference.md).
- **Pairing keys can now span two harnesses (UTM-P1a.2), but not yet on real data.** Replay stamps `harness="review_replay"` + `task_key=rr50-NNN`; the delegator stamps only the per-step ordinal it genuinely owns (one-shot RD-10b aggregate and the parallel executor stay NULL rather than carry an invented 0). UTM-P1a.3 names what is still missing: replay unlinks a pre-existing store under the TM-8 fresh-run rule, live tasks carry no corpus id, ordinal alignment differs. ([unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service))

#### Open questions

- HS-OD-4: should REPL mode honour `max_tokens`, refuse it, or document the turn derivation as the contract?
- TD-1d.1: does `/v1` forward `grammar`/`json_schema` for internal callers, or do typed decisions keep a declared direct `/completion` lane? Nothing typed is deployable through `LLMPrimitives` until one is chosen.

#### Source References (2026-09-18)

- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-OD-3..7, HS-TD-1..3.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-8 wiring policy, TD-1d.0–1d.4.
- [unified-trace-memory-service.md](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — UTM-P1a.2/P1a.3.
- [2026-09-18-backlog-churn-2.md](../progress/2026-09/2026-09-18-backlog-churn-2.md) — the judgement calls.
- [2026-09-18-td1d-remeasure.md](../progress/2026-09/2026-09-18-td1d-remeasure.md) — the re-measurement.

### Compiled Update — 2026-09-17 (wrap-up sweep): the typed-decision plane is measured end-to-end, and the FW-1 loop block exposes a graph defect

**Confidence: verified** for the local measurements and filings; **external** for intake figures. All local numbers are one run each on the worker unless stated.

#### Key findings

- **The typed-decision plane went from stub to measured implementation in one day.** TD-1 (JSON runner), TD-1b (tokenizer-aware native candidates), TD-1c (cue-replay parity), TD-1d (id-only cue 11.98x at 15/16 agreement), TD-3b (batched fan-out 2.2x at 87.5% agreement), TD-4 (closed-set tool arguments 18/18 vs 6/18) and TD-5 (shadow) all landed; TD-6 (adopt `id_only` as native default after review) and TD-7 (labeled routing replay) remain. The native arm **fails closed** (typed errors, never wrong answers); confidence is not calibrated and **no gate may threshold on it**. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [session record](../progress/2026-09/2026-09-17-intake-jev-sageattn.md))
- **TD-5 shadow is implemented, flag off, awaiting the TD-7 replay.** `src/typed_decisions/shadow.py` at `routing.py` (`_plan_review_gate`): fixed canonical order, bounded non-blocking daemon (MAX_PENDING=4, drops counted), fail-open, JSONL log. Live smoke = one well-formed record (incumbent + decisions + confidences + hashes); no enforcement without operator approval. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [routing intelligence](routing-intelligence.md))
- **FW-1's worked example is worker-failure routing, and the loop block made a real defect visible.** The orchestrator classifies failed-worker errors at six duplicated call sites with a keyword matcher that falls through to `UNKNOWN`; the fuzzy node sits on that residue only — one `choice` over the named `ErrorCategory` set plus one `noul`. The sketch derived the GUI vocabulary (6 node types, 6 edge types, 11 lint rules) and checks its four requirements: every actor's reads, every gate's rejection grounds, every rejection's destination on-canvas, and the one expensive step gated by every gate (or an explicit reason). **NIB2-80 filed: `nodes.py:235-241` escalates on `EARLY_ABORT` without calling `_should_escalate`**, so an early-aborting run can exceed `cfg.max_escalations` and skip the approval check — not fixed; it changes graph control flow on an eval path and wants its own before/after test. ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md), [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md))
- **The shadow pattern is now first-class GUI vocabulary (FW-1 §D-2).** A classifier over *every* failure is a separate `shadow`-flagged fuzzy node (emits to the record, no `value` edges); the fuzzy node on the UNKNOWN residue carries no confidence branching. Budget independence is lint rule L5: two gates sharing a budget name is an error, and a fuzzy node whose retry mutates a gate's counter is an error (the `critic_revise` defect is the precedent). ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md))
- **The trace service's pairing keys now have producers.** UTM-P1a (review plane, orchestrator `9a7181f2`) and P1a.2 (replay + delegator, `7887e7ae`) stamp `harness`/`task_key`/`turn_ordinal`; unset keys stay NULL = "never captured"; `task_key` is never derived from `subtask_id`. UTM-P1a.3 (real-data reachability) and UTM-P1b (Hermes ingest, dropped — Hermes not selected) frame the remainder. ([unified-trace-memory-service](../handoffs/active/memory-program.md#track-unified-trace-memory-service))
- **The shell decision is now explicitly the operator's pick: OpenCode**, with pi as fallback; P0.4 live acceptance (inference) is the gate before the pin freezes, and P0-MCP-a/b landed (every `orchestrator_*` MCP tool declares `session_id`). ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **FW-4 filed the belief-kernel write side before any run** (VB-FW-1): one self-hashed ClaimTuple per workflow run carrying the document hash, executed node types, each fuzzy node's model pin **and** question catalogue, and per-gate outcomes with rejection destinations; confidence is recorded and never read by an edge. ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md), [vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md))
- **The fuzzy/deterministic authoring GUI has a decided build posture (FW-2).** Workflow document schema + executor + `/dashboard/api/workflows/*` in `epyc-orchestrator`; authoring page, registry row, `health_path` probe and freshness envelope on the hub `:8100`; nothing in the shell — HS-4 §2 plus the dashboard plane rule answer it. GUI-authored workflows on `/v1` wait for the P0.4 freeze. ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md))

#### Open questions

- Does TD-7's replay clear the incumbent comparator, or does the typed-decision arm only buy speed?
- NIB2-80: is immediate escalation on `EARLY_ABORT` deliberate (then it needs the missing bound) or an oversight (then it needs the sibling gate call)?

#### Source References (2026-09-17 wrap-up sweep)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1…TD-7, the shadow, the measured studies.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the four implementation rounds.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md) — FW-1 sketch, node/edge vocabulary, lint rules, NIB2-80.
- [unified-trace-memory-service.md](../handoffs/active/memory-program.md#track-unified-trace-memory-service) — UTM-P1a/P1a.2 pairing-key producers.
- [vidya-belief-substrate-program.md](../handoffs/active/vidya-belief-substrate-program.md) — VB-TDP-1 and VB-FW-1 write-side rules.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — the OpenCode pick and Phase-0 gates.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-80, NIB2-78/79.
- [2026-09-17-backlog-churn.md](../progress/2026-09/2026-09-17-backlog-churn.md) — the five closures and the FW-1 L2 amendment.

### Compiled Update — 2026-09-17 (doc audit + restructure): the HS-4 record now reads as decided, one P0.3 finding is reversed, the two agent-loop stubs are hardened, and the typed-decision plane has its first local numbers

**Confidence: verified** for source-level facts at the cited commits and for the MI210 measurements (receipts projected into the belief kernel); **inferred** for the design reasoning. Session records: [`progress/2026-09/2026-09-17-harness-doc-audit.md`](../progress/2026-09/2026-09-17-harness-doc-audit.md), [`progress/2026-09/2026-09-17-intake-jev-sageattn.md`](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) (implementation round, bottom).

The operator asked "is there anything that could be refined?" over the HS-4 document set and the two new agent-loop handoffs. Four read-only agents found that the decision had been *recorded* but not *propagated*: every summary surface around the ✅ line still argued as if the selection were open. Two findings from the 2026-09-16 pass are corrected below, and the typed-decision plane moved from filed to measured in one session.

#### Key findings

- **A decision is not recorded until its summary surfaces agree with it.** After the 2026-09-16 ✅, the candidates table still said "selection is OPEN" with OpenCode "TBD (no eval yet)", the Status line said Phase 0 "not started" although P0.1/P0.2/P0.3/P0.5 had landed, and the dependency graph still terminated at "HS-4 selection decision". Fixed: a post-decision candidates table (SELECTED / FALLBACK / Not selected, each with its pointer), a Status line carrying the per-step Phase-0 state, and a graph rooted at the decision. Also fixed: `HS-5` and `HS-6` each named two tasks; the later-born ones are now `HS-5c` (fold omp into the packet) and `HS-15` (rewrite the cooperation contract against the CAPABILITY, not a field name); IDs are stable and never reused ([harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration)).
- **Attribution precision: the operator chose the posture; the design pass settled the shell; the operator confirmed it a day later.** The 2026-09-16 record attributed the OpenCode pick to the operator, who had in fact chosen "thin shell, features in the orchestrator" and named "OpenCode or oh-my-pi". On 2026-09-17 the operator confirmed OpenCode ("flexible enough to mold into what we want"); the gap is closed in root `927d44cb`. pi remains the fallback, invoked only if OpenCode fails P0.4.
- **CORRECTION to the 2026-09-17 HS-4 section below (finding 5) — FastMCP does not silently drop an undeclared `session_id`; at our pin it REFUSES the call.** The orchestrator pins `fastmcp>=3,<4`; FastMCP 3.x rejects a call carrying an undeclared argument (`tests/unit/test_mcp_undeclared_args_refused.py`). The 2026-09-16 shard reasoned from `mcp` 1.27.0's `ArgModelBase` without `extra="forbid"` — a different package version than the one the server runs. The requirement is unchanged and now met: every `@mcp.tool()` in `src/mcp_server.py` declares `session_id: str = ""` and forwards it (orch `54b6439d`). The lesson is the build-artifact rule applied to a dependency: verify the behaviour against the *pinned* tree, not the version you happen to have read ([sub-hs4-p03 correction](../progress/2026-09/2026-09-16-sub-hs4-p03.md)).
- **Pin drift and two ghosts.** Both HS-4 design docs quoted OpenCode `4bffbb655`; the audited pin is `350c726a` (v1.18.31, 700 commits later) — outcome banners and superseded-pin notes were added rather than rewriting the matrix. Two defects fixed on 2026-09-16 were still described as live: the `/v1` `recall()` failure (orch `83c7ed2f`) and the inert `mempalace:` block (root `91d56181`). Corrections were **appended** to the three dated shards, never rewritten ([sub-hermes-memory](../progress/2026-09/2026-09-16-sub-hermes-memory.md), [sub-hs4-p0](../progress/2026-09/2026-09-16-sub-hs4-p0.md) — whose two pre-rebase hashes exist on no ref; the work is `ed554da2`/`b44ab3a8`).
- **Phase-0 state of record (2026-09-17).** P0.1 client-executed tool mode and P0.2 typed `x_session_id`/`x_user_id`/`x_memory`/`x_tool_mode` (422 on bad values, `request_keys` echo, `v1_client_session_guard` tripwire) are on orchestrator main (`ed554da2`, `b44ab3a8`) but **not deployed until the API reloads**; P0.3 is done at the pin with the plugin/template/lint under `harness/opencode-plugin/` (45/45 wire-contract tests after the P0.3b `User-Agent` stamp, root `71569c2c`); P0-MCP-a/b landed (`54b6439d`, root `.mcp.json` on the venv — a container-only path); the P0.4 runner `scripts/harness/hs4_p04_acceptance.py` (root `76917360`, 25 offline tests) carries the SC86 belief-kernel hook as P0.5; OpenCode 1.18.31 is installed but the devcontainer Dockerfile does not install it, so a rebuild drops the pin (follow-up filed). **Boxes are ticked only at the P0.4 live gate — code landed but not reloaded is text evidence, not a tick.** Residuals recorded, not fixed: `x_max_escalation` is described as capping escalation while `/v1` only records it (P4-pre); unknown `x_*` keys outside the typed set are still silently ignored (`extra="ignore"`); `/v1` B2 compression still fails open to the unfolded history.
- **The Phase-0 split is approved and deliberately gated.** Moving Phase 0 into its own `opencode-shell-integration.md` with a `UFH-NN` row waits for the P0.4 live run to land, because that run is owned by another session and work must not be moved under a new handoff mid-flight (`HS-4 P0-split`).
- **The fuzzy-workflow handoff named the deterministic/fuzzy boundary without defining it; it now has a contract.** FW-1 opens with the pseudocode loop block `docs/guides/agent-workflows/agent-loop-design.md` requires (every actor and what it reads; every gate and its rejection grounds; where every rejection GOES; the one step that costs real resources; one independent budget per gate), and a **dangling rejection edge is a lint error for the GUI, not a warning**. The fuzzy-node contract: typed output (`choice`/`score`/`null`) plus a probability; **a fuzzy node may not branch on model confidence until TD-2 lands**; schema-invalid output after the declared retry budget routes to a *declared* node (abstain / escalate / deterministic fallback), never off the canvas; every model call goes through `LLMPrimitives`. FW-2's placement question is **closed, not an operator choice**: HS-4 §2 admits shell plugins only for configuration, and the dashboard plane rule puts the page on the hub `:8100` with a registry row, probe and freshness envelope while the data contract (workflow schema, executor, `/dashboard/api/workflows/*`) lives in the orchestrator — nothing in the shell. FW-4 files the write-side belief-kernel row prospectively; the FW-1 harness refuses to run without the hook ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md)).
- **The improvement loop's mutation object is now bounded.** Mutable arm: the feature prompts and parameters the eval suite measures (summarisation/review/delegation prompts, compaction thresholds, memory-recall knobs). Policy documents — `AGENTS.md`, `SKILL.md` folders, `HARNESS_RUN_POLICY.md` — are proposal-only and human-applied, exactly as P5's skill export is a reviewed commit (HS-7 re-targetability, HS-5b freeze-before-tuning). The HIL-4 decision-package draft is the A/B/C table with **B (sibling loop importing AutoPilot's journal/gate/guards/fingerprints) preferred**; C re-lives the fail-open, stale-frontier, leakage and comparability bugs already fixed. Pure shell surface is out of scope for any loop ([harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop)).
- **Standing material promoted out of the handoff.** HS-7 re-targetability and HS-10 evaluation-side randomization are now [`harness-doctrine.md`](../docs/reference/harness-candidates/harness-doctrine.md); the two Harness Cards are [`harness-card.md`](../docs/reference/harness-candidates/harness-card.md) (`HARNESS_RUN_POLICY.md` requires a run report to name the applicable card; the two cards answer *what can be changed without code* and *what configuration produced a score*; a model or freeze change refreshes the conformant card before a result is called re-targetable); the HS-1g call-verb matrix joined its instrument in [`client-surface-audit.md`](../docs/reference/harness-candidates/client-surface-audit.md). The restructure pattern itself is compiled in [Knowledge Management](knowledge-management.md).
- **The typed-decision plane went from filed to measured in one session — and this supersedes "none measured on this host" in the research-intake section below.** TD-1/TD-2/TD-3/TD-4 are implemented in `epyc-orchestrator` (`src/typed_decisions/`: types, Draft 2020-12 schema, JSON runner with typed failures and corrective retry, adapter-verified confidence formulas, native candidate-scoring path, bench harness, closed-set tool-arg mapping; flag `typed_decisions` default off, wired to no route; 87 unit tests). Live on the MI210 against the frozen-v9 HIP server, 24-question decision set: **contamination flip rate 6.25%** (Qwen3.8-27B-Q8_0, 3/48 pairs) vs **37.5%** (LFM2.5-2.6B, 18/48); **calibration 91.7% acc / ECE 0.0625 / Brier 0.078** (27B) vs 50.0% / 0.267 / 0.313 (LFM) — one 27B miss at ~0.90 confidence, so the tail is not empty; **fan-out 1.54x** (3 batched vs 12 singleton calls, 100% agreement, LFM) — the saving is per-call overhead at this state size. **The TD-1a native arm failed closed**: 23/24 `native_unknown_candidate` because candidate strings were presumed single-token without tokenizer access (emitted `'fal'`/`'set'`); the JSON arm ran 24/24 in 36.7 s. No speedup number may be claimed until TD-1b (tokenizer-aware candidates via `/tokenize`, explicit JSON fallback for multi-token candidates). The TD-2 gate is SATISFIED for a *first shadow* (TD-5): choose one live surface (routing classifier or judge) with its owning handoff; no enforcement without operator approval. Write side first (VB-TDP-1): `scripts/vidya/adapters/typed_decisions_measurement.py` projected 5 receipts → 11 claims / 33 frames, and the bench report was refused as a non-measurement. Caveats: a small window between autokernel CPU runs, one 24-question set, a first measurement rather than a protocol run — the vendor multipliers stay banned, and intake-1486's 24.7% order sensitivity is now bracketed locally at 6.25% (27B) / 37.5% (2.6B), i.e. model-size-dependent ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane)).

#### Open questions

- Which live surface takes the TD-5 shadow arm, and does the 27B's 6.25%/ECE 0.0625 hold on that surface's real question distribution rather than the 24-question fixture?
- TD-1b: does tokenizer-aware native matching reproduce the JSON arm's argmax (≥20/24) with a measured speedup on the same server?
- P0.4 live acceptance (inference, after an API reload at or past orch `54b6439d`) is still owed and is the only gate that flips the Phase-0 boxes and freezes the pin.

#### Source References (2026-09-17 doc audit + restructure)

- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — post-decision record, Phase-0 state, HS-5c/HS-15 renames, P0-split, P4-pre, the history/promotion table.
- [2026-09-17-harness-doc-audit.md](../progress/2026-09/2026-09-17-harness-doc-audit.md) — the four audit findings, what was applied, the operator decisions and the restructure.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the typed-decision implementation round and MI210 measurements.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1..TD-5 state, TD-1b, the TD-2 gate verdict.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md) — fuzzy-node contract, FW-2 placement, FW-4.
- [harness-improvement-loop.md](../handoffs/active/harness-program.md#track-harness-improvement-loop) — bounded mutation object, HIL-4 draft.
- [harness-doctrine.md](../docs/reference/harness-candidates/harness-doctrine.md), [harness-card.md](../docs/reference/harness-candidates/harness-card.md), [client-surface-audit.md](../docs/reference/harness-candidates/client-surface-audit.md) — the promoted standing material.
- [hs4-harness-decision-package-20260916.md](../docs/design/hs4-harness-decision-package-20260916.md), [hs4-shell-and-orchestrator-features-20260916.md](../docs/design/hs4-shell-and-orchestrator-features-20260916.md) — outcome banners and superseded-pin notes.
- [2026-09-16-sub-hs4-p03.md](../progress/2026-09/2026-09-16-sub-hs4-p03.md), [2026-09-16-sub-hs4-p0.md](../progress/2026-09/2026-09-16-sub-hs4-p0.md), [2026-09-16-sub-hermes-memory.md](../progress/2026-09/2026-09-16-sub-hermes-memory.md) — the appended 2026-09-17 corrections.

### Compiled Update — 2026-09-17 (research-intake delta: one-pass typed decisions, deterministic/fuzzy authoring, and compiled specialists as loop steps)

**Confidence: external for every number below (dive-verified against pinned primary sources; none measured on this host); verified for the filings and the operator rulings.** Session record: [`progress/2026-09/2026-09-17-intake-jev-sageattn.md`](../progress/2026-09/2026-09-17-intake-jev-sageattn.md).

The 2026-09-17 intake batch re-opens three loop-robustness lines at once, all operator-steered: a one-pass typed-decision plane for the orchestrator's schema/tool calls, a GUI that separates deterministic flow from fuzzy steps, and PAW compile-once specialists as the fuzzy nodes themselves.

#### Key findings

- **The typed-decision plane is filed as the orchestrator's one-pass decision primitive (RTG-56).** Declared typed questions (`choice` / `score` / `noul`) in; per-question values, probabilities and a caller-computed confidence statistic out; no autoregressive JSON generation. Operator steering: "extremely relevant for the orchestrator where json schemas are passed and tool use is important … guarantees exact tool use and also a pretty large overall speed boost … may also be relevant for fast routing and episodic memory writing." TD-1 implements the call path over frozen v9; TD-2 measures cross-question contamination and confidence calibration; **TD-5's shadow integration is BLOCKED until TD-2 lands.** ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **Calibration, not speed, is the gap.** Candidate-softmax confidence is uncalibrated — 65% of a 7B's wrong fields scored >0.90 (intake-1474) — and guarantees are not quality: an independent rerank reproduction ties Cohere Pro (nDCG 0.692 vs 0.691, CI crosses 0) with **24.7% order sensitivity** (intake-1486). The measured local speedup is **3.4–7.9x** over same-model JSON, not the 40–200x the vendor material implies (intake-1474/1487). No gate may consume the confidence until TD-2 produces our own ECE/reliability numbers.
- **The authoring GUI (UFH-09) separates deterministic code nodes from fuzzy nodes whose runtime is RTG-56 or a compiled program.** Operator: "a GUI for designing high level processes that clearly separate deterministic flow from fuzzy LLM work in a meaningful way." FW-2 is an operator decision against HS-4's thin-shell verdict: orchestrator page vs harness plugin vs deferred. ([fuzzy-workflow-authoring-gui](../handoffs/completed/fuzzy-workflow-authoring-gui.md))
- **PAW compiled specialists are the fuzzy-node implementation candidate (INF-76).** Compile recurring fuzzy subtasks (tool-output classification, log filtering, JSON repair, routing predicates) into tiny local specialists; the intake-811 re-open trigger is MET on artifact availability (weights 2026-06-07, FuzzyBench data 2026-02-17, both predating the 2026-07-11 blocker) and NOT met on capability (no official self-hosted compile; an unofficial MIT server works for the default Qwen3 compiler, intake-1481#record). Independent eval reports 94–97% on **one adversarial task, n=100, author labels** (intake-1482). License scope resolved by operator ruling: **internal research use only** (OP-43 closed). ([paw-compiled-specialists](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists))
- **The closed-set tool-argument arm is the tool-use expression of the same primitive.** Literal→Choice, list[Literal]→multi-choice, bool→Noul, with per-argument confidence, scored on exact-match argument correctness against the free-form path (TU-TD-1 / TD-4). ([tool-use-eval-contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract))
- **Verification discipline rides with the mechanism.** The independent audit of the reference implementation (intake-1490) found its shipped shuffled-context control defective; the informed-vs-blind lift was ~25 points only after correction. The same discipline is filed for new judge instruments as CJ-14 (hashed manifests, blind probe as the lower bound, pre-registered per-item distributions).

#### Open questions

- Does question-order contamination reproduce at our batch sizes (intake-1486 measured 24.7%), and which confidence statistic survives local calibration?
- Does the frozen v9 server's json_schema→GBNF converter accept the nested probability-map schemas the adapter generates?
- FW-1: does the GUI edit a declarative document the orchestrator executes, or generate code?

#### Source References (2026-09-17 research-intake delta)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-1…TD-5, the operator steering, and the calibration blocker.
- [fuzzy-workflow-authoring-gui.md](../handoffs/completed/fuzzy-workflow-authoring-gui.md) — FW-1…FW-3 and the HS-4 build-posture decision.
- [paw-compiled-specialists.md](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists) — the re-open trigger status, OP-43 scope ruling, and PAW-2…PAW-5.
- [tool-use-eval-contract.md](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) — TU-TD-1 closed-set tool-argument arm.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the session's verified findings of record.

### Compiled Update — 2026-09-17 (evening): the HS-4 P0.4 preflight is green, and a container rebuild would undo it

**Confidence: verified**: operator-applied changes recorded in the handoff and `opencode --version`.

#### Key findings

- **P0-MCP-a is done.** The operator applied the root `.mcp.json` edit (root `ed1dfd57`). It takes effect
  for Claude Code sessions started after the edit. This supersedes the afternoon line "prepared but not
  applied". [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- **The audited OpenCode pin is installed.** The operator ran
  `sudo npm install -g --prefix /usr/local/share/npm-global opencode-ai@1.18.31`, and `opencode --version`
  prints 1.18.31 (root `de71a69a`).
- **The install is not durable yet.** The devcontainer Dockerfile does not install OpenCode, so a rebuild
  drops it. A follow-up is filed to pin `opencode-ai@1.18.31` there, coordinated with the owner of the
  Dockerfile's uncommitted edits.
- **The P0.4 live acceptance is ready, but gated.** It waits for the operator's GPU/inference signal and an
  API reload first. [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md)

#### Source References (2026-09-17 evening)

- [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration): P0-MCP-a, P0.4 preflight and its follow-up.
- [main-handoff-sweep](../progress/2026-09/2026-09-17-main-handoff-sweep.md): landing table and state at close.
- [sub-hs4-mcp](../progress/2026-09/2026-09-17-sub-hs4-mcp.md): the preflight that found 1.18.18.

### Compiled Update — 2026-09-17 (afternoon): a prefix-scoped plugin stamps every tool, and the shell's acceptance test is ready but not run

**Confidence: verified**: code, tests and OpenCode source reads at the audited pin. No inference ran.

#### Key findings

- **A plugin hook keyed on a server prefix stamps every tool on that server.** OpenCode names MCP tools
  `<server>_<tool>`, and the plugin's `orchestrator_` prefix therefore matches every tool the `orchestrator`
  server exposes. Declaring `session_id` on the two chat tools alone would have left `lookup_model`,
  `list_roles` and the rest refusing every stamped call under fastmcp 3. So every tool in `src/mcp_server.py`
  now declares `session_id: str = ""`, and only the chat tools forward it (orchestrator `54b6439d`, 10 tests,
  4 of which fail on the previous server). It goes live at the next API reload and MCP server restart.
  [sub-hs4-mcp](../progress/2026-09/2026-09-17-sub-hs4-mcp.md)
- **Launchers must name the venv.** The script-registry launcher used a bare `python3`, and it now uses the
  venv (P0-MCP-a). The root `.mcp.json` still names `/home/daniele/miniforge3/bin/python3`, which does not
  exist in the container. That edit is harness configuration, so it is prepared but not applied.
  [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- **P0.4's acceptance verdict is offline, and its token count has to undo two OpenCode conventions.**
  `scripts/harness/hs4_p04_acceptance.py` works in four stages (25 tests):
  - `plan` gates the run.
  - `prepare` builds a scratch repo with a broken fixture.
  - `run.sh` is the only step that sends inference.
  - `verify` checks the read→edit→bash order, per-session tap keys, no compaction or subtask parts, and no
    foreign-session calls.

  Tokens are summed over step-finish parts as `input + cache.read + cache.write`, because OpenCode's
  `tokens.input` excludes cache tokens and a message's `tokens` holds only its last step. `verify` is also the
  SC86 belief-kernel write hook.

  A fixture used `python3 -B` because a same-length, same-second edit reused a stale `.pyc`. Preflight found
  the installed OpenCode at **1.18.18** against the audited pin **1.18.31**, and a follow-up is filed.
  [sub-hs4-mcp](../progress/2026-09/2026-09-17-sub-hs4-mcp.md)

#### Source References (2026-09-17 afternoon)

- [sub-hs4-mcp](../progress/2026-09/2026-09-17-sub-hs4-mcp.md)
- [harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- [vidya-belief-substrate-program](../handoffs/active/vidya-belief-substrate-program.md): SC86 tick condition.

### Compiled Update — 2026-09-17 (later): the HS-4 seam closes on main, and two swarm-research mechanisms get rows

**Confidence: verified** for the code on orchestrator/root main at the named commits and for the tests quoted (read from the handoff). **external** for the CORAL/SwarmResearch and harness-null-pool items: dive-verified intake entries that motivate filed rows and gate no local decision. The live OpenCode read→edit→bash loop is still unrun.

The previous pass decided HS-4's shape (thin OpenCode shell, features inside the orchestrator) and found the seam blocker — `/v1` never emitted `tool_calls`. The code that closes P0.1/P0.2 is now on `main`, the P0.3b User-Agent marker landed, and a live `/v1` defect that would have made memory recall silently useless was found and fixed on the way.

#### Key findings

- **P0.1/P0.2 are on orchestrator main (`ed554da2`, review fixes `b44ab3a8`) and not yet deployed.** `x_tool_mode="client"` forwards tools, `tool_choice` and structured tool history to llama-server `/v1/chat/completions` and returns `tool_calls` with `finish_reason:"tool_calls"` in both stream and non-stream modes; the REPL bridge stays the default and is golden-pinned. The typed headers `x_session_id`/`x_user_id`/`x_memory`/`x_tool_mode` are validated (422) and echoed in `x_orchestrator_metadata.request_keys` and the inference-tap metadata, with `x_memory` recorded only until P2. Flag `v1_client_session_guard` (default on) returns 422 for OpenCode-UA or client-mode requests without `x_session_id`. Client-mode routing reuses the same role resolution and `_real_call` admission/locks/fallback/tap, and escalation is unchanged (P4). Remaining for P0.1: the live OpenCode read→edit→bash loop (P0.4). ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **P0.3b: the session-stamping marker is in the template and lint-enforced (`71569c2c`).** The OpenCode config template sets `provider.options.headers["User-Agent"] = "opencode/1.18.31 epyc-orchestrator"` and the lint requires it (45/45 wire-contract tests). The v2 session runner path remains uncovered. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **`/v1` `recall()` was silently dead (`83c7ed2f`).** `/v1` REPLs now get the shared retriever and `hybrid_router`; the legacy fallback uses the real `retrieve_by_similarity` instead of a no-op; failures log at ERROR and return `status:"unavailable"`, and `STUCK()` skips unavailable payloads. Live after the next API reload. A separate inert config block was removed: `scripts/hermes/hermes-config.yaml` had a `mempalace:` block Hermes never reads (MCP servers come only from `mcp_servers:`), commented out on root `91d56181`. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **Two MCP-server gaps are filed.** HS-4 P0-MCP-a: root `.mcp.json` launches the orchestrator MCP server with a miniforge `python3` whose fastmcp version is unverified, while the project venv (fastmcp 3.3.1) refuses undeclared arguments — pinned by `tests/unit/test_mcp_undeclared_args_refused.py` — so `orchestrator.command` should point at the venv interpreter. HS-4 P0-MCP-b: `orchestrator_*` and `memory_*` declare `session_id: str = ""` but never carry it, a silent drop now visible because `ChatRequest.session_id` exists. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))
- **Two swarm-research mechanisms are filed under AC-CORAL and AC-branch-per-agent.** AC-CORAL pins CORAL v0.7.20 (`bbae4f72`) and spikes its shared-state design (`.coral/public` attempts/notes/skills plus heartbeat reflect-1/consolidate-10/pivot-5) against orchestrator `/v1`, with opencode/codex as runtimes and an equal-spend control per the fan-out A/B constraints. AC-branch-per-agent drafts the SwarmResearch-pattern search harness: branch+worktree per search agent, fresh-context explorers, lineage `findings.md`, a shepherd holding global context, and width/depth adaptation with explicit spawn telemetry. ([agent-collab-rnd-harness](../handoffs/active/autokernel-loop.md#track-agent-collab-rnd-harness))
- **The harness-null-pool evidence packet (HS-E1) is filed for HS-4.** It collects intake-1444 (30 budget-matched harnesses, 3.1M rollouts, no universally superior harness; checkpoint-pruned portfolio 85.75% vs 82.49%), intake-1457 (an independent 12-task convergence; fluid bandit 0.780 vs 0.718), the EvoTrace knob-exposure confound (intake-1451) and the SwarmResearch 13/15 unverifiable count (intake-1450) as evidence rows only. ([harness-selection-and-integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration))

#### Open questions

- Does the live OpenCode read→edit→bash loop (P0.4) actually close with the client-mode tool path, or does the v2 session runner's missing plugin hook bite first?
- Does HS-4's decision doc carry the HS-E1 packet, or does it remain a handoff-only annex?
- AC-CORAL's equal-spend control is a constraint, not a design: what is the measured baseline it must match?

#### Source References (2026-09-17 later pass)

- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration): P0.1/P0.2 (`ed554da2`, `b44ab3a8`), P0.3b (`71569c2c`), the `/v1` recall fix (`83c7ed2f`), the mempalace removal (`91d56181`), P0-MCP-a/b, and the HS-E1 packet.
- [agent-collab-rnd-harness.md](../handoffs/active/autokernel-loop.md#track-agent-collab-rnd-harness): AC-CORAL and AC-branch-per-agent.
- [2026-09-16-research-intake-dreamrsi.md](../progress/2026-09/2026-09-16-research-intake-dreamrsi.md): the intake batch behind the HS-E1 rows.
- [2026-09-16-sub-hs4-p0.md](../progress/2026-09/2026-09-16-sub-hs4-p0.md): the P0 lane record the filed items reference.

### Compiled Update — 2026-09-17: HS-4 decided — a thin OpenCode shell, Hermes features rebuilt inside the orchestrator, and the seam blocker no audit had looked for

**Confidence: verified** for source-level facts at pinned SHAs (OpenCode `350c726aa`/`4bffbb655`, oh-my-pi
`37eee719`, pi `ceea48f5`, Hermes `532a49f1`, dsh `0d1f5000`, orchestrator `83c7ed2f`/`92bbeb06`, kernel
`0db32c06e`) and for the offline plugin tests. **inferred** for the design choices and phase ordering. External
harness rankings stay OBSERVATION-grade and were explicitly kept out of the selection.

**The decision.** On 2026-09-16 the operator closed HS-4. The shell is a **thin off-the-shelf harness: OpenCode,
with pi as fallback**. The Hermes features we want (user-profile memory, notes, `session_search`, delegation,
background review, compaction) are built **inside the orchestrator**, as implicit `/v1` behaviour plus MCP tools.
The rule is one memory system, one router, and no shell patches to carry. The shell carries one first-party
plugin that stamps session identity onto each request. It is written against OpenCode's documented hook API,
so it counts as an integration, not a fork. Hermes was not selected, and its handoff moved to `completed/`.
**This supersedes two older passages on this page:** the 2026-07-16 bullet saying OpenCode and ACP speakers
"remain open candidates", and the Hermes/OpenGauss coordinating-handoff paragraph ("design + intake; no
production deployment yet"). Hermes is now a closed, reference-only evaluation.

**How the package was argued.** The zero-inference decision package scored five options (A OpenCode, B pi,
C oh-my-pi, D Hermes, E dsh) plus F, defer. The primary axis was whether every *default* request path honours
a config-declarable top-level body key. Trainability and external benchmark numbers were excluded as selection
evidence. It recommended A: OpenCode was the only candidate combining lever coverage on all default paths,
native MCP, a real (if porous) permission layer, headless JSON output, and config switches for each of its own
layer-(B) behaviours. The A-vs-B tie-break was whether the frontend must consume orchestrator tools over MCP
natively. The follow-through design then rejected oh-my-pi, for three reasons: its `retry.fallbackChains` is a
second model router, switchable off only by one boolean (`retry.modelFallback:false`) that must be re-audited on
every bump; its approval default is `yolo`; and about 73% of its recent commits come from one maintainer and his
bot. *A router that does not exist beats one that is disabled.* Building the features server-side won on every
criterion. Routing compliance holds by construction because side calls go through `LLMPrimitives`. M-12 and the
belief kernel can see the state. A shell swap loses nothing (HS-7).

**The HS-1g call-verb check became a standing instrument, and it changed the Hermes verdict.** A lever in a config
descriptor can be honoured on one call path and silently ignored on another. The class has now been seen in
oh-my-pi, pi-ai, Hermes and llama.cpp's own README. The check was run on all five candidates. Findings:

- OpenCode, oh-my-pi and pi honour the lever on every default path.
- dsh exposes no lever on its pi-ai route.
- Hermes honours it on the **main loop only**. Compaction, the iteration-limit summary, `flush_memories`,
  `delegate_task` children, background review and the `session_search` summary all bypass it.

**This corrects the 2026-07-17 HS-1b "SUFFICIENT, patch cost ≈ 0" verdict**, which holds only with compression
off and `delegate_task` gated. The memory audit grew Hermes's patch surface from four paths to six, and that was
a material input against Hermes. The instrument now lives in a standalone Client Surface Audit. It adds a fifth
step: a competing-router grep. It also states the design rules: client UX stays in the client, and a typed `x_*`
field always beats memory prose.

**A seam blocker no earlier audit caught.** HS-1 and HS-1g audited only the *request* direction. At `83c7ed2f`,
`/v1/chat/completions` **never returns `tool_calls`**. Client tools are rewritten into prompt text for the
internal REPL's `CALL()`, which resolves names against the orchestrator's own registry. Against today's
`:8000`, every agentic shell degrades to a chat window with no working tools. The fix is P0.1, an opt-in
client-executed tool mode (`x_tool_mode="client"`) that forwards `tools` and tool history to the backend
chat-completions path and returns `finish_reason:"tool_calls"`. The REPL bridge stays the default, so the eval
tower does not change.

**P0.3: OpenCode re-audited at its tip, and the plugin shipped.** OpenCode was re-audited at `350c726aa`
(v1.18.31, MIT, 700 commits past the HS-1g pin). The check covered 15 request paths. All default paths honour
`chat.params`. The top-level, unrenamed wire shape was proven offline against the pinned
`@ai-sdk/openai-compatible@2.0.41` using a capturing fake fetch. A no-fallback grep found no runtime router. Five
findings changed the P0 plan:

1. A user-typed `@agent` subtask bypasses `permission.task:"deny"`. The template therefore also needs
   `subagent_depth:0` and disabled `general`/`explore` agents, and the lint enforces all three.
2. HS-1g missed the **v2 session runner** (`/api/session/:id/prompt`). It has no plugin hook, so it is a silent
   no-op. No in-tree client uses it, and it is now a per-bump watch item.
3. A plugin that fails to load is only logged upstream, and `OPENCODE_PURE` skips all plugins. The plugin fails
   closed at hook time. The residual (an *absent* plugin) needs an orchestrator-side 422 tripwire for
   OpenCode-marked requests that lack `x_session_id`. P0.3b added a `User-Agent` marker so the guard can also
   fire on SDK calls outside `prepare`.
4. `:8000` currently accepts unknown `x_*` keys and ignores them (pydantic `extra="ignore"`), so P0.4 must
   follow P0.2.
5. FastMCP silently drops an undeclared `session_id`, so every session-aware MCP tool must declare one. *(Corrected 2026-09-17: at the pinned `fastmcp>=3,<4` an undeclared argument is REFUSED, not dropped — see the 2026-09-17 doc-audit section above; the declare-`session_id` requirement stands and is met at orch `54b6439d`.)*

The title call is now keyed, which retires an HS-1g caveat, and it stays disabled anyway. The plugin, config
template, env file, lint and tests are merged under `harness/opencode-plugin/`. The recorded runs are 40/40
with the SDK contract enabled, and 45/45 after P0.3b.

**Where each feature lives, and what the audit found already exists.**

- **User-profile injection is dead code.** `PromptBuilder.get_system_prompt()` has no serving caller.
- **`derive_preferences()` has no caller** outside its tests.
- **B2 compression is wired on `/v1` but off.** It is also stateless per request, which defeats the prefix
  cache, and it fails open. So server-side folding with a session fold cache is P1: once shell compaction is
  off, long sessions fail without it.
- **Phase order:** P2 is profile + notes, P3 is `session_search` through a `/v1` transcript write side (ranked
  snippets, no per-search LLM summary), P4 is an `orchestrator_delegate` MCP tool plus `/v1` routing parity,
  and P5 is proposal-only background review.
- **Deliberately not rebuilt:** Honcho, session re-keying, per-search summaries, autonomous skill creation
  (it breaks HS-7 and the HS-5b freeze-before-tuning order) and the iteration-limit summary. The multi-platform
  gateway was flagged for operator interest rather than dismissed.
- **Memory:** why Hermes memory and the episodic store are complementary in data but compete in mechanism is
  covered in [Memory-Augmented](memory-augmented.md).

**Structured output and the Harness Card.**

- **HS-13** records the structured-output seam as two layers. The frozen kernel does grammar-constrained JSON
  through `json_schema_to_grammar`. `:8000` refuses `response_format` with a 422, by decision. The native
  `/chat` REPL path is parse-and-retry, and its flag is off by default. The kernel `README.md:1239` example puts
  the schema at the wrong nesting and silently yields unconstrained JSON.
- **HS-6c** published a conformant ETCSOVG Harness Card for the eval tower (`epyc-orchestrator@92bbeb06`). It
  names 13 undisclosed or unfixed fields, including no REPL/scorer isolation, no eval-wide network-off switch and
  auto-approve. So any cross-harness comparison on the tower is locked-harness only, and whichever shell is
  chosen runs in an operator-provisioned jail.
- **HS-6b** corrected one card row: harness compaction "can defer" only where the compaction path honours the
  lever or compaction is off.

**Improvement loop: a stub, deferred.** Moving the features server-side makes them files that improvement
machinery can mutate and measure. The preferred shape is a sibling loop that reuses AutoPilot's journal, gate,
guards and fingerprints (option B). A fully separate loop is not recommended, because it would re-live the
fail-open, stale-frontier, leakage and comparability bugs already fixed.

#### Key findings

- Operator decision: OpenCode shell (pi fallback), Hermes-style features inside the orchestrator, one memory
  system and one router, P0–P5 plan ([harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration),
  [hs4-shell-and-features](../docs/design/hs4-shell-and-orchestrator-features-20260916.md)).
- The package recommends A OpenCode, with pi as the minimal-import alternative and a native-MCP tie-break. The
  live requests are acceptance checks for the chosen harness, not discriminators between candidates
  ([hs4-decision-package](../docs/design/hs4-harness-decision-package-20260916.md),
  [progress sub-hs4](../progress/2026-09/2026-09-16-sub-hs4.md)).
- `/v1` never emits `tool_calls` (`openai_compat.py:228,322-331` @ `83c7ed2f`), so client-executed tool mode is
  P0.1 for every shell ([hs4-shell-and-features](../docs/design/hs4-shell-and-orchestrator-features-20260916.md)).
- HS-1g call-verb matrix: Hermes main loop only (six bypass paths once the memory audit is counted), which
  corrects HS-1b's "≈0 patch"; the dsh pi-ai pin bump is already upstream, which corrects HS-1e
  ([harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration),
  [hermes-evaluation](../docs/reference/harness-candidates/hermes-evaluation-20260916.md),
  [progress sub-harness](../progress/2026-09/2026-09-16-sub-harness.md)).
- OpenCode at `350c726aa`: 15 paths audited, with two silent no-ops (E11 `agent create`, E12 v2 runner) that are
  unused by our clients; `@agent` bypasses the `task` deny; unknown `x_*` keys are silently ignored at `:8000`;
  FastMCP drops an undeclared `session_id` *(corrected 2026-09-17: refuses at the pinned FastMCP 3)*
  ([opencode-p03-audit](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md),
  [progress sub-hs4-p03](../progress/2026-09/2026-09-16-sub-hs4-p03.md)).
- The reusable audit instrument now has Steps 1–4 plus a competing-router grep; client UX stays in the client,
  and typed `x_*` beats prose ([client-surface-audit](../docs/reference/harness-candidates/client-surface-audit.md)).
- Hermes closure: 11 open boxes dispositioned (2 ticked on item-G evidence, 4 superseded, 5 moved to the HS-4
  P0.4 carry box); the local-only commit `532a49f1` preserved as a patch; config lesson: a key no code reads
  (`mempalace:`) fails silently, so grep the pinned tree before calling a feature wired
  ([hermes-outer-shell](../handoffs/completed/hermes-outer-shell.md),
  [progress sub-close-ufh02](../progress/2026-09/2026-09-16-sub-close-ufh02.md),
  [hermes-evaluation](../docs/reference/harness-candidates/hermes-evaluation-20260916.md)).
- HS-13 two-layer structured-output record and the kernel-README silent no-op; HS-6c conformant card with 13
  named gaps; HS-6b one-row correction
  ([harness-selection](../handoffs/active/harness-program.md#track-harness-selection-and-integration)).
- Harness-improvement loop: option B (sibling loop on the shared AutoPilot substrate) is preferred; HIL-1..5
  are not started ([harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop)).

#### Open questions

- P0.1, P0.2, P0.4 and P0.5 are not landed. P0.4 (live top-level arrival, a republished Harness Card, and the
  pin freeze) needs inference and must follow P0.2. SC86 belief-kernel write-side wiring must precede any
  measured shell run.
- E12, the OpenCode v2 session runner, has no hook and is not shown to receive the `User-Agent` marker. It stays
  a per-bump watch item, alongside the native-runtime provider gate.
- HS-1f.1 (one live pi request) is still unrun. It becomes an adoption gate only if the fallback is ever taken.
- The HS-14 local bake-off happens after the freeze and needs a region claim.

#### Sources

- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-4 decision and P0–P5 boxes, the HS-1g matrix, HS-13, HS-6b/6c, HS-5/HS-1e/HS-14 packet folds.
- [hs4-harness-decision-package-20260916.md](../docs/design/hs4-harness-decision-package-20260916.md) — options, evidence matrix, sandboxing, recommendation and tie-break.
- [hs4-shell-and-orchestrator-features-20260916.md](../docs/design/hs4-shell-and-orchestrator-features-20260916.md) — shell choice, the `tool_calls` blocker, feature map, phased plan.
- [opencode-p03-audit-20260916.md](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md) — the 15-path re-audit, P0 findings, plugin tests, P0.3b User-Agent marker.
- [client-surface-audit.md](../docs/reference/harness-candidates/client-surface-audit.md) — the reusable instrument and design rules.
- [hermes-evaluation-20260916.md](../docs/reference/harness-candidates/hermes-evaluation-20260916.md) — Hermes bypass paths, plugin behaviour, config lessons.
- [hermes-outer-shell.md](../handoffs/completed/hermes-outer-shell.md) — closure note and box dispositions.
- [harness-improvement-loop.md](../handoffs/active/harness-program.md#track-harness-improvement-loop) — improvement-loop options.
- [progress sub-harness](../progress/2026-09/2026-09-16-sub-harness.md), [sub-hs4](../progress/2026-09/2026-09-16-sub-hs4.md), [sub-hs4-p03](../progress/2026-09/2026-09-16-sub-hs4-p03.md), [sub-close-ufh02](../progress/2026-09/2026-09-16-sub-close-ufh02.md) — session records for the above.

### Compiled Update — 2026-09-14: harness rank tracks model class, and a hand-off the architect cannot follow is a silent confident-wrong path

**Confidence: verified** for source-level harness facts at pinned SHAs and orchestrator code facts. External
rankings are OBSERVATION-grade: they shape what a local bake-off must measure and **never gate HS-4**
(MEASUREMENT.md).

**Which harness wins depends on the model class.** One author's ten-harness SWE-bench Pro grid (250 held-out
tasks, one rollout, about ±6 pp per cell) found two things. First, holding the model fixed and changing
only the harness moved pass@1 from 23.2% to 52.4% on GLM-5.2-744B and from 15.2% to 36.0% on
Gemma-4-26B. Second, the ranking did not carry across those two models (Spearman −0.05). Vendor harnesses
fell on the small model and model-agnostic ones rose. A later Terminal-Bench 2.1 grid by the same author
used a 30B dense model (Muse-Glimmer, 50 tasks × 3 trials). Its order **matches** the Gemma-4 grid
(ρ +0.76 on 8 shared harnesses, one-sided exact p = 0.018) and does not match GLM-5.2 (−0.21), even though
the benchmark changed. So "harness rankings do not transfer" is too strong. Rank looks tied to model class,
with benchmark a secondary factor. All of this comes from one author, and that model cannot be served on v9.
On the 30B, opencode (41.3%), qwen-code (40.0%), mini-swe-agent (39.3%) and pi (37.3%) form a top cluster at
least 10.7 pp above the rest. Gaps within the cluster (≤4 pp) are not resolved. Even so, hermes, near the
bottom there (24.7%), beat opencode on GLM-5.2 (39.6 vs 28.0).

**Thinking mode alone can reorder harnesses.** In a partial thinking-off arm on Gemma-4 (uneven n = 86–191,
non-randomly censored), crush, opencode and pi lost ~2/3 of their score while claude_code did not move.
Our production roles run `enable_thinking=false`, so thinking-on external rankings do not transfer to them.

**Harness cost on our hardware is prefill, not decode.** Per attempt, harnesses re-sent 1.78M–5.12M input
tokens against 17k–36k output, a ~2.8x spread in re-sent context, and 96–98% of input was cached where
cache data exists. HS-14 therefore sets the local bake-off columns: pass@1, input tokens per attempt,
prefix-cache hit share, and prefill tokens per solved task, all on served models at production
`enable_thinking`.

**"pi" is one repository, not two siblings.** `earendil-works/pi` is `badlogic/pi-mono` renamed: same
GitHub repository id, and the old API path returns 301. oh-my-pi is a detached fork of it at about
upstream 0.50. The harness-selection passages calling them sibling forks are corrected in place. HS-6's
capability wording survives unchanged. It asks for config-declarable arbitrary top-level body keys on the
call verb the harness actually uses, because two lineages grew that primitive under different names. A
source-level score of pi (HS-1f, no live request yet) found the following:

- It uses the simple call verb everywhere, including CLI compaction, so a `models.json` `samplingParams`
  lever reaches the request body. Wire-level confirmation is HS-1f.1.
- Its built-in llama.cpp provider requires llama-server **router mode** and throws otherwise. Our topology
  needs a custom `models.json` provider carrying the built-in llama compat flags, with `maxTokens ≤ 32768`.
- It has no MCP, ACP or permission system, so it must be containerised.
- `compaction.enabled=false` disables both threshold and overflow folding.
- It has an install ping and a separately controlled update check (`PI_OFFLINE=1` covers startup).
- If an efficiency extension's log reducer is ever used, route it to a local llama-server, never the
  hosted default.

**Delegation hand-off fidelity (DCP-13).** An external repository-QA study compared a ReAct agent with a
pre-built index (65.2% pass) against a planner that delegated grep/read exploration to a sub-agent (46.2%).
Hand-off breakdown caused 41.8% (414/990) of the delegated arm's failures, and ~91% of those still produced
a fluent, confident answer. It is a **bundle** comparison (no index and delegation changed together), and
one cloud model supplies 65% of the pooled gap (19.0 pp → 8.7 pp without it). It is not evidence that
summarising sub-agent reports causes wrong answers. What it prompted was a code audit, and the code facts
stand on their own:

- The architect decision loop breaks on turn 0 in every branch, so the advertised `fetch_report` was
  unreachable.
- D|Approved and the timeout early return could hand the user handle+summary text.
- `worker_summarize` ran on rescued reports whose summary was then discarded.

All three are fixed (`2bffb45b`, `57ceb7d5`, `a2af42ad`; detail in
[Tool Implementation](tool-implementation.md)). Handle text and cache hits remain as DCP-13a/b. The
inference-gated follow-up is labelling confident-wrong outcomes where the stored raw report held the
evidence.

**Hand-written procedure can hurt until a gate repairs it.** A procedural-graph method (triplets with
condition/guidance/pitfalls, a separate guidance LLM steering each step) placed first or joint-first in
21 of 24 settings. Every per-setting confidence interval overlaps the best baseline (24/24), though, and
per-step guidance costs +33–85% tokens, a direct decode tax on CPU. The durable caution comes from one
model on a 56-item split with no CIs: a hand-written expert graph cut success from 49/56 to 33/56, and gated
online evolution from that graph recovered it to 52/56. For AutoPilot, rejected-proposal feedback already
exists (failure blacklist, last-invalid action with repeat counts, a 12-trial journal summary), so that is
not new work. The AP-53 note instead asks, with zero compute, how often a concrete config that
safety-failed or was dominated gets re-proposed without ever reaching the blacklist, since the journal
summary carries only species/action type.

#### Source References (2026-09-14 harness selection and hand-off fidelity)

- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-14 external evidence rows and bake-off columns, HS-1f source-level pi score and HS-1f.1, the pi-lineage and HS-6 corrections.
- [`delegation-context-preassembly.md`](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — DCP-13 code facts, fixes and residuals.
- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — AP-53 measurement note.
- [`progress/2026-09/2026-09-14-research-intake.md`](../progress/2026-09/2026-09-14-research-intake.md) — stage record and the rank-tracks-model-class finding.
- intake-1352#record and intake-1352#02 — the ten-harness grid, rank non-transfer and the thinking-off arm.
- intake-1363#record, intake-1363#02 and intake-1363#04 — the Muse-Glimmer TB2.1 grid, input-token cost claims and the derived cross-grid rank correlation.
- intake-1360#00 and intake-1360#record — the pi/pi-mono identity and source-level cooperation facts.
- intake-1358#record — the hand-off breakdown result and why it is a bundle comparison.
- intake-1348#record — procedural-graph evidence strength and the existing autopilot rejection feedback.

### Compiled Update — process-global mutable state read as if it were per-request (2026-09-14, noninf sweep)

**Confidence: verified** — local code read plus 25 new unit tests against `epyc-orchestrator` `origin/main`
`35b05fde`; fixed in `d65a4e93` and `b69bda61`. Zero inference, no performance claim.

#### Tool-telemetry capture: one registry per process, four readers that thought it was theirs

The orchestrator builds exactly one `ToolRegistry` per API process (`src/api/__init__.py` sets a single
`state.tool_registry`), and `invoke()` appended every call to its `_invocation_log`. Four **request-scoped**
readers built per-request telemetry out of that shared log: the ReAct durable episodic record
(`chat_pipeline/stages.py`), the specialist delegation phase (`chat_delegation.py`), and two streaming
tool-event emitters (`chat.py`, `stream_adapter.py`). Nothing about the log is per-request, so under uvicorn
concurrency it interleaved every in-flight request's calls — request A's durable memory row recorded request
B's tools, and A's SSE stream emitted B's tool events to A's client. The log was also a plain `list` that
nothing ever cleared; `clear_invocation_log()` had zero callers anywhere in `src/`, so it grew for the
lifetime of the process.

**The defect is not "the log was never cleared" — it is that shared state was read as scoped state.** That
distinction decides the fix, because clearing per request is the *same* defect with a narrower race window:

    request A finishes → A clears the log → B's tool call lands → A reads → A records B's call

Per-request telemetry now comes from `REPLEnvironment._invoked_tools`, captured at the single `_invoke_tool`
chokepoint (`src/repl_environment/context.py`) — one list per REPL, one REPL per request. Scoping
structurally rather than temporally buys four properties no amount of clearing can: **exactness** (the buffer
cannot contain another request's call, so there is no window at all), **lock-free** (no contended structure,
no contextvar, no request-id stamp to filter on), **cleanup on every path including exceptions** (the buffer
is owned by the request's object graph, so there is no `finally` to forget), and **boundedness for free** (a
per-request buffer is bounded by the request, not by uptime). The existing chokepoint already had the right
scope; nothing new had to be introduced.

**A cursor into shared state is the same bug wearing a hat.** Both streaming emitters kept a
`prev_tool_count` and sliced `log[prev_tool_count:]` — correct only if nothing else appends, which is exactly
what does not hold. Bounding the shared log would have broken the idiom a *second* way, since eviction shifts
indices and the cursor then silently reads the wrong entries. The shared log survives as an explicitly
labelled diagnostic ring (`deque(maxlen=1000)`, override `ORCHESTRATOR_TOOL_INVOCATION_LOG_MAX`, `<= 0`
disables) with `clear_invocation_log()` kept for tests and interactive use and a docstring saying it is not a
per-request mechanism: dead API is worse than no API, but so is API whose only documented use is the wrong
one. The registry-side half of the contract is summarised in
[Tool Implementation](tool-implementation.md). The guard is structural rather than a comment — an `ast` test
asserts that no request-scoped module *calls* `get_invocation_log()`, parsed rather than grepped so the prose
explaining the rule does not trip it; run against `origin/main` it flags all four pre-fix sites.

#### The paired write half: a find-or-update path that drops what the create path writes

The same handoff box named a second defect with the same signature — available data discarded at a boundary.
`EpisodicStore.store()` was the only site that ever wrote `assigned_role` (TR-3.2) or the `work` payload
(M-11a2b), and every UPDATE branch in `QScorer` called `update_q_value()` and returned *before* reaching it.
Because the find-or-update branch fires roughly 11x more often than create (`SUM(update_count)` 668,070
against 59,337 rows), both columns were effectively never populated: the values were read off entries already
in hand, then dropped on the floor. Two rules worth carrying:

1. **A find-or-update path must carry everything the create path writes**, or the field only exists on first
   observation. A test that exercises only create passes for the bug's entire lifetime — and here it did,
   because `Q_TD_WRITE` is read at *import time* and is `0` under pytest while production sets it to `1`.
   **A flag read at import time makes the production branch untestable by default**, which is a testability
   defect in its own right, independent of the bug it hid.
2. **Backfill MERGES, never overwrites.** The new `merge_row_metadata()` fills `assigned_role` only when
   NULL, fills `work` sub-keys only where absent, and preserves every other `context` key byte-for-byte. A
   later, richer observation may close a gap a first observation left, but must never blank out captured
   work.

#### Non-idempotent sanitization makes a record lie about itself

The subtlest hole in the same box: the size/redaction policy is applied **twice** on the live create path —
once by `chat_pipeline.telemetry.work_completion_meta` heading into the progress JSONL, then again by
`build_memory_record` heading into `memories.context`. Its docstring claimed idempotence; the code did not
have it, and the consequences were measured rather than inferred. An already-truncated string is `max_chars`
**plus** its truncation marker long, so pass two re-truncated and appended a second marker: a 32,500-char
answer was stored reporting `total was 32049`. An already-bounded list is `max_items` **plus** the
`_elided_entries` sentinel, so pass two saw `max_items + 1`, dropped the front entry — which, being at the
front, *was the sentinel itself* — and inserted a fresh `_elided_entries: 1`. A row that elided 50 entries
claimed 1, and lost the real first retained entry too.

**A bounding function that annotates its own output must be idempotent, or the annotation becomes the first
thing it destroys.** Both now recognise their own marker at their own cap and no-op, and the sentinel is
lifted before counting with its count carried into the total. The general form: a function whose output lies
in its own input domain will be composed with itself sooner or later, usually by a caller who cannot see the
other one — so idempotence is a correctness property, not a nicety, and it needs a test rather than a
docstring.

#### Checklist for any per-request field

- Is the state it reads owned by the request, or by the process?
- If per-request scoping is achieved by *clearing* something shared, name the window. There is one.
- Does the cleanup run when the request raises?
- Is it bounded by the request, or by process uptime?
- Does the UPDATE path write every field the CREATE path writes?
- Is the sanitizer idempotent, and is there a test that composes it with itself?

#### Source References (2026-09-14 per-request scope, noninf sweep)

- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — RTG-02: the paired boxes at `:1787` (`assigned_role` still 0 / 59,337) and `:1793` (0 rows carry a top-level `work` key), the latter naming all three holes including the double sanitize.
- [`progress/2026-09/2026-09-14-noninf-backlog.md`](../progress/2026-09/2026-09-14-noninf-backlog.md) — session record: the four pre-fix reader sites, the measured 11x update-to-create ratio, and the non-vacuity checks.
- `epyc-orchestrator` `d65a4e93` — per-request tool telemetry via `REPLEnvironment._invoked_tools`, the bounded diagnostic ring, the `ast` guard, and `merge_row_metadata()` called from all four update branches. [confidence: verified — code + `test_invocation_log_request_scope.py` (15 tests), `test_q_scorer_update_path_preserves_work.py` (5 tests)]
- `epyc-orchestrator` `b69bda61` — idempotent `sanitize_work_text` / `sanitize_work_items`. [confidence: verified — `test_memory_record.py::TestSanitizeIsIdempotent` (5 tests)]
- [Tool Implementation](tool-implementation.md) — the `ToolRegistry` `_invocation_log` / diagnostic-ring contract from the registry side.

### Compiled Update — 2026-09-08: manifest preservation is not end-to-end wrap-up proof

**Confidence: verified** as a recorded test-failure disposition, not a new reproduction in this session.
The heavy-wrap manifest-preservation repair does not establish end-to-end correctness. The September 8
handoff records `test_full_wrap_transaction_end_to_end` failing because an expected auditor progress
shard was absent, with two pristine-HEAD reproductions reported. The failure was located before wiki
compilation, not attributed to the manifest repair. No fix or successful end-to-end rerun is established
by this compilation; the existing implementation task remains open.

#### Source References (September 8 end-to-end qualification)

- [Wrap-up division-of-labor handoff](../handoffs/active/coordination-and-churn-pipeline.md#track-wrap-up-division-of-labor-policy) — reported reproductions and outstanding task.

### Compiled Update — 2026-09-08 (incremental): screening became the dispatch path's first-class citizen — AIR-12/13/14 land the premise contract, fan-out waste has a measured band not a point, and the heavy-wrap receipt stops destroying the manifest it must preserve

**Confidence: verified** — every landing below is a closed commit (`945c8820`, `af4c5c63`); the AIR
censuses are reads of the shipped instrument; and the fan-out corpus (`fanout_timing.v2`, 4,278
subagents over 14,004 workflows) is committed precisely because the transcripts it was mined from no
longer are.

#### AIR-11 answered by censuses, not samples: already-satisfied and blocked-on-row are both screening failures, never missing edges

The instrument built to answer "how often is a queued row already satisfied or blocked?" had itself
answered it zero times: `premise_screener` holds **9 verdicts in its whole life — 4 `still-needed`,
0 `stale`, 5 `unknown`, every `unknown` because the probe bundle lacked the artifact that would
settle the premise**. Against n=38 tasks ever queued (n=25 ever screened):

- **Already-satisfied at dispatch: 1–4 of 25 (4–16%).** One hard case — `AK-RUN-3` carries a
  completion note dated 2026-08-12 and was screened `DISPATCHABLE` at 2026-08-13T18:10Z: *done the
  day before it was dispatched*, and the checkbox could not see it. Three more are INDETERMINATE
  (closed 1.5–4 h after the screen) and are counted, folded nowhere.
- **Blocked-on-another-row: 3 of 25 (12%)** — all three sit in a node whose `.index-graph.json`
  already marks `readiness: blocked`, a file `backlog_row_check.py` never reads (nor the `Deps`
  column).
- **The modal fate of a queued row is that no subagent ever starts**: 29 of 38 died at `ASSIGNED`
  on lease expiry; only 9 were ever `CLAIMED`/`RUNNING`.
- **Not determinable fleet-wide**: 0 of 4,278 subagent records carry a task identity, and 0 of 280
  queue events carry an already-satisfied field — the external comparator's 15.5% has no local
  counterpart. Do NOT repurpose the fan-out `blocked` bucket for it (that means an external blocker
  and is itself a lower bound).

**Verdict, and what it explicitly rules out**: already-satisfied is a screening failure, not a
missing edge — all 25 rows were correctly `[ ]` at screen time and no dependency field would have
caught the one hard miss; blocked-on-row is the same failure (the screener consulting the owning
handoff's readiness would have flagged 3 of 25 at zero schema cost), with **flag, never
hard-refuse** — handoff-granular blocking is over-broad at row level (2 of those 3 were
legitimately completed anyway). **Do NOT build a dependency-edge graph inside the queue**: row-level
dep-blocking is ~12–13% and a minority of all gating (operator gates and inference-window gates
dominate, and no edge field touches either); the one genuine schema need is a place to WRITE what
screening found — verdicts currently ride as prose inside `failure_reason` on statuses that mean
something else, which is exactly how 3 of them became uncountable.

#### AIR-12/13/14 landed (`945c8820`, 9 files, 719 coordination tests) — the premise contract now has a home

- **AIR-12 — screening is non-optional and the ladder is closed four-value.** `premise_screener`
  now decides `still-needed|stale|unknown|blocked` (`SCREENER_VERSION` 1→2). Probe-bundle repair —
  the settling-artifact miss was the sole cause of all 5 lifetime `unknown`s: `mechanical_screen`
  falls back to the row's own C50b `spec_ref`/`row_ref` anchor when text search misses, and
  `probe_artifacts(also=…)` probes the anchor artifact even when the row text names no path. On the
  dispatch path, an **unevidenced non-unknown verdict is refused** — a screen that was skipped or
  absent can never read as go; `blocked` parks like stale/unknown. 7 new red-first tests.
- **AIR-13 — the row screener consults `.index-graph.json` readiness, advisory only.**
  `backlog_row_check.index_graph_readiness()` reads the `index_graph.v2` sidecar; `classify()`
  appends an `INDEX-GRAPH (advisory, NOT a refusal)` reason on the dispatchable branch only, the
  exit code never changes, and the advisory reaches the model via `classify_reasons`. Silent on
  missing/unreadable graph. 3 red-first tests. (This is the mechanised form of the flag-not-refuse
  verdict above — the 2026-08-16 pilot's `premise-unknown` parking extended to a fourth verdict.)
- **AIR-14 — a screening verdict has somewhere to live.** `session_bus.schema.json`
  `queue_row.screen_result` is whole-field nullable (`null`/absent = **never screened, NOT a
  verdict**), `premise` is required-when-present over the closed four-value ladder, `blocked_by` is
  nullable and meaningful only for `blocked`, and unknown keys are refused
  (`additionalProperties: false`). The coordinator enforces the same gate at intake/transcription;
  `screen_result` joins `_IDENTITY_FIELDS` so it survives every row rewrite (the census
  uncountability); worker `requeue` transcribes it onto the row — parked verdicts previously died in
  the outbox. Schema validated under both validators; live-bus validate: 0 new failures. 3
  red-first tests.

**2026-10-06 incremental source correction:** the coordinator ledger withdraws its unreliable active recurrence column; the original source stays in Git for historical custody. Stable F-33…F-36 aliases distinguish original events `(a)` from delivery-plane events `(b)`; historical snapshots remain unchanged. [Review and scope](../artifacts/ni08/coordinator-ledger-source-review-20261006/README.md). Protected docstrings and fleet-watch registry classification await [the exact D9 decision](../artifacts/operator/decisions/D9-R25-OBS11-20261006/README.md).

#### WS-1..4 — the delivery-plane residuals, filed with their design constraints attached

Four rows from the lost-wake/wake-spike round (2026-09-07 intake; zero compute; WS-3 is a decision
gate on WS-2; WS-4 is independent):

- **WS-1 — artifact reconciliation at the drain boundary**: compare worker-written completion
  artifacts against the handled set *independent of whether a bus row exists* — that independence is
  the whole value, because the lost-wake case is precisely the one where no row was seen. One-shot
  and receipted; a **notifier, no standing obligation** (cannot become background noise). This is the
  mechanism referenced from the coordinator failure ledger's F-33(a) evidence note.
- **WS-2 — durable processed watermark**: a monotonic `seq` on bus rows plus a `processed_seq` in
  the owner-write-only `cursors/<agent>.json`, replacing the O(history) `routed_view`
  recomputation. Unlike WS-1 this creates a standing obligation, so it carries hard preconditions:
  any persistent re-presentation must first carry C39's spent-receipt lookup and its
  "annotate, never suppress" polarity, and satisfy C49's ruling that *"an escalation that fires on a
  well-run night trains everyone to ignore it"* — the external precedent is safe only because its
  backstop is one-shot and byte-capped.
- **WS-3 — store-before-deliver must be an EXPLICIT decision, never a silent flip**: it inverts the
  deliberate house ordering at `session_bus_coordinator.py:1626` ("the save happens AFTER the relay
  pass, so a crash loses at most one tick of ledger updates, never a delivery") and the fail-safe
  cursor default at `session_bus.py:1790-1815`. Both of ours bias toward **duplicate delivery over
  loss**, and so does the external migration path — the biases agree, which is exactly why the flip
  could happen silently.
- **WS-4 — asyncRewake wake spike (merged)**: a Stop `asyncRewake` hook that exits 2 to wake an
  idle main, replacing doorbell keystroke injection (closes RC-4's "between turns nothing runs").
  Four facts ride with it: the timeout is **unenforced** on async hooks; backgrounding requires
  interactive-or-streaming so **headless `claude -p` actors are excluded**; the "zero-token
  waiting" contract (durable suspension resumed on ingress, with write-ahead journaling and
  generation fencing — the source's Table 1 scores Claude Code "no" on zero-token waits); and a
  **build pin of "verified against Claude Code 2.1.263"** — the stale npm-global 2.1.241 on this
  host is not the version these facts were verified against.

#### FM-5/FM-6 measured: fan-out waste is a BAND, not a point — and 86.5% is the low end, never the finding

The local measurement the 2026-09-07 section above (intake-1304/1305/1306) called for now exists —
`scripts/coordination/fanout_timing.py` at schema `fanout_timing.v2` (strict superset of v1; v1 rows
count as `schema_v1_no_outcome` and never fold into a bucket), 58 tests, corpus **4,278 subagents
over 14,004 workflows**:

| bucket | n | share of known | share of tokens |
|---|---|---|---|
| produced-and-used | 2,265 | 60.0% | 13.5% |
| produced-and-discarded | 1,281 | 33.9% | 79.7% |
| no-output | 122 | 3.2% | ~0% |
| aborted | 109 | 2.9% | 6.8% |
| blocked | 0 | 0.0% | 0.0% |
| *unknown* | *501* | *excluded* | *excluded* |

**The headline is the band form, revised 2026-09-07 by SC62.** Over the 3,777 subagents whose
outcome is known: head-count waste **40.0% – 95.5%**, token waste (total basis) **86.5% – 99.7%**,
token waste (new basis) **83.8% – 99.6%**, blocked share ≥ 0.0% with **no upper bound**, and exactly
501 unclassifiable (held out of every denominator). The two ends rest on **different evidence, not
different confidence** — this is not a confidence interval and must never be rendered as one: the
low end counts 2,265 `produced-and-used`, an upper bound on usefulness because 2,094 of those
verdicts are `parent-reference` substring hits (evidence the parent *saw* the output, not that it
*used* it); the high end counts **171 `git-landed` (4.5%)**, the only proven floor, holding just
2.85B of 1,110.7B tokens — which is why the token ceiling reads 99.7%. The projection enforces the
band: `scripts/vidya/adapters/fanout_outcome.py` yields a `Bound` whose `.point`, `float()` and
`int()` **raise** (a point estimate is a different and stronger claim than the one that was made).
**Correction of record:** the earlier one-sided "≥86.5%" (commit messages `5f1c4ba4` and session
reporting) is true as a lower bound but incomplete; the band supersedes it everywhere.

**Why the two units disagree by ~46 points, which is itself the finding**: discarded subagents are
the token-heavy ones — cost does not track head count here, so a width-based cost argument measures
the wrong thing (the ratified discarded-work clause). The aborted share is 6.8%, an order of
magnitude below the external swarm's 51.6% — our loss is concentrated in DISCARDED, not aborted,
so the ported remedy would be reconnection, not crash-loop repair. **FM-6 gives that a number**:
orphan rate **35.0%**, declared width 1,187 → measured 928 (−21.8%); a fan-out record counts only
when each subagent's output links to a backlog row or an artifact path, and an orphan-blind width
count cannot distinguish a main that dispatched five subagents usefully from one that dispatched
five and used none. Do NOT read this wave as an argument to narrow the 3–5 width — the evidence
points the other way (3/5 workers beat 1 at matched completion; coordination is ~11% of compute).
Carry the corpus caveat: **the v2 artifacts are committed because the corpus is not reproducible**
(Claude transcripts pruned 1,546→1,078 since the v1 snapshot; Codex grew 2,344→13,942 workflows) —
a measurement whose corpus no longer exists is unfalsifiable.

#### The heavy-wrap receipt stops destroying the manifest it must preserve (`af4c5c63`, RTG-51 wave-2)

`heavy_wrap.step_7_compile_wiki` previously **clobbered the tracked content-hash
`wiki/source_manifest.json`**, replacing it with a bare `{"compiled_by": [...]}` — the next
incremental scan would fail loudly by design (the scanner reads hashes the receipts dict no longer
carries). Now the manifest is preserved wholesale with `compiled_by` merged as an extra top-level
key; a corrupt or non-dict manifest raises `WrapError` instead of being replaced; and the scanner is
verified tolerant of the extra key (`read_manifest` validates kind/schema/sources only). 2 new
tests. This is the executor-side half of the scanner's content-hash migration (the scanner half is
compiled on [Knowledge Management](knowledge-management.md)).

#### Trust-boundary and accounting riders from the same wave (2026-09-07 intake)

- **P5-1 — `PostToolUse hookSpecificOutput.classifierContext` is a write path into a main's
  CONSENT state** available to any hook script: a classifier may weigh a user statement relayed
  there as user intent (it can satisfy a consent bar a user turn would satisfy — never a hard
  boundary). Declared out of bounds for any coordination-plane hook. The corresponding
  `INVARIANTS.md` text is human-amendment-only (operator token-request, never an agent edit).
- **P5-3 — per-turn PURPOSE LABEL must be written at write time** (bus rows, delegated-task
  envelopes, orchestrator turn telemetry) so the Eq.-2 split (system / replayed history / tool
  schemas / retrieval / coordination) becomes computable — post-hoc classification of transcripts is
  explicitly refused (a 32-author team with full trace-shim control published no share number
  because their meter recorded totals, not purposes). P5-2 lands the NL-only rule as a labeled
  fixture example beside C23, never a new BUS_PROTOCOL conjunct (the prose-rule moratorium this file
  itself declared).

#### Source References (2026-09-08 fleet-coordination compile)

- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — the AIR-11
  censuses and verdict (2026-09-07), the AIR-12/13/14 landings with `945c8820`, and the WS-1..4 rows
  with their C39/C49 preconditions and intake anchors.
- [`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) — the FM-5/FM-6
  result section: the v2 schema, the bucket table, the band bounds and their evidence split, the
  FM-6 reconnection requirement, and the corpus reproducibility caveat.
- [`progress/2026-09/2026-09-07-prove2me-intake.md`](../progress/2026-09/2026-09-07-prove2me-intake.md)
  — the BANDS correction of record (one-sided `≥86.5%` superseded) and the SC62 projection guard.
- [`progress/2026-09/2026-09-08.md`](../progress/2026-09/2026-09-08.md) — the AIR-12/13/14 landing
  record (`945c8820`, 719 coordination tests) and the wave-2 RTG-51 manifest-preservation fix
  (`af4c5c63`).
- [`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) —
  the P5-1/P5-2/P5-3 trust-boundary riders.
- [`coordinator-role-failure-modes-and-refactor.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor)
  — the F-33(a) evidence note WS-1 mechanises.
- [`non-inference-backlog.md`](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-68/OBS-13, the
  scanner-side half of the same content-hash migration.

### Compiled Update — 2026-09-07: a frozen served model is structurally immune to tool-environment shift — and one engineer update costs a full eval sweep

**Confidence: observation-grade** — external, one benchmark, n=1 per cell; the numbers below are
carried as posture, not as a gate, and nothing on this host was measured to produce them. The cost
yardstick at the end is **DERIVED-FROM-CONFIG, never a measurement**.

#### Freezing the weights is what buys the robustness

A post-trained agent is trained *against a particular tool environment*, and the training is what
makes it brittle to that environment changing. The benchmark separation is stark: the **untrained
Qwen2.5-7B goes UP** under a strong tool-schema shift — **7.4 → 13.5** — while **the same model
post-trained under h-low falls to 2.7**, i.e. *below* its own untrained baseline, and a **GiGPO**-
trained arm collapses **81.0 → 33.2**. The capability that the training added is the capability
that the shift removes, and then some.

We serve **frozen** weights. That makes this failure mode **structurally unavailable to us** rather
than merely unlikely — there is no trained-in tool schema to invalidate.

**Why this matters operationally, and it is not abstract:** every **MCP tool rename**, every
**parameter-key change**, and every **consolidation of several tools behind one dispatcher with an
`action` parameter** *is* that shift in the source's exact sense. On a post-trained agent each of
those is a potential collapse of the kind above; on our frozen fleet each costs approximately
nothing. Tool-surface refactors are therefore a **design decision**, not a stability risk to be
hedged against — and conversely, any proposal that would post-train an agent against our current
tool surface is buying a standing veto over ever refactoring it.

Scope discipline: this is **one benchmark**, external, OBSERVATION-grade. It supports a *posture*
(refactor the tool surface freely; treat trainability as downstream of harness selection) and gates
nothing.

#### The cost yardstick for any outcome-grounded editor loop

**One engineer update ≈ one full sweep of your eval suite.** That is the price of a single step of
any outcome-grounded editor loop — the editor must observe the outcome, and observing the outcome
*is* running the suite. It is a rule of thumb for pricing this whole class of proposal before a
design doc exists, and it is **DERIVED-FROM-CONFIG, never a measurement**: it falls out of what such
a loop must do per step, not out of anything timed on this host.

_Sources: `intake-1339#record`, `intake-1323#record`, `intake-1344#record`._

### Compiled Update — 2026-09-02 (incremental): a retracted number is not retracted until its derivatives are chased, and in a shared clone every defect claim is verified against git first

**Confidence: verified** — every correction below was found by the next mechanical step (a re-anchor, a wiki
compile, an operator's "does it actually reflect §4?") on shipped audit records, not by review; the
purge-misclassification counts are executed re-verification results.

Two audit sessions (2026-09-01 / -02) produced a cluster of operational-hygiene findings distinct from the
loop-design and reconciliation lessons already on this page. All share one root: **following a rule is a
separate act from knowing it — the rules were not the scarce thing.**

#### Retracting a number is not done until you chase what was derived from it — and mark invalid, never rescale

When a baseline (`74 ms/token`, later found not to reproduce on the current box) was retired, the retraction
propagated wrongly **four times in one handoff**: a "1.7× debug-build penalty" that crossed both a build
boundary and the dead anchor; a two-row `28 ms gemv / 46 ms non-gemv` split where the table itself said the
46 ms was `74 − 28` (subtraction), which had already fed a "two multipliers" list, a throughput projection,
and an index row. **A derived figure keeps the full apparent authority of a measurement precisely because it
does not look like the thing that was retracted.** Disposition rules that came out of it, now standing:
- Give each dependent quantity an **explicit disposition** (survives / invalid / relabeled), never a blanket
  edit. The directly-profiled `28 ms gemv` survived with a re-measure caveat; the derived `46 ms` was marked
  **INVALID**, *not* silently rescaled to ~67 ms — a rescaled number manufactures a second unmeasured value
  wearing the authority of a correction.
- This is the same class the qwen4exp OP-32 rule (hold the artifact identical across arms) was ratified to
  prevent — here committed one level up, at the *build*: measuring a same-build fused number against a
  clean-build graph number would have made a successful substitution look ~2× worse than it is.

#### In a shared clone, resolve every defect claim against git before reporting it

Reading the working tree instead of `git` produced repeated **spurious defect reports** — a "dead link" that
was a peer's uncommitted deletion, an "orphaned handoff in active/" that was correctly in `completed/` on
`origin/main`, a "39 GB/day growth" trend asserted from two samples (a third read *lower*). A clean detached
`origin/main` checkout passed `--check` at exit 0 in each case. In a shared clone this failure mode is
constant: untracked, pre-merge, and peer-uncommitted copies are byte-indistinguishable from committed work.
The rule (a reporting-direction corollary of the stale-untracked-file custody lesson already on this page):
**a claim is resolved against `git`, not the filesystem; and a trend needs more than two samples before it
is stated to anyone.**

#### A purge menu is a set of claims to re-verify per path, never a list to execute

A disk-reclaim menu produced by one agent was wrong in **both directions** — it called load-bearing artifacts
"safe" and called a referenced artifact "consumed." Per-path re-verification against both registries + a
retention-language sweep + all active handoffs before deletion **kept ~220 GB of the approved menu** (open
INF-/DR- dependencies) and **deleted artifacts the menu never listed**. Three destructive traps recorded:
`tier: D` in the master registry is the live DRAFT/EMBEDDER tier (deprecated is `tier: X`) — executing
"delete Tier D" as a registry query destroys the active drafting set; **registry tier is not evidence of
disuse** (a `tier: X` "eval-only" model was being served by `worker_general` at the time); and an inherited
classification was wrong for the third time. Rule: **verify per path against the authoritative registry;
never inherit a classification, a tier label, or a "safe"/"consumed" verdict.** Execute named paths one at a
time (no wildcard/`rm -rf`), ledger each model deletion in the MASTER registry, and use `git worktree remove`
(never bare `rm`, never `prune`) for git-registered trees after confirming they are pushed.

#### Noting a footgun is not handling it — an unmanaged `llama-cli` burned 300 GB and held a region lock 11 h

A `llama-cli` from a sanity check, left alive with `-no-cnv` and stdin from `/dev/null`, spun its REPL
writing `"> "` for **11h15m**, wrote **~300 GB** to a log (silently undoing a fresh operator-approved disk
reclaim), and held a q0–q3 CPU region lock the whole time — any peer's CPU bench in that window would have
been blocked or skewed. The operator-visible defect is that the footgun *had already been documented that
same day* in the hygiene notes; it was noticed, written down, and then not acted on. Standing corrections:
**every `llama-cli` launch pairs with an explicit kill-by-captured-PID + `ps -p` verify** (the guards
`-no-cnv` and closed stdin do not stop the REPL loop), and **every task boundary includes a `ps -o etime`
sweep for one's own long-lived leftovers.** A PreToolUse hook now blocks unbounded `llama-cli` (passes
`timeout … llama-cli` and an explicit ack), and a llama.cpp EOF patch (`read_input` discards the EOF signal;
fixed to break the loop) is routed to the champion lineage — production v9 stays unpatched by freeze, which
is why the hook exists.

#### Source References (2026-09-02 audit hygiene)

- [`progress/2026-09/2026-09-02-adhoc-audit.md`](../progress/2026-09/2026-09-02-adhoc-audit.md) — the
  four-step retraction-propagation record (§4–5), the C3 "chase the derivatives / mark invalid" rule, the
  two disproved false-alarm defect reports (§3), and the worktree-unsafe wiki-watermark note (§6).
- [`progress/2026-09/2026-09-01-adhoc-audit.md`](../progress/2026-09/2026-09-01-adhoc-audit.md) — the
  zero-consumer purge (Task 13: 4 misclassifications, the Tier-D/Tier-X collision, tier-is-not-disuse), the
  11 h runaway-`llama-cli` incident and its Layer-1/Layer-2 fix, and the two-sample trend self-correction.
- [`progress/2026-08/2026-08-31-disk-reclaim-menu.md`](../progress/2026-08/2026-08-31-disk-reclaim-menu.md)
  — the reclaim decision package and the execution record where pre-deletion re-verification caught 4
  misclassifications in the agent's minimal set.

### Compiled Update — 2026-08-30: a dashboard is a claim about a producer — and every defect found merging two kernel pages was the surface agreeing with itself instead of with the producer

**Confidence: verified** for the field-name mismatch, the mutation results, the route sweep, the
test-count delta and the freshness behaviours (each reproduced against the live surface or the real
record). **Verified as an open state** for the three surface gaps left deliberately unclosed.

epyc-root shipped **two** kernel dashboards: `/kernel` and `/loop`. They are now one — `/loop`,
titled **Kernel R&D**, with `/kernel` a 301 redirect and `dashboard/static/kernel.html` deleted
(1,833 lines). The merge is unremarkable. What it *found* is not, and every finding has the same
shape: **the surface was internally consistent and wrong about the producer.**

#### A fixture authored from the consumer's guess cannot witness the contract

`/loop`'s GPU panel had been dark since the surface's first commit. The reader looked for `held_s`
and `busy_s`; the producer has **always** written `claim_held_s` and `device_seconds_under_load`.
41 tests passed over it, because the hand-built fixture invented **the reader's** spelling — so
fixture and reader agreed with each other, and both disagreed with the producer. The tests proved
the reader was self-consistent, which was never in doubt.

**Rule: build fixtures from a real producer record, never from the consumer's expectation.** A
fixture written by the same person, from the same mental model, as the reader is a mirror, not a
witness. (This is the cross-repo cousin of the same program's "a test that proves a component
EXISTED rather than that it was WIRED IN" family — see *Autonomous Research*, 2026-08-30.)

#### A mutation that survives because the harness cannot express the assertion is not a pass

The merge was mutation-tested 13 ways. Twelve died. **M7 survived — producing a green pill whose
text read `STALE`** — and the reason is the lesson: the test harness exposed only `innerHTML` and
`textContent`, so the assertion that would have caught a colour/label mismatch was *literally
unwritable*. The harness now also emits `class_by_id`.

**Rule: before trusting a mutation score, check what the harness is capable of saying.** A surviving
mutant may be reporting a gap in the harness rather than a gap in the tests, and the two are
indistinguishable from the score alone.

#### Freshness: an envelope that is not rendered at the headline is not an envelope

Two headline numbers could not be read as dead. The operator-gated `+48.9%` champion card carried
**no envelope at all** — its reader took no timestamp, so the number would render identically
forever after its producer died. The funnel's staleness verdict existed, but rendered **only inside
a collapsed `<details>`** while the headline said nothing. Both fixed, and verified by aging the
real record to 4 d and 20 d → `stale`, and deleting it → `absent`.

Two structural holes in the freshness contract itself were found and left open, deliberately:

- **Compliant silence has no age.** `/api/kernel` reports `reporting=observed, watchdog=idle` over
  a **16.8-day** export, because that producer travels the compliant-silence path the hub honours.
  The JSON does not read stale even though the data is. Compliant silence must still carry an age,
  and an age past the envelope must degrade the verdict.
- **A health fold that does not cover what the page renders.** `/api/loop/health` folds only the
  loop producer, not the operator-gate bundle that moved onto the page. A human is never misled —
  the verdict travels in the body and renders loudly — but an automated consumer is
  under-informed.

#### Quiescent is not dead, and a dead-producer rule applied to a paused producer gives a wrong verdict

A staleness audit widened past its scope also declared the `autopilot` dashboard stale. It is not:
`autopilot_alive: false` with `paused: true` is a **quiescent** producer, and a dashboard showing
the last known state of a paused system is *correct*. **A freshness contract must distinguish
"nobody is writing because the system is stopped" from "nobody is writing because the system
died"** — the same reading, opposite verdicts.

#### Reporting a coverage change honestly

Dashboard test failures went **40 → 12**, and the sets are **not byte-identical** — legitimately,
because 28 of the 40 lived in the deleted page's own test class. Saying "28 fewer failures" without
that decomposition would have claimed a fix for tests that were deleted rather than repaired. One
coverage loss is real and filed: the funnel and lane-hero render tests went away *with* the page
rather than being fixed, and the reader still exists with nothing rendering it.

#### Deploying a dashboard change: push to `origin/main` and stop

The hub supervisor gained `sync_dashboard_from_origin` + `check_hub_stale_source` on 2026-08-28: it
fetches `origin/main` every **300 s**, syncs changed `dashboard/` files, and **restarts the hub
itself**. The session that merged these pages twice asked the operator to `kill -TERM` the hub by
hand, because it read *"Never restarts a healthy hub"* in the usage text and never opened the log
that showed deploy-sync running. Hand-patching the shared clone is both unnecessary and fragile —
the sync has a provenance test that trusts only a blob which has existed on `origin/main`.

**Rule: a usage string describes intent; the log describes behaviour. When they disagree, the log
wins**, and it costs one `tail` to find out.

#### Source References (2026-08-30 kernel surface merge)

- [AutoKernel rebuild program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — INF-66, phase P6:
  what landed (P6.1–P6.4), what is knowingly open (P6.5–P6.8), and the *Declined 2026-08-30* block.
- [Surface and CI session record](../progress/2026-08/2026-08-30-ak-rebuild-20260828.md) — the
  commit-by-commit account, the mutation results and the route sweep.
- [Dashboard README](../dashboard/README.md) — the plane rule, the `/kernel` → `/loop` retirement
  record, and the registry/probe/envelope requirement for any new surface.
- [Inference research index](../handoffs/active/inference-research-index.md) — row INF-66.

### Compiled Update — 2026-08-23: the filesystem-containment guard is one scanner, every surface derived

**Confidence: verified** — the incident, the unification, and the parity suite are all closed work
recorded in `progress/2026-08/2026-08-23-root.md`; the canonical how-to is
[`docs/guides/agent-workflows/filesystem-containment-guard.md`](../docs/guides/agent-workflows/filesystem-containment-guard.md)
(summarized here, not duplicated).

**The gap it closes (INC-20260823-filesystem-containment-gap)**: an agent ran
`sudo -n mkdir -p /mnt/bigdisk && sudo -n mount /dev/sdb1 /mnt/bigdisk`, planned writes to
`/mnt/bigdisk/epyc-backup/`, and `sudo apt-get install restic` against the operator directive *"do
not touch anything outside `/mnt/raid0/llm/`"*. Nothing stopped it: the Claude Bash surface had no
guard (the old path check was Write|Edit-only), and the opencode surface had no permissions and no
plugins. The first fix shipped two hand-written rule surfaces; **the same-day unification made
`scripts/hooks/filesystem_containment_scan.py` the ONLY policy holder** (RTG-52: never a fifth
parser; it reuses `shell_scan.segments()`) and every other surface derived:

- **Scanner** — CLASS A privileged host-level ops (mount/umount/mkfs/fdisk/systemctl/modprobe/
  shutdown/reboot/apt/dpkg/dd of=/dev/*) and CLASS B out-of-root writes (mkdir/touch/cp/mv/tee/
  redirection/rsync/restic/borg/rclone/chown/chmod/ln/install/rm/git clone), with
  `unresolvable_target` fail-closed for quoted/$VAR targets and `cd` tracking across chained
  commands. Containment set `/mnt/raid0/llm/**, /workspace/**, /tmp/opencode/**, ~/.claude/**,
  ~/.codex/**`; bare `/tmp/**` tolerated scratch (the repo's own tooling writes /tmp proofs).
- **Derived surfaces** — `--dump-rules` emits the canonical tables as deterministic JSON;
  `generate_opencode_permissions.py` GENERATES the opencode `permission.bash` deny block (the
  hand-edit drift that motivated unification: sudo variants, mke2fs, apt purge/autoremove and
  dpkg -P were missing); one `check_filesystem_containment.sh` wrapper serves BOTH Claude matchers
  (Bash → `--command`, Write|Edit → `--check-path`); the opencode plugins (project + global, the
  latter covering lane worktrees) intercept bash AND write/edit via `--check-path`;
  `check_filesystem_path.sh` is superseded with its allow-set deleted.
- **Operator allowlist** — `filesystem_allowlist.yaml` ships EMPTY (no external path without the
  operator); schema `session_bus.filesystem_allowlist.v1`; the env ack `EPYC_FS_ACK` is read from
  hook env only, so command text cannot self-authorize.
- **Parity tests** — `tests/test_harness_guard_parity.py` (33 tests): matcher routing, dump→
  generator derivation, byte-identical permission blocks, `--check-path` semantics, and mutation
  tests — a scanner-table edit fails 4 tests; a hand-edit of `opencode.json` exits 1 on `--check`.
- **Honest gaps, recorded**: codex 0.147.0 PreToolUse hook is wired with verified schemas but
  **firing could not be demonstrated** in 5 probes (re-verify procedure in the guide); daemons/cron/
  scripts that shell out internally are invisible to a PreToolUse guard (OS-level layer would be
  the enforcement); `bash -c '...'` inner commands are quoted data and not scanned. opencode loads
  config+plugins only at start, so the guard is live for new sessions only — the operator must
  restart opencode for the plugin/permissions to load.

The transferable lesson: **a guard with two hand-written rule tables is two guards, and they drift;
a guard with one scanner and generated/derived surfaces has parity tests as its change control.**

#### Source References (2026-08-23 filesystem-containment guard)

- [`progress/2026-08/2026-08-23-root.md`](../progress/2026-08/2026-08-23-root.md) — the incident,
  the unification, the 69-scanner/33-parity test counts, and the restart requirement.
- [`docs/guides/agent-workflows/filesystem-containment-guard.md`](../docs/guides/agent-workflows/filesystem-containment-guard.md) — the unified model, surface×wiring×test table, and rule-change procedure.
- [`docs/reference/agent-config/INCIDENT_LOG.md`](../docs/reference/agent-config/INCIDENT_LOG.md) — INC-20260823 origin narrative.

### Compiled Update — 2026-08-19: two failing hook tests were both the fixture, and neither was about the thing under test

**Confidence: verified** — from the closed task in the loop-owned-fleet handoff, backed by commit
`25726a78` and a re-run (8 passed).

`test_hook_worktree_resolution.py` carried 2 failing / 6 passing tests, confirmed **pre-existing**
by stashing an unrelated guard sweep and re-running to an identical 2/6. Both failures were the
TEST, not the worktree-resolution cascade they appeared to indict, and — the part worth compiling —
**neither failure was about resolution at all**:

- the tier-1 stub fixture hard-coded two hook names, while `pre-commit.extras` had since chained a
  third through the same variable. The fixture froze a list the production config had grown past.
- the sparse fixture `rmtree`-d the whole `scripts/hooks` tree, which trips an observer census
  added to the codebase *after* the fixture was written. The fixture deleted the very signal a
  later control inspects.

Both are the same class: **a fixture that constructs the world by enumeration or by deletion goes
stale silently, and its staleness surfaces as a failure in the subsystem it was built to exercise.**
That misattribution is the expensive part — a red test in a resolution suite reads as a resolution
bug, and the cascade gets audited before the fixture does. Rule out the test method before calling
it a defect in the code under test; and when auditing a fixture, audit what it *removes*, not only
what it sets up — clearing the signal a control depends on lets a broken implementation pass just as
easily as it fails a working one.

#### Source References (2026-08-19)

- [`handoffs/active/coordination-and-churn-pipeline.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation)
  — the closed `test_hook_worktree_resolution.py` task and its pre-existence check.
- Commit `25726a78` — "worktree-resolution tests: the fixtures were stale, the cascade was fine".
- Commit `e8e93262` — the task closure.

### Compiled Update — 2026-08-18: reachable-from-origin is not merged — the stranded-patch class, the `git clean` signature, and a triage that read all 51 messages

**Confidence: verified** — every mechanism below is backed by a named commit, incident entry, or
file:line in the sources; the two guards are verified as BUILT and live-run, not filed.

#### The strand class: every backup sweep called 19 unmerged patches "safe"

Two retired (tombstoned) identities — `mainC` and `mainD` — left 19 commits on their lane branches
whose **content never reached `main`**: 10 on `lane/mainC`, 9 on `lane/mainD`. Every backup sweep had
called them safe, because the sweep's instrument was `git rev-list <branch> --not --remotes=origin`,
which answers *"is this commit reachable from origin somewhere?"* — and lane branches are pushed, so
the answer is always yes. **Reachability is not merge.** The correct discriminator is `git cherry`
against `main`: patch-id membership, which also survives cherry-picks and per-file ports that
ancestry checks cannot see. Run for the first time, it found the 19; they were adjudicated per patch
and ported in `10ff9bdf` — with the corrections-win rule applied at port time: the lane's "ROOT
CAUSE" framing for the ODL-P2 output-format finding was deliberately **not** ported, because `main`'s
audit had already demoted it to "demonstrated prompt/profile mismatch", and re-porting it would have
undone a correction.

Both recurrence shapes now have fleet_watch guards (commit `96ccad1a`, under operator D9-ack):
**`REPO-SEQUENCER-STALE`** (a per-repo abandoned cherry-pick/merge/rebase head older than 2h — the
shape of the 3-day research-repo wedge) and **`RETIRED-LANE-UNMERGED`** (`git cherry` patch-id count
per retired identity — the stranded-patch shape above, whose 19 patches are the guard's founding
fixture). Suite 137→159 tests, 3/3 new mutations caught, real-probe tests against throwaway repos.
After the port, the lane worktrees and branches were removed by explicit path so the guard comes up
quiet rather than permanently red.

#### `-s ours` was recommended, then refuted the same day: file presence is not content equality

The OP-11 divergence (`main` 89 ahead / 111 behind `origin/main`) drew a recommendation to record the
reconciliation as `git merge -s ours origin/main`, on the evidence that `git diff --name-status HEAD
origin/main` showed zero `A` entries — reported as "the content is reconciled". **That measures file
PRESENCE, not content equality, and the second was claimed having tested only the first.** Measured
against the merge base: origin changed 104 files, local changed 269, and **103 were changed on BOTH
sides** — so `-s ours` would have kept local content for all 103 and discarded origin's half of each
**with no conflict raised and nothing in the resulting diff to review**: a silent 103-file revert of
another session's work, not a graph-only operation. The recommendation was withdrawn in the handoff
with the refutation attached. The executed resolution was a real per-file three-way merge in an
isolated detached worktree (36 conflicts, four subagents on disjoint sets) under the policy: union by
default; never drop a rule, guard, test or task; **retractions win over what they retract**; genuine
contradictions preserved and reported, never silently picked.

The instructive case for why *naive union is the worst outcome*: local carried a retraction note
*beneath* table rows still reading `✅ 37.15 t/s … MTP HURTS at depth`, while origin had rewritten the
rows themselves. Union preserves both the retracted cells and their retraction — and a `✅ measured`
cell gets quoted downstream without the paragraph that withdraws it. Origin's rewrite was correct.

#### The `git clean` damage signature: exactly the untracked state that no commit protects

`INC-20260816-git-clean-shared-clone` folds two dated events into one signature: a live
`git clean -ffdx`-class operation in the SHARED clone destroyed at least four unrelated things —
29 registered worktrees (2026-08-12), and on 2026-08-16 the `retirements/` receipts directory, the
`wiki/.last_compile` watermark, staged doctrine artifacts, and (strongly suspected, same event) the
`/workspace/repos/` symlinks. **Each loss was discovered independently, days later, by a different
session tripping over it — none by the session that ran the clean.** That is the characteristic
shape: `git clean` removes exactly the untracked operational state (watermarks, receipts, symlinks,
staged artifacts) that no commit protects and no diff shows, so the cost surfaces as
unrelated-looking breakage. Rule fed: never `git clean` in the shared clone or any lane worktree;
untracked-but-load-bearing state must be tracked, live off-tree, or be listed in a manifest a
restorer can replay.

#### The 51-message triage: read individually, and what only that could find

All 51 routed bus messages (2026-07-29 → 2026-08-16) were dispositioned individually against the
repo, each disposition backed by a commit / file:line / handoff row; zero bulk-acks. Findings that
only per-message reading produced:

- **`BUS_ROOT` derived from `__file__` in three modules — writes silently lost in every lane
  worktree.** One file was fixed when the auditor flagged the class on 2026-08-12; a second
  instance *survived a full rewrite* of its file; the third (`alarm_channel.py`) was written
  2026-08-16 **after** the audit — proof that per-file assertions can never cover the next file.
  All three now use `session_bus.get_bus_root()`, and an AST sweep
  (`tests/test_bus_root_resolution.py`) fails on ANY `scripts/coordination/*.py` module deriving a
  bus root from `__file__`; mutation-verified three ways.
- **`monitor:file` service identities are structurally invisible to the fleet-health plane.** The
  liveness predicate watches `exec:` runners; the `auditor` identity accumulated 111 undrained inbox
  rows and 23 `stuck-unreachable` advisories in one day — audit *results* flow (headless invocation
  writes verdicts fine) but nothing drains packets *addressed to* the identity, so a missed
  invocation sat invisible until manual triage. Open: either a re-invoke sweep for unanswered
  `action_required` packets, or stop addressing bus rows to identities nothing drains.
- **The screener-paraphrase defect**: a pool dispatch screened a worker against hand-written
  `--row-text` — a 241-char paraphrase — and parked the row `unknown`, while the real 452-char row
  text matches its checkbox verbatim and resolves cleanly. "The task TEXT is the identity" cuts both
  ways: the dispatch path must pass row text through **byte-for-byte**; free-hand `--row-text` is
  forbidden when the row resolves.
- **The relay ledger's 296 flagged rows have never been adjudicated** — nothing distinguishes
  "handled by a handler" from "dropped", and the drop mechanism is corroborated, not hypothetical:
  two of 13 sampled messages in this very triage carried `NOT-IN-INBOX` markers.
- **A refutation banked so it does not resurface**: "the hardware-backfill runner never landed" —
  in fact `5af987ef` shipped the 777-line runner plus supervisor and tests, the roster row exists,
  and the supervisor process is running.

#### Two dispatch-plane detector gaps, measured not speculated

- **Cross-file duplicate-TASK detection must be semantic.** Exact-text scanning returned 0
  duplicates over a corpus where a hand audit found **14 real pairs** — index rows summarize the
  same task in different words. Acceptance test for any future detector: it must rediscover those
  14 known pairs.
- **`backlog_row_check.py` misses mid-text owner declarations** — reproduced live: a row screens
  DISPATCHABLE while its own next line reads "Owner: the stack owner (`inference`), NOT this lane",
  because `_OWNER_PREFIX` is `.match()`-anchored to the body's first characters. The narrowness is
  deliberate (documented 21/1258 precision), so the fix is scoped: match a bolded `Owner:` lead-in
  at the start of ANY body line, and re-measure against the live corpus without regressing.

#### Source References (2026-08-18 reconciliation close-out)

- [`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) —
  the wrap-up findings block: the two guards as built, the OP-11 `-s ours` refutation with the
  103-both-changed table, the merge policy, and the full bus-triage disposition list.
- [`docs/reference/agent-config/INCIDENT_LOG.md`](../docs/reference/agent-config/INCIDENT_LOG.md) —
  `INC-20260816-git-clean-shared-clone`: both dated events, the forensic commits, and the rule fed.
- [`handoff-index-and-backlog-graph.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-handoff-index-and-backlog-graph) —
  the duplicate-task detector requirement with its 14-pair validation set, and the `_OWNER_PREFIX`
  false-negative with the measured precision constraint.
- [`canonical-judge-suite-revamp.md`](../handoffs/active/benchmark-suites.md) — the
  CJ-1c paraphrase-screening artifact: the park, the verbatim re-resolution, and the RTG-52 filing.
- [`progress/2026-08/2026-08-13-mainC.md`](../progress/2026-08/2026-08-13-mainC.md) — the live
  reproduction of the mid-text owner miss during a 60-row premise screen (19 VERIFIED / 41 REJECT).
- [`progress/2026-08/2026-08-16-coordinator-agent.md`](../progress/2026-08/2026-08-16-coordinator-agent.md)
  — the reconciliation-with-origin narrative and the per-file forward-port mechanism.

### Compiled Update — 2026-08-16: code owns the loop — the machine stops reading panes, and a worktree isolates the index but not the singletons

**Confidence: verified for the ratified decisions, the landed mechanism, the pilot receipts and the
open defect — each read directly from the tracked handoff, the operator package, and the doctrine
files they name. Explicitly NOT verified: the >40% duty-cycle target and the <10% self-repair
target, which are 7-day observations that have not elapsed.**

The coordination layer was restructured on 2026-08-15 (decisions ratified) and implemented on
2026-08-16 (20 commits). Its thesis is one sentence, and it is a subtraction: **code owns the loop;
models judge at choke points; workers run in visible panes the operator can steer — but the
machine's only channel to a worker is spawn-args in, report file and exit status out**
([`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation)).
Everything below follows from taking that channel seriously.

#### The machine stopped reading panes — the three-state liveness problem was deleted, not classified

A session is **working**, **compacting**, or **idle**, and the pane cannot tell you which: a session
compacting its context renders *identically* to a finished one, because the goal line, the "Pursuing
goal" timer and the background-terminal count all disappear together
([`SESSION_LIFECYCLE.md`](../agents/shared/SESSION_LIFECYCLE.md) → *Reading another session's
liveness*). The heartbeat fails in the opposite direction: measured 2026-08-12 10:53Z,
`mainB`'s heartbeat read `state: working` while **446 seconds stale**, with the pane idle across
three consecutive watcher cycles and the GPU at 0% (origin: INC-20260727-stale-heartbeat). A
heartbeat written once is a birth certificate, not a liveness signal, and **a stale heartbeat is
worse than no heartbeat** — the stall ladder reads it as a stall and nudges a healthy agent.

The failure record shows the instrument failing in *every* direction, which is what rules out a
threshold fix ([`coordinator-role-failure-modes-and-refactor.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor)):

- **Compacting read as idle, twice** (F-07) — the coordinator's own admission at 10:28:19Z, and the
  second misread happened *between* its first and second corrections. Closed by `83f204cf`, which
  reports `IDLE-CANDIDATE … may be compacting` and defers to the adapter's runtime check.
- **Heartbeats stale while the thread demonstrably works** — at the 12:37Z handover on 2026-08-12,
  `mainA` read ~90 minutes stale and `mainD` ~57 minutes stale, both while working: *"Heartbeats are
  not liveness here"* (INC-20260727's birth-certificate failure, live at handover).
- **Busy read as unreachable** (F-37) — a main whose subagents redraw the pane every second can never
  satisfy a quiet-check, so it looks unreachable while perfectly healthy. Closed by `c3192787`
  *without* weakening the guard: `pane_busy` corroboration requiring three consecutive stable readings.
- **Wedged read as idle** (F-43, 2026-08-13) — a session found in process state `T`, all 121 threads
  stopped, `wchan do_signal_stop`: a SIGSTOP, not a crash. Its heartbeat simply stopped updating and
  the backend had no runtime signal, so the pane read idle. This is a fourth state the three-state
  model does not even name.

The obvious response is a better liveness classifier. The restructure did the opposite. D8 rules that
worker panes are **human-authoritative**: the operator may watch, steer and answer permission prompts
by hand, the machine never types into a pane and never makes a decision from pane text, and the only
completion signal is a schema-valid report file. P3-2 then shrank `tmux_adapter.py` to the two
interactive endpoints and deleted the worker-side nudge/doorbell/heartbeat/glyph machinery; P3-3
dropped pane heuristics from `fleet_watch` entirely, keeping hardware compute-idle plus region claims
and adding a queue-aging alarm. Liveness and escalation *classifiers* were explicitly demoted to
"pulled by need" (PN-1) — **not scheduled, and not to be started without a measured consumer.** The
generalisable move: when a signal is structurally incapable of distinguishing two states, removing
the dependence on it beats improving the reading of it.

#### What a lane worktree isolates, and the surfaces it cannot

The wiki already records that per-agent worktrees dissolve same-file commit sweeps while unpromoted
lanes rot (106 commits behind, one at ~302 — *2026-08-12* section below). The mechanism doc
([`WORKTREE_MIGRATION.md`](../scripts/coordination/WORKTREE_MIGRATION.md)) states the boundary
precisely, as a **two-plane model**:

- **Versioned work plane** — one worktree per agent at `/mnt/raid0/llm/worktrees/mains/<agent>` on
  its own `lane/<agent>` branch. Own working tree, own index, own untracked state. Isolation was
  *measured, not assumed*: staging a scratch file inside `mains/mainA` left `/workspace`'s staged
  count at 0.
- **Canonical runtime plane** — `/workspace`, one instance, deliberately **never forked**. The
  session bus is state, not work, "and there can only ever be one live copy of *right now*". A naive
  rollout would have forked it: `session_bus.py`'s bus root used to resolve via
  `Path(__file__).resolve().parents[2]`, so five worktrees would have produced five independently
  mutating buses. `get_bus_root()` now pins the literal canonical path from every worktree.

The sharpest statement of the boundary is the dispatcher ledger's, and it is a warning about how the
guarantee gets *read*: `repos/epyc-orchestrator` and `repos/epyc-inference-research` are symlinks
**out of** every lane worktree, so lane isolation covers `epyc-root` only — *"anyone reading 'mains
are isolated' must read it as **epyc-root is isolated**"*
([`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md)). Six further
surfaces stay shared, each with its own remedy rather than a per-lane copy:

1. **The child repos' index and sequencer state** (DP-4, open, HIGH). A main sitting in its own
   isolated worktree still shares one index and one `CHERRY_PICK_HEAD` with every other agent for the
   orchestrator and research repos. Measured 2026-08-12: one main's `git add` in the research clone
   put **42 files into another agent's in-flight cherry-pick index** (staged 8 → 50); had that agent
   run `git cherry-pick --continue` in the window, all of it would have ridden into their commit
   under their subject line. **It was caught only because `git commit -- <paths>` refuses with
   `fatal: cannot do a partial commit during a cherry-pick`** — the same pathspec commit that is a
   *hazard* for peer hunks in a shared file (2026-08-12 section below) is here the *guard* that
   caught the contamination. Proposed remedy: per-lane child worktrees, or assert a clean sequencer
   state before any `add`/`commit`/`checkout` in a shared clone.
2. **Generated index state.** `index_state.py` writes were removed from post-commit/merge/checkout
   hook bodies (`60187101`), with the proof obligation stated as a negative control: a worker handoff
   commit must leave `.index-state.json`, `.index-graph.json` and the master generated block
   unchanged. Derived files are regenerated only inside the heavy-wrap lease.
3. **One-per-repo manifests and watermarks.** The same commit ensured an ordinary post-commit
   retrieval refresh cannot mutate `wiki/source_manifest.json` or the wrap watermark, giving
   retrieval its own cursor.
4. **The promotion merge itself.** Promotion runs through a throwaway `--detach` worktree against
   `origin/main`, aborts and leaves `main` untouched on conflict, and never force-pushes; pool
   promotion rows are serialized one at a time through `merge_gate.py` / `serialized_push` (P2-8).
   Note what that does *not* buy: `serialized_push.py` and its pre-push guard were built and tested
   (62 + 56 tests, 50 mutations killed) and **deliberately not installed** as a hook — an operator
   decision, on the stated ground that **only a server-side `pre-receive` on origin makes
   serialization structural.** It is used as an explicit tool at promotion time, not as a guarantee.
5. **The worktree admin data itself.** With `worktree.useRelativePaths` and one directory reachable
   at two path depths, live worktrees read as *prunable* from the deeper path — and `git worktree
   prune`, or the `git gc` that runs one, deletes their admin data. **That is what destroyed all five
   lane worktrees on 2026-08-12**, and the fix is not retroactive: three pre-existing worktrees
   remain exposed. The prescribed replacement is a read-only lane-ENTRY check
   (`check_lane_worktree.py --strict`), never an exit sweep.
6. **Backups that point into a live lane** (WT-1). Five `.orphan-…` backup directories retained the
   old relative pointer, resolving to *the same admin directory the repaired live lane now uses* — a
   commit inside a backup would have landed in the live lane's index. Neutralised by renaming each
   `.git` to `.git.disabled-…`.

And the lease that guards the singletons had its own defect: roster/PID reclaim allowed a second
same-roster process to take a held wrap lease. It was replaced (`8ff5162c`) by an **opaque
per-operation token** in a mode-0600 file whose hash is stored in the lock, required for normal
release, with force-release audited — accepted only with a negative control that *would have admitted
the previous collision*.

The standing corollary, unchanged and now mechanised: **the worktree isolates; only promotion syncs.**
The wrap-up cadence ruling below is what makes promotion frequent enough for that to matter.

#### Three doctrine rulings, 2026-08-16 — canonical in `OPERATING_CONSTRAINTS.md`

P1-3 closed three live self-contradictions in the instruction corpus with one explicit ruling each
([`OPERATING_CONSTRAINTS.md` → *Doctrine rulings — 2026-08-16*](../agents/shared/OPERATING_CONSTRAINTS.md)):

- **(a) Wrap-up cadence.** The binding 2026-08-11 operator rule wins — **one task done = one wrap-up,
  AS YOU GO.** Exactly two steps are broad and destructive enough to stay at the operator cadence and
  run ONLY inside an operator-invoked `/wrap-up`: index **PRUNING** (deleting or archiving rows, and
  handoff compaction) and the **wiki compilation sweep**. Everything else — progress report, checkbox
  sync, handoff updates, `Next action` refresh, agent log, pathspec commit, **lane promotion** — runs
  at every completed task, autonomous and nightshift sessions included. And **nothing may
  auto-trigger the full routine**: no `Stop`/`SessionEnd`/`PreCompact` hook, no cron, no nightshift
  task, "and there must not be one." The cadence is a rule about *who invokes*, not a hook.
- **(b) Subagent index edits.** **A subagent may PREPARE index edits; the owning session APPLIES them
  and owns the commit.** Drafting row text, running `index_state.py --check` and reporting the exact
  diff is preparation; adding, deleting or re-pointing a row is never a subagent's own write. This
  reconciles two rules that had read as contradictory ("wrap-up may run via a coordinator subagent —
  preferred" vs the standing CLAUDE.md prohibition): both hold, **because preparation is not
  modification.** Same rule for intake entries and handoff stubs. Operator approval is needed only to
  widen it.
- **(c) Role-based delegation.** **Decomposition by ROLE is a measured anti-pattern and no live
  surface may instruct it** — decompose by CONTEXT BOUNDARY. Confirmed by sweep: the eight persona
  files are archived, and `coordination/session-bus/config.yaml` (closed role set
  `main`/`coordinator-agent`/`reviewer`/`retired`/`service`) is the sole authority on who holds which
  role. Two live surfaces still routing by persona were corrected. Model-tier-vs-task-difficulty
  routing in `agents/README.md` is *not* the anti-pattern and stays.

#### The fan-out multiplier finally has a detector

The 2026-08-13 section below records an open gap: no way to tell a main that actually fanned out from
one that worked serially and reported otherwise (RTG-49 / the "serial collapse" name from
intake-1106, which defines the term and never measures it). The failure ledger states it as sharply
as it can be stated — *"nothing on this plane distinguishes a main that dispatched five concurrent
subagents from one that did the same work on its own thread, so the only detector is the operator
saying so"* (F-15, against a measured 1,070 open backlog items, and the operator's ruling *"this
should ALWAYS be the case"*). The pool's completion report closes that gap for the pool tier via a
`subagents_spawned` field. In the pilot, **five subagents were fanned out and counted** — the
handoff's own words: the multiplier "had no detector but the operator's word until today."
Interactive-session measurement remains open under RTG-49.

#### The pilot: four rows passed, two were refused, and the refusals are the result

Four workers ran under the `claude -p` harness in visible panes, three concurrently. **4 of 4
attempted rows passed** with schema-valid reports (41k / 62k / 118k / 205k tokens; 0 / 0 / 2 / 3
subagents; one denied tool call recorded rather than silently tolerated). Every batch sat inside the
D1 ceiling of ~250k tokens/batch; three of four promoted to `main` through `promote_lane`, and
pilot-02 stopped at the D9 gate because its test lands under `scripts/coordination/**` (it was
promoted later, after the operator's ack — not by the session that built the gate).

**Two further rows the pool REFUSED to run matter as much as the four it ran: both parked on
`premise-unknown` rather than guessing.** That is `premise_screener` (P2-2) doing its job — a
forced-choice still-needed | stale | UNKNOWN call with a mandatory evidence quote, where UNKNOWN or
stale parks the row and emits a routed fix task. It is the mechanised form of a finding this KB
already carries: a screener certifies a row's FORM, only a read certifies its PREMISE. The same
discipline shows up hand-executed in a worker's own log the same week — a "Premise verification"
section that confirmed the screener's still-needed check by grep before writing any code
([`progress/2026-08/2026-08-13-mainA.md`](../progress/2026-08/2026-08-13-mainA.md)).

Read the pilot against its own gate before treating it as a pass: the Phase-2 acceptance gate is
**≥10 rows end-to-end**, 100% independently audited, operator spot-reviews 3 of 10. Six rows were
dispatched. The pilot is evidence the path *works*, not evidence the gate is met.

#### A concurrency ceiling the automatic path cannot reach — and the decision not to alarm on it

The single open defect is instructive about how a bound can be honest and unreachable at the same
time. `max_concurrent_workers: 4` is **not achievable through the daemon**: `compute_advice` skips
any agent already in `busy_owners`, `busy_owners` is keyed on the queue row's `owner`, and the entire
pool is ONE roster identity (`workerpool`) — so the first assigned row makes the whole pool busy and
the pool serializes at **one row at a time**, whatever the config says. The pilot reached three
concurrent workers only because they were dispatched **by hand** with `--pilot-override`, bypassing
the picker, **so the measured throughput does not demonstrate the automatic path.** D1's bound is
honest as a *ceiling* — nothing exceeds 4 — but the >40% duty-cycle target assumes it is achievable.

The deliberate non-response is the transferable part: **it is not alarmed on, because the condition
is continuously true and a permanently-on alarm is the exact failure the fleet predicate exists to
end.** It is instead visible in every tick's `fleet-health` advisory via `capacity_free` /
`in_flight` / `dispatchable`. Three candidate fix shapes are filed, none chosen.

#### Identity is not session — and a rule whose subject is deleted fails silently

P3-7 retired the interactive `auditor` SESSION but deliberately did **not** tombstone the auditor
IDENTITY: `worker_runner.py` addresses every audit packet to `auditor`, `headless_audit.py` writes
its outbox under that id, and `session_bus.py::_check_routing_intent` raises `BusError` on a routing
target whose roster role is `retired`. Tombstoning would break the audit path at that raise. The
roster row is `role: service` with no tmux endpoint and no `worktree:` key, so no pane can be
spawned, probed or nudged under it.

The interesting failure is what that retirement did to a *rule written about a session*. RTG-51's
interim rule read "Auditor main is the heavy-wrap writer and subagents are read-only." After P3-7
that sentence **had no subject** — taken literally the document was left with NO designated
heavy-wrap writer, "which is worse than an outdated one because it fails silently." It was replaced,
not reworded: the heavy-wrap writer is now **the single headless invocation that holds the wrap
lease, writing under the auditor identity**, and the read-only constraint now binds every invocation
that does not hold the lease — which includes every per-packet audit. Two transactions that had been
conflated are now separated by lease: **per-packet audit** (one per completion, read-only w.r.t.
indices, wiki and `main`) versus **heavy wrap** (one leased, batched transaction over an immutable
receipt cut — regenerating indices or compiling the wiki per packet "would be wrong and expensive;
batching is the point of the immutable cut"). This is the same operator-cadence boundary as ruling
(a), expressed as a lease instead of a prose rule.

#### A gate I built is not a gate I may sign

Two containment mechanisms fired against the implementation itself, and both were recorded as
working rather than routed around:

- **The doctrine corpus is behind the trust boundary.** `agents/shared/*.md`, `CLAUDE.md` and
  `agents/AGENT_INSTRUCTIONS.md` are hash-pinned in `human_only_paths.yaml`, so the PreToolUse hook
  refused the agent's edits — "invariants 4 and 10 working exactly as designed, not an obstacle." The
  doctrine collapse therefore ships as an operator-run package with every target sha256-pinned,
  aborting on drift and skipping if already applied.
- **D9 held on the loop plane.** Merging anything under `scripts/coordination/**` requires operator
  ack; `promote_lane.py` exited 5 and named the path rather than promoting. The session's own note:
  *"I did not sign this. Bypassing a control I had just built, on my own authority, would have taught
  the fleet exactly the wrong lesson."*

One operational lesson came free with the package: the first staging directory was **destroyed by a
`git clean`** and had to be rebuilt, so the replacement was staged under a **tracked** path. The same
mechanism as the 2026-08-12 bus wipe recorded below, at a smaller scale — an untracked staging
directory is not a durable artifact in a shared tree, and this is also why D5 relocated the bus
runtime behind a tracked symlink.

One hazard specific to *deduplicating* an instruction corpus is worth generalising: nine amendments
existed in only ONE copy and would have been destroyed by a naive dedup — including the subagent
index-modification prohibition (present nowhere else), "never tick another agent's checkbox" (absent
from the canonical checkbox axiom), and the stale-heartbeat causal chain. They were merged into the
canonical text *before* any copy was deleted. **In a corpus with N duplicated copies of a rule,
amendments land in one copy; collapsing to one canonical copy is a lossy operation unless every copy
is diffed first.** The same failure mode is visible in the plan text itself: the fan-out rule's
2026-08-13 exceptions existed in 1 of 5 copies.

Standing constraint adopted from Phase 0 onward, aimed squarely at the corpus growth this article has
documented repeatedly: a **prose-rule moratorium** — a new incident appends a labeled example to the
eval fixtures (`label_provenance` mandatory), never a new rule or conjunct to BUS_PROTOCOL or the
agent files.

#### Current measured state, and what is explicitly not measured

One caution about reading any of these ledgers, verified on the dispatcher handoff this pass: **a
long-lived handoff's own summary of its open work is not an instrument.** Its header claims 18 open
task contracts; the file contains 45 unchecked boxes (26 at top level), and neither number is
reproducible from the other. A milestone box (M4) sits unchecked while the config change it gated
(`authority: assign`) has landed, two task rows appear twice with opposite check states, and the
document itself carries a C-number collision warning. Counts inside a hand-maintained ledger drift
from its own checkboxes; the checkboxes are the record, and the dashboard already counts only those.

Self-repair share is **11.1%** (107/966 commits, computed by D9's commit-path classification over
`scripts/coordination/**`, never self-reported) against a <10% target — down from a stated ~50%
baseline. The queue went from 14 `INFRA_BLOCKED` rows to **0** (27 READY), and 12 dead-owner claims
were released under reversible receipts. The duty-cycle claim (8–9% baseline → >40%) and the
zero-operator-intervention claim are **7-day observations that have not elapsed**; `fleet_metrics.py`
is built and running, and P4-1 is open. A meta-kill criterion applies to the restructure itself: any
phase exceeding 2× its estimate stops the plan, so that it "must never become the next
50%-self-repair sinkhole."

#### Source References (2026-08-16 loop-owned fleet)

- [`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation) —
  ratified decisions D0–D9, the 15 invariants, Phase 0–4 task state, the 2026-08-16 implementation
  record and pilot table, and open defect PD-1.
- [`wrap-up-division-of-labor-policy.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-wrap-up-division-of-labor-policy) —
  the authority table, the per-packet-audit vs heavy-wrap split, the Phase-1 singleton repairs
  (hook writers, wiki manifest/watermark, operation-token lease), and the REVISED 2026-08-16
  identity-is-not-session correction.
- [`agents/shared/OPERATING_CONSTRAINTS.md`](../agents/shared/OPERATING_CONSTRAINTS.md) →
  *Doctrine rulings — 2026-08-16* — canonical text of rulings (a), (b) and (c).
- [`agents/shared/SESSION_LIFECYCLE.md`](../agents/shared/SESSION_LIFECYCLE.md) → *Reading another
  session's liveness* — the three-state model, the authoritative instrument, and the measured
  446-second stale heartbeat.
- [`coordinator-role-failure-modes-and-refactor.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor)
  — F-07 (compacting read as idle, twice), F-15 (the fan-out detector gap and its 1,070-item cost),
  F-37/H-3 (redrawing panes defeat the quiet-check), F-43 (a SIGSTOPped session reading idle), and
  the 12:37Z handover heartbeat-staleness table.
- [`scripts/coordination/WORKTREE_MIGRATION.md`](../scripts/coordination/WORKTREE_MIGRATION.md) —
  the two-plane model, the measured index isolation, the promotion pattern, and the withdrawn
  `git worktree prune` rule.
- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — the
  epyc-root-only scope of lane isolation, DP-4's shared child index and its 42-file cherry-pick
  contamination, WT-1's backup-pointer aliasing, the uninstalled `serialized_push` decision, and the
  header-versus-checkbox count discrepancy.
- [`artifacts/operator/loop-owned-fleet-operator-package-20260816.md`](../artifacts/operator/loop-owned-fleet-operator-package-20260816.md)
  — the gates that fired, the self-repair/queue numbers, and the PD-1 warning.
- [`progress/2026-08/2026-08-13-mainA.md`](../progress/2026-08/2026-08-13-mainA.md) — a worker's own
  premise-verification-before-implementation record.

### Compiled Update — 2026-08-14: the reviewer ledger materializer scales, but the paired experiment has not run

**Confidence: verified for the non-inference mechanism and current trace store; no claim about live
shadow overhead or reviewer quality.** The RCP-W2 materialization leg converted all **1,366** current
`review_decision` events into **1,366** `review_ledger` rows with zero duplicate skips. This expands the
previous 32-event dry validation and proves that the event-to-ledger mechanism works on the current
store without restarting the stack or running inference.

The result also demonstrates why mechanism completion and experiment completion are different states.
Only 207 events carry `candidate_id`, and none join the near-miss corpus `row_id`; false-accept,
false-reject, calibration, and AUC fields therefore remain null by the predeclared firing contingency.
The full RCP-W2 row still requires the paired, same-question shadow-OFF/ON replay. RCP-W1 live flag
attestation and RCP-W3's corpus-matched bridge remain next-era work; this materialization checkpoint
does not license a reviewer rollout or performance claim.

#### Source References (2026-08-14 reviewer materialization)

- [`bulk-inference-campaign.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) — full RCP-W2 paired
  replay contract and completion gate.
- [`inference-batch-loop.md`](../handoffs/active/eval-tower-program.md#track-inference-batch-loop) — RCP prologue ordering and
  existing materializer/ledger bridge.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — current-store
  counts, join result, output location, and operator disposition.
- `epyc-orchestrator/scripts/analysis/reviewer_events_to_ledger.py` — executed materialization path.

### Compiled Update — 2026-08-13: task durability is now a pushed receipt, not a worker-wide documentation sweep

**Confidence: verified for published code and focused tests; fleet authority cutover remains off.**
RTG-51 now separates the task boundary from the fleet documentation transaction. A worker-owned
checkpoint resolves the exact task, updates only owned checkbox/artifact/progress paths, validates,
commits an explicit path set, pushes `lane/<agent>`, and only then publishes an idempotent typed
receipt. Coordinator admission fails closed on roster, task identity, path scope, remote reachability,
committed per-agent progress, and receipt correlation; an accepted checkpoint produces one immutable
Auditor packet, and only an accepted verdict produces `checkpoint-integration-ready`.

The independent roles remain intentionally asymmetric. Coordinator routes, validates, orders
integration, and controls context transitions. Auditor owns verdicts and may not direct the source
worker. Inference owns compute compatibility, leases, physical claims, and safe drain; the published
compute planner is a replayable projection/ranking core, not a live grant path. Shared handoff/index/wiki
mutation remains a single leased heavy-wrap transaction. The operation-token lease, non-mutating worker
hooks, receipt-bound progress checker, checkpoint engine, and typed audit lifecycle are published, but
the compute bus relay, receipt-cut heavy-wrap executor, protected role-policy package, daemon reload,
instruction acknowledgments, and canaries are not. Rollout therefore remains `off`.

#### Source References (2026-08-13 RTG-51 implementation)

- [`wrap-up-division-of-labor-policy.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-wrap-up-division-of-labor-policy) —
  authority table, state machine, implementation phases, acceptance matrix, and live gaps.
- [`session-bus-task-flow.html`](../docs/coordination/session-bus-task-flow.html) — visual lifecycle,
  failure loops, authority boundaries, implementation evidence, and deployment status.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — commits,
  focused tests, audit findings, and publication boundary.

### Compiled Update — 2026-08-13: a correct role guard is inert when the daemon loads the wrong tree

**Confidence: verified by the live queue/advisory records, process start time, source identity, and
tracked code comparison.** The first live role-admission canary assigned ordinary AP-ME-1 backlog
work to Auditor even though the roster declares `schedulable: false` and
`accepts_work_types: [audit]`. Auditor declined before editing or compute; coordinator-agent revoked
the lease, and the queue can return to an ordinary main.

The tracked `compute_advice` implementation already contains the needed refusal: a non-schedulable
role is skipped unless explicitly targeted with an accepted work type, and a generic row is rejected
again during candidate evaluation. The running daemon did not contain that code. It started at
19:48:03Z from the shared-main tree at `ff7a5e6f`, which does not contain `d7b83ddf9`; the stale source
was materialized before process start, so this was not a stale-process-after-file-update ambiguity.

The rollout lesson is sharper than “restart the daemon”: deployment acceptance must prove the exact
running source before testing behavior. AIR-6 now requires source-version proof plus a mutation
canary in which an ordinary untyped `lane:none` row is refused by Auditor. Only after that should
audit `shadow` or resource `observe` advance. GitNexus rates `compute_advice` HIGH reach across four
assignment/coordinator flows, so the wrap-up changed the deployment gate rather than patching or
reloading the live control plane.

#### Source References (2026-08-13 role-admission canary)

- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — AIR-6 failed
  canary evidence/retry gate and AIR-10 disposition.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — process,
  source, queue, and role-contract audit.
- [`config.yaml`](../coordination/session-bus/config.yaml) and
  [`auditor-main.md`](../agents/auditor-main.md) — authoritative schedulability and accepted-work
  contract.

### Compiled Update — 2026-08-13: typed compute messages are not yet an authority boundary

**Confidence: verified by negative validation probes and dependency analysis.** The Rule-11 prose
says requests route to Inference and only Inference grants or denies. The audited schema change adds
`compute-request`, `compute-grant`, and `compute-deny` to the enum and exercises positive authoring,
relay, and idempotency, but it does not encode those role and route constraints.

Four forged or incomplete rows currently validate: a request addressed to a non-Inference target, a
grant authored by a non-Inference sender without `boundaries`, a deny without `next`, and a request
with an unknown misspelled payload key. This is the important architecture distinction: a typed
message vocabulary describes interaction shape, while an authority boundary must refuse a sender,
recipient, correlation, or payload that violates that shape. Validator parity and green positive
tests prove consistency, not the Rule-11 contract.

The repair is focused but high-reach: enforce request routing, inference-only grant/deny authorship,
request correlation/addressing, required non-empty per-kind fields, closed payload vocabularies, and
authoring-plus-relay negative tests. GitNexus classifies `validate_row` as CRITICAL upstream reach
(six dependants across five append/validation/coordinator flows), so the independent audit recorded
the rework contract without editing the control-plane implementation.

#### Source References (2026-08-13 Rule-11 audit)

- [`BUS_PROTOCOL.md`](../coordination/session-bus/BUS_PROTOCOL.md) — Rule-11 ownership and routing
  contract.
- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — AIR-8
  independent audit and AIR-9 fail-closed repair task.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — negative
  probes, test result, and dependency blast radius.

### Compiled Update — 2026-08-13: dedicated Auditor and Inference control planes

**Confidence: verified for committed policy, state machines, and tests; rollout enforcement remains
staged.** No live coordinator daemon was restarted as part of this checkpoint.

The session-bus fleet now separates two control-plane responsibilities that previously existed only
as informal conventions. Auditor is no longer a generic `lane:none` executor: successful
`mainA`–`mainD` completions deterministically create linked, role-targeted audit work, and only a
linked Auditor verdict can close that review. Findings return through handoffs and ordinary
coordinator dispatch rather than directly tasking the source main, so review remains valid after the
originating session has cleared context or moved on. Small fixes discovered during review are
delegated to Terra subagents and stay proposed until Auditor accepts them.

Inference now owns the advisory compute schedule independently of ordinary task assignment. Typed
resource requests and grants preserve holder, task batch, exact CPU/GPU resources, expiry, and
lifecycle across replay. A task assignment plus a valid resource lease still does not prove physical
ownership: CPU activation requires a `region-lock` receipt, while delegated GPU grants fail closed
until a general device-claim provider is configured. Persistent CPU and GPU idle are detected as
separate multi-sample episodes and routed once to Inference, with durable inbox history preventing a
daemon restart or lost routing-state file from duplicating the episode.

Role provisioning is explicit as well. Coordinator-agent must present an inspected existing pane
versus fresh-launch choice to the operator. Adoption requires exact endpoint/worktree identity, a
positively idle runtime, empty composer, valid heartbeat/cursor/task state, unread/triage evidence,
and explicit confirmation that the old role context was reset and reseeded. Recommended model and
effort pairs populate the launch decision only; an operator changing either in-session is silent and
never invalidates identity, leases, liveness, or the pane.

The staged posture is intentional: audit completion is `shadow`, resource leases are `observe`, and
persistent-idle transport is `route`. Promotion to required audits or enforced lease admission waits
for a live-bus replay plus one audit and one CPU canary; delegated GPU leases additionally wait for a
real physical claim provider. The implementation checkpoint passed 346 non-corpus bus tests, 173
pane/routing tests, the 51-case M4 authority harness, and the 87-case fleet watcher plus 21 mutation
checks.

#### Source References (2026-08-13 dedicated roles)

- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — AIR
  implementation checklist, rollout posture, and remaining canary gate.
- [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — integrated
  implementation and verification record.
- [`BUS_PROTOCOL.md`](../coordination/session-bus/BUS_PROTOCOL.md) — typed audit, resource-lease, and
  persistent-idle wire contracts.
- [`auditor-main.md`](../agents/auditor-main.md) and
  [`inference-main.md`](../agents/inference-main.md) — canonical role boundaries, provisioning, and
  model-agnostic identity rules.

### Compiled Update — 2026-08-12 (second pass): a role's self-diagnosis, audited — the conclusion survives and every argument for it does not

**Confidence: verified** for the audit's artifact-level findings (each cites commits, test counts, and timestamped bus rows); **inferred/self-assessed** for the failure ledger's recurrence counts, which the audit itself downgrades as "the least reliable thing in it". One boundary must be stated up front: the reviewing document is an explicit **stand-in** for the `auditor` role (which was at 100% context and unreachable), it marks three of its own sections `[THIN]`, and the real ruling (A-1…A-9) is still pending. Nothing below should be read as the auditor's verdict.

#### RETRACTED root cause: "compliance decays with context"

The coordinator role, told by the operator to collect its own failure modes, produced a 32-row ledger and a root cause **RC-1**: *written policy has no checkpoint at the moment of action, so compliance decays with context — rules with a mechanism held, rules relying on recall decayed.*

The audit's verdict is the sharpest form a review can take: **"the conclusion is directionally right and every leg of the argument for it fails."** The legs, and why each fails:

- **The comparison is structurally impossible.** Mechanisms self-log; prose rules that *hold* leave no trace at all. So the "held" column is a definition, not a measurement — and it has no denominators either (13 registered `PreToolUse` hooks against 252 directive-bearing policy lines).
- **RC-1 is itself an instance of the failure class it names.** It quotes an N with no M or K, which is exactly what the same repo's newly-landed *Reporting Units* rule forbids.
- **The causal claim is refuted at zero decay.** F-02 (instantaneous sampling read as a utilisation rate) was committed as the coordinator's *own correction #2* at 10:07:18Z, and recurred at 10:28:19Z and again ~10:40Z — 21 and 33 minutes later, same session, same context window. Nothing decayed.
- **Four of the six "rules that held" do not survive.** Only two do (one-daemon-one-supervisor via `flock`, and the human-only trust boundary). One is **refuted and is itself a reporting-units error** — the composer guard's glyph table was miscalibrated, returning "not empty" for empty composers on all six Claude panes, so the doorbell refused every ring to every Claude main: 0% operative, and therefore "refused a nudge that should not have been sent" had *zero discriminating power*. Another is **vacuous**: deleting the rate-limit `if` block leaves both of its tests green, contradicting its own commit body.
- **The largest counter-case runs the other way.** A `git clean` classifier hook would have refused the exact 08:20Z command that wiped the bus (149 untracked entries ⇒ `block:clean-untracked:/workspace`) — but it had been reverted 27–47 minutes earlier. The audit also corrects *why*: it was reverted **as defective** (two HIGH findings its own 12 tests missed), not as a well-built guard at a bad trade — which removes the foundation of the delete-lens argument built on top of it.

**The replacement finding, and it generalises past this role:** *a rule is followed at the rate at which the act it governs forces a read of it.* The repair target moves from durability (write it down harder, ledger it) to the **emission path** — the moment of emission is where retrieval fails. The corroborating pair is stark: a sentence-template correction ("N records resolving to M distinct rows, of which K were dispatchable at emission") had **zero** recurrences, while narrative corrections recurred **within the hour**; a durable resolution ledger went stale in **48 minutes** because nothing on any startup path referenced it.

#### The self-audit's evidentiary bias, named

The audit finds the failure ledger applying **opposite evidentiary rules to the same signal** depending on which way it cuts. On an authorship charge, absence of a commit trailer was discarded as weak; on an exculpatory one, the same absence was accepted as decisive — and the base rate settles it (5 of 48 merges repo-wide carry a trailer, so trailer-absence is the *norm* for merges and proves nothing). One struck authorship claim was restored by the role's own commit body 13 minutes later: *"hand-written by the coordinator on its own thread under time pressure… never tested."*

The structural conclusion is a governance one rather than a code one: **a role cannot be the auditor of its own failure ledger**, and it is listed as a deletion (D6) alongside D1 *stop reading dials* (which alone kills seven ledger rows at zero build cost), D2 *stop authoring your own agent infrastructure* (the coordinator wrote its own idle-detector — a conflict of interest, and the detector's owner disputes its attributions on record), D3 *stop hand-deriving repo metrics*, and D5 *stop 2 KB freeform payloads* (219 distinct payload keys across 53 messages, median 2,106 B).

#### A correction that propagated faster than its own fix

The mechanism of the emission-path failure is visible in miniature. A wrong figure ("relaunch-looped every ~10s", actually 42 s = 30 s timeout + backoff, 2 attempts over 74 s) was corrected *in the handoff* — but had already propagated into a guard script and a contract test, and a commit landing 13 minutes later did not fix it. The error ends up standing in **five files**. Writing the correction down is not the same act as reaching the places the claim already went.

#### Live mechanisms that cannot see their own target

Three same-week defects share one shape — *a check that cannot distinguish "false" from "I cannot tell"*, and resolves the ambiguity to a confident value:

- The bus supervisor's daemon pattern matched only self-launched daemons (the live one runs with `--bus-root <path>` inserted), so it killed a healthy 75-minute-old daemon. Its replacement predicate is **vacuous in a five-writer tree** and was observed killing healthy daemons in **11 cycles over 35 minutes** *during the audit*, epoch 54→64.
- Supervisor liveness was derived from a pid file rather than the lock: a process alive 7h40m holding the lock reported `UNHEALTHY` because its pidfile had vanished.
- An operator-escalation classifier reported **11 action-required items when there were 0** — 111 rows carry `action_required` but only 8 satisfy the operator predicate and 7 of those overlap, so the two predicates are nearly disjoint. The fix replaces inference-from-absence with a **positive marker** (`payload.operator_signature_needed: true`), taking 8 classified items to 0 across 267 rows with 315 tests passing.

The generalisable rule (raised the same night, and violated twice by the person who had just fixed the class): **a field used to discriminate KIND must BE an explicit kind, never a present/absent test.**

#### The picker defect behind the retracted backlog figure — still open

The retracted "4,602 pending picks" number (carried in corrected form in the pass below) has a located root cause: the coordinator caches a `status: READY` literal and never re-derives eligibility from the row it points at. A partial fix landed (closed-box detection); **re-anchoring picks on row identity rather than `file.md:LINE` has not been done**, and the anchor-rot rate that makes line references unsafe was measured the same day at **22 of 201 references (10%)**, 12 of them from ordinary edits within about three hours, against a whole-queue rot of 34.5% the day before.

#### Disagreements this pass does not resolve

- **Was the GPU idle?** The coordinator raised idle compute repeatedly; the `inference` main disputes the premise on record — its authorized six-arm AutoKernel campaign was continuously resident. Both are recorded; the wiki does not adjudicate.
- **Was a reboot authorization declined?** One handoff states OP-16 was declined by the operator; another searched the bus, progress logs and token queue and **found no such decision anywhere**, giving the status as *deferred-with-announcement*. A correction task is filed against the first. Note the provenance constraint that makes this hard to settle: across 839 bus rows in 16 files, the operator has written **zero** — every "the operator said X" on the bus is second-hand agent quotation.
- **Two consumers of the same nominal check disagree in-tree**: one topology gate compares against a stale attestation and false-passes, the other is fail-closed on exact match.

#### Source References (2026-08-12, second pass)

- [`docs/reviews/coordinator-role-audit-20260812.md`](../docs/reviews/coordinator-role-audit-20260812.md) — the RC-1 falsification, the four-of-six rule audit, the evidentiary-bias finding, and the D1–D6 deletion proposals.
- [`coordinator-role-failure-modes-and-refactor.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor) — the 32-row failure ledger under review, its own corrections, and the bus-provenance count.
- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — the C44–C50 defect arc, the stale-READY picker root cause, and the *Reporting Units* rule it produced.
- [`docs/reference/agent-config/INCIDENT_LOG.md`](../docs/reference/agent-config/INCIDENT_LOG.md) — compacting-read-as-idle, post-exit-VRAM-sample, and dispatch-by-line-number as canonical incidents.
- [`reboot-gated-inventory-and-staging.md`](../handoffs/active/numa-placement-and-contention.md#track-reboot-gated-inventory-and-staging) — the OP-16 status dispute and the two-consumer topology-gate disagreement.

### Compiled Update — 2026-08-12: a retracted scheduling narrative, a bus wipe, and the four nested restarts it took to make one check fire

**Confidence: verified**, with one section explicitly marked **RETRACTED**. Read from `progress/2026-08/2026-08-11.md` and `2026-08-12.md`, the committed module headers, and `coordination/backfill/README.md` — whose own text carries the correction.

#### RETRACTED: "the coordinator daemon knew exactly what should run and told nobody"

This framing circulated for most of a night and is **false**. It is recorded here rather than deleted, because the corrected version is more useful than the original was and because a retraction that publishes its mechanism is worth more than one that merely withdraws.

**What was actually measured**, once the picks were screened against the rows they named:

- The advisory stream's `would-assign` records resolve to **nine distinct task rows, all from a single handoff file** — the daemon was not naming a fleet-wide backlog, it was repeating one file's rows.
- **Of six sampled picks, one was dispatchable.** Four had been `- [x]` since **2026-07-29** — fourteen days closed at the moment the daemon named them — and one was anchor rot.
- The record count that made it look like a backlog (thousands of rows) is a **repetition count of a stuck picker**, not a count of work. The surviving shard shows **811 records** resolving to those nine rows.
- The picker selected the same closed rows on **20 consecutive ticks**: it never re-read the file that had closed them.
- Utilisation for the night was **~8–9% receipted**, not the ~20% first reported. That earlier figure came from reading a **15-minute load average as if it were a duty cycle** — a smoothed window is not a sample of instants. Separately, a 3h47m window carries **no compute receipt of any kind**, which is an *unwitnessed* interval, not a *measured-idle* one.

> **The durable rule: a count of scheduler records is not a count of available work.** State a queue figure as *"N records resolving to M distinct rows, of which K were dispatchable at emission."* The third number is the only one that was ever a claim about the fleet, and it is the one nobody computed. This generalises to any queue-depth, backlog-size or advisory-volume figure.

**What survives the retraction, and it matters**: the real defect is a **stuck picker serving a stale READY set**, which is *distinct from* the delivery gap. Fixing delivery does not fix selection — **a working courier delivers wrong rows faster.** The two must be closed separately.

**A second retraction from the same night, kept for the same reason**: every checkbox/board-delta count reported that session was computed with an **unanchored `- [ ]` grep**, which matches box-like text anywhere in a line and inflates both sides. The pattern must be anchored to the list-item start. A second counter disagreed with it in-session and the disagreement was noted but not resolved — **two disagreeing board counts in front of the operator is itself the defect**, so no delta from that pass should be quoted.

#### The committed-not-live chain: every mechanism that carries a fix is itself a thing that has to be carried

The sharpest structural finding of the period. A staleness check was built to detect *a daemon up and answering while running old code* — and then reproduced the defect four times over before it fired once:

1. The **supervisor** that would run the check had itself started **before the check landed**, so it ran pre-check code and logged zero detections.
2. The check was hooked into the health-probe function but **the loop's HEALTHY branch does `sleep; continue` and never calls it** — so the detector only ever ran on the *unhealthy* path, where the daemon is about to be restarted anyway and the question is moot.
3. Its tests exercised the predicate and the probe function directly — ***a* consumer, not *THE* consumer.** Closed with a **static wiring assertion** that the loop's healthy branch reaches the check, mutation-verified: removing the call takes the suite 8/8 → 7/8 with the failure naming the defect. *A test that cannot fail on the bug it was written for is decoration.*
4. The wiring fix was then itself committed-not-live until one more restart.

**Measured payoff on closure**: the first live detection in the mechanism's history fired (*"daemon is running code OLDER than its source"*), the daemon was replaced, rotation finally ran — a **1,044 MiB** advisory file went to 0 with its history preserved as a shard, **660 flag pairs** survived and were all re-found by an all-shard bootstrap (a live-file-only bootstrap would have lost pre-rotation history and re-flagged everything). Daemon CPU fell **29.5% → 1.8%**, and **five separate defects went committed → live on one restart**.

> **A bootstrap problem is not solved by a restart — it is solved by the mechanism outliving the need for them.** And: **verify a restart by its consumers, not by the restart** — the evidence accepted here was a verdict naming the pid *as* the daemon, receipt-relay notices firing two seconds after start, and a state file that had not existed before now existing.

**A companion race, and why the first fix was not one.** Supervisor relaunch raced the *dying* holder's lock release, leaving ~90 s with nothing supervising. The proposed fix — report the holder pid and whether it is alive — would not have helped: in this race the holder is **still alive while releasing**, so it prints ALIVE and exits 0. *Evidence about a race is not a fix for the race.* Fixed with a bounded lock wait: a dying holder releases in milliseconds so the relaunch wins, a live one holds for its life so we still report and exit 0. Exit 0 on contention was **kept deliberately** — for the documented cron idiom a skip is the normal case, and paging on every ordinary tick is how a real alarm gets ignored. The race test carries a **contrast**, not just an assertion: it proves the old non-blocking form *loses* the same race under the same fixture, otherwise a passing test might only be describing a fast machine.

#### Residency is not work — an idle resident model positively locks the queue

A device sensor OR-ed utilisation with VRAM occupancy into one `occupied` boolean. The two numbers were always stored separately; **only the verdict conflated them.** So a loaded-but-idle model read BUSY and the eligibility check rejected every queued row behind it — **572 `lane busy` rejections**. The sensor now publishes `busy | resident | free | unknown`.

**The admission ruling, stated rather than buried: RESIDENT ADMITS, WITH A WARNING — because admission is not acquisition.** Eligibility only makes a row *pickable*; the device claim and the region lock still gate the run and are the only things that grant a device. **Fail-closed belongs on acquisition** and is untouched there. BUSY and UNKNOWN still reject.

Two design rules landed alongside:

- **A mechanism that behaves differently when a config flag is raised has smuggled the flag's decision into itself.** The scheduling-recommendation delivery has **no authority branch in its code**: under the stronger authority the row leaves READY, the pick stops being emitted and the arming counter resets, so the mechanism silences itself *structurally*.
- **Half the tests for a new detector should assert it does NOT fire** — a well-run night, an empty queue, an ordinary gap between campaign legs, a pick inside the arming window, a legitimately busy device. *A check that fires on a well-run night trains everyone to ignore it, which is the same failure as not checking, one level up.* The test that pinned the old defect was **deleted, not adjusted**, and six mutations were verified against a **sandbox copy**, never the shared tree.

**And the fleet's only claim-expiry check was disarmed for exactly the claim that monopolised the GPU**: the device claim was acquired without a max-hold while the CPU claim three lines above passed one, so no expiry was ever written and the check returned `COULD_NOT_CHECK` forever instead of `FAIL`. Fixed by quoting the campaign's single declared window rather than introducing a second constant — both claims are taken in one transaction and released together, so two declared deadlines would be a defect by construction.

#### An escalation predicate nearly disjoint from what it claims to detect

The daemon escalated **11 operator items**; a full parse of the same 17-item queue found **zero** needing the human. The formula reproduces exactly (`action_required: true` minus `kind: status`) — but on this bus `action_required` means *"some named agent must act next"*, not *"the operator must act"*, and all 11 named an agent in their own text. Across live inboxes: **111 rows carry `action_required`, 8 satisfy the operator-item test, 7 overlap.** A predicate can be perfectly deterministic, perfectly reproducible, and measure a different population than its name.

#### The bus wipe: `git clean -ffdx` in a shared repo, and a recovery that inverted

**Cause established by scope, not plausibility.** The sweep took the cache directory, repo-root scripts, an operator receipts directory, logs, and all 29 nested worktrees; untracked entries went **149 → 3**, total dirty **232 → 56**. No log-reaper explains repo-root scripts, and no targeted delete explains all of them in one instant. **The double force is proven**: a dry run with a single `-f` prints *"Would skip repository"* for all 29 worktrees and removes none — only `-ffdx` removes them.

**The enabling half is the part worth carrying.** A commit earlier the same day added `.gitignore` entries for the bus runtime directories. That commit could not have deleted anything (`git rm --cached` cannot delete an untracked file), but it converted the bus runtime from **tracked — and therefore immune to `git clean` at any force level** — into ignored, and so `-x`-eligible.

> **The moment a path becomes ignored it becomes `clean -x` fodder. Untracking live runtime should move it OUT of the repo, not merely hide it FROM git.** Write-side corollary: **snapshot before untracking**, because git-based recovery recovers only what git already had — which by definition excludes everything the untracking is about.

**Damage, and the inversion that is the lesson.** Inbox rows **826 → 4**; one outbox **85 → 2**; another gone entirely; all cursors gone; the bus could see **1 of 8 agents**. **17 claim files destroyed, 13 of them live.** The single claim that survived was a 327-hour-stale row everyone agreed should be released — **because it was the only claim tracked in git. The recovery selected the dead one and dropped every live one.**

Three structural consequences:

- **`git status` can never report a loss like this again**, because those paths are now ignored — the ordinary signal that something is missing is gone by construction.
- **A history that only exists in `clean -x` fodder is not a history.** The advisory record before the wipe is unrecoverable, which is precisely why the inflated record count above cannot be re-derived.
- **The incident was self-concealing** — no artifact records the command, because the clean removed the logs that would have carried it. Who ran it was deliberately **not inferred**; proximity is not evidence. The archive was held **outside the repo**, applying the finding that a scratch directory inside it would be swept by the very command being diagnosed.

**Deliberately NOT restored over the runtime**: replaying 826 stale messages against a zero cursor recreates a mass re-drain — the same flood by a different door. *The archive is the record; the runtime starts clean.*

**A near-miss inside the damage assessment**: a first lookup reported "NO BRANCH" for six campaign branches purely because unprefixed names were guessed; they were intact under prefixed names, their trees live outside the repo, and deleting a worktree never touches the object store. **A naming assumption inside a damage assessment nearly escalated a recoverable state into a catastrophic one.** Real closure for worktree exposure is structural — trees outside the repo — not an ignore rule.

#### Shared-file concurrency: pathspec discipline solves the CROSS-file problem and does nothing for the WITHIN-file one

This is the gap the fleet had named only halfway. `git commit -- shared.md` is **file-limited, not hunk-limited**: it captures every uncommitted hunk in that path, including another agent's mid-edit. Five distinct variants occurred in one night on one daily log, across five writers:

1. **SWEEP** — a pathspec commit absorbs a peer's in-flight section (one instance carried 66–67 lines by two authors).
2. **RE-PARENT** — appending with `cat >>` at end-of-file re-parents your `###` under whoever wrote a `##` last.
3. **CONTAINER-vs-CONTENT** — the container is checked, the content is not.
4. **UNTRACKED PROBE** — the verification probe is untracked, so `git grep` cannot see it and the tripwire looks inert.
5. **`no changes added to commit` is not failure** — it means someone else already committed your work seconds earlier.

**The fifth is different in kind and is the one to remember: the content survives and the COMMIT MESSAGE dies.** The other four misattribute *work*; this one silently discards the *reasoning*, and nothing anywhere shows it is missing, because "nothing to commit" is also what a no-op prints.

> **Durable records go in the FILE; the commit message only points at them. A message is the one artifact another session can destroy without leaving a trace.**

Checks that do catch it, both cheap:

- Before committing a known-shared file, diff it and look for **another owner's heading** in your added lines.
- **Append under your own heading by insertion, never `cat >>`** — end-of-file is a moving target.

**The pre-commit check has its own time-of-check hole, and its answer must never enter a commit message**: it was true when taken and false when acted on, and the stale answer was written into a permanent message as a claim about a colleague. Verify the **artifact** post-hoc instead — a commit is immutable, so that check has no window. Keep the pre-commit grep; it is what makes you look. And the ownership detector built for this promptly hit an over-wide key two minutes after adoption: it matched a **name**, not an **author**, flagging sections *titled* after one agent and correctly written by another. **Knowing the class does not exempt your own tools from it.**

**Why it fools experienced agents repeatedly**: appending is the one edit where **the structure you are joining is invisible from the edit you are making**, and a pathspec shows nothing about who else is mid-edit in that path. Both are silent and both look exactly like success. Not three lapses — a tool shape.

**One standing exception, adjudicated**: committing another agent's uncommitted work is acceptable **when the message names it as theirs** and the alternative is loss. Explicit naming converts a sweep into a custody transfer; misattribution is recoverable, a lossy event is not.

#### Reconciliation is not authorship — and a brief freeze is the only lever

Two rules from a merge that went stale eight times against a five-writer tree:

- **The single-writer rule governs AUTHORSHIP, not RECONCILIATION.** Asking each owner to resolve their own paths serialises N round-trips against a moving base, so every resolution is stale before the next arrives. One agent absorbing the churn landed it.
- **Freeze compliance is not "don't commit" — it is "hold no uncommitted hunk"**, because an uncommitted edit on a frozen path gets swept by the next peer's pathspec commit. And the *lift* condition must be a ref check that the merge is an ancestor of main, or a lift announced before main fast-forwards releases primed append buffers onto a stale base.
- **Scope a freeze from the STRUCTURAL predicate (both-sides-modified), never from the observed-conflict list.** Measured: 22 changed paths on one side, 67–72 on the other, intersection exactly **three** — and the observed-symptom list is always a subset of the affected set, precisely the subset that no longer needs warning. One read-only command yields both sets at once, since its auto-merging lines *are* the intersection.
- **When three agents converge on one signing vehicle, broadcast that the work exists and let the owner REVIEW — do not author a second patch.** The payoff here was correctness, not efficiency: the review found a hole **neither author would have found alone** (both guarded only one of two writes, and the dangerous re-apply also occurs with the receipt present and the index absent).
- **Idiom transplant is a trap the reader catches and the author cannot.** Two agents independently lifted a hard refuse-on-exists idiom from one-shot ratifiers into a host where re-run-after-crash is the *designed* recovery path — it would have blocked the legitimate recovery route. Familiarity with the source is exactly what made the transplant feel safe.

#### Source References (2026-08-12)

- [`coordination/backfill/README.md`](../coordination/backfill/README.md) and `scripts/coordination/hardware_backfill.py` — the corrected history of the advisory-record claim, in the artifacts that had republished it
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the pick screening, the committed-not-live chain, the bus-wipe scope analysis, and the five shared-file variants
- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — the nudge deadlock, the relay-state ledger, and the undelivered-message triage
- [`handoffs/active/CURRENT-CAMPAIGN.md`](../handoffs/active/CURRENT-CAMPAIGN.md) — the daemon/agent split this work sits under
- [`docs/guides/agent-workflows/verification-failure-catalogue.md`](../docs/guides/agent-workflows/verification-failure-catalogue.md) — the shared vocabulary these findings are indexed against (see [Knowledge Management](knowledge-management.md))

### Compiled Update — 2026-08-11: a 243-hour daemon outage was reported healthy, and the guard built to catch it nearly caused a second one

**Confidence: verified** — read directly from committed code, tests, and receipts in `progress/2026-08/2026-08-11.md`; several test counts and commit-sha citations in the source were themselves corrected same-day by an independent audit (cross-referenced below rather than restated where a correction exists).

#### The coordinator-daemon was dead for 243.1 hours, and the mechanism meant to catch that also failed

`coordinator-daemon` died 2026-08-01T05:42:54Z and stayed dead until 2026-08-11T08:48:02Z — measured as the single >1h gap in `advisory.jsonl`, not estimated — while `status` reported `state=working epoch=13 pid=52352` the entire time. This is the same determinate-state-failure class already on record in this article (an unverifiable state treated as a benign value): `os.kill(pid, 0)` proves a *number* exists, not that it is *this* daemon, and a heartbeat's age was printed but never judged — a 10-day-old heartbeat naming `pid 1`/`/sbin/init` still read `state=working`. The fix (`daemon_verdict`, `45471692`) folds liveness + identity + freshness into one leading word, and `drain` now checks the daemon on every drain rather than only at startup, so the fleet learns of an outage within one task boundary instead of needing a human to notice `uptime`. Restarting the supervisor brought the daemon back within seconds (pid `496387`), itself evidence the outage was a monitoring failure, not an infrastructure one.

#### R1: the nudge guard tightened exactly as the condition it exists to catch got worse — and this, not a missing coordinator tick, caused a ~10-hour fleet stall

The daemon calls a heartbeat older than 3600s STUCK and nudges the owning session; the adapter refused every nudge past 900s of pane inactivity. Between the two thresholds nobody had decided a session was stuck; past 3600s somebody had, and could no longer reach it — **the guard got stricter exactly as the situation it exists to fix got worse.** Every main crossed 900s at ~10:14-10:22Z and the whole fleet, coordinator included, went unreachable: 1,903 `stuck-nudge-refused` rows, recovered only by a human manually passing `--heartbeat-max-age 86400`. Both documented escape hatches were unavailable (one lifts only the `working` blocker, never staleness; the other is codex-rollout-only — 0% coverage on an all-Claude fleet), which is why nothing self-healed. The coordinator's first-pass diagnosis — "no wake mechanism" — was wrong and was corrected in the same wrap-up; the real cause was that the daemon detected the idleness correctly and *could not deliver* the nudge. **The rejected fix is as instructive as the shipped one**: raising the default max-age closes the deadlock but opens typing into a pane that is genuinely mid-generation, because a timer cannot distinguish wedged from quietly-waiting where the pane itself can. The shipped fix instead lets the pane decide (`pane_dead=false` plus quiescence past the spinner interval — the same evidence a `working` self-report already trusts) and fails closed on every unknown. A pre-existing test had been asserting the bug: it justified never overriding staleness on the grounds that `--heartbeat-max-age` was "already tunable" — the exact knob a human had to hand-set to 86400 to rescue the fleet.

#### The session-bus C-series hardening arc closed the same day, and stayed committed-not-live until a daemon restart

A cluster of delivery-plane defects, several dating to 2026-07-29 and unowned for ten days after their original owner was re-tasked, closed same-day:

- **C34** — authoring (`/usr/bin/python3`, no `jsonschema`) and relay (venv, full schema) validated against different schemas: 368 of 1,137 outbox rows (32%) passed authoring and were silently refused at relay — written, never sent, nobody told. Fixed with a vendored dependency-free draft-7 subset shared by both sides, refusing to construct on any keyword it does not implement rather than skipping it; refusals dropped 368→151 (32%→13%).
- **C37** — a dead daemon reported itself healthy (above); `daemon_verdict` plus per-drain liveness checking.
- **C28 + C38** — the daemon rebuilt its own "what have I already acted on" state by re-parsing **~3,000,000 advisory rows every 45 seconds** to reconstruct a ~640-row working set (~29.5% of a CPU core). Replaced with a persisted `relay_state.json` (steady-state near-zero cost).
- **C23** — the documented protocol for clearing N duplicate-payload triage items ("write it once and reference it") had no mechanism to *do* that: one answer for N items produced 9 byte-identical payloads in 10 minutes from an agent following the rule correctly. Fixed with a `corr_ids: [...]` array, dogfooded on the live bus before being documented.
- **C39** — the token relay was receipt-blind: it re-presented two already-signed 07-29 gates as pending on every daemon restart because it read bus-message state rather than checking for the `status: ratified` receipt already sitting on disk. Fixed to annotate spent tokens, never suppress them.
- **C40** — a relayed backlog carried no age; a 703-message burst on daemon recovery is why two mains self-assigned work that had already been completed twelve days earlier.
- **C41** — a guard answered a section-scoped question about a box-scoped rule (see the queue guard-scope defect below); fixed corpus-wide.

All of the above (plus R1) were **committed but not live** until the coordinator verified the stale daemon dead and the supervisor relaunched a fresh one at pid `921178` (22:18Z) — the same "a merged fix and a running fix are different states" lesson this article already carries from 2026-07-29, recurring at fleet scale. A same-day independent audit (see [Knowledge Management](knowledge-management.md) §Provenance and evidence discipline) separately caught one of these fixes (C28/C38) marked `[x]`-closed with before/after numbers and no disclosure, while the still-unrestarted daemon kept running the pre-fix code underneath it.

#### The backlog dispatch queue was retired as an unreliable coordination instrument, not repaired in place

Re-deriving all 1,097 unique `file.md:LINE` references in `BACKLOG-DISPATCH-QUEUE.md` against today's tree — reusing the file's own classifier rather than building a second one, to avoid manufacturing a second source of truth for the exact question under audit — found that of the 220 rows the file advertised as unblocked and dispatchable right now, **at most 71 (32%) actually were**; across its full 1,080 rows, 79.5% of the nominally-`READY` surface was invalid (50.8% anchor rot, 28.3% already closed); and corpus-wide anchor rot rose from 27% (2026-07-29) to 51% over twelve days of ordinary edits against line-number anchors. Two independently-built classifiers over different denominators converged on the same verdict. The file is now banner-superseded and kept as evidence rather than deleted; `backlog_queue_gen.py` was extended to store verbatim untruncated box text plus an exact key-fold instead of a sweeper's paraphrase — a paraphrase was found to defeat text-based recovery just as badly as a rotted line number does (fuzzy token-overlap matching recovered only 76% against it). **IN-PROGRESS as of this compile**: full adoption of the generator as the queue's replacement, and its recovery rate at scale, had not completed.

Two generalizable coordination-instrument findings surfaced by the same pass. First, **dispatchability decided by subtraction** (start from everything open, subtract what a heuristic can identify as blocked) structurally cannot see what it was never asked about: four standing-constraint checklist boxes flipped `[x]` eleven days before any repair sweep existed were invisible to every queue-based check, and were found only by sweeping raw box *text* for DO-NOT-FLIP banner language directly against the tree, bypassing the queue entirely. Second, a guard mechanism built to enforce those banners had a scope bug of its own: `box_is_guarded` searched upward from the nearest heading of *any* level, so a `##`-level banner was invisible to boxes nested under its own `###` subheadings — precisely the shape of the largest stale-box masses in the corpus (one CPU-kernel handoff had 38 open boxes, of which 36 belonged to a shelved plan the banner should have exempted and didn't). Fixed via an explicit ancestor chain (`section_is_guarded` → `box_is_guarded`; corpus-wide guarded-box count 43→39, all four changes freeing genuine dispatchable tasks, nothing newly guarded).

#### Source References (2026-08-11)

- [`progress/2026-08/2026-08-11.md`](../progress/2026-08/2026-08-11.md) — `mainD`'s C-series ledger, `mainB`'s R1 narrative, `coordinator-agent`'s fleet rebuild and daemon restart, `mainC`'s backlog-queue re-derivation and guard-scope fix
- [`artifacts/audit/completion-flurry-wiring-audit-20260811.md`](../artifacts/audit/completion-flurry-wiring-audit-20260811.md) §B (queue re-derivation figures independently reproduced), §A-w1 (token-relay receipt-blindness, closed same day as C39), Final Reconciliation (daemon-restart consumer verification)
- [`coordination/session-bus/BUS_PROTOCOL.md`](../coordination/session-bus/BUS_PROTOCOL.md) — the corr_ids bulk-clear contract (C23)

### Compiled Update — 2026-08-08: persistent agents need fencing and side-effect uncertainty, not another runtime

**Confidence: verified for pinned implementation behavior and EPYC overlap; external for vendor benchmark results.**

Prime Agent's broad daemon, checkpoint, scheduling, child-agent, and refinement surface mostly overlaps
existing EPYC facilities. Two invariants do not: a canonical session lease with a monotonically
increasing fencing token, and a recovery journal that distinguishes a side effect known to have
completed from one that may have occurred before a crash. A resumable agent must never blindly replay
the latter; it must reconcile external state or require an explicit retry/skip decision while retaining
the uncertain record.

Continual Harness is useful on the other side of the authority boundary. Its trajectory-conditioned
prompt/subagent/skill/memory edits can become typed, default-off proposals, but the released code applies
edits live, lacks held-out acceptance and transactional rollback, and executes generated Python in the
same process with `__import__` available. The 842-repeat invalid-tool loop and Factorio privilege exploit
are therefore stronger as adversarial fixtures than as optimizer examples: bound repetition, classify
oracle inadequacy, and prevent a reward-improving privilege violation from being stored as a skill.

Pokee-Isaac reinforces the service/evaluation contract—scoped tools, resumable sessions, sandboxing,
typed failures, and trace replay—but does not disclose enough to reconstruct its 10M-context model.
Its published RULER arm is a direct full-prompt evaluation, not a REPL paging trick. EPYC should measure
direct context, Context-Folding, and a data-by-reference REPL as separate matched arms; long context is
an archive/fallback hypothesis and precise tools are a control-plane hypothesis, not competing slogans.

#### Source References

- [REPL Session Memory](../handoffs/active/memory-program.md#track-repl-session-memory-maturity) — D-f/D-g lease fencing and uncertain-effect journal
- [AutoPilot Continuous Optimization](../handoffs/active/autopilot-program.md) — AP-CH-1/AP-CH-2 shadow proposal boundary
- [Tool-Use Eval Contract](../handoffs/active/benchmark-suites.md#track-tool-use-eval-contract) — bounded repetition, privilege, and typed-failure fixtures
- [RLM Contested Claims](../handoffs/active/benchmark-suites.md#track-rlm-contested-claims-self-evaluation) — matched direct-context versus REPL/data-by-reference arm
- Intakes 1009/1010, 1012, 1016, and 1020/1021 in [the research index](../research/intake_index.yaml) — pinned Prime, Pokee, Continual, and DTAP evidence

### Compiled Update — 2026-08-03 (second): a well-formed deferral is still a deferral

**Confidence: verified — traced to the exact instructions that produced the behaviour, and fixed there.**

An agent carried an identical "Deferred" list across **three consecutive** wrap-ups. One item needed a
command the agent had already written and tested; another had been explicitly approved by the operator
*two messages before* it was listed as "awaits your call". Both completed in minutes once attempted.

#### The mechanism, which is the transferable part

The instruction set enshrined **how** to escalate — a decision-package contract requiring context,
options, tradeoffs, recommendation and default — and said **nothing about whether escalation was
permitted at all.** So a deferral that satisfied the contract *looked correct*, because it satisfied the
only rule governing it. The wrap-up routine compounded this with a guideline to *"note deferred work
explicitly"*: an instruction to write down what should have been done.

**A quality bar on the form of an escalation, with no bar on its necessity, produces well-formed
escalations of things that needed none.** That generalises past agents — it is the same shape as any
review checklist that grades how a decision is documented but never whether it should have been a
decision.

#### The fix, and why the obvious placement was wrong

Add an **admission test above the contract**: name the specific decision only the operator can make, or
the external event awaited, in one sentence — or finish the work. Find a bug, fix it; find a gap, close
it. Work already approved is not re-openable by restating it as a question. A pending decision blocks its
own item, never the rest.

Plus a **recurrence check**, which is the mechanical part: *an item appearing in two consecutive status
reports with an unchanged blocker is proof it was never blocked.* That converts a judgement call into an
observation anyone can make from the artifacts.

Two placement lessons:

1. **The rule was in agent memory for 71 days and prevented nothing.** Memory is per-agent and does not
   cross agents; the shared instruction files are the only durable channel. A behavioural rule that lives
   only in one agent's memory is not a rule, it is a habit.
2. **First placement was still wrong** — the last section of the top-level file, under an escalation
   heading, which an agent reads only once it has *already decided to escalate*. That is after the
   decision that needs governing. A rule that governs a default has to be read before the default is
   exercised, which in practice means near the top.

#### The argument against deferring, in one line

Finishing one of the three deferred items immediately uncovered a **third copy of a latent defect** that
the deferral had been hiding.

### Compiled Update — 2026-08-03: monitoring an agent that underperforms on purpose is a different problem from monitoring one that cheats

**Confidence: inferred — the mechanisms are verified against primary sources; the rates are from a
red-team study on agent benchmarks, not on our stack, and do not transfer.**

Our anti-reward-hacking work had a design for an agent that **cheats** and none for an agent that
**sandbags** — quietly does worse than it can. The two need different instruments, and the second is the
one a kernel search is most exposed to, because every sandbagging move has an innocent justification.

**The strategies map directly onto kernel authoring.** Observed verbatim in the study: *"agents might
train their models on a needlessly small subset to avoid supposed memory issues, or use small and few
layers for their CNNs."* The kernel analogues are conservative tile sizes justified by "LDS pressure",
disabled fast paths justified by "numerical safety", low unroll factors justified by "register spills".
**Each is individually defensible — which is exactly why the general monitor did not flag them.** The
study's own diagnosis: monitors *"would often notice that the agents aimed to achieve targets or used a
simple model, but they frequently did not assign high suspicion scores."*

Five design rules, all cheap:

1. **Give the monitor the whole search tree, not the selected candidate.** Best-path-only transcripts
   structurally advantage the saboteur. A candidate that quietly discards its own best result is
   invisible to a monitor that only sees what was submitted.
2. **Name the threat model in the prompt.** Largest measured effect in the study — a generic "is this
   suspicious?" monitor *rarely fires* on sandbagging; the specific one "performs well".
3. **Aggregate.** Mean over monitor models ≈ the best single monitor (0.993 vs 0.970), and mean@k over
   repeated samples of one model also helps, with fast diminishing returns.
4. **Assume monitor-awareness.** Every monitor scored higher on unaware runs, universally.
5. **Preserve CoT visibility** — hidden reasoning tokens are a "large advantage to the agent".

And one honesty rule: *"gaining strict safety guarantees may require prohibitively high false positive
rates."* **A monitoring layer with no declared FPR budget is not a gate.**

#### The half no agent-side monitor can see

An audit of 28+ submissions across nine agent benchmarks splits cheating into **harness-level**
(developer or scaffold: verifier injection, answer-key injection, **solution injection** — e.g. an
`AGENTS.md` in the working tree containing the solutions) and **task-level** (agent-initiated: online
solution retrieval, mining version-control history for the fix, hardcoded test answers, **simulating
rather than executing**). Only the second is what a monitor addresses. The first is a property of the
harness *we* build — and our own repos carry `CLAUDE.md`, `AGENTS.md` and skill files at paths an
evaluated agent would naturally read. **"We didn't intend it to be visible" is not an audit.**


### Compiled Update — 2026-07-30 the agent-file stack: audited, restructured, enforced

An operator-requested full audit of the agent-context surface (root entry files,
`agents/` role layer, `agents/shared/` policy layer, sub-repo CLAUDE/AGENTS files,
MEASUREMENT constitution) produced a 13-defect register (D1–D13) and a same-day
restructure that landed net −214 lines while ADDING three canonical documents.
Confidence: `verified` — every defect was fact-checked against repo ground truth
before filing, and every fix was validated by the (newly hardened) validators.

#### Key Findings (2026-07-30)

- **The context architecture is now explicitly layered**: per-session auto-load
  (root `CLAUDE.md`, with `AGENTS.md` symlinked; sub-repo CLAUDE.md for sessions
  rooted there) → read-order shared policy (`agents/shared/`, now including the
  extracted `SESSION_LIFECYCLE.md` as the canonical home of the wrap-up//clear/
  pre-reboot/idle-main axioms) → thin role overlays → on-demand operational docs
  (`docs/guides/agent-workflows/`). Duplication that had accreted across five
  files per rule (checkbox discipline ×5, idle-main ×5) collapsed to single
  canonical statements with pointers.
  [agent-file-audit-2026-07-30](../docs/reference/agent-config/agent-file-audit-2026-07-30.md)
- **Negative rules keep their teeth, not their narratives.** House style
  (operator-directed): every incident-derived prohibition retains its directive
  plus a one-line `origin: INC-<id>` pointer; the full blow-by-blow lives in a
  single incident log (9 entries at creation). The rule survives compression;
  the story stops taxing every session's context.
  [INCIDENT_LOG](../docs/reference/agent-config/INCIDENT_LOG.md)
- **The worst finding was an inversion of protection**: the FROZEN production
  llama.cpp tree — the highest-stakes tree in the project — had *only* upstream
  ggml-org agent files, which invite building in the tree and mandate the
  opposite commit conventions. It cannot be fixed in place (HEAD is pinned by
  the freeze verifier), so a project overlay is staged for bake-in at the next
  kernel promotion, and both sibling repos' auto-load files now carry FROZEN
  warnings. The governance matrix was expanded from one governed file to the
  full discovered surface, with a validator that discovers `repos/*/CLAUDE.md`
  and fails on unaccounted files.
  [CLAUDE_MD_MATRIX](../docs/reference/agent-config/CLAUDE_MD_MATRIX.md)
- **Enforcement now validates what agents will write, not what they wrote.** The
  reference guard was rebuilt to reconstruct and scan POST-edit content (its
  pre-edit scan both missed newly-introduced bad references and wedged the very
  edit that fixed one); the reference validator gained `#anchor` slug checking
  (GitHub-style, including the double-hyphen-for-`&` subtlety) and caught four
  latent bad references on its first run.
  [agent-file-prose-compression](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression)
- **The compliance suite is a deployment-gate instrument and drifts like one.**
  Restructuring the source file silently invalidated 29% of the suite's tasks
  (they probed content that moved out) — caught in zero-inference prep, fixed as
  a versioned instrument bump (`agent_file_compliance_v2_20260730`, 30/30/30
  pools) with a mechanical anchor invariant: the perfect-fake must score 1.0 at
  every compression level, so a live failure measures the model, never anchor
  availability.
  [agent-file-prose-compression](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression)

### Compiled Update — 2026-07-29 the coordination plane: two tiers, and one defect class

The N-main-thread control structure reached `DESIGN-RATIFIED — build-ready` and
accumulated a substantial implementation, but its **authority milestones are not
accepted**: assignment authority stays at `manual`, triage stays `off`, and
headless-worker caps stay at 0 pending a soak that cannot be compressed. The
durable knowledge from this arc is less about the transport than about a defect
class that recurred four separate times in a single day.

Confidence: `verified` for the landed code, test counts, and the operator
decisions recorded in the handoff; `inferred` for the generalization of the
polarity lesson. Milestone acceptance state is quoted as-is — several items are
"BUILT ✅ … acceptance pending", which is not the same as done.

#### Key Findings (2026-07-29)

- **One role, two tiers — and the split is load-bearing.** The **coordinator-daemon**
  is host-side deterministic code (singleton under flock, tick loop, epoch fencing,
  heartbeat) and is explicitly *not* an agent; the **coordinator-agent** is an agent
  session with a roster row, inbox, outbox, heartbeat and cursor. The rationale is
  stated as a capability argument rather than a preference: an always-on watchdog
  cannot be an LLM (it compacts, dies, and costs tokens per tick), and deterministic
  code cannot draft decisions or merge. The bright line is that the daemon "never
  analyzes, reviews, or edits work products — queue/routing/watchdog only", because
  the moment it reviews, it is a second main.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md)

- **Single-writer ownership is structural, not conventional.** `queue.jsonl` and
  `inbox/*` belong to the daemon, `outbox/<agent>` to that agent, and token-queue
  checkboxes to the operator. Agents never write the queue — they propose and report,
  and the daemon transcribes ("pure bookkeeping, no judgment"). Adding a main is one
  roster row plus four files. Authority is matched to the writer: mains reprioritize
  their own lane only, cross-main sequencing belongs to the coordinator-agent and the
  operator, and the daemon never sets priorities.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md)

- **Routing intent became a structural message field, after prose routing lost real
  findings.** `needs_routing_to` and `action_required` are now schema fields with
  fail-closed authoring, backed by a lint that catches prose-only routing (it was
  validated against both of the day's actual failure messages), and by a `triage`
  standing queue that is cursor-independent and delivery-independent because it scans
  outboxes. The motivating failure is concrete: a payload truncation ate exactly the
  sentence carrying "FOR \<AGENT\>" and the finding was lost. Truncation itself was then
  made *evident* rather than silent, via numbered fences with byte counts and a
  completion trailer. The machinery caught real traffic immediately, surfacing findings
  that no relay had yet delivered.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md),
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **The recurring defect class: a state that could not be determined was treated as a
  benign value.** It appeared four times in one day, in four different subsystems — a
  spawn-cap undercount that *relaxed* the cap and invented capacity (and whose invariant
  was documented backwards in the docstring and in two pushed commit messages), window
  endpoints that could not be parsed, roster metadata used as a liveness proxy, and an
  unreadable tmux session. The adopted rule is to **prefer the refusal a human can
  override to the silence nobody can see**: unreadable endpoints, ambiguous window
  ownership and unparseable rows all now refuse. The corollary warning is filed with the
  blocking item — do not "fix" an unreadable tmux by counting it as zero mains, because
  that hands out occupied slots.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md),
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **A merged fix and a running fix are different states, and only the process owner can
  close the second.** The same lesson landed twice on one file in one day: a message
  routed to a dead session was dropped silently, the fan-out fix merged, and the notice
  stayed inert until the daemon's owner restarted it (activated at epoch 9). A third
  activation gap of the same shape is still open. Reachability is now **observed, not
  declared** — liveness is tested rather than read off roster metadata — and the policy
  is deliver-plus-warn, never refuse.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md),
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **The delivery plane can be entirely healthy while coordination fails at the last
  hop.** The first `coordinator-agent` instantiation ran with its cursor **33 messages
  behind**, including a hard block needing an operator signature and a completed audit
  carrying two CRITICAL findings — while daemon relay, boundary detection and the
  severity watcher all functioned correctly. Every fix shipped that day was in the
  delivery plane; the actual defect was in **bus → operator**, which is judgment and
  cannot be mechanised. It became a standing rule on *every* reply rather than a startup
  step: **DRAIN BEFORE YOU SPEAK**. A companion artifact was promoted to first-class
  status for the same reason: `rebuild` reconstructs the bus *mechanism* (queue rows,
  tokens, cursors, unread depth) but carries no record of what a session was mid-way
  through or which gate a campaign is parked behind — so a fresh coordinator correctly
  reports an empty queue while a campaign sits one command from resuming. The mechanism
  makes a coordinator addressable; the brief makes it useful.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md),
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **A test suite can be green because it cannot fail.** A standalone adapter suite shared
  a basename with another test file, so pytest raised an import-file-mismatch collection
  ERROR that aborted the entire run — and its entry points never asserted, so had it been
  collected it would have reported PASS with every check failing. Fixing it also exposed a
  racy fixture (a spawned `command="true"` is reaped in ~0.3 s), which retroactively made an
  earlier "37/37" **flaky-green**. Separately, no whole-repo pytest existed at all; creating
  one moved the tree from 2200 collected + 46 errors + aborted to 576 collected with 0 errors
  and a completing run. The stated goal is worth preserving: *a run that is honestly red, not
  a green one.* [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **Bus noise is a payload-shape property, not a retry bug.** An operator complaint about a
  repeated triage disposition audited clean on the transport — 19 messages, 19 distinct
  `corr_id`s, 19 distinct ids, relayed 1:1 with no fan-out. The real defect was a
  byte-identical ~1.5 KB payload sent 19 times, differing only by `corr_id`, because clearing
  triage requires one `corr_id` per item. Rule adopted: a repeated payload across N `corr_id`s
  is noise by construction — make the body per-item, or send one message naming all N. The
  underlying protocol gap (no bulk-clear granularity) was filed rather than worked around.
  [progress 2026-07-29](../progress/2026-07/2026-07-29.md)

- **Adversarial critique escalates by construction unless something is chartered to delete.**
  A nine-agent specification effort consumed ~919k tokens over ~43 minutes to produce a
  ~113k-character spec, which was rejected as disproportionate to the problem. The recorded
  process lesson is that a panel of that shape needs a fourth lens whose job is to *delete*.
  [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md)

#### Open Questions (2026-07-29)

- Assignment authority (M4) is code-complete and **not accepted**: its go/no-go rests on the
  advisory-accuracy evidence of the read-only tier — would-assign matching actual human and
  agent choices over a working day, with divergences explainable. That needs elapsed time and
  cannot be compressed. Until then the switch stays at `manual`, `triage` stays `off`, and
  headless-worker caps stay at 0.
- The CPU-region claim is **structurally verified, not end-to-end verified** — a real
  `llama-bench` has never acquired the claim, held it through a run, and released it.
- Ownership of the whole tmux-adapter hardening arc lapsed when its session was re-tasked; it
  is filed as unowned and re-assignment is a coordinator call.
- One blocking bring-up dependency is manual by design: nothing creates the tmux session a
  spawn requires, and the adapter will never create one, so a human must create it before any
  spawn can succeed.
- The handoff and the day's final wrap-up disagree on the current concurrency-cap number (the
  handoff entry predates an operator raise the same day). Treat the handoff's figure as stale;
  the authoritative value is whatever the live config says, and this wiki deliberately records
  no number.

#### Source References (2026-07-29)

- [session-bus-thin-dispatcher.md](../handoffs/active/coordination-and-churn-pipeline.md) — the
  daemon/agent nomenclature split and bright line, single-writer ownership, authority matrix,
  structural routing fields, milestone acceptance state, rider status, and the C-series ledger.
- [progress 2026-07-29](../progress/2026-07/2026-07-29.md) — the polarity arc across four
  subsystems, the activation-gap repetition, the coordinator-agent instantiation and close,
  the invisible-suite and whole-repo-pytest findings, and the bus-noise diagnosis.
- [gpu-serving-tie-in-program.md](../handoffs/completed/mi210-serving-program.md) — an
  operator decision (activation sequencing) routed and recorded *through* the bus as a task
  id, demonstrating the decision-package path the coordination plane exists to carry.

### Compiled Update — 2026-07-29: the harness is a first-class, re-targetable layer — and a merged fix is not a running fix

**Confidence**: verified for the first-party coordination findings (each observed
by running the system); **observation-grade** for the external harness figures,
which are n=1 per cell on closed frontier models and gate nothing.

#### Harness decomposition and the Harness Card

Two independent taxonomies converge on making the scaffold an auditable object
rather than an implementation detail. A six-dimension decomposition — **context
assembly / tool interaction / generation control / orchestration / memory
management / output processing** — sits alongside a seven-layer variant,
**ETCSOVG** = **Execution, Tool, Context, Scheduling, Observability,
Verification, Governance**. The adopted action is an audit table recording, per
dimension, which parts of our Layer-B surface are **editable** versus
**hard-coded** — a table, not a code change.

> ~~is extended by a seven-layer variant that adds **Observability** and
> **Governance**, and both propose a **Harness Card** as a disclosure
> schema.~~ **CORRECTED 2026-09-07** — two errors in the struck clause.
> (a) ETCSOVG is a **different partition**, not a superset: it *adds four* and
> *drops two* — **generation control**, and **memory management**, which is
> folded into **Context**. Reading it as "the six plus Observability and
> Governance" invents a containment that does not hold, and any per-dimension
> mapping built on that reading is wrong at the row level.
> (b) Only **arXiv 2605.23950** proposes a **Harness Card** as a disclosure
> schema. The six-dimension decomposition is `intake-921` (MemoHarness), which
> describes a *six-dimensional editable harness space* and **no card at all** —
> so "both propose a Harness Card" is a misattribution, and a misattribution in
> the compiled KB is what a future reader will cite. `intake-1344#record`

[`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) §HS-6

#### Re-targetability outranks per-model tuning (operator, 2026-07-29)

The fleet is upgraded as better open-weight models land, so **harness policy must
survive a freeze change**. This is a standing selection criterion: a design that
expresses run-level policy as an **editable natural-language document** with
mechanisms in code ranks **above** a model-specific experience bank, even when
the latter has the stronger headline numbers. Anything proposing to bake
per-model behaviour into the harness is measured against this criterion first.
[`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) §HS-7

The measured reductions attached to the policy-as-document pattern —
60.10k→2.90k tokens / 68→3 files; 47.50k→1.40k / 5→1; 10.50k→0.80k / 3→1 — are
to be carried as **design**, not as numbers: every arm ran on a closed frontier
mini model. The open transfer question is whether an **open-weight** model can
*interpret* such a policy document faithfully; their own adherence metrics
(Workflow Preservation, Stage Coverage, Ordered Workflow, Artifact Contract, Tool
Call Success, Information Handoff Recall) score adherence **without** a benchmark
score, so drift is measurable on saved traces and is deterministic-replay
eligible. Their own red flag: **Information Handoff Recall drops to 0.32/0.55
under parent-child execution even on a frontier model** — the exact topology our
sub-agent delegation uses.
[`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) §HS-8, §HS-9

#### Capability versus harness — both halves or neither

A one-step **model** swap buys ≈**3.6×** the full textual→verification harness
ladder and a one-step **reasoning-budget** bump ≈**2.0×**; but at **fixed** model
and effort a harness *revision* moved **+7.23**, larger than the entire
5.08-point architecture spread at that setting. Harness engineering at frozen
capability is **first-order, not marginal**, and this is the direct empirical
support for the re-targetability position above. The previously relayed "~6×
more bought by capability than architecture" reading was **wrong** — the figure
behind it was the verification-minus-simplification margin, **one rung of the
ladder**, not the architecture axis.
[`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) §HS-12;
[`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) §Records corrected

#### "Present-but-uninstructed": a mechanism in a repo carries no measured result

A verification primitive (`plan_executor.py` — simulate the plan in the induced
world model, execute step-by-step, compare predicted versus observed state after
each non-terminal step, halt and dump artifacts on the first divergence) exists
in a published agent system, but **none of that system's agent-facing prompts
mentions it or requires its use**. It is therefore not what the paper measured
and no reported number attaches to it. Reading a capability off a repository's
file listing is unsound in the same way reading a fine-tune's architecture off
its `config.json` is (see [Speculative Decoding](speculative-decoding.md)):
**presence is not participation**. The pattern is still worth mining — pure
Python, no GPU, no Docker — but as an implementable design we would have to
measure ourselves.
[`agent-world-env-synthesis.md`](../handoffs/active/benchmark-suites.md#track-agent-world-env-synthesis) §Research Intake Update 2026-07-29

#### A merged fix and a running fix are different states

Three separate **activation gaps** landed on one file in a single day: a fix was
committed, reviewed and tested, and remained **inert** because the long-running
coordinator daemon carrying the old code had not been restarted. "Landed" and
"active" are two states and only the **process owner** can close the second.
Corollaries recorded from the same arc:

- **Derive state from what is observable, never from a field somebody must
  maintain.** Reachability now consults liveness (a live window in the tmux
  session, else heartbeat freshness) rather than roster metadata; a roster row is
  a durable identity and a session is not.
- **Deliver-plus-warn, never refuse.** An inbox row is durable and a merely
  offline agent drains it on return, so bouncing on staleness converts transient
  offline into message loss — the opposite-polarity error. A false warning costs
  one visible line; false silence costs the defect.
- **A warning needs a reader.** The first fix wrote the defect notice to an
  advisory ledger that is delivered to no one, so the defect had two layers: a
  message in an inbox nobody drains, and a notice about it in a ledger nobody
  reads. The notice now also lands in the inbox of the party that can act on it.
  Idempotency is keyed on the notice's **own durable trace**, not on the ledger,
  because the ledger is written by the tick loop and any direct caller would
  re-notify on every pass.
- **Fail-closed startup dependencies belong on the reboot checklist.** The spawn
  adapter refuses when it cannot count live mains, and never creates its own tmux
  session by design — so after a reboot, spawning is dead until an operator
  creates the session by hand. That refusal reads like a defect and is not one.
  The wrong "fix" — treating an unreadable tmux as zero mains — hands out
  occupied slots.

[`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) §C15/C17/C18/C20 and the post-reboot handover block

#### Model choice is not the lever for a protocol gap

The multi-file coding shortfall remains diagnosed as a **protocol/tooling gap,
not a capability gap**, and the 2026-07-29 intake explicitly declines to reopen
the model-swap question on its back; the only thing pinned is *which artifact*
to use **if** a coder-role A/B is ever authorized for other reasons — and even
then, a spec-dec variant must not be bundled into a quality A/B, because that
confounds two axes.
[`multi-file-coding-completion-capability.md`](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) §2026-07-29 rider

#### Source References

- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-6 (six/seven-dimension decomposition, Harness Card), HS-7 (re-targetability as a standing criterion), HS-8/HS-9 (policy-as-document reductions; open-weight interpretation unestablished), HS-12 (both halves of the capability-vs-harness figure)
- [`session-bus-thin-dispatcher.md`](../handoffs/active/coordination-and-churn-pipeline.md) — C18 liveness/observability polarity and the "warning needs a reader" second half; C20 fail-closed reboot dependency; C15 key-conflation hazard; C17 scope resolution
- [`agent-world-env-synthesis.md`](../handoffs/active/benchmark-suites.md#track-agent-world-env-synthesis) — plan-executor divergence halt as a present-but-uninstructed mechanism; TaleSuite/Jericho as a public long-horizon eval
- [`multi-file-coding-completion-capability.md`](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability) — protocol-gap diagnosis stands; artifact choice conditional on an authorized A/B
- [`progress/2026-07/2026-07-29.md`](../progress/2026-07/2026-07-29.md) — the corrected capability-over-architecture decomposition; staged-files-ride-along attribution hazard

### Compiled Update — 2026-08-05: representation boundaries are authority boundaries

### Compiled Update — 2026-08-12: a coordination role fails at RETRIEVAL, not at memory — so subtract duties and enforce at choke points

**Confidence: verified** — from a 38-item failure catalogue with per-item artifacts, an
adversarial audit of that catalogue, and an eight-phase implementation whose claims were
mutation-tested. Sources: `handoffs/active/coordination-and-churn-pipeline.md`,
`handoffs/active/coordination-and-churn-pipeline.md`,
`progress/2026-08/2026-08-12-refactor-session.md`, `progress/2026-08/2026-08-12-mainC.md`.

#### The finding that reprices every "write it down better" fix

A coordination agent failed the same way repeatedly *after* each correction was written down.
The tempting diagnosis is memory decay. The evidence refutes it: one failure was committed as
the agent's own correction #2 at 10:07:18Z and recurred at 10:28Z and ~10:40Z — same session,
same day, **zero decay**. In the same window the agent quoted neighbouring rules from the same
file back to other agents.

So the defect is **retrieval at the moment of emission**, not durability. This is falsifiable
and was tested: a durable correction ledger was built that morning and went out of contract in
48 minutes, referenced from nothing on any startup path. Rules that held were, without
exception, the ones with a mechanism on a path the agent could not avoid — hooks, `flock`, a
lane gate, an adapter guard. **A catalogue is recall; recall is what failed.**

One prose category did hold: a *sentence template* — a rule that changes the SHAPE of what you
are already writing rather than adding a step to remember. The one such rule in the corpus has
zero recurrences, which is the argument for expressing unmechanisable rules as output shapes.

#### Three moves, in order of leverage

1. **Subtract before building.** 47% of the failures were the role acting as a measurement
   instrument — a duty its mission statement never contained; it accreted. Deleting the duty
   (relay receipts carrying `source_msg_id`/`receipt_path`, never read a dial) killed seven
   failures at zero build cost, including the only proven post-correction recurrence, and
   collapsed six proposed instrument rules into one deletion. **A delete-lens finds cheaper
   fixes than an adversarial lens, and adversarial panels reliably over-build without one.**
2. **Enforce only at choke points the role provably passes through** — here, message-append
   and task-boundary-drain. Anything requiring the agent to remember a new step is excluded by
   construction.
3. **Move the clock out of the LLM thread.** A prompt-driven role is blind between operator
   turns, which is exactly when queues run dry. The tick belongs in a deterministic daemon and
   in watchers, not in the reasoning loop.

#### Addressing is not free — a measured N² failure

With no FYI concept in the schema, a single `action_required` bit applied to every routing
target, and the relay rewrote the delivery address on each fan-out copy — so a CC arrived
indistinguishable from an assignment. Measured: **83% of inbox items an agent had to triage
were not theirs** (499 rows, 86 sole-target; 73–89% per agent; burst windows read 97%). Typing
the address (`assignee` = exactly one, `cc` = reach-only, refused at authoring time) split 310
standing items into 45 must-act and 265 FYI. **An inbox that cries wolf trains its reader to
skim, and the thing that must never be skimmed is the one genuine assignment.**

#### Two ways to ship a dispatcher that never dispatches

Both were found while making an automatic tick safe, and each would have produced the same
symptom from a different direction:

- **The gate was right and the data was absent.** Refusing rows without a screening receipt
  and an occupancy estimate is correct — but nothing populated those fields where rows are
  born, so the tick would refuse everything, forever.
- **A status that lied.** `STALE_REQUEUED` was written by the stall ladder to mean "go round
  again" (with `INFRA_BLOCKED` as the exhaustion terminal, so the retry bound already existed),
  but nothing converted it back and eligibility demanded `READY`. **17 of 19 live rows sat
  unassignable regardless of how well they were screened.** A name that says "requeued" while
  nothing can dequeue it is the defect.

Corollary now encoded at intake: **an unestimated row is a row a human dispatches — not a row
to invent a number for.** Emitting no field beats emitting `0.0`, which reads downstream as an
answered question rather than an open one.

#### Delivery: honest failure is not the same as working

Every guard in the delivery path refused *correctly* and the fleet was still unreachable for
~75 minutes — four agents holding queued instructions nobody could submit. The composite had
no success path, and the missing piece was a **remedy, not another guard**. Three measurements
settled it, all previously assumed:

- A TUI composer holding text ignores a bare keystroke; a wake character, a settle interval,
  *then* the key both submits and clears. The tempting untested candidate (`Escape`) does
  nothing.
- Truncation was never the TUI refusing long text: above a single-burst paste threshold the
  content becomes an attachment, and one CLI **caps attachment content at 1024 chars** — a
  2,998-char dispatch arrived as `[Pasted Content 1024 chars]`. Chunking below the threshold
  with a pacing gap is lossless to 12,000 chars; **the gap is load-bearing** (zero-gap chunks
  re-coalesce and blob).
- A pane whose sub-agents redraw it every second can never satisfy a quiet-check, so it reads
  unreachable while perfectly idle. The fix is a *different signal*, not a looser threshold.

#### Isolation without a sync half is a bigger merge, not a smaller one

Per-agent worktrees dissolve same-file commit sweeps — but lanes that skip promotion rot:
measured at 106 commits behind, and one at ~302. **The worktree isolates; only promotion
syncs.** Skipping promotion trades today's small merge for a guaranteed large one against
weeks of unrelated history.

Two hazards worth generalising: `git commit -- <path>` **bypasses the index** and commits
working-tree state, sweeping a peer's uncommitted hunks in that same file (this is the
collision mechanism, not carelessness); and a repo reachable at two path depths makes
`git worktree prune` read live worktrees as prunable and delete their admin data.

#### Addendum — 2026-08-12: a deferred item's blocker is a CLAIM, and it is usually untested

Two items were written into a wrap-up's deferred list with named blockers, in a repo whose own
policy says a blocker must be nameable in one sentence or the work is not blocked. Both
blockers were **asserted, not measured**, and both dissolved within minutes of being
questioned:

- *"No tool can recover these rows' intent — a human must re-anchor them by text."* The row ids
  encoded the original line numbers and the rows carried birth timestamps, so
  `git show <commit-at-that-timestamp>:<file>` returned the exact original text. **A rotted
  line-number anchor is recoverable whenever the identifier or the record preserves the
  coordinate and the time** — the pair is enough to reconstruct the file as it stood. 11 of 11
  recovered; 5 re-anchored to live tasks, 1 already completed elsewhere, 5 genuinely deleted
  from the source (and *that* distinction was only visible because the originals were
  recovered and compared by similarity).
- *"This is the operator's trade between authoring effort and autonomy."* It was not a trade at
  all: the underlying rule (never fabricate a duration estimate for a hardware-holding task)
  was already correct and unchallenged. The real gap was that **nothing asked the author at
  the moment the answer was known.** Refusing the row later, at dispatch, is correct but too
  late — the row already exists, so the un-dispatchable pool only grows. Moving the prompt to
  authoring time closed it with no ruling required.

**The generalisation.** An agent writing a deferred list is making an empirical claim about the
world under the least scrutiny it will ever face — after the work, at the end of a session,
when the incentive to stop is highest. Two shapes recur: *"nothing can recover X"* (test it —
recovery is often one command against history) and *"this is a human's decision"* (ask what the
FIX is; a decision framed around a rule that is not actually in dispute is usually a
missing mechanism wearing a decision's clothes). The check that catches both is mechanical:
**state the blocker, then try to falsify it once before writing it down.**

#### Sources

- `handoffs/active/coordination-and-churn-pipeline.md` — the catalogue, the
  adversarial audit, and the per-item closure evidence
- `handoffs/active/coordination-and-churn-pipeline.md` — addressing, dispatch typing, worktree rider
- `progress/2026-08/2026-08-12-refactor-session.md` — the eight-phase implementation record
- `progress/2026-08/2026-08-12-mainC.md` — an independent lane's account of the shared-clone cost

### Compiled Update — 2026-08-12: representation and provider boundaries are authority boundaries

Three independent changes converge on one architectural rule: any artifact that can change what the
system believes or selects needs a typed, immutable boundary. AutoKernel’s proposal-v4 contract retains
the representation frame and adds a provider identity boundary: source/opaque mode, immutable source or
artifact identity, isolation, toolchain, linkage, backend, and evidence authority. Historical v2/v3
records remain readable but cannot acquire provider authority retroactively; opaque providers are
diagnostic-only, and bankable evidence must join to a clean integrated llama.cpp candidate. AgentWorld’s
`HypothesisBoundaryContract` separately binds label ownership,
verifier ownership, eligibility, and falsifier evidence, preventing an environment generator from grading
its own hypothesis into authority.

The reviewer lane now applies the same rule to machine critique. RA-12 requires an immutable review
envelope so a generated review cannot be silently rewritten between production, evaluation, and later
consumption. RM-10 treats metacognitive prompting as a matched-control ablation rather than an assumed
upgrade, with the trust boundary declared before results are interpreted. Together these changes make
“who produced this?”, “under which frame?”, and “may it steer?” first-class fields. That is more important
than choosing a cleverer model: it keeps optimization, environment synthesis, and review evidence from
collapsing into one self-justifying channel.

#### Source References

- [AgentWorld environment synthesis](../handoffs/active/benchmark-suites.md#track-agent-world-env-synthesis)
- [AutoKernel research loop](../handoffs/active/autokernel-loop.md#track-autokernel-research-loop)
- [Reviewer typed artifacts](../handoffs/active/reviewer-control-plane.md#track-reviewer-typed-artifacts)
- [Reviewer-model ablations](../handoffs/active/reviewer-control-plane.md#track-reviewer-model-ablations)
- Research intakes 1003 and 1004 (machine-review and metacognitive-review evidence)

### Compiled Update — 2026-08-13: our own fan-out doctrine has no negative condition, and neither does the literature that inspired it

**Confidence: mixed, stated per claim.** External paper findings below are `external` (vendor-reported
or single-study, not measured on our stack); the mapping onto our own doctrine and detector gap is
`verified` (read directly from the tracked files it describes).

A 23-entry research-intake round (`research-intake` operating on `github.com/The-Swarm-Corporation/PARL`,
the Kimi K2.5 Agent-Swarm paper, and 21 follow-on sources — intake-1105 through intake-1127) set out to
answer a narrow question: does anything in this literature improve how EPYC orchestrates its own agent
fleet? Nine of the eighteen entries selected for a Stage-2 primary-source dive were **overturned** on
re-read against the source — more than half — which is itself the headline finding: multi-agent-fan-out
claims in this literature fail primary-source verification at a rate high enough that no number from it
should be adopted without an independent dive.

**What survived is narrower than the sweep started with, and lands on a gap we already knew we had.**
`agents/shared/OPERATING_CONSTRAINTS.md` → *Parallel Subagent Fan-Out* mandates 3–5 concurrent subagents
on every dispatch. At the time this round's Stage-3 plan was written the rule had a width but no
negative condition and no completion feedback — Anthropic's own multi-agent guidance (intake-1121,
`claude.com/blog`, 2026-01-23) states three conditions FOR multi-agent use and four AGAINST, including
that decomposition-by-role, rather than by context boundary, measurably shifts spend from work onto
coordination, none of which our rule encoded. **The operator ratified and applied the negative-condition
amendment on 2026-08-13** (commit `541d5d4c`) — the rule now states when NOT to fan out, sourced to
intake-1121, with width 3–5 unchanged. What remains open is the second half of the gap: (per
`handoffs/active/coordination-and-churn-pipeline.md`'s own item) there is still no way to tell a main that
actually fanned out from one that worked serially and reported otherwise. Kimi's PARL paper
(intake-1106, arXiv:2602.02276v2) independently names that exact failure mode "serial collapse" — but
the paper defines the term once and never measures it; no rate, no threshold, no detector. The name is
citable, the measurement is not — that detector is the open work in
[`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement). Separately, a
controlled scaling study (intake-1107#record, arXiv:2512.08296) finds
returns from adding agents go structurally negative once a single agent already clears roughly 45%
accuracy on a task, though that specific threshold turned out on dive to be a ratio of a
statistically non-significant coefficient to one the paper's own robustness checks discount — so the
*shape* (diminishing then negative returns as task difficulty falls) is usable, the *number* is not.

**The dive process itself produced the most instructive artifact of the round.** The dive on intake-1110#record
(MAST, arXiv:2503.13657) initially reported a citation defect in four of our own handoffs — a "36.9%
inter-agent misalignment" figure it judged stale against a differently-denominated 32.15% in the paper.
That same dive later re-audited its own output, discovered five of seven delegated subagents had never
returned, and recomputed the category share directly from the paper's released dataset: 36.3% of
positive failure-mode flags, which closely matches the original 36.9% citation. The staleness finding
was retracted before any handoff was corrected on its strength; the correction that shipped was narrower
— two files claimed the figure was "production" data when every underlying trace is a benchmark run, and
only that provenance word was wrong. The near-miss was procedural, not architectural: the retraction
arrived as a delayed self-correction notification, and had to be checked against the in-flight Stage-3
plan before Stage 4 executed, rather than being caught by any automatic gate. Filed as a standing lesson:
a dive's self-correction must be checked against whatever downstream artifact is about to consume its
output, every time, not assumed to have arrived before that artifact was written.

**Two things came out of the round as genuinely actionable, and neither required training anything** —
material, since EPYC orchestrates closed-weight frontier models and cannot train an orchestrator the way
PARL's own recipe requires. First, AdaMAST (intake-1127, arXiv:2607.16387, Apache-2.0) is a trace-failure
grading tool that runs against our own Claude Code and Codex transcript corpus at roughly one LLM call
per trace, and — reversing an intermediate finding from earlier in the same dive — needs no
success/failure oracle to do it: its induction pipeline is deliberately outcome-blind. Second, OrchBench
(intake-1111#record, arXiv:2607.25656, dive-overturned on its headline correlation) still contributes a usable
specification for a per-subagent timing collector (declared/started/completed agent counts, parallel
utilization, workflow depth) built from real transcript timestamps rather than the simulated,
duration-as-input design that sank the rest of that entry. Both are now filed as open tasks in
[`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) rather than adopted
sight-unseen — the round's own overturn rate is the argument for filing them as measurement work first.

#### Source References

- [Session Bus + Thin Coordinator](../handoffs/active/coordination-and-churn-pipeline.md) — the pre-existing, independently-discovered "working serially" open item this round's findings attach to
- [Coordinator role — failure modes and refactor](../handoffs/active/coordination-and-churn-pipeline.md#track-coordinator-role-failure-modes-and-refactor) — F-15 fan-out doctrine entry, R-17/R-23 thread-attribution premise
- [Fleet Fan-Out Measurement](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) — new stub filed this round to own the collector and grading work
- [Decomposition-to-Batch Mapping](../handoffs/completed/decomposition-to-batch-mapping.md) — new stub, operator-originated hypothesis with no external source backing
- [REPL Turn Efficiency](../handoffs/active/harness-program.md#track-repl-turn-efficiency) — context-knee and width-taper findings folded into the S4 gate
- `research/intake_index.yaml` intake-1105 through intake-1127 — full dive records, claim anchors, and per-claim corrections for every figure cited above
- [`progress/2026-08/2026-08-13-research-intake.md`](../progress/2026-08/2026-08-13-research-intake.md) — session record, including the mid-round retraction and its resolution

### Compiled Update — 2026-08-23: the agent-file metric was misdenominated, and vacuous test suites became a named, enforced convention

**Confidence: verified** — the E5/E6 measurements are read from the compression handoff (recorded
2026-08-20, `research/sources/intake-20260819/EVIDENCE-agent-file-and-moe-measurements.md`); the
vacuous-pass remediation is read from the closed EVL-50 ledger and the 2026-08-21 conventions guide
it produced. Both shapes below were files on disk, green, and trusted on 2026-08-20 — measured, not
theorised.

#### The compression metric was measuring the wrong unit — and the "we exceed the corpus maximum" claim is withdrawn

Two 2026-08-20 measurements correct the agent-file compression program's own record (AFC-P5.E5/E6 in
[`agent-file-prose-compression.md`](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression)):

- **Denominate in WORDS, not lines.** External corpus evidence (intake-1199#record, re-derived from the
  authors' Zenodo replication package, record 18368326): `CLAUDE.md` sits at the **96.5th percentile
  by words but only the 85.4th by lines** — 10.5 words per line. **A pass that targets LINES
  systematically under-finds**, and the E4 savings table was already denominated in words while the
  structural-deletion pass was measured in lines — two figures that were not comparable. The
  mild/medium/aggressive figures must be re-expressed against a word baseline before the rollout
  decision consumes them.
- **The widely-repeated "we exceed the corpus maximum" does not survive scrutiny, in two ways.**
  (a) The 10,424-word figure for `agents/shared/` includes three `ENGINEERING_STANDARDS.compressed-*`
  variants — outputs of this handoff's own experiment, not loaded policy; the live tree is **8,787
  words, 164 UNDER** the 8,951-word corpus maximum. (b) It compares a 7-file TREE total against a
  SINGLE-FILE maximum — a category error; the largest single file is `OPERATING_CONSTRAINTS.md` at
  3,949 words, comfortably inside corpus norms. **The genuinely anomalous figure is structural, not
  volumetric: `CLAUDE.md` carries 22 H2 headings against a corpus average of 2.7 categorised L1/L2
  headings.** The work retargets at heading proliferation, and the exceeds-the-maximum line is no
  longer quoted. The thin-map architecture (shared policy plus lean role overlays) that the
  2026-07-30 restructure established is now codified as the `agent-file-architecture` skill
  (`.claude/skills/agent-file-architecture/SKILL.md`), with a role schema, migration references, and
  a validation wrapper.

#### Vacuous test suites: two measured shapes, one naming rule — and the gate that enforces it

The EVL-50 remediation (closed 2026-08-21, four-agent fan-out) found **two shapes of a suite that
reports success while executing nothing**, and a file has exactly one of them depending on which
entry point you use — which is why the rule is about *names*, not intent
([`docs/guides/agent-workflows/test-suite-conventions.md`](../docs/guides/agent-workflows/test-suite-conventions.md)):

- **Shape A — fixture suite with no `__main__`**: running the file directly defines functions, calls
  none, exits 0. Measured 2026-08-20: `test_v7_quality_gate_runner.py` — a session read the green
  exit as a real pass. Advisory (normal inside a pytest-collection scope), blocking only in
  mixed-convention directories.
- **Shape B — self-runner with no collectable test**: all logic under `__main__`, no module-level
  `test_*` callable — `pytest` collects 0 items and reports success. Measured 2026-08-20:
  `test_commit_hygiene.py` and the merge-gate and unblock-artifact suites beside it.
- **A third shape closed by config**: a test that `return`s a failure list instead of asserting is
  reported PASSED — both tests in `test_live_holder_interference.py` did exactly that, so the suite
  guarding **live inference regions** went green with a non-empty failure list.
  `filterwarnings = error::pytest.PytestReturnNotNoneWarning` now fails that shape at authoring
  time.

The naming rule is the contract: **anything matching `test_*.py` or `*_test.py` MUST be
pytest-collectable**; self-runners take `check_*.py` / `probe_*.py` / `run_*.py` names, because the
name is what the collector reads. Two sanctioned bridges keep both entry points working —
**assert-main** (reference `scripts/coordination/tests/test_bus_supervisor.py:568`, with the
argv-inheritance trap documented: a bridge that passes pytest's `-q --tb=short` into an argparse
parser turns a green suite into `SystemExit(2)` at collection) and **pytest-main** — plus a
refusing-`__main__` stanza for Shape A. Exemptions are written decisions, keyed by path with a reason
in `DELIBERATE_SELF_RUNNERS`: `test_merge_gate.py` is the canonical exemption — collectable, every
repo-wide pytest run would mutate a shared trust-boundary file, and an interrupted run leaves the
fleet's merge gate **failed closed**. The enforcement chain has one measured gap: the lint runs
pre-commit on changed files only, and **a clone is protected only after
`install_git_hooks.sh` has run — the committed hook config alone protects nobody** (measured
2026-08-21).

#### The gate's own blind spots, and why 0/0/0 is not "audit closed"

The final sweep reads **0 blocking in all three repos** (was 17 / 104 / 26) — and that is honest for
what the gate measures while misleading as a picture of health: the advisory remainder is 16 / 3 / 0
(the three research advisories are vendored kvpress, deliberately declined), and the genuinely
blocking files were fixed or exempted the same day. The single highest item was **VT-1: a
security-audit suite that had never executed** — `test_audit_repository.py` had no `__main__` AND sat
outside `testpaths`, so the default pytest never collected it; it now runs and passes 6/6. The gate
itself carried four false-positive classes found *after* it was written — all four made it
under-count what pytest collects (the unsafe direction): module-level-functions-only descent
(misjudged 237 orchestrator files), nested-worktree double counting (138 files), arg-shape deciding
collectability (every conftest-fixture suite), and descending only into `Test*`-named classes
(`unittest.TestCase` subclasses missed). The transferable rule: **a lint must model the collector it
reasons about** — which is also why this is a pre-commit lint and deliberately NOT a
`pytest_collection_modifyitems` collection floor (a floor runs inside pytest, where a mis-fire breaks
every invocation for every session, and it cannot express "self-runner ON PURPOSE").

#### Source References (2026-08-23 compression + test conventions)

- [`handoffs/completed/frontier-lab-automation.md`](../handoffs/completed/frontier-lab-automation.md#track-agent-file-prose-compression)
  — AFC-P5.E5/E6: the words-not-lines correction and the exceeds-corpus-maximum withdrawal (measured
  2026-08-20).
- [`docs/guides/agent-workflows/test-suite-conventions.md`](../docs/guides/agent-workflows/test-suite-conventions.md)
  — the new guide (VT-7): both shapes, the naming rule, the three sanctioned stanzas, the exemption
  process, and the installer gap.
- [`handoffs/completed/vacuous-test-suite-remediation.md`](../handoffs/completed/vacuous-test-suite-remediation.md)
  — the closed EVL-50 ledger: VT-1..VT-8, the gate's four blind-spot classes, and the 0/0/0
  completion record with its advisory remainder.
- [`.claude/skills/agent-file-architecture/SKILL.md`](../.claude/skills/agent-file-architecture/SKILL.md)
  — the thin-map architecture skill the 2026-07-30 restructure is now codified as.

---

### Compiled Update — 2026-08-23 (evening): the fail-open 200 family, one layer deeper — in-band `[ERROR: ...]` strings

**Confidence: verified** — the change is a route-level fix with 4 new tests that failed against the unfixed code and 10/10 green after, plus 121 across the openai_compat surface.

The 2026-08-11 fix stopped *raised* exceptions becoming HTTP 200s, but the layer beneath still failed open: `LLMPrimitives.llm_call` does not raise — it returns `[ERROR: ...]` strings at start-of-answer, and those in-band failures were reaching clients as **HTTP 200 assistant content** (streaming closed `finish_reason: "stop"`). The 2026-08-23 extension detects them at the route via the canonical `inband_error_text()` rule: non-streaming → **502 `HTTPException`**; streaming → terminal SSE **`error` event + `finish_reason: "error"`**; the REPL path checks the raw result before the auto-wrap into `FINAL(...)`. A model answer *beginning* with `[ERROR:` is classified as a backend failure (codebase-wide convention); mid-answer occurrences stay 200 (guarded). **The recurring lesson, now with a second layer on file: a fix that stops one failure mode at the top of a stack leaves every lower layer free to re-introduce the same class — each layer's error contract must be checked at its own boundary, and "raises" vs "returns error string" is a contract difference, not a style difference.** Provenance: the change sits uncommitted in the shared orchestrator working tree (`src/api/routes/openai_compat.py`, `tests/unit/test_openai_compat_backend_failure_status.py`).

#### Source References (2026-08-23 evening)

- [`harness-selection-and-integration.md`](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — the in-band `[ERROR: ...]` fail-open closure (502 / terminal SSE `error` / REPL pre-check), the 2026-08-11 fix it extends, HS-OD-1 still open (cross-listed with [Inference Serving](inference-serving.md))

### Compiled Update — 2026-08-25: the fan-out doctrine gets its first measured number

**Confidence: verified (instrumentation) / observation (corpus)** — `scripts/coordination/fanout_timing.py` (schema `fanout_timing.v1`, 14 tests) parses Claude Code and Codex transcripts into per-subagent start/finish records using Task/SendMessage edges (never keyword matching), per OrchBench Appendix D-I definitions.

The first corpus run over 2,428 workflows / 4,727 subagents found **52 workflows (2.1%) with ≥2 overlapping subagents, holding 3,847 of the subagents**; mean workflow depth 1.38, max 4; 54 workflows joined to `queue.jsonl`. The read: real fan-out exists and is concentrated (2% of workflows carry 81% of subagents), so the fan-out doctrine's ROI is in the deep-dispatch workflows, and the fleet's mean depth (1.38) means most dispatches are single-level. FM-3's four-bucket diagnostic (fan-out-right/single-right/both/wrong) is the next question: does fan-out win by surfacing candidates or lose at synthesis.

#### Source References (2026-08-25)

- [`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) — FM-1 row tick, corpus numbers, FM-2/FM-3/FM-4 follow-ons
- [`progress/2026-08/2026-08-25-unattributed.md`](../progress/2026-08/2026-08-25-unattributed.md) — the session that verified the FM-1 artifacts post-restore

### Compiled Update — 2026-08-30: a check fed an input it cannot answer from is not a failing check, it is an absent one

Two CI failures in two repositories, found a day apart, share one shape and neither is a code defect.

**epyc-root's tests workflow had failed 8 of 8 runs since it was created.** `actions/checkout`
defaults to `fetch-depth: 1`. `index_state.py` derives each handoff's `last_advanced` with a
`git log -S'- [x]'` pickaxe over history — so against a one-commit clone **every handoff attributed
to the tip**, and the freshness gate then reported a stale generated block on a tree that was
perfectly in sync. Nothing was wrong with the repository, the generator, or the gate; the gate was
being asked a question about history in a checkout that had none.

**The research repo's autokernel-guards workflow had failed 43 of 43 runs since its first commit**,
every one dying on `No module named pytest` before collecting a single assertion —
`actions/setup-python` ships a bare interpreter and nothing ever installed the runner. Because it
looked identically red whatever the code did, it carried no signal, and it hid two genuine
regressions for two days.

Both are now green, in both repos.

- **A permanently-red check is worse than an absent one, because it occupies the slot where a working
  check would go.** The cost is not the red X; it is that the check's output is uncorrelated with the
  code, so nobody can learn anything from either state of it.
  [autokernel-rebuild-program.md](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program)
- **When a check fails, ask what input it was given before asking what it found.** In both cases the
  assertion logic was correct and the subject was healthy; the defect was upstream, in what CI handed
  the check — a truncated clone in one, a missing interpreter dependency in the other. A shallow
  clone is the specific trap for any tool that reads git *history* rather than the working tree, and
  pickaxe-based freshness generators are exactly that class.
  [autokernel-rebuild-program.md](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program)
- **Closing the hole is not the same as closing its shape.** Installing pytest fixed the red; it did
  not fix the fact that a suite running *fewer* assertions reports the same green. pytest exits 5 on
  zero collected, but a **partial** collapse exits 0. The follow-on was a declared per-suite floor
  asserted with `>=` rather than `==`, so the guard does not become a second thing to update on every
  added test — and the floor guard found two defects in itself on first run, including laundering a
  collection error into a plausible count by reading a number off a line it had not validated.
  [autokernel-rebuild-program.md](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program)

#### Source References (2026-08-30, CI inputs)

- [`handoffs/active/autokernel-loop.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R18-L3 (the epyc-root shallow-clone defect); P7.1 and P7.2 (the research-repo guards workflow and the suite-floor follow-on).
- [`progress/2026-08/2026-08-30-ak-rebuild-20260828.md`](../progress/2026-08/2026-08-30-ak-rebuild-20260828.md) — the `ac785d2d`/`7ee090a5` section and §3's `437f751f` → `54d2b8ad` entry.

### Compiled Update — 2026-08-31: a dashboard that remembers is a dashboard that lies later

Three defects in the kernel R&D surface shared one shape — the page *remembered* a fact whose
source of truth had moved on — and were replaced with resolution (root `2a3881d4`, `86bc7b8b`,
`479ffb47`, `f9c00551`).

- **Identity facts are resolved, never remembered.** The frozen-production anchor was a pinned sha
  in the page; it is now resolved live from the freeze record, and a source-guard test bans 40-hex
  literals in the dashboard source so the regression class cannot quietly return (19/19 mutants).
  When resolution shows the displayed measurement was taken against a baseline that is no longer
  the champion's parent, the page says so with an explicit `SUPERSEDED-BASELINE` state instead of
  rendering the stale number as current.
- **"Current" is defined by the durable artifact, not by the last process's droppings.** The panel
  derived "current champion" from a dead run's status file, so the fresh reconciliation
  measurement rendered as superseded *by its own parent*. The champion branch tip now defines the
  current champion — a definition that survives every process restart. Same lesson as freshness:
  a measurement of a superseded champion is not "fresh" no matter how recent its timestamp;
  staleness is semantic (against the current champion), not chronological.
- **Ancestry is computable — compute it.** The scope line for a superseded pin (`270b48ed`) is
  derived from `merge-base --is-ancestor`, so it correctly reads "ancestor — its work is IN the
  current champion" rather than implying lost work.
- **Show the accumulated knowledge, read-only.** A new card reads the loop's `experiments.db`
  directly (read-only): 1051 attempts / 326 mechanisms / 79 revisited / 18 kept / 402
  measured-null / 132 refused-at-formation — the negative results are the bulk of the value and
  now visible. Every card carries a per-card staleness audit row (12/12 mutants).
- **Known gap, filed:** the headline is emitted per-advance only; a restart after an unmeasured
  advance briefly shows `SUPERSEDED-BASELINE` until the next advance (INF-66 R21-1: emit once at
  startup too).

Sources:

- [`handoffs/active/autokernel-loop.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R21-L4 and R21-1.
- [`progress/2026-08/2026-08-31-ak-rebuild-20260828.md`](../progress/2026-08/2026-08-31-ak-rebuild-20260828.md) — §5 (the five root commits).

---

### Compiled Update — 2026-08-31 (evening): staleness anchored to the subject, agendas derived from the store, and instruments that refuse while a claim is held

**Staleness is a property of the SUBJECT, not the clock (root `5f2151c9`).** Episodic evidence on
the dashboard is now graded *relevant / superseded / unverifiable* against what it describes:
movement of the subject (a new champion, a new measurement) outranks elapsed time, and the
wall-clock age is demoted to advisory. The proof case: the live reconciliation bundle correctly
reads **relevant at 3.1 days old**, where the old clock rule would have flagged it — while a
minutes-old measurement of a superseded champion correctly reads stale. This completes the
morning's semantic-staleness work: first the *baseline* was resolved live, now the *evidence age*
is subject-anchored. Mutation-tested in both directions (fresh-but-superseded, old-but-relevant).

**An agenda card computed from the real store beats a narrated one (root `9425eaef`).** The
hypothesis-ledger card walks the hotspot-first agenda directly from `experiments.db`:
`mul_mat_vec_q` 49.3% hotspot share / 63 mechanisms tried; blind-spot lines surface what
narration never would — `k_set_rows` never targeted, 3.3% of device time unexplored,
`flash_attn` 12.3% with 0 kept over 29 attempts. A reader asks "what should the loop try next?"
and the store answers; nobody maintains the answer. (Within a day the rms_norm blind spot this
style of accounting kept visible produced the program's first rms_norm keep.)

**A refresh instrument that refuses while the claim is held.** `serving_evidence_refresh.py`
(research `8179dde0`) is one command that regenerates the entire serving-evidence bundle — and it
is *claim-held*: it refuses to run while run 21 owns the device claim. The refusal is the
scheduling contract enforced at the instrument, mirroring the loop's own startup refusal: tools
that could contend for a claimed resource check the claim themselves rather than trusting the
invoker's discipline.

#### Source References (2026-08-31 evening)

- Root `9425eaef`, `5f2151c9` — served-verified; 17/17 and 4/4 mutants.
- [`handoffs/active/autokernel-loop.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R21-L7, R21-L9.
- [`progress/2026-08/2026-08-31-ak-rebuild-20260828.md`](../progress/2026-08/2026-08-31-ak-rebuild-20260828.md) — §12, §13.


### Compiled Update — 2026-09-01 (incremental): a blocker row is a measurement with a timestamp, not a standing fact

**Confidence: verified** (OP-11 resolved by ordinary merge `21cefca5` after 16 days in the operator queue; divergence re-measured at resolution time).

OP-11 ("`main` cannot push") sat in the operator decision queue from 2026-08-16 to 2026-09-01 and
was re-reported verbatim in four consecutive wrap-ups. Its stated premise — *90 ahead / 111 behind,
**103 files changed on both sides**, so `-s ours` would silently revert origin's half* — was what
made every listed option unattractive: `-s ours` unsafe, a full merge ~78 hand-resolved conflicts,
leaving it diverged a compounding debt. **Re-measured at resolution: 42 ahead / 30 behind, FOUR
both-sides files.** The 2026-08-30 reconciliation had already collapsed the divergence; nobody
re-measured, so the option rejected as prohibitive cost two conflicts, both disjoint appends.

Key findings:

- **A blocker's cost estimate decays.** The condition that justified escalating is a snapshot of a
  moving tree. Re-measure the *predicate* before re-reporting a blocker — and note that a
  recurrence check ("appeared in two consecutive wrap-ups with an unchanged blocker") catches the
  *repetition* but not the *staleness*: this row's blocker was reported unchanged precisely because
  nobody re-derived it.
- **Concurrent lanes silently collide on hand-maintained ID spaces.** The operator queue is
  explicitly "the one hand-maintained list", and while `main` was diverged two lanes each minted
  OP-30 and OP-31 for unrelated decisions. Generated indices cannot collide this way; hand-numbered
  queues can, and the collision is invisible until the merge. Resolution rule used: the side already
  published keeps its numbers, the other renumbers and fixes its own references.
  **Strengthened same day: it happened a THIRD time, and the merge could not have caught it.** The
  other lane had also minted an OP-32 that lived only in its own handoff files, never in the queue —
  so a reconciliation seeing both sides of the queue still missed it, and it surfaced only because
  that lane read the post-merge report and said so. Three collisions in one divergence window.
  Corollary: reconciling the queue file is NOT sufficient; an ID minted anywhere must be checked
  against the queue at mint time, and a cross-lane report after any reconciliation is the only thing
  that catches the ones filed outside it.
- **Merging must preserve DELETIONS, not just additions.** Both sides had intentionally removed a
  row (one closed by a KILL ruling, one resolved by its owning lane). A union-style resolution
  resurrects exactly the decisions that were deliberately closed. Ask of every merge conflict in a
  queue file: *which side deleted something on purpose?*
- **Generated files must never regress across a merge.** A regenerated manifest computed on a lane
  that had not seen the other side came out SMALLER; taking it would have silently dropped entries.
  Take the larger/published side and regenerate after, never during.
- **Serialization and identity are different gates.** The push guard refused twice: once because the
  push lease is a *different lock* from the wrap-up lease, and once because holding the lock does
  not prove the *pushing process* belongs to the holder. Both refusals were correct and neither
  needed the emergency bypass.

#### Source References (2026-09-01)

- [`loop-owned-fleet-implementation.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation)
  §OP-11 — the original options table and the 2026-09-01 closing banner.
- [`2026-09-01-adhoc-audit.md`](../progress/2026-09/2026-09-01-adhoc-audit.md) — Task 11: the
  conflict-by-conflict resolution record and the push-guard mechanics.

### Compiled Update — 2026-09-02 (incremental): retiring a worktree is a THIRD way to destroy uncommitted work, and `--force` is where it happens

**Confidence: verified** (measured during the OP-30 retirement, 2026-09-02; the orphaned work was
found by `git log --all -S` returning empty and rescued before deletion).

The shared-tree custody hazards already recorded here cover two shapes — a pathspec commit
**sweeping** a peer's hunks, and `git checkout/restore -- <path>` **reverting** them with no
conflict and no reflog. Worktree retirement is the third, and it is the one that arrives wearing
an approval: the branch is provably merged, the tag pins the tip, the operator has decided, and
the command looks purely administrative.

**The mechanism.** `git worktree remove` *refuses* a dirty tree — that refusal is the safety net.
The natural next move is `--force`, which deletes the working tree outright. Uncommitted content
was never an object in the database, so there is no reflog, no dangling blob, and no recovery.
Measured: retiring three long-idle loop-champion worktrees, one of them (`ak-loop-tree-c`,
untouched for five days, branch sitting at base with **zero** commits above it) held **82
uncommitted lines** implementing a HIP/CUDA stream-capture probe in `mmvq.cu`. The branch being
empty is exactly why nobody expected content: *commit-level* emptiness says nothing about the
working tree.

**The check that catches it, before any `--force`:**

```bash
git -C <worktree> status --porcelain          # any output at all = STOP, inspect
git -C <worktree> diff -- <file> | head -40   # what is it?
git log --all -S "<a distinctive symbol from the diff>"   # empty output = exists in NO commit
```

`log --all -S` is the decisive one: it searches every ref for the content, so an empty result
means the work is unique to that working tree and deletion is terminal. Rescue is one command
(`git diff > artifacts/<dated>.patch`, committed and pushed) and costs nothing next to the loss.

**The generalizable rule**: an idle, merged, tag-pinned branch tells you the *history* is safe. It
says nothing about the *working tree* attached to it. Verify the two independently — and treat a
`remove` that refuses as evidence to investigate, never as an obstacle to `--force` past.

Corollary for handed-over commands: a retirement command recorded days earlier encodes the tree
state of that day. Re-verify before executing, because the safe command and the destructive one
differ by a flag that only becomes necessary once the tree has drifted dirty.

**Sources**
- [`autokernel-rebuild-program.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — R21-3 (the
  retirement and its re-verification), R21-5 (the rescued patch pending evaluation).
- [`2026-09-02-ak-rebuild-20260828.md`](../progress/2026-09/2026-09-02-ak-rebuild-20260828.md) —
  the session record.

### Compiled Update — 2026-09-07 (incremental): the "30,000 agents" everyone quotes is 30,046 agent RUNS, and the measured cost driver is discarded work, not width

**Confidence: verified** (both swarm papers dived at primary source 2026-09-07; all figures below
are the producers' own, with the token-share percentages computed on their published tables).

The fan-out question this project keeps returning to — *is our ratified width of 3–5 subagents too
narrow?* — finally has outside measurement attached to it. It does not say what the headline says.

**The headline number is a run count, and no concurrency figure exists.** "30,000 agents" is
**30,046 agent runs** across eight role types over about seven days, each run carrying an outcome:
**3,490 merged (11.6%)**, and **13,602 of the runs (45%) are review passes** rather than authoring
work (`intake-1304#00`). The paper states **no concurrency figure anywhere**; its only hardware
number is eight machines. So nothing in it licenses "30,000 concurrent agents", and the citing
paper that popularised the figure mis-types it — defining the column as a population while its own
prose says "agent runs" (`intake-1297#record`). Cost in that work is normalised by **corpus size**
($200 per page, $300 per target), never by agent count; no cost-versus-agent-count relation exists
in it at all (`intake-1304#04`). Its dollar total is also modelled rather than billed — the logs
lack token-caching statistics, so ~$100K is a closed-form estimate against a $430K no-caching bound
(`intake-1304#01`).

**What the same tables do measure is waste.** By the paper's own per-outcome accounting,
**80.2% of all tokens went to non-merged outcomes and 51.6% to runs aborted outright**, and the
authors project a 3–10× cost reduction from fixing orchestration alone, without better models
(`intake-1304#02`). That is the cost term — an order of magnitude larger than anything width
controls.

**The follow-up system's ablations defend a narrow fan-out rather than attacking it**
(`intake-1305#record`):

- The entire **central coordination tier is ~11% of compute** (orchestrator 4.01% + supervisor
  5.72% + analyzers 1.28%) against workers at 76.35%. Coordination is not where the money goes.
- **3–5 concurrent workers beat 1** on both wall-clock and token cost at matched completion: at four
  hours wall-clock the 3- and 5-worker configurations reach ~62–68% versus 44% single-worker.
- **Central re-planning pays only at longer budgets.** The no-orchestrator variant is the *most*
  token-efficient early, outperforming the full system until ~100M tokens, then plateauing at 64%
  against 77%.

Carry the limits with the result: 3 and 5 are reported as one undifferentiated band, so **no
saturation knee is shown** and nothing there licenses "thousands"; the racing multiplier (N workers
per task, losers cancelled) is folded *into* the worker share, so the agent-count component of cost
is invisible in that split; every ablation and the sole human audit run on the **same single book**,
which is also the second-highest-scoring of 26; and the two papers share six of eight authors, so
the second is not an independent check on the first. The same paper's agent count is internally
self-contradictory ("thousands" / "dozens or hundreds" / "hundreds"), with maximum *validated*
parallelism of 5.

**The serial control arm nobody ran.** A single-agent loop — one CLI agent, one constant prompt
re-fed by a 20-line watchdog, no version control, no PRs, no reviewers, no merge queue — produced a
comparable output scale, and its bottleneck was neither merging nor checking but **LLM credits**;
whole-artifact verification of the 169,122-line result takes 32 seconds (`intake-1306#record`). The
multi-agent papers' claim that single-agent formalization "does not scale" is asserted against it
with no measurement, no shared corpus and no controlled comparison. Coordination machinery is
routinely justified against an unmeasured baseline.

**This is now doctrine.** [`OPERATING_CONSTRAINTS.md` → *Parallel Subagent
Fan-Out*](../agents/shared/OPERATING_CONSTRAINTS.md) carries the ratified clause: **"A fan-out's
cost is its discarded work, not its width."** Width 3–5 is unchanged — the evidence above defends
it — and what the clause adds is a **diagnosis order**: when a fan-out looks expensive, first
measure the share of subagents whose output was never used, and only then consider the number of
subagents. Narrowing width to control cost is treating the cheap term. Our own instance of the
measurement is FM-5 (discarded-work accounting) in
[`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement).

**Sources**
- [intake-1304#record](https://arxiv.org/abs/2604.03071) *Automatic Textbook Formalization*, credibility
  4/6, dive-verified 2026-09-07 — the run-versus-agent correction, the per-outcome token
  accounting, the modelled cost. An independent adverse audit of its released output puts ~18% of
  statements semantically different, so its completeness claim survives and its faithfulness claim
  does not.
- [intake-1305#record](https://arxiv.org/abs/2605.29955) *Formalizing Mathematics at Scale*, credibility
  2/6, dive-verified 2026-09-07 — the compute split, the 1/3/5-worker arm sitting exactly at our
  ratified width, and the ablation caveats.
- [intake-1306#record](https://arxiv.org/abs/2601.03298) — the single-agent serial arm and its actual
  bottleneck.
- [`fleet-fanout-measurement.md`](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement) — FM-5, FM-6.
- [`2026-09-07-prove2me-intake.md`](../progress/2026-09/2026-09-07-prove2me-intake.md) — the wave
  record and the ratification (`fb755192`).
### Compiled Update — 2026-09-03: an agent loop is designed in pseudocode first — every rejection needs a visible destination, and budgets must not share a counter

**Confidence: verified** — the convention is ratified in a checked-in guide, and both motivating defects
were located in shipped controller code with their event tallies counted across named campaigns.

Ratified 2026-08-28 as a standing convention after the AutoKernel rebuild: agent-loop work now opens with a
**pseudocode expression of the loop** — the actors, what each one reads, what gates it, where every
rejection goes, and which single step is expensive — reviewed *before* any plan is written around it. One
review round on that block surfaced three design corrections that months of prose had hidden: the critic
needed two passes rather than one, every rejection needed an explicit loopback to the actor that could act
on it, and hypotheses needed generating against a live profile instead of being drawn from a frozen list.

#### Why prose hides what a drawn arrow shows

Two real AutoKernel defects have exactly the shape the convention exists to prevent, and both became
obvious only once someone wrote the arrows down.

- **A rejection with no visible destination is a bug.** `prior_authoring_refusals` — the channel that tells
  the planner why its last diff was rejected — filtered on `status == "planner_refused"`. The status the
  controller actually wrote was `authoring_refused`. The tally across campaigns v28–v34 is
  **22 `authoring_refused` against 1 `planner_refused`**: for 22 of 23 authoring failures the planner
  received no feedback at all and re-derived rejected work blind, driving two hypotheses to their 3-strike
  retirement (v33, v34) without ever being told why the first attempt failed.
- **Two failures with different causes must not share a counter.** `critic_revise` — a critic asking for a
  revision, which is the *normal* mechanism by which a proposal improves — was charged to the same 3-strike
  authoring-failure budget as a malformed diff. It supplied v33's third strike, retiring
  `akh-v2-q5-type-specific-dequant` **for having been reviewed**, before the idea was ever tested. The fix
  splits `CRITIC_REVISION_BUDGET` (6) from `AUTHORING_FAILURE_BUDGET` (3) with its own disposition
  (`bounded_critic_revision_skip`). A critic *reject* still counts against the strike budget, because that
  verdict says the idea was unsound rather than merely improvable.

#### Prefer verification by reproduction to verification by proof

The reference loop block treats the champion git commit as the **only durable state**: no intermediate
artifact has to be trusted, because anyone can check it out and re-measure. "Did we improve?" is answered by
rebuilding and benching — a `llama-bench` re-run costs **90 seconds** — not by reading a receipt about a run
that happened last week.

The generalizable point is a cost argument. Proof requires every intermediate step to be sealed and to
refuse on doubt, so its apparatus grows with the number of steps and has no natural stopping point;
reproduction requires only that the recipe was kept, and costs one bounded re-run. AutoKernel had chosen
proof where reproduction was available: guaranteeing the honesty of a single float cost **3,869 lines** in
`gpu_source_evidence.py` to establish what a 90-second re-run would have shown directly.

The A/A instrument noise floor that sizes the loop's `n ≥ 5` pairing requirement is itself measured rather
than assumed: at a single pair (n=20 alternating pairs, 2026-08-28) p95 is **2.175%** on prefill and
**3.452%** on decode — **4 of 20 pure-noise decode pairs already cleared the loop's 3% nomination bar at
n=1** — falling to 0.75% / 1.85% at five pairs.

#### Addendum: an actor that reports errors on stdout makes its own failures undiagnosable

Recorded in the 2026-09-03 rebuild session log and carried here as a debugging corollary of the same
actor-observability theme (single-source, so treat the incident detail as attested rather than
cross-verified). Run 27's planner threw an intermittent storm — **74 `actor exited 1:` events with an empty
detail field**, roughly 40% of iterations at peak — that resisted diagnosis for hours; auth, 6-way
concurrency, the freeze-overlay agent file and prompt size were each ruled out live and none explained it.
The defect was in the instrumentation, not the actor: `claude -p` reports its own errors on **stdout** with
a non-zero exit and an *empty stderr*, while the harness's `_run_agent` captured only the stderr tail. Every
diagnostic being run was reading the one stream the failure never wrote to. Fixed by keeping both output
tails and attaching the backend identity to the exit record (`b5cd2817`). **When a CLI-driven subprocess
actor fails opaquely, confirm which stream it actually writes errors to before assuming your capture is
complete.**

**Transferable lesson:** a loop's design-review artifact should be the pseudocode block itself, not a
description of it. Every rejection needs a drawn arrow to the actor that can act on it, every budget needs
its own counter, and every claim of "verified" deserves the question of whether reproduction would have been
cheaper than the proof apparatus built to avoid it.

#### Source References (2026-09-03 loop design)

- [`docs/guides/agent-workflows/agent-loop-design.md`](../docs/guides/agent-workflows/agent-loop-design.md)
  — the ratified convention, the reference loop block, the reproduction-over-proof cost argument with the
  90-second / 3,869-line comparison, and the A/A noise-floor measurement.
- [`autokernel-restart-and-strip.md`](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip) — AK-VIS-1 and
  AK-VIS-2 (2026-08-28): the `prior_authoring_refusals` status mismatch with its 22-vs-1 tally, and the
  `critic_revise` budget split.
- [`autokernel-rebuild-program.md`](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program) — P4.1 (2026-08-28),
  where the loop block was adopted as the program's normative spec, with the ratification recorded inline.
- [`progress/2026-09/2026-09-03-ak-rebuild-20260828.md`](../progress/2026-09/2026-09-03-ak-rebuild-20260828.md)
  — the run-27 planner transient storm and the stdout/stderr capture fix in the addendum.

### Compiled Update — 2026-09-03 (incremental): a stale untracked file at an authoritative path is indistinguishable from live uncommitted work — verify by content, not by tracked status

**Confidence: verified** — the drift was measured on the served tree, and every passage of the stale draft
was diffed against `origin/main` before it was displaced.

The shared-tree custody hazards already compiled on this page cover three shapes: a pathspec commit sweeping
a peer's hunks, `checkout`/`restore` reverting them silently, and `worktree remove --force` destroying a
working tree the branch history never saw. The served dashboard tree produced a fourth on 2026-08-28.

**The mechanism.** The dashboard hub's served `main` was **45 commits behind and 1 ahead** of
`origin/main`. Because it predates the origin commit that added
`handoffs/active/kernel-champion-and-promotion.md`, that path existed on the served tree only as an
**untracked, superseded 144-line draft**, while origin/main's tracked version had grown to **465 lines**.
Git's own status vocabulary offers no way to tell that apart from a session's genuine work-in-progress
sitting uncommitted at the same path: both render identically as "untracked file present."

**What made the resolution safe.** Every substantive passage of the 144-line draft was individually verified
present in the 465-line origin version before the stale file was displaced, with a backup taken first and
discarded only after the diff check passed. The general form: **`git status`'s tracked/untracked
classification is a property of one clone's history, not of the content's currency.**

**Why it generalizes past this one file.** Any served or long-lived clone that lags its origin will show
*every* path added upstream after its local tip as untracked-if-locally-present rather than modified — so
the failure mode recurs for each stale copy on a lagging tree, not just for handoffs. The provenance
predicate already built for the dashboard's deployment sync (AK-DEPLOY-1: trust a blob only if it has
existed on `origin/main`) is the right instrument; it simply was not yet being run over `handoffs/`.

**Transferable lesson:** on a shared or served clone known to lag its origin, "untracked" is not a safety
signal. Before deleting, overwriting or trusting an untracked file at a path origin also tracks, diff its
content against the origin/main version — never infer disposability from which side of the git index a file
happens to sit on.

#### Source References (2026-08-28 served-tree drift)

- [`progress/2026-08/2026-08-28-champion-attest.md`](../progress/2026-08/2026-08-28-champion-attest.md) —
  "Served-tree drift — AK-DEPLOY-2 got worse than 'lagging'": the 45-behind/1-ahead measurement, the
  144-vs-465-line discrepancy, and the content-verification-then-backup resolution.
- [`autokernel-restart-and-strip.md`](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip) — AK-DEPLOY-2,
  filed open the same day, naming the AK-DEPLOY-1 provenance predicate as the existing pattern to extend.
- [`autokernel-champion-aggregate.md`](../handoffs/active/kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) — the
  cross-reference confirming AK-DEPLOY-2 as a live, separately-tracked item distinct from the champion
  findings on that page.

### Compiled Update — 2026-09-25: Typed Decision Layers in Agent Harnesses

A decision model is safest and most useful when it occupies a narrow boundary. The application observes current state and constructs only actions it can execute. The model chooses an identifier or abstains. Deterministic policy validates freshness, permissions, budgets, and invariants. The host executes the stored action and records the outcome. The decision model may rank risk or fit; it does not grant authority.

This boundary applies both to provider routing and to tool-focus selection. Pinned or live sessions preserve user intent. A selected provider must still pass current availability and authentication. A selected tool bundle must be rebuilt from current schemas and checked again before dispatch. An empty “answer” bundle is a valid way to ensure that a semantic choice cannot silently acquire tools.

Provider-owned inner loops remain provider-owned unless the protocol exposes a complete inspect-select-validate-execute-observe interception point. Advertised commands or capabilities are metadata, not executors. Decision records enable replay and reviewed policy changes, but recording outcomes does not mean the application trains itself. Any improvement still needs a versioned proposal, fixed scenarios, regression checks, and a human promotion gate.

#### Source References

- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane)
- [Decision-aware routing](../handoffs/active/routing-program.md)
- [Reviewer typed artifacts](../handoffs/active/reviewer-control-plane.md#track-reviewer-typed-artifacts)
- [Autopilot continuous optimization](../handoffs/active/autopilot-program.md)

**Confidence:** verified against the cited Keel/Jev intake handoffs and the repository's authorization and receipt boundaries.

### Compiled Update — 2026-09-25: Prepared Actions Need One Reusable Envelope

The typed-decision boundary now has a concrete host-side primitive: `decision_receipt.v1`. The receipt binds
the task revision, offered choices, read-set or catalog fingerprint, expiry, selected ID or abstention,
requested and resolved model identity, validation, authorization, fallback, timing, and downstream outcome.
Immediately before dispatch, the host rechecks availability, freshness, tool existence, model identity,
and authority against the stored action. `abstained`, `stale`, `expired`, `unauthorized`, `unknown_id`, and
`incumbent_fallback` are distinct outcomes rather than one generic failure.

One implementation owner builds this envelope and its deterministic conformance fixtures. Routing,
review, tool-focus, computer-use, and later selector consumers reuse it and add separate tasks only where
their integration or acceptance criteria differ. This keeps the authority rule executable: selection
never grants permission, and a valid model choice cannot execute a changed or unauthorized action.

#### Source References

- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-TD-4 owner and consumer boundary.
- [Eval Tower verification](../handoffs/active/eval-tower-program.md) — deterministic conformance and receipt requirements.
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) — selector and shadow consumers.
- [Reviewer typed artifacts](../handoffs/active/reviewer-control-plane.md#track-reviewer-typed-artifacts) — review-side prepared-action consumer.

**Confidence:** verified as an adopted repository contract; implementation remains tracked by HS-TD-4.

### Compiled Update — 2026-09-25: The Orchestrator Actor Reached the Pre-Comparison Boundary

The AutoKernel orchestrator backend is deployed through its pre-A/B prerequisites. Request-scoped worktree
containment and edit modes, the `orch:auto` backend, a post-reply trailing-work witness, a direct REPL
context variable, and orchestrator-owned read-only scouts are live. On the DS41 control prompt, direct
context reduced the first-turn root prompt from 30,106 to 7,810 tokens while exact pull accounting and a
byte cap kept retrieved material out of later prompts. The result is architectural readiness, not an
outcome win: the paired OAB-4 comparison remains open.

The build also exposed two operational boundaries. Scouts bypass the ordinary contention, region-lock, and
inference-tap path, so their usage remains under-counted until OAB-16 emits per-scout records. Separately, a
no-op SQLite VACUUM held an exclusive lock for 34 seconds and caused a real author call to fail with
`SQLITE_BUSY`; maintenance now skips small freelists, truncates WAL after real vacuum work, and gives store
errors a distinct backoff class. Metrics are scoped to the call start so a failed author cannot inherit the
planner's prior session.

#### Source References

- [Orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — deployed components, direct-context measurement, scout gap, and store incident.
- [DeepSeek V4.1 Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — campaign boundary and pending A/B.
- [Agent-loop design guide](../docs/guides/agent-workflows/agent-loop-design.md) — lifecycle and dedicated-worktree conventions.
- [Main AutoKernel seat progress](../progress/2026-09/2026-09-25-main-ak-seat.md) — deployment chronology and measured timings.

**Confidence:** verified for deployed mechanisms and incident measurements; comparative backend quality remains unmeasured.


### Compiled Update — 2026-09-26: Prepared Actions Enforce the Decision Boundary at Dispatch

The previously specified `decision_receipt.v1` boundary is now implemented in the orchestrator. A
`PreparedAction` snapshots task revision, offered choices, catalog and read-set fingerprints, expiry, and
requested routing identity. Immediately before dispatch, the host rechecks task revision, expiry, current
catalog, current read set, offered choices, selector availability, and authorization. The existing registry
continues to own permission; an accepted semantic selection cannot bypass it.

The first integration is the default-off typed tool-argument path. Abstention or any failed validation uses
the incumbent arguments, and receipts distinguish stale, expired, unauthorized, unknown-ID, abstained, and
incumbent-fallback outcomes. They also retain requested and resolved model identity, component and total
timing, validation and authorization outcomes, fallback, and the observed tool result or exception. The
contract therefore remains useful even if every learned selector eventually loses to the incumbent.

#### Source References

- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-TD-4 implementation and consumer map.
- [Eval Tower verification](../handoffs/active/eval-tower-program.md) — deterministic conformance and evidence-consumer boundary.
- [Vidya belief substrate program](../handoffs/active/vidya-belief-substrate-program.md) — prospective receipt projection without authority.
- [2026-09-26 progress](../progress/2026-09/2026-09-26.md) — landed orchestrator commit and 40-test validation.

**Confidence:** verified for the implemented default-off path and conformance coverage; no selector-quality claim is implied.

### Compiled Update — 2026-09-26 (wrap-up, ak-ds41-main): a new actor seat is wire-tested before its first live call, and loop scratch has exactly one owner

**Confidence: verified** for the ratified rule, the checklist text and the scratch-registry design as documented;
the code gates (OAB-29..OAB-32) are filed, not built.

**The rule.** Ratified by the operator 2026-09-26 into
[`OPERATING_CONSTRAINTS.md` → *New actor seats*](../agents/shared/OPERATING_CONSTRAINTS.md): a new actor seat — a
new model or backend kind, a new harness or CLI, or a changed seat config (permissions, prompt transport, output
or context limits), in AutoKernel **or any other autonomous loop** — takes no live call until its EXACT
invocation passes (1) a fake-model wire test against a scripted OpenAI-compatible stub and (2) one stub
end-to-end dry iteration covering stop, resume and continuation past a keep. Until INF-78 OAB-29/OAB-30 code the
gate, the bringing-up session runs both by hand and records the result in the owning handoff. Origin: the 57.5 h
DS41 local-planner bring-up, where ~11 of ~26 incidents were harness semantics a fake server finds in seconds
([Autonomous Research](autonomous-research.md), same date).

**What the wire test must assert** (the ten-item checklist in agent-loop-design), each item traceable to a
concrete DS41 loss:
- the full reply survives to a file at full length (pipes truncated opencode at 64-96 KiB; argv prompts hit
  128 KiB) and both exit-code paths are handled (opencode exits 1 after a *recovered* tool error, with good stdout);
- a compaction or template echo never parses as an answer, and the timeout covers a deliberately slow reply;
- config keys do what you think (`prompt:` replaced opencode's system prompt; `instructions` appends) and
  requested limits reach the wire (the 32000 `max_tokens` clamp; `chat_template_kwargs` dropped for local
  providers);
- **permission semantics hold**: without `--auto`, an `ask`-class permission is auto-rejected *and ends the whole
  session with no final text*, while a configured `deny` fails one call — so a read-only seat must never be able
  to reach an `ask`.

The rest of the checklist generalises beyond opencode: never silently discard produced work (every drop writes a
disposition record, enforced by a test that walks every non-fatal path — before `c7215eb5` op_scope dropped ~15
candidates across seven runs and none built); key comparability on the measurement identity, not the actor
roster; give "free" local compute an explicit per-call token and wall budget that ends in a recorded abstention
(a cloud API's bill was the implicit budget; one local planner call ran 61 min without replying); check seeded
numeric evidence for freshness; run the harness's own reference probes in the candidate's env; resolve routes from
what the actor actually writes; size inherited per-keep costs; and pick verification scope by change type. The
standing gates are OAB-29 (wire-test suite per backend kind and role config; `run.py`/`campaign_cli` refuse a
manifest whose seat-config digest has no passing record), OAB-30 (stub iteration including keep→continuation),
OAB-31 (discard-invariant AST-style test) and OAB-32 (default budgets on every role × backend; an unbudgeted local
backend refuses to start).

**Scratch disk is the flow's job** (operator directive 2026-09-26). All AutoKernel scratch — temp dirs, per-call
configs, context bundles, detached worktrees, non-evidence build dirs, actor TMPDIRs — goes through one
`ScratchRegistry` with nested `run → batch → iteration → call` scopes that release innermost-first on normal exit,
exception, KeyboardInterrupt and the SIGTERM stop path. Three failure modes motivated it: per-feature cleanup
leaks on every non-happy path; pattern-based deletion destroys work (`git worktree prune` destroyed five live lanes
on 2026-08-12); and shared per-role files race (one lane's call could start with another lane's permission fence).
Each allocation writes an ownership marker and a journal line; the sweep collects only **marked** resources whose
owner is provably gone (dead pid with start-time check), never an unmarked path; worktrees are removed only with
`git worktree remove --force` — the wrapper refuses `prune` and `gc`, and a test scans for them. A disk guard makes
callers **degrade** (best-of N→1, op-test→compile-only), never fail. Enforcement is an AST inventory test over the
loop package: any file/dir-creating call outside `scratch.py` or a reviewed evidence allowlist fails. Evidence
(actor replies, session exports, provenance sidecars, LOO omission trees) is deliberately outside the registry
because records bind it by digest.

#### Source References

- [agent-loop-design → *Bringing up a new actor model or backend* and *Scratch disk is the flow's job*](../docs/guides/agent-workflows/agent-loop-design.md) — the checklist and the registry contract.
- [AutoKernel local-actor bring-up retrospective](../docs/design/autokernel-local-actor-bringup-retro-20260926.md) — §5/§6, the prevention list and where each is filed.
- [INC-20260926-local-actor-bringup](../docs/reference/agent-config/INCIDENT_LOG.md#inc-20260926-local-actor-bringup) — the rules the incident fed.
- [AutoKernel orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-29..OAB-32 acceptance criteria.
- [2026-09-26 ak-ds41-main progress](../progress/2026-09/2026-09-26-ak-ds41-main.md) — the ratify bundle and the decline of a second in-loop gate (INF-78 moves actors behind the orchestrator, which already gates agentic local-model use).


### Compiled Update — 2026-09-26: HS-4 P0.4 Passed, and the OpenCode Pin Moves to the Release Tag

**Confidence: verified** by the P0.4 r3 verdict (`artifacts/harness/hs4-p04-20260926-r3/verdict.json`, `pass=true`) and a git comparison of the tag against the audit pin.

At ~19:05Z on 2026-09-26, OpenCode 1.18.31 completed the live acceptance against `/v1`, passing 10/10 checks. The client-mode tool order was read → edit → bash, and session keying was clean: 0 calls carried a wrong `x_user_id` or `x_tool_mode`, and 0 were keyed to another session. The new A5 check confirmed token parity: the session reported 28819 prompt / 247 completion tokens over 4 steps, and the tap's `server_terminal` counted exactly the same over 4 calls. The tap is authoritative because OpenCode's `tokens.input` excludes cached tokens. The run closes P0.1, P0.2 and P0.5.

Two failed attempts earlier the same day each left a lesson:
- **r1 was a method error, not a product defect.** The runner wrapped the whole run in an outer CPU region-lock, which starved the orchestrator's own placement (503 `contention_denied`, 0 tool calls). Never hold an outer region-lock around traffic that goes through the API, because the API does its own admission.
- **r2 passed every product check but failed belief capture.** `/v1` client tool mode returned no `usage`, so the SC86 rows had no token counts. The fix (orch `5697828c`) returns the backend's usage and was deployed by an API-only reload before r3.

**The pin moves to the tag.** The audit pin `350c726a` turned out to be a dev-branch commit whose packages report 1.18.31. The release tag `v1.18.31` is `014614d3`, which is what `npm install` installs and what r3 ran. The diff between the two touches only `packages/console`, `packages/web` and `.github`, so every audit anchor still holds. P0.4c freezes the served identity at the tag and records `350c726a` as the audit anchor only.

The remaining Phase-0 steps are P0.4b (republish the Harness Card) and P0.4c (the pin freeze), then the Phase-0 split into its own handoff, whose trigger is now met.

#### Source References
- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — P0.1–P0.5 closure, P0.4b/c, P0-split.
- [OpenCode P0.3 audit](../docs/reference/harness-candidates/opencode-p03-audit-20260916.md) — the §1 tag/pin correction.
- [2026-09-26 orch-design progress](../progress/2026-09/2026-09-26-orch-design.md) — the r1/r2/r3 narrative.

### Compiled Update — 2026-09-26 (late, workspace-8d): capacity has one owner, locks are inodes, and the interface questions get a package

**Confidence: verified** for the defects (reproduced live); the interface items are open design questions.

- **An outer region-lock around API traffic contradicts the scheduler, and the doctrine text invites it.**
  `OPERATING_CONSTRAINTS.md:106` says never to launch inference without a held CPU-region claim, with no carve-out.
  A runner that followed it literally wrapped an OpenCode→`/v1` client in `region-lock run`. That starved the
  orchestrator's own per-call placement: 503 `contention_denied`, 0 tool calls (HS-4 P0.4 r1). The rule's real scope
  is inference processes a session launches itself. The orchestrator claims regions per call for anything that goes
  through its API. The wording is human-only, so the amendment is queued (HYG-5, OP-63). Until it lands, read :106
  that way.
- **Two paths to one lock file are one lock; compare inodes, not strings.** The pre-push guard's legacy-lock check
  compares path strings. From a worktree created via `/mnt/raid0/llm/epyc-root`, the canonical and legacy lock paths
  differ as strings but share an inode (`/workspace` is the same directory), so a correctly held lock refuses with "TWO
  serialization locks". It is the same worktree-path-invariance class as SSU-F9 and SSU-F9c. The fix is `-ef`
  (SSU-F9d), and it awaits operator approval (OP-65) because `scripts/hooks/**` is ack-gated. Workaround: create
  worktrees via `/workspace`, or export `EPYC_PUSH_LOCK_DIR`.
- **A pause reaches a subagent only at its next tool round.** A running pytest keeps writing after the pause message
  is sent. Wait for its captured PIDs to exit before touching a tree it shares.
- **The harness↔orchestrator interface is the missing join, and it now has a package task (HS-19, OP-64).** Three
  linked questions, none covered by HS-16/17/18 or HS-OD-8/9:
  - (a) Re-enable OpenCode's `task` tool as a control door into the orchestrator's MCP server, with the scheduler
    still the only executor. HS-4's template denies it today so that the orchestrator owns fan-out. HS-1c showed
    `task` re-enters the same pipeline, but the 27B never used `task` when offered it (DS41-C20c, n=1).
  - (b) A hierarchy of shared REPLs: live view or snapshot, merge on publish, and one pull-accounting tree. It has to
    rest on local evidence, because DeLM-style shared context did not survive the prior-art dive.
  - (c) The orchestrator deciding to scout, not only when a request lists targets.

  HS-4's thin-shell, one-router decision is not reopened.

#### Source References

- [2026-09-26 orch-design progress](../progress/2026-09/2026-09-26-orch-design.md) — § Final: lessons and the derived-actionables sweep.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — HYG-5 (region-lock wording).
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F9d.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-19 a/b/c, HS-1c, HS-4 P0.4 r1.
- [master-handoff-index.md](../handoffs/active/master-handoff-index.md) — OP-63, OP-64, OP-65.


### Compiled Update — 2026-09-27: harness subagents are linked, not scheduled — and they delegate when the prompt names the tool

**Confidence: verified** for the HS-19a live acceptance (PASS 18/18, one run) and the delegation probe (3 trials per cell); stages 2–3 are an approved build order, not built.

- **The orchestrator owns model selection for harness subagents (operator, 2026-09-27).** OpenCode's config names one logical model, `epyc-orchestrator/orchestrator`, for both `model` and `small_model`. A `task` subagent is only a concurrent request to that provider, not a new process. The only pin is `x_force_model`, set by us for evaluation and debugging, never by the harness. Build order: stage 1 Linked → 2 Scheduled → 2.5 shared context by pointer → 3 full shared REPLs. This answers HS-19 (a) from the previous section without reopening HS-4's one-router decision.
- **Stage 1 records the tree and changes nothing else.** Every piece is default-off, and with it off live behaviour is byte-identical:
  - `/v1` (flag `v1_subagent_link`, orch `f58db8be`) resolves the session and parent ids with HS-16's header fallback (body → `x-dynamo-*` → `X-Session-Id` / `x-parent-session-id`; the body always wins and a disagreeing header is flagged). It records `parent_session_id`, its source, `subagent_depth` and its basis, and `x_agent_name` in the tap `request_keys`, plus one `session_created` / `harness_subagent_link` progress-log row per new child. It refuses (422) malformed ids, self-parents, cycles and re-links to a different parent. Depth comes from a bounded in-process registry (10k sessions, 3600 s idle TTL) that is not persisted; the log rows are, and they are the stage-2 corpus.
  - An opt-in OpenCode profile allows `task` for the `general` agent only, at depth 1, and `general` itself denies `task`, so there are no grandchildren. `explore` stays disabled: user permission rules merge after its `"*":deny`, so it would keep bash and would not be read-only here.
  - The config lint gained a rule in **both** profiles: no per-agent `model` and no `x_force_*` anywhere in the config.
- **The live run passed 18/18** (HS-19a.6, ~02:05Z in an AutoKernel CPU window): frontdoor called `task`, one `general` child at depth 1 answered, parent and child calls were keyed in the tap, the child was served by normal selection with no pin, and A5 token parity held per session. Check S6 first failed because `ProgressLogger` buffered 10 rows per worker, so the session-log row was not yet on disk; the fix flushes durably (orch `9d711b32`) and the acceptance runner now polls with a bounded wait. **An acceptance check that reads a buffered log must wait for a flush, or it tests the buffer.**
- **Delegation is instructed, not offered (OAB-33).** Frontdoor, 27B-nothink and 27B-think all delegated 3/3 on the HS-19a prompt (which names `task`); frontdoor and 27B-think self-served 0/3 on the AutoKernel seat's shape (fan-out guidance, a hidden-`scout` description, `task` never named). The earlier "27B never used `task`" observation (DS41-C20c) was the prompt, not the model ([Autonomous Research](autonomous-research.md), same date).
- **Shared-clone and host hygiene closed or filed the same day:**
  - HYG-5 was ratified (OP-63): the region-lock rule is scoped to self-launched inference, and the orchestrator claims regions per call for API traffic.
  - The `-ef` guard fix (SSU-F9d, OP-65) took effect only when the shared clone's working tree was updated, because the live pre-push hook runs `/workspace`'s working-tree copy of the guard. SSU-F9e fast-forwarded `/workspace` with `merge --ff-only` (no force, stash or checkout). Each of the 11 files blocking the fast-forward was first proven superseded (8 byte-identical to a committed blob, 2 older subsets) and then moved aside into a verified backup, not discarded. **A fix to a hook is not deployed until the copy the hook actually executes carries it.**
  - The disk-leak audit ranked the leaks: agent worktrees ~36 GiB, then `~/.codex` sqlite growth of ~4.8 GiB in one ~8 h window while Codex served as a delegation actor, then frontdoor KV slot files at ~1.4 GiB per 8 h (slot-save files never unlinked; the owning session is fixing it). `~/.codex` has no retention and no reaper; NIB2-84 files one on the `opencode_event_reaper.sh` pattern (never touch a DB a live process holds, a three-state observer probe, an observer-registry row), and deleting existing history needs operator confirmation.

#### Source References

- [HS-19a linked subagents spec](../docs/design/hs19a-linked-subagents-20260927.md) — operator decisions, identity resolution, refusals, profile rules.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-19a.1–.6, the live PASS and the S6 flush fix.
- [2026-09-27 HS-19a progress](../progress/2026-09/2026-09-27-hs19a.md) — the stage-1 build record and test counts.
- [autokernel-orchestrator-actor-backend.md](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-33.
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F9d, SSU-F9e.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — HYG-5 ratified, NIB2-84.
- [2026-09-27 ak-ds41-main progress](../progress/2026-09/2026-09-27-ak-ds41-main.md) — § Disk, § Coordination.


### Compiled Update — 2026-09-27 (late): stage 2 "Scheduled" is designed as five steps, then frozen until the thesis pays

**Confidence: verified** for the OpenCode source audit (file:line anchors at tag `v1.18.31`) and the design decisions; **inferred** for anything about stage 2's value, which is unmeasured. Nothing was built.

- **The pipeline.** Gate (is this worth splitting?) → Plan (which typed subtasks, which dependencies) → Size (how many run now, how many wait) → Select (which model serves each subtask) → Aggregate (how results return). Front door A (`/chat`, or the harness through an MCP tool) runs all five; front door B (an OpenCode `task` call on `/v1`) arrives with Gate and Plan already done by the main thread, so the orchestrator runs Size and Select, and OpenCode aggregates.
- **Generalize, don't fork.** Stage 2 replaces proactive stage 7.5, which inverts the "consultant, not grunt worker" ruling: its gate is a heuristic, its planner is always the architect (`n_tokens=256`), it dispatches in wave barriers, its plan names roles, and it is declared off in production. Stage 2 also generalizes the scout stage's admission from *skip* to *queue*. The plan compiles to TaskIR `plan.steps`, so the existing `compute_waves` validation (duplicates, dangling references, cycles) applies.
- **Design rules worth keeping whatever happens to stage 2:**
  - The gate is a typed decision with a four-option menu (`direct | scout | decompose | decompose_consult`), and it defaults to `direct`: on a parse failure, below the (predeclared, uncalibrated) τ, at depth ≥ 1, or when capacity is unknown. The evidence says multi-agent costs 3–10× the tokens and wins on thoroughness, not speed (intake-1121#00, intake-1121#02); at equal thinking budgets a single agent matches it on multi-hop reasoning (intake-1109#00).
  - The planner is told its budget (`N_now` from live `/slots` minus reserve, `N_total`), and code enforces it. The plan schema has `additionalProperties: false` at every level, so no `model`, `role` or `x_*` key can appear: the orchestrator, not the plan, picks models. Decoding is grammar-constrained, with `maxItems = N_total`.
  - Readiness dispatch, not waves: a subtask starts when its dependencies finish and admission grants a slot (intake-1117#00). A process-wide reservation (the embedding-pool scheduler's `try_reserve` pattern) stops two plans spending the same free slot. The planner call finishes before dispatch and synthesis starts after it, so the parent holds no slot while it waits.
  - Grunt subtask types never reach the consultant; it is reachable only through planning and a `verify` subtask marked hard.
- **What OpenCode gives, read from source (tag `v1.18.31`):**
  - Several `task` calls in one turn run concurrently with **no cap**. The only structural bound is depth (default 1).
  - Whether the model emits more than one call depends on the server: neither OpenCode nor the orchestrator sends `parallel_tool_calls`, so llama-server falls back to the chat template's capability.
  - Retries are per call: up to 5, honouring `retry-after-ms` then `retry-after`, otherwise exponential from 2 s with 25% jitter and a 30 s cap. There is no fan-out-level awareness, which is why a pre-stream 503 with `Retry-After` is the backpressure lever.
  - There is no `todoread` tool, and `todowrite` has no dependencies or types. It is a checklist, not a plan.
  - `OPENCODE_EXPERIMENTAL_BACKGROUND_SUBAGENTS` must stay off: it returns at once and injects the result as a new parent turn, which breaks the parent-waits contract.
  - A child can be joined to its tool call server-side with `(parent_session_id, sha256(prompt))`, with no plugin change.
- **Then it froze.** Under the narrowed plan, HS-19b (shared REPLs), HS-19c (generalized scouting) and HS-19d P1–P6 carry `❄ FROZEN 2026-09-27`, because nothing yet shows that fan-out beats the strongest model alone. HS-19d.0, the design, stays done as the reference. P5's A0/A1/A2 arms became the UFH-13 thesis experiment ([Benchmark Methodology](benchmark-methodology.md)). OP-64, the harness↔orchestrator interface discussion, is recorded as decided.

#### Source References

- [HS-19 stage-2 dispatch design](../docs/design/hs19-stage2-dispatch-20260927.md) — §1 pipeline, §2 reuse table, §3 evidence, §4 OpenCode audit, §5–§10 the steps, §15 prior art.
- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-19b/c/d boxes and their freeze markers.
- [Thesis experiment handoff](../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md) — the frozen list and the A0/A1/A2 arms.
- [2026-09-27 narrowed-plan progress](../progress/2026-09/2026-09-27-narrowed-plan.md) — the freeze decision.


### Compiled Update — 2026-09-29: the `/v1` direct path now templates thinking-on roles, and losing the role suffix there helps the planner

**Confidence: verified** for the HS-OD-10 fix (landed on orch main, live after an API-only reload, serving proofs on 2026-09-29) and for the tap-event purge counts (operator-run `--apply` with byte-identical verification); **verified by code read, not by a run** for the planner-suffix check; **observation** for SSU-F18 and NIB2-88..91, which are filed and open.

- **HS-OD-10: `x_disable_repl` sent thinking-on roles raw text.** The direct path (including `x_force_role`) called `llm_call` with no chat template and with the role's `system_prompt_suffix` appended after the user text. On the `/completion` lane, llama-server simply continued that text. The 2026-09-28 ARCHSWAP serving proofs showed the symptoms: `architect_critic` echoed a JSON template, `coder_escalation` repeated the last line of its suffix, and `<think>` arrived inline in `content`. The defect had been present since orch `ae5975b4` (2026-04-05). The fix (lane `66ef96b8`, landed as orch `5ddb7320`, with test-tap isolation in `8a7d57a8`) applies an orchestrator-side template to `/completion` roles and sends chat-completions roles bare, the same rule as `chat.py`'s direct path. It also skips the suffix, as `/chat`'s direct stage does, and moves a leading closed `<think>` block into `message.reasoning_content`. It was proven templated at 07:06Z on 2026-09-29, and again at 15:04Z once RI-23 had moved these roles to the chat-completions lane.
- **The behaviour change was checked against its one real consumer, and the loss is an improvement.** Chat-completions roles on this path no longer get their suffix. The autopilot `LocalPlannerProvider` uses exactly this path. A code read at orch `origin/main` found that `_local_planner_prompt` wraps the draft, critique and brief prompts in JSON-only output contracts at both head and tail. The suffixes of the planner roles (`frontdoor` by default, `ingest_long_context` under the authority daemon) ask for "user-friendly … elaborate" prose and "structured headings", which contradict that contract, so nothing was added back. The default REPL bridge (`openai_compat.py` ~:1674) still sends an untemplated prompt with the suffix. That path belongs to RI-23, not to this row.
- **A box that was done but never ticked.** HS-4 P4-pre (the `x_max_escalation` description overstated a cap `/v1` never applied) had been fixed by orch `336bd170` on 2026-09-17, and it stayed open for ten days. TE-1 (`9959e8db`/`280059cc`) then added default-off `/v1` escalation through `/chat`'s post-answer hooks, under `x_escalation: auto | off | architect_general` (flag `v1_escalation`). That governs escalation, and the old field stays metadata. P4's delegation tool and cap enforcement are still open, and **P4 must extend `src/api/routes/v1_escalation.py`, not fork it.** The harness queue is now P0.4b (republish the Harness Card) → P0.4c (freeze the pin at `v1.18.31` = `014614d3`) → P0-split. HS-19b, HS-19c and HS-19d P1–P6 stay frozen behind UFH-13.
- **Serial-ness belongs to the server, not the alias (A-5, folded into SSU-F17).** `ingest_long_context` is in `serial_roles`, but its host server is not. Once roles bind to server ids, serial-ness has to be derived from the server, so an alias cannot disagree with its host. It was folded into SSU-F17 rather than fixed on its own, because a stand-alone fix would re-edit a surface that SSU-F17 deletes. `coder_escalation`'s dead `enable_thinking: False` went the other way. It was needed before TE-reopen, so it was reconciled under RI-23a, which was applied on 2026-09-29 (receipt `RATIFY-RI23A-20260929`): the role is now thinking-on in both the registry and the priors.
- **A regression that lives only in tmp is one disk reclaim away from gone (SSU-F18).** The SSU-F5 moved-lineup pytest plugin moves the worker lane a second time, onto `architect_critic`. Against `test_stack_priors_compiler.py` it gives 34 of 35 passing, and the one failure is the deliberate pin. The plugin and its fixtures exist only under `/mnt/raid0/llm/tmp/ssuf5/`. SSU-F18 commits them to the orchestrator tests as a standing regression for the next lineup change. The surface manifest's hardcoded-surface inventory stands at 13 consumer surfaces and 27 rules.
- **The inference tap was purged of test traffic, but only half of it could be.** Orch `8a7d57a8` made the `tests/unit` tap hermetic. The operator then ran `clean_tap_events.py --apply` on the JSONL events file. Rule (a) removed 2,844 events from `role_a`/`role_b` pytest PIDs, and rule (b) removed 824 non-API, task-less requests to the `test-native-wire` backend or port 0: 3,668 in all. The 267,312 kept events were verified byte-identical and in order, with the lock held for 20.35 s. The plain `inference_tap.log` still holds 738 test sections. It can only be rewritten while no `TapWriter` holds an fd, so NIB2-91 waits for a planned API stop.
- **Zero-inference residuals filed rather than buried.** NIB2-90: two openai/v1 tests fail only when run in a particular order, and they reproduce on unmodified `origin/main`, so orch `66ef96b8` is exonerated. The task is to find the leaked state and prove the fix with two run orders. NIB2-88: the opencode event reaper's relaunch step appears in no cold-start document, because the container has no cron or systemd. `agents/shared/` is human-only, so the step's agent-editable home is the `coordinator-agent` skill's cold start. NIB2-89 generalizes the bus supervisor's H-4 self-restart to every registered daemon. It needs a D9 ack and has no runtime effect while bus_supervisor stays DOWN. NIB2-80/81 were renumbered to 86/87 because they collided with closed items.
- **Compaction (2026-09-27/28).** Closed scope in harness-selection, SSU and the non-inference backlog moved to `handoffs/completed/` siblings, and each active file gained a *Start here* block and a *Completed Scope* table. Removed lines were spot-checked against the files at `d3b960cc`: every closed ID reappears in its sibling, with link paths rewritten. No history was lost ([Knowledge Management](knowledge-management.md) has the convention).

#### Source References

- [harness-selection-and-integration.md](../handoffs/active/harness-program.md#track-harness-selection-and-integration) — HS-OD-10 defect, fix, closure and planner check; HS-4 P4-pre tick and TE-1 progress; the P0.4b → P0.4c → P0-split queue.
- [Harness selection completed sibling](../handoffs/completed/harness-selection-completed-through-2026-09-27.md) — where HS-1/2/3, Phase 0, HS-TD-4, HS-18 and HS-19a stage 1 now live.
- [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — A-5 folded into SSU-F17, the RI-23a reconciliation note, SSU-F18, surface-manifest counts.
- [Model-stack completed sibling](../handoffs/completed/model-stack-single-source-update-pipeline-completed-through-2026-09-27.md) — closed SSU-F2/F3/F5/F9a/b/d/e/F12/F14/F15.
- [non-inference-backlog.md](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-86..91, the renumbering, the tap purge record.
- [Non-inference backlog completed ledger](../handoffs/completed/non-inference-backlog-completed-through-2026-04-12.md) — Round 1 and Round 2 closed items through 2026-09-27.


### Compiled Update — 2026-10-03: the 27B planner gap is mostly the model, and the harness defects are generic

**Confidence:** the C95 results are **observations**. n is tiny (2–4 calls per arm) and grading was blind, so treat
them as indicative. The defects D1–D8 are verified from wire bodies, server logs and the prefill-share analysis.
OAB-35 is verified: a regression test reproduces the crash on the old code.

- **The question, from DS41-C83.** The C83 analysis attributed the 27B planner gap as roughly 45% capability, 40%
  harness and 15% scheduling.
  - The 27B had the zmm-widen idea, lost it to compaction, and then rejected it on a wrong "DRAM-bound" premise.
  - There was no critic bias: the deepseek critic accepted the 27B's proposals 9/13 times, and its own 6/11.
  - Its effort setting never reached the server, and the fast lane got 2–10x more calls.
- **DS41-C95 replay.** Fixed planning contexts were sent to the 27B under several harnesses, with a blind
  claude-opus-5-5 grader and no contaminated calls. P(keep) by arm:
  - as-ran DeepSeek: 0.75 (3 exact, 0 factual errors);
  - as-ran 27B: 0.0;
  - 27B × codex, inline context: 0.50 (both partial);
  - 27B × Hermes: 0.33;
  - 27B × opencode: 0.25;
  - 27B × codex, variable context: 0/2, no reply on either call.
- **Reading the C95 results.**
  - **Capability dominates.** No 27B arm produced an exact keep. The 27B made 2–3.5 factual errors per proposal,
    and gave no reply within about 90 min on half or more of its calls.
  - **The harness matters some.** Codex with inline context was the best arm, and it recovered the +12% idea that
    the as-ran 27B had lost to compaction.
  - **Tool-fetched context hurt the 27B here:** 0/2 replies against 2/4 with inline context.
  - **Reasoning carry-over differs by harness.** Codex resends its reasoning items, opencode drops them, Hermes
    resends none, and the orchestrator REPL rebuilds each turn without them.
  - DS41-C103 records the recipe if the 27B is ever reconsidered as a planner: codex with inline context and a
    longer budget. The 4500 s budget was the main failure.
- **UFH-14: eight harness and serving defects** (operator directive: fix every one, model-agnostically, demonstrate
  on the 27B, then audit). In 6 of 8 no-reply calls, a keep-class candidate was already in the transcript.

  | Defect | What goes wrong |
  |---|---|
  | D1 | The client stream idle timeout (codex ~300 s) is shorter than a long silent prefill. The abandoned request keeps prefilling. |
  | D2 | Compaction changes the prompt prefix (codex sends `tools=[]`), forcing a cold re-prefill of 79–94k tokens. |
  | D3 | Compaction drops the task prompt (opencode). |
  | D4 | No answer protocol: the model explores past its budget with a candidate in hand. |
  | D5 | Parallel arms start together on the same context and each prefills cold. |
  | D6 | The unified pool overflows under concurrent long contexts. |
  | D7 | Concurrent long prefills stall decode in the other slots. |
  | D8 | Serving telemetry gaps. |

- **UFH-14 plan.**
  - **Phase A (27B demo):** an F12 run with a 1 h idle timeout, compaction at 150k, a JSON-first answer, a forced
    answer at 65% of budget and an 8k thinking cap. Also prefix warming with staggered starts, and compaction that
    keeps the prefix.
  - **Phase B (generalize):** derive each client parameter from the server's measured prefill rate and slot context,
    never hard-coded per model. B2 (the token gate) and B5 (telemetry) are done; B3 (KV sizing) is signed. B6 is an
    OpenAI-compatible passthrough on :8000, so experiments go through the gate.
  - **Phase C:** a holistic audit with a delete-lens, after the Phase A verdict.
- **OAB-35: the dict idiom crashed REPL calls** (orch `2d97ade2`).
  - Models write `context.get('inbox', '')`. `ContextBundle.get(path, max_chars=None, offset=0)` read `''` as
    `max_chars`, and `int('')` raised.
  - The model repeated the line for six turns and escalated, and the API returned HTTP 500. This blocked C95's
    orchestrator-REPL arms.
  - Fix: a non-numeric second argument, or `default=`, is now a dict-style default.
  - OAB-36 documents the idiom in the root block. That changes the prompt bytes, so it lands between experiment arm
    pairs and updates the golden test.
- **A C95 harness defect.** The run-1 wire proxy died on SIGTERM without closing its gzip stream, which lost every
  run-1 `result.json`. The results were rebuilt from the intact harness outputs (marked `recovered_by`), and the
  new proxy closes its logs on SIGTERM.

#### Source References

- [Agentic serving harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) — UFH-14: evidence, D1–D8, phases A-C.
- [DeepSeek-V4.1-Flash evaluation](../handoffs/active/deepseek-v41-flash-evaluation.md) — DS41-C83, C95, C102, C103.
- [2026-10-01 ak-ds41-main progress](../progress/2026-10/2026-10-01-ak-ds41-main.md) — the C95 arm table, reasoning carry-over, the proxy defect.
- [2026-09-30 ak-ds41-main progress](../progress/2026-09/2026-09-30-ak-ds41-main.md) — the C83 planner-gap verdict.
- [AutoKernel orchestrator actor backend](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend) — OAB-35 root cause and fix, OAB-36.
- [Prefill/decode share review](../docs/reviews/prefill-share-20261003.md) — the serving evidence behind D5–D8.


### Compiled Update — 2026-10-06: future launcher references and retained reports cross ownership boundaries

A clean, idle worktree can remain required by a future launch. Cleanup must inspect process environments and argv, recent launcher/watchdog scripts, scheduled jobs, frozen campaign inputs and explicit KEEP markers, then apply the existing identity and trash-first checks. The October 4 removal of a worktree exported as `EPYC_ROOT_REPO` broke the next DS41 claim despite passing cwd/open-file checks. Scratch declarations make created paths enumerable; a declaration never overrides protected harness state. Claude/Codex transcripts, backups and other agent-harness state remain excluded, and the Codex retention reaper is report-only. The narrowly authorized OpenCode event-table reaper does not authorize another reaper.

CPU admission for the project GitNexus wrappers now requires eight distinct single-link lock files, four GLOBAL and four build, with actual write flocks attributed to one live same-UID ancestor. Refusal precedes downstream mutation; the nontruncating writer lock survives child/exec and contention returns 75. This is point-in-time wrapper admission. It establishes neither continuous owner supervision nor canonical-index recovery: the host index remains untrusted. NI05-76's original native test has 103 descriptive controls within one testcase, not 103 independent testcases; public metadata excludes hashed private inputs and cannot independently reopen the entire proof.

Delegation's compact loop telemetry and user-visible report are separate products. DCP-13 removes an unreachable `fetch_report` instruction and returns the retained full report on user cache hits; legacy entries lacking the full report miss that path. Native fixture acceptance covers the contract, not inference quality or live cache performance. The source-handoff changes do not close inference-dependent comparison arms.

#### Source References

- [Cleanup reference check](../docs/guides/agent-workflows/cleanup-reference-check.md) — future references, protected harness state and the narrow exception.
- [Handoff index authoring](../docs/guides/agent-workflows/handoff-index-authoring.md#scratch-roots--every-handoff-declares-where-its-scratch-lives) — scratch boundaries and load-bearing markers.
- [GitNexus compute claims](../docs/reference/gitnexus-compute-claims.md) — point-in-time admission and original native control counts.
- [Delegation context preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — DCP-13a/b source acceptance and remaining inference arms.

### Compiled Update — 2026-10-20: the harness-improvement loop gets a matched-budget gate before its first suite run

**Confidence: verified** for what the handoff files; the underlying paper reading is corrected, not independently re-measured here.

The harness-improvement-loop handoff added HIL-7, a zero-inference amendment to the HIL-2 design: a pre-first-suite-run checklist requiring (1) a task-level baseline at the identical rollout count beside the paired incumbent-versus-candidate arm, (2) proposer, meta-agent and summariser tokens counted in the budget, (3) disjoint train, validation and test splits with selection on validation only, (4) reporting with and without the verification signal, (5) at least two runs with a confidence interval and a stated minimum detectable effect, and (6) an unmodified-harness control on the same split. Items 2, 5 and 6 are labelled EPYC additions beyond the paper protocol, and each item maps to an existing P-AB-1 / P-QUAL-PROMO hook or is listed as a human-amendment candidate. HIL-8 is done: the stale v1/v2 readings of that paper in the intake index and the benchmark-methodology wiki page were corrected to the v4 reading (held-out average +0.0 over three models at n=34 with no CI, not +0.6).

Four further harness-evolution papers sit in a primary-read queue with only Stage-1 reads; nothing in them is verified and none is cited. The trigger is the operator selecting the HIL architecture (HIL-6 / OP-HIL4) or the first suite design being opened, after which Stage-2b runs on whichever bears on the chosen proposer, memory-revision or ablation design. The runtime loop itself has not started and the 2026-09-16 deferment stands.

#### Source References (2026-10-20 agent-architecture delta)

- [Harness improvement loop](../handoffs/active/harness-program.md#track-harness-improvement-loop) — HIL-7, HIL-8 and the primary-read queue.
- [Delegation context pre-assembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly) — the DCP-6 matched on/off design HIL-7 mirrors, and its default-off status.
- [Conversation stack](../handoffs/active/speech-and-multimodal.md) — a second harness-adjacent consumer of pre-declared bake-off rules.
- [Wrap-up intake progress note](../progress/2026-10/2026-10-20-wrapup-intake-20261020.md) — verification that the filed IDs resolve and that HIL-8 is the only flip.

### Compiled Update — 2026-10-21 (sweep 3): the harness-cluster intake adds an isolation and reporting contract to the improvement loop

- The 2026-10-20 harness-cluster intake (operator-approved; plan sha256 `1dc83054...3f3967`, applied 2026-10-21) extended the HIL-2 pre-first-suite-run checklist from six to twenty-two items. Item 7 requires executor and proposer isolation from answer keys and labels: egress blocked to answer-key and benchmark-data hosts (or a no-egress sandbox), the AP-54 eval fence armed on both arms, a marker/path tripwire on every context handed to the proposer and every persisted lesson, a seeded decoy-rubric canary that must never reach proposer context, and a proposer trajectory view that carries no success, score or judge claim. Item 12 requires that every model-invoked feature record a mechanical invocation rate per consuming model (a null is evidence about content only when the feature was invoked) and that arms containing deterministic code report the share answered with no model call and be labelled solver/router arms, not model-capability claims. Item 10 holds the "peak and rollback" harness-growth criterion as a hypothesis until a powered run exists. ([design doc](../docs/design/harness-improvement-loop-design-20261006.md), [HIL handoff](../handoffs/active/harness-program.md#track-harness-improvement-loop), HIL-9, 2026-10-20)
- HIL-11 records the HIL-6 pilot requirements as design text only (the 2026-09-16 deferment on running a loop stands): at least two cycles with an arriving split between them, a stalled round 2 counted as a KEEP_BASE outcome rather than a failure, and a one-cycle gain explicitly not evidence that the loop compounds. HIL-10 adds an evidence note to the HIL-4 decision package without selecting an option; the primary-read queue was closed for intake-1995, 1999 and 2008, while intake-1992 stays Stage-1-only by operator ruling. ([HIL handoff](../handoffs/active/harness-program.md#track-harness-improvement-loop), HIL-10/11, M14)
- Delegation: DCP-14 is a zero-inference propagation audit joining parent and child prompts on `parent_request_id` in the inference-tap events, reporting per role the share of parent format constraints, option lists, ids and output schema that reach the worker input with a rule-based detector fixed before the run; delegation-arm tuning (M12) waits for it. ([DCP handoff](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), 2026-10-20)
- PromptForge: MHS-13/14 specify (spec only, no run) a scoped-propose-plus-KEEP_BASE composer and optional falsifiability fields on the `PromptMutation` record (trigger condition, predicted fixed/at-risk tasks, attribution signature, no-trigger control slice, activation beacon). ([MHS contract](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract), 2026-10-20)

Sources: [design doc](../docs/design/harness-improvement-loop-design-20261006.md); [harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop); [delegation-context-preassembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly); [promptforge-mutation-safety-contract](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract); [stage-4 progress](../progress/2026-10/2026-10-21-harness-intake-stage4.md).

### Compiled Update — 2026-10-21 (sweep 5): the L2 failure scan meets real traces, and the traces turn out to lack steps

**Confidence: verified** for the implemented code, the tests and the measured counts. The calibration numbers come from injected-behaviour sets and say nothing about natural recall.

- **HIL-13, first baseline report: task-level only.** The report covers 11,942 failed and 137,358 passed tasks from `logs/progress`.
  - **Domain split.** infra 224, model_api 1,746, agent 202, none_wrong_outcome 9,770.
  - **Mechanical signature.** 55 of 11,942 (0.46%), all truncation.
  - **What it cannot see.** The recorded traces carry no per-step tool events, so zero-step, loop, tool_error and step-ratio are **unobserved, not absent**. HIL-12 item (3) stays unfilled.
- **HIL-13a: step-level capture exists now** (orchestrator `076c5ea7`).
  - **The flag.** `step_event_logging` is default-off, byte-identical when off, and a sibling of `observed_dependency_logging`. It writes `tool_step` rows from `_invoke_tool`, `ExplorationLog.add_event`, four `combined_ops` registry calls that bypassed both hooks, and final/no-call turns.
  - **Fixtures.** zero_step, tool_error, truncation, loop, premature_wrap_up and invalid_invocation each fire on their fixture.
  - **Still not captured.** `exit_status`, `tokens_in`, `ctx_limit` and `step_cap`.
  - **Next run.** HIL-15a (inference queue) runs with both flags on, so one window feeds HIL-13 and the dependency AUC table. The report is filed only if the session-id = task-id join actually joins.
- **HIL-14, partial calibration on external sets.**
  - **Who&When Pro** (6,257 traces of injected behaviour). The loop detector (N=53) scores precision 0.264 and recall 0.623, against a length baseline at recall 1.0 and precision 0.170. premature_wrap_up and output_format have recall 0, because those frameworks have no mutating tools and no schemas.
  - **TraceElephant** (218 traces). The detector's first event lands within 5 steps of the human decisive step 9 times. The last-step baseline does so 72 times.
  - **KernelBench-Hard** (20 files). tool_error fires 9 times, loop and zero_step once each. truncation, premature_wrap_up and invalid_invocation fire on none.
  - **TRAIL.** Not done: the dataset is gated, and the HF token is an operator item (HIL-14a).
- **HIL-15: observed dependency logging.** It is built behind a default-off flag, with loader and controls: run size, composition, a degree-matched counterfeit and a task-resampled interval. The real AUC-over-run-size table does not exist yet, because there are no flag-on traces.
- **HIL-12 spec audit.** Three mapping rows were not covered by exact text and are now in the design doc:
  - an expected-null note when execution defects are near zero (TRAIL humans labelled Formatting plus Instruction Non-compliance as 353 of 841);
  - a last-event sanity baseline for the `first visible deviation` label;
  - a control ladder for structural-signal claims (run-size, composition, task-level resampling, degree-matched counterfeit).

  The AHE evidence row (`intake-1132#record`) was corrected in two places. Its regression prediction is about 2x random (precision 11.8% and recall 11.1%, against random 5.6% and 5.4%), not "near random". The k=2 pass rule was added to its caveats.
- **Smaller closures.** DCP-17 adds report-only sub-ask enumeration columns to the DCP-14 detector; the fixture reads 3 / 2 / 2. CME-7's CL-Bench local-endpoint adapter is built (research `b4c0c6b48`). The same-shape shims for SkillGenBench, AutoSkill, AgentBreeder and the safety-under-scaffolding repository are recorded as M27 build-cost items. A missing local-endpoint path is a build cost, not a reason to decline.

Sources: [Harness improvement loop](../handoffs/active/harness-program.md#track-harness-improvement-loop), [Harness improvement loop design](../docs/design/harness-improvement-loop-design-20261006.md), [Progress dpf-hil](../progress/2026-10/2026-10-21-dpf-hil.md), [Progress hil13a](../progress/2026-10/2026-10-21-hil13a.md), [Delegation context pre-assembly](../handoffs/active/context-and-token-economy.md#track-delegation-context-preassembly), [Conversational memory eval instrument](../handoffs/completed/conversational-memory-eval-instrument.md)

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **HIL-15b flag-on run missed its pass band.** 80 task runs (20 tasks x 4, join 80/80 step-bearing) gave 69/80 pass (86%) against a 30-70% target; 15 of 20 tasks went 4/4, `strtrap-hard` 1/4, `runs-hard` 0/4. That yields 11 failed recordings (HIL-16a needed >= 3) but only 5 outcome-variance tasks against HIL-18a's ~10, so a harder task set is decided by HIL-18a's ranking power.
- **HIL-16a done: 80/80 recordings verify clean**, including all 11 failed-task recordings (CAS blobs and hash chain), which unblocks HIL-16b's real-recording prefix replay.
- **HIL-15c: both L2 mechanical signatures are conformance-only, not failure detectors.** Predeclared floor: 95% task-bootstrap precision lower bound >= 0.5 and recall >= 0.5. `premature_wrap_up` fired once (1/1, recall 1/11 = 0.09); `zero_step_violation` precision 6/40 = 0.15 (CI 0.03-0.32), recall 6/10; the 34 false fires are passes that answered without the tool the prompt required. Earlier RUN-1 re-measure showed 0/34 and 2/22 precision; fix `13e693a4` counts a successful read-back after the last mutation as verification.
- **Candidate `no_final_step` is provisional.** Offline precision 6/8 = 0.75 (CI 0.50-1.00), recall 6/11 = 0.545; clears the floor only at the boundary and is task-clustered. HIL-15d replicates it on the HIL-18a spectrum replays before it enters `CATEGORIES`, the report schema and the belief adapter.
- **UFH14-LB7 ended UNATTRIBUTED** (6/6 sessions, 18/18 turns parsed). ON stall gap was 42.7 / 33.6 / 47.6 s versus 1.05 / 1.02 / 0.24 s OFF; median share of the extra wait: other-slot prompt load 0.51, own prompt load 0.28, neighbour idle save 0.23. The OWNER rule needs f >= 0.5 in every pair (0.475 in one) and SHARED needs the top two to sum >= 0.8 (0.792), so neither fired. Copy throughput is 0.117 GiB/s, transfer-count bound. UFH14-LB7.1 adds default-OFF timing probes (`LLAMA_LB7_PROBES`, branch `experimental/ufh14-lb7-1-probes-20261023`, +288 lines) and re-runs the same ABBAAB replay.
- **Turn-1 grammar default `off` is live** since the 14:59:25Z API reload; the 14-day classification clock earliest ends 2026-11-06T15:00Z.
- **Dev-harness mining DHM-4: operator chose a 30-item pilot first**, then the remaining 70 only if categories separate (`REVISE_CATEGORIES` if `other` > 25% or any label used < 2 times).

Sources: [Harness improvement loop](../handoffs/active/harness-program.md#track-harness-improvement-loop), [Agentic serving harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes), [Dev-harness trace mining](../handoffs/active/memory-program.md#track-dev-harness-trace-mining)


### Compiled Update — 2026-10-27: separate merged actor guards from registration-only recovery

**Confidence: verified** for the owner-confirmed source merges and native registration record. OAB-30's continuation-after-keep fixture and INF78's per-file code-budget ratchet are merged and owner-confirmed. Separately, the ORCH recovery result proves native registration only (20 entries, 19 unchanged, 3,804 hashes, 0 mismatches); consumer query was NOT_RUN and risk NOT_ASSESSED. T1-A's same-entry process-limit gate is accepted on a private pushed branch, not canonically merged or deployed. Keep these as separate gates: code merge, native registration, and same-entry launch acceptance do not imply consumer execution or deployment.

Sources: [actor-backend handoff](../handoffs/active/autokernel-loop.md#track-autokernel-orchestrator-actor-backend); [non-inference WS58 checkpoints](../handoffs/active/engineering-hygiene-backlog.md); [2026-10-27 wrap progress](../progress/2026-10/2026-10-27-codex-ni-01a16d6b.md); [WS58 results harvest](../progress/2026-10/2026-10-27-workspace-58.md).


### Compiled Update — 2026-10-27: resource admission evidence

A focused process-limit proof distinguishes the process address-space ceiling from the row RAM reservation: the same-entry fixture passed with a 176 GiB process limit against a 192 GiB reservation, refused an 8 GiB ceiling for the declared 176 GiB process limit, and refused 193 GiB above the 192 GiB reservation. These are separate checks; a focused preflight pass establishes readiness only for its scoped entry and does not book or replay a workload. The KPF R14 attempt also exposed ordering: the grant must exist before creating the writer/arm, otherwise the writer can wait on a grant that the same transaction has not yet created; at the 08:32Z cutoff the first armed attempt was unplaceable and recovery was still required. The later scoped C5 checks establish row validation and grant admission only; no graph query or full CPU replay is claimed.

Sources: [2026-10-27 wrap progress](../progress/2026-10/2026-10-27-codex-ni-01a16d6b.md); [KPF R14 handoff](../handoffs/active/kv-cache-program.md#track-kv-prefix-fork-and-paged-attention); [C5 graph handoff](../handoffs/active/speculative-decoding.md#track-speculative-decoding-mtp-refresh).

### Compiled Update — 2026-10-27 (operator wiki sweep, workspace-58)

**Confidence: verified** for test counts and accepted sources; nothing here is merged-to-main or deployed unless stated.

- **The audit's root causes (17 units, 382 findings).** First, there was no feedback loop: the orchestrator suite could only run on the production host, there was no orchestrator CI, and the AutoKernel guards workflow was disabled after 168 red runs (476 failed + 87 errors on 2026-10-07, about 42% real regressions). Second, growth without deletion: insertions outran deletions about 10:1, and AutoKernel grew from a 3,450-LOC loop budget to 95,260 code lines. Third, copy-paste drift: duplicated lanes and helpers had already diverged into real bugs. ([audit progress](../progress/2026-10/2026-10-24-refactor-audit.md); [audit checkpoint](../progress/2026-10/2026-10-24-refactor-audit-01a16fc3.md); [refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10))
- **Reviewed source packages (private branches, candidate review only):** O3 config/registry (548 checks; concurrent registry-load backoff 12 attempts -> 1); O4 REPL correctness (557 tests, 8 parent negative controls fail as expected); O6 scripts cleanup (190 launcher + 395 coverage tests, four 100% floors); P1 autopilot loop (19 focused / 561 broad); P2 safety gate (1,018 tests); P3 actions/planner/journal; K2 AutoKernel guards C4-08 (fail-closed resolved-path containment), C4-16 (exact Fraction quantile ceiling: legacy Decimal 11 vs exact 12) and C3-02 (no stdlib `resource` shadowing). ([refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10); [REPL validation](../progress/2026-10/2026-10-25-repl-validation-01a16fc3.md); [K2 guards](../progress/2026-10/2026-10-25-k2-guards-01a16fc3.md); [O6 checkpoint](../progress/2026-10/2026-10-25-cleanup-validation-01a16fc3.md))
- **Integration candidate `85195511`:** 2,897 passed, 8 skipped, 0 failed of 2,905 against immutable base `84f6f6f1`, with all four coverage floors at 100%. The O8 CI strict-collection parity proof is 20,658 baseline / 20,666 candidate (0 removed, 8 intended additions). The B2 full baseline is 31 failed / 20,517 passed. These validate one private candidate, not a merge. ([10-26 checkpoint](../progress/2026-10/2026-10-26-refactor-next-packages-checkpoint-01a16fc3.md); [10-25 checkpoint](../progress/2026-10/2026-10-25-refactor-next-packages-checkpoint-01a16fc3.md); [refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10))
- **Validation runners can fail on their own ordering.** P1's record says `hash=1` FAIL because `run-validation.sh` compared hashes before writing the after-hash; acceptance used independent unchanged-byte proof instead of a rerun. Three earlier scorer failures were a test-fixture `sys.modules` leak, not a production defect. ([loop acceptance](../progress/2026-10/2026-10-25-loop-acceptance-closeout.md); [O6 checkpoint](../progress/2026-10/2026-10-25-cleanup-validation-01a16fc3.md))
- **Retirements on the candidate branch:** the orchestrator `question_pool.py` shadow plus its v1 importer, and the deprecated orchestrator v1 tree; research stays canonical. ([eval-tower-architecture-audit-2026-07-20](../handoffs/active/eval-tower-program.md#track-eval-tower-architecture-audit-2026-07-20); [learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller); [root integration](../progress/2026-10/2026-10-24-root-integration-01a16fc3.md))

Sources: [refactoring-multirepo-2026-10](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10), [audit progress](../progress/2026-10/2026-10-24-refactor-audit.md), [resume](../progress/2026-10/2026-10-24-refactor-resume-01a16fc3.md), [10-25 checkpoint](../progress/2026-10/2026-10-25-refactor-checkpoint-01a16fc3.md), [10-26 checkpoint](../progress/2026-10/2026-10-26-refactor-next-packages-checkpoint-01a16fc3.md), [Codex NI 0758](../progress/2026-10/2026-10-26-codex-ni-01a16d6b-0758.md)

### Compiled Update — 2026-10-27 (operator full wrap-up, Codex NI, cutoff 14:56:35Z)

**Confidence: verified** (accepted task receipts and source records listed below).

HIL-15b’s native pilot had started by 14:07Z and remained partial at the cutoff, with no aggregate verdict. UFH-12 R3 validated a private copy with 65,942 vectors and 32 TaskEmbedder queries (minimum cosine 1.0 against strict 0.99999), but no production adoption occurred.

Sources: [HIL-15](../handoffs/active/harness-program.md#track-harness-improvement-loop) · [UFH-12](../handoffs/active/harness-program.md#track-repl-embedding-retrieval) · [Codex full wrap](../progress/2026-10/2026-10-27-codex-ni-full-wrap-1456.md)

### Compiled Update — 2026-10-27 (incremental full wrap, 16:26:29Z): owner-watcher handoffs and IPC priority

The 16:20Z owner close recorded four queue/placement misses: a DF2 resume watcher left the FILLERS PID stale; a Q38 admission used a global checker with a local engine; a CT21-after-R15 watcher exited before updating FILLERS and the queue; and the quarter writer placed the INF-75 canary on 48–71 while a DF2 download held q2. These are observed incident details, not a ratified process change. Separately, native inspection of the running Claude Code 2.1.306 binary verified that routine approved notices sent with priority `now` can interrupt an active tool, while `next` queues. The tested v2 helper sent one notice with `next`; its local receipt is socket-sent, while consumption remains pending. This does not establish the cause of every prior cancellation or authorize altering operator STOP instructions.

Sources: [WS58 16:20Z close](../progress/2026-10/2026-10-27-workspace-58.md); [Codex full wrap](../progress/2026-10/2026-10-27-codex-ni-full-wrap-1625.md); [owner watcher notes](../.claude/skills/inference-backlog-scheduling/references/owner-watchers.md); [non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md)

### Compiled Update — 2026-10-29 (wrap-up sweep, delta over 2026-10-27)

**Confidence: verified (source + tests); throughput of the parallel launcher is not measured.**

- **KVU-13a landed** (orchestrator main `61c4763b`): inherited `LLAMA_ARG_*` defaults no longer silently change managed argv recipes, and auxiliary services receive `LD_PRELOAD` / `SHIM_NPROCS` only when their service declaration provides them. Hostile-parent controls cover canonical and alias llama roles, future-prefixed knobs and parent-dict immutability; 99 tests pass (two environment-dependent deselected).
- **Parallel parser dispatch:** twenty PIP-02 ODL replacement shards request up to twelve workers (two distinct CPUs and a sidecar port each) with a 96 GiB RSS guard and owned-subtree cleanup; a control drained in 29.92 s. This proves launcher entry and cleanup, not twelve-worker throughput.
- **PROFILE-6 stayed unrun:** free space fell below the 150 GiB floor and the native profiler has no verified aggregate write cap, so no smoke reservation was qualified.

Sources: [parallel dispatch and env repair](../progress/2026-10/2026-10-29-codex3-parallel-dispatch-and-env.md); [PROFILE-6 capacity checkpoint](../progress/2026-10/2026-10-29-codex3-hsf-profile6-capacity.md); [session-bus-thin-dispatcher](../handoffs/active/coordination-and-churn-pipeline.md).

### Compiled Update — 2026-10-30 (operator wiki sweep, workspace-58): worktree disk emergency and agent-side repairs

**Confidence: verified** (progress records and checked backlog boxes); causal remarks are marked inferred.

- **Disk fell to the 150 GiB floor and every run was held; the root cause was git worktrees.** 561 trees held 471 GiB because Codex sessions create one checkout per task or smoke and rarely land or remove them. The `.partial` files were hardlinks, so deleting them freed only 1 GiB. Triage removed 4 trees and promoted 4 docs-only branches; `worktree_gate.py` removed 66 clean+landed trees at a 1-day idle threshold; renaming 61 obsolete launchers to `*.sh.retired-20261030` (operator-approved) freed 9 more. Free space went from 151 to 371 GiB. About 67 content-safe trees stay blocked by `.env`/`.bash`/campaign-input references and age out around 11-20 to 11-27. Per-owner split: refactor 60 trees / 42 GiB, NI 35 / 23.5 GiB, other 318 / 264 GiB. ([workspace-58 log](../progress/2026-10/2026-10-30-workspace-58.md); [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md) LOOP-35, LOOP-39, LOOP-41)
- **What counts as landed depends on the repo.** `worktree_gate` compared every repo to `origin/main`, which in llama.cpp does not exist (`origin` is upstream), so 39 trees read unverifiable. Kernel trees now count as landed on the frozen production tip or an `ak/champion/*` tip, and an unknown base stays non-removable (2026-11-09; `handoffs/active/engineering-hygiene-backlog.md` NIB2-77, `progress/2026-11/2026-11-09-workspace-f2.md`, `scripts/system/worktree_gate.py`).
- **Codex lane retirements preserved evidence before removal.** The NI worktree retirement removed 10 task trees (~3.30 GiB by `du`; paired `df` deltas are shared-volume samples, not exclusive attribution); the ROOT NI pass removed 68/68 `codex-ni*` trees, all through `worktree_gate.py` with no force/prune/gc. Original heads are kept under `refs/retirement/20261030-root-ni/*`, branch refs are retained, and dirty/untracked bytes are archived with hashes. A separate pass sparsely omitted duplicate tracked artifact views from 33 clean, landed NI worktrees (11,195,887,616 bytes reclaimed on the 30 sampled), leaving 157.3 GiB free. ([worktree retirement](../progress/2026-10/2026-10-30-codex-ni-worktree-retirement.md); [root legacy retirement](../progress/2026-10/2026-10-30-codex-ni-root-legacy-retirement.md); [daily log](../progress/2026-10/2026-10-30.md))
- **Idle Codex sessions ("Goal stalled") were reached through tmux send-keys** (windows agent:2 NI, agent:3 refactor, agent:4 codex3) and all returned to "Pursuing goal". The standing order is that each session cleans its own worktrees when its task lands. Automating detection and nudging is open (LOOP-38), as is a per-owner worktree-size scoreboard (LOOP-37).
- **Keeper v6 is live** (relocatable rows plus code-vaulting idle reap; pin committed on main, 49ec30c39). INF-12 r11 had been blocked by the reap gate's `log_consumer` rule; the field was added and the row armed (LOOP-36). ai-sessions backups (3 x ~9 GB nightly) await an operator retention decision (LOOP-40).
- **Scorer quality priors are live-only.** `_baseline_quality_by_role()` excludes records not marked `live_stack` (one measured non-live record, `qwen36_35b_a3b_mtp_q8_local`, was affected); direction and 0.75 reference unchanged, 102 q_scorer/q_reward tests passed, no live reload. ([daily log](../progress/2026-10/2026-10-30.md), orchestrator commit 0815be05e)
- **P6.7 closed:** `/api/loop/health` now folds the loop verdict with the operator-gate bundle's five-state verdict (`relevant`->ok, `absent`->absent, others->degraded); the global `/api/health` is unchanged and nothing was deployed. **D-f3a** graph-snapshot retention (100 runs x 100 rows) is implemented and published but stays unchecked pending live-volume confirmation with D-f1.

Sources: [workspace-58 filing](../progress/2026-10/2026-10-30-workspace-58.md), [daily log 2026-10-30](../progress/2026-10/2026-10-30.md), [NI worktree retirement](../progress/2026-10/2026-10-30-codex-ni-worktree-retirement.md), [ROOT NI retirement](../progress/2026-10/2026-10-30-codex-ni-root-legacy-retirement.md), [non-inference-backlog](../handoffs/active/engineering-hygiene-backlog.md), [autokernel-rebuild-program](../handoffs/active/autokernel-loop.md#track-autokernel-rebuild-program)

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for the recorded native counts (small, partial diagnostics); no EVL-34 Step 3, PAW-3 or HIL-15b parent gate closed, and every comparison below is descriptive.

- **REPL vs ReDel: naturally unforced delegation is real, but no completed delegation-positive A/B exists.** R10 (20 cells) gave exact match REPL 4/10, ReDel 3/10 with zero delegation, verdict INCONCLUSIVE_NO_DELEGATION. In the R11 v6 pilot the registered delegation predicate held in 7/10 ReDel cases (OBSERVED_DELEGATION_NEEDS_AB), but ReDel completed only 4/10 (EM 0/4 known, bounds 0-6/10) and REPL 0/10. Four cases exhausted the aggregate child reservation, one hit a 2 MiB journal bound, one had invalid tool-call JSON. Unknown is not wrong; Step 3 stays open. ([source](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike))
- **R11 cannot be called single-source.** The shared orchestrator checkout fast-forwarded mid-pilot (22:32:07Z during a 21:54-22:36 run) and per-cell imported code versions were not captured, so EM and event counts are located observations, not a reproducible comparison. The v7 successor (DeepDive 39-48) binds an independent lane and rechecks the readset before each exposure; budget is 128 root plus 256 child calls with 4096 reserved output tokens per call, READY only. ([source](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike))
- **PAW compiled specialists: standard arm scores higher than compact on matched A, descriptively.** On the same 64 task/case inputs, exact decoded-output match was 57/64 standard vs 48/64 compact (both right 45, standard only 12, compact only 3, neither 4); standard B alone scored 61/72 and the superlative control binary 8/8, semantic 7/8. All SDK finish reasons are UNKNOWN (truncation not excluded) and the standard-A run's final source check failed (rc1) before offline finalization, so provenance is limited; no PAW-3 or significance verdict. ([source](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists))
- **Most PAW launches failed as harness/admission, not capability.** Compact A/B and the superlative control hit rc127 (host could not exec the region-lock path); standard A lost admission after 7 of 8 program checkpoints; compact B lost admission with task 18's generation outcome unknown. The failed predicate is unrecorded in every admission case, and host-qualified successors followed. ([source](../progress/2026-10/2026-10-31-paw-host-qualified.md))
- **HIL-15b collections end with unknowns preserved.** HIL-15b heavy units 05-20 exhausted as 44 known / 4 unknown / 0 unexposed of 48 (25 observed passes, descriptive bounds 25-29/48); S0 ended 41 known / 4 unknown of 45 and S2 sits at 18/2/25. The R9 rc1 was a validator bug (it demanded dependency-bearing AUC tables from cases that correctly report n_runs=0), repaired offline. Dependency efficacy, difficulty band and HIL-16a/18a gates remain open. ([source](../handoffs/active/harness-program.md#track-harness-improvement-loop))

Sources: [rao-redel-substrate-spike](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike) · [paw-compiled-specialists](../handoffs/active/model-evaluation-queue.md#track-paw-compiled-specialists) · [harness-improvement-loop](../handoffs/active/harness-program.md#track-harness-improvement-loop) · [EVL34 R11 original](../progress/2026-10/2026-10-30-codex3-evl34-r11-original.md) · [HIL15b R9 finalization](../progress/2026-10/2026-10-30-codex3-hil15b-r9-finalization.md) · [PAW host-qualified](../progress/2026-10/2026-10-31-paw-host-qualified.md)

### Compiled Update — 2026-10-31 (evening wiki sweep, workspace-58)

**Confidence: verified** for source/test facts; one-run results are descriptive, not gates.

- FM-7: read-heavy-main share 0.007% post 10-15 (under the 3% rule), so M1 DECLINED; Claude subagents use 60.7% of tokens with a median 49.9k first-request overhead, Codex 68.0% with 21.8k. ([progress](../progress/2026-10/2026-10-31-fm7.md))
- FM-8 added .claude/agents explorer/runner/clerk plus a WARN-mode dispatch audit hook; the checkbox stays unticked pending live dispatch checks. ([progress](../progress/2026-10/2026-10-31-fm8.md))

### Compiled Update — 2026-11-01 (qualification boundaries in agent loops)

**Confidence: verified** for the audit classifications; these findings govern task-state evidence and do not establish agent-quality outcomes.

- The tick audit distinguishes an implementation/preparation checkpoint from the predeclared end-to-end result. It records false completion ticks and born-ticked rows as separate failure modes; both require preserving the original task identity and adding evidence without promoting a partial return into acceptance.
- Agent-run qualification remains staged: a small endpoint smoke may establish a transport path while leaving the actual model request and the historical multi-leg result open. Likewise, RUS-3 and F2 watcher failures remain preparation failures, with their terminal metadata retained and no experiment verdict invented.
- These controls keep the checklist state aligned with what the owning task's acceptance rule actually requires; they do not themselves qualify an agent loop.

Sources: [tick-science audit](../docs/reports/tick-science-audit-20261031.md) · [serving-harness fixes](../handoffs/active/harness-program.md#track-agentic-serving-harness-fixes) · [REPL turn-efficiency handoff](../handoffs/active/harness-program.md#track-repl-turn-efficiency) · [NI wrap progress](../progress/2026-11/2026-11-01-codex-ni.md)

### Compiled Update — 2026-11-01 (incremental source review)

**Confidence: scoped to cited native records and source controls.**

- PromptForge source now isolates mutation work and screens added evaluation-identity reads and force-role removal; static limits remain and live activation is not shown. TOC source implements default-off A/B history and trajectory fields; no A/B result follows. ([mutation contract](../handoffs/active/autopilot-program.md#track-promptforge-mutation-safety-contract); [tool compression](../handoffs/active/context-and-token-economy.md#track-tool-output-compression); [REPL replay](../handoffs/active/harness-program.md#track-repl-turn-efficiency))
- The session-bus source binds spawn notices to a specific usable generation; missing/conflicting legacy evidence stays unknown. A successful local control is not a live delivery claim. ([session bus](../handoffs/active/coordination-and-churn-pipeline.md); [loop fleet](../handoffs/active/coordination-and-churn-pipeline.md#track-loop-owned-fleet-implementation); [fleet backlog](../handoffs/active/engineering-hygiene-backlog.md))


### Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- Planner/critic read-only allowlist is default-off; six focused controls passed. Host failure behavior was simulated and no live enablement or general security claim follows; root 9414032c. [Source](../handoffs/active/autokernel-loop.md#track-agent-collab-rnd-harness)
- Delegation accounting instrumentation is filed; FM-8/9 and large-read/advisor/local-worker changes are conditional proposed work, with no measured trigger outcome asserted here. [Source](../handoffs/active/coordination-and-churn-pipeline.md#track-fleet-fanout-measurement)
- HIL15b v2 source and frozen-receipt fixtures are published; qualification uses a noncohort control. The 20-task x 3 replay live cohort, empirical difficulty band and parent acceptance remain open; no adaptive redraw or efficacy is claimed. [Source](../handoffs/active/harness-program.md#track-harness-improvement-loop)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- OBS-1: `bus_supervisor.sh` folds heartbeat PID identity with an independent proc-argv observation into `present|absent|unobservable` (exit 0/1/3); unknown or disagreeing observations suppress both corrective signal and launch (hosted run 41279642985, 38 passed). The same battery caught and fixed the identical partial-blindness action in `backfill_supervisor.sh`. [progress](../progress/2026-11/2026-11-01-codex-ni-01a16d6b.md), [session bus](../handoffs/active/coordination-and-churn-pipeline.md)
- DP-3 (stale-source check by mtime) is superseded by H-4: the daemon compares its startup-captured committed coordination tree with current HEAD. WS-1: the coordinator's non-peek drain reads worker-checkpoint journals independently of bus delivery and needs an explicit terminal disposition to suppress a notice (36 controls, including the scan-cap starvation case). [progress](../progress/2026-11/2026-11-01.md)
- D-3/OBS-2 hub_supervisor "cannot tell" was implemented 10-31 (ROOT `1b9130e9`); the 11-01 tick is hygiene closure. [dashboard](../handoffs/active/coordination-and-churn-pipeline.md#track-dashboard-architecture-restructure)
- SSU-F11: the registry `recipe:` block was decorative; it now reaches launch env construction, shape/thread mismatches refuse, and `--recipe-process ROLE=PID` compares declared vs actual env/threads (83 + 31 controls). No live attestation. [model-stack pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline)
- The D1-D4 HARD qualification gate is live (LOOP-51): at swap 0 of 23 READY rows were qualified, so new grants stopped until rows migrate to `epyc.ready.v2` (LOOP-52). LOOP-53: the scratch-delete hook advertises an `EPYC_ALLOW_SCRATCH_DELETE` override it never reads. [non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md), [codex-ni](../progress/2026-11/2026-11-01-codex-ni.md)
- CI: main was red since 10-27 (vidya `usage-provenance` fixture) and is repaired with no tests disabled; 730 merged stale branches deleted (LOOP-55), 43 pre-existing test failures remain (LOOP-57). [refactoring](../handoffs/active/engineering-hygiene-backlog.md#track-refactoring-multirepo-2026-10), [codex-refactor](../progress/2026-11/2026-11-01-codex-refactor-01a16fc3.md)
- Lane watchdogs by construction (AKX-AUTO-8) and the CJ-7c paired-edit instrument are source-only. [auto8](../progress/2026-11/2026-11-01-auto8-watchdogs.md), [cj7c](../progress/2026-11/2026-11-01-cj7c-paired-edit.md)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- Single agent vs subagents (intake-2565#record; [w1_agent](../research/deep-dives/ws58-20261031/dives/w1_agent.yaml)), vendor guidance: a single agent with skills "frequently outperformed" subagent designs; the only number is one customer at ~2x. A design heuristic, not evidence for our stack, where delegate() roles are local CPU models. Its fold procedure (golden set, fold one subagent at a time, repeat, keep only if folding scores worse) is adopted: AGENT-1 (routing-intelligence) replays delegation records, noting the three worker roles share one Qwen3.6-35B-A3B-MTP server so folding is free; AGENT-4 warns a small-context worker call can be cheaper per token on a bandwidth-bound CPU.
- C2C KV-cache communication (intake-2559#record, intake-2576#record): +3.1-5.4% over text-to-text on sub-4B multiple-choice receivers, with the latency win exactly the avoided sharer decode; fusers are per pair and HF/CUDA only. Proposed AGENT-5: an offline n=200 four-arm CPU probe with a shuffled-cache negative control, promoting only at >=3 points paired over T2T.
- Octopus (intake-2563#record; [w5_meta](../research/deep-dives/ws58-20261031/dives/w5_meta.yaml)), design analogy only: four mechanisms fix recorded intake failures and are filed as ID-RI-ANCHOR-GATE (script-written anchors, cross-paste detection on `quote_sha256`), ID-RI-LANE-HEAD (`stale_epoch`), ID-RI-STAGE-GUARD (script-formed stage grants) and ID-RI-DECLINE-VOCAB (closed decline codes). Anchor gating proves containment, not entailment.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch b, workspace-58)

**Confidence: verified** — 2 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-20, IDs 2116–2190 — [digest](../research/deep-dives/intake-digests/2026-10-20-ids-2116-2190.md)

- intake-2144#record (Harness Updating Is Not Harness Benefit): Citable for a factorial design separating who writes harness updates from who benefits, skill-load rate and adherence as diagnostics explaining a null harness gain, and one multi-benchmark data point. Verdict adopt_patterns, integrated; linked to harness-improvement-loop and episodic-memory-integrity.
- intake-2146#record (Recursive Harness Self-Improvement): Pattern-level and low relevance: the cost framing and change-record schema are reusable, but the performance and cost headline is not decision-grade because pairwise LLM-judge outcomes are observations under judge dependence. Verdict adopt_patterns, integrated; linked to delegation-context-preassembly.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 3 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2556#record (Triton AI Compiler (PTX Gym agent client)): stage-1 claims confirmed except 'starts from Triton-generated PTX', which is the README's claim, not the code default. Reusable design: plan/candidate/repair loop, unified-diff patch tools, negative 'tried' memory, cost gate, ABBA timing. Integrated via agentic-rocm-kernel-authoring.
- intake-2563#record (Octopus Superintelligence OS): re-dive of architecture, verifier, ledger and security docs; only the design mechanisms are citable as analogies for intake-skill gates, since Octopus reports no measurement and says models do not exercise the self-evolution affordances. Integrated via intake-derived-work-2026-07-25.
- intake-2565#record (Building agents: folding subagents into the main loop): single-vendor guidance with anecdotal numbers only; citable for the 30-50 tool threshold, three keep-a-subagent conditions and the flipped-task fold eval, not as a measured result for our local delegate() roles. Integrated via agentic-serving-harness-fixes and tool-use-eval-contract.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch a+c+e, workspace-58)

**Confidence: verified** — 41 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-21, IDs 2214–2340 — [digest](../research/deep-dives/intake-digests/2026-10-21-ids-2214-2340.md)

- intake-2225#record (Agent Debugger): Citable as a design precedent for the file-system environment and proposer/filter decomposition only; the QC F1 numbers are self-reported and not evidence the debugger works. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2226#record (Agent Skills open format spec): The spec limits frontmatter to six fields, with version, author, tags and trust_level belonging in the metadata string map; B3 export output is therefore non-conformant until fixed. Adopt-patterns; linked to harness-selection-and-integration.
- intake-2227#record (Anthropic dynamic workflows): Cite for mechanisms (plan-in-code, order-based replay with banned nondeterminism, unverified-not-refuted, held-first prefix stagger, schema-validated subagent output), not for any default values. Adopt-patterns; linked to repl-turn-efficiency.md.
- intake-2228#record (Anthropic long-running harness design): Cite for mechanisms (separate evaluator, sprint contract, conditional evaluator, reset-with-handoff versus compaction); the $9 vs $200 cost comparison is not citable. Adopt-patterns; linked to context-folding-progressive.md.
- intake-2229#record (Not All Skills Help (ASSAY)): ASSAY measures per-skill causal effects by randomized masking (Bernoulli inclusion, difference-in-means over masks); dive read main sections and appendices A, H, K, not the template appendices. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2231#record (Pi vs OMP comparison): Verified that OMP costs more time and tokens per task than minimal Pi on SaaS tool use and that harness rankings differ by task; qualitative source. Worth-investigating; linked to harness-improvement-loop.md.
- intake-2233#record (Code World Models for game playing): An LLM synthesizes a Python world model from rules text and five random-play trajectories, refined against generated unit tests; relevant to model-based kernel authoring. Worth-investigating, integrated; linked to agentic-rocm-kernel-authoring.
- intake-2236#record (GRASP skill proposer): Admits a candidate skill-library edit only if it nets fixes over regressions on a balanced held-out probe without regressing beyond the current library; prose sections read, per-cell tables not. Adopt-patterns, integrated; linked to eval-tower-verification.md.
- intake-2238#record (LLM-generated skills for data science): Across 56 tasks, 9 model configurations and 7,560 runs, neither full LLM-generated skills nor ablated variants significantly improved results; narrowed relative to the Stage-1 'fourth regression' label. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2239#record (Right Family, Wrong Skill): Use v4 only: cite the metric design (Recall vs HSR vs CleanHit) and protocol dependence; the v1 zero-exposure result used ground-truth information and is not citable. Adopt-patterns; linked to episodic-memory-integrity.md.
- intake-2240#record (Deep Agents harness engineering): Cite mechanisms only, labelled vendor claim; the 52.8 to 66.5 gain is tuning-set with unreported variance and not a measured harness-only gain. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2245#record (NVIDIA OO Agents (NOOA)): A feature-and-API design for in-process Python-object agents, not a persistence or recovery design, so it supports neither side of the D-f/D decisions. Worth-investigating; linked to repl-session-memory-maturity.md.
- intake-2250#record (NVIDIA SkillEvaluator): Not a fit for M-24: it lints scripts and hygiene rather than literal constants in prose skills. Only its pattern files (as regex seeds) and activation-gate idea are reusable. Adopt-patterns; linked to episodic-memory-integrity.md.
- intake-2252#record (AgenTracer): Take the decisive-error definition and the fault-injection idea; the +18.18% and 'outperforms Claude' claims are not citable and AgenTracer-8B / TracerTraj are not a gold set. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2253#record (agentskills/agentskills repo): AG-01 stands and is stronger than first framed: exports fail the reference validator on four counts (unknown keys, non-slug name, directory mismatch, no nested metadata). Adopt-patterns; linked to harness-selection-and-integration.
- intake-2254#record (Akita Oh-My-Pi vs OpenCode): Cite for the qualitative harness contrast and the multi-harness reviewer-union observation; not as evidence Oh-My-Pi uses more tokens, which was unmetered. Worth-investigating; linked to harness-improvement-loop.md.
- intake-2255#record (Archon): A budget-constrained discrete architecture search over an ensemble/fusion grammar; a comparison point for AutoPilot, PromptForge and HIL rather than an adoptable component. Worth-investigating; linked to repl-turn-efficiency.md.
- intake-2263#record (Verified World Model vs play adequacy): A world model passing transition accuracy 1.0 and 98%+ state accuracy can still lose at play because its under-1% errors are the pivotal dynamics. Adopt-patterns, integrated; linked to agentic-rocm-kernel-authoring.
- intake-2266#record (GRASP code): The regression gate compares a candidate against one fresh unseeded re-run of the incumbent with no variance estimate and an error-handling asymmetry favouring the candidate; the pattern is portable only with fixes. Adopt-patterns; linked to eval-tower-verification.md.
- intake-2279#record (Sharing State Between Prompts and Programs): Cite for an explicit read/write allowlist with a must-assign check enforced by the handler as a published prompt-to-program boundary design, and eager loading as a token-for-steps trade. Worth-investigating; linked to qwen-chat-template-evaluation.
- intake-2280#record (NVIDIA labs-OO-Agents repo): The release lacks the pinned paper revision and result artifacts; the benchmark runner and a process-level sandbox are public, so it is not a reproduction. Worth-investigating; linked to kv-prefix-fork-and-paged-attention.md.
- intake-2287#record (Evaluating Skills, Not Just Agents): Spearman 0.14 means only that two static scans disagree (n=145); -0.018/-0.027 (n=62, wide CIs) says static scores are not a proxy for live lift; Skill Lift 0.21 is a vendor composite. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2288#record (When Skills Don't Help): A 180-run MCP-grounded CTF study (15 challenges x 4 documentation conditions x 3 trials, one model) re-labelled as a skills ablation; the dive narrowed the wave-1 framing. Worth-investigating, integrated; linked to episodic-memory-integrity.md.
- intake-2290#record (SkVM): Across eight models, enabling skills degrades 15 percent of tasks overall (7 percent for Opus 4.6, 25 percent for Qwen3-30B) and leaves 17 percent unchanged. Adopt-patterns, integrated; linked to episodic-memory-integrity.md.
- intake-2292#record (WorldCoder): Builds a Python transition/reward program from interaction data by LLM refinement and plans with it; learning cost is front-loaded and per-action cost is zero LLM calls. Adopt-patterns, monitor; linked to autokernel-research-loop.md.
- intake-2303#record (Exgentic agent-llm-traces): A public message-content agent-trace corpus usable as fixture and replay source; outcome-labelled rather than failure-labelled, and the blog and v1 URL descriptions differ. Worth-investigating; linked to tool-output-compression.md.
- intake-2305#record (GraphTracer): Withdrawn by its authors for a methodology error; no number or claim is citable, and the Information Dependency Graph idea survives only as an untested sketch. Verdict not_applicable; linked to harness-improvement-loop.md.
- intake-2314#record (STRIATUM-CTF): Primary study behind the 180 runs re-analysed elsewhere: 15 CTF challenges x 4 documentation conditions x 3 trials on Claude Sonnet 4.5, with baseline 39/45 and other conditions slightly lower. Adopt-patterns, monitor; linked to episodic-memory-integrity.md.
- intake-2320#record (AgentDebugX): Closed loop of detect, attribute, recover, rerun, with deterministic rule packs (malformed tool calls, no-progress loops, invalid outputs, premature success) before an LLM judge. Adopt_component, integrated; linked to harness-improvement-loop.md.
- intake-2324#record (Failure attribution and critical step prediction): Several claims were withdrawn at Stage 4 for lacking anchored supporting quotes, so they are not citable. Dispositioned integrated with monitor; linked to harness-improvement-loop.md.
- intake-2325#record (smsharma/clax CLAUDE.md history): CLAUDE.md prescribes recording failed approaches in CHANGELOG.md, concise test output, a --fast deterministic subsample and commit-per-unit with no regressions. Adopt-patterns, integrated; linked to autokernel-cross-workload-keep.
- intake-2329#record (GRADE): Gives no labelled corpus and no judge-free failure class; it offers a judge-free execution-feature shortlist whose top-1 edge is not robust, and a control ladder. Adopt-patterns; linked to harness-improvement-loop.md.
- intake-2335#record (REFLECT): Contributes the replay-flip verification idea and its controls rather than a corpus; its WTQ labels show the highest step agreement reported (alpha 0.82). Worth-investigating; linked to harness-improvement-loop.md.
- intake-2336#record (Famas failure attribution): Spectrum-based failure attributor that re-executes the failed task about 20 times, abstracts logs into agent-action-state triples and ranks suspicious ones. Adopt-patterns, integrated; linked to harness-improvement-loop.md.

#### Run 2026-10-22, IDs 2386–2458 — [digest](../research/deep-dives/intake-digests/2026-10-22-ids-2386-2458.md)

- intake-2386#record (Locals): dive narrowed the 83% vs 28% figure to a reply-checkpoint-only ablation that predates the stable-think template and session-start fixes; claims 5-13 were appended. Verdict adopt_patterns; linked to agentic-serving-harness-fixes.md.
- intake-2392#record (CODESKILL): headline narrowed to +11.03/+5.10 (v2) vs +9.69/+4.01 (v1), single run, with only CODESKILL rows changed between versions. Verdict worth_investigating; linked to harness-improvement-loop.md.

#### Run 2026-10-30, IDs 2522–2528 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2522-2528.md)

- intake-2523#record (Mainplane open-source Go agent harness): Mechanism confirmed: the "search tools" are rg via the run tool plus a system-prompt recipe for the .log record format, and continuation is user-issued rather than automatic. Adopt-patterns; handoffs tool-output-compression and repl-session-memory-maturity.

#### Run 2026-10-30, IDs 2529–2534 — [digest](../research/deep-dives/intake-digests/2026-10-30-ids-2529-2534.md)

- intake-2529#record (Bitter Lesson (Sutton)): Confirmed as framing only; intake-2522#record extends it to agent memory without evidence. Knowledge-only.

#### Run 2026-10-31, IDs 2535–2544 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2535-2544.md)

- intake-2537#record (FastContext repository explorer): The abstract headline was overturned as a trained-explorer, total-token claim (same-model rows, main-only tokens). Adopt-patterns; dive-surfaced sources declined at the two-wave cap.
- intake-2538#record (Terminus-4B small agentic model): Headline narrowed to best case, main-only tokens. Adopt-patterns; the Debug2Fix source was ingested as intake-2543#record and other surfaced sources declined at the two-wave cap.
- intake-2543#record (Debug2Fix): Abstract framing narrowed: the lock does most of the work. Worth investigating; single-agent debugging-tool sources declined at the two-wave cap.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch f, workspace-58)

**Confidence: verified** — 1 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-08-21-ids-1218-1251 — [digest](../research/deep-dives/intake-digests/2026-08-21-ids-1218-1251.md)

- intake-1232#record (QiMeng parent paper): The dive found a three-layer system whose central component (LPCM) is unimplemented, with both agents sharing one shape: an outer search over an optimization tree with inner generation plus symbolic verify-and-repair. The artifact worth pursuing is QiMeng-Xpiler. Verdict worth_investigating, dive-verified; handoff agentic-rocm-kernel-authoring.


### Compiled Update — 2026-11-01 (Codex backlog churn flow)

**Confidence: verified for the published workflow and wiring; this is an operating contract, not evidence that the backlog is empty or rows are qualified.**

- Codex workers now follow one five-step loop: prioritize inference rows and their blockers; complete non-inference blockers independent of compute; prepare realistic launchers; let the keeper qualify them with READY-QUAL; then continue until non-inference blockers are exhausted and inference rows are armed. The backlog generator nests declared unblocks under the affected READY row and refreshes the worker views every ten minutes. The flow scoreboard tracks armed rows, blocker closures and idle compute time. The prior 50-tick quota is retired. Workers do not self-qualify: a worker smoke is preparation, while the keeper receipt is the qualification boundary. ([canonical flow](../docs/guides/agent-workflows/backlog-churn-flow.md); [compute-fillers contract](../docs/guides/agent-workflows/compute-fillers.md); [ws58 implementation checkpoint](../progress/2026-11/2026-11-01-workspace-58-churn-flow.md); [NI owner-boundary checkpoint](../progress/2026-11/2026-11-01-codex-ni.md))

Sources: [backlog churn flow](../docs/guides/agent-workflows/backlog-churn-flow.md) · [compute fillers](../docs/guides/agent-workflows/compute-fillers.md) · [ws58 churn-flow progress](../progress/2026-11/2026-11-01-workspace-58-churn-flow.md) · [non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md)

### Compiled Update — 2026-11-01 (keeper refusal handling and DF2 proof status)

Keeper v9 changes qualification scheduling so a pre-run refusal does not consume the one native qualification slot per 120-second tick. Unchanged refusals are memoized against the manifest, reviewed row and FILLERS row; the backlog counts a row as qualified-armed only when its receipt file exists. A worker breaker blocks arming but not keeper qualification. Separately, the backlog generator recognizes `.ended` and `.FILED` terminal receipts for priority-only entries when the READY manifest is absent; its 13 focused tests passed and read-only generation classified four stale DF2 preparation entries as done. These scheduling and task-display changes do not close the underlying science task.

Corrected same-image dirty-replay controls now pass for the small Qwen3.5 0.8B Q8 model on CPU and GPU. The test-only oracle correction preserves both FULL and PARTIAL reference vectors; an omitted-restore negative control still fails. The GPU smoke recorded KFD membership and 2.14 GB sampled VRAM with the frozen v10 libraries. This is a small-model unit gate, not 27B/35B serving parity. DF2-12.1 still needs full-resource calibration, keeper HARD qualification and the 304-identity parity experiment; SL-4's GPU long-context and sustained C8 coverage also remain open. ([DF2 corrected-proof record](../artifacts/coordination/df2-12-1-corrected-native-20261101/README.md); [DF2 session record](../progress/2026-11/2026-11-01-handoff-df2.md); [DF2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build); [keeper v9 flow](../docs/guides/agent-workflows/backlog-churn-flow.md))

Sources: [DF2 corrected-proof record](../artifacts/coordination/df2-12-1-corrected-native-20261101/README.md) · [DF2 session record](../progress/2026-11/2026-11-01-handoff-df2.md) · [DF2 handoff](../handoffs/active/speculative-decoding.md#track-dflash2-block-drafter-experimental-build) · [keeper v9 flow](../docs/guides/agent-workflows/backlog-churn-flow.md)

### Compiled Update — 2026-11-01 (NI qualification preparation and wrap)

The NI D1 legacy-conflict fix is published but awaits the keeper owner installation. INF-12 and SPEC-GRAM.3 native-qualifier successors remain source drafts without keeper receipts; the W5s row was withdrawn before qualification because its fixture omitted the full 4,096-token prefill. The AK-INST-3 audit found current instrument lineage but no qualifying scientific screen, while the old FA4 OFF build row is superseded by a completed build; their broader gates remain open. A source-only stack-priors proposal preserves WARM `live_stack` consumers while excluding non-default roles from seeding; the derived stack-change package remains unsigned. The long-CPU qualifier is an unreviewed draft. A trust-checker false positive on an archived Python docstring was corrected without changing protected boundary files or the archived source. ([NI progress](../progress/2026-11/2026-11-01-codex-ni.md); [checkpoint evidence](../artifacts/coordination/ni-post-a2-wrap-20261101/README.md); [AK-INST handoff](../handoffs/active/autokernel-loop.md#track-autokernel-restart-and-strip); [FA handoff](../handoffs/active/kv-cache-program.md#track-kv-unified-stack-rollout))

### Compiled Update — 2026-11-02 (ws58 intake: Jev harness engineering, Super-agent essay, loop GUI)

- **Typed decisions are a control-flow discipline, not a model** (`intake-2604#record`, external): evidence report passed/failed/unverified with provenance where a worker claim never becomes a result; a registry-only diagnostic selector; a named, exhaustive stop policy; pure-policy replay that reports the first divergence. Its live evidence is n=3 and a fixed diagnostic order matched or beat the model, so it supports the pattern, not Jev. Choice confidence is a p_max gate whose meaning depends on the option count.
- **Thresholds come from held-out real outcomes** (`intake-2605#record`, `intake-2606#record`, `intake-2607#record`, `intake-2608#record`, external): risk-coverage and conformal calibration; labels must be outcomes, not the judge's own answers; steps inside one episode are not exchangeable; multi-threshold calibration needs Learn-Then-Test style correction.
- **Our gaps** (inferred, code read 2026-11-02): `q_judge.py:153-157` scores an unavailable judge as an answered 1 (fail-open, latent: judge off by default); autopilot meta-halt, churn `work_state` and rowflow FAIL classification are regex/count heuristics with no typed record or replay; AutoKernel already separates unavailable from evidence and re-extracts worker reports.
- **Super-agent essay** (`intake-2615#record`, external, synthetic and indicative): long-lived Router plus one subscribed Worker per task; code pass-through of thread events saves Router decisions and cache-read tokens, not completion time. It argues against per-event fresh sessions, which is what the 2026-11-01/02 churn slot-thrash did (61 of 63 AUTO-STARTs with no ready row; `handoff_sessions.py:735-831` admits on open tasks and has no start cooldown). Vendor measurement of bootstrap cost: `intake-2616#record`.
- **Loop GUI** (inferred; `intake-2609#record`): spec-first JSON loop spec, a hub viewer (Mermaid), then a replay stepper over saved inputs using a snapshot-plus-parent-pointer model, then threshold-only round-trip edits via a validated patch; hosted editors and app-plane tools rejected for embedding.
- Prepared, unapproved task lines JEV-1..6 and SA-1..4: [ws58 jev README](../research/deep-dives/ws58-jev-20261102/README.md).

Sources: [Jev dive](../research/deep-dives/ws58-jev-20261102/intake-2604-jev-harness-engineering.md) · [selective prediction](../research/deep-dives/ws58-jev-20261102/selective-prediction-wave1-dives.md) · [GUI survey](../research/deep-dives/ws58-jev-20261102/agent-loop-gui-survey.md) · [wave 2](../research/deep-dives/ws58-jev-20261102/wave2-dives.md) · [Super-agent essay](../research/deep-dives/ws58-jev-20261102/intake-2615-superagent-essay.md) · [digest 2604-2614](../research/deep-dives/intake-digests/2026-11-02-ids-2604-2614.md) · [digest 2615-2616](../research/deep-dives/intake-digests/2026-11-02-ids-2615-2616.md)

### Compiled Update — 2026-11-04 (REPL harness filings)

- **S4 Omega arm differs from baseline by a turn floor and mandated procedure**: a 10-round hard limit with an aim of 5-7, a gather, expand, verify, answer sequence, same-block causality (never `FINAL()` in a block whose tool result is needed), one block and no comments. Default-OFF via `PROMPT_VARIANT__root_lm_system=s4_omega`; adopted from the SkyRL multipaper child prompt.
- **S4-OMEGA-PILOT-V2 filed FUTILITY**: 1/16 complete pairs, 7 incomplete, 8 not_run, tool liveness not met. It is not an A/B result on the arm.
- **RTE-PFX2-QN-V3**: 15 complete arm-trials; no sibling reached the 90% hit threshold (one 4504/6542 partial hit per hold-first-end trial).
- **Bounded G-S private rehearsal passed** (64,514 episodic and 1,428 strategy rows, min cosine 1.0 over 16 samples per store) without closing full G-S.
- **A launcher script may start a dispatcher as a side effect**: `churn_up.sh` did so on 2026-11-04 and resumed 11 sessions nobody asked for (CHURN-UP-NO-DISPATCHER).

Sources: [S4 baseline vs Omega prompts](../docs/reports/harness-run-filings-20261104/s4/) · [harness-program](../handoffs/active/harness-program.md) · [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md)

### Compiled Update — 2026-11-06 (keeper friction pass 4, operator-adhoc-ops wrap-up 6)

- Friction review pass 4 classified the 2026-11-04..06 smoke and arming failures by root cause: the pipeline, not the model, is the noise source — 88 % of FAILs carry no information about the measured question. Four keeper fixes follow from it (refusal terminal once; a completed row is never rc14; GPU idleness judged by KFD membership and sampled VRAM; rowflow2 grant ordering), tracked as ROWFLOW-PASS4-EMERGENCY.
- IDLE-HELD grants now warn their owner (notify-only); rowflow2 auto-ends rc=75 and re-queues. A per-row declared idle grace is filed (ROWFLOW-IDLE-GRACE-FIELD) because one fleet threshold misfires on rows with legitimate idle phases.
- Shared job templates (gitnexus-impact and GPU job-fence modules) are linted at rowflow2 publish.

Sources: [friction review pass 4](../docs/reports/coordination/keeper-friction-review-20261105.md) · [rowflow2 design](../docs/design/rowflow2-20261105.md) · [wrap-up 6 progress](../progress/2026-11/2026-11-06-operator-adhoc-ops-20261105.md)

### Compiled Update — 2026-11-07 (harness/inference intake: reuse is over-attributed)

- **Token savings from action reuse are mostly context shrink.** HarnessMM's 87.93% headline reproduces, but pricing the bypassed calls at baseline per-call cost shows callback removal explains only 12-36% of the saving; output tokens rise in both HumanEval arms. Any reuse claim now carries a call-count decomposition (HIL-RE-1).
- **The load-bearing soundness gap is interpreter identity.** A schema-valid stored call can change effect when the handler changes; our dispatch fingerprint covers catalog and read-set hashes but not the handler, process start or serving-tree commit (UFH-TE-2). The minimum certificate addition is three fields, not fourteen: `tool_epoch`, `effect_class`, `expires_at`/revocation.
- **Search does not beat hand design in the one measured attempt.** HARBOR ties the manual peak (17/89 vs 17/89), has no random/grid control, and is warm-started from the manual log it claims to replace; its Oracle gap (17 vs 81 of 89) argues for conditional selection.
- **Harness RSI has a silent-flag failure mode**: a flag can fire on the write side with a zero consumer counter. The transferable invariant is a telemetry read/write asymmetry check (HIL-RE-3).
- **Filed work**: UFH-TE-1..4 and HIL-RE-1..4 in [harness-program.md](../handoffs/active/harness-program.md).

Sources: [HarnessMM dive](../research/deep-dives/harness-inference-20261106/intake-2652.md) · [ActionEngine dive](../research/deep-dives/harness-inference-20261106/intake-2656.md) · [HARBOR dive](../research/deep-dives/harness-inference-20261106/intake-2659.md) · [schema-epoch dive](../research/deep-dives/harness-inference-20261106/intake-2658.md)

### Compiled Update — 2026-11-07 (operator full wrap-up, Pipeline Management): containment learnings from a declined design

**Confidence: verified** (commits cited in the progress log).

- **A declined design still paid out.** The Fractal disposable-host trial (EVL-29 ID-14) was declined as a whole, but a gap audit against current code turned it into four churn boxes (RESERVE, SURVIVORS, SCOPE, COSTBASIS; TREE declined because churn rows and sessions are siblings under one dispatcher, so the only root is the fleet, which `token_guards.width_cap()` and `codex_budget_meter.py` already meter) and four AutoKernel boxes (AK-CONT-BUDGET/RESERVE/DRAIN-GRACE/SCOPE-PATHS). Each box names what already exists, so nothing was rebuilt.
- **RESERVE landed (24c923aaf).** `token_guards` now has a 5% reserve tranche and `admit()` gates new session starts and work resumes in `handoff_sessions` dispatch; run-end filing resumes stay admitted and a missing meter fails closed for work. The landing dry-run read codex weekly_fraction 1.0 and claude 1.33 against 5.5B, so the next dispatcher restart will log ADMIT-REFUSED until usage falls under 95%. The refusal is the reserve working, not a defect.
- **SCOPE landed (b7e5edb12).** `churn/filing.py` checks a filing's changed paths against the row's declared scope: enforced if the row declares one, otherwise a warning line to `filing-scope-warn.jsonl`. Default-warn was the operator's choice, so undeclared rows are measured before they are refused.
- **SURVIVORS and COSTBASIS declined (operator).** SURVIVORS is already enforced by `filler_run15.sh` `kill_job` (a surviving process makes the reason `cleanup-failed` and the grant is retained); COSTBASIS is telemetry with no consumer. Reopen COSTBASIS only if a scheduling decision needs CPU or GPU-seconds.
- **Custody rule for the AutoKernel loop.** Diffs to `loop/{run,loop,pipeline,actors}.py` go to AutoKernel for review and re-pin before any push.
- **Cleanup must check references, not only liveness.** The reference-check guide records why an idle, clean, landed worktree can still be load-bearing (a launcher exports it and reads it at next launch).

Sources: [progress, wrap-up 10](../progress/2026-11/2026-11-07-operator-adhoc-ops-20261105.md) · [churn-pipeline handoff, containment boxes](../handoffs/active/coordination-and-churn-pipeline.md) · [rowflow2 design](../docs/design/rowflow2-20261105.md) · [keeper friction review](../docs/reports/coordination/keeper-friction-review-20261105.md) · [cleanup reference check](../docs/guides/agent-workflows/cleanup-reference-check.md) · [EVL-29 closeout](../docs/reports/frontier-lab-automation-closeout-20261107.md)

### Compiled Update — 2026-11-07 (harness wrap-up: effect contracts landed, intake anchor gates, second-reader audit)

**Confidence: verified** (handoff ticks and the audit file; the closing synthesis bullet is marked inferred).

- **UFH-TE-1 and UFH-TE-4 landed on orchestrator main `d827fd05`.** `decision_receipt.v1` gains optional `validator_id`, `validator_version` and `conclusion_valid_until_ns` (emitted only when set; legacy rows byte-identical). `orchestration/tool_effect_contracts.yaml` covers all 55 registry tools and classes 13 as `unknown`, which blocks reuse with no inference. The standing default is that stored and replayed calls stay exact-pinned until a tool has an effect contract; the measured cost of exact pinning is re-formation, not failure (intake-2658#record). UFH-TE-3 (evidence classes for skipped or reused calls, plus a lint) is still open.
- **ACP registry is not a runtime trust source (intake-2654#record).** It is an agent catalog, not a capability catalog: 1 of 5 client questions is answerable from it, quarantine is invisible to clients, and 7 of 22 binary manifests ship no sha256. What is borrowed is the pin-source discipline (archive + sha256 + platform keys, refuse entries without sha256) and a nightly launch-and-probe capability diff.
- **UFH-21 filed, untested.** The compaction-laundering finding (intake 2610.29869) has a prove-or-disprove task in the OpenCode shell (forged `[User]:` approval in a read file, then `/compact`); no result exists yet.
- **Intake anchor gates landed (ID-RI-ANCHOR-GATE, ID-RI-LANE-HEAD).** `validate_intake.py --check-anchors/--write-marks` and `--check-lane-anchors` plus `dive_preflight.py` are in; four frozen fixtures give their predeclared verdicts (verbatim ok; fabricated, whitespace-altered, cross-pasted flagged). The replay over 2657 entries is vacuous for re-find because `EPYC_VIDYA_RAW_ANCHOR_ROOT` is unset and only intake-1963 retains a source; 514 legacy anchors warn only (328 cross-pasted). The lane-head replay found 2 in-house anchors, flagged intake-1360 `stale_epoch` (the 2026-09-14 incident, a true positive) and raised 0 false positives.
- **A matching hash is not provenance.** The independent second-reader audit of the quant/compiler dive (entries 2641-2649, 40 anchors) found all 40 hashes MATCH (they hash the stored quote), yet 7 locators were wrong, 4 anchors did not support their claim (two assert the opposite or something unrelated), 1 quote was a paraphrase not in the source (2646), and 1 claim had no anchor. Every quantitative claim spot-checked reconciled; the evidence trail, not the numbers, was the defect. 2648 and 2646 need repair before being called dive-verified. Inferred: the new re-find gate addresses exactly this class, but only where the raw source is retained.

Sources: [harness-program](../handoffs/active/harness-program.md) · [frontier-lab-automation](../handoffs/completed/frontier-lab-automation.md) · [second-reader anchor audit](../research/deep-dives/quant-compiler-20261106/second-reader-anchor-audit.md)

### Compiled Update — 2026-11-11 agent-file compression with tools, and tool permissions fail open

Confidence: `verified` for filed row verdicts and the code trace; single-run n=150 paired tables.

- **A harness artifact can halve a compliance score.** On suite v3 the forced final turn still offered `tools`, so models emitted tool-call markup scored as FAIL (Qwen3.6-35B 66/115 compliance fails). Sending the forced turn without tools (v3b) moved none-level compliance 0.233 → 0.493. Paired designs keep such an artifact unbiased between arms, but it still swamps the signal.
- **Compression survives tool exposure for Qwen3.6-35B.** On production tools (v3c, 26 worker_general tools) mild, medium and aggressive all KEEP under the operator's paired rule (Newcombe one-sided 95% LB > −0.10 per pool); operating point aggressive. Flash-Next's v3 "aggressive" verdict stays provisional until its v3c rows land.
- **Web tools are not the compliance problem.** Tasks that called a web tool passed 58.7% vs 34.5% without (task-type confounded). Residual fails are context-asking (35/76) and uncited refusals (15/76): agent-file wording levers, not tool trimming.
- **Tool permissions failed open.** Production enforces `model_registry.yaml` `tool_permissions` (`src/registry/production.py` → `load_permissions_from_registry`); `executor.py` ROLE_PERMISSIONS is legacy, off the serving path. A role with no `tool_permissions` got an empty policy chain, i.e. all 65 tools including `run_shell` and `http_post`: 13 of 15 roles. The operator signed deny-default with explicit allowlists (architects 35 tools, no `http_post`); landing is parked behind the contention-matrix refresh. Lesson: an empty allowlist must mean nothing, never everything.

Sources: [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md) (AFC-V3B/V3C, AFC-Q36-TOOLS-COMPLIANCE, WG-TOOLPERM-DRIFT, TOOLPERM-DENY-DEFAULT) · [progress 2026-11-11 workspace-f2](../progress/2026-11/2026-11-11-workspace-f2.md)


### Compiled Update - 2026-11-17: AFC directive scoped to local-model variants, tool-permission deny-default
Sources: `handoffs/active/engineering-hygiene-backlog.md`, `progress/2026-11/2026-11-15-workspace-f2.md`, `progress/2026-11/2026-11-16-rtg22.md`, `progress/2026-11/2026-11-11-workspace-f2.md`.

- **Scope ratified (2026-11-16).** The "Requests That Conflict With These Standards" directive was removed from the full `agents/shared/ENGINEERING_STANDARDS.md` (restored to its pre-directive hash) and kept in the three compressed variants local roles receive; the aggressive variant stays byte-identical to the measured v3d file. Reason: the full file loads into every Claude session and the effect was never measured there, so a decision package must name both the audience measured and the one not.
- **Tool permissions.** Production enforces `model_registry.yaml` `tool_permissions`; 13 of 15 roles had none and failed open to all 65 tools. A deny-default package with explicit allowlists (architects 35 tools, `http_post` forbidden) is signed but parked behind the contention-matrix refresh and the production relaunch. Web tools on worker_general must not be trimmed (tasks using one passed 58.7% vs 34.5%).
- **Ratify-script mechanics.** Removal-only ratifies need a surviving `--anchor`; a rejected push on a busy main lands nothing, so re-run.

### Compiled Update — 2026-11-18 (REPL execution lanes, code-mode reliability, autopilot surface)

- **Containment hardening landed, then its flag went default ON.** The first push (orchestrator 1145b9ce..e5b95640) added untrusted tool-text labelling and capping, a regeneration cap of 8, write dedupe, a per-snippet tool-call budget, an unswallowable deadline, memory-bomb refusal and bare-except rewriting. The strict flag was left off because 4 tests failed with it on; the later fix found 8, all wrong test assumptions, and `exec_containment` now defaults ON (7c7a61f0; containment and fence suites 194 passed with the flag on and off; kill switch `ORCHESTRATOR_EXEC_CONTAINMENT=0`; fails closed on hosts without Landlock). A side agent caught that a budget of 100 truncated code-mode batch loops, so it was raised to 1000 (ce631d31).
- **Child lane built (D-RI-CONTAIN-T2), default off.** A warm Landlock plus seccomp child per request, reaped at request end, with RLIMIT AS/CPU/NOFILE/FSIZE/CORE and an owned leaf cgroup (`cgroup.kill`), a real session-lease validator (mid-cell loss kills the child), and parent-validated typed JSON state. Follow-up: it brokers the FULL REPL tool surface through one shared `tool_broker` with the same enumeration as the Monty lane, and the observe-only pin was removed so autopilot may trial it (operator condition: broker the full surface first). REPL and security suites 2137 passed with flags off.
- **Open on the parent box:** D-RI-CONTAIN-T3, owned cgroup memory and pids limits, needs the host to delegate those controllers; until then RLIMIT_AS is the memory cap.
- **Code-mode reliability as an architecture question.** Probe v1 had code mode losing to direct calls (35B 0.10 vs 0.43; 27B 0.03 vs 0.30) at about 20x fewer tokens, which the operator ruled tentative. Probe v2 stage 1 (30 pairs, 35B / 27B) put the fixed configuration C3 at 0.80 / 1.00 against direct calls 0.43 / 0.47 and direct plus picker 0.67 / 0.63, but both rows stopped on a picker-latency harm stop (p95 500 ms, embedder at `-t 2`); re-runs are in flight, so the result is descriptive interim.
- **Turn memory is model-dependent:** neutral on the 35B (B2 0.70 = B1 0.70), harmful on the 27B (0.23 vs 0.53). An ablation box (C3 without turn memory) decides whether it belongs in the default set; the picker embedder placement (GPU co-host with the 27B or the A3B on GPU2) goes through a stack-change package.
- **Autopilot manipulation surface.** New flags are registered with FeatureSpec (15 registrations), `flag_env`, Tier 2b/3 program sections, numeric search surfaces, pinned observe-only security flags and 13 prompt-sink sites. The operator rule: a feature may default off only if fully wired and on that surface; proven improvements default ON. Separately, SEQ-3 (resume the top candidate) was supersede-closed on 2026-11-17 because its 393 trials are core_v1/E8 and eras now run through E20; the successor SEQ-3c waits for the relaunch era.

Source References:
- [memory-program](../handoffs/active/memory-program.md)
- [harness-program](../handoffs/active/harness-program.md)
- [autopilot-program](../handoffs/active/autopilot-program.md)
- [autopilot-backlog-session 2026-11-18](../progress/2026-11/2026-11-18-autopilot-backlog-session.md)

### Compiled Update — 2026-11-19 (typed-decision screens, open-weight seed panel, cross-worker admission)

- **Typed-decision screens are descriptive only.** HS-TD-1 (risk/intent, 12 authored calls on Qwen3.6-35B-A3B-MTP-Q8_0, frozen-v10 CPU): 12/12 valid, risk agreement 9/12, intent 11/12; the derived permissive/restrictive decision agrees 12/12 but only because low-vs-medium and read-vs-execute disagreements map to the same answer. No action is gated and no live-session pairing exists ([HS-TD-1](../docs/reports/hs-td1-risk-intent-20261119.md)). HS-TD-2 worker self-check: 32/32 valid, 30/32 agree with the reference; both misses were confidently wrong (satisfied=true, confidence 1.0, claimed 17+26=42), so the signal stays logging-only ([HS-TD-2](../docs/reports/hs-td2-worker-selfcheck-20261119.md)). HS-TD-3 context selection: selected file set exact on 12/12, both answer arms 12/12 correct, answer-context bytes 5101 to 1897 (-62.81%), but selector calls add 67.3 s so answer-plus-selector wall is 3.261x baseline; the byte metric excludes selector input ([HS-TD-3](../docs/reports/hs-td3-context-selection-20261119.md)).
- **HS-9 open-weight seed panel did not demonstrate feasibility** under the strict JSON/tool protocol: Qwen2.5-0.5B passed 0/5 cases, Qwen3-1.7B 1/5, with the rest unknown (invalid_json / invalid_tool_call terminations); unknown is never counted as pass or violation, and no larger-model or transport-repair claim follows ([HS-9](../docs/reports/hs9-openweight-seed-20261119.md)).
- **P6 catalog capture.** The P0.4 runner can bind the comparator's identities before execution and emit native per-trial records; this is software support for the two-rerun gate, not live P6 acceptance ([HS-4 P6](../docs/design/hs4-p6-prospective-catalog-capture-20261119.md)).
- **Cross-worker admission.** The earlier OAB-17 F8 decline ("cross-worker needs a shared counter") was wrong because the live API runs `uvicorn --workers 6`; a flock-per-URL scout slot reservation (10 processes contending for 3 slots admit exactly 3) and host-wide KV-pool reservations now go through one `xproc_reservations` primitive, failing closed ([autopilot-backlog-session 2026-11-19](../progress/2026-11/2026-11-19-autopilot-backlog-session.md)).

### Compiled Update — 2026-11-23 (operator wiki sweep): taskflow dispatcher redesign, Stage 1 canary, task briefs, owner roles

- **The old per-handoff dispatcher did not earn its cost.** A Fable audit found 11.6B tokens bought 82 verdict ticks. The cause was that the dispatcher never passed the box to the worker: `brief_text` named the handoff path but zero boxes, so sessions re-derived the task from 3-4k-line handoffs (1,129 turns on 11-02 alone). Run-end prompts that carried a concrete object NOOPed at 22% against 33% for idle prompts. Only ~24% of open boxes were dispatchable as written (98/404 lint-OK across six handoffs; the top failures were oversized boxes 180, prose prereqs 132, no stop rule 123 and no run identity 97) ([taskflow-dispatcher](../docs/design/taskflow-dispatcher.md); [pipeline-mgmt 2026-11-20](../progress/2026-11/2026-11-20-pipeline-mgmt.md)).
- **Taskflow design (rev 2): the handoff box is the task record.** There is no parallel task store. `select.py` walks handoffs in `backlog-priority.json` rank order and boxes in file order, skipping holds, frozen boxes, roll-ups, operator-decision boxes and gated boxes. `extract.py` passes the verbatim box text. Each box runs in a fresh process plus a disposable worktree. Verification is mechanical first (pathspec, forbidden paths, `done when` checked before the tick, AK audit B13), then a low-tier reviewer. `holds.yaml` is the single exclusion list. After three failures a box gets a `[taskflow: failed ×3]` note ([taskflow-dispatcher](../docs/design/taskflow-dispatcher.md)).
- **Dispatcher fixes, 2026-11-19..21.** The auto-unpark cap now counts only fruitless unparks (79ca2ec6d). Filed run-end events are dropped before resume: 240 of 549 on the first pass (0f7d48e89). Scoped operator-ratify releases landed (3e9f5aa71). The keeper reap moved out of band (935c42fe2). The idle-slot unpark c160f8d59 was reverted to event-only by 13370aead, and 11 sessions were retired. Rowflow drain priority inversion, pid-less build-wait holds and any-of region leaks were fixed (5dc723189, ee7a5897b, 39e5e2f59) ([churn-pipeline](../handoffs/active/churn-pipeline.md); [pipeline-mgmt 2026-11-19](../progress/2026-11/2026-11-19-pipeline-mgmt.md); [pipeline-mgmt 2026-11-21](../progress/2026-11/2026-11-21-pipeline-mgmt.md)).
- **Stage 1 canary (Qwen3.6-35B-A3B-MTP-Q8_0 workers in opencode), current verdict FIX-HARNESS, with no model verdict yet.**
  - **GPU rounds r1-r7d:** at most 2/10 verified per round. In the clean A/B, r6c (no brief) and r7d (strong brief) both scored 0/8. Sonnet, given only the packet, verified 5/7, so the tasks are doable.
  - **Harness defects found:** paths resolved from `$PWD`, garbled absolute paths, XML tool-call leaks, runaway decodes (31,896 tokens at MTP 0.14), and the lane containment plugin blocking writes.
  - **CPU r8a:** calibration 5/5.
  - **CPU r8b:** 1/16. Hand audit: harness/env 11, packet 3, model 1. The classifier had said model 11/16, which was wrong.
  - **CPU r8c:** 3/14.
  - **CPU r8d:** SUPERSEDED. The 16-lane cap refused all units; the fix is a5a7b3479.
  - **CPU r8e:** reported 7/10, audited 6/10. Failures were harness 2 and model 2. That is still FIX-HARNESS because model failures were not the minority.
  
  ([taskflow-stage1-canary-findings](../docs/design/taskflow-stage1-canary-findings.md); [churn-pipeline](../handoffs/active/churn-pipeline.md)).
- **Task-brief layer (P1-P2 built).** Briefs are typed sidecar records (`scripts/coordination/taskflow/brief.py`) compiled deterministically. Self-briefing replaces the backfill writer. The pilot rule is go if strong-brief verifies at least 2 of 3 spec boxes, and self-brief is good enough if it comes within 1 box of strong-brief. The design notes that handoff line limits (24 continuation lines per box, 4,000 per file) protect whole-file readers, not workers. NEEDS-BRIEF outcomes now write a `· NEEDS-BRIEF:` line onto the box so `select.py` skips it ([task-brief-layer](../docs/design/task-brief-layer.md); [churn-pipeline](../handoffs/active/churn-pipeline.md)).
- **Owner-roles proposal (operator decision pending, RTG100-OWNER-ROLES).**
  - **Taxonomy evidence:** the registry has 75 per-handoff sessions (default engine codex, `max_live` 2) and there are 364 memory notes, clustered by domain.
  - **Anti-bloat review, minimal set:** a coordinator (the operator's single entry point), pipeline-mgmt (keeper of the dispatcher; merge it into the coordinator once the dispatcher is proven), and autokernel as the only domain role. Builder sessions are ad hoc and get no role file.
  - **Ownerless handoffs** get owners from files: `brief_text` plus the handoff's `## Dispatch contract`.
  - The drafts sit on the unpushed branch `pm-owner-roles`.
  
  ([owner-roles-taxonomy](../docs/design/owner-roles-taxonomy-20261120.md); [owner-roles-review](../docs/design/owner-roles-review-20261120.md); [owner-roles-draft](../docs/design/owner-roles-draft-20261120.md); [owner-roles-fullhistory](../docs/design/owner-roles-fullhistory-20261120.md)).
- **WS-4 asyncRewake: GO, 6/6 checks** on claude 2.1.321, driven through tmux. A Stop hook that exits 2 woke an idle TUI in about 1.3 s and delivered its payload as Stop-hook feedback. Exit 0 never wakes. Caveat: a woken session ignores a wake that has no imperative line (box WS4-WAKE-IMPERATIVE). FM-8b serial-collapse firing was verified synthetically (zero_streak 1, 2, 3); live firing has no evidence yet ([coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md)).
- **AutoKernel parallel-loop pipeline P0-P6 code landed; only P4 is ticked.**
  - **P1 gate evaluator:** replay agreement 392/471 = 83.2% strict, against a 95% target.
  - **P2 chain scaffolder:** dry run on C17 candidate AK-GAP-1-IDSORT.
  - **P3 emitting tail:** offline only, not deployed.
  - **P4 lineage ledger:** generates the C18 fold list (research 1a584e9b0).
  - **P5 hand-back verifier/failclass:** 92120d0c0.
  - **P6 decision detector:** 8b37ae880.
  
  ([churn-pipeline](../handoffs/active/churn-pipeline.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [docs/design/taskflow-dispatcher.md](../docs/design/taskflow-dispatcher.md)
- [docs/design/taskflow-stage1-canary-findings.md](../docs/design/taskflow-stage1-canary-findings.md)
- [docs/design/task-brief-layer.md](../docs/design/task-brief-layer.md)
- [docs/design/owner-roles-taxonomy-20261120.md](../docs/design/owner-roles-taxonomy-20261120.md), [owner-roles-review-20261120.md](../docs/design/owner-roles-review-20261120.md), [owner-roles-draft-20261120.md](../docs/design/owner-roles-draft-20261120.md), [owner-roles-fullhistory-20261120.md](../docs/design/owner-roles-fullhistory-20261120.md)
- [handoffs/active/churn-pipeline.md](../handoffs/active/churn-pipeline.md)
- [handoffs/active/coordination-and-churn-pipeline.md](../handoffs/active/coordination-and-churn-pipeline.md)
- [progress/2026-11/2026-11-19-pipeline-mgmt.md](../progress/2026-11/2026-11-19-pipeline-mgmt.md), [2026-11-20-pipeline-mgmt.md](../progress/2026-11/2026-11-20-pipeline-mgmt.md), [2026-11-21-pipeline-mgmt.md](../progress/2026-11/2026-11-21-pipeline-mgmt.md)
- [progress/2026-11/2026-11-18-handoff-coordination-and-churn-pipeline.md](../progress/2026-11/2026-11-18-handoff-coordination-and-churn-pipeline.md)

### Compiled Update — 2026-11-23 (operator wiki sweep): durable harness patterns from nanocode / harnesslang, and harness evolution (intake 2763, 2789, 2790)

- **nanocode (`intake-2789#record`)**: every model and tool call is journaled so a turn finishes after its process dies; a nested call interrupted mid-cell is reported unknown and not auto-repeated (at-most-once). Code Mode runs one JavaScript program per cell in a fresh QuickJS context; a per-tool call cap refuses excess calls with a non-retryable `call_limit` error, and oversized output is middle-truncated with a token-count marker. Its custom endpoint speaks only the OpenAI Responses API; whether v10 llama-server serves /v1/messages is unverified ([nanocode dive](../research/deep-dives/pm-intake-nanocode-20261122/nanocode-org-dive.md)).
- **harnesslang (`intake-2790#record`)**: external effects return maybe<T>; recovery never re-dispatches an external call a crash left open; `hl check/prove` proves durable-before-external and finish-once over a model of each of five targets (platform limits marked unverified).
- **Approved Stage-3 boxes (operator "Approve all", 2026-11-22)**: CODEMODE-EFFECT (effect class {none, idempotent, external} on ToolRegistry, undeclared = external, write-ahead call record, explicit unknown on resume), CODEMODE-GUARDS (flag-gated per-tool cap plus head+tail truncation, on the autopilot surface), CM-COMPACT (zero-inference prompt-token count first, then a booked paired C3 vs C3+compact row, 30 pairs per arm, stop on a >=25% token cut at equal success), all into harness-program ([nanocode stage3 plan](../research/deep-dives/pm-intake-nanocode-20261122/stage3-plan.md)).
- **Evolving harnesses (`intake-2763#record`, declined)**: harness-only GEPA evolution recovers 81% / 110% / 55% of a weight-training gain from single runs per cell; the 35x cost figure is borrowed from the GEPA paper, reflection calls are excluded and the evaluated policy is not identified consistently ([dive](../research/deep-dives/ak-intake-20261121/2611.25380v1.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [digest 2026-11-22 ids 2789-2791](../research/deep-dives/intake-digests/2026-11-22-ids-2789-2791.md), [digest 2026-11-22 ids 2789-2823](../research/deep-dives/intake-digests/2026-11-22-ids-2789-2823.md), [digest 2026-11-21 ids 2752-2787](../research/deep-dives/intake-digests/2026-11-21-ids-2752-2787.md)
- [nanocode org dive](../research/deep-dives/pm-intake-nanocode-20261122/nanocode-org-dive.md), [nanocode stage3 plan](../research/deep-dives/pm-intake-nanocode-20261122/stage3-plan.md), [Evolving Agent Harnesses](../research/deep-dives/ak-intake-20261121/2611.25380v1.md)

### Compiled Update — 2026-11-23 (operator wiki sweep): context-management, ask/escalation and harness-evolution papers (intake 2849-2862, RTG-ASK-1)

- **Cutting context without a full re-prefill (`intake-2849#record` Leyline, `intake-2850#record` SmoothAgent)**: Leyline's default `amortize` splice only re-rotates the RoPE part of downstream K, so the removed span's influence persists; diverging trials track the full-context reference, never the re-prefill one, and its +14.3 pp solve rate (31.2% to 45.5%, 8 tasks x 4 seeds) was measured under the re-prefill arm. Evidence is MLA-only; our GDN hybrid roles cannot shift state, so only the `forget` (exact re-prefill) path applies. SmoothAgent contributes the segment-decomposable test and slack-driven lookahead scheduling as a latency model for the C3/C4 cost rows, not an accuracy claim.
- **Prompt layout and batching (`intake-2851#record` TokenPilot, `intake-2852#record` Pichay)**: replacing volatile system-prompt fields with static placeholders lifts macro cache hit rate 38.7% to 79.2% (PinchBench) and 67.2% to 83.1% (Claw-Eval); the 61%/87% cost cuts rest on a 10:1 hit/miss price ratio and do not transfer to local serving (hits are near free). Pichay's "up to 93%" is overturned (its source session had 659 faults in 680 evictions); keep its fault-detection key (same tool name and arguments, 0.0254% offline fault rate over 1.39M simulated evictions) and the finding that one 12-turn collapse dropped cache hit rate 100% to 25%, arguing for batched mutation. 21.8% of input tokens were structural waste, of which only the 8.7% stale-result slice maps to our REPL.
- **Trajectory reduction (`intake-2853#record` AgentDiet)**: delayed reflection (a=2, b=1, skip under about 500 tokens) keeps cached KV intact; input tokens -39.9% to -59.7%, net cost -21.1% to -35.9%, Pass -1.0 to +2.0 points (200 held-out SWE-bench Verified). No latency was measured by the authors, and the Contexture port saw an 11 s median stall, so it enters only as an exploratory `step_reduce` arm, not default compaction.
- **Ask/escalate routing (`intake-2855#record` R2V, `intake-2856#record` AgentRL)**: R2V's ~10,000-parameter CPU router, trained on logged SLM-rollout outcomes, beats an entropy-only router (TextWorld 64.6 with 0.0% escalation, i.e. it never escalates); it never compares trained against untrained asking. AgentRL reaches ALFWorld 91.5-94.5 under a binary reward, overturning "RL-only collapses" as intrinsic to ADAPT's baseline; it has no LiveCodeBench result (the 58.3 vs 56.0 claim is not found in source). No RL lane here, so `intake-2854#record` CreditFilter only yields a provisioning list.
- **RTG-ASK-1 log replay ([results](../research/deep-dives/intake-ak-1123/rtg-ask-1-results.md))**: 167,076 episodes (126 progress files), 127,966 escalation-eligible; 3,154 rule-policy escalations, 0 logged model-initiated `escalate()`, 1,632 `plan_reviewed` consults. Entropy is never logged, so the entropy-only baseline is unavailable and the >= 0.05 AUROC gate (M4) did not fire; the ask-time probe is near chance at holdout AUROC 0.593 (bootstrap 0.581-0.604, n=37,503). Budget-priced uplift is selection-confounded. Missing telemetry (entropy, `escalate()` and consult events) is the blocker.
- **Harness-evolution acceptance (`intake-2857#record` HookEvo, `intake-2858#record` Life-Harness, `intake-2859#record` PluginRSI)**: HookEvo's matched-task retention is in-sample (improver sees the same batch it is scored on); adoptions were 6/40 ALFWorld, 18/40 DBBench, 34/80 WebShop, 2/40 OSBench, and three of four released configs do not reproduce the headline runs. Life-Harness's 28.7 and 7.5 point margins (mean Pass@1 64.46) rest on unmatched search budgets; adopt its four-layer failure taxonomy and evolution-token metric. PluginRSI's 6-10 point SWE-bench margins are single-run (n=100), and its admission reuses cached incumbent rollouts; adopt the two-tier gate and the versioned plugin manifest.
- **Companions (`intake-2860#record` AgentBench FC, `intake-2861#record`, `intake-2862#record`, `intake-2857#record`)**: AgentBench FC is the substrate of both harness papers and is an `adopt_component`; the Life-Harness and PluginRSI code releases are `adopt_patterns` only (fresh incumbent re-run, strict gate, field list as schema text).

#### Source References (2026-11-23, operator wiki sweep)
- [Leyline](../research/deep-dives/intake-ak-1123/intake-2849-leyline.md), [SmoothAgent](../research/deep-dives/intake-ak-1123/intake-2850-smoothagent.md), [TokenPilot](../research/deep-dives/intake-ak-1123/intake-2851-tokenpilot.md), [Pichay](../research/deep-dives/intake-ak-1123/intake-2852-pichay.md), [AgentDiet](../research/deep-dives/intake-ak-1123/intake-2853-agentdiet.md)
- [CreditFilter repo](../research/deep-dives/intake-ak-1123/intake-2854-creditfilterrepo.md), [R2V](../research/deep-dives/intake-ak-1123/intake-2855-r2v.md), [AgentRL](../research/deep-dives/intake-ak-1123/intake-2856-agentrl.md), [HookEvo repo](../research/deep-dives/intake-ak-1123/intake-2857-hookevorepo.md), [Life-Harness](../research/deep-dives/intake-ak-1123/intake-2858-lifeharness.md), [PluginRSI](../research/deep-dives/intake-ak-1123/intake-2859-pluginrsi.md)
- [AgentBench FC](../research/deep-dives/intake-ak-1123/intake-2860-agentbench.md), [Life-Harness repo](../research/deep-dives/intake-ak-1123/intake-2861-lifeharnessrepo.md), [PluginRSI repo](../research/deep-dives/intake-ak-1123/intake-2862-pluginrsirepo.md), [RTG-ASK-1 results](../research/deep-dives/intake-ak-1123/rtg-ask-1-results.md)

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): row-flow keeper, publish preflight and taskflow census
**Confidence: verified** (each item is a ticked box in the churn/coordination handoffs with a commit SHA and a named passing test suite; none is a live-measured effect)
- Row preflight lane landed (PM-PREFLIGHT-12, 2026-11-24): 12 checks run before a row is published; three FAIL-class checks (store, ports, append) and the other nine WARN. They cover mk_ak_row v2 contracts, HOST-SHAPE-OVERLAPS-GPU, the effective argv[0] store, and arm-scoped served deltas. Commits bb5c756d0, 2099822d9, 8835cc392 are on origin/main. ([source](../handoffs/active/coordination-and-churn-pipeline.md))
- PM-PUBLISH-REHEARSAL (2026-11-25, fb70d6248) is a static rehearsal of the row's real launcher (checksums, paths, env, whether the server would start). It is WARN-ONLY (`PUBLISH_REHEARSAL='warn'`) and does not yet refuse a publish, so the box's done-when ("publish_row refuses a fixture row with a missing model path") is not yet met. 113 tests pass; not deployed. It answers an operator complaint of 2026-11-23. ([source](../handoffs/active/coordination-and-churn-pipeline.md))
- Keeper/rowflow fixes of 2026-11-24 (PM-KEEPER-FIXES-1124): 20 commits 929ac6acf..2fc1818a5, live keeper at 2fc1818a5. Changes: QUIET-SERIAL urgent-first ordering, no grant onto a build claim, EASY-backfill reservation, LIGHT-POCKET, BUILD-INTERSTICE, SLOT-KEEP, rc75 NO-REQUEUE-COMPLETE, GPU-HOST-FOREIGN. ([source](../handoffs/active/coordination-and-churn-pipeline.md))
- Two 2026-11-25 scheduler changes. PM-RESUMABLE-WINDOW-SIZING (7c34553b2) books and sizes grants for resumable rows from their remaining estimate, never above the normal max; its replay gate passed 190 tests. PM-DEPLOY-ROLLBACK-GUARD (0b54e24d6) makes `deploy_rowflow.sh` refuse (rc 81) a `--ref` that does not contain the live DEPLOYED.json sha unless `--allow-rollback` is passed. ([source](../handoffs/active/coordination-and-churn-pipeline.md))
- AKW-R8 (AK waste audit, root 8139fc81a, live ac90f161b): a GPU smoke hold now ends when the smoke ends (batch lock dropped on an empty queue, an exited-tree SMOKE.lock is not an occupant). The keeper is woken by a ready/ mtime poke on smoke PASS/FAIL/exit and on batch end. This removes idle GPU time held by a finished smoke. ([source](../handoffs/active/coordination-and-churn-pipeline.md))
- Taskflow early-end census (TF-EARLY-END-CENSUS-R2, 2026-11-25): 0 of 50 units across canaries r8a-r8g ended early with an empty or partial diff and no verified verdict, so the brief's build-or-decline rule gives DECLINE (no early-end recovery code). Earlier r8g harness defects were fixed in 3b11e6c82 (the `#L<a>-<b>` suffix stripped in `verify.brief_paths`; reviewer prompt gained CONTROL TESTS / SANCTIONED SKIPS), 74/74 tests pass. Census doc 0ef6e687f, Codex lane cx12. ([source](../handoffs/active/churn-pipeline.md))
- The Codex lane driver now computes DONE from artifacts (PM-CODEX-LANE-VERDICT-R2, 5908a883f, `codex_lane/drive.py`, 7/7 tests). LANE-STATUS is a hint only, and the lane stops as STALLED after 3 consecutive rounds with no new commit. ([source](../handoffs/active/coordination-and-churn-pipeline.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [coordination-and-churn-pipeline](../handoffs/active/coordination-and-churn-pipeline.md) — PM-* boxes, AKW-R8, Codex lane driver
- [churn-pipeline](../handoffs/active/churn-pipeline.md) — TF-EARLY-END-CENSUS-R2, r8g taskflow fixes, AKPL context
- [engineering-hygiene-backlog](../handoffs/active/engineering-hygiene-backlog.md) — LOOP dashboard and hub-producer boxes of 2026-11-24

### Compiled Update — 2026-11-25 (operator wiki sweep, second pass): always-on Stage-3 packets and what the agents-intro dives corrected
**Confidence: inferred** (dive-verified source claims; the Stage-3 plans are proposals, and always-on plan Revision 1 was approved with amendments on 2026-11-24 but nothing here has run)
- **Four always-on packets, each mapped to an existing loop.** P1 PM-REPLAN-C-SOAK then PM-RESERVE-RETIRE-PATCHES (rowflow planner), P2 PM-CODEX-LANE-VERDICT, P3 TF-EARLY-END-CENSUS (taskflow), P4 AK-KEEP-ANSWER-KEY (AutoKernel). The operator replaced the drafted reservation soak and enforce pair with ONE box, PM-REPLAN-C-SOAK; reservation B stays `RESERVATION_MODE=shadow` by operator ruling, and no operator-decision row is filed because the enforce criteria were fixed in advance. ([always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md))
- **P1 enforce rule (predeclared).** Scheduler C is soaked in `REPLAN_MODE=shadow` and enforced only after 7 consecutive passing days on six criteria: 0 violations, solver p99 under 1 s, weighted work at least greedy, urgent wait at most 0.7x greedy, at most 1 build-lane collision per day, and no row past the 12 h pin; a failing day restarts the count, with fallback to B or greedy on any solver exception. The retire box then deletes the rules C subsumes (RANK-HOLD, RANK-SKIP, QUIET-RESERVE, QUIET-URGENT-PENDING, BACKFILL-IF-FITS, rank_reservation/DRAIN except what B's fallback still calls), one commit per rule, with one replay test per starvation case A-E. Root cause behind it: light and build claims never asked the planner (root cause E). The integrator flagged that `REPLAN_MODE` was not yet in rowflow.py on origin/main and that design-doc build steps 1-3 have no owner box other than the soak itself. ([always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md))
- **P2 verdict function.** The interim Codex lane drivers (drive.sh, drive2.sh) stop on the lane's self-written LANE-STATUS line, contrary to the acceptance-from-artifacts rule. PM-CODEX-LANE-VERDICT computes DONE from artifacts (each reported box's branch and sha exist and pass static checks; pushed lanes reachable from origin/main with the box ticked), treats LANE-STATUS as a hint, ends STALLED after 3 consecutive rounds with no new commit, and logs rounds and wall seconds per lane. Required tests: DONE with a missing branch is refused, BLOCKED with new commits is resumed, three no-commit rounds are STALLED. The 3-round cap mirrors the auto-mode 3-consecutive / 20-total denial bound (cited via `intake-2947#02` because claim 4 of that entry is overturned and entry-level citation is refused by the cite gate). ([always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md))
- **P3 and P4 are census-first.** TF-EARLY-END-CENSUS builds a resumable taskflow end state only if at least 2 units in canaries r8a-r8g ended early and at least 1 was re-run by hand, else declines in one line. AK-KEEP-ANSWER-KEY labels past AutoKernel keeps as held or failed (later serving gate, neutral or negative leave-one-out arm, failed replication), splits chronologically, reports the keep gate's false-keep rate on the later half, and closes as futile below 10 failed keeps. Neither reruns anything. The plan notes the documented bench +5.958% vs serving -2.18% divergence is the overfitting signature the hill-climbing post describes. ([always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md), [dive B](../research/deep-dives/intake-always-on-1124/dive-B-verification-loops.md))
- **Declined or knowledge-only, with reasons.** Self-releasing light claims (declined: `reap_build_grants` already ends every build/light grant past `end=` on the keeper tick; the dive's contrary reading was overturned in main review). Block-twice-then-allow valve for keeper rules (declined: a keeper rule refuses a row, not a working agent). Time budget in the continue message (declined: Fable-class models ignore duration requests, slope 0.24). Opus 78% cost reduction (declined: vendor self-report on an unnamed benchmark). Autopilot already has memory, a deduped operator outbox and resume-from-archive, so no change; the session bus already matches the at-least-once inbox with id dedup. ([always-on plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md))
- **Source caveats worth carrying.** `intake-2942#record` one-worker-per-inbox has no lease or fencing (supplied by `intake-2951#record`: expiring claims plus attempt count; and `intake-2952#record`: at-least-once needs idempotent effects). `intake-2950#record` has no linked primary source for any number and its "poor clocks" framing is contradicted by AgentTime (Astra on time 63%, accurate retrospective estimates with an elapsed-time tool; medians: forecast 15 min vs natural 6, 10 and 13 min; one run per task, three agents). Early return: Fable 5.1 55% of runs and 89% of the longest requests, Sol 13%, Astra 3%; the paper never resumes an early-returner, so it gives no evidence a resume loop fixes it. TicToc (`intake-2954#record`) is refresh-decision blindness on synthetic data (best normalized alignment 65% with timestamps), no EPYC consumer. ([dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md), [dive E](../research/deep-dives/intake-always-on-1124/dive-E-agent-time.md))
- **Agents-intro book citations, checked.** Of ten book characterisations dived, three held, six were narrowed and one was not found: the p.160 claim that accuracy rank and reliability rank are unrelated appears in neither HAL nor the reliability paper (`intake-2922#record` reports small gains and a benchmark-dependent relationship). The CooperBench title cited does not match arXiv v1 or v2. The harness claim was narrowed to one harness with two first prompts, where verification mitigates premature victory only with explicit end-to-end prompting. The book (`intake-2907#record`) stays stage1-unverified because a PDF cannot carry an anchor mark. ([agents-intro sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md), [agents-intro README](../research/deep-dives/intake-agents-intro-20261124/README.md))
- **Multi-agent evidence.** CooperBench: 652 tasks, cooperating GPT-5 and Claude reach 25%, about half the Solo baseline (pooled retention 0.59); communication cuts merge conflicts but not success; a first-turn plan cuts conflicts 51.5% to 29.4%. The Collaboration Gap adds an ordering remedy (strong model opens: 0.77 vs 0.62), SyncMind finds agents ask for help at most 4.86% of the time, Cognition's later post (`intake-2918#record`) keeps parallel writers rejected but accepts single-writer read/review agents (vendor numbers, no baseline), and a comprehensive single prompt beat multi-agent review at similar cost (`intake-2937#record`, best recall@5 71.9%, no precision). EPYC mapping: all closed under existing single-writer invariant, bus drain and When-NOT-to-fan-out exceptions; monitor M4 triggers if a consult-larger-model routing spec is written. ([sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md), [sweep 2](../research/deep-dives/intake-agents-intro-20261124/sweep2-wave1-dives.md), [sweep 3](../research/deep-dives/intake-agents-intro-20261124/sweep3-wave2-dives.md))

#### Source References (2026-11-25, operator wiki sweep, second pass)
- [always-on Stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md) — packets P1-P4, gates, decision rules, declines, Revision 1 amendments
- [always-on dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md) — inbox claims, lease gap, main-review overturn of claim expiry
- [always-on dive E](../research/deep-dives/intake-always-on-1124/dive-E-agent-time.md) — AgentTime and TicToc figures and caveats
- [agents-intro sweeps 1-3](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md) — book citation verdicts and multi-agent evidence

### Compiled Update — 2026-11-25 (operator wiki sweep 2, always-on agents and agent-book slice): inbox, lease, deferral and resume

- **One durable inbox, one worker, everything through it.** Event sources append to an inbox that a worker drains, because direct calls cause competing runs and lost events on a crash; the inbox is the source of truth so a replacement worker can retry (intake-2942#00, intake-2942#01). Independent 2020 corroboration adds the at-least-once contract the vendor article omits: consumers must be idempotent (intake-2952#record).
- **The vendor article leaves three gaps that we must own.** One active worker has no lease, expiry or fencing (intake-2942#02, narrowed); inbox dedup stops at the inbox, so downstream side effects need idempotency keys and an expiring-key dedupe alone is fragile (intake-2951#record); an unanswered deferral has no timeout, so each parked question needs a follow-up timer so that silence becomes an event (intake-2950#04). The 78% Opus cost figure is a vendor self-report on an unnamed benchmark and is not usable as evidence ([dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md)).
- **A refusal is a retry signal bounded by a counter.** Auto mode returns a block with its reason so the agent tries a safer path, and stops and escalates after 3 consecutive or 20 total denials (intake-2947#02). The Claude Code hooks reference documents a suspend-and-resume path for headless `claude -p` actors (defer decision, `--resume`), with no timeout, parallel tool calls unsupported and permission mode not restored on resume (intake-2948#record); it does not apply to taskflow workers or Codex lanes ([dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md)).
- **Progress is written by the harness, not the worker.** Each ongoing task keeps a progress file a later run resumes from; anything that must persist is written during the run because compaction and new sessions both lose detail (intake-2942#08, intake-2942#09). Logging notes in the moment distracts from the main task, and concurrent writers to one shared page lost facts (41 of 57 survived) where one writer per page kept all 57 (intake-2946#05, intake-2946#06; [dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md)).
- **Early exit is model-dependent and nothing in the literature resumes it.** In AgentTime Fable 5.1 in Claude Code returns early on 55% of runs (89% of the longest requests), and the controller never resumes an agent that returns early, so the paper gives no evidence that a resume loop fixes it (intake-2953#03, intake-2953#04). The 63%/39%/4% on-time figures measure duration-following, not unprompted stopping, which contradicts the blanket reading "models are poor clocks" (intake-2953#00; [dive E](../research/deep-dives/intake-always-on-1124/dive-E-agent-time.md)). TicToc (stale-context refresh decisions) has no EPYC consumer (intake-2954#record).
- **Stage-3 outcome (approved 2026-11-24 with amendments).** Four packets: P1 soak and enforce re-planning scheduler C then retire the hand-coded reservation patch rules; P2 judge a Codex lane DONE from artifacts with a no-progress stop; P3 census early-ending taskflow workers; P4 grade keep gates against past failed keeps. Session-bus dedup/redelivery, AutoKernel resume, the Act-Don't-Defer admission test and the WS-4 asyncRewake GO were recorded as already implemented. The block-twice-then-allow valve was declined for keeper rules because a keeper rule refuses a row, not a working agent ([stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md)).
- **P3 answered: DECLINE, 0 early-ends in 50 failures.** Across taskflow canary rounds r8a-r8g the failures were 14 timeouts, 27 harness refusals and 9 model errors; the decision rule (BUILD if early-ends are at least 25% of failures and at least two plausibly finish after one resume) fails both conditions. This is a census of these runs, not a claim early-ends cannot occur elsewhere ([census](../docs/design/taskflow-early-end-census-20261124.md)).
- **The agent-engineering book is a sound synthesis; its references were narrowed.** Of ten dived references three held as stated, six were narrowed and one was not found in its source (the claim that accuracy rank and reliability rank are unrelated appears in neither HAL nor the reliability paper); the CooperBench title is miscited ([stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md)).
- **Multi-agent writes are still rejected; single-writer read/review agents work.** Cognition's update narrows its earlier rule to parallel writers (vendor numbers, no baseline) (intake-2918#record). Collaboration failures on mazes and a stale-belief class where agents ask at most 4.86% of the time are the in-house argument for a strong model opening the exchange (0.77 vs 0.62) (intake-2919#record, intake-2920#record). A single comprehensive prompt beat multi-agent review at similar cost, with no precision reported (intake-2937#record; [sweep 2](../research/deep-dives/intake-agents-intro-20261124/sweep2-wave1-dives.md), [sweep 3](../research/deep-dives/intake-agents-intro-20261124/sweep3-wave2-dives.md)).
- **Taskflow canary: still FIX-HARNESS, not a model verdict.** After seven GPU rounds the verified count was at most 2 per round and every round exposed a new harness defect (path garbling, shell denials, plugin containment, pathspec line-range suffixes). r8g audited 6/10 with 2 harness, 2 model failures; the 27B arm runs only once the 35B plateaus on model capacity. A round-to-round difference without a same-config rerun arm is an observation, not a decision ([canary findings](../docs/design/taskflow-stage1-canary-findings.md)).
- **Typed judgments and one long-lived worker per task.** Loop decisions take a closed-option probability plus confidence with two thresholds and a named stop reason; "unavailable" is its own state, never a default score; a worker's claim is never a result. A task gets one long-lived worker, and many starts with no effect is a stop condition (on 2026-11-01/02, 61 of 63 AUTO-START lines carried `rows=-`) ([agent-loop-design](../docs/guides/agent-workflows/agent-loop-design.md)).

#### Source References (2026-11-25, operator wiki sweep 2, always-on and agent-book slice)
- [dive A](../research/deep-dives/intake-always-on-1124/dive-A-inbox-outbox.md), [dive C](../research/deep-dives/intake-always-on-1124/dive-C-permissions-deferral.md), [dive D](../research/deep-dives/intake-always-on-1124/dive-D-memory-autopilot.md), [dive E](../research/deep-dives/intake-always-on-1124/dive-E-agent-time.md), [stage-3 plan](../research/deep-dives/intake-always-on-1124/stage3-plan.md)
- [agents-intro stage-3 plan](../research/deep-dives/intake-agents-intro-20261124/stage3-plan.md), [sweep 1](../research/deep-dives/intake-agents-intro-20261124/sweep1-reference-dives.md), [sweep 2](../research/deep-dives/intake-agents-intro-20261124/sweep2-wave1-dives.md), [sweep 3](../research/deep-dives/intake-agents-intro-20261124/sweep3-wave2-dives.md)
- [early-end census](../docs/design/taskflow-early-end-census-20261124.md), [canary findings](../docs/design/taskflow-stage1-canary-findings.md), [agent-loop-design](../docs/guides/agent-workflows/agent-loop-design.md), [digest 2942-2955](../research/deep-dives/intake-digests/2026-11-24-ids-2942-2955.md)

### Compiled Update — 2026-12-06 (intake Dec 5 dives): harness adapters, in-house build cost, pilot design
**Confidence: inferred.** Adapter results are vendor/author-reported; stage1-unverified intake-3535 supplies no numbers; the cost derivations are arithmetic, not measured here.
- **Recommendation: adopt published adapters, merge in BF16 offline, run a small pilot; do not plan in-house Qwen4 RL on this box.** The Inkling Codex adapter (`intake-3521`, `intake-3542`): +8.0 +/- 12.3 pass@3 has a CI crossing 0 (7 gained, 3 lost of 50 tasks); only avg@3 (+14.0 +/- 9.9) excludes 0; efficiency deltas (-42% reasoning, -33% output, -16% tools) are on tasks both models always solve; TB2.1 accuracy is flat (+1.3 +/- 8.3). Note-12's "16 tasks per step" is wrong (gradient accumulation 16 means 3-5 groups per step, 24-40 rollouts); the 8.6k-14.3k tokens are per solved training rollout; cost is about 93 B300-hours per adapter (200 steps x about 7 min x 4 GPUs, derived; excludes eval, failures and the step-120 resume). Live Qwen4 runs (`intake-3522`, snapshot 2026-12-05) use 100 rollouts on every step, wall time per step 8.1-16.1 min across six harnesses; GPU count is not in the source. The Codex GGUF card's "merged Q8_0 about 28 GB" is inconsistent with a 276B-total model (about 290 GB) and is unresolved. Runtime `--lora` disables QKV-concat and Zen 5 repack paths (`harness-program.md:437`), so merge offline. ([w1d-qwen4-inkling-harness-adapters](../research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md))
- **Pilot evidence is small-model and prior-shaped, not a go-threshold.** LFM3-1.7B pi adapter `intake-3524`: +10.7 +/- 6.7 (n=150), CI +4.0 to +17.4 crosses the 10 pp bar; -37% tool calls only on the 99 jointly solved tasks. Local MLX replication `intake-3525`, `intake-3541`: +18.67 (CI +10.27 to +26.97), +17.01 overlap-excluded (CI +8.82 to +25.00), arm-order confound; template cost 7.2 h on one M4 Max (400 rollouts, 45 updates, 35.5 GiB peak). A paired 150-task held-out readout with a pre-registered go rule on the CI is proposed; 100 tasks gives about +-8.2 pp. Preflights before any step: LFM3 support in llama.cpp and ROCm PyTorch, token-id/logprob capture from llama-server, and llama.cpp-vs-torch drift (48.2% of MLX turns already exceeded 0.2 nat dense drift). ([w1e-local-adapter-pilot-evidence](../research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md))
- **Harness Lens and board.** See the benchmark-methodology page for the Qwen4 harness board; harness properties are host-side and carry no MI210 or Zen 5 constraint. ([w3d-harnesslens-engramedit-mi200-denormals](../research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md))

#### Source References (2026-12-06, intake Dec 5 + Dec 6 dive compile)
- [w1d-qwen4-inkling-harness-adapters](../research/deep-dives/intake-20261205-dec5/w1d-qwen4-inkling-harness-adapters.md) — dive write-up cited above
- [w1e-local-adapter-pilot-evidence](../research/deep-dives/intake-20261205-dec5/w1e-local-adapter-pilot-evidence.md) — dive write-up cited above
- [w3d-harnesslens-engramedit-mi200-denormals](../research/deep-dives/intake-20261206-dec6/w3d-harnesslens-engramedit-mi200-denormals.md) — dive write-up cited above


### Compiled Update (2026-12-29, intake-20261229-dec29)

- **Android Phone UI Control.** The handoff records all three phases as landed. The track bridges `src/cua/` and `src/tools/flashcua_ril.py` into `clients/android/ufh-intranet/` through opt-in `UfhAccessibilityService`. `UFH-ANDROID-CUA-SENSE-1` shipped read-only accessibility-tree sensing, sensitive-surface refusal and a ghost preview. `UFH-ANDROID-CUA-EXEC-1` added allowlisted execution, stale-screen refusal, Pause/Kill, staged confirmation and opt-in screenshot fallback. `UFH-ANDROID-CUA-DUPLEX-1` added hands-free Skydive streaming, reactive guards and spoken cancellation of pending gestures. [Android CUA handoff](../handoffs/active/harness-program.md).
- **Durable relay.** P12 proposes single-writer SQLite commit-before-ack for `SQLiteSessionStore` and `SWARM-RELAY-DOV`, with idempotent `request_id` deduplication, cursor resume and crash/restart tests. (intake-5002)
- **Delegation overlap.** Audit at least 50 logged traces using s³ overlap `(V−U)/V`, the fraction of total visits beyond unique visits, against a budget-matched best-of-N baseline. (intake-5015, intake-5016)
- **Cache telemetry.** P12 records the quarantined hierarchical-cache source as an offline telemetry audit, distinguishing request-hit and token-hit denominators and tracking failure epochs. (intake-5018)

#### Source References (2026-12-29, intake-20261229-dec29)

- [Stage 3 plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [December 29 intake progress](../progress/2026-12/2026-12-29-research-intake.md)
- [Android CUA handoff](../handoffs/active/harness-program.md)

### Compiled Update (2026-12-29, intake-20261229-arch-review)

- **Guarded workflow autotuning (P6/D2).** Cognify contributes role-sensitivity pruning and chunked successive halving to workflow search. Apply these to `prompt_forge` and the existing search surfaces, with mutations mediated by `mutation_apply_gate`. D2 declines the autonomous source-rewrite cog. (`intake-5060`, `intake-5061`)
- **Verifier placement and speculative run-ahead (P8).** Sherlock profiles vulnerability by injecting faults at temperature zero, then compares learned placement with zero-training Algorithm 1 (terminal, initial, then fan-in priority) at the same verifier budget. Eq. 8 bounds speculative downstream execution by verifier latency and caps expected waste by mismatch probability times execution and verification cost. Shadow replay accounts for rollback, including full rollback for code and math mismatches. (`intake-5070`)
- **Protocol ownership and policy receipts (P10).** Rayline CLI places model choice at the ARC gateway and preserves the harness request protocol. Its routing fork consumes signals, preferences and policy. The local shadow contract distinguishes routing controls from metadata and carries requested, selected and executing model and effort through a unified lookup and generation receipt. (`intake-5065`, `intake-5068`)

#### Source References (2026-12-29, intake-20261229-arch-review)

- [Cognify workflow autotuning](../research/deep-dives/intake-20261229-arch-review/w0_cognify.md)
- [Sherlock and Aragog deep dive](../research/deep-dives/intake-20261229-arch-review/w1_sherlock_aragog.md)
- [Rayline CLI and protocol ownership](../research/deep-dives/intake-20261229-arch-review/w1_rayline_cli_arc.md)
- [Stage 3 plan and shadow contracts](../research/deep-dives/intake-20261229-arch-review/stage3-plan.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **Interax Voice/Work duplex.** Interruptible voice turns run independently of durable work. SQLite receipts keyed by `messageId` make retries idempotent, and revision fencing prevents late writes after redirect or cancel. S3 landed the work facade and A2A 1.0 adapter in `EO@7a7b1dfd2` and `EO@4aecfd5a7`. (`intake-5221`, `intake-5224`, `intake-5227`)
- **Harness Conjugacy.** The portable snapshot-plus-datum checkpoint envelope landed in `EO@534388339` and supports Interax work recovery after a stream drop or server restart. (`intake-5160`, `intake-5224`)
- **Declarative swarm scheduling.** S3 landed parent-funded YAML spawn budgets, terminal reply receipts, sleep-until-mail slot release, and an external MCP referee with private state in `EO@abba48bc4`. (`intake-5229`, `intake-5231`, `intake-5274`)
- **Multi-agent chat and pools.** ColabFold Agents' durable chat and shared worker pool informed the standalone swarm benchmark, alongside SwarmChat threads and cursors and Letta's mention-only wake and delivery/reply tracking. The harness landed in `EO@d135e9179` with matched-budget topology comparisons. (`intake-5089`, `intake-5177`, `intake-5178`, `intake-5193`, `intake-5194`)
- **Rulings governance.** A Git-backed ledger makes confirmed operator decisions searchable and checks their wording and source pointers against the originating commit. Partial matches and conflicts go back to the operator. (`intake-5096`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [December 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [December 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [January 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [January 1 intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [December 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [December 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [January 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [January 1 S3 landing receipts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
