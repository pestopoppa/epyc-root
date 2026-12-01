# CAF Burn & Over-Preparation Operational Audit (2026-12-01)

**Scope:** Offline operational-analytics closure for [`handoffs/active/churn-pipeline.md`](../../handoffs/active/churn-pipeline.md) lines 32 (`CAF burn measurement`) and 36 (`Sessions over-prepare instead of publishing`).
**Analyzer:** `scripts/analysis/caf_burn_and_overprepare_audit.py`
**Tests:** `tests/checks/test_caf_burn_and_overprepare_audit.py`
**Durable Receipt:** `repos/epyc-inference-research/data/c26-campaign-20261130/CAF-BURN-AND-OVERPREPARE-AUDIT.json`
**Constraints:** Zero live inference, zero edits to `scripts/coordination/**`, zero edits to `repos/epyc-orchestrator/`, zero edits to `handoffs/active/*-index.md`, zero raw transcript text emitted (aggregated token/count/ratio tables only).

---

## 1. Executive Summary

1. **CAF-1..7 Burn Delta (`churn-pipeline.md:32`):**
   - Across deduplicated Codex rollouts (`28,860` active + vault-archived JSONL files, cross-checked against `~/.codex/state_5.sqlite`), **total Codex tokens per completed task dropped from `46.19 M` (`564.7 k` uncached) pre-CAF to `10.06 M` (`141.3 k` uncached) immediately post-CAF in `v3` (`-78.21%`) and `3.50 M` (`68.6 k` uncached) under `token_guards` (`-92.43%`)** using exact `tokens_per_task.py` completion semantics (`TURN-END` ticks + `ready` publications + `.FILED` receipts).
   - Counting active non-bulk handoff git ticks (`<=25` ticks/commit on `handoffs/active|blocked`) to capture pre-dispatcher and post-dispatcher ticks gives **`26.97 M → 9.19 M` (`-65.92%`) in `post_caf_v3`** and **`2.63 M` (`-90.24%`) in `post_caf_tokenguards`** (combined active Codex post-CAF: **`5.38 M/task`, `-80.06%`**).
   - Post-`RATIFY-20261129-RESET` (`>= 2026-11-29T23:55:54Z`), Codex rollout spend dropped to **`0` tokens** (`op-token-dispatcher-restart` hold) while direct human/Claude work landed `200` active non-bulk handoff ticks.

2. **Over-Preparation vs Publishing (`churn-pipeline.md:36`):**
   - After excluding `35` cloned repo/sandbox directories under `/mnt/raid0/llm/tmp/` (which otherwise pollute scratch prep scans with historical checked-in files), **all 4 dispatcher-path preparation steps (`dispatcher_brief`, `dispatcher_state_md`, `dispatcher_awaiting`, `dispatcher_resume`) produced `0` published rows (`0.0%` conversion) across both 7-day evaluation windows (`2026-11-24..12-01` and `2026-11-22..29`)** while emitting `7,296` / `9,269` `ADMIT-REFUSED` events. All four are classified `CUT_HELD_BY_RESET_DIRECTIVE` under the ratified 2026-11-29 Reset Directive (`op-token-dispatcher-restart`).
   - Across 48h session windows, fleet-wide `published_rows / prep_artifacts` was **`0.4444`** (`24 / 54`, `2.25` prep/published) in the wall-now 48h window (`codex-ni-main` only), **`0.2711`** (`61 / 225`, `3.69` prep/published) at the `2026-11-29T23:55:54Z` reset boundary, and **`0.4043`** (`226 / 559`, `2.47` prep/published) at the `2026-11-25` active peak.
   - Among scratch prep steps, standalone `PREDECLARATION*.md` converted `0 / 3` (`0.0%`) in the `2026-11-18..25` 7-day peak window and `35 / 102` (`34.3%`) aged >7d, and is deprecated unless bound to an active row `spec.json` (`JUSTIFIED_IF_BOUND`). `spec.json` (`73.4–82.5%` 7d conversion) and `dryrun` (`80.1–87.3%`) remain mandatory rowflow contract/gate steps.

---

## 2. CAF-1..7 Burn Measurement (`churn-pipeline.md:32`)

