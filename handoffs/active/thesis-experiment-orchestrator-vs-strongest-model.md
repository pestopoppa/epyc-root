# Thesis Experiment — does the orchestrator beat the strongest model alone?
**Status**: ACTIVE — unparked by operator `2026-10-29`; queued immediately after `v11` bring-up with active escalation trigger.
**Row**: UFH-13
**Domain**: user-facing-harness

**Status:** **ACTIVE 2026-10-29** (operator 2026-10-29: run the UFH-13 thesis experiment now (unparked); previously PARKED 2026-09-28, in chat, session
https://claude.ai/code/session_01FKXdQsgLuwnFVWQ3npGfrJ).
**Scratch**: `/mnt/raid0/llm/tmp/thesis-ufh13/`
- **Why.** A2's escalation is driven by episodic-memory Q-values. The store holds 64,396 memories, the newest written
  2026-09-24, all learned while `architect_general` was the 27B, before the ARCHSWAP was applied on 2026-09-28. A2
  would therefore test an untrained router on a new stack, and a low G could not separate "routing does not help"
  from "routing has not learned this stack".
- **No routing-independent gap check (A0 vs A1).** The operator ruled it not worth running: public quality benchmarks
  already exist for these models and already answer whether a gap worth routing for exists.
- **The autopilot run that would train escalation on the swapped stack waits for the second MI210**, which the
  operator installs.
- **Reopen trigger:** an autopilot run has trained escalation on the swapped stack. Then TE-reopen (below): review the
  escalation design first, then TE-pilot and A2 under the frozen rule.
- **Everything stays in place:** the runner (research `2b59bebe`), the pilot pool, the pre-registration (decision rule
  frozen, TE-3a decisions recorded) and `v1_escalation` (production, opt-in per request).
- Before parking: the decision rule was PRE-REGISTERED (X = 0.75, Y = 0.50; OP-66, 2026-09-27), TE-0 to TE-3a were
  done, and the ARCHSWAP was signed (2026-09-28), merged and brought up by B1 (ARCHSWAP-1 to ARCHSWAP-3 below). No
  scored item has run.
- **Live while parked (the ARCHSWAP residue, workspace-ec, formerly workspace-8d):** only ARCHSWAP-3b is left: the A-3
  frontdoor scout-stage claim sample, taken at the next frontdoor scout stage. ARCHSWAP-4 is done (2026-10-01:
  `:8074` relaunched under `architect_general`, 0 drift). ARCHSWAP-5 is done (2026-09-29).
**Priority**: HIGH — active (operator 2026-10-29: run the UFH-13 thesis experiment now (unparked)). The 2026-09-27 narrowed plan ("point all work at the thesis experiment") no longer ranks work
(operator, 2026-09-28): until the second GPU is in, the working direction is infrastructure and design work with the
operator (see `CURRENT-CAMPAIGN.md`, 2026-09-28). The freeze list at the end still binds INFERENCE-bearing steps; the
design and documentation work of a frozen item may proceed.
**Created:** 2026-09-27, promoted from `repl-embedding-retrieval.md` REPL-EMB-B.1 (the quality-baseline seed).
**Owner index:** [user-facing-harness-index.md](user-facing-harness-index.md) (UFH-13).
**Depends on:** an autopilot run that trains escalation on the swapped stack (after the second MI210; TE-reopen). The
ARCHSWAP role-swap package (workspace-8d) was signed 2026-09-28 (receipt `RATIFY-ARCHSWAP-20260927`, OP-68 resolved)

> **2026-11-29 Compaction Note:** Closed checkboxes (`2`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/thesis-experiment-orchestrator-vs-strongest-model.md`](../archived/2026-11-pre-reset/thesis-experiment-orchestrator-vs-strongest-model.md). All active open boxes below are preserved intact (including multi-line wrapped text).

### Backlog

- [x] **UFH13-COORD-METRICS-1** [non-inference] Add `Organizing Intelligence` coordination metrics (`Delta_L_mosaic`, `eta_coord`, `a(lambda)` over device-seconds, Prop. 7 `Delta_y_star`, and `gamma_hat`) to thesis scoring plus `emit_results.py`-style sample-census contamination guards for `eval-tower` (`intake-3108`, `intake-3151`, `intake-3155`). ✅ 2026-11-30 DONE (`epyc-inference-research` `496f493df`; `scripts/benchmark/thesis_ufh13/`): `50/50` pytest/unittest PASS (`21` new + `29` existing), `ruff` clean, frozen OP-66 rule & 395-item SHA untouched
      · done when: unit tests on synthetic multi-arm `records.jsonl` fixtures emit all 5 coordination metrics, fail closed on census/truncation contamination, and note Prop. 6 pre-ARCHSWAP confound in the manifest
      · gate: none        · inputs: `handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md`
  - 2026-11-30 (Checkpoint #8, `epyc-inference-research` `496f493df`, `progress/2026-11/2026-11-30.md` §6): Landed `scripts/benchmark/thesis_ufh13/{coordination,guards,records,score,run_thesis}.py` + `test_ufh13_coord_metrics.py` implementing all 5 `Organizing Intelligence` coordination metrics (`Delta_L_mosaic`, `eta_coord`, `a(lambda)` over device-seconds, Prop. 7 `Delta_y_star`, `gamma_hat`), fail-closed sample-census/truncation contamination guards, and Prop. 6 pre-ARCHSWAP confound manifest note. Verified `50/50` pytest/unittest PASS (21 new + 29 existing), `ruff` clean, and frozen OP-66 decision rule & 395-item SHA untouched.

## Tasks
- [x] **TE-3 — build and freeze the manifest (zero inference).** ✅ 2026-12-01 DONE (`epyc-inference-research` `15f7c5a1f`, `repos/epyc-inference-research/data/c26-campaign-20261130/TE3-TEPREA2-MANIFEST-FREEZE.json`, `thesis_ufh13_manifest/{run_manifest.json,suite_questions.sha256,FROZEN-AT-LAUNCH.sha256}`): verified runner, landed `manifest.py` + `tap_aggregator.py` (`ufh13-tap-consultant-ds/v1`), recorded `--transport v1` deviation, froze deterministic manifest + SHA sidecar (`5/5 + 1/1 OK`, frozen OP-66 rule & 395-item SHA untouched, `59/59` pytest + `0` ruff).
  - The driver: a per-item OpenCode headless run through `scripts/harness/hs4_p04_acceptance.py`'s pattern. Pass the
    prompt on stdin, not positionally (HS-4 P7). Use one config per arm and randomized interleaving.
  - The consultant device-seconds aggregator over the tap, with offline tests.
  - The sha sidecar for the suite, then `FROZEN-AT-LAUNCH.sha256`.
  - Freeze only after TE-0 and TE-3a. The runner (research `2b59bebe`, `scripts/benchmark/thesis_ufh13/`) is the
    driver; TE-3a (a) chose `--transport v1`, so it drives `/v1` directly and the OpenCode-driver bullet above is
    superseded. The manifest records the transport and the deviation.
  - 2026-12-01 (Checkpoint #42 CLOSED — `epyc-inference-research` `15f7c5a1f`, `repos/epyc-inference-research/data/c26-campaign-20261130/TE3-TEPREA2-MANIFEST-FREEZE.json`): Zero-inference manifest freeze complete. Landed `scripts/benchmark/thesis_ufh13/{manifest,tap_aggregator}.py` (`ufh13-tap-consultant-ds/v1`) + `tests/test_te3_te_pre_a2.py`; recorded `--transport v1` deviation (OpenCode driver superseded); froze `thesis_ufh13_manifest/{run_manifest.json,suite_questions.sha256,FROZEN-AT-LAUNCH.sha256}` (`5/5 + 1/1` `sha256sum --strict` PASS, frozen OP-66 rule & 395-item suite SHA `1532906b...` untouched, `59/59` pytest + `0` ruff).
- [x] **TE-4 — belief-kernel write side before the first scored item** (`vidya-belief-substrate-program.md` VB-THESIS-1; ✓ 2026-11-29 [quarantined: vidya-belief-quarantine]
  source row in `scripts/vidya/adapters/README.md`). Write per-item rows with the arm, item id, suite, correct,
  escalation fields, consultant and frontdoor device-seconds and wall, plus the manifest digest. Project; do not grade.
  - Progress 2026-09-27: research `2b59bebe`'s `run_thesis.py score` writes the `belief_measurements.jsonl` sidecar
    (`ufh13-thesis-belief/v1`, attestation = `records.jsonl`). The read-side adapter is VB-THESIS-2.
- ARCHSWAP-1 (signed 2026-09-28, receipt `RATIFY-ARCHSWAP-20260927`) and ARCHSWAP-2 (lanes merged with the A-3 fix `9a4785e1`, 2026-09-28) are done: § *Completed Scope*.
- **[declined: ws58 2026-11-03 content-review: superseded — every step is done (B1 reload, pipeline check, P1-P4 proofs, reviewer/planner resolution) except the A-3 scout-stage claim sample, which is carried by the ARCHSWAP-3b sample box below]** **ARCHSWAP-3 — bring-up B1: one API-only reload, fused with TE-reload** (PACKAGE §7 steps 5-7).
  - Run `orchestrator_stack.py reload orchestrator` with `ORCHESTRATOR_V1_ESCALATION=1`. Do not stop autopilot.
  - Run `stack_change_pipeline.py check --numa-mode both`. Expect only the two slot_save_path lines.
  - Run the serving proofs:
    - P1: an escalation reaches `:8074`;
    - P2: `architect_critic` answers from `:8083`;
    - P3: `coder_escalation` and `ingest_long_context` answer from `:8083`;
    - P4: `url_snapshot` equals `evidence/urls-after-static.tsv`.
  - Prove the reviewer and planner resolve to the 27B.
  - **A-3 side effect.** Frontdoor scouts now hold the frontdoor claim for their whole stage (budget up to 240 s).
    During the first scout stage after the reload, sample the claim state and any `contention_denied` or 503 on
    concurrent frontdoor calls. Record either "no denials" or the denial rate.
  - Done 2026-09-28: the B1 API-only reload (PID 1100541, `ORCHESTRATOR_FEATURE_V1_ESCALATION=1`), `check`, P4 and the reviewer/planner resolution (§ *Completed Scope*). This box ticks when ARCHSWAP-3b does.
- **[declined: ws58 2026-11-03 content-review: duplicate — P1-P3 are proven (Completed Scope); the only residue is the A-3 sample box directly below, which stays open]** **ARCHSWAP-3b — P1-P3 serving proofs** (split from ARCHSWAP-3 on 2026-09-28).
  - P1 (`:8074`) and P2/P3 (`:8083`; templated answers with `reasoning_content` since RI-23, 2026-09-29 15:04Z) are proven: § *Completed Scope*.
  - [ ] [inference] The A-3 side-effect sample from ARCHSWAP-3: during the next scout stage on the frontdoor after 2026-09-29,
    sample the frontdoor claim state and any `contention_denied` or 503 on concurrent frontdoor calls, and record
    either "no denials" or the denial rate, unless it was already recorded. (Reworded 2026-09-30: the first scout
    stage after the reload passed unobserved.) Done when one scout stage's claim state and denial count (or "no denials") are recorded here with the window; stop after one observed stage.
    - 2026-09-29: P1-P3 are all proven, so this sample is the only open item left in ARCHSWAP-3b. It was not taken
      in the :8083 window, which exercised :8083 roles only (no frontdoor scout stage).
- [ ] **TE-pilot — measure the A2 escalation rate before the full window.** [inference] Run `pilot 20` on non-suite items. The
  main risk is that `/chat`'s triggers are conservative: the quality detector is gated by `generation_monitor`, and
  the review gate fires only at Q < 0.6. If A2 barely escalates, A2 ≈ A1 and the full window buys little; decide
  before spending it.
  - ~~PARKED 2026-09-28~~ ACTIVE: operator 2026-10-29: run the UFH-13 thesis experiment now (unparked).
- [x] **TE-pre-A2 — prerequisites before any A2 run (was TE-reopen; the operator unparked the experiment 2026-10-29, so the "escalation trained on the swapped stack" trigger no longer gates it).** (1) Escalation-design review: RI-18c removed the review gate, verdict and revision from all five call sites, so A2 has no review-gate trigger; any A2 arm must name its escalation trigger explicitly (the Q-value trigger as-is, or a registered consultant-answers variant on a different trigger — a new registration, never an edit of the frozen rule). (2) Record in the manifest that the escalation Q-values were learned on the pre-ARCHSWAP stack (store newest 2026-09-24), as a declared confound of A2. Done when (1) names the A2 trigger in the manifest and (2) is written there; then TE-pilot, TE-5, TE-6. ✅ 2026-12-01 DONE (`epyc-inference-research` `15f7c5a1f`, `repos/epyc-inference-research/data/c26-campaign-20261130/TE3-TEPREA2-MANIFEST-FREEZE.json`): named A2 escalation trigger (`x_escalation=auto` Q-value + post-RI-23 review gate + registered `A2_consultant_answers` variant without modifying OP-66) and declared Prop. 6 pre-ARCHSWAP Q-value confound (`store newest 2026-09-24`) in frozen `run_manifest.json` (`59/59` pytest + `0` ruff).
  - Renamed from TE-reopen (ws58 2026-11-03 content-review). [moved: handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md]
  - Trigger: an autopilot run has trained escalation on the swapped stack (`architect_general` = Flash-Next). That run
    waits for the second MI210.
  - First, review the escalation design. Under the review gate, a WRONG verdict is rewritten by `worker_general`
    (TE-3a (c)), not answered by the consultant, which makes G ≥ 0.75 structurally hard. Consider a registered
    variant in which the consultant answers. The rule is frozen, so a variant is a new registration, never an edit.
  - Before any A2 run under `x_escalation=auto`, land `routing-intelligence.md` RI-22: the review gate, one of A2's two
    escalation triggers, is a silent no-op when the verdict goes to the 27B (`architect_critic`, untemplated
    `/completion`, thinking on, so the reply is never `OK`/`WRONG`). Under `x_escalation=architect_general` the verdict
    goes to Flash-Next and works. RI-22's fix waits on the RI-23 lane decision (operator). (2026-09-28)
    - ✅ Satisfied 2026-09-29: RI-22 is fixed in production by RI-23 (orch `e0787feb` on main, flag
      `thinking_roles_chat_lane` enabled at `a504ba28`, API-only reload). The 27B verdict now runs templated,
      thinking-off, with `skip_suffix`, and parsed 2/2 against 0/2 before (RI-23b). An A2 run under
      `x_escalation=auto` no longer has a dead review-gate trigger. The escalation-design review above still applies.
  - **SUPERSEDED 2026-09-30 (void):** DS41 moved its planner and critic off-host at 2026-09-30 02:36Z, so `:8083` no
    longer carries DS41's two 27B lanes. Original text kept for the record:
    ~~Before any A2 or autopilot run that sends traffic to the 27B roles: check `:8083` KV headroom. From 2026-09-29
    DS41 runs two 27B planner lanes on `:8083` (per-session cap 90,112 tokens, peaks 44k-76k), which can hold ~180k
    of the 196,608-token `-kvu` pool and leaves ~16k for `architect_critic`/`coder_escalation`/`ingest_long_context`.
    Ask workspace-76 to lower DS41's per-session cap (or move the run to a DS41 pause) first.~~
  - 2026-09-30, from `routing-intelligence.md` RI-18 (structural **observations**, not gating claims; design
    `/mnt/raid0/llm/tmp/ri18/DESIGN.md` §1). They bear on the escalation-design review above:
    - (a) `_should_review` returns False for any answer under 50 chars. The frozen suite and the pilot pool both end
      "Answer with the letter only"; on the A4 proxy (same base model) the median answer is 1 char and 58-77% are
      under 50 chars. **So A2's review-gate trigger is structurally inert on the frozen letter-only suite**: A2's
      escalation there rests on its other trigger.
    - (b) The gate's KNN retrieves with `min_q_value=0.3`, so it never sees the Q < 0.3 failures: 5,484 of 33,293
      frontdoor routing memories (16.5%) are invisible, and of the retrievable ones only 8.4% have Q < 0.6.
    - (c) The verdict prompt truncates the question to 300 chars (and the answer to 1,500). 86% of pilot-pool
      prompts exceed 300 chars, so the reviewer usually never sees the MC options.
    - RI-18's pre-registered counterfactual (re-rendered pilot pool + `olympiadbench_hard`, 2026-09-30) measures
      whether the review helps at all; its verdict, and its secondary rule on the 300-char cap, feed this review.
    - 2026-10-03: **RI-18's verdict is DROP** (scored 2026-10-01, `routing-intelligence.md` RI-18). It bears on this
      review in three ways.
      - Reviewing every answer costs a net −38.3 per 100 items, CI [−42.7, −34.0]: the 27B verdict flags most correct
        answers WRONG, and `worker_general`'s rewrite breaks them. That confirms TE-3a (c)'s concern as a measurement.
      - The 0.6 gate never fired on 579 items.
      - The 300-char cap stays (HOLD_CAP_300).
      - RI-18c removes the gate, the verdict and the revision from all five call sites, `v1_escalation` included. After
        it lands, A2 has no review-gate trigger at all. Any registered A2 variant must name its escalation trigger
        without it, for example a consultant-answers variant on a different trigger.
  - Then run TE-pilot and A2 under the frozen rule (TE-3 freeze, TE-5, TE-6).
  - 2026-12-01 (Checkpoint #42 CLOSED — `epyc-inference-research` `15f7c5a1f`, `repos/epyc-inference-research/data/c26-campaign-20261130/TE3-TEPREA2-MANIFEST-FREEZE.json`): Escalation-design review and Prop. 6 confound declaration frozen in `thesis_ufh13_manifest/run_manifest.json` (`manifest_sha256=6b65a03b...`): named `x_escalation=auto` Q-value + post-RI-23 review-gate trigger (`quality_escalation`), documented registered `ufh13-a2-consultant-answers-v1` (`A2_consultant_answers`, `modifies_frozen_op66_rule=false`), and declared `prop6_pre_archswap_q_store` (`store newest 2026-09-24`, prior to 2026-09-28 ARCHSWAP); `59/59` pytest + `0` ruff.
- [ ] **TE-5 — run (inference; coordinated window; the main session runs it).** [inference]
  - Needs the role swap applied and serving proved, TE-1 deployed (TE-reload), TE-pilot's escalation rate read, and
    TE-2, TE-3 and TE-4 done.
  - Run the plumbing smoke, then A0/A1/A2 interleaved, then the riders if cheap.
  - Estimate about 2 to 2.5 h: Flash-Next alone ≈ 55 min for 395 items. Frontdoor passes are shorter, and A2 is
    frontdoor plus the escalated items.
- [ ] **TE-6 — verdict.** [blocked-external] Apply the frozen rule and record SUPPORTED / REFUTED / NO GAP / INCONCLUSIVE, with n, CIs,
  amendments and confounds. Route the result to the operator. The verdict is the unfreeze trigger for the frozen list
  below.
- [ ] **EVAL-FACTORIAL-INTERACTION-STUDY-1** [inference] Controlled 2x2 (+ AutoPilot E / optional 2x2x2) factorial ablation on sealed `T2-T4` workloads measuring verified `goodput_qph`, latency distribution, quality, reliability, and energy (`rocm-smi`/RAPL) across `A` (baseline engine + baseline routing), `B` (custom kernels `v14.2.3`), `C` (learned multi-edge `MOBIUS-1 Flash` DM-LoRA), `D` (custom kernels + learned routing), and `E` (+ AutoPilot co-optimization). Estimates cross-layer interaction `I = G_D - G_B - G_C + G_A` and Step 5->6 architectural adaptation bonus `Delta_5_6 = G_reopt - G_fixed` with seeded bootstrap 95% CIs via `scripts/champion/assay_promotion_gate.py --mode full_thesis`. Trigger: post-Path-B `v14.2.3` + `MOBIUS-1 Flash v6` AutoPilot soak. Owner: S0/S1/S3.

### Dec 16, 2026 Morning Brief — Unverified Lead (`intake-4135`, zero checkboxes)

- `M3` (`intake-4135`, `stage1-unverified` inline `@superalesha` bare-metal UEFI swarm showcase): retain signed-diagnostics / hot-swap candidate-bank pattern as an unverified lead only until primary recording, commit, and failing/passing vectors exist.

### Research intake 2026-12-29 Architecture Review (`intake-20261229-arch-review`)

- **M5 (monitor, no box):** Cross-link P1 & P2 receipts directly into S0's existing boxes when post-soak live windows open. *Trigger: P1/P2 pure-CPU contracts land and S0 opens the post-soak v14.2.3 evaluation window.* (Closed as coordination monitor M5 (zero duplicate boxes).. Ref: `research/deep-dives/intake-20261229-arch-review/stage3-plan.md`.)
