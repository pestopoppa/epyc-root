# REPL-EMB-2.11 app impact (read-only)

Method: Python ast + rg name-based call graph, depth 3, approximate (no type resolution). No src edits.

| Method | File:line | Class | Prod/direct callers | Upstream modules | Risk |
|---|---|---|---|---|---|
| _generate_embedding | orchestration/repl_memory/embedder.py:594 | TaskEmbedder | 6 | 40 | CRITICAL |
| retrieve | orchestration/repl_memory/strategy_store.py:1757 | StrategyStore | 23 | 94 | CRITICAL |
| retrieve_for_journal | orchestration/repl_memory/strategy_store.py:1899 | StrategyStore | 9 | 3 | LOW |
| retrieve_conventions | orchestration/repl_memory/strategy_store.py:1922 | StrategyStore | 11 | 2 | LOW |
| retrieve_for_routing | orchestration/repl_memory/retriever.py:304 | TwoPhaseRetriever | 10 | 28 | HIGH |
| retrieve_for_routing | orchestration/repl_memory/retriever.py:1111 | GraphEnhancedRetriever | 10 | 28 | HIGH |
| retrieve_for_escalation | orchestration/repl_memory/retriever.py:367 | TwoPhaseRetriever | 0 | 0 | LOW |
| retrieve_for_escalation | orchestration/repl_memory/retriever.py:1130 | GraphEnhancedRetriever | 0 | 0 | LOW |
| retrieve_for_exploration | orchestration/repl_memory/retriever.py:383 | TwoPhaseRetriever | 2 | 4 | MEDIUM |
| retrieve_for_exploration | orchestration/repl_memory/retriever.py:1139 | GraphEnhancedRetriever | 2 | 4 | MEDIUM |
| retrieve_for_classification | orchestration/repl_memory/retriever.py:401 | TwoPhaseRetriever | 3 | 7 | HIGH |
| retrieve_for_scaffold_eligibility | orchestration/repl_memory/retriever.py:332 | TwoPhaseRetriever | 1 | 2 | LOW |
| retrieve_for_task | orchestration/repl_memory/skill_retriever.py:83 | SkillRetriever | 6 | 53 | HIGH |
| retrieve | orchestration/repl_memory/serve_learn_adapter.py:59 | _EpisodeSkillStore | 23 | 94 | HIGH |
| retrieve_by_similarity | orchestration/repl_memory/episodic_store.py:712 | EpisodicStore | 18 | 67 | HIGH |
| retrieve_by_similarity | orchestration/repl_memory/episodic_store.py:1545 | GraphEnhancedStore | 18 | 67 | HIGH |
| search_by_embedding | orchestration/repl_memory/skill_bank.py:1233 | SkillBank | 2 | 21 | MEDIUM |
| retrieve | orchestration/repl_memory/memap_selector.py:181 | MemAPSelector | 23 | 94 | HIGH |
| search | orchestration/repl_memory/raw_log_hybrid.py:302 | RawLogHybridStore | 809 | 712 | HIGH |
| search_by_embedding | src/session/sqlite_store.py:2393 | SQLiteSessionStore | 2 | 21 | MEDIUM |
| retrieve_for_scaffold_eligibility | src/autopilot_core/scaffold_nothink_composite.py:416 | ScaffoldEligibilityStore | 1 | 2 | LOW |
| retrieve_colbert_prior_decisions | src/context_discovery.py:670 | None | 1 | 3 | LOW |

## Direct callers and hook advice

### TaskEmbedder._generate_embedding (CRITICAL)
`_generate_embedding(self, text: str, side: Optional[str]=None)`

- orchestration/repl_memory/embedder.py:404 in `TaskEmbedder.embed_classification_prompt`
- orchestration/repl_memory/embedder.py:534 in `TaskEmbedder.embed_failure_context`
- orchestration/repl_memory/embedder.py:550 in `TaskEmbedder.embed_exploration`
- orchestration/repl_memory/embedder.py:567 in `TaskEmbedder._cached_prompt_embedding`
- orchestration/repl_memory/embedder.py:574 in `TaskEmbedder._cached_prompt_embedding`
- orchestration/repl_memory/embedder.py:654 in `TaskEmbedder.embed_batch`

Hook: Do NOT patch _generate_embedding (private, hot path, cached/batched; also invoked by embed_task_ir etc). Tap its public callers (embed_text/embed_task_ir in TaskEmbedder) with an observe-only wrapper after return, or an instance-level post-call observer list invoked in a try/except; signature and return np.ndarray unchanged.

