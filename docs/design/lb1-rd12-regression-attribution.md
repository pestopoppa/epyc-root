# LB-1: RD-12 Replay Regression Attribution

- **Status**: Complete (pure offline analysis, zero live inference, zero orchestrator edits)
- **Handoff Target**: `LB-1` (`handoffs/active/reviewer-control-plane.md:147-150`)
- **Analyzer**: [`lb1_rd12_regression_attribution.py`](file:///workspace/repos/epyc-inference-research/scripts/eval/lb1_rd12_regression_attribution.py)
- **Unit Tests**: [`test_lb1_and_hg1_reviewer_policy.py`](file:///workspace/repos/epyc-inference-research/tests/test_lb1_and_hg1_reviewer_policy.py)
- **Durable Receipt**: [`LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json)
- **Measurement Grade**: Pre-`P-REV-1` / `P-AB-1` observation (`RC-6a` and paired `LB-4` task-rate A/B pending).

---

## 1. Executive Summary & Dominant Driver Ranking

The reviewer-plane latency regression manifests across **three distinct operational regimes**, each dominated by a different orthogonal factor in `prompt_count_ms + prompt_length_ms + architect_queue_ms == total_wall_ms`:

1. **RD-12 Isolated 50-Question Shadow Replay (`2026-08-25`, port 8096 dedicated single-slot server)** — **Plan-review prompt count dominates (`72.41%` primary / `61.00%` full-token sensitivity)**:
   - Deduplicated actual cost: `50` logical review invocations across `50` tasks (`20 chat`, `15 code`, `15 math`), totaling **`401,089.46 ms` (`401.09 s`)** vs `0.04165 ms` reviewer-OFF loop (`+401,089.42 ms` net regression; `8,021.79 ms/task`).
   - `architect_queue_ms` is negligible (`235.25 ms` total = `4.70 ms/call` Python wrapper overhead, `0.06%`) because RD-12 ran on a dedicated single-client `llama-server`.
   - `prompt_length_ms` is bounded (`110,434.62 ms` = `27.53%` above `QUICK_REVIEW_PROMPT` `60 in / 12 out` floor, or `156,203.85 ms` = `38.94%` under zero-token-floor sensitivity) across `9,610` server prompt tokens (`192.20/call`) and `2,109` completion tokens (`42.18/call`).
   - `prompt_count_ms` accounts for **`290,419.60 ms` (`72.41%`)** (or `244,650.37 ms` / `61.00%` sensitivity): calling the heavyweight architect synchronously on **100% (`50/50`)** of tasks at `~8.02 s/call` is the primary cost on the isolated RD-12 baseline.
2. **Live Shared-Slot Orchestrator (`events.sqlite` Aug 28 & `serving_calls.jsonl` `architect_general`)** — **Architect queueing & region-lock contention dominates (`97.03%–99.62%`)**:
   - In `events.sqlite` `2026-08-28` (`n=59` live `plan_review` rows), prompt sizes are nearly identical to RD-12 (`156.3` tokens in, `32.9` tokens out), yet median latency explodes to **`181,654.4 ms`** (mean **`151,545.6 ms`**) because `52/59` (`88.1%`) wait behind the `~180 s` region-admission / architect slot lock (`99.62%` queue wait vs `~1.87 s` uncontended `Aug 03-10` median).
   - Confirmed independently in `logs/serving_calls/serving_calls.jsonl` (`architect_general`, `n=12`): `6` uncontended calls average `5,260.2 ms` (`5,205.8 ms` server inference + `54.4 ms` wrapper), while `6` calls fail on `118.5–180.1 s` `CpuRegionLockTimeout` / `lock_unavailable` waits (`97.03%` queue/lock share).
3. **Long-Context `architect_critic` Candidate Review (`serving_calls.jsonl`)** — **Prompt length dominates (`82.86%`)**:
   - When uncondensed review packages reach `5,086–24,333` prompt tokens (`n=4` of `11`), server prefill+decode jumps to `15.3–94.7 s/call` (`82.86%` of `222.28 s` total wall across the `11` calls), whereas condensed `15–178` token calls finish in `0.51–1.32 s`.
4. **Historical `2026-07-16` EvalTower Regression (`frontier_replay_{996,1003}_20260716*.json`)** — **Contaminated `plan_review=True` call count + reroute errors**:
   - Trial `1403` failed to revert `plan_review=True`, leaving ~`68` backend calls per `50q` replay (`+18` auxiliary calls, `11–17` `plan_review` prompts + `2–5` reroutes), halving throughput (`69.21 -> 34.76 t/s` on trial 996; `68.36 -> 35.31 t/s` on trial 1003) and adding `~295–298 s` implied wall overhead per `50q`.

---

## 2. Critical Telemetry Audit: RD-12 2× Double-Counting Defect

Inspecting [`review_replay_rd12.sqlite`](file:///workspace/repos/epyc-orchestrator/data/trace/review_replay_rd12.sqlite) alongside [`review_replay_report_shadow.json`](file:///workspace/repos/epyc-orchestrator/data/trace/review_replay_report_shadow.json) and [`review_replay_report_delta.json`](file:///workspace/repos/epyc-orchestrator/data/trace/review_replay_report_delta.json) reveals an exact **2.000× accounting inflation** in `src/trace/coverage.py::aggregate_decision_metrics`:

| Metric | Raw `decision_metrics` (`n=137` rows) | Deduplicated Actual (`n=50` calls) | Server Usage (`usage_log`, `n=50`) | Ratio (Raw / Dedup) |
|---|---:|---:|---:|---:|
| Event / Call Count | `137` (`50` + `37` + `50`) | `50` logical calls | `50` HTTP calls | `2.74×` rows / `2.00×` timed |
| Latency Sum (`ms`) | `801,708.43` | `400,854.21` (LLM) / `401,089.46` (wall) | — | **`2.000×`** |
| Prompt Tokens (`tokens_in`) | `16,692` | `8,346` (char/4 est.) | `9,610` (`192.20/call`) | **`2.000×`** |
| Output Tokens (`tokens_out`) | `3,826` | `1,913` (char/4 est.) | `2,109` (`42.18/call`) | **`2.000×`** |

**Root cause**: `review_replay_50.py` calls `svc.review_candidate(...)` (emitting `50` `review_decision` rows with `mode="review_candidate"`, carrying `latency_ms` and `tokens`) and then calls `svc.shadow_decide(...)` with those mirrored metrics (emitting `37` zero-cost `mode="warn_only_downgrade"` rows plus `50` `mode="shadow_decide"` rows carrying the **identical** `latency_ms` and `tokens`). `aggregate_decision_metrics` sums all `category == "review_decision"` rows without filtering on `mode == "review_candidate"`, doubling total latency and token sums.

---

## 3. Orthogonal 3-Component Attribution Table

All decompositions satisfy `prompt_count_ms + prompt_length_ms + architect_queue_ms == total_wall_ms` (`additivity_error_ms <= 1e-10`).

| Cohort / Regime | Calls (`N`) | Total Wall (`ms`) | Mean / Median / p95 (`ms`) | `prompt_count` (`ms` / `%`) | `prompt_length` (`ms` / `%`) | `architect_queue` (`ms` / `%`) | Dominant Driver |
|---|---:|---:|---:|---:|---:|---:|---|
| **RD-12 Isolated Replay (Primary)** | `50` | `401,089.5` | `8,021.8` / `8,014.3` / `8,963.8` | **`290,419.6` (`72.4%`)** | `110,434.6` (`27.5%`) | `235.2` (`0.1%`) | **Prompt Count** |
| **RD-12 Sensitivity (`min_tok=0`)** | `50` | `401,089.5` | `8,021.8` / `8,014.3` / `8,963.8` | **`244,650.4` (`61.0%`)** | `156,203.8` (`38.9%`) | `235.2` (`0.1%`) | **Prompt Count** |
| `events.sqlite` Aug 03–10 (pre-RD12) | `933` | `2,615,724.1` | `2,803.6` / `1,870.4` / `3,280.6` | **`1,017,467.8` (`38.9%`)** | `639,356.5` (`24.4%`)* | `958,899.8` (`36.7%`) | **Count / Queue Tail** |
| `events.sqlite` Aug 28 (post-RD12) | `59` | `8,941,192.0` | `151,545.6` / `181,654.4` / `182,174.7` | `107.3` (`0.0%`) | `33,876.9` (`0.4%`) | **`8,907,207.8` (`99.6%`)** | **Architect Queueing** |
| `serving_calls` `architect_general` | `12` | `1,050,386.2` | `87,532.2` / `92,502.3` / `180,123.7` | `4,586.6` (`0.4%`) | `26,647.9` (`2.5%`) | **`1,019,151.7` (`97.0%`)** | **Architect Queueing** |
| `serving_calls` `architect_critic` | `11` | `222,283.8` | `20,207.6` / `1,637.3` / `107,178.7` | `19,934.7` (`9.0%`) | **`184,182.9` (`82.9%`)** | `18,166.2` (`8.2%`) | **Prompt Length** |

*\*Note on `events.sqlite` Aug 03–10*: Pre-RD-12 rows did not record `tokens_in` (`0` logged), only `tokens_out` (mean `25.7`), so `prompt_length` reflects output decode excess only; `0.75%` (`7/933`) of calls hit `60–90 s` tail waits driving `36.7%` of total wall.

### Provenance Distinction (`Measured` vs `Modeled`)

- **Directly measured**:
  - RD-12 per-question `latency_ms`, `wall_ms`, `tokens_in`, `tokens_out`, `server_usage.{prompt_tokens, completion_tokens}`, and OFF baseline `0.04165 ms` (`review_replay_report_{shadow,off,delta}.json`, `review_replay_rd12.sqlite`).
  - `serving_calls.jsonl` server `prompt_ms`, `predicted_ms`, `prompt_n`, `predicted_n`, `wall_ms`, and `CpuRegionLockTimeout` errors.
  - `events.sqlite` per-event `latency_ms` and post-RD-12 `tokens`.
- **Modeled / parameterized**:
  - Splitting RD-12 uncontended `service_ms` into `prompt_length` vs `prompt_count` uses `LB-2` architect rates (`prefill_tps = 200.0`, `decode_tps = 19.5`) above `QUICK_REVIEW_PROMPT` (`60` in / `12` out), cross-checked with a zero-token-floor sensitivity bound (`61.0%` count vs `72.4%` primary).
  - Queueing in `events.sqlite` (which lacks server `prompt_ms`/`predicted_ms`) is bounded above the uncontended `Aug 03-10` median floor (`1,870.4 ms` scaled by excess tokens).

---

## 4. Remediation Mapping (`LB-3`, Prompt Compression, Queue Isolation)

| Root Driver | Observed Share | Implemented / Recommended Remediation | Expected / Modeled Impact |
|---|---|---|---|
| **Plan-review prompt count** (100% unsampled invocation) | `72.4%` in RD-12 | **LB-3** deterministic `k%` sampling (`review_sample_rate=0.25`, never drops critical/`HG-3`), `complexity >= COMPLEX` gating (`RD-10b`), `reminder_cadence=5` (`RD-9`), `decision_cache_enabled=true` | Deterministic counterfactual on RD-12 (`sample_rate=0.25`, `seed=0`): retains `10/50` calls (`-80%` count), **`-79.88%` wall** (`401.09 s -> 80.69 s`) |
| **Prompt length / prefill-decode** (`192 -> 24,333` tokens) | `27.5%` in RD-12; **`82.9%`** in `architect_critic` | **LB-3** `quick_mode_tiering_enabled=true` (`QUICK_REVIEW_PROMPT` ≤60 in / ≤16 out) + `condense_output` (`head 60% + tail 40%`) + `max_review_tokens` cap | Combining `sample_rate=0.25` + `quick_mode` on RD-12 cuts wall **`-84.86%`** (`401.09 s -> 60.71 s`) and caps `24k`-token prefill bursts |
| **Architect queueing / region-lock stalls** (`180 s` waits) | **`97.0%–99.6%`** in shared-slot live runs | Dedicated MI210-resident `architect_critic` (:8083) isolation + non-blocking fast-fail admission budget for review turns (`_REVIEW_TIMEOUT`) | Eliminates `118–180 s` `CpuRegionLockTimeout` tail (`~149 s/call` queue wait in Aug 28 cohort) |
| **Telemetry double-counting** (`2.000×` inflation) | `2.000×` in `aggregate_decision_metrics` | Deduplicate `aggregate_decision_metrics` on `mode == "review_candidate"` (or `shadow_decide` only, never both) before `LB-4` / `LB-6` reporting | Prevents `2×` overstated reviewer latency/token cost in `LB-6` gate evaluation |

---

## 5. Source Artifact Checksums

- `review_replay_50.json`: `/workspace/repos/epyc-orchestrator/data/trace/review_replay_50.json`
- `review_replay_report_shadow.json`: `/workspace/repos/epyc-orchestrator/data/trace/review_replay_report_shadow.json`
- `review_replay_report_off.json`: `/workspace/repos/epyc-orchestrator/data/trace/review_replay_report_off.json`
- `review_replay_report_delta.json`: `/workspace/repos/epyc-orchestrator/data/trace/review_replay_report_delta.json`
- `review_replay_rd12.sqlite`: `/workspace/repos/epyc-orchestrator/data/trace/review_replay_rd12.sqlite`
- `events.sqlite`: `/workspace/repos/epyc-orchestrator/data/trace/events.sqlite`
- `serving_calls.jsonl`: `/workspace/repos/epyc-orchestrator/logs/serving_calls/serving_calls.jsonl`
- `frontier_replay_996_20260716T001046Z.json`: `/workspace/repos/epyc-orchestrator/orchestration/reports/frontier_replay_996_20260716T001046Z.json`
- `frontier_replay_1003_20260715T235917Z.json`: `/workspace/repos/epyc-orchestrator/orchestration/reports/frontier_replay_1003_20260715T235917Z.json`

*(Exact SHA-256 digests for all artifacts are recorded in [`LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json`](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/LB1-HG1-REVIEWER-ATTRIBUTION-AND-POLICY.json).)*
