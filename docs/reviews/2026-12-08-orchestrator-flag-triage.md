# Orchestrator Feature-Flag Triage — `epyc-orchestrator@origin/main` (`135927be`, 2026-12-08)

**Audit scope:** All **`250`** `FeatureSpec` definitions in `epyc-orchestrator@origin/main:src/features.py` cross-referenced against `src/feature_waves.py` (`PRODUCTION_FEATURE_WAVE_OVERRIDES`), `scripts/server/orchestrator_stack.py`, and exact AST + `git grep` callers across `src/`, `scripts/`, and `orchestration/`.

## Executive Summary

- **Total `FeatureSpec` flags on `origin/main`:** `250`
- **Effective ON in production** (`default_prod=True` OR `feature_waves.py` OR launcher env): **`55`**
- **Effective OFF in production (triaged below):** **`195`**

| Bucket | Count | Disposition (Operator Policy 2026-12-08) |
|---|---:|---|
| **A1 — Wired deterministic fixes** | **23** | Flip ON at post-v12 / 2× MI210 stack relaunch (no AutoPilot needed) |
| **A2 — Guarded deterministic fixes** | **10** | Wire `RuntimeHooks` / verify host / stage warn-mode, then flip ON |
| **B — High-leverage policy knobs** | **13** | Exclusive AutoPilot / live-tuning surface once stack is serving |
| **C1 — Keep default-OFF pool** | **97** | Keep OFF; evaluate selectively during future fine-tuning |
| **C2 — Fold / merge / replace** | **36** | Keep OFF now; collapse overlapping families into single knobs over time |
| **C3a — Confirmed dead / retired** | **9** | Safe to delete (0 live callers / declarative no-ops / retired) |
| **C3b — Unwired recent shelf** | **7** | Keep OFF; wire only if live demand pulls them, else discard |

### Top Consolidation Opportunities Identified (Bucket C2)
- **6 `langgraph_*` per-node flags** → collapse into a single node-list knob.
- **4 prefix-stability flags** (`stable_head_system_message`, `per_query_material_at_tail`, `prefix_stable_order`, `repl_turn_counter_tail`) → fold into `prompt_stable_prefix`.
- **4 condensation/compaction flags** (`segment_cache_dedup`, `helpfulness_scoring`, `process_reward_telemetry`, `role_aware_compaction`) → fold into `two_level_condensation`.
- **Duplicate uncertainty escalation:** `ure_uncertainty_escalation` overlaps `uncertainty_escalation_signal` → keep one `off|shadow|enforce` knob.
- **Tool/output shaping:** `deferred_tool_results`, `tool_output_compression`, `repl_bounded_preview` overlap `tool_output_bound` / `repl_explicit_egress_bounds`.
- **Control-token defense:** `special_token_defang` overlaps `control_token_neutraliser`.
- **Cache affinity:** `cache_affinity_session_stickiness` overlaps `prefix_len_router`'s cache-affinity tie-break.

---

## Bucket A1 — Deterministic Serving, Correctness & Security Fixes (Wired — Ready to Flip ON at Next Relaunch) (23)