### StrategyStore.retrieve (CRITICAL)
`retrieve(self, query_text: str, k: int=5, species: Optional[str]=None, include_quarantined: bool=False, rrf_k: int=_RRF_K, stale_penalty: float=0.5, excluded_trial_ids: set[int] | None=None, exclude_unprovenanced: bool=False)`

- orchestration/repl_memory/strategy_store.py:15 in `<module>`
- orchestration/repl_memory/strategy_store.py:401 in `StrategyStore._init_schema`
- orchestration/repl_memory/strategy_store.py:549 in `StrategyStore.update_validity`
- orchestration/repl_memory/strategy_store.py:1911 in `StrategyStore.retrieve_for_journal`
- orchestration/repl_memory/episodic_control.py:68 in `run_paired_arms`
- orchestration/repl_memory/episodic_control.py:69 in `run_paired_arms`
- orchestration/repl_memory/serve_learn_adapter.py:174 in `SkillBankMethod.context`
- orchestration/repl_memory/memap_selector.py:225 in `MemAPSelector.select`
- orchestration/repl_memory/knowledge_distiller.py:17 in `<module>`
- orchestration/repl_memory/distillation/memory_probes.py:291 in `recall_composition`
- orchestration/repl_memory/distillation/memory_probes.py:294 in `recall_composition`
- src/services/corpus_retrieval.py:12 in `<module>`
- ... 11 more (see JSON)

Hook: Wrap at call boundary in the 1-2 production callers (observe-only post-call tap recording query string + result ids), or a delegating proxy object exposing identical retrieve(); do not change retrieve signature/return; default-OFF, exceptions swallowed.

### StrategyStore.retrieve_for_journal (LOW)
`retrieve_for_journal(self, query_text: str, *, journal: Any, k: int=5, species: Optional[str]=None, include_quarantined: bool=False, rrf_k: int=_RRF_K, stale_penalty: float=0.5)`

- scripts/autopilot/species/prompt_forge.py:292 in `_coverage_retrieve`
- scripts/autopilot/species/prompt_forge.py:301 in `_coverage_retrieve`
- scripts/autopilot/species/prompt_forge.py:314 in `_coverage_retrieve`
- scripts/autopilot/autopilot.py:1214 in `_build_planner_strategy_hints`
- scripts/autopilot/actions.py:775 in `_seed_batch_strategy_hints`
- scripts/autopilot/actions.py:786 in `_seed_batch_strategy_hints`
- scripts/autopilot/actions.py:795 in `_seed_batch_strategy_hints`
- scripts/autopilot/actions.py:1625 in `_build_mutation_context`
- scripts/autopilot/actions.py:1633 in `_build_mutation_context`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_journal')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### StrategyStore.retrieve_conventions (LOW)
`retrieve_conventions(self, *, species: Optional[str]=None, journal: Any | None=None, excluded_trial_ids: set[int] | None=None, include_quarantined: bool=False, min_validity: float=0.0, stale_penalty: float=0.5, limit: int | None=None)`

- scripts/autopilot/autopilot.py:909 in `_planner_convention_bindings`
- scripts/autopilot/autopilot.py:914 in `_planner_convention_bindings`
- scripts/autopilot/autopilot.py:921 in `_planner_convention_bindings`
- scripts/autopilot/autopilot.py:1238 in `_build_planner_strategy_hints`
- scripts/autopilot/actions.py:624 in `_prompt_forge_convention_guardrails`
- scripts/autopilot/actions.py:631 in `_prompt_forge_convention_guardrails`
- scripts/autopilot/actions.py:635 in `_prompt_forge_convention_guardrails`
- scripts/autopilot/actions.py:643 in `_prompt_forge_convention_guardrails`
- scripts/autopilot/actions.py:824 in `_planner_convention_bindings`
- scripts/autopilot/actions.py:829 in `_planner_convention_bindings`
- scripts/autopilot/actions.py:836 in `_planner_convention_bindings`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_conventions')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### TwoPhaseRetriever.retrieve_for_routing (HIGH)
`retrieve_for_routing(self, task_ir: Dict[str, Any], *, candidate_value: Optional[Callable[[MemoryEntry], Optional[float]]]=None)`