### 2.1 CAF-1..7 Commit Boundary & `tokens_per_task.py` Limitations

CAF-1..7 landed on `2026-11-01` UTC across four commits:

| Items | SHA | Timestamp (UTC) | Scope |
|---|---|---|---|
| `CAF-1`, `CAF-6` | `244d3fb37` | `2026-11-01T21:55:35Z` | No-poll resume, no-op turn guard, run-end dedupe |
| `CAF-3` | `bcd7653b1` | `2026-11-01T22:06:11Z` | Per-slug state resume delta in `backlog_gen` / prompts |
| `CAF-2`, `CAF-5` | `dc570bf36` | `2026-11-01T22:10:43Z` | `churn/wrapup.py` and `churn/file_result.py` |
| `CAF-4`, `CAF-7` | `67eab64f4` | `2026-11-01T22:14:51Z` | `publish_row.py --repair` + spec lint + `GOAL-codex-gen.md` routing |

Running `scripts/coordination/churn/tokens_per_task.py` unmodified on `2026-12-01` returns empty (`{"per": {}, "top_turns": []}`) for CAF evaluation due to six structural gaps (documented rather than edited under the `D9` / `scripts/coordination/**` boundary):

1. **Single-day `day=today` lock:** `main()` has no `--day` or `--until` flag; on `2026-12-01` (post-reset), `~/.codex/sessions/2026/12/01/` has zero rollouts.
2. **7-day vault rotation:** `codex_retention_reaper.py` (`7167d05f8`) moves rollouts older than 7 days to `/mnt/raid0/llm/cloud-llm-vault/epyc/codex/`; scanning only `~/.codex/sessions/` omits ~95% of `2026-10-24..11-05` rollouts (`59/1,363` files on `11-01`, `43/2,619` on `11-02`).
3. **Manifest subdir & timestamp gap:** `completed()` only scans `ready/*.json` by `mtime >= since`, omitting `ready/*/*.json` (legacy rows) and `ready/.withdrawn/*.json`, and ignoring `published_at`.
4. **No `--until` upper bound:** `TURN-END`, `ready`, and `filing-done` scans bleed across era boundaries unless upper-bounded.
5. **Post-CAF lane attribution shift:** Lane worktrees (`worktrees/mains/h-<slug>`) landed in `0a6c2d1cf` (`2026-11-01T22:07Z`) mid-CAF rollout, so `pre_caf` rollouts are `99.97%` unattributed under lane-cwd rules. Fleet-wide totals are required for apples-to-apples before/after comparison.
6. **Sequential `git show`:** Calling `git show` once per `TURN-END` line (`3,923` lines) without batching stalls multi-week queries.

### 2.2 Era-by-Era Token & Completion Breakdown (`2026-10-24 .. 2026-12-01T11:00Z`)

| Era (UTC) | Rollout Files | Turns | Total Tokens | Uncached Tokens | Lane-Attr Share | TPT Tasks (`TE+Row+Fil`) | Git-Nonbulk Tasks | Total Tok/Task (TPT) | Total Tok/Task (Git-NB) | Uncached/Task (TPT) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `pre_caf` (`10-24 .. 11-01T21:55Z`) | 1,826 | 6,610 | 52.609 B | 643.2 M | 0.03% | 1,139 | 1,951 | **46.19 M** | **26.97 M** | 564.7 k |
| `caf_rollout_window` (`11-01T21:55..22:15Z`) | 108 | 696 | 0.507 B | 4.0 M | 5.67% | 23 | 28 | 22.03 M | 18.09 M | 175.2 k |
| `post_caf_v3` (`11-01T22:15 .. 11-06T00:00Z`) | 5,291 | 26,386 | 22.461 B | 315.5 M | 69.07% | 2,232 | 2,444 | **10.06 M** | **9.19 M** | 141.3 k |
| `post_caf_takeover_gap` (`11-06 .. 11-17`) | 8 | 8 | 0.000 B | 0.0 M | — | 1,524 | 2,020 | 0.00 M | 0.00 M | 0.0 k |
| `post_caf_tokenguards` (`11-17 .. 11-29T23:56Z`) | 1,317 | 2,445 | 8.923 B | 174.9 M | 25.91% | 2,551 | 3,392 | **3.50 M** | **2.63 M** | 68.6 k |
| `post_reset` (`>= 11-29T23:56Z`) | 0 | 0 | 0.000 B | 0.0 M | — | 0 | 200 | — | 0.00 M | — |