Concrete bug/timeout/overflow/security/parsing fixes already wired in live `src/` call paths. Do not waste AutoPilot trials rediscovering these.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `accurate_token_counting` | `ORCHESTRATOR_ACCURATE_TOKEN_COUNTING` | 1 | Exact /tokenize counts replace estimates used for context budgeting |
| `chat_finish_reason` | `ORCHESTRATOR_CHAT_FINISH_REASON` | 1 | /chat otherwise hides truncation; additive finish_reason/truncated fields |
| `codemode_guards` | `ORCHESTRATOR_CODEMODE_GUARDS` | 4 | Per-cell tool call cap and bounded output stop runaway loops/overflow |
| `compaction_failed_action_ledger` | `ORCHESTRATOR_COMPACTION_FAILED_ACTION_LEDGER` | 1 | Deterministic integrity: compaction keeps failures and exact pointers |
| `delegation_untrusted_data_field` | `ORCHESTRATOR_DELEGATION_UNTRUSTED_DATA_FIELD` | 1 | Stops tool output/reports being interpolated into child instructions (injection) |
| `derived_prefill_timeout` | `ORCHESTRATOR_DERIVED_PREFILL_TIMEOUT` | 3 | Fixes premature timeouts on long silent prefill |
| `empty_output_vacuity_guard` | `ORCHESTRATOR_EMPTY_OUTPUT_VACUITY_GUARD` | 5 | Empty output/FINAL('')/nothing-verified no longer counts as success |
| `explicit_repl_max_tokens_contract` | `ORCHESTRATOR_EXPLICIT_REPL_MAX_TOKENS_CONTRACT` | 1 | Honours client max_tokens as cumulative budget in REPL mode; contract fix |
| `harness_failure_ratio_guard` | `ORCHESTRATOR_HARNESS_FAILURE_RATIO_GUARD` | 2 | Refuses escalation when the harness, not the model, is failing |
| `patch_pre_gate_dispatch` | `ORCHESTRATOR_PATCH_PRE_GATE_DISPATCH` | 1 | Skips escalation inference on provably broken patches via static check |
| `prefix_len_router` | `ORCHESTRATOR_PREFIX_LEN_ROUTER` | 6 | Eliminates HTTP 400 overflows (87->0) & lifts prefix-cache hit (27.6%->96.3%); deterministic serving fix |
| `repl_answer_force` | `ORCHESTRATOR_REPL_ANSWER_FORCE` | 1 | Forces an answer before request wall timeout |
| `repl_explicit_egress_bounds` | `ORCHESTRATOR_REPL_EXPLICIT_EGRESS_BOUNDS` | 1 | Hard per-channel output caps prevent context blow-up/overflow errors |
| `repl_plan_narration_nudge` | `ORCHESTRATOR_REPL_PLAN_NARRATION_NUDGE` | 1 | Stops plan prose being rescued as a bogus FINAL |
| `repl_syntax_loop_breaker` | `ORCHESTRATOR_REPL_SYNTAX_LOOP_BREAKER` | 1 | Stops repeated SyntaxError loops burning turns and escalating |
| `repl_think_fence_continue` | `ORCHESTRATOR_REPL_THINK_FENCE_CONTINUE` | 1 | Fixes REPL turns truncated by fence stop inside unclosed <think> |
| `repl_tool_arg_validation` | `ORCHESTRATOR_REPL_TOOL_ARG_VALIDATION` | 3 | Per-tool argument validation and bounded errors; security hardening |
| `stream_degeneration_guard` | `ORCHESTRATOR_STREAM_DEGENERATION_GUARD` | 1 | Aborts known ~1% runaway generations to the 4096 cap |
| `test_result_skip_aware` | `ORCHESTRATOR_TEST_RESULT_SKIP_AWARE` | 3 | All-skipped pytest rc=0 was reported passed; correctness fix |
| `thinking_budget_headroom` | `ORCHESTRATOR_THINKING_BUDGET_HEADROOM` | 1 | Prevents thinking consuming whole max_tokens and returning empty answer |
| `tool_call_arg_leak_guard` | `ORCHESTRATOR_TOOL_CALL_ARG_LEAK_GUARD` | 1 | Rejects markup leaked into tool args before execution |
| `tool_call_parse_error_retry` | `ORCHESTRATOR_TOOL_CALL_PARSE_ERROR_RETRY` | 1 | Recovers server tool-call parse HTTP 500 with one retry |
| `web_fetch_guard` | `ORCHESTRATOR_WEB_FETCH_GUARD` | 0 | SSRF deny for private/metadata targets; wired in fetch.py and external_access.py |

---

## Bucket A2 — Deterministic Guards Requiring Wiring or Host/Warn Verification Before Flip-ON (10)

Deterministic safety/security/AutoPilot guards that either need `RuntimeHooks` wired (`tool_output_envelope`, `tool_output_attest_canary`, `tool_preexec_gate`), host verification (`repl_child_lane`, `tool_process_cpu_pin`), warn-mode staging (`control_token_neutraliser`), or AutoPilot/deploy resumption.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `autopilot_explicit_parent_id` | `AUTOPILOT_EXPLICIT_PARENT_ID` | 0 | Replaces same-species heuristic with true lineage parent; fixes wrong parent_trial/config_diff |
| `autopilot_speed_physical_bound` | `AUTOPILOT_SPEED_PHYSICAL_BOUND` | 0 | Invalidates physically impossible speed readings that would corrupt accepts; fail-open |
| `control_token_neutraliser` | `ORCHESTRATOR_CONTROL_TOKEN_NEUTRALISER` | 8 | Neutralises control-token injection at untrusted boundaries; start in warn mode |
| `deploy_ancestry_guard` | `ORCHESTRATOR_DEPLOY_ANCESTRY_GUARD` | 0 | Blocks accidental rollback deploys and clobbering reverts; override exists |
| `repl_child_lane` | `ORCHESTRATOR_REPL_CHILD_LANE` | 5 | Killable sandboxed REPL, fails closed; security containment (verify host support first) |
| `server_log_crash_class` | `ORCHESTRATOR_SERVER_LOG_CRASH_CLASS` | 0 | GGML_ASSERT/SIGSEGV drops counted as candidate crash, not excluded as infra |
| `tool_output_attest_canary` | `ORCHESTRATOR_TOOL_OUTPUT_ATTEST_CANARY` | 0 | Deterministic exfil/credential-probe halt; NEEDS WIRING: RuntimeHooks has no caller |
| `tool_output_envelope` | `ORCHESTRATOR_TOOL_OUTPUT_ENVELOPE` | 1 | Untrusted-data framing vs injection; NEEDS WIRING: RuntimeHooks has no caller |
| `tool_preexec_gate` | `ORCHESTRATOR_TOOL_PREEXEC_GATE` | 0 | Blocks destructive/outbound tool calls; NEEDS WIRING: RuntimeHooks has no caller |
| `tool_process_cpu_pin` | `ORCHESTRATOR_TOOL_PROCESS_CPU_PIN` | 1 | Keeps tool children off serving cores; prevents contention. Verify cpu_set per host |