- orchestration/repl_memory/hybrid_router.py:702 in `HybridRouter._try_outcome_route`
- orchestration/repl_memory/hybrid_router.py:963 in `HybridRouter.route`
- orchestration/repl_memory/hybrid_router.py:965 in `HybridRouter.route`
- orchestration/repl_memory/hybrid_router.py:1087 in `HybridRouter.route_with_mode`
- src/api/routes/chat_review.py:125 in `_needs_plan_review`
- src/api/routes/chat.py:689 in `_try_cheap_first`
- src/parallel_step_executor.py:620 in `StepExecutor._auto_select_persona`
- src/repl_environment/routing.py:531 in `_RoutingMixin._route_advice_impl`
- src/repl_environment/codemode_tools.py:194 in `q_scores`
- src/prompt_builders/builder.py:1088 in `build_routing_context`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_routing')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### GraphEnhancedRetriever.retrieve_for_routing (HIGH)
`retrieve_for_routing(self, task_ir: Dict[str, Any])`

- orchestration/repl_memory/hybrid_router.py:702 in `HybridRouter._try_outcome_route`
- orchestration/repl_memory/hybrid_router.py:963 in `HybridRouter.route`
- orchestration/repl_memory/hybrid_router.py:965 in `HybridRouter.route`
- orchestration/repl_memory/hybrid_router.py:1087 in `HybridRouter.route_with_mode`
- src/api/routes/chat_review.py:125 in `_needs_plan_review`
- src/api/routes/chat.py:689 in `_try_cheap_first`
- src/parallel_step_executor.py:620 in `StepExecutor._auto_select_persona`
- src/repl_environment/routing.py:531 in `_RoutingMixin._route_advice_impl`
- src/repl_environment/codemode_tools.py:194 in `q_scores`
- src/prompt_builders/builder.py:1088 in `build_routing_context`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_routing')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### TwoPhaseRetriever.retrieve_for_escalation (LOW)
`retrieve_for_escalation(self, failure_context: Dict[str, Any])`


Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_escalation')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### GraphEnhancedRetriever.retrieve_for_escalation (LOW)
`retrieve_for_escalation(self, failure_context: Dict[str, Any])`


Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_escalation')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### TwoPhaseRetriever.retrieve_for_exploration (MEDIUM)
`retrieve_for_exploration(self, query: str, context_preview: str)`

- src/repl_environment/routing.py:190 in `_RoutingMixin._recall_via_retriever`
- src/repl_environment/state.py:612 in `_StateMixin.suggest_exploration`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_exploration')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### GraphEnhancedRetriever.retrieve_for_exploration (MEDIUM)
`retrieve_for_exploration(self, query: str, context_preview: str, task_type: str='exploration')`

- src/repl_environment/routing.py:190 in `_RoutingMixin._recall_via_retriever`
- src/repl_environment/state.py:612 in `_StateMixin.suggest_exploration`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_exploration')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### TwoPhaseRetriever.retrieve_for_classification (HIGH)
`retrieve_for_classification(self, prompt: str, classification_type: str='routing')`

- src/classifiers/classification_retriever.py:79 in `ClassificationRetriever.classify_prompt`
- src/classifiers/classification_retriever.py:152 in `ClassificationRetriever.classify_for_routing`
- src/classifiers/classification_retriever.py:213 in `ClassificationRetriever.should_use_direct_mode`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_classification')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### TwoPhaseRetriever.retrieve_for_scaffold_eligibility (LOW)
`retrieve_for_scaffold_eligibility(self, task_ir: Dict[str, Any], task_class: str, difficulty_band: str)`

- src/autopilot_core/scaffold_nothink_composite.py:424 in `ScaffoldEligibilityStore.is_eligible`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_scaffold_eligibility')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### SkillRetriever.retrieve_for_task (HIGH)
`retrieve_for_task(self, task_embedding: np.ndarray, task_type: Optional[str]=None, *, query_text: Optional[str]=None, failure_symptom: Optional[str]=None, contrastive_enabled: Optional[bool]=None)`

- orchestration/repl_memory/skill_retriever.py:68 in `<module>`
- orchestration/repl_memory/skill_retriever.py:225 in `SkillRetriever.format_for_prompt`
- orchestration/repl_memory/retriever.py:1227 in `SkillAugmentedRouter.route_with_skills`
- orchestration/repl_memory/replay/skill_replay.py:215 in `SkillAwareReplayEngine._evaluate_skills`
- orchestration/repl_memory/serve_learn_adapter.py:69 in `_EpisodeSkillStore.retrieve`
- src/api/routes/chat_pipeline/routing_decision.py:862 in `select_initial_route`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_task')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### _EpisodeSkillStore.retrieve (HIGH)
`retrieve(self, task: Dict[str, Any], *, enabled: bool)`

