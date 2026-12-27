# Stage 3 Research-Intake Plan — 2026-12-27 InnoLoop Peer Review (`intake-20261227-innoloop`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Reviewing and approving this plan authorizes Stage 4 filing of **`intake-4886`** (`inline:innoloop-decision-model-review-2026-12-27`), its deep dive (`k0_innoloop.md`), and the **3** surgical, non-overlapping `[non-inference]` tasks (`P1`–`P3`) + `4` monitors (`M1`–`M4`) + `K1` + `D1`–`D2`.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Lane Head** | `intake-20261227-innoloop` / `epyc-root@dceae0eca` (`epyc-orchestrator@0d86f4409`, `epyc-inference-research@5326d03eb`) |
| **Source Ingested** | **`intake-4886`** (`inline:innoloop-decision-model-review-2026-12-27`, `14,939/14,939` chars read via receipt tool; peer-review artifact of colleague's *Training Decision Models for InnoLoop* v1.0, Dec 2026 — same peer T3 ecosystem as `intake-4499`; External Content Quarantine) |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — `0` unwaived findings, `0` capability drift, **`0` waivers**. `report_sha256`: `70153a1c358c9a399ce684d18d751eb5622ae75f9d9a23751a352d3674257b6d` · file SHA-256: `bf9260cfc3072b9086f0ac3112c3558b7354ebfeb7186cb09043eee24d28e922` |
| **Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol --effort medium`)** — **`12 / 12` claims**: `12` entailed, `0` partial_ok, **`0` not_entailed**. `sc76_audit_sha256`: `dcb16970128ce60f41c9e5f8803e399a8e346c1d464c80e5482c1565360bf5bf` |
| **Subagent Dispatch Count by Model** | **Stage-2 deep dive & grounded live-code audit:** `claude opus` (`high`, `--max-turns 70`, 1 initial + 1 schema-structuring polish). **Second-reader literal-entailment audit:** Codex `gpt-6.2-sol` (`medium`). **Main thread (`Gemini`):** scoping, Stage-3 synthesis, validation. |
| **Colab / GPU Spend** | **`0.00 CU` Colab · `0` local GPU writes** — all 3 tasks (`P1`–`P3`) are pure `S3` `[non-inference]` CPU/unit work (`P3` includes an optional read-only shadow `:8198` CPU probe). |
| **Live-Code Deduplication Outcome** | Of the 5 candidate transfer ideas, **3** surfaced verified live gaps on `origin/main` (`P1`–`P3`), **1** (`#5` API-level HG-3/HG-2 suppression & CP3/server-approval trust boundaries) is ALREADY covered by live code/tests (`test_hg5_server_escalation_surfacing.py`, `review_service.py:129-136`, `t3code_evidence_boundary.py:81-122`; residual prompt-pressure hallucinated-ref boundary folded into `P1`), and **1** (`#4` small LoRA vs `HG-3`/`HG-9`) is dominated by `:8198` DM-LoRA v4 + deterministic `HG-3` + already-open `HG-9` (`K1`/`D1`). |

### Top Grounded Findings from Live `origin/main` Code Inspection
1. **Real grounding bug caught in `policy_reducer.py:636-650` (`P1` — highest safety leverage):** `_grounded_from_dict()` returns `True` whenever `blocking_findings[].evidence_refs` or `blocking_issues[].evidence_ref` is merely truthy, WITHOUT verifying the ID exists in any server-owned manifest — letting a hallucinated citation unlock `CALIBRATED_REVIEWER_REJECTION` (`L1647`). Reusing `edit_transaction.check_completion_evidence` (`L2782-2803`) + `artifact_review._cited_evidence_ids` (`L320-343`) closes this cleanly with zero `with_cot` calibration penalty.
2. **Zero-migration 4-way `disagreement_cause` gap verified in `URE-2` & `HG-4` (`P2`):** `escalation_state.py:1168-1180,:1236-1248` (`update_downstream_outcome`) stores only free-text `note` in `outcome_history` — which is ALREADY mutable under `approval_record_immutable_audit` (`harness_schema.py:560+`), so adding a validated 4-way enum + fail-closed `model_error`-only ingestion filter + `HG-4` per-cause breakdown needs zero DB migration.
3. **Must-flip sensitivity blind spot verified on `:8198` (`P3`):** `td_order_audit_20261215.py` tests ONLY must-not-flip invariance (AA/AB-BA/K-cyclic/IIA), and `extract_dm_counterfactual_v4.py` uses "counterfactual" for per-role outcome labels, not single-fact input perturbation. Adding `n >= 100`/edge minimal pairs + irrelevant-field controls + Wilson 95% CIs directly closes that gap.
4. **Zero duplicate boxes on already-landed Candidate #5 & Candidate #4 (`K1`/`D1`):** Live inspection confirmed `test_hg5_server_escalation_surfacing.py:339,:379,:422` already enforces fail-closed refusal on all 5 `HG-3` classes + `human_approved` spoof + `HG-2` conclusive verdicts, `review_service.py:129-136` enforces CP3 `CANDIDATE_DATA` quarantine, `t3code_evidence_boundary.py:81-122` enforces server-only approval, and `HG-9` is already open (`reviewer-control-plane.md:141`).

## Work Packets (`P1`–`P3` Immediate · `M1`–`M4` Monitors · `K1` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S3 | `primitive-now` | `handoffs/active/reviewer-control-plane.md` | Runtime Manifest-Grounded Evidence-ID Resolution & Prompt-Pressure Boundary in policy_reducer |
| P2 | S3 | `primitive-now` | `handoffs/active/routing-program.md` | 4-Way Disagreement Root-Cause Enum for URE-2 outcome_history & HG-4 Audit |
| P3 | S3/S2 | `cheap-screen-now` | `handoffs/active/routing-program.md` | Single-Fact Minimal-Pair Counterfactual Sensitivity Probe for :8198 DM-LoRA v4 & URE-1 |
| M1 | S3 | `monitor` | `handoffs/active/reviewer-control-plane.md` | Monitor: Dual-Reviewer Cohen's kappa >= 0.85 Gate for HG-4 Label Scaling |
| M2 | S3 | `monitor` | `handoffs/active/reviewer-control-plane.md` | Monitor: Blind 5-10% Automation-Bias Slice & Exception-First UX on HG-4 / T3 |
| M3 | S4/S3 | `monitor` | `handoffs/active/routing-program.md` | Monitor: Automated NER/PII Scan Before External Colab Dataset Export |
| M4 | S4 | `monitor` | `handoffs/active/routing-program.md` | Monitor: DPO / Hard-Negative Boundary Oversampling for DM-LoRA |
| K1 | S3 | `knowledge-only` | `handoffs/active/reviewer-control-plane.md` | Knowledge-Only: HG-3 Deterministic Floor Validation & Live Coverage Receipt for Candidate #5 |

## Detailed Immediate Work Packets (`P1`–`P3`)

### P1 — Runtime Manifest-Grounded Evidence-ID Resolution & Prompt-Pressure Boundary in policy_reducer
- **Primary owner:** `handoffs/active/reviewer-control-plane.md` (`S3` · posture `primitive-now`)
- **Project decision:** Close the verified policy_reducer grounding gap where any truthy evidence_refs string unlocks CALIBRATED_REVIEWER_REJECTION without verifying artifact existence.
- **Pinned implementation gap:** `epyc-orchestrator@0d86f4409 src/proactive_delegation/policy_reducer.py:636-650 (_grounded_from_dict), src/edit_transaction.py:2782-2803, src/registry/artifact_review.py:320-343, src/reviewer/t3code_evidence_boundary.py:64-74` — _grounded_from_dict() checks only truthiness of evidence_refs/evidence_ref without resolving cited IDs against a server-owned manifest, allowing hallucinated or prompt-pressured citations to trigger CALIBRATED_REVIEWER_REJECTION.
- **Operational opportunity & benefit:** Add default-OFF manifest ID resolution reusing check_completion_evidence / _cited_evidence_ids patterns (zero verbose with_cot prose) plus 2 prompt-pressure negative fixtures downgrading unresolvable citations to UNAUTHORIZED_OR_UNGROUNDED_REJECTION. Eliminates hallucinated/spoofed reviewer grounding at sub-ms CPU cost while keeping no_cot_logprob calibration (ROC_AUC 0.998) intact.
- **Execution & rigor controls:** Implementation: S3 pure CPU unit & negative fixture PR; Probe: flag-OFF byte-identity check + flag-ON hallucination/pressure tests; Activation: opt-in flag promotion after manifest producer check.
- **Immediate deliverable (`RI-261227-IL-01`, owner `handoffs/active/reviewer-control-plane.md`):**
  - [ ] **RCP-EVIDENCE-REF-RESOLVE-1** [non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`) — done when: unit tests verify (a) hallucinated/unlisted IDs fail grounding, (b) manifest-valid IDs pass unchanged, (c) prompt-pressure untrusted text cannot bypass grounding, (d) flag-OFF is byte-identical across existing `policy_reducer` tests, and `ruff` is clean.

### P2 — 4-Way Disagreement Root-Cause Enum for URE-2 outcome_history & HG-4 Audit
- **Primary owner:** `handoffs/active/routing-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Prevent missing-context, policy-ambiguity, and infra failures from polluting future DM-LoRA / RTG-RETRAIN-1 / AutoPilot label-correction datasets.
- **Pinned implementation gap:** `epyc-orchestrator@0d86f4409 src/trace/escalation_state.py:1168-1180,:1236-1248, harness_schema.py:560+; epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py` — update_downstream_outcome accepts only a free-text note in outcome_history and HG-4 lacks per-cause disagreement counts or a fail-closed model_error-only ingestion filter.
- **Operational opportunity & benefit:** Add optional validated 4-way disagreement_cause enum into mutable outcome_history (zero DB migration, immutability trigger preserved), expose per-cause counts in HG-4, and add fail-closed model_error-only ingestion helper. Clean root-cause separation before any retraining ingestion with zero schema migration risk and zero impact on live escalation latency.
- **Execution & rigor controls:** Implementation: S3 pure CPU schema/helper/HG-4 unit PR; Probe: trigger immutability + invalid-enum + filter unit tests; Activation: immediate optional field & HG-4 report column.
- **Immediate deliverable (`RI-261227-IL-02`, owner `handoffs/active/routing-program.md`):**
  - [ ] **URE-2-DISAGREEMENT-CAUSE-1** [non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`) — done when: `test_ure2_escalation_trace_state` plus new unit tests verify invalid causes raise `EscalationApprovalValidationError`, valid causes persist in `outcome_history` without weakening immutability triggers, `model_error`-only ingestion filter rejects non-model causes fail-closed, `HG-4` reports per-cause counts, and `ruff` is clean.

### P3 — Single-Fact Minimal-Pair Counterfactual Sensitivity Probe for :8198 DM-LoRA v4 & URE-1
- **Primary owner:** `handoffs/active/routing-program.md` (`S3/S2` · posture `cheap-screen-now`)
- **Project decision:** Verify that live :8198 KnowLine-4B-Gen5.5 DM-LoRA v4 decision heads actually flip in the right direction when one decisive cue changes, complementing existing must-not-flip invariance audits.
- **Pinned implementation gap:** `epyc-inference-research@5326d03eb scripts/analysis/td_order_audit_20261215.py:1-20,:343-430; epyc-orchestrator@0d86f4409 src/typed_decisions/transition_gates.py, src/routing/uncertainty_escalation.py` — td_order_audit_20261215 tests only must-not-flip invariance, and DM-LoRA v4 has no must-flip single-fact minimal-pair sensitivity audit with Wilson 95% CIs.
- **Operational opportunity & benefit:** Build pinned n>=100/edge minimal-pair suite (decisive cue flip vs irrelevant-field control) + Wilson 95% CI evaluator and run read-only shadow :8198 probe (zero GPU writes). Detects silent decision-model insensitivity to critical cues before scaling automation, gating M4 hard-negative oversampling cleanly.
- **Execution & rigor controls:** Implementation: S3 deterministic offline fixture/evaluator PR; Probe: read-only shadow :8198 CPU run; Activation: close covered if >=0.90 (Wilson LB >=0.85), else trigger M4 if <0.70.
- **Immediate deliverable (`RI-261227-IL-03`, owner `handoffs/active/routing-program.md`):**
  - [ ] **TD-DM-SINGLE-FACT-SENSITIVITY-1** [non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`) — done when: deterministic unit suite passes with pinned fixture SHA-256 and Wilson 95% CI reporting, and read-only `:8198` DM-LoRA v4 shadow run records per-edge flip rate (closing covered if `>=0.90` with Wilson lower bound `>=0.85` on all edges, or opening `M4` hard-negative monitor if `<0.70` on any edge).

## Durable Monitors (`M1`–`M4`), Knowledge-Only (`K1`) & Explicit Declines (`D1`–`D2`)

- **`M1` (`handoffs/active/reviewer-control-plane.md`, `monitor`):** Monitor: Dual-Reviewer Cohen's kappa >= 0.85 Gate for HG-4 Label Scaling — Closed as durable monitor M1. Trigger/condition: Monitor-only; trigger: second human auditor or dual-labeled training corpus.
- **`M2` (`handoffs/active/reviewer-control-plane.md`, `monitor`):** Monitor: Blind 5-10% Automation-Bias Slice & Exception-First UX on HG-4 / T3 — Closed as durable monitor M2. Trigger/condition: Monitor-only; trigger: >=4 weeks of HG-4 baseline audit receipts.
- **`M3` (`handoffs/active/routing-program.md`, `monitor`):** Monitor: Automated NER/PII Scan Before External Colab Dataset Export — Closed as durable monitor M3. Trigger/condition: Monitor-only; trigger: first live user-traffic or approval_record export to Colab.
- **`M4` (`handoffs/active/routing-program.md`, `monitor`):** Monitor: DPO / Hard-Negative Boundary Oversampling for DM-LoRA — Closed as durable monitor M4. Trigger/condition: Monitor-only; trigger: P3 directional flip rate <0.70 on any live :8198 edge.
- **`K1` (`handoffs/active/reviewer-control-plane.md`, `knowledge-only`):** Knowledge-Only: HG-3 Deterministic Floor Validation & Live Coverage Receipt for Candidate #5 — Closed as knowledge-only K1. Trigger/condition: Knowledge-only; no active checkbox.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`intake-4886`):** Decline standalone 1.7B `q/v`-only greedy SFT router, 9 siloed per-stage adapters, LoRA replacing deterministic `HG-3`, and synthetic-only routing readiness proof — live `:8198` `KnowLine-4B-Gen5.5` DM-LoRA v4 (`r=16`, all 7 linear targets, 5 edges, calibrated per-edge temperatures) and deterministic `protected_actions.py:612` strictly dominate (and InnoLoop's own 3/14 = 21.4% missed escalations confirm greedy SFT cannot replace deterministic rules).
  - **`D2` (`intake-4886`):** Decline verbose free-form `with_cot` rationales inside decision heads — `RCP-CONTROL-TWO-REGIME-1` (`n=300`) empirically proved `with_cot` collapses calibration (`ROC_AUC 0.761 / ECE 0.455` vs `no_cot_logprob 0.998 / 0.156`).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261227-IL-01 | intake-4886 | [non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`) | P1 / RCP-EVIDENCE-REF-RESOLVE-1 |
| RI-261227-IL-02 | intake-4886 | [non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`) | P2 / URE-2-DISAGREEMENT-CAUSE-1 |
| RI-261227-IL-03 | intake-4886 | [non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`) | P3 / TD-DM-SINGLE-FACT-SENSITIVITY-1 |
| RI-261227-IL-04 | intake-4886 | Monitor dual-reviewer inter-annotator Cohen's kappa >= 0.85 gate for HG-4 audit scaling. | M1 |
| RI-261227-IL-05 | intake-4886 | Monitor blind 5-10% automation-bias calibration slice & exception-first UX on HG-4 / T3. | M2 |
| RI-261227-IL-06 | intake-4886 | Monitor automated NER/PII scan + manual spot-audit before external Colab dataset export. | M3 |
| RI-261227-IL-07 | intake-4886 | Monitor DPO / hard-negative boundary oversampling for DM-LoRA transition gates. | M4 |
| RI-261227-IL-08 | intake-4886 | Record external validation of deterministic HG-3 floor (InnoLoop 1.7B SFT missed 3/14 = 21.4% critical escalations) and live origin/main coverage of Candidate #5 API-level HG-3/HG-2 suppression fail-closed tests & CP3/server-approval trust boundaries. | K1 |
| RI-261227-IL-09 | intake-4886 | Decline standalone 1.7B q/v-only greedy SFT router, 9 siloed per-stage adapters, LoRA replacing deterministic HG-3, and synthetic-only routing readiness proof. | decline: strictly dominated by live 4b all-linear calibrated multitask adapter and deterministic replay-safe protected-action rules |
| RI-261227-IL-10 | intake-4886 | Decline verbose free-form chain-of-thought rationales inside decision heads in favor of structured manifest-checked evidence IDs and calibrated logprob scoring. | decline: measured calibration collapse in free-form rationale regime versus calibrated logprob head |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 filing scope (`intake-4886` + `3` `[non-inference]` boxes `P1`–`P3` + `M1`–`M4`/`K1`):** Confirm filing `intake-4886` into `research/intake_index/part-4501-5000.yaml` + `manifest.yaml`, archiving `research/deep-dives/intake-20261227-innoloop/{k0_innoloop,stage3-plan}.md`, filing `RCP-EVIDENCE-REF-RESOLVE-1`, `URE-2-DISAGREEMENT-CAUSE-1`, and `TD-DM-SINGLE-FACT-SENSITIVITY-1` with fresh `epyc.brief.v1` sidecars (`0.00 CU` Colab, `0` GPU writes), and dispatching all 3 cleanly to `S0` / `S3`.
2. **Candidate #5 non-duplication (`K1` + `P1` fold):** Confirm NOT opening a separate `REV-CONTROL-BYPASS-STRESS-1` box since API-level `HG-3`/`HG-2` suppression fail-closed tests & CP3/server-approval boundaries already exist on `epyc-orchestrator@0d86f4409` (`test_hg5_server_escalation_surfacing.py:339,:379,:422`), folding only the residual prompt-pressure hallucinated-ref negative fixture into `P1`.

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Close the verified policy_reducer grounding gap where any truthy evidence_refs string unlocks CALIBRATED_REVIEWER_REJECTION without verifying artifact existence.",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/proactive_delegation/policy_reducer.py:636-650 (_grounded_from_dict), src/edit_transaction.py:2782-2803, src/registry/artifact_review.py:320-343, src/reviewer/t3code_evidence_boundary.py:64-74",
      "gap": "_grounded_from_dict() checks only truthiness of evidence_refs/evidence_ref without resolving cited IDs against a server-owned manifest, allowing hallucinated or prompt-pressured citations to trigger CALIBRATED_REVIEWER_REJECTION.",
      "operational_change": "Add default-OFF manifest ID resolution reusing check_completion_evidence / _cited_evidence_ids patterns (zero verbose with_cot prose) plus 2 prompt-pressure negative fixtures downgrading unresolvable citations to UNAUTHORIZED_OR_UNGROUNDED_REJECTION.",
      "benefit_direction": "Eliminates hallucinated/spoofed reviewer grounding at sub-ms CPU cost while keeping no_cot_logprob calibration (ROC_AUC 0.998) intact.",
      "owner": "handoffs/active/reviewer-control-plane.md",
      "execution_conditions": "Implementation: S3 pure CPU unit & negative fixture PR; Probe: flag-OFF byte-identity check + flag-ON hallucination/pressure tests; Activation: opt-in flag promotion after manifest producer check.",
      "closure_basis": "Single highest-leverage safety primitive RCP-EVIDENCE-REF-RESOLVE-1 retained."
    },
    "P2": {
      "project_objective": "Prevent missing-context, policy-ambiguity, and infra failures from polluting future DM-LoRA / RTG-RETRAIN-1 / AutoPilot label-correction datasets.",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/trace/escalation_state.py:1168-1180,:1236-1248, harness_schema.py:560+; epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py",
      "gap": "update_downstream_outcome accepts only a free-text note in outcome_history and HG-4 lacks per-cause disagreement counts or a fail-closed model_error-only ingestion filter.",
      "operational_change": "Add optional validated 4-way disagreement_cause enum into mutable outcome_history (zero DB migration, immutability trigger preserved), expose per-cause counts in HG-4, and add fail-closed model_error-only ingestion helper.",
      "benefit_direction": "Clean root-cause separation before any retraining ingestion with zero schema migration risk and zero impact on live escalation latency.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Implementation: S3 pure CPU schema/helper/HG-4 unit PR; Probe: trigger immutability + invalid-enum + filter unit tests; Activation: immediate optional field & HG-4 report column.",
      "closure_basis": "Single clean zero-migration observability & hygiene primitive URE-2-DISAGREEMENT-CAUSE-1 retained."
    },
    "P3": {
      "project_objective": "Verify that live :8198 KnowLine-4B-Gen5.5 DM-LoRA v4 decision heads actually flip in the right direction when one decisive cue changes, complementing existing must-not-flip invariance audits.",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/td_order_audit_20261215.py:1-20,:343-430; epyc-orchestrator@0d86f4409 src/typed_decisions/transition_gates.py, src/routing/uncertainty_escalation.py",
      "gap": "td_order_audit_20261215 tests only must-not-flip invariance, and DM-LoRA v4 has no must-flip single-fact minimal-pair sensitivity audit with Wilson 95% CIs.",
      "operational_change": "Build pinned n>=100/edge minimal-pair suite (decisive cue flip vs irrelevant-field control) + Wilson 95% CI evaluator and run read-only shadow :8198 probe (zero GPU writes).",
      "benefit_direction": "Detects silent decision-model insensitivity to critical cues before scaling automation, gating M4 hard-negative oversampling cleanly.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Implementation: S3 deterministic offline fixture/evaluator PR; Probe: read-only shadow :8198 CPU run; Activation: close covered if >=0.90 (Wilson LB >=0.85), else trigger M4 if <0.70.",
      "closure_basis": "Single bounded verification screen TD-DM-SINGLE-FACT-SENSITIVITY-1 retained."
    },
    "M1": {
      "project_objective": "Gate any future multi-reviewer labeling scale-up on quantitative inter-annotator agreement.",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py; epyc-root@dceae0eca reviewer-control-plane.md:124",
      "gap": "HG-4 is currently a single-operator 60 min/wk audit with no second rater.",
      "operational_change": "Monitor only; add Cohen's kappa >= 0.85 check if a second human auditor or dual-labeled dataset is introduced.",
      "benefit_direction": "Prevents training on noisy policies if multi-rater labeling starts later.",
      "owner": "handoffs/active/reviewer-control-plane.md",
      "execution_conditions": "Monitor-only; trigger: second human auditor or dual-labeled training corpus.",
      "closure_basis": "Closed as durable monitor M1."
    },
    "M2": {
      "project_objective": "Measure human anchoring / rubber-stamping once HG-4 accumulates sufficient baseline volume.",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py:33; reviewer-control-plane.md:124",
      "gap": "Splitting a blind slice out of n=20/wk would halve per-arm n and degrade the +/-10.72 pp CI.",
      "operational_change": "Monitor only; introduce 5-10% blind recommendation-hidden calibration slice and exception-first T3 UX after >=4 weeks of HG-4 baseline data.",
      "benefit_direction": "Protects weekly audit statistical power now while retaining an anti-automation-bias check for scaled assist mode.",
      "owner": "handoffs/active/reviewer-control-plane.md",
      "execution_conditions": "Monitor-only; trigger: >=4 weeks of HG-4 baseline audit receipts.",
      "closure_basis": "Closed as durable monitor M2."
    },
    "M3": {
      "project_objective": "Prevent free-text PII leakage if live operational traces ever enter external Colab training exports.",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/colab_prep/extract_dm_counterfactual_v2.py:17-20",
      "gap": "Current DM-LoRA exports read only Eval Tower benchmark prompts and sidecars (no live user free text).",
      "operational_change": "Monitor only; require automated NER/PII scan + manual spot-audit before exporting any live approval_record / user-traffic rows to Colab.",
      "benefit_direction": "Zero overhead on benchmark-only pipelines while closing free-text PII risk before live-data export.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; trigger: first live user-traffic or approval_record export to Colab.",
      "closure_basis": "Closed as durable monitor M3."
    },
    "M4": {
      "project_objective": "Reserve boundary-failure preference tuning / oversampling strictly for edges proven insensitive by P3.",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/colab_prep/colab_dm_counterfactual_v4_lora.py:33-35",
      "gap": "DM-LoRA v4 already crushed unseen-to-unseen AUROC (+11.40 pp) with SFT+JEPA-Aux; blind retraining without a sensitivity failure is premature.",
      "operational_change": "Monitor only; activate hard-negative/DPO arm only if TD-DM-SINGLE-FACT-SENSITIVITY-1 (P3) measures directional flip rate <0.70 on any edge.",
      "benefit_direction": "Saves Colab CU unless P3 demonstrates a real boundary-insensitivity deficit.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; trigger: P3 directional flip rate <0.70 on any live :8198 edge.",
      "closure_basis": "Closed as durable monitor M4."
    },
    "K1": {
      "project_objective": "Preserve empirical validation that small SFT routers miss critical escalations (3/14 = 21.4% in InnoLoop) and record verified live coverage of API-level HG-3/HG-2 suppression & CP3/server-approval boundaries.",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/autopilot_core/protected_actions.py:612, tests/unit/test_hg5_server_escalation_surfacing.py:339,:379,:422, review_service.py:129-136, t3code_evidence_boundary.py:81-122; reviewer-control-plane.md:141 (HG-9)",
      "gap": "No new standalone box needed for Candidate #4 or API-level Candidate #5 (already covered); residual prompt-pressure grounding case folded cleanly into P1.",
      "operational_change": "Knowledge-only archival note preventing future erosion of deterministic HG-3 gates or duplicate box creation.",
      "benefit_direction": "Maintains backlog discipline and anchors HG-3 / HG-5 architectural invariants with external pilot evidence.",
      "owner": "handoffs/active/reviewer-control-plane.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K1."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/proactive_delegation/policy_reducer.py:636-650 (_grounded_from_dict), src/edit_transaction.py:2782-2803, src/registry/artifact_review.py:320-343, src/reviewer/t3code_evidence_boundary.py:64-74",
      "mechanism": "Runtime Manifest-Grounded Evidence-ID Resolution & Prompt-Pressure Boundary in policy_reducer",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "[non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-IL-01"
      ],
      "basis": "Verified Stage-2 live-code audit mapped to un-covered consumer gap in handoffs/active/reviewer-control-plane.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/trace/escalation_state.py:1168-1180,:1236-1248, harness_schema.py:560+; epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py",
      "mechanism": "4-Way Disagreement Root-Cause Enum for URE-2 outcome_history & HG-4 Audit",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-IL-02"
      ],
      "basis": "Verified Stage-2 live-code audit mapped to un-covered consumer gap in handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/td_order_audit_20261215.py:1-20,:343-430; epyc-orchestrator@0d86f4409 src/typed_decisions/transition_gates.py, src/routing/uncertainty_escalation.py",
      "mechanism": "Single-Fact Minimal-Pair Counterfactual Sensitivity Probe for :8198 DM-LoRA v4 & URE-1",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-IL-03"
      ],
      "basis": "Verified Stage-2 live-code audit mapped to un-covered consumer gap in handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py; epyc-root@dceae0eca reviewer-control-plane.md:124",
      "mechanism": "Monitor dual-reviewer inter-annotator Cohen's kappa >= 0.85 gate for HG-4 audit scaling.",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-IL-04"
      ],
      "basis": "Monitor M1 owned by handoffs/active/reviewer-control-plane.md; HG-4 is currently a single-operator 60 min/wk audit — trigger: adding a second human auditor or dual-labeled dataset."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/analysis/hg4_escalation_audit_protocol.py:33; reviewer-control-plane.md:124",
      "mechanism": "Monitor blind 5-10% automation-bias calibration slice & exception-first UX on HG-4 / T3.",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-IL-05"
      ],
      "basis": "Monitor M2 owned by handoffs/active/reviewer-control-plane.md; splitting a blind arm out of n=20/wk would widen the +/-10.72 pp Clopper-Pearson CI — trigger: >=4 weeks of HG-4 baseline data."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/colab_prep/extract_dm_counterfactual_v2.py:17-20",
      "mechanism": "Monitor automated NER/PII scan + manual spot-audit before external Colab dataset export.",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-IL-06"
      ],
      "basis": "Monitor M3 owned by handoffs/active/routing-program.md; current DM-LoRA inputs are benchmark prompts and Eval Tower sidecars — trigger: exporting live user-traffic approval_record rows to Colab."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-inference-research@5326d03eb scripts/colab_prep/colab_dm_counterfactual_v4_lora.py:33-35",
      "mechanism": "Monitor DPO / hard-negative boundary oversampling for DM-LoRA transition gates.",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-IL-07"
      ],
      "basis": "Monitor M4 owned by handoffs/active/routing-program.md; trigger: TD-DM-SINGLE-FACT-SENSITIVITY-1 (P3) reports directional flip rate <0.70 on any live :8198 decision edge."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-orchestrator@0d86f4409 src/autopilot_core/protected_actions.py:612, tests/unit/test_hg5_server_escalation_surfacing.py:339,:379,:422, review_service.py:129-136, t3code_evidence_boundary.py:81-122; reviewer-control-plane.md:141 (HG-9)",
      "mechanism": "Record external validation of deterministic HG-3 floor (InnoLoop 1.7B SFT missed 3/14 = 21.4% critical escalations) and ",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-IL-08"
      ],
      "basis": "Knowledge-only record K1 owned by handoffs/active/reviewer-control-plane.md; verifies test_hg5_server_escalation_surfacing.py, review_service.py:129-136, t3code_evidence_boundary.py:81-122, and open HG-9 avoid duplicate box bloat."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-orchestrator@0d86f4409 & epyc-root@dceae0eca",
      "mechanism": "Decline standalone 1.7B q/v-only greedy SFT router, 9 siloed per-stage adapters, LoRA replacing deterministic HG-3, and ",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "decline: strictly dominated by live 4b all-linear calibrated multitask adapter and deterministic replay-safe protected-action rules",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-IL-09"
      ],
      "basis": "Explicit technical decline D1 backed by live KnowLine-4B-Gen5.5 DM-LoRA v4 (:8198) + protected_actions.py:612 and InnoLoop's own 21.4% missed-escalation failure."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-4886",
      "implementation_ref": "epyc-orchestrator@0d86f4409 & epyc-root@dceae0eca",
      "mechanism": "Decline verbose free-form chain-of-thought rationales inside decision heads in favor of structured manifest-checked evid",
      "consumer": "handoffs/active/reviewer-control-plane.md",
      "application": "decline: measured calibration collapse in free-form rationale regime versus calibrated logprob head",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-IL-10"
      ],
      "basis": "Explicit empirical decline D2 grounded in RCP-CONTROL-TWO-REGIME-1 n=300 receipt (with_cot ROC_AUC 0.761 / ECE 0.455 vs no_cot_logprob 0.998 / 0.156)."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261227-IL-01",
      "source": "intake-4886",
      "action": "[non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`)",
      "terminal_mapping": "P1 / RCP-EVIDENCE-REF-RESOLVE-1"
    },
    {
      "ledger_id": "RI-261227-IL-02",
      "source": "intake-4886",
      "action": "[non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`)",
      "terminal_mapping": "P2 / URE-2-DISAGREEMENT-CAUSE-1"
    },
    {
      "ledger_id": "RI-261227-IL-03",
      "source": "intake-4886",
      "action": "[non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`)",
      "terminal_mapping": "P3 / TD-DM-SINGLE-FACT-SENSITIVITY-1"
    },
    {
      "ledger_id": "RI-261227-IL-04",
      "source": "intake-4886",
      "action": "Monitor dual-reviewer inter-annotator Cohen's kappa >= 0.85 gate for HG-4 audit scaling.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261227-IL-05",
      "source": "intake-4886",
      "action": "Monitor blind 5-10% automation-bias calibration slice & exception-first UX on HG-4 / T3.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261227-IL-06",
      "source": "intake-4886",
      "action": "Monitor automated NER/PII scan + manual spot-audit before external Colab dataset export.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261227-IL-07",
      "source": "intake-4886",
      "action": "Monitor DPO / hard-negative boundary oversampling for DM-LoRA transition gates.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261227-IL-08",
      "source": "intake-4886",
      "action": "Record external validation of deterministic HG-3 floor (InnoLoop 1.7B SFT missed 3/14 = 21.4% critical escalations) and live origin/main coverage of Candidate #5 API-level HG-3/HG-2 suppression fail-closed tests & CP3/server-approval trust boundaries.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261227-IL-09",
      "source": "intake-4886",
      "action": "Decline standalone 1.7B q/v-only greedy SFT router, 9 siloed per-stage adapters, LoRA replacing deterministic HG-3, and synthetic-only routing readiness proof.",
      "terminal_mapping": "decline: strictly dominated by live 4b all-linear calibrated multitask adapter and deterministic replay-safe protected-action rules"
    },
    {
      "ledger_id": "RI-261227-IL-10",
      "source": "intake-4886",
      "action": "Decline verbose free-form chain-of-thought rationales inside decision heads in favor of structured manifest-checked evidence IDs and calibrated logprob scoring.",
      "terminal_mapping": "decline: measured calibration collapse in free-form rationale regime versus calibrated logprob head"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Run full research-intake on peer review of 'Training decision models for InnoLoop' v1.0 (Dec 2026, same peer T3 ecosystem as intake-4499) grounded against live origin/main (epyc-root@dceae0eca, epyc-orchestrator@0d86f4409, epyc-inference-research@5326d03eb).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed full inline Stage 1-3 pipeline as intake-4886 (14,939/14,939 chars read via receipt tool; audit_stage2_quality PASS exit 0 with 0 findings and 0 waivers; Codex gpt-6.2-sol medium second-reader entailment exit 0, 12/12 claims, 0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Candidate 1: 4-way disagreement root-cause taxonomy for URE-2 / HG-4 before retraining/AutoPilot ingestion (missing_context | policy_ambiguity | model_error | infra_failure).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Verified live gap at src/trace/escalation_state.py:1168-1180,:1236-1248 (free-text note only in outcome_history, already mutable under immutability trigger -> zero DB migration) and scripts/analysis/hg4_escalation_audit_protocol.py (0 cause fields). Adopted into P2 (URE-2-DISAGREEMENT-CAUSE-1)."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Candidate 2: Minimal-pair counterfactual sensitivity harness ('Change one fact') for live :8198 DM-LoRA v4 & URE-1 with Wilson 95% CIs.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Verified live gap at scripts/analysis/td_order_audit_20261215.py:1-20,:343-430 (tests only must-not-flip invariance; extract_dm_counterfactual_v4.py uses counterfactual for per-role outcome labels, not single-fact perturbation). Adopted into P3 (TD-DM-SINGLE-FACT-SENSITIVITY-1)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Candidate 3: Runtime manifest-grounded evidence-ID verifier for GC-1a / GC-3a / HG-2 without re-introducing verbose with_cot prose.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified high-leverage live gap at src/proactive_delegation/policy_reducer.py:636-650: _grounded_from_dict() treats ANY truthy evidence_refs/evidence_ref as grounded without manifest resolution, unlocking CALIBRATED_REVIEWER_REJECTION (L1647). Adopted into P1 (RCP-EVIDENCE-REF-RESOLVE-1) reusing edit_transaction.check_completion_evidence & artifact_review._cited_evidence_ids."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "Candidate 4: Small LoRA multi-step/DAG routing & HG-3 escalation-floor check (InnoLoop 3/14 = 21.4% missed commit/permissions/DB migration escalations).",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Live :8198 KnowLine-4B-Gen5.5 DM-LoRA v4 (r16, all 7 linear targets, calibrated 5-edge multitask) already dominates 1.7B q/v greedy SFT (declined in D1); HG-3 protected_actions.py:612 remains unbypassable deterministic code (validated in K1); HG-9 is already open [ ] at reviewer-control-plane.md:141."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "Candidate 5: 'Pressure to skip a control' adversarial stress suite & untrusted-text trust boundary for DAR-6.5 / HG-3 / HG-5.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Direct code audit proved API-level suppression fail-closed tests on all 5 HG-3 classes + human_approved spoof + HG-2 conclusive refusal are ALREADY covered in tests/unit/test_hg5_server_escalation_surfacing.py:339,:379,:422, alongside CP3 CANDIDATE_DATA quarantine (review_service.py:129-136) and server-only approval (t3code_evidence_boundary.py:81-122). Residual prompt-pressure hallucinated-ref boundary folded cleanly into P1; no duplicate box created."
    }
  ],
  "outcome_reviews": {
    "RI-261227-IL-01": {
      "required_outcome": "Default-OFF manifest-checked evidence-ID resolution in `policy_reducer._grounded_from_dict` + prompt-pressure negative fixtures passing targeted pytest & ruff with byte-identical flag-OFF behavior.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RCP-EVIDENCE-REF-RESOLVE-1 in handoffs/active/reviewer-control-plane.md with verified live gap on origin/main and predeclared stop/promotion rule.",
      "task_refs": [
        {
          "owner": "handoffs/active/reviewer-control-plane.md",
          "task_id": "RCP-EVIDENCE-REF-RESOLVE-1",
          "task_text": "- [ ] **RCP-EVIDENCE-REF-RESOLVE-1** [non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`) — done when: unit tests verify (a) hallucinated/unlisted IDs fail grounding, (b) manifest-valid IDs pass unchanged, (c) prompt-pressure untrusted text cannot bypass grounding, (d) flag-OFF is byte-identical across existing `policy_reducer` tests, and `ruff` is clean.",
          "acceptance": "Default-OFF manifest-checked evidence-ID resolution in `policy_reducer._grounded_from_dict` + prompt-pressure negative fixtures passing targeted pytest & ruff with byte-identical flag-OFF behavior."
        }
      ]
    },
    "RI-261227-IL-02": {
      "required_outcome": "Validated 4-way `disagreement_cause` enum in `URE-2` `outcome_history`, fail-closed `model_error`-only ingestion helper, and `HG-4` per-cause breakdown passing pytest & ruff with zero DB migration.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox URE-2-DISAGREEMENT-CAUSE-1 in handoffs/active/routing-program.md with verified live gap on origin/main and predeclared stop/promotion rule.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "URE-2-DISAGREEMENT-CAUSE-1",
          "task_text": "- [ ] **URE-2-DISAGREEMENT-CAUSE-1** [non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`) — done when: `test_ure2_escalation_trace_state` plus new unit tests verify invalid causes raise `EscalationApprovalValidationError`, valid causes persist in `outcome_history` without weakening immutability triggers, `model_error`-only ingestion filter rejects non-model causes fail-closed, `HG-4` reports per-cause counts, and `ruff` is clean.",
          "acceptance": "Validated 4-way `disagreement_cause` enum in `URE-2` `outcome_history`, fail-closed `model_error`-only ingestion helper, and `HG-4` per-cause breakdown passing pytest & ruff with zero DB migration."
        }
      ]
    },
    "RI-261227-IL-03": {
      "required_outcome": "Pinned minimal-pair single-fact sensitivity fixture suite + Wilson 95% CI evaluator + read-only shadow `:8198` DM-LoRA v4 sensitivity receipt with predeclared `0.90 / 0.70` thresholds.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox TD-DM-SINGLE-FACT-SENSITIVITY-1 in handoffs/active/routing-program.md with verified live gap on origin/main and predeclared stop/promotion rule.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "TD-DM-SINGLE-FACT-SENSITIVITY-1",
          "task_text": "- [ ] **TD-DM-SINGLE-FACT-SENSITIVITY-1** [non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`) — done when: deterministic unit suite passes with pinned fixture SHA-256 and Wilson 95% CI reporting, and read-only `:8198` DM-LoRA v4 shadow run records per-edge flip rate (closing covered if `>=0.90` with Wilson lower bound `>=0.85` on all edges, or opening `M4` hard-negative monitor if `<0.70` on any edge).",
          "acceptance": "Pinned minimal-pair single-fact sensitivity fixture suite + Wilson 95% CI evaluator + read-only shadow `:8198` DM-LoRA v4 sensitivity receipt with predeclared `0.90 / 0.70` thresholds."
        }
      ]
    },
    "RI-261227-IL-04": {
      "required_outcome": "Monitor dual-reviewer inter-annotator Cohen's kappa >= 0.85 gate for HG-4 audit scaling.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M1 owned by handoffs/active/reviewer-control-plane.md; HG-4 is currently a single-operator 60 min/wk audit — trigger: adding a second human auditor or dual-labeled dataset.",
      "task_refs": []
    },
    "RI-261227-IL-05": {
      "required_outcome": "Monitor blind 5-10% automation-bias calibration slice & exception-first UX on HG-4 / T3.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M2 owned by handoffs/active/reviewer-control-plane.md; splitting a blind arm out of n=20/wk would widen the +/-10.72 pp Clopper-Pearson CI — trigger: >=4 weeks of HG-4 baseline data.",
      "task_refs": []
    },
    "RI-261227-IL-06": {
      "required_outcome": "Monitor automated NER/PII scan + manual spot-audit before external Colab dataset export.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M3 owned by handoffs/active/routing-program.md; current DM-LoRA inputs are benchmark prompts and Eval Tower sidecars — trigger: exporting live user-traffic approval_record rows to Colab.",
      "task_refs": []
    },
    "RI-261227-IL-07": {
      "required_outcome": "Monitor DPO / hard-negative boundary oversampling for DM-LoRA transition gates.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M4 owned by handoffs/active/routing-program.md; trigger: TD-DM-SINGLE-FACT-SENSITIVITY-1 (P3) reports directional flip rate <0.70 on any live :8198 decision edge.",
      "task_refs": []
    },
    "RI-261227-IL-08": {
      "required_outcome": "Record external validation of deterministic HG-3 floor (InnoLoop 1.7B SFT missed 3/14 = 21.4% critical escalations) and live origin/main coverage of Candidate #5 API-level HG-3/HG-2 suppression fail-closed tests & CP3/server-approval trust boundaries.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only record K1 owned by handoffs/active/reviewer-control-plane.md; verifies test_hg5_server_escalation_surfacing.py, review_service.py:129-136, t3code_evidence_boundary.py:81-122, and open HG-9 avoid duplicate box bloat.",
      "task_refs": []
    },
    "RI-261227-IL-09": {
      "required_outcome": "Decline standalone 1.7B q/v-only greedy SFT router, 9 siloed per-stage adapters, LoRA replacing deterministic HG-3, and synthetic-only routing readiness proof.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit technical decline D1 backed by live KnowLine-4B-Gen5.5 DM-LoRA v4 (:8198) + protected_actions.py:612 and InnoLoop's own 21.4% missed-escalation failure.",
      "task_refs": []
    },
    "RI-261227-IL-10": {
      "required_outcome": "Decline verbose free-form chain-of-thought rationales inside decision heads in favor of structured manifest-checked evidence IDs and calibrated logprob scoring.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit empirical decline D2 grounded in RCP-CONTROL-TWO-REGIME-1 n=300 receipt (with_cot ROC_AUC 0.761 / ECE 0.455 vs no_cot_logprob 0.998 / 0.156).",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/reviewer-control-plane.md",
      "task_text": "- [ ] **RCP-EVIDENCE-REF-RESOLVE-1** [non-inference] Harden `epyc-orchestrator@0d86f4409` `src/proactive_delegation/policy_reducer.py:636-650` (`_grounded_from_dict`) behind a default-OFF opt-in flag so reviewer-cited `evidence_refs`/`evidence_ref` IDs must resolve against a server-owned artifact manifest (`src/reviewer/t3code_evidence_boundary.py:64-74` `AuditRecord.artifact` digests or `review_service.py` objective-evidence IDs, reusing `src/edit_transaction.py:2782-2803` `check_completion_evidence` and `src/registry/artifact_review.py:320-343,:421-430` `_cited_evidence_ids`) without introducing verbose `with_cot` prose; unresolvable/hallucinated IDs downgrade to `UNAUTHORIZED_OR_UNGROUNDED_REJECTION` rather than `CALIBRATED_REVIEWER_REJECTION` (`L1647`), paired with a 2-case prompt-pressure negative fixture verifying untrusted PR/tool text cannot fabricate manifest-valid grounding (`intake-4886`) — done when: unit tests verify (a) hallucinated/unlisted IDs fail grounding, (b) manifest-valid IDs pass unchanged, (c) prompt-pressure untrusted text cannot bypass grounding, (d) flag-OFF is byte-identical across existing `policy_reducer` tests, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **URE-2-DISAGREEMENT-CAUSE-1** [non-inference] Add an optional validated 4-way `disagreement_cause` enum (`missing_context`, `policy_ambiguity`, `model_error`, `infra_failure`) to `URE-2` `update_downstream_outcome` (`src/trace/escalation_state.py:1168-1180,:1236-1248`, stored in mutable `outcome_history` with zero SQLite migration and `IMMUTABLE_AUDIT_FIELDS` trigger at `harness_schema.py:560+` intact), surface per-cause breakdown counts in `HG-4` weekly audit outputs (`epyc-inference-research:scripts/analysis/hg4_escalation_audit_protocol.py`), and provide a fail-closed helper admitting strictly `model_error` rows as label-correction candidates for any future `approval_record` retraining/Q-scorer ingestion (`intake-4886`) — done when: `test_ure2_escalation_trace_state` plus new unit tests verify invalid causes raise `EscalationApprovalValidationError`, valid causes persist in `outcome_history` without weakening immutability triggers, `model_error`-only ingestion filter rejects non-model causes fail-closed, `HG-4` reports per-cause counts, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **TD-DM-SINGLE-FACT-SENSITIVITY-1** [non-inference] Build a deterministic must-flip single-fact minimal-pair sensitivity harness (`n >= 100` pairs per edge across `post_frontdoor`, `post_specialist`, `fast_worker_gate` plus `URE-1` abstention/calibration boundary) complementing `epyc-inference-research:scripts/analysis/td_order_audit_20261215.py`'s must-not-flip invariance probes: flip one decisive cue per pair (verifier pass->fail, missing artifact, revision mismatch, protected-action cue, confidence drop) alongside a paired irrelevant-field perturbation control, reporting directional flip rate, calibrated-probability delta, and Wilson 95% CIs with pinned fixture SHA-256 (offline deterministic CI suite + optional read-only shadow `:8198` CPU probe, zero GPU writes) (`intake-4886`) — done when: deterministic unit suite passes with pinned fixture SHA-256 and Wilson 95% CI reporting, and read-only `:8198` DM-LoRA v4 shadow run records per-edge flip rate (closing covered if `>=0.90` with Wilson lower bound `>=0.85` on all edges, or opening `M4` hard-negative monitor if `<0.70` on any edge)."
    }
  ]
}
```