---

## Bucket B — High-Leverage Policy Knobs (AutoPilot & Live Sweep Surface) (13)

Genuine quality/latency/cost trade-off levers that belong in AutoPilot or controlled live A/B sweeps once the 2× MI210 stack serves live traffic.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `context_compression` | `ORCHESTRATOR_CONTEXT_COMPRESSION` | 2 | /v1 history compression: prefill cost vs fidelity |
| `dcp_pre_assembly` | `ORCHESTRATOR_DCP_PRE_ASSEMBLY` | 2 | Delegation context seeding: prompt cost vs specialist quality |
| `history_append_only` | `ORCHESTRATOR_HISTORY_APPEND_ONLY` | 3 | KV reuse vs context size trade-off |
| `prompt_stable_prefix` | `ORCHESTRATOR_PROMPT_STABLE_PREFIX` | 2 | Prefix-cache layout: big prefill saving, may shift model behaviour |
| `reasoning_runaway_retry` | `ORCHESTRATOR_REASONING_RUNAWAY_RETRY` | 1 | Retry cost vs answer recovery on length cutoffs |
| `repl_embedding_pool` | `ORCHESTRATOR_REPL_EMBEDDING_POOL` | 0 | Embedder placement/throughput lever with busy-frontdoor cap; prerequisite of tool_selector |
| `repl_thinking_budget` | `ORCHESTRATOR_REPL_THINKING_BUDGET` | 10 | Reasoning/generation budgets: top latency vs quality lever |
| `repl_turn_memory` | `ORCHESTRATOR_REPL_TURN_MEMORY` | 5 | Last-N REPL turns in prompt: tokens vs quality lever (N tunable) |
| `review_before_commit_consult` | `ORCHESTRATOR_REVIEW_BEFORE_COMMIT_CONSULT` | 1 | Architect review of edits: latency/GPU cost vs correctness |
| `spill_extractive_summary` | `ORCHESTRATOR_SPILL_EXTRACTIVE_SUMMARY` | 1 | Skips worker call for spill summaries: latency/GPU cost vs quality |
| `tool_output_bound` | `ORCHESTRATOR_TOOL_OUTPUT_BOUND` | 1 | 2000 vs 4000 char turn memory: prefill cost vs fidelity |
| `tool_selector` | `ORCHESTRATOR_TOOL_SELECTOR` | 6 | Narrows per-request tools: prompt cost vs recall; fails open; AutoPilot knobs exist |
| `v1_chat_routing_parity` | `ORCHESTRATOR_V1_CHAT_ROUTING_PARITY` | 1 | Routes /v1 through /chat pipeline with escalation caps: cost/quality lever |

---

## Bucket C2 — Fold / Merge / Replace Candidates (Consolidate Over Time) (36)

