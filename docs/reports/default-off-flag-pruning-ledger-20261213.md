# Sprint B flag-pruning ledger (2026-12-13)

Source: `_FEATURE_REGISTRY` default_prod=False + `runtime_flags.spec.yaml`; refs = src/ files (excl. features/feature_waves/runtime_flag_spec).

## Summary
- Total default-OFF: **205** of 252 registered (39 already forced ON by wave overrides)
- By recommendation: DELETE=17, KEEP_OPT_IN=148, PROMOTE=40
- By spec tier: baseline=203, pinned:True=2

Note: PROMOTE/DELETE heuristic = wave-ON, receipts, or 0 refs; KEEP_OPT_IN is the unreviewed default, needs per-flag owner review.

## Table

| Flag | Env Var | Spec | Refs | Rec | Rationale |
|---|---|---|---|---|---|
| kv_pool_preemption | ORCHESTRATOR_KV_POOL_PREEMPTION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Owner-verified preemption on KV pool shortage) |
| voice_turn | ORCHESTRATOR_VOICE_TURN | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (First-party session-backed voice-turn SSE route; opt-in until integrat) |
| deferred_tool_results | ORCHESTRATOR_DEFERRED_TOOL_RESULTS | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Deferred tool result wrapping) |
| script_interception | ORCHESTRATOR_SCRIPT_INTERCEPTION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Resolve trivial queries locally) |
| agent_file_injection | ORCHESTRATOR_AGENT_FILE_INJECTION | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Append role agent file (compression operating point) to role prompts) |
| restricted_python | ORCHESTRATOR_RESTRICTED_PYTHON | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RestrictedPython for REPL) |
| graph_router | ORCHESTRATOR_GRAPH_ROUTER | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (GNN-based parallel routing) |
| ingest_triviality_guard | ORCHESTRATOR_INGEST_TRIVIALITY_GUARD | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Demote trivially-easy short prompts off ingest_long_context) |
| personas | ORCHESTRATOR_PERSONAS | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Persona registry) |
| stable_head_system_message | ORCHESTRATOR_STABLE_HEAD_SYSTEM_MESSAGE | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-B4b (R2): the root LM prompt carries a split marker after its ##) |
| staged_rewards | ORCHESTRATOR_STAGED_REWARDS | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| routing_classifier | ORCHESTRATOR_ROUTING_CLASSIFIER | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=False; stays opt-in (ColBERT-Zero routing classifier) |
| skillbank | ORCHESTRATOR_SKILLBANK | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (SkillRL experience distillation) |
| observed_dependency_logging | ORCHESTRATOR_OBSERVED_DEPENDENCY_LOGGING | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HIL-15: log resource reads/writes per tool call (observed grade)) |
| step_event_logging | ORCHESTRATOR_STEP_EVENT_LOGGING | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HIL-13a: per-step tool events (hash, ok/error, latency, size, truncati) |
| replay_recording | ORCHESTRATOR_REPLAY_RECORDING | baseline | 7 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HIL-16: record per-turn model input/output and tool outputs content-ad) |
| web_fetch_guard | ORCHESTRATOR_WEB_FETCH_GUARD | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_output_envelope | ORCHESTRATOR_TOOL_OUTPUT_ENVELOPE | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_output_attest_canary | ORCHESTRATOR_TOOL_OUTPUT_ATTEST_CANARY | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_preexec_gate | ORCHESTRATOR_TOOL_PREEXEC_GATE | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| freehand_turn_resource_meter | ORCHESTRATOR_FREEHAND_TURN_RESOURCE_METER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH-FREEHAND-METER-AND-TIMEOUT-1: append a compact per-turn resource m) |
| freehand_clamped_shell_timeout | ORCHESTRATOR_FREEHAND_CLAMPED_SHELL_TIMEOUT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH-FREEHAND-METER-AND-TIMEOUT-1: honour model-requested shell timeout) |
| exec_write_flags | ORCHESTRATOR_EXEC_WRITE_FLAGS | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| content_cache | ORCHESTRATOR_CONTENT_CACHE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (SHA-256 keyed response cache) |
| session_log_verbatim | ORCHESTRATOR_SESSION_LOG_VERBATIM | baseline | 6 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Verbatim experiment history) |
| context_arm_ab | ORCHESTRATOR_CONTEXT_ARM_AB | baseline | 12 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Context compression experiment arms) |
| context_fold_digest | ORCHESTRATOR_CONTEXT_FOLD_DIGEST | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CTE-CFAB-A8 (CF-AB-1 arm A8): digest catalog of every past turn plus a) |
| binding_routing | ORCHESTRATOR_BINDING_ROUTING | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Priority-ordered routing overrides) |
| final_schema_validation | ORCHESTRATOR_FINAL_SCHEMA_VALIDATION | baseline | 2 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| two_level_condensation | ORCHESTRATOR_TWO_LEVEL_CONDENSATION | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CF Phase 1: granular + deep consolidation) |
| segment_cache_dedup | ORCHESTRATOR_SEGMENT_CACHE_DEDUP | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CF Phase 1+: hash-based dedup) |
| helpfulness_scoring | ORCHESTRATOR_HELPFULNESS_SCORING | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CF Phase 2c: heuristic helpfulness scoring) |
| process_reward_telemetry | ORCHESTRATOR_PROCESS_REWARD_TELEMETRY | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CF Phase 3a: process reward telemetry) |
| role_aware_compaction | ORCHESTRATOR_ROLE_AWARE_COMPACTION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CF Phase 3b: role-aware profiles) |
| compaction_shadow | ORCHESTRATOR_COMPACTION_SHADOW | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RTG-08 option C: non-mutating compaction shadow; computes role-aware c) |
| accurate_token_counting | ORCHESTRATOR_ACCURATE_TOKEN_COUNTING | baseline | 2 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| reasoning_runaway_retry | ORCHESTRATOR_REASONING_RUNAWAY_RETRY | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (MF-RR-1: one concise thinking-off retry after a native length cutoff w) |
| tool_output_compression | ORCHESTRATOR_TOOL_OUTPUT_COMPRESSION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Compress verbose output) |
| trajectory_artifact | ORCHESTRATOR_TRAJECTORY_ARTIFACT | baseline | 9 | PROMOTE | A.2 live :8000 ran =1 with 0 breaker trips, health ok; flip code default |
| spill_extractive_summary | ORCHESTRATOR_SPILL_EXTRACTIVE_SUMMARY | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (REPL-EMB-3.1: spill summary is verbatim head/tail + top-k task-relevan) |
| model_grading | ORCHESTRATOR_MODEL_GRADING | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| eval_batch_serving | ORCHESTRATOR_EVAL_BATCH_SERVING | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Route eval batches through an evidence-gated batch-serving class) |
| self_speculation | ORCHESTRATOR_SELF_SPECULATION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Self-speculation with layer-exit draft) |
| hierarchical_speculation | ORCHESTRATOR_HIERARCHICAL_SPECULATION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Hierarchical intermediate verification) |
| state_history_snapshots | ORCHESTRATOR_STATE_HISTORY_SNAPSHOTS | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Full TaskState snapshots each turn) |
| generalized_interrupts | ORCHESTRATOR_GENERALIZED_INTERRUPTS | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Pluggable interrupt conditions) |
| langgraph_bridge | ORCHESTRATOR_LANGGRAPH_BRIDGE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 1: hybrid bridge) |
| langgraph_ingest | ORCHESTRATOR_LANGGRAPH_INGEST | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: IngestNode) |
| langgraph_architect | ORCHESTRATOR_LANGGRAPH_ARCHITECT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: ArchitectNode) |
| langgraph_worker | ORCHESTRATOR_LANGGRAPH_WORKER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: WorkerNode) |
| langgraph_frontdoor | ORCHESTRATOR_LANGGRAPH_FRONTDOOR | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: FrontdoorNode) |
| langgraph_coder | ORCHESTRATOR_LANGGRAPH_CODER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: CoderNode) |
| langgraph_coder_escalation | ORCHESTRATOR_LANGGRAPH_CODER_ESCALATION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (LangGraph Phase 3: CoderEscalationNode) |
| skill_injection_scan | ORCHESTRATOR_SKILL_INJECTION_SCAN | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CT-19b: warn-only injection scan at SkillBank.store / PromptForge fail) |
| context_compression | ORCHESTRATOR_CONTEXT_COMPRESSION | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (B2: protected-zone compression) |
| session_keyed_fold_cache | ORCHESTRATOR_SESSION_KEYED_FOLD_CACHE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (ORCH-FOLD-CACHE-1 (HS-4 3.6): /v1 history fold keyed by (x_session_id,) |
| user_modeling | ORCHESTRATOR_USER_MODELING | baseline | 5 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (B1: cross-session user preferences) |
| session_token_budget | ORCHESTRATOR_SESSION_TOKEN_BUDGET | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (B5: per-session token budget) |
| claude_code_mcp_chat | ORCHESTRATOR_CLAUDE_CODE_MCP_CHAT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CC Local: MCP chat delegation) |
| v1_subagent_link | ORCHESTRATOR_V1_SUBAGENT_LINK | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| v1_escalation | ORCHESTRATOR_V1_ESCALATION | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_think_fence_continue | ORCHESTRATOR_REPL_THINK_FENCE_CONTINUE | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_child_lane | ORCHESTRATOR_REPL_CHILD_LANE | baseline | 5 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_tool_arg_validation | ORCHESTRATOR_REPL_TOOL_ARG_VALIDATION | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| monty_repl | ORCHESTRATOR_MONTY_REPL | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (D-RI-MONTY-LANE: route REPL cells to a confined pydantic-monty worker ) |
| thinking_roles_chat_lane | ORCHESTRATOR_THINKING_ROLES_CHAT_LANE | baseline | 8 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_thinking_budget | ORCHESTRATOR_REPL_THINKING_BUDGET | baseline | 10 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Opt-in request and router-selected reasoning/generation budgets on cha) |
| web_research_rerank | ORCHESTRATOR_WEB_RESEARCH_RERANK | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (ColBERT snippet reranking in web_research pipeline) |
| logit_probe | ORCHESTRATOR_LOGIT_PROBE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (First-token logprob capture for learned routing P1.5) |
| deep_research_mode | ORCHESTRATOR_DEEP_RESEARCH_MODE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (NIB2-45 MindDR Phase 1: three-agent research pipeline) |
| ure_uncertainty_shadow_log | ORCHESTRATOR_URE_UNCERTAINTY_SHADOW_LOG | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (URE-1: shadow-log routing decision-uncertainty (J10); changes no routi) |
| ure_uncertainty_escalation | ORCHESTRATOR_URE_UNCERTAINTY_ESCALATION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (URE-1: calibrated uncertainty-quantified escalation signal (shadow tel) |
| uncertainty_escalation_signal | ORCHESTRATOR_UNCERTAINTY_ESCALATION_SIGNAL | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (URE-1: calibrated uncertainty-quantified escalation signal gate (off/s) |
| batch_edit_mode | ORCHESTRATOR_BATCH_EDIT_MODE | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (BEP-1: coder emits one structured patch set after reasoning instead of) |
| interleaved_edit_rider | ORCHESTRATOR_INTERLEAVED_EDIT_RIDER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (BEP-2 baseline: per-turn rider instructing coder/architect to apply in) |
| dcp_pre_assembly | ORCHESTRATOR_DCP_PRE_ASSEMBLY | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (DCP-4 (J7): advisory delegation context pre-assembly — seed the specia) |
| dcp_for_consult | ORCHESTRATOR_DCP_FOR_CONSULT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Internal consults may reuse DCP pre-assembled context; requires dcp_pr) |
| dcp_colbert_prior_decisions | ORCHESTRATOR_DCP_COLBERT_PRIOR_DECISIONS | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TOC-CMP-13: optional fail-closed ColBERT KB prior-decisions retriever ) |
| review_before_commit_consult | ORCHESTRATOR_REVIEW_BEFORE_COMMIT_CONSULT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (P2 internal interaction: architect_general review_before_commit consul) |
| review_before_commit_targeted_gate | ORCHESTRATOR_REVIEW_BEFORE_COMMIT_TARGETED_GATE | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (J17: restrict review_before_commit consults to high-risk edit shapes) |
| per_query_material_at_tail | ORCHESTRATOR_PER_QUERY_MATERIAL_AT_TAIL | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-B4d: append per-query CoT nudges after the prompt to preserve it) |
| dispatch_prefix_grouping | ORCHESTRATOR_DISPATCH_PREFIX_GROUPING | baseline | 1 | KEEP_OPT_IN | PREFIX-GROUP-POLICY DROP A.2 B4: ungrouped 2.146s vs grouped 3.091s steady-state on -np 4; stay OFF |
| prefix_stable_order | ORCHESTRATOR_PREFIX_STABLE_ORDER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RTE-Prefix: put fixed prompt sections before per-turn-mutating ones so) |
| repl_turn_counter_tail | ORCHESTRATOR_REPL_TURN_COUNTER_TAIL | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RTE-PFX-3: move the root-LM Turn N counter from the state-block head t) |
| architect_untrusted_boundary_sentence | ORCHESTRATOR_ARCHITECT_UNTRUSTED_BOUNDARY_SENTENCE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CT-21: architect-only boundary sentence above untrusted evidence/repor) |
| derived_prefill_timeout | ORCHESTRATOR_DERIVED_PREFILL_TIMEOUT | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| session_compaction_llm_index | ORCHESTRATOR_SESSION_COMPACTION_LLM_INDEX | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-B1: LLM-written compaction index (worker_general, input capped t) |
| compaction_failed_action_ledger | ORCHESTRATOR_COMPACTION_FAILED_ACTION_LEDGER | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_compaction | ORCHESTRATOR_REPL_COMPACTION | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (OAB-19: run session compaction on REPL turns (off = retired; REPL turn) |
| repl_answer_force | ORCHESTRATOR_REPL_ANSWER_FORCE | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_syntax_loop_breaker | ORCHESTRATOR_REPL_SYNTAX_LOOP_BREAKER | baseline | 2 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| repl_plan_narration_nudge | ORCHESTRATOR_REPL_PLAN_NARRATION_NUDGE | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| harness_failure_ratio_guard | ORCHESTRATOR_HARNESS_FAILURE_RATIO_GUARD | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| prompt_stable_prefix | ORCHESTRATOR_PROMPT_STABLE_PREFIX | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Prefix-cache layout (a): REPL root prompt renders system/tools/rules/t) |
| history_append_only | ORCHESTRATOR_HISTORY_APPEND_ONLY | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Prefix-cache layout (b): REPL turn memory (repl_turn_memory, N>0) keep) |
| tool_output_bound | ORCHESTRATOR_TOOL_OUTPUT_BOUND | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Prefix-cache layout (c): tool/REPL output and error text stored in REP) |
| stream_degeneration_guard | ORCHESTRATOR_STREAM_DEGENERATION_GUARD | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_call_parse_error_retry | ORCHESTRATOR_TOOL_CALL_PARSE_ERROR_RETRY | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_call_arg_leak_guard | ORCHESTRATOR_TOOL_CALL_ARG_LEAK_GUARD | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| swarm_fanout | ORCHESTRATOR_SWARM_FANOUT | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| deepconf | ORCHESTRATOR_DEEPCONF | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (DeepConf offline confidence-filtered self-consistency) |
| review_decision_shadow | ORCHESTRATOR_REVIEW_DECISION_SHADOW | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| review_semantics_serving | ORCHESTRATOR_REVIEW_SEMANTICS_SERVING | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (EV-23: apply the policy reducer / authority / durable escalation sink ) |
| review_decision_enforce | ORCHESTRATOR_REVIEW_DECISION_ENFORCE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RD-5: ACT on review-plane decisions. Default OFF and BLOCKED on the H-) |
| gpu_shadow_lane | ORCHESTRATOR_GPU_SHADOW_LANE | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (GPU-resident shadow serving lane (MI210): tenant-as-data scaffolding, ) |
| typed_decisions | ORCHESTRATOR_TYPED_DECISIONS | baseline | 56 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-1: one-pass typed decision plane (choice/score/noul)) |
| typed_decisions_shadow | ORCHESTRATOR_TYPED_DECISIONS_SHADOW | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-5: log one typed-decision shadow call beside the incumbent routing ) |
| typed_decisions_tool_args | ORCHESTRATOR_TYPED_DECISIONS_TOOL_ARGS | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-4: closed-set typed selection of tool-call arguments; fail-open to ) |
| typed_decisions_validate_first | ORCHESTRATOR_TYPED_DECISIONS_VALIDATE_FIRST | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-29.M2: validate the original tool kwargs against the lossless schem) |
| typed_decisions_cpu_sidecar | ORCHESTRATOR_TYPED_DECISIONS_CPU_SIDECAR | baseline | 10 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-19 Option C: route typed-decision question families to the unified ) |
| repl_embedding_pool | ORCHESTRATOR_REPL_EMBEDDING_POOL | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| tool_selector | ORCHESTRATOR_TOOL_SELECTOR | baseline | 9 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| trace_navigation_tools | ORCHESTRATOR_TRACE_NAVIGATION_TOOLS | baseline | 9 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UTM-B1: model-facing read-only trace navigation (ms.search / ms.expand) |
| trace_navigation_cross_session | ORCHESTRATOR_TRACE_NAVIGATION_CROSS_SESSION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UTM-B1: allow scope="all" on ms.search / ms.expand to read trace rows ) |
| tool_surface_logging | ORCHESTRATOR_TOOL_SURFACE_LOGGING | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-TOOLS-1: per-turn JSONL of the REPL-global and registry-tool cou) |
| autopilot_bsv2_accept_gate | ORCHESTRATOR_AUTOPILOT_BSV2_ACCEPT_GATE | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_bsv2_accept_rigor | ORCHESTRATOR_AUTOPILOT_BSV2_ACCEPT_RIGOR | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_lh_layer_taxonomy | ORCHESTRATOR_AUTOPILOT_LH_LAYER_TAXONOMY | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_lh_trace_replay_precheck | ORCHESTRATOR_AUTOPILOT_LH_TRACE_REPLAY_PRECHECK | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_lh_whole_trajectory_capture | ORCHESTRATOR_AUTOPILOT_LH_WHOLE_TRAJECTORY_CAPTURE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (AP-LH-WHOLE-TRAJECTORY-CAPTURE: bank each FAILURE trial's contrastive ) |
| autopilot_alfworld_suite | ORCHESTRATOR_AUTOPILOT_ALFWORLD_SUITE | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_speed_physical_bound | ORCHESTRATOR_AUTOPILOT_SPEED_PHYSICAL_BOUND | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_rlvr_verifiers | ORCHESTRATOR_AUTOPILOT_RLVR_VERIFIERS | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (AP-27 (W-23): formalize EvalTower T0/T1/T2 EvalResult/QuestionResult r) |
| autopilot_per_operator_context_budgets | ORCHESTRATOR_AUTOPILOT_PER_OPERATOR_CONTEXT_BUDGETS | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_explicit_parent_id | ORCHESTRATOR_AUTOPILOT_EXPLICIT_PARENT_ID | baseline | 0 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| autopilot_proxy_check_enforce | ORCHESTRATOR_AUTOPILOT_PROXY_CHECK_ENFORCE | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| autopilot_planner_numeric_tell | ORCHESTRATOR_AUTOPILOT_PLANNER_NUMERIC_TELL | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| tool_surface_cap | ORCHESTRATOR_TOOL_SURFACE_CAP | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-TOOLS-1: list_tools() shows only the per-role allowlist (orchest) |
| tool_selector_shadow | ORCHESTRATOR_TOOL_SELECTOR_SHADOW | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (C2 shadow rerank beside the applied picker pick (logs the one-shot dec) |
| repl_explicit_final_strict | ORCHESTRATOR_REPL_EXPLICIT_FINAL | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (codemode fix 1 strict: only an obvious answer VALUE is auto-wrapped as) |
| repl_turn_memory | ORCHESTRATOR_REPL_TURN_MEMORY | baseline | 5 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (codemode fix 2: last N REPL turns of code + output/error in the root p) |
| codemode_prompt_v2 | ORCHESTRATOR_CODEMODE_PROMPT | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (codemode fix 3: v2 code-mode root prompt for task_root-scoped tool req) |
| codemode_prompt_compact | ORCHESTRATOR_CODEMODE_PROMPT_COMPACT | baseline | 1 | KEEP_OPT_IN | CM-COMPACT PARTIAL A.2 B3: -61.75% prompt/turn but coder 1 regression + C3 structured-read-only HTTP 500; fix then re-run 30-pair gate |
| codemode_stubs | ORCHESTRATOR_CODEMODE_STUBS | baseline | 5 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (codemode fix 4: typed Python stubs for picked tools, bound as direct R) |
| repl_tool_search | ORCHESTRATOR_REPL_TOOL_SEARCH | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CM-2: search_tools / describe_tool in the REPL) |
| structured_read_only | ORCHESTRATOR_STRUCTURED_READ_ONLY | baseline | 3 | KEEP_OPT_IN | A.2 B3: HTTP 500 on workspace-file tasks under C3; defect to fix before promote |
| repl_classify | ORCHESTRATOR_REPL_CLASSIFY | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CM-4: classify / route_classify / risk_bands / q_scores in the REPL (p) |
| repl_handles | ORCHESTRATOR_REPL_HANDLES | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CM-5: store / load / handles (branch-replayed handle store) in the REP) |
| usage_root_capture | ORCHESTRATOR_USAGE_ROOT_CAPTURE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (AEI-TOKEN-ROOT-CAPTURE: append one root-token row (request_id, prompt_) |
| serving_calls_json_schema_capture | ORCHESTRATOR_SERVING_CALLS_JSON_SCHEMA_CAPTURE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (SPEC-GRAM-JSON-1 enabler: for serving_calls rows whose call carries a ) |
| chat_finish_reason | ORCHESTRATOR_CHAT_FINISH_REASON | baseline | 2 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| autopilot_alert_push | ORCHESTRATOR_AUTOPILOT_ALERT_PUSH | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| tool_process_cpu_pin | ORCHESTRATOR_TOOL_PROCESS_CPU_PIN | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| step_feedback_in_prompt | ORCHESTRATOR_STEP_FEEDBACK_IN_PROMPT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Observed tool-feedback facts block (from step_event_logging's StepEven) |
| progress_aware_retry_cap | ORCHESTRATOR_PROGRESS_AWARE_RETRY_CAP | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (progress_aware_retry_cap: an autopilot retry attempt that ended incomp) |
| empty_output_vacuity_guard | ORCHESTRATOR_EMPTY_OUTPUT_VACUITY_GUARD | baseline | 5 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| server_log_crash_class | ORCHESTRATOR_SERVER_LOG_CRASH_CLASS | baseline | 2 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| truncation_narrowing_hint | ORCHESTRATOR_TRUNCATION_NARROWING_HINT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (AEI-TRUNC-NOTICE: the llm_call output-cap markers say how to get the r) |
| test_result_skip_aware | ORCHESTRATOR_TEST_RESULT_SKIP_AWARE | baseline | 3 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| deploy_ancestry_guard | ORCHESTRATOR_DEPLOY_ANCESTRY_GUARD | baseline | 0 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| timeout_contention_class | ORCHESTRATOR_TIMEOUT_CONTENTION_CLASS | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HF-TIMEOUT-CLASS: label every eval timeout provenance row contention/m) |
| thinking_budget_headroom | ORCHESTRATOR_THINKING_BUDGET_HEADROOM | baseline | 2 | PROMOTE | A.1/A.2: live :8000 ran =1; f97e335f+2842f91f 150 passed, DS41F 256-tok edge fixed (HTTP 200, 44.65 t/s) |
| tool_denial_names_allowed | ORCHESTRATOR_TOOL_DENIAL_NAMES_ALLOWED | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HF-DENIALS: every tool denial string (blocked shell commands, run_shel) |
| delegation_scope_fence | ORCHESTRATOR_DELEGATION_SCOPE_FENCE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Delegation briefing: role instructions only on turn 0 (continuation re) |
| delegation_untrusted_data_field | ORCHESTRATOR_DELEGATION_UNTRUSTED_DATA_FIELD | baseline | 5 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| pdf_route_lighton | ORCHESTRATOR_PDF_ROUTE_LIGHTON | pinned:True | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (PDF ingest: needs_ocr documents go to the LightOnOCR-2-1B aux server, ) |
| l3_textrow | ORCHESTRATOR_L3_TEXTROW | pinned:True | 5 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (L3 empty-table fallback: text-row table extraction on pages with no pa) |
| episodic_source_label | ORCHESTRATOR_EPISODIC_SOURCE_LABEL | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (M-27d.1: stamp request_source (interactive/autopilot/benchmark/repl_ex) |
| episodic_source_filter | ORCHESTRATOR_EPISODIC_SOURCE_FILTER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (M-27d.1: gate context.source allowlist/exclusion filter on episodic re) |
| epd3_canonical_embedding_text | ORCHESTRATOR_EPD3_CANONICAL_EMBEDDING_TEXT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (EPD-3: drop priority: segment via canonical_embedding_text on live epi) |
| barter_slot_valuation | ORCHESTRATOR_BARTER_SLOT_VALUATION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (ORCH-BARTER-SLOT-VAL-1: <50 us whole-slot joint (ready, victim) recove) |
| sag_citation_and_fts_expand | ORCHESTRATOR_SAG_CITATION_AND_FTS_EXPAND | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UTM-SAG-CITATOR-AND-EXPANSION-1: SAG-Wiki zero-LLM SHA-256 + byte-rang) |
| venn_bilinear_head | ORCHESTRATOR_VENN_BILINEAR_HEAD | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (MEMRL-VENN-BILINEAR-HEAD-1: advisory-only Venn rank-16 BilinearHead (4) |
| shepherd_edit_confinement | ORCHESTRATOR_SHEPHERD_EDIT_CONFINEMENT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-SHEPHERD-PERM-AND-CRO-1: Shepherd deterministic filesystem con) |
| cro_suffix_replay | ORCHESTRATOR_CRO_SUFFIX_REPLAY | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-SHEPHERD-PERM-AND-CRO-1: CRO fix-set/guard-set counterfactual ) |
| special_token_defang | ORCHESTRATOR_SPECIAL_TOKEN_DEFANG | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (ORCH-SPECIAL-TOKEN-DEFANG-1: dynamically probe llama-server /props + /) |
| prefix_len_router | ORCHESTRATOR_PREFIX_LEN_ROUTER | baseline | 8 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| rtg_ask_telemetry | ORCHESTRATOR_RTG_ASK_TELEMETRY | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RTG-ASK-TELEMETRY: log per-episode generation_monitor avg/current entr) |
| toc_supersede_repl_log | ORCHESTRATOR_TOC_SUPERSEDE_REPL_LOG | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TOC-SUPERSEDE-REPL-LOG: record per-turn REPL tool calls and tool-outpu) |
| broker_v6_kernel_floor | ORCHESTRATOR_BROKER_V6_KERNEL_FLOOR | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-KERNEL-FLOOR-EBPF-1: broker-v6 kernel floor (Landlock writable) |
| ri25_delegation_record_capture | ORCHESTRATOR_RI25_DELEGATION_RECORD_CAPTURE | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (RI-25a: persist replayable per-delegate() JSONL records (role, 4,000-c) |
| patch_pre_gate_dispatch | ORCHESTRATOR_PATCH_PRE_GATE_DISPATCH | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| provisional_answer | ORCHESTRATOR_PROVISIONAL_ANSWER | baseline | 9 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (UFH14-B1e: expose non-terminal PROVISIONAL(answer) REPL primitive and ) |
| atif_tamper_scan | ORCHESTRATOR_ATIF_TAMPER_SCAN | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-ATIF-SAFE-CRC-1: channel-typed ATIF tamper, verifier-path, and) |
| safeagents_selfprotect | ORCHESTRATOR_SAFEAGENTS_SELFPROTECT | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-ATIF-SAFE-CRC-1: SafeAgents dual raw/decoded self-protection a) |
| tool_picker_crc_calibration | ORCHESTRATOR_TOOL_PICKER_CRC_CALIBRATION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HARNESS-ATIF-SAFE-CRC-1: offline TRACE Conformal Risk Control (alpha=0) |
| kpf_exact_agents_bypass | ORCHESTRATOR_KPF_EXACT_AGENTS_BYPASS | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (KPF-TOKENCAKE-OFFLOAD-1: bypass prefix-history reuse for format-fixer/) |
| memrl_dswap_bias_audit | ORCHESTRATOR_MEMRL_DSWAP_BIAS_AUDIT | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| side_effect_journal | ORCHESTRATOR_SIDE_EFFECT_JOURNAL | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (D-g: durable WAL journal + crash-recovery reconciliation gate for exte) |
| repl_bounded_preview | ORCHESTRATOR_REPL_BOUNDED_PREVIEW | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (D-h: render REPL namespace variables in get_state() using bounded-prev) |
| repl_explicit_egress_bounds | ORCHESTRATOR_REPL_EXPLICIT_EGRESS_BOUNDS | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| opt_in_final_expr_render | ORCHESTRATOR_OPT_IN_FINAL_EXPR_RENDER | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (D-i: opt-in auto-rendering of a REPL cell's final expression value (bo) |
| dar4_bilinear_predictor | ORCHESTRATOR_DAR4_BILINEAR_PREDICTOR | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (DAR-4: descriptor-conditioned bilinear predictor Q(prompt, model) over) |
| explicit_repl_max_tokens_contract | ORCHESTRATOR_EXPLICIT_REPL_MAX_TOKENS_CONTRACT | baseline | 1 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| datafilter_tool_sanitizer | ORCHESTRATOR_DATAFILTER_TOOL_SANITIZER | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (DATAFILTER-8B-PREP: DataFilter-8B short-instruction extractor + Llama-) |
| dynamic_queue_backpressure | ORCHESTRATOR_DYNAMIC_QUEUE_BACKPRESSURE | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HS-OD-9: derive backpressure delay dynamically from live admission-led) |
| predispatch_risk_classifier | ORCHESTRATOR_PREDISPATCH_RISK_CLASSIFIER | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HS-TD-1: pre-dispatch typed risk/intent classification over closed set) |
| per_turn_self_check_noul | ORCHESTRATOR_PER_TURN_SELF_CHECK_NOUL | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HS-TD-2: observe-only per-turn noul self-check before handing back; lo) |
| codemode_guards | ORCHESTRATOR_CODEMODE_GUARDS | baseline | 4 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| codemode_effect_wal | ORCHESTRATOR_CODEMODE_EFFECT_WAL | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CODEMODE-EFFECT (intake-2790): durable append-only fsynced WAL written) |
| dc1_resume_preamble_telemetry | ORCHESTRATOR_DC1_RESUME_PREAMBLE_TELEMETRY | baseline | 3 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (D-c1: emit paired prose-vs-code-log resume preamble sizing and post-re) |
| consult_integration_metrics | ORCHESTRATOR_CONSULT_INTEGRATION_METRICS | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (P4-1: emit consult integration-quality metrics (advice_adopted_correct) |
| consult_reward_head | ORCHESTRATOR_CONSULT_REWARD_HEAD | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (P4-2 (RTG-09): wire consult integration-quality metrics into MemRL as ) |
| autopilot_rubric_judge_validity_gate | ORCHESTRATOR_AUTOPILOT_RUBRIC_JUDGE_VALIDITY_GATE | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| control_token_neutraliser | ORCHESTRATOR_CONTROL_TOKEN_NEUTRALISER | baseline | 9 | PROMOTE | Wave override already ON in prod (feature_waves.py); flip default_prod to match |
| architect_boundary_sentence | ORCHESTRATOR_ARCHITECT_BOUNDARY_SENTENCE | baseline | 4 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (CT-21: inject architect-only boundary-only 'data, not instructions' se) |
| autopilot_surrogate_verifier | ORCHESTRATOR_AUTOPILOT_SURROGATE_VERIFIER | baseline | 0 | DELETE | 0 refs in src/ outside registry; dead flag, no A.1/A.2 receipt |
| cache_affinity_session_stickiness | ORCHESTRATOR_CACHE_AFFINITY_SESSION_STICKINESS | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-33: physical (server_url, slot_id) KV cache-affinity bonus, cold re) |
| v1_chat_routing_parity | ORCHESTRATOR_V1_CHAT_ROUTING_PARITY | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (HS-4-P4: route /v1/chat/completions with model='orchestrator' through ) |
| ev_depth_escalation_gate | ORCHESTRATOR_EV_DEPTH_ESCALATION_GATE | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TOC-CMP-9: expected-value depth escalation gate requiring P(fail)*resc) |
| reasoning_level_routing_action | ORCHESTRATOR_REASONING_LEVEL_ROUTING_ACTION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TD-34: first-class (model, effort) reasoning-level routing action spac) |
| worker_task_brief | ORCHESTRATOR_WORKER_TASK_BRIEF | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (WORKER-TASK-BRIEF: carry typed WorkerTaskBrief (where, <=5-line approa) |
| gpu_np_budget_admission | ORCHESTRATOR_GPU_NP_BUDGET_ADMISSION | baseline | 2 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (TB-6-ROUTER: GPU concurrency admission & np x reasoning_budget lookup ) |
| scaffold_then_nothink_composite | ORCHESTRATOR_SCAFFOLD_THEN_NOTHINK_COMPOSITE | baseline | 1 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (T1.1/T1.2: scaffold-then-nothink composite executor (scaffold reasoner) |
| mock_mode | ORCHESTRATOR_MOCK_MODE | baseline | 31 | KEEP_OPT_IN | No Sprint A.1/A.2 receipt; wave=None; stays opt-in (Mock mode for safety) |

## Top-5 actions before Phase 3 Autopilot
1. Flip `thinking_budget_headroom` and `trajectory_artifact` default_prod ON (live-verified A.2).
2. Flip default_prod for the wave-ON flags so code and prod agree (PROMOTE list).
3. Delete 0-ref flags (DELETE list) and `cow_fork` stub (`src/repl_environment/cow_fork.py`).
4. **DONE (`orch@17ab5f94`, `EIR@945797c04`)**: Fixed 4 live `C3` bugs (`read_file` ToolOutput+system.py unwrap, `_list_dir` list[str], `coder_escalation` `read_file` permission, `RuntimeHooks` `wrap=False` keeping taint/gate active) and passed 30-pair `CODEMODE-AB-V2` gate (**GO**: `18/30` parity, `-55.97%` pt/turn cut, `60/60` HTTP 200; `frontdoor` `14/15` `93.3%` vs `9/15` `60.0%`). Stage role-scoped promotion of `codemode_prompt_compact` on `frontdoor`!
5. Pin `dispatch_prefix_grouping` OFF in spec with PREFIX-GROUP-POLICY DROP reason; add verbatim-identifier schema to :8070 distillation before compressed consultation.