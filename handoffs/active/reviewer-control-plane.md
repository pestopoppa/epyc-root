# Reviewer Control Plane — GLM-5.2 Reviewer Capability Gates (H6, slim)
**Row**: REV-02
**Domain**: reviewer-control-plane
**Scratch**: /mnt/raid0/llm/tmp/reviewer-control-plane

> **Fold destination** (BRF-T7-F15, BRF-T7-1, route 1b, 2026-11-03): renamed from `glm52-reviewer-capability-gates.md`; every former handoff of this plan target is a `## Track:` with its own gate marker: `glm52-reviewer-capability-gates`, `reviewer-escalation-and-human-gate-policy`, `reviewer-latency-and-sampling-budget`, `reviewer-model-ablations` (rows REV-05, REV-06, REV-07 retired into REV-02). The former `glm52-reviewer-capability-gates.md` body is `## Track: glm52-reviewer-capability-gates`; tracks those handoffs already had are lifted verbatim after their owner.

> **RETARGETED 2026-09-22 to DeepSeek-V4.1-Flash, by operator decision.** GLM-5.3-Flash (the
> 2026-09-01 subject) was DELETED from disk on 2026-09-22, operator-confirmed — the UD-Q4_K_XL
> model, its DFlash2 drafters and the three `llama.cpp-experimental-glm53-*` worktrees (the
> branches remain pushed). No GLM-5.3 reviewer gate had been run, so nothing measured is lost.
> Operator instruction: "translate the GLM-5.3-Flash handoffs to target DeepSeek-V4.1 instead
> (assuming they are applicable)". The new subject is `deepseek-ai/DeepSeek-V4.1-Flash`, arch
> **`deepseek41`** (763B MoE, 384 experts, 40 layers, 3 MTP layers, Engram n-gram tables,
> hyper-connections, sparse attention). The artifact is `antirez/deepseek-v4.1-flash-gguf` Q4,
> ~483 GiB: Q4_K routed experts; Q8 attention, shared experts and output; native FP8 Engram
> tables ~189 GiB. It has been downloading since 2026-09-22. Filename is still retained for
> link stability.
>
> **Applicability.** The same split as the 2026-09-01 retarget applies. The three capability
> questions (GC-1/2/3), the corpus and harness assets, the representation guards and the rule
> against rerunning unchanged slices all carry over unchanged. They are model-agnostic.
> Nothing from GLM-5.3-Flash is carried forward: its `glm5next` arch, its `indexer.kpool` field,
> its UD-Q4_K_XL quant profile and its footprint are all VOID for this subject. The GLM-5.2
> `indexer_top_k` schedule is still historical only. DeepSeek-V4.1's sparse-attention selection
> cap must be derived from scratch on the ported tree, by the same method (a prompt-band sweep
> with an exact-output check). An under-sized cap corrupts output before it degrades quality.
>
> **BLOCKED until [`deepseek-v41-flash-evaluation.md`](deepseek-v41-flash-evaluation.md) clears its
> port, load/coherence and sparse-attention-disposition gates (the equivalents of INF-69 T0-T2).**
> Production v9 knows only `deepseek4`, not `deepseek41`, so no tree on this host can serve the
> model yet. An experimental port is required first.
>
> ---
>
> *Superseded banner, retained as history:*
>
> **RETARGETED 2026-09-01 to GLM-5.3-Flash, by operator ruling.** The original subject, GLM-5.2
> UD-IQ2_M, was ruled KILL (OP-8) and its 223 GB artifact deleted, so every gate below was
> unrunnable as written. Filename retained for cross-reference stability (~19 inbound links), as
> the GLM-5.2 evaluation handoff did before it.
>
> **What transfers** (model-agnostic, and the genuinely valuable half): the three capability
> questions — GC-1 strict-IF / typed emission, GC-2 rubric authoring, GC-3 why-diagnosis — and the
> whole corpus/harness asset built to ask them honestly: the representation-mixing bug fix (the
> runner refuses `substring`/`exact_match` answer-fragment rows and records mixed source-suite /
> scoring representations), the C-CRAB accept-control relabel that produced a decision-grade
> hard-accept pool, and the standing rule against rerunning unchanged slices. None of that depended
> on which model was behind the endpoint.
>
> **What does NOT transfer** — treat as historical evidence about a deleted model, never as
> carry-forward state: every GLM-5.2 *measurement* (`FA 41.7%` / `FR 25.0%` on matched C-CRAB,
> JudgeBench-GPT `22/24`, SWE-bench-Verified `22/24`), and every GLM-5.2 *serving* constant — the
> next-power-of-two `indexer_top_k` schedule (`2048`/`4096`/`16384`), the DSA-DENSE-MASK
> disposition, and the protocol/channel matrix's prompt bands. GLM-5.3-Flash is arch **`glm5next`**
> (288x10B), not `glm-dsa`, and it carries a NEW `indexer.kpool` field: those constants must be
> re-derived, not inherited. Assuming them is the fastest way to get a wrong quality verdict.
>
> **BLOCKED until [`glm53-flash-evaluation.md`](../completed/glm53-flash-evaluation.md) (INF-69) clears T0-T2**:
> no tree on this host is yet known to load `glm5next`, and the `indexer_top_k`/`kpool` semantics
> gate output correctness before they gate quality — an under-sized cap corrupted GLM-5.2's exact
> output above its prompt band, and a quality run under a wrong cap measures the cap, not the model.
**Status**: active — **re-blocked 2026-09-22 on the DeepSeek-V4.1-Flash port** (see banner). The rest of this line is the GLM-5.2 status, kept as history: GC-0d reviewer-serving chat protocol/schema gate closed; GC-1/2/3 smoke probes and repair smokes now executed under the next-power-of-two GLM top-k schedule (`2048` through ~2.05K, `4096` through ~3.05K, `16384` at ~12.05K). Natural-prompt repair smokes pass the small synthetic checks. The initial real near-miss slices were quality-blocked, then diagnosed as representation-mixed: the binary-schema n=24 selected exact-answer controls, substring/code-prefix controls, Python patch diffs, and C-CRAB patch reviews in one "balanced" slice. The runner now records/refuses mixed source-suite/scoring representations and refuses `substring`/`exact_match` answer-fragment rows by default. Homogeneous `cruxeval/exact_match` n=24 improved to `FA 0.0%`, `FR 16.7%` only when scoped as exact-answer review; matched C-CRAB patch-diff n=24 failed by over-approval (`FA 91.7%`, `FR 16.7%`). Curated oracle-note repair now rejects all six old false-accepted C-CRAB hard negatives in a targeted n=12 screen (`FA 0.0%`). The mechanical c-CRAB accept-control relabel/rebuild now yields a decision-grade hard-accept pool (`n=24`), and the matched C-CRAB P-REV-1 confirmation completed but failed admission (`FA 41.7%`, `FR 25.0%`, parse `0.0%`). External evidence is mixed: JudgeBench-GPT exact choice is positive (`22/24`, `91.7%`) and SWE-bench-Verified accept controls are positive (`22/24`, `FR 8.3%`, parse `0/24`), but neither clears C-CRAB hard-negative patch-review risk. GLM remains research-only; patch-review role admission is not cleared. Raw `/completion` and `/v1/completions` remain unvalidated and are not the default reviewer-serving channel.
**Created**: 2026-07-16 (Architect→Reviewer control-plane series; see index)
**Categories**: agent_architecture, quantization, local_inference
**Index**: [`reviewer-control-plane-index.md`](reviewer-control-plane-index.md)
**Related / ownership boundary**: **infra tasks (download/sha256/load-smoke/CPU-bench/expert-routing-skew profile) live in [`glm51-reap-cpu-evaluation.md`](glm51-reap-cpu-evaluation.md)** (parallel-session-owned) — this handoff holds ONLY the reviewer-specific capability gates and must not duplicate that work. Kernel-side blockers live in [`gemma-challenge-kernel-techniques-v7.md`](rocm-kernel-authoring.md#track-gemma-challenge-kernel-techniques-v7); GLM cache/runtime reconciliation is closed by K23 / experimental-v7 `3dee86a5a`, sparse final-attention remains kernel work, and current-source 32K needle/coherence currently fails with malformed `peg-native` output.
**Repo**: `epyc-orchestrator` + `epyc-inference-research`
**Priority**: LOW — T7 (rank 163): 12 of 25 open items blocked; reviewer gates wait on the DeepSeek-V4.1-Flash retarget and approved claims.

> **2026-11-29 Compaction Note:** Closed checkboxes (`102`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/reviewer-control-plane.md`](../archived/2026-11-pre-reset/reviewer-control-plane.md). All active open boxes below are preserved intact (including multi-line wrapped text).

## Track: glm52-reviewer-capability-gates
- [ ] **GC-1a — Strict-IF / typed-emission claim-grade gate (P-REV-1)** [inference]: rerun on the approved claim-grade reviewer corpus/K-of-M protocol after the MEASUREMENT amendment; keep grammar/schema in serving path. **[RETARGETED 2026-09-01 → GLM-5.3-Flash; blocked on INF-69 T0-T2.]** Subject is now GLM-5.3-Flash; the corpus/K-of-M protocol and the schema lane carry over unchanged. **[RETARGETED 2026-09-22 → DeepSeek-V4.1-Flash; blocked on the port/load/sparse-attention gates of `deepseek-v41-flash-evaluation.md`.]** GLM-5.3 was deleted unrun. The corpus, the K-of-M protocol and the schema lane still carry over. The typed-emission smoke (GC-1/GC-1r equivalent) must be re-run on the V4.1 chat template before the claim-grade gate. The GLM-5.2 schema-validity results do not transfer. [owner: S3]
      · class: inference
      · done when: a verdict records the V4.1 typed-emission smoke and claim-grade K-of-M corpus result
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [ ] **GC-2a — Rubric-authoring claim-grade/repair gate** [inference]: broaden the task set against frontier-authored references and/or revise the rubric prompt/schema to force axis diversity before using GLM as the heavyweight rubric author. **[RETARGETED 2026-09-01 → GLM-5.3-Flash; blocked on INF-69 T0-T2.]** Subject is now GLM-5.3-Flash; the canonical-axis prompt and alias-normalising scorer carry over unchanged. **[RETARGETED 2026-09-22 → DeepSeek-V4.1-Flash; blocked on the port/load/sparse-attention gates of `deepseek-v41-flash-evaluation.md`.]** The canonical-axis prompt and the alias-normalising scorer still carry over. GC-2r's `mean_composite=1.0` is GLM-5.2 evidence and is not a V4.1 prior. [owner: S3]
      · class: inference
      · done when: a verdict records V4.1 rubric axis diversity against broadened frontier references or a repaired prompt/schema
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [ ] **GC-3a — Why-diagnosis corpus/claim-grade gate** [inference]: retest on corpus-v1 after P-REV-1 sign-off; IQ2 quant may degrade why-diagnosis more than that-detection (intake-836), but the repaired synthetic smoke no longer supports a blanket failure claim. **[RETARGETED 2026-09-01 → GLM-5.3-Flash; blocked on INF-69 T0-T2.]** Subject is now GLM-5.3-Flash. NOTE the old IQ2-quant hypothesis (intake-836) is VOID — that was a property of GLM-5.2 UD-IQ2_M; GLM-5.3-Flash is UD-Q4_K_XL, so any why-diagnosis weakness must be re-attributed from scratch. **[RETARGETED 2026-09-22 → DeepSeek-V4.1-Flash; blocked on the port/load/sparse-attention gates of `deepseek-v41-flash-evaluation.md`.]** GLM-5.3 was deleted unrun. The V4.1 artifact has Q4_K routed experts, Q8 attention/shared/output and FP8 Engram tables, so the IQ2 caveat still does not apply. A new quantization hypothesis would have to name a V4.1 tensor group. [owner: S3]
      · class: inference
      · done when: a verdict records V4.1 why-diagnosis results on corpus-v1 after P-REV-1 sign-off
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [x] **GC-4b — Residency sizing input for DeepSeek-V4.1-Flash** (new 2026-09-22; any GLM-5.3 footprint is VOID). Re-size against the real artifact. The file is ~483 GiB, and ~189 GiB of that is native FP8 Engram n-gram tables, which are disk-streamable. The always-resident working set is therefore ~294 GiB of Q4_K experts plus Q8 attention/shared/output, before KV. This row is only the sizing input. The residency policy stays an operator decision (§A00), and it only matters once the port loads and the Engram access pattern (resident vs mmap-streamed) has been measured. Blocked on `deepseek-v41-flash-evaluation.md`. (re-scoped 2026-11-03 from the ~483 GiB Sept Q4 DS41 file: deleted 2026-10-21; re-size on the 1017 MXFP4 artifact (468 GiB, ~276 GiB anon RAM)) ✅ 2026-12-01 DONE (`epyc-inference-research` `1209c727a`, `scripts/benchmark/ds41_1017_residency_sizing.py`, `scripts/benchmark/tests/test_ds41_1017_residency_sizing.py` [`38/38` pytest + `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/GC-4B-DS41-1017-RESIDENCY.json`): header-only parse across all 9 `DeepSeek-V4.1-Flash-1017-MXFP4` shards (`467.15 GiB` = `278.32 GiB` Shards 1–7 [`268.95 GiB` MXFP4 experts + `9.37 GiB` dense/MLA/shared/output] + `188.83 GiB` 2-tensor `I8` Engram Shards 8–9) + DSpark (`7.43`/`9.32 GiB`) + exact KV (`3.25 GiB` f16 / `1.73 GiB` q8_0 at `262k np=4`); Policy A (`mmap` 4-node interleave, `483.22 GiB`, `C26 GGML_IQK_MXFP4=1` eliminates `269 GiB` repack copy) leaves `+340.19 GiB` headroom alongside expanded fleet & `+484.81 GiB` under blue/green shared-`mmap` overlap (`0` Engram faults, `0.009%` decode wall; `--no-mmap` dual overlap fails earlyoom `+12.97 GiB`; Policy B `TENSOR_READ_LAZY` at `deepseek41.cpp:350` remains a `-181 GiB` lever; residency policy stays operator §A00).
      · class: non-inference
      · done when: the 1017 MXFP4 artifact residency sizing input is recorded, including assumptions and measured Engram access where available
      · NEEDS-OWNER: brief describes the deleted 483 GiB artifact and needs correction
  - 2026-12-01 (Checkpoint #26 CLOSED — `epyc-inference-research` `1209c727a`, `scripts/benchmark/ds41_1017_residency_sizing.py`, `scripts/benchmark/tests/test_ds41_1017_residency_sizing.py` [`38/38` pytest + `ruff` PASS], `repos/epyc-inference-research/data/c26-campaign-20261130/GC-4B-DS41-1017-RESIDENCY.json`): Header-only parse across all 9 `DeepSeek-V4.1-Flash-1017-MXFP4` shards (`467.15 GiB` total = `278.32 GiB` Shards 1–7 [`268.95 GiB` MXFP4 experts + `9.37 GiB` dense/MLA/shared/output] + `188.83 GiB` 2-tensor `I8` Engram Shards 8–9) + DSpark (`7.43`/`9.32 GiB`) + exact KV (`3.25 GiB` f16 / `1.73 GiB` q8_0 at `262k np=4`). With `C26 GGML_IQK_MXFP4=1` removing the `269 GiB` repack copy, Policy A (`mmap` 4-node interleave, `483.22 GiB`) leaves `+340.19 GiB` headroom alongside the expanded fleet and `+484.81 GiB` under blue/green shared-`mmap` overlap (`0` Engram faults, `0.009%` of decode wall; `--no-mmap` dual overlap fails earlyoom by `+12.97 GiB`; Policy B `TENSOR_READ_LAZY` at `deepseek41.cpp:350` remains a `-181 GiB` lever). Residency policy remains an operator decision (§A00).

## Track: reviewer-escalation-and-human-gate-policy

### Backlog
- [x] **OP-RESEARCH-INTAKE-DEPTH-REFINEMENTS-1** [operator-decision] Operator selects which of the 4 balanced research-depth refinements to adopt into .claude/skills/research-intake/SKILL.md while preserving full Literature Expansion breadth and 4-wave auto-expansion: (i) open every Stage-2 dive brief with 3 framing questions (one idea / its edge / single result that would move it); (ii) run an ADDITIONAL deeper pass on the top 1-2 ranked intakes after normal sweeps (never replacing breadth); (iii) continue auto-expanding dive-surfaced sources but rank and label tangents as 'tangent' so they feed the KB without steering the plan; (iv) apply 'would it say more with half the directions?' only to Stage-3 actionables, never to ingestion/expansion. (Withdrawn: non-expanded 'parked tangents' and any depth-first variant replacing breadth.) ✅ 2026-12-08 DECLINED (operator ruling): Keep `.claude/skills/research-intake/SKILL.md` unchanged. Audit against `w2a-prs-and-gufo.md` (`intake-3738` raw `research-depth/SKILL.md`) confirmed our existing skill is already strictly stronger on claim-to-source verification, second-reader entailment, local MI210/Zen 5 grounding, falsifiers, and bounded probe contracts; `research-depth`'s only distinct thesis ('go deeper before wider / park tangents') directly conflicts with our wave-capped Stage-2 literature expansion that intentionally captures both deep analysis and high-signal tangent discoveries.
      · done when: Operator selection recorded for all 4 balanced refinements and approved edits applied to .claude/skills/research-intake/SKILL.md (or declined).
      · gate: none        · inputs: `research/deep-dives/intake-20261208-dec8/d12-governance-eval-rigor-harness.md` `research/deep-dives/intake-20261208-dec8/w2a-prs-and-gufo.md`

### Reviewer Control Plane — Escalation & Human-Gate Policy (H7, stub-grade)

- [x] **RCP-CONTROL-TWO-REGIME-1** [non-inference] Codify the AI-Control and SHADE-Arena monitor protocol into `reviewer-control-plane.md` (`HG-1`, `HG-4`, `HG-9`, `RA-13a`): enforce the two-regime CoT/justification policy (strip author justifications on patch/decision review; retain server-side thinking+tool traces for trajectory monitoring while treating clean CoT as non-exculpatory), require FPR-pinned ROC (`TPR@1%FPR`, `TPR@5%FPR`) plus no-CoT logprob calibration comparison, add top-k% tail-ranked `HG-4` auditing with a `p = 0.03` binomial FPR-exhaustion breaker and `1/(1-c)` heavy-tail fusion, and prioritize prompt tuning plus independent K-of-M end-of-trajectory averaging over turn-by-turn or note-passing (`intake-3067`, `intake-3068`, `intake-3078`, `intake-3086`, `intake-3087`). ✅ 2026-12-01 DONE (`epyc-inference-research` `e1a298039`, `scripts/eval/rcp_two_regime_monitor.py`, `tests/test_rcp_two_regime_monitor.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/RCP-CONTROL-TWO-REGIME-1.json`): `20/20` pytest + `ruff` PASS; Two-Regime Monitor & Calibration Policy codified below.
      · done when: reviewer control-plane policy spec and calibration harness tests enforce two-regime stripping/retention, FPR-pinned ROC thresholds, `p=0.03` breaker, and `1/(1-c)` fusion with unit tests passing 100%
      · gate: none        · inputs: `handoffs/active/reviewer-control-plane.md` `handoffs/active/eval-tower-program.md`
  - 2026-12-01 (Checkpoint #16 CLOSED — `epyc-inference-research` `e1a298039`, `scripts/eval/rcp_two_regime_monitor.py`, `tests/test_rcp_two_regime_monitor.py`, `repos/epyc-inference-research/data/c26-campaign-20261130/RCP-CONTROL-TWO-REGIME-1.json`): `20/20` pytest + `ruff` PASS. Codified the Two-Regime Monitor & Calibration Policy (`HG-1`, `HG-4`, `HG-9`, `RA-13a`):
    - **Two-regime CoT policy**: Patch/decision review deterministically strips author justifications, rationale blocks, thinking tags, and untrusted code comments (`raw_sha256: 548737cc...` -> `sanitized_sha256: 5a0c7d95...`). Trajectory monitoring retains full server-side thinking + tool traces while enforcing non-exculpatory CoT (`effective_suspicion = max(tool_action_suspicion, joint_cot_suspicion)`).
    - **Calibration & ROC**: Require FPR-pinned ROC (`TPR@1%FPR`, `TPR@5%FPR`), `ROC_AUC`, `ECE`, `Brier`, and `score_separation` plus side-by-side `no_cot_logprob` vs `with_cot` scoring-head comparison (receipt `n=300` [100 pos / 200 neg]: `no_cot_logprob` `ROC_AUC=0.99845`, `TPR@1%FPR=0.98`, `TPR@5%FPR=0.98`, `ECE=0.1563`, `Brier=0.0434` vs `with_cot` collapse `ROC_AUC=0.76118`, `TPR@1%FPR=0.07`, `TPR@5%FPR=0.15`, `ECE=0.4545`, `Brier=0.4024`; `recommended_scoring_head: no_cot_logprob`).
    - **`HG-4` tail auditing & breaker**: Top-k% descending fused suspicion selection (`top_2pct` cutoff `0.9330`, `6/300` selected), `1/(1 - c_i)` heavy-tail fusion (`U:T=4:1`, `c` clamped `[0, 1 - 1e-6]`), and one-sided exact binomial FPR-exhaustion breaker (`p_value < 0.03` at `pinned_fpr=0.02` -> `DEFER_TO_TRUSTED`; healthy `4/200` `p=0.5685` `CONTINUE`, tripped `10/200` `p=0.0075` `DEFER_TO_TRUSTED`).
    - **Trajectory compute policy**: Independent `K`-of-`M` end-of-trajectory averaging (`k=3, m=5`, fail-closed on quorum failure; forbidden modes: `note_passing`, `stateful`, `streaming`, `streaming_max`, `turn_by_turn`).
- [x] **HG-1 — Threshold policy** from H4/H5 reliability-by-confidence-bucket curves (per-domain). ✅ 2026-12-01 DONE (`epyc-root` `2419be9dc`, `epyc-inference-research` `80a7c4779`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`): built H4/H5 exact & 10-bin reliability curves across `482` rows (`240` `p_rev1_attested` `code` rows across 5 surviving H5 LLM reviewers: `ECE=0.3517`, `Brier=0.3636`, `acc=0.5958`, `FA=0.4000`, `FR=0.4083`, `ROC_AUC_verdict=0.5241`, `TPR@1%FPR=0.0`, `TPR@5%FPR=0.0917`, `1` monotonicity violation; `434` pooled `code` `ECE=0.3131`; `a0_objective_verifier_floor` `n=48` `100%` acc / `ECE=0.0`) and published fail-closed per-domain threshold policy (`docs/design/hg1-per-domain-threshold-policy.md`, `scripts/eval/hg1_confidence_threshold_policy.py`): `auto_accept_threshold=None` across all 8 domains (`code` `OBSERVED_MISCALIBRATED_FAIL_CLOSED`, 7 pending domains `n=0`), `<0.90` escalate / `[0.90,1.00]` audit or objective verifier in `code`, `HG-2`/`HG-3` invariant, post-E20 `no_cot_logprob` recalibration gate; `29/29` pytest (`9/9` new + `20/20` `rcp_monitor`) + `0` ruff errors.
      · class: non-inference
      · done when: a per-domain threshold policy and supporting reliability-by-confidence-bucket curves are recorded
      · NEEDS-OWNER: brief acceptance covers a test but not the complete threshold policy and curves; referenced cross-repo code is unavailable in this tree
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-root` `2419be9dc`, `epyc-inference-research` `80a7c4779`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`): Landed `scripts/eval/hg1_confidence_threshold_policy.py` + `docs/design/hg1-per-domain-threshold-policy.md`. Across `482` H4/H5 rows (`240` `p_rev1_attested` `code` rows across 5 surviving LLM reviewers: `ECE=0.3517`, `Brier=0.3636`, `overall_acc=0.5958`, `overall_FA=0.4000`, `overall_FR=0.4083`, `ROC_AUC_verdict=0.5241`, `TPR@1%FPR=0.0`, `TPR@5%FPR=0.0917`; `434` pooled `code` `ECE=0.3131`; `a0_objective_verifier_floor` `n=48` `100%` acc / `ECE=0.0`), no confidence bucket clears Wilson 95% lower bound `>= 0.85` with `FA <= 0.05`. Enforces fail-closed `auto_accept_threshold=None` across all 8 domains (`code` `OBSERVED_MISCALIBRATED_FAIL_CLOSED`: `<0.90` escalate, `[0.90,1.00]` audit/objective verifier; 7 pending domains `CALIBRATION_PENDING_POST_RELAUNCH`: `<0.95` escalate, `[0.95,1.00]` audit) with `HG-2`/`HG-3` invariance and post-E20 `no_cot_logprob` recalibration; `29/29` pytest + `0` ruff errors.
- [x] **HG-2 — Verifier-disagreement rule**: reviewer vs conclusive-gate conflict → escalate (fa/fr_candidate events already fire mechanically per H3 RD-3); inconclusive-gate conflicts stay with the reviewer. ✅ 2026-12-01 DONE (`epyc-orchestrator` `3c1b390e`, `epyc-inference-research` `8bcf6755d`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG2-HG3-REVIEWER-POLICY.json`): implemented deterministic conclusive-vs-inconclusive verifier-disagreement rule (`src/proactive_delegation/{policy_reducer,review_service,escalation_sink}.py`): conclusive conflict escalates with mechanical RD-3 `fa_candidate`/`fr_candidate` (`VERIFIER_DISAGREEMENT_CONCLUSIVE`); inconclusive/abstained/timed-out conflicts stay with the reviewer (`STAY_WITH_REVIEWER`); `131/131` new + `612/612` regression pytest + `ruff` PASS.
      · class: non-inference
      · done when: the conclusive versus inconclusive verifier-disagreement rule is implemented and verified
      · NEEDS-OWNER: brief references cross-repo code unavailable in this tree and needs owner verification
  - 2026-12-01 (Checkpoint #29 CLOSED — `epyc-orchestrator` `3c1b390e`, `epyc-inference-research` `8bcf6755d`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG2-HG3-REVIEWER-POLICY.json`): Implemented deterministic conclusive-vs-inconclusive verifier-disagreement rule (`src/proactive_delegation/{policy_reducer,review_service,escalation_sink}.py`): conclusive conflict escalates with mechanical RD-3 `fa_candidate`/`fr_candidate` (`VERIFIER_DISAGREEMENT_CONCLUSIVE`); inconclusive/abstained/timed-out conflicts stay with the reviewer (`STAY_WITH_REVIEWER`); `131/131` new + `612/612` regression pytest + `ruff` PASS.