Keep default-OFF now; over time fold fragmented/overlapping families (e.g. 6 `langgraph_*`, 4 prefix-stability flags, 4 condensation flags, duplicate `ure_uncertainty_escalation`) into single coherent knobs.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `architect_untrusted_boundary_sentence` | `ORCHESTRATOR_ARCHITECT_UNTRUSTED_BOUNDARY_SENTENCE` | 1 | Trial sentence; fold into tool_output_envelope framing |
| `autopilot_bsv2_accept_rigor` | `AUTOPILOT_BSV2_ACCEPT_RIGOR` | 0 | Fold into autopilot_bsv2_accept_gate: strict mode that requires it |
| `cache_affinity_session_stickiness` | `ORCHESTRATOR_CACHE_AFFINITY_SESSION_STICKINESS` | 2 | Overlaps prefix_len_router cache-affinity tie-break; weights default 0.0 |
| `codemode_prompt_compact` | `ORCHESTRATOR_CODEMODE_PROMPT_COMPACT` | 1 | Fold with codemode_prompt_v2 into one prompt-variant selector |
| `dcp_colbert_prior_decisions` | `ORCHESTRATOR_DCP_COLBERT_PRIOR_DECISIONS` | 1 | Fold into dcp_pre_assembly as a source option |
| `dcp_for_consult` | `ORCHESTRATOR_DCP_FOR_CONSULT` | 1 | Fold into dcp_pre_assembly as a scope option |
| `deferred_tool_results` | `ORCHESTRATOR_DEFERRED_TOOL_RESULTS` | 2 | Overlaps tool_output_compression/tool_output_bound; consolidate output shaping |
| `freehand_clamped_shell_timeout` | `ORCHESTRATOR_FREEHAND_CLAMPED_SHELL_TIMEOUT` | 0 | Unwired (RuntimeHooks uncalled); fold into the shell timeout policy |
| `helpfulness_scoring` | `ORCHESTRATOR_HELPFULNESS_SCORING` | 1 | Fold into two_level_condensation / compaction_shadow |
| `ingest_triviality_guard` | `ORCHESTRATOR_INGEST_TRIVIALITY_GUARD` | 1 | Single routing heuristic; fold into script_interception/binding_routing triviality policy |
| `langgraph_architect` | `ORCHESTRATOR_LANGGRAPH_ARCHITECT` | 1 | Merge six per-node langgraph flags into one node list |
| `langgraph_coder` | `ORCHESTRATOR_LANGGRAPH_CODER` | 1 | Merge six per-node langgraph flags into one node list |
| `langgraph_coder_escalation` | `ORCHESTRATOR_LANGGRAPH_CODER_ESCALATION` | 1 | Merge six per-node langgraph flags into one node list |
| `langgraph_frontdoor` | `ORCHESTRATOR_LANGGRAPH_FRONTDOOR` | 1 | Merge six per-node langgraph flags into one node list |
| `langgraph_ingest` | `ORCHESTRATOR_LANGGRAPH_INGEST` | 1 | Merge six per-node langgraph flags into one node list |
| `langgraph_worker` | `ORCHESTRATOR_LANGGRAPH_WORKER` | 1 | Merge six per-node langgraph flags into one node list |
| `per_query_material_at_tail` | `ORCHESTRATOR_PER_QUERY_MATERIAL_AT_TAIL` | 2 | Prefix-cache layout; merge into prompt_stable_prefix |
| `prefix_stable_order` | `ORCHESTRATOR_PREFIX_STABLE_ORDER` | 1 | Superseded by/overlaps prompt_stable_prefix |
| `process_reward_telemetry` | `ORCHESTRATOR_PROCESS_REWARD_TELEMETRY` | 1 | Fold into compaction_telemetry under two_level_condensation |
| `repl_bounded_preview` | `ORCHESTRATOR_REPL_BOUNDED_PREVIEW` | 1 | Merge with repl_explicit_egress_bounds: same REPL output bounding |
| `repl_explicit_final_strict` | `ORCHESTRATOR_REPL_EXPLICIT_FINAL` | 1 | Fold into repl_explicit_final as a mode value (env already =strict) |
| `repl_turn_counter_tail` | `ORCHESTRATOR_REPL_TURN_COUNTER_TAIL` | 1 | prompt_stable_prefix already moves turn counter to tail |
| `restricted_python` | `ORCHESTRATOR_RESTRICTED_PYTHON` | 1 | REPL confinement overlapped and outclassed by repl_child_lane / monty_repl |
| `review_before_commit_targeted_gate` | `ORCHESTRATOR_REVIEW_BEFORE_COMMIT_TARGETED_GATE` | 1 | Fold into review_before_commit_consult as off/targeted/all |
| `role_aware_compaction` | `ORCHESTRATOR_ROLE_AWARE_COMPACTION` | 1 | Fold into two_level_condensation as a profile option |
| `segment_cache_dedup` | `ORCHESTRATOR_SEGMENT_CACHE_DEDUP` | 1 | Fold into two_level_condensation |
| `session_keyed_fold_cache` | `ORCHESTRATOR_SESSION_KEYED_FOLD_CACHE` | 1 | Fold into context_compression/history_append_only (KV prefix preservation) |
| `side_effect_journal` | `ORCHESTRATOR_SIDE_EFFECT_JOURNAL` | 3 | Overlaps codemode_effect_wal: duplicate WAL for external side effects |
| `special_token_defang` | `ORCHESTRATOR_SPECIAL_TOKEN_DEFANG` | 3 | Overlaps control_token_neutraliser: same untrusted control-token defense |
| `stable_head_system_message` | `ORCHESTRATOR_STABLE_HEAD_SYSTEM_MESSAGE` | 2 | Prefix-cache layout; merge with prompt_stable_prefix/prefix_stable_order |
| `structured_read_only` | `ORCHESTRATOR_STRUCTURED_READ_ONLY` | 2 | Fold into codemode_stubs: declared companion envelope |
| `tool_output_compression` | `ORCHESTRATOR_TOOL_OUTPUT_COMPRESSION` | 1 | Overlaps tool_output_bound/spill_extractive_summary |
| `tool_picker_crc_calibration` | `ORCHESTRATOR_TOOL_PICKER_CRC_CALIBRATION` | 1 | Fold into tool_selector: offline calibration of its k |
| `tool_surface_cap` | `ORCHESTRATOR_TOOL_SURFACE_CAP` | 3 | Overlaps tool_selector: second mechanism narrowing the visible tool list |
| `typed_decisions_validate_first` | `ORCHESTRATOR_TYPED_DECISIONS_VALIDATE_FIRST` | 1 | Fold into typed_decisions_tool_args: pre-repair validation sub-mode, shadow only |
| `ure_uncertainty_escalation` | `ORCHESTRATOR_URE_UNCERTAINTY_ESCALATION` | 2 | Duplicate of uncertainty_escalation_signal; keep one off/shadow/enforce knob |

