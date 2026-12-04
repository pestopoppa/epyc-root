# EPYC Project Dashboard Hub

The existing unified `/loop` campaign view also accepts additive
`unified_campaign_projection.v3` within `campaign_snapshot.v3`. Evidence and
actor/profile/calibration observations come from bounded original producer caches
(16 + 24 + 24 detail rows, 32 KiB combined); the publisher never opens their SQLite
or native artifacts. Original source time, refresh-attempt time and publisher heartbeat
are distinct. Profile counts describe the last owning planning reduction, not current
eligibility; FINISH is not scheduler settlement; raw calibration is not qualified
controls/ranking. Cached findings are not a total corpus count. The independent Python
and browser readers retain old closed versions, reject aggregate rollback/downgrade,
and render the retained accepted freshness envelope after a malformed newer response.
Diagnostics never change command ACK semantics or confer execution authority.
Resource and candidate aggregates remain explicitly unconnected. This source change
does not reload, deploy or claim freshness of any existing running dashboard.

A tiny, dependency-free web server (Python **stdlib only**) owned by the
governance repo (`epyc-root`). It is the project's **view plane**: every
dashboard page, the shared nav, and the machine-readable dashboard directory
live here. Its first view was the **handoff progress board** — a kanban of
`handoffs/{active,blocked,completed,archived}` plus a git-derived
progress-over-time chart; it now also serves the machine monitor and the
autopilot page.

## The ownership boundary (plane rule — RTG-47, ratified 2026-08-10)

