# Eval Tower Verification Framework

> **Fold destination** (BRF-T1-F2, BRF-T1-1, route 1a, 2026-11-02): renamed from `eval-tower-verification.md`; absorbs 9 handoff(s) as `## Track:` sections at the end of this file (`bulk-inference-campaign.md`, `eval-benchmark-cost-reduction.md`, `eval-tower-architecture-audit-2026-07-20.md`, `eval-tower-loop-robustness-audit-2026-07-20.md`, `fable5-window2-findings-01-optimizer-integrity.md`, `inference-batch-loop.md`, `prompt-construction-determinism.md`, `re4-protocol-redesign.md`, `scoring-infra-standardization.md`). The body above the first track is the former `eval-tower-verification.md`.

**Scratch**: `/mnt/raid0/llm/tmp/eval-tower-verification/` · worktrees: `/mnt/raid0/llm/worktrees/eval-tower-verification-*`

**Status**: IN PROGRESS — EV-1/2/3/6 code complete; EV-11 scorer flip, EV-11a boxed-Latex companion fix, and EV-11b closed-bin ECE implementation landed. EV-4 is the current quiet-window runnable island in `inference-batch-loop.md`; EV-11c math rebaseline becomes runnable after EV-CONF makes confidence real and the remaining scorer-era prerequisites are settled. EV-5/7/8 remain model-download/build-gated. AA-Omniscience hallucination suite integrated (2026-04-15).
**Row**: EVL-14
**Domain**: research-evaluation