---

## Bucket C3a — Confirmed Dead / Declarative No-Ops / Retired (Safe to Discard) (9)

Zero live runtime callers or explicitly retired features (`RI-18c` removed review gate, `swarm_fanout`, `self_speculation`, etc.). Safe to delete whenever convenient.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `freehand_turn_resource_meter` | `ORCHESTRATOR_FREEHAND_TURN_RESOURCE_METER` | 0 | Reachable only via RuntimeHooks, which nothing instantiates; 0 live callers |
| `hierarchical_speculation` | `ORCHESTRATOR_HIERARCHICAL_SPECULATION` | 0 | Flag never read; stack uses registry accel.type instead |
| `model_grading` | `ORCHESTRATOR_MODEL_GRADING` | 0 | No reader in src or scripts; declarative no-op |
| `repl_compaction` | `ORCHESTRATOR_REPL_COMPACTION` | 1 | Described as retired; TaskState.context is not rendered into turn prompts |
| `review_decision_enforce` | `ORCHESTRATOR_REVIEW_DECISION_ENFORCE` | 0 | Enforcement not wired; only comments reference it (blocked on LB-6) |
| `review_decision_shadow` | `ORCHESTRATOR_REVIEW_DECISION_SHADOW` | 0 | Declarative only; no runtime code reads it |
| `self_speculation` | `ORCHESTRATOR_SELF_SPECULATION` | 0 | Flag never read; stack uses registry accel.type instead |
| `staged_rewards` | `ORCHESTRATOR_STAGED_REWARDS` | 0 | No src consumer; only listed in autopilot/benchmark flag lists |
| `swarm_fanout` | `ORCHESTRATOR_SWARM_FANOUT` | 0 | Scaffolding with no reader; 0 runtime callers |

---

## Bucket C3b — Recently-Landed Unwired Shelf Modules (Keep Default-OFF; Wire Only If Pulled by Live Demand) (7)

Modules present in `src/` with no live external caller yet. Keep default-OFF; only wire if live serving reveals the failure mode they address, otherwise discard later.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `atif_tamper_scan` | `ORCHESTRATOR_ATIF_TAMPER_SCAN` | 1 | atif_safe_scanner has no importers; unwired |
| `gpu_np_budget_admission` | `ORCHESTRATOR_GPU_NP_BUDGET_ADMISSION` | 2 | Admission/np surface modules have no live callers; unwired |
| `reasoning_level_routing_action` | `ORCHESTRATOR_REASONING_LEVEL_ROUTING_ACTION` | 1 | apply_reasoning_action_if_enabled has no caller; unwired (revive if TD-34 resumes) |
| `safeagents_selfprotect` | `ORCHESTRATOR_SAFEAGENTS_SELFPROTECT` | 1 | atif_safe_scanner has no importers; unwired |
| `scaffold_then_nothink_composite` | `ORCHESTRATOR_SCAFFOLD_THEN_NOTHINK_COMPOSITE` | 1 | execute_scaffold_then_nothink has no external caller; unwired |
| `venn_bilinear_head` | `ORCHESTRATOR_VENN_BILINEAR_HEAD` | 1 | score_choice_advisory_venn has no caller in src/scripts; unwired |
| `worker_task_brief` | `ORCHESTRATOR_WORKER_TASK_BRIEF` | 2 | Attach/acceptance functions have no callers; only re-exported |

---

## Bucket C1 — Keep Default-Off Pool (Future Fine-Tuning, Held Loops & Opt-In Telemetry) (97)

Valid wired flags tied to held loops (`autopilot_*`, MemRL experiments), shadow telemetry, or optional features kept default-OFF for selective future tuning.