> **Data plane** — JSON/SSE endpoints and exported file contracts — lives
> **with the subsystem it observes** (orchestrator `:8000/dashboard/api|events/*`,
> AutoKernel's exported contract, …). That repo owns the schema.
> **View plane** — every page, `static/nav.js`, `dashboard/registry.json`, the
> freshness grammar — lives on **this hub** (`:8100`).
> A page served here fetches another process's data directly from the browser
> (the orchestrator allows the hub origin via a path-scoped CORS layer,
> `epyc-orchestrator/src/api/dashboard_cors.py`); nothing is proxied, the hub
> stays stdlib, and a dead producer renders as an honestly-dead panel rather
> than a dead page.

History: the boundary used to be a *transport* rule ("needs live in-process
state → orchestrator serves the page"), which is how the 7.6k-line combined
page on `:8000/dashboard` accreted. That page is **RETIRED (Phase-1b cutover,
operator "parity OK")**: `:8000/dashboard` redirects to this hub, `dashboard.html`
is deleted from the orchestrator, and the `orchestrator-legacy` registry row is
gone. Its data routes (`/dashboard/api|events/*`) stay — they are the data plane
`/machine` + `/autopilot` read. Known parity loss: the full interactive insight
graph (the hub renders a labelled static projection).
**Adding a dashboard = three things, not one.** All three are load-bearing and all
three are checkable:

1. **A registry entry** in `dashboard/registry.json` — the shared nav and the
   directory strip render from it. Hand-adding cross-dashboard links to a page is
   the drift this registry exists to end.
2. **A health probe** — the `health_path` field on that entry. Every
   entry declares one, and a surface with no probe cannot be told *down* from
   *slow*. **But know what it answers.** Every entry points at `/health`, which is
   the **TRANSPORT** probe: it says *this process is serving* and nothing more, so
   it stays green while the producer behind a panel is dead. The honest question —
   *is what this page shows still true?* — is `/api/health`, the three-valued fold
   over `dashboard/panels.py` (`ok` / `absent` / stale). A registry entry buys you
   liveness of the SERVER, not freshness of the DATA; an automated consumer that
   treats `health_path: /health` as "the dashboard is fine" is reading a narrower
   claim than it thinks. (Raised by `mainC` 2026-08-12 against the first version of
   this list, which said "health probe" without saying which one — the same
   true-about-a-smaller-set shape this repo has hit four times in a day.)
3. **A freshness envelope** for every panel — a producer, a timestamp field, a
   staleness bound and an `absence_means` string (`dashboard/panels.py`). Absence
   must say what absence MEANS, or a panel that renders nothing is
   indistinguishable from a panel whose producer died.

Static publication pages follow the same plane rule without pretending to be live
data panels. Their registry entry carries the transport probe plus a
`static-snapshot` freshness envelope naming the source repository, published
artifact, staleness bound, and meaning of absence. The AMD AI Lab page is one such
explicit snapshot from `epyc-web`; its benchmark claims remain labeled by the
source site's evidence status.

The board's flow panel has one counter: `daily_flow` in `data/handoff_timeline.json`, written by
`scripts/handoffs/build_handoff_timeline.py` (flows from `--no-merges` by each commit's own date;
end-of-day stock from the first-parent line). The hub only sums those days and runs no git for it,
so an absent artifact shows "flow unavailable", never zeros. The `hub_view` panel (`/api/hub_view`)
reports the served HEAD, its distance to origin/main, and `refresh_hub_view.sh`'s last outcome from
`.git/epyc-view-refresh.json`; a failed fetch or checkout degrades `/api/health`.

**No unregistered pages.** A page reachable but absent from the registry is
invisible to the nav, has no probe, and no one learns it exists — which is how the
7.6k-line `:8000/dashboard` page accreted in the first place. A **retired** route
that answers a redirect rather than a page is not an exception to that rule: the
rule is about pages, and a redirect is not one. `/kernel` (retired 2026-08-30,
301 to `/loop`) therefore has no registry row and correctly should not — a row for
it would put a dead link in the shared nav, which is the failure the registry
exists to prevent, not an instance of it. No `retired` or `archived` registry
disposition was invented to hold it: the plane rule provides none, a third status
would need its own nav semantics and its own probe semantics, and inventing one
was out of scope for a page retirement. The redirect is enumerable in
`server.REDIRECT_ROUTES` instead, which is where a test greps to prove a page is
gone rather than merely unlinked.

## Running

```bash
# from the repo root
python3 -m dashboard.server --port 8100
# or
python3 dashboard/server.py --port 8100
```

Then open <http://localhost:8100/>. Under normal operation the hub is started as
a managed service by `epyc-orchestrator/scripts/server/orchestrator_stack.py`
(one more service with a `/health` probe), so it comes up and down with the rest
of the stack. No third-party dependencies — it runs under any `python3` (≥3.9);
the orchestrator's venv is **not** required.

### Lifecycle and supervision (the one story; OP-9 resolved 2026-09-17)

The hub has four layers, and each one has a single job:

| Layer | What | Job |
|---|---|---|
| Launch spec | `handoff_dashboard` in `epyc-orchestrator/orchestration/launch_manifest.yaml` | Holds the only definition of argv, cwd, pythonpath and env. The cwd is the read-only view `/mnt/raid0/llm/views/epyc-root-main` (detached at origin/main; never a lane). |
| Managed service | `orchestrator_stack.py` (`reload handoff_dashboard`) | Starts and stops the hub from that spec as part of stack operations. |
| Watchdog | `scripts/dashboard/hub_supervisor.sh` (daemon, inside the container) | Polls `/health` and relaunches the hub from the **same** spec when it dies between stack operations. Refreshes the view every 180 s and restarts on a stale dashboard source. |
| Watchdog of the watchdog | Host cron, every 2 min, tag `# epyc-op9-hub-supervisor` | Runs `hub_supervisor.sh once` from a **pinned, read-only copy** at `/mnt/raid0/llm/ops/hub-supervisor/<sha>/`. If the daemon holds `/tmp/hub_supervisor_8100.lock`, the pass exits. Otherwise it does one full pass (restart if down, else view refresh, sync and stale check), so the surface stays covered while the daemon is dead. Log: `logs/cron_supervision.log`. |

The cron is operator territory. It is installed on the host by
`scripts/operator/install_supervision_cron_20260916.sh --all`, and moving the pin to a newer
supervisor means re-running that installer. The cron never runs the mutable shared clone or the
view. Before a FULL stack reload, stop the daemon (or run `once` afterwards) so the two do not race
for `:8100`. Neither layer touches the orchestrator API (`:8000`).

## Layout

| File | Role |
|------|------|
| `dashboard/server.py` | stdlib `http.server` app: page + JSON endpoints + `/health` |
| `dashboard/panels.py` | **SSOT panel→producer registry**, per-panel freshness envelope, transport watchdog, `/api/health` fold |
| `dashboard/arena_attempt_dispositions.json` | Exact-attempt, one-way Arena integrity retractions for the Kernel-R&D view |
| `dashboard/handoff_parser.py` | pure parser: cards, tasks, status-derived Blocked column |
| `dashboard/freshness.py` | the one age→`fresh/aging/stale/missing` classifier (+ a legacy mtime badge) |
| `dashboard/loop_status.py` | read side of the **rebuilt AutoKernel loop's** `loop-status.json` contract: four-valued freshness + derived folds |
| `dashboard/static/handoffs.html` | kanban UI + modal + hand-rolled SVG charts (no framework, no CDN) |
| `dashboard/static/loop.html` | **THE Kernel R&D page** (`/loop`): the rebuilt AutoKernel loop's state, freshness banner, dispositions incl. negatives, GPU held-vs-busy — **plus** the operator-gated champion evidence merged in from the retired `/kernel`, on its own second envelope. Two producers, two envelopes, neither dating the other |
| `dashboard/static/cockpit.html` | **AP-50 decision cockpit** (`/cockpit`): view plane over the orchestrator's `epyc.autopilot.decision_cockpit.v1` contract — see *Decision cockpit* below |
| `dashboard/static/gpu-window.html` | **G1 MI210 window** (`/gpu-window`): view plane over the orchestrator's `epyc.orchestrator.gpu_window_panel.v1`; absent/stale watchdog renders UNKNOWN, never ok |
| `scripts/handoffs/build_handoff_timeline.py` | git-history → `data/handoff_timeline.json` |
| `scripts/handoffs/install_timeline_hook.sh` | post-commit hook that regenerates the artifact |
| `tests/test_handoff_parser.py`, `tests/test_handoff_timeline.py` | `unittest` suites |

### Endpoints

- `GET /` — the board page
- `GET /health` — `{"status":"ok","probe":"transport"}` — **transport liveness only**
- `GET /api/handoff_board` — compact cards for all four columns (live scan, 30 s cache)
- `GET /api/handoff_detail?id=<state>/<stem>` — full card + scrubbed markdown body (path-traversal guarded)
- `GET /api/handoff_timeline` — the git-derived timeline artifact + freshness
- `GET /api/kernel`, `/api/kernel/live`, `/api/kernel/health` — **retired
  2026-11-01**; these paths now return 404. The old terminal-contract and
  discovery readers remain available only for offline regression tests; they are
  not served or folded into global dashboard health.
- `GET /kernel` — **retired 2026-08-30**: a `301` to `/loop`, `Cache-Control:
  no-store`, plain-text body (withheld on HEAD). `static/kernel.html` is deleted
  and the `kernel` registry row is gone; see below for why a redirect and not an
  archive page
- `GET /cockpit` — the AP-50 decision cockpit page. Data plane is the orchestrator
  (`:8000/dashboard/api/decision_cockpit`, data probe `.../decision_cockpit/health`)
- `GET /gpu-window` — the G1 MI210 window page (holder, grant state, lease, overdue,
  watchdog age, verdict). Data plane is the orchestrator
  (`:8000/dashboard/api/gpu_window`, data probe `.../gpu_window/health`); the registry
  row's `/health` is transport-only
- `GET /api/gpu_window` — the G1 watchdog's executor-status file
  (`/mnt/raid0/llm/tmp/gpu-window/mi210.json.executor-status.json`) + its `gpu_window`
  panel envelope (stale at 300 s), so a dead watchdog shows in `/api/health` even while
  `:8000` is down. The window verdict is the orchestrator's, not this route's
- `GET /loop` — **THE Kernel R&D page.** The rebuilt AutoKernel loop, and since
  2026-08-30 the operator-gated champion evidence merged in from `/kernel`
- `GET /api/bw_census` (+ `/api/bw_census/health`) — the `/loop` **bandwidth census** panel
  (`dashboard/bw_census.py`) over AutoKernel's `mi210_bandwidth_census.json` (schema owned by
  `census_update.py`): MI210 and Zen 5 EPYC 9655 tables sorted by recoverable ms/round. Panel
  `bw_census` has two staleness arms: file mtime (warn 1 d / stale 3 d) and an event arm — any
  `ak-*`/`akc-*` `grants/<rowid>.ended` newer than the census forces `staleness_class: stale`.
  A missing live file renders absent (no fallback to the committed research copy).
- `GET /api/loop` — the loop's `epyc.autokernel.loop_status.v1` report + its panel
  envelope. `loop` is `null`, never `{}`, when nothing readable was found. It also
  carries **`operator_gates`**, the `epyc.autokernel.operator_gate_bundle.v1`
  reading with its **own** envelope — `_freshness` still dates only the
  loop, deliberately, so neither producer's liveness certifies the other's silence.
  **The bundle's envelope is SUBJECT-ANCHORED, not wall-clock**: this producer is
  EPISODIC — one bundle per human campaign, evidence rather than a stream — so
  there is no cadence for a clock to police, and the evidence goes stale when its
  SUBJECT moves, not when its file has a birthday. A readable bundle is
  `relevant` / `superseded` / `unverifiable`, computed per reading by
  `loop_status.opgate_subject_verdict` from git facts (measured commit vs the
  champion lineage; production anchor vs the currently-resolved frozen kernel),
  with `absent` / `malformed` still covering the artifact itself; age is
  informational, earning only an advisory sentence past ~30 d, never an alarm
- `GET /api/loop/health` — the **loop's** producer/data health; HTTP 200 only for
  `ok`, HTTP 503 with `absent`/`degraded` otherwise. It does not fold
  `operator_gates`; see *Known open items on this surface*
- `GET /api/bus`, `GET /api/queue`, `GET /api/outcome`, `GET /api/benchmark_artifacts`
- `GET /api/diagnostic-overrides` and `/api/diagnostic-overrides/health` — live expiry
  checks over the configured orchestrator diagnostic records. Expired or malformed
  records degrade the global fold even when their freshness envelope is fresh.
  The coordinator sends the recorded `--override-owner` one nudge per override
  window, including the component and restore command. It never reloads a component;
  restoration remains the inference window owner's decision. Legacy records without
  an owner remain unhealthy and are never routed to a guessed session.
- `GET /api/health` — **the fold**: every registered panel's envelope + one verdict

Routes are **tables** (`HTML_ROUTES`, `REDIRECT_ROUTES`, `API_ROUTES`,
`API_ROUTES_WITH_STATUS`, `PROBE_ROUTES`), not an `if/elif` chain, so the surface
is enumerable and `panels.registry_gaps(server)` can fail when a panel has no
registered producer. `REDIRECT_ROUTES` is a table for the same reason the others
are: a retirement that lives in an `if`-branch is a retirement nothing can
enumerate, and `do_GET` dispatches it immediately after `HTML_ROUTES` so a route
can never be both a page and a redirect.

## Panel → producer registry, freshness envelope, watchdog (AK6)

`dashboard/panels.py` exists because of one scar: the `/kernel` page was
**absence-tolerant over a missing directory** — it rendered clean when its
producer was dead, the same shape as AutoPilot dying at trial 1302 and staying
dead ~23 h with every dashboard green. A panel that cannot distinguish *"nothing
is wrong"* from *"nobody is reporting"* is worse than no panel, because it is
trusted.

* **Registry** — every panel declares its producer, repo, evidence artifact,
  semantic timestamp field, thresholds, and **what its absence means** (mandatory,
  enforced in `PanelSource.__post_init__`). The registry is checked against the
  *code*, both directions, by `registry_gaps()`; a panel that loses its entry makes
  the hub refuse to import rather than serve an unsourced card.
* **Envelope** — `staleness_class` (`fresh`/`aging`/`stale`/`missing`) **plus**
  three orthogonal fields that keep absence from looking like emptiness:
  `artifact_present`, `reporting` (`observed`/`silent`/`absent`), `content`
  (`populated`/`empty`/`unknown`). Dated by **producer-written timestamps**, never
  by mtime.
* **Watchdog** — two arms. *Age*: the newest semantic timestamp stopped advancing
  past `silent_after_s` → `stopped_reporting` (the trial-1302 detector, stateless,
  survives a hub restart). *Watermark*: timestamps advance but the producer's
  progress identity does not → `not_advancing`. A producer that **declares** it is
  stopped reads `idle`, not dead.
* **Fold** — `/api/health` is three-valued (`ok` / `absent` / `degraded`), is
  **total over the registry** (a registered panel with no envelope is `degraded`
  and named — `fold({})` is not `ok`), and carries two names: `worst` (worst by
  severity score) and **`status_set_by`** (the panel that actually produced
  `status`). They are frequently different — live, the fold is `absent` because
  of `kernel` while `worst` is `bus` — and pairing one's colour with the other's
  sentence points at the wrong repository.
* **`gates_health` governs noise, not death.** A **watchdog alarm always gates**,
  on every panel: `status: ok` beside `worst.watchdog: stopped_reporting` was the
  trial-1302 dashboard rebuilt with better words. Staleness and benign absence
  are still gated by `gates_health` / `absence_is_anomalous`. A producer whose
  silence is genuinely normal declares `watched=False` (`bus`, `queue`); a
  producer that has stopped **declares** it (`sections.campaign.stopped`,
  `outcome_progress.paused`) and reads `idle`. The hub never infers idleness.
* **A timestamp in the future is a defect, not freshness.** `age` is clamped at
  zero, so a skewed producer clock would otherwise buy a permanently `fresh`
  panel; past `FUTURE_SKEW_TOLERANCE_S` the report is treated as undated
  (`watchdog: future_timestamp`).
* **Broken ≠ never exported.** `artifact_present` answers "does a file exist",
  not "could it be parsed"; an unreadable export carries `_reader_error`, dates
  nothing, and is never labelled a readable legacy contract.
* `/health` stays transport-only because
  `scripts/dashboard/hub_supervisor.sh` restarts the hub on a non-ok body, and
  restarting the dashboard cannot revive a producer in another repository.
* The retired `/api/kernel*` endpoints are not health inputs. `/api/health` folds
  only registered, served dashboard panels; the active Kernel R&D page has its
  own `/api/loop/health` probe and keeps the loop and operator-gate envelopes
  independent.

Producer side (contract v2): `epyc-inference-research` →
`scripts/kernel_rnd/autokernel/dashboard.py`. The campaign driver exports only
after its terminal `STOP_STATE` is fsynced, to the durable
`/mnt/raid0/llm/autokernel/surface/kernel_dashboard.json`
(`KERNEL_DASHBOARD_JSON` still overrides the reader for tests). The terminal
journal timestamp, not export time, drives freshness.

Live discovery visibility is a separate producer contract:
`operations/live/{autokernel,planner}.jsonl`, schema
`epyc.autokernel.discovery_live_event.v2` (consumer also accepts the exact
historical `v1` field set), frozen at producer commit
`76301d6647586a25f2d56de1b93f1da9ac11a3fa`. v2 binds every row to a
64-hex operation key and content-derived `ake-<sha256>` event identity. Planner
rows are mirrored byte-identically into both physical streams; the hub
deduplicates matching identities, degrades health on a missing mirror, and drops
same-identity payload, timestamp, duplicate, or sequence-order corruption.
The hub opens and takes shared locks on both streams in the producer's
global-then-planner order and holds them through one bounded snapshot and
reconciliation. Directory/file descriptors are no-follow, owner-bound,
single-link, and checked against their current path identities both before and
after each read; size/mtime/ctime drift also invalidates the attempt. A final
all-stream identity/content-epoch barrier runs after strict reconciliation and
immediately before return, catching mutations to the first stream during the
second stream's read. The hub
therefore cannot mistake the transaction's global-first
midpoint for a missing mirror. A writer that outlasts the bounded snapshot wait
is shown as `producer_write_in_progress` without gating health; an unlocked,
actually missing mirror remains degraded and health-gating.
Append-only `visibility_degraded` state markers remain visibly auditable as
historical incidents but do not keep current health red after exact mirror
equality is restored. The actor seam writes only an
allowlisted lifecycle vocabulary, provider/model identities, return codes,
decisions and transcript hashes. Prompts, model text, commands, environment and
credentials are structurally excluded. The retained offline discovery reader
also observes the deployment's controller lock, so a long first planner call
was visible before its first durable state checkpoint; that observation never
exposed or scraped the ephemeral actor container. When several sealed deployments coexist, the
activity hero selects a held controller first, then the terminal deployment with
the newest producer-authored progress timestamp. A newer config-file mtime never
turns a real failed run into “idle.” The newest bundle with no controller state,
checkpoint, or lifecycle event is exposed separately as
`newest_unlaunched_deployment` (`launch_state: not_launched`); it is availability
context and does not affect liveness or freshness. That field is populated only
when the unlaunched bundle is newer in seal/progress order than the selected
meaningful campaign; once v7 is active, an older unlaunched v6 is superseded
history rather than an “available next” deployment.

The live fold also distinguishes actor completion from controller completion. If
the planner reports `planner_completed`, the controller lock then disappears,
and no critic event, state, checkpoint, or operation follows, the page reports a
terminal `planner_validation` interruption—not “idle / awaiting launch.” It says
that the exact exception was not persisted, marks resume unsafe, and records that
GPU screening was never reached. Explicit future
`planner_validation_failed`/`planner_validation_refused` lifecycle events map to
the same stage without relying on that inference.

Pending-state phases retain their controller ordering. A durable
`pending.phase: critic_pending` plus `critic_started` is rendered as active
critic review, with planner validation complete and authorization/resource
admission not reached. `critic_complete` advances to authorization; resource
admission is shown only after the pending record carries a persisted
authorization. This prevents a live critic actor from being mislabeled as an
idle GPU wait.

Post-build proof is likewise identity-bound before it reaches the page. The hub
accepts a completed correctness execution only when the inflight operation key
and manifest match the operation intent and evidence policy, the native backend
summary is present, and the same operation carries its released GPU proof claim.
This lets a terminal producer-parser failure report `correctness_validation`
after a completed GPU run (including duration and passed/total), rather than
falling backward to `evidence_binding` or claiming that GPU screening never ran.
Dispatch attribution, profiling, and benchmarking remain `not_reached` unless
their own evidence exists.

The cross-strategy lifecycle is projected from the inflight operation's native,
self-hashed receipts, never from process names or an output-directory mtime:
`proof/correctness/receipt.json`,
`proof/attribution-{candidate,anchor}/receipt.json`,
`proof/attribution-pair.json`, `proof/proof-bundle.json`, and
`runner/sN/{measurement-graphs-off,target-runtime-graphs-on}/result.json`.
Those receipts expose correctness execution/validation, both attribution arms,
the graphs-off measurement screen, the separate graphs-on target-runtime
screen, decision, S1/S2, the counterbalanced attribution order, and the exact
first incomplete resume stage. A stopped controller keeps completed receipts
complete and names the one stage a restart will execute; it does not fall back
to a generic failed screen. The operation-owned device-claim journal supplies
expected/held/released state, with a held claim requiring the captured PID and
start tick to remain live. A durable screened checkpoint is rendered as the
automatic transition to the next portfolio hypothesis, whether the controller
is still running or waiting for restart.

Governed terminal rows are also headline state. `source_apply` and `compile`
map to `authoring_refused`; correctness maps to `correctness_falsified`; and
dispatch attribution maps to `attribution_route_falsified`. The dashboard
follows the row's declared `stage_receipt_path`, verifies
`stage_receipt_sha256` against the exact file bytes, and then projects the
typed class, stage, disposition, and `scientific_budget_spent` value. This
includes both per-arm attribution refusals and the cross-arm
`proof/attribution-pair-refusal.json` invariant terminal. Planner provider
interruptions remain `planner_transient` on the same turn and expose
the durable `provider_attempt`; a critic interruption resumes only from
`pending.phase=critic_pending`. Neither is displayed as a scientific refusal.
A measurement invocation is additionally resumable at its exact arm boundary
under the contract frozen at producer commit
`eb689b0d3239f7af538015a7ccb098fe8169f9e6`. The hub validates the canonical
`preflight.json` content hash and each private
`process-{anchor,candidate}/receipt.json`
(`epyc.autokernel.gpu_discovery_process_receipt.v1`) before it calls an arm
complete or reusable. A process checkpoint names the completed arms, the next
arm, graph mode, and first incomplete screen without exposing the mode-0600
stdout/stderr bytes. A terminal sibling `process-<arm>-refusal.json`
(`epyc.autokernel.gpu_discovery_output_refusal.v1`) is rendered as
`measurement_output_refused`: its exact arm, timing-validation reason code,
bounded native/rederived timing carriers, and reusable earlier arms remain
visible, while the raw controller reason and captured process output never
cross the dashboard API. The matching
`portfolio_measurement_output_failures`/`portfolio_skips` state is projected as
either a distinct-candidate retry or the bounded non-scientific skip, including
the exact attempt count and next recovery boundary.
A nonpositive exact-attribution result is instead measured evidence from
`runner/sN/exact-attribution-outcome.json`: both runtime screens show as
governed skips, the graphs-on call is explicitly unexecuted, and the loop moves
through decision to the next hypothesis. Completed iteration rows retain both
exact-attribution and target-runtime effects plus their S1/S2 repetition.

An explicitly sealed `campaign_kind: experimental_runtime` uses an isolated
dashboard adapter rather than the kernel-source pipeline. Its deployment
descriptor has schema `epyc.autokernel.experimental_runtime_dashboard.v1`, a
bundle-contained runtime root, the fixed DFlash2 sibling stage order
`experimental_build → cpu_gpu_regression → matched_np1 → concurrency_grid →
greedy_parity → decision`, and a bounded silence budget for every stage. Each
completed stage is proven by a private, self-hashed
`epyc.autokernel.experimental_runtime_stage_receipt.v1` receipt chained to the
exact preceding receipt file hash. The first missing or invalid receipt is the
only resumable boundary. The live API exposes compact np=1, np=8, parity, and
decision headlines and marks the sibling excluded from the kernel-source
champion frontier; it never feeds these results to discovery progression.
Deployments without `campaign_kind` retain the existing kernel-source behavior.

Discovery/progression is a second, additive contract:
`scripts/benchmark/autokernel_progression.py` projects immutable CPU/GPU screen
and strict campaign receipts into
`/mnt/raid0/llm/autokernel/surface/kernel_progression.json`. The hub exposes it
as `_progression`; it never overwrites terminal `sections`, never mints a
champion, and requires `promotion_claim: false`. Its top layer is the operator's
ten-second scan (production anchor, CPU/GPU leaders, direction-correct effect,
workload and candidate → strict keep → champion → promotable counts). Candidate
cards keep only resource, lever, verdict, effect, and phase/workload exposed;
regime, gate/next prose, evidence paths/hashes, vectors, and spread live in
closed per-item disclosures. Pursued and abandoned/retest rows use the same
compact contract, and historical rows remain closed by default. The current
phase hero, last producer transition, and short timestamped AutoKernel plus
planner/critic tails remain visible; full streams, pipeline, checkpoint, full
timeline, and implementation/readiness diagnostics are closed by default. Poll
time is labelled as dashboard refresh, never producer progress, while each live
tail shows the last producer timestamp and age. Strategy and unexplored
hypotheses form the second layer; all former detailed cards remain under
**Evidence & diagnostics**. The whole progression surface is itself closed by
default behind a one-line CPU leader, GPU leader, and funnel headline. The two
short log tails are never inside a disclosure: they are the loop's operational
pulse, not optional evidence detail.
When progression is populated but strict champion/headroom/release owners are
unreported, panel and global health say `degraded`, never `ok` and no longer the
false `absent`/“nobody is reporting” state.

The hub also adds `_activity`: committed AutoKernel history, durable
`data/autokernel_*` bundles, in-progress timestamp markers, a bounded journal
inventory, and an evidence-backed `current_state` snapshot. The snapshot keeps
the operator-ratified production freeze separate from the latest fixed-panel
audit, available-source diagnostic, and empirical-smoke receipts under
`/mnt/raid0/llm/autokernel/probes`. It always carries `promotion_claim: false`:
audit readiness and a diagnostic smoke cannot promote or freeze a kernel. All of
this is presentation context only. It is structurally excluded from `_freshness`
and `/api/health`, so a commit, audit, or A/A artifact cannot make an absent or
dead campaign look alive.

`current_state.arena_campaign_progress` discovers v1/v2 Arena attempts under the
AutoKernel campaign root and selects a PID-identity-proven live attempt before
the newest semantic `ended_at` of a hash-verified completed checkpoint, never by
directory mtime or worker-request markers. Live means a controller sandbox's
captured PID still has the captured `/proc` start tick; a dead/reused PID reads
`stale_or_terminal_unreported`, not stopped. It verifies the manifest/audit
identity, checkpoint and cell self-hashes, and v2 measurement-window
claim/release and sampler evidence. The view exposes attempt receipt identities,
output roots, completed checkpoint/cell counts, the current live cell, the last
completed empirical checkpoint, and individual observations. An incomplete
matrix has no aggregate and remains explicitly non-rankable. Preflight-only
refusals are listed separately because they launched neither a controller nor a
GPU command. These fields are evidence inventory and not part of Kernel-R&D
health.

Cross-artifact integrity retractions live in the hub-owned, versioned
`dashboard/arena_attempt_dispositions.json`. Rows bind both the producer's exact
manifest self-hash and run directory. This overlay is deliberately one-way: it
may reduce a hash-valid attempt to stopped diagnostic history, forbid resume and
withhold ranking/release authority, but it cannot admit evidence or make a
producer healthy. The r4 INF-03 attempt is retracted here because its
KernelFoundry controller made 64 intermediate evaluator calls outside the two
durable GPU claim windows; the page keeps the partial checkpoint inventory
visible while labelling the campaign evidence invalid.

The seven-arm inventory also carries exact-manifest terminal dispositions. R14
and R15 are one-way retractions: source-identity drift and structured-output
exhaustion respectively made them invalid diagnostic history. R16 is a terminal
preflight refusal with no controller/GPU execution. R17 is shown as live only
while an exact sandbox PID/start-tick identity remains resident; otherwise its
state becomes stale/unreported rather than being guessed terminal. The separate
implementation-readiness card projects four reviewed research-main anchors
(retry hardening, SC33 v2 writes, C3/C5 capture/mapping, and AK-DEL-2 catalogue
expansion) while keeping their outstanding empirical or acceptance work visible.
Mainline code readiness never closes those evidence gates.

The available-source readiness card prefers the v2 `receipt.json` contract, which
admits exact-source EvoEngineer and reports the current **7/7** diagnostic panel;
the former v1 `available-source-six-arm.json` lookup remains a historical fallback.
The v2 static audit remains readiness evidence only: controller/GPU execution is
false and ARGUS remains excluded from the separate 8/8 panel. The separate r15
pilot below now satisfies the isolated one-task gate for starting a fresh 7/7 campaign.

The governed one-task/K-Search pilot ladder (`r1` through `r15`, 2026-08-12) now
has one terminal compatibility receipt. R13 and r14 remain invalid validator
failures; r15 completed one task and one round with six `gpt-5.6-sol:high` calls,
one brokered intermediate evaluation, and a final centralized evaluation. The
`epyc.autokernel.arena_diagnostic_pilot.v1` card verifies the receipt self-hash
and explicit no-authority constraints before rendering producer `PASS`, final
compile/correctness, sampler-window releases, controller device blindness, and
cgroup teardown. Its loud `NO CAMPAIGN AUTHORITY` boundary is load-bearing:
the pilot does not imply a matched campaign, rank a controller, update belief,
or authorize promotion/release. The separate 7/7 panel remains the next campaign.

`current_state.hip_decision_grade` is a curated projection of the terminal
`hip-silu-decision-grade-20260812-r6/receipt.json`. The hub verifies the receipt's
self-hash, exact producer/schema/task, complete 24-case correctness vector,
block-9 e-process crossing, all 40 per-arm duration admissions, and the physical
file digest before rendering it. The card is deliberately separate from the
champion/release plane: it says `NOT A CHAMPION`, preserves
`task_local_rank_no_release_or_promotion_authority`, and names experimental
llama integration as a prerequisite. Like the other `_activity.current_state`
cards, it cannot make Kernel-R&D healthy or fresh.

`current_state.hip_decision_grade` is a curated projection of the terminal
`hip-silu-decision-grade-20260812-r6/receipt.json`. The hub verifies the receipt's
self-hash, exact producer/schema/task, complete 24-case correctness vector,
block-9 e-process crossing, all 40 per-arm duration admissions, and the physical
file digest before rendering it. The card is deliberately separate from the
champion/release plane: it says `NOT A CHAMPION`, preserves
`task_local_rank_no_release_or_promotion_authority`, and names experimental
llama integration as a prerequisite. Like the other `_activity.current_state`
cards, it cannot make Kernel-R&D healthy or fresh.

The retired Kernel-R&D page executed its current-state renderer in the
static-JavaScript suite, not just a syntax parser — a rule that outlives the page
it was written for, and one any renderer built on the former `/api/kernel`
contract inherited. This
mattered because the complete-kernel-set card
once referenced a free identifier: the script parsed, the API remained complete,
but rendering stopped before controls, empirical gates, activity, or the seven
contract sections. Producer-authored blocking-condition details were rendered in
full, so a generic `PREFLIGHT_REFUSED` label could not hide the actionable gate.
The production-set card labelled tree identity, observed versus attested ggml
generation, non-executing `readelf` linkage, and dashboard-process ambient
`LD_LIBRARY_PATH` as distinct claims rather than folding them into one green mark.
Those are the two things worth carrying forward into whatever P6 builds on this
contract; the markup that held them is in git history.

### The seam: what the hub owns of the producer's document

The hub is stdlib-only and **never imports the producer's package** — a consumer
that needs its producer's code installed goes dark when the producer's repo
moves. That means the schema strings, the section status and the export path are
literals here, and literals drift. Two rules keep them honest:

* **Hub-derived fields are underscored.** The retained offline kernel reader
  returned the producer's document *plus* `_contract_version`, `_freshness`, `_render` and the separate
  `_progression` projection. It used to
  overwrite `contract_version` — a key the producer owns and writes as the
  integer `2` — with the string `"v2"`, so the body the hub served no longer
  validated under `schemas.validate_kernel_dashboard_v2`. The seam suite now
  asserts every producer key survives byte-identical and that the legacy reader
  still returns a valid contract. No `/api/kernel` route serves it.
* **The empty-state sentence is derived on the wire** (`server._kernel_render`),
  not written into `static/kernel.html`. v2 carries seven owner sections and *no
  run log*, so the page's hardcoded *"no runs recorded yet — the kernel-R&D loop
  has not exported any results"* was printed over a **fully reported** contract:
  the same scar, in the render layer, pointing the other way. The page now draws
  the section table from `d.sections`, shows the reporting banner
  (`reporting`/`content`/`watchdog`/`absence_means`) above the fold, and prints
  `_render.note` where it has nothing of its own to draw. That page was retired on
  2026-08-30 and its markup deleted; `_kernel_render` remains useful to offline
  regression tests, and the rule it encodes — the empty-state sentence is derived
  from the document, never hardcoded in the renderer — is the reusable part.
* **`evidence` names the file that was actually read.** Retired source metadata declares the
  default; the two env-overridable readers (`KERNEL_DASHBOARD_JSON`,
  `AUTOPILOT_OUTCOME_JSON`) put the resolved path in the envelope and keep the
  declared one under `declared_evidence`. A card that names a path the hub is not
  reading sends an investigation to a file nobody wrote.

The producer is tested in
`epyc-inference-research/scripts/kernel_rnd/autokernel/test_dashboard.py`; the
consumer and cross-document seam are tested in `tests/test_dashboard_panels.py`.
The latter carries the **restart chaos test**: producer alive and reporting →
producer dies → time passes → the
board goes from green to naming it, and keeps naming it across a hub restart
(the age arm is stateless by design). Death is simulated by not exporting and by
injecting the clock — **nothing is started, signalled or killed**, and the suite
audits its own source to keep it that way.

### Known open items on this surface

* **`AUTOPILOT_OUTCOME_JSON` defaults to `/mnt/raid0/llm/tmp/autopilot/…`** — the
  ephemeral sweep root the kernel export was moved *off*. No exporter writes it
  yet and the path belongs to epyc-orchestrator, so it is flagged here rather
  than changed. The `outcome` panel is watched regardless: it is the panel the
  trial-1302 outage happened on, and its 6 h budget is what turns "dead for 23 h"
  into a named verdict.
* **Nothing schedules the kernel export**, so `/api/health` reads `absent` on
  this host today — correctly, and loudly, which is the point.
* **`queue_payload` / `bus_payload` bodies still emit `count: 0`, `agents: []`,
  `tokens: {…: 0}` over absent files.** Only their `_freshness` envelopes
  distinguish absent from empty; changing the bodies would break consumers for no
  gain.
* **`do_GET` still has a hardcoded `elif route == TRANSPORT_PROBE_ROUTE`** ahead
  of the tables, so a *second* `PROBE_ROUTES` entry would be registered and
  enumerable but not served.
* **`registry_gaps` does not include `HTML_ROUTES`** in its route universe.
* **Nor `ASSET_ROUTES`** (RTG-47 Phase 0, `/nav.js`), and for the same reason:
  pages and generated assets are not panels over a producer's evidence, so they
  are deliberately outside the panel-registry universe. The nav asset's *content*
  is `dashboard/registry.json`, whose reporting **is** a registered panel
  (`dashboards` → `/api/dashboards`); registering the asset as well would give one
  fact two registry entries. The asset builders are therefore named **without** the
  `_payload` suffix so `discover_payload_functions` does not count them — which
  means the exemption rests on a naming convention, and this bullet is where it is
  declared rather than assumed.
* **A `refused` section reads as `not_reported`.** The producer distinguishes a
  refusal (e.g. a champion record that failed validation) from silence; the hub
  folds both into `unreported` and its verdict sentence says "has no producer".
* **`/api/health` calls `board_payload()`**, so a cold fold can trigger the
  14-day `git log -p` (≤30 s, TTL-cached 30 s). Nothing automated polls it;
  `/health` is untouched and answers with every producer dead or broken.
* **The running hub on :8100 holds pre-change code in memory.** Reloading it
  belongs to whoever owns that service; nothing here restarts it.
* **`/loop` now has THREE producers and two independent health views.**
  `/api/loop/health` folds the loop and operator-gate subject verdicts while
  keeping their freshness/evidence envelopes separate. The operator-gate reader
  remains unregistered in `dashboard/panels.py`, so it is not in the `/api/health`
  global fold. The third producer, added 2026-08-30, sits on exactly the
  same seam and is declared here for the same reason:
  `epyc.autokernel.champion_vs_production.v1` — the champion headline, read by
  `loop_status.champion_snapshot` from `<store>/champion-vs-production.json` — is
  likewise unregistered, so its absence (which is its state today: nothing writes
  that carrier yet) does not reach `/api/health`. Its four-valued verdict travels
  in the body it dates and renders as **NOT YET MEASURED** with the A/B that
  would fill it named on the card, so a human reader is not misled; an automated
  consumer of `/api/health` is under-informed about it in the same way,
  and for the same reason — registering a panel changes what `health_payload()`
  folds. Both of the operator-gate facts were already true before the merge — that
  reader has never been a registered panel — but they were true of a card on a
  secondary page, and they are now true of a card on the **primary** surface, so
  the gap is declared here rather than left to be inferred. The bundle's
  five-valued verdict
  (`relevant`/`superseded`/`unverifiable`/`absent`/`malformed`)
  travels in the body it dates and is rendered loudly on the card — its own badge,
  its own verdict line, an amber number when the subject moved — so a reader on the
  page is never misled; an automated consumer of `/api/health` remains
  under-informed. This change closes the `/api/loop/health` gap without changing
  what `health_payload()` folds.
* **P6.5 — retired API surface (2026-11-01).** The old `/api/kernel*` routes and
  `kernel` / `kernel_live` global panel entries are removed together. `/api/health`
  no longer publishes the top-level `kernel` compatibility alias or folds the
  retired campaign/discovery producers; their stale or malformed data cannot
  affect the live dashboard verdict. `/kernel` remains a permanent redirect to
  `/loop`, whose own loop and operator-gate freshness envelopes remain separate.
  No in-repository HTTP consumer of the retired endpoints was found. External
  callers, if any, must migrate to the served `/api/loop` contract; these retired
  paths now return 404.

## Decision cockpit (`/cockpit`) — AP-50

"What optimizes the orchestrator", as a decision surface rather than a narrative.
**Plane rule:** the contract `epyc.autopilot.decision_cockpit.v1` is owned by
`epyc-orchestrator/scripts/autopilot/decision_cockpit.py` and served live at
`:8000/dashboard/api/decision_cockpit?era=<bucket>`; this hub owns only the page,
the `cockpit` registry row and the nav. Nothing is proxied.

* **Evidence, not the digest.** Built per request from *every* rotated journal
  shard (supersessions folded), the era-matched Optuna studies (read-only), the
  declared state, the `production_best` checkpoint meta and the era registry.
* **One era at a time.** A view is one era bucket (quality era x speed era); the
  default is the state's active era. There is no pooled all-era view. An empty
  current era (e.g. E16 before its first trial) renders as known-empty, not unknown.
* **States are distinct:** proposed, executed, valid, kept, promoted, currently
  live. "Currently live" is provable only for the trial the `production_best`
  checkpoint names; any other kept trial is `unknown` (shown as `+N?`), never 0.
* **OP-20 fence.** Seeding-path (`seed_batch`) quality is shown apart from
  EvalTower-scored quality and never compared to the incumbent until AP-64 lands.
* **Three probes, three claims.** The registry row's `health_path` is `/health`
  (hub transport). `:8000/dashboard/api/decision_cockpit/health` is the data probe
  (200 only for `ok`; 503 `absent`/`degraded` when an input is missing/unreadable/
  partial or the era is unknown). The payload's `_freshness` is the orchestrator
  panel envelope (`dashboard_panels.py` key `decision_cockpit`, non-gating because a
  paused AutoPilot declares its silence in `evidence_freshness`).
* **Fail closed in the browser.** A failed fetch paints every section UNKNOWN; a
  builder error body renders UNKNOWN panels under the error banner.

Tests: `tests/test_dashboard_cockpit_page.py` (registration, DOM ids, runtime render
under node against a producer-generated sample and both failure shapes);
producer: `epyc-orchestrator/tests/unit/test_decision_cockpit.py`.

## Kernel R&D (`/loop`) — THE surface

### Champion-candidate lead (2026-12-04)

`/loop` now opens with the **unified champion candidate**, in the section order of
the production site (`/amd-ai-lab/` covers production; `/loop` covers what comes
next): identity hero → promotion gates → candidate vs production → what changed
since production → lanes ahead of the candidate → roofline headroom. Every
AutoKernel-loop panel is unchanged but lives in the collapsed `#sec-akloop` block,
because the loop is held (`op-ak-hold`) and its feeds are days stale.

Data: `/api/candidate` (`dashboard/champion_candidate.py`, panel
`champion_candidate`). **Nothing on it is hand-maintained status**; three sources,
all read at request time:

- **git** — the candidate is the tip of ONE stable branch, `champion/llama-cpp`
  (`champion_ref` in `dashboard/data/champion_policy.json`). A merge into that
  branch is the whole update: the next scan shows the new tip, its commits past
  production (surface inferred from the subject prefix) and nothing needs editing.
  Production is resolved live from the frozen tree's HEAD and the ref it carries,
  so a promotion renames the candidate (`v11` → candidate `v12`) by itself.
- **receipts** — `data/champion/receipts/*.json` (`epyc.champion.receipt.v1`), each
  bound to the commit it was recorded at. A gate is PASS only while a pass
  receipt exists for the exact commit the branch points at, so **every advance
  resets the gates by construction**; a receipt at an ancestor renders
  "pass · older commit (N behind)" and is not counted; a receipt for a commit the
  candidate does not contain is ignored. Measured cells are receipts too.
- **policy** — `dashboard/data/champion_policy.json`: branch name and gate
  definitions. It changes when the policy changes, never when the candidate does.

The one tool, `scripts/kernel/champion.py`:

| Command | What it does |
|---|---|
| `adopt <branch>` | Fast-forwards the champion branch to a branch that contains it (and live production). Refuses a sibling: the champion is never replaced, only extended. |
| `receipt --gate ID --status pass\|fail --evidence PATH` | Records a gate result for the champion tip (or `--commit`). |
| `cell --model … --shape … --baseline N --candidate N --evidence PATH` | Records one measured candidate-vs-baseline cell. |
| `status` | Tip, gates, cells, and branches ahead of the champion. |
| `verify [--commit SHA]` | Exit 0 only if SHA is the champion tip and every required gate has a pass receipt at it. The promotion preflight. |

A branch that contains the champion tip and carries more is listed under "Lanes
ahead" and raises a banner in the hero: it is visibly not the candidate until it
is merged or adopted.

The production baseline table is the production site's own
`/amd-ai-lab/data/catalog.json`; the roofline table is the top of
`/api/bw_census` and says in words that it predates the candidate.

### Unified campaign consumer — source integration, 2026-09-09

The same registered `/loop` page can select a research-owned
`epyc.autokernel.campaign_snapshot.v1` via `AUTOKERNEL_CAMPAIGN_STORE_ROOT`,
`AUTOKERNEL_CAMPAIGN_ID`, `AUTOKERNEL_CAMPAIGN_CONFIG_GENERATION` and
`AUTOKERNEL_CAMPAIGN_CONFIG_DIGEST`. Without that explicit configuration the legacy
loop remains selected. A malformed configured campaign never falls back to a healthy
legacy producer; conversely, failed legacy history cannot veto a live selected campaign.
Champion, serving-gate and belief evidence retain independent envelopes.

`dashboard/campaign_status.py` validates closed snapshots and matches the gateway's
transport identity to campaign/config/incarnation/stream. A file written by `--once`
does not prove a live service. One lazy health-probe owner has a bounded caller wait;
late/expired observations are unknown. Producer heartbeat, stage activity and last
scientific result are distinct. Historical terminal snapshots stay labelled history,
with controls unavailable. `/health` remains hub transport-only; `/api/loop/health`
follows the selected producer and `/api/health` retains the existing three-valued fold.

The reader dispatches only the three closed producer schemas; it is not an open union:

| Contract | Exact extension and dashboard meaning |
|---|---|
| `campaign_snapshot.v1` | The accepted management-only field set is unchanged: null worker, no execution authority, and the original compact command result. |
| `campaign_snapshot.v2` | Adds only `execution_capability_available` and `worker_lifecycle_revision`; `active_worker` is either null or the closed 17-field lifecycle projection; command results use the closed timestamped `campaign_command_result.v2` field set. |
| `campaign_snapshot.v3` | Retains the complete v2 management/worker/control contract and adds exactly one closed `unified_campaign_projection.v1`: scheduler, resources, actors, evidence, candidate and targets. The page renders these inside the existing `/loop` surface; it adds no route, proxy, registry row or service. |
| v2 active worker | Shows lifecycle state/generation and the finite provider/termination deadlines in their producer-declared clock domain. Worker, grant, container, executable and environment identities are never command inputs and are not rendered. |
| v2 command result | `accepted=true, completed=false` remains pending. Only a later result for the same request ID, operation, digest and control revision confirms completion; exact-ID retry remains available after uncertainty. |

The v2 command-result combinations are finite: resume completes as either running or
waiting on its named prerequisite; pause/drain are either settling without completion,
quiescent with a producer-defined completion reason, or (for pause only) completed as
superseded by a later accepted drain. Unknown completion text and cross-operation state
combinations are rejected, as are command results from the other snapshot protocol. A
selected campaign may migrate from v1 to v2 but cannot later downgrade to v1, even
across a new stream epoch. A null-worker settling snapshot is accepted only when its
matching accepted/incomplete pause or drain result supplies the visible transition basis.

V3 uses the v2 command-result and worker-lifecycle contracts unchanged. Protocol migration
is ordered `v1 → v2 → v3`; after a v3 snapshot is accepted, neither v2 nor v1 can replace it
for the same campaign/config identity, including across a new stream epoch. The nested
projection is a closed union, not an extensible label bag. The current producer connects the
scheduler and target enrollment while resources, actors, evidence and candidate explicitly
report `not_connected`, a nonempty reason and null/empty values. Those nulls remain
unknown/not-connected in the view: declared scheduler capacity is labelled **not a grant**,
candidate labels cannot become validated identities, and `items_page_ref=null` promises no
target endpoint. Scheduler/accounting digests, nonnegative bounded resource vectors, compact
accounting totals and target-count conservation are checked by the Python reader, which also
rederives the accounting content digest. The page JavaScript independently validates the closed
nested shapes, schemas, statuses and value constraints before rendering; it validates digest
syntax but does not synchronously rederive the accounting hash. Any non-`available` unified section degrades
semantic health only while the producer is live; a drained snapshot whose producer is unknown remains
history. An identity-matched live gateway can still expose pause/drain/resume: a
stuck dependency must remain controllable, and control reachability does not certify its health.

Provider capability and current authority are separate facts. An injected provider may
make `execution_capability_available=true`, while `execution_authorized=false` remains
the honest snapshot value because publication performs no fresh provider query. A null
worker in paused/drained state is intentional quiescence. A pre-acquisition intent is
instead `active_worker=null`, `observed_state=ownership_unresolved`, and
`prerequisite_reason=worker_acquisition_pending:<request>`; the hub degrades that state
even when transport and heartbeat are live. Unresolved/teardown-failed workers likewise
degrade semantic health.

Within a selected campaign, the consumer rejects lifecycle-revision rollback, a worker
change without a lifecycle revision, and a replacement worker whose generation does not
advance. This prevents delayed old-worker telemetry from becoming current merely because
it arrived in a newer HTTP response. Producer, worker activity, and scientific clocks
remain independent; monotonic provider deadlines are displayed with their clock-domain
label and are never compared to wall time.

Controls require an explicit browser-reachable `AUTOKERNEL_CAMPAIGN_GATEWAY_URL`,
`AUTOKERNEL_CAMPAIGN_HUB_ORIGIN`, exact producer origin allowlist and a secure browser
context. The bearer token stays in tab memory; the hub neither stores it nor proxies
commands. Authenticated refresh precedes commands, stream keys reject rollback, and an
uncertain acknowledgment retains its exact request for the explicit same-operation
Retry button. An ACK-confirmed incomplete pause may escalate to a distinct drain request
after a fresh matching snapshot; the pause identity remains tracked until the producer
publishes its superseded completion, and resume cannot displace a pending drain.
Management v1 cannot authorize execution or report an active worker.
Source integration does not configure a gateway, start the service or grant compute.
The research-owned deployment/schema details are in
`epyc-inference-research/docs/autokernel-campaign-service.md`; owned worker lifecycle and
the remaining real-cgroup/provider acceptance limits are in
`epyc-inference-research/docs/autokernel-worker-lifecycle.md`.

The cross-repository producer integration tests locate the research checkout through
`EPYC_INFERENCE_RESEARCH_ROOT`, falling back to the normal repository-map path
`/workspace/repos/epyc-inference-research`. If neither checkout exists, only those
producer integration cases skip; the root-owned v2 schema and browser tests use local
fixtures and continue to run. Acceptance against a nonstandard worktree must set the
override explicitly.

### Existing surface and legacy contract

`/loop` is the single Kernel-R&D page. It was built as a second, separate surface
and it is now the only one: `/kernel` was retired to a redirect on 2026-08-30 and
its markup deleted.

It exists because the operator had **zero visibility** into the rebuilt loop. The
dashboard showed only the superseded deployment `gpu-discovery-champion-v37` as
STOPPED — true, and about a *different process* — while the new loop ran as
something nothing observed. A loop nobody can see is a loop nobody can trust.

**It is named for the domain, not the mechanism.** The registry row
`autokernel-loop` is titled *Kernel R&D*, not *AutoKernel*: "AutoKernel loop" is
the name of the machine currently doing the work, and the domain outlives the
machine. A page named after its mechanism has to be renamed or duplicated every
time the mechanism is replaced, which is exactly how there came to be two.

**It was built separate from `/kernel` on purpose, and that reasoning is why the
merge was safe.** The Kernel-R&D contract on the old page pinned 29 cross-repo
source paths and 47 SHA-256 digests of another repository's modules and is slated
for wholesale rewrite; growing that page would have re-armed the landmine and made
one contract's rewrite a second contract's outage. What merged here is a *page*
and one small live reader, not a data plane: `/loop` still imports nothing from
the producer, pins no path and no digest, and nothing on it fetches `/api/kernel`.
The retired surface must never become a data dependency of the live one.

* **Two producers, two envelopes, and neither dates the other.** `loop_payload()`
  returns `loop` (+ `_freshness`, the loop's panel envelope) *and*
  `operator_gates`, produced by the **existing** `_read_operator_gate_bundle` —
  one reader moved, not a second reader written. `_freshness` still dates only the
  loop. Merging the two envelopes is precisely how one producer's silence gets
  certified by another's liveness: a fresh loop is not evidence that the gate
  bundle is current, and a stale bundle is not an outage of the loop.
* **The gate-bundle card renders all five states, `absent` included.** On
  `/kernel` that box hid itself when the bundle was absent, which was defensible
  there because a command band above it said so. There is no command band on
  `/loop`, so hiding it would have restored the original defect in a new place — a
  section that renders nothing is indistinguishable from a section whose producer
  died. It has its own badge, its own verdict line, and its own evidence path; a
  `superseded` or `unverifiable` figure is drawn amber rather than the green or
  red of a live gain, because the measurement happened and it is its *subject*
  that has moved or cannot be checked — while a `relevant` figure keeps its live
  colour however old it is, with the age stated informationally beside it.
* **`evidence` rides on the unavailable reading too.** `_read_operator_gate_bundle`'s
  `_unavailable()` branch now carries the path it checked. Absent and malformed are
  exactly the readings where someone is about to go looking for the emitter, and a
  card that says "nothing was ever written here" without naming *here* sends that
  investigation nowhere.
* **No liveness card was ported for the retired controller.** The v37 deployment's
  "STOPPED" was *correct* — which is precisely why it may not sit on the live page.
  A correct statement about a dead thing, placed on a surface about a living one,
  reads as a statement about the living one. That is the original defect, not a
  cure for it.
* **Contract** — `epyc.autokernel.loop_status.v1`, written atomically by
  `scripts/kernel_rnd/autokernel/loop/status.py` in **epyc-inference-research**
  into the loop's store root (default
  `/mnt/raid0/llm/autokernel/loop-memory/loop-status.json`. For a serial campaign,
  the producer's atomic `current-serial-run.json` pointer selects the current
  state directory **per request**; `AUTOKERNEL_LOOP_STORE_ROOT` remains the
  legacy fallback, not a permanent pin to an old run. An explicit reader root
  bypasses pointer discovery. Champion and knowledge reads stay canonical. The plane rule holds:
  the producer owns the schema, this hub owns the page, the nav row and the probe.
  The hub **never imports** that package and pins no path or digest of it.
* **Four-valued freshness** — `absent` / `malformed` / `stale` / `fresh`, each
  with its own loud banner and its own probe verdict. `absent` is not `stale`
  (a producer that never ran and a producer that stopped are different facts
  about different subsystems); `malformed` is not `absent` (**broken ≠ never
  exported** — one points at the writer, the other at whether the loop exists).
  `payload["loop"]` is `null`, never `{}`, when nothing readable was found — the
  same `[]`-vs-`null` rule `_read_kernel_contract` records.
* **The envelope is the PRODUCER'S** — the body's own `stale_after_s` is handed
  to `panels.envelope` as an `Observation.silence_budget_s`, clamped to
  `[60 s, MAX_STALE_S]`, so the hub does not hold a second, drifting opinion
  about when this loop is late. A loop that declares a longer cadence does not
  read stale.
* **The negatives are on the page.** Every disposition, not just the keeps —
  a board that shows only wins is how 0 promotions looked like progress for a
  month. Each row is tagged `kept` / `measured, not kept` / `never measured`.
* **GPU held-vs-busy, or an honest silence.** The loop ran 95.4% idle on a held
  device for a month and no surface said so. But an *empty* `gpu` map renders
  "not reported" — never a fabricated `0 s busy / 100% idle`, which would be the
  same failure with a number on it.
* **`/api/loop/health` is the `/api/health` KIND of probe**, not the `/health`
  kind: it answers *is what this page shows still true?*. It folds ONE envelope
  and never recurses through the global fold. Two rulings live in it rather than
  in freshness alone: a loop that DECLARED `state=failed` is `degraded` even
  while perfectly fresh (a loop that crashed a minute ago is fresh *and* dead),
  and a loop that DECLARED `state=complete` is allowed to be silent (the same
  compliant path `kernel` and `outcome` already obey — the hub never *infers*
  idleness). It answers for the **loop** producer only: it was not widened to fold
  the gate bundle, which is declared as an open item above rather than papered
  over here.
* **Cold start does not cry wolf.** The panel declares
  `absence_is_anomalous=False`, so a host where no campaign has run does not
  redden the global `/api/health`. It is still always listed under `absent`,
  named in `attention`, and `/api/loop/health` answers `absent` with HTTP 503 —
  nothing is hidden, it just is not an outage.
* **The memory store is a FOURTH producer with its own envelope** (2026-08-31).
  The accumulated-knowledge card reads the loop's own memory store
  (`<store>/experiments.db`, sqlite) via `loop_status.knowledge_snapshot` —
  opened READ-ONLY (`mode=ro` URI: the reader must be *incapable* of writing a
  producer's store, and a bare `sqlite3.connect` would even create one), same
  injectable root (`AUTOKERNEL_LOOP_STORE_ROOT`) as the other readers, folds
  only (attempts ever, distinct/revisited mechanisms, the disposition split
  with a no-scientific-verdict bucket that enumerates its members, the most
  recent keeps). Its four-valued freshness comes from the db's **mtime** — the
  file is the record and every insert touches it — on a day-scale budget,
  because it dates *knowledge*, not liveness (the loop status card owns
  liveness). A missing or unreadable db renders absent/malformed with the
  standard wording and **no counts: a missing count is not a zero**. Tests:
  `tests/test_dashboard_knowledge_card.py` (fixture db built from the real
  store's schema with copied real rows, never invented columns).

Tests: `tests/test_dashboard_loop_surface.py` (mutation-checked: collapsing
`absent` into `stale`, an always-200 probe, a deleted registry row, a fabricated
GPU reading, a keeps-only disposition list, and a laundered `failed` state are
each caught).

**The GPU panel was dark from this surface's first commit (fixed 2026-08-30).**
The reader looked for `held_s`/`busy_s`; `autokernel/loop/run.py` has always
written `claim_held_s`/`device_seconds_under_load`. The hand-built test fixture
invented the short names, so it agreed with the reader, disagreed with the
producer, and 41 tests passed while the one panel this surface exists for
rendered *"the loop published no held/busy seconds"* over a producer publishing
four of them every iteration. Two things changed: `HELD_KEYS`/`BUSY_KEYS` now
carry the producer's own spellings first, and an unmatched map yields
`unreported_reason` naming **which side is at fault** — no gpu map at all, a map
whose keys this READER does not know, or a map genuinely missing one half. The
old copy blamed the producer for a reader defect and sent the investigation to
the wrong repository. The guard is `tests/fixtures/autokernel_loop_status_sample.json`,
a body recorded verbatim from the running loop — not a cross-repo import, an
observation — cross-checked against the producer's own
`idle_fraction_while_claimed`, a field the reader never looks at, so a
right-shaped wrong pair of keys cannot pass.

### Two AK surfaces, merged into one (2026-08-30)

Separate producers justify separate pages; they do not justify two pages both
called *AutoKernel* with neither acknowledging the other. On 2026-08-30 the
operator read this on `/kernel`, while the rebuilt loop was 46 iterations in:

> AutoKernel loop / STOPPED / deployment `gpu-discovery-champion-v37` · last
> lifecycle event 2026-08-28 14:12:42Z (48 h ago) — authoring/build are
> event-silent by design

**Every clause was true of the producer it observed.** The controller genuinely
stopped. The defect was that a card labelled *AutoKernel loop* reported a
controller deployment, and no surface said the other one existed. A correct
reading of one producer was unreadable as anything but a claim about the other.

It took three passes in one day to get to the right fix, and the first two are
worth keeping on the record because each was a smaller, more plausible answer than
the one the situation actually needed.

**Pass one: make the two pages honest about each other.** `/kernel` grew a banner
above everything else that fetched `/api/loop` — the other surface's existing
route, no new reader, no re-derived freshness — and rendered `fresh` / `stale` /
`absent` / `malformed` plus an **unreachable** case, five distinct renderings, the
unreachable one saying explicitly that it was a fact about *this hub* and not about
the loop. The card was retitled "Controller deployment". The "event-silent by
design" excuse was made conditional, because it is true of a controller mid-stage
and false of one that stopped two days ago, and printing it unconditionally meant
the card explained away the silence of a producer the hub had *already* declared
`stopped_reporting` in `_freshness.watchdog` and never rendered. `/loop` gained a
link back — a link, not a fetch. And `chip` became a registry field rather than an
id hardcoded in `nav.js`, so the nav could say which row was live before you
clicked. Every one of those was a real improvement and none of them was the ask.
Two correct pages that describe each other accurately are still two pages, and the
reader still has to hold both to know one thing.

**Pass two: archive `/kernel` behind a banner.** Same panels, marked archived, out
of the nav. This is the answer that feels responsible and is not: an archive page
is still a navigable surface rendering stale numbers, and somebody lands on it.
The operator's actual ask was that this stop existing.

**Pass three, what shipped: merge.** `/loop` became *Kernel R&D*, `/kernel` became
a 301 to it, `static/kernel.html` was deleted and the `kernel` registry row
removed. The justification is that there was nothing live left to keep. The v37
controller's last lifecycle event was 2026-08-28 14:12 and it is superseded and
never coming back. `kernel_dashboard.json` was 16.8 d old. `kernel_progression.json`
needs two numbers, not one, and the distinction is the whole reason a merge was
defensible: its **file** age was 2.8 d — something was still rewriting it — while
its `observed_through` **data horizon** stood 16.7 d back and was not advancing. A
file being touched is not a producer making progress, and folding those two facts
into a single "age" is how a frozen campaign passes for a slow one. The one live
producer, the operator-gated champion bundle, moved to `/loop` and kept its own
envelope. Everything else is in git, in the handoffs and in the artifacts —
history does not need a route a human can land on and misread.

The data planes were still not merged. INF-66 P6 owns that rewrite, and one
contract's rewrite must not be another contract's outage: `/loop` imports nothing
from the producer and fetches nothing from `/api/kernel`.

Tests: `tests/test_dashboard_which_loop.py` was replaced by
`tests/test_dashboard_kernel_rnd_merge.py`. The old suite's assertions were
mutation-checked against pages that no longer exist — 13 of its 15 went red when
`kernel.html`, `loop.html`, `nav.js` and `registry.json` were reverted — and a
suite that pins the shape of a deleted page is a suite that has to be deleted with
it, not carried forward as passing.

**What the KNOWN GAP became.** This section used to record that `/kernel` rendered
numbers from producers with no freshness envelope at all — above all the
*Aggregate champion* `+48.9%`, read from `operator_gate_bundle.json`, for which
`_read_operator_gate_bundle()` computed no timestamp and no age, so it would have
rendered identically forever after that producer died. **That one is closed**, in
commit `7feec9d4`: the reader gained the four-valued envelope
(`fresh`/`stale`/`absent`/`malformed`), dated from the bundle's own timestamp where
it carries one and from file mtime otherwise, with `generated_at_source` labelling
which of the two it used so a reader is never told a filesystem fact in a
producer's voice. The card has since moved to `/loop` and renders that envelope
loudly rather than inside a disclosure. Authority answers *may this be shown*;
freshness answers *is it still true*; the old reader validated the first
meticulously and never asked the second.

That fix then overcorrected (2026-08-31): the 3-day wall-clock band was borrowed
from a STREAMING surface, and this producer is episodic — the live, still-current
bundle crossed its own file's third birthday and the card alarmed STALE, which
the operator correctly read as a broken card. The envelope is now
**subject-anchored** (see the `/api/loop` route note above): `relevant` /
`superseded` / `unverifiable` from git facts, with the wall clock demoted to an
informational age plus an extreme-age advisory. The dating machinery this
paragraph describes survives unchanged — it now dates the evidence rather than
alarming on it.

The other half is closed in a weaker sense and it is worth saying plainly: the
candidate-funnel and lane-hero cards *did* have envelopes and rendered them only
inside a collapsed `<details>`, and the `kernel_live` watchdog reached exactly one
card. Nobody fixed that. **It went away with the page.** A defect that stops being
reachable is not a defect that was understood, and if those cards are ever rebuilt
under P6 the envelope-inside-a-`<details>` mistake is available to be made again —
so it is recorded here as a lesson rather than struck out as resolved.

## Data model

* **State = parent directory** (authoritative). The one exception is the
  **Blocked** column, which is *status-derived*: an `active/` handoff whose
  `Status` begins with `BLOCKED`, plus rows in
  [`handoffs/blocked/BLOCKED.md`](../handoffs/blocked/BLOCKED.md).
* **Task progress** = GitHub checkboxes (`- [ ]` / `- [x]`). Files with none fall
  back to a `✅`-marker count (shown as a marker chip, no ratio); files with
  neither show no bar.
* The **board is a live per-request scan** — uncommitted handoff edits show
  immediately.

## Timeline & historical seeding

`build_handoff_timeline.py` reconstructs progress over time from
`git log -M -p` over `handoffs/` (one pass, ~1 s; **full rebuild every run**).

This repo's `handoffs/` git history begins at the **2026-02-25 monorepo split**,
which bulk-imported dozens of already-complete handoffs and hundreds of
already-`[x]` tasks in a single commit. To avoid piling all of that onto one week
and truncating the chart at the split, the generator prefers **self-reported
dates** over the git-commit date:

1. a **task completion** is dated by the `✅ YYYY-MM-DD` (or any ISO date) on the
   checkbox line;
2. else, for a file first imported already-checked, by the file's
   `**Updated**` / `**Created**`;
3. else by the commit that first shows the task checked.

Handoff **creation** uses `**Created**` (else git first-seen); a bulk-imported
terminal handoff's completion uses `**Updated**`/`**Created**`. The cumulative
`series` is rebuilt from each handoff's *(created → terminal)* interval, so it
extends back to true project origin (**2026-01-05**), not the split.

**Honest caveat:** completed work imported at the split that carried **no date
anywhere** (no inline `✅`, no `**Created**`/`**Updated**`) has no recoverable
completion date, so it is attributed to the import week (2026-W09). Everything
that carries a date is placed accurately.

### Daily open-box flow (`daily_flow`)

The primary trend chart on `/handoffs` plots **`daily_flow`**, produced by the same
artifact and the same hook (no new endpoint, so the `timeline` registry entry,
freshness envelope and `/api/health` probe already cover it). It replays a
`git log --first-parent -M -p` pass (first-parent so merge commits show their diff;
the replayed stock then equals the real tree, verified per file). One zero-filled row
per day to today: `open_stock` (open `[ ]` boxes in `active/`+`blocked/` at end of
day, net of removals), `ticked` (removed open box paired with an added `[x]`),
`new_open` (added open box with no removed open partner; text-similarity >= 0.75
pairs count as `reworded`, net zero), `born_ticked`, `removed_open`,
`closed_by_completion` (open boxes in a handoff the day it moved to `completed/` or
`archived/`) and `handoffs_completed`/`handoffs_archived`. The legacy `tasks_weekly`
and `handoffs_weekly` keys are unchanged in shape but now include zero weeks.

### Backlog graph ring = priority

The graph's node rings encode **priority**, not liveness (liveness is in the tooltip).
The page reads `priority` (0 lowest .. 1 highest), `priority_rank` (1 = highest) and
`priority_basis` from `/api/handoff_graph` (`handoffs/active/.index-graph.json`, no new
endpoint, same freshness envelope) and never derives them. No priority column exists in the
thin-row contract, so `scripts/handoffs/index_state.py::derive_priority` takes it from three
sources, in this precedence, and records the winner per node in `priority_basis.source`
(shown in the tooltip, with the tier, basis, blocker and the rows it gates):

1. `override` - `handoffs/active/backlog-priority.override.json`, **hand-edited by the
   operator**: `{"rows": {"INF-65": {"score": 1.0, "note": "why"}}}` (score 0..1, 1 = highest;
   optional `note`, `tier`, `blocker`, `basis`). Delete the entry to return to the generated
   value. `--check` validates the JSON and the score range.
2. `file` - `handoffs/active/backlog-priority.json` (tracked, generated: `generated_by`,
   `generated_at`, `method`, `tiers`, `rows.<ID> = {tier, rank, score, basis, unblocks,
   blocker}`). It is the operator's ordering method: inference rows packed by the
   `inference-backlog-scheduling` model (live > ready/decision-bearing > routine, operator
   holds pushed down with the blocker named), non-inference tasks that gate an inference task
   inheriting and ranking just above it, unblocked non-inference first (T1 gates compute, T2
   does not), blocked work following its blockers (T3/T7). Row priority = its best open item.
   An entry for a row with no open work, or an unknown id, is ignored; `--check` prints an
   ADVISORY when the file is >14 days old or open rows are missing from it.
3. `heuristic` - the original derivation, kept as the fallback for rows the file does not
   know: open work (rows with none sort last) > `CURRENT-CAMPAIGN.md` membership (row id or
   handoff stem named in the newest dated block = 2, an older block = 1) > number of open
   rows transitively gated through `dep` edges > ready before blocked. Fallback rows are
   scaled to sit below every file-ranked row. With no file at all the heuristic is used
   unscaled.

Ties share the best rank. Ramp: 5 stops
`#5468d8 -> #5a8fc0 -> #8c9a95 -> #c0b055 -> #ffe14a` (blue to yellow, monotone
luminance, safe for red-green colour blindness, each >= 3.9:1 against the dark page).
The page has only a dark theme. Dashed ring = file sits in `handoffs/blocked/`.
Test: `tests/test_index_state_priority.py`. **Regenerating `backlog-priority.json`** (do not hand-edit it; hand edits belong in the override file):

```bash
/usr/bin/python3 -I scripts/handoffs/backlog_priority.py            # writes handoffs/active/backlog-priority.json (~30 s)
/usr/bin/python3 -I scripts/handoffs/backlog_priority.py --check    # staleness / drift; exit 1 on problems, writes nothing
/usr/bin/python3 -I scripts/handoffs/backlog_priority.py --md /tmp/x.md   # also the full ranked list (T1..T7, rows)
python3 scripts/handoffs/index_state.py                             # then rebuild .index-graph.json
```

The generator reads every open box and index row from the repo plus the hand-kept table
`scripts/handoffs/backlog_priority_curated.json`: ~120 scored entries (decision-bearing and
live-compute items; `cls: live` is where the calendar state goes, because the generator does not
read the host), row weights, holds (DS41-1017, HIL-6, parked, pending-operator), subagent briefs, and
`done` entries for work finished but not yet ticked on main (excluded from the order, listed under
`done_pending_tick`). Refresh that table when the calendar moves or something completes, then
regenerate. `--check` fails when the file is missing, over 14 days old, lacks an open row, or its
tiers differ from a fresh build on more than 15% of rows. Tests: `tests/test_backlog_priority.py`.

### Keeping it fresh

```bash
bash scripts/handoffs/install_timeline_hook.sh
```

Installs a detached, best-effort `post-commit` hook (chained onto any existing
one) that regenerates `data/handoff_timeline.json` whenever a commit touches
`handoffs/`. The artifact is **git-ignored** (derived data). If the hook ever
stops running, the timeline's freshness badge turns `stale`.

## Tests

```bash
python3 tests/test_handoff_parser.py
python3 tests/test_handoff_timeline.py
python3 -m pytest tests/test_dashboard_panels.py \
                  tests/test_dashboard_panels_redteam.py \
                  tests/test_dashboard_activity.py
```

Stdlib `unittest` (pytest also discovers them). The timeline suite builds a
throwaway git repo and asserts the create → flip → move lifecycle, including that
inline `✅` dates override commit dates.

The AK6 suites are the registry, envelope, watchdog and fold; the **cross-repo
seam and the restart chaos test live in the producer's repo** (see above), because
only there can a real contract be assembled from the modules that own its facts.

**Run the panel suites under more than one interpreter.**
`discover_payload_functions` used `inspect.isroutine` to decide whether a
callable could be attributed to another module — and `isroutine(functools.partial(…))`
is `False` on Python 3.13 and `True` on 3.14. The 3.14 answer silently reopened
the evasion the predicate exists to close (`ghost_payload = partial(kernel_payload)`
became invisible to the totality test) on the interpreter `uv run` actually uses.
It is now `isfunction`/`isclass`, which are true only of Python-level `def`s and
classes; anything else is *counted*, so the registry has to account for it.

### Champion workload cells and compatibility scalars

The champion and operator-gated API blocks expose `workload_vector` as separate
source-attributed cells. A missing workload or producer-bound recipe is `null`
(UNKNOWN); the hub does not reconstruct a historical recipe. Their existing
`effect_fraction` and `headline` fields remain compatibility reference values,
not whole-champion standing. `legacy_scalar_scope` binds each to its recorded
cell, workload, metric and recipe where available and explicitly sets
`whole_champion: false`. Freshness and subject/baseline checks remain on their
original source blocks. Operator-gated observations carry no promotion authority.
