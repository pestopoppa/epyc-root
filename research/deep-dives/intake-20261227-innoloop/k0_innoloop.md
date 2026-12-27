# Stage-2 Deep Dive — k0_innoloop — intake-4886

**Source:** inline peer review of *Training Decision Models for InnoLoop* (v1.0, Dec 2026).
**Read:** FULL, 14939/14939 chars, sha256 `d400a966b9891b8e…`, receipt `receipts/k0_innoloop_reads.json` (one chunk, 0-14939, recorded against `text/intake-4886.txt`). The text is byte-identical to the manifest `inline_text`. An earlier scratch `.jsonl` receipt named `manifest.json` because that `--read-batch` argument pointed at the manifest; the authoritative receipt above re-reads the text path.
**Verification:** `stage1-unverified`, External Content Quarantine. All pilot numbers are author-reported on synthetic data; none were reproduced here.
**Verdict:** `adopt_patterns`, relevance high.
**Pinned SHAs:** orch `0d86f4409`, research `5326d03eb`, root `dceae0eca`.

The source is a peer review of a two-layer InnoLoop design: a deterministic policy engine owns revision matching, invoice-to-receipt checks, deposit math, mandatory sign-offs and forbidden state transitions, while a small decision model is limited to interpreting messy evidence such as client emails, discovery notes and screenshots. The pilot behind it is thin. A Qwen3-1.7B adapter with q/v-only LoRA at rank 8, decoded greedily, moved exact plans from 28/50 to 44/50 on synthetic software-routing cases, yet format validity slipped from 49/50 to 48/50 and 3 of 14 required escalations were still dropped. With fifty synthetic items and no intervals, that pilot falls well short of the stated readiness bar of at least 99% validity and zero missed gates, so every figure stays quarantined as author-reported and unreproduced.

Live consumer checks explain why Candidate #5 is already covered. In epyc-orchestrator@0d86f4409, reduce_decision applies terminal rules before any reviewer signal, HG-3 classifies protected actions deterministically, transition_gates score a closed A/B option set with state placed before the question, URE-1 refuses uncalibrated temperatures, and CP3 plus t3code keep approvals server-owned. epyc-inference-research@5326d03eb already trains an all-linear multitask adapter on cluster-disjoint splits and reports Wilson and Clopper-Pearson bounds for HG-4. The three gaps are real because the code shows them directly: _grounded_from_dict accepts any truthy evidence reference without resolving it, outcome_history keeps only a free-text note with no disagreement-cause enum, and td_order_audit tests only must-not-flip invariance. A search of the epyc-root@dceae0eca handoffs found no open box covering any of them.

Stage 3 should open evidence-ref resolution first, because a hallucinated reference can currently unlock a calibrated reviewer rejection, and the fix is cheap CPU and unit-test work that reuses existing completion-evidence and artifact-review patterns behind a default-off flag. The disagreement-cause enum comes second: it needs no migration and makes later HG-4 analysis more informative. The must-flip sensitivity probe goes last because it is a read-only shadow run whose result decides whether DPO or hard negatives are ever worth revisiting. Kappa, blind slices and the PII scan stay as monitor notes until their triggers fire.

## Source in one paragraph
A Qwen3-1.7B q/v-only LoRA (r=8, greedy) on synthetic routing improved exact plans from 28/50 to 44/50. Valid format slipped from 49/50 to 48/50, and 3/14 required escalations were still omitted. The reviewer's thesis:
- Put structured hard gates in a deterministic engine. The LLM emits evidence and signals that can never bypass those gates.
- Close the gap to the ≥99% validity / 0-missed gates with constrained decoding, evidence-first schema order, calibrated escalation thresholds, a runtime cited-ID verifier, and trusted/untrusted input separation.
- Add Wilson/CP intervals, a kappa gate on labels, a blind automation-bias slice, one adapter instead of nine, and a PII scan before any Colab export.

The only table is the Section 2 layer split. There are no figures.