| Flag | Env Var | `src/` Callers | Rationale / Action |
|---|---|---:|---|
| `agent_file_injection` | `ORCHESTRATOR_AGENT_FILE_INJECTION` | 1 | Prompt compression operating-point experiment |
| `architect_boundary_sentence` | `ORCHESTRATOR_ARCHITECT_BOUNDARY_SENTENCE` | 1 | Single prompt sentence ablation |
| `autopilot_alert_push` | `ORCHESTRATOR_AUTOPILOT_ALERT_PUSH` | 0 | Opt-in operator alerting; no-op without target session |
| `autopilot_alfworld_suite` | `AUTOPILOT_ALFWORLD_SUITE` | 0 | Opt-in rotating eval slice for held loop |
| `autopilot_bsv2_accept_gate` | `AUTOPILOT_BSV2_ACCEPT_GATE` | 0 | Held-loop mutation accept gate (scripts reader) |
| `autopilot_lh_layer_taxonomy` | `AUTOPILOT_LH_LAYER_TAXONOMY` | 0 | Held-loop proposer context experiment |
| `autopilot_lh_trace_replay_precheck` | `AUTOPILOT_LH_TRACE_REPLAY_PRECHECK` | 0 | Held-loop no-model precheck for flag proposals |
| `autopilot_lh_whole_trajectory_capture` | `AUTOPILOT_LH_WHOLE_TRAJECTORY_CAPTURE` | 1 | Held-loop failure trace capture |
| `autopilot_per_operator_context_budgets` | `AUTOPILOT_PER_OPERATOR_CONTEXT_BUDGETS` | 0 | Held-loop STM budgeting ablation |
| `autopilot_planner_numeric_tell` | `AUTOPILOT_PLANNER_NUMERIC_TELL` | 0 | Held-loop NSGA-II study feeding |
| `autopilot_proxy_check_enforce` | `AUTOPILOT_PROXY_CHECK_ENFORCE` | 0 | Heuristic thresholds turning a warning binding; needs held-loop calibration |
| `autopilot_rlvr_verifiers` | `AUTOPILOT_RLVR_VERIFIERS` | 1 | Observe-only reward formalization |
| `autopilot_rubric_judge_validity_gate` | `AUTOPILOT_RUBRIC_JUDGE_VALIDITY_GATE` | 0 | Held-loop judge validity gate |
| `autopilot_surrogate_verifier` | `AUTOPILOT_SURROGATE_VERIFIER` | 0 | Held-loop surrogate scoring |
| `barter_slot_valuation` | `ORCHESTRATOR_BARTER_SLOT_VALUATION` | 2 | Experimental slot eviction heuristic, wired in prefix_cache |
| `batch_edit_mode` | `ORCHESTRATOR_BATCH_EDIT_MODE` | 2 | BEP-1 edit-mode experiment |
| `binding_routing` | `ORCHESTRATOR_BINDING_ROUTING` | 4 | Priority routing overrides; opt-in operator control |
| `broker_v6_kernel_floor` | `ORCHESTRATOR_BROKER_V6_KERNEL_FLOOR` | 1 | Kernel sandbox, wired in external_access; needs host Landlock/cgroup validation |
| `claude_code_mcp_chat` | `ORCHESTRATOR_CLAUDE_CODE_MCP_CHAT` | 1 | Opt-in MCP delegation surface |
| `codemode_effect_wal` | `ORCHESTRATOR_CODEMODE_EFFECT_WAL` | 1 | Crash-safe external effect WAL, wired in tool_registry; unproven live |
| `codemode_prompt_v2` | `ORCHESTRATOR_CODEMODE_PROMPT` | 3 | Prompt variant under A/B |
| `codemode_stubs` | `ORCHESTRATOR_CODEMODE_STUBS` | 4 | Experimental typed tool stubs |
| `compaction_shadow` | `ORCHESTRATOR_COMPACTION_SHADOW` | 2 | Non-mutating shadow for compaction evaluation |
| `consult_integration_metrics` | `ORCHESTRATOR_CONSULT_INTEGRATION_METRICS` | 2 | Opt-in consult metrics |
| `consult_reward_head` | `ORCHESTRATOR_CONSULT_REWARD_HEAD` | 1 | Held MemRL reward head, uncalibrated |
| `content_cache` | `ORCHESTRATOR_CONTENT_CACHE` | 2 | Exact-match response cache; opt-in, staleness risk needs eval |
| `context_arm_ab` | `ORCHESTRATOR_CONTEXT_ARM_AB` | 10 | Context compression A/B harness |
| `context_fold_digest` | `ORCHESTRATOR_CONTEXT_FOLD_DIGEST` | 1 | CF-AB-1 arm A8 experiment, gated on TOC-SP-5 |
| `cro_suffix_replay` | `ORCHESTRATOR_CRO_SUFFIX_REPLAY` | 1 | Offline replay research tool; run_cro_suffix_replay has no src/scripts caller |
| `dar4_bilinear_predictor` | `ORCHESTRATOR_DAR4_BILINEAR_PREDICTOR` | 1 | Held MemRL predictor; disabled without checkpoint |
| `datafilter_tool_sanitizer` | `ORCHESTRATOR_DATAFILTER_TOOL_SANITIZER` | 1 | Shadow-mode sanitizer prep |
| `dc1_resume_preamble_telemetry` | `ORCHESTRATOR_DC1_RESUME_PREAMBLE_TELEMETRY` | 3 | Opt-in resume telemetry |
| `deep_research_mode` | `ORCHESTRATOR_DEEP_RESEARCH_MODE` | 2 | MindDR Phase 1 experimental pipeline |
| `deepconf` | `ORCHESTRATOR_DEEPCONF` | 1 | Offline self-consistency ablation |
| `delegation_scope_fence` | `ORCHESTRATOR_DELEGATION_SCOPE_FENCE` | 1 | Delegation briefing prompt experiment |
| `dynamic_queue_backpressure` | `ORCHESTRATOR_DYNAMIC_QUEUE_BACKPRESSURE` | 4 | Heuristic delay from queue state; constant fallback; needs measurement |
| `epd3_canonical_embedding_text` | `ORCHESTRATOR_EPD3_CANONICAL_EMBEDDING_TEXT` | 0 | Must stay off until EG2 store re-embed completes |
| `episodic_source_filter` | `ORCHESTRATOR_EPISODIC_SOURCE_FILTER` | 0 | Retrieval A/B on source filter |
| `episodic_source_label` | `ORCHESTRATOR_EPISODIC_SOURCE_LABEL` | 0 | Write-side provenance label, opt-in telemetry |
| `ev_depth_escalation_gate` | `ORCHESTRATOR_EV_DEPTH_ESCALATION_GATE` | 1 | Needs measured thresholds before use |
| `eval_batch_serving` | `ORCHESTRATOR_EVAL_BATCH_SERVING` | 1 | Evidence-gated batch class for eval runs |
| `generalized_interrupts` | `ORCHESTRATOR_GENERALIZED_INTERRUPTS` | 2 | Experimental pluggable interrupts, needs approval_gates |
| `gpu_shadow_lane` | `ORCHESTRATOR_GPU_SHADOW_LANE` | 1 | MI210 shadow-lane scaffolding |
| `graph_router` | `ORCHESTRATOR_GRAPH_ROUTER` | 1 | GNN routing; held learned-routing pool |
| `interleaved_edit_rider` | `ORCHESTRATOR_INTERLEAVED_EDIT_RIDER` | 1 | Experiment-only BEP-2 baseline |
| `kpf_exact_agents_bypass` | `ORCHESTRATOR_KPF_EXACT_AGENTS_BYPASS` | 1 | Experimental prefix-history bypass and margin telemetry |
| `langgraph_bridge` | `ORCHESTRATOR_LANGGRAPH_BRIDGE` | 1 | LangGraph migration bridge, held |
| `logit_probe` | `ORCHESTRATOR_LOGIT_PROBE` | 1 | Learned-routing signal capture |
| `memrl_dswap_bias_audit` | `ORCHESTRATOR_MEMRL_DSWAP_BIAS_AUDIT` | 0 | Opt-in MemRL replay diagnostic |
| `mock_mode` | `ORCHESTRATOR_MOCK_MODE` | 11 | Test/safety harness switch; must stay off in production |
| `monty_repl` | `ORCHESTRATOR_MONTY_REPL` | 2 | Alternative sandbox lane; fails open, overlaps child lane |
| `observed_dependency_logging` | `ORCHESTRATOR_OBSERVED_DEPENDENCY_LOGGING` | 2 | Opt-in HIL trace telemetry |
| `opt_in_final_expr_render` | `ORCHESTRATOR_OPT_IN_FINAL_EXPR_RENDER` | 2 | Opt-in REPL ergonomics change |
| `per_turn_self_check_noul` | `ORCHESTRATOR_PER_TURN_SELF_CHECK_NOUL` | 3 | Observe-only self-check |
| `personas` | `ORCHESTRATOR_PERSONAS` | 2 | MemRL-dependent persona registry experiment |
| `predispatch_risk_classifier` | `ORCHESTRATOR_PREDISPATCH_RISK_CLASSIFIER` | 3 | Experimental fail-closed classifier; false-block risk |
| `progress_aware_retry_cap` | `ORCHESTRATOR_PROGRESS_AWARE_RETRY_CAP` | 1 | Held-loop retry accounting policy |
| `provisional_answer` | `ORCHESTRATOR_PROVISIONAL_ANSWER` | 6 | New REPL primitive; behavior experiment |
| `repl_classify` | `ORCHESTRATOR_REPL_CLASSIFY` | 1 | Experimental REPL classify primitives with budget |
| `repl_handles` | `ORCHESTRATOR_REPL_HANDLES` | 2 | Experimental handle store |
| `repl_tool_search` | `ORCHESTRATOR_REPL_TOOL_SEARCH` | 1 | Experimental REPL tool discovery |
| `replay_recording` | `ORCHESTRATOR_REPLAY_RECORDING` | 3 | Opt-in replay corpus recording |
| `review_semantics_serving` | `ORCHESTRATOR_REVIEW_SEMANTICS_SERVING` | 1 | Narrow-only fail-closed review policy, held rollout |
| `ri25_delegation_record_capture` | `ORCHESTRATOR_RI25_DELEGATION_RECORD_CAPTURE` | 2 | Opt-in delegation record capture |
| `routing_classifier` | `ORCHESTRATOR_ROUTING_CLASSIFIER` | 1 | Learned ColBERT router; EXPLICIT_OFF held pool |
| `rtg_ask_telemetry` | `ORCHESTRATOR_RTG_ASK_TELEMETRY` | 3 | Opt-in escalation telemetry |
| `sag_citation_and_fts_expand` | `ORCHESTRATOR_SAG_CITATION_AND_FTS_EXPAND` | 1 | Experimental retrieval expansion |
| `script_interception` | `ORCHESTRATOR_SCRIPT_INTERCEPTION` | 2 | Local answering of trivial queries; needs quality ablation |
| `serving_calls_json_schema_capture` | `ORCHESTRATOR_SERVING_CALLS_JSON_SCHEMA_CAPTURE` | 1 | Opt-in corpus capture for grammar speculation |
| `session_compaction_llm_index` | `ORCHESTRATOR_SESSION_COMPACTION_LLM_INDEX` | 1 | LLM index has no effect on turn prompts today; ablation only |
| `session_log_verbatim` | `ORCHESTRATOR_SESSION_LOG_VERBATIM` | 5 | Substrate for context-arm experiments |
| `session_token_budget` | `ORCHESTRATOR_SESSION_TOKEN_BUDGET` | 3 | Opt-in per-session cap |
| `shepherd_edit_confinement` | `ORCHESTRATOR_SHEPHERD_EDIT_CONFINEMENT` | 1 | Security confinement in edit transaction; large, unproven live |
| `skill_injection_scan` | `ORCHESTRATOR_SKILL_INJECTION_SCAN` | 1 | Warn-only scan telemetry; no enforcement |
| `skillbank` | `ORCHESTRATOR_SKILLBANK` | 2 | MemRL experience distillation; held loop |
| `state_history_snapshots` | `ORCHESTRATOR_STATE_HISTORY_SNAPSHOTS` | 2 | Debug/replay TaskState snapshots |
| `step_event_logging` | `ORCHESTRATOR_STEP_EVENT_LOGGING` | 2 | Opt-in HIL per-step telemetry |
| `step_feedback_in_prompt` | `ORCHESTRATOR_STEP_FEEDBACK_IN_PROMPT` | 1 | Prompt-byte-changing feedback ablation |
| `timeout_contention_class` | `ORCHESTRATOR_TIMEOUT_CONTENTION_CLASS` | 1 | Label-only telemetry |
| `toc_supersede_repl_log` | `ORCHESTRATOR_TOC_SUPERSEDE_REPL_LOG` | 3 | Opt-in trajectory recording |
| `tool_denial_names_allowed` | `ORCHESTRATOR_TOOL_DENIAL_NAMES_ALLOWED` | 1 | Denial text change, prompt-behavior ablation |
| `tool_selector_shadow` | `ORCHESTRATOR_TOOL_SELECTOR_SHADOW` | 1 | Shadow rerank, costs one worker call |
| `tool_surface_logging` | `ORCHESTRATOR_TOOL_SURFACE_LOGGING` | 1 | Opt-in telemetry JSONL of visible tool counts |
| `trace_navigation_cross_session` | `ORCHESTRATOR_TRACE_NAVIGATION_CROSS_SESSION` | 1 | Privacy opt-in for cross-session trace reads; must stay off by default |
| `trace_navigation_tools` | `ORCHESTRATOR_TRACE_NAVIGATION_TOOLS` | 6 | Model-facing trace read tools, off until measured |
| `trajectory_artifact` | `ORCHESTRATOR_TRAJECTORY_ARTIFACT` | 3 | Opt-in trajectory telemetry |
| `truncation_narrowing_hint` | `ORCHESTRATOR_TRUNCATION_NARROWING_HINT` | 1 | Model-facing marker wording; behavior ablation |
| `two_level_condensation` | `ORCHESTRATOR_TWO_LEVEL_CONDENSATION` | 2 | Compaction base layer for held CF experiments |
| `typed_decisions` | `ORCHESTRATOR_TYPED_DECISIONS` | 42 | Parent gate for TD plane (42 refs); held pending paired evidence, children depend on it |
| `typed_decisions_cpu_sidecar` | `ORCHESTRATOR_TYPED_DECISIONS_CPU_SIDECAR` | 8 | Experimental CPU sidecar placement for TD families; needs latent-loop servers |
| `typed_decisions_shadow` | `ORCHESTRATOR_TYPED_DECISIONS_SHADOW` | 2 | Shadow-only routing log, never changes routing |
| `typed_decisions_tool_args` | `ORCHESTRATOR_TYPED_DECISIONS_TOOL_ARGS` | 2 | Experimental closed-set arg selection, fail-open |
| `uncertainty_escalation_signal` | `ORCHESTRATOR_UNCERTAINTY_ESCALATION_SIGNAL` | 1 | Calibrated escalation gate, shadow stage |
| `usage_root_capture` | `ORCHESTRATOR_USAGE_ROOT_CAPTURE` | 1 | Opt-in root token telemetry |
| `user_modeling` | `ORCHESTRATOR_USER_MODELING` | 5 | Cross-session preferences experiment |
| `voice_turn` | `ORCHESTRATOR_VOICE_TURN` | 1 | Opt-in voice SSE route awaiting integrated acceptance |
| `web_research_rerank` | `ORCHESTRATOR_WEB_RESEARCH_RERANK` | 2 | Reranking quality ablation |

