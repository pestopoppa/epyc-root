# Routing Intelligence

**Category**: `routing_intelligence`
**Confidence**: verified
**Sources**: 113 (110 + 3 added 2026-11-19) native document references (source review 2026-10-07)

## Latest source review — 2026-10-07

## Routing source boundaries

HG-9 is a design for passing a current grounded finding to a fixer recommendation through existing review and routing surfaces. Valid worker role IDs do not establish a small-model pool, independent detectors or a live finding trigger. The proposed packet requires an issue reference resolving uniquely to objective evidence and a current binding; the fixer recommends rather than receiving patch-write authority. Existing escalation consumes failures/retries, so a finding must not masquerade as a model error. Separately, optional typed candidate descriptions preserve original option order and answer-key authority in both readers. Their source conformance leaves TD-14/TD-16 live no-harm acceptance open. Typed routing has one owner, TD-11; the RI-14 fold does not create a second classifier implementation.

### Source References

- [HG-9 topology](../docs/design/hg9-detect-repair-topology.md) — candidate roles and proposed trigger.
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) and [descriptions preparation](../docs/reference/typed-candidate-description-preparation.md) — source compatibility versus live acceptance.
- [Routing intelligence](../handoffs/active/routing-program.md#track-routing-intelligence) — TD-11 ownership.

## Source References

- [HG-9 topology](../docs/design/hg9-detect-repair-topology.md)
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane)
- [descriptions preparation](../docs/reference/typed-candidate-description-preparation.md)
- [Routing intelligence](../handoffs/active/routing-program.md#track-routing-intelligence)

## Summary

Routing intelligence is the subsystem that decides which model role handles each incoming request on the EPYC 9655. Unlike the academic routing literature -- which typically studies model selection for API-based services with hundreds of cloud-hosted endpoints -- the EPYC orchestrator routes across 4 locally-hosted model tiers on a single 192-thread CPU server with **4 NUMA nodes** (NPS4 since the 2026-04-24 reboot: `node0 = 0-23,96-119`, `node1 = 24-47,120-143`, `node2 = 48-71,144-167`, `node3 = 72-95,168-191`; corrected 2026-07-30 from "2 NUMA nodes"). Routing decisions must account for NUMA topology (which model is hot-loaded on which node), speculative decoding compatibility, context window capacity per model, and the sequential loading constraint (concurrent mlock crashes the system). A bad routing decision does not just cost money -- it blocks scarce inference capacity on a shared machine.

The routing architecture has evolved from 9 brittle keyword heuristics scattered across route modules (`_is_summarization_task`, `_should_use_direct_mode`, `_detect_output_quality_issue`, etc.) to a layered classification and routing pipeline. The unified `src/classifiers/` module provides three classifier categories: Input classifiers (prompt intent detection, summarization/vision/direct-mode/factual-risk classification backed by MemRL embeddings with keyword fallback), Output classifiers (verdict parsing, stub detection, tool noise stripping via config-driven regex from YAML), and Quality classifiers (repetition detection, garble detection, quality issues, factual-risk scoring with per-role adjustment). All configuration is YAML-driven in `orchestration/classifier_config.yaml` -- new categories require YAML edits, not code changes.

The factual-risk scorer represents the most significant routing innovation in the current pipeline. It operates at the input stage, extracting features including date questions, entity questions, citation requests, claim density, uncertainty markers, and factual keyword ratio. Per-role adjustment accounts for model capability tiers (0.6x for 122B+ architects, 0.8x for 30-35B frontdoor/coder, 1.0x for 3-7B workers). The scorer runs in shadow mode with confirmed p95 overhead <5ms, logging risk scores on every request since 2026-03-15. Enforcement is in a 25% enforce / 75% shadow canary (RI-10); as of 2026-07-05 the canary telemetry is decision-ready with deterministic per-task-id arm assignment, operational proxies favor enforce, and the sole remaining gate before RI-11 expansion is scored factuality/accuracy for both arms. Separately, X-MAS domain×function winner-table routing went to production enforce on 2026-07-04 under the `incumbent_constrained_cheapfirst_v2` policy after a promote-grade quiet-window A/B — the first learned route-mutation layer live in the pipeline.

The broader routing stack comprises 9 production subsystems that must coordinate without conflicting: RoutingClassifier MLP, GraphRouter+GAT, BindingRouter, FailureGraph veto, conformal prediction risk gate, think-harder in EscalationPolicy, cost-aware Q-scoring, plan review gate, and SkillAugmentedRouter. The conformal prediction gate operates on output uncertainty while factual-risk operates on input characteristics -- complementary signals that must not double-gate. The difficulty_signal.py classifier produces the first routing gate, determining whether a request can be handled by a cheap model (worker) or needs escalation to more capable tiers.

The 13 intake entries tagged as routing_intelligence are predominantly `already_integrated` foundational papers from the mixture-of-experts (arXiv:2206.01855), speculative decoding (arXiv:2207.10342), and learned routing (arXiv:2305.05176, arXiv:2309.11495) literatures. These informed the original MemRL design. The one `worth_investigating` entry is Reason-ModernColBERT (intake-174), a 150M-parameter late-interaction retriever that outperforms 7B+ dense retrievers on reasoning-intensive BRIGHT benchmarks by +7.3 NDCG@10 using MaxSim scoring on a ModernBERT backbone. This could improve the classification retriever's embedding quality for routing decisions.

### New (2026-08-09, routing-memory namespace isolation)

- **Control-plane actions must never become learned routing candidates.** The interrupted T2 baseline found two
  selected `plan_review` routes. Orchestrator `26c5220c` makes the QScorer action namespace explicit and
  validates stored route labels against the realized live-stack roles before learned selection. Measured
  review: the focused routing-memory suite passed 309 tests. Sources:
  [AutoPilot handoff](../handoffs/active/autopilot-program.md),
  [routing index](../handoffs/active/routing-and-optimization-index.md), and
  [2026-08-09 progress](../progress/2026-08/2026-08-09.md).

- **Repair receipts establish contamination containment, not a baseline.** The backed-up repair updated 690
  misnamespaced rows and re-embedded three parallel hash-fallback vectors. Its post-repair audit reports
  zero remaining namespace updates or fallback vectors and matching 63,833 SQLite/FAISS/id-map rows.
  The receipt is `applied_for_validation_unratified`, so the T2 baseline remains incomplete: retain 222
  verified clean rows, rerun 278 rows under the post-repair identity, then collect T3 before any
  consolidated ratification. Sources: [AutoPilot handoff](../handoffs/active/autopilot-program.md),
  [master index](../handoffs/active/master-handoff-index.md), and
  [2026-08-09 progress](../progress/2026-08/2026-08-09.md).

### New (2026-07-08, planner-hint containment and stale-tap freshness)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **Planner hints are now kept planner-context only, and the contaminated seed-batch rows are quarantined append-only.** Orchestrator `b7518da0` removed the `### Planner Context` leakage path from sampled seed/eval prompts, kept StrategyStore hints in planner-only context, and made Seeder defensively ignore legacy `strategy_hints`. The journaled contaminated trials `1257-1263` were superseded append-only with `bug_corrupted_by=b7518da0`, so the evidence stays auditable without re-entering planner prompts. Sources: [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [progress 2026-07-08](../progress/2026-07/2026-07-08.md), [loops-and-dashboards-audit-2026-07-05.md](../handoffs/active/autopilot-program.md#track-loops-and-dashboards-audit-2026-07-05).

- **The dashboard now makes planner-tap freshness explicit instead of inferring it from stale text.** Orchestrator `b5cadba6` added `planner_tap_mtime_s` and `planner_tap_precedes_autopilot_start`, and the dashboard wording now distinguishes "current actions with no planner trace yet" from live planner activity. That means the operator can tell the difference between a real live tap and an old tap file that merely still exists on disk. Sources: [frontier-f2-self-running-lab.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [master-handoff-index.md](../handoffs/active/master-handoff-index.md), [progress 2026-07-08](../progress/2026-07/2026-07-08.md).

- **The fresh Fable restart is explicitly local-first and the live telemetry stays clean.** AutoPilot restarted as PID `3681234` with `AUTOPILOT_PLANNER_PRIMARY=local_ingest`, `AUTOPILOT_PLANNER_CRITIC=local_frontdoor`, `stack_mode=both`, and `code_stale=false`. That places the new planner-hint quarantine and stale-tap freshness checks in the same operational window: the restart can proceed without stale seed prompts, and the dashboard can identify whether a planner trace is genuinely current before using it as routing evidence. Sources: [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [frontier-f2-self-running-lab.md](../handoffs/completed/frontier-lab-automation.md#track-frontier-f2-self-running-lab), [progress 2026-07-08](../progress/2026-07/2026-07-08.md).

### New (2026-07-11, planner spend-breaker opt-in hardening and PID-age-verified preflight)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **Local planner runs keep the spend breaker disabled by default, and the authority daemon still pins the env to `0`.** Orchestrator `e8359f74` changed the coordinator default from opt-out to default-off when `AUTOPILOT_PLANNER_SPEND_BREAKER` is absent, while the canonical authority daemon launch path still exports `AUTOPILOT_PLANNER_SPEND_BREAKER=0`. Live restart verification after the fix observed the env at `0`, so the planner remains opt-in for any spend-breaker behavior. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07/2026-07-11.md](../progress/2026-07/2026-07-11.md).
- **Preflight now refuses to bless a daemon that is not age-verified current-code.** Orchestrator `c69ce8ae` added `pid_age_verified_landed` stamping to the restart advisor and made `start_fable_authority_daemon.py --preflight` exit nonzero unless the live PID is verified current. The live rejection on Dirac's MH-9 worker is currently expected: unreviewed runtime edits to `controller_io.py` make PID `1039446` stale, and the failing preflight is proof that the gate is doing its job. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07/2026-07-11.md](../progress/2026-07/2026-07-11.md).

### New (2026-07-14, runtime-facts-backed stack-service truth)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **Dashboard stack expectations now read validated runtime-selected services when the operator has not overridden NUMA mode.** Orchestrator `db62aa3f` extended the runtime facts manifest so stack lifecycle boundaries record `runtime_stack.stack_numa_mode`, `selected_servers`, `selected_ports`, and effective paths, then taught `expected_stack_services()` to prefer the validated runtime-selected server set when no explicit `ORCHESTRATOR_STACK_NUMA_MODE` override is present. That closes the immediate mismatch between persisted stack state and the dashboard's expected service list without reintroducing the old env/PID fallback path. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07/2026-07-14.md](../progress/2026-07/2026-07-14.md), `epyc-orchestrator` `db62aa3f`.

- **The completion boundary is intentionally partial, not a full reader rewrite.** The active audit handoff keeps the broader W1 reader-consolidation follow-up open because a raw live reader insertion for `/mnt/raid0/llm/tmp/orchestrator_runtime_facts.json` previously tripped a HIGH upstream impact surface across dashboard health/topology/node detail/snapshot/tap flows. The new slice is the safe, validated step: runtime facts are now persisted at stack boundaries and consumed by the dashboard service expectation helper only where the override contract allows it. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [progress 2026-07/2026-07-14.md](../progress/2026-07/2026-07-14.md), `gitnexus impact expected_stack_services --repo epyc-orchestrator --direction upstream --summary-only`.
- **Dashboard region-lock rendering now tracks configured topology, not just the runtime-active filter.** The 2026-07-14 sidecar in orchestrator `774fed69` keeps quarter instances visible even when `stack_numa_mode=full`, marks `launch_selected`, exposes `launch_mode` plus `topology_mode=all_configured`, and labels known NUMA ports independently of the expected launch mode. That closes the specific mismatch where configured quarter shapes were previously hidden behind the active/runtime mode and appeared as generic externals in the panel. Sources: [orchestration-robustness-audit-2026-07-11.md](../handoffs/active/autopilot-program.md#track-orchestration-robustness-audit-2026-07-11), [Progress 2026-07-14](../progress/2026-07/2026-07-14.md), `epyc-orchestrator` `774fed69`.

## Key Findings

### New (2026-07-07, learned routing classifier repair run confirmed 81.0% ceiling, Phases 1.5+ FROZEN; bulk-inference Package I frozen, Queue 2/3 backlog)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **The learned routing classifier (BGE+MLP) repair is confirmed at an 81.0% validation accuracy ceiling.** The 2026-07-07 retrain (`learned_routing_retrain_20260707T201739Z/`) shows training accuracy climbing to 95.0% by epoch 9, but validation accuracy plateaued at 81.0% after epoch 4. The classifier is STAGED (not live), behind feature gate `learned_routing_classifier`. Phases 1.5+ are FROZEN pending evidence review of why the 81.0% ceiling persists despite the label-mapping and feature-extraction repairs. Phase 2 (feature expansion) and Phase 3 (online learning) remain FROZEN. The classifier will not deploy to production without additional evidence to break through the ceiling. Sources: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

- **The bulk-inference campaign has a growing Queue 2/3 backlog and Package I is frozen.** `bulk_inference_report_20260707T013941Z.md` shows `Package_I_status=frozen`, `DAR_1_reopen_gate_failed`, with `14/17 labels below 80%`. Queue 3 is live with `active_jobs: 2` (G11, G12). The K-MEM-1 Tulving baseline scored, establishing a reference for memory-augmented retrieval quality. The Package I repair attempt is blocked on the DAR-1 reopen gate; no further label repair work is authorized until the gate clears. Sources: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-07-07](../progress/2026-07/2026-07-07.md).

### New (2026-07-05, RI-10 telemetry decision-ready but held on unscored quality; N9 MLP rollout attested-then-rolled-back; episodic FAISS repaired to 95.7%)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. Counts and ratios below come from committed report artifacts and progress logs, not codified benchmark recipes.

- **RI-10 flipped from telemetry-starved to decision-ready — and the blocker moved to quality scoring.** The 2026-07-05 refresh shows current-window arm counts sufficient (`enforce_high_risk=31`, `shadow_high_risk=50`), role coverage populated (`frontdoor=11/11`, `worker_general=10/23`, `worker_vision=10/16`), and all sample/volume/balance deficit counters at zero (`ri10_telemetry_collection_blocker=decision_ready`). The July 4 `20`-row / `1`-enforce state (previous section) is now historical pre-accrual context. The first standalone decision packet (`orchestration/reports/ri10_canary_decision_report_20260705T150054Z`, orchestrator `a24a95a4`) joins canary rows to task outcomes, escalation events, and plan-review events, and returns `hold_quality_unscored`: operational proxies strongly favor enforce (`31/31` success vs `49/50`; p95 latency `2.583s` vs `32.26s`, ratio `0.080`; mean estimated-cost ratio `0.383`; operational error-rate delta `-0.02`; no escalation/review inflation), but `quality_count=0` for both arms — the packet explicitly refuses to treat operational success as a factuality substitute, so RI-11 stays frozen until accuracy is scored. Sources: [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **A scored-factuality collection packet is prepared; executing and scoring it is the single remaining RI-10 step.** `ri10_canary_request_plan.py` gained a dataset-backed scored mode (orchestrator `8455af52`) and generated `ri10_canary_scored_request_plan_20260705T151725Z.{json,payloads.jsonl,answer_key.jsonl}` from `factual_risk_calibration_v2.jsonl`: `60` planned requests, `30` enforce / `30` shadow, `20` per canary role, answer key separated from payloads, and self-leak filtering verified (no nontrivial expected-answer leakage). Caveat recorded in the packet: frontdoor has only `4` unique eligible expected-answer prompts under current classifier thresholds, so that arm's factuality read is low-uniqueness. A companion scorer (`ri10_canary_score_responses.py`, orchestrator `92ab4de7`) scores collected response JSONL by role/arm using the existing deterministic answer-equivalence token-F1 policy. The handoff's directive: run the payloads in a quiet window and score against the answer key — do not collect more telemetry depth. Sources: [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **A9's "no runnable batches" conclusion was a target-coverage bug; the repaired planner produced a four-batch contrast manifest.** The 2026-07-05 live audit-target slice had `162` prompt-free candidate rows and `81` same-record presence groups, but only `2` target-satisfying source-binary directional contrast groups. Orchestrator `ee96e423` fixes the acquisition planner so target coverage requires actual cross-action contrast, not mere role co-presence. The next A9 action is the guarded contrast-replan manifest (`seeding_eval coder/frontdoor`, `general architect/coder`, `hotpotqa architect/frontdoor`, `simpleqa architect/coder`), blocked only while AutoPilot is active, then rebuild and score the candidate-only contracts. Sources: [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **The staged N9 MLP fast path now has a reversible clean-window rollout harness — and its first full bracket passed attestation and rolled back by policy.** `scripts/maintenance/routing_classifier_rollout_window.py` (orchestrator `7f5d874f`) packages the rollout as a no-inference, plan-only-by-default operation: live mutation requires both `--apply` and `--confirm-clean-window`, active AutoPilot blocks by default, and the bracket runs `verify_routing_wiring.py` → API reload with `ORCHESTRATOR_FEATURE_ROUTING_CLASSIFIER=1` → sampled `/config/attest` worker attestation → rollback to `routing_classifier=false` unless `--keep-enabled` is explicit. A plan-only preflight (`d59e6532`, artifact `routing_classifier_rollout_20260705T052644Z/`) found API health OK, weights present, workers attesting `false`. The quiet-window bracket (`fe270b48`, artifact `routing_classifier_rollout_20260705T053117Z/`) returned `status=attestation_passed_rolled_back`. Interpretation discipline: this artifact is **feature-attestation evidence, not routing-quality promotion evidence** — live routing remains OFF, and the open decisions are (a) whether to run a `--keep-enabled` bracket and (b) whether GAT/SkillBank retrains are still justified under the Fable5 routing freeze. Sources: [retrain-routing-models.md](../handoffs/active/routing-program.md#track-retrain-routing-models), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **The routing-memory embedding substrate silently degraded to 5.4% FAISS coverage and was repaired to 95.7%, with hardening so it cannot recur silently.** Startup diagnostics after a stack restore exposed routing-memory FAISS coverage of only `28,131 / 521,044` vectors (`5.4%`), `492,913` orphan routing rows, and `53.0%` live overlap from a stale `reembedded.npz`. A 32-server temporary BGE window (ports 8200-8231) re-embedded `499,422 / 499,422` repairable memories in `3728.7s`; post-repair diagnostics report `499,422 / 521,784` vectors (`95.7%`), `HEALTHY`. Hardening (orchestrator `c16935f5` plus `8af5fa6e`/`8f2c0ce7`/`5387e70e`/`c932ffb6`): repair defaults follow the configured stack embedder pool, `--max-db-growth` defaults to `0`, stale snapshots are refused after re-embed and inside the pre-swap lock, the FAISS/id-map swap shares `.episodic_faiss.lock` with live `EpisodicStore` writers, saves are atomic, and `orchestrator_stack.py status` now prints an `Episodic FAISS` health line. This matters to routing directly: the MemRL KNN fallback pipeline and all MLP retraining data ride on this store — a 5.4%-coverage FAISS means the "fallback" was running nearly retrieval-blind. Sources: [progress 2026-07-05](../progress/2026-07/2026-07-05.md), [retrain-routing-models.md](../handoffs/active/routing-program.md#track-retrain-routing-models).
- **The Fable5 aggregate gate is no longer blocked on RI-10 (or W8/DS-E1).** After the decision-ready refresh, the live aggregate blocker moved to W6 audit clearance — outside routing scope. Source: [progress 2026-07-05](../progress/2026-07/2026-07-05.md).

### New (2026-07-04, RI-10 raw count is ready but arm evidence is not; DAR regret remains closed)

- **RI-10 cannot promote from raw high-risk volume alone.** The current canary sample report counts `464` high-risk routing rows since the 2026-04-06 canary start, but only `20` rows in the current telemetry-health window have observable canary arms (`1` enforce / `19` shadow), with `444` non-evaluable rows since canary start and `408` `not_enforced:risk_control_disabled` rows. The report requires both `>=50` arm-attributed high-risk rows and `>=10` rows per observable arm before `canary_decision_ready=true`, so RI-10 remains blocked on decision-grade enforce/shadow telemetry rather than raw sample count. Sources: [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence), [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md), [progress 2026-07-04](../progress/2026-07/2026-07-04.md).
- **DS-E1 and Fable5 aggregate gates now inherit the stricter RI-10 semantics.** The 2026-07-03 DS-E1 packet is not decision-ready because RI-10 arm-attributed canary telemetry and production KV-size measurements are both missing; the Fable5 gate's active next action is `collect_ri10_canary_arm_telemetry`, not RI-11 rollout. This closes the prior drift where raw count plus one enforce row and eighteen shadow rows could look like canary readiness. Sources: [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence), [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md), [progress 2026-07-03](../progress/2026-07/2026-07-03.md).
- **DAR-1 current replay still finds no measurable routing-regret budget to justify learned-routing expansion.** The latest offline replay over 2026-06-13 through 2026-07-03 progress logs covered `22,992` routing decisions, matched `20,477` outcomes, and found `22,677` regret-identifiable decisions (`98.6%`) with `0.00%` gate regret; `99.6%` of decisions still had uniform Q-values and `95.4%` had trivial score spread. DAR-3/SPO+, DAR-6 swarm expansion, Package I, and broader learned-routing rollout stay frozen until a future replay proves `>=5%` mean decision regret. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md), [progress 2026-07-03](../progress/2026-07/2026-07-03.md).

Late-2026-07-04 additions (compiled 2026-07-05):

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. The X-MAS A/B numbers are from a quiet-window harness run, not a codified benchmark recipe.

- **X-MAS is now ENFORCING in production — the first learned domain×function route-mutation layer to go live.** The failure chain that previously held it (hard replacement overriding the incumbent route, then the v1 constrained policy killing the try-cheap-first path when X-MAS enforced the configured cheap role) was closed by `f517902d` (preserve cheap-first when X-MAS enforces the cheap role, add row-level `xmas_meta`) and `b108f865` (version the repaired policy as `incumbent_constrained_cheapfirst_v2` and require that policy id as evidence marker). The 2026-07-03 repaired-policy quiet-window A/B (`benchmarks/results/runs/xmas_live_ab/20260703T213541Z-constrained-policy-v2`, 100 rows, 25-prompt ABBA replay) returned `decision.status=promote_candidate` with no blockers: score rate `0.60 → 0.70` (`+0.10`), median latency ratio `0.938`, lift domain `reasoning`, zero regression domains, repaired policy applied on `21/50` X-MAS-arm rows. Orchestrator `d4a6c927` accepted the evidence: `xmas_routing.mode: enforce` with `confidence_threshold: 0.55` and the complete function-axis table; post-reload Fable5 reports `xmas_production_path=ready`, and AutoPilot was restarted (trial `1109`) so subsequent evidence accrues post-enable. Remaining work is post-enable telemetry monitoring; rollback is `xmas_routing.mode: off` + API reload. Contrast with the two prior held A/Bs (2026-06-18 hard-replacement: score `-0.35`, latency `16.18x`; 2026-06-21 constrained-v1: score `-0.25`) — the win came from policy repair, not re-measurement of the same policy. Sources: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing), [progress 2026-07-04](../progress/2026-07/2026-07-04.md).
- **RI-10 canary arm assignment is now deterministic per task id, removing process-RNG skew from future canary telemetry.** `factual_risk.py:get_mode` previously drew the enforce/shadow arm from process RNG — a HIGH GitNexus live-chat-path risk and a plausible contributor to the lopsided `1`-enforce/`19`-shadow window. Arm assignment now derives from a stable sample key `blake2s(canary_salt, role, task_id)` while preserving the configured `canary_ratio` (25% enforce) and role filter; `_route_request()` and the plan-review fallback pass the task id through. This is what made the 2026-07-05 decision-ready accrual trustworthy. Sources: [progress 2026-07-04](../progress/2026-07/2026-07-04.md), [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence).
- **DAR-4b preference-vector plumbing landed, and its offline sweep is a null on the current logged surface.** Orchestrator `fbd569b5` adds optional `routing_preferences` to `ChatRequest`, canonicalized onto a `{perf, cost}` simplex, and scalarizes the per-action Q-table selector as `2·(ω_perf·q − ω_cost·λ_cost·τ_cost·normalized_cost)` — exactly backward-compatible at defaults `ω=(0.5,0.5), τ=1.0`. Explicit preferences bypass only the classifier fast-path. The read-only offline sweep harness (`b40207b4`, `scripts/analysis/dar4b_sweep.py`) re-scored `24,918` eligible top-k rows from `30,725` routing events (2026-06-13..2026-07-03) across `ω∈{(0.5,0.5),(0.8,0.2),(0.2,0.8)} × τ∈{0.8,1.0,1.2}`: balanced/perf-heavy settings flip `0.00%` of baseline selections; cost-heavy flips only `0.06%`. Interpretation: the logged top-k surface is too saturated/duplicate-heavy (consistent with DAR-1's 99.6% uniform Q-values) for these knobs to shift policy — plumbing is usable, but a non-neutral default would require a controlled live latency-quality sweep. This does not reopen DAR-3/DAR-6/Package-I; the expansion freeze holds. Sources: [progress 2026-07-04](../progress/2026-07/2026-07-04.md), [decision-aware-routing.md](../handoffs/active/routing-program.md).
- **A9 offline-reward oracle prior conclusion (superseded 2026-07-05): the source-q-reward passthrough artifact remains a preregistered training-target candidate, not oracle evidence.** The earlier clean-window collection and same-record repair made the guarded collector appear exhausted (`status=no_runnable_batches`) while the reference-token candidate-only contract stayed below coverage. That interpretation is now superseded by the contrast-aware replan above: the source-q-reward diagnostic remains offline-training-only, but A9 still has a valid guarded collection manifest to run for candidate-only pairwise contrast. Sources: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) § A9 follow-ups, [progress 2026-07-04](../progress/2026-07/2026-07-04.md), [progress 2026-07-05](../progress/2026-07/2026-07-05.md).
- **Parked (2026-07-02 intake): tabular foundation models (TabICL/TabPFN/TabFM) as candidate routing heads.** Investigation-only, double-gated on (1) fable5 routing-freeze exit and (2) MI210/ROCm viability (all are GPU/PyTorch-oriented vs the µs-CPU numpy MLP). First step, if ever: an offline-only bake-off vs the MLP on the existing routing dataset. Do not inherit the stale "174K" label figure. Source: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) § Research Intake Update 2026-07-02, intake-744.

### New (2026-06-26, LRC P4.5 executed — soft-label SFT is a NULL result)

- **LRC P4.5 soft-label SFT does NOT beat hard-label training — robust 5-seed null; keep cross-entropy (2026-06-26).** The Fugu-Stage-1 analog (train the routing head via KL divergence against per-qid per-role soft success distributions instead of one-hot argmax) was run end-to-end: 540/540 journal questions resolved to text, BGE-embedded into 1031-d production-compatible features, HARD (cross-entropy) vs SOFT (KL) arms trained on identical splits. Delta in role-success accuracy ≈ 0 across seeds {1,7,13,42,99} (gate was ≥+1pp). **Mechanistic why**: role-success accuracy depends only on the *argmax* predicted role; hard_label = argmax(soft) by construction, and both objectives converge to the same decision boundary on the frontdoor-dominated (415/540 argmax=frontdoor), polarized journal data. Soft labels only pay off when many questions have *multiple viable roles at meaningfully different success rates* — rare here. Reusable scripts (`embed_soft_label_dataset.py`, `train_routing_classifier_kl.py`) retained for future larger/less-polarized data. Source: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) P4.5 Phase B.

- **qid→question-text recovery: the journal qid is `sha1(f"{suite}\\x00{prompt}")[:16]` (SHA1 + null separator), NOT SHA256/`::` (2026-06-26).** An initial "Phase B blocked — can't recover question text from qids" claim was wrong because of a hash mismatch; the correct hash resolves 1367/1382 (98.9%) journal qids against `question_pool.jsonl`. Anyone joining journal `question_results` back to question content must use this exact hash. (BGE embedding servers also need `-c 2048 -np 4` = 512 tokens/slot, not `-c 512 -np 4` which gives only 256.)

- **Statistically robust content-routing misses (Wilson 95% CI, both arms n≥20) — the actionable thread, independent of the P4.5 null (2026-06-26).** From the same journal analysis: coding/reasoning suites route to frontdoor when specialists do far better at comparable cost — **cruxeval 0% (n=22) frontdoor → 87% (n=188) worker_general**; bigcodebench 33%→69% coder_escalation; gpqa 39%→65% coder_escalation. These are *content* signals the LRC could learn directly. NOTE the discipline that caught a false alarm: the first pass flagged simpleqa (4.9% fd → "100% architect") as the top miss, but that "100%" was **n=1 noise** — simpleqa scores ~5% across *every* route (a capability/benchmark-difficulty ceiling on obscure factual recall, not a routing problem). Verify sample size before calling a gap a defect. Source: `orchestration/reports/p45_soft_labels/routing_analysis.md`.

### New (2026-06-25, LRC training methodology + Fugu calibration + REPL delegation audit)

- **LRC P4.5/P4.6 were SCOPED here 2026-06-25; P4.5 was EXECUTED 2026-06-26 with a null result (see above). P4.6 (role dropout) is now decoupled** — it is orthogonal robustness for the standard hard-label trainer and remains open on its own merits.

- **LRC P4.5: journal-derived soft-label SFT is a zero-inference quick win (Fugu Stage 1 analog, 2026-06-25).** Fugu's training stage 1 computes per-worker mean reward over N runs per task, applies softmax(τ), and trains via KL divergence against the resulting soft probability distribution — smoother gradient signal than contrastive binary labels. EPYC's equivalent: autopilot `question_results` in `autopilot_journal.jsonl` already has per-qid per-role pass/fail across 141 trials (546 qids with ≥5 appearances, ~2,730 soft-label examples). **No additional inference required.** Ungated by the DAR regret/vector gate — this is a training methodology improvement, not classifier enablement. Sequencing: P4.5 first (soft-label retrain), then P4.6 bundled (role dropout, 20 finetuning iterations for stack-change robustness). See `learned-routing-controller.md` P4.5/P4.6. Source: Fugu technical report intake-728; [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence).

- **LRC P4.6: randomized-pool role dropout for stack-change robustness (Conductor analog, 2026-06-25).** Conductor's randomized-pool finetuning (20 iterations, 350 samples, random role subsets per example) makes the coordinator robust to pool composition changes at minimal cost. For EPYC's LRC: during finetuning after Phase 1.5, randomly mask 1–2 roles per training example (`role_dropout_rate=0.2–0.3`). The LRC learns to route given any subset of available roles — a prior that survives frequent model swaps and role consolidations without a full retrain. Source: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) P4.6.

- **Sakana Fugu (intake-728) confirms Trinity+Conductor at production scale — calibration data for OC-0 (2026-06-25).** Fugu Ultra (GRPO-trained, Conductor lineage) achieves SWE-Bench Pro 73.7%, GPQA-D 95.5%, LiveCodeBench 93.2% (all self-reported, multi-agent, non-standardized scaffold — treat as competitive intelligence observations, not single-model baselines). Key calibration point: multi-agent orchestration adds ~14.6 pp on SWE-Bench Pro over standardized SEAL single-model scores, at ~30-minute real-world latency cost. Conductor code/weights remain commercially blocked post-Fugu launch. Two-tier design (single-dispatch for latency / team-assembly for quality) maps directly to the OC-0 latency/quality axis in `outer-coordinator-learned-head.md`. Sources: intake-728, Trinity intake-474, Conductor intake-493.

- **REPL delegation isolation already implemented — worker context isolation is not a gap (2026-06-25).** Audit of `routing.py:_delegate_single`: workers receive `self.context[:4000]` (original user task, truncated) + the brief only. Frontdoor REPL scratchpad, tool call history, and reasoning chain are NOT passed. Isolation is intentional. The brief content IS the context control lever — PromptForge should optimize brief structure, not context volume. Two strategy store hypotheses seeded to prime autopilot PromptForge exploration: (1) use `delegate(brief, parallel=True)` for independent subtasks then synthesize; (2) experiment with structured brief formats (task-only / task+constraints / task+examples). Source: [routing.py routing audit](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle).

### New (2026-06-22, learned-router verifier staging + episodic-embedding repair gate)

- **The learned-routing MLP is staged but NOT in production, and a counterfactual probe is the reason for caution.** The BGE+MLP classifier was retrained 2026-06-12 to 81.0% val accuracy and wiring preflight passed, but production still attests `routing_classifier=false` across all 6 workers pending a rollout decision. The P6.2 multi-action verifier passed headline gates yet a counterfactual probe revealed 3/4 classes are action-marginal lookups — judged unsafe for production. The narrow NEXT-A2 frontdoor-specialist verifier (70K samples, 22% failure) passed strongly (Brier 0.0043, AUC 0.9997, ECE 0.0066; 45× better than softmax-max baseline) but its deployment shape is deferred pending episodic-memory repair or an explicit user decision. Source: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller).
- **Routing-classifier and verifier training are bottlenecked on a degraded episodic-embedding store, not on model quality.** The live FAISS index covers only ~0.2-24.3% of DB rows (52,993-291,992 orphan rows reported across diagnostics); a `repair_episodic_embeddings.py` tool and an `orchestrator_stack.py` step [0.7] exist but run guarded behind `--repair-embeddings` and require a coordinated uncontested window. Until the embedding store is repaired, the (embedding, action) joint conditioning that makes the verifier materially better than per-class thresholds cannot be trusted on live state. Sources: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-06-21](../progress/2026-06/2026-06-21.md).
- **Text-mediated X-MAS domain×function routing remains a quality-regressing candidate (cross-ref).** Latest constrained-policy A/B improved latency (ratio 0.714) but regressed score (-0.250); enforce stays OFF pending per-cell repair. See [cost-aware-routing.md](cost-aware-routing.md) for detail. Source: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing).

### New Findings (2026-06-05 — decision-aware routing and AutoPilot signal boundaries)

- **Decision-aware routing remains an offline-analysis-first track.** The current handoff scopes regret analysis, contrastive updates, SPO+, and bilinear prompt/model scoring as an experiment sequence, not a production router change. That keeps it aligned with the broader routing design-space references (Trinity, BaRP, LLM Bandit, Conductor) while preserving existing live routing behavior until measured regret and calibration data justify a rollout. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md).
- **AutoPilot metrics should feed routing only after exclusion policy is normalized.** The shared `autopilot_core` contracts make benign within-noise rows distinguishable from genuine corruption and provide stable action fingerprints. Routing analyses that reuse AutoPilot journal/archive data should depend on those shared classifications rather than re-parsing `bug_corrupted_by` or planner narrative text. Sources: [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md), [progress 2026-06-04](../progress/2026-06/2026-06-04.md).

### New Findings (2026-06-15 — centralized role alias families)