**Component details (`TURN-END` ticks / `git` non-bulk ticks / rows published / filings):**
- `pre_caf`: `43` `TURN-END` ticks (`85` wrapups) | `855` git non-bulk ticks (`1,065` raw) | `657` rows | `439` filings. (`state_5.sqlite` cross-check: `1,829` threads, `68.41 B` `tokens_used` including pre-10-24 continuity/carried threads).
- `caf_rollout_window`: `13` `TURN-END` ticks (`41` wrapups) | `18` git non-bulk ticks | `4` rows | `6` filings.
- `post_caf_v3`: `545` `TURN-END` ticks (`2,720` wrapups) | `757` git non-bulk ticks (`5,126` raw incl. bulk merges) | `879` rows | `808` filings. (`state_5.sqlite`: `5,243` threads, `21.58 B`).
- `post_caf_takeover_gap`: `0` `TURN-END` ticks | `496` git non-bulk ticks (`685` raw) | `531` rows | `993` filings (Claude + operator execution; Codex quota exhausted).
- `post_caf_tokenguards`: `386` `TURN-END` ticks (`1,077` wrapups) | `1,227` git non-bulk ticks (`2,945` raw incl. compaction) | `1,067` rows | `1,098` filings. (`state_5.sqlite`: `1,291` threads, `10.48 B`).
- `post_reset`: `0` `TURN-END` ticks | `200` git non-bulk ticks | `0` rows | `0` filings.

### 2.3 Before vs After CAF-1..7 Delta Summary

| Comparison vs `pre_caf` | Total Tok/Task (TPT) | Delta (TPT) | Total Tok/Task (Git-NB) | Delta (Git-NB) | Uncached/Task (TPT) |
|---|---:|---:|---:|---:|---:|
| `before_caf` (`pre_caf`) | 46.19 M | baseline | 26.97 M | baseline | 564.7 k |
| `after_caf_v3_only` (`post_caf_v3`) | 10.06 M | **-78.21%** | 9.19 M | **-65.92%** | 141.3 k |
| `after_caf_tokenguards` (`post_caf_tokenguards`) | 3.50 M | **-92.43%** | 2.63 M | **-90.24%** | 68.6 k |
| `after_caf_active_codex_all` (`v3` + `tokenguards`) | 6.56 M | **-85.79%** | 5.38 M | **-80.06%** | 102.5 k |
| `after_caf_all_prereset` (incl. takeover gap) | 4.98 M | — | 3.99 M | — | 77.7 k |

**Interpretation & caveats:** CAF-1..7 mechanized wrap-up, filing, repair, and resume deltas, cutting tokens/task by **65.9%–78.2%** immediately in `post_caf_v3`. However, total `post_caf_v3` burn remained high (`22.46 B` across `26,386` turns) until `token_guards` (`G1..G5` width caps, 15M ceiling, model/effort flags) landed on `2026-11-17`, bringing `post_caf_tokenguards` down to **`3.50 M` [TPT] / `2.63 M` [Git-NB]** (`-90%` to `-92%` vs pre-CAF). Even then, persistent `ADMIT-REFUSED` loops and unattributed Codex threads burned `8.92 B` tokens, motivating the `2026-11-29` Reset Directive hold (`op-token-dispatcher-restart`).

---

## 3. Sessions Over-Prepare vs Publishing (`churn-pipeline.md:36`)

### 3.1 Clean Scratch Attribution Method

`scripts/coordination/prep_publish_ratio.py` scans `/mnt/raid0/llm/tmp/` with `os.walk`, which inadvertently walks into `35` cloned git worktrees/sandboxes (such as `wt-*`, `rtg09-02-local-pilot-1128`, `pins-sandbox2`, `codex-v11-campaign-matrix-20261128`) whose file `mtime`s reflect clone/checkout time rather than new preparation artifacts. Filtering out cloned-repo subtrees leaves `6,483` clean scratch/dryrun preparation artifacts against `3,138` unique published row manifests.

