# Episodic Memory Integrity — 2026-07-05 corruption, root cause and repair

> **Fold destination** (BRF-T7-F14, BRF-T7-1, route 1b, 2026-11-03): every former handoff of this plan target is a `## Track:` with its own gate marker: `memory-program`, `dev-harness-trace-mining` (rows EVL-52 retired into EVL-10). The former `memory-program.md` body is `## Track: memory-program`; tracks those handoffs already had are lifted verbatim after their owner.

> **Fold destination** (BRF-T1-F24, BRF-T1-1, route 1a, 2026-11-02): renamed from `episodic-memory-integrity.md`; absorbs 2 handoff(s) as `## Track:` sections at the end of this file (`repl-session-memory-maturity.md`, `unified-trace-memory-service.md`). The body above the first track is the former `episodic-memory-integrity.md`.

**Scratch**: `/mnt/raid0/llm/tmp/codex-ni06-main-20261006/` (NI08 record-design review). Historical NI07 integration source is preserved by APP commit `b87998e3b5a0cbb9da36c8db9fd2fcfbb69aba0d`; the completed task no longer depends on its throwaway checkout. M-12k scratch roots: `/mnt/raid0/llm/tmp/m12k-gpu-20261119T1500Z/` (GPU rework row, predeclared rule, smoke evidence) and `/mnt/raid0/llm/tmp/m12k-20261119T0208Z/` (original spec).
**Status**: active — **CLEARED FOR SEEDING (M-18 full-surface audit, 2026-07-28; semantic gate
**Row**: EVL-10
**Domain**: routing-and-optimization
verified live 2026-07-29).** Write path FIXED and proven self-healing in production; reseed DONE;
standing integrity gate (M-17) blocks AutoPilot on a broken store and runs in `health_check.sh`.
The degenerate-vector guarantee extends to **every** store via `FAISSEmbeddingStore.add()`
(episodic, SkillBank, StrategyStore — commit `82fbf276`). Live state 2026-07-29: episodic
`ntotal=58749 desync=0` (HISTORICAL, superseded 2026-11-09: 08-09 reseed, see the audit refresh below), round-trip 500/500, degenerate 0/500, **semantic self-match mean
cosine 0.9824 over 8 samples** (0.5505 during the incident); strategy store 1424/1424/1424
coherent, 0 degenerate; skills a clean post-purge slate. Remaining items are follow-on analysis
(M-15), the re-distil (M-11a, inference-gated), and the never-run A/B (M-12).
**Created**: 2026-07-27
**Priority**: HIGH — this subsystem underpins routing, MemRL and SkillBank
**Categories**: agent_architecture, memory_augmented, routing_intelligence
**Parent index**: [research-evaluation-index.md](research-evaluation-index.md)
**Related**: [learned-routing-controller.md](routing-program.md#track-learned-routing-controller) (EPD-1/2/3 label defects),
[standardized-stack-update-pipeline-finalization.md](stack-lifecycle-program.md#track-standardized-stack-update-pipeline-finalization)
(SS-BENCH-GATE)

> **2026-11-29 Compaction Note:** Closed checkboxes (`139`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/memory-program.md`](../archived/2026-11-pre-reset/memory-program.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Track: memory-program

### Backlog


- [x] **SKILLBANK-PROVENANCE-ROLLBACK-1** [non-inference] Remove the `source_trajectories[:10]` 50% provenance truncation in `DistillationPipeline._raw_to_skill()` and add `distillation_run_id`, pre-merge `skill_revisions` snapshots before `_deduplicate_and_store()` mutation, and transitive `parent_id` / trajectory / batch cascade rollback in `SkillBank` ahead of `M-11a` (`intake-3189`, `intake-3119`). ✅ 2026-11-30 DONE (`epyc-orchestrator` `77e5a46d`; `orchestration/repl_memory/{distillation/pipeline.py,skill_bank.py}`, `tests/unit/test_atomic_hotswap_canvas_skillbank.py`): `249/249` pytest PASS; lossless trajectory provenance, pre-merge `skill_revisions` snapshots, and transitive cascade rollback verified
      · done when: `pytest` verifies 100% trajectory provenance retention on 20-trajectory batches, pre-merge snapshot capture, and full transitive cascade rollback restoring pre-poison skill state
      · gate: none        · inputs: `handoffs/active/memory-program.md` `repos/epyc-orchestrator/orchestration/repl_memory/distillation/pipeline.py` `repos/epyc-orchestrator/orchestration/repl_memory/skill_bank.py`
  - 2026-11-30 (Checkpoint #9, `epyc-orchestrator` `77e5a46d`, `progress/2026-11/2026-11-30.md` §7): Removed `source_trajectories[:10]` truncation in `orchestration/repl_memory/distillation/pipeline.py` and landed `distillation_run_id`, pre-merge `skill_revisions` snapshots, and transitive `parent_id`/trajectory/batch cascade rollback in `orchestration/repl_memory/skill_bank.py`; `249/249` pytest PASS (`tests/unit/test_atomic_hotswap_canvas_skillbank.py` + suite).

- [x] **MEMRL-VENN-BILINEAR-HEAD-1** [non-inference] Port `venn-vdm`'s rank-16 `BilinearHead` (`49,153` params, `<0.5 ms` CPU, store-offline) AWR outcome compiler and grouped-CV debiased-ECE gate onto `epyc-orchestrator`'s `EmbeddingGemma-2` episodic store behind a default-`False` flag, strictly advisory (never a security guardrail) (`intake-3114`, `intake-3115`). ✅ 2026-11-30 DONE (`epyc-orchestrator` `616ab064`; `orchestration/repl_memory/venn_bilinear_head.py`, default-`False`): `913/913` pytest PASS, `49,153` params, `0.0421 ms` p95 CPU (`< 0.5 ms`), AWR `0.9983` vs KNN `0.9531`, grouped-CV ECE `0.00186`, `SecurityCallerRefusedError` enforced
      · done when: offline train+eval unit tests pass (`<0.5 ms` p95 CPU), grouped-CV debiased ECE + held-out accuracy vs KNN are filed, and non-guardrail test refuses security callers
      · gate: EVL10-REEMBED-POINTER        · inputs: `handoffs/active/memory-program.md` `repos/epyc-orchestrator/src/typed_decisions/native.py`
  - 2026-11-30 (Checkpoint #8, `epyc-orchestrator` `616ab064`, `progress/2026-11/2026-11-30.md` §6): Landed `src/features.py` (default-`False`), `orchestration/repl_memory/{venn_bilinear_head,hybrid_router}.py`, and `tests/unit/test_venn_bilinear_head.py`. Verified `913/913` pytest PASS, exact `49,153` params, `0.0421 ms` p95 CPU scoring (`< 0.5 ms`), AWR `0.9983` vs KNN `0.9531`, grouped-CV debiased ECE `0.00186`, and unconditional `SecurityCallerRefusedError` refusal for security/guardrail callers. Remains behind default-`False` pending `EVL10-REEMBED-POINTER` EG2 swap & relaunch per Reset Directive.

- [x] **MEM-HARNESS-CANDIDATE-REPLAY** [non-inference] Add content-addressed session-memory and harness identities to candidate replay. Smoke-test construction and retrieval, score candidates on a search split, and use locked, unseen conversations for final quality and query-token comparisons. ✅ 2026-12-01 DONE (`epyc-inference-research` `fa93b55dd`, `scripts/benchmark/beam_candidate_replay.py`, `tests/test_beam_candidate_replay.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/MEM-HARNESS-CANDIDATE-REPLAY.json`): `107/107` BEAM pytest + `ruff` PASS, `5/5` fail-closed self-checks PASS; pinned BEAM 100K disjoint 10/10 partition (`0` leaks), `20/20` unchanged-memory reuse, `0.609x` query chars vs `rag`, separated Gemma-4-26B vs Qwen3.8-27B judge axes, confirmed `P-MEMEVAL-1` abstention confound & search->held-out reversal (`trace-k10` vs `rag`).
      · done when: Pin M-12 judge, prompts, receipts, dataset and explicit independent BEAM partition. Hold out conversations from search, filter post-hoc intersections visibly and score all scheduled cases. Compare incumbent, smoke-gated and fully evaluated candidate on quality, total construction cost, query tokens, and unchanged-memory reuse. Reject leaked cases or unverified archive hashes. Preserve ratified abstention handling.
      · gate: none        · inputs: `research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3015.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3022.md`
  - 2026-12-01 (Checkpoint #16 CLOSED — `epyc-inference-research` `fa93b55dd`, `scripts/benchmark/beam_candidate_replay.py`, `tests/test_beam_candidate_replay.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/MEM-HARNESS-CANDIDATE-REPLAY.json`): `107/107` BEAM pytest + `ruff` PASS, `5/5` fail-closed self-checks PASS. Pinned BEAM 100K disjoint 10/10 partition (`0` leaks), `20/20` unchanged-memory reuse, `0.609x` query chars vs `rag`, separated Gemma-4-26B vs Qwen3.8-27B judge axes, and confirmed `P-MEMEVAL-1` abstention confound & search->held-out reversal (`trace-k10` vs `rag`).
  - [ ] **M-11a** M-11a — **First re-distil (INFERENCE — the teacher LLM writes the skills). DO NOT run
        early; DO NOT forget to run it when ready.** Operator-directed sequence (2026-07-28):
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.

        **seed / run live traffic first → let real trajectories accumulate → then let autopilot
        propose `distill_skillbank`** (or trigger it via `seed_skills.py --teacher claude`).

        > **2026-11-09 premise update:** no traffic is accumulating (stack off; last episodic write
        > 2026-10-03; Autopilot on HOLD). The accumulate-then-propose path cannot fire before the stack is
        > back (target: end of November 2026). The readiness threshold is already met on the existing pool
        > (M-25 measured 6,237 post-reseed rows, 5,452 at q>=0.7, 99.9% success) but that pool is
        > eval/external-dominated. The non-Autopilot path `seed_skills.py --teacher claude` needs no traffic
        > and no Autopilot; it is an inference-class run (teacher calls), not HOLD-blocked.
        > **Decision needed (operator):** (a) distil now from the existing 99.9%-success eval/external pool
        > via `--teacher claude`; (b) wait for real traffic after relaunch. Recommendation: (b) for the
        > headline bank (the pool has no failure signal and holds 200-char stubs), but (a) is acceptable as
        > a labelled pilot (M-25 arm labels) if a bank is needed earlier for M-23/VB-SKILLBANK-AB-WRITE.

        Teacher policy is RESOLVED — operator ruling 2026-07-28: Claude CLI is the autonomous
        default, wired for a one-env-line shift when the operator decides
        (`AUTOPILOT_DISTILL_TEACHER=local` on the supervisor; `AUTOPILOT_DISTILL_LOCAL_URL`
        defaults to the frontdoor, `..._LOCAL_MODEL` for provenance; explicit action `teacher`
        still wins).

        **Readiness probe** (run this; do not guess):
        ```bash
        sqlite3 "file:orchestration/repl_memory/sessions/episodic.db?mode=ro" \
          "SELECT COUNT(*) FROM memories WHERE created_at > '2026-07-27T22:07' \
           AND outcome IN ('success','failure')"
        ```
        **Composition probe (M-25a, 2026-10-21; read-only):**
        ```bash
        sqlite3 "file:orchestration/repl_memory/sessions/episodic.db?mode=ro" \
          "SELECT outcome, COALESCE(model_id,'unknown') AS model_id, COUNT(*) FROM memories \
           WHERE created_at > '2026-07-27T22:07' GROUP BY 1,2 ORDER BY 3 DESC"
        # live pool is filtered (structural_lab.py distill_skillbank, min_q_value=0.7, outcome-agnostic):
        sqlite3 "file:orchestration/repl_memory/sessions/episodic.db?mode=ro" \
          "SELECT outcome, COUNT(*) FROM memories WHERE created_at > '2026-07-27T22:07' AND q_value >= 0.7 GROUP BY 1"
        ```
        NULL `model_id` (rows before 2026-08-03) is the `unknown` bucket.
        Baseline at filing (2026-07-28T13:4x): **374**. The distillation pipeline consumes
        `objective`/`routing_decision`/`outcome` per trajectory, so readiness = enough FRESH
        post-reseed rows with real outcomes and untruncated objectives — suggest **≥2,000** (≈10
        batches at the default 20/batch over a meaningfully diverse pool) before the first run.
        The pre-distillation checkpoint in `_action_distill_skillbank` protects rollback either way.
        **M-25c/d — the first re-distil is arm-labelled (2026-10-21).** Record these with the run, never
        an unlabelled pool: (1) seed-set size in {1, 3, 5} (`intake-2169#05`, one task and one
        generator); (2) consolidator = the served worker model versus a larger teacher
        (`seed_skills.py:84-85` accepts only claude, codex or mock, so the local arm needs the
        `structural_lab` path); (3) dedup variant, baseline = two-way store-or-merge at cosine > 0.85,
        merge never rewrites text (`pipeline.py:317-358`), with `intake-2182#01` and `intake-2184#04`
        as candidate arms (ALFWorld and WildChat evidence only). Teacher-side solve rate or skill
        quality is NOT the SkillBank gate; the student-side matched A/B (M-23) is (`intake-2170#03`).
        `distill_skillbank` now returns the success/failure/escalation trajectory counts and a `pool`
        block, and the pre-distillation checkpoint note carries the pool composition.
- [ ] **EVL10-REEMBED-POINTER — the next full re-embed is the EG2 swap, with EPD-3 folded in (pointer box; nothing re-embeds from this handoff).** Owners: REPL-EMB-2.x in `harness-program.md` (`scripts/migration/reembed_stores_eg2.py run --apply --assume-stopped`, BGE-1024 to EmbeddingGemma2@256; bound to the v11 stack change since `gemma-embedding2` is absent from production v10) and EPD-3 in `routing-program.md` (drop `priority` from `MemoryRecord.embedding_text()`, 34,938 rows carry `priority:interactive`). Operator decision: EPD-3 is folded into the EG2 swap so the store is re-embedded ONCE; do not run EPD-3 as a separate re-embed, and never change the recipe code before the re-embed. Done when both owners record that the single re-embed landed and the integrity gate (M-17) passes on the result. (added 2026-11-09)
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **M-12** M-12 — Run the memory-on vs memory-off A/B that **has never existed** in either repo. This is
      the only thing that will answer "does episodic retrieval help" with evidence.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
    - 2026-11-11 EVL-10 GPU judge leg (row evl10-judge-gpu-20261111, filed pass, verdict_by agent): judge Qwen3.8-27B-Q8_0+DFlash2 recipe research@48c43a547 re-judged the saved BEAM arms. Macro means: full 0.591 (399/400 judged), rag 0.590 (397/400), trace 0.599 (400/400). 4 unparseable verdicts, no futility stop; phase-1 gate 5/5. The arms do not separate (spread 0.008). This is a judge-instrument leg only and does NOT satisfy M-12b: the saved arms lack matched-prompt, retrieval-budget and digest receipts, and there is a same-family reader/judge caveat. It is never mixed with the Gemma-4-26B verdicts. Evidence: /mnt/raid0/llm/tmp/evl10-judge-gpu-20261111/out/result.json. [no-belief: row verdict filed by agent]
  - **M-12 protocol (filed 2026-09-07 via research-intake; the run itself stays compute-gated).**
    Two instruments, run in this order, judge/scorer held fixed across every arm.
  - **OP-42 readiness package (2026-09-16, zero inference):** token stats, GPU fit, run plan, blockers B1–B7 (B1 = 200ch/20ch Tulving id collision → silent wrong ground truth), options A–D → [`progress/2026-09/2026-09-16-sub-op42-readiness.md`](../../progress/2026-09/2026-09-16-sub-op42-readiness.md). OP-42 stays open; no operator action needed now (operator 2026-09-16).
    - **Blocker status 2026-09-16 (`sub-m12-blockers`, [`progress`](../../progress/2026-09/2026-09-16-sub-m12-blockers.md)):**
      - B1, B2, B3 closed on research `sub/m12-blockers-20260916` (`b69be5b2`, `3f16537d`, `ec7fb4ab`; review
        fixes `06ae638d`), merged to research `main` at `cfbfa448`; root SC67/SC68 updates merged with
        `sub/m12-blockers-root-20260916`.
      - B4: judge = `Qwen3.8-27B-Q8_0` (re-scoped 2026-11-03; was `gemma-4-26B-A4B-it-ORIG-Q8_0`, operator 2026-09-16), recipe
        `eval/gemma-4-26b-a4b-orig-q8-gpu-judge-np4`. (2026-11-09: recipe now exists, `epyc-inference-research` `artifacts/serving-recipes/eval/qwen3.8-27b-q8-gpu-judge-np4.json`, branch `apr2/prep-memrout-20261109`, DFlash2 on, untested as a judge. Still missing before M-12/M-12b/M-12k can be rows: a 5-question judge smoke, a reader server row on the GPU with a long-context window, the `judge_beam_run.py` path needs the orchestrator `request_llm_judge_text` (B6 merge), and the judge-family question below.)
      - B5: recipe + smoke `a6491b9e`, `docs/m12-long-context-gpu-recipe.md`. **M-12 GPU window deferred by the
        operator 2026-09-16**; `smoke_prefix_reuse.sh` (`a6491b9e`) is ready for when it resumes.
      - B6: the merge list now also covers these two branches — both merged (research `cfbfa448`).
      - B7: add `pandas` to the research `.venv` (`uv sync --extra benchmark`, which also realigns pyarrow to
        24.0.0) — see M-12j. (re-scoped 2026-11-03 from judge gemma-4-26B-A4B-it-ORIG-Q8_0: deleted; judge now Qwen3.8-27B-Q8_0 (GPU), recipe to be re-pinned and held fixed across arms)
      - **Judge decision 2026-11-09 (operator): Qwen3.8-27B judges, with the same-family caveat accepted.** Rules that travel with it: (1) **same-family bias must be recorded in every claim** that uses this judge (a claim line or tuple field naming reader family, judge family and that they overlap); (2) the **fallback in which the 27B reader judges its own answers is BANNED**, so if the judge cannot be served, the judged leg is NOT RUN rather than self-judged; (3) going forward, **qwen3.8-27b results will likely be judged by qwen3.8-flash-next**, so the judge identity is a pinned field per run and arms are never mixed across judges. This closes the judge-family question; it does not close B4's remaining items (5-question judge smoke, long-context reader server row, `request_llm_judge_text` merge). [no-belief: operator decision note]
  - [ ] **M-12b — BEAM 128K second, abstention EXCLUDED from the headline** (intake-1330#record).
        BEAM's Vanilla column = memory-off, its `pair_chunk` RAG column = naive-memory control,
        our trace/navigation surface = the only new arm. Report instruction_following,
        preference_following and event_ordering separately; headline on the five-ability
        discriminating core. Prompt-match all arms — do NOT give the memory arm a closed-book
        instruction the memory-off arm lacks.
        *2026-09-16 (B2, merged `cfbfa448`):* arms are selected with `BEAM_CONTEXT_MODE=full|rag|trace`
        and scored with `score_beam_run --arm full|rag|trace`. Absorbs UTM-B2/UTM-B3: the `trace` arm is the FTS5 store + navigation.py (RRF k=60) backend, and the run artifact records the ingest FILTER (which turns were indexed, at what granularity) as a first-class experimental parameter.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
    - 2026-11-02 evidence recovery: research `benchmarks/results/runs/20260918_195111`,
      `20260918_221626`, and `20260918_232546` contain reader, judged, scored and belief
      artifacts for full, rag and trace respectively (400 questions each). The saved judge is
      Gemma 4 26B and the reader is Qwen 3.6 35B; per-row context modes identify each arm.
      The saved 10-ability macro scores (0.624526, 0.625852, 0.649611) are **not** the
      specified five-ability headline. The five abilities are not enumerated in this task or
      the saved score files; trace their original definition before computing the headline.
      Recorded truncations are 2/400, 3/400 and 3/400 respectively. Run directories lack
      receipts establishing matched reader prompts/settings, both-role ingestion, matched
      retrieval budgets/chunking and runtime dataset digest verification. Recover those
      receipts before treating the M-12c controls or this checkbox as satisfied. [belief: cc]
      - 2026-11-11 EVL-10 GPU judge leg (row evl10-judge-gpu-20261111, filed pass, verdict_by agent): judge Qwen3.8-27B-Q8_0+DFlash2 recipe research@48c43a547 re-judged the saved BEAM arms. Macro means: full 0.591 (399/400 judged), rag 0.590 (397/400), trace 0.599 (400/400). 4 unparseable verdicts, no futility stop; phase-1 gate 5/5. The arms do not separate (spread 0.008). This is a judge-instrument leg only and does NOT satisfy M-12b: the saved arms lack matched-prompt, retrieval-budget and digest receipts, and there is a same-family reader/judge caveat. It is never mixed with the Gemma-4-26B verdicts. Evidence: /mnt/raid0/llm/tmp/evl10-judge-gpu-20261111/out/result.json. [no-belief: row verdict filed by agent]
  - [ ] **M-12c — pre-run do-not-copy checklist, seven items** (intake-1337#record, each traceable to
        a site in MemPalace issue #125): (1) report BEAM's own fold, never a binarised
        micro-average; (2) ingest BOTH roles, never user turns only; (3) no synthesis
        `max_tokens` below what the highest-nugget ability needs; (4) judge model != reader model,
        held FIXED across arms; (5) no SSL bypass — stage the dataset under
        `/mnt/raid0/llm/data/eval/` with a verified digest; (6) identical retrieval budget and
        identical chunking for the control and the arm under test; (7) prompt-match all arms,
        including the closed-book instruction. Item (8), absorbing M-12d: use the external reference curves only as floors and sanity checks — Tulving's shipped 12-arm results (`result_lenient_all_book_200.csv`) and BEAM issue #125's Raw ChromaDB arm (49.0% author fold / 55.7% BEAM fold); far below the floor means a configuration defect, never a result.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
    - 2026-11-02 staged-input check: `/mnt/raid0/llm/data/eval/beam/data/100K-00000-of-00001.parquet`
      hashes to `c0519be25907005ba873c927c50877471d550873039d96c041554d0075a78ace`, matching
      the staged `PROVENANCE.txt` for revision `3205395e897e7318c7b094ef4e6047b9b82dbb03`.
      This verifies the file now; it is not a receipt that the 2026-09-18 runs checked its digest
      or satisfied the other checklist items. [belief: cc]
    - **2026-11-09 (apr2 third-pass) PARTIAL, box stays OPEN:** research branch `apr2/third-pass-20261109` `c9aac169b`. `scripts/benchmark/beam_prerun_checklist.py` checks items 1-8 mechanically (PASS / FAIL / UNKNOWN with evidence; `cleared` only when all eight PASS) from the run's scored summary plus a per-arm `beam_run_receipt.json` (schema in the module docstring: reader model/max_tokens/prompt sha256/closed-book flag, ingest roles/chunking/retrieval budget, dataset path+sha256). 11 fixture tests pass (`--noconftest`). **Run on the three 2026-09-18 runs** (`full`=20260918_195111, `rag`=221626, `trace`=232546): item 1 PASS (all `beam_macro`), item 4 PASS (one fixed judge `gemma-4-26B-A4B-it-ORIG-Q8_0`, reader differs), item 8 PASS (rag/trace headlines 0.626/0.650 vs the 0.557 floor); items 2, 3, 5, 6, 7 UNKNOWN: no receipt exists (item 3 also shows truncated rows 2/3/3 of 400). So the Sep runs are NOT cleared, and the gap is now machine-visible. **Not done:** the launcher does not yet WRITE `beam_run_receipt.json`; until it does no new run can clear items 2, 3, 5, 6, 7, and the minimum `max_tokens` the highest-nugget ability needs is a parameter (default 1024), not a measured need. [no-belief: checker and fixtures; historical result is UNKNOWN, not a finding]
  - [ ] **M-12k — frontdoor answer-quality arm (filed 2026-09-26).** Beside the Tulving/BEAM instruments, run 2026-11-19 smoke alert filed: `m12k-gpu-frontdoor-memory-ab-20261119` rc=3; four http_error requests and episodic rows 64514 -> 64515, no answer-quality result. Repair API requests and episodic isolation before republishing; evidence `docs/reports/dripreview14-15-partial-filing-20261119.md`. Remains open.
        memory-on vs memory-off on the live frontdoor path over a frozen answer-quality suite (same prompts,
        same seeds; memory-off = routing without episodic lookups), reporting accuracy, latency and cost per
        arm. The 2026-09-26 audit found memory is used for routing only and has never been A/B-tested.
        *2026-11-09:* needs the stack (frontdoor) running and an inference window; the suite, seeds and the memory-off switch are still unnamed (underspecified; resolve before filing a row). Not Autopilot-dependent; the episodic store it reads is frozen at 64,514 rows.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
        - 2026-11-11 EVL-10 judge (autopilot-backlog-session, M-12 / M-12b / M-12k stay OPEN): the operator chose 2026-11-11 to run the judge on GPU with the pinned `qwen3.8-27b-q8-gpu-judge-np4` recipe (research `48c43a547`). Row `evl10-judge-gpu-20261111` was published at 08:04Z with smoke PASS and is queued; job dir `/mnt/raid0/llm/tmp/evl10-judge-gpu-20261111`. The pyarrow blocker is fixed via `uv sync --extra benchmark --inexact --frozen` (additions only, uv.lock unchanged; see M-12j). [no-belief: run queued, not a result]
        - 2026-11-11 EVL-10 GPU judge leg (row evl10-judge-gpu-20261111, filed pass, verdict_by agent): judge Qwen3.8-27B-Q8_0+DFlash2 recipe research@48c43a547 re-judged the saved BEAM arms. Macro means: full 0.591 (399/400 judged), rag 0.590 (397/400), trace 0.599 (400/400). 4 unparseable verdicts, no futility stop; phase-1 gate 5/5. The arms do not separate (spread 0.008). This is a judge-instrument leg only and does NOT satisfy M-12b: the saved arms lack matched-prompt, retrieval-budget and digest receipts, and there is a same-family reader/judge caveat. It is never mixed with the Gemma-4-26B verdicts. Evidence: /mnt/raid0/llm/tmp/evl10-judge-gpu-20261111/out/result.json. [no-belief: row verdict filed by agent]
        - [inference] 2026-11-19 GPU rework (row `m12k-gpu-frontdoor-memory-ab-20261119`, supersedes `m12k-frontdoor-memory-ab-20261119`): Qwen3.6-35B-A3B-MTP-Q8_0 frontdoor + one bge-large-en-v1.5 f16 embedder served by the row on the MI210 (v10 GPU store); paired /chat A/B, episodic_lookups on vs off, UFH-13 frozen 395 MC items, est 3760 s (2.934 s/request measured on the 35B GPU code-mode row x 820 requests + 600 s load, x 1.25). Stop rules: futility-only at looks 100/200/300 (FUTILITY_NO_ROUTING_DIVERGENCE, FUTILITY_CONDITIONAL_POWER, FUTILITY_NO_MEMORY_PATH, FUTILITY_SWITCH_INEFFECTIVE, FUTILITY_UNSERVED_ROUTING when pairs voided for routing to an unserved role exceed 10%; voided in both arms, never scored wrong); stop-on-answer only at n=395 (exact McNemar 0.05); INFRA_FAILED resumable. Rule: /mnt/raid0/llm/tmp/m12k-gpu-20261119T1500Z/PREDECLARED.md. Precondition met 2026-11-19: API reloaded API-only at orchestrator 68c686e2 (serves ChatRequest.episodic_lookups). [no-belief: row prepared, not a result]
          - 2026-11-19 15:26Z smoke FAIL, row auto-unpublished (rc 3, `compute-flags/dryrun/m12k-gpu-frontdoor-memory-ab-20261119/FAIL-1.json`). Servers came up (preflight ok, first reply ok, teardown clean). All 4 smoke /chat requests failed HTTP 502/504/429 in BOTH arms, because the API routed the MC items past the frontdoor to architect_general / architect_critic / coder_escalation (orchestrator.log ~L340112-340145, "Model fallback ... connection_error/timeout"). So routing escalates these items regardless of memory, and a frontdoor-only row cannot measure M-12k: it needs the architect and coder roles served, which means back to the STACK-UP-RELOAD-QUEUE (harness-program.md). Detector gap: the job's UNSERVED rule only matched HTTP 200 + in-band [ERROR, but these failed as non-200. Custody: episodic.db went from 64,514 to 64,515 rows during the smoke (writer not identified; probe requests are meant to leave the store fixed), so investigate before any rerun. [no-belief: smoke failure, no measurement]
  - [x] **VB-SKILLBANK-AB-WRITE producer call (owed, filed 2026-10-21):** [too-big: missing native request logs, adoption and role/model cell contract require owner integration] the M-23 A/B runner calls `scripts/vidya/adapters/skillbank_ab.write_belief_measurements(out_dir, run_id=..., producer=..., request_log_path=..., cells=[...])` once per run, one cell per role x model pin, before its first arm runs; carrier and reader landed in root `7335da327`. ✓ 2026-11-29 [quarantined: vidya-belief-quarantine]
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.

    - 2026-11-02 execution-order correction: the carrier's current `write_belief_measurements`
      requires positive scored counts, adoption and a hash of the completed request log. It
      cannot truthfully be called before the first arm. Before any arm, freeze the protocol,
      suite, cells, detector, scorer and MDD in the run manifest and open the native request log;
      after all arms and scoring finish, finalize that log and call the writer once with the
      resulting cells. Do not invent completed measurements or change the log after hashing it.
      The M-23 served-task runner has not been found; offline retrieval replay is not that runner.
      This corrects the call timing above; the producer integration remains open. [belief: cc]
- [ ] **M-20 — telemetry and evaluation for the model-initiated `recall()` / `route_advice()` REPL tools**
      (`src/repl_environment/routing.py:93` `_recall`, `:339` `_route_advice`; anchors re-resolved 2026-11-09). Zero observed calls in
      1.7 GB of progress JSONL, and only 6 rows carry `repl_steps`. Log each call (query, hits, whether the
      answer used them), then decide from data: keep, re-prompt, or remove. (filed 2026-09-26)
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
      - 2026-11-09 (apr2 rtg09-evl10-code) partial: orchestrator `212d583f` adds default-off telemetry (`ORCHESTRATOR_RECALL_TELEMETRY=1`, optional `ORCHESTRATOR_RECALL_TELEMETRY_PATH` JSONL), one record per `recall()`/`route_advice()` call (tool, role, query, status, hits, best, confidence); test `tests/unit/test_repl_recall_telemetry.py`. Whether the answer used the hits is not captured (needs answer-side attribution), and the keep/re-prompt/remove decision needs data from a live stack. Stays open. [no-belief: instrumentation only]
- [ ] **CFI-1 — quality A/B of `ORCHESTRATOR_CACHE_FRIENDLY_INJECTION` on vs off (SkillBank `skill_context` and episodic recall).** Paired, same tasks, same role/model pin, report accuracy, turns/task and tokens/task. The flag stays non-default until quality is neutral or better. Needs an inference window (not zero-compute). (filed 2026-10-21)
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **CFI-2 — decide the memory-k widening needed to reach 256-token blocks on the episodic path.** `retrieve_for_routing` yields only a few memories of about 25 tokens each, so flag-on emits one short block (`meets_min=False`). Options: widen k, or include a stable memory-library prefix. Decision package with the token and latency cost; the choice blocks only this item. (filed 2026-10-21)
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - [ ] **M-27d.1 — add an interactive/cron source label to the episodic write path, then re-run the 8-query composition.** 3 of 8 queries return non-seed rows (up to 8/10 eval_or_external) and the store cannot separate interactive from autopilot; decide whether eval/external rows belong in the default recall pool or behind a `context.source` filter (retrieval-side change needs a flagged A/B, not a silent filter). Filed 2026-10-27 harvest.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
    - 2026-11-19 request_source label is now the runtime-toggleable flag episodic_source_label (default off); OPEN: re-run the 8-query composition once labelled rows exist, and the eval/external-in-default-pool decision (flagged A/B). [no-belief: source and flag controls]
    - 2026-11-09 (apr2 rtg09-evl10-code) partial: orchestrator `212d583f`: with `ORCHESTRATOR_EPISODIC_SOURCE_LABEL=1` (default off) the API journals the request source (`interactive|autopilot|benchmark|repl_experiment`) at task start and the scorer stamps it in the row's `extra.request_source` (excluded from the embedding; no retrieval change). Test `tests/unit/test_m27d1_source_label.py`. Not done: the 8-query composition re-run (needs labelled writes) and the eval/external-in-default-pool decision (flagged A/B). Stays open. [no-belief: write-path label only]
- [ ] **MEM-DSWAP-BIAS-AUDIT-1** [non-inference] Adopt MemT eval_v2.py's dswap/dzero (warn_mode_bias) memory-specificity check in MemRL evaluation suites, and run a bounded HIP/CPU build + zero-state/swapped-state recall check on memt.gguf to verify whether recall comes from live state.gguf vs sidecar prior before any INF-50 DFlash2 coexistence test.
      · done when: MemRL eval suite emits dswap/dzero mode-bias diagnostics on frozen test episodes (pytest pass), and the memt.gguf audit JSON confirms HIP/CPU compilation (0 CUDA-only ops) and records exact empty/swapped/live recall deltas (stop-on-futility if live-minus-empty <+30 pp).
      · gate: none        · inputs: `research/deep-dives/dec01-2026-morning-brief/sweep1c-harness-adapters-bridgekv-memt.md` `research/deep-dives/dec01-2026-morning-brief/sweep2c-harness-artifacts-thinking-leak-memt-pt.md`
  - 2026-12-01 (Checkpoint #46 partial — `P14`, box stays `[ ]` OPEN; `epyc-inference-research` `811d95994`, `repos/epyc-inference-research/data/c26-campaign-20261130/MEM-DSWAP-BIAS-AUDIT-1.json` [SHA-256 `d728a68ce8e7...`]): MemRL `dswap`/`dzero` (`warn_mode_bias`) mode-bias telemetry landed on isolated `epyc-orchestrator` branch `feat/dec01-p10-p14` (`b0e3d149`); MemT 27B NF4 GGUF (`memt.gguf`) is not cached on disk, so box stays `[ ]` OPEN pending `memt.gguf` recall audit & merge to `epyc-orchestrator` `main`.

## Track: repl-session-memory-maturity

### Backlog
- [x] **MEM-RAW-EPISODE-ARM** [non-inference] Add a CPU parser and incidence-postings arm returning original episode IDs and text at the same answer budget. Compare with lexical, raw/full-context and incumbent retrieval; include episode provenance, temporal errors and missed evidence. ✅ 2026-12-01 DONE (**PROMOTE** `dep_alias_gated_edges`; `epyc-inference-research` `3343c2fb9`, `scripts/benchmark/mem_raw_episode_arm.py`, `tests/test_mem_raw_episode_arm.py` [`15/15` pytest + `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/MEM-RAW-EPISODE-ARM.json`): locked held-out BEAM 100K (`convs 11..20`, `token_cap=12000`, zero leakage): `+5.68 pp` all-gold recall (`0.3807 -> 0.4375`), `+2.00 pp` Core-5 (`0.4900 -> 0.5100`), `-5.00 pp` temporal failures (`0.4667 -> 0.4167`), `0.950` (`19/20`) temporal reasoning, `3.58 ms` p95 query, `1.23 s/conv` CPU build.
      · done when: Use identical conversations, raw turns, parser version and token cap. Compare lexical/hybrid, exact mentions, released first-mention heuristic and dependency/alias gated edges. Record raw episode IDs, all-gold recall, time/order failures, build and query wall time measured externally. Promote only if held-out evidence recall or answer quality improves without exceeding the cost ceiling.
      · gate: none        · inputs: `research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3018.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3024.md`
  - 2026-12-01 (Checkpoint #20 CLOSED — **PROMOTE** winner `dep_alias_gated_edges`; `epyc-inference-research` `3343c2fb9`, `scripts/benchmark/mem_raw_episode_arm.py`, `tests/test_mem_raw_episode_arm.py` [`15/15` pytest + `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/MEM-RAW-EPISODE-ARM.json`): Locked held-out BEAM 100K (`convs 11..20`, `token_cap=12000`, zero leakage): `+5.68 pp` all-gold recall (`0.3807 -> 0.4375`), `+2.00 pp` Core-5 (`0.4900 -> 0.5100`), `-5.00 pp` temporal failure rate (`0.4667 -> 0.4167`), `0.950` (`19/20`) temporal reasoning, `3.58 ms` p95 query, `1.23 s/conv` CPU build (`hybrid_lexical_incidence` also clears all gates with `0` zero-score misses). Empirically confirmed `intake-3024` release drift (`first_mention_heuristic` disagrees on `82.5%` of queries and loses `0-6` H2H).

### REPL Session Memory — Maturity Deltas
  - [ ] **D-c1** D-c1 — **Measure from real workloads, not a synthetic arm.** Instrument resumed sessions to
        record (a) resume-preamble size with the current prose summary, (b) what a code-log preamble
        *would* have cost, and (c) re-derivation work observed after a resume (repeat greps/reads for
        state that was dropped). T3's hard-workflow/tool-use/REPL probe slice is the natural carrier —
        it is already the exploration target for the current era. Zero added inference: this rides
        traffic that is already running. *2026-11-09 premise update:* no traffic is running (stack off, no writes since 2026-10-03); this box starts when the stack is back (target end of November 2026), and the carrier must be the relaunch era's T3 slice. Decision rule (absorbs D-c, D-c2 and D-e1): if the measured re-derivation work after a resume exceeds the cost of a code-log preamble on real traffic, design D-c (code-log resume) and revisit the 12/8 defaults in the same change; if it is negligible, close D-c and D-e1 here with the numbers.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
    - 2026-11-02 readiness audit: the code-log instrumentation in `REPLState` is not the full
      measurement. `Checkpoint` and both production checkpoint constructors omit `code_log` and
      `code_log_metrics`, so they do not survive that persistence path; the audit also found no
      paired rendered-preamble sizing or post-resume re-derivation attribution. Implement and test
      transport and measurement, including belief write-side capture, before collecting on a
      verified real-traffic carrier. The backlog's CPU-row classification does not override the
      zero-added-inference requirement. [no-belief: source inspection; no measurement collected]
  - **[declined: ws58 2026-11-03 content-review: merged into D-c1 as its decision rule]** D-c2 — Decide D-c on D-c1's numbers, or close it if the measured re-derivation cost is
        negligible.
  - **M-MP1 (monitor, 2026-10-30 intake) — pointer-only cross-session resume as a D-c variant.** Mainplane continues a session with one sentence plus the old session's log path and no summary (intake-2523). Our resume path returns summary + findings (`build_resume_context`, `src/api/routes/sessions.py:171`), and past-session search (`SQLiteSessionStore.search_sessions` / `search_by_embedding`, `src/session/sqlite_store.py:1449,1572`) is reachable only from the API/CLI, not the REPL. Trigger: D-c1 resumed-session numbers exist AND tool-output-compression TOC-MP-4 shows pointer-only recall >= summary+pointer. Then file a D-c arm that resumes from the log pointer alone and exposes past-session search to the REPL. No checkbox until the trigger fires.
- **[declined: ws58 2026-11-03 content-review: no workload demand named; by its own text lowest priority with an existing substitute (variable_lineage); the admission-gate spec stays readable here]** D-d — **Curation layer.** An agent-facing annotate/pin call layered over the existing auto-save,
      plus comment-to-variable binding. Lowest priority — we already have `variable_lineage`.
  - **D-d acceptance (added 2026-09-26, research intake).**
    - *Admission gate for shared or pinned notes.* A deterministic grounding check comes first: a note's cited span must appear verbatim in its source, and a note that claims a result must reference an execution present in the session record. Only after that, an optional worker-tier semantic check. Admission is never routed to the architect. The one ablated DeLM component is admission verification (LongBench-v2, GPT-5.4, a single model; 60.1 → 55.2 without it) [intake-1803#6]; its cheapest form is a verbatim reference check [intake-1803#4]. Cost bound (intake-1820#1, intake-1820#3, intake-1820#4): writes are event-triggered (a subtask result or a new grounded fact), never every step; the verbatim-anchor check runs against the writer's own tool/REPL output at 0 LLM calls; summary/gist compression and any LLM faithfulness stage stay OFF unless an A/B on a fact-pooling workload shows they pay; budget ≤1 extra model call per admitted note. The only independent cost curve for a DeLM-style board (synchronous, every agent writes every step, 5N calls per round) runs 10.8–12.6× no-communication at every N, and its one win is fact pooling.
    - *Any notes block injected into delegated or REPL-worker prompts is a prefix by construction:* rendered append-only, byte-identical across viewers, and placed before any per-worker, per-step or tools content. Acceptance is a static check that the rendered block is a prefix-stable function of the note log, plus a reuse reading from `/slots` `n_prompt_tokens_cache` / `timings.cache_n` (`wiki/benchmark-methodology.md:1870`). DeLM's released prompts break all three conditions — the dive overturned the paper's own prefix-placement claim [intake-1803#record]; that is the failure mode this guards against. The migration-side analogue is `dynamic-stack-concurrency.md` "(Z) Guard the prefix-stability assumption"; do not fork it.
    - *Belief kernel (rigor, 2026-09-26):* When D-d is built, file a VB row for the `/slots` reuse reading before its first run (the repl-turn-efficiency.md :159 measurement has none today).
  - [ ] **D-f1 — Verify the lease under the live 6-worker API** once the API is back up (relaunch target: end of November 2026; the operator owns reload timing): two concurrent
    `/chat` requests on one `session_id` must serialize (second reports a later `lease_token`, both
    checkpoints land, none lost), and `session_leases` must show no live row after both return. In the same live-API check confirm `graph_snapshots` volume under the landed retention defaults (newest 100 runs / 100 rows per run, orch 0151a3dbe) — absorbs D-f3a.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - [ ] **D-f2 — Decide whether findings, documents and tags are fenced too.** D-f fences the session row,
    checkpoints and delete only; `add_finding`/`add_tag`/`add_document` remain unfenced append-style
    writes. Either fence them or record why concurrent appends are safe.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **D-g — Journal uncertain external side effects before resume can replay them.** Add a durable
  per-action record with stable action/idempotency key, tool and normalized arguments hash, attempt
  number, `prepared|dispatched|confirmed|failed|uncertain|reconciled` state, timestamps, result/evidence
  reference, and reconciliation policy. Persist `prepared` before dispatch and terminal evidence after
  return. After a crash between dispatch and confirmation, resume must not blindly repeat: probe the
  external state or require an explicit retry/skip resolution, append the reconciliation outcome, and
  retain the original uncertain row. Test crashes before dispatch, after dispatch, after effect but
  before confirmation, duplicate callback, and non-idempotent tool behavior.
  NEEDS-OWNER: brief absent
  - **D-g mutation acceptance refinement (operator-approved intake, 2026-10-04):** Before mutating
    capabilities are admitted, worker death cannot undo a dispatched parent effect; record
    prepared/dispatched/confirmed/uncertain state and reconcile before retry. Preserve the existing
    journal states, evidence and crash fixtures above. This refines D-g, not a second implementation.
    Contract: [approved P2 operational integration](../../research/intake-stage3-plan-2026-10-03-decision-tools.md#p2-operational-integration--contain-execution-then-exercise-monty-on-real-operations)
    at `3911ec91`, “Dependencies, execution and broader work”.
- [ ] **D-h — The namespace digest is NOT a rendering job; shape capture must be ADDED first**
  (intake-1316#record). `variable_lineage` records name, type, provenance and tier but **never
  shape** (`state.py:450-462`, re-verified 2026-09-07), so a digest built from lineage alone
  would silently lie about shape. Worse, lineage is written only for variables surviving the
  checkpoint filter, so such a digest would omit exactly the un-picklable variables most worth
  naming. Note that the source's own digest is weaker than its paper claims (name/type/SIZE, a
  delta appended to the cell result, not a full listing prepended to every call) — we are not
  copying a validated design, we are building the thing the paper describes.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - **Comparator rendering (D-RI-PREVIEW-1, 2026-10-21; intake-2245#record).** Before any digest renderer is built, evaluate the bounded-preview grammar `name = type(len=N, first k: [...], last k: [...])` with the TRUE length stated, against today's `get_state()` rendering (`src/repl_environment/state.py:61`: name, type and `repr[:80]`, no true length). Renderings in the comparison: `current`, `bounded_k3`, and `half_first25` (the test case itself: first half of the batch shown, length not stated). The grammar's fit to model training data is the source authors' assertion; it is tested on our served worker roles, not assumed.
  - **Test case.** A 50-item batch whose visible half hides a rule (items 25-49 add returns, tag R, that subtract). Task: net quantity over the whole batch. The scorer separates three failures mechanically from the final answer: `retyping_loss` (answer equals the net over only the items the model could see and copy), `blind_rule_fit` (answer equals the rule fitted on the visible half applied to everything), and `correct`. Per role x rendering: correct / blind_rule_fit / retyping_loss / other counts, with the sample size stated. Fixture and scorer exist: `epyc-orchestrator` `tests/fixtures/repl_preview/batch50.json`, `scripts/benchmark/repl_preview_fixture.py`, `tests/unit/test_repl_preview_fixture.py`. The inference run takes its own window.
- [ ] **D-i — Enumerate and BOUND every kernel-to-context channel; make auto-rendering of the cell
  final expression opt-IN** (intake-1316#record). Do **not** adopt "make `print` the sole
  kernel-to-context egress": the source does not implement it (seven channels; the final
  expression is auto-printed by default and the model must opt OUT). The reframed version is
  strictly stronger than the source and equally cheap.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **D-RI-CONTAIN — Add a killable, resource-limited CPython execution lane behind the existing REPL interface.** Keep an opt-in spawned/exec'd child warm across a request's cells; acquire the existing session lease before restore. Keep SQLite, signing and fenced persistence in the parent. Initially support JSON-compatible restored state, existing text/context operations and explicitly bounded read-only capabilities; refuse unsupported state, mutations and unbounded callbacks. Broker existing callbacks as bounded value messages with parent-owned authorization, request identity, deadline and lease revalidation; never serialize callable authority. Reuse pinned sandbox launch/teardown mechanisms with private scratch, no direct network/secrets/session-DB access, finite CPU/memory/file/fd budgets and bounded output/IPC before accumulation. Use owned cgroup process/memory limits, not a small UID-wide process limit. On timeout, cancellation, lease loss or crash revoke callback admission, terminate/reap only the captured child, verify owned descendants are gone, reject late replies and resume from the last completed checkpoint. Fail closed if required containment controls are unavailable; never silently fall back to inline execution. Validate successful-cell, state, FINAL/artifact and callback parity; preserve the existing full CPython path outside this explicitly selected lane.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-11-17 acceptance refinement (research intake codemode, intake-2684/2688/2685/2679; in-flight implementation on orchestrator branch `hardening/repl-containment`; nothing ticked): the contained lane must also (a) treat tool exceptions and tool outputs as untrusted data and never feed exception text back as instructions (intake-2684: exception-text injection created a backdoor account without any sandbox escape; a bounded structured exception schema is the replacement); (b) cap code regeneration retries per request (a regeneration loop is an availability attack that needs no escape); (c) cap tool calls per snippet and bound output size (Pydantic's Monty defaults are 100 nested tool calls, 30 s, 256 MiB, intake-2689); (d) enforce a memory limit and a parent-side hard kill instead of relying on `signal.alarm` (`src/repl_environment/environment.py:1671-1692` @ `12afe28` has no memory cap); (e) validate each exposed tool's arguments inside the tool, because tools run with the agent process's full authority and the exposed-function list is the security boundary; (f) mark mutating tools idempotent or reject rerun of a half-finished snippet (intake-2686: retried snippets duplicated writes). Acceptance adds one fault fixture per item, run through the real parent boundary.
  - 2026-11-18 partial (orchestrator main 1145b9ce..e5b95640 + ce631d31, pushed): items (a) untrusted tool-text labelling and capping, (b) regeneration cap 8, (c) per-snippet tool-call budget (default 1000 after ce631d31; 100 truncated code-mode batch loops), (d) unswallowable deadline and memory-bomb refusal, (f) write dedupe, plus bare-except rewriting are delivered in the in-process path. The killable child / cgroup lane itself and the strict containment flag (OFF) are NOT delivered, so this item stays unticked.
  - [ ] **D-RI-CONTAIN-T3 — Owned cgroup memory and pids limits.** The lane writes `memory.max`/`pids.max` only when the parent cgroup delegates those controllers; on this host they are not delegated, so RLIMIT_AS is the memory cap. Needs a host-side delegation of the memory and pids controllers to the container's cgroup (operator/host change), then a live test that the lane applies and enforces them. Closes the parent item's "owned cgroup process/memory limits" clause.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - [ ] **D-RI-PREVIEW-1.2 — harder fixture so the comparator can separate renderings.** [inference] 2026-11-19: composite fixture built (orchestrator branch `dripreview12-composite-fixture` `fe2c0b9e`; zero-model pilot: full 30/30, history-only reader 0-2/30), row `/mnt/raid0/llm/tmp/dripreview12-20261119T021331Z/` (PREDECLARED.md). stop-on-answer at n=30 paired when a rendering pair differs by ≥ 0.30 with exact McNemar p < 0.0167; stop-on-futility at look 10 (all cells ≥ 9/10 ceiling or 0/10 floor) or look 20 (max-min ≤ 2/20) or a voided cell (> 20% bad_final); gate-class = futility-only. R5 is at ceiling on all three cells (30/30, 30/30, 29/30), so this fixture cannot discriminate `current` / `bounded_k3` / `half_first25`. Design a fixture where the rendering choice changes the answer rate. Preferred shape (operator 2026-11-18): a COMPOSITE RESEARCH task — several dependent sub-questions answered over many REPL turns against a local, frozen synthetic corpus (no live web, so it stays deterministic), where a later step needs facts found in early turns, so how the history is rendered decides whether they survive; end-state oracle on the final structured answer, no LLM judge. Simpler fallbacks: longer batches, distractor history. Predeclare the margin and stop rules per measurement-sufficiency, and ingest `repl_preview.beliefs.jsonl` from R5 into the belief kernel. Filed 2026-11-18. STAYS OPEN (operator, 2026-11-19: the first fixture result is futility, not a separating fixture; the box closes only when a fixture separates renderings or the comparator is declared unseparable). Implementation checkpoint 2026-11-19: full-question-up-front twelve-document dependent chain implemented in `scripts/benchmark/repl_upfront_variant.py`; 9 new + 8 regression zero-model tests pass. All questions are visible on turn 1, one ordered read per cell, final requires all twelve documents; no served-model verdict. Source bindings and predeclaration: `docs/reports/dripreview15-upfront-implementation-20261119.md`. Distinct upfront-dependent-research-v1 row `dripreview15-upfront-20261119` PUBLISHED with four-CPU smoke PASS at 2026-11-19T10:42:50Z; 12 ordered reads, cap 16 calls, CPU q0-q2, est 36000 s, port 9467 and fresh outputs. Box stays open pending a measured separation or explicit unseparable verdict. Redesign to run next: REVEAL THE FULL QUESTION UP FRONT, because the model finalises after about 3.5 turns, so a progressive-reveal fixture ends before the rendering of a long history can matter; force a long history by giving every sub-question at turn 1 and requiring the answer to depend on early-turn facts. Result so far, 2026-11-19 (rc=0 fail; dripreview12-20261119T021331Z: valid done=true FUTILITY_NO_GAP at n=20 paired; all-seven-fields correct current 0/20, bounded_k3 2/20, half_first25 2/20; max-min=2/20 meets frozen futility rule, bad_final=0 throughout. Pairwise descriptive p=0.5,0.5,1.0; no separation or equivalence claim; no n=40 extension at interim futility. Native /mnt/raid0/llm/tmp/dripreview12-out-20261119T021331Z/result.json sha256=a4f9a2f35c3c96a564d535ee4a8978d6b5d9dac609f4e7407ca02a0fd7499e35; source epyc-orchestrator fe2c0b9e3b5c127aef300229a66a9e5197a8a93a. [belief: cc]) Run-end filed 2026-11-19: `dripreview15-upfront-20261119` rc=75 hard-end, INCOMPLETE/INCONCLUSIVE; retained current 2, bounded_k3 2, half_first25 1 episodes, all zero exact-correct; only n=1 fully paired. No planned look reached. Resume missing episodes with original bindings/stops; checkpoint hashes: `docs/reports/dripreview14-15-partial-filing-20261119.md`. Box remains open.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.

## Track: unified-trace-memory-service

### Backlog

- [x] **UTM-SAG-CITATOR-AND-EXPANSION-1** [non-inference] Port `SAG-Wiki`'s zero-LLM SHA-256 + byte-range + word-LCS (`CHANGED_THRESHOLD=0.6`) citation relocator for stale handoff anchors and add `SAG2` 1-hop rare-term interleaved FTS5 expansion behind a default-`False` flag in `mcp_tools.py` (`ms.search`/`ms.expand`) (`intake-3112`, `intake-3113`). ✅ 2026-11-30 DONE (`epyc-orchestrator` `e361aaad`; `src/trace/{sag_citator,mcp_tools}.py`, default-`False`): `359/359` pytest PASS, `0.200 us` flag-off check, exact `CHANGED_THRESHOLD=0.6` SHA-256+byte+word-LCS relocator, `33.3% -> 100.0%` multi-hop FTS5 recall, zero cross-session leaks
      · done when: unit tests pass for citation relocation (`<0.6` vs `>=0.6`) and FTS5 1-hop rare-term recall on trace fixtures with zero latency hit when flag is off
      · gate: none        · inputs: `handoffs/active/memory-program.md` `repos/epyc-orchestrator/src/trace/mcp_tools.py`
  - 2026-11-30 (Checkpoint #8, `epyc-orchestrator` `e361aaad`, `progress/2026-11/2026-11-30.md` §6): Landed `src/features.py` (default-`False` flag `sag_citation_and_fts_expand`), `src/trace/{sag_citator,mcp_tools}.py`, and `tests/unit/test_sag_citator_and_expansion.py`. Verified `359/359` pytest PASS, `0.200 us` flag-off check, exact `CHANGED_THRESHOLD=0.6` SHA-256 + byte-range + Hunt-Szymanski word-LCS relocator, and `33.3% -> 100.0%` multi-hop FTS5 recall with zero foreign-session leaks. Remains behind default-`False` per Reset Directive.

- [x] **UTM-B2-SEARCH-CONTROLS** [non-inference] Extend ms.search with an optional time range applied before scoring, a stateful exclude-seen-sessions set, count-only and group-by-session modes, limit/offset and a snippet clip, and ms.expand with a window of N neighbouring events of the same session, keeping default behaviour byte-identical with the flags off (intake-2737, intake-2743). ✅ 2026-12-01 DONE (`epyc-orchestrator` `80fe12fa`; `epyc-inference-research` `6450ebd5e`, `repos/epyc-inference-research/data/c26-campaign-20261130/UTM-B2-SEARCH-CONTROLS.json`): `29/29` new + `256/256` trace/flag pytest + `ruff` PASS; pre-edit SHA-256 golden defaults byte-identical (`ms.search` `1489ae4f...`, `ms.expand` `eff253b8...`).
      · done when: unit tests in the trace-navigation suites cover each parameter (range filters before ranking, seen-set exclusion, count_only returns only an integer, window clipped at session boundaries, stable offset continuation); defaults match the pre-change golden output; existing suites pass
      · gate: none
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-12-01 (Checkpoint #19 CLOSED — `epyc-orchestrator` `80fe12fa`, `epyc-inference-research` `6450ebd5e`, `repos/epyc-inference-research/data/c26-campaign-20261130/UTM-B2-SEARCH-CONTROLS.json`): Extended `src/trace/{query,navigation,scoped,mcp_tools}.py` and `src/repl_environment/{trace_navigation_tools,context}.py` with `ms.search` controls (`from_ts`/`to_ts` pre-scoring SQL `WHERE`, opt-in stateful `exclude_seen_sessions` with `get_seen_sessions`/`reset_seen_sessions`, bare integer `count_only`, ranked `group_by_session`, deterministic `(bm25, ts_utc, id)` `limit`/`offset`, `snippet_max_chars`) and `ms.expand` (`window` same-session chronological neighbour expansion strictly clipped at session boundaries) plus `tests/unit/test_trace_search_controls.py` (`29/29` new + `256/256` trace/flag regression pytest + `ruff` PASS). Verified pre-edit vs post-edit default SHA-256 byte-identical (`ms.search` `1489ae4f...`, `ms.expand` `eff253b8...`) behind existing default-`False` trace navigation flags.

### Unified Trace / Memory Service
      - [ ] **UTM-P1a.3 — make the pairing reachable on REAL data.** The keys are now stamped on both sides, but
        three things still stand between that and a real pairing, and none is a stamping problem:
        (a) **separate stores** — replay writes its own `--trace-db` and `run_shadow` *unlinks* a pre-existing DB
        under the TM-8 fresh-run rule, while `paired_runs()` reads ONE `db_path`; needs a non-destructive replay
        mode or a merge/attach step, and the destructive default is the part to decide first;
        (b) **no shared ids** — live tasks carry TaskIR/uuid ids, not `rr50-NNN`, so nothing feeds the pinned
        corpus through the live path;
        (c) **turn alignment** — delegator rows land on ordinals 0..n and replay rows on NULL, so a real pairing
        would be cross-harness but not turn-aligned until replay drives a looped review.
        Running the replay itself needs inference, so this is gated on a window.
        · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - [ ] **UTM-LB2.2 — Ingest projector events into the unified trace store** (`src/trace/`, new EventSource for
    dev-harness events, detail_json passthrough, dedupe on (source_path, source_line)), private DB path only.
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **UTM-M9 — Add a NO-MEMORY control arm to the eval tower for every memory A/B.** Six published methods lose to no-memory at 128K and **would have shipped undetected without one**. Eval-tower rows are a human-amendment-only trust boundary (MEASUREMENT.md) — this is an operator-gated ask, filed here as the owning rationale.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **UTM-V1-STORE — map committed UTM-V1 operations onto MemoryActionStore and replay real traces.** Start only after M-12k / M-12 show memory-on >= memory-off. Filed 2026-11-19.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **UTM-V2 — Add a local scoped write proposer, not an authoritative writer.** Combine Mem0's
  user/agent/run scoping, recent-message context, top-k conflict retrieval, and four-way mutation
  proposal with VerMem's stronger envelope. Record actor versus subject so one model's inference
  cannot silently become another actor's fact. Run in shadow on recorded traces first; compare
  proposed operations with current append-only behavior and human-labelled cases. Do not copy the
  current Mem0 branch's ADD-only default as the target and do not allow lossy facts to replace raw
  evidence.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - **2026-11-09 (apr2 third-pass) PARTIAL, box stays OPEN, shadow-only:** same module. `ScopedWriteProposer` (user/agent/run applicability, top-k conflict retrieval kept inside the declared scope AND subject, deterministic 4-way default: exact duplicate NOOP, overlap >= 0.6 UPDATE, else ADD; DELETE only via an injected `decide_fn`; an undecidable proposal becomes NOOP) returns `proposed` operations with actor and subject recorded and never commits; `agreement_report` compares against human labels and counts unlabelled proposals as unlabelled, not agreement. **Not done:** the shadow run on recorded traces and the human-labelled comparison (no labelled cases exist), and any model-backed proposer.
- [ ] **UTM-V3 — Separate structural and semantic verification and calibrate both.** Structural checks
  deterministically enforce schema, scope, provenance, version, tombstone, rollback, source existence,
  and transition legality. A separately versioned semantic judge scores local operation correctness
  and global memory coherence. Build human-labelled conflicting, stale, poisoned, private, strategically
  manipulated, duplicate, missing-source, and delete/restore cases; report false-pass/false-fail by
  class. The released VerMem rule verifier is only the structural baseline and cannot inherit the
  paper's DeepSeek semantic-verifier result.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-10-21 UTM-V7 criteria added here: the profile-write audit checklist ([docs/reference/profile-write-audit-checklist.md](../../docs/reference/profile-write-audit-checklist.md)) applies to ProfileStore and `user_conclude` writes (one fact per entry, about the target user, no conversational mechanics, no paraphrase duplicates, references and dates resolved).
  - **2026-11-09 (apr2 third-pass) PARTIAL, box stays OPEN, structural half only:** `memory_operations.structural_check` (epyc-orchestrator `446c1e0b`) is the deterministic host verifier: schema (types, enums, hash agreement, per-op required fields), scope (applicability scope vs user/agent/run ids), provenance (mutations need sources; dangling source ids REJECT, via the caller's resolver), version (must be max+1), tombstone, stale `before_hash`, head supersession, rollback-only-of-head and transition legality; one fixture per reason class. `calibration_report` tabulates per-class false-pass/false-fail from labels an author supplies and omits classes with no cases. **Not done (needs a window and humans):** the separately versioned semantic judge, the human-labelled conflicting/stale/poisoned/private/manipulated/duplicate/missing-source/delete-restore cases (none exist; the synthetic UTM-V3-SYNTHETIC fixtures are not gold), and the VerMem structural baseline comparison. Poisoned/private/manipulated are semantic and are NOT assessed by the structural check. [no-belief: source and fixtures only]
- [ ] **UTM-V4 — Test answer-time evidence distillation independently of memory writing.** Preserve
  Memory-R1's manager/distiller separation: retrieve a bounded candidate set, then have the answer
  path select evidence with source ids before answering. Sweep the retrieval/distillation budget
  rather than assuming sixty entries is optimal. Score answer quality, evidence precision/recall,
  unsupported claims, tokens, latency, and raw-source recoverability against no-distiller retrieval.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **UTM-V6 — Run a complete memory evaluation matrix with a mandatory no-memory control.** Include
  no-memory/raw full context, current append-log retrieval, current Context-Folding, Mem0-style shadow
  proposals, VerMem operations, answer distillation, and the CF-AM-1 parallel-gist arm. Measure within-
  task, crash/restart, cross-session, conflict/staleness, poisoning, actor scope, tombstone, physical
  erasure, rollback, and raw-evidence recovery. Account for extraction, write, embedding, retrieval,
  answer, verifier, training (if later permitted), tokens, latency, wall time, and storage separately.
  Use conversation-level splits and repeated end-to-end seeds; judge repeats alone are not uncertainty.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **UTM-B1-MCP-SESSION — per-session MCP launch binding.** No launcher sets ORCHESTRATOR_MCP_SESSION_ID (.mcp.json and orchestration/mcp_servers.yaml start one stdio server), so MCP ms.* return an error until a launcher starts one server per session with the trace writers' session id, or until an authenticated multi-session transport exists. The REPL path works today. Filed 2026-11-19. [no-belief: task filing]
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- **[declined: ws58 2026-11-03 content-review: merged into M-12b — duplicate; M-12b's trace arm (BEAM_CONTEXT_MODE=trace, merged cfbfa448) is this run]** **UTM-B2 — Expose the FTS5 store + `navigation.py` (RRF k=60) as the memory backend for a
      BEAM 128K run** (`intake-1330#record`) — the cheapest first-party test of the append-only-log
      thesis. BEAM's driver reuses one retriever/prefix across all 20 questions of a conversation
      with no cross-question accumulation, so the arm is embarrassingly parallel and
      order-independent. COMPUTE-GATED: filed, not run.
- **[declined: ws58 2026-11-03 content-review: merged into M-12b as a recorded run parameter]** **UTM-B3 — Record the ingest FILTER in the run artifact as a first-class experimental
      parameter, not plumbing** (`intake-1337#record`). Record exactly which turns were indexed and at
      what granularity: a silent role filter or chunking choice moves the score more than the
      retrieval algorithm does. COMPUTE-GATED rider on UTM-B2.
- [ ] **UTM-V7 — Profile-write precision audit checklist from the Honcho deriver rubric.** Define the ProfileStore and `user_conclude` write-audit checklist from the Honcho deriver prompt (`src/deriver/prompts.py:67-86 @607438d`): one fact per entry; the fact is about the target user; no conversational mechanics; no paraphrase duplicates; references and dates resolved. Apply by deterministic checks where possible and a human-labelled sample otherwise; add it to the UTM-V3 criteria. Reference intake-2237#record. Acceptance: the checklist is filed, the deterministic checks have unit tests, and one audit run over the current profile store is reported. Estimate: 1 day.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-10-21 `dpf-skill` NOT ticked. Checklist filed: [profile-write-audit-checklist](../../docs/reference/profile-write-audit-checklist.md); deterministic checks + unit tests in orchestrator `09396bbe` (`src/user_modeling/write_audit.py`, `tests/unit/test_profile_admission.py`). The one audit run is VACUOUS, not a pass: `features().user_modeling` is off and no `user_profiles.db` exists ([result](../../artifacts/dpf-skill-20261021/utm_v7_audit.json) = `store_not_found`). Run `python -m src.user_modeling.write_audit` once a profile store exists, then tick.

## Track: dev-harness-trace-mining

### Dev-Harness Trace Mining
- [ ] **DHM-4 — Prepare a 100-item operator labelling sheet of interrupts plus the next operator message with the reason clusters (correction, slow/hanging, next step myself, requirement change, other) and a lesson-provenance template (harness, session, event range; trigger-phrased applicability) for new incident and feedback lessons; agent labels are not used (intake-2429).**
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-10-22 (f8): code done; full run scheduled tonight (dhm-mining-full); the sheet is generated by that run into `/mnt/raid0/llm/private/dev-harness-traces/mining/full-20261022T1310Z/dhm4_label_sheet.{csv,md}` (PRIVATE, never commit). 100 items stratified by harness x source; the operator fills `label` (correction / slow_hanging / next_step_myself / requirement_change / other) + `note`; `m2_label_sheet.read_labels` validates. Provenance template in the sheet and the ITS spec §7. Blocked after the run only on operator labelling.
  - *(2026-10-22, workspace-f8 / mining results.)* Sheet ready at `/mnt/raid0/llm/private/dev-harness-traces/mining/full-20261022T1310Z/dhm4_label_sheet.{csv,md}` (PRIVATE), 100 items drawn from 863 interrupt candidates. Not ticked: the operator labels it.
  - *(2026-10-23 15:05Z, operator decision, recorded by workspace-f8.)* The operator chose a **30-item pilot first**: label `dhm4_pilot30.csv` (PRIVATE, same dir as the 100-item sheet; 30 of the 100, harness x source proportions by largest remainder, min 1 per stratum, item_ids kept so labels merge back), then the remaining 70 only if the categories separate. Decision rule, run with `dhm4_pilot_check.py` after labelling: `other` > 25% of labelled items, or any of the five labels used for < 2 items, prints `REVISE_CATEGORIES`; otherwise `PROCEED_TO_70`. Not ticked: the labels are the operator's and the 70 remain.
- [ ] **DHM-5 — Measure the always-on prefix (CLAUDE.md plus the MEMORY.md index) in tokens per turn from transcript usage fields, per harness (intake-2408, intake-2410).**
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - *(2026-10-22, workspace-f8 / mining-m1.)* **Code done; full run scheduled tonight (dhm-mining-full)** (same driver, `dhm5.aggregate.json`). Per harness x source x role: first-turn prompt tokens (input incl. cache = the observed per-turn floor), mean prompt per turn, cache-read share, and the always-on files (claude main CLAUDE.md+MEMORY.md, subagent CLAUDE.md, codex/opencode AGENTS.md) in tokens per turn. Finding: Claude Code JSONL `usage.output_tokens` is a stale streamed value (calibrates to 14.5 chars/token), so it is excluded from chars/token calibration; opencode/codex calibrate, else 3.6 assumed (flagged). Sample: claude main first-turn p50 27.9k tok, mean prompt 211k/turn, always-on files ~12.4k tok/turn (3.6 chars/token assumed: nothing calibrated in the sample) = 5.9% of prompt tokens (44% of the first-turn floor); subagents ~6.1k = 3.7%.
  - *(2026-10-22, workspace-f8 / mining results.)* **Full run measured; NOT ticked.** Always-on files est. 17,158 tok/turn for Claude main (0.451 of the p50 first-turn prompt of 38,056; cache-read share 0.978) and 8,326 tok/turn for Claude subagent, Codex and opencode, where the identical figure shows it is a file-size estimate (chars/token calibration), not a per-harness usage-field measurement. Acceptance asks for usage fields: DHM-5.1 below. Full tables: `docs/design/dev-harness-mining-results-20261022.md`; committed aggregate `data/dev_harness/mining-full-20261022T1310Z.aggregate.json`.
  - [ ] **DHM-5.2 — paired first-call probe for Codex subagent and opencode** (filed 2026-10-24, f8 sweep): one turn-1 call per harness x role with the always-on files present vs hidden (same cwd, model and config), read the usage-field difference; tick DHM-5 after it. Inference (a few cloud/harness calls, no local model load); class (c).
    · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - *(2026-10-24, f8 sweep.)* NOT ticked: DHM-5.1 replaced the shared 8,326 estimate for Claude main, Claude subagent and Codex main; Codex subagent and opencode carry no usage-field number because their transcripts do not log the files or offer a control. The remainder is DHM-5.2 (inference).
- [x] **DHM-8 — Guard the glob rm -rf class with a hook (D9, per-change operator ack required; file the proposal, do not apply).** The prose-only lesson did not reduce Claude violations: 0.62 pre -> 1.30 post per 1000 tool calls (k=56 vs 116), 180 would-fire, 12 blocked. Draft the PreToolUse predicate from `m2_guards.py` glob_rm and the false-positive count over the same corpus. (2026-10-22 mining results) ✅ 2026-12-01 DONE (`epyc-root` `504f2a75f`, `epyc-inference-research` `3d3d64538`, `repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json`): filed D9-ready proposal without live hook edits (`scripts/checks/dhm8_glob_rm_guard_proposal.py`, `tests/checks/test_dhm8_glob_rm_guard_proposal.py`, `docs/design/dhm8-glob-rm-hook-proposal.md`); corpus eval (`42,420` units / `804,530` tool calls): `mode_strict` catches `244` would-fire (`+14` incremental TPs over `m2_guards` `230`) with `0` syntax FPs, `mode_recursive_or_protected` catches `188` while exempting `56` non-recursive system-temp `rm -f` + `3,916` safe exclusions (`0` FPs); `81/81` combined pytest + `0` ruff errors.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-root` `504f2a75f`, `epyc-inference-research` `3d3d64538`, `repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json`): Filed D9 proposal-only `PreToolUse` `glob_rm` guard (`scripts/checks/dhm8_glob_rm_guard_proposal.py`, `docs/design/dhm8-glob-rm-hook-proposal.md`, `live_hooks_modified=false`). Across `42,420` units (`804,530` tool calls / `478,294` non-empty shell calls), `mode_strict` flags `244` would-fire (`193` Claude / `47` opencode / `4` Codex; `+14` incremental TPs over `m2_guards` `230`) with `0` syntax FPs; `mode_recursive_or_protected` flags `188` while exempting `56` non-recursive system-temp `rm -f` plus `3,661` exact non-glob `rm`, `248` `find -delete`/`-exec rm`, and `7` plain/git rm (`0` FPs); `81/81` combined DHM-8/9 pytest + `0` ruff errors.
- [x] **DHM-9 — Explain why wholesale_git_add ROSE after its hook** (Claude 0.36 pre, 0.56 prose-only, 1.22 post-hook per 1000 tool calls, k=224): split by main vs subagent, session cohort and campaign, and check the hook's pathspec coverage (harness mix versus a hook gap). Output: attribution table, then a fix proposal (D9 ack for any hook edit). (2026-10-22 mining results) ✅ 2026-12-01 DONE (`epyc-root` `504f2a75f`, `epyc-inference-research` `3d3d64538`, `repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json`): filed attribution & D9 fix proposal without live hook edits (`scripts/checks/dhm9_commit_hygiene_proposal.py`, `tests/checks/test_dhm9_commit_hygiene_proposal.py`, `docs/design/dhm9-wholesale-git-add-attribution-and-fix.md`); `post_hook` `1.2208`/1k (`k=224`) attributed to uncovered `claude_twyne_main_post_hook` (`20.50`/1k, `k=87`) + `claude_host_main_post_hook` (`16.63`/1k, `k=7`) plus `epyc` hook-gap bugs (`39` in-scope slipped of `78`: `13` `git -C`, `11` glued `cd;git`, `3` first-`cd`-only, `1` subshell, `15` unexpanded/unseeded; `35` scratch); proposed fix blocks `39/39` in-scope slipped (`0` missed) and fixes `3/3` multi-`cd` false blocks; `81/81` combined pytest + `0` ruff errors.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-root` `504f2a75f`, `epyc-inference-research` `3d3d64538`, `repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json`): Filed `wholesale_git_add` source/role/era attribution & D9 fix proposal (`scripts/checks/dhm9_commit_hygiene_proposal.py`, `docs/design/dhm9-wholesale-git-add-attribution-and-fix.md`, `live_hooks_modified=false`; notes `b1a257df1` removed `check_commit_hygiene.py` from `.claude/settings.json`). `post_hook` rise (`0.3557 -> 0.5576 -> 1.2208`/1k, `k=224`) traces to uncovered `twyne_main` (`20.4995`/1k, `k=87`, `85` slipped) + `host_main` (`16.6271`/1k, `k=7`) and `epyc` `n=78` post-hook slips (`35` out-of-scope scratch/sandbox, `13` `git -C` global option, `11` glued `cd;git`, `3` first-`cd`-only, `1` subshell/wrapper, `15` unexpanded-var/unseeded-clone). Proposed fix catches `39/39` in-scope slipped (`0` missed), preserves `39` out-of-scope scratch calls, and clears `3/3` multi-`cd` false blocks (`81/81` pytest + `0` ruff errors).
- **[declined: ws58 2026-11-03 content-review: merged into DHM-11 — the per-harness coverage matrix covers the pgrep_pattern class]** **DHM-10 — pgrep_pattern guard coverage for opencode and Codex.** would-fire 17.57 (opencode), 2.02 (Codex), 3.59 (Claude) per 1000 tool calls; 1,658 of 1,659 opencode and 889 of 948 Codex slipped through. Decide per harness: port the process-pattern check, or write an explicit decline (pgrep alone is read-only; the harm is the kill, `pattern_kill` is already counted separately). Hook edits are D9 (per-change operator ack). (2026-10-22 mining results)
- [ ] **DHM-11 — Hook coverage for Codex and opencode in general.** Both are `harness_uncovered` for every guarded class (e.g. codex git_worktree_prune_or_force 442 would-fire, 0 blocked; opencode write_tool_outside_allowlist 7,138 would-fire, but the allowlist is Claude-rooted, so first calibrate it per harness). Produce a per-harness coverage matrix and a port-or-decline per class. Hook edits are D9 (per-change operator ack). (2026-10-22 mining results) Includes the pgrep_pattern class (absorbs DHM-10): would-fire 17.57 (opencode), 2.02 (Codex), 3.59 (Claude) per 1000 tool calls; port the process-pattern check or write an explicit decline per harness.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
- [ ] **KT-5** [S] Split the Claude memory `MEMORY.md` index into category index files under the load limit, and include memory and progress files in the KT-3 map's search by reusing the kb-search index (DHM-5 measures the always-on cost). Note 2026-11-02: proposal at `/mnt/raid0/llm/tmp/ws58-kt5-memory-split-proposal.md`; ws58 applies the memory split. The kb-search indexer config is not in any of our repos, so the search half needs its owner located. removes: the truncated-on-load single index and grep-only access to memory files.
  · NEEDS-OWNER: brief sidecar absent; outside lane scope.