## Consumer inspection receipts — already covered
| Mechanism | Receipt |
|---|---|
| Rules-first precedence | `policy_reducer.py:1556` `reduce_decision` (terminals, then reviewer only if calibrated, L1620-1648); `protected_actions.py:1-31,:612` HG-3 deterministic @0d86f4409 |
| Point-in-time immutability | `escalation_state.py:72-92` `IMMUTABLE_AUDIT_FIELDS`; `harness_schema.py:560+` trigger @0d86f4409 |
| Constrained output / evidence-first | `transition_gates.py:22-65,:187-262`: 1-token A/B logprob over a closed option set, with `state_json` before the question @0d86f4409 |
| Calibrated thresholds | `uncertainty_escalation.py:247,:289-348` (refuses T<1); `predispatch_classifier.py:833-840` v4 temperatures + `('enforce',0.80)` @0d86f4409 |
| Trusted vs untrusted | `review_service.py:129-136` CP3 quarantine; `t3code_evidence_boundary.py:81-122` approval taken only from `server_approval` @0d86f4409 |
| Pressure-to-skip suite | `test_hg5_server_escalation_surfacing.py:339,379,397,422` (suppress refused on all 5 HG-3 classes; spoof refused) @0d86f4409 |
| All-linear LoRA, multitask adapter | `colab_dm_transition_lora.py:30,:219` @5326d03eb |
| Group-aware splits | `extract_dm_counterfactual_v4.py:2-8` (cluster-disjoint); `colab_dm_counterfactual_v4_lora.py:106-111` @5326d03eb |
| Thinking-mode pin | `decision_backend_pin.py:466-472` `enable_thinking` metadata @0d86f4409 |
| Wilson/CP intervals | `hg4_escalation_audit_protocol.py:89,:106,:156` @5326d03eb; HG-4 Option B closed at `reviewer-control-plane.md:124` @dceae0eca |

## Gaps to adopt (none overlap an existing box in the 4 handoffs)
1. **RCP-EVIDENCE-REF-RESOLVE-1.** `policy_reducer.py:636-650` `_grounded_from_dict` treats any truthy `evidence_refs`/`evidence_ref` as grounded. That makes a hallucinated ref enough to unlock `CALIBRATED_REVIEWER_REJECTION` (L1647). The fix resolves refs against a server-owned manifest and reuses existing patterns: `edit_transaction.py:2782` `check_completion_evidence` and `artifact_review.py:320-343,:428`. Default off.
2. **URE-2-DISAGREEMENT-CAUSE-1.** `update_downstream_outcome` (`escalation_state.py:1168`) stores only a free-text `note` in `outcome_history` (L1236-1248). There is no 4-way cause enum in src/ or in the HG-4 protocol. The proposal adds an optional enum, which needs no migration because `outcome_history` is already mutable under the trigger, and reports per-cause counts in HG-4.
3. **TD-DM-SINGLE-FACT-SENSITIVITY-1.** `td_order_audit_20261215.py` only tests must-not-flip invariance on `:8198`. In DM-LoRA, "counterfactual" means per-role outcome labels, not input perturbation. The proposal adds a must-flip minimal-pair probe per edge with Wilson CIs and a control that perturbs an irrelevant field.

## Monitor
- **Cohen's kappa.** HG-4 is a single-rater audit, so kappa has nothing to compare against yet.
- **Blind 5-10% slice / exception-first UX.** Splitting a blind arm out of n=20/wk would widen the ±10.72 pp CI; revisit after 4+ weeks of HG-4 data.
- **Colab PII scan.** Current training inputs are benchmark and sidecar data. This triggers if live `approval_record` rows are ever exported.
- **DPO / hard negatives.** Revisit only if the sensitivity probe fails.

## Decline (technical grounds)
- **Standalone 1.7B q/v greedy router.** The 4B DM-LoRA v4 (r16, all-linear, calibrated) already outperforms it.
- **9 siloed adapters.** A single adapter already serves 5 edges.
- **`with_cot` free-form rationale.** The RCP-TWO-REGIME n=300 receipt shows ROC_AUC 0.761 vs 0.998 for `no_cot_logprob`.
- **Synthetic-only readiness metrics.** v4 labels come from measured sidecar outcomes.
- **LoRA replacing HG-3.** It would make a deterministic guarantee probabilistic. HG-9 stays open under S3.

## Stage-3 recommendation
Open the 3 ledger rows in this order: (1) evidence-ref resolution, which is the highest safety leverage and pure CPU/unit work; (2) disagreement-cause enum; (3) the sensitivity probe, which is a read-only shadow CPU run. Record the monitor rows as no-box notes.