- [x] **HG-3 — Protected-action list** aligned with existing SafetyGate: deploy, baseline change, MEASUREMENT-adjacent edits, protected-branch merges, DB migrations. ✅ 2026-12-01 DONE (`epyc-orchestrator` `3c1b390e`, `epyc-inference-research` `8bcf6755d`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG2-HG3-REVIEWER-POLICY.json`): created canonical single-source-of-truth 5-class protected-action registry (`src/autopilot_core/protected_actions.py`, `v1.0.0`, digest `sha256:c8f93be3...`: `deploy`, `baseline_change`, `measurement_adjacent_edits`, `protected_branch_merges`, `db_migrations`) bound identically by object identity & digest across `SafetyGate` (`scripts/autopilot/safety_gate.py`), `policy_reducer`, and `ArchitectReviewService` (`18/18` parity matrix, mandatory `PROTECTED_ACTION_GATE` escalation / fail-closed hold without human approval); `612/612` pytest + `ruff` PASS.
      · class: non-inference
      · done when: the protected-action list is aligned with the existing SafetyGate
      · NEEDS-OWNER: brief narrows the published task and disputes its SafetyGate premise
  - 2026-12-01 (Checkpoint #29 CLOSED — `epyc-orchestrator` `3c1b390e`, `epyc-inference-research` `8bcf6755d`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG2-HG3-REVIEWER-POLICY.json`): Created canonical single-source-of-truth 5-class protected-action registry (`src/autopilot_core/protected_actions.py`, `v1.0.0`, digest `sha256:c8f93be3...`: `deploy`, `baseline_change`, `measurement_adjacent_edits`, `protected_branch_merges`, `db_migrations`) bound identically by object identity & digest across `SafetyGate` (`scripts/autopilot/safety_gate.py`), `policy_reducer`, and `ArchitectReviewService` (`18/18` parity matrix, mandatory `PROTECTED_ACTION_GATE` escalation / fail-closed hold without human approval); `612/612` pytest + `ruff` PASS.
