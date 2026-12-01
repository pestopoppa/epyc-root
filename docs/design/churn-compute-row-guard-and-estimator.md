# Churn Compute-Row Guard & Calibrated `estimate_s` Estimator

**Status:** Implemented offline in `scripts/handoffs/` (D9-clean; `scripts/coordination/**` unmodified pending operator `D9-ack`)  
**Handoff Boxes:** `handoffs/active/churn-pipeline.md:40-41` (RTG-100)  
**Date:** 2026-12-01  
**Code:**
- [compute_row_guard.py](../../scripts/handoffs/compute_row_guard.py)
- [row_duration_estimator.py](../../scripts/handoffs/row_duration_estimator.py)
- [test_churn_compute_guard_and_estimator.py](../../tests/checks/test_churn_compute_guard_and_estimator.py)

---

## 1. Problem Statement

Two operational defects remained open in `handoffs/active/churn-pipeline.md`:

1. **Non-inference payloads published as compute rows (`L40`):** Repo indexers (`gitnexus analyze` holding all 96 cores), test/lint suites (`pytest`, `ruff`, `mypy`), handoff/intake validators (`index_state.py`, `validate_intake`), code searches (`rg`/`grep`), static analysis, doc/index generators, and git/disk audits have historically been submitted as compute rows (`kind=compute`) on inference regions (`whole-host`, `q0`..`q3`, `gpu`). Existing `publish_row.py` only regex-matched `gitnexus analyze` and relied on handoff box prose tags.
2. **Row `estimate_s` vastly overstated (`L41`):** Commit `eeb1a40b3` bounded admission overbooking via `book_s = clamp(estimate_s * 0.75, min_window_s, window_s)`, but did not fix the underlying `estimate_s` generator. Flat `3600s` / `7200s` guesses still caused `5.07x` median (and `54.0x` p90) `book_s / actual` overbooking across historical rows, starving backfill and stalling drains.

---

## 2. Deliverable 1 — Compute-Row Payload Classification Guard (`compute_row_guard.py`)

Pure, static, fail-closed classifier and CLI (`python3 scripts/handoffs/compute_row_guard.py --check-row <json|yaml> [--check-pool <yaml>] [--json]`).

### Classification Rules

1. **Shell-aware segment parsing:** Strips `#` comments and line continuations, splits chained commands (`&&`, `||`, `;`, `|`, newlines), peels env assignments and wrappers (`env`, `numactl`, `taskset`, `nice`, `ionice`, `timeout`, `stdbuf`, `time`, `exec`), and unpacks `python3 -m <mod>` / `bash -c "..."` invocations as well as launcher `.sh` files referenced by `row["launcher"]`.
2. **Fail-closed non-inference rejection (`NON_INFERENCE_PAYLOAD_ON_COMPUTE_REGION`):**
   Catches and routes to `class: "non-inference"`, `admitted: false` whenever targeted at an inference compute region (`gpu`, `gpu-q*`, `q0`..`q3`, `half`, `half-cpu`, `whole-host`, `host`, `mi210*`, `rocm*`, or explicit CPU core ranges):
   - `gitnexus` (`gitnexus analyze`, `gitnexus-analyze.sh`)
   - `pytest` (`pytest`, `py.test`, `python3 -m pytest`)
   - `ruff`, `mypy`
   - `index_state.py`, `validate_intake` (`.py`/`.sh`)
   - `rg` / `ripgrep` / `grep` / `egrep` / `fgrep` / `ag` / `ack` (standalone search; downstream pipe filters like `llama-bench ... | grep pp512` are permitted when paired with a genuine inference upstream)
   - Static analysis (`flake8`, `pylint`, `black`, `isort`, `clang-tidy`, `cppcheck`, `bandit`, `pyright`, `semgrep`, `vulture`, `shellcheck`)
   - Doc/index generation (`build_handoff_timeline.py`, `index_regen.py`, `box_index.py`, `handoff_compact.py`, `task_lint.py`, `cleanup_brief_accept_cd.py`, `mkdocs`, `sphinx-build`)
   - Pure git/disk audits (`git log|status|diff|grep|ls-tree|show`, `du`, `df`, `ncdu`, `find`, `disk_janitor`)