- orchestration/repl_memory/strategy_store.py:15 in `<module>`
- orchestration/repl_memory/strategy_store.py:401 in `StrategyStore._init_schema`
- orchestration/repl_memory/strategy_store.py:549 in `StrategyStore.update_validity`
- orchestration/repl_memory/strategy_store.py:1911 in `StrategyStore.retrieve_for_journal`
- orchestration/repl_memory/episodic_control.py:68 in `run_paired_arms`
- orchestration/repl_memory/episodic_control.py:69 in `run_paired_arms`
- orchestration/repl_memory/serve_learn_adapter.py:174 in `SkillBankMethod.context`
- orchestration/repl_memory/memap_selector.py:225 in `MemAPSelector.select`
- orchestration/repl_memory/knowledge_distiller.py:17 in `<module>`
- orchestration/repl_memory/distillation/memory_probes.py:291 in `recall_composition`
- orchestration/repl_memory/distillation/memory_probes.py:294 in `recall_composition`
- src/services/corpus_retrieval.py:12 in `<module>`
- ... 11 more (see JSON)

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### EpisodicStore.retrieve_by_similarity (HIGH)
`retrieve_by_similarity(self, query_embedding: np.ndarray, k: int=20, action_type: Optional[str]=None, min_q_value: float=0.0)`

- orchestration/repl_memory/retriever.py:346 in `TwoPhaseRetriever.retrieve_for_scaffold_eligibility`
- orchestration/repl_memory/retriever.py:443 in `TwoPhaseRetriever._retrieve`
- orchestration/repl_memory/retriever.py:995 in `GraphEnhancedRetriever._retrieve`
- orchestration/repl_memory/replay/engine.py:254 in `ReplayEngine._replay_step`
- orchestration/repl_memory/q_scorer.py:1973 in `QScorer._compute_contrastive_adjustment`
- orchestration/repl_memory/q_scorer.py:2058 in `QScorer._compute_spo_plus_adjustment`
- orchestration/repl_memory/q_scorer.py:2369 in `QScorer._find_existing_memory`
- orchestration/repl_memory/q_scorer.py:2600 in `QScorer.score_external_result`
- orchestration/repl_memory/episodic_store.py:1546 in `GraphEnhancedStore.retrieve_by_similarity`
- orchestration/repl_memory/distillation/memory_probes.py:312 in `retrieve`
- orchestration/repl_memory/mode_bias_audit.py:292 in `_predict_action_from_store`
- src/repl_environment/routing.py:284 in `_RoutingMixin._recall_legacy`
- ... 6 more (see JSON)

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_by_similarity')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### GraphEnhancedStore.retrieve_by_similarity (HIGH)
`retrieve_by_similarity(self, *args, **kwargs)`

- orchestration/repl_memory/retriever.py:346 in `TwoPhaseRetriever.retrieve_for_scaffold_eligibility`
- orchestration/repl_memory/retriever.py:443 in `TwoPhaseRetriever._retrieve`
- orchestration/repl_memory/retriever.py:995 in `GraphEnhancedRetriever._retrieve`
- orchestration/repl_memory/replay/engine.py:254 in `ReplayEngine._replay_step`
- orchestration/repl_memory/q_scorer.py:1973 in `QScorer._compute_contrastive_adjustment`
- orchestration/repl_memory/q_scorer.py:2058 in `QScorer._compute_spo_plus_adjustment`
- orchestration/repl_memory/q_scorer.py:2369 in `QScorer._find_existing_memory`
- orchestration/repl_memory/q_scorer.py:2600 in `QScorer.score_external_result`
- orchestration/repl_memory/episodic_store.py:1546 in `GraphEnhancedStore.retrieve_by_similarity`
- orchestration/repl_memory/distillation/memory_probes.py:312 in `retrieve`
- orchestration/repl_memory/mode_bias_audit.py:292 in `_predict_action_from_store`
- src/repl_environment/routing.py:284 in `_RoutingMixin._recall_legacy`
- ... 6 more (see JSON)

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_by_similarity')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### SkillBank.search_by_embedding (MEDIUM)
`search_by_embedding(self, query_embedding: np.ndarray, k: int=10, min_similarity: float=0.3, exclude_deprecated: bool=True)`