### 3.2 Per-Session 48-Hour `published_rows / prep_artifacts` Ratios

| Window (48h UTC) | Session / Owner | Published Rows | Prep Artifacts | Breakdown (`spec` / `packet` / `predecl` / `dryrun`) | `published / prep` | `prep / published` |
|---|---|---:|---:|---|---:|---:|
| **Wall Now** (`11-29T11:00Z .. 12-01T11:00Z`) | `codex-ni-main` | 24 | 54 | 18 / 12 / 0 / 24 | **0.4444** | 2.25 |
| **Wall Now Total** | all (1 session) | **24** | **54** | 18 / 12 / 0 / 24 | **0.4444** | **2.25** |
| **Reset Boundary** (`11-27T23:56Z .. 11-29T23:56Z`) | `codex-v11-overview` | 4 | 6 | 0 / 0 / 2 / 4 | **0.6667** | 1.50 |
| Reset Boundary | `codex-v11-campaign-checks` | 2 | 4 | 2 / 0 / 0 / 2 | **0.5000** | 2.00 |
| Reset Boundary | `codex-a3b-pilot` | 4 | 9 | 5 / 0 / 0 / 4 | **0.4444** | 2.25 |
| Reset Boundary | `codex-ni-main` | 39 | 146 | 57 / 50 / 0 / 39 | **0.2671** | 3.74 |
| Reset Boundary | `codexni` | 12 | 52 | 29 / 11 / 0 / 12 | **0.2308** | 4.33 |
| Reset Boundary | `unattributed` | 0 | 8 | 0 / 0 / 0 / 8 | **0.0000** | `inf` |
| **Reset Boundary Total** | all (6 sessions) | **61** | **225** | 93 / 61 / 2 / 69 | **0.2711** | **3.69** |
| **Active Peak** (`11-23T23:59Z .. 11-25T23:59Z`) | `autokernel` | 222 | 480 | 250 / 0 / 0 / 230 | **0.4625** | 2.16 |
| Active Peak | `pipeline-mgmt` | 1 | 6 | 5 / 0 / 0 / 1 | **0.1667** | 6.00 |
| Active Peak | `unattributed` | 3 | 65 | 0 / 5 / 1 / 59 | **0.0462** | 21.67 |
| Active Peak | `handoff-df2` | 0 | 8 | 8 / 0 / 0 / 0 | **0.0000** | `inf` |
| **Active Peak Total** | all (4 sessions) | **226** | **559** | 263 / 5 / 1 / 290 | **0.4043** | **2.47** |

### 3.3 7-Day Per-Step Conversion & Dead-Step Disposition Table

Evaluating every preparation step over both recent 7-day rolling windows (`wall_now`: `2026-11-24T11:00Z .. 2026-12-01T11:00Z`; `reset_boundary`: `2026-11-22T23:56Z .. 2026-11-29T23:56Z`) plus the `active_peak` 7-day window (`2026-11-18..25`):