3. **Genuine inference & kernel admission (`ADMITTED_COMPUTE_ROW`):**
   Admits `llama-server`, `llama-bench`, `llama-perplexity`, `llama-completion`, `llama-cli`, `llama-quantize`, `llama-imatrix`, `test-backend-ops`, `rocprofv3`/`rocprof`, `whisper-server`/`whisper-cli`/`whisper-bench`, and `tts-server`/`qwentts-server`/`qwentts-cli`.
4. **Build lanes (`cmake`, `hipcc`, `ninja`, `make`, `ctest`):**
   Admitted (`workload_class: "build_hip"`) **only** when an explicit bounded build-core pin is present (`taskset -c 16-23`, `numactl --cpunodebind/--physcpubind`, or bounded `cpu_cores`/`region` not spanning `0-95`/`whole-host`). Unpinned whole-host builds fail closed with `UNPINNED_BUILD_ON_COMPUTE_REGION`.
5. **Unknown commands:** Fail closed (`UNKNOWN_PAYLOAD_FAIL_CLOSED`, `class: "unknown"`, `admitted: false`).

### Pool Verification (`gap-filler-pool.yaml`)

Checked across all `8` rows in `docs/guides/agent-workflows/gap-filler-pool.yaml`: **`8/8` admitted (`0` false positives)** covering `llamabench`, `ppl`, and `abba_served` across `q1`, `q2+q3`, `gpu-q1`, and `gpu`.

---

## 3. Deliverable 2 — Calibrated Row `estimate_s` Estimator (`row_duration_estimator.py`)

### Observed Historical Overestimation (Read-Only Measurement)

Measured directly from files on disk:

| Corpus | `n` | Legacy `est / actual` median | Legacy `est / actual` p90 | Legacy `est / actual` mean | Legacy `book_s / actual` median | Legacy MAE (s) | Calibrated `est / actual` median | Calibrated `est / actual` p90 | Calibrated MAE (s) | MAE Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `/mnt/raid0/llm/tmp/compute-flags` (`grants/*.ended` + `ready/*.json`) | 1,646 (`book_s`: 871) | `10.233x` | `100.0x` | `68.854x` | `5.068x` (`p90: 54.0x`) | `4,518.05` (`flat 3600s`: `3,208.19`) | `1.825x` | `96.0x` | `1,285.03` | `3.516x` vs stated / `2.497x` vs `3600s` |
| `repos/epyc-inference-research/data/c26-campaign-20261130` | 21 extracted receipt records | `16.863x` (vs `3600s` flat) | `126.805x` | `39.767x` | — | `3,244.03` | `2.307x` | `4.214x` | `838.99` | `3.867x` vs `3600s` flat (`80.95%` coverage) |

Key per-workload breakdown in `compute-flags` (`n = 1,646`):
- `build_hip` (`n=166`): actual `p50=136.0s`, `p90=371.0s`; legacy `est/actual` median `31.442x` → calibrated `p50=150s`, `p90=398s`, `est_s=458s`.
- `tbo` (`n=83`): actual `p50=1,033.0s`; legacy `est/actual` median `5.290x` → calibrated `est/actual` median `1.092x`.
- `abba_served` (`n=98`): actual `p50=495.5s`; legacy `est/actual` median `3.991x` → calibrated `est/actual` median `1.924x`.
- `llamabench` (`n=1,230`): actual `p50=307.0s`; legacy `est/actual` median `9.648x` → calibrated `est/actual` median `1.698x`.
- `non_inference` (`n=19`): actual `p50=1,116.0s`; legacy `est/actual` median `3.659x` → routed to `0s` owner turn.

### Calibration Table (`WORKLOAD_PRIORS` & Scale Factors)

Reference anchor (`model_scale = 1.00`, `region_scale = 1.00`): `~27B` dense model on `48T` CPU half (`q2+q3`).

