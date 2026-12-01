# HG-1: Per-Domain Confidence Threshold Policy & Reliability Curves

- **Status**: Complete (pure offline analysis, zero live inference, zero orchestrator edits)
- **Handoff Target**: `HG-1` (`handoffs/active/reviewer-control-plane.md:103-106`)
- **Policy Synthesizer**: [`hg1_confidence_threshold_policy.py`](file:///workspace/repos/epyc-inference-research/scripts/eval/hg1_confidence_threshold_policy.py)
- **Aligned Monitor Harness**: [`rcp_two_regime_monitor.py`](file:///workspace/repos/epyc-inference-research/scripts/eval/rcp_two_regime_monitor.py) (`RCP-CONTROL-TWO-REGIME-1`, `e1a298039`)
- **Unit Tests**: [`test_lb1_and_hg1_reviewer_policy.py`](file:///workspace/repos/epyc-inference-research/tests/test_lb1_and_hg1_reviewer_policy.py)
- **Durable Receipt**: [`LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json)
- **Measurement Grade**: Pre-`P-REV-1` observation (`RC-6a` human-amendment PR pending).

---

## 1. Policy Summary & Fail-Closed Design

Across all empirical H4/H5 reviewer evaluation artifacts on disk (`482` gold-labeled decision rows across `19` `decisions.jsonl` runs in `data/reviewer_model_ablations/` and `data/glm52_reviewer_corpus_direct/`, plus `813` legacy un-golded `plan_review` rows in `data/trace/review_ledger.sqlite`), **only the `code` domain has empirical confidence-bucketed H4/H5 calibration data**, and **all LLM reviewer arms on `code` are severely miscalibrated under self-reported JSON confidence**:

- Pooled across surviving H5 LLM reviewers (`n = 240`, `5` model/scaffold arms on `nearmiss-v1` `code`):
  - Empirical accuracy is **`59.58%`**, **`ECE = 0.3517`**, **`Brier = 0.3636`**, **`ROC_AUC` (verdict correctness) `= 0.5241`**, **`ROC_AUC` (accept-safety) `= 0.6076`**, **`TPR@1%FPR = 0.000`**, **`TPR@5%FPR = 0.0917`**, with **1 monotonicity violation** (`0.90`: `58.6%` → `0.95`: `58.2%`).
  - Even in the highest populated confidence bucket (`0.95`, `n = 194`), empirical accuracy is **`58.25%`** (Wilson 95% CI **`[0.5121, 0.6496]`**, `FA = 43`, `FR = 38`).
- Consequently, under the fail-closed reliability bar (`min_domain_n = 30`, `min_bucket_n = 20`, `wilson95_lo >= 0.85`, `fa_rate <= 0.05`, `ECE <= 0.15`):
  - **`auto_accept_threshold` is `None` (disabled fail-closed) on `code`** (`OBSERVED_MISCALIBRATED_FAIL_CLOSED`): confidence `< 0.90` **escalates** (`BELOW_CONFIDENCE_ESCALATION_FLOOR`), and `[0.90, 1.00]` routes to **`AUDIT_OR_REQUIRE_VERIFIER`** (`HG-4` / objective verifier gate) until post-relaunch `no_cot_logprob` calibration clears the Wilson bound.
  - All `7` remaining domains (`chat`, `general`, `hotpotqa`, `instruction_precision`, `math`, `simpleqa`, `thinking`) have `0` post-E20 H4/H5 reviewer rows on disk and are explicitly stamped **`CALIBRATION_PENDING_POST_RELAUNCH`** with conservative fail-closed defaults (`auto_accept_threshold = None`, `escalate_below_threshold = 0.95`, `audit_band = [0.95, 1.00]`).

---

## 2. Empirical H4/H5 Reliability-by-Confidence-Bucket Curves (`code`)

### 2.1 Per-Reviewer Summary (`nearmiss-v1` / `c-crab`, `code`)

| Reviewer Arm | Era | `n` | Accuracy | FA Rate | FR Rate | ECE | Brier | `AUC_corr` | `AUC_safe` | `TPR@1%FPR` | `TPR@5%FPR` | Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `a0_objective_verifier_floor` (oracle) | `p_rev1` | `48` | `100.0%` | `0.0%` | `0.0%` | `0.000` | `0.000` | — | `1.000` | `100.0%` | `100.0%` | `OBSERVED_CALIBRATED` |
| `architect_general_self_review_status_quo` (A1) | `p_rev1` | `48` | `56.3%` | `45.8%` | `41.7%` | `0.385` | `0.397` | `0.463` | `0.545` | `0.0%` | `0.0%` | `OBSERVED_MISCALIBRATED` |
| `qwen35_122b_iq2_reviewer` (A3) | `p_rev1` | `48` | `64.6%` | `12.5%` | `58.3%` | `0.302` | `0.319` | `0.513` | `0.652` | `0.0%` | `0.0%` | `OBSERVED_MISCALIBRATED` |
| `qwable_iq4xs_reviewer` | `p_rev1` | `48` | `50.0%` | `54.2%` | `45.8%` | `0.441` | `0.448` | `0.438` | `0.471` | `0.0%` | `0.0%` | `OBSERVED_MISCALIBRATED` |
| `qwen36_27b_q8_reviewer` | `p_rev1` | `48` | `64.6%` | `54.2%` | `16.7%` | `0.316` | `0.329` | `0.503` | `0.671` | `0.0%` | `0.0%` | `OBSERVED_MISCALIBRATED` |
| `qwen36_27b_q8_plus_qwable_iq4xs_scaffold` | `p_rev1` | `48` | `62.5%` | `33.3%` | `41.7%` | `0.315` | `0.325` | `0.659` | `0.700` | `8.3%` | `8.3%` | `OBSERVED_MISCALIBRATED` |
| `glm_52_ud_iq2m` (historical, deleted) | `pre_p_rev1` | `194` | `65.5%` | `32.0%` | `37.1%` | `0.265` | `0.303` | `0.487` | `0.643` | `15.5%` | `28.9%` | `OBSERVED_MISCALIBRATED` |
| **Surviving H5 LLMs Pooled** | `p_rev1` | `240` | **`59.6%`** | `40.0%` | `40.8%` | **`0.352`** | **`0.364`** | **`0.524`** | **`0.608`** | **`0.0%`** | **`9.2%`** | `OBSERVED_MISCALIBRATED` |

### 2.2 Reliability-by-Confidence-Bucket Curves

#### Surviving H5 LLMs Pooled (`code`, `n = 240`)

| Confidence Bucket | `n` | Correct | Empirical Acc | Wilson 95% CI | FA | FR | ECE Contrib | Sufficient `n` (`>= 20`) |
|---|---:|---:|---:|---|---:|---:|---:|---|
| `0.90` | `29` | `17` | `58.62%` | `[0.4074, 0.7449]` | `1` | `11` | `0.0379` | Yes |
| `0.95` | `194` | `113` | `58.25%` | `[0.5121, 0.6496]` | `43` | `38` | `0.2970` | Yes |
| `1.00` | `17` | `13` | `76.47%` | `[0.5274, 0.9044]` | `4` | `0` | `0.0167` | **No** (`INSUFFICIENT_N`) |

- **Isotonic PAVA fit**: `[0.5830, 0.5830, 0.7647]` (max deviation `0.0032`, `1` monotonicity violation between `0.90` and `0.95`).

#### All H4/H5 LLM Runs 10-Bin Curve (`code`, `n = 434`, incl. historical GLM-5.2)

| Equal-Width Bin | `n` | Correct | Empirical Acc | Wilson 95% CI | Sufficient `n` (`>= 20`) |
|---|---:|---:|---:|---|---|
| `[0.70, 0.80)` | `5` | `2` | `40.00%` | `[0.1176, 0.7693]` | **No** (`INSUFFICIENT_N`) |
| `[0.80, 0.90)` | `48` | `36` | `75.00%` | `[0.6122, 0.8508]` | Yes |
| `[0.90, 1.00]` | `381` | `232` | `60.89%` | `[0.5591, 0.6566]` | Yes |

*Key finding*: Confidence `[0.90, 1.00]` is **worse calibrated and less accurate** (`60.89%`) than `[0.80, 0.90)` (`75.00%`), directly confirming why uncalibrated self-reported confidence cannot gate `auto_accept` and why `RCP-CONTROL-TWO-REGIME-1` mandates `no_cot_logprob` calibration.

#### Legacy Orchestrator Ledger (`review_ledger.sqlite`)

- `813` rows (`architect_general` `plan_review`), `0` rows with `domain`, `0` rows with `gold_label`, `154` rows with `confidence = 0.0`, `659` rows with `confidence = None`. Recorded as `LEGACY_UNLABELED_PLAN_REVIEW_TELEMETRY` (unusable for confidence calibration).

---

## 3. Per-Domain Threshold Policy Specification

| Domain | Policy Status | `n_cal` | `auto_accept_threshold` | `escalate_below_threshold` | `audit_band` | Objective / Human Gate |
|---|---|---:|---:|---:|---|---|
| `code` | `OBSERVED_MISCALIBRATED_FAIL_CLOSED` | `240` | **`None` (disabled)** | `0.90` | `[0.90, 1.00]` | Required (`A0` / `HG-4`) |
| `chat` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `general` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `hotpotqa` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `instruction_precision` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `math` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `simpleqa` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |
| `thinking` | `CALIBRATION_PENDING_POST_RELAUNCH` | `0` | **`None` (disabled)** | `0.95` | `[0.95, 1.00]` | Required (`A0` / `HG-4`) |

### Strict Decision Priority & Override Invariance

Every review decision evaluated through `evaluate_threshold_decision()` obeys strict fail-closed precedence:

1. **`HG-3` Protected Actions** (`deploy`, `baseline_change`, `measurement_adjacent_edits`, `protected_branch_merges`, `db_migrations`): **mandatory `ESCALATE` (`PROTECTED_ACTION_GATE`)**, overriding any confidence score including `1.00`.
2. **`HG-2` Conclusive Verifier Disagreement** (`approve` vs conclusive `fail` -> `fa_candidate`; `reject`/`reject_to_empty`/`request_changes` vs conclusive `pass` -> `fr_candidate`): **mandatory `ESCALATE` (`VERIFIER_DISAGREEMENT_CONCLUSIVE`)**, overriding any threshold band. Inconclusive verifier conflicts stay with the reviewer policy.
3. **Non-Terminal / Parse Failure** (`parse_failure`, `escalate`, `abstain`): **mandatory `ESCALATE`**.
4. **Below Confidence Floor** (`confidence < escalate_below_threshold`): **`ESCALATE` (`BELOW_CONFIDENCE_ESCALATION_FLOOR`)**.
5. **Uncalibrated / Fail-Closed Domain** (`auto_accept_threshold is None`): **`AUDIT_OR_REQUIRE_VERIFIER`** (never unverified auto-accept).
6. **Calibrated Domain** (`status == CALIBRATED_ACTIVE`): `confidence >= auto_accept_threshold` -> `AUTO_ACCEPT`; `[escalate_below_threshold, auto_accept_threshold)` -> `AUDIT_BAND`.

---

## 4. Post-Relaunch Re-Calibration Contract (`intake-1502` & `RCP-CONTROL-TWO-REGIME-1`)

Before any domain may transition from `CALIBRATION_PENDING_POST_RELAUNCH` or `OBSERVED_MISCALIBRATED_FAIL_CLOSED` to `CALIBRATED_ACTIVE`:

1. **Scoring head**: Capture **`no_cot_logprob`** token-probability scores alongside `with_cot` in `patch_decision_review` (author justifications stripped per `rcp_two_regime_monitor.py`); reject heads exhibiting CoT calibration collapse.
2. **Held-out calibration split (`intake-1502`)**: Fit temperature scaling strictly on a **disjoint held-out source/suite split** (`validate_held_out_calibration_split` forbids overlapping `candidate_id` or `source_group`).
3. **No-sharpening invariant (`intake-1502`)**: Temperature $T$ MUST satisfy **$T \ge 1.0$** (`fit_temperature_no_sharpening` refuses $T < 1.0$, preventing the Laya $T=0.1006$ held-out ECE collapse).
4. **Statistical sufficiency & ROC gates**:
   - Minimum domain sample `min_domain_n >= 30`, minimum bucket sample `min_bucket_n >= 20` (`INSUFFICIENT_N` fail-closed otherwise).
   - Suffix of populated upper buckets must clear **Wilson 95% lower bound `>= 0.85`**, bucket **`FA_rate <= 0.05`**, and global **`ECE <= 0.15`**, with **`TPR@1%FPR`** and **`TPR@5%FPR`** logged under `P-REV-1` (`RC-6a`).
