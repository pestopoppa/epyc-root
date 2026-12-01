# HG-9: Detect/Repair Split Topology & AutoPilot Mutation Specification

- **Status**: Step 1 Complete (pure offline design, AutoPilot mutation schema, validator & analytical cost/routing simulator; **ZERO live inference**, **ZERO edits to `epyc-orchestrator`**, parent `HG-9` box remains OPEN for the inference-gated Step 2 F1 parity & Step 3 A/B fix-acceptance leg)
- **Handoff Target**: `HG-9` ([`handoffs/active/reviewer-control-plane.md#L134-L144`](file:///workspace/handoffs/active/reviewer-control-plane.md#L134-L144))
- **Prior Source-Mapping Note**: [`hg9-detect-repair-topology.md`](file:///workspace/docs/design/hg9-detect-repair-topology.md) (2026-10-06 static source readset)
- **Executable Schema & Simulator**: [`hg9_detect_repair_topology.py`](file:///workspace/repos/epyc-inference-research/scripts/eval/hg9_detect_repair_topology.py)
- **Unit Tests**: [`test_hg9_detect_repair_topology.py`](file:///workspace/repos/epyc-inference-research/tests/test_hg9_detect_repair_topology.py)
- **Durable Receipt**: [`HG-9-STEP1-DETECT-REPAIR-TOPOLOGY.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/HG-9-STEP1-DETECT-REPAIR-TOPOLOGY.json)
- **Schema Identifier**: `hg9.detect_repair_split.v1`

---

## 1. Purpose & Reuse Audit (No Parallel Pipeline)

`HG-9` specifies a **Detect/Repair Split Topology**: cheaper/faster detector models perform **REVIEW** (finding grounded bugs/defects), and a larger/stronger fixer model is consulted **only to RECOMMEND FIXES** when a grounded finding is emitted (`trigger = "finding_emitted"`). Crucially, this is an escalation/consultation edge that AutoPilot can mutate and learn — **not** a separate hardcoded pipeline.

Our read-only audit across `epyc-root` and `epyc-orchestrator` confirms that `HG-9` composes directly atop four existing surfaces:

1. **Existing Role Catalog & Escalation Ladder (`src/roles.py`, `orchestration/model_registry.yaml`)**:
   - `src/roles.py` defines `Tier.C` workers (`worker_general`, `worker_math`, `worker_summarize`, `worker_vision`, `toolrunner`), `Tier.A` `frontdoor`, and `Tier.B` / terminal escalation roles (`coder_escalation`, `architect_critic`, `ingest_long_context`, `architect_general`).
   - `_ESCALATION_MAP` routes `worker_*` and `frontdoor` -> `coder_escalation` (alias on `:8083` MI210 `Qwen3.8-27B-Q8_0`) -> `architect_general` (`:8074` full CPU `Qwen3.8-Flash-Next-UD-IQ4_XS`).
   - **Important cost-ordering correction from `model_registry.yaml`**: `worker_general`, `worker_math`, `worker_summarize`, `toolrunner`, and `frontdoor` all serve `Qwen3.6-35B-A3B-MTP-Q8_0` (`35.2–37.0 GB` MoE, ~3B active params, `40.22–48.5 t/s`), `worker_vision` serves `Qwen3-VL-30B-A3B-Instruct` (`17.3 GB` MoE, `112.2 t/s`, with `vision_escalation` as an alias on the same `:8086` process), `coder_escalation`/`architect_critic` serves `Qwen3.8-27B-Q8_0` (`27.05 GB` dense, `36.7 GiB` VRAM, `3x` KV density, `47.79 t/s`), and `architect_general` serves `Qwen3.8-Flash-Next-UD-IQ4_XS` (`87.25 GB`, holds all 4 CPU region locks, `27.893 / 43.281 t/s`). Because raw GGUF `size_gb` alone places `27B dense (27.05 GB) < 35B MoE (35.2 GB)`, validation enforces **tier/compute/contention cost rank + non-aliasing** rather than naive `size_gb` comparison.

2. **Existing Escalation & Consultation Edge (`escalation_override.py`, `review_service.py`, `policy_reducer.py`, `escalation_sink.py`)**:
   - `EscalationPolicy.decide()` ([`src/orchestration/escalation.py`](file:///workspace/repos/epyc-orchestrator/src/orchestration/escalation.py)) consumes execution/error `ErrorCategory` contexts; a review finding must **not** be disguised as an execution failure.
   - Instead, `HG-9` reuses:
     - [`src/proactive_delegation/escalation_override.py`](file:///workspace/repos/epyc-orchestrator/src/proactive_delegation/escalation_override.py) (`resolve_escalation_override(base_escalated=True, base_trigger_reason="finding_emitted", ...)`), producing the canonical 10-field `x_escalation` surfacing contract (`escalated`, `override_requested`, `override_applied`, `override_refused_reason`, `trigger_reason`, `from_role`, `to_role`, `approval_boundary`, `protected_action_class`, `request_id`).
     - [`src/proactive_delegation/review_service.py`](file:///workspace/repos/epyc-orchestrator/src/proactive_delegation/review_service.py) (`ArchitectReviewService.escalate`, `build_review_decision_artifact`) and [`orchestration/review_decision.schema.json`](file:///workspace/repos/epyc-orchestrator/orchestration/review_decision.schema.json) (`blocking.blocking_issues[]`, `evidence[]`, `remediation_target`).
     - [`src/proactive_delegation/policy_reducer.py`](file:///workspace/repos/epyc-orchestrator/src/proactive_delegation/policy_reducer.py) (`OBJECTIVE_EVIDENCE_KINDS = {"gate_result", "test_result", "scorer_result"}`, `evaluate_verifier_disagreement`, `evaluate_protected_action_gate`) and [`src/proactive_delegation/review_envelope.py`](file:///workspace/repos/epyc-orchestrator/src/proactive_delegation/review_envelope.py) (`check_binding`).

3. **Existing TR Verifier -> Worker Role Axis (`TR-4.4`, `src/classifiers/role_taxonomy.py`)**:
   - [`src/classifiers/role_taxonomy.py`](file:///workspace/repos/epyc-orchestrator/src/classifiers/role_taxonomy.py) defines `TrinityRole = {THINKER="thinker", WORKER="worker", VERIFIER="verifier"}`, orthogonal to physical model selection.
   - `TR-4.4` ([`handoffs/active/routing-program.md#L272`](file:///workspace/handoffs/active/routing-program.md#L272)) defines **Verifier-acceptance termination**: when `TrinityRole.VERIFIER` returns `ACCEPT`, subsequent dispatch short-circuits within the session.
   - `HG-9` reuses this exact Verifier -> Worker handoff edge in parallel with the review pipeline, splitting by **sub-task** instead of scalar confidence (`HG-1`):
     - **Detector stage (`TrinityRole.VERIFIER`)**: a role from `detector_role_pool` inspects the sanitized candidate package and emits structured `ReviewDecision` findings. If zero qualifying grounded findings meet `min_finding_severity`, `TR-4.4` short-circuits (`tr44_verifier_accept_short_circuit`) with **zero** fixer consultation calls.
     - **Repair-consultation stage (`TrinityRole.WORKER` / consultant)**: **only** on `trigger == "finding_emitted"` with >= 1 grounded finding meeting `min_finding_severity`, the `fixer_role` is consulted to **recommend fixes** for up to `max_findings_per_consult` findings. The fixer returns structured repair recommendations only — never direct patch-application authority.

4. **Existing AutoPilot Review-Plane Surface (`review_plane_knobs.yaml`, `review_policy_trials.py`, `actions.py`, `numeric_swarm.py`)**:
   - [`orchestration/review_plane_knobs.yaml`](file:///workspace/repos/epyc-orchestrator/orchestration/review_plane_knobs.yaml) and [`scripts/autopilot/review_policy_trials.py`](file:///workspace/repos/epyc-orchestrator/scripts/autopilot/review_policy_trials.py) govern Class-1 `review_plane` knobs with default-off / behavior-preserving defaults (`restart_cost: none`, `application: runtime`), and [`scripts/autopilot/actions.py`](file:///workspace/repos/epyc-orchestrator/scripts/autopilot/actions.py) handles `review_policy_trial` / `screening_tier_driver` plan generation.

---

## 2. AutoPilot Mutable Knob Schema (`hg9.detect_repair_split.v1`)

All knobs default to **OFF** (`enabled = False`) to preserve current runtime behavior byte-for-byte until Step 2/3 and `LB-6` gates pass.

| Knob Key | Type | Default | Allowed Domain / Bounds | AutoPilot Mutable | Enforcement Seam |
|---|---|---|---|---|---|
| `detect_repair_split.enabled` | `bool` | `False` | `{False, True}` (gated on Step 2/3 + `LB-6`) | Operator/Gate-pinned (`False` in prod) | `ProactiveDelegator` / `resolve_escalation_override` |
| `detect_repair_split.detector_role_pool` | `tuple[str, ...]` | `("worker_general", "worker_math", "worker_summarize")` | Non-empty tuple of active, non-draft roles strictly cheaper than & non-aliased to `fixer_role` | **Yes** (categorical pool selection) | `hg9_detect_repair_topology.validate_config` |
| `detect_repair_split.fixer_role` | `str` | `"architect_general"` | Active non-draft role (`coder_escalation`, `architect_critic`, `architect_general`) strictly costlier than every detector in pool | **Yes** (categorical role selection) | `hg9_detect_repair_topology.validate_config` |
| `detect_repair_split.trigger` | `str` | `"finding_emitted"` | Fixed literal `"finding_emitted"` | **No** (contract invariant) | `RepairConsultationPlan.trigger_reason` |
| `detect_repair_split.min_finding_severity` | `str` | `"medium"` | `{"low", "medium", "high", "critical"}` | **Yes** (ordinal threshold) | `plan_repair_consultation` |
| `detect_repair_split.max_findings_per_consult` | `int` | `4` | Integer in `[1, 16]` | **Yes** (bounded integer) | `plan_repair_consultation` |
| `detect_repair_split.strip_detector_justification` | `bool` | `True` | Fixed `True` (`RCP-CONTROL-TWO-REGIME-1`) | **No** (fail-closed safety invariant) | `strip_detector_rationale` |
| `detect_repair_split.hg2_hg3_override_invariant` | `bool` | `True` | Fixed `True` (`HG-2` / `HG-3` / `HG-5`) | **No** (fail-closed safety invariant) | `resolve_escalation_override` |

### Fail-Closed Validation Rules

`validate_config(config, role_catalog)` rejects any mutation with `TopologyValidationError` if:
1. `detector_role_pool` is empty, contains duplicates, or names an unknown, deprecated, or `Tier.D` (draft) role.
2. `fixer_role` is unknown, deprecated, or `Tier.D`.
3. `fixer_role` appears in `detector_role_pool` or shares an underlying serving process (`alias_of`) with any role in `detector_role_pool` (e.g., `coder_escalation` vs `architect_critic`, or `worker_vision` vs `vision_escalation`).
4. Any role in `detector_role_pool` has `relative_cost_weight >= fixer.relative_cost_weight` (e.g., `architect_general` cannot detect for `worker_general`).
5. `trigger != "finding_emitted"`.
6. `min_finding_severity` is not in `{"low", "medium", "high", "critical"}`.
7. `max_findings_per_consult` is a `bool` or outside `[1, 16]`.
8. `strip_detector_justification` is not `True`, or `hg2_hg3_override_invariant` is not `True`.

---

## 3. Two-Regime Stripping & `HG-2` / `HG-3` Override Invariance

1. **Detector-Justification Stripping (`RCP-CONTROL-TWO-REGIME-1`)**:
   - Consistent with [`rcp_two_regime_monitor.py`](file:///workspace/repos/epyc-inference-research/scripts/eval/rcp_two_regime_monitor.py), `strip_detector_justification=True` strips all detector CoT/rationale fields (`detector_justification`, `<think>...</think>`, `<reasoning>...</reasoning>`, prose rationale headers, comment-only rationale lines) before constructing `RepairConsultationPlan`.
   - The `fixer_role` receives only the sanitized finding tuple `(finding_id, decision_id, subtask_id, criterion_id, severity, location, summary, evidence_ref, evidence_kind, envelope_digest, sanitized_candidate_slice)` plus a deterministic `sanitized_sha256` digest.
   - Server-side detector traces remain retained separately in telemetry for trajectory auditing (`trajectory_monitor` regime), never injected into the fixer's repair-recommendation prompt.

2. **`HG-2` and `HG-3` Mandatory Escalation Invariance**:
   - `HG-3` 5-class protected actions (`deploy`, `baseline_change`, `measurement_adjacent_edits`, `protected_branch_merges`, `db_migrations`) and `HG-2` conclusive verifier disagreements (`fa_candidate` / `fr_candidate`) are evaluated **before** `HG-9` gating or `TR-4.4` short-circuiting.
   - Neither `enabled=False`, `min_finding_severity="critical"`, `max_findings_per_consult`, nor `TR-4.4` zero-finding `ACCEPT` may suppress an `HG-2` or `HG-3` mandatory escalation.
   - `approval_boundary` remains `"recommend_fix_only_no_patch_write_authority"` for ordinary `HG-9` consultations (`"finding_emitted"`), and escalates to mandatory human/adjudication boundaries when `HG-2` or `HG-3` triggers.

---

## 4. Offline Cost / Latency Tradeoff Model (Verified `LB-1` & Registry Baselines)

No live inference was executed in Step 1. Analytical expectations below use verified `LB-1` measurements ([`LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json)) and `orchestration/model_registry.yaml` metadata (with `C27-r3` unified build [`C27-R3-UNIFIED-BUILD.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/C27-R3-UNIFIED-BUILD.json) providing the staged build gate `10829` / `dc7f6eb49`, `gpu_execution=false`):

- **RD-12 Uncontended Monolithic Architect Baseline (`LB-1`)**: `8,021.79 ms/call` (`192.20` prompt tokens, `42.18` completion tokens; `72.41%` prompt-count share).
- **Live Shared-Slot Contended `architect_general` (`LB-1`)**: `87,532.18 ms/call` mean (`serving_calls_architect_general`, `6/12` `CpuRegionLockTimeout` stalls) and `151,545.63 ms/call` (`events_post_rd12_aug28`, `46/59` lock stalls) vs `5,260.2 ms` uncontended.
- **Analytical Break-Even Condition**:
  For finding emission rate $r \in [0, 1]$, detector per-task cost $C_{\text{detect}}$, conditional fixer consultation cost $C_{\text{fix}}$, and monolithic architect cost $C_{\text{mono}}$:
  $$E[\text{Cost}_{\text{split}}(r)] = C_{\text{detect}} + r \cdot C_{\text{fix}}$$
  $$r^* = \frac{C_{\text{mono}} - C_{\text{detect}}}{C_{\text{fix}}}$$
  Whenever $r < r^*$, `detect_repair_split` strictly reduces expected wall time / token cost relative to `monolithic_large_review`; in the contended CPU region-lock regime, avoiding `architect_general` on the $(1 - r)$ clean tasks also eliminates region-lock queueing amplification.

---

## 5. Pre-Registered Stopping Criteria for Downstream Inference Leg (`HG-9` Step 2 & Step 3)

This section resolves `NEEDS-OWNER: stopping criteria are unspecified` at [`reviewer-control-plane.md#L137`](file:///workspace/handoffs/active/reviewer-control-plane.md#L137) under `P-AB-1`, `P-REV-1`, `LB-6`, and [`measurement-sufficiency.md`](file:///workspace/docs/guides/agent-workflows/measurement-sufficiency.md).

### Step 2 — Detector Finding Parity & F1 Leg (`P-REV-1` + `EV-13b`)

- **Question**: Does the candidate `detector_role_pool` achieve bug-detection F1/recall parity with `monolithic_large_review` on paired `nearmiss-v1` / `C-CRAB` + `SWE-bench` slices with valid objective `evidence_ref` resolution?
- **Sample & Protocol**: Paired `N >= 100` items (`P-AB-1` same-configuration rerun arm `R` on baseline to measure `rerun_flip_rate`); single interim checkpoint at `n = 48` (**futility-only**).
- **Metrics**: Finding F1, Recall, `FA`, `FR`, grounded-evidence resolution rate (`resolved_objective_evidence_ref`), and parse-failure rate.
- **Stop-on-Answer (at `N >= 100`)**:
  - Complete all `N` items with complete denominators and `parse_failure_rate <= 0.05`.
  - Advance to Step 3 if `F1(detector) - F1(monolithic) >= -0.02` (non-inferiority CI lower bound `>= -0.03`), `Recall(detector) >= 0.85 * Recall(monolithic)`, and `resolved_evidence_rate >= 0.90`.
  - Any superiority claim requires `|Δ| > rerun_flip_rate` (`P-AB-1` 2026-11-24 amendment).
- **Stop-on-Futility (interim `n = 48`, futility-only)**:
  - Halt Step 2 as `FUTILE` if `F1(detector) - F1(monolithic) < -0.10`, OR `resolved_evidence_rate < 0.70`, OR `parse_failure_rate > 0.10`.

### Step 3 — Paired Fix-Acceptance & Cost A/B Leg (`P-AB-1` + `P-REV-1` + `LB-6`)

- **Question**: Does `detect_repair_split` match or exceed `monolithic_large_review` on paired A/B fix acceptance rate while reducing cost per accepted fix?
- **Arms**: `A` = `monolithic_large_review`, `R` = identical rerun of `A` (`P-AB-1`), `B` = `detect_repair_split` (`hg9.detect_repair_split.v1`).
- **Sample & Protocol**: Paired `N >= 100` tasks; single interim checkpoint at `n = 50` (**futility-only**); Holm-Bonferroni across quality/cost metric families (`RM-4`).
- **Primary Endpoints**:
  1. `fix_acceptance_rate` (`Δ_fix = P(fix_accepted | B) - P(fix_accepted | A)`).
  2. `cost_per_accepted_fix` (total wall ms and tokens per accepted fix) and `LB-6` `G = ΔP(success) / (% throughput reduction)` + `review_token_multiplier <= 1.5x` target (`<= 2.0x` hard ceiling).
  3. Zero `HG-2` / `HG-3` mandatory-escalation regressions (`0` bypasses).
- **Stop-on-Answer (at `N >= 100`)**:
  - Pass for `LB-6` gate submission (`OP-5b`) if `Δ_fix >= -0.02` (superiority claimed only if `Δ_fix > rerun_flip_rate`), `cost_per_accepted_fix(B) <= 0.80 * cost_per_accepted_fix(A)` (or `G >= threshold` when operator ratifies `OP-5b`), `FA`/`FR` e-process is non-breached (`RC-5` / `RC-6a`), and `0` `HG-2`/`HG-3` bypasses occur.
- **Stop-on-Futility (interim `n = 50`, futility-only)**:
  - Halt Step 3 as `FUTILE` if `Δ_fix < -0.08`, OR `mean_cost(B) > 1.10 * mean_cost(A)` (observed finding rate exceeds break-even $r^*$ so split costs more than monolithic), OR any `HG-2`/`HG-3` invariant violation occurs.