- **Workload Priors:**
  - `ppl`: `base_p50_s = 62.0` (16c reference; scales by `0.4 + 0.6 * (chunks / 16)`), `spread_p90 = 1.75`, `headroom = 1.15`
  - `llamabench`: `base_p50_s = 280.0`, `spread_p90 = 1.75`, `headroom = 1.15`
  - `tbo`: `base_p50_s = 560.0` (`ops=3` reference; scales by `0.35 + 0.65 * (ops / 3)` with dampened model factor `0.75 + 0.25 * model_scale`), `spread_p90 = 1.85`, `headroom = 1.15`
  - `abba_served`: `overhead_s = 60.0 + reps * 135.0 * model_scale * region_scale`, `spread_p90 = 1.70`, `headroom = 1.15`
  - `build_hip`: `base_p50_s = 150.0`, `spread_p90 = 2.65`, `headroom = 1.15`
  - `non_inference`: `p50_s = p90_s = est_s = book_s = 0`, `overestimation_guard_applied = True`
- **Model Buckets:** `tiny_le4b` (`0.55x`), `small_le14b` (`1.15x` for recurrent Ink2/DSpark), `medium_moe_35b_a3b` (`0.90x`), `medium_dense_32b` (`1.00x`), `large_moe_80b` (`1.45x`), `xlarge_gt120b` (`2.40x`).
- **Region Scales:** `gpu` (`0.85x`), `gpu_quarter` (`0.90x`), `cpu_host` (`0.90x`), `cpu_half` (`1.00x`), `cpu_quarter` (`1.35x`).
- **Safety & Overestimation Guard:**
  - `p90_s = ceil(p50_s * spread_p90)` (`p90_s >= p50_s`)
  - `est_s = min(14400, ceil(p90_s * headroom))`
  - `book_s = max(p90_s, ceil(est_s * 0.92))` (preserves `p90` safety margin while eliminating `3x–10x` overbooking)
  - Sets `overestimation_guard_applied = True` when `non_inference`, when raw uncalibrated estimate exceeds `14,400s`, or when caller-supplied `legacy_estimate_s > 1.5 * est_s`.
  - Monotonicity guaranteed for any `(model, region)`: `16c PPL < 3-ABBA < 4-ABBA`.

---

## 4. D9-Ready Wiring Snippet for `scripts/coordination/rowflow/publish_row.py`

> **Note:** `scripts/coordination/**` was intentionally **not** modified in this task (`D9` hook boundary). Apply the snippet below under an explicit `D9-ack`:

```python
# In scripts/coordination/rowflow/publish_row.py (D9-ready; do not apply without D9-ack)
from pathlib import Path
import sys

_HANDOFFS_DIR = Path(__file__).resolve().parents[2] / "handoffs"
if str(_HANDOFFS_DIR) not in sys.path:
    sys.path.insert(0, str(_HANDOFFS_DIR))

from compute_row_guard import classify_row  # noqa: E402
from row_duration_estimator import estimate_row_duration_s  # noqa: E402


def apply_rtg100_compute_and_estimate_guards(spec: dict) -> None:
    """Enforce RTG-100 compute payload classification and calibrated estimate_s."""
    if str(spec.get("kind") or "compute") == "compute":
        decision = classify_row(spec)
        if not decision.admitted:
            raise rf.Refused(f"{decision.code}: {decision.reason}")

        workload = decision.workload_class or "llamabench"
        cal = estimate_row_duration_s(
            workload,
            model=spec.get("model"),
            region=str(spec.get("regions") or spec.get("region") or ""),
            legacy_estimate_s=spec.get("estimate_s"),
        )
        if cal["overestimation_guard_applied"] and spec.get("estimate_s"):
            _warn(
                spec,
                f"estimate-overstated: legacy estimate_s={spec['estimate_s']}s "
                f"({cal['reduction_factor']}x calibrated {cal['est_s']}s); "
                f"clamping to calibrated est_s={cal['est_s']}s / book_s={cal['book_s']}s",
            )
            spec["estimate_s"] = cal["est_s"]
            spec["book_s"] = cal["book_s"]
            spec.setdefault("estimate_basis", cal["basis"])
```