| Layer | Preparation Step | Wall 7d (Conv / Written) | Reset 7d (Conv / Written) | Peak 7d (Conv / Written) | Aged `>7d` Conv | Zero-Pub 7d? | Disposition & Justification |
|---|---|---|---|---|---|---|---|
| Dispatcher | `dispatcher_brief` (`briefs/HANDOFF-*.md`) | **0 / 2** (0.0%) | **0 / 3** (0.0%) | 1 / 41 (2.4%) | — | **YES** | **CUT (`CUT_HELD_BY_RESET_DIRECTIVE`)**: Zero published rows in both recent 7d windows; held under 2026-11-29 Reset Directive (`op-token-dispatcher-restart`). |
| Dispatcher | `dispatcher_state_md` (`handoff-sessions/*/STATE.md`) | **0 / 2** (0.0%) | **0 / 3** (0.0%) | 1 / 52 (1.9%) | — | **YES** | **CUT (`CUT_HELD_BY_RESET_DIRECTIVE`)**: Compiled per-spawn state produced 0 published rows across 7d (`cpu-decode-roofline` 11-27 spawned + NOOPed); replaced by direct slim execution. |
| Dispatcher | `dispatcher_awaiting` (`awaiting/*.json`) | **0 / 7** (0.0%) | **0 / 7** (0.0%) | 5 / 23 (21.7%) | — | **YES** | **CUT (`CUT_HELD_BY_RESET_DIRECTIVE`)**: 7 awaiting markers in `df2` produced 0 published rows in 7d; cut from dispatcher path. |
| Dispatcher | `dispatcher_resume` (`START`/`AUTO-START`/`RESUME`) | **0 / 34** (0.0%) | **0 / 78** (0.0%) | 487 / 907 (53.7%) | — | **YES** | **CUT (`CUT_HELD_BY_RESET_DIRECTIVE`)**: Dispatcher burned `7,296` / `9,269` `ADMIT-REFUSED` checks and `34` / `78` launch events for 0 published rows in 7d; permanently held by 2026-11-29 Reset Directive. |
| Scratch | `predeclaration` (`PREDECLARATION*.md`) | 2 / 3 (66.7%) | 2 / 5 (40.0%) | **0 / 3** (0.0%) | 35 / 102 (34.3%) | **YES** (in Peak 7d) | **CUT UNLESS ROW-BOUND (`JUSTIFIED_IF_BOUND`)**: Standalone `PREDECLARATION.md` outside a `spec.json` row dir converts at `0%` in peak 7d and `34.3%` historically; only `kv-prefix-fork/p1-state-copy-c22-20261128` (co-located with `spec.json`) converted. |
| Scratch | `packet` (`*packet*`) | 61 / 93 (65.6%) | 61 / 98 (62.2%) | 13 / 33 (39.4%) | 627 / 1,168 (53.7%) | No | **RETAINED (`RETAINED_SCOPED_TO_ROW`)**: Justified when co-located with active multi-arm row matrices (`v11-native-matrix-packet-20261128`, `codexni-mmid-n10-exact-20261128`); standalone unlinked packets are deprecated. |
| Scratch | `spec` (`spec.json`) | 268 / 365 (73.4%) | 398 / 511 (77.9%) | 642 / 778 (82.5%) | 1,714 / 1,859 (92.2%) | No | **RETAINED (`RETAINED_REQUIRED_CONTRACT`)**: Direct schema input to `publish_row.py`. |
| Scratch | `dryrun` (`dryrun/<id>`) | 294 / 367 (80.1%) | 443 / 521 (85.0%) | 761 / 872 (87.3%) | 2,214 / 2,526 (87.6%) | No | **RETAINED (`RETAINED_REQUIRED_GATE`)**: Mandatory deterministic rowflow qualification gate. |

### 3.4 Linkage to the 2026-11-29 Reset Directive

Under the ratified 2026-11-29 Reset Directive (`artifacts/operator/ratify_20261129_reset.json`, `RATIFY-20261129-RESET`):
- Autonomous loops (`op-token-dispatcher-restart`, `op-ak-hold`) are permanently held, eliminating the four dead dispatcher-path preparation steps (`dispatcher_brief`, `dispatcher_state_md`, `dispatcher_awaiting`, `dispatcher_resume`) that yielded `0 / 34` (wall 7d) and `0 / 78` (reset 7d) published rows.
- Row publication proceeds via direct slim execution (`publish_row.py` + `row_scaffold.py` + `region-lock` + `rowflow`), keeping only `spec.json` (`73.4–82.5%` 7d conversion), `dryrun` (`80.1–87.3%`), and row-bound `packet` artifacts (`62.2–65.6%`), while cutting standalone `PREDECLARATION*.md` and all autonomous dispatcher resume/state-compilation steps.

---

## 4. Verification Summary

- `pytest -q -p no:cacheprovider tests/checks/test_caf_burn_and_overprepare_audit.py`: `4 passed` (`0` failures).
- `ruff check scripts/analysis/caf_burn_and_overprepare_audit.py tests/checks/test_caf_burn_and_overprepare_audit.py`: `All checks passed!` (`0` errors, zero `E402`).
- Durable JSON receipt verified: `repos/epyc-inference-research/data/c26-campaign-20261130/CAF-BURN-AND-OVERPREPARE-AUDIT.json` (`0` unapproved scratch paths, `0` raw transcript text).