- orchestration/repl_memory/skill_retriever.py:125 in `SkillRetriever.retrieve_for_task`
- orchestration/repl_memory/skill_bank.py:1290 in `SkillBank.find_duplicates`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'search_by_embedding')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### MemAPSelector.retrieve (HIGH)
`retrieve(self, ctx: Context)`

- orchestration/repl_memory/strategy_store.py:15 in `<module>`
- orchestration/repl_memory/strategy_store.py:401 in `StrategyStore._init_schema`
- orchestration/repl_memory/strategy_store.py:549 in `StrategyStore.update_validity`
- orchestration/repl_memory/strategy_store.py:1911 in `StrategyStore.retrieve_for_journal`
- orchestration/repl_memory/episodic_control.py:68 in `run_paired_arms`
- orchestration/repl_memory/episodic_control.py:69 in `run_paired_arms`
- orchestration/repl_memory/serve_learn_adapter.py:174 in `SkillBankMethod.context`
- orchestration/repl_memory/memap_selector.py:225 in `MemAPSelector.select`
- orchestration/repl_memory/knowledge_distiller.py:17 in `<module>`
- orchestration/repl_memory/distillation/memory_probes.py:291 in `recall_composition`
- orchestration/repl_memory/distillation/memory_probes.py:294 in `recall_composition`
- src/services/corpus_retrieval.py:12 in `<module>`
- ... 11 more (see JSON)

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### RawLogHybridStore.search (HIGH)
`search(self, query: str, arm: str='hybrid', k: int=5)`

- orchestration/repl_memory/strategy_store.py:84 in `_specificity_flags`
- orchestration/repl_memory/strategy_store.py:1794 in `StrategyStore.retrieve`
- orchestration/repl_memory/faiss_store.py:446 in `FAISSEmbeddingStore.search`
- orchestration/repl_memory/bilinear_predictor.py:127 in `parse_quant_bits`
- orchestration/repl_memory/memory_record.py:150 in `sanitize_work_text`
- orchestration/repl_memory/memory_record.py:386 in `verify_single_convention`
- orchestration/repl_memory/memory_record.py:388 in `verify_single_convention`
- orchestration/repl_memory/q_scorer.py:729 in `_coerce_tps`
- orchestration/repl_memory/skill_bank.py:385 in `SkillBank._migrate_skill_types`
- orchestration/repl_memory/skill_bank.py:1258 in `SkillBank.search_by_embedding`
- orchestration/repl_memory/episodic_store.py:746 in `EpisodicStore.retrieve_by_similarity`
- orchestration/repl_memory/episodic_store.py:1331 in `extract_symptoms`
- ... 797 more (see JSON)

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'search')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### SQLiteSessionStore.search_by_embedding (MEDIUM)
`search_by_embedding(self, embedding: np.ndarray, content_type: str='session', limit: int=10, min_similarity: float=0.3)`

- orchestration/repl_memory/skill_retriever.py:125 in `SkillRetriever.retrieve_for_task`
- orchestration/repl_memory/skill_bank.py:1290 in `SkillBank.find_duplicates`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'search_by_embedding')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### ScaffoldEligibilityStore.retrieve_for_scaffold_eligibility (LOW)
`retrieve_for_scaffold_eligibility(self, task_class: str, difficulty_band: str)`

- src/autopilot_core/scaffold_nothink_composite.py:424 in `ScaffoldEligibilityStore.is_eligible`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_for_scaffold_eligibility')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.

### None.retrieve_colbert_prior_decisions (LOW)
`retrieve_colbert_prior_decisions(query: str, *, top_k: int=4, timeout_ms: float=250.0, kb_query_fn: Callable[[str, int], Any] | None=None)`

- src/context_discovery.py:762 in `assemble_prior_decisions_context`

Hook: Observe-only tap at caller boundary / subclass-free wrapper via optional callback registered on instance (e.g. QueryCaptureTap.wrap(obj,'retrieve_colbert_prior_decisions')) that records (query text hash, side, caller) AFTER the original returns; never alter signature or return; swallow+log tap exceptions; default-OFF flag.
Caveat: generic names (retrieve/search) over-match; counts for those are upper bounds.
