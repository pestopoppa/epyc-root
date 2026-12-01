# Skipped and Reused Call Evidence Contract (UFH-TE-3)

Contract codifying **UFH-TE-3** from
[harness-program.md](../../handoffs/active/harness-program.md#track-research-intake-harness-inference-2026-11-06)
(rule authored 2026-11-07 under `operator-adhoc-ops-20261105`).
This document defines the admissible evidence classes, statistical claim rules,
structured JSON receipt schema (`epyc.skipped_call_evidence.v1`), and handoff
markdown citation grammar enforced by
[check_skip_evidence_classes.py](../../scripts/checks/check_skip_evidence_classes.py).

## 1. Scope

This contract governs any handoff prose sentence, evaluation report, or
machine-readable receipt claiming that a model call, prefill, step, evaluation,
or inference computation was **skipped**, **safely skipped**, **cache-skipped**,
or **reused** without full fresh execution.

It does not apply to test-runner summary counts (for example, `0 skipped` in
pytest output) or historical dataset cohort reuse that makes no claim about
skipping an execution step.

## 2. Admissible Evidence Classes

Every skipped or reused call claim MUST declare **exactly one** of the following
three mutually exclusive evidence classes:

| Class | Meaning | Required backing | Permitted authority |
|---|---|---|---|
| `identity-receipt` | The call was actually executed or matched by exact cryptographic input, prompt, model, and build identity to a bound, immutable execution receipt. | `receipt_sha256`, `input_digest`, `artifact_path` | Authoritative per-call identity match; does not license un-audited population statistics. |
| `rate-tau-audited` | A documented fraction `tau` (`0 < tau <= 1`) of skipped or reused calls were independently recomputed and scored against fresh execution. | Explicit audited denominator (`audited_n / total_skips`, e.g. `n=50/500`), `tau`, `divergence_count` | Authoritative only within the reported audited denominator and measured divergence/bound. |
| `none` | Explicit declaration that no execution receipt and no audited recomputation sample back the skip or reuse. | Explicit declaration (`[skip-class: none]`) | Descriptive/unverified only. **Forbidden** from carrying pass, quality, safety, or statistical equivalence authority. |

### Mutual Exclusivity

A single claim MUST NOT omit its evidence class and MUST NOT mix multiple
conflicting classes (for example, claiming both `identity-receipt` and
`rate-tau-audited` for the same skip population).

## 3. Prohibition on Un-Audited Statistical and Safety Language

1. **No statistical language without an audited denominator:** Claims using
   statistical or equivalence language (`%`, `percent`, `CI`, `confidence interval`,
   `p-value`, `p < ...`, `median`, `mean`, `rate`, `statistically equivalent`,
   `equivalent`, `zero regressions`, `zero error`) on skipped or reused calls MUST
   supply an explicit audited denominator (`n=20/200`, `20/200`,
   `audited_n=20, total_skips=200`, or `denominator=200`). Reporting `tau=0.10`
   alone without the denominator count is insufficient.
2. **No safety or statistical claims under `none`:** A claim tagged `none` MUST
   NOT assert `"safely skipped"`, `"safe"`, statistical equivalence, pass/parity
   status, or error/regression percentages.
3. **No population extrapolation under `identity-receipt`:** An
   `identity-receipt` proves exact per-call identity binding; any population-level
   rate or percentage claim still requires an explicit audited denominator.

## 4. JSON Receipt Schema (`epyc.skipped_call_evidence.v1`)

Structured receipts recording skipped or reused call evidence MUST conform to
`epyc.skipped_call_evidence.v1` and fail closed on missing, boolean-typed
numeric, out-of-range, or contradictory fields.

### Common Required Fields

- `schema`: literal string `"epyc.skipped_call_evidence.v1"`
- `evidence_class`: one of `"identity-receipt"`, `"rate-tau-audited"`, `"none"`
- `claim_summary`: non-empty string describing the skipped or reused scope

### Class-Specific Requirements

- **`identity-receipt`**:
  - `receipt_sha256`: 64-character lowercase hexadecimal SHA-256 digest
  - `input_digest`: non-empty digest string (for example `sha256:<hex>`) with no whitespace
  - `artifact_path`: non-empty path string pointing to the immutable execution receipt
- **`rate-tau-audited`**:
  - `audited_n`: integer `>= 1` (booleans rejected)
  - `total_skips`: integer `>= audited_n` (booleans rejected)
  - `tau`: finite float in `(0.0, 1.0]` matching `audited_n / total_skips` within `1e-4`
  - `divergence_count`: integer with `0 <= divergence_count <= audited_n`
- **`none`**:
  - `authoritative_claim`: if present, MUST be `false`
  - `claim_summary` (and any optional `verdict`/`notes` fields) MUST NOT contain
    statistical percentages, significance bounds, equivalence assertions, or
    `"safely skipped"` / `"safe"` claims

```json
{
  "schema": "epyc.skipped_call_evidence.v1",
  "evidence_class": "rate-tau-audited",
  "claim_summary": "Prefix KV reuse across batch verification calls",
  "audited_n": 50,
  "total_skips": 500,
  "tau": 0.1,
  "divergence_count": 0
}
```

## 5. Handoff Markdown Citation Grammar

Handoff sentences that claim a skipped or reused call MUST either include a
bracketed tag or name the canonical class inline:

- Bracketed form (preferred):
  - `[skip-class: identity-receipt]`
  - `[skip-class: rate-tau-audited (n=50/500)]`
  - `[skip-class: none]`
- Inline canonical form:
  - `Prefill call reused via exact prompt/model digest (identity-receipt).`
  - `Cache-skipped 500 decode steps under rate-tau-audited (n=50/500, 0 divergences).`
  - `Prefill step skipped without recomputation [skip-class: none].`

Note: A bare English word `"none"` (for example, `"none of the outputs failed"`)
does NOT declare evidence class `none`; use `[skip-class: none]` or
`class: none`.

## 6. Automated Enforcement

[check_skip_evidence_classes.py](../../scripts/checks/check_skip_evidence_classes.py)
enforces this contract on markdown prose and JSON receipts with four finding
codes:

| Code | Trigger |
|---|---|
| `MISSING_EVIDENCE_CLASS` | Sentence claims a skipped or reused call without naming one of `identity-receipt`, `rate-tau-audited`, or `none`. |
| `MULTIPLE_EVIDENCE_CLASSES` | Sentence cites more than one admissible evidence class for a single claim. |
| `STATISTICAL_WITHOUT_DENOMINATOR` | Sentence cites `rate-tau-audited` or statistical/safety language on a skip/reuse claim without an explicit audited denominator. |
| `STATISTICAL_UNDER_NONE` | Sentence declares class `none` while asserting statistical equivalence, safety, or percentages. |