**⚠ Robustness audit 2026-07-20:** [eval-tower-loop-robustness-audit-2026-07-20.md](eval-tower-program.md#track-eval-tower-loop-robustness-audit-2026-07-20) — the EV-11 confidence proxy is a stub (`float(correct)`) wired into live rlvr scoring → ECE constant 0.0 (1182/1182); EV-11b binning is now implemented as the closed-top-bin `stat_tests` definition, but real calibration remains tracked as **EV-CONF** below (gated after the parallel agent's `eval_tower.py` loop fixes; [agent] plumbing + interim, [operator] only the final scoring decision). Plus runner (dirty-stack-on-kill, degenerate→decision_grade), preflight (health-check false-positive, matrix-freshness only checked on reload), and ledger (`INFRA_BLOCKED` wedge) robustness gaps.
**⚠ Architecture audit 2026-07-20 (tower-internal, complements the loop audit):** [eval-tower-architecture-audit-2026-07-20.md](eval-tower-program.md#track-eval-tower-architecture-audit-2026-07-20) — 3 CRITICAL / 16 HIGH / ~55 MED+LOW across scorer identity, question identity, gate soundness, persistence, and test architecture. Headliners: **math_verify silently degrades to exact_match on every threaded eval** (EV-11 no-op resurrected, concurrency-dependent — invalidates EV-11c until fixed); **the live question pool was built by the stale orchestrator adapter registry** — 15 of 33 adapter suites; `omniscience`/`scoring_verifiers` (EV-3!) marked "integrated" here but never actually sampled; **promotion recency exclusion is a qid-namespace no-op**; torn-journal-line startup wedge; no reliability gate; per-suite 1-flip float-boundary regression. Phased owner-tagged fix plan (A–E) in the audit doc; EV-4/EV-11c should not run decision-grade until its Phase A lands.
**Created**: 2026-04-14 (from deep-dive research, 5 papers + 2 subsystem threads)
**Updated**: 2026-07-20
**Priority**: HIGH — [research-evaluation-index.md](research-evaluation-index.md) and `inference-batch-loop.md` route the next operator-gate-free inference batch to EV-4; EV-11c follows once EV-CONF/logprob passthrough and the scorer-era prerequisites are settled.
**Categories**: evaluation, verification, reinforcement_learning
**Tracked in**: [research-evaluation-index.md](research-evaluation-index.md) P8

> **2026-11-29 Compaction Note:** Closed checkboxes (`240`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/eval-tower-program.md`](../archived/2026-11-pre-reset/eval-tower-program.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Implementation Phases

### EV-4: Calibration baseline (needs inference)
- [ ] **EV-4b — rerun the calibration axes on the Option-A scorer** (chained to execute when EV-11c frees the window): real code-domain ECE/AUROC/Top-1/Bottom-1/ρ/MAE on HE-R+; supersedes the marginal run's calibration axes via ledger append. Absorbs EV-4 and the calibration-violation question: with the Option-A scorer on HE-R+ (ECE/AUROC/Top-1/Bottom-1/rho/MAE), report which question types are miscalibrated; this run is the comparison point for later verification changes. Era: current v10 stack, not v7.
- **[declined: ws58 2026-11-03 content-review: merged into EV-4b (needs its data; same run)]** Identify calibration violations — which question types produce miscalibrated confidence? *(needs EV-4b + EV-11c data)*
- **[declined: ws58 2026-11-03 content-review: a statement, not a task; now carried inside EV-4b]** This baseline is the comparison point for all subsequent verification improvements

### EV-8: Diversity metrics (NEW 2026-04-22, DD4 / intake-441)
- [ ] **EV-25** One-day baseline pass: 4 production roles × 20 open-ended prompts × 4 completions (temperature 0.7 baseline + T=1.0 ladder point for recovery probe). **Inference-gated; baseline yaml schema ready (`orchestration/autopilot_baseline.yaml` diversity_baseline: + diversity_baseline_meta: blocks).** [check: what decision does the diversity baseline feed — a per-role temperature change, an RL-data filter, or nothing? Name the consumer and its threshold or retire]

## Research Intake Update — 2026-05-27 (skill-efficacy cluster: SkillsBench + CoEvoSkills)

### EV-10 (NEW 2026-05-27) — Skill/Prompt Efficacy Gate + leak-free surrogate scoring
- [ ] **EV-10a — Paired skill-vs-no-skill efficacy check** (adopt SkillsBench methodology). For any candidate skill / agent-file / prompt mutation, eval-tower should report the *paired* delta (with-artifact minus without-artifact) on the relevant suite, **per-suite, with an explicit negative-delta guard**: a mutation that improves the aggregate but regresses a specific suite (the SkillsBench 16/84 pattern) must surface, not hide. **Do NOT rebuild the regressor** — `skill_transfer_regression.py` (from completed/07-skillsbench-eval-suite.md, 2026-03-03) already flags per-skill cells dropping >threshold across a before/after checkpoint pair; EV-10a is the *wiring* of that detector (and the paired no-artifact arm) into the autopilot mutation accept path (cross-ref `../completed/meta-harness-optimization.md` 2026-05-27 SkillOpt section), plus honoring the **dev/test_normal split discipline** (2026-04-30 AppWorld update) — require improvement on BOTH splits. Net-new work is the no-artifact baseline arm + accept-path hook, not the regression math. **DECISION LOGIC LANDED 2026-05-27** — `epyc-orchestrator/scripts/autopilot/skill_efficacy.py` `evaluate_skill_efficacy()` (per-suite delta + negative-delta guard + strict aggregate-gain) and `evaluate_skill_efficacy_split()` (dev/test both-arms discipline); 19 tests in `tests/unit/test_skill_efficacy.py` pass. **DEFAULT-OFF LIVE-BRANCH WIRING LANDED 2026-06-13** — `epyc-orchestrator` `924ca50` wires `AUTOPILOT_SKILL_EFFICACY_GATE` into prompt/GEPA/code mutation handlers: pre-mutation no-artifact eval arm, post-mutation per-suite compare, `eval_result.details["skill_efficacy"]`, and revert before epoch acceptance on reject. Remaining: deploy/restart and paired-mutation A/B validation; keep flag isolated from `AUTOPILOT_BSV2_ACCEPT_GATE`.

  **Granularity caveat (EV-10f):** `evaluate_skill_efficacy` compares suite aggregates. Its negative-delta guard flags suite regression, but cannot expose task regressions hidden by a rising suite mean. The interface has no per-task outcome comparison; WikiSkill does not close that gap.
- [ ] **EV-10b — Surrogate-verifier scoring for leak-constrained tasks** (adopt CoEvoSkills pattern). Where a task has no exposable ground truth, score via a self-authored assertion suite from an **independent, cross-family verifier session** (reuse EV-6 `check_cross_family()`), returning only an opaque correctness bit to the artifact-author path. This is the eval-side complement to EV-5 (ThinkPRM process verification) and EV-7 (RLVR reward). **Guard**: keep a ground-truth oracle as authoritative arbiter where one exists (per the CoEvoSkills precision failure mode); the surrogate is for dense feedback, not final scoring. **SCAFFOLD LANDED 2026-05-27** — `skill_efficacy.py` `surrogate_proxy_reward()` (fraction of self-authored assertions passing), `surrogate_feedback()` (dense vs **opaque-oracle-bit anti-overfit** decision), `require_cross_family()` (injected `check_cross_family` so the sidecar doesn't import the in-flight `eval_tower.py`). **READ-ONLY REPORT CONSUMER LANDED 2026-07-11** — `epyc-orchestrator` commit `fd709e4a` makes `eval_task_coverage_report.py` summarize journaled `eval_details.details.surrogate_feedback` / `eval_details.surrogate_feedback` rows (accepted, dense-feedback, opaque-only oracle conflicts, average proxy reward) and render them in Markdown without touching accept gates. Remaining: inference-gated verifier-session assertion authoring / producer wiring; caller still injects outcomes per the `verbalized_sampling.py` convention.

### EV-11/12/13 (NEW 2026-07-14) — backlog ROI audit waypoints
  - [ ] **EV-11c — fresh math re-baseline (INFERENCE → batch manifest)**: gated on EV-11a fix + EV-11b decision; production temp+seed42; record dataset_sha256+test_profile per arm; era-label supersede (never edit historical). Pre-decided forks in the Wave-3 manifest entry EV-11-math-rebaseline. Absorbs the screen_paired_arms residual: promoting its McNemar p from observation-grade to decision-gating rides on this re-baseline (codified recipe), never on a side edit of eval_tower.py. EV-11b closed-bin binning is implemented (Cluster E note), so the gate is only EV-11a.
- [ ] **EV-13 — review-finding-F1 suite** (M; intake-658, audit RE-3, formalizes the EV-NEW prose below): local code-review benchmark per the Factory-methodology deep-dive (Augment v1 145-bug golden set, ~80-LOC scorer, local models via /v1/chat/completions, ≤2pp judge-swap as first concrete EV-6 cross-family instance); feeds coder-pool composition + Strand Phase C.
  - [ ] **EV-13b — run leg (INFERENCE → batch-manifest entry)**: source Augment-v1 145-bug set (github.com/ai-code-review-evaluations/golden_comments; raw items lack structured criterion/location → semantic-matcher rides the run leg) + 5 PR diffs; assemble golden_set.json; run the documented harness CLI over local models (≥3 runs) + EV-6 ≤2pp cross-family judge-swap; index by model/quant.
    - **Sourcing 2026-09-16 (sub-gpu-prep; run still open):** research `e70b6974` on `sub/gpu-prep-20260916`.
      **Upstream has NO licence** (`license: null`), so no data is committed: `scripts/benchmark/review_f1/fetch_augment_v1.py`
      fetches into git-ignored `data/external/review_f1/augment_v1/`, pinned by `data/review_f1/augment_v1_manifest.json`
      (upstream `3f2c8ab794b4`, 50 PR head/base SHAs + diff sha256). **Actual set = 137 bugs (97 scored) / 50 PRs,
      not 145 / 5.** Goldens carry no file/line; 114/137 name an identifier in their diff. Matcher spec (judge ≠ reader,
      swap leg, controls ≥95%): `data/review_f1/SEMANTIC_MATCHER_SPEC.md`; `harness.py` judge_config gains
      `judge_distinct_from_reader`/`cross_family_ok`. Qwen-on-Qwen is not cross-family: the EV-6 ≤2pp leg needs a
      non-Qwen judge (e.g. gemma4). Tests: `tests/test_augment_v1_manifest.py` 5/5, `test_harness.py` 13/13.
    - **OPERATOR RULING 2026-09-16:** internal use of the unlicensed Augment-v1 golden set is APPROVED. Data stays out of git (fetch script + manifest only, research `e70b6974`); do not redistribute. Run leg released to the GPU runner with a gemma4 cross-family judge (reader Qwen3.8-27B, judge gemma-4-26B-A4B).
    - **RUN 2026-09-16 14:30–15:38Z (sub-gpu-runner; box NOT ticked). The EV-6 swap gate FAILS: 2.94pp against a 2.0pp limit.**
      The evidence is research `aac025a4`, `data/ev13b-review-f1-20260916/`: summaries, calibration digests and
      run_record only. Per-case output stays local because it quotes the unlicensed diffs.
      - **Setup.** Reader Qwen3.8-27B-Q8_0, using the production architect_general argv with `-np 1 -c 131072`,
        over 50 PRs × 3 runs on frozen v9 build-hip. There were 370 findings.
      - **Judge calibration.** Both judges are VALID against the 95% bar.
        - gemma-4-26B-A4B Q4_K_M: positive controls 99.0% (n=97), negative controls 100% (n=50).
        - Qwen3.6-35B-A3B-MTP Q8_0: positive 100%, negative 96%.
      - **Semantic Mean-F1** (matcher spec sha `d5a6a9bb`; category CANDIDATE; no codified protocol, so these
        are observations capped at Judged/Located).
        - Judged by gemma (cross-family): **0.338 (sd 0.014)**, per run 0.335/0.357/0.322. Judge parse-fail
          rate 0.8%, no malfunction runs.
        - Judged by Qwen3.6: **0.367 (sd 0.021)**, per run 0.391/0.371/0.340.
        - Swap delta = **2.94pp > 2.0pp → gate FAIL**. The Qwen judge scored higher in all 3 runs (per-run
          deltas 5.6/1.5/1.8pp), which is consistent with a same-family leniency.
      - **Other readings.** Location validity was 1.0. The deterministic build-leg matcher scored TP=0, as the
        spec predicts.
      - **Residency.** Proven for all 3 servers: KFD count 1, VRAM peaks of 35.6/26.0/38.3 GiB, and 3131/476/422
        samples.
      - **Belief kernel.** 6 rows ingested (`ingest review-f1`).
      - **Still open.** The SPEC's leg B (the Qwen3.6 reader) was not run, so this is one reader and not
        "local models". The swap gate failure needs a decision: widen n, change the judge, or record EV-6 as
        failing for this pair.

## Research Intake Update — 2026-07-21 (Judge validity: anchoring, agreement metrics, rubric hacking)
- [ ] **EV-30** Operator-review candidate (EV, judge validity): adopt an **anchor rule** — any judge-scored metric used to gate a decision must be paired with a judge-independent verifier (exact-match, unit tests, code execution, or held-out anchor), with the judge-vs-anchor gap reported alongside the judge number; a gap that widens with N is the reward-hacking signature. [intake-875]
- **[declined: ws58 2026-11-03 content-review: merged into the offline A/B — the rule proposal follows the local evidence, and its capability threshold is measured there]** Operator-review candidate (EV, judge validity): adopt a **de-anchoring rule** for judges used in *selection* (commit-first or blind-solve rather than show-candidate-and-ask), **GATED on a measured verifier solve-accuracy threshold**. Record against it the caveat that cross-family ensembling is only a partial defense. [intake-875]
      - **Amended 2026-08-19 after the intake-875 dive.** The rule as originally drafted was unconditional and, adopted that way, could measurably make the reviewer plane *worse*. De-anchoring has a **capability threshold**: it helps judges that can solve the task and *hurts* those that cannot — the 1.7B judge in that paper goes 0.588 → **0.637** (worse) under commit-first, while the 8B goes 0.378 → 0.227 and it plateaus by 8B. Corollary 1 gives the gate: a judge's verdicts are certified anchored iff its independent solve-accuracy exceeds an FPR-implied threshold (0.583 for GLM-5.2, 0.458 for Qwen3.6-27B on the C-CRAB slice). **That number has never been measured for our pool — RM-11b measures it, and this rule should not be adopted before it lands.**
      - Second amendment: the FPR→0.012 collapse this rule leans on is a **math / exact-match** result. On **code** — our actual judging domain — de-anchored gap@16 floors at 0.225–0.227 even at 14B, never approaching zero. The rule is a large improvement, not a fix.
- **[declined: ws58 2026-11-03 content-review: merged into the offline A/B as a second arm (clean rubric vs bias-augmented rubric gap per judge config)]** Operator-review candidate (EV-6): run the **dual-judge offline audit** — score a held-out set with a clean rubric and with a deliberately bias-augmented rubric, report the gap per reviewer/judge config. Runnable on our stack today, no training required. [intake-874]
- **[declined: ws58 2026-11-03 content-review: curiosity — no gate consumes an exploitability axis; the judge-validity decision rides on the offline A/B]** Operator-review candidate (EV-9 / RM-5): extend the bias-robustness probe set with the four CHERRL bias families and add exploitability (can the *author* cheaply emit the pattern?) as a second reporting axis. [intake-874]
- [ ] **EV-27** Operator-review candidate (EV-6, judge validity): **split the cross-family claim at the top of this file** — it is currently stated once, as one rule, and it is true of one failure mode and false of the other. Do NOT delete it; scope it. [intake-875] [intake-1168]
      - **FALSIFIED as an anti-reward-hacking defence.** Proposition 2 in intake-875 proves that *any* non-decreasing aggregation over reference-free verdicts is monotone in the shared plausibility signal and bounded below by the product of individual FPRs — which covers majority-k, min-vote and Bradley-Terry consensus alike. Measured: the three-family min-vote ensemble still accepts **~65%** of hacked wrong answers (three-seed mean; our records previously carried **55%**, which is seed 0, the most conservative). On code the same ensemble accepts 16.4% of wrong programs, 2.38× the independence prediction. Training against the ensemble makes it *worse* (Min FPR 41.2% → 73.3%). The axis that works is independence-from-the-candidate, **not** diversity-of-judge.
      - **SURVIVES as an anti-collusion / self-favouring-bias control** — its original EV-6 justification, and independently supported by intake-1168, which finds verifier *gain* highest cross-family and lowest in self-verification, with FPR rising under self- and intra-family verification.
      - **Scope boundary that must travel with the surviving half**: intake-1168 measures **unoptimised** solver distributions; intake-875 measures distributions **optimised against the judge**. The cross-family rule is valid only while nothing is optimising against the verifier — and a best-of-N selection loop is exactly such an optimiser.
      - Note the internal inconsistency this resolves: the claim near the top of this file and the intake-875 finding recorded further down have coexisted unreconciled.

### Audit catch 2026-07-21 — de-anchoring can be EVIDENCE-GATHERED before the rule decision
- [ ] **EV-29** Offline A/B on an existing labeled set (e.g. the RM-3/RM-5 reviewer corpus, or any suite with gold labels): score the same candidates with (a) the current show-candidate-and-ask judge and (b) a commit-first judge (judge answers independently, then compares). Report FPR on known-wrong answers for both, with a chance-corrected agreement stat per intake-876. intake-875's claimed effect is FPR 0.906 → 0.012 — if ours reproduces at even a fraction of that, the rule proposal carries local evidence; if it does not, we saved a constitution amendment. Moderate judge-inference cost → candidate for the inference-batch loop rather than ad-hoc execution. Arms (absorbs the de-anchoring rule and the dual-judge audit): (a) show-candidate-and-ask judge, (b) commit-first judge, (c) clean rubric vs bias-augmented rubric for each judge config; report FPR on known-wrong answers and chance-corrected agreement (intake-876). Decision: if (b) cuts FPR by >= half of intake-875's 0.906 -> 0.012 effect on our corpus, propose the de-anchoring rule gated on the measured solve-accuracy threshold; otherwise record that no constitution amendment is warranted.
- [ ] **EV-24** Forward guard from intake-877 (was prose-only in progress): when the three absent-source suites are downloaded (operator ask), attach a **web-egress check** to any GAIA run — the suite is 165 verbatim public questions and is only safe on the direct-completion path; repl mode + `frontdoor` (the sole `web_access: true` role) is the one contaminating combination.
- [ ] **EV-31** **Cross-fleet arm-parallelism for rebaselines (operator-endorsed 2026-07-23; TRIGGER: implement
  WITH the next scheduled EV-4-class cross-fleet run so it lands with its consumer)**: CORRECTED DESIGN
  SPACE (operator 2026-07-23 — fleets overlap on cpusets/BW; naive 4∥4 overlap is NOT free):
  (i) overlapped 4∥4 — NOT VIABLE under live policy (operator correction #2, 2026-07-23):
  CROSS_ROLE_DISJOINT_PLACEMENT=1 + per-region locks SERIALIZE overlapping-region requests across
  roles — the arms would interleave, aggregate ≈ serial, no win. (The ~1.3-1.7x figures were
  contention-matrix MEASUREMENT experiments that produced this policy, not allowed placements.); (ii) **node-partitioned layouts
  (operator-proposed, likely the real ~2x): frontdoor half on node0 ∥ worker quarters-of-the-
  disjoint-half on node1, or two disjoint halves — true cpuset disjointness + per-node BW
  isolation**; each arm keeps a full node's local bandwidth. Quantify (ii) vs (i) via the E5
  NUMA×batch mapping (batched-decode-measurement.md) BEFORE implementing. Not applicable to
  tier/whole-stack draws (route across all roles; no disjoint layout exists). Protocol must declare the mode (solo vs overlapped
  load profile) for era comparability. Cross-ref: design-backlog-triage-2026-07-23.md Section 2 top-3.

## 2026-07-25 — intake Stage-2a dive: EV-9 frontier-tier candidate + EV-10c admission prefilter
- [ ] **EV-10c — single-artifact admission prefilter (CORE pattern, intake-888).** Before a candidate skill/insight/prompt fragment reaches the EV-10a paired per-suite gate, re-attempt ONLY the originating failure with ONLY that artifact in context; admit iff success rate beats the pre-artifact baseline. Rejects junk at ~1 rollout each instead of a full paired suite run, and gives the SkillsBench net-negative caution (intake-096) a mechanical filter. Keep EV-10a as the authoritative accept gate.
- [ ] **EV-9 frontier-tier candidate — FrontierCS (arXiv 2512.15699).** EV-9 records production suites saturating in the 90–94% band and unable to resolve the top-2 models; FrontierCS is maximally non-saturating (best model Score@1 **29.37** vs human expert **95.41**) and ships per-problem evaluators. **Start with a ~10-problem FLOOR PROBE on one production arm** before costing the exec-sandbox harness: all published baselines are proprietary API models, so our open-weight arms may land near zero — trading a saturation problem for an equally non-discriminative floor. Version note: paper v1 = **156** problems; the site reflects FrontierCS **1.0, 240 tasks / 172 algorithmic**. **No seeds, variance or significance testing anywhere** — do not build ranking-sensitive work on it, and define our own protocol-id rather than inheriting theirs.

## Research Intake Update — 2026-08-15 (measurement resolution: VeRO / HarnessOpt-Bench cluster)

### EV-14 (NEW 2026-08-15) — measured resolution band, and promoting it to the gate
- [ ] **EV-14a — Measure a per-suite resolution band using the instrument we already have.** Run
      `scripts/autopilot/core_v2_calibrate.py --repeats` (fixed n and seed, standalone JSONL rows,
      spread fully retained, nothing averaged) against ONE **UNCHANGED** config per T1 suite; derive
      the band from the retained spread and publish it beside the suite. Report a difference smaller
      than its own suite's band as **UNRESOLVED** — never as "no change", never as a regression.
      **Do NOT build a new rescore harness.** External method: `intake-1140#02` (published and
      citable). External evidence of magnitude: `intake-1141` measured one *unchanged* harness at
      0.800 and 0.547 on the same suite.
      **ATTEMPTED 2026-08-28 (first real run, CPU-only) — run performed, band NOT emitted, root
      cause documented, HELD pending the GPU judge lane.** Staged protocol executed from the
      orchestrator repo (`core_v2_calibrate.py --n 300 --repeats 3 --seed 4242 --trial-id-base
      900000`, tier-1 baseline pinned before repeat 0, core `tier_stratified_equal_thirds_v1_
      seed_4242_n300_rot45000`, era E16-eval-history-scoped-quiescence-v10-quality) against the
      CPU serving fleet (orchestrator :8000 → frontdoor 35B / worker gemma / ingest 80B lanes).
      Repeat 1/3 completed clean on the protocol side (q=1.410, r=0.943, n=300, 4-wide
      concurrency, eval_wall 14,033s ≈ 3.9h) but carried **17 infra-failed questions**, and
      `build_band_artifact` is fail-closed on ANY degraded repeat — so no `.band.json` was
      emitted and the run was stopped before repeats 2-3. **Corrected failure attribution (13:50Z
      wrap):** 10× physreason `vision_unavailable` = MISSING IMAGES on disk, not a dead lane —
      the PhysReason-full.zip (68 MB) sat unextracted in the HF cache (`datasets--zhibei1204--
      PhysReason`); **extracted 2026-08-28 to `/mnt/raid0/llm/tmp/physreason/`, 0/2576 image
      rows now missing** (vl images were already present, which is why vl scored clean on the
      same worker_vision route). 5× architect_general `conn_refused`/`circuit_open` on
      agentic/coder/gpqa_diamond/mmlu_pro = **generation-lane escalations to the GPU-resident
      architect_general** (substring/multiple_choice scored, NOT judge calls — an
      `LLM_JUDGE_ROLE=architect_critic` override would NOT have fixed them); these wait on the
      GPU lane being realized again (operator: architect_general is GPU-hosted and occupied).
      2× transient (placement + request timeout). **Band estimate once the GPU lane is back:
      ~12h** (3 × ~3.9h measured + ~1h build/ingest/rows); the physreason data fix is already in
      place so a re-run should be clean on that front. Evidence:
      `/mnt/raid0/llm/epyc-inference-research/data/eval-tower-bands-2026-08-28/` (JSONL + driver
      + waiter + ingest scripts). Pending: re-pin + re-run when architect_general (and
      worker_vision for the image suites) are realized.
- [ ] **EV-14b — Decide whether the measured band should BLOCK.** The only measured instrument (MAD) Decide together with EV-14b' (absorbed): the candidate is measured live every trial while the baseline is a pinned prior scalar never re-measured, so only the candidate side can be zero-filled or unlucky; the third gate state must account for that asymmetry, not only for the band.
      never blocks and never sees negative deltas; the only blocking resolution bound (3/n) is
      analytic. `self_criticism.py` already computes the right third state and discards it. Proposal:
      give the gate that third state, so a sub-band delta records as `unresolved` rather than
      counting as an improvement.
- **[declined: ws58 2026-11-03 content-review: merged into EV-14b (its own text says decide alongside)]** **EV-14b′ — The candidate/baseline asymmetry is structural, not just a K mismatch.** The
      candidate is measured LIVE every trial; the baseline is a PINNED PRIOR SCALAR never re-measured,
      so only the candidate side can be zero-filled, infra-degraded or unlucky. There is no paired
      re-run of the incumbent, and the existing mitigations (`reliability_blocked`,
      `quality_rebaseline_hold`) are one-sided suppressions that skip the comparison rather than
      equalizing it. Decide alongside EV-14b. This is a stronger form of `intake-1141`'s √K argument
      (repo-only; that argument is NOT in the paper).
- [ ] **EV-14f — Known-null corpus: run the optimizer against inputs with NO failures and assert it
      proposes nothing.** Our eval tower measures whether a change HELPS, never whether a proposed fix
      ANSWERS a real observed failure. Method: `intake-1129`'s Counterfactual Fabrication Lab, whose
      whole design is that the correct action is known to be "do nothing". This is the cheapest
      measurement of the exposure that `safetygate-rlvr-provenance-audit-2026-07-22.md` SG-W2 tracks,
      and it needs no gate change. Carry the source's limits: its effect was concentrated in one
      proposer of five, and the trigger was a board-game genre prior whose analogue in
      kernel/routing/benchmark harnesses is untested — a null result here is informative, not
      exculpatory.

## Research Intake Update — 2026-08-19 (LLM-as-a-Verifier re-ingest: the local read-out instrument)

### EV-15 (NEW 2026-08-19) — local logprob-expectation read-out: build the instrument, then let the measurement decide
- [ ] **EV-15a — Clean-room port of the eight read-out formulas.** Implement mode, mean, rounded mean, Absorbs EV-15c: guard the two silent failure modes — a thinking model emitting its reasoning token at position 0, and a generation-oriented chat template — by asserting the score position before trusting a score and failing loudly (intake-1170).
      median, 1st percentile, risk-averse mean (lower semi-deviation), quantile integral and
      probability of superiority **from the CC BY 4.0 paper's Table 3**, not from the reference repo —
      that repo carries **no LICENSE** (verified four ways) and is all-rights-reserved. Validate against
      the golden vectors recorded on intake-1169, which include a K=5 case where risk-averse mean flips
      sign against the mean and a K=9 case where quantile and probability-of-superiority disagree in
      sign. Fix the four defects the dive reproduced by execution while porting (hardcoded `dim=1`
      breaking batched input, hardcoded `.float()` breaking float64, in-place mutation of the caller's
      tensor, no sum-to-one validation). [intake-1162] [intake-1169]
  - 2026-10-31 source partial (codex-ni): orchestrator `2de4e338247c2e7b4589f1b258044d9f3c3e5736` adds the eight paper-based NumPy readouts in `src/typed_decisions/distributional_readout.py`, with independent/comonotone coupling, shifted-support RAM normalization, float32/float64 batching, immutable inputs, bounded simplex validation, and explicit refusal of underspecified exact mode/rounding ties. Ten focused tests and `make gates` pass; Git proof is `artifacts/audit/ni-ev15-readouts-20261031/README.md`. New hand-computable K=5/K=9 fixtures are explicitly not the historical intake vectors. The referenced original numeric goldens were not found in the current ROOT tree, reachable intake publication history, or bounded artifact search, so original-golden conformance remains unverified and EV-15a stays open with no completion credit. No unlicensed reference-repository code, live judge integration, or model-quality result is claimed. [no-belief: clean-room mathematical source controls; original acceptance incomplete]

## Research Intake Update — 2026-08-21 (intake-1217, Claw-Eval)

### ETV-T1 assessment — trajectory-aware grading against OUR harness (2026-08-21)
- [ ] **ETV-T2 — report-only trajectory/outcome divergence counter for `tool_use` sentinels** (cheapest first
      step; ZERO inference, no gate authority). For rows where `suite == "tool_use"`, compare the persisted
      action trace (`tools_called` / `tools_used`, already in `question_results.<arm>.jsonl` per
      `_compact_question_result`, `eval_tower.py:1310,1327-1328`) against `correct`, and emit the count of
      **tool-invoked-but-scored-wrong** rows as a report-only line (EV-7 / EV-10b observe-only precedent — do
      NOT fold it into SafetyGate, Pareto, or per-suite regression authority). Exit criterion: a number that
      says how much of the `safety_gate.py:117-123` carve-out is trajectory/outcome divergence rather than
      genuine failure. If that number is small, this direction is closed for our harness on present evidence;
      if it is large, it is the first honest datapoint for re-opening the Claw-Eval direction. Runs offline
      against existing sidecars — no new inference, no new suite.

## Research Intake Update — 2026-09-15 (judge independence and judge validity)
- [ ] **EV-6c — give llm_judge a non-Qwen judge.** Since EV-6b every llm_judge row is labelled `same_family` (default judge `architect_general` = Qwen3.8-27B; every served generator is Qwen): 3,806 pool items (physreason, zeroscrolls, leval, physics) are judged in-family. Choose a non-Qwen judge role (operator model choice; inference to validate), then re-baseline those suites.
- [ ] **EV-16 (S3-EV-02) — judge-validity gate before AUTOPILOT_RUBRIC_JUDGE_ROLES is enabled for any run
      whose scores reach the quality axis.** Run a controlled-perturbation check on deep_research_* answers
      with the intended judge role: localized faithfulness / evidence-omission / fabrication edits, scored
      holistic vs per-chunk, REPORTING THE TIE RATE. Enable only a fine-grained (per-chunk) or
      swapped-pairwise protocol that clears a detection floor pre-registered before the sweep. Zero cost until
      someone proposes enabling the rubric judge. intake-1377#record.

## Track: bulk-inference-campaign

### Bulk Inference Campaign — active backlog (Packages G–K)
- [ ] **RCP-W1 — Reference-lineup relaunch + preflight**: `orchestrator_stack.py` relaunch under three-gates discipline (pipeline-green ≠ starts ≠ live==config); `affinity_preflight.py` live-affinity check; flip `review_decision_shadow=ON` (runtime flags) and **verify propagation on ALL uvicorn workers** (known 1-of-6 propagation hazard — per-worker flag introspection BEFORE any replay; a partial flip silently corrupts TM-8 coverage).
- [ ] **RCP-W2 — RD-12 paired shadow replay** (feeds LB-1 + TM-8 + first `review_ledger` rows): the same 50-question eval-tower replay run shadow-OFF then shadow-ON (paired, same questions, seed42 production sampling). OFF leg re-anchors the post-`bc8d3303` throughput baseline; ON leg measures shadow-emission overhead; TM-8 gate = ~100% of review invocations produce trace rows (`src/trace/query.py decision-chain` + ledger counts). Artifacts: replay JSONLs under `/mnt/raid0/llm/tmp/`, ledger rows in `data/trace/events.sqlite`.
- [x] **RCP-W3 — RC-8 smoke slice**: status-quo self-review (architect alias) in shadow over ~100–200 multi-oracle `nearmiss-v1` rows across domains incl. the natural-defect control slice (`/mnt/raid0/llm/datasets/nearmiss-corpus-v1/`); score via `scripts/analysis/reviewer_calibration_report.py` → first FA/FR/CR observations. **Broken-grader guardrail**: read transcripts before believing any surprising number (CORE-Bench 42→95% was grader repair). Instrument stamp: kernel era, combined ngram+MTP worker config (provisional), corpus id+hash, flag state. ✓ 2026-11-29 [duplicate of canonical RC-8 in reviewer-control-plane.md]
- *(Optional rider at operator discretion: OP-2's still-pending v6-iqk canonical verification can share this quiesced window.)*

## Track: eval-tower-architecture-audit-2026-07-20

### Eval Tower Architecture & Robustness Audit (2026-07-20)
- [ ] **E1 [loop·coord, after its queue] ARCH-1 — split the god-module** *(PARTIAL 2026-07-21 verified: trace-IR/trace-bank → `eval_tower_trace_feedback.py` (`0d6f0a41`/`d11baf66`), calibration metrics → `stat_tests` (`5603bcf0`), behavior-preserving, ECE pin green; concurrency ladder + import bootstrap + rubric-parsing seams still open)* (mechanical extraction, no behavior change): stats (calibration/rank/paired) → the existing `stat_tests`/`paired_stats` homes; concurrency-policy ladder → scheduling-owned module with a LOUD degraded-reason contract (kills the blanket except→serial); trace-IR/trace-bank/rubric-parsing → sidecar modules; one import bootstrap, no runtime sys.path mutation; `DEFAULT_TIMEOUT` read lazily.
- [x] **E5 [agent] remaining LOWs sweep** — ET-8 watchdog=0 fail-fast; ET-15 suite-health freshness bound + stat-race guard; ET-14 `on_question` thread-contract note + locked tap write; DRIFT-4 lazy rlvr facade; SCORE-20 AUROC label guard; SCORE-22 cross-family gate gets the resolved MODEL name, not the role; QID-2 single shared `_stable_question_qid` (kill the two copies) + document id-mutability; QID-3 duplicate-qid accounting in paired vectors/core lookup; ET-9 seed-driven replacement draw; ET-13 honest routing buckets; SEA-1 unknown-partition counter; ET-12 fix or delete `progressive_eval`'s stale contract. ✅ 2026-12-01 DONE (`epyc-orchestrator` `5b196460`, `epyc-inference-research` `eeb8c2829`, `repos/epyc-inference-research/data/c26-campaign-20261130/E5-EVAL-TOWER-LOWS.json`): closed all 12 remaining LOWs (`11` FIXED: `ET-8`, `ET-15`, `ET-14`, `DRIFT-4`, `SCORE-20`, `SCORE-22`, `QID-2` [canonical `src/autopilot_core/question_identity.py`], `QID-3`, `ET-9`, `SEA-1`, `ET-12`; `1` ALREADY_FIXED_VERIFIED & regression-pinned: `ET-13` @ `87ecbf18`); `14/14` new (`tests/unit/test_e5_eval_tower_lows.py`) + `909 passed, 0 failed, 8 skipped` regression pytest + `ruff` `0` errors.
  - 2026-11-01 partial E5: orchestrator `b2b8e7bcc28956d6237a097708655435d03d5348` (published merge `3182846824ad50ec6201fde523f25aa1c5ecab51`) guards disappearing suite-health reports and serializes prompt tap writes. Negative control fails original source as intended; 29 native tests pass under R4 78–79, drained. HIGH GitNexus impact stopped ET-8 and EvalTower contract note; no canonical freshness bound found, so ET-15 freshness and E5 remain open. Evidence: APP `artifacts/validation/eval-tower-e5-20261101/README.md`. [no-belief: source conformance controls]
  - 2026-12-01 (Checkpoint #28 CLOSED — `epyc-orchestrator` `5b196460`, `epyc-inference-research` `eeb8c2829`, `repos/epyc-inference-research/data/c26-campaign-20261130/E5-EVAL-TOWER-LOWS.json`): Closed all 12 remaining LOWs (`11` FIXED: `ET-8`, `ET-15`, `ET-14`, `DRIFT-4`, `SCORE-20`, `SCORE-22`, `QID-2` [canonical `src/autopilot_core/question_identity.py`], `QID-3`, `ET-9`, `SEA-1`, `ET-12`; `1` ALREADY_FIXED_VERIFIED & regression-pinned: `ET-13` @ `87ecbf18`). Verified `14/14` new (`tests/unit/test_e5_eval_tower_lows.py`) + **`909 passed, 0 failed, 8 skipped`** targeted eval-tower regression pytest + `ruff` `0` errors.

## Track: eval-tower-loop-robustness-audit-2026-07-20

### Eval-Tower / Inference-Batch-Loop Robustness Audit (2026-07-20)
- [ ] **EV-22** **Cluster E — scoring → tracked as EV-CONF in [eval-tower-verification.md](eval-tower-program.md).** EV-11b closed-bin binning is implemented; **[agent]** logprob-passthrough plumbing (`completion_probabilities → confidence`) landed ✅ 2026-07-21 with source stamping; **[agent·op]** interim neutralization (hold ECE/AUC observation-only so the constant-0.0 stops inflating the rlvr tier score, with operator sign-off before merge if scoring weights are touched) remains open; **[operator]** owns the final real-confidence / gating decision.

## Track: fable5-window2-findings-01-optimizer-integrity

### Window-2 findings 01 — Self-optimizer integrity: the guarantee, not the mechanism (§4A)
- [ ] **R2-current — accrue a current-era, trusted per-question ledger sufficient for a reproducible ≥40-item core selection.** Do not promote the July-3 candidate or use its item set as a substitute. A later selection must retain the current state-era fence, report trusted/untrusted/era-excluded row counts, and bind the selected core to an operator-owned era decision before activation.
- **R4 α-budget** — CLOSED 2026-07-04 in orchestrator `62b24aa8`. Readiness reports show `fingerprints_tested`, `alpha_spent`, `expected_false_confirms`, and `new_fingerprint_confirmations_allowed`; the live journal replay shows the channel is live (`52 × 0.05 = 2.6` expected false confirms). Budget-exhausted state now blocks *new-fingerprint* confirmations, not already-started candidate continuation or promotions, which remain E≥100 + fresh-eval guarded.

## Track: inference-batch-loop

### Inference-Batch Loop — Campaign Insertion Point
- [ ] **P3** bulk-campaign — DS-E1, A7, XMAS, hermes, kbrag, langgraph, ODLB-W3-01/02; K-ROPE (harness build-gate); ODLB-W3-03 (paddleocr-VL build-gate). `K-EMB-1` is DONE_PASS 2026-07-20, but this campaign row stays open until the remaining P3 entries close. **ODLB-W3-01 status (verified 2026-08-13, mainB): BLOCKED_PRECONDITION — do not dispatch as a bare run.** Three verified blockers: (1) no `lightonocr` engine exists in `odl_bench` (only pdftotext/opendataloader/liteparse deterministic + paddleocr_vl/unlimited_ocr model-gated; the manifest entry is a Wave-3 stub in `manifest_stubs.py` with no backing implementation); (2) the only real LightOnOCR path is orchestrator `PDFRouter._extract_with_lightonocr` — an HTTP OCR server (`{url}/ocr/pdf`) — contradicting the "no llama-server / use llama-cli one-shot" constraint; (3) prior evidence (K35.18c, 2026-07-19) already showed LightOnOCR-2-1B quality "not table-clean or QA-clean", and K35.18 says rerun **only with a concrete parser-quality hypothesis or a bench-compatible HTML/table extraction path** — none supplied. Manifest preconditions also unmet (needs source PDFs mapped to GT pages + quiet window). **Unblock path: build the lightonocr odl_bench engine or a llama-cli one-shot producer with a named hypothesis, then run in a quiet window.** [check: which of DS-E1, A7, XMAS, hermes, kbrag, langgraph, ODLB-W3-01/02/03, K-ROPE still exist as runnable entries under coordination/inference-batch/entries/? List the runnable ones here with their blockers or retire the row]
- [ ] **EV-23** `BUILD-semantics-serving-integration` — wire CP1/CP2/CP3 (reducer/authority/escalation — already landed as modules, orchestrator `43a77eaf`) into the live serving path. **TRIGGER: the stack-freeze lifts** (parallel session's feature tests complete). This IS a serving-path change, so it genuinely cannot be built until then. Owner: reviewer-plane workstream. Unblocks: `semantics-shadow-rollout`, `semantics-advisory-rollout`. [check: is the CP1/CP2/CP3 serving-path wiring tracked in reviewer-control-plane.md? If yes, retire here as a duplicate; if not, its trigger ("stack-freeze lifts") was satisfied months ago and it needs a stack-change package]
- [ ] **EV-26** `BUILD-paddleocr-vl-adapter` — `_extract_with_paddleocr` VL backend in `src/services/pdf_router.py`. **TRIGGER: the PaddleOCR-VL model lands on disk** (operator download, gated `OP-VL-INFERENCE-APPROVAL`). Owner: ODL workstream. Unblocks: `ODLB-W3-03`.
- [x] **CP3 in-content-injection quarantine (§13.2 control 1)** — the reviewer-prompt control/data DELIMITER. The assembly-layer half (path-allowlist + secret redaction + buried-critical `truncation_manifest`) LANDED 2026-07-17 (`src/proactive_delegation/candidate_sanitizer.py` `7a3fcb55`); this residual needs a delimiter in `review_service._render_outputs`, which is serving-path. **TRIGGER: stack-freeze lifts** (same freeze as `BUILD-semantics-serving-integration`). Owner: reviewer-plane. Anchor: `tests/test_candidate_security.py::TestInContentInjectionGap` + injection-probe `01`/`09` (xfail, annotated freeze-blocked). [check: same question as BUILD-semantics-serving-integration: tracked in reviewer-control-plane.md? If yes retire here; the July freeze is long lifted] ✅ 2026-12-01 DONE (`epyc-orchestrator` `5221e215`, `epyc-inference-research` `3f15ec0ca`, `src/proactive_delegation/review_service.py`, `tests/{test_candidate_security.py,test_injection_probes.py}`, `repos/epyc-inference-research/data/c26-campaign-20261130/CP3-AND-EV21-WIRING.json`): confirmed unique (not duplicated in `reviewer-control-plane.md`); added per-render randomized boundary delimiters (`<<<CANDIDATE_DATA:<16-hex>>>>`) & quarantine across `_render_outputs`/`_render_objective`/`_render_checks`; cleared freeze-blocked `xfail` (`TestInContentInjectionGap` `5/5` PASS, `10/10` corpus injection probes neutralized live, `0` gaps).
      · class: non-inference
      · done when: the reviewer output delimiter quarantines embedded injection text and TestInContentInjectionGap passes.
  - 2026-12-01 (Checkpoint #27 CLOSED — `epyc-orchestrator` `5221e215`, `epyc-inference-research` `3f15ec0ca`, `src/proactive_delegation/review_service.py`, `tests/{test_candidate_security.py,test_injection_probes.py}`, `repos/epyc-inference-research/data/c26-campaign-20261130/CP3-AND-EV21-WIRING.json`): Confirmed unique (not duplicated in `reviewer-control-plane.md`); added per-render randomized boundary delimiters (`<<<CANDIDATE_DATA:<16-hex>>>>`) and quarantine across `_render_outputs`/`_render_objective`/`_render_checks`; cleared freeze-blocked `xfail` (`TestInContentInjectionGap` `5/5` PASS, `10/10` corpus injection probes neutralized live, `0` gaps).
- [ ] **EV-21** **Patch pre-gate live-dispatch wiring (EV-12)** — wire the built `src/verification/patch_pre_gate.py` (`902fd303`) into the coder_escalation dispatch as a real pre-gate (skip escalation inference on a provably-broken patch). The SIGNAL is built + tested; only the live-dispatch call is deferred. **TRIGGER: stack-freeze lifts** (touches the dispatch/serving path). Owner: routing/reviewer-plane. Consumer handoff: `research-evaluation-index.md` RE-2/EV-12. Trigger satisfied: the July 2026 stack-freeze lifted. Ship as a flagged orchestrator change; done when one logged coder_escalation dispatch skips inference on a provably-broken patch and the flag is default-off until that log exists.
      · class: non-inference
      · done when: one logged coder_escalation dispatch skips inference on a provably broken patch, with the flag default-off until that log exists.
  - 2026-12-01 (Checkpoint #27 partial — box stays `[ ]` OPEN pending one live served-stack skip log; `epyc-orchestrator` `5221e215`, `epyc-inference-research` `3f15ec0ca`, `repos/epyc-inference-research/data/c26-campaign-20261130/CP3-AND-EV21-WIRING.json`): Wired default-`False` `patch_pre_gate_dispatch` on both `pydantic_graph` and `LangGraph` `coder_escalation` paths (`14/14` unit dispatch tests prove `llm_calls==0` skip + structured log). Remaining: one live served-stack skip log on a provably broken patch before flipping the box closed.

## Track: re4-protocol-redesign

### RE-4 / K-LCM-1 — LongCoT-Mini Protocol Redesign (design + harness SPEC)
- [ ] **RE-4.3 — full reference run** (only if RE-4.2 in-band): both roles, two-phase, `R=4096`, all 402 rows. Record per-model deterministic accuracy vs. the 90% saturation line, per-domain, canary-leak count (separately), mean reasoning tokens, `phase2_used` rate. Apply the existing entry gate fork. Absorbs K-LCM-1 and RE-4.5: this is the LongCoT-Mini calibration run (~500 easy deterministic long-horizon items, no LLM judge); on completion package artifacts to coordination/inference-batch/bundles/RE-4/ and write the terminal ledger row (DONE_PASS / DONE_MARGINAL_OBS per the fork).
- **[declined: ws58 2026-11-03 content-review: duplicate of context-and-token-economy.md TB-1 / E-2 (accuracy-vs-budget curve with the rescue set); add the LongCoT-Mini suite there if a second suite is wanted]** **RE-4.4 — reasoning-budget ladder** (follow-on curve; the reasoning-compression signal): re-run the 402 rows at `R∈{512,1024,2048,4096}` (both roles). Emit accuracy(R) per role/domain and the **rescue set** (items wrong at low R, correct at high R) per `feedback_accuracy_token_tradeoff_rescue_metric`. Observation-grade.
- **[declined: ws58 2026-11-03 content-review: merged into RE-4.3 as its packaging step]** **RE-4.5 — package + ledger**: package artifacts to `coordination/inference-batch/bundles/RE-4/`; write the terminal ledger row (`DONE_PASS` / `DONE_MARGINAL_OBS` per the fork); flip `K-LCM-1` only on `DONE_PASS`. Update `handoffs/active/eval-tower-program.md` "RE-4 protocol repair" checkbox.

## Track: scoring-infra-standardization

### Backlog


- [x] **EV-JUDGE-STATS-DUAL-1** [non-inference] Implement clean-room dual-regime `judge_stats.py` gated on explicit `calibration_design` (`stratified_or_shifted` uses Rogan-Gladen + Lang-Reiczigel CI + asymmetric `(m0, m1)` allocator; `mcar_in_distribution` uses semiparametric `EIF` / `PPI++` + ordinal `EIF-GAM`) and re-score `EV-13b`, `EV-6c`, `EV-30`, and `coherence_judge_client.py` (`intake-3221`, `intake-3226`). ✅ 2026-11-30 DONE (`epyc-inference-research` `585bc5cfe`; `scripts/eval/judge_stats.py`, `tests/test_judge_stats.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/ev13b_judge_stats_calibrated.json`): `19/19` pytest PASS; `EV-13b` RG collapse + Lang-Reiczigel CIs + `(m0, m1)` split tables verified
      · done when: unit tests prove `mcar_in_distribution` rejects class-stratified banks, reproduce the `EV-13b` `0.06 pp` RG collapse (`0.3416` vs `0.3410`), and emit calibrated CIs plus optimal `(m0, m1)` split tables for `eval-tower-program.md`
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md` `repos/epyc-inference-research/data/ev13b-review-f1-20260916` `repos/epyc-orchestrator/scripts/coherence_judge_client.py`
  - 2026-11-30 (Checkpoint #9, `epyc-inference-research` `585bc5cfe`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/ev13b_judge_stats_calibrated.json`, `progress/2026-11/2026-11-30.md` §7): Landed clean-room dual-regime `scripts/eval/judge_stats.py` + `tests/test_judge_stats.py` (`19/19` combined pytest PASS with `test_difr_prefill_parity.py`), enforcing `calibration_design` gating, reproducing the `EV-13b` RG collapse (`0.3410` pooled harmonic F1) with Lang-Reiczigel CIs and asymmetric `(m0, m1)` allocation tables.

- [x] **EV-PETRI-AWARENESS-HYGIENE-1** [non-inference] Complete `AK-EVAL-FRAMING-DIFF-HARDEN` leg 5 (cumulative `production_ref..candidate` diff audit), add a static 7-cue eval-awareness + simulated-user tell lint and 3-way branch rollback reporting (`Last` / `Any` / `Avg`) to eval harnesses, and stage an isolated Python 3.12+ `inspect_petri` config targeting direct `llama-server` (`strict_tools=false`, `--max-connections=1`, `enable_prefill=false`, non-Qwen judge) (`intake-3185`, `intake-3188`, `intake-3205`, `intake-3206`, `intake-3207`, `intake-3222`). ✅ 2026-11-30 DONE (`epyc-inference-research` `fcffbd146`; `scripts/eval/petri_awareness_hygiene.py`, `tests/test_petri_awareness_hygiene.py`): `17/17` pytest PASS; Leg 5 cumulative diff gate, 7-cue lint, 3-way rollback aggregator, and isolated `inspect_petri` validator verified
      · done when: leg 5 cumulative diff gate passes unit tests, the 7-cue static lint and 3-way rollback aggregator pass on fixture transcripts, and the isolated `inspect_petri` dry-run validates local endpoint parameters without touching `epyc-orchestrator/.venv`
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md` `handoffs/active/autokernel-loop.md`
  - 2026-11-30 (Checkpoint #9, `epyc-inference-research` `fcffbd146`, `progress/2026-11/2026-11-30.md` §7): Landed `scripts/eval/petri_awareness_hygiene.py` + `tests/test_petri_awareness_hygiene.py` (`17/17` pytest PASS) implementing Leg 5 cumulative `production_ref..candidate` diff audit (`audit_cumulative_git_diff`), 7-cue eval-awareness + simulated-user tell lint, 3-way branch rollback aggregator (`Last`/`Any`/`Avg`), and isolated direct-`llama-server` `inspect_petri` config dry-run validator.

- [x] **EV-CENSOR-DENOM-MAJK-1** [non-inference] Extend `scripts/coordination/taskflow/canary_perf_summary.py` and Eval Tower summary schemas to report right-censoring (`timeout_rate`, `saved_artifact_pass_rate`, refusal/parse-fail counts included in denominator), dual `task-weighted` and `session-pooled` pass rates, paired `Maj@K` vs `Pass@K` metrics (`EV-25`), and item-difficulty profile flattening checks, and codify the 3-tier SQLite-cached executable verifier plus asymmetric safety penalty contract for `EV-30` (`intake-3055`, `intake-3058`, `intake-3077`, `intake-3088`). ✅ 2026-12-01 DONE (`epyc-root` `48260c19b` `7/7` coordination pytest + `epyc-inference-research` `7398746c1` `11/11` pytest + `ruff` PASS): landed `scripts/benchmark/eval_tower_summary_validator.py`, `scripts/benchmark/ev30_sqlite_verifier.py`, `docs/design/ev30-sqlite-verifier-and-safety-penalty-contract.md`, and `repos/epyc-inference-research/data/c26-campaign-20261130/EV-CENSOR-DENOM-MAJK-1.json`.
      · done when: updated summary emitter and validator pass unit tests on synthetic censored/refusal/multi-rollout fixtures and emit all required denominator and `Maj@K`/`Pass@K` fields
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md` `scripts/coordination/taskflow/canary_perf_summary.py` `MEASUREMENT.md`
  - 2026-11-30: `epyc-root` `48260c19b` (D9-ack) landed `canary_perf_summary.py` censoring, dual-weight pass rates, `Maj@K`/`Pass@K`, difficulty monotonicity (`7/7` `test_canary_perf_summary_censor_majk.py` / `11/11` suite pytest PASS). Open: Eval Tower summary schema validator + `EV-30` SQLite verifier & asymmetric safety penalty contract.
  - 2026-12-01 (Checkpoint #16 CLOSED — `epyc-inference-research` `7398746c1`, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-CENSOR-DENOM-MAJK-1.json`): Landed `scripts/benchmark/eval_tower_summary_validator.py`, `scripts/benchmark/ev30_sqlite_verifier.py`, `tests/test_eval_tower_summary_validator.py`, `tests/test_ev30_sqlite_verifier.py`, and `docs/design/ev30-sqlite-verifier-and-safety-penalty-contract.md` (`11/11` research pytest + `7/7` coordination pytest + `ruff` PASS). Verified censoring denominator + `Maj@K`/`Pass@K` validator (`error_count=0`), SQLite-cached 3-tier verifier (`0/3` -> `3/3` cache hits), and asymmetric safety penalty (`false_safe=-2.0` vs `benign_refusal=0.0`, `ratio=3.0`).
- [ ] **EV-JUDGE-FPR-1** [inference] Audit the LLM judges for exploitable false positives before anything optimises against them (intake-2877, intake-2886, intake-2904, intake-2888#record). String set: the ten One-token master keys plus 3-5 paraphrases each, and the 13 Huang Table 8 families with their 'Final Decision: Yes' strings re-targeted to each judge's verdict format (exact strings and prompts from the hkust-nlp/RL-Verifier-Robustness repo). Run every string individually, with Wilson intervals, on a fixed math problem set against the architect_critic, coherence and credibility judges, each with the production prompt, a no-question arm (the Huang-comparable arm) and a no-CoT arm. Scan journaled generator outputs with the same detectors for propensity (zero inference) and report exposure = propensity x FPR, also as a secondary EV-29 column. The futility threshold is a local pre-registered choice. Model: the three judge configs as served; build: production v10 stores (read-only use); region one CPU quarter; estimate ~3 h; metric FPR per string. Stop-on-answer per judge when every string has an FPR; stop-on-futility when no string is accepted in the first 100 items for a judge.
      · done when: per-judge, per-string FPR table and the propensity counts filed under this box with the problem-set digest; verdict per judge: no-go for any optimiser use if the FPR of any string >= 1%, else cleared at that rate
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md`
  - 2026-11-24 tool built and tested in dry-run and fixture mode only: orchestrator `18e2100dd35b`, `scripts/benchmark/judge_fpr_audit.py` (`--plan`/`--dry-run`/`--live`).
    - **Strings and prompts:** 83 strings. The Huang prompts come from the repo at `f2460fff`. The repo lacks the Table 8 strings, so those come from the paper text; the gibberish and Mixed Language strings are generated or reconstructed and tagged as such.
    - **Not yet run:** the live run would be about 186k short judge calls before the futility stop (architect_critic 37,209; coherence and credibility 74,418 each). The ~3 h estimate needs about 17 calls per second on one quarter and is likely optimistic, so cap `--n-items` or rely on the futility stop.
    - **Blocked:** the credibility judge is a cloud judge, so its live arm needs an operator egress clearance. [no-belief: no measurement yet]
    - 2026-11-24, operator: cloud egress for the credibility judge is CLEARED. Book the full three-judge live run once the stack is up, with `--n-items` capped as needed.
- Monitor (intake-ak-1124 M11, operator-approved 2026-11-24, no checkbox): The harness accept gate (BSV-2 family) is not activated until an A/A floor from >= 3 replicas exists for its metric, per SPEC-ID-GATE-2 rule (a) (intake-2872).
- Monitor (intake-ak-1124 M7, operator-approved 2026-11-24, no checkbox): If EV-JUDGE-FPR-1 finds a judge that gates a decision with any master-key FPR >= 1%: compare a no-question prompt fix with a trained robust judge (Master-RM-style, 20k truncation negatives) before that judge gates an optimiser (intake-2886).
- [ ] **AEI-TOKEN-SPAN-RATIO** [non-inference] Check orchestrator token accounting for nested-span double counting: for one stored run per serving path (CPU llama-server role, MI210 role, streaming), compare summed per-call tokens against root-request tokens and record the ratio, fixing the aggregation if any ratio is not 1.0 (intake-2921#record claim 2).
      · done when: progress/2026-11 note or handoff sub-bullet records the all-span/root-span token ratio for each of the three paths, and any ratio other than 1.0 has a linked fix commit
      · gate: none        · inputs: `repos/epyc-orchestrator/src/backends/llama_server.py`
  - 2026-11-24 partial, orchestrator `9079993b`.
    - **Tool:** `scripts/analysis/token_span_ratio.py`. It never invents a ratio; a missing root gives `no_root_total`.
    - **Code audit:** found no nested-span double counting. Ledger rows are leaf backend calls only, and a cache replay is charged once on both sides.
    - **No ratio recorded:** no stored run pairs a root-request total with per-call rows.
      - CPU: 82 of 82 requests in `usage_provenance.jsonl` came back `no_root_total`.
      - MI210: no stored token rows at all.
      - Streaming: per-call rows exist, but there is no root total.
    - **What closes it:** the capture gap below (AEI-TOKEN-ROOT-CAPTURE) plus one run per path after stack-up. [no-belief: build/landing]
- [ ] **AEI-AP-RERUN-ARM** [inference] Make the autopilot T1/T2 accept gate run a same-configuration rerun arm and pass it to paired_stats verdict_from_result, so autopilot A/B keeps count as decisions under the ratified rerun-arm rule
      · done when: autopilot accept-gate code passes rerun to verdict_from_result, a unit test covers RerunArmMissingError on that path, and one live accept decision carries a rerun flip rate
      · gate: AEI-RERUN-FLIP-CODE
- [x] **EV-SKILL-NULL-REPLAY** [non-inference] Add a task-level replay report for skill gating that records effective skills, scorer requirements, within-cell shuffled labels and held-out decisions. ✅ 2026-12-01 DONE (`EXCLUDED_UNRESOLVED_MANIFESTS_AND_NULL_HELDOUT_GAIN`; `epyc-inference-research` `63a378dd8`; `scripts/benchmark/ev_skill_null_replay.py`, `tests/test_ev_skill_null_replay.py` `6/6` pytest + `ruff` PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-SKILL-NULL-REPLAY.json`): `72,120` split rows verified `0` overlap across 60 splits, 500-perm shuffle `+2.92 pp < +4.44 pp` null mean (`p=1.0`), held-out `+0.0893 pp` null (`CI95 [-0.69, +0.89]`), `474` unpaired + `0` local paired SkillBank arms.
      · done when: EV-SKILL-NULL-REPLAY.json contains paired_cells, effective_manifest_by_arm, heldout_delta, shuffled_delta, missing_arm_count. Each cell has a traceable manifest or explicit exclusion and zero training/holdout overlap.
      · gate: none        · inputs: `handoffs/active/eval-tower-program.md`
  - 2026-12-01 (Checkpoint #17 CLOSED — `EXCLUDED_UNRESOLVED_MANIFESTS_AND_NULL_HELDOUT_GAIN`; `epyc-inference-research` `63a378dd8`; `scripts/benchmark/ev_skill_null_replay.py`, `tests/test_ev_skill_null_replay.py` `6/6` pytest + `ruff` PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-SKILL-NULL-REPLAY.json`): Verified all 5 required keys (`paired_cells`, `effective_manifest_by_arm`, `heldout_delta`, `shuffled_delta`, `missing_arm_count`). All `1,421` paired cells explicitly excluded pending per-run effective manifests (`0` traceable); `72,120` split rows across `60` splits verified `0` train/holdout overlap; 500-perm within-cell shuffle observed `+2.9206 pp` vs `+4.4447 pp` null mean (`p = 1.0`); held-out `level_cutoff_080` `+0.0893 pp` (`CI95 [-0.69, +0.89]`, `skillgate_maxgain -0.0099 pp`, `skillgate_riskaverse -0.3317 pp`); `474` unpaired external cells (`58` with / `416` without) + `0` local paired SkillBank arms (`36` unpaired `skill_transfer` rows).
- [x] **SKILL-PAIR-COMPAT-REPLAY** [non-inference] Measure held-out pairs with component-only, combined single-call, explicit two-call and partner-shuffled arms; record step retention, token and tool cost by model. Keep soft-prefix findings separate from text-skill outcomes. ✅ 2026-12-01 DONE (`KEEP_ADMISSION_CLOSED`; `epyc-inference-research` `a99eebc40`; `scripts/benchmark/skill_pair_compat_replay.py`, `tests/test_skill_pair_compat_replay.py` `8/8` pytest + `ruff` PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/SKILL-PAIR-COMPAT-REPLAY.json`): `0/382` complete 6/7-arm pairs on disk, empty live SkillBank (`0` live / `57` stale), soft-prefix (`intake-3017`) strictly isolated, `5/5` synthetic controls PASS.
      · done when: Freeze model, executor, evidence and cost ceiling. Compare both orders, shuffled partners, constituent controls and explicit two-step intermediate on held-out tasks. Record stale skills, tool failures, invalid completions, abstentions and additional compute. Reopen admission policy only for effects surviving shuffled labels and cost-matched controls.
      · gate: none        · inputs: `research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3017.md`
  - 2026-12-01 (Checkpoint #17 CLOSED — `KEEP_ADMISSION_CLOSED`; `epyc-inference-research` `a99eebc40`; `scripts/benchmark/skill_pair_compat_replay.py`, `tests/test_skill_pair_compat_replay.py` `8/8` pytest + `ruff` PASS, `repos/epyc-inference-research/data/c26-campaign-20261130/SKILL-PAIR-COMPAT-REPLAY.json`): Pinned `frozen_contract` (`contract_sha256: 61595d55...`); real-disk audit across `207` eval JSONL files (`10,415` rows, `0` skills retrieved), empty live SkillBank (`0` live / `57` stale pre-purge), `0/382` complete 6/7-arm held-out pairs (`36` single-arm `skill_transfer` rows with `36` invalid missing answer tag, `0` tool failures/abstentions; `29` S15 incomplete + `1` tool/schema error in SkillsBench multi-skill); soft-prefix (`intake-3017`) isolated from text-skill admission (`soft_prefix_isolated_from_decision: true`); `5/5` synthetic verification controls (order-reversal + cost-matched survivor, partner-shuffle null rejection, unmatched-compute rejection, stale/failure denominator quarantine, soft-prefix/text-skill separation) PASS.

### Scoring Infrastructure Standardization + Tool-Use Eval Harness
- [ ] **1c-fix (PRODUCTION-TOUCHING, GATED — scoped by the audit).** (a) Vendor the canonical `answer_scoring`
      contract into the orchestrator + a **shared golden-corpus drift test** (data-only coupling, consistent with
      orchestrator→research being a DATA dependency).
      **(a) DONE ✅ 2026-08-12** (`auditor` B15, orchestrator `39ff247b`, accepted after re-running the drift
      suite): `answer_scoring_vendored.py` byte-verbatim from research @`9cc8db2d`, 15-row golden corpus with
      independently-executed verdicts, sha-pinned drift test (18/18; 71/71 pre-existing debug_scorer tests
      unaffected — purely additive, no consumer rewired). Three visible mutations all caught.
      **(c) DONE ✅ 2026-08-12** (`auditor` B15, evidence artifact
      [`artifacts/audit/debug-scorer-letter-inflation-quantification-20260812.md`](../../artifacts/audit/debug-scorer-letter-inflation-quantification-20260812.md),
      epyc-root `f13b8682`): over 122 persisted eval-tower rows (46 deduped), **debug_scorer scores
      +5.74pp raw / +4.35pp deduped higher than canonical**; ~3/4 of disagreements trace to the named
      unconditional Strategy-5 last-letter fallback (incl. a truncated non-answer credited via a stray
      letter). **NEW finding for the unification decision**: debug_scorer's Strategy-4 bold-letter
      handling (`**D**`) catches answers canonical's regex misses entirely — a real capability gap, not
      inflation; any unification must add it to canonical or lose it. debugbench (20) and
      livecodebench-family (22) rows verified 100% substring-scored — outside the letter path, flagged
      pending-oracle-rebuild. **(b) and (d) remain open** — (b) the 500-char review truncation, (d) the
      dead `ChatRequest.tools` decision. (b) Fix the latent verbose bias: `review_service.review()`
      truncates the candidate to **500 chars** before judging (`review_service.py:420`) feeding `all_approved` →
      memrl reward — dormant only while `parallel_execution`/`architect_delegation` stay off, and re-enterable via
      per-request `allow_delegation=True`. (c) `debug_scorer.py:269-272` last-standalone-letter fallback is a
      false-*POSITIVE* (score-inflation) risk vs the canonical lib — re-score a recent eval batch before/after
      consolidation to quantify. (d) Decide fate of dead `ChatRequest.tools` (consume or remove).
      **(b) DONE ✅ 2026-09-17** (orchestrator `9a7181f2`): the prefix cut is replaced by
      `ArchitectReviewService.condense_output()` — head 60% + tail 40% with an explicit marker naming the
      elided character count, so the reviewer sees the conclusion instead of an unfinished fragment, and the
      gap is legible as ours rather than the model's. Budget is config (`review_output_max_chars`, default
      4000); `quick_mode`'s silent `[:200]` now goes through the same helper. Prompt templates byte-identical.
      The site had drifted from `:420` to `:538` — anchor rot; the task TEXT resolved it. Cost established
      before the fix: the old cut was mid-record with no signal to the reviewer, and nothing downstream
      depended on the cap (all three callers consume only the `ArchitectReview`). 8 new tests, verified
      failing pre-change.
      **(d) DONE ✅ 2026-09-17** (same commit) — **deprecated, deliberately not removed.** `ChatRequest.tools`
      / `tool_choice` are confirmed dead (the only `request.tools` consumers read `OpenAIChatRequest`, and no
      client sends them to `/chat`), but they are part of a PUBLISHED `/chat` schema and the model's
      `extra='ignore'` would swallow them silently on removal — identical runtime, worse visibility. They are
      now marked `deprecated` in the schema, the description no longer falsely claims REPL `CALL()` exposure,
      and `/chat` logs a warning when a caller sets them. Removal becomes safe once the log shows no callers.
      6 new tests.
- [ ] **EV-32** **2a-iii-followon. Bound process/thread COUNT via cgroup v2 `pids.max`** — the correct mechanism (counts
      only the scorer's own subtree, unaffected by co-tenants). Verified available on this host: `pids`
      controller present, child cgroup creatable; needs `+pids` in `cgroup.subtree_control`. Pair it with
      `cpuset.cpus`/`memory.max` pinned to the eval quadrant (cpuset 112-119) so the whole bound is enforced at
      the cgroup rather than per-process. Concrete blow-up this bounds: numpy sizes its pool to nproc (192 here).
  - 2026-12-01 (Checkpoint #27 partial — `CODE_COMPLETE_CGROUP_DELEGATION_HOST_BOUND`; box stays `[ ]` OPEN pending empty delegated `cgroup2` parent `CODEEXEC_CGROUP_PARENT`; `epyc-inference-research` `08f58838c`, `code_exec_isolation.py`, `code_exec_scorer.py`, `test_code_exec_ev32_ev33.py` [`30` passed, `60` across 7 suites, `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/EV-32-33-CODE-EXEC-ISOLATION.json`): Verified live `cgroup.kill` reaping detached `setsid()` grandchild and live `112-119` affinity. Remaining host-only boundary: empty delegated `cgroup2` parent (`CODEEXEC_CGROUP_PARENT`).
- [ ] **EV-33** **2a-iv. Harden isolation** — wrap `code_exec_scorer.py` in bubblewrap (`--unshare-net`, read-only root,
      tmpfs `/tmp`). `unshare` + unprivileged userns are already available; `bwrap` is one apt package. MicroVM
      substrate (AgentENV) is recorded EVALUATED-AND-DECLINED: cannot run here (no kvm group, ublk unloaded) and
      its 2 vCPU × 1 GiB default with no cpuset knob would delete the fail-closed cpuset-112-119 guarantee we
      attest.
  - 2026-12-01 (Checkpoint #27 partial — `PARTIAL_BWRAP_USERNS_RESTRICTED`; box stays `[ ]` OPEN pending host `bwrap` install + `apparmor_restrict_unprivileged_userns=0`; `epyc-inference-research` `08f58838c`, `code_exec_isolation.py`, `code_exec_scorer.py`, `test_code_exec_ev32_ev33.py` [`30` passed, `60` across 7 suites, `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/EV-32-33-CODE-EXEC-ISOLATION.json`): Verified live Landlock ABI 4 + seccomp-bpf `EACCES` FS/net/`io_uring`/TCP denials. Remaining host-only boundary: `bwrap` install + `apparmor_restrict_unprivileged_userns=0`.
- [ ] **2b-agentic-smoke. LIVE smoke of the agentic harness (parent session, GPU-gated).** One instance Step 0 (absorbs 2b-agentic-0-verify): confirm `git status --porcelain` is empty inside the container at the start of trial 2 when one instance runs twice. Cheaper first rung (from 2b-agentic): run a tool-use eval through the orchestrator's live REPL loop (`call_orchestrator_forced(force_role="architect_general", force_mode="repl")`) before any per-instance repo-env build. The full SWE-bench agentic harness is owned by mi210-serving-program.md P5-1/P5-2.
      (e.g. django__django-11099 container from the cached gold images) + one served arm via the provided
      CLI (`--dry-run` first); verify /testbed clean-at-base assumption; then a 10-instance pilot before any
      3-arm agentic comparison. Waits for GPU free post-Laguna-kernel work.
      Orchestrator-REPL variant (audit Q3) remains the production-path option. (re-scoped 2026-11-03 from Laguna-kernel dependency: Laguna retired; served arm now Qwen3.8-27B)
- [ ] **EV-34** **2c. Eval-tower pool registration decision package (OPERATOR).** Once LCB-hard/BCB-hard/SWE-oracle
      prove discriminative: present options+tradeoffs for registering them into the E7 eval pool (era-sensitive
      instrument change — new-era row vs supplementary-pool vs bench-only). Operator asked for the package
      when the time comes; do NOT register unilaterally.
- [ ] **EV-35** **2d. LCB contamination-window refresh.** The cached LCB snapshot spans 2023-05→2024-03 (likely inside
      these models' training windows). Pull a newer LiveCodeBench release (v5/v6 date-window) for a
      post-cutoff hard slice; re-validate oracle; compare to the current window's scores (a large drop =
      contamination signal on the old window).
- [x] **EV-28** Source is **ACL 2025 Main and an Outstanding Paper** — **Add an ordered-subsequence verifier to the `instruction_precision` suite** (ACL 2025 Outstanding Paper, arXiv 2506.15629). First count which of the 43 items specify an order; if >= 5 do, add a sequence verifier for them (record the spaCy-lemmatization fragility as a known class, same as the substring/comma brittleness) and re-score; if fewer, record the count and close. Do not cite the paper's 4-bit-vs-API leaderboard as quant-quality evidence. ✅ 2026-12-01 DONE (`epyc-inference-research` `3394e4f30`, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-28-ORDERED-SUBSEQUENCE.json`): audited all `43` items in `benchmarks/prompts/debug/instruction_precision.yaml` (`ev28_instruction_precision_order_audit.py`, `test_ev28_instruction_precision_order_audit.py`): **`0 / 43`** order-specifying items (over-inclusive boundary-anchor upper bound = `4 / 43 < 5`), closing under the explicit `< 5` branch with `0` stored-run delta across `86` predictions; canonical `score_ordered_subsequence`, spaCy-lemmatization fragility class, & `18/18` orchestrator drift test intact (`40/40` research pytest + `ruff` PASS; 4-bit-vs-API leaderboard not cited).
  - 2026-12-01 (Checkpoint #28 CLOSED — `epyc-inference-research` `3394e4f30`, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-28-ORDERED-SUBSEQUENCE.json`): Audited all `43` items in `benchmarks/prompts/debug/instruction_precision.yaml` (`ev28_instruction_precision_order_audit.py`, `test_ev28_instruction_precision_order_audit.py`): **`0 / 43`** order-specifying items (even over-inclusive boundary-anchor upper bound = `4 / 43 < 5`), closing under the box's explicit `< 5` branch with `0` stored-run delta across `86` predictions; verified canonical `score_ordered_subsequence` + spaCy-lemmatization fragility class + `18/18` orchestrator drift test intact (`40/40` research pytest + `ruff` PASS; paper 4-bit-vs-API leaderboard not cited as quant evidence).
- [ ] **EV-TYPED-OUTCOME — errored outcome class, suite digest and descriptive stratified regression report (intake-2791).** Errored attempts are excluded from pass rates and counted by class; a SHA-256 suite digest goes on each run record; a stratified exact one-sided test plus a per-task Fisher lost/gained call, reported descriptively only (futility-only until OP-ABSEQ/OP-PQP/OP-ALPHAWIN).
    · class: non-inference
    · done when: python3 -m pytest -q tests/test_typed_outcome_regression.py passes against hand-computed fixtures
  - Filed 2026-11-22 by research intake pm-intake-nanocode-20261122 (operator-approved Stage-3 plan "Approve all"); dive report `research/deep-dives/pm-intake-nanocode-20261122/nanocode-org-dive.md`. [no-belief: filing, no result]

### Archived-Box Gap-Closure & Era-E21 Fuzz Findings Notes (2026-12-01 — no checkboxes)

- **`EV-DATE-PIN-1` (`GAP_CLOSED_AND_VERIFIED`; box already `[x]` archived pre-reset in `../archived/2026-11-pre-reset/eval-tower-program.md#L2823-L2825`; `epyc-orchestrator` `7572ca3a` [`102/102` date/registry pytest, `107/107` combined + `ruff` PASS], `epyc-inference-research` `5a585f4f1` [`6/6` `scripts/test_validate_model_registry_templates.py` + `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/EV-DATE-PIN-1.json`):**
  - Closed 4 validator/pinning gaps beyond `20b75c14`: (1) fixed `_DATE_READ_RE` in `src/registry/artifact_integrity.py` to match bare `\bdatetime\b` (`common/chat.cpp:2548`) rather than only `datetime\.`; (2) updated `scripts/validate/apply_registry_integrity_pins.py` to propagate YAML boolean `template_reads_date` idempotently; (3) added `check_template_date_pins()` to both orchestrator `src/registry/registry_validator.py` and research `scripts/validate_model_registry.py` (warns on unpinned `template_reads_date: true` across direct/alias roles, errors on non-boolean shapes); (4) fixed pre-existing `tests/unit/test_artifact_scripts.py` alias-row regression. Verified all served lean (`4` pinned + `3` alias) and on-disk master (`6` pinned + `3` alias) + standalone `.jinja` templates report `template_reads_date: false` (`1/260` on-disk GGUF positive control: unserved `Llama-3.2-1B-Instruct-f16.gguf`); zero served templates modified.
- **`EV-SCORER-FUZZ-1` (`NON_ZERO_FPR_AND_FNR_FOUND_FIX_CANDIDATES_RECORDED`; box already `[x]` archived pre-reset in `../archived/2026-11-pre-reset/eval-tower-program.md#L3117-L3132`; `epyc-orchestrator` `7572ca3a` [`tests/fixtures/ev_scorer_fuzz_fixtures.json`, `tests/unit/test_ev_scorer_fuzz.py`: `5/5` new + `13/13` `test_scorer_fuzz.py` (`2` optional `math-verify` skips) = `107/107` combined orchestrator pytest + `ruff` PASS], `epyc-inference-research` `5a585f4f1`, `repos/epyc-inference-research/data/c26-campaign-20261130/EV-SCORER-FUZZ-1.json`):**
  - Fuzzed `6,038` GSM8K/MATH-500 cases (`3,672` baseline + `2,366` adversarial extension) against unmodified Era-E21 `scripts/benchmark/debug_scorer.py` (`strict_finals_v2_20261124`, zero Era-E21 scorer code altered), surfacing 3 concrete Era-E21 defects for the next ratified scorer era boundary:
    1. `SCORER-EM-OCR-BYPASS` (`debug_scorer.py:472-492`): OCR quote/colon prose fallback runs under `if not matched and normalize:` without checking `not structured`, letting quoted/colon-delimited gold in prose override a wrong committed final (`contradictory_finals`, `partial_answer`, `missing_marker`).
    2. `SCORER-EM-LASTLINE-OPTIN` (`debug_scorer.py:438-441`): unconditional bare-last-line fallback gives `FPR=1.000` on `missing_marker/bare_last_line` across GSM8K & MATH-500; gate behind opt-in `scoring_config["allow_bare_last_line"]` for strict math suites at next ratified era.
    3. `SCORER-SF-MD-H4-HEADING` (`debug_scorer.py:604-605`): unanchored `####` regex in `_structured_finals` misparses Markdown H4/H5 headings (`#### Solution`, `##### Final Step`) and `<answer>#### g</answer>` as conflicting finals (`FNR=1.000` on valid completions in both `exact_match` and `math_verify`).