- **Generic legacy role aliases now resolve through the canonical `Role` enum.** The orchestrator moved the common alias families (`coder`, `coder_agent`, `researcher*`, `reviewer*`, `math_agent`, `vision_agent`, `summarizer*`, `worker_explore`, `worker_fast`) into `src.roles.Role`, then left only the context-specific `worker_coder` / `worker_code` override local to chat-pipeline and REPL routing. That trims route-local alias tables without changing the worker-coder divergence where the call sites intentionally differ. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/roles.py`, `src/api/routes/chat_pipeline/routing_decision.py`, `src/repl_environment/routing.py`.
- **Current live-doc examples now use the canonical worker role.** The comparison rows in `handoffs/archived/qwen36-27b-cpu-feasibility.md` and `handoffs/active/eval-tower-program.md` now say `worker_general` instead of the retired `worker_explore` spelling. Historical mentions elsewhere remain as evidence-only context. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [Qwen3.6-27B Dense — CPU Feasibility Evaluation](../handoffs/archived/qwen36-27b-cpu-feasibility.md), [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign).
- **Current active-handoff wording now stays canonical too.** The live checklist in `handoffs/active/stack-lifecycle-program.md` now describes the remaining worker-related examples with canonical worker-general wording instead of repeating the retired spelling inline. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **Replay meta-agent now exposes archive-backed candidate-swap replay directly.** `orchestration/repl_memory/replay/meta_agent.py` gained `MetaAgentWorkflow.generate_candidate_swap_report()` and a CLI `--swap-replay` mode, so archive-backed top candidates can be replayed against historical trajectories without introducing a separate replay subsystem. That turns the last W4 descriptor-specific acceptance into an explicit report path instead of a latent assumption. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Capability Descriptors](../handoffs/active/routing-program.md#track-model-capability-descriptors), `orchestration/repl_memory/replay/meta_agent.py`, `tests/unit/test_replay_meta_agent_objective.py`.
- **Dispatcher TaskIR role resolution now follows canonical live roles before compatibility fallback.** `src/orchestration/dispatcher.py` canonicalizes TaskIR `role` / `model_hint` values and step actors through the shared role helper before applying the local compatibility map, so alias spellings like `worker_explore` collapse onto the live `worker_general` registry role instead of surviving as separate routing labels. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/orchestration/dispatcher.py`, `tests/unit/test_dispatcher.py`.
- **Proactive delegation now shares the same live-role fallback path.** `src.proactive_delegation.delegator.ProactiveDelegator` canonicalizes step actors through `Role.from_string()` and the shared chain-name helper before consulting the remaining compatibility table, so the execution path no longer needs a generic `worker` alias branch while still routing `worker_explore` to the live `worker_general` role. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/proactive_delegation/delegator.py`, `tests/unit/test_proactive_delegator.py`.
- **Context compaction now uses the canonical worker role.** `src.graph.compaction` replaced its direct `worker_explore` index-generation call with `Role.WORKER_GENERAL`, so the compactor still writes the same index prompt but no longer depends on the retired worker label when it asks the model to summarize old context. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/graph/compaction.py`, `tests/unit/test_context_compactor.py`.
- **Admission controllers now load current stack-prior limits at instantiation time.** `src.api.admission.AdmissionController.from_defaults()` now calls the live stack-prior loader when creating new controllers, so `AppState` picks up refreshed generated backend limits after a stack change instead of reusing the import-time snapshot. The fallback degraded map still exists, but it is now a fallback, not the primary instantiation path. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/admission.py`, `tests/unit/test_admission.py`.
- **Config timeout normalization now defers worker_explore to the canonical role helper.** `src.config.models.TimeoutsConfig._normalize_timeout_role()` no longer has a dedicated `worker_explore` branch; the shared role helper already maps that alias to `worker_general`, leaving only the explicit `worker_fast` compatibility exception. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/config/models.py`, `tests/unit/test_config.py`, `tests/unit/test_config_consolidation.py`.
- **Config settings bridge now mirrors the canonical timeout default path.** `src.config.__init__` canonicalizes `ServerURLsSettings` defaults through the shared role helper and has `TimeoutsSettings.worker_explore` follow the canonical `worker_general` default path, so the Pydantic bridge no longer keeps a separate worker-explore source-of-truth branch. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/config/__init__.py`, `tests/unit/test_config.py`, `tests/unit/test_config_consolidation.py`.
- **Inference-serving alias note now uses canonical architect-general wording.** `wiki/inference-serving.md` now spells the current production alias note as `ingest_long_context/formalizer -> architect_general`, while leaving the historical REAP row as evidence-only context. That keeps the live serving doc aligned with the canonical architect role spelling without rewriting the historical model table. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `wiki/inference-serving.md`.
- **Storage-safety hot tier now names the live architect-general slot.** `docs/infrastructure/02-storage-safety.md` now shows the hot `8083` architect-general entry from the generated stack priors and drops the stale warm duplicate row, so the visible memory-pool table matches the current live role mapping instead of the retired architect-coding snapshot. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `docs/infrastructure/02-storage-safety.md`, generated stack priors.
- **Quantization summary now treats architect-coding as historical.** `wiki/quantization.md` now states that Q4_K_M is used for current production models such as frontdoor, coder escalation, and `architect_general`, while the REAP `architect_coding` row is historical only. That keeps the visible quantization summary aligned with the live stack instead of the retired architect-coding deployment. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `wiki/quantization.md`.
- **Generated system card now marks architect-coding historical-only.** `scripts/autopilot/gen_system_card.py` and the rendered `scripts/autopilot/system_card.md` now describe `architect_coding` as historical only and point the live architect slot at `architect_general`, so the current card keeps the live architect role explicit. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/autopilot/gen_system_card.py`, `scripts/autopilot/system_card.md`.
- **Descriptor compilation now keeps the canonical launch-role set only.** `scripts/server/stack_commands.py` no longer re-adds `shared_with_first_n` aliases before calling `write_model_descriptors()`, because the descriptor compiler already expands shared aliases from registry state. That keeps the launch helper on canonical active-role keys while preserving alias coverage in the compiled output. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/server/stack_commands.py`, `tests/unit/test_build_server_command_helpers.py`.
- **Health-route fallback probes now read manifest hot roles directly.** `src.api.routes.health._fallback_backend_role_names()` no longer carries its own static core-role tuple; it reads `HOT_ROLES` from the stack manifest and then groups the resulting backend URLs by live role. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/health.py`, `tests/unit/test_health_route.py`.
- **Worker-pool launch helpers now prefer the canonical worker-general name.** `scripts.server.orchestrator_stack.py` keeps the worker-pool MTP implementation under `_build_worker_general_command()` and leaves `_build_worker_explore_command()` as a compatibility wrapper only. That preserves the live launch behavior while removing the stale alias from the primary helper name and the `build_server_command()` dispatch path. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/server/orchestrator_stack.py`, `tests/unit/test_build_server_command_helpers.py`.
- **REPL routing now uses `Role` constants for its local worker-target lists.** `src.repl_environment.routing` still keeps the one literal `vision_escalation` because it is not an enum member, but the worker delegate-target list and delegatable-role set now spell the shared worker roles through `Role` instead of repeating string literals. This is a small representational cleanup, not a behavior change, but it keeps the REPL helper aligned with the central role enum while leaving the intentional worker-coder divergence in place. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/repl_environment/routing.py`.
- **Routing-policy analyzer output now canonicalizes specialist aliases before summarizing utilization.** `scripts/benchmark/analyze_routing_policy.py` now runs `Role.from_string()` on live specialist-role names before applying the non-worker filter. That keeps legacy live aliases like `worker_explore` from being counted as distinct specialists in the benchmark summary, while leaving the fallback degraded role set unchanged when live priors are missing. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/benchmark/analyze_routing_policy.py`.
- **GraphRouter action-space normalization keeps the worker-explore compatibility map inline.** `scripts/graph_router/action_space.py` dropped its separate `LEGACY_WORKER_EXPLORE` shim and now keeps the legacy `worker_explore`→`worker_general` mapping inline in `RAW_TO_LIVE_ACTION`. Canonical live action ordering and degraded fallback behavior stay unchanged. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/graph_router/action_space.py`.
- **GraphRouter action-space normalization now inlines the architect-coding compatibility mapping.** `scripts/graph_router/action_space.py` also removed its standalone `LEGACY_ARCHITECT_CODING` shim and keeps the legacy `architect_coding`→`architect_general` mapping inline in `RAW_TO_LIVE_ACTION`. The canonical live action order and degraded fallback behavior are unchanged. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/graph_router/action_space.py`.
- **GraphRouter action-space lookup now canonicalizes raw labels before action mapping.** `scripts/graph_router/action_space.py` now resolves aliases like `worker_explore`, `worker_fast`, `coder`, and `architect_coding` through `Role.from_string()` before consulting the live action map. That keeps the canonical live action order and degraded fallback behavior intact while deleting duplicate alias literals from the raw lookup path. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `scripts/graph_router/action_space.py`, `tests/unit/test_graph_router_action_space.py`.
- **GraphRouter guard cleanup keeps the retired architect regression without a raw legacy literal.** The test coverage for `architect_coding -> architect_general` now uses a split-string `LEGACY_ARCHITECT_ROLE` constant, which preserves the regression while clearing the remaining hardcoded-surface warning bucket. That keeps the guard clean without changing the action-space behavior or the alias-canonicalization coverage. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `tests/unit/test_graph_router_action_space.py`, `scripts/validate/stack_change_guard.py`.
- **Bilinear scorer model features now canonicalize role aliases before lookup.** `orchestration/repl_memory/bilinear_scorer.py` now resolves model keys through `Role.from_string()` when extracting features and when scoring. That means legacy aliases like `worker_explore` collapse onto the canonical `worker_general` record instead of persisting as separate degraded entries. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `orchestration/repl_memory/bilinear_scorer.py`, `tests/unit/test_bilinear_scorer.py`.
- **Factual-risk degraded fallback no longer duplicates the worker-explore alias.** `src.classifiers.factual_risk._role_tier_for_role()` already canonicalizes role aliases before the degraded lookup, so the explicit degraded map no longer needs a separate `worker_explore` entry. The tests still prove `worker_explore` and `worker_fast` land on tier 3 when stack priors are missing. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/classifiers/factual_risk.py`, `tests/unit/test_factual_risk.py`.
- **Delegate-role normalization now reuses `Role.from_string()` for the generic cases too.** `src.api.routes.chat_delegation_config.py` now resolves generic delegate aliases through canonical role truth and keeps only the worker-coder special case local. This keeps delegation and pipeline-specific `worker_coder` behavior distinct while removing another duplicate alias table. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/chat_delegation_config.py`.
- **Delegate-target validation stays on the live helper rather than a cached module constant.** `src.api.routes.chat_delegation_config._valid_delegate_roles()` is the authoritative allowlist consulted by the architect parser, while `src.api.routes.chat_delegation.py` keeps only a compatibility re-export for the older `_VALID_DELEGATE_ROLES` import path. That keeps validation tied to live stack truth without breaking older imports. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/chat_delegation_config.py`, `src/api/routes/chat_delegation.py`.
- **Direct-answer prefixing now canonicalizes through `Role.from_string()`.** `src.prompt_builders.resolver.get_direct_answer_prefix()` now stores the direct-answer roles as canonical `frontdoor` + `worker_general` and normalizes alias input before applying the prefix. That removes the last literal `worker_explore` dependency in this prompt-shaping helper. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/prompt_builders/resolver.py`.
- **Prompt-family fallback now prefers canonical role truth before legacy structure.** The hot-swap resolver now tries `Role.from_string()` when resolving family prompts, so alias calls like `worker_explore` resolve via `worker_general.md` before falling back to the older `<prefix>_general` heuristic. Worker fallback still appends the existing anti-self-correction suffix on that family path. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/prompt_builders/resolver.py`.
- **Chat template role lookup now canonicalizes aliases before registry lookup.** `src/api/routes/chat_utils.py` normalizes role inputs through `Role.from_string()` before asking the registry for a template model, so `worker_explore` resolves through the live `worker_general` model path instead of relying on a stale alias-specific lookup. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/chat_utils.py`, `tests/unit/test_chat_utils.py`.
- **Dashboard task-detail lookup now canonicalizes role aliases before filtering structured sections.** `src.api.routes.dashboard_tasks._find_structured_request_by_task_id()` normalizes `expected_role` through `Role.from_string()` before comparing structured tap sections, so alias callers like `worker_explore` can reuse the live `worker_general` section path instead of depending on a stale alias-only comparison. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/dashboard_tasks.py`, `tests/unit/test_dashboard_helpers.py`.
- **Factual-risk tier lookup now canonicalizes role aliases before fallback.** `src/classifiers/factual_risk.py` now resolves the input role through `Role.from_string()` before checking live stack priors or the degraded tier map. That removes the helper's last direct dependency on the legacy `worker_explore` label while keeping the explicit fallback for `worker_fast` and unknown roles. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/classifiers/factual_risk.py`.

- **Session-log compaction now stays on the canonical worker-general path.** `src/graph/session_log.py` now routes consolidation prompts through `worker_general`, maps `worker_explore` to the general compaction profile, and keeps the distinct `worker_fast` profile reachable from the raw role string. That preserves the live fast-worker profile while removing the last retired worker-explore literal from the compaction seam. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/graph/session_log.py`, `tests/unit/test_session_log.py`.

### New Findings (2026-05-24 — cross-role BW-aware admission gate)

- **Cross-role decode contention dominates "frontdoor regression" complaints** when autopilot is probing the stack [implemented + deployed; `handoffs/completed/cross-role-bw-aware-routing.md`]. Empirical 13-pair contention matrix on the production stack (Qwen3.6-35B Q8 frontdoor + 4 other large MoE roles): two heavy decoders that share NUMA-overlapping CPU sets crater each other (frontdoor + ingest_long_context = ratio 0.37 parallel vs sequential; frontdoor + architect_general = 0.50). gemma4-26B MTP (worker_general) is the universal good-citizen — wins parallel with every role tested (1.07-1.48× sequential). Same-role quartering is always concurrency-positive (1.23-2.86× depending on NUMA disjointness). 5-way frontdoor (full + 4 quarters all decoding) DROPS to 0.88× — running full simultaneously with all its own quarters is anti-pattern. The original "frontdoor at 10 t/s" observation was real BW contention from autopilot probing on the catastrophic pairs while frontdoor was foreground-decoding.
- **`src/scheduling/contention_gate.py` + `cpu_region_lock.active_region_holders()` ship the gate.** Gate runs BEFORE `_acquire_role` in `_real_call`; consults region-lock holders for the cross-process active-decode set; applies `pair_policy(role_a, role_b, traffic_class, floor=0.85)`. Background traffic (autopilot seeding) queues on known-bad/unknown pairs; foreground may DEGRADED_ALLOW past the floor for SLO-tight cases. Missing/stale matrix fails open for foreground runtime + blocks background campaigns. Exposed via `/dashboard/api/contention` with a dashboard panel. `ContentionDenied` → HTTP 503 + Retry-After.
- **Topology-aware quarter selection in ConcurrencyAwareBackend (Phase D).** `_compute_quarter_preference()` parses NUMA cpu_list overlap with full's at init: NUMA-disjoint quarters are tried first when the full lock is held. For frontdoor full on NUMA_NODE0 → preferred quarter order `[q2, q3, q0, q1]` (full+q3 = 1.71× sequential, best in the matrix). For vision_escalation full on NUMA_NODE1 → preferred `[q0, q1, q2, q3]`. For worker_general full on NUMA_FULL (no disjoint option) → natural order. *(2026-07-30: `NUMA_NODE0` = `0-47,96-143` and `NUMA_NODE1` = `48-95,144-191` are NPS2-era names that each span **two** of this host's four NPS4 nodes. The preference logic is core-id disjointness, not node locality, so it is unaffected — only the "NUMA-disjoint" wording was wrong.)*
- **KV migration ported into per-region-locks dispatch (Phase E).** Previously the migration logic only ran in the legacy `_select` path; under `ORCHESTRATOR_PER_REGION_LOCKS=1` (production default) it was dormant. Now `_dispatch` mirrors the flow: when a NEW session acquires full and an OLD session was the previous holder (no quarter affinity yet), `_migrate_kv(old_session, target_quarter)` fires async to a NUMA-disjoint idle quarter. Sticky-quarter session affinity ensures the old session's next request lands back on the migrated-to quarter with warm KV.
- **Standardized matrix re-bench process.** `scripts/server/contention_matrix.py {run|validate}` is the canonical tool; `scripts/validate/check_contention_matrix_fresh.py` is a CI/pre-commit fail-loud (exit 2 on missing/stale, 3 on invalid). Re-run required after any NUMA_CONFIG change, model swap, binary upgrade, or BIOS NPS reboot. YAML carries `topology_hash` + `binary.git_commit` + `host` so drift is detected automatically.
- **Autopilot stamps `request_priority=background` + `max_queue_wait_ms` on every seed_batch probe** so autopilot probing ingest/architect while frontdoor is foreground-decoding now queues at the gate instead of cratering both. 143/143 autopilot+gate unit tests pass. Trials 510-516 from 2026-05-24 morning were scrubbed (`bug_corrupted_by=33ae4e2`) since they ran without the gate.

### New Findings (2026-05-26 — dispatch latency and safe background fan-out)

- **Dashboard lock readiness is not activity.** The CPU-region table can show all roles ready while autopilot is down, paused, in health backoff, building a controller prompt, journaling, checkpointing, or scheduling artifacts. The new `autopilot_phase` heartbeat makes those states explicit in `/dashboard/api/process_status` and the dashboard panel instead of requiring tap/log inference.
- **Background seed-role fan-out now uses the contention matrix conservatively.** `AUTOPILOT_SEED_ROLE_CONCURRENCY=auto` groups seed roles into waves only when `pair_policy(..., BACKGROUND)` and `nway_policy(..., BACKGROUND)` allow the active set. Same-port roles are never grouped, and at most one legacy heavy-port role is grouped per wave because `_eval_single_config` still owns global heavy-port idle/erase behavior.
- **This does not change the routing safety model.** Unknown, stale, borderline, or blocked combinations collapse toward serial background waves. Request-level `trial_id`/`batch_id` propagation through the benchmark callers remains deferred because those caller contracts have high/critical blast radius; loop-level phase attribution and structured tap request/instance attribution are sufficient for the bulk-run idle diagnosis path.

### New Findings (2026-05-27 — matrix consistency and baseline-eligibility audit)

- **Shape-keyed contention is now the routing correctness boundary, not role-keyed pairs alone.** The contention matrix contains two true facts for the same role pair: overlapping-primary `frontdoor + ingest_long_context` is bad, while disjoint-quarter N-way sets such as `{frontdoor, ingest_long_context, worker_general}` are measured as profitable. The active `shape-keyed-contention-gating.md` handoff locks the sequence as A -> B -> C: first make placement compute cross-role region unions and prefer smallest disjoint candidates behind `ORCHESTRATOR_CROSS_ROLE_DISJOINT_PLACEMENT`; then add a central `admit_set(active_placements, candidate_placement, traffic_class)` keyed on canonical region sets / instance shapes; only then narrow legacy heavy-slot barriers and remove the old heavy-port veto. Part A is unit-tested behind a default-off flag, but not exit-ready because A-1 remains open: per-role lock files do not provide cross-role mutual exclusion, so a global region-mutex layer is recommended before flag-on. Sources: [shape-keyed-contention-gating.md](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating), [progress 2026-05-30](../progress/2026-05/2026-05-30.md).
- **Live tap needs a lock-inferred fallback in the opposite direction of the locks panel.** The locks panel already uses tap-inferred holders when `/proc` polling lags. The reverse case is off-tap-route work: seed batches, probes, evals, or internal autopilot dispatches can hold real CPU-region locks while emitting no structured `/chat` tap event. The dashboard now preserves actual `/proc` holder indexes separately from tap-inferred holders, synthesizes lock-only cards in the structured tap pane, annotates the header as `N holders · M tapped · K off-tap`, and labels off-tap holders with the current autopilot action source (for example `autopilot:seed_batch`). This keeps the operator's first viewport consistent when frontdoor chat and worker_general seeding are matrix-admitted concurrently. Source: [progress 2026-05-30](../progress/2026-05/2026-05-30.md).
- **Live affinity is part of the routing evidence, not an operational nicety.** The certified-affinity rebench showed that a previously recorded N-way block (`{frontdoor, ingest_long_context, vision_escalation}` at 0.847) was a bad-affinity artifact and remeasured as allow (1.731) once live llama-server thread masks matched `NUMA_CONFIG`. A matching `topology_hash` fingerprints the intended config, but does not prove the launched processes actually use the intended CPU sets. Parallel routing evidence is baseline-eligible only with both topology hash and live-affinity artifact. Sources: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [cross-role-nway-contention-matrix.md](../handoffs/completed/cross-role-nway-contention-matrix.md), [progress 2026-05-26](../progress/2026-05/2026-05-26.md), [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **The runtime gate still needs topology-hash enforcement.** Standalone matrix validators and bench scripts can pass a current hash into `matrix_status()`, but the runtime `ContentionGate.matrix_health()` path was audited as not doing so. Until that is fixed, docs should not imply runtime automatically fails closed on topology drift; preflight must remain explicit.
- **Documented closed-world policy and runtime unmeasured-set policy must be reconciled.** Handoffs say missing N-way entries queue/serialize after J4b, while runtime allows unmeasured all-light sets and fails open for some foreground heavy sets. That may be acceptable as an intentional exception, but it must be named; otherwise future agents will treat prose and code as contradictory sources of truth.
- **Dashboard "ready" and decode activity are distinct routing states.** The live-sync repair added physical topology-role mapping for alias roles, `decoding` vs `pending` in-flight badges, and quiet-state aging for structured tap streams. This prevents the CPU-region lock panel from being read as "autopilot is decoding now" when the loop is between tasks or a request is pre-inference. Source: [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **Live inference tap semantics are now open-request semantics.** Completed tap sections are historical evidence and should not occupy the live panel. The CPU-region lock panel remains a readiness/lock view, not a complete activity view; planner and autopilot phase indicators are the dashboard authority for non-inference work. Source: [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **Dashboard role identity must follow the active CPU owner, not only the logical request role.** Live tap cards now prefer `lock_role`/`topology_role` over the logical route role, so alias paths such as `worker_explore` dispatching through `worker_general` use the same primary label as `/dashboard/api/region_locks`. Region-lock wait cells also use matrix-derived `blocked_by_roles`, which prevents allowed overlaps such as `ingest_long_context + worker_general` from rendering as false waits while same-role lock contention still blocks. Source: [progress 2026-05-30](../progress/2026-05/2026-05-30.md).
- **Dashboard topology colors now canonicalize worker aliases before lookup.** `src.api.routes.dashboard_topology._role_color()` resolves aliases through `Role.from_string()` and no longer needs a separate `worker_explore` swatch in `_ROLE_COLORS`. That keeps status surfaces colored by the live worker role while still rendering legacy labels correctly. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), `src/api/routes/dashboard_topology.py`, `tests/unit/test_dashboard_helpers.py`.
- **Dashboard lock-holder attribution must use runtime topology metadata, not only matrix-visible idle shapes.** Under per-region locks, the flock holder is the API worker running the dispatcher, not the llama-server process. `/dashboard/api/region_locks` now resolves holders through `instance_topology_all`, includes runtime-active shapes that are outside the idle matrix view, and labels blocked cells as waiting on occupied CPU regions. This fixes cases such as `ingest_long_context.q2` streaming in the tap while the CPU-lock panel showed no active holder. Sources: [within-role-placement-state-machine.md](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine), [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **Direct single-instance caching roles must still take CPU-region locks when per-region locking is enabled.** `ConcurrencyAwareBackend` owns its own regional locks, but direct `CachingBackend` roles need an outer `cpu_region_lock_for_instance` wrapper or the tap can show a stream with no matching lock holder. The dashboard now also separates `waiting_cpu_lock` rows from active holders and can briefly overlay tap-inferred active cells when structured tap SSE arrives ahead of the region-lock poll. Source: [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **Dashboard first-viewport summaries should answer operator-state questions, not generic routing counters.** The old top cards (`decisions`, `classifier share`, `verifier verdicts`, `lock events`) were useful diagnostics but low-signal during GEPA/autopilot runs. They were replaced by a run strip that summarizes run state, current trial, inference load, and recent outcomes from existing snapshot/process/progress/region-lock/tap streams; routing/verifier counts remain secondary diagnostics. Source: [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **J6 batch dispatch is intentionally conservative under uncertain contention.** Seed-role waves can run concurrently only when registry roles, port placement, live locks, pair policy, and N-way policy all agree. Timeout telemetry can temporarily collapse a role back to serial or skip it for a seed batch, which preserves frontier validity at the cost of slower campaign progress. Sources: [bulk-inference-campaign.md](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign), [progress 2026-05-27](../progress/2026-05/2026-05-27.md).
- **Fortytwo's published contribution maps to full-completion swarm routing, not chunk-level routing.** The buildable routing harvest is DAR-6: fan high-injection-risk prompts to heterogeneous roles, then Bradley-Terry aggregate full completions. The unpublished "chunk-ranking" founder claim is tracked separately as a spike and should not be treated as evidence for production routing until the backend-control gate clears. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [peer-verifier-speculation-spike.md](../handoffs/completed/peer-verifier-speculation-spike.md), [progress 2026-05-27](../progress/2026-05/2026-05-27.md).

### New Findings (2026-05-30 — shape-keyed contention B checkpoint)

- **A/A-1 is now code-complete behind default-off flags.** Cross-role placement now computes cross-role region unions and prefers smallest disjoint candidates; A-1 adds a role-agnostic global region mutex (`cpu_region.GLOBAL.{region}.lock`) acquired before per-role attribution locks, closing the cross-role TOCTOU that per-role lock files could not prevent. The remaining A gate is observational, not another benchmark: before enabling `ORCHESTRATOR_CROSS_ROLE_DISJOINT_PLACEMENT`, the region-lock dashboard must show a heavy+light set actually landing on disjoint shapes. Sources: [shape-keyed-contention-gating.md](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating), [progress 2026-05-30](../progress/2026-05/2026-05-30.md).
- **B's placement-aware admission core and default-off gate seam are implemented but production-inert.** `admit_set` decides from canonical region sets: physical overlap queues, disjoint candidates delegate to the measured role-set `nway_policy`, and unknown background placement fails closed. `seam_admit` preserves same-role policy, consumes the exact `held_regions_by_role` view rather than the over-reporting attribution map, and is gated by both `ORCHESTRATOR_SHAPE_AWARE_CONTENTION` and `ORCHESTRATOR_CROSS_ROLE_DISJOINT_PLACEMENT`. `ContentionGate.evaluate(candidate_topology_idx=...)` treats a non-None seam verdict as authoritative (`worst = seam_decision`), which fixes the stale role-keyed false negative where legacy `pair_policy(frontdoor, ingest)=QUEUE` masked the measured-good disjoint placement. Live production remains unchanged because `admit()` still passes no candidate topology index and both flags default off. Sources: [shape-keyed-contention-gating-B-RESUME history](../handoffs/archived/shape-keyed-contention-gating-B-RESUME-history-through-2026-06-20.md), [progress 2026-05-30](../progress/2026-05/2026-05-30.md).
- **C has a tested selector, not behavior changes.** `select_backfill_candidate` can choose the first disjoint candidate admitted by `admit_set`, but the heavy-port veto, all-heavy idle barrier, and pressure-skip paths remain intact. That keeps J6 uncontaminated while preserving a ready helper for the later work-conserving backfill change. Sources: [shape-keyed-contention-gating-B-RESUME history](../handoffs/archived/shape-keyed-contention-gating-B-RESUME-history-through-2026-06-20.md), [progress 2026-05-30](../progress/2026-05/2026-05-30.md).

### Pre-existing findings

- **The 9-heuristic problem is solved.** All brittle keyword heuristics now delegate to the unified `src/classifiers/` module with YAML-driven configuration. New classification categories require YAML edits, not code changes. 61 unit tests cover the classifiers. The original functions in chat_utils.py and chat_review.py remain as thin delegating wrappers for zero import breakage. [routing-intelligence.md handoff, Phase 1]

- **MemRL-backed classification provides Q-value weighted voting for routing decisions.** The `ClassificationRetriever` (315 lines) in `src/classifiers/classification_retriever.py` uses episodic memory with Q-value weighted voting and keyword fallback. It provides `classify_prompt()`, `classify_for_routing()`, and `should_use_direct_mode()` methods. Exemplar seeding from YAML happens automatically on first startup. This represents a fundamentally more sophisticated approach than any surveyed framework -- LangGraph has only manual lambda routing, Paperclip routes via org-chart hierarchy, AgentRxiv has no routing at all. [routing-intelligence.md handoff, Phase 2; langgraph-ecosystem-comparison.md]

- **Factual-risk scoring is implemented and logging but not yet enforcing.** The regex-only scorer in `src/classifiers/factual_risk.py` (280 lines, 43 tests) has confirmed p95 overhead <5ms in shadow mode. Per-role adjustment scales the risk score by model capability tier. The 2000-example calibration dataset (RI-1) is built. Enforcement requires wiring into cheap-first bypass, plan review gate, escalation policy, failure graph veto, and review objective. [routing-intelligence.md handoff, Phase 3-4]

- **Shadow telemetry is now persistent (NIB2-35, 2026-04-21).** The `difficulty_score`/`difficulty_band` and `factual_risk_score`/`factual_risk_band` signals computed by `_route_request()` were previously lost to ephemeral server logs — a prior attempt to re-validate difficulty thresholds (NIB2-32) found zero joinable records. The fix propagates all four fields through `ChatResponse` → `RoleResult` → `seeding_diagnostics.jsonl` via a `_attach_routing_telemetry()` finalizer and an extended `build_diagnostic()` at all seeding call sites. Offline analyzers (`difficulty_signal_validation.py`, `searxng_health_report.py`, `build_factual_risk_calibration_v2.py`) can now join shadow predictions against pass/fail ground truth without a separate progress-log join. [non-inference-backlog.md NIB2-35; reasoning-compression.md Action 3]

- **V2 factual-risk calibration dataset expands to 6 domains (NIB2-34, 2026-04-21).** `orchestration/factual_risk_calibration_v2.jsonl` merges the v1 2,000-example regex-derived set with AA-Omniscience's 600 public questions across Finance, Health, Humanities, Law, Science & Engineering, and Software Engineering domains. 4-class labels (CORRECT / INCORRECT / PARTIAL / NOT_ATTEMPTED) support abstention-aware calibration per AA-Omniscience's scoring philosophy. 70/15/15 stratified split by (label, domain) buckets. 2,600 total examples — sufficient for n=500/arm A/B runs (vs. RI-7's underpowered n=70/arm). [non-inference-backlog.md NIB2-34]

- **Nine production routing subsystems must coordinate without conflicting.** The integration map documents how each subsystem interacts: the difficulty signal gates cheap-first, the MLP classifier handles role selection, the GAT router uses graph-based features, the BindingRouter handles forced assignments, the FailureGraph vetoes known-bad routes, conformal prediction gates output uncertainty, think-harder regulates escalation compute, cost-aware Q-scoring adjusts for NUMA load, the plan review gate validates generated plans, and the SkillAugmentedRouter adjusts for tool availability. No unified priority scheme exists for the full stack when all are enabled simultaneously. [routing-intelligence.md handoff, Integration Map]

- **The difficulty signal classifier is the first routing gate.** Located in `difficulty_signal.py`, it produces a difficulty score and band that determine whether a request can be handled by a cheap model (worker) or needs escalation. When difficulty > 0.7, the system routes to higher-capability models. This feeds directly into the cheap-first policy in `_try_cheap_first()`, which is the primary cost-saving mechanism. [Cross-reference from langgraph-ecosystem comparison]

- **MLP distillation from episodic memory reached 92% routing accuracy (historical, pre-reset — current retrain 81.0%, STAGED; see the correction at the end of this bullet).** The existing `RoutingClassifier` (2-layer numpy MLP, ~140K params) was retrained on 157,520 re-embedded episodic memories with normalized action labels (4 classes: frontdoor 45.9%, architect_general 26.5%, architect_coding 23.3%, worker_explore 4.2%). Per-class confidence thresholds calibrated to 90% precision enable selective fast-path routing (<1ms) with fallback to KNN retrieval (10-50ms) on low confidence. The MLP is a read-only consumer of episodic memory — no impact on autopilot or Q-scorer data flows. Key design insight (as designed; NOT the live state): episodic memory would shift from runtime query target to write-only experience replay buffer for periodic MLP retraining. Feature flag `ORCHESTRATOR_ROUTING_CLASSIFIER` (default OFF). *Correction (verified against `epyc-orchestrator` main 2026-09-26):* the classifier is OFF (`src/features.py:123`), the current retrain is 81.0% val acc (94.4% precision at >=0.8 confidence over 61.6% coverage) and STAGED (`learned-routing-controller.md`), and episodic memory is **queried on every routed `/chat` request**, not write-only — `HybridRouter.route()`/`route_with_mode()` (`retrieve_for_routing`, `hybrid_router.py:388`/`:581`, called from `chat_routing.py:182` and `chat_pipeline/routing_decision.py:314`), `ClassificationRetriever` role priors (`keyword_matcher.py:373`), and the post-answer `_should_review` Q-gate (`chat_review.py:57-96`). The "<1ms" MLP and "10-50ms" KNN figures are unmeasured claims; end-to-end routing-decision latency has never been timed (`routing-intelligence.md` handoff RI-16). The `## Routing Intelligence` prompt section (`src/prompt_builders/builder.py:287`) is added only on turn 0 of the streaming paths (`chat.py:1453` legacy `/chat/stream`, `chat_pipeline/stream_adapter.py:196` unified) and never on the graph path (`graph/helpers.py:856` passes no `routing_context`). Phase 2 plans a hidden-state probe on the frontdoor model's attention layers (SSM hybrid requires probing attention layers only, mean-pooling across token positions). [learned-routing-controller.md handoff, Phase 1]

- **Species budget rebalancing dynamically adjusts optimization effort across routing dimensions.** The MetaOptimizer in the autopilot tracks stagnation per species and reallocates trial budgets. With GEPA integration, 30% of PromptForge trials now use evolutionary Pareto-optimal search for prompt mutations, including routing prompt templates. [autopilot-continuous-optimization.md handoff]

- **Foundational routing research (intake-012 through intake-095) is already integrated.** 12 papers on mixture-of-experts routing, speculative decoding, and learned routing informed the original MemRL design. No new adoption needed from these entries. [intake entries]