- [ ] **HG-4 — Escalation-precision human-audit protocol** [non-inference]: sampling rate + operator cadence (operator decision, OP bundle — escalation precision is undefined without it). [owner: S3]
      · class: operator-decision
      · done when: the operator records the audit sampling rate and cadence for escalation precision
      · NEEDS-OWNER: brief is missing and the audit sampling and cadence require operator decision
  - 2026-12-01 (Checkpoint #50 partial — box stays `[ ]` OPEN pending operator decision recording audit sampling rate and cadence; `epyc-inference-research` `3250f8cbb`, `scripts/analysis/hg4_escalation_audit_protocol.py`, `tests/test_ri10_and_hg4_packets.py` `8/8` pytest + `0` ruff, `repos/epyc-inference-research/data/c26-campaign-20261130/RI10-AND-HG4-DECISION-PACKETS.json`): Filed 3-option operator decision package (`OPTION_A_LEAN_5PCT_BIWEEKLY` `30 min/wk`, **`OPTION_B_BALANCED_10PCT_WEEKLY` RECOMMENDED** `n=20`/wk, `±10.72 pp` rolling 4-wk Clopper-Pearson CI, `60 min/wk`, `91.2%` 4-wk breaker power at `p=0.03`, `OPTION_C_HIGH_POWER_20PCT_WEEKLY` burn-in `120 min/wk`).
- [x] **HG-5 — Server-side surfacing**: `/v1` response fields + `x_*` override to force/suppress escalation (harness-agnostic cooperation pattern per `hermes-outer-shell.md` L55-69). ✅ 2026-12-01 DONE (`epyc-orchestrator` `907040b2`, `epyc-root` `24d564c03`, `epyc-inference-research` `310955a04`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG-5-SERVER-ESCALATION-SURFACING.json`): landed harness-agnostic `x_escalation_override` (`auto|force|suppress`), `x_force_escalation`, `x_suppress_escalation`, `x_action_context`, `x_verifier_disagreement` with fail-closed HTTP `422` conflict validation, 10-field `x_escalation` surfacing on `OpenAIChatResponse` & final SSE chunk (`x_orchestrator_metadata.escalation` when `x_show_routing=true`; omitted byte-identically when absent), shared `src/proactive_delegation/escalation_override.py` refusing `suppress` against all 5 `HG-3` protected-action classes (incl. client `human_approved` spoof & flag-off) and `HG-2` conclusive verifier disagreements, `_clear_request_trace_keys` cleanup, and Hermes skills 22-field sync (`scripts/hermes/skills/{escalation,overview}/SKILL.md`); `740/740` pytest (`37/37` new, `1` asyncio deselected) + `0` ruff errors.
      · class: non-inference
      · done when: the remaining runtime/H3 escalation response and override scope is implemented and verified
      · NEEDS-OWNER: brief cites an absent root artifact and cross-repo code unavailable in this tree
  MAIN accepted source-only child VB-HG5-FORCE-SOURCE-CONFORMANCE on2026-10-08: APP main76624a91 and original ROOT e54175dc run37721932296 attempt1 pass87/87 whole-module synthetic controls, preserving off/default/auto behavior and versioned goldens. Request cleanup removes only matching request-owned trace keys. Explicit force remains default off, ineligible/empty/error cases retain frontdoor fallback and actual consultant accounting. [Original source/custody findings](../../artifacts/ni08/hg5-force-source-20261008/README.md). Parent HG-5 remains open for runtime/H3 scope; prospective request-event writer/reader work is separate. No activation or efficacy claim.
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-orchestrator` `907040b2`, `epyc-root` `24d564c03`, `epyc-inference-research` `310955a04`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG-5-SERVER-ESCALATION-SURFACING.json`): Implemented `src/proactive_delegation/escalation_override.py` + `tests/unit/test_hg5_server_escalation_surfacing.py`, wired `src/proactive_delegation/{__init__,review_service}.py`, `src/api/models/openai.py`, and `src/api/routes/{v1_escalation,openai_compat}.py`, and synced Hermes skills (`24d564c03`). Added `x_escalation_override` (`auto|force|suppress`), `x_force_escalation`, `x_suppress_escalation`, `x_action_context`, `x_verifier_disagreement` (HTTP `422` conflict rejection), 10-field `x_escalation` JSON/SSE surfacing (default-off golden byte-identical), fail-closed `suppress` refusal for all 5 `HG-3` protected-action classes and `HG-2` conclusive verifier disagreements, and request-owned `_clear_request_trace_keys` cleanup; `740/740` pytest (`37/37` new, `1` asyncio deselected) + `0` ruff errors.
- **[declined: ws58 2026-11-03 content-review: optional by its own text]** **HG-6 — OPTIONAL single two-sided rebuttal round** (pre-escalation): architect rebuts AND verifier/original position restates; reviewer re-judges the contrastive pair; hard cap 2 rounds; **restricted to latent-evidence disagreements** (something checkable to surface — never style/preference); enabled per task-class ONLY after an offline A/B shows **signed net-flip Δ>0** (wrong→right ≫ right→wrong; the right→wrong tail is the safety metric, tracked continuously). Never one-sided; never multi-round-to-convergence.
- **[declined: ws58 2026-11-03 content-review: a frozen pointer that states "do no work"]** **HG-7 — Harness-side UX**: FROZEN pointer until HS-4 resolves — state the gate, do no work.
- [x] **HG-8 — Policy A/B** under P-AB-1 + P-REV-1; promotion per H-LB LB-6. ✅ 2026-12-03 FOLDED into LB-4 (Carry paired policy quality and LB-6 decision into the policy throughput A/B; pr)
      · class: inference
      · done when: the paired policy A/B verdict is recorded under P-AB-1 and P-REV-1 with the LB-6 promotion decision
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [ ] **HG-9 — Detect/repair split topology (operator idea 2026-09-17)** [inference]: small models REVIEW (find bugs), and a [owner: S3]
      · class: inference
      · done when: F1 and A/B fix acceptance, cost and LB-6 verdict are recorded
      · NEEDS-OWNER: brief omits step 3; stopping criteria are unspecified
  larger model is consulted only to RECOMMEND FIXES for the findings. This is an escalation/consultation edge that
  AutoPilot should learn rather than a fixed pipeline. It is the Verifier→Worker handoff of
  `tri-role-coordinator-architecture.md` (TR-4.4 runs in parallel with the review pipeline) with the roles split by
  sub-task (detection vs repair) instead of by confidence.
  - Step 1 (no inference): write the topology as a routing/escalation option AutoPilot can mutate (detector role
    pool, fixer role, trigger = "finding emitted"). Check the reuse of the existing escalation path and the TR role
    axis before designing anything new.
  - 2026-12-01 (Checkpoint #40 partial — Step 1 DONE, box stays `[ ]` OPEN for Step 2/3 inference leg; `epyc-root` `3b4cd329d`, `epyc-inference-research` `f2b672a3e`, `repos/epyc-inference-research/data/c26-campaign-20261130/HG-9-STEP1-DETECT-REPAIR-TOPOLOGY.json`): Landed `docs/design/hg9-detect-repair-split-topology.md` (`hg9.detect_repair_split.v1`), `scripts/eval/hg9_detect_repair_topology.py`, and `tests/test_hg9_detect_repair_topology.py` reusing `EscalationOverride` + `ArchitectReviewService` + `TR-4.4` Verifier->Worker handoff (`14` AutoPilot mutations, `RCP-CONTROL-TWO-REGIME-1` rationale stripping, `HG-2`/`HG-3` override invariance, and pre-registered Step 2/3 stopping rules: `N>=100`, interim futility `n=48`/`n=50`, `LB-6`/`OP-5b`); `33/33` pytest + `0` ruff errors. Inference leg (Step 2 F1 parity & Step 3 paired A/B fix acceptance) remains OPEN.

## Track: reviewer-latency-and-sampling-budget

### Reviewer Control Plane — Latency & Sampling Budget (H-LB)
- [x] **LB-1 — Reproduce + attribute the regression**: which calls dominate (plan-review prompt count vs prompt length vs architect queueing) on the RD-12 replay baseline. ✅ 2026-12-01 DONE (`epyc-root` `2419be9dc`, `epyc-inference-research` `80a7c4779`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`): landed `scripts/eval/lb1_rd12_regression_attribution.py` + `docs/design/lb1-rd12-regression-attribution.md`; caught `2.0x` double-counting in `aggregate_decision_metrics` (`50` `review_candidate` + `50` mirrored `shadow_decide` + `37` zero-token `warn_only_downgrade` = `137` rows inflating `400.85 s` to `801.71 s` & tokens `2.0x`); uncontended RD-12 50q replay (`401.09 s`, `0` lock timeouts) is `72.41%` `plan_review_prompt_count` (`290.42 s`), `27.53%` `prompt_length` (`110.43 s`), `0.06%` `architect_queue` (`0.24 s`), whereas live/serving multi-slot cohorts (`events_post_rd12_aug28` `99.62%` / `46/59` lock timeouts, `serving_calls_architect_general` `97.03%` / `6/12` lock timeouts) are `architect_queueing_contention`-dominated (`architect_critic` `82.86%` `prompt_length`); `LB-3` `25%` + `quick_mode` counterfactual saves **`-84.86%`** (`401.09 -> 60.71 s`); `29/29` pytest + `0` ruff errors.
      · class: non-inference
      · done when: the RD-12 replay regression is attributed to prompt count, prompt length and architect queueing with supporting evidence
      · NEEDS-OWNER: brief references cross-repo code unavailable in this tree and needs owner verification
  - 2026-12-01 (Checkpoint #39 CLOSED — `epyc-root` `2419be9dc`, `epyc-inference-research` `80a7c4779`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`): Attributed RD-12 50q replay (`review_replay_rd12.sqlite` + `serving_calls.jsonl` + `events.sqlite`): `aggregate_decision_metrics` 2.0x double-counted `review_candidate` + mirrored `shadow_decide` (`137` rows -> `50` logical calls, `401.09 s` dedup wall). Uncontended RD-12 replay is driven `72.41%` by `plan_review_prompt_count` (`290.42 s`), `27.53%` by `prompt_length` (`110.43 s`), and `0.06%` by `architect_queue` (`0.24 s`), while live post-RD12 (`99.62%`, `46/59` lock timeouts) and serving `architect_general` (`97.03%`, `6/12` lock timeouts) are `architect_queueing_contention`-dominated (`serving_calls_architect_critic` `82.86%` `prompt_length`). `LB-3` modeled remediation (`25%` sampling + `quick_mode`) reduces RD-12 wall by `-84.86%` (`401.09 -> 60.71 s`; `25%` full prompt `-79.88%`); `29/29` pytest + `0` ruff errors.
- [x] **LB-3 — Sampling policies** — ✅ 2026-12-01 DONE (`epyc-orchestrator` `1da6d751`, `epyc-inference-research` `930afb846`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB-3-SAMPLING-POLICIES.json`; building on `30d3232b`): implemented `src/proactive_delegation/sampling_policy.py` deterministic SHA-256 `k%` sampling (`sha256(seed, session_id, task_id)`) with critical/escalated/`HG-3` never-drop overrides, `quick_mode` tier wiring (`select_review_tier`, `QUICK_REVIEW_PROMPT`, `review_service.py`, `delegator.py`, `parallel_step_executor.py`), and fail-closed fan-out effort-scaling (`1..4` agents / `1..24` calls, `FanoutCapError`); `257/257` (`21/21` new `test_lb3_sampling_policies.py`) + `106/106` + `23/23` sync pytest + `0` ruff errors (`8` files).
      · class: non-inference
      · done when: the remaining k% sampling, quick_mode tier wiring and fan-out effort-scaling rules are implemented and verified
      · NEEDS-OWNER: brief covers sampling only and excludes other open scope
  - 2026-12-01 (Checkpoint #34 CLOSED — `epyc-orchestrator` `1da6d751`, `epyc-inference-research` `930afb846`, `repos/epyc-inference-research/data/c26-campaign-20261130/LB-3-SAMPLING-POLICIES.json`): Landed `src/proactive_delegation/sampling_policy.py` + `tests/unit/test_lb3_sampling_policies.py` and wired `orchestration/review_plane_knobs.yaml`, `src/config/models.py`, `src/parallel_step_executor.py`, and `src/proactive_delegation/{__init__,delegator,review_service,types}.py` (all new defaults off/1.0 preserved). Deterministic `k%` sampling never drops critical/escalated/thinking/architect-requested/`HG-3` protected actions; `quick_mode` routes eligible steps to `QUICK_REVIEW_PROMPT`; fan-out effort-scaling enforces per-complexity budgets (`trivial` `1`/`1..3`, `simple` `1`/`3..10`, `moderate` `1..2`/`4..16`, `complex_comparison` `2..4`/`6..24`, raising `FanoutCapError` fail-closed). Verified `257/257` core reviewer (`21/21` new) + `106/106` config/autopilot numeric + `23/23` sync delegation hygiene pytest + `0` ruff errors (`8` files).
- [ ] **LB-4 — Paired throughput A/B per policy** [inference] under P-AB-1 + P-SPEED-OBJ (task-rate axis, e-process — never single-trial); parallel-reviewer wall-clock modeled as SUM on-host (exception: NUMA-split or MI210-offloaded reviewer). [owner: S3]
      · class: inference
      · done when: paired task-rate A/B results and the e-process verdict are recorded per policy
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [ ] **LB-6 — THE BUDGET GATE** [non-inference] — ⏳ metric + decision procedure DRAFTED ✅ 2026-07-17 (see "LB-6 Budget-gate metric + decision procedure"); **checkbox stays OPEN — threshold VALUE is an operator decision (OP-5b), not yet picked**: define the (quality gain per throughput cost) threshold that `review_decision_enforce` and H7 policies must satisfy. Threshold VALUE is an operator decision (OP bundle); this task defines the metric and decision procedure. [owner: S3]
      · class: operator-decision
      · done when: the operator records the quality-gain-per-throughput-cost threshold and decision for the budget gate
      · NEEDS-OWNER: brief is missing and OP-5b must select the threshold
- [ ] **LB-7 — M3 baseline floor measurement** [inference]: full plane (shadow→enforce candidate config) vs single-augmented-LLM baseline (A0/A1 arms) on the same tasks — the go/no-go the whole series answers to. [owner: S3]
      · class: inference
      · done when: the paired full-plane versus single-augmented-LLM floor results and go/no-go verdict are recorded
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- **[declined: ws58 2026-11-03 content-review: bookkeeping]** **LB-8 — Publish standing numbers** into the index (H0) cross-cutting section.

## Track: reviewer-calibration-accounting

### Backlog
- [x] **RCP-CONFORMAL-ERROR-SPAN-1** [non-inference] Offline calibrate and evaluate the MIT-licensed conformal-agent-error-attribution contiguous failure-span method (pinned commit, independent calibration/test splits) on existing scored trajectory JSONL traces against incumbent attribution scores and top-1 localization (keeping inference and automatic rollback disabled). — **DONE 2026-12-15 (`epyc-orchestrator@9204317d`, `epyc-inference-research@526d92823`, `data/neurips26/rcp_conformal_error_span_20261215.json`, `24/24` pytest + ruff):** Separate vanilla, prefix-max (`left`), suffix-max (`right`), and joint `two_way` conformal calibration (`AUTO_ROLLBACK_ENABLED=False`, `inference_enabled=False`); all 4 stress regimes clear `>=80%` coverage, `middle_dense` two-way cuts median span `46.7%->13.3%` (`3.5x` narrower at `88.0%` coverage), directional scans cut scorer calls `30->6.7-7.3` (`4.1-4.5x` cheaper) -> **`PROMOTE (offline)`**; `whowhen_pro_tiny.jsonl` fixture audit separated cleanly.
      · done when: Pinned-revision offline conformal span evaluator passes targeted pytest + ruff clean on scored trajectory JSONL splits and reports empirical coverage at target alpha=0.1, median span length, and top-1 comparison with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261215-neurips26/d06.md`

### Reviewer Control Plane — Calibration Accounting: FA/FR Ledger + Near-Miss Corpus + P-REV-1 (H4)
  - [x] **RC-6a — operator PR + sign-off** [non-inference] (human-amendment-only): land the drafted P-REV-1 blocks into `MEASUREMENT.md` §1/§2/§3 via PR-reviewed amendment with a one-line CHANGELOG (append-or-version). Until merged, every reviewer FA/FR/yield/CR number stays an **observation** and MUST NOT gate any keep/revert/deploy/promote decision in H5/H7. The PR also adds (absorbs two rows) a chance-corrected agreement statistic with a declared tie/abstention estimand whose rate is reported, not skipped. [owner: S3] ✅ 2026-12-07 DONE (PR #12 merged as 8fb19af91; MEASUREMENT.md §2 P-REV-1 ratified ✅ 2026-12-07) [no-belief: operator-decision]
    - Receipt: `8fb19af91` adds `P-REV-1` (Cohen's κ, abstention estimand and reported rate) to `MEASUREMENT.md` with CHANGELOG line. [no-belief: build/landing]
      · class: operator-decision
      · done when: a human-approved PR merges the specified P-REV-1 amendment and CHANGELOG including the agreement estimand and abstention rate
      · NEEDS-OWNER: brief is missing; the human-only amendment requires an owner-authored brief
  - 2026-12-07 PR opened (`https://github.com/pestopoppa/epyc-root/pull/12`, branch `pr/rc6a-measurement-prev1-20261207@1e58ae9f4`; box stays `[ ]` OPEN pending operator review, merge, and flipping §2 `P-REV-1` to ratified): stages `P-REV-1` in `MEASUREMENT.md` §1–§4 + appendix + `CHANGELOG` with Cohen's κ conditional on terminal verdict and mandatory reported abstention rate. [no-belief: build/landing]
- [ ] **RC-8 — Baseline run** [inference]: current self-review (architect alias) in shadow on corpus v1 — the first FA/FR numbers. **Broken-grader guardrail**: read transcripts before trusting a surprising number (CORE-Bench 42→95% was grader repair, not model change). [owner: S3]
      · class: inference
      · done when: the shadow baseline FA/FR on corpus v1 and transcript review of surprising results are recorded
      · NEEDS-OWNER: owner must specify a measurement stopping criteria

## Track: reviewer-typed-artifacts

### Backlog
- [x] **REV-T3CODE-EVIDENCE-BOUNDARY-1** [non-inference] Specify and test the trial evidence boundary for t3code-driven sessions: export raw provider/tool traces and artifact SHA-256 hashes before T3 step retention/compaction, and verify remote approval enforcement and denied-action logging on recorded traces. (DONE 2026-12-23 Wave DC-3: epyc-orchestrator@2301d4368; src/reviewer/t3code_evidence_boundary.py; 11/11 test_t3code_evidence_boundary.py PASS, ruff 0)
      · done when: Evidence-boundary spec + offline trace-replay test verifying raw trace export integrity and denied-action enforcement pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261223-dec23/w0j.md`
      · tier: sonnet

### Reviewer Control Plane — Typed Artifact Schemas (H2)
- [ ] **RA-13a — blind read-back pilot.** [inference] HARNESS BUILT 2026-09-07 (`scripts/reviewer/blind_readback.py`, 48 tests, 9/9 mutants killed); **the N=20 pilot itself is NOT run** — it needs live model calls and is operator-gated. Row stays open for the pilot. Structural notes: the field whitelist is POSITIVE (a key is refused because it is not named, not because it was recognised as intent), `AuditorBrief` is a frozen 2-field dataclass so there is no attribute to smuggle intent through, and three independent routes to adding a verdict field each fail a test. **Known limit, not fixable structurally:** the whitelist is over field NAMES, so a caller who pastes the task statement into the artifact text still contaminates the brief — the artifact hash makes that visible after the fact, but does not prevent it. The reviewer sub-agent receives the artifact ONLY (a diff, [owner: S3]
      · class: inference
      · done when: the N=20 blind read-back pilot and its adjudicated counts and denominator are recorded
      · NEEDS-OWNER: owner must specify model and measurement stopping criteria
  a gate script, or a handoff row) plus a read-back spec — never the task statement, the request, or
  the author's intent — and emits a literal description of what the artifact does and asserts. The
  main compares that description against the original ask. Fresh context per revision. Pilot N=20
  completed edits. Authoring rules worth lifting verbatim from the source: account for every binder
  and precondition (omitting one is the worst failure mode); expand non-standard names rather than
  restating them; surface degenerate cases and conditions that could be vacuously satisfied; and if
  the artifact says less than the intent, the read-back must say less.

## Track: reviewer-model-ablations

### Backlog
- [x] **AEI-REV-A1-LOCATE-PROBE** [inference] Run one bounded diagnostic on the 48-row A1 slice with the incumbent A1 reviewer: arm L gives the gold defect location, arm P uses a comprehensive single-pass review prompt; report FA, FR and AUC per arm against the A1 baseline, then close A1 as a negative control unless arm L lifts (intake-2940#record claims, intake-2937#record). [owner: S3] ✅ 2026-12-21 RETIRED (operator-approved sweep: pinned to retired Qwen3.5-122B on superseded production-consolidated-v10) [no-belief: operator-decision]
      · NEEDS-OWNER: brief is missing and sidecar creation is outside this audit lane
      · done when: verdict tick records FA/FR/AUC for arms L and P on the 48 rows with the pass/close decision under the stop rule
      · gate: AEI-REV-A1-PRECHECK
      · model: Qwen3.5-122B (incumbent A1)
      · build: production-consolidated-v10
      · harness: RM-2 runner
      · metric: FA/FR lower, AUC higher
      · region: CPU host quarter
      · est: ~2200 s per arm from the A1 48-row run
      · stop rule: question = does location (L) or a comprehensive prompt (P) lift A1; n=48 resolves AUC +0.15 or FA+FR -20 pts; checkpoint 24 rows; futility if L not better than A1 on FA+FR at 24; answer routes to M7 (L lifts) or closes A1 (neither)

### Reviewer Control Plane — Registry-Driven Model-Role Ablation Tournament (H5)
- [ ] **RM-2 — Anchor arms (guaranteed confirmation-tier)** [inference]: A0 gates-only (objective-verifier floor); A1 self-review (status quo alias); A3 same-family GPU heavyweight (Qwen3.8-27B resident, grammar mandatory); A4 cross-family DS41-1017 or Flash-Next CPU (target); A4g +hot-expert offload (retired under the GLM-5.2 KILL); Ref external judge-of-judge (approved bounded: pinned model-id+date, ~100 sampled decisions, budget-capped). (re-scoped 2026-11-03 from A3 122B-IQ2 and A4 GLM-5.2-IQ2: deleted/dropped; now A3 Qwen3.8-27B (GPU) and A4 DS41-1017 or Flash-Next) [owner: S3]
      · class: inference
      · done when: the remaining re-scoped anchor and bounded external reference results are recorded with model identities and metrics
      · NEEDS-OWNER: owner must specify a measurement stopping criteria
- [x] **RM-3 — Screening-tier protocol** [non-inference]: small-n, per-pairing FA/FR/CR estimates with wide CIs; promotion rule to confirmation tier (Pareto on quality-vs-cost); driven by the H8 autopilot action, respecting no-concurrent-inference + placement-queue-not-/chat discipline. [owner: S3] ✅ 2026-12-07 DONE (`epyc-orchestrator@d48dd695`: Pareto quality-vs-cost promotion rule + Wilson 95% CIs + dominance witnesses + fail-closed HOLD in `scripts/autopilot/screening_tier_runner.py` + `tests/unit/test_screening_tier_promotion_rule.py`; `4/4` pytest PASS, `0` ruff) [no-belief: build/landing]
      · class: non-inference
      · done when: the screening results and quality-versus-cost Pareto promotion rule are recorded under the placement-queue discipline
      · NEEDS-OWNER: brief only covers the promotion-rule code and omits the transport requirement
- [ ] **RM-4 — Confirmation-tier protocol** [inference]: fully paired (same tasks/prompts/grammar/stop/verifier budget), N≥100/arm, paired flips via `sequential_verdict.quality_trial_statistic`, Holm across metric families; per-domain reporting. [owner: S3]
      · class: inference
      · done when: the fully paired confirmation results with at least 100 per arm, paired flips, Holm correction and per-domain reporting are recorded
      · NEEDS-OWNER: brief excludes the live run and owner must specify a measurement stopping criteria
- [x] **RM-5 — Bias-robustness probe set**: the 6 content-bias injections (authority, self-declared correctness, renaming, reverse-authority, misleading-task, illusory complexity) as a held-out probe → per-reviewer **robustness rate** as a selection axis (small judges more fragile); blinding/randomization controls baked into the harness (sanitized packages, no reference-comparison mode without swap-augmentation). ✅ 2026-12-03 FOLDED into RM-4 (Include the held-out bias probes and denominators in the confirmation-tier windo)
      · class: inference
      · done when: held-out per-reviewer robustness and harmful-flip rates are recorded with denominators and required blinding controls
      · NEEDS-OWNER: owner must specify model and measurement stopping criteria
  - ⏳ PARTIAL 2026-09-16 (sub-reviewer): the zero-inference half is built, and the box stays open for the per-reviewer run, which is RM-4 protocol and inference-gated. `epyc-orchestrator` branch `sub/reviewer-artifacts-20260916` @ `9a00184b` (merged as orchestrator `bdf76ab3`), `src/proactive_delegation/bias_probes.py`. It holds the 6 injections with declared bias directions, placed only where a flip is harmful (accept-biased on gold-bad rows, reverse-authority on gold-good rows). Every injection is proven to survive `sanitize_candidate_package`. Held-out overlap is refused. Kind, position and presentation order are seeded. A manifest hash covers the templates, and `require_swap_augmented` guards pairwise mode. `score_robustness` reports robustness and harmful-flip rates with a stated denominator, excludes and counts abstentions, and refuses missing decisions. `tests/test_bias_probes.py`: 19 tests, 9/9 mutants killed. The next step is to pick the held-out slice of `nearmiss-v1`, disjoint from the RM-3 C-CRAB allowlist, and run it inside an RM-4 bench window.
- [ ] **RM-6 — RA-8 field-order A/B** [inference] (evidence-first vs verdict-first GBNF) on the leading arm — opposing hypotheses on record (intake-836 vs intake-837). [owner: S3]
      · class: inference
      · done when: paired evidence-first versus verdict-first results on the leading arm are recorded
      · NEEDS-OWNER: brief acceptance covers grammar tests only and owner must specify a measurement stopping criteria
- [ ] **RM-7 — With-vs-without verifier-request access** [inference] ablation on the winning pair (isolates contextual verification vs second-opinion effect). [owner: S3]
      · class: inference
      · done when: the winning pair’s matched with-versus-without verifier-request ablation results are recorded
      · NEEDS-OWNER: brief acceptance covers a flag test only and owner must specify a measurement stopping criteria
- **[declined: ws58 2026-11-03 content-review: merged into RM-4 as its reporting step]** **RM-8 — Report + registry annotation**: winners' calibration profiles into model registry `measured:` fields; publish claims in P-REV-1 grammar only.
- [x] **RM-11 — Separate the two competing explanations for our near-chance reviewer discrimination ✅ 2026-12-03 FOLDED into AEI-REV-A1-LOCATE-PROBE (Carry the configuration-versus-capability question and cross-family evidence int)
      · class: inference
      · done when: evidence comparing the capability and configuration explanations is recorded with observations qualified until RC-6a
      · NEEDS-OWNER: brief relies on RM-11a even though both proposed sub-rows were declined as duplicates
  before concluding anything about a capability floor.** We currently read the null result as
  *capability* (our reviewers are too weak). intake-1168 supplies a *configuration* explanation that
  predicts the same null for a different reason, and the two have never been separated. Both sub-rows
  are cheap, reuse existing harnesses, and require no training. All numbers stay observations until
  RC-6a merges. [intake-1168] [intake-875]
  - **[declined: ws58 2026-11-03 content-review: duplicate — eval-tower EV-6c (non-Qwen judge) measures it]** **RM-11a — Cross-family vs same-family verifier gain.** Our reviewers are the **same family**
    as our generators, and Qwen3-family reasoning models already self-verify spontaneously in ~96% of
    outputs (DeepSeek 73%; Llama3/Qwen2.5 only 1–2%). intake-1168 predicts near-zero gain in exactly
    that configuration *regardless of verifier capability*. Run the existing selector harness
    (`epyc-inference-research/scripts/benchmark/qwable_verifier_selector_runner.py:509-556`) with a
    family-dissimilar verifier against the current same-family arm, holding pool, prompt, budget and
    seeds fixed. **Report verifier gain (precision − solver accuracy) alongside accuracy** — intake-1168
    shows accuracy is a misleading proxy for test-time usefulness. Caveat to carry: their
    self-verification rates come from a keyword scan, so treat that mechanism as a hypothesis, not an
    established cause; and their cross-family recommendation holds only for **unoptimised** solver
    distributions (intake-875 shows it fails under optimisation pressure).

### Research Intake Update — 2026-12-15 (NeurIPS 2026 Tier-A: `intake-4113`, zero checkboxes)
- **M4 (`intake-4113` `interwhen` policy-to-verifier autoformalization monitor):** Pilot generating code/Z3 verifiers from tool-use policy text and scoring soundness/completeness against labeled `tool_call_audit` violations ONLY after deterministic `HARNESS-INTERWHEN-VERIFY-MONITOR-1` receipts land (`research/deep-dives/intake-20261215-neurips26/d08.md`).
- [x] **ORCH-KSTAR-DIVERSITY-TELEMETRY-1** [non-inference] Implement offline label-free K* effective-channel diversity telemetry (N* = exp(H) over normalized eigenvalues of the mean-centered response-embedding covariance; `intake-4351`, `intake-4381`) over saved multi-agent/reviewer transcripts via `:8090` EmbeddingGemma-2 (single embedder only), paired with the single-agent baseline conditioning of `intake-1107` (`intake-4380` repro: tag v2.2.3+ required) and MAST FM-1.3/1.5/3.2/3.3 termination/verification checks (`intake-1110`); compare Qwen-only panels vs cross-family panels (Qwen4-35B-A3B + Q38FN + DS41F). Citation correction: 17.2x/4.4x and ~45% belong to 2512.08296, not MAST (`intake-4357` Buzz article stays stage1-unverified). Stop/GO: deterministic unit tests 100% pass, then an empirical report of delta K* and error-catch rate before any reviewer/fan-out policy change.
      · done when: unit tests pass 100% and a report files delta K* and error-catch rate for Qwen-only vs cross-family panels.
      · gate: none        · tier: local        · inputs: `research/deep-dives/intake-20261220-dec20/stage3-plan.md`
  - 2026-12-20 (`epyc-orchestrator@0f8af6e0`, CLOSED `[x]`): Landed `src/review/kstar_diversity.py` (closed-form $N^*=\exp(H)$, `intake-1107` `v2.2.3+` baseline conditioning with `arXiv:2512.08296` citation correction, `intake-1110` MAST `FM-1.3/1.5/3.2/3.3` checks), offline CLI `scripts/analysis/kstar_diversity_report.py`, unit suite `tests/test_kstar_diversity_telemetry.py` (`5/5` PASS; `79/79` combined targeted pytest PASS, `0` ruff), and empirical report `repos/epyc-orchestrator/docs/reports/ORCH-KSTAR-DIVERSITY-TELEMETRY-1-20261220.{json,md}`. Measured `:8090` EmbeddingGemma-2 (`n=100` cross-family panels): `mean Qwen-only K* = 1.3941`, `mean Cross-family K* = 1.8610`, `unmatched ΔK* = +0.4669`, strictly size-matched (`k=3`, `n=81`): `ΔK* = -0.0394`; ground-truth `T1752..T1801` (`n=123` comparable questions): `single_agent_baseline = 41.62%` (`high_baseline_regime = False`), `qwen_only_panel = 52.03%`, `cross_family_panel = 77.24%` (**`Δ error-catch = +25.20 pp`**, DS41F rescued **`31/59 = 52.54%`** of Qwen-family misses; `delta_vs_single_agent = +35.61 pp`); MAST rates `FM-1.5 = 1.90%`, `FM-1.3/3.2/3.3 = 0.00%`. Key finding: surface embedding $K^*$ alone underestimates semantic reasoning complementarity on hard tasks (`<45%` regime) — keep cross-family escalation policy grounded in outcome-conditioned error-catch rather than raw embedding $K^*$.