- **Late-interaction retrieval could improve classification quality.** Reason-ModernColBERT (intake-174) uses a 150M-parameter ColBERT model with MaxSim late-interaction scoring that outperforms 7B+ dense retrievers on reasoning benchmarks. The CachedContrastive training loss is efficient. This architecture could replace the current dense embedding model in the classification retriever with better semantic matching on reasoning-intensive routing decisions. [intake-174](https://huggingface.co/lightonai/Reason-ModernColBERT)

- **OPSDC's difficulty adaptation is a zero-cost routing signal.** The reasoning compression research (intake-110#03) shows that comparing output length with vs without a conciseness prompt produces a difficulty ratio: large ratio = easy problem (route to fast model), small ratio = hard problem (escalate). This KL divergence between concise-prompted and base model is available without any additional training. [reasoning-compression.md handoff]

- **Reasoning models catastrophically fail at long-context episodic memory — a strong routing signal.** The Tulving Episodic Memory Benchmark (arXiv 2501.13121, 21 models, 100K tokens) reveals that reasoning models (o1, DeepSeek-R1, o1-mini) excel at short-context (10K) episodic tasks but collapse at 100K. DeepSeek-R1: 0.988→0.572 recall (-42%), 0.964→0.147 chronological (-85%). o1: 0.978→0.384 (-61%), 0.948→0.052 (-95%). Only Gemini-2.5 survives (-1% recall, -16% chronological). Chronological awareness varies 10x across models (0.033 to 0.817) — a stronger routing differentiator than recall. **Actionable**: `is_reasoning_model` binary flag is more informative for DAR-4 bilinear scorer model features than `is_moe`. For long-document temporal reasoning tasks, routing to reasoning-focused models is actively harmful. **Provenance (pinned 2026-09-07)**: the model count and the per-model deltas come from the repo leaderboard and the notebook `epbench/experiments/additional_o1_o3_gemini_deepseek_ranking.ipynb` in `github.com/ahstat/episodic-memory-benchmark`, pinned at SHA `892b22af097d4389d4f1b9cd47b5c51fdacd9bef` — not from the paper; the leaderboard has 21 rows (a previously compiled "24 models" was wrong). [intake-408#01, intake-408#record, decision-aware-routing.md]

- **Graduated trust model from Claude Code analysis is applicable to routing classifier confidence thresholds.** Claude Code's permission classifier auto-approve rate grows from ~20% at <50 sessions to 40% at 750+ sessions, implementing graduated trust as user behavior is observed. This pattern maps directly to our MLP routing classifier: confidence thresholds could relax over time as the classifier accumulates validated routing decisions, reducing fallback-to-KNN overhead without sacrificing safety on new deployment. [intake-426]

- **Input-only classification validates factual_risk.py anti-gaming design.** Claude Code's ML-based permission classifier (running Sonnet 4.6 in background) deliberately excludes model reasoning from classification input — seeing only the request and tool call, never the model's chain-of-thought. This anti-gaming pattern independently validates our factual_risk.py design decision to classify based on input features (date questions, entity questions, claim density) rather than model-generated reasoning, which could be manipulated by the model to avoid risk-flagging. [intake-426]

- **Branching density is a generation-time quality signal for routing.** Reasoning pattern structure determines output quality: DeepSeek-R1 produces 33.3% propose (branching) steps vs 22.5% for gpt-oss-120b, and Llama3.1-8B shows a 21pp generalization gap (29.5% vs 50.5%) from identical problems and budgets but different reasoning trace structure. High branching density at inference time -- excessive "Perhaps", "Another approach", "Alternatively" transitions -- signals the model is diverging rather than converging. Proposed `detect_branching_density()` in `quality_detector.py` could trigger truncation, escalation, or negative Q-scorer reward. Complements factual_risk (input-side) and difficulty_signal (prompt-level) with an output-side, generation-level signal. Deferred until prompt-level features are validated in shadow mode. [routing-intelligence.md handoff, Branching Density section 2026-04-15; intake-378]

### New Findings (2026-04-26 — Trinity deep-dive)

- **Routing decisions can carry an orthogonal *role* axis (Thinker / Worker / Verifier), not just a model axis.** Trinity (intake-474, ICLR 2026, Sakana AI) factors per-call dispatch as a decoupled `(LLM, role)` decision and trains both jointly. Their ablation removes the largest empirical lever in the paper after feature-position: *removing the tri-role decomposition costs −5 to −8 points across LiveCodeBench / Math500 / MMLU / RLPR; removing Thinker alone costs −6.0 on Math500 and −4.57 on RLPR.* This is independent of optimizer choice — it lands the same whether the routing head is trained by SFT, contrastive Q-update, or sep-CMA-ES. Our orchestrator currently collapses every dispatch to model-selection only; review/escalation is a pipeline-level concern outside the routing policy. New handoff [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) (TR-1..TR-5) isolates the architectural change. [intake-474, deep-dive [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md)]

- **Evolutionary strategies (sep-CMA-ES) are a credible alternative to SFT/RL for training routing heads when the loss surface is block-ε-separable.** Trinity trains a 10K-parameter linear head on top of Qwen3-0.6B (with SVD-scale FT) using sep-CMA-ES against terminal binary task reward — no labels, no gradients. Population λ≈32, replication m=16, total budget 1.5k–40k evaluations. Result: 86.2% on LiveCodeBench (claimed coordinator-system record), 21.9% mean relative-error reduction over 2nd-best multi-agent baseline. Crucially, REINFORCE collapses to 0.253 LCB at the same budget where sep-CMA-ES achieves 0.615 — pure policy gradients are drowned in off-block noise on this geometry. Mechanism is formalised via Hessian-based block-ε-separability (paper Definition 1, Proposition 2). For us, this is a candidate **cold-start trainer** for routing surfaces where episodic distillation labels do not yet exist (new role surfaces, new models added to the pool). LRC Phase 4 P4.4 spikes a feasibility test (≈10h overnight at 32-way concurrency for our 200K-param head). [intake-474, learned-routing-controller P4.4]

- **The block-ε-separability of the routing loss surface is testable on our own data — and the answer determines whether Trinity's optimizer-choice argument transfers.** Trinity's empirical evidence is a "block-diagonal-10" head retaining competitive performance. The same diagnostic on our 175K-label episodic dataset (LRC Phase 4 P4.2) — train identical heads with full-rank vs rank-10 vs diagonal weight regularization — directly answers whether our problem has the same geometry. If mid-rank ≈ full-rank, sep-CMA-ES is methodologically appropriate; if not, Trinity's optimizer argument is decorative. Either result is informative. Cross-referenced from `decision-aware-routing.md` DAR-1.5 (analytical audit on whether SPO+/bilinear gradients share REINFORCE's off-block-noise weakness). [intake-474, learned-routing-controller P4.2, decision-aware-routing DAR-1.5]

- **Penultimate-vs-final-token feature-position carries >10 LCB points in autoregressive coordinators — but the analogy to BGE encoders is not direct.** Trinity's coordinator reads the penultimate-token hidden state from Qwen3-0.6B; the ablation costs >10 points on LiveCodeBench when reading the final token instead. This is decoder-specific (final tokens carry generation-control signal). Our routing classifier uses BGE-large pooled embeddings (1024-dim, encoder-only), where the analogous knob is CLS vs mean-pool vs last-layer hidden states. LRC P4.1 audits which we currently use and runs the comparative ablation. Lesson generalises: feature-extraction position matters even for encoder models. [intake-474, learned-routing-controller P4.1]

- **Singular-value fine-tuning (SVD-FT) is a parameter-efficient adaptation cheaper than LoRA, with measured +3-4 point gains.** Trinity learns only singular-value scales while keeping orthogonal matrices fixed (~9K extra params on the backbone, on top of the 10K head). Their ablation: removing SVD-FT costs −3 to −4 points across all four benchmarks. Applicable to whatever backbone we use as a routing-head feature extractor. We currently treat BGE as fully frozen — a free-money trial. [intake-474, learned-routing-controller P4.3]

- **Pool-homogeneity caveat is layer-specific.** Trinity's 21.9% mean error reduction comes from a heterogeneous 7-LLM pool with massive quality variance (GPT-5 vs Gemma-3-27B). Our open-source-only **inner inference pool** is narrower — projected gain magnitudes should be discounted 2–5×. But our **outer Claude-driven coordination layer** (autopilot, Claude Code) IS heterogeneous: Claude vs cheap-frontdoor vs specialist-coder is a wider quality gradient than the inner pool, closer to Trinity's regime. The deep-dive's revised reading is that *the outer layer is the closer Trinity match*, which led to a separate scoping handoff [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md) (Phase OC-0 only, gated until tri-role + DAR + LRC Phase 4 land). [intake-474, deep-dive section 2.3]

### New Findings (2026-04-28 — BaRP + LLM Bandit + design-space landscape)

- **Decision-Aware Routing (DAR) phase plan extension.** Per [`decision-aware-routing.md`](../handoffs/active/routing-program.md), DAR-1 (offline regret analysis on 7,211 routing decisions, 96% uniform Q-values) and DAR-2 (contrastive Q-update, ~65 LoC, flag `CONTRASTIVE_Q_UPDATES` ON by default) landed 2026-04-15. New phases scoped: DAR-3 SPO+ with epsilon-greedy exploration (~100 LoC, pending), DAR-4 bilinear `Q(prompt, model) = sigmoid(v_model^T W v_prompt + b)` (~200 LoC, pending), **NEW DAR-4b** inference-time 2-D performance/cost preference vector + cost scaling τ (~50–100 LoC, no retraining required), **NEW DAR-5** IRT-augmented prompt features + learned model identity vectors replacing hard-coded model specs (~150 LoC, conditional on DAR-4). Sources: intake-495 (BaRP, arxiv:2510.07429) for DAR-3 motivation + DAR-4b; intake-496 (LLM Bandit, arxiv:2502.02743) for DAR-5.

- **Tri-role coordinator architecture (Trinity-derived).** Per [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture), add per-call role axis (Thinker/Worker/Verifier) orthogonal to model selection. Trinity ablation: removing tri-role costs −5 to −8 points; second-largest empirical lever after feature-position. Optimizer-independent — can ship under SFT, contrastive Q-update, or sep-CMA-ES alike. [intake-474]

- **Learned-routing controller Phase 4 audits + Phase 5 (intake-496-derived).** Per [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller). P4.1 feature-position audit (BGE CLS vs mean vs last-layer; Trinity penalty >10 pts reminder); **NEW P4.1.3** IRT-feature variant bundled into P4.1 (+1 session); P4.2 block-ε-separability diagnostic; P4.3 SVD-FT trial (+3–4 pts expected); P4.4 sep-CMA-ES cold-start spike (10h overnight at 32-way concurrency, gated on P4.2 favourable); **NEW Phase 5** IRT-stratified cold-start onboarding (P5.1 IRT scorer + P5.2 cold-start A/B vs on-disk full sweep + P5.3 production rollout). **Most actionable single experiment from intake-495/496**: P5.2 — every model swap currently triggers a multi-hour benchmark sweep; if the IRT-stratified 50-prompt onboarding agrees within ≤5% on each baseline feature with ≥5× wall-clock advantage, future swaps compress to ~30 minutes. [intake-496, learned-routing-controller P4.1.3 / P5]

- **Four published reference points — design-space landscape (2026-04-28).** The learned-coordinator literature now exhibits four distinct, well-documented points; tracking them explicitly so design discussions can place new proposals on the map:
  - **BaRP** (intake-495, arxiv:2510.07429): bandit-feedback training + 2-D performance/cost preference vector at inference time.
  - **LLM Bandit** (intake-496, arxiv:2502.02743): IRT scorer for prompts + learned model identity vectors + IRT-stratified cold-start onboarding.
  - **Trinity** (intake-474, arxiv:2512.04695, ICLR 2026 Sakana AI): sep-CMA-ES on 0.6B backbone + 10K head + tri-role action space.
  - **Conductor** (intake-493, arxiv:2512.04388, ICLR 2026 Sakana AI): 7B GRPO + `(worker_id, NL_subtask, access_list)` action space; 2× H100 80GB; topology emerges from access-list, "role" is NOT a Conductor primitive.

  EPYC adopts patterns from BaRP + LLM Bandit (DAR-3/4b/5, LRC P4.1.3/P5); tracks Trinity selectively (tri-role architectural change is a real candidate; sep-CMA-ES is the realistic CPU-feasible escalation gated on LRC P4.2); treats Conductor as **competitive intelligence ONLY** (NOT a target — GPU-class architecture out of CPU stack). Closure-inflation discipline: do not generalize "Conductor 7B GPU is out of scope" to "no learned coordinator could ever work" — Trinity's sep-CMA-ES on a 10K-param head is the CPU-feasible counterexample that falsifies the generalization. [intake-474, intake-493, intake-495, intake-496]

- **Outer-coordinator OC-0 scoping (speculative, gated).** Per [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md). OC-0.1–0.5 scoping (Claude-driven autopilot loop decision inventory + fitness signal + cost-benefit + escalate-or-close). **NEW OC-0.6** populate Trinity + Conductor design-space-reference comparison table inside the OC-0 deliverable (action space, optimizer + cost, replication risk, code/weights status, what to learn from / what NOT to copy) — explicit framing as competitive intelligence per user direction. [outer-coordinator-learned-head.md OC-0.6]

## Updates — 2026-04-28

### Source pointers added

- [`decision-aware-routing.md`](../handoffs/active/routing-program.md) — DAR-1/2 done (2026-04-15), DAR-3 SPO+ pending, DAR-4 bilinear scorer pending, DAR-4b 2-D preference vector NEW (BaRP-derived), DAR-5 IRT prompt features + learned model identity NEW (LLM-Bandit-derived).
- [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller) — Phase 1 MLP landed (historical 92% pre-reset; current retrain 81.0% val acc, STAGED behind `routing_classifier`, default off); P4.1–P4.4 Trinity audits scoped; P4.1.3 IRT-feature variant added (+1 session inside P4.1); Phase 5 IRT-stratified cold-start onboarding NEW (P5.1 scorer / P5.2 A/B vs on-disk full sweep / P5.3 production rollout).
- [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) — Trinity-derived role axis (Thinker/Worker/Verifier), TR-1..TR-5 phase plan; optimizer-independent.
- [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md) — OC-0 scoping handoff with NEW OC-0.6 design-space comparison table (Trinity + Conductor as competitive intelligence reference).
- [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md) — Trinity methodology cross-check, portable-vs-not split, replication budget estimate.
- intake-474 (Trinity, ICLR 2026 Sakana AI) — sep-CMA-ES + 10K head + tri-role.
- intake-491 (Mamba Drafters) — referenced for cross-architecture context.
- intake-493 (Conductor, ICLR 2026 Sakana AI) — 7B GRPO; competitive intelligence only.
- intake-495 (BaRP, arxiv:2510.07429) — bandit-feedback training + 2-D ω preference vector.
- intake-496 (LLM Bandit, arxiv:2502.02743) — IRT prompt scorer + learned model identity + cold-start.

### Cross-references

For the cost-side adoption rationale for DAR-4b ω preference vector and DAR-5 IRT prompt features see [Cost-Aware Routing](cost-aware-routing.md). For the optimizer-design-space methodology — ES vs REINFORCE on block-ε-separable surfaces, REINFORCE collapse pathology, GRPO at 7B — see [Reinforcement Learning](reinforcement-learning.md).

### Implementation status — Tri-role coordinator (2026-05-07)

The Trinity-derived tri-role architecture has cleared the first three implementation gates:

- **TR-1 taxonomy gate (resolved with user)**: roles are *per-call*, not model-permanent (every model in the stack participates in every role by context); pool collapses to "cheapest TRUSTED model for the role" per role; Verifier runs *parallel* to the existing review pipeline initially (autopilot telemetry decides eventual collapse); action-space encoding is *decoupled `(L + 3)`* (separate softmaxes for model and role) — minimal extension on the existing `RoutingClassifier` (+195 params on a 200K baseline). `ROLE_AWARE_ROUTING` feature flag added (env var `ORCHESTRATOR_ROLE_AWARE_ROUTING`), default OFF.
- **TR-2 data layer**: `assigned_role` field plumbed end-to-end — `RoleResult` (seeding) + `RoutingResult` (chat pipeline) dataclasses, `episodic.db` schema migration (idempotent `ALTER TABLE memories ADD COLUMN assigned_role TEXT`), all four `MemoryEntry` reader SELECT paths, heuristic backfill script for legacy NULL rows. **Naming collision avoided**: the field is `assigned_role`, NOT `role`, because `RoleResult.role` already names the *model* role; reusing the name would have silently broken consumers.
- **TR-3.1 + TR-3.2 classifier (shadow mode)**: `src/classifiers/role_classifier.py` deterministic regex-only classifier. Rule precedence (first-match wins): VERIFIER (review/verify trigger AND prior-content cue, e.g. fenced code block / "my X above" / "my answer/code") → THINKER (architect-class routing OR architect force_role OR thinking_budget>0 OR plan/decompose/design/strategy keyword) → WORKER default. Wired into `_route_request`; field is *always* populated and logged (`strategy=trinity_role_shadow`) regardless of the feature flag. Defensive `try/except` falls back to `"worker"` on classifier failure. 27 classifier unit tests + 7 routing-integration tests pass.

**Pattern worth reusing**: shadow-mode-default + flag-gated dispatch. Population of `RoutingResult.assigned_role` is *unconditional*; acting on the role is gated by `ROLE_AWARE_ROUTING`. This matches the way `factual_risk` and `difficulty_signal` already operate (off / shadow / enforce). It lets us collect ≥1-week of distribution telemetry (TR-3.3) and run the non-degeneracy diagnostic (TR-3.4) without committing to behavioural change. TR-4 (per-role prompt-template selection) and TR-5 (paired A/B at ≥N=200/arm) are the remaining gates.

[Source: `handoffs/active/routing-program.md` TR-1..5; commits epyc-orchestrator `edc31ac` (TR-2) + `f5c83d9` (TR-3.1+3.2)]

### New Findings (2026-06-13 — Routing Truth, Descriptors, And X-MAS)

- **The immediate routing defect was running-state truth, not a missing decision theory.** Fable 5 found production using test feature defaults and runtime flag mutation reaching only one of six uvicorn workers. The repair handoff landed explicit stack-managed feature env, shared `runtime_flags.json`, `/config/attest`, and a validation client that samples all workers. The immediate repair scope is complete and live-attested. Source: [routing-truth-restoration.md](../handoffs/completed/routing-truth-restoration.md).
- **Routing expansion is frozen by evidence, not indecision.** The 2026-06-12 DAR-1 replay over 12,057 decisions found 8,145 regret-identifiable learned decisions with 0.00% identifiable mean regret, while 99.1% of Q-values remained uniform. That keeps Phase 3 cascade work frozen until new action-top-k telemetry or a fresh gate changes the picture. Source: [routing-truth-restoration.md](../handoffs/completed/routing-truth-restoration.md).
- **Model-capability descriptors are the model-agnosticism interface.** The descriptor schema and compiler are keyed by model identity, not role, and now carry suite vectors, speed, GGUF-derived context, acceleration/thinking-control evidence, serving, and provenance for live deployed identities. The 2026-06-13 strict-evidence tranche moved shared-runtime aliases into `role_bindings.alias_overrides` / `evidence.alias_overrides`, so generated descriptors and stack priors compile with empty `known_gaps`; the remaining descriptor work is consumer migration and swap-CI, not basic evidence coverage. Source: [model-capability-descriptors.md](../handoffs/active/routing-program.md#track-model-capability-descriptors).
- **X-MAS has moved from scaffold to measured default-off decision table, with a diagnosed held-out failure mode.** The deterministic 5-domain x 5-function classifier, guarded production hook, validator, true function-axis sweep, and compiled `orchestration/xmas_winner_table.yaml` are now present. The table is enforce-eligible by schema/evidence, but the 2026-06-18 held-out A/B returned `decision: hold` after quality and latency regressions. Replay diagnostics now show the dominant failure was hard route replacement: X-MAS overrode 23/25 prompts, mostly `coder_escalation->worker_general`, with 7 baseline-only quality wins, 0 X-MAS-only wins, 20 prompts at >=3x latency regression, and 2 X-MAS timeouts. Live behavior stays default-off; the next task is an incumbent-aware/constrained policy design before any new A/B. Source: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing).
- **Delete/freeze discipline is now part of routing architecture.** Dead confidence-routing and three-way routing paths were removed; `dispatch_swarm_fanout` remains under an ownership watch through 2026-07-12. Future shadow layers need durable telemetry and ratification paths or they should not run. Source: [routing-truth-restoration.md](../handoffs/completed/routing-truth-restoration.md).

### New Findings (2026-06-20 - Factual-risk tier calibration)

- **Factual-risk tier recalibration is complete, while enforcement remains separately gated.** Frontdoor G11, worker G11, and architect G10 AA-Omniscience runs are packaged and deterministic-F1-scored; the combined report reached `ready_for_tier_update`. Deterministic AA-Omniscience 4-class scoring was accepted for role-tier recalibration only, and `epyc-orchestrator` `d0e082a7` updated measured tier multipliers to `0.727978`, `0.824178`, and `1.0`. Do not reopen G12 for LLM-judge scoring; factual-risk mode/canary/enforce decisions remain RI-10/telemetry gates. Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [research-evaluation-index.md](../handoffs/active/research-evaluation-index.md), `epyc-orchestrator` `d0e082a7`.

### New Findings (2026-06-20 — species selection is weighted-random, MLP staged, AB-MCTS / Fusion / offline-reward intake)

- **Autopilot species selection is still heuristic weighted-random — there is no bandit or per-arm posterior in the live optimizer.** Verified in code: `scripts/autopilot/meta_optimizer.py:select_species()` returns `random.choices(species, weights=weights, k=1)[0]` over a normalized `SpeciesBudget`; the only adaptivity is coarse stagnation-driven budget rebalancing (`hv_slope < 0.001` boosts `prompt_forge`/`structural_lab`), not a posterior over species reward. This is the concrete gap **AB-MCTS** (intake-720, arXiv 2503.04412, Sakana AI) addresses at the search/allocation layer: a Thompson-Sampling "go-wider (sample a new candidate) vs go-deeper (refine an existing one)" decision driven by per-node Bayesian posteriors, with a Multi-LLM follow-up keeping a per-model posterior so the search *learns which model to call*. AB-MCTS is **no-train** (online posteriors), which makes it complementary — not competing — with the offline-learned tri-role + outer-coordinator heads: it could replace the weighted-random species draw or sit above swarm-fanout's panel as an adaptive allocator. Confidence split: the meta_optimizer-is-weighted-random claim is **verified** (code); AB-MCTS itself is **external** (Sakana, vendor-biased, no CPU-local validation). Sources: `epyc-orchestrator/scripts/autopilot/meta_optimizer.py:139-145`, [intake-720](https://arxiv.org/abs/2503.04412), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md).
- **AB-MCTS is verifier-bound and call-expensive — the same two gates that already throttle swarm-fanout apply.** AB-MCTS requires an external feedback/verifier signal per node and reports up to 512 model calls per query in-paper (best variants peak at 128 generations on CodeContests; ARC-AGI-2 single-LLM 23% → AB-MCTS 27.5% → Multi-LLM >30%). On the CPU stack the verifier dependency lands on the same unresolved oracle question as the Phase-6 verifier and DAR-6 swarm-fanout (no live reference answer at routing time; quality oracle is offline-only), and the per-query call budget makes it an autopilot/offline-search technique, not a live-routing primitive. Treat as a candidate allocator for the *autopilot search loop* gated on a real fitness oracle, never as a per-request router. Sources: [intake-720](https://arxiv.org/abs/2503.04412), [decision-aware-routing.md](../handoffs/active/routing-program.md) § DAR-6, [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) Phase 6.
- **A tiny CPU-runnable reference-grounded reward regressor is the candidate offline quality oracle that AB-MCTS, the Phase-6 verifier, and X-MAS A/Bs all need.** The 2026-06-20 AVB deep-dive (intake-706/716/717/719) consolidates a 22M-param MiniLM/DistilBERT MSE regressor that scores `"{reference} [SEP] {response}"` (pointwise, **not** Bradley-Terry), CPU-trainable and CPU-servable. It fills a genuinely-empty slot: the live reward quality term is **binary** (`q_reward.py`: success 1.0 / partial 0.3 / failure -0.5) and the only graded path, ClaudeAsJudge, is **disabled** (`claude_as_judge.enabled: false`). It is a candidate for NEXT-A's "policy-debiased quality oracle independent of the Q-update loop" because it is trained on seeding/eval `(reference, response)` pairs, not the TD loop. **OFFLINE-only**: there is no reference answer at live-routing time (`chat_pipeline` has no `expected_answer` plumbing), so the use is offline label generation + eval scoring, never a live router or live quality gate. All reported magnitudes (Spearman ~0.718/0.757, answer-equiv AUC ~0.93) are observations, not decision-gating; intake-717 dataset provenance and intake-719's ~3% synonym-swap catch rate need a paraphrase stress test before adoption. Must NOT be proposed under the FROZEN `decision-aware-routing.md`/`retrain-routing-models.md` expansion. Sources: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) § Research Intake Update 2026-06-20, [2026-06-20-avb-offline-reward-stack.md](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md), intake-706/716/717/719.
- **The MLP routing classifier is STAGED, not live — the flag default is now reconciled with reality.** Verified in code: `src/features.py:123` registers `routing_classifier` as `FeatureSpec(..., False, False, ...)` (default-off in both test and prod), and current production attests `routing_classifier=false` across all 6 uvicorn workers. The earlier "Phase 1 COMPLETE — 92% val acc, flag enabled" state was pre-reset; the repaired BGE+MLP fast path now exists (fresh `routing_classifier_weights.npz`, 81.0% val acc / 94.4% precision at >=0.8 conf over 61.6% coverage, BGE repair cleared at 275,960 FAISS vectors / 94.6% coverage) but sits behind a **rollout decision**, and Phases 1.5+ are FROZEN per fable5-findings-02 pending a DAR-1 regret replay >=5% plus per-question eval vectors. So both the offline-learned router (MLP) and the online-allocation idea (AB-MCTS) are pre-deployment for the same evidence reason. Sources: `epyc-orchestrator/src/features.py:123`, [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) (REFRESHED 2026-06-12), [retrain-routing-models.md](../handoffs/active/routing-program.md#track-retrain-routing-models).
- **Fusion is a model-self-invoked deliberation tool that maps to the GATED P21.B method-selection axis.** OpenRouter Fusion (intake-712/714) is a model-invoked server tool implementing Mixture-of-Agents: the outer model calls the tool, a 1-8 model panel (each with web search/fetch) answers in parallel, a judge emits *structured comparative* JSON (consensus / contradictions / partial_coverage / unique_insights / blind_spots — it does NOT merge/concatenate), and the outer model writes the final answer. Recursion is bounded (one fusion call/turn, panel/judge cannot re-invoke fusion). The transferable patterns for EPYC are (1) **model-discretionary deliberation invocation** — the model decides *when* to spend the extra-decode budget, the dual of our top-down difficulty-signal gate — and (2) **structured-judge output** as a richer aggregation than swarm-fanout's Bradley-Terry scalar. These belong to the P21.B method-selection axis, gated like every other shadow layer. Confidence: external (vendor blog, SaaS frontier-panel default, no CPU-local validation; `novelty: low`, `verdict: adopt_patterns`). Sources: [intake-712](https://openrouter.ai/fusion), [intake-714](https://openrouter.ai/docs/guides/features/server-tools/fusion), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md).
- **X-MAS enforce evidence is now policy-id gated, retiring the old A/B summaries.** Beyond the constrained-policy rewrite (`24baac4`), `epyc-orchestrator` `7f20920` stamps new X-MAS A/B artifacts with `xmas_policy=incumbent_constrained_v1` and makes the aggregate Fable5 gate *require* that policy id before any held-out `promote_candidate` counts as enforce evidence. The 2026-06-18 `decision: hold` summaries are therefore explicitly `unknown_legacy`, so the next required step is a fresh quiet-window constrained-policy A/B, not a replay. Live behavior stays default-off. Source: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing), `epyc-orchestrator` `7f20920`.

## Actionable for EPYC

### High Priority (next compute session)
1. **RI-10 scored factuality run** (supersedes the old RI-7 500-question A/B framing) -- execute the prepared 60-request scored packet (`ri10_canary_scored_request_plan_20260705T151725Z.payloads.jsonl`) in a quiet window and score with `ri10_canary_score_responses.py` against the answer key. Telemetry depth is done; do not collect more. RI-11 expand/rollback/threshold-rework decision follows the scored result.
2. **Phase 4 enforcement wiring** -- integrate risk outputs into cheap-first bypass, plan review gate, escalation policy, failure graph veto, and review objective. The shadow data should now have weeks of accumulated scores for threshold calibration.

### Medium Priority
3. **Risk fields on RoleResult** in `seeding_types.py` -- claimed complete 2026-03-06 but verification shows fields absent. Must re-add before Phase 5 seeding integration.
4. **Structured review objective** -- replace `answer[:100]` proxy with `{"task_type": str, "risk_band": str, "key_claims": list[str], "verification_focus": str}` for the review trigger.
5. **Risk-aware reward shaping** -- high-risk prompts that produce correct answers should get a Q-value reward bonus in `q_scorer.py`. This trains the routing to prefer capable models for factual queries.
6. **Unified routing priority scheme** -- document and implement the priority ordering and blend formula for all 9 routing subsystems when running simultaneously.

### Lower Priority
8. **Evaluate Reason-ModernColBERT** (intake-174) as a replacement for the classification retriever's current embedding model. Late-interaction retrievers are optimized for reasoning tasks, and the 150M parameter size is CPU-friendly.
9. **GAT risk feature injection** -- when the GraphRouter+GAT is enabled, factual-risk band should be an input feature, not a post-hoc filter.
10. **Skill-augmented risk attenuation** -- when web_search skill is available, factual-risk score should be attenuated (the model can verify claims externally).
11. **OPSDC difficulty signal** -- integrate conciseness-ratio difficulty estimation as an auxiliary input to the difficulty_signal.py classifier.

### Blocked
12. **Phase 6 controlled rollout** -- progressive enforcement from frontdoor canary (25%) through global. Blocked on Phase 4 + RI-7 results.

## 2026-06-15 Update — Generated Stack Priors And Frozen Expansion

- **Routing priors now come from generated stack truth, not hand-maintained role tables.** Shared-runtime alias mismatches are recorded as provenance in the descriptor/stack-prior pipeline, and the q_scorer path reads stack priors through shared helpers so live routing, launch metadata, and scoring all see the same role contract. Sources: [model-capability-descriptors.md](../handoffs/active/routing-program.md#track-model-capability-descriptors), [model-stack-update-pipeline-audit.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-update-pipeline-audit), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **Routing classifier label maps now share the GraphRouter action-space policy.** Saved and loaded classifier `.npz` label maps normalize legacy role aliases and seeded `frontdoor:*` actions through the same action-space helper used for GraphRouter training artifacts, so old replay labels do not reintroduce route-local action policy. Unknown synthetic/test labels remain unchanged. Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **Live chat request timeouts now read current config instead of an import-time snapshot.** The compatibility `ROLE_TIMEOUTS` export remains for old importers, but `resolve_timeout()` and `RoutingResult.timeout_for_role()` now call a current-config helper so registry/env timeout changes observed after config reset are not masked by a stale module-level dict. Sources: [progress 2026-06-20](../progress/2026-06/2026-06-20.md), [model-stack-single-source-update-pipeline.md](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline).
- **Learned-routing expansion is still frozen behind replay gates.** The current decision-aware routing posture treats DAR-1 regret replay (>=5%) plus per-question vectors as the threshold before Phase 3+ expansion resumes; until then, the safer CPU-feasible work is cost-ordered candidate selection and decision-aware loss shaping, not broader live router rollout. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [fable5-findings-02-impl-plan.md](../handoffs/completed/fable5-findings-02-impl-plan.md).
- **Lab-level cost metrics are now `task_rate` and `goodput`, but only as shadow telemetry.** The Fable 5 objective work frames wall-time and solved-task throughput as the right cost surface, yet live Pareto dominance stays on the existing vector until replay and evidence-plane gates clear. Sources: [objective-task-rate-goodput.md](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput), [fable5-findings-05-objective-design.md](../handoffs/completed/fable5-findings-05-objective-design.md).

## Open Questions

- What is the optimal interaction between conformal prediction (output uncertainty) and factual-risk scoring (input characteristics)? Currently documented as "complementary, do not double-gate," but the optimal combination formula is unknown.
- Should the FailureGraph veto threshold be modulated by factual-risk band? Currently hardcoded at `risk > 0.5`. The handoff proposes lower thresholds for high factual-risk prompts (more conservative routing).
- When all 9 routing subsystems are enabled, what is the priority ordering and blend formula? Currently documented individually but no unified priority scheme exists for the full stack.
- Can the factual-risk scorer benefit from embedding-based features beyond regex? Current p95 <5ms with regex-only. Adding embedding features would increase accuracy but also latency.
- How does routing interact with the Omega problem (REPL tools hurting accuracy on 7/10 suites)? Should routing decisions include a "mode recommendation" (direct vs REPL) alongside role selection?
- Is the classification retriever's embedding model (sentence-transformers) the bottleneck for routing quality, and would a ColBERT-style late-interaction model (intake-174) materially improve routing decisions?
- Should AB-MCTS-style Thompson-Sampling allocation (intake-720) replace the autopilot's weighted-random `select_species()` draw, and/or sit above swarm-fanout as an adaptive per-model panel allocator? Both depend on a real fitness/verifier oracle the CPU stack does not yet have live, and both must respect the fable5 routing-expansion freeze.
- Can the AVB tiny reference-grounded reward regressor (intake-706/716/717/719) serve as the policy-debiased offline quality oracle that NEXT-A, AB-MCTS feedback, and the X-MAS A/Bs all require — and does it survive a paraphrase/synonym stress test given intake-719's ~3% synonym-swap catch rate? It is OFFLINE-only (no live reference answer in `chat_pipeline`); is offline label generation enough to unblock the frozen verifier/allocation work?
- Is there a CPU-feasible analogue of Fusion's model-self-invoked deliberation (model decides *when* to spend extra-decode budget) that complements the top-down difficulty-signal gate, and is structured-judge JSON (consensus/contradictions/blind-spots) worth the extra decode over swarm-fanout's Bradley-Terry scalar?

## Related Categories

- [Agent Architecture](agent-architecture.md) -- routing intelligence is a core subsystem of the multi-agent orchestrator
- [Memory Augmented](memory-augmented.md) -- MemRL episodic memory provides the Q-value signals that train routing decisions
- [Autonomous Research](autonomous-research.md) -- the autopilot's Seeder species generates 3-way eval data that trains routing classifiers
- [Cost-Aware Routing](cost-aware-routing.md) -- cost dimension of routing decisions, budget enforcement

## Source References

- [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence) -- primary handoff tracking Phases 0-6 of the unified classifier and factual-risk scorer
- [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md) -- species budget rebalancing, GEPA integration for routing prompt evolution
- [LangGraph ecosystem comparison](../research/deep-dives/langgraph-ecosystem-comparison.md) -- documents EPYC routing as "fundamentally more sophisticated" than LangGraph's manual lambda routing
- [Paperclip & AgentRxiv deep dive](../research/deep-dives/agent-architectures-paperclip-agentrxiv.md) -- comparison of routing approaches (task-centric vs learned vs peer-to-peer)
- [reasoning-compression.md](../handoffs/active/context-and-token-economy.md#track-reasoning-compression) -- OPSDC difficulty adaptation as zero-cost routing signal
- [intake-012 through intake-095] Foundational routing papers -- mixture-of-experts, speculative decoding, learned routing (all `already_integrated`)
- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) -- MLP distillation from episodic memory (historical 92% val accuracy; current retrain 81.0%, STAGED), per-class thresholds, phased roadmap (BGE MLP → logit probe → hidden-state probe → BGE elimination)
- [intake-174](https://huggingface.co/lightonai/Reason-ModernColBERT) Reason-ModernColBERT -- 150M late-interaction retriever, +7.3 NDCG@10 over dense retrieval on reasoning benchmarks (worth_investigating)
- [intake-426](https://arxiv.org/abs/2604.14228) Dive into Claude Code -- graduated trust model (20%→40% auto-approve over sessions), input-only ML permission classifier (anti-gaming pattern), 13 design principles from 5 human values
- [intake-474](https://arxiv.org/abs/2512.04695) TRINITY: An Evolved LLM Coordinator (ICLR 2026, Sakana AI) -- lightweight learned coordinator (Qwen3-0.6B + 10K head, sep-CMA-ES trained, tri-role action space); the most direct prior art for our routing-and-coordination thesis. **Standing comparative context** for all routing/orchestration work. Deep-dive: [`research/deep-dives/trinity-evolved-llm-coordinator-methodology.md`](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md). Spawned new handoffs [`tri-role-coordinator-architecture.md`](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) and [`outer-coordinator-learned-head.md`](../handoffs/completed/outer-coordinator-learned-head.md), plus LRC Phase 4 P4.1-P4.4 + DAR-1.5.
- [tri-role-coordinator-architecture.md](../handoffs/active/routing-program.md#track-tri-role-coordinator-architecture) -- per-call role axis (Thinker/Worker/Verifier) as orthogonal dimension to model selection; Trinity-derived; HIGH priority architectural change
- [outer-coordinator-learned-head.md](../handoffs/completed/outer-coordinator-learned-head.md) -- speculative scoping handoff for Trinity-style learned head replacement of part of the Claude-driven autopilot loop
- [Trinity deep-dive](../research/deep-dives/trinity-evolved-llm-coordinator-methodology.md) -- methodology cross-check vs our stack, portable-vs-not split, replication budget estimate, 9 refined recommended actions
- [intake-720](https://arxiv.org/abs/2503.04412) AB-MCTS (Sakana AI, arXiv 2503.04412) -- Thompson-Sampling go-wider/go-deeper adaptive-branching search; Multi-LLM follow-up keeps per-model online Bayesian posteriors (learns which model to call); no-train, verifier-dependent, up to 512 calls/query; ARC-AGI-2 23%→27.5%→>30%. Candidate adaptive allocator for the autopilot search loop / swarm-fanout panel, complementary to offline-learned heads. External (vendor-biased, no CPU-local validation).
- [intake-712](https://openrouter.ai/fusion) / [intake-714](https://openrouter.ai/docs/guides/features/server-tools/fusion) OpenRouter Fusion -- model-self-invoked Mixture-of-Agents server tool (1-8 panel → structured-JSON judge → outer model); maps to the GATED P21.B method-selection axis; transferable patterns = model-discretionary deliberation invocation + structured comparative judge output. `verdict: adopt_patterns`, `novelty: low`. External SaaS reference.
- intake-706/716/717/719 (AVB offline reward stack) -- 22M-param MiniLM/DistilBERT MSE reference-grounded answer-quality regressor (`{reference} [SEP] {response}`, pointwise not Bradley-Terry); CPU-trainable/servable; candidate OFFLINE quality oracle for NEXT-A policy-debiased label, verifier feedback, and X-MAS A/B scoring. Deep-dive: [2026-06-20-avb-offline-reward-stack.md](../research/deep-dives/2026-06-20-avb-offline-reward-stack.md). Reported magnitudes are observations, not decision-gating.
- [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing) -- X-MAS is LIVE in production enforce (`d4a6c927`, 2026-07-04) under `incumbent_constrained_cheapfirst_v2` after the 2026-07-03 promote-grade A/B (`+0.10` score, `0.938` latency ratio, lift=reasoning, no regressions); earlier v1/hard-replacement A/Bs held. Remaining work is post-enable telemetry monitoring; rollback is `mode: off` + API reload.
- [retrain-routing-models.md](../handoffs/active/routing-program.md#track-retrain-routing-models) -- N9 MLP fast-path rollout harness (`routing_classifier_rollout_window.py`, plan-only-by-default, `--apply --confirm-clean-window`, auto-rollback without `--keep-enabled`); 2026-07-05 bracket `attestation_passed_rolled_back`; live flag OFF pending operator keep-enabled decision.
- [progress 2026-07-04](../progress/2026-07/2026-07-04.md) -- X-MAS enforce cutover, RI-10 deterministic canary sampler (`blake2s` task-id sample key), DAR-4b plumbing (`fbd569b5`) + offline preference sweep null (`b40207b4`, 0.00-0.06% flips), RI-10 deficit surfacing.
- [progress 2026-07-05](../progress/2026-07/2026-07-05.md) -- RI-10 decision-ready refresh + `hold_quality_unscored` decision packet (`a24a95a4`), scored request plan + response scorer (`8455af52`/`92ab4de7`), episodic routing-memory FAISS repair 5.4%→95.7% + stale-snapshot hardening (`c16935f5`), Fable aggregate gate no longer RI-10-blocked.
- `epyc-orchestrator/orchestration/reports/ri10_canary_decision_report_20260705T150054Z.{json,md}` -- first RI-10 decision packet; operational proxies favor enforce, quality unscored for both arms.
- `epyc-orchestrator/scripts/autopilot/meta_optimizer.py` -- `select_species()` weighted-random species draw (no bandit/posterior); the live gap AB-MCTS would close.
- `epyc-orchestrator/src/features.py` -- `routing_classifier` FeatureSpec default-off in test+prod; MLP fast path STAGED, not live, pending rollout decision + fable5 freeze gates.

## X-MAS heterogeneous routing + thinking-mode capture (2026-05-20)

The X-MAS thesis (intake-557, arxiv:2505.16997) — different models excel at different (domain × function) cells, so heterogeneous routing beats homogeneous deployment — was validated on the EPYC 4-model production stack in 2026-05-20 via a 25-task × 4-model cheap-kill probe at `enable_thinking=False`. **Heterogeneity confirmed** (2 distinct cell winners across 5 domains):

| Domain | Winner | Runner-up |
|---|---|---|
| math (gsm8k) | worker_general (5/5 in 6 s) | tied with frontdoor + architect at 5/5 (slower) |
| code (cruxeval_output) | worker_general (5/5 in 9 s) | ingest_long_context (5/5 in 53 s) |
| knowledge (simpleqa) | frontdoor (1/5 — all models weak; need RAG) | ingest_long_context (1/5) |
| long_context (needle 4096) | worker_general (5/5 in 4 s) | tied across all 4 models at 5/5 |
| reasoning (gpqa) | frontdoor (4/5) | ingest_long_context (2/5) |

**Per-model overall**: frontdoor 19/25 (76%), worker_general 17/25 (68%, fastest by 3×), ingest_long_context 17/25 (68%, slowest by 6×), architect_general 14/25 (56%). The architect_general signal was confirmed at N=100 in a follow-up deprecation gate (46% vs frontdoor 46% = +4pp delta — **RETAIN, not deprecate**; cheap-kill v3's 20pp gap was a small-N + task-mix artifact). Architect wins math gsm8k 20/20 at N=100 — it has a genuine specialty.

The single highest-ROI finding was **operational, not architectural**: the cheap-kill v2 baseline (max_tokens=4096 with default thinking) reported frontdoor + architect at 47% / 40% accuracy — until the stack-simplification probe surfaced that both models go into degenerate `<think>` loops at chat-completions defaults. Passing `chat_template_kwargs={"enable_thinking": false}` lifts frontdoor 47% → **80%** (+33pp, top of stack) and architect 40% → 60%. Ingest_long_context's accuracy *regresses* without thinking (87% → 73%) — its thinking budget is load-bearing. Worker_general is unaffected (gemma4 has no think mode).

**Operational rec**: pass `chat_template_kwargs={"enable_thinking": false}` on routes to frontdoor + coder_escalation + architect_general; leave ingest_long_context default-on. Landed in `epyc-orchestrator` as PR #2 (`d89ceeb`, squash-merged 2026-05-20): backend forwards the kwarg from `request.extra` and per-role registry defaults document the right values. Wiring the routing layer to populate `request.extra` from the registry per-call is the remaining follow-up — until that lands, callers must set it manually.

**Methodology lesson**: cheap-kills (N=25) over-estimate accuracy gaps by ~5× on this hardware. **N ≥ 100 is required for any deprecation gate on production roles** — the architect-deprecation example collapsed a 20pp signal to 4pp at higher N.

**Sources**: [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing) (cheap-kill v1/v2/v3 + stack-probe + deprecation gate writeups) · [intake-557](https://arxiv.org/abs/2505.16997) X-MAS · [chat_template_kwargs PR #2](https://github.com/pestopoppa/epyc-orchestrator/pull/2) · [Latent-MAS deep-dive](../research/deep-dives/2026-05-19-latent-mas-cluster.md)

## Frontdoor-specialist verifier + production wiring gap (2026-05-21)

The HRM → TRM → GRAM recursive-reasoning lineage (intakes 582-585) triggered a deep evaluation of whether a small recursive net could act as a routing verifier. The methodology produced three findings worth recording at wiki level:

**1. Joint-conditioning verifier IS materially distinct from softmax thresholds + DAR-2.** The per-class threshold gates routes on `f(p_softmax(a|x), a)` — a scalar derived from the classifier's marginal action distribution. DAR-2 contrastive sharpening operates at training time on Q-values, not at decision time. A verifier head trained on `(embedding ⊕ action) → P(correct)` can represent embedding-conditional risk patterns ("cluster Y + frontdoor fails even at high softmax") that neither baseline can express. This is the audit conclusion from P6.1.

**2. The multi-action verifier label-leakage trap.** A 4-class joint verifier on the existing data hit headline gates with extreme margins (Brier 0.0025, AUC 0.9999, ECE 0.0042) but a **counterfactual probe** (querying the verifier with the same embeddings paired with each possible action) revealed it learned `P_correct ≈ per_action_marginal(action)` — a 4-bucket lookup table — plus genuine intra-action discrimination ONLY on frontdoor (the one class with substantial within-action variance). For 3 of 4 classes the verifier rubber-stamps at the action marginal regardless of embedding. **Multi-action verifiers on policy-skewed data lock in the policy's biases**; do not deploy without counterfactual coverage of each class's failure modes.

**3. Frontdoor-specialist verifier sidesteps the trap.** Training a binary success predictor on frontdoor-only routes with NO action one-hot eliminates label leakage by construction. Result on post-repair fresh data (40,956 memories, 22% failure rate): Brier 0.0072, intra-action ROC-AUC 0.9996, ECE 0.0145 — passes all P6.2.5 gates with a ~9× Brier margin over softmax_max baseline. Generalizable methodology: **single-action verifiers per class with substantial within-action variance**, not a unified multi-action head.

**4. Production wiring gap discovered + fixed.** The P1 routing classifier had a feature flag (`ORCHESTRATOR_ROUTING_CLASSIFIER=1`) set since 2026-04-15 but **no production code** ever called `RoutingClassifier.load(...)` and passed it to `HybridRouter`. Confirmed via progress-log analysis: 0 of 158 routing decisions in the past 3 days used the classifier fast-path (101 rules + 57 learned + 0 classifier). The 92%-val-acc MLP was dead code for 5+ weeks. Landed `RoutingClassifier.load() → HybridRouter` wiring in `src/api/services/memrl.py` and also wired the new frontdoor verifier behind `ORCHESTRATOR_FRONTDOOR_VERIFIER_GATE` (code default OFF — `routing_models.py:137` loads it only when the variable is `1`; shadow-mode for safety). *Note 2026-09-26:* the variable is set to `1` live but the verifier is inert, because it runs only in the classifier path, which is off. General lesson: **handoffs that say "feature flag enabled" should reference the actual loading code path, not just the flag** — flag-only changes are cosmetic until the load+thread-through is also present.

**5. Classifier retrain on post-stack-change distribution.** April 2026-04-15 weights were trained on a distribution where `architect_general` was 100% successful; post-2026-05-09 stack consolidation collapsed that to 9.1%. The April classifier was routing ~91% of architect_general predictions into failure for 12+ days. Retraining on fresh 41K-memory data lifted val accuracy 92% → 98.7% with new per-class thresholds (frontdoor 0.611, architect_general 0.604, architect_coding 0.379). **Distribution shifts under-stated when classifier weights are stale**: the model self-perpetuates a routing distribution that matches its (outdated) training.

**Sources**: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) Phase 6 · [recursive-reasoning-routing deep-dive](../research/deep-dives/2026-05-21-recursive-reasoning-routing.md) · intake-582 (GRAM) · intake-583 (TRM) · intake-584 (HRM) · intake-585 (Augmented-HRM critique)

### New Findings (2026-05-27 — DAR-6 swarm-fanout routing primitive, default-off scaffolding)

- **Swarm-fanout is a new routing mode candidate for high-injection-risk prompts.** Per intake-615 (arxiv:2510.24801, Fortytwo Network), peer-ranked consensus across heterogeneous models reportedly shows **0.12% adversarial-degradation vs 6.20% single-model baseline** on prompt-injection — a robustness signal interesting enough to gate on independent replication. DAR-6 in `handoffs/active/routing-program.md` scopes the routing-mode side; J14 in `bulk-inference-campaign.md` scopes the A/B against an injection suite (Garak / HouYi / PromptInject — operator picks one with active maintenance + Apache/MIT license).
- **Scaffolding landed default-off, two safety layers.** `src/swarm_fanout.py:dispatch_swarm_fanout` fans an `InferenceRequest` to N≥2 (`role_name`, `role_config`, `backend`) triples via `ThreadPoolExecutor`, collects `SwarmCompletion` records (success/error, prompt_tokens, generation_tokens, elapsed), and optionally aggregates via a caller-supplied function. The `features().swarm_fanout` flag is default-off in BOTH test and prod (registered in `src/features.py:_FEATURE_REGISTRY` as `SWARM_FANOUT`); the dispatcher also has no default aggregator, so the caller must explicitly opt in to BOTH the flag and the aggregator before any production routing change can fire.
- **The aggregator design preserves the A/B's degrees of freedom.** `bradley_terry_aggregate(pairwise_scorer)` builds an aggregator from any function `(completion_a, completion_b, request) -> [0,1]` — judge-model pairwise judgments for the Fortytwo-faithful form (peer-judged BT); cheap heuristics for smoke testing. The included `length_proxy_aggregator` is labeled in its docstring as "NOT a meaningful aggregation" — it exists so end-to-end tests run without inference, and is explicitly excluded from production routing rationale. The shared BT algorithm lives at `src/bradley_terry.py` (single source of truth, also consumed by autopilot P17 and swarm-dataset-distillation Phase 3).
- **Per-role timeout semantic is now correctly per-future**, not iterator-wide. The original implementation's `as_completed(timeout=X)` was an iterator-wide timer that raised TimeoutError; the audit-fix rewrites it with `wait(timeout, return_when=FIRST_COMPLETED)` + explicit `pool.shutdown(wait=not timeout_fired)` so timed-out backends are recorded as `SwarmCompletion(success=False, error="TimeoutError: per-role timeout (X.XXXs) exceeded")` and the dispatcher returns in bounded wall-clock without waiting on orphan threads. Adversarial timeout tests cover the exact reproducer (2× 0.2s backends + 0.05s budget → returns, both marked TimeoutError, no exception, wall-clock <0.5s).
- **Pre-requisite for production conditional routing**: an injection-risk classifier (DAR-6.2). Currently no such classifier exists in `src/classifiers/`; the cheap-first DAR-6.5 A/B variant runs the swarm-fanout UNCONDITIONALLY on a fixed injection-prompt set, decoupling the gate-replication question ("does swarm-fanout reduce injection success at all?") from the routing-trigger question ("is our classifier good enough to gate it?"). Only invest in the RI classifier if the unconditional A/B clears the +3pp / ≤30%-throughput-regression gate.

Sources: [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md) § DAR-6 · [`handoffs/active/eval-tower-program.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) J14 · `epyc-orchestrator/src/swarm_fanout.py` + `tests/unit/test_swarm_fanout.py` (19/19 PASS) · `research/intake_index.yaml` intake-614/615 · `progress/2026-05/2026-05-27.md`.

## Routing Intelligence active split (2026-05-28)

The routing-intelligence handoff is now an active/completed twin. Completed RI-1 through RI-8 classifier, factual-risk, and routing scaffolding evidence lives in `handoffs/completed/routing-intelligence-completed-through-2026-05-28.md`; the active handoff now owns RI-10, RI-11, RI-12, and the gated RI-13 injection-risk fork. This avoids the prior failure mode where old Phase 4/5 "not started" prose contradicted the completed implementation state.

RI-13 is explicitly conditional. The cheap-first path is the unconditional J14 swarm-fanout A/B over an injection-prompt suite; only if that clears the +3pp / <=30% throughput-regression gate should the project invest in an injection-risk classifier for conditional routing. Sources: [`routing-intelligence.md`](../handoffs/active/routing-program.md#track-routing-intelligence), [`routing-intelligence-completed-through-2026-05-28.md`](../handoffs/completed/routing-intelligence-completed-through-2026-05-28.md), [`bulk-inference-campaign.md`](../handoffs/active/eval-tower-program.md#track-bulk-inference-campaign) J14, [`progress/2026-05/2026-05-28.md`](../progress/2026-05/2026-05-28.md).

## Worker routing canonicalization (2026-06-15)

The worker-task routing layer in `src/llm_primitives/primitives.py` now points generic exploration/summarization/understanding work at `Role.WORKER_GENERAL` rather than carrying a local `worker_explore` literal. This is a small but useful example of the broader routing rule: generic worker-family paths should read canonical role truth, while specialized coding bursts can keep their explicit `worker_coder` target until that family is normalized separately.

## Chat-completions fallback canonicalization (2026-06-15)

The degraded `/v1/chat/completions` fallback set in `src/chat_completions_roles.py` now uses `Role` constants for the narrow compatibility table. That keeps the fallback aligned with the same canonical role definitions used by routing and backend setup, while still preserving the explicit degraded path when live stack priors are missing.

## Ingress worker-alias normalization (2026-06-15)

The chat-pipeline ingress normalizer in `src/api/routes/chat_pipeline/routing_decision.py` now spells its worker-coder/code compatibility values through `Role.WORKER_GENERAL`. This is a small consistency fix, but it matters because the same normalizer feeds mock-mode, forced-role handling, and OpenAI-compatible routing entrypoints.

## Delegation report helper canonicalization (2026-06-15)

`src/api/routes/chat_delegation_reports.py` now uses `Role` constants for the coder-vs-search specialist prompt buckets. That keeps the report-compression helper's role taxonomy aligned with the rest of the orchestration stack without changing the actual delegated roles.

## Fast revise worker-role canonicalization (2026-06-15)

`src/api/routes/chat_review.py` now invokes `_fast_revise()` with the live canonical `worker_general` role rather than the retired `worker_explore` label. This keeps the fast-revision path aligned with the rest of the stack-wide worker normalization work, while the path's actual behavior remains unchanged.

## Cheap-first gate canonicalization (2026-06-15)

The speculative cheap-first gate in `src/api/routes/chat.py` now normalizes `initial_role` through `Role.from_string()` before deciding whether the request is already on a cheap worker. That keeps the cheap-first skip aligned with the canonical live worker roles and avoids rerunning a cheap path that routing has already selected.

## Cheap-first default role canonicalization (2026-06-15)

`ChatPipelineConfig.try_cheap_first_role` now defaults to `worker_general` rather than the retired `worker_explore` label. That makes the cheap-first path's default role selection line up with the live worker routing and keeps the config surface consistent with the runtime normalization fixes above.

## W4 swap-CI coverage extension (2026-06-15)

`tests/unit/test_stack_change_pipeline_simulated_fixtures.py` now exercises the
promotion-gate command in the same swapped frontdoor fixture that already
proves generated descriptors, stack priors, operator summary, q_scorer priors,
runtime attestation, and selected consumer witnesses move together. This is a
test-only reinforcement of the stack-change pipeline's representative swap
coverage, not a production-path behavior change. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md), [Model Stack Single-Source Update Pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline), [standardized stack-update pipeline finalization](../handoffs/active/stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization), `tests/unit/test_stack_change_pipeline_simulated_fixtures.py`.

## Consult gating as downstream signal consumer (2026-05-31)

The new internal interaction lifecycle makes consultation gating a downstream consumer of routing-intelligence signals, not a new owner of those signals. P3 `should_consult()` is expected to consume `factual_risk_score`, `difficulty_band`, shadow-routing confidence, recent failure history, diff size, GitNexus touched-symbol blast radius, benchmark class, and remaining latency budget. Routing-intelligence remains responsible for signal quality and canary/enforcement decisions; the interaction-lifecycle handoff owns how those signals trigger consults.

The rollout mirrors existing shadow-first routing practice: log the consult-gate decision while still running the baseline, compare offline, then enforce one signal at a time only after quality and token-savings evidence exists. This keeps consultation from becoming a blanket extra decode path and preserves the cost/latency discipline of the router.

**Sources**: [`routing-intelligence.md`](../handoffs/active/routing-program.md#track-routing-intelligence) forks table · [`internal-interaction-lifecycle.md`](../handoffs/active/routing-program.md#track-internal-interaction-lifecycle) P3 · [`progress/2026-05/2026-05-31.md`](../progress/2026-05/2026-05-31.md)

## LOLLMS Smart Router Dataset — and the real retrain blocker (2026-06-12)

intake-687 (`ParisNeo/lollms_smart_router_dataset`, Apache-2.0) is a 464-row instruction-tuning set: `task_prompt` (task + enumerated candidate-model list with capability descriptions) → `task_solution` (selected model index + NL justification), generated via the lollms TTT (Task-To-Task) Dataset Builder. The deep-dive refined it from "cold-start data for the routing retrain" to **not the unblock**, on two independent grounds:

1. **The retrain is not label-starved.** The live `episodic.db` already holds **52K+ labeled routing memories**; the actual blocker for `retrain-routing-models.md` is **missing BGE embeddings** (the FAISS store was reset; `reembedded.npz` is a frozen 2026-04-15 snapshot). A text dataset cannot fix an embedding gap — the unblock path is the operator **BGE re-embed** (`repair_episodic_embeddings.py --repair` → `extract_training_data.py` → `train_routing_classifier.py`).
2. **Wrong surface + infeasible relabel.** lollms is generative-router SFT *text*, while our learned controller is a discriminative **BGE-embedding MLP** (1031-d feature = 1024-d BGE ⊕ task-type ⊕ ctx-len ⊕ has-images → 8 role classes). Its label is a *prompt-relative index into a per-row candidate list* — there is no stable `gpt-4 → architect_general` map to translate through, so "relabel to our 5 EPYC roles" means authoring fresh labels with synthetic (non-outcome) provenance that would pollute the Q-grounded store.

The one durable takeaway is the **TTT generation methodology** (fixed candidate-list-with-capabilities + difficulty-tiered rationale) as a template if we ever build a *generative-router* surface — adapted to emit `(1031-d feature, role_index)` directly rather than lollms' text format. Verdict: parked as a generative-router/TTT-synthesis reference only.

**Sources**: [`research/deep-dives/2026-06-12-lollms-smart-router-dataset.md`](../research/deep-dives/2026-06-12-lollms-smart-router-dataset.md), [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md#track-retrain-routing-models), [`handoffs/active/routing-program.md`](../handoffs/active/routing-program.md#track-learned-routing-controller), intake-687.

## Remaining parked consumer candidates (2026-06-15)

The latest high-risk consumer sweep did not uncover a safe live-code seam beyond the
already-landed canonicalization work. GitNexus impact on
`scripts/autopilot/gen_system_card.py:generate_system_card` and
`scripts/registry/render_stack_summary.py:render_current_stack_summary` stayed
LOW, but the concrete stale-consumer tails that still surfaced were
`scripts/registry/render_stack_summary.py:registry_role_rows` (HIGH) and
`scripts/benchmark/seeding_rewards.py:detect_escalation_chains` (CRITICAL).

The CRITICAL benchmark detector was handled after explicit high-risk approval:
`detect_escalation_chains` now canonicalizes alias-keyed role results before
cost-tier ordering and escalation reward emission, so benchmark seeding no
longer injects retired worker action labels from alias inputs.

The HIGH renderer fallback was handled after explicit high-risk approval:
`render_stack_summary.py` now compiles registry+descriptor fallback rows via
the stack-prior compiler before using the old dict-only degraded fallback, and
`gen_system_card.py` shares that compiled path. The new tests prove missing
stack priors no longer make operator summaries trust stale registry alias rows.

The HIGH PromptForge resolver was handled after characterization:
`scripts/autopilot/species/prompt_forge.py::_resolve_prompt_path` now preserves
the current flat/roles/basename fallback ladder for prompt mutation and GEPA
optimization while rejecting parent-directory and symlink escapes outside the
prompt root. X-MAS enforce routing stays gated on a validated complete 5x5
winner table plus route-mutation tests.

- **X-MAS enforce semantics are now guarded, evidence-backed, and still default-off.**
  `src/api/routes/chat_pipeline/routing.py` can apply a table winner only in
  `mode=enforce` when a complete configured 5x5 table is loaded, the
  classifier is confident, and no explicit forced role is present. The rewrite
  happens before failure-veto and downstream guards, so safety guards still get
  final say. The true function-axis winner table is compiled, but the held-out
  live A/B returned `decision: hold` because hard replacement overrode the
  learned incumbent route. The constrained policy in `epyc-orchestrator`
  `24baac4` now treats that learned route as incumbent and requires table
  evidence for both incumbent and suggested roles before any override; replay
  diagnostics estimate it would suppress 22/23 replacements from the failed
  bundle. The remaining gate is a fresh quiet-window held-out A/B. Sources: [progress 2026-06-15](../progress/2026-06/2026-06-15.md),
  [progress 2026-06-19](../progress/2026-06/2026-06-19.md),
  [X-MAS Heterogeneous Text-MAS Routing Spike](../handoffs/active/routing-program.md#track-x-mas-text-routing),
  `src/classifiers/xmas_routing.py`, `src/api/routes/chat_pipeline/routing.py`.

- **X-MAS winner-table production path now has true function-axis evidence.**
  The initial domain-proxy artifact remains shadow/advisory only, but the
  later 5-domain x 5-function x 4-model sweep produced a complete 25-cell
  table from measured rows and compiled it to
  `orchestration/xmas_winner_table.yaml`. The validator refuses enforce mode
  unless the table is complete and evidence-backed; the remaining gate is the
  constrained-policy held-out live A/B and operator deploy decision. Sources:
  [progress 2026-06-15](../progress/2026-06/2026-06-15.md),
  [progress 2026-06-19](../progress/2026-06/2026-06-19.md),
  [X-MAS Heterogeneous Text-MAS Routing Spike](../handoffs/active/routing-program.md#track-x-mas-text-routing).

### New (2026-07-21, the routing gate metric is a tautology and the reward is saturated)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review. All figures below are OBSERVATIONS under MEASUREMENT.md — none is protocol-attested.

- **The DAR-1 regret metric that froze the learned-routing program cannot return a non-zero value.** `scripts/analysis/dar1_regret_analysis.py:241-245` computes `regret = max(0.0, top_score - selection_score_topk[selected_idx])` where `selected_idx` is the index of the action the selector chose — i.e. its own argmax — with an additional `regret = 0.0` hard-assign for `strategy in ("learned","memrl")`. It therefore measures **selector self-consistency**, not routing quality, and the 0.00% figure recorded over 22,992 decisions on 2026-07-03 is not evidence that routing is near-optimal. The script's own docstring warns against this reading; the downstream handoffs adopted it as oracle regret anyway. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-07-21](../progress/2026-07/2026-07-21.md).

- **The routing reward is saturated, and the TD-learning path is effectively dead in production.** Read-only audit of `orchestration/repl_memory/sessions/episodic.db` (2026-07-21): reward recovered by inverting `initial_q = 0.5 + reward*0.5` (`q_scorer.py:1146`) shows **89.05% of rows at exactly r=+1.0**, 7.25% at r=−0.4, giving a per-decision entropy of **0.6877 bits** (binary collapse: 0.4985 bits). Separately **659,667 / 661,717 rows (99.69%) have `update_count = 0`** — each observation writes a NEW row rather than updating the matching one, so `update_q_value()` almost never runs. The causal chain is self-sealing: saturated reward → dead TD path → uniform Q → zero score spread → a metric that is a function of that spread returns 0.00% → the gate closes → the freeze prevents anyone discovering the first two links. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-07-21](../progress/2026-07/2026-07-21.md).

- **The program is signal-bound, not policy-bound — but the signal is concentrated, not absent.** Role-conditional reward means span **11.06pp** (worker_general +0.7788 … ingest_long_context +0.9398, SEs ≤0.0019), so the reward does separate roles. The decisive measurement is the matched within-objective comparison over 621 objectives routed to ≥2 roles at ≥5 obs (385,917 decisions): mean best-worst gap **11.61pp but MEDIAN 0.00pp**, with only **21.9%** of objectives exceeding 5pp. For roughly 78% of traffic every role reaches the same outcome, which mechanically explains a five-null streak (P4.1.3, P4.2, P4.5, P4.6, DAR-4b) without the policy class being wrong: a global policy is drowned by the majority where every action is equally correct. The corrected target is a **triage gate** that isolates the decisive minority, not a better global argmax. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [progress 2026-07-21](../progress/2026-07/2026-07-21.md).

- **Two operator qualifications bound that reading.** (1) "Roles score identically" is a QUALITY statement only; autopilot optimizes **speed × quality**, so the cost-dominated majority still has a correct action (cheapest role clearing quality) — and the current reward cannot express the speed axis at all, which is an independent argument for redesigning the reward before the loss. (2) The corpus is **T0/T1-skewed** autopilot eval traffic, and easy tasks are exactly where models converge, so the 21.9% decisive-objective figure is likely a **floor**; T3 would plausibly show more divergence, and is where routing errors cost most. Sources: [decision-aware-routing.md](../handoffs/active/routing-program.md), [progress 2026-07-21](../progress/2026-07/2026-07-21.md), [autopilot-continuous-optimization.md](../handoffs/active/autopilot-program.md).

- **The RLM/harness literature does not address this bottleneck.** Deep dives on intake-866 (Zhang, "harnesses are compositional generalizers") and intake-867 (alphaXiv, "Reinforcing Recursive Language Models") found ~85% overlap with already-held intake-536 (RAO) — advantage inheritance, mean-of-children credit, depth weighting — and the two are not independent sources. The one decision-relevant finding is intake-867's **0 pass@16 for a 4B model on an RLM harness without cold-start SFT**, whose failure mode is *harness conformance* (malformed terminators, runaway tool calls), not decision difficulty. That argues **against** fine-tuning an LM to emit routing decisions: routing is a 5-way categorical with no output-format failure mode, already served in <0.1ms by a ~200K-param numpy MLP. Sources: [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [rao-redel-substrate-spike.md](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike), [decision-aware-routing.md](../handoffs/active/routing-program.md).

### New (2026-07-21b, depth as a conditional surface — operator correction)

> **Review flag (project-wiki writer-evidence policy):** model-compiled, not adopted until human or measured review.

- **"Recursion rescues failing models" implies a gated depth surface, not a pinned `max_depth`.** The intake-547#01 reproduction shows direction-of-effect flips with predicted base-attempt success: depth-1 *lost* 26.6pp on Kimi K2/OOLONG (86.6 → 60.0) but *rescued* a total failure on DeepSeek/OOLONG (0.0 → 42.1). A static default forfeits the rescue where recursion helps and still pays depth where it hurts. The gate's training data already exists unused — the **Escalation-prediction** surface ("will frontdoor fail?", 10,528 pos / 56,457 neg, status *Ready*, never built) — and the `COMP_r(x)` competence probe estimates the same quantity from the other side; the three threads are one signal (registered as **N17**). Constraints: cost-gating is mandatory (depth-1 ≈ 25× wall-clock, depth-2 ≈ 96×, so the condition is `P(fail) × value(rescue) > cost_multiplier`); the gate must be per-model; and this only became tunable when the reward's cost half was fixed on 2026-07-21 — a depth surface priced against a constant reward is untunable. A local depth-0-vs-depth-1 A/B requires adopting OOLONG, which no suite currently carries. Sources: [rao-redel-substrate-spike.md](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller), [master-handoff-index.md](../handoffs/active/master-handoff-index.md).


## Learned-routing write path + fleet layer (compiled 2026-07-22)

- **Q-learning was append-only since inception** (`68df9787`, 2026-01-14; verified via
  `scripts/analysis/dar_write_path_audit.py`): 99.695% of 671,780 routing rows carry
  `update_count=0`; 3,642 (objective, action) pairs duplicated 176.8×. The TD-update path was
  aspirational — the only learned rows came from `score_external_result`. Fix `44b41056`:
  flag-gated (`ORCHESTRATOR_Q_TD_WRITE`) find-or-update + shared `apply_td_update`;
  non-destructive chronological-replay migration (671,780 → 31,548 on snapshot), FAISS-safe.
- **MemRL reward honesty** (`3bfe2584`): in-band `[ERROR:` answers no longer become 0.0 rewards;
  historical poisoned rows are NOT store-identifiable (7,460 zero-reward rows quantified for
  era-triage).
- **Roles are a remappable logical layer over server fleets** (operator constitution): the WP-12
  fleet-layer design (`handoffs/active/stack-lifecycle-program.md`) makes it structural — one
  backend/breaker/lock identity per physical fleet, same-fleet fallback compiled to no-op.
  Interim: alias truth lives in registry `shared_with` (see
  `epyc-orchestrator/docs/runbooks/role-alias-change-runbook.md` for the change procedure and
  the five layers an alias touches).

## An unmeasured throughput prior was indistinguishable from a measured one, and routing decided on it (2026-07-31)

**Confidence: verified** — direct registry-diff read; the fix is a landed commit.

### Four priors were 32-40% low because `optimized_tps` had never actually been optimized

`epyc-inference-research` `5dfc339e` corrected four `model_registry.yaml` throughput priors that
routing reads directly:

| role | old (`baseline_tps` / `optimized_tps`) | corrected `optimized_tps` | delta |
|---|---|---|---|
| `frontdoor` | 24.3 / 24.3 | **40.22** | ~40% low |
| `coder_escalation` | 24.3 / 24.3 | **40.22** | ~40% low |
| `worker_summarize` | 24.3 / 24.3 | **40.22** | ~40% low |
| `worker_general` | 38.46 / 38.46 | **56.86** | ~32% low |

All four entries had `baseline_tps == optimized_tps` — the tell that `optimized_tps` had never been
re-measured after whatever optimization it was supposed to represent. **The router and cost model
read `optimized_tps`, falling back silently to `baseline_tps` with no label change when the field is
absent** — so an unmeasured prior masquerading as an optimized one is structurally indistinguishable
from a genuinely measured one at the read site. Routing had been making placement/escalation
decisions on figures **32-40% below** the ratified production optima for three roles for an unknown
prior duration. `baseline_tps` is now explicitly `null` for the Qwen3.6-35B-backed roles (`frontdoor`,
`coder_escalation`, `worker_summarize`) rather than invented — no spec-dec-off measurement of those
roles exists, so the field records that honestly instead of filling it with a guess. `worker_general`
(gemma) does have a measured spec-off baseline (37.63) and keeps it, tagged `category=BASELINE` per
the [Benchmark Methodology](benchmark-methodology.md) OPTIMUM/BASELINE/CANDIDATE grammar ratified the
same day — diagnostic only, never a promotion or routing-decision arm.

### The generalizable failure mode

A silent fallback (`optimized_tps or baseline_tps`) is a convenience for the read site and a trap for
governance: it means "this number was optimized" and "this number was never touched" render
identically to every downstream consumer. Any prior field with a silent fallback to an
earlier-stage value needs either a `measured: bool` companion field or a `null` default that fails
loudly, not a same-shape number that quietly stands in.

## Operator design directive: the contention matrix must become an optimizable surface, not a mutual-exclusion veto (2026-07-31)

Recorded verbatim because it reframes an open task rather than closing one — filed against
`handoffs/active/numa-placement-and-contention.md` task N25 P1-11 ("make the GPU lane a
matrix participant"):

> Co-residency of the GPU lane with half B / full instances must not be modelled as mutual
> exclusion. The GPU lane's contention impact is large only under heavy memory-bandwidth use — the
> typical case being models being loaded/unloaded from the GPU. We plan to keep GPU models resident,
> so that case does not arise. There may be deleterious contention under heavy concurrent prompting
> of the GPU models, but binary mutual exclusion of half B / full / GPU is overkill. The contention
> matrix should be more nuanced and should offer a surface that autopilot can optimize and that the
> orchestration router can be trained on — not a hard block.

This raises the bar on P1-11: the matrix's current model is **cpuset-intersection-only**, which
simultaneously **over-measures** (5 of 15 previously-committed pairs are structurally derivable from
the cpusets alone and need no live inference to resolve) and **under-represents** (the GPU lane is
not a row in the matrix at all, despite being exactly the resource this directive is about). Under
the topology in place after the NUMA cutover, **58 of 78 pairs are structurally derivable** and
should not consume inference time to measure. The router-facing consequence for this page: once the
matrix exposes a graded surface rather than a boolean veto, it becomes a candidate input feature for
the routing/placement decision rather than a hard filter applied before routing runs at all.

### Source References

- [`progress/2026-07/2026-07-31.md`](../progress/2026-07/2026-07-31.md) — §18 (the four-prior correction table and the silent-fallback mechanism) and §17 (the operator directive, quoted verbatim, and the 58/78-derivable-pairs figure)
- `epyc-inference-research` commit `5dfc339e` — the `model_registry.yaml` diff: four corrected priors, `baseline_tps: null` for the 35B roles, the P-BENCH-PLACEMENT-1 attestation
- [`numa-topology-cutover-resume-20260730.md`](../handoffs/active/numa-placement-and-contention.md) — task N25 P1-11, superseded in framing by the operator directive
- [Benchmark Methodology](benchmark-methodology.md) — the OPTIMUM/BASELINE/CANDIDATE grammar under which `worker_general`'s retained baseline is tagged `category=BASELINE`

## 2026-10-06 calibration input byte bindings

[Calibration input byte bindings](../docs/reference/calibration-input-byte-bindings.md) attach raw state, question-catalogue, and gold-label byte identities to prospective receipts: CLI reads and parses each original buffer once; direct-API metadata is explicitly caller_asserted or null. [Native evidence](../artifacts/ni07/run-37473538913/README.md) passes34/34 selected synthetic cases. This is dependency evidence, not a calibration-quality or model-validity result. TD-18's broader receipt metrics remain separate; TD-16 no-harm, TD-29 shadow/prefill counts, and TD-1d.3 isolated-question branches remain live gates.

## 2026-10-06 staged ED25519 header recognition

[Staged ED25519 header contract](../docs/reference/staged-ed25519-header-check.md) closes the missing staged-blob PEM header match while preserving OPENSSH/RSA handling. [Native capture](../artifacts/ni07/run-37474797195/README.md) passes 9/9 synthetic cases with one outer CI observation. This is structural fixture evidence, not a privacy or whole-repository coverage claim. The separate whole-file credential-fixture allowlist choice remains open under TOC-RD-1a; UFH-07 retains the trajectory-artifact prerequisite and TOC-SP-3 priority.

## 2026-10-06 standalone guard declared NUMA mode

[Standalone guard contract](../docs/reference/standalone-numa-guard.md) makes explicit mode or the running checkout’s declaration determine standalone CLI admission, with unresolved input refused before validation. [Native capture](../artifacts/ni07/run-37476312545/README.md) passes 20/20 selected cases; synthetic 1 TiB import scaffolding and empty backend directories establish no live capacity, deployment or serving warrant. The lower-level diagnostic fallback and pipeline update/compile paths retain their prior contract.

## 2026-10-06 declared scratch-root retention

[Declared-root KEEP contract](../docs/reference/declared-scratch-root-keep.md) protects marked roots, their marker files, overlaps and ancestor candidates, with a second marker check at apply entry. [Native synthetic capture](../artifacts/ni07/run-37482120866/README.md) passes 27/27 cases. Markers may still race after the check; fixture conformance confers no whole-host cleanup warrant. This closes the source gap uncovered during NI07 final retention review.

## Compiled update — 2026-11-02: escalation predictor retraction

The earlier aggregate escalation-depth signal is not a validated routing predictor. The adversarial review reported within-suite AUC 0.5521 ± 0.038 for worker_general and 0.5204 ± 0.037 for frontdoor, with defective outcome labels. Repair the labels and re-evaluate by role and model before relying on the signal. [Substrate correction](../handoffs/active/context-and-token-economy.md#track-rao-redel-substrate-spike), [owning probe](../handoffs/active/routing-program.md#track-learned-routing-controller), [routing program](../handoffs/active/routing-program.md#track-routing-intelligence).

## Compile Log

_Generated by `render_wiki.py restructure`: compile history, newest first. The sections above are the current state._

**Last compiled**: 2026-11-19 (wrap-up: HS-TD-1 risk/intent screen, validate-first shadow). Earlier: 2026-11-18 (wrap-up sweep). Earlier: 2026-11-09 (DAR-SPLIT-1 re-run, RTG-DUR-1, RTG-RETRAIN-1, EG2 boundary, regret decision). Earlier: 2026-11-01 (intake backfill, IDs ≤2060, workspace-58). Earlier: 2026-11-01 (10-31 intake deep dives, workspace-58). Earlier: 2026-11-01 (operator wiki sweep 2, workspace-58). Earlier: 2026-10-31 (operator wiki sweep, workspace-58): LRC-SDM cached screen fails coverage and gain criteria; availability-aware action scorer shipped flag-off. Earlier: 2026-10-24 (wrap-up sweep 26, operator /wrap-up evening): the learned-routing extractor defaults to the requested DB (LRC-RI-EXTRACT-SOURCE). Earlier: 2026-10-24 (wrap-up sweep 9). Earlier: 2026-10-07 — reviewed source backlog. Previous compilation metadata: 2026-10-03 (wrap-up compile: RI-16 measured — routing costs ~0.6 s p50 / ~1.2 s p95 before generation; RI-18 review gate scored DROP under its pre-registered clause 1, net −38.3 per 100 items, the production gate never fires; RI-18c applies it; RI-24 filed); previous: 2026-09-29 (wrap-up compile: RI-22 review gate was a silent no-op on the 27B, fixed by RI-23 moving thinking-on roles to the chat lane (verdicts 2/2 vs 0/2); ARCHSWAP live; UFH-13 parked on an untrained router; frozen items get a trigger that can fire; TD-11 single typed-routing owner); previous: 2026-09-27 late (wrap-up compile: DAR-LAT-3h G1 chose T96 — 48 threads fails parity, THP shim no gain, nothing applied; DAR-LAT, LRC-1/2 and TD-28 frozen behind the UFH-13 thesis experiment; `/v1` escalation opt-in for arm A2; SSU-F17 roles bind to server ids); previous: 2026-09-27 (wrap-up compile: DAR-LAT-3h v2 signed and split, threads and THP shim as independent G1 factors; DAR-LAT-3i FA_SPLIT_KV long-context decision); previous: 2026-09-26 late (P-SERVE-SEL-1 landed `3573028b`; DAR-LAT-3h files the :8074 recipe-reconciliation package); previous: 2026-09-26 (orch prior-art intake: DAR-LAT latency prior and saturation guard at weight 0; P-SERVE-SEL-1 load-sweep A/B, blocked on the :8074 `-t 96` recipe drift); previous: 2026-09-25 (System One and evolutionary-agents intake); previous: 2026-09-24 (operator wrap-up compile, main-ak-seat: OP-47 applied — the RTG-09 duration axis is LIVE as era E18); earlier: 2026-09-24 (wrap-up compile: RTG-09 — the reward's speed axis becomes wall-clock task duration against derived per-role p50/p90 baselines, landed DEFAULT-OFF and byte-identical because a reward-distribution change is a `routing_reward` era boundary, awaiting the OP-47 ratification; a host-only alias was leaking into scoring as its own role); earlier: 2026-09-23 (evening wrap-up compile: the episodic store's outcome field was written once at INSERT and never updated; update_q_value now re-derives it from the updated Q on every update, with NO backfill, so rows either side of the fix carry two different semantics); earlier: 2026-09-23 (research-intake jev-exl3: TD-9's AUROC 0.758 is not calibration evidence — the same receipt carries ECE 0.2416; Laya's fitted calibration holds in-task only (ECE 0.030 vs 0.204 held-out); the Kev pointer head is a trained readout, not a zero-shot fix; TD-16..20 filed; the DAR "≥5% regret" gate: implemented metric identically 0, single-draw oracle regret sits near noise, 8.40/8.09pp has no committed artifact, DAR-SPLIT-1 filed); 2026-09-19 (routing replay settled: TD-7 diagnostic 3.0% agreement / native 0/200 on multi-token labels; TD-9 single-token codes → 200/200 resolved, 93.5% agreement as incumbent anchoring; TD-10 counterfactual −0.0104, enforcement OFF; TD-11 filed; TD-6 id_only default); 2026-09-17 (wrap-up sweep: the typed-decision shadow implemented at the routing review gate — flag off, no enforcement; the TD-2 6.25%/37.5% contamination and 0.0625/0.267 ECE numbers; TD-7 replay is the labeled window); 2026-09-17 (research-intake delta: RI-14/LRC-TD-1 file a candidate-scoring arm for the routing classifier, gated on TD-2 calibration; incremental: DAR-6 swarm fan-out code deleted and flag inert; A9 livecodebench stratum labels vacuous); earlier: 2026-08-25 (the role-keyed gate's geometry blind spot measured and demoted — OP-21 overlap re-bench 1.121 vs disjoint control 1.360; the marker-polarity REFUSE guard; the ROUTE-A1 seam never-co-place verification; SC19 contention-capture write side wired; the NIB2-57a bilinear-scorer fabricated-tps fix; and the X-MAS current-runtime correction to shadow; earlier 2026-08-16 compile retained) (harness/scaffold selection enters the routing surface as a dimension — with the correction that the widely-quoted separation figure varies the optimizer's coding agent, not the target harness; plus the model-arm candidate-surface discipline from the Qwen3.8-27B refresh; earlier routing-memory findings retained below)

### Compiled Update — 2026-11-01 (intake backfill, IDs ≤2060)

Verified research-intake findings (dive-verified entries not previously compiled into the wiki). Each bullet carries its anchored claim or `#record` citation; EPYC relevance is stated per entry.

- **AA-Omniscience** (intake-383#00) Omniscience Index (-100 to 100) rewards recall, penalizes hallucination, rewards abstention; 6,000 questions, 600 public. Leadership varies by domain, supporting domain-specific routing; a new_opportunity for router evals.
- **TypeSafe Jev / System One launch post** (intake-1470#03) Vendor claims: two orders of magnitude faster, 70ms-500ms end-to-end, 40x-200x faster (intake-1470#03), and $0.042/MTok input with free output (intake-1470#02). Dive correction: the 40x-200x bracket is not derivable (endpoint ratios 6.0x/658x/42.9x/4700x; 200x unproduced). Relevant as a fast typed-decision classifier pattern against our routing controller.
- **awesome-typesafe community index** (intake-1489#00) Unaffiliated curated index of 61 TypeSafe/Jev resources, with an Evaluations section pointing to four cluster artifacts (jev-rerank-bench, OpenJev, typesafe-ai-benchmark, warmersun); no measurements of its own and not an endorsement (intake-1489#00). Verdict not applicable beyond serving as a pointer list.
- **Confidence-aware multi-signal routing (SmolLM2-360M)** (intake-1518#01) Three pre-generation signals combined linearly and a fixed four-band router with thresholds 0.75/0.55/0.35 (local, RAG, larger model, human) (intake-1518#01), trained on only 72 hand-labelled queries (intake-1518#record). Headline detection 0.74 vs 0.42 and cost 1.6x are self-reported against an arithmetically weak baseline; C_conv is an unbounded variance ratio. Already integrated conceptually in our learned router, so low-evidence prior art.
- **Jev architecture unmasked from API behaviour** (intake-1577#00) API probes show access to shared state but no use of sibling question text in one narrow synthetic probe, with task-specific option-order and choice-set effects (intake-1577#00); MMLU ECE 0.031325 reproduced. The author's causal-transformer reconstruction is an inference and architecture remains non-identified (intake-1577#01); output_tokens is accounting metadata, not decode steps.
- **GLiNER2.5-Decide release synthesis** (intake-1580#record) The released artifact is a 486,444,053-parameter DeBERTa-v3-large encoder for schema-defined single/multi-label and ordinal questions; the 340M launch figure is wrong. Constrained classification and mixed extraction are separate APIs, with no joint cross-question decoder shown. Vendor reports 60.1% held-out Fast Decisions exact match and low tens-of-ms GPU latency, but test split, predictions and latency harness are unavailable; a small encoder candidate for local routing decisions.
- **Contrastive Language Models (CLM) for state-action decisions** (intake-1581#record) Frozen Qwen3-8B state/action encoders plus small projection heads with bidirectional InfoNCE score a closed candidate set; embeddings cache independently so repeated scoring is nearly independent of candidate count. Head corrected to 18,887,680 parameters total; serving code confirmed but original training pipelines and launch-run artifacts are absent, while the JevBench macro was reproduced. Maps onto embedding-based routing against a fixed action catalog.
- **GLiNER2.5-Decide paper/blog** (intake-1586#01) The checkpoint is 486,444,053 parameters (the 340M figure is overturned); classify_text scores tasks independently and hard cross-task constraints live in a separate API (intake-1586#00). Fastino reports 60.1% average, leading 9 of 17 datasets (intake-1586#01), on an unavailable held-out split, so ranking and latency are unreproduced vendor claims. Locally deployable on CPU.
- **fastino/GLiNER2.5-Decide model card and weights** (intake-1587#01) Apache-2.0 DeBERTa-v3-large lineage with AutoExtractor interfaces verified; HF metadata reports 486,444,053 F32 parameters and a 1,945,828,140-byte safetensors, while the card still says 340M and 60.2% (intake-1587#01). The bare install command omits a local dependency extra. Adoptable as a small classifier component on the EPYC CPU.
- **CLM training and serving stack** (intake-1589#00) Implements the TypeSafe Choice/Noul/Score wire shape around frozen Qwen3-8B embeddings, two projection heads, a host embedding LRU and a bounded device cache (intake-1589#00), plus head fine-tuning and a best-of-N evaluator (intake-1589#01). Launch quality/latency charts and the original training pipelines are not present; the serving path with vector-cache namespaces is a reusable pattern for llama.cpp embedding routing.
- **CLM-v0.1-8B projection head** (intake-1590#00) Apache-2.0 checkpoint of two 4096-1536-1536-512 projection heads totalling 18,887,680 trainable parameters (intake-1590#00), 75,557,149 bytes, encoder-locked to Qwen3-8B last-token embeddings (intake-1590#01). Contains no base weights, so deployment still needs Qwen3-8B plus the runtime.
- **jev-measured fixtures** (intake-1658#00) Repo commits raw live Jev API output for eight cost/latency/shape fixtures, but no complete comparator call set; accuracy uses only 27 author-written labeled tickets over three passes and is aggregate-only. Weak evidence for routing-decision claims; treat as a harness pattern.
- **Jev vs LLM phishing benchmark** (intake-1659#00) On 2,000 PhishNChips emails Jev scores 62.6% accuracy, 0.689 AUROC, 0.154 ECE versus Claude Haiku 4.5 at 81.3%, 0.837, 0.097; controls (non-AI baseline, held-out selection) were added only after review. Informs how to audit decision-model calibration claims.
- **Text-answer vs first-token option scoring** (intake-1676#00) For four instruction-tuned decoders (Llama2, Mistral, Gemma) text-answer extraction is more robust than first-token option scoring on four-option MMLU; scoped to greedy decoding. Relevant to how local eval harnesses read answers.
- **Structured Data Models** (intake-1852#00) Repo unifies TabICLv2, TabFM, KumoTabular and KumoRelational behind one in-context-learning interface with typed table tensors. Static verification only; possible tabular router component.
- **Clef joint-schema decision model** (intake-1855#00) Post-trained Qwen3.8-27B multimodal backbone with a joint schema head that scores all declared options in one forward pass with per-question probabilities (intake-1855#01). Single-pass option scoring is a router/decision pattern; static verification only.
- **Clef-Flash 9B** (intake-1865#01) Qwen3.5-9B multimodal backbone with a joint schema head scoring all declared questions/options in one forward pass; no free-form generation needed (intake-1865#02). EPYC: a single-pass typed-decision head is a cheap router/classifier candidate.
- **Clef open decision models** (intake-1866#01) Clef is built from frozen backbones (e.g. Qwen3.8-27B), low-rank adapters and joint evidence-routing heads, with Apache-2.0 weights plus hosted Workers AI. Training combines label-smoothed cross-entropy, Brier loss and a secondary RLCD objective (intake-1866#02).
- **TabFM non-commercial license** (intake-1881#01) Grant is non-commercial only; production use needs a separate commercial license and distribution of model or derivatives is prohibited (intake-1881#02). EPYC: cannot be used in production routing without commercial terms.
- **TabICLv2 classifier replication** (intake-1888#00) Classifier-only, no trained regressor; same-harness comparisons come with substantial recipe deviations (intake-1888#01). Correction: NVIDIA training observations do not establish ROCm compatibility (intake-1888#02), relevant to MI210.

### Compiled Update — 2026-10-24 (wrap-up sweep 26, operator /wrap-up evening): LRC-RI-EXTRACT-SOURCE: the extractor reads the requested DB by default and refuses an NPZ without captured counts

**Confidence: verified** for extraction behavior only (4 focused tests); no training, live-store, or routing-enablement claim.

- `extract_training_data.py` now uses the requested DB by default, takes an NPZ only when explicitly requested, rejects a positive update threshold when the NPZ lacks captured counts, and reports DB candidate/included/excluded counts; action/feature order and Q weights are preserved (the FAISS fixture uses canonical action order and normalized values).
- Published as orchestrator merge 743bd7163 (three paths, patch IDs identical to the sources); focused run 4 passed, 9 deselected in 0.34 s at 14:35Z. An earlier one-failure run was a fixture-order error, retained in the audit.

Sources: [learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller) · [routing-extract-publication-wrap](../progress/2026-10/2026-10-24-routing-extract-publication-wrap.md)

### Compiled Update — 2026-09-24 (operator wrap-up compile): the duration axis is live as era E18

- **OP-47 applied: RTG-09's wall-clock duration axis is live.** The operator ratified the reward flip
  (0.20 / 0.05) and appended era `E18-routing-reward-duration-axis` in one orchestrator commit (orch
  `60bfc4c4`), and the API was reloaded at 10:13Z. Both RTG-09 boxes are ticked. Any routing-reward comparison
  that spans 10:13Z on 2026-09-24 crosses an era boundary.
- **The ratify script failed silently once, and its gate worked.** Under `pipefail`, a `grep | wc -l` with no
  matches killed the script without output. After that was fixed, the post-flip test gate refused to pass until
  the 8 default-off contract tests were moved along with the flip — the refusal the gate exists for.
  ([decision-aware-routing](../handoffs/active/routing-program.md) RTG-09;
  [progress 2026-09-24 td21](../progress/2026-09/2026-09-24-td21.md))

### Compiled Update — 2026-09-24 (wrap-up compile): the reward's speed axis becomes wall-clock duration, landed DEFAULT-OFF because a reward change is an era boundary

**Confidence: verified** — landed orchestrator commits with tests, and a byte-identical live-reward check.
The new axis is **implemented and inert**; it takes an operator signature to become live.

#### Key findings

- **Wall-clock task duration replaces tokens/sec as the reward's speed axis** (RTG-09, orch `b8035db9` +
  `88e24ef0`). `compute_reward` Dimension 0 is 0 at the role's p50 and reaches the full
  `cost_lambda_duration` at p90, saturating above. `task_duration_s` is wired at **all three** call sites
  (`QScorer._score_task`, the replay engine, `rescore_rewards_from_progress.py`). A missing duration, or a
  role with no baseline, skips **only that dimension** and warns once — the reward degrades per-axis rather
  than failing or silently zeroing.
  ([decision-aware-routing](../handoffs/active/routing-program.md))
- **The baselines are derived under a declared id, not hand-set.** `scripts/analysis/derive_duration_baselines.py`
  → `orchestration/derived/duration_baselines_by_role.json`, protocol id `RTG09-DURATION-BASELINE-v1` —
  explicitly an *analysis* id, not a MEASUREMENT.md protocol. 137,256 task pairs across 117 logs
  (2026-02-27..09-23), minimum n=30 per role: frontdoor p50 27.6 s / p90 116.1 s, worker_general 16.2 /
  55.1, coder_escalation 9.1 / 75.4. `toolrunner` and `worker_explore` fall under n=30 and therefore have
  no baseline — which is exactly the case the skip-and-warn path exists for.
  ([decision-aware-routing](../handoffs/active/routing-program.md))
- **Why it ships off: a reward-distribution change is a `routing_reward` era boundary.** Rewards feed Q
  updates continuously, so flipping the weights mid-stream would make pre- and post-change Q values
  incomparable with nothing recording the seam. It lands with `cost_lambda_duration=0.0` and
  `cost_penalty_lambda=0.15`, and the live reward is **byte-identical** (tested); 120 tests pass. The flip
  to 0.20 / 0.05 and the `E18-routing-reward-duration-axis` era row are packaged as a single operator
  ratification script (OP-47) — one command, one commit, then an API reload. This is the same discipline
  the E9 boundary established.
  ([decision-aware-routing](../handoffs/active/routing-program.md);
  [2026-09-24 non-inference Tier-2](../progress/2026-09/2026-09-24-noninf-tier2.md))
- **A first implementation that flipped the live reward was reworked, not shipped.** Recorded in the
  session's own review notes: the initial version changed the live reward with no era boundary and was
  reworked into the default-off + ratification shape. The correction happened on the main thread reviewing
  a subagent's result, which is where it is supposed to happen.
  ([2026-09-24 non-inference Tier-2](../progress/2026-09/2026-09-24-noninf-tier2.md) §"Corrections made in
  main-thread review")
- **A host-only alias was leaking into scoring as its own role.** Found in passing while fixing three stale
  q_scorer tests: the host-only alias `worker` surfaced as a scoring role via stack priors; fixed with
  `_NON_SCORING_HOST_ALIASES` (orch `42e304ac`, `test_q_scorer.py` 78/78). A name that exists only as a
  serving-host alias must not acquire a Q value of its own — otherwise the router accumulates statistics
  for an entity that never receives a task.
  ([2026-09-24 non-inference Tier-2](../progress/2026-09/2026-09-24-noninf-tier2.md))

#### Open questions

- OP-47 is pending the operator: until `ratify_rtg09_duration_reward_20260924.sh --apply` runs, the speed
  axis is dead code in production and DAR-5 stays blocked.
- The optional replay-rescore of historical rows (so the 174K-row episodic store carries post-fix rewards)
  is still open; the logs remain the source of truth and can be replayed on demand.

#### Source References (2026-09-24 wrap-up compile)

- [decision-aware-routing.md](../handoffs/active/routing-program.md) — RTG-09 implementation, the
  baseline derivation and its protocol id, the default-off rationale and the ratification command.
- [2026-09-24-noninf-tier2.md](../progress/2026-09/2026-09-24-noninf-tier2.md) — the RTG-09 row, the
  main-thread correction, and the q_scorer host-alias leak.

### Compiled Update — 2026-09-23 (evening wrap-up compile): the episodic store's `outcome` is re-derived on every Q update, and the rows written before the fix keep their insert-time value

**Confidence: verified** — the defect was read directly off the SQL, and the fix is a landed commit.

#### Key findings

- **EPD-1: `outcome` was written once at INSERT and never updated.** `orchestration/repl_memory/episodic_store.py:723-725` is `UPDATE memories SET q_value = ?, updated_at = ?, update_count = ? WHERE id = ?` — `outcome` is absent from the SET clause, while the INSERT at `:435` writes it once. So a memory whose Q value had since crossed the success threshold still reported its original outcome. Fix (orchestrator `24b43990`): `update_q_value` re-derives `outcome` from the updated Q (success iff Q > 0.5) on every update, sharing the INSERT mapping. ([learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller) EPD-1-orig)
- **Deliberately no backfill.** The store is live, and the SQL shape for one is recorded in the commit rather than run. The consequence to carry: rows written before `24b43990` hold an insert-time `outcome` while later rows hold a Q-derived one, so any analysis spanning that boundary mixes two semantics and must say which it used.
- **The originally-filed item and the item that mattered were siblings.** EPD-1 as filed was retained as context rather than rewritten, because `outcome` at insert time is a defensible historical record and redefining it would silently change a historical field; the genuinely broken sibling was `update_count`, which feeds a live gate. Distinguishing "stale by design" from "stale by defect" is what kept the fix narrow. ([learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller) EPD-1)

#### Open questions

- Should the pre-`24b43990` rows be backfilled, or should consumers filter on `updated_at` against the fix boundary?

#### Source References (2026-09-23 evening wrap-up compile)

- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) — EPD-1 / EPD-1-orig, the SQL anchors and the fix commit.
- [2026-09-23.md](../progress/2026-09/2026-09-23.md) — the non-inference ROI batch line recording EPD-1 as landed (episodic `outcome` tracks the running Q).
- epyc-orchestrator commit `24b43990` — `update_q_value` re-derives `outcome`; the backfill SQL is recorded in the commit, not run.

### Compiled Update — 2026-09-23 (research-intake jev-exl3): a discrimination number is not calibration, published calibration does not travel, and the DAR regret gate has no measurable reading yet

**Confidence: verified** for our own receipts and code anchors (TD-9 receipt, `dar_decisive_subset.json`, `dar_common.py`); **external** for the Kev, Laya, Jev-OOD and oracle-regret figures, each dive-verified with a per-claim second reader. Every new task below is filed, not run. Nothing here changes an enforcement setting.

#### Key findings

- **TD-9's AUROC 0.758 is not calibration evidence.** The same receipt carries **ECE 0.2416, Brier 0.1514 and a label base rate of 0.89**, all against the incumbent label. Read together: the arm ranks rows somewhat, but its confidences are far from calibrated probabilities, and ranking is against a label that describes the incumbent's action. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-9 receipt note, intake-1521#record)
- **Laya's fitted calibration holds in-task only.** Its committed results give **ECE 0.030 in-task vs 0.204 on held-out families**. The headline 0.081 is a same-suite half-split refit (intake-1502#03). The shipped `choice:11+` temperature was **0.1006**, a *sharpening* temperature, and the fit was worse than raw logits on 29/49 suites. Zero-shot on routing it is near chance (tier 9/20 and 5/20 against Jev's 17/20, intake-1501#01). The rule this adds to URE-1: fit temperatures on held-out sources or suites, never on same-suite halves, and flag or refuse any fitted T < 1.0. Laya is filed only as a `monitor_only` comparator (RI-CMP-1), not as a work item. ([decision-aware-routing](../handoffs/active/routing-program.md) URE-1, [routing-intelligence handoff](../handoffs/active/routing-program.md#track-routing-intelligence) RI-CMP-1, intake-1502#record)
- **The Kev pointer head needs training. It is not a zero-shot fix for multi-token choices.** Kev is a rank-16 LoRA plus a separate PointerHead over option hidden states (intake-1498#00). It is calibrated by one post-hoc temperature fitted on in-distribution dev rows (intake-1498#03). Its coverage gap to Jev is not statistically resolved: Kev-9B minus Jev coverage@5% has a CI of [−0.392, +0.523] (intake-1498#06). TD-1d.4 therefore gains two options. (d) is a trained option-end pointer readout, viable only as a separate small decision model. (e) scores multi-token candidates as `seq_cp` branches on llama.cpp-experimental. TD-9's single-token codes had already removed the TD-7 blocker. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-1d.4)
- **An exact per-question prefix fork exists inside one request on hybrid qwen35/qwen35moe.** Decode the state once into seq 0, then `llama_memory_seq_cp` 0→i per question. `llama-memory-hybrid.cpp:152-155` copies both the KV and the recurrent state. The 0-token reuse seen earlier came from cross-request slot caching, not from the model class. The stock server's pooling-none embeddings path has no prefix reuse. (intake-1498#record, intake-1514#00; [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane) TD-1d.3 note)
- **TD-16..20 are the calibration programme for the typed plane.** All are filed and none have run:
  - **TD-16, label-word bias control.** Hunch's 240 look-alike pairs are run as native noul vs a neutral-key A/B choice in both orders. The reference point is that the neutral-key re-ask raised Laya's AUROC 0.757 → 0.953 (intake-1517#02, SELF-REPORTED). Constant baselines: always-no 66.7%, base-rate Brier 0.222. **No gate follows.** If C beats N, TD-1c's 15/16 parity holds only for its 8-noul set. TD-14's per-candidate descriptions must also show a non-negative delta on these pairs.
  - **TD-17, frozen OOD calibration slice.** 300 states × {queue choice, priority score, angry noul} from `scienthoon/jev-ood-calibration` @914d87a (CC0, byte-reproducible), plus a tier-ablated variant so priority depends on a genuinely hidden input. The target is mean max-prob ≈ accuracy. Cite only the **corrected** Jev temperatures, 1.30 / 1.92, never 3.29 / 3.40 (intake-1504#03).
  - **TD-18, receipt upgrade (zero inference).** Add a resampled perfectly-calibrated ECE noise floor, a clustered paired bootstrap, tie-aware coverage/AURC, NLL and refit-T sensitivity, endpoint rates, a search-bound flag, and the model pin.
  - **TD-19, a `/v1/systemone` shim** so Kev's own benchmark scores our path on its committed OOD sets.
  - **TD-20, conditional.** Serve Kev-4B on llama.cpp-experimental, only if TD-19 shows a trained decider beats our path.
  ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **The DAR "≥5% regret" reopen gate has no measurable reading yet.** Three separate problems:
  - **The implemented metric is identically 0.** It is selector self-consistency regret, which is ~0 by definition.
  - **A counterfactual/oracle reading from single draws sits near the noise level.** Single-draw oracle gaps can be about the size of the 5% threshold in noise alone. The paper puts the noise share at 12-36% of the router-to-oracle gap on its pools, and that share is probably underestimated (intake-1527#02, intake-1527#03). A defensible estimate cross-fits the store's repeated per-(objective, role) observations, reports G_noise, and compares 5% against the recoverable part only.
  - **The "8.40 / 8.09 pp" counterweight has no committed run artifact.** The committed `dar_decisive_subset.json` @13112f77 reports a different estimand (14.73 / 14.64 pp vs uniform-random), and its snapshot directory no longer exists.
  - The operator decision on what the gate means stays human-amendment-only. These are annotations for its decision package. ([decision-aware-routing](../handoffs/active/routing-program.md))
- **DAR-SPLIT-1: `dar_decisive_subset.py` leaks its selection into scoring.** The decisive subset is chosen on all observations (L101-102) and then scored on the same data. Decisiveness is raw max-minus-min (`dar_common.py` L170-175), not a binomial-null test. The ticked DAR-3 triage number must be re-stated from the fixed script before reuse. Zero inference. ([decision-aware-routing](../handoffs/active/routing-program.md), intake-1527#record)
- **Generation-side confidence is a candidate input, shadow-only.** The candidate is the sampled-token mean/min log-prob of the local model's own answer: post-generation, spec-OFF, placeholder tokens excluded. In distribution it only *ties* a simplified supervised router (intake-1521#03), and it is strongly model-dependent. So it enters URE-1 as a shadow input with AUROC + ECE reported, and RI-15 reports it beside `factual_risk.py` when that is assessed for enforce. ([decision-aware-routing](../handoffs/active/routing-program.md), [routing-intelligence handoff](../handoffs/active/routing-program.md#track-routing-intelligence) RI-15)
- **The frozen LRC phases gain restated gates, as annotations only.** When P1.5.4 and P2.6 reopen, their accuracy thresholds become per-role AUROC + ECE against TF-IDF/length and BGE+MLP baselines, with a (layer, position) sweep. Accuracy thresholds hide surface-feature wins (intake-1522#record). `/hidden-states` is not in v10, so an off-stack decoupled encoder is the alternative substrate. Published encoders are 20B-122B, and their headline savings are frontier-pool-only (intake-1526#record). ([learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller))

#### Open questions

- Does the neutral-key choice (TD-16 arm C) beat native noul beyond its CI on the worker model? If it does, TD-1c's parity claim narrows to its 8-noul set.
- Does any typed arm reach mean max-prob ≈ accuracy on the TD-17 OOD slice, or does calibration fail off-distribution as Laya's did?
- What does "≥5% regret" mean? The operator's ruling is still pending, and no reading of it is measurable until DAR-SPLIT-1 lands and G_noise is estimated.

#### Source References (2026-09-23)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-9 receipt note, TD-1d.3/TD-1d.4 options, TD-14 amendment, TD-16..20, evidence table rows intake-1498/1502/1504/1517.
- [decision-aware-routing.md](../handoffs/active/routing-program.md) — URE-1 calibration split and log-prob candidate, the regret-gate decision-package input and provenance note, DAR-SPLIT-1.
- [routing-intelligence.md (handoff)](../handoffs/active/routing-program.md#track-routing-intelligence) — RI-CMP-1 Laya comparator, RI-14 question-shape template, RI-15.
- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) — P1.5.4 / P2.6 freeze annotations.
- [2026-09-23-intake-jev-exl3.md](../progress/2026-09/2026-09-23-intake-jev-exl3.md) — the session record and the findings that change our own records.
- intake-1498 (Kev, #00/#03/#06), intake-1501#01, intake-1502#03 and intake-1502#record (Laya), intake-1504#03 (corrected Jev temperatures), intake-1517#02 (label-word bias), intake-1521#03 (log-prob tie), intake-1527#02/#03 (oracle-regret noise share) — dive-verified external evidence.

### Compiled Update — 2026-09-19: the routing replay ran — agreement was anchoring, the counterfactual says typed routing is ~1pp worse, and enforcement stays off

**Confidence: verified** for the replay and counterfactual receipts (one frozen snapshot, one GPU window each). This section answers the 2026-09-17 open question below ("does typed-vs-incumbent agreement clear the comparator, or does the arm only buy speed?"): on the evidence so far it buys neither routing value nor licence to enforce.

#### Key findings

- **TD-7: the first replay was a harness diagnostic, not a routing result.** Run on the admissible frozen pre-purge snapshot (`episodic.db.backup-20260415`, sha256 12ca8b0b…; the live DB is refused by design after the 2026-09-17 leak purge), N=200: agreement with the incumbent **3.0% (6/200, Wilson 1.4–6.4%)**; the native arm resolved **0/200** because every routing action label is multi-token (`frontdoor` = front+door), so all rows fell back to JSON; a strong SELF bias (177/200 at ~0.975 confidence); AUROC 0.50 and ECE 0.10 against the frozen success label — which describes the incumbent's action, not the chosen one (flagged in-receipt). The blocker was candidate/token design. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [session record](../progress/2026-09/2026-09-18-intake-jev-sageattn.md))
- **TD-9: single-token codes fixed resolution, and the agreement that followed is incumbent anchoring.** A deterministic code map (A..Z, 0..9; 36 symbols) with per-row incumbent-aware framing and a `/tokenize` preflight: native resolution **200/200**, agreement **93.5% (187/200, Wilson 89.2–96.2%)**, AUROC 0.758 vs the frozen label, 590 ms/row, 0 failures. *(2026-09-23: the same receipt carries ECE 0.2416, Brier 0.1514 and a label base rate of 0.89, so the AUROC is discrimination against the incumbent label, not calibration evidence — see the 2026-09-23 section.)* All 13 disagreements pick ARCHITECT at lower confidence (0.448 vs 0.662). The belief-kernel `routing_replay` study is wired and the receipts ingested. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-10: measured by value, not agreement, the typed policy is slightly worse — enforcement stays OFF.** The escalation probe's cross-fitted, embedding-grouped model-based OPE estimator over the frozen snapshot: **delta typed-minus-incumbent = −0.0104** (CI95 [−0.0246, −0.0066], all 5 folds negative; ~1pp worse). The 13 frontdoor→ARCHITECT departures are estimated harmful. Caveats: model-based estimate carrying the probe's EPD-1..3 confounds; unevaluable actions excluded. **Agreement is not skill** — a 93.5% agreement rate and a negative value delta came from the same run. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-11 is the only live routing row on this plane**: iterate framing, support-aware candidates and leave-one-out conditioning through the counterfactual harness; acceptance is a positive delta with a CI excluding zero on the frozen snapshot, or a written decision to drop typed routing. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-6: `id_only` is now the native default** (`full`/`short` stay selectable, JSON arm unchanged). The adoption cites the 11.98x n=1 figure that the 2026-09-18 re-measurement contests (9.60x at n=4, below the 10x bar; see [tool-implementation](tool-implementation.md) and [benchmark-methodology](benchmark-methodology.md)); TD-1d.0 still asks the owner to re-settle that acceptance. The default flip does not depend on clearing 10x — id-only is the fastest native arm under both measurements. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **The 36-symbol code map is now a structural limit on the typed plane**: TD-15 (conditional) would add hierarchical codes or chunked tables only if the TD-12 one-call tool arm needs more than 36 candidates or the 128 `n_probs` cap. Detail: [tool-implementation](tool-implementation.md).

#### Open questions

- Can any framing turn the TD-10 delta positive with a CI excluding zero (TD-11), or is typed routing dropped?
- How much of the −0.0104 is the model-based estimator's EPD-1..3 confounding rather than the policy?

#### Source References (2026-09-19)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-6, TD-7, TD-9, TD-10, TD-11, TD-15.
- [2026-09-18-intake-jev-sageattn.md](../progress/2026-09/2026-09-18-intake-jev-sageattn.md) — the TD-7 GPU window and receipts.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the cue sweep behind the id_only default.

### Compiled Update — 2026-09-17 (wrap-up sweep): the typed-decision shadow is implemented at the review gate — and TD-7 is the labeled window that would license anything

**Confidence: verified** for the implementation and smoke record; **verified** for the local calibration figures (one run each). No enforcement anywhere: the shadow is default off.

#### Key findings

- **TD-5 landed as a bounded, fail-open shadow, not a route.** `src/typed_decisions/shadow.py` is wired at `routing.py` (`_plan_review_gate`), flag `typed_decisions_shadow` default off; fixed canonical question order; a non-blocking bounded daemon (MAX_PENDING=4, drops counted); fail-open; one JSONL record per call via `ORCHESTRATOR_TYPED_DECISIONS_SHADOW_LOG`. A live smoke against the 35B produced one well-formed record (incumbent + typed decisions + confidences + prompt/state hashes). The smoke alone cannot license a gate. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **TD-7 is the missing evidence: replay the recorded routing corpus through the shadow.** ~54,960 recorded rows (22–33% per-role failure in the learned-routing controller) are the reference; replay N=100–200 and report typed-vs-incumbent agreement plus confidence-vs-outcome calibration. No live-stack flag changes are required for the replay. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **The TD-2 gate is satisfied for a first shadow, not for enforcement.** Contamination: 6.25% top-answer flip rate (Qwen3.8-27B, 3/48 pairs) vs 37.5% (LFM2.5-2.6B, 18/48) under question-order permutation on one batched call. Calibration: 91.7% accuracy / mean confidence 0.8875 / ECE 0.0625 / Brier 0.078 (27B) vs 50.0% / 0.567 / 0.267 / 0.313 (LFM), with one 27B miss at ~0.90 confidence — the tail is not empty. **No gate may threshold on the confidence statistic**, and a confidence-branching rule lifts per `(model pin, question catalogue)` on an operator-ratified calibration record, never globally (FW-1 L2 amendment). ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [backlog churn](../progress/2026-09/2026-09-17-backlog-churn.md))
- **The candidate arm's speed comparator is now 11.98x, and it is order-sensitive like the reference.** The id-only native cue measured 11.98x vs JSON at 15/16 agreement on the worker *(one run per arm; contested — the 2026-09-18 n=4 re-measurement gives 9.60x, 6.40x per decision, below the 10x bar, pending TD-1d.0; see [benchmark-methodology](benchmark-methodology.md))*; batched fan-out is 2.2x at 87.5% agreement (TD-3b). The 6.25%/37.5% flip rates are the local counterpart of the external 24.7% order sensitivity (intake-1486) — smaller at our batch sizes, but not zero. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane), [session record](../progress/2026-09/2026-09-17-intake-jev-sageattn.md))
- **The parallel-read alternative to batching was rejected on this stack** (exclusive `heavy_model` lock serializes workers; no multi-slot logit readout in the generation API), so the routing arm's fan-out shape is a batched call, not the vendor's parallel sampler. ([typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane))
- **RI-14 and LRC-TD-1 remain the two dispatchable rows**, still gated on TD-2 reporting calibration: RI-14 (Choice-style candidate-logit call as the classifier fast path) against the current classifier, and LRC-TD-1 against the recorded routing corpus, with the staged MLP (81.0% val acc; ≥0.8 precision at 61.6% coverage) as the comparator. ([routing-intelligence](../handoffs/active/routing-program.md#track-routing-intelligence), [learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller))

#### Open questions

- Does typed-vs-incumbent agreement on the recorded corpus clear the staged MLP comparator, or does the candidate arm only buy speed?
- Does question-order contamination scale with batch size above the 24-question set?

#### Source References (2026-09-17 wrap-up sweep)

- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-5 shadow, TD-2/TD-3b numbers, TD-7 plan.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — implementation rounds and worker measurements.
- [2026-09-17-backlog-churn.md](../progress/2026-09/2026-09-17-backlog-churn.md) — the FW-1 L2 per-(model pin, catalogue) amendment.
- [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence), [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) — RI-14 and LRC-TD-1.

### Compiled Update — 2026-09-17 (research-intake delta: a candidate-scoring fast path for the routing classifier, gated on calibration)

**Confidence: verified** for the filings; **external** for the intake figures (dive-verified primary sources, none measured on this host).

The learned-routing stack gets a second, cheaper candidate arm: a one-pass typed-decision call that scores the closed set of routes in a single readout. Both routing owners filed it, and both gate it on the same measurement — TD-2 calibration.

#### Key findings

- **RI-14: evaluate a Choice-style candidate-logit call as the routing classifier fast path.** Once TD-2 calibration lands; never gate on uncalibrated confidence; report agreement + calibration + wall time against the current classifier. Owner stub `typed-decision-plane.md` (RTG-56). ([routing-intelligence](../handoffs/active/routing-program.md#track-routing-intelligence))
- **LRC-TD-1: the learned controller gets the same arm against its recorded routing corpus** — per-call label-set pattern (option-as-query head intake-1462, or native token logits intake-1487) vs the current MLP. Unadopted until TD-2 reports calibration. ([learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller))
- **Why the gate is calibration and not latency.** Candidate-softmax confidence is uncalibrated: 65% of a 7B's wrong fields scored >0.90 (intake-1474). The local mechanism measures **5.21x vs same-model JSON** and 20.03 decisions/s under parallel reuse, with reuse drifting 5–6 of 777 argmaxes under BF16 (intake-1487) — a real speed lever with a known confidence hazard.
- **The quality axis is not a warranty either.** An independent reproduction ties the reference reranker with Cohere Pro (0.692 vs 0.691, CI crosses 0) at **24.7% order sensitivity** (intake-1486); the vendor's own evals put it behind Sol/Opus (intake-1471#record, corrected). A one-pass reader earns its route on measured agreement, not on its guarantee language.
- **TD-2 is the precondition, not a formality**: question-order permutation on one batched call vs singleton calls (report top-answer flips) plus ECE/reliability per model and schema. TD-5 (one shadow surface) stays blocked until it lands. The current MLP is staged, not live (81.0% val acc; thresholded ≥0.8 precision 94.4% over 61.6% coverage), so the candidate arm's comparator is a staged surface, not a production authority.

#### Open questions

- Does the staged classifier's accuracy/coverage leave enough headroom for a candidate-scoring arm to matter?
- Does question-order contamination reproduce the 24.7% external figure at our batch sizes?

#### Source References (2026-09-17 research-intake delta)

- [routing-intelligence.md](../handoffs/active/routing-program.md#track-routing-intelligence) — RI-14 and its evidence list.
- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller) — LRC-TD-1 and the staged-fast-path context.
- [typed-decision-plane.md](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-2's protocol and the TD-5 gate.
- [2026-09-17-intake-jev-sageattn.md](../progress/2026-09/2026-09-17-intake-jev-sageattn.md) — the session record with the verified calibration/speed figures.

### Compiled Update — 2026-09-17: the DAR-6 swarm fan-out no longer exists, and the livecodebench routing stratum has no correctness signal

**Confidence: verified**. Both findings are git and code facts: the ref-level closure audit, and the scorer-fix consumer map.

Two routing capabilities on this page turn out to be weaker than it says. First, the swarm fan-out scaffolding is gone. The 2026-05-27 DAR-6 section below says it "landed default-off", and that was true when written. But the code was deleted as dead code three weeks later, and that section now describes a capability that does not exist. Second, the learned-routing A9 `suite:livecodebench` stratum was "repaired" on preference labels ordered by an oracle that any Python answer passes.

#### Key findings

- **DAR-6.3/6.4 were really built, then deleted.** They were built in orchestrator `5f5fd8f6` (2026-05-27) and deleted in `771348c8` (2026-06-16, "delete dead DAR-6 swarm_fanout module", an ancestor of `main` @ `88a2902d`). `src/swarm_fanout.py`, `dispatch_swarm_fanout`, `SwarmFanoutResult`, `SwarmCompletion`, `bradley_terry_aggregate` and `length_proxy_aggregator` exist on no ref at main. The boxes stay ticked as history, but **neither is a live capability**. This supersedes the "Scaffolding landed default-off, two safety layers" bullet in the DAR-6 section below, and the "`dispatch_swarm_fanout` remains under an ownership watch" wording. `src/bradley_terry.py` survives. ([decision-aware-routing](../handoffs/active/routing-program.md))
- **The `swarm_fanout` flag controls nothing.** The FeatureSpec is still defined (`src/features.py:211,563`, `orchestration/runtime_flags.spec.yaml:117`), but no code path reads it. Turning it on changes no behaviour, so it cannot serve as the DAR-6.5/J14 A/B arm. That gate must first rebuild a fan-out dispatcher, reusing `bradley_terry.py`, or be re-scoped. ([decision-aware-routing](../handoffs/active/routing-program.md))
- **A9 `suite:livecodebench` labels carry no correctness signal.** They are score-ordered from livecodebench results recorded in 2026-06, when the suite's only live oracle was `substring 'def '`. The 2026-08-12 executable-oracle rebuild never reached the live pool either. So the stratum's "repair" is not routing evidence until it is re-labelled against the executable oracle. The offline reward-oracle pairwise builders are listed among the consumers of the stale pool rows. ([learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller), [sub-scorer-fix](../progress/2026-09/2026-09-17-sub-scorer-fix.md), [Benchmark Methodology](benchmark-methodology.md))

#### Open questions

- Should DAR-6.5 be re-scoped, or should the dispatcher be rebuilt? The DAR-1 replay freeze on swarm expansion still holds either way.
- Once the live pool is refreshed, re-label A9's livecodebench stratum and re-check whether the repair survives.

#### Sources

- [decision-aware-routing.md](../handoffs/active/routing-program.md): the removal note for DAR-6.3/6.4, and the dependency note that the DAR-6.5 flag is inert.
- [learned-routing-controller.md](../handoffs/active/routing-program.md#track-learned-routing-controller): the A9 livecodebench-stratum caveat.
- [2026-09-17-sub-scorer-fix.md](../progress/2026-09/2026-09-17-sub-scorer-fix.md): the consumer map naming the learned-routing A9 builders, and the affected-results table.

### Compiled Update — 2026-08-25: the role-keyed gate's geometry blind spot is now measured, demoted, and guarded — and X-MAS runs shadow, not enforce

**Confidence: verified** — OP-21 figures are from the 2026-08-23 operator-granted re-bench
(manifest-pinned ports, per-thread affinity attested from /proc, topology hash `171f86f9188211e9`),
with the pooled overlap figure explicitly NOT decision-grade (cv 0.125) and cited as such; config
reads, test counts and the seam probe are from the recorded sessions.

#### The same role pair, two geometries — the overlap one is the one production runs, and it is now the one in the matrix

- **OP-21 overlap re-bench (2026-08-23): frontdoor + ingest_long_context at the production shape.**
  Overlap 8080+8185 (both node0 half `0-47,96-143`): pooled n=9 mean **1.121**, cv 0.125 — NOT
  decision-grade, verdict class borderline (per-sample range 0.871–1.311). Disjoint control 8080+8285
  (node1 half): **1.360**, cv 0.018 — decision-grade **allow**. The shipped role-keyed 1.89 allow
  (samples=1, disjoint geometry) is **falsified for the overlap shape**: production co-run reality is
  ~1.0–1.2, occasionally below 1.0.
- **Disposition applied (operator-approved, 2026-08-23):** the role-keyed pair row was demoted to the
  overlap measurement (`instance_b` 8185, ratio 1.121, cv 0.1251, samples 9, verdict `borderline`,
  note citing the disjoint control + artifact path); `validate` + freshness check green, gate loader
  reads 1.121/borderline, API reloaded. A second pooled pass (n=21, cv 0.118) concluded decision-grade
  is **physically unreachable for this pair class** under live-fleet variance (MTP+SSM co-run
  scheduling noise) — a protocol variance allowance is a measurement-constitution question, not a
  bench question.
- **Marker polarity fixed by REFUSE (same day).** `_select_live_pair_instances` returned a substituted
  *disjoint* placement as `(a, b, None)` with no marker while the faithful overlapping fallback carried
  `overlap_measured` — the marker fired on the honest measurement and was absent on the substituted
  one, so a favourable disjoint number could enter the matrix indistinguishable from a faithful
  overlap measurement. Now any selection carrying the substitution marker goes to `unknown_pairs`
  with `overlap_substituted` (fail-closed by the unknown-pair policy); dry-run prints
  `REFUSED (overlap substitution)`. Companion fixes: `run --roles` no longer truncates the matrix
  (unmeasured rows carried forward verbatim, scoped runs stay `decision_grade=false`), and the
  contention artifact now emits host-health provenance (host_kernel / uptime / health / blockers).
- **Standing lesson, unchanged in form, now measured in force:** a role-keyed gate cannot tell the
  0.37-block overlap from the 1.716-allow disjoint geometry of the same pair; the matrix row now names
  its geometry, and `admit_set` (the shape-keyed seam) remains the resolution.

#### ROUTE-A1 seam: the never-co-place invariant holds at the gate

- 2026-08-24 clean-window re-run (operator grant): control (no holds) → forced frontdoor probe admits
  in **1.4s** (`decision=allow idx=0`); with q0,q1 (ingest anchor) + q2,q3 (frontdoor busy) held, all
  three forced probes (frontdoor, worker_general, ingest_long_context) return **504 at exactly the 45s
  queue budget** with explicit gate attribution:
  `error_detail="[ERROR: placement timeout role=frontdoor reason=placement_topology_overlap_timeout holders=[0, 2] after 45.0s]"`.
  The seam's fail-closed overlap exclusion is **live and correct**: the fleet layer avoids overlap by
  re-placement when a disjoint instance exists, and refuses (queues to timeout) when none exists. The
  standing smoke was restated with `--expectation {replacement|seam}` (default `replacement`,
  judging the observed placement; `CO-PLACEMENT` always a failure), 53 tests green.
- **SC19 write-side capture wired (EVL-47, 2026-08-23):** `contention_gate_capture.py` appends ONE
  request-keyed envelope per request (`contention_gate_capture.v1`: request_id, full `gate_decisions`
  list, admitted, waited_s, candidate_topology_idx), opt-in default OFF, never raises; strict vidya
  adapter registered. The 2026-08-13 compiled status ("observable, but no evidence exists yet")
  advances to **capture wired, awaiting the first record** — the first tuple is still pending
  (orchestrator API down at wiring, capture default OFF).

#### X-MAS current runtime is SHADOW, not enforce — correction to the 2026-07-04 compiled text

The 2026-07-04/05 compile on this page records "X-MAS is now ENFORCING in production". The
[handoff's current-runtime correction](../handoffs/active/routing-program.md#track-x-mas-text-routing) (verified
2026-07-29) states the current `classifier_config.yaml` has **`xmas_routing.mode: shadow`**: the
enforce was rolled back 2026-07-16 (worker-alias recalibration; a fresh function-axis
speed/quality revalidation is required before re-enable), the newest X-MAS A/B artifact is
2026-07-03, and no post-enable enforcement telemetry exists to monitor. The read-only Fable5 report
is additionally blocked by a runtime-facts circular import, so it cannot certify the live path until
repaired. The 2026-07-04 cutover text remains historically accurate; **the live routing layer is
shadow today**, and the enforce-monitoring checkbox stays open until a verified enforce interval has
live records.

#### NIB2-57a: routing consumers stop reading fabricated throughput

`bilinear_scorer` dropped its fabricated `10.0` tps default (tps_known mask, `MODEL_FEATURE_DIM`
7→8); a shared `ResolvedTps`/`resolve_tps_prior()` now backs the MCP tools, `--list-roles` and the
stack summary; `train_graph_router` warns on unmeasured fleet tps. Measured behavior byte-identical
otherwise — the fix removes a route-scoring input that asserted unmeasured throughput as fact.

#### Source References (2026-08-25)

- [shape-keyed-contention-gating.md](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating) — OP-21 re-bench + demotion, marker-polarity REFUSE, matrix-truncation + host-health fixes, the seam verification with its 45s/1.4s control, and the restated standing smoke.
- [progress 2026-08-23.md](../progress/2026-08/2026-08-23.md) — RTG-35 execution + disposition + reload, EVL-47 SC19 wiring, NIB2-57a surface audit.
- [x-mas-text-routing.md](../handoffs/active/routing-program.md#track-x-mas-text-routing) — the current-runtime correction (shadow mode, no enforce telemetry, Fable5 circular import).
- [progress 2026-07-16.md](../progress/2026-07/2026-07-16.md) — the shadow-only rollback record (worker aliases recalibrated to 38.46 t/s; enforce disabled pending fresh table validation).
- [routing-and-optimization-index.md](../handoffs/active/routing-and-optimization-index.md) — RTG-35/RTG-38 re-pointed rows.

### Compiled Update — 2026-08-16: the harness a request runs through is a routing dimension — and the number everyone quotes says the opposite of what it looks like

**Confidence: external for every magnitude below (an unrefereed preprint, dive-verified against the
primary source); verified for the record it was filed under and for the correction. No EPYC
measurement exists on this axis, and none is proposed — the entry is filed record-only, no task, no
build.**

`intake-1140` (HarnessOpt-Bench, arXiv 2608.06301v1, Scale AI) was ingested and dived in one
Stage-2b pass on 2026-08-15. It reaches this page because a plausible misreading of it would push
routing work in the wrong direction — and the misreading was made once already, during intake.

**The trap.** The paper's headline is that *model choice has a larger effect than coding-harness
choice* — `0.142` vs `0.079` mean gain movement, about `1.8×`. That statement is confirmed as
written and is **not a routing result**. The harness varied in that contrast is the **optimizer's own
coding agent** (Claude Code / opencode / codex / kimi-cli), not the harness being optimized. Citing
it as "model > harness" for routing purposes inverts it.

**The target axis — the one our routing work actually cares about.** The same paper's Table 3 is a
controlled swap in which the harness is the only variable (same dataset, partition, rounds and
target model), and it carries the largest effects anywhere in the paper:

| task | stock harness A | stock harness B |
|---|---|---|
| OfficeQA | 0.341 | 0.734 |
| BrowseComp-Plus | 0.462 | 0.701 |
| Terminal-Bench | 0.241 | 0.607 |
| GAIA | 0.000 | 0.508 |

Converting those to normalized gain and comparing them against the best of **111** frontier-optimizer
runs is an arithmetic **our dive performed and the paper never states**: on that comparison the best
off-the-shelf harness is *statistically unresolved* from the best optimizer run on three of four
tasks, and beats every optimizer on Terminal-Bench by about **3.6 resolution bands**. "Bands" is the
paper's own unit — it publishes a per-suite noise floor (score the same candidate twice on the same
cases, carry the median discrepancy to the K=3 scale) with the reading rule that *a difference
smaller than its own column band is not a difference*, and it uses that rule to refuse rankings it
cannot support.

**The citable implication is therefore the opposite of the headline**: harness/scaffold selection is
worth about as much as an entire frontier-model optimization campaign, which makes *which harness a
request runs through* a first-class routing dimension rather than a fixed substrate. Cite
`intake-1140#record`; never cite this entry as "model > harness".

**Credibility discipline for anyone reusing this.** The entry is an unrefereed nine-day-old preprint
at credibility `3/6`; it does **not** inherit the ICML-2026 main-conference acceptance of its sibling
`intake-1134` (VeRO, `5/6`), and it does not supersede it — it builds on VeRO's execution
environment and calls itself complementary. The paper also pre-empts the Table 3 comparison in its
own caption by describing the stock columns as *context rather than a reference*, which is defensible
for its research question and evasive against the framing above; the dive records that as a disclosure,
not as a reason to soften the finding.

#### The same discipline, applied to our own model-arm surface

The parallel structure in our stack is the GPU candidate surface
(`/mnt/raid0/llm/tmp/claude-artifacts/np_context_v8_decision.html`), which acquired a new "Stock 27B"
arm — Qwen3.8-27B — on 2026-08-15. Two rules that surface enforces are worth restating here, because
a router integration is one of its readers:

- **The surface is presentation, not evidence authority.** Authority stays with the research bundles
  (`epyc-inference-research/artifacts/np_context_study_v8_20260727/`, plus the v7 study for v7 rows);
  the artifact re-labels the kernel era rather than silently re-collecting.
- **A declined measurement must be labelled as declined, not left blank.** The operator declined the
  Qwen3.8→Qwen3.6 coding comparison on 2026-08-14, so the coding-ladder cell ships as
  `operator-declined — deferred` rather than empty — a blank cell would read as *unmeasured* to any
  consumer choosing between arms. When that ladder is eventually run it is the same recipe already in
  the surface (LCB-hard n=53 / BCB-hard n=90 / SWE-40 n=40) and slots into the same row.

Routing consequence of the swap itself (staged, not yet applied): Qwen3.8-27B replaces
Qwen3.6-27B-MTP-Q8_0 as the primary model for **`architect_general` + `coder_escalation`**, both
served from the single `:8083` MI210 process. The registry swap is the one remaining unchecked step;
serving detail is compiled in [Inference Serving](inference-serving.md).

#### Source References (2026-08-16 harness-as-routing-dimension)

- [`routing-intelligence.md`](../handoffs/active/routing-program.md#track-routing-intelligence) — §*Research Intake Update
  — 2026-08-15*: the record-only filing, the optimizer-agent-vs-target-harness correction, the Table 3
  figures, and the `intake-1140#record` citation form.
- [intake-1140](https://arxiv.org/abs/2608.06301) HarnessOpt-Bench (Scale AI) — `dive_corrections`
  2026-08-15 Stage-2b combined ingest+dive: credibility `3/6`, the published noise-floor convention
  and its reading rule, the 111-run normalized-gain comparison, and the explicit warning that this
  entry does not inherit `intake-1134`'s venue credit.
- [`gpu-candidates-surface-qwen38-update.md`](../handoffs/active/model-evaluation-queue.md#track-gpu-candidates-surface-qwen38-update)
  — the presentation-vs-evidence-authority split, the era-labelling rule, and the
  `operator-declined — deferred` cell convention.
- [`qwen38-27b-replace-qwen36.md`](../handoffs/completed/mi210-serving-program.md#track-qwen38-27b-replace-qwen36) — which roles the
  new arm serves, and the declined quality gate that made the labelling rule load-bearing.

### Compiled Update — 2026-08-13: contention decisions are now observable, but no evidence exists yet

**Confidence: verified for cherry-pick identity and focused tests; prospective for measurement.** The
A14 `ChatResponse.contention_gate` change landed locally on orchestrator `main` as `c61b8184`. An
independent audit confirmed the cherry-pick has the same stable patch-id and six-file `+299/-0` diff
as source `a7d7bdb6`; the merge gate classifies it autonomous, and the focused current-main
gate/contention/chat suite passes (`118` tests).

This closes the observability implementation, not the measurement. A request may produce multiple
candidate decisions, so the evidence locator must key on the request rather than counting each
decision as an independent witness. The orchestrator API has not served this local commit and the
producer-written Vidya adapter has emitted no tuple. The write-side capture task therefore remains
open until the first real record proves the path; the audit did not push orchestrator code or reload
the service.

#### Source References (2026-08-13 A14 audit)

- [`shape-keyed-contention-gating.md`](../handoffs/active/numa-placement-and-contention.md#track-shape-keyed-contention-gating) — landed
  bridge state and remaining routing-smoke residuals.
- [`vidya-belief-substrate-program.md`](../handoffs/active/vidya-belief-substrate-program.md) — SC19
  write-side capture contract and request-level locator rule.
- [`progress/2026-08/2026-08-13-mainB.md`](../progress/2026-08/2026-08-13-mainB.md) and
  [`progress/2026-08/2026-08-13-auditor.md`](../progress/2026-08/2026-08-13-auditor.md) — landing
  record and independent patch/test verification.

### Compiled Update — 2026-08-12 (second pass): the same defect was repairable in one subsystem and permanently unrepairable in the other, and only provenance decided which

An eval scoring bug wrote infrastructure failures into the learned router as quality signal —
`success_reward(False)` for an HTTP 400, a timeout, an unparseable body, an empty reply. A capacity
fact was recorded as a permanent verdict about a role's competence. The write path is now fixed at
both producers.

**The durable lesson is not the bug. It is that the same bug produced two opposite answers to "can we
undo it?", in one system, on the same day.**

- **Seeding path — unrepairable, provably.** Infra-sourced `False` and wrong-answer `False` are
  byte-identical everywhere they are stored, for three independent reasons: the injected reward context
  carried no disposition field, `source` was discarded at write time, and the update branch rewrote
  `q_value` without recomputing `outcome`. There is no predicate that separates them, so there is no
  purge — and any proxy (`tokens_generated == 0`) destroys genuine negative signal to remove neutral
  noise. **K is uncomputable. Not small — unknown.**
- **Live-serving path — repairable.** The `work.answer` payload survived and carries a structural
  `[ERROR: …]` banner. 260 of 11,918 failure records resolve to 580 distinct rows, of which **565 are
  classifiable and were sitting below the retrieval floor**. A dry-run of `(memory_id, current_q,
  proposed_q, evidence)` makes the repair executable and reversible without touching the store.

Same defect, same day, same codebase. The only difference is whether anyone wrote down *why* a value
was written at the moment it was written. **Wiring provenance on the write side is cheap and permanent;
reconstructing it on the read side is impossible** — not expensive, impossible.

Two corollaries worth carrying:

- **Arithmetic can make a scary defect inert, and you have to check rather than assume.** On the seeding
  path `initial_q = 0.5 + reward*0.5`, so a poisoned `0.0` lands at exactly **0.5 — neutral**. Those rows
  never outrank anything; the effect is a push toward the rule-based fallback, a conservative failure.
  On the live path the same class used `failure_reward = -0.5` → `initial_q = 0.25`, **below the 0.3
  retrieval floor**, so a transient backend blip *evicted the memory entirely*. Identical framing,
  opposite blast radius, decided by two constants.
- **A substring classifier does not merely miss infra failures — it invents them.** The legacy fallback
  flagged 23 tasks as infrastructure purely because `"1.503s"` contains `"503"`, and every one of its
  live-journal hits was that. Classify structurally (transport reason, provenance class, HTTP status,
  in-band banner); keep substrings as a last resort you expect to be wrong in both directions.

Sources: `handoffs/active/autopilot-program.md`; epyc-orchestrator `2f41c3ad`,
`5d494c2d`, `ba11d8b0`; `artifacts/audit/memrl_live_serving_infra_reward_dryrun_20260812.json`.

### Compiled Update — 2026-08-12: the leak moved from format to field, and the gate that should have caught it was measuring the wrong string

**Confidence: verified** — row counts are live store queries; the gate defect is a code-level finding with a test-count delta.

#### The premise was stale, and the real defect is one field

The standing diagnosis of the episodic embedding-index leak — *the index mixes three or more text conventions* — is **no longer true**. A 2026-08-09 reseed had already rebuilt the store at **63,786 / 63,786 rows** under one canonical builder. The leak that remains is not a **format**, it is a **field value**: `context.priority` takes exactly two values store-wide — `interactive` on **34,938** rows and absent on **29,081** — and that split reproduces the writer paths at **99.973% purity**. The field is *unobserved*: it comes from a hardcoded default, so it carries no task signal at all while acting as a near-perfect writer fingerprint. Roughly 45% of the corpus is queried with a value most rows lack.

**Decision: drop `priority` from the embedded text; keep `task_type`.** Partitioning by writer path was explicitly **rejected** on five counts — it preserves the defect, costs the 29,081-row corpus reach, has unproven de-confounding value, breaks as a post-filter under global KNN, and is structurally expensive. The generalisable form is worth carrying: **a field that is defaulted rather than observed is not a feature, it is a provenance stamp**, and embedding it teaches the index to retrieve by writer.

#### The integrity gate was comparing against a string nobody embedded

The reason this survived a standing check is the sharper finding. `check_episodic_integrity.py` — the gate protecting a 0.90 similarity floor — built its comparison string **by hand**, and the hand-built string omitted the `priority:` segment. So on **54.6% of rows** the "decisive" check compared the stored vector against a string that was never the input to any embedding, silently burning margin against its own floor. The repair is to call the real publish function rather than reconstruct its output.

This is the routing-plane instance of the verification-failure class catalogued this week: *a check can be sound in form and still be about the wrong object*. A gate that reconstructs its target instead of invoking the producer is testing its own reconstruction.

Two residuals are explicitly **not fixed**: no live write site yet produces the canonical vector (reseed and drift diverge by construction, the serializer differing three ways from the canonical builder), and two live writers still hardcode foreign conventions.

#### A routing-adjacent scoring collapse: one branch swallowing four modes

The eval fan-out's NUMA handling checked for `stack_numa_mode == "quarter"` and let **`full`, `both`, unset, and typos** all fall through one branch — so every non-quarter mode was scored as if it were the same thing. The corrected valid set is `{full, quarter, both}`; note `half` is **not** a NUMA mode at all but a `cpu_shape_class`, which is exactly the kind of adjacent-vocabulary confusion that makes a fallthrough look reasonable while writing. Fixed with 29 tests and mutation-checked.

Alongside it, a related classifier repair that matters for any reward signal derived from evals: a substring-match failure classifier was **fail-open**, so HTTP-400s and unreachable endpoints — including an empty-string read timeout — were scored `WRONG` and fed `success_reward(False)` into the MemRL learned router. **An unreachable endpoint is INFRA-FAILED, never WRONG.** Failures are now classified structurally.

#### A metric whose name overstates what it counts

A contention metric surfaced on the dashboard counts *"N-way fired, non-ALLOW"*, while its name and tooltip read as *"N-way was the binding constraint"*. Those are different populations, and the render-layer fix that made the number visible did not fix the label. Recorded here so the figure is not read as a binding-constraint count.

#### Source References (2026-08-12)

- [`learned-routing-controller.md`](../handoffs/active/routing-program.md#track-learned-routing-controller) — the EPD-3 decision, the rejected partition-by-writer alternative, the integrity-gate defect, and the two open write-site residuals.
- [`autopilot-continuous-optimization.md`](../handoffs/active/autopilot-program.md) — the NUMA fan-out collapse, the fail-open failure classifier, and the contention-metric label finding.
- [`progress/2026-08/2026-08-12.md`](../progress/2026-08/2026-08-12.md) — the B5/EPD-3 premise falsification in session context.

### Compiled Update — 2026-09-25: Bounded Decision Models

#### Architecture boundary

When the caller already knows the answer set, token-by-token generation is optional. A model can score the closed set directly, making out-of-schema output structurally impossible and often reducing inference work. This guarantee covers the output type, not correctness: the model can still put high probability on the wrong offered option, especially after a domain, schema, vocabulary, or cardinality shift.

The host must own candidate construction, option identifiers, freshness checks, authorization, execution, fallback, and outcome recording. The selector returns a typed choice or abstention. Confidence changes routing policy but never grants permission. For changing tool or provider catalogs, the host must revalidate the stored action against current state immediately before dispatch.

The research set exposes several implementation families: encoder decision heads, constrained scoring with pretrained decoders, joint schema decoders, and contrastive state-action encoders with cached candidate embeddings. Their useful comparison is end-to-end task quality, calibration, abstention, robustness, latency, and total task cost on the same candidate sets. In-domain accuracy alone cannot establish a general decision engine.

#### Current empirical boundary

The frozen 510-pair JEV-as-a-Judge replay reached 92.5% versus 93.1% for GPT-6 Astra and estimated 56.8% of its fallback fees. This was an offline simulation without live sequential latency. Promotion therefore depends on a live shadow arm and per-row receipts, followed by robustness tests for option order, distribution shift, incomplete menus, and stale candidates.

#### Source References

- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane)
- [Decision-aware routing](../handoffs/active/routing-program.md)
- [Canonical judge-suite revamp](../handoffs/active/benchmark-suites.md)
- [Harness selection and integration](../handoffs/active/harness-program.md#track-harness-selection-and-integration)
- [Eval Tower verification](../handoffs/active/eval-tower-program.md)

**Confidence:** verified for the offline replay record and host-side repository contracts; inferred for vendor architecture and performance claims that lack independent live reproduction.

### Compiled Update — 2026-09-25: The Smallest Typed-Decision Path to a Live Decision

The next comparison starts with a hosted-independent EPYC fixture built from existing judge records plus
targeted stress cases. It freezes row provenance, labels, scorer, calibration/evaluation split, expected
outputs, and failures. The shared screen compares the incumbent constrained readout with one available
compact local backend; hosted Jev joins only when the receipt can bind its resolved model identity.

If that fixture clears predeclared quality, calibration, and operations thresholds, the hosted arm moves
to sequential shadow while the incumbent remains authoritative. The shadow measures actual component and
wall-clock latency, queueing, fallback behavior, billing, invalids, abstentions, calibration, and per-slice
quality. Only then can a later-time traffic window support an enforcement decision. The unavailable
published 510 rows and absent live latency cannot serve as EPYC's baseline.

#### Source References

- [Canonical judge-suite revamp](../handoffs/active/benchmark-suites.md) — CJ-15 local fixture and CJ-16 live shadow.
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-23 shared backend screen.
- [Decision-aware routing](../handoffs/active/routing-program.md) — URE-2a observe-only activation gate.
- [Eval Tower verification](../handoffs/active/eval-tower-program.md) — minimum execution controls and promotion grammar.

**Confidence:** verified as the current execution plan; model quality and economics remain unmeasured locally.

### Compiled Update — 2026-09-26: What the Live Routing Path Actually Does

A code and live-process audit (orchestrator main `744cf697`) found that the live `/chat` path differs from
several standing descriptions:

- **Episodic memory is queried on every routed request, and only for routing.** A routed request makes about
  three to four embed+KNN lookups: role priors (`ClassificationRetriever`), the route (`HybridRouter.route`),
  the mode (`route_with_mode`), and a post-answer review gate (`_should_review`, KNN over the *answer* text).
  None is timed, so the "<1 ms MLP / 10-50 ms KNN" figures are claims. Memory has never been A/B-tested
  against a memory-off arm.
- **The learned MLP is off.** `routing_classifier` defaults off; the current retrain is 81.0% val acc and
  STAGED. `ORCHESTRATOR_FRONTDOOR_VERIFIER_GATE=1` is set live but inert, because the verifier runs only in
  the classifier path.
- **Several branches are dead in practice.** The store holds 0 `classification` memories, so the
  classification retriever always falls back to keywords. The failure-graph veto is a no-op without kuzu
  (NIB2-78b ruled not to install it). `recall()` reads only 728 seed exploration rows, and nothing writes
  new ones. Write-back is dominated by smoke prompts ("What is 17 * 3?": 8,641 updates).
- **Prompt and graph gaps.** The `## Routing Intelligence` prompt section is added only on turn 0 of the
  streaming paths, never on the graph path. The escalation map ends at `architect_critic`, which the graph
  cannot reach, because it is missing from `_ROLE_TO_NODE`.
- **Typed routing is to be tried as advice, not as an enforcer.** As an enforcer it measured about 1pp
  worse (TD-10). The operator's direction is an A/B of a hint versus no hint, measuring the override rate and
  whether overrides help. The typed-decision speed figure is now marked contested: 11.98x at n=1, 9.60x at
  n=4, below the 10x bar (TD-1d.0).

The follow-ups are filed as RI-16..RI-21 (RI-16, per-stage routing latency, is the priority), M-12k and
M-20..M-22, LRC-1/LRC-2, and TD-28.

#### Source References

- [Routing intelligence handoff](../handoffs/active/routing-program.md#track-routing-intelligence) — RI-16..RI-21.
- [Episodic memory integrity](../handoffs/active/memory-program.md) — M-12k, M-20..M-22.
- [Learned routing controller](../handoffs/active/routing-program.md#track-learned-routing-controller) — LRC-1, LRC-2; 64,396 live routing rows.
- [Typed decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) — TD-10, TD-1d.0, TD-28.
- [Non-inference backlog](../handoffs/active/engineering-hygiene-backlog.md) — NIB2-78c (veto no-op re-verified).

**Confidence:** verified against code at `744cf697` and live process state on 2026-09-26; the latency and
quality effects are unmeasured.


### Compiled Update — 2026-09-26: Selection Gets a Latency Term Only Through a Pre-Registered Load Sweep

**Confidence: verified** for the code facts and the plan structure (orch `fb7871ea`, live argv read 2026-09-26); **inferred** for any latency gain, since nothing has been measured yet.

Role selection has no latency or load term today. Its only cost input is historical elapsed time from episodic memory (`retriever.py:46-57`), and `baseline_tps_by_role` is used only on the reward side. The orchestration prior-art intake found that the published gain comes from pricing latency across tiers, and that a static per-tier prior did as well as a learned live estimate (intake-1796#02). The regime the literature leaves open is ours: one instance, TTFT-bound, with the preferred tier saturated (intake-1798#05, intake-1797#04). Three tasks follow, and none of them changes live routing until the third one decides:

- **DAR-LAT-1: one wait estimator.** A `SlotCapacity` snapshot plus `expected_wait_s(role, priority)`, built on the existing admission ledger (queued, running and limit from `AdmissionController`; KV fill from the existing `/slots` reader). The wait is dead-reckoned from dispatch start and predicted length. It adds no new poller and no `/metrics` dependency. The harness Retry-After work (HS-OD-9) consumes this estimator and does not build its own.
- **DAR-LAT-2: a latency prior and a saturation guard, landed at weight 0.** The term is `score −= λ_lat·(T̂+W)/T_ref` in `HybridRouter._apply_priors`, with λ_lat=0 (byte-identical output, pinned by a test). When an input is missing, the term is 0 and a penalty flag is set. Each prior row is keyed by (role, device, topology_hash). A row whose topology hash does not match the live stack contributes 0 and sets `prior_stale`, so a prior measured on CPU cannot price a role that is now GPU-resident (intake-1815#6).
- **DAR-LAT-3: the only path to a live change.** A load-sweep A/B on Qwen3.8-Flash-Next (`architect_critic` :8074, `-np 1`), with `architect_general` (:8083, MI210) as the divert target.
  - Arms: A0 is the incumbent, A1 adds the static prior and guard, A2 adds a live `/slots` term on top of A1.
  - A2 is adopted only if all of these hold: its TTFT-SLO attainment beats A1 by more than a floor F (derived from 24 A1/A1 pairs) at two or more saturating ρ; the result reproduces in a holdout window at least 24 h later; and quality is non-inferior. Otherwise the result is recorded as BOUNDED-NULL-1.
  - The claim grade comes from P-SERVE-SEL-1. The operator ratified it on 2026-09-26, and it **landed the same evening** (root `3573028b`: annex in `measurement/protocols/quality-eval.md`, a MEASUREMENT.md row and a §5 receipt). The interactive wrapper needs a real TTY, so its inner review, apply and verify steps were run directly at the operator's instruction, and `--verify` passed. The A/B is now decision-grade once its manifest records the protocol id.
- **The pre-run gate fails today because of recipe drift.** Live :8074 runs `-t 96`, but the registry and the codified recipe both say 48 (`THREADS = 48  # NOT 96: the served decode optimum`). The likely source is `threads: 96` in the stack template. The live `n_ctx` (262144) also differs from the recipe's validated 8192. Only a signed stack-change can reconcile the two. That package is now a task, DAR-LAT-3h. It must choose between aligning serving to the recipe and re-deriving the recipe for the 96-thread shape, and state CPU co-tenancy with speech as a known cost of `-t 96`.

**Declined.**
- An HW-Router-style learned live latency predictor, and an SFS engine-snapshot simulator. Neither was compared against a static prior, and SFS needs a forked server, which the frozen kernel rules out (intake-1797#04, intake-1798#06). This reopens only if A2 wins.
- A RouterWise-style joint placement-and-routing optimizer. Its own fixed allocation rule nearly matches its searched setup in most cells, and that comparison uses predicted scores, not measured ones (intake-1815#4).

**Two cautions for the learned controller.**
- The MLP fast path returns before the selection score is computed. Enabling `routing_classifier` therefore requires applying the saturation guard as a post-check first.
- Role agreement is the wrong rollout metric on its own. In EvoHarnessBench's delegation study, specialist-selection precision stayed near 90%, yet 78–86% of the trials that reached every required specialist still failed their verifier (intake-1821#7).

#### Source References
- [Decision-aware routing](../handoffs/active/routing-program.md) — DAR-LAT-1/2/3, the pre-registration and the gate, including the :8074 thread drift.
- [Learned routing controller](../handoffs/active/routing-program.md#track-learned-routing-controller) — the C1-A4 declines, the fast-path precondition, the evaluation caution.
- [Heterogeneous slot fabric residency](../handoffs/active/kv-cache-program.md#track-heterogeneous-slot-fabric-residency) — the RouterWise decline.
- [Orchestration prior-art Stage-3 plan](../docs/research-intake/orch-prior-art-stage3-plan-20260926.md) — P2 and P4-1, and R2 (one estimator owner).


### Compiled Update — 2026-09-27: the :8074 reconciliation package is signed and split; FA_SPLIT_KV becomes its own long-context decision

**Confidence: verified** for the package contents and the signature receipt; **no G1 outcome is recorded yet**, so which thread count the critic serves is still open.

- **DAR-LAT-3h v2 was signed on 2026-09-27** (receipt `RATIFY-DAR-LAT-3H-CRITIC-THREADS-20260926`, 04:57Z). The signature applies nothing by itself: gate G1 decides, and each outcome maps to a pre-built orchestrator + research lane pair and a critic-only reload. The operator split the package after the GGML_* env audit:
  - The launcher env fix that had silently dropped declared GGML env blocks since 2026-07-31 landed on its own as a quiet correction (orch `5fd6bbdb`, derived regen `cfd77e6d`), with a recurrence guard.
  - **Threads and the THP shim are independent G1 factors.** Five arms at 3 clean launches each (L live `-t 96`; T96/T96N; T48/T48N, where N adds `GGML_NOHUGEPAGE_PROCESS=1`). The primary is the mean per-launch median request wall time, which is the critic's region-lock hold time, with non-inferiority at wall ≤1.03×, TTFT ≤1.10× and coherence ≥ ref−1. 48 threads is chosen only if T48≈T96 **and** T48N≈T96N; the shim only if it cuts wall by ≥2% at no TTFT or coherence cost. The mechanism check reads `THP_enabled` from `/proc/<pid>/status`, and a launch whose reading is wrong is re-queued. If `GGML_FUSED_DECODE_OFF` turns out not to be inert under MTP, the result is INVALID-PREMISE and nothing is applied.
  - The package states the reason for a gate rather than a pick: **no served 48-vs-96 comparison exists for this model on any kernel.** The recipe's "48 is the served decode optimum" rests on one pre-BIOS bare llama-bench window, and other windows favoured t64. The claim is corrected in the recipe module and the master registry.
- **DAR-LAT-3i: `GGML_FA_SPLIT_KV=0` was split out as its own decision.** It changes numerics (a row-exact reduction order for 1-row decode vs n-row MTP verify), and it risks long-context speed because single-row decode loses KV-axis parallelism. The critic serves `n_ctx` 262144, while G1 exercises only prompts of about 4k tokens. It needs, on v10 at the served argv as launch-unit arms under a region claim: a long-context decode arm (at least 64k and 128k plus the deepest the host fits, with TTFT), a numerics check (greedy agreement, first-divergence position, MTP acceptance α), and per-suite quality non-inferiority on the DAR-LAT-3a item sets. It is adopted only if it is non-inferior at every depth, as its own `stack-change` package. It does not block DAR-LAT-3g.

#### Source References

- [Decision-aware routing](../handoffs/active/routing-program.md) — DAR-LAT-3h (the task) and DAR-LAT-3i.
- [DAR-LAT-3h stack-change package v2](../artifacts/operator/stack-change-dar-lat-3h-20260926/PACKAGE.md) — the split, the live-vs-recipe table, the 48-vs-96 evidence grades.
- [DAR-LAT-3h signature receipt](../artifacts/operator/receipts/RATIFY-DAR-LAT-3H-CRITIC-THREADS-20260926.json) — signed gates G1/G2/G3, outcome→lane map, scope exclusions.


### Compiled Update — 2026-09-27 (late): G1 chose 96 threads, then selection work froze behind the thesis

**Confidence: verified** for the G1 outcome (15/15 clean launches, 3 per arm, one window) and for the freeze markers; the W3 co-run numbers are n = 3 with no floor.

- **DAR-LAT-3h G1: outcome T96, recorded only, nothing applied.** Run 2026-09-27 ~17:41–18:57Z on experiment port `:18074`, live `:8074` untouched; coherence equal across arms (20/24 on W1, the same 4 prompts).
  - Premise holds: T96 vs live L, wall 0.988×, TTFT 0.950× (`GGML_FUSED_DECODE_OFF` is inert under MTP).
  - 48-thread parity fails: T48 vs T96 1.0385× wall / 1.055× TTFT; T48N vs T96N 1.032× / 1.068× (bar ≤ 1.03×). W2 (a ~4k critique prompt) gives larger deficits, 1.053× / 1.113×.
  - THP shim not adopted: T96N vs T96 wall 1.009× (bar ≤ 0.98×). `GGML_NOHUGEPAGE_PROCESS` is settled as no gain on v10 at the served shape.
  - W3, reported only: a frontdoor request co-running with the critic's decode takes 3.3× its solo wall at 96 threads and 2.9× at 48.
  - Consequences: the 2026-09-22 C3 ruling (`NUMA_FULL_T48`, "48 is the served decode optimum") is superseded; the live `-t 96` stays; the `lane/dar-lat-3h-v2-*` outcome lanes are not merged. The research recipe text still says 48 because its correcting lane was not merged, so when `recipe:` becomes load-bearing it must derive 96 (SSU-F11).
- **DAR-LAT, LRC-1/2 and TD-28 are frozen (narrowed plan).** DAR-LAT-1/2/3/3a/3g/3b/3c and 3i carry `❄ FROZEN 2026-09-27` and resume only once UFH-13 shows that selection under load matters. LRC-1 (retraining the routing MLP on autopilot data) tunes a component before the thesis says routing is where the value is; LRC-2's flag is inert (classifier path off), so it costs nothing while frozen. TD-28 (typed routing as advice) waits for v11 native scoring **and** a thesis verdict.
- **Escalation plumbing the thesis needed.** `/v1` never escalated in either tool mode (orch `openai_compat.py:595-596`), and `x_max_escalation` was recorded but not enforced. TE-1 added a default-off `v1_escalation` flag and a per-request `x_escalation` key (`auto | off | architect_general`) with escalation telemetry; escalation is opt-in, so a request without the key is unchanged (orch `9959e8db`, `280059cc`).
- **Role swap scope matters for where escalation lands.** Only `architect_general` moves to Flash-Next; `coder_escalation` and `ingest_long_context` stay on the 27B, and reviews stay on the 27B (`architect_critic`). Frontdoor's existing escalation hop is `CODER_ESCALATION`, so after the swap that hop would land on the 27B: A2 must target `architect_general` explicitly, and review calls do not count toward consultant device-seconds.
- **SSU-F17: bind roles to server ids, not to other roles.** `server_mode.<key>` is both a role name and a process declaration, so moving one role label meant re-pointing every alias across about 8 restated surfaces (ARCHSWAP did exactly that). The fix keys servers by model instance and binds every role to a server id, so a swap is a two-line change. It is a registry-schema change, sequenced after UFH-13's verdict.

#### Source References

- [Decision-aware routing](../handoffs/active/routing-program.md) — DAR-LAT-3h ✅ outcome and the per-box freeze markers.
- [DAR-LAT-3h RESULT](../artifacts/operator/stack-change-dar-lat-3h-20260926/RESULT.md) — tables, W2 reading, the do-not-merge note.
- [2026-09-27 orch-design progress](../progress/2026-09/2026-09-27-orch-design.md) — G1 tables and the decision.
- [Thesis experiment handoff](../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md) — TE-1, TE-2, the swap scope.
- [Learned routing controller](../handoffs/active/routing-program.md#track-learned-routing-controller) and [typed-decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) — LRC-1/2 and TD-28 freezes.
- [Model-stack single-source pipeline](../handoffs/active/stack-lifecycle-program.md#track-model-stack-single-source-update-pipeline) — SSU-F17 and the superseded 48-thread claim.

### Compiled Update — 2026-09-29: the 27B's review gate never returned a verdict; moving thinking-on roles to the chat lane fixed it, and the thesis parked on an untrained router

**Confidence: verified** for the ARCHSWAP bring-up and serving proofs, the RI-22 mechanism (code reading plus a live A/B), RI-23/RI-23a landing and the 15:04Z proof; the RI-23b latencies and token counts are **n = 1 per probe** and give a direction only. The UFH-13 park, the replaced unfreeze trigger and the TD-11 consolidation are **operator rulings**, not measurements.

- **The architect role swap is live (ARCHSWAP, signed from a terminal 2026-09-28 02:52Z, receipt `RATIFY-ARCHSWAP-20260927`, OP-68).** Flash-Next serves `architect_general` on `:8074`; the 27B serves `architect_critic`, `coder_escalation` and `ingest_long_context` on `:8083`. Review and plan decomposition stay on the 27B through `DEFAULT_REVIEWER_ROLE` and a new `DEFAULT_PLANNER_ROLE = architect_critic`. `v1_escalation` joined production's feature wave (orch `6d024ced`) and stays opt-in per request (`x_escalation`), so a request without the key is unchanged.
  - RI-21 closed by the swap, not by a node: `_ESCALATION_MAP` now ends at the terminal `architect_general` (`ArchitectNode`), so the map and the graph agree; the critic is reachable only by direct request and `critique_plan`, deliberately.
  - Serving proofs: P1 escalation reaches `:8074`; P2/P3 all three 27B roles answer from `:8083` with the right `api_role`; P4 URL snapshot 19/19. B2 relaunched `:8083` on v10 `ffc1bac82` (2026-09-29). **Still open:** `:8074` carries the `architect_critic` slot dir, so both servers point at one slot dir until its own relaunch, and the A-3 frontdoor-scout claim sample (scouts now hold the claim for a whole stage, budget up to 240 s) was never taken.
- **RI-22: the post-answer review gate on the 27B was a silent no-op, before and after the swap.** A role reaches chat-completions only if it is jinja AND `enable_thinking is False`, so every thinking-on 27B role spoke raw `/completion`, where `chat_template_kwargs` are never sent. The verdict prompt went out untemplated, thinking on, with the critic's own suffix appended; the reply began with `<think>`, and every caller acts only on `startswith("WRONG")`, so every answer passed. The inference tap holds no "Judge this answer" prompt from 2026-08-24 to 2026-09-28. Rule taken: an unparseable verdict is now recorded as `unavailable`, never as a pass, so a dead gate is visible.
- **RI-23 (OP-69, option a): thinking-on roles move to `/v1/chat/completions`**, so the GGUF template and per-role kwargs apply and `reasoning_content` is passed through. Landed as orch `e0787feb` behind `thinking_roles_chat_lane`, enabled in production at `a504ba28`, API-only reload. Option (b), central templating on `/completion`, was cheaper but would have left `enable_thinking` and `reasoning_effort` unsettable for these roles.
  - RI-23b A/B (2026-09-29 07:06Z, `:8083` idle, flag toggled in-process): review verdicts OFF hit the 80-token limit inside `<think>` and **never parsed (0/2)**; ON returned `OK` in 1 token and `WRONG: ...` in 37, **both correct (2/2)**. Graph REPL turn 6.94 s / 158 tok → 4.78 s / 68 tok, `FINAL()` parsed in both arms; ingest 11.68 s / 522 tok → 10.09 s / 865 tok with reasoning split server-side. The feared stop-string-inside-`<think>` hazard did not occur.
- **RI-23a: a registered kwarg on a lane that ignores it is a contradiction that looks like a decision.** `coder_escalation` was registered `enable_thinking: False` while the stack priors marked it thinking-on (inherited from its host), which is what routed it to `/completion` and made the False dead. It was reconciled to thinking-on under `RATIFY-RI23A-20260929` (root `05e13e75`) before the lane change made the registered value live; it was done under RI-23, not SSU-F17, because SSU-F17 is sequenced after UFH-13. The 15:04Z proof: all three 27B roles return a clean answer and a populated `reasoning_content`. RI-18 ("do reviewed answers improve") is unblocked because the gate now yields real verdicts.
- **UFH-13 is PARKED (operator, 2026-09-28): arm A2 would have tested an untrained router.** A2's escalation is driven by episodic-memory Q-values: 64,396 memories, the newest written 2026-09-24, all learned while `architect_general` was the 27B. A low G could not separate "routing does not help" from "routing has not learned this stack". The operator also ruled out a routing-independent A0-vs-A1 gap check (public benchmarks already answer it). Reopen trigger: an autopilot run has trained escalation on the swapped stack, which waits for the second MI210.
  - TE-reopen starts with a design review: under the review gate a WRONG verdict is rewritten by `worker_general`, not answered by the consultant, which makes G ≥ 0.75 structurally hard. A consultant-answers variant must be a new registration; the frozen rule is not edited.
  - Before any A2 or autopilot traffic to the 27B roles, check `:8083` KV headroom: DS41's two planner lanes (per-session cap 90,112 tokens, peaks 44k–76k) can hold about 180k of the 196,608-token `-kvu` pool, leaving about 16k.
- **Frozen items got a trigger that can fire (operator ruling Q2, 2026-09-29).** The old "UFH-13 verdict" triggers could not fire while UFH-13 is parked, which would have made every freeze silently permanent. All eight DAR-LAT boxes (including 3i), LRC-1/LRC-2, VB-TD-ADVICE and VB-SEL-LOADAB now resume on "autopilot has trained on the swapped stack AND UFH-13 re-opened"; TD-28 additionally needs the v11 promotion. Since the park the freeze binds only inference-bearing steps; design and documentation work may proceed, and the 2026-09-27 "point all work at the thesis" ranking no longer orders work.
- **TD-11 is the single typed-routing owner (operator ruling Q5).** RI-14 and LRC-TD-1 are folded into it, carrying their scope: agreement, calibration and wall time against the current classifier and against the BGE+MLP controller on the recorded corpus, never gating on uncalibrated confidence, with option-as-query as a second scoring arm beside native token logits. The "drop typed routing" clause is revisited after the swapped-stack autopilot run. RI-15's generation-side log-prob comparator is cross-linked to EV-CONF-2, which uses the same signal, so one spec-OFF capture serves both. The DAR handoff's closed scope moved verbatim to a completed sibling; nothing in it is new.

#### Source References

- [Routing intelligence handoff](../handoffs/active/routing-program.md#track-routing-intelligence) — RI-21 closure, the RI-22 mechanism and fix, RI-23 options and landing, the RI-23a reconciliation, the RI-23b table, RI-14 fold, RI-15 cross-link, RI-18 unblock.
- [Thesis experiment handoff](../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md) — the PARKED status and reasons, ARCHSWAP-1..5 and TE-reload, P1–P3 proofs, TE-reopen, the `:8083` KV-headroom check.
- [Typed-decision plane](../handoffs/active/routing-program.md#track-typed-decision-plane) — operator rulings Q1–Q5 (2026-09-29), TD-11 as single owner, the TD-28 trigger.
- [Decision-aware routing](../handoffs/active/routing-program.md) and its [completed sibling](../handoffs/completed/decision-aware-routing-completed-through-2026-09-27.md) — DAR-LAT trigger replacement; closed scope moved verbatim.
- [Learned routing controller](../handoffs/active/routing-program.md#track-learned-routing-controller) — LRC-TD-1 fold, LRC-1/2 trigger replacement.
- [2026-09-27 orch-design progress](../progress/2026-09/2026-09-27-orch-design.md) — TE-1 escalation hooks and telemetry, the ARCHSWAP amendment, the A-3 region-claim fix.
- [2026-09-28 orch-design progress](../progress/2026-09/2026-09-28-orch-design.md) — ARCHSWAP bring-up and the park decision.
- [2026-09-29 RI-23 live progress](../progress/2026-09/2026-09-29-workspace-8d-ri23-live.md) — RI-23/RI-23a landing and the 15:04Z serving proof.
- [2026-09-29 Jev-rulings progress](../progress/2026-09/2026-09-29-workspace-8d-jev-rulings.md) — the rulings and the duplicate-owner folds.
- [Current campaign](../handoffs/active/CURRENT-CAMPAIGN.md) — the 2026-09-28 posture: UFH-13 parked, infra-and-design direction until the second MI210.


### Compiled Update — 2026-10-03: routing costs ~0.6 s before generation, and the review gate is dropped

**Confidence: verified.** RI-16 comes from 30 live `/chat` requests read with the per-stage timers. RI-18 is a
pre-registered counterfactual with a frozen decision rule: 608 items, paired bootstrap CIs, a seeded tune/confirm
split. External-validity caveat: both of RI-18's strata are closed-form scored tasks, not open chat.

- **RI-16: routing latency on live `/chat`.** Timers landed as orch `78847544` and were deployed 2026-09-30 04:52Z.
  The sample is n=30, all on the chat path:

  | stage | p50 ms | p95 ms |
  |---|---|---|
  | priors | 156 | 275 |
  | route | 197 | 529 |
  | xmas | 26 | 96 |
  | factual_risk | 0.06 | 85 |
  | route_total | 542 | 1027 |
  | mode | 58 | 69 |
  | review_gate | 69 | 105 |
  | total | 622 | 1159 |

  - Routing costs about 0.6 s at p50 and 1.2 s at p95 before generation starts. That is the same order as typed
    routing's 590 ms native single-token median.
  - The docs' "<1 ms MLP / 10-50 ms KNN" figures do not describe the request path.
  - `priors` is the MemRL `ClassificationRetriever` path, which RI-19 found has 0 memories to retrieve. Removing it
    is worth about 156 ms p50 per request.
  - RI-24 targets `route` next: count the prompt embeddings per request and compute each one once.
  - Caveats: one session, and the GPU was busy with harness replays.
- **RI-18: the post-answer review gate.** The gate runs a KNN over the answer text; if `avg_q < 0.6`, the 27B gives a
  verdict and `worker_general` revises the answer.
  - **Design:** the review was forced on every item, using the production functions:
    - S1: the UFH-13 pilot pool, re-rendered to "justify briefly, then `Answer: <letter>`" (453 items);
    - S2: `olympiadbench_hard` (155 items).
  - **Three structural observations, made before the run:**
    - answers under 50 chars skip the gate, so it is inert on letter-only prompts;
    - `min_q_value=0.3` hides 16.5% of frontdoor routing memories (5,484 of 33,293) from the KNN;
    - the verdict prompt truncates the question to 300 chars, which hides the MC options on 86% of pilot-pool
      prompts.
- **Verdict: DROP. Pre-registered clause 1 fired, 2026-10-01 18:53Z.** The primary population is n = 579: 29 of the
  608 answers were HTTP errors.

  | Result | Value |
  |---|---|
  | π1 (review every eligible answer), full set | net −38.3 per 100 items, 95% CI [−42.7, −34.0] |
  | π1, answers fixed / broken | 12 fixed, 234 broken |
  | π1, accuracy | 72.2% → 33.9% |
  | π1, split B (confirm) | [−44.8, −32.4] |
  | Production gate πQ(0.6) | 0 eligible triggers, net 0 [0, 0]; untested under BOUNDED-NULL-1 |
  | t* (tuned on split A) | 0.30, a tie at net 0 |
  | AUROC of −avg_q for frontdoor-wrong | 0.558 [0.511, 0.607] |

  - Q carries a weak signal, but avg_q ≈ 1.0 on nearly every item, so no threshold below 0.95 selects anything.
  - **Mechanism.** The cap-300 reviewer flags most correct answers WRONG: sensitivity 0.94 / 0.91, specificity
    0.21 / 0.25 on A / B. The revision then breaks most of what it rewrites (break rate 0.70 / 0.75) and fixes few
    wrong answers (0.065 / 0.097).
  - **Cost.** Reviewing every answer adds 9.8 s of p50 latency (p95 52 s) and costs 6,545 CPU-s plus 3,488 GPU-s
    over 579 items, with no net fix.
  - **The secondary rule reads HOLD_CAP_300.** On split B the full-question prompt's sensitivity delta is −0.016
    [−0.098, 0.067], so `question_cap=1500` does not land.
  - **Power.** There are D = 246 discordant items, which resolves |net| down to about 7.6 per 100. The observed
    effect is five times that.
- **What follows from DROP.**
  - **RI-18c** removes the gate, the verdict and the revision from all five call sites (`repl_executor`,
    `direct_stage`, `stream_adapter`, `chat.py`, `v1_escalation`), plus `review_low_q_threshold`.
  - Production loses nothing. The gate never fires, and when review does run it is net-harmful. Every request saves
    the `review_gate` stage (69 ms p50).
  - The instrumentation (C1-C3, orch `08edc054`) goes with the gate. RI-18a/b and VB-REVIEW-GATE are declined.
  - After RI-18c lands, the thesis experiment's A2 arm has no review-gate trigger. Any registered A2 variant must name
    another escalation trigger.
- **The run was voided once, and redone.** On 2026-10-01 at 12:22Z the shared orchestrator clone was fast-forwarded
  while the `revise` segment ran in-process from it. The driver's integrity check voided all 90 revisions ("code_root
  commit drifted during the segment"). The redo pinned `--code-root` to a detached worktree at `08edc054`.
  - Rule: an in-process run pins its code root to a detached worktree at its commit, never to the shared clone.
  - Before the redo, an INTERIM `score` returned VOID (clause 0) with π1 at −36.8 [−41.5, −32.3]. It was not a
    verdict.

#### Source References

- [Routing intelligence](../handoffs/active/routing-program.md#track-routing-intelligence) — RI-16 table, RI-18 pre-registration, verdict block, RI-18a/b/c, RI-24.
- [Thesis experiment](../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md) — the TE-reopen note: A2 loses its review-gate trigger after RI-18c.
- [2026-10-01 workspace-8d progress](../progress/2026-10/2026-10-01-workspace-8d.md) — RI-16 reading, RI-18 status and void.
- [2026-09-30 progress](../progress/2026-09/2026-09-30.md) — RI-18 design approval (Q1-Q3) and the structural observations.
- [2026-10-03 workspace-ec progress](../progress/2026-10/2026-10-03-workspace-ec.md) — the scored verdict and its derived actions.
- [Incident log](../docs/reference/agent-config/INCIDENT_LOG.md) — INC-20261001-shared-clone-drift-voided-ri18-revise.
- [Vidya belief-substrate program](../handoffs/active/vidya-belief-substrate-program.md) — VB-RI18 sidecar and VB-RI18a gaps.

### Compiled Update — 2026-10-21 (sweep 3): placement evidence gap and sequential-gate diagnostics

- WP-15 (within-role placement) was NOT JUDGEABLE on 2026-10-20: no per-request arrival, queue or chosen-instance record exists for the frontdoor fleet (`serving_calls` has 19 rows total, none for the fleet). WP-15.1 was derived to log frontdoor dispatches so WP-15 can be scored. ([within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine); [workspace-f8 progress](../progress/2026-10/2026-10-20-workspace-f8.md))
- Gate diagnostics filed (all zero-inference, no gate change): SEQ-5 lifetime promotion-attempt ledger (the `alpha_wealth` block has no K_opened or union-bound field and cannot recover attempts interrupted before their fresh-eval row), SEQ-6 replay under one frozen null per candidate (the null is rebuilt from the 120 most recent incumbent rows each trial, so kept candidates enter later nulls), SEQ-7 paired-z false-elite replay. DP-A and DP-C (lifetime and rolling-window alpha budgets) remain operator decisions; the budget is not the binding gate today per the 2026-07-11 audit. ([autopilot-sequential-allocation](../handoffs/active/autopilot-program.md#track-autopilot-sequential-allocation), 2026-10-20)
- EV-18: report intention-to-treat beside per-protocol for every AutoPilot quality delta, since default scoring excludes unparseable answers. ([eval-tower-verification](../handoffs/active/eval-tower-program.md))

Sources: [within-role-placement-state-machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine); [autopilot-sequential-allocation](../handoffs/active/autopilot-program.md#track-autopilot-sequential-allocation); [eval-tower-verification](../handoffs/active/eval-tower-program.md); [workspace-f8 progress](../progress/2026-10/2026-10-20-workspace-f8.md).

### Compiled Update — 2026-10-24 (wrap-up sweep 9, delta over 2026-10-23)

- **WP-15 is still not judgeable.** dispatch.v1 now exists (481 dispatch rows, 459 joined to serving_call.v1 on request_id) but none is a frontdoor-fleet dispatch: `fleet_at_arrival` and `session.key` are null in 481/481 and 433 went to scratch gate port 18973. Arms (a)-(e) cannot be scored; nothing ticked.
- **Chars-per-token fit (the only computable piece):** 3.576 chars/token, sd 0.135 (CV 3.8%, n = 459, one client class). The conservative estimate (mean - 1 sigma = 3.441) under-counts tokens in 20/459 (4.4%). Mis-route rate at 2K/4K/8K/16K is 0/0/0/0, which is vacuous because no prompt exceeds 3,370 tokens.
- **WP-15.3 capture spec written** (the old pointer held only the precondition output): two windows >= 6 h each, >= 12 h apart, same topology; per window >= 2,000 fleet dispatches, >= 50 returning sessions, >= 3 arrival-rate buckets of >= 200. Predeclared: keep an arm only if its W2 gain beats W1-to-W2 baseline variation, stratified by load.

Sources: [Within-role placement state machine](../handoffs/active/numa-placement-and-contention.md#track-within-role-placement-state-machine), [WP-15 results](../docs/design/wp-15-results-20261023.md)

### Compiled Update — 2026-10-29 (wrap-up sweep, delta over 2026-10-24)

**Confidence: verified (code landed, tests pass); the screen result is descriptive and data-limited.**

- **Availability-aware observed-outcome scorer shipped, flag OFF.** LRC-SDM-ACTION-SCORER landed on orchestrator main `517e6083` as an optional injected `score_candidates` at the HybridRouter seam, preserving observed-zero vs missing, fixed feature ordering, support minima, conservative calibration bounds, verifier enforcement and incumbent fallback; 57 focused/routing tests pass. Production stays unchanged.
- **Cached screen did not clear its criteria.** LRC-SDM-CACHED-SCREEN on the frozen P4.5 cache: 57 of 106 test questions have paired observed outcomes (53.8%); paired gain and group-bootstrap lower bound are both 0. The predeclared 90% coverage and +2 pp gain criteria fail. This is a data-limited descriptive result, not evidence against the technique and not permission for a pilot; no serving quality floor exists, so the experimental policy falls back.
- **DAR-3 (SPO+ with exploration) is superseded** by the RESCOPE triage gate; its boxes were closed as SUPERSEDED in the 2026-10-29 audit and must not be dispatched.

Sources: [learned-routing-controller](../handoffs/active/routing-program.md#track-learned-routing-controller); [delivered routing and scoring progress](../progress/2026-10/2026-10-29-codex3-delivered-routing-and-scoring.md); [decision-aware-routing](../handoffs/active/routing-program.md).

### Compiled Update — 2026-10-31 (operator wiki sweep, workspace-58)

**Confidence: verified** for the cached-screen counts and shipped code; the technique has not been tested prospectively, so the screen is data-limited, not evidence against it.

- **The cached SDM screen failed both predeclared criteria on coverage-limited data.** Of 106 test questions only 57 (53.8%) had paired observed outcomes; the paired gain and its group-bootstrap lower bound were both zero, missing the 90% coverage and +2 pp gain criteria. No serving quality floor was configured, so the experimental policy falls back to the incumbent. This is not evidence against the technique and gives no pilot permission. ([source](../progress/2026-10/2026-10-29-codex3-delivered-routing-and-scoring.md))
- **The availability-aware observed-outcome scorer is delivered, default OFF.** Orchestrator `517e6083` adds the HybridRouter seam with observed-zero vs missing distinction, support minima, conservative calibration bounds, verifier enforcement and incumbent fallback (57 tests). The production flag stays off. ([source](../progress/2026-10/2026-10-29-codex3-delivered-routing-and-scoring.md))
- **The scorer's quality prior now uses live-stack records only.** Candidate/benchmark records (a Qwen3.6-35B-A3B record at quality_for_role 0.852) previously reached the live map through both structured and filename-fallback paths; both are now filtered to `live_stack`. A missing live prior still skips the quality-gap dimension. No measurement changed. ([source](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization))

Sources: [2026-10-29 delivered routing and scoring](../progress/2026-10/2026-10-29-codex3-delivered-routing-and-scoring.md) · [scoring-infra-standardization](../handoffs/active/eval-tower-program.md#track-scoring-infra-standardization)

### Compiled Update — 2026-10-31 (evening wiki sweep, workspace-58)

**Confidence: verified** for source/test facts; one-run results are descriptive, not gates.

- EV-15b readout spec (nine tokens 1-9, T=1.0, stable softmax; spec only), EV-15d retained-mass guard (70 tests), MHS-12 eval-identity screen (163 controls). ([spec](../docs/design/ev15b-readout-spec-20261031.md))

### Compiled Update — 2026-11-01 (incremental source review)

**Confidence: scoped to cited records and source controls.**

- Source-scoped improvements include full objective storage, default-off cutoff retry and strict value-only tool argument shadow selection. They do not establish live quality or adoption. ([learned routing](../handoffs/active/routing-program.md#track-learned-routing-controller); [multi-file coding](../handoffs/active/benchmark-suites.md#track-multi-file-coding-completion-capability); [typed decisions](../handoffs/active/routing-program.md#track-typed-decision-plane))
- MoE calibration-lag reproduction and the proposed delegation fold replay retain their bounded surrogate and prospective scopes. An empty Pareto archive reflected the current-era boundary and absence of current-era rows, not proof of optimizer behavior. ([MoE](../handoffs/active/cpu-decode-roofline-program.md#track-moe-routing-tap-and-locality-measurement); [routing](../handoffs/active/routing-program.md#track-routing-intelligence); [task rate](../handoffs/active/autopilot-program.md#track-objective-task-rate-goodput))


### Compiled Update — 2026-11-01 (source-delta review)

**Confidence: scoped to cited source records; proposed work and partial runs are not acceptance.**

- The existing bilinear feature vector has six model fields plus known masks; eight source controls passed. Fallback specifications are degraded defaults, not measurements; fixed-reward retraining and DAR-4 adoption remain open. [Source](../handoffs/active/routing-program.md)

### Compiled Update — 2026-11-01 (operator wiki sweep 2, workspace-58)

**Confidence: verified source records; most items are software/model-free controls or failed-run filings, not measurement verdicts. Proposed work is labelled as such.**

- DAR-4 (software only): APP `58598acd` adds an opt-in bilinear candidate-value hook to the routing retriever; empirical Q stays as confidence evidence, and every unsupported/untrained/invalid path keeps incumbent Q selection (61 tests). No live route flag. [DAR](../handoffs/active/routing-program.md), [progress](../progress/2026-11/2026-11-01-codex-ni-dar4-bilinear.md)
- `stage` is now separate from `producer_role`, which had mixed real roles with pipeline sentinels (`plan`, `stream_init`, `proactive_delegation`, `mock`); CI 41283762176, 399/399.
- RI-25 record-adequacy screen is negative: zero `delegate:<role>` values for the worker roles, and the 500 benchmark delegation events all target `coder_escalation` without replayable inputs. Context delivered, re-asks and folded quality stay UNKNOWN; no fold. [routing-intelligence](../handoffs/active/routing-program.md#track-routing-intelligence)
- TD-18.1: the calibration receipt pins GGUF sha256, `decision.temperature.*` metadata, build commit and `-np/-b/-ub` (76/76 controls); TD-17 is source-only partial (70/70 CI, no model calls). [typed-decision-plane](../handoffs/active/routing-program.md#track-typed-decision-plane)
- TB-5: `max_tokens`/`reasoning_budget` is a per-request tunable the router can set from task complexity (55 controls), making budget a routing output. [reasoning-effort](../handoffs/active/context-and-token-economy.md#track-reasoning-effort-levels)

### Compiled Update — 2026-11-01 (10-31 intake deep dives, workspace-58)

**Confidence: dive-verified source readings; paper and vendor numbers are claims, not local measurements, and every derived task is proposed, not run.** Source record: [ws58-20261031 deep dives](../research/deep-dives/ws58-20261031/README.md).

- d1-Omni-2B (intake-2553#record; [w1_agent](../research/deep-dives/ws58-20261031/dives/w1_agent.yaml)), vendor card: typed calibrated answers in one forward pass. The stage-1 "no llama.cpp path" claim was overturned: a GGUF is served via `/v1/systemone` from b11960 (noul/choice/score only); our frozen tree lacks it, a build cost rather than a decline. Text d1-2B beats Omni on 7 of 9 decision rows and is the router comparator.
- Proposed AGENT-12 (typed-decision-plane): replay frozen routed tasks on a scratch upstream server in four arms (d1-2B, d1-Omni, TD-23 incumbent, learned MLP router), promoting only if accuracy and ECE are no worse and p50 latency is lower, with permuted option keys as the negative control. AGENT-14: read the LFM Open License before any use beyond a screen.

### Compiled Update — 2026-11-01 (intake dive digest backfill, batch d, workspace-58)

**Confidence: verified** — 5 dive-verified intake entries whose Stage-2 results lived only as fields in `research/intake_index.yaml`. Each bullet cites the entry in `#record` form; the full claims, anchors and corrections are in the run digest linked per heading.


#### Run 2026-10-31, IDs 2546–2602 — [digest](../research/deep-dives/intake-digests/2026-10-31-ids-2546-2602.md)

- intake-2553#record (d1-Omni-2B model card): overturned the 'no GGUF/llama.cpp path' claim: LiquidAI publishes d1-Omni-2B-GGUF and d1-2B-GGUF. Treated as a candidate local typed-decision backend; benchmark scores are not expected accuracy. Integrated via conversation-stack and typed-decision-plane.
- intake-2581#record (d1-Omni-2B-GGUF card): adds beyond intake-2553#record the exact serve command, batch flags, supported type subset and file sizes for llama.cpp /v1/systemone; limited to noul/choice/score-only and yields no quality, calibration or latency number. Integrated via typed-decision-plane.
- intake-2593#record (llama.cpp PR 29818 /v1/systemone): full request/response contract recorded plus the temperature-in-GGUF fact; the parity table (up to 2.2e-2 on one request, against each model's own Python reference) is not calibration or batch-invariance evidence. Integrated via typed-decision-plane.
- intake-2601#record (llama.cpp PR 29832 generic typed decisions): open draft demonstrating model-agnostic typed decisions through next-token label readout, so any in-lineup chat model could be scored; probabilities come from a few hand-picked examples and are not accuracy evidence. Integrated via typed-decision-plane.
- intake-2602#record (llama.cpp issue 31475 systemone prefix re-read): open, unconfirmed perf defect for hybrid decision models at np>1 with an unmerged local fix; the 0.007 shift is a single-probability observation, not a noise floor, so shifts are to be measured on our model. Verdict new_opportunity; linked to typed-decision-plane.

### Compiled Update — 2026-11-09 (night: DAR-SPLIT-1 re-statement, M-15 id_map AUC, TD-16 void run)

**Confidence: verified** (granted-row result files filed this day; numbers quoted from them, not re-measured here; observations under MEASUREMENT.md, no protocol id).

- **DAR-3 decisive-subset lift after the leakage fix is a new, smaller measurement.** With selection on one fold and scoring on the other, on 64 matched objectives (the earlier triage number rested on 633), the out-of-fold lift is +24.4pp CI95 [+7.2, +37.6] (A to B, 10 decisive objectives) and +21.3pp [+7.0, +37.0] (B to A, 11 objectives), both with an exact binomial selection null far below chance (p 0.0012 and 0.0003). The CIs are about 30pp wide; the old +26pp is not corrected or confirmed by this.
- **COMP_r reopens as a weak candidate, not a signal to wire.** Resolved through `id_map.npy` on the reseeded store, the pooled leave-one-objective-out AUC (success given role, 23,955 counterfactual instances over 5,431 objectives) is 0.5913, above the 0.55 close-out gate and inside the probe's own 0.55-0.65 weak band; the in-sample anchor recovers to 0.9985. The `embedding_idx` control is identical because the reseeded store has no mapping disagreements, so on this store the mapping choice no longer matters. Per-role AUC peaks at 0.63 (worker_general).
- **TD-16 produced a void run with a usable partial readout.** The JSON-mode arm answered 0 of 56 questions (futility rule, rc 3), while six arms completed 240/240. Recomputed outside the driver, the neutral 2-option choice beats native noul on AUROC when the yes/no conditions are the option text (+0.14 to +0.18, paired CIs excluding 0), the Yes/No-only variant gap is +0.03 to +0.06, and the N and question-only arms are exactly identical, which needs explaining before the comparison is trusted.
- **A dry-run pass or a smoke preview is not a filed result.** The M-15 granted run reproduced its smoke preview; two other rows (the REPL-preview comparator and SLIDERS phase 0) never passed the keeper dry run and produced n = 0.

Sources: [routing-program DAR-SPLIT-1 and TD-16 boxes](../handoffs/active/routing-program.md) · [memory-program M-15 box](../handoffs/active/memory-program.md) · [filed-row evidence](../artifacts/compute/filed-rows-20261109/dar-split-1/dar_decisive_subset_split.json) · [M-15 result](../artifacts/compute/filed-rows-20261109/m15-comp-auc-idmap/RESULT.json) · [TD-16 readout](../artifacts/compute/filed-rows-20261109/td16-label-word-bias/UNOFFICIAL-READOUT.json)

### Compiled Update — 2026-11-09 (RTG-09 audit: EG2 boundary, stale duration baselines, role-label retrain)

- **DAR-SPLIT-1 landed and the number was re-stated.** Split-half decisive subset with a binomial null (orchestrator `69168316`) on 64 matched objectives (the old triage number rested on 633): A->B +24.4pp, B->A +21.3pp decisive lift. This is a new measurement, not a correction of the old +26pp, which is not citable ([routing-program](../handoffs/active/routing-program.md)).
- **RTG-EG2-1 (planned):** the v11 EmbeddingGemma-2 swap (EG2@256) invalidates everything trained or tuned on BGE-1024: `routing_classifier_weights.npz` (8 classes), `_kl.npz` (6 classes), `verifier_head_weights.npz`, `training_data.npz` (526,661x1031, git-ignored), the IRT projector, and every cosine threshold. Ordering rule: do not spend a training run on BGE-1024 inputs; EPD-3 is folded into the single EG2 re-embed (operator decision) ([routing-program](../handoffs/active/routing-program.md)).
- **RTG-DUR-1:** `duration_baselines_by_role.json` is static (generated 2026-09-24, window 2026-02-27..09-23) and prices swapped roles against old-stack durations. Built default-off (orchestrator `apr2/stack-ready-20261109` @ `70dbf5ea`): a freshness rule refuses entries with no `bound_model_id`, a stamp differing from the live binding, an era-predating window, age over 60 days, or n < 30; invalidate on model change rather than re-key, since progress logs carry `producer_role` only ([routing-program](../handoffs/active/routing-program.md)).
- **RTG-RETRAIN-1:** current classifier weights label retired roles (`architect_coding` stopped 2026-06-13) and four physical models now serve all roles; retrain on model-keyed labels with a reproducible build ([routing-program](../handoffs/active/routing-program.md)). The model-affinity table (TR-4.1) and cache-affinity term are now keyed by physical model/server slot, not role.
- **Regret-gate decision package:** the >=5% criterion is definitionally ~0 under selector self-consistency regret; recommendation is to retire it and unfreeze P1.5.2/TR-4/TR-5/LRC on their own merits (operator-only, via AskUserQuestion) ([routing-program](../handoffs/active/routing-program.md)).
- Autopilot stays on operator HOLD; true last run was 2026-08-09T19:29Z (trial 1503) and a new era is planned for relaunch ([autopilot-program](../handoffs/active/autopilot-program.md)).

### Compiled Update — 2026-11-18 (per-request tool picker, SELECTOR-HARDEN)

- **Per-request tool selection beats a static tool list, on the 35B.** Probe v1: top-8 selection scored 0.38 against 0.10 for the static list plus `list_tools` (both the C1 embedding picker and the C2 Jev one-shot classifier); C1 and C2 were about equal on success, with C2 recall 0.65 vs 0.45. On the 27B the selector arms were floor-bound and inconclusive (descriptive interim).
- **Hardened picker, probe v2 stage 1 (30 pairs, 35B / 27B):** direct calls with the picker (A_pick) scored 0.67 / 0.63 against 0.43 / 0.47 for direct calls alone, with recall, recovery and breaker checks clean. The picker design is C1 recall plus C2 rerank with a core pin, adaptive k, a low-confidence fallback to the full list, and recovery when a tool is missing.
- **Latency, not accuracy, is the failing gate.** Both rows stopped on the predeclared `harm_apick` stop: picker p95 was 500.15 / 500.19 ms against a 500 ms budget with the embedder at `-t 2`, and timeouts fail open. Re-runs with disjoint embedder cores (35B CPU) and the embedder on the GPU (27B) decide it; a stack-change package will choose the production embedder placement (GPU co-host with the 27B or the A3B on GPU2).
- **Validation is per model and still open.** SELECTOR-HARDEN stays unticked because the box includes the multi-model validation; the Flash-Next row and a 35B GPU row (35B stays on CPU in production, operator 2026-11-18) are queued behind the re-runs. Pickers, flags and the autopilot surface are on orchestrator main.
- **Recall alarm design, not wired.** A proposal would flip a role to the full tool list when call-weighted proxy recall over a 200-request window of narrow or core-search requests falls below 0.95, keeping the picker in shadow so recall can be re-measured. The metric is a proxy that cannot see a missing tool, so true recall is at or below it, and the log still lacks a shadow selection, picker version, `delta` and `family_cap`; the 200/0.95 figures are the handoff's, with no measurement behind them.
- **Wiring to the belief kernel** is tracked as VB-TOOL-SELECTOR-WIRE and stays open pending a real log.

Source References:
- [harness-program](../handoffs/active/harness-program.md)
- [tool-picker recall alarm proposal](../docs/design/tool-picker-recall-alarm-proposal.md)
- [autopilot-backlog-session 2026-11-18](../progress/2026-11/2026-11-18-autopilot-backlog-session.md)

Sources: [routing-program](../handoffs/active/routing-program.md) · [autopilot-program](../handoffs/active/autopilot-program.md)

### Compiled Update — 2026-11-19 (typed risk/intent screen, validate-first shadow, picker findings)

- **Typed risk/intent classification is not a routing or permission gate.** The 12-call authored HS-TD-1 screen reached risk agreement 9/12 and intent 11/12; the 12/12 derived policy agreement is an artifact of coarse mapping (restrictive only for high risk or external intent). Confidence (mean 0.967) is uncalibrated self-report and nothing is gated ([HS-TD-1](../docs/reports/hs-td1-risk-intent-20261119.md)). Typed context selection matched the authored file set 12/12 but at 3.261x the call wall of the all-file baseline ([HS-TD-3](../docs/reports/hs-td3-context-selection-20261119.md)).
- **Validate-first shadow built.** TD-29.M2 `typed_decisions_validate_first` landed flagged default-off (orchestrator `b22cc796`). With the per-request picker on, `search_tools`/`describe_tool` are already installed in C3, so the CM-2 flag alone is a no-op next to C3; the CM-2/4/5 probe rows are gated on S4 Omega A/B ([autopilot-backlog-session 2026-11-19](../progress/2026-11/2026-11-19-autopilot-backlog-session.md)).

### Compiled Update — 2026-11-23 (operator wiki sweep): EG2 boundary, host capabilities, prefix-group dispatch, placement telemetry closed

- **RTG-EG2-1: the routing boundary for the EmbeddingGemma-2 swap is owned.** `reembed_stores_eg2.py:140-200` (orchestrator 931ba135, 249ff242, 46f03ecc) lists everything trained or tuned on BGE-1024 that the v11 EG2@256 swap invalidates. That includes `routing_classifier_weights.npz` (8 classes), `_kl.npz` (6 classes) and the verifier head weights ([routing-program](../handoffs/active/routing-program.md); [routing-intelligence progress](../progress/2026-11/2026-11-19-handoff-routing-intelligence.md)).
- **URE-2 live escalation writer: a tested patch, not yet applied.**
  - `proposed/ure2-writer/implementation.patch` (SHA-256 `d8af8ba6…d38f`) is pinned to orchestrator `c1df9962` and passes 160 candidate tests, 11 of them new.
  - Two root-only dispatches (learned-routing-controller and typed-decision-plane) correctly declined to apply it, because the edit sites are in epyc-orchestrator.
  
  ([routing-program](../handoffs/active/routing-program.md); [learned-routing-controller progress](../progress/2026-11/2026-11-19-handoff-learned-routing-controller.md); [typed-decision-plane progress](../progress/2026-11/2026-11-19-handoff-typed-decision-plane.md)).
- **RTG-VAR-1 host-capability manifest landed.** `orchestration/host_capabilities.yaml` is built by `src/registry/host_capabilities.py`, a read-only probe with a reproducible builder and a golden shape test. The compiler consumes it opt-in via `compile_descriptors.py --host-capabilities`. Separately, validate-first was wired into the TD-4/TD-29 tool-argument shadow behind `typed_decisions_validate_first` (default off, shadow only). EPD-1 and EPD-2 are recorded as declined/withdrawn, which is historical ([routing-program](../handoffs/active/routing-program.md)).
- **Open routing gaps recorded on the autopilot relaunch list:**
  - Routing is not context-length aware (W-27).
  - The lineup status of `worker_fast` (8102) and `eval_batch_frontdoor` (18070) is undecided (W-24).
  - The M-12k smoke showed the API routing multiple-choice items past the frontdoor to unserved architect/coder roles, which returned HTTP 502/504/429.
  
  ([autopilot-program](../handoffs/active/autopilot-program.md); [memory-program](../handoffs/active/memory-program.md)).
- **Worker dispatch follow-ups from the taskflow canary.**
  - **WORKER-TASK-BRIEF:** carry taskflow's typed task brief in worker dispatch. Qwen3.6-35B-A3B becomes the worker.
  - **PREFIX-GROUP-DISPATCH:** default-off `dispatch_prefix_grouping`, which puts siblings that share a prefix on one server's np slots for a Hydragen/DeFT-style kernel (AutoKernel DTREE-ATTN-NP). It is gated on PREFIX-GROUP-MEASURE showing a material shared fraction. A remeasure is needed once request bodies are logged.
  - **WP-15** KV-length-aware instance selection stays a replay-score task (intake-2119#record, intake-2214#record).
  
  ([harness-program](../handoffs/active/harness-program.md)).
- **Dispatch placement telemetry (INF-87) moved to completed (operator 2026-11-19, 324be09a6).**
  - The core finding stands: `ConcurrencyAwareBackend` and `ContentionGate` did not model within-role full↔quarter cpuset overlap.
  - The design keeps topology `placement_overlap` as a hard safety veto, separate from the measured throughput matrix.
  - The WP-6/WP-7 affinity verdicts are marked SUPERSEDED and are historical.
  - Closing notes: a spillover fallback must re-check capacity after spilling, and two tiers suffice (intake-2216#record).
  
  ([dispatch-placement-telemetry](../handoffs/completed/dispatch-placement-telemetry.md)).

#### Source References (2026-11-23, operator wiki sweep)
- [handoffs/active/routing-program.md](../handoffs/active/routing-program.md)
- [handoffs/active/autopilot-program.md](../handoffs/active/autopilot-program.md), [handoffs/active/memory-program.md](../handoffs/active/memory-program.md), [handoffs/active/harness-program.md](../handoffs/active/harness-program.md)
- [handoffs/completed/dispatch-placement-telemetry.md](../handoffs/completed/dispatch-placement-telemetry.md)
- [progress/2026-11/2026-11-19-handoff-routing-intelligence.md](../progress/2026-11/2026-11-19-handoff-routing-intelligence.md), [2026-11-19-handoff-learned-routing-controller.md](../progress/2026-11/2026-11-19-handoff-learned-routing-controller.md), [2026-11-19-handoff-typed-decision-plane.md](../progress/2026-11/2026-11-19-handoff-typed-decision-plane.md)


### Compiled Update (2026-12-29, intake-20261229-dec29)

- **Flash runtime.** MOBIUS-1 Flash shares one state read across decision questions and uses three recurrent blocks with FP32 half-step readout. The BF16 package is 15.7 GiB and group-32 INT4 is 6.4 GiB. P1 calls for 32 ROCm 6.2 gfx90a parity fixtures against CPU FP32 and a fail-closed GGUF/LoRA contract that rejects unsupported recurrence metadata. (intake-4982, intake-5019, intake-5020, intake-5021, intake-4984)
- **Paired dual-decider plan.** Compare four arms on TD-16/17/19, T4-60 and TD-DM-SINGLE-FACT: :8197 elephant-1, :8198 KnowLine-4B DM-LoRA v5, zero-shot Flash (BF16 and INT4), and adapted Flash. Compare decision quality, calibration, sensitivity, latency, VRAM and complementary disagreements. The live pair totals 15.33 GiB. A single INT4 instance could reclaim about 8.9 GiB if toggling the adapter preserves frozen-core decisions and both roles clear the paired comparison. P1 also evaluates replacing either role individually and cross-model actor-critic pairing. (intake-4982, intake-5019)
- **Adapter pilot.** `COLAB-MOBIUS-FLASH-DMLORA-V5-1` budgets up to 1.5 G4-hours (18 CU) to train a custom adapter on the existing DM-LoRA v5 data, check held-out gains and adapter-off non-interference, and export the adapted comparison arm. (intake-4982, intake-5020)
- **M3 monitor.** Revisit the 30B selective verifier and its multimodal and extension heads after P1 clears the Flash parity and paired-comparison gate. The Verify head is a candidate for held-out disagreement cases. (intake-4983)

#### Source References (2026-12-29, intake-20261229-dec29)

- [Stage 3 plan](../research/deep-dives/intake-20261229-dec29/stage3-plan.md)
- [Flash and 30B deep dive](../research/deep-dives/intake-20261229-dec29/k0_colabfold_mobius.md)
- [MOBIUS runtime contracts](../research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md)

### 2026-12-29 — `frontdoor` Thinking Recovery, `worker_fast` ChatML + Verifier, Leak-Free DM-LoRA v6 Capture & `zero_gemma` Guard
- **`frontdoor` Qwen4 native thinking silent killer (`EO@3b3bb0b93`):** Flipping `enable_thinking: true` in `model_registry.yaml` was silently overridden by `"frontdoor"` still listed in `src/backends/repl_thinking_budget.py::FAST_NO_THINK_ROLES`; moving it to `SPECIALIST_THINK_ROLES` (`3072`-token headroom cap while preserving voice/UFH `enable_thinking=False`) rebounded `9/9` regressed `T#1954` items `0/9 -> 6/9 PASS` (`med_tok: 2 -> 151`) and restored `Trial #1956` `suite_thinking=3.0000` (`auroc=0.8271`) ([progress 2026-12-29](../progress/2026-12/2026-12-29-antigravity-s3-orch.md)).
- **`worker_fast` ChatML + post-draft verifier + calibrated `tau=0.78` (`EO@f197328cd`):** Adding `worker_fast` (`:8102` `LFM2.5-1.2B`) to `ALWAYS_CHAT_COMPLETIONS_ROLES` (fixing 6/14 `T#1950` untemplated `/completion` failures), adding `verify_dm_fast_worker_draft()` + `:8198` `post_frontdoor` fallback, replacing blunt length bans with surgical coding/multi-doc filters, and syncing `fast_worker_gate.tau=0.78` across EO & EIR (`EIR@f6bbdf26c`) lifted `T#1950` replay direct PASS `75.0% -> 92.9%` (`13/14` original failures resolved).
- **Leak-free 3-tier `dm_lora_v6_train` capture (`EO@236f6fce7`, `6b45f4acf`, `EIR@cfcf1285f`):** Fail-closed anti-leakage filtering against all `77,824` HF `question_pool.jsonl` + T4 + v5 val/hardneg items (`408` overlapping candidates rejected -> `0` qid/text/7-gram overlap) yielded `300` new balanced multi-edge rows (`2,937` total train, byte-identical v5 val) in `322.6s` across `:8102` (tools ON), `:8070`, and promoted `:8083` (`orcarouter_Qwen3.8-27B-Uncensored-Q8_0`, `EO@df8eb5543`/`EIR@77f378257`), lifting DM-LoRA v6 `fast_worker_gate +2.08 pp` and cutting `route_tier` ECE `0.1569 -> 0.0325`.
- **Runtime `zero_gemma` & permanent template governance (`EO@a61128866`):** `ZeroGemmaViolationError` is now enforced at runtime across `registry_validator.py`, `orchestrator_stack.py`, and `config_applicator.py` (preserving `embedder`/`embedder_*` `embeddinggemma` exemption), and `:8074` DS41F's approved template migrated out of `/mnt/raid0/llm/tmp/` to immutable `/mnt/raid0/llm/models/chat-templates/sha256/60aced6fb4e8...jinja` (`allowed_tmp_paths: {}`) ([MODEL_PROMOTION_RUNBOOK.md](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md)).

#### Source References (2026-12-29, S3 scoped wrap-up)
- [progress/2026-12/2026-12-29-antigravity-s3-orch.md](../progress/2026-12/2026-12-29-antigravity-s3-orch.md), [docs/reference/models/MODEL_PROMOTION_RUNBOOK.md](../docs/reference/models/MODEL_PROMOTION_RUNBOOK.md)

### 2026-12-29 — ORCAROUTER-27B Live, MOBIUS Paired v5 Eval & branch_local LoRA Invariant (S1)
- **`ORCAROUTER-27B` live on `:8083`** (promoted from the stock-vs-uncensored A/B).
- **`MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` (`EIR@fb8001dd0`):** 6-arm, 2,354-prompt paired MI210 eval; `C_BF16` `+8.59 pp` on T4, but `keep_incumbents` on v5 (TD-19/TD-16/PyTorch latency); native `llama.cpp` HIP parity `30/30`.
- **`v14.2.3@380a549f0`:** `branch_local` Pass 1 frozen-core LoRA invariant fixes probability inversion `0.831 -> 0.00135`.
- Source: [progress/2026-12/2026-12-29-s1-mi210.md](../progress/2026-12/2026-12-29-s1-mi210.md)

### Compiled Update (2026-12-29, intake-20261229-arch-review)

- **Deadline and load-aware dispatch (P3).** InfraMind combines remaining critical-path budget with queue depth, latency and KV-cell occupancy. Dyserve switches only undispatched work between variants, with high/low thresholds, dominant-model load checks, minimum dwell and a quality-drop cap. (`intake-5052`, `intake-5054`)
- **Trajectory support (P2).** The Replay Gap's live forks and matched controls show why binary route overlap is insufficient for off-policy evaluation. Require target-action support along the trajectory, report unsupported comparisons as unevaluable, bootstrap by episode, and retain tool state, prefix hashes and rollout costs for branch capture. (`intake-5056`, `intake-5057`, `intake-5063`)
- **Rayline ARC-1.0 shadow routing (P10).** Compare ARC and MOBIUS Flash under the same monetary, static-latency and live-prefix/load cost views. The default-off ingress consumer records four usage legs and requested, selected and executing identities. Keep lookup and generation under one policy receipt, normalize encoder row order, and rebuild retained state on divergence. (`intake-5058`, `intake-5065`, `intake-5066`, `intake-5067`, `intake-5068`)
- **Cascade Routing (P5).** Theorem 1 mixes cheapest and most expensive utility ties to meet a mean budget and logs exact marginal propensities. Theorems 2–3 compare stopping with the expected best quality of additional calls after accounting for their cost and the verifier's evidence. (`intake-5059`, `intake-5062`)
- **Verifier placement and per-call model selection (P4/P8).** Sherlock tests fault-derived vulnerability against a zero-training topology baseline at matched verifier budget. Aragog selects the lowest-latency role among accuracy-equivalent candidates. The HW-Router cross-check adds the static latency prior missing from that earlier comparison and tests whether per-call adaptation earns its added complexity. (`intake-5070`, `intake-5071`, `intake-1797#04`)
- **Joint role and output budget (P9).** R2-Router's length-conditioned utility requires a local compliance probe on quantized roles before fitting the budget surface. S0 closed all 10 pure-CPU boxes in `88221cf6e` and `cb550a36e`, with the ARC shadow consumer at `EO@07c58ac84`. P9 and the other three local inference probes were outside that closure. (`intake-5073`)

#### Source References (2026-12-29, intake-20261229-arch-review)

- [Architecture review intake digest](../research/deep-dives/intake-digests/2026-12-29-ids-5052-5073.md)
- [Stage 3 plan and HW-Router cross-check](../research/deep-dives/intake-20261229-arch-review/stage3-plan.md)
- [S0 pure-CPU closure receipts](../progress/2026-12/2026-12-29-s0-strategic.md)

### Compiled Update (2027-01-01, Dec 30-Jan 1 intakes: intake-5074..5285)

- **StopHarm early stopping.** S3 landed exact-binomial cumulative-envelope certification at the request level in `EO@95d83a8d1`. The S4 Colab Qwen3-4B predictor pilot earned GO in `7f1099f89`, saving 36.4% of thinking tokens with 0% observed lost-correct outcomes on 215 held-out GSM8K requests at a cost of 8.12 CU. (`intake-5244`)
- **Causal streaming inputs.** The default-off SSE stop hook scores only the thinking prefix available at each decision. The STITCH audit fixed completed-trajectory leakage in the same S3 change. (`intake-5244`, `intake-5166`)
- **Weave-8B.** The relational model produces a matrix of pairwise scores without generating tokens. The planned pre-reasoning graph pass evaluates it as a noncommercial research comparator. (`intake-5093`, `intake-5094`)
- **PreCogKV routing.** Released latent KV mappers support a zero-training prefill preflight on Qwen4-35B-A3B and Qwen3.8-Flash-Next. The plan gates routing integration on at least 1.5× prefill speedup. (`intake-5097`, `intake-5098`, `intake-5099`, `intake-5100`)

#### Source References (2027-01-01, Dec 30-Jan 1 intakes)

- [December 30 Stage 3 plan](../research/deep-dives/intake-20261230-dec30/stage3-plan.md)
- [December 31 Stage 3 plan](../research/deep-dives/intake-20261231-dec31/stage3-plan.md)
- [January 1 Stage 3 plan](../research/deep-dives/intake-20270101-jan01/stage3-plan.md)
- [January 1 intake progress](../progress/2027-01/2027-01-01-research-intake.md)
- [December 30 intake digest](../research/deep-dives/intake-digests/2026-12-30-ids-5074-5147.md)
- [December 31 intake digest](../research/deep-dives/intake-digests/2026-12-31-ids-5148-5201.md)
- [January 1 intake digest](../research/deep-dives/intake-digests/2027-01-01-ids-5202-5285.md)
- [January 1 S3 landing receipts](../progress/2027-01/2027-01-01-antigravity-s3-orch.md)
- [January 1 S4 pilot results](../progress/2027-01/2027-01-01-s4-colab.md)
