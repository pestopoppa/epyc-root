# Archived held AutoKernel daemon tracks (op-ak-hold, 2026-11-29)

## Track: agent-collab-rnd-harness

### Backlog
- [ ] **AC-CHECKPOINT-ALLOC — Implement and screen prefix-visible checkpoint-pruned allocation over a small frozen R&D harness pool.** PROPOSED, not execution/activation approval. The September 17 mapping assigned this outcome to AC-branch-per-agent, but a collaboration spec does not compare allocations. At the existing candidate/run-record and selector-replay seams, compare the pruned pool with matched incumbent repetition, unpruned diversity and simple repeated sampling on one nonpromotable workload. Freeze only presently supported actor/selector/context configurations, current evaluator/model/policy revisions and paired run/input identities; change allocation, not each arm's internal policy. Decisions may inspect only checkpoint-prefix progress. Use complete recorded continuations where available; missing or scheduler-dependent counterfactual continuations remain unsupported, never inferred from a selected parent's outcome. If the recorded pool cannot support the comparison, report the exact missing native fields and capture the smallest prospective paired pool through the existing isolated run harness rather than creating a new framework or fabricating a replay. Bind matched model-call, token, evaluator and wall budgets; charge failures, invalids, abstentions and pruning overhead. Retain per-run raw outputs and all dispatched outcomes; separate endpoint quality from anytime frontier. Choose checkpoints/pruning on a calibration prefix and freeze an untouched later seed/run holdout before scoring. Predeclare the stopping rule: no follow-on without correctness-preserving held-out improvement beyond local uncertainty at matched cost; incomplete support returns unavailable. Implement against fixtures first; any prospective inference/hardware run requires the normal campaign/resource authorization and VB-RI-OPS-WIRE's write-side capture. A positive screen warrants a separately reviewed bounded follow-on, not live allocation or kernel promotion. [Evidence and counter-coverage](../../docs/reviews/research-intake-earlier-applications-20261004.md); record discussion: intake-1444#record.

## Track: autokernel-restart-and-strip

### Backlog
- [ ] **AKU-15** **Add build/runtime disk expiry.** `deployments/*/builds/` (14 G) + `runtime/` (4.4 G) are
  pinned by `materialization.json` digests; `storage.expire_artifact` has zero callers. Also run
  `_recover_incomplete_attempt` at controller start for ALL incomplete attempts, not only on
  re-proposal (that is why 6 orphan worktrees survived). Not a crash — disk growth.
  - 2026-11-23 pipeline-mgmt (research `023eea7f4`): build expiry WIRED, runtime/ and recovery clauses NOT met. New `deployment_expiry.py` is the first caller of `storage.expire_artifact` (dry-run default; needs per-build `state/expiry-facts.json`, 30 d TTL, not named in state.json, no held lock; 5 tests pass; live dry run over 45 builds reclaims 0 until facts are written). Overlap with `scripts/safety/build_ttl.py` (`kernels/builds`, 7 d): disjoint paths, enforced by refusing `/mnt/raid0/llm/kernels`; neither calls the other. Open: (1) `runtime/` 4.4 G has no facts writer, so nothing expires there; (2) `_recover_incomplete_attempt` at controller start for all incomplete attempts is not done (6.5k-line controller, needs an owner); (3) no producer of expiry-facts.json yet. [no-belief: software]
- [ ] **AK-INST-3 (new, 2026-08-28) — AK-INST-1 is fixed in code but UNPROVEN end-to-end.** The
      lineage helper is unit- and mutation-tested, but no campaign has yet ridden it to a
      scientific attempt. v37 reached `sci=0` and was stopped deliberately (champion work had to
      finalize first, per the operator's standing sequencing rule), so the whole point of the
      fix — a champion-instrumented campaign passing preflight and spending screen budget — has
      never been observed. Relaunch against the finalized champion and watch to `sci >= 1`;
      **do not record AK-INST-1 as validated until a campaign banks a real screen.**
      - 2026-11-01 audit: current C5 descends from the reviewed instrument and retains its contract hash, but the latest witness remains `sci=0`. The champion launch hold permits only CH-27; AK-INST-3 needs a separately authorized campaign and a real screen. [Audit](../../artifacts/coordination/ni-post-a2-wrap-20261101/AK-INST-3-AUDIT.md). [no-belief: read-only source and scheduling audit]
  - 2026-11-19 (autokernel, bulk P2 pass; box stays OPEN): WAITING-EVENT: needs a campaign launch, and the AutoKernel launch HOLD (OP-AK-HOLD) is kept; no row may launch the AK loop. The named event is the operator lifting the hold for a relaunch on the finalized champion (C14 `eee3da838`), then watching to `sci >= 1`. Nothing buildable remains. [no-belief: hold status]

## Track: autokernel-rebuild-program

### Backlog
- [ ] **R18-D — recalibrate `bench.MEASURED_FLOOR_PCT["pp512"]`; until then no prefill verdict is
      backed.** `loop/bench.py:43`. The prefill row is still the superseded construction (p95
      |median effect| over subsets of ONE fixed 20-pair sample, which cannot exceed that sample's
      own tail), which is why the champion-vs-production pp512 row reported `decisive=True` on a
      +0.090% effect. The driver exists —
      `scripts/benchmark/autokernel_recalibrate_floor.py` has an `--apply` mode that rewrites the
      table. Needs a GPU window; **do not run it against run 19.**
      · history: notes moved to autokernel-loop-box-history-20261122.md
  - **2026-11-02 OBSERVATION (row `autokernel-r18d-pp512-v10-private-20261102`, `out/COMPLETE` + `out/results.jsonl`; NOT a decision-grade keep, box stays open):** the private v10 pp512 A/A campaign ran to completion (DeepSeek-R1-Distill-Qwen-1.5B Q4_K_M, anchor `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`, research `99301fa149af86a6f9743d2b0405c9234ba39586`, 20 pairs per condition, 40/40 invocations GPU-resident in each, peak VRAM 8.87 GB, 2 KFD processes). A/A median-over-median effects: SETTLED +0.274%, PREHEATED -1.329%, POST_BUILD +0.220%. Bootstrap floor by pair count: 1 pair 8.246%, 3: 5.926%, 5: 4.533%, 9: 3.598%, 20: 2.731% (vs the stale table row 0.029% for 20 pairs). Caveats that travel with it: (1) `clock_stable=False` in the residency record of every condition (sclk 800-1700 MHz observed), so the instrument was not clock-stable and the decision rule's "successful POST_BUILD" is not met; (2) POST_BUILD arm-a drift permutation p = 0.0095 (below 0.05; the other five arm tests were p = 0.35-0.99), i.e. arm A drifted by more than chance in that condition; (3) `calibrated=false` on all conditions, effect/floor unit = process; (4) the campaign self-declares `instrument_characterisation_not_a_claim`. The 2.731% floor is therefore a CANDIDATE value for review and re-adjudication, not a floor verdict, and `bench.MEASURED_FLOOR_PCT["pp512"]` is NOT updated. Next step stays: a clock-stable repeat (pin sclk or reject unstable windows) before any `--apply`. Evidence: `/mnt/raid0/llm/tmp/autokernel-rebuild/r18d-v10-candidate/out/{results.jsonl,aa-campaign.json}`. [belief: cc]
  - **2026-11-09 apr2 decided-rows (operator: re-run with clocks stabilised, stability check NOT loosened):** the Qwen3.8-27B Q8_0 capture row `vidya-r18d-aa-wire-20261104` also ended with `clock_stable=false` on all 136 invocations (sclk 800-1700 MHz, the card at `power_dpm_force_performance_level=auto`). Re-run row `vidya-r18d-aa-wire-20261109-r2` published at rank 35 (GPU, estimate 14,400 s, RAM 48 GiB, disk about 60 MB; smoke queued, not yet PASS). Its job (`/mnt/raid0/llm/tmp/vb-r18d-aa-wire-20261109-r2/job.py`) fails closed (precondition rc=5, re-checked at measurement start) unless the host policy reads `high`; the pin is root-owned and currently `auto`, so **the operator must pin it before the grant runs** (`echo high > /sys/class/drm/card2/device/power_dpm_force_performance_level`, as root; the pin is lost on reboot). Proof stays the existing instrument: `residency.sclk_mhz()` reads the achieved clock from hwmon `freq1_input`, `clock_stable` = min equals max. Stop-on-answer when all three conditions finish 20 clock-stable pairs and the sealed capture rederives; stop-on-futility on STOP/deadline, missing own-PID residency or an absent pin; gate-class = futility-only. [no-belief: row publication, nothing measured]
  - **2026-11-09 apr2 decided-rows, SUPERSEDES the r2 paragraph above (operator approved ONE sudo use for this row only):** row `vidya-r18d-aa-wire-20261109-r3` (rank 35, `--class gpu --gpu-quiet exclusive --claim-cpus 184-191`, shape gpu-q3, est 14,400 s, disk about 60 MB) replaces r2, so nobody pins by hand. Job `/mnt/raid0/llm/tmp/vb-r18d-aa-wire-20261109-r3/job.py`: refuses unless the level reads `auto` (exit 6; anything else means an earlier restore failed) and `sudo -n` works (exit 5); sets `high` inside the grant with the single write `sudo -n /usr/bin/tee <power_dpm_force_performance_level>` (fixed argv, read back, exit 7 on failure); restores `auto` via finally, atexit and INT/TERM handlers (exit 8 if the restore does not read back); records before/during/after in `out/clock-level.json` and one `CLOCK-POLICY before=.. during=.. after=.. restored=..` log line, which is the final level for the filing line. Smoke: `sudo -n` probe only, no clock change (the one approved use is the real run). Residual risk: SIGKILL, OOM or a crash skips the trap and leaks `high`; the next r3 start refuses on non-auto, and `/mnt/raid0/llm/tmp/vb-r18d-aa-wire-20261109-r3/check_clock_leak.sh` (read-only, exit 1 = leaked) must be run after the row's `.ended`/`.complete` and after any kill. A reboot resets the level to auto. [no-belief: row publication, nothing measured]
- [ ] **R22-5 — Boundary-length correctness matrix in the oracle (screen upgrade, from the
    · history: notes moved to autokernel-loop-box-history-20261122.md
    · Note 2026-11-24 (autokernel): code side complete on research main — gate `d2f84e997` (explicit `boundary_matrix_correctness`, unmapped ops refuse) and the tbo n_ok fix for `oracle=... OK` lines `55f9757cf`; `test_r22_5_boundary.py` + `test_tbo_parse.py` 10 passed. NOT ticked: remaining = rerun the r22-5-v1 corpus on CPU + gfx90a after MMID-Q8-N1-ODDM lands (live run). [no-belief: code audit, no measurement]
        - [ ] **RATIFY-MEAS-2 — THE SERVING INSTRUMENT HAS NO PROTOCOL ROW IN §2**, and every serving
          number this campaign quoted therefore cites none — including the floor and the gate that
          held the champion at `445e93a8`. Deliberately left OUT of RATIFY-MEAS-1 rather than smuggled
          into it: a new protocol needs normative annex text in `measurement/protocols/`, which is the
          same trust boundary and a decision of its own. Draft `P-SERVE-1` (recipe, residency proof
          per R23-60, `unit`, floor calibration n, gate rule) as a separate ratification. Until then
          the serving numbers are admissible only as observations by the §2 rule.
          - 2026-11-19 (autokernel, bulk P2 pass; box stays OPEN): P-SERVE-1 package PREPARED and apply-tested (not applied): `artifacts/operator/p-serve-1-decision-20261119.md`, annex `artifacts/operator/staged/p-serve-1-20261119.md` (sha256 e48cfbb5...a4d364), scripts `scripts/operator/ratify_p_serve_1_20261119.sh` and `run_p_serve_1_ratify_20261119.sh` (root 027ce1e21). Operator step, one line: `bash /mnt/raid0/llm/epyc-root/scripts/operator/run_p_serve_1_ratify_20261119.sh --operator <name>`. The annex records five enforcement gaps for the AutoKernel owner (legacy v1 floor accepts any n; residency not a gate input; floor with no recipe_hash is used; legacy_v1 row has no binary digest; headline admissibility lives in production.py not serving_gate.py). [no-belief: ratify package prepared]
      - [ ] **R23-48 — LEAVE-ONE-OUT ARM PER ACCUMULATED LEVER, run whenever the champion changes**
        (INF-70 finding relayed 2026-09-07 while run 29 was down). Verified: the loop A/Bs each NEW keep
        against the accumulated tip but never re-measures a PRIOR keep (`grep -rn "leave.one.out|re-?test|
        ablat" loop/` → nothing). INF-70 measured the failure this design hides: a lever that passed a
        26-arm study at +1.0% turned **−1.39%, sign-stable over 3 rounds**, after two later levers removed
        the stall it was paying for — *levers interact through what they remove*. GPU interaction classes
        differ (occupancy / bandwidth / launch overhead) but the shape is identical. Design: on each
        PROMOTE (champion-of-record advance) build one arm per accumulated keep with that keep reverted
        (`git revert --no-commit <keep>` in a detached worktree, incremental build via the object-digest
        path), paired A/B vs the champion at the calibrated floor; a keep whose removal is neutral-or-
        better is a candidate DROP (dropped keeps go to `experiments.md` as `retracted_by_loo` with the
        two sample vectors, never silently). Cost bound: n_keeps arms per promotion, not per iteration.
        Corollary already true here and to keep true: the headline is the assembled-stack A/B, never the
        product of solo deltas — the accumulator's `compounded_bench_pct` is a product ESTIMATE and must
        stay labelled as such on the dashboard (INF-70: product-of-solos predicted 1.50, measured 1.69;
        second stack sub-additive). Not applicable: page-cache eviction (models are VRAM-resident) and
        hot-server arm switching (reload is cheap on GPU). Evidence: `handoffs/active/cpu-decode-roofline-
        program.md` (CHAMP-2, SYNC-15), `wiki/benchmark-methodology.md` → *Measure the stack, not the parts*.
        · history: notes moved to autokernel-loop-box-history-20261122.md
- [ ] **R23-25 — route hypotheses to a rung by MECHANISM FAMILY, not uniformly.** Follows from
      R23-24. A screen-rung verdict is only informative for mechanisms whose effect is
      size-INDEPENDENT (removing redundant work, algebraic simplification, fewer dispatches).
      For size-DEPENDENT families — launch geometry, occupancy, wave/thread-block counts, tiling —
      the 1.5B verdict is uninformative and today's evidence suggests it can be anti-informative.
      Proposal: mark those families to SKIP the screen and go straight to the confirm rung,
      accepting the higher per-attempt cost in exchange for a verdict that means something.
      Decide after R23-23's bisect names the culprit family.
      **APPROVED + ARMED 2026-09-02** (operator: "approved"). Tool:
      `scripts/benchmark/headline_on_confirm_rung.py` (research `HEAD`) — reuses the loop's own
      `production.refresh` + `bench.compare`, so the bundle is schema-identical and carries
      R23-11's `model` provenance field (the absence of which made the screen-rung headline
      unreadable in the first place). Floor re-keyed via `noise_floor_pct` to the 27B: **0.949%**
      at 20 pairs, not the 1.5B's 0.668%. Dry-run green; BOTH refusals mutation-tested live —
      provenance mismatch (rc=2) and uncalibrated surface (rc=3, proven against dec-b8 while its
      calibration was still running). Baseline reuses the cached `v9v-build-base` (no rebuild).
      SEAM ORDER: DFlash2 smoke first (~10 min, gating for run 24), then this (~1 h, dec-b4).
      · history: notes moved to autokernel-loop-box-history-20261122.md
- [ ] **R24-7 — keep-drought trigger → clean-context diagnostician (advisory, never a gate).**
      **Trigger:** K consecutive measured candidates fail to keep (K pre-registered), or the window-best effect stays
      inside the floor.
      **Action:** ONE stateless actor call. It reads only `experiments.md`/db, hotspots, `program.md`, the champion
      diff, gate-parameter history and (when landed) AK-PM-17 records. It writes a plan artifact into
      `hypotheses/inbox/` containing:
      · history: notes moved to autokernel-loop-box-history-20261122.md
      - 2026-11-23 R24-7 (pipeline-mgmt, ruling: advisory only, never a gate; research `96147502e`): `keep_drought` now declares `ADVISORY_ONLY` and `FORBIDDEN_VERDICT_KEYS`; 6 new tests (16 pass) assert Fired is always advisory and frozen, no result carries a verdict/gate key, rows and a gate decision are never altered, the module exposes no gate surface, and a plan carrying a gate is refused. NOT ticked: the exit criterion still needs the real run-18/run-24 experiments.db retrodiction and the defect-naming half (no such store on disk; the live actor call is unbuilt). Resume: `retrodict` on those stores.
      - a diagnosis against the checklist {repetition, wrong bottleneck, instrument/anchor broken, surface
        anti-correlated with production, exhausted rung};
      - ranked actions;
      - do-not-try entries with experiment ids.
      **Exit criterion before any build:** retrodict it from `experiments.db` on run 18 (post-11:03 segment: 122
      unkeepable candidates, unnoticed for 6 h, :99-113) and run 24 (116 measurements, 0 keeps, :1432-1438). It must
      fire within the first 20 non-keeps and name the anchor defect or the surface anti-correlation, or it is not built.
      **Warrant:** the auto-gpu-kernel loop's research agent fired on exactly these conditions and produced 4 of its
      largest late wins. That evidence is uncontrolled: 6/19 keeps is about the base rate (intake-1425#record).
      Zero compute.
- [ ] **R24-10 — randomized multi-draw arm for near-tie ops (rider on R22-5).** For selection and near-tie ops
      (ARGMAX, TOP_K, sampler paths), run N ≥ 100 fresh input draws per boundary case instead of one fixed input, and
      record a mismatch rate. A 3-draw oracle misses a p=0.015 failure 95.6 % of the time. LLM-CUDA's agent-assisted
      top-k passed its 3-trial check and then failed 2 workloads in the contest's own evaluation (intake-1427#record).
      This is the same defect class as our `-funsafe-math` greedy-argmax flip (:1021-1023). Cost: test-backend-ops scale.
      · history: notes moved to autokernel-loop-box-history-20261122.md
      - Note 2026-11-19 (autokernel): row `r24-10-multidraw-gpu-20261119` PASS: 100 fresh-input draws x 177 ARGMAX/TOP_K default-corpus cases on production v10 (ROCm0 vs CPU), 0 mismatches, 0 refused, rate_upper_95 = 0.0295 per case. NOT ticked: sampler paths and the R22-5 boundary cases are not covered (R22-5 set has no ARGMAX/TOP_K); remaining = a multi-draw arm for sampler paths. [belief: cc]
- **[declined: ws58 2026-11-03 content-review: its own text: fold into R23-13/R23-43, do not open a new row]** **R24-11 — production dispatch-shape census rendered to the planner.** Fold this into R23-13 / R23-43; do not
      open a new program. R23-13 already produces production dispatch tables.
      1. Check whether those tables carry (op, quant, ne11 bucket, n_embd, call share); if not, extend them.
      2. Render the table into the planner bundle next to hotspots.
      3. Give critic pass 1 a rejection ground: *"the mechanism specialises a shape with < X % production call share."*
      Warrant: our ne11=1 / n_embd=1536 keeps never fired in production (:1069-1083, R23-5). GEMM People's per-class
      regression guard caught a −8.5 % cross-class regression on a change that was flat on its target
      (intake-1431#record). The census stays optional planner input, because the zero-profiler arm is mandatory
      (`agentic-rocm-kernel-authoring.md:5-7`). GPU only if the tables need regenerating.

## Track: autokernel-unified-surface-program

### Backlog
  - [ ] **AKU-28** LIVE GPU leg: GPU clearance review and fresh generation telemetry from a real serving-owner run; needs serving-owner grant (no park of :8083 by this session). Parent box stays open.
        · class: non-inference
        · done when: the GPU clearance review and fresh generation telemetry from a real serving-owner run are recorded on this box
- **[declined: ws58 2026-11-03 content-review: custody residue]** Publish the ROOT-reviewed exact original35 corpus and new native verification record at the owned paused boundary, retaining original failures and grade qualifications.
- [ ] **U3-SEED — specify the RUNTIME_CONFIG arm type against the THP instance**: session-unit paired
      launches, spread reported with the point estimate, a variance-reduction keep grammar, and the recipe
      hash in the epoch. Do it before authoring any RUNTIME_CONFIG hypothesis. **2026-09-15 audit:** paired
      separate-process launches, recipe identity and reporting-only spread already exist. Runtime admission
      cannot be completed until OP-AKU-U3 selects the variance estimand/test, alpha/N/multiplicity treatment
      and mean-throughput guard; `_spread()` explicitly has no decision authority. Recommended narrow rule:
      log ratio of candidate/anchor downside semideviation, one-sided paired-bootstrap 95% upper bound < 0,
      n ≥ 14 launches/arm, plus throughput 95% lower bound above minus the applicable session-unit floor.
      Keep p95 deviation as reporting only.
      · history: notes moved to autokernel-loop-box-history-20261122.md
- [ ] **U3-DEFAULTS-b — carry a PER-SURFACE recipe on the champion record.** R23-58 makes the champion
      `ef81196d5` + *CPU* recipe (shim ON) + *GPU* recipe (shim NOT set). `champion.py`/`Bundle` can express
      one recipe per champion, which is now demonstrably under-specified. Extend the record to key the
      recipe by surface, and make the gate refuse a measurement whose (surface, recipe_hash) pair does not
      match. Ties to R23-59 and R23-55 (`unit`).
      · history: notes moved to autokernel-loop-box-history-20261122.md
      · gate: none
  - [ ] **U4-SEQ — hold admission control until the operator's three gates clear**, then hand this section's
        evidence (both degradation directions, the 1-in-6 disturbance tax, *"region-lock serialises those who call
        it; nothing constrains those who don't"*) to the operator as the design input. Gates: champion finalised →
        promoted to production → host reboot. Nothing in U4 is buildable before that, and this row exists to record
        the sequencing, not to authorise work.
        > **Off-the-shelf admission check — CLOSED (research-intake 2026-09-15).** gflow @598fa6e0
        > (intake-1369#record), pueue @193ed226 (intake-1382#record) and task-spooler ts-1.0.4 / justanhduc
        > @1522ab0f (intake-1383#record) were checked. None models CPU cores, CPU sets, NUMA regions or DRAM
        > bandwidth: admission is a COUNT of slots. Inputs for the operator's OP-41 design, not decisions:
        > (i) a typed waiting reason on every queued ticket, surfaced to agents; (ii) foreign occupancy
        > marks a slot unavailable and names the pid, plus an operator ignore list (bandwidth stays
        > invisible to any occupancy screen); (iii) submit-time refusal with a reason string; (iv)
        > event-driven wake instead of polling; (v) a persisted override that halts admission without
        > touching running work; (vi) a read-only vs MUTATES agent-tool split with preview twins; (vii)
        > region-as-queue cannot express overlap, so the broker's resource must be a set with overlap
        > semantics; (viii) every count-slot queue backfills past a head job that does not fit, so
        > exclusive-window starvation is structural and needs head-of-line reservation; (ix) task-spooler's
        > grant-then-client-runs model keeps the caller's env (per-tree LD_LIBRARY_PATH) but conflicts with
        > U4 rule (b), broker-owns-lifecycle; that choice is the operator's. (x) cgroup-v2 cpuset
        > confinement (intake-1397#record): host-root systemd AllowedCPUs=/AllowedMemoryNodes= on
        > system.slice, user.slice and a bench slice kernel-enforces CPU placement for every userspace task
        > outside the root cgroup, including containers and host sessions that never call cpu_region_lock; a
        > partition root (cpuset.cpus.partition=root|isolated; unit directive only in systemd >= 261) adds
        > sibling-proof CPU exclusivity. It does NOT confine DRAM bandwidth (the MEAS-6 channel), shared L3
        > per CCD, SMT siblings unless both are reserved, IRQs or per-CPU kthreads; memory nodes are never
        > exclusive; outsiders can never get zero CPUs, so a full-host recipe gains nothing; it cannot be
        > built from inside the devcontainer. Options for the operator's design, no decision: A static
        > complementary slices; B partition root on the bench slice; C per-window systemctl set-property
        > --runtime narrowing; D resctrl MBM/MBA, the only kernel mechanism on the bandwidth channel (1/8
        > GB/s per L3 domain, effect on this host unmeasured, needs its own A/A); E status quo (cooperative
        > lock plus the labelled tax). Our cpu_region_lock is a 50 ms non-blocking poll with no FIFO and
        > shares the starvation exposure. Authorizes no broker, slice, cgroup or resctrl work.
        > **Evidence added 2026-09-24 (production-serving angle, not previously represented above):** DS41
        > run 8's full-host CPU-floor calibration held the whole CPU region ~13:43Z→15:32Z (stopped by the
        > operator), during which production frontdoor `/chat` placement timed out (HTTP 504) — the REPL
        > layer masked this as a model-quality regression ("all comments" no-progress failures) until fixed
        > (orch `32a52fba`), and a first OP-51 A/B ran invalid inside the same window before being repeated
        > clean once the region was free (`handoffs/active/routing-program.md` TD-21.1a). This is the
        > same cooperative-lock-has-no-priority-tiers gap E above already names, sharpened to a concrete
        > production-availability cost (not just a research-arm cost/tax): the standing behaviour has no
        > notion that a production role's admission request should ever outrank a research calibration's.
        > Filed as evidence for the operator's OP-41 design, per U4-SEQ's own instruction, not as a new
        > decision or a broker-build task — OP-41's "no action now" ruling already covers this exact space
        > and remains unchanged by this incident.
- [ ] **AK-CPU-AA-CALIB-Q-A3B — A3B CPU frontdoor quarter A/A noise floor** [inference] What are the screen and serving floors of the CPU decode instrument for the A3B frontdoor at the quarter shape (24t, one node, quiet host, unit=process, n>=24 pairs), feeding AKX-ALL-6 noise floor per target? model: Qwen3.6-35B-A3B-MTP-Q8_0 (served recipe np1/32768/q8_0 KV, MTP n-max 4); build: C18 store cpu-20261122-74c18e2d8-c18 in both arms; metric: per-step decode cost ms = predicted_ms/(predicted_n - draft_n_accepted) at P4K (all launches) and P32K (first 12 pairs), lower floor = better instrument; stop-on-answer: 24 valid pairs (48 launches) -> CALIBRATED / CALIBRATED_CONTENDED / DROP(<clauses>); stop-on-futility: missing input, wrong grant or >8 invalid launches; gate-class = futility-only; row `ak-cpu-aa-calibration-q-a3b-20261122`. est 13500 s.
      · done when: out/RESULT.json status=complete with verdict CALIBRATED*, DROP(...) or FUTILITY_*, folded through cpu_aa_calibration.build_record
      · result (2026-11-23, autokernel; row `ak-cpu-aa-calibration-q-a3b-20261122`, rc 75 partial-native-stopped 01:35Z, RESULT.json status=partial, verdict null; filer recorded WITHDRAWN, no finished RESULT): NOT done, 33 of 96 launches (P4K 16 pairs, P32K 12 pairs), label co-tenant, foreign busy p95 max 49.3 %; verdict_if_final DROP(launches invalid/missing: 15; P4K valid pairs 16 < 24). Partial A/A steps 125-264 ms are contended, not a floor. Box stays open: resume on a quiet quarter. Evidence `/mnt/raid0/llm/tmp/ak-cpu-aa-calibration-q-a3b-20261122/out/RESULT.json`. [no-belief: partial contended, no verdict]
    · *(autokernel 2026-11-25, stale-smoke triage)* row `ak-cpu-aa-calibration-q-a3b-20261124` smoke FAIL 26 h stale; still needed (box open), NOT republished by hand. Root cause: `job.py` smoke() called launch() at pair 0 with a texts dict holding only P4K, but launch() adds the P32K surface for pair<12 -> `KeyError: 'P32K'` (rc=1, 217 s). Decl for `mk_ak_row gate new` (build = current C21/C22 CPU store, not C18): `/mnt/raid0/llm/tmp/ak-cpu-aa-calibration-q-a3b-20261124-decl.md`. [no-belief: row triage note]
- [ ] **AK-CPU-AA-CALIB-Q-C18 — Q38FN quarter A/A floor on the C18 champion** [inference] What are the screen and serving floors of the Q38FN CPU decode instrument on the C18 champion store at the quarter shape (24t, quiet host, n>=24 pairs), now that every CPU speed row builds on C18? model: Qwen3.8-Flash-Next UD-IQ4_XS + shared MTP Q8_0 (Q38FN); build: C18 store cpu-20261122-74c18e2d8-c18 in both arms; metric: per-step decode cost ms at P4K and P32K (all 48 launches), lower = better; stop-on-answer: 24 valid pairs -> CALIBRATED / CALIBRATED_CONTENDED / DROP(<clauses>); stop-on-futility: missing input, wrong grant or >8 invalid launches; gate-class = futility-only; row `ak-cpu-aa-calibration-q-c18-20261122`. est 24660 s.
      · done when: out/RESULT.json status=complete with verdict CALIBRATED*, DROP(...) or FUTILITY_*, folded through cpu_aa_calibration.build_record
      · result (2026-11-23, autokernel; row `ak-cpu-aa-calibration-q-c18-20261122`, rc 75 partial-native-stopped 02:38Z, RESULT.json status=partial, verdict null; filer recorded WITHDRAWN): NOT done, 31 of 96 launches (15 pairs at P4K and P32K), label co-tenant, foreign busy p95 max 48.1 %; verdict_if_final DROP(launches invalid/missing: 17; P4K valid pairs 15 < 24). Box stays open: resume on a quiet quarter. Evidence `/mnt/raid0/llm/tmp/ak-cpu-aa-calibration-q-c18-20261122/out/RESULT.json`. [no-belief: partial contended, no verdict]
- [ ] **RKA-A3B-D-REMEASURE-Q — A3B CPU MTP draft length D2 vs D4 at the quarter shape** [inference] At the quarter shape (24t, one NUMA node), is MTP draft length D=2 faster end to end than production D=4 at 4k and 32k on a verified-quiet quarter? Child of RKA-A3B48-D-REMEASURE; replaces the 48t r2-r6 rows (STOP-torn request misfiled as FUTILITY_INPUT, window ran out on 1400 s cells, contamination threshold disabled in r6). model: Qwen3.6-35B-A3B-MTP-Q8_0 (frontdoor recipe, -c 32768); build: C18 store cpu-20261122-74c18e2d8-c18; metric: ms/token = predicted_ms/predicted_n, lower is better; ABBA x4 rounds, fresh server per (round, arm, depth), foreign busy p95 >= 25% invalidates a unit (one rerun); stop-on-answer: after round 4 RECOMMEND_D2 iff gain >= 5% at 4k and 32k with CI lower bound > 0 in every valid round (>= 3 valid), else DEPTH_ADAPTIVE / KEEP_D4 / NO_RECOMMENDATION; stop-on-futility: < 3 valid rounds reachable (FUTILITY_CONTENDED), FUTILITY_INPUT / WRONG_GRANT / PROOF; measure only, any recipe change goes to the operator; row `rka-a3b-d-remeasure-q-20261122`. est 14460 s.
      · done when: out/RESULT.json complete=true with verdict RECOMMEND_D2 | DEPTH_ADAPTIVE | KEEP_D4 | NO_RECOMMENDATION | FUTILITY_*
      · result (2026-11-23, filed inconclusive by autokernel; row `rka-a3b-d-remeasure-q-20261122`, job verdict FUTILITY_CONTENDED after round 2/4, 0 valid rounds; evidence `/mnt/raid0/llm/tmp/rka-a3b-d-remeasure-q-20261122/out/RESULT.json`): two causes. (1) DEFECT: all 8 32k units (incl. reruns) FAILED HTTP 400 — server: `request (33543 tokens) exceeds the available context size (32768 tokens)`; the 32k prompt does not fit -c 32768, so no round could ever be VALID. (2) Contention: 4k units foreign busy p95 35-39% (threshold 25%); only r2-D2-4k was VALID (p95 3.3%, 37.8 ms/tok; contended 4k medians D2 39.6-42.5, D4 42.7-44.6 ms/tok — not evidence). Bearing on the served A3B draft depth: none — no D2-vs-D4 gain was computed, production D=4 stands. A successor must trim the 32k prompt to fit 32768 incl. 256 gen tokens (or raise -c) and smoke-check prompt_n before rerunning. [receipt-ack: rka-a3b-d-remeasure-q-20261122 INCONCLUSIVE — 32k prompt overflows ctx + contended quarter; box stays open] [belief: cc]
      - [ ] checkpoint (2026-11-23): fix the 32k prompt build in the successor's job.py so prompt_n + 256 <= 32768 (assert in smoke), then republish the quarter row; box closes on its verdict. Prepared 2026-11-23: row `rka-a3b-d-remeasure-q-20261123-r2` (supersedes -20261122) keeps -c 32768, trims only 32k k=2 token-exact (33542 -> 32370 tok, 105600 -> 101887 chars), smoke asserts all 8 prompts fit, live 400 overflow = FUTILITY_INPUT; published, queued for smoke behind E5.
      · result (2026-11-23, autokernel; row `rka-a3b-d-remeasure-q-20261123-r2`, rc 75 partial-native-stopped 03:52Z after 8 of 16 units, no RESULT.json; filer recorded WITHDRAWN): NOT done, no verdict (rule needs >= 3 valid rounds). The 32k overflow fix held (no HTTP 400). Round 1 all 4 units VALID (D2-32k rerun after INVALID_CONTENDED p95 31.5 %); round 2 has 3 of 4 units (D2-32k missing). Interim only, 4 prompts each: r1 gain D2 vs D4 +0.3 % at 4k, -1.6 % at 32k; r2 +6.4 % at 4k. Production D=4 stands. Box stays open: resume r2 D2-32k and rounds 3-4 on a quiet quarter. Evidence `/mnt/raid0/llm/tmp/rka-a3b-d-remeasure-q-20261123-r2/out/results.jsonl`. [no-belief: partial, no verdict]
- [ ] **AK-BW-CENSUS-R2-NOTSERVED-CLASSES** [non-inference] Decide which other r2 stock-path classes (ak-27b-verify-kernel-roofline-census-gpu-20261124-r2) are not served by the V5I path: vk_launch_tail, gv_fattn, vk_gated_delta_net, vk_actquant. For each, replace the r2 record with the served profile's family ms where the served path differs; mark it not_served (kept, unranked) where the served path has no such kernel; leave it only with a recorded reason it is the same kernel. AutoKernel decides. NEEDS-OWNER
      · done when: each of the four classes carries a recorded served/not_served decision with its evidence (served profile family or kernel name) in census_update.py or the census JSON, the regenerated GPU table ranks no not_served class above a served record, a test covers the lane assignment, and the re-apply is committed
      · gate: none
- [ ] **AK-BW-CENSUS-27B-STEP-REBASE** [non-inference] Rebase the 27B GPU surfaces' step basis from the C18 45.7 ms (loop/census_update.py STEP_MS['27b-df2-mi210']) to the served profile's 64.23 ms (ak-27b-served-decode-profile-gpu-20261125 RESULT), so the 27B GPU surface shares (share of step, recoverable ms) are against the step the served path actually runs. Needs a mapping from served family to parity op.
      · done when: a test asserts the 27B surfaces' step_ms comes from the served RESULT (not the fixed 45.7), with the served-family to parity-op mapping defined in census_update.py/census_extract.py, and the census re-apply is committed
      · gate: none
- [ ] **AK-CPU-QUARTER-CEIL-ALL — measure the quiet read ceiling on q0, q1 and q2, plus the 3-quarter concurrent aggregate** [inference] The 112.9 GB/s quarter-24t ceiling (AK-CPU-QUARTER-READCEIL) comes from one q2 pass, while quiet q0/q1 ceil-pre reads are 120-123 GB/s, so every "% of ceiling" carries up to 9 % quarter bias. Run bench_readbw (sha 9e379493) at 24 threads, membind to the own node, 5 runs per quarter alone (q0, q1, q2), then all three quarters concurrently to get the per-quarter contention discount. Source: `/mnt/raid0/llm/tmp/ak-cpu-bw-attainment-20261123/ANALYSIS.md` §1, §4. model: none (synthetic read kernel); build: inputs/bench_readbw; metric: read-sum GB/s per quarter (higher = more bandwidth) and concurrent fraction of solo; gate-class = diagnostic.
      · done when: per-quarter ceiling_gbs (CV <= 5 %, SMT probe p50 <= 15 %) and the concurrent per-quarter fraction are filed, and census_update CPU_DEFAULTS keys the ceiling by quarter (or by the documented min), with the choice recorded.
      · gate: none
      · stop rule: question = what is the quiet read ceiling per quarter and how much does it drop when the other two stream? stop-on-answer when q0, q1, q2 each have a valid 5-run pass and one concurrent pass is filed; stop-on-futility on FUTILITY_CONTENTION (3 invalid passes on one unit), missing input or wrong grant.
      · pointer: `/mnt/raid0/llm/tmp/ak-cpu-bw-attainment-20261123/ANALYSIS.md` (§4 row 1). Row `ak-cpu-quarter-ceil-all-20261123`.
    - [ ] **AK-CPU-A3B-ATTN-CORE-FUSE — fuse the A3B attention core on CPU** [inference] draft candidate: attention_core is 2.10 ms (5.2 %) of the step (50 % cut would be about 1.05 ms). Fuse the softmax/attention core ops where the graph allows. model: Qwen3.6-35B-A3B-MTP-Q8_0; metric: plain greedy d1k decode tok/s (higher = better), bit-identical.
      · done when: a quiet quarter-24t ABCCBA row files plain d1k tok/s with a KEEP/DROP verdict (KEEP iff the 95 % CI lower bound > 1 and stream digests identical).
      · build plan 2026-11-25 (autokernel; no knob exists: the C22 levers and C21 stores carry only FA accumulator knobs `GGML_FA_VKQ_*`/`GGML_FA_SPLIT_KV`, and `GGML_FUSED_DECODE_ON` is the qwen4exp (Q38FN) fused path, not A3B): first split the 2.10 ms attention_core by node from the r2 profile (FLASH_ATTN_EXT vs the q/k norm, rope and permute/cont nodes around it), since at d1k, np1 the FA kernel itself reads only ~1k KV rows. Then, on a fresh `llama.cpp-experimental` branch off current production + C22, add `GGML_CPU_ATTN_CORE_FUSE` (default off) that folds the per-head q/k RMS norm + rope into the FA kernel's Q/K load on the decode path (n_tokens == 1), removing those nodes and their barriers, with a test-backend-ops case comparing knob on/off bit-exactly. Gate it with the same quarter OFF/OFF2/ON N=12 row. Not built tonight. [no-belief: planning]
    - [ ] **AK-CPU-A3B-KV-APPEND-ELIDE — elide the KV-append copy (copy_rows_kv) on CPU** [inference] draft candidate: copy_rows_kv is 1.72 ms (4.3 %) of the step (50 % cut would be about 0.86 ms). Write K/V straight into the cache slot instead of a separate copy node. model: Qwen3.6-35B-A3B-MTP-Q8_0; metric: plain greedy d1k decode tok/s (higher = better), bit-identical.
      · done when: a quiet quarter-24t ABCCBA row files plain d1k tok/s with a KEEP/DROP verdict (KEEP iff the 95 % CI lower bound > 1 and stream digests identical).
      · build plan 2026-11-25 (autokernel; no knob exists: `LLAMA_KV_ROWS_NO_ATTACH` is the CUDA FA row-list switch and `GGML_CPY_BALANCE` only rebalances the SSM state copy): the K/V append is SET_ROWS from the post-rope K and the V projection into the cache view, a separate node per layer. On a fresh experimental branch add `LLAMA_KV_APPEND_FWD` (default off): at graph build for n_tokens == 1, point the rope output (K) and the V MUL_MAT output straight at the cache slot view for the current cell (the slot index is known at build time for np1), so the SET_ROWS nodes vanish; fall back to SET_ROWS when the cell is not contiguous, the KV type differs from the producer type (q8_0 KV: the quantize must stay, so the gain is only the separate pass) or the graph is reused. Test: cache contents and stream digests bit-equal on/off. Gate with the quarter OFF/OFF2/ON N=12 row. Not built tonight. [no-belief: planning]
    - [ ] **AK-CPU-A3B-GDN-RECURRENCE — reduce the A3B GDN recurrence cost on CPU** [inference] draft candidate: gdn_recurrence is 1.66 ms (4.1 %) of the step. Look for a faster or fused recurrence kernel path (overlaps AK-CPU-GDN-STATE-FWD, which targets the state copy round trip, not the recurrence arithmetic). model: Qwen3.6-35B-A3B-MTP-Q8_0; metric: plain greedy d1k decode tok/s (higher = better), bit-identical.
      · done when: a quiet quarter-24t ABCCBA row files plain d1k tok/s with a KEEP/DROP verdict (KEEP iff the 95 % CI lower bound > 1 and stream digests identical).
      · build plan 2026-11-25 (autokernel; no knob exists for the recurrence arithmetic: `GGML_CONV_STATE_FWD` targets the conv-state copy (its own row r3), `GGML_Q38FN_GDNPROJ_FUSE` fuses the projection MUL_MATs, `GGML_CUDA_GDN_STATE_BF16` is CUDA-only): profile the CPU GATED_DELTA_NET kernel at np1 (per head: S = S*g + k^T(beta*(v - S k)), S is 128x128 f32 per head) for its vector width and thread split. On a fresh experimental branch add `GGML_CPU_GDN_FAST` (default off): split heads across threads with no cross-thread reduction, keep each head's S rows in L1/L2 across the two passes (S k then the rank-1 update) in one fused AVX-512 loop instead of two sweeps over S. Same operation order per element -> bit-identical; test-backend-ops GDN case on/off. Gate with the quarter OFF/OFF2/ON N=12 row. Not built tonight. [no-belief: planning]
- [ ] **AK-CPU-GDN-STATE-FWD — elide the GDN recurrent-state GET_ROWS/CPY round trip on CPU (bit-identical)** [inference] (build done: fork branch `llama.cpp-experimental-gdn-state-fwd-20261123` @ ec9f60a28, store `cpu-20261123-ec9f60a28-gdn-state-fwd`; row `ak-cpu-gdn-state-fwd-20261123`) Census: the state copies cost 1,705 prof-µs/eval on A3B (`T/a3b-cpu-gap-census-20261122-r2`) and 4,338 on Q38FN (`T/ak-q38fn-cpu-gap-census-20261122`), i.e. 252 / 453 MB/step of DRAM traffic (8 % of the weight stream). Build `GGML_GDN_STATE_FWD` (default off) on a fork from C20 0e13b0897: plan-time forwarding lets GATED_DELTA_NET read the state through the GET_ROWS index and write straight into the cache slot, skipping the GET_ROWS, the CPY and the identity memcpy. Spec: `T/ak-cpu-nonweight-levers-20261123/PLAN.md` §4.1.
      · done when: test-backend-ops GDN + forwarding graph cases bit-equal knob on/off, stream digests identical on A3B and Q38FN, and a quiet quarter-24t ABCCBA×3 row files plain d1k tok/s for both models with a KEEP/DROP verdict (KEEP iff CI lower bound > 0 and C matches A within the A/A band).
      · gate: none
      · stop rule: question = does GGML_GDN_STATE_FWD=1 raise plain greedy d1k decode tok/s (A3B Q8_0, Q38FN UD-IQ4_XS, quarter-24t) bit-identically? expected +2.5-4.4 % vs A/A band about ±1.2 %, 6 pairs per model. stop-on-answer when all 36 ABCCBA launches are valid (CI lower bound > 0 on both models, or the CI excludes +1 %); stop-on-futility on stream-digest mismatch, knob not engaged, or the quiet guard failing on two launches; gate-class = futility-only.
  - 2026-11-25 (autokernel) NOT TICKED, row `ak-cpu-gdn-state-fwd-20261123-r2` filed inconclusive FUTILITY_CONTENTION (`/mnt/raid0/llm/tmp/ak-cpu-gdn-state-fwd-20261123-r2/verdict.json`): host CPU contention, no usable measurement, no effect size. Needs a rerun on a quiet host. [no-belief: futility, no measurement claim]
- [ ] **AK-Q38FN-CPU-C22-LEVERS — Q38FN versions of the A3B C22 CPU lever gates (conv-state, IQK Q8_0, tiny-op barrier cap, QSPLIT_MIN)** [inference] model: Qwen3.8-Flash-Next UD-IQ4_XS (Q38FN), CPU plain greedy np1 d1k, quarter q1 24t (opposite IO-die half from the q2 A3B rows); store `cpu-20261124-a3d98f289-c22-levers`. One row per knob, harness = the A3B sibling's (interleaved OFF/OFF2/ON, N=12, A/A contention guard), changed to one resident 88 GB server at a time (fresh per visit). Rows `ak-q38fn-cpu-conv-state-fwd-20261125` (GGML_CONV_STATE_FWD=1), `ak-q38fn-cpu-iqk-q8-decode-20261125` (GGML_IQK_Q8_0=1; 502 Q8_0 tensors), `ak-q38fn-cpu-tiny-solo-20261125` (GGML_TINY_SOLO_MAX=32768), `ak-q38fn-cpu-qsplit-min-20261125` (GGML_QSPLIT_MIN=2048). Q38FN tokenizer metadata is byte-identical to A3B's, so the siblings' prompt lengths (max 1494) fit D1K_RANGE (800, 1600).
  - 2026-11-25 (autokernel) filed on the fixed harness: `ak-q38fn-cpu-qsplit-min-20261125-r3` DROP (1.0025 [0.9959,1.0091], n=12, digests identical); `ak-q38fn-cpu-tiny-solo-20261125-r3` FUTILITY_SPEED (GGML_TINY_SOLO_MAX=32768 ON/OFF 0.959 [0.941,0.978] at n=6, 4 % slower, digests identical; drop). conv-state-fwd: no Q38FN keep; the A3B conv-state KEEP is under AK-CPU-C22-LEVERS. iqk-q8-decode still in flight, so the box stays open. [belief: cc]
- [ ] **AK-Q38FN-CPU-NONGEMV-GATE** [inference] Served-MTP gate for the Q38FN CPU non-GEMV levers: GDN rollback-snapshot in-place write (LLAMA_GDN_SNAP_INPLACE=1, removes the cache_s_l copy) and indexer top-k select (GGML_CPU_TOPK_SELECT=1 exact, =2 fast tie-order lossy) on branch llama.cpp-experimental-c22-q38fn-nongemv-20261125 @ f3891df49; diagnosis /mnt/raid0/llm/tmp/q38fn-cpu-nongemv-diagnosis-20261125.md; declaration /mnt/raid0/llm/tmp/q38fn-nongemv-gate-decl-20261125.md.
      · model: Qwen3.8-Flash-Next UD-IQ4_XS + MTP shared Q8_0, served architect_general argv (np1, -c 262144, ub2048, f16 KV, draft-mtp n-max 4, p-min 0.5, GGML_IQK=1, greedy), q0q2 72t interleave 0,1,2
      · quant_build: cpu-20261125-f3891df49-c22-q38fn-nongemv · region: q0-q2 quiet host · metric(dir): served MTP decode tok/s at d1k and d32k, higher = better · est: provisional 9000 s · pilot: n=1 smoke visit per arm, 2 prompts, 15 min
      · done when: the row files per-arm KEEP / DROP / FUTILITY_SPEED / FAIL_DIGEST / FAIL_KLD for GDN, TOPK, TOPK2, ALL, ALL_FAST at d1k and d32k (GDN/TOPK/ALL digest must equal OFF; TOPK2/ALL_FAST KLD <= max(0.003, 3 x A/A floor))
      · stop: stop-on-answer when 12 valid rounds per depth are scored; stop-on-futility on ratio CI upper < 1.002 at the N/2 look, a missing witness, A/A contention, FAIL_DIGEST or FAIL_KLD; gate-class = futility-only
      · gate: ak-q38fn-nongemv-gate-d1k-cpu-20261125-r6, ak-q38fn-nongemv-gate-d32k-cpu-20261125-r6 (lossless GDN/TOPK/ALL; lossy TOPK2 split out pending noise_arm) (quarter-shaped 24t, N=4 look 2; r3 crashed: identity unit lacked OFF; 72t confirmation in the C22 fold gate)
      · owner: autokernel
  - 2026-11-26 (autokernel wrap-up) NOT TICKED, d32k incomplete. d1k: `ak-q38fn-nongemv-gate-d1k-cpu-20261125-r8` filed pass/KEEP_GDN+ALL (GDN x1.040 [1.033, 1.047], ALL = GDN + exact TOPK x1.045 [1.037, 1.052], identity lossless; folded as C22[16]-[17]); lossy `ak-q38fn-nongemv-lossy-d1k-cpu-20261125` filed fail (fast top-k TOPK2/ALL_FAST KLD 0.039 vs bound 0.003, noise floor 0; mode 2 not carried). d32k: `ak-q38fn-nongemv-gate-d32k-cpu-20261125-r6` filed `partial` with an empty RESULT, so no d32k per-arm verdict exists. [belief: cc]
· 2026-11-25 (autokernel) NOT TICKED: conv-state row `ak-q38fn-cpu-conv-state-fwd-20261125` filed DROP-by-rule but effectively inconclusive (ON/OFF 0.943 [0.870,1.023], sd 0.128 from host contention; not retried); barrier cap is closed on A3B (r5 DROP, prior gain was harness bias); IQK Q8_0 waits on `ak-q38fn-cpu-iqk-q8-decode-20261125-r3`.
      · done when: each of the four rows files a per-knob KEEP / DROP / FUTILITY_SPEED / FAIL_DIGEST verdict (KEEP iff the 95 % CI lower bound of the Q38FN decode ratio ON/OFF > 1 and stream digests equal OFF's).
      · gate: none
      · stop rule: question = does each knob alone raise Q38FN plain greedy d1k decode tok/s on quarter-24t bit-identically? expected 0..+3 % vs a ~0.4 % CI half-width at N=12; stop-on-answer when 12 valid rounds are in; stop-on-futility at the N/2 look (ratio CI upper < 1.002), on a digest mismatch, a missing witness, A/A contention or > ROUNDS+2 fresh starts of one arm; gate-class = futility-only.
- [ ] **AK-Q38FN-CPU-INDEXER-SCORE-FUSE — fused indexer score op (dot128 + ReLU + head-sum) replacing tinyBLAS n=8** [inference] AK-Q38FN-CPU-INDEXER-DEPTH placed the d32k indexer score GEMM at about 0.65-0.77 ms/step running at 17-20 GB/s, limited by overhead and tile shape. The lever is one fused CPU op written as [n_blocks, n_tps] on an experimental fork, A/B tested at d1k, d8k and d32k on a quiet quarter. Source: `/mnt/raid0/llm/tmp/ak-cpu-bw-attainment-20261123/ANALYSIS.md` §3 lever 6, §4 row 3. model: Qwen3.8-Flash-Next UD-IQ4_XS on an experimental fork of C18; metric: d32k tok/s (higher = better) and indexer ms/step (lower = better); gate-class = kernel A/B.
      · done when: experimental build with the fused op is bit-checked (top-1 identical, KLD ~0), and a guarded ABBA row files d32k tok/s with a KEEP/DROP verdict (KEEP iff the CI lower bound > 0 and indexer ms/step falls by at least 50 %).
      · gate: none
      · stop rule: stop-on-answer when the guarded ABBA row at d1k, d8k and d32k files a verdict; stop-on-futility on a bit-check failure or FUTILITY_CONTENTION. Box only: no row prepared yet (needs the experimental build first).
      · pointer: `/mnt/raid0/llm/tmp/ak-cpu-bw-attainment-20261123/ANALYSIS.md` (§4 row 3).
- [ ] **S3-AKU-13 — Goodharted-keep count at PROMOTE.** Beside each LOO arm (R23-48) record that keep's
      bench effect at keep time. Count keeps whose LOO arm is at least as fast as the full bundle on the
      serving surface or any re-baselined surface, and report the count on the promotion record.
      intake-1378#record. Consumed by INF-75 AKX-P3b.
      · history: notes moved to autokernel-loop-box-history-20261122.md
      · class: non-inference (records and counts existing LOO/keep data; no new measurement)
- [ ] **AKU-19** First CPU serving gate produces an `epyc.autokernel.serving_ab.v1` record
  - 2026-11-24 autokernel: code half landed research `e700f82c3` (fixture `loop/test_aku19_cpu_serving_ab.py`, 2 passed: CPU `serving.compare` emits `serving_ab.v1`). Live half (first real record) blocked on OP-AK-HOLD window. [no-belief: code]

  - 2026-11-01 codex3 acceptance: Staleness is derived from the existing shared-COR authority and checked by already-loaded readers, status/quotes and decision entry points. The explicit own-surface rebaseline runs the existing native CPU/GPU harness after resource admission, binds intent before measurement, retains native failure/aborted raw records, then checks COR, tip and the original surface-journal snapshot under the existing authority lock before saving a current measurement. Only a complete typed native comparison clears the stale state. Late initialization and seed cannot erase existing state or bypass recovery; incompatible recovery flags refuse. The final frozen eight-file suite passed 354 with original source hashes and drained processes. No actual COR promotion, model execution, deployment, threshold/grade change or planning-canary claim. [belief: cc]
- [ ] **P4-0a (filed 2026-09-07, derived from the P4-0 merge)** — the shared, un-lane-owned research clone
  - 2026-11-22 (autokernel triage; NOT closed): premise still alive but smaller: the shared research clone is now 29 commits behind `origin/main` with 1 dirty tracked file (was 187 / 9). Still needs an operator-assigned owner or sweep session; do not reset it. [no-belief: triage observation]
      `/mnt/raid0/llm/epyc-inference-research` is **187 commits behind `origin/main` with 9 dirty tracked
      files** left by other sessions (a merge there failed on `ort`). Surfaced merging P4-0 in; no owner,
      so nobody syncs it. Do NOT `checkout`/`reset` it (destroys other sessions' uncommitted work) — needs
      an operator-assigned owner or a scheduled sweep session before it grows further.
- [ ] **AKU-24** Retire the bilateral hold protocol with INF-70 (OP-41) — the broker replaces it
      · class: non-inference
      · done when: the bilateral hold protocol is retired with INF-70 (OP-41) and the broker replaces it
      · 2026-11-23 (pipeline-mgmt) NOT TICKED: AKU-10g2 landed (research `e8641d2ed`) but the broker is inert until the operator's OP-41 activation record exists, so nothing is migrated. Callers of the bilateral protocol that remain: (1) INF-70 bounded-hold requests (session-to-session messages; no code path to migrate); (2) cooperative CPU region-lock holders (`claim.hold_cpu` role `bench`) and the MI210 device flock (`claim.hold`) used directly by the loop; (3) `host_claim_provider` lifecycle holds (AKU-11). Retiring needs the operator's OP-41 gates (finalise, promote, reboot) and INF-70 agreement.
- [ ] **AKU-04 — shared ExperimentPlan and evidence-use validator** (AK-AUTO-06/07): phase/category/
  protocol/use, independent-unit view, immutable stopping plan and applicability checks; A2 discovery
  never becomes a keep/release claim; calibration provenance, replay and n/unit/interval requirements.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
- [ ] **AKU-06 — bounded scheduler and mechanism routes** (AK-AUTO-07/09): pure accounting/coverage model,
  bounded seed boost/opportunity, reservations and rejection audits; directed transfer and noncomposable
  coexistence evidence. Live admission/coexistence waits for AKU-11, not a fake-provider pass.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-06d — connect actual selected actor/profile preparation**: finish the real
    UnifiedCampaignDriver-issued sequence using the actor/profile owner published in AKU-06f,
    public producer registration/reservation, contained fixture execution, exact held cost/stdout,
    native finish/profile publication and restart. Replace private projection/receipt seeding in
    acceptance tests; independently test durable budget drift with a valid current producer receipt.
    Connect proposed advice to the existing private source/build preparation consumer, not dispatch
    or publication authority. Require selected-work admission before profiler execution and bind
    profile publication to the registered producer, exact current terminal, held receipt and
    controller-authenticated stdout; schema-valid caller events are not verified profiles.
    Nonzero/malformed profile output still settles spent cost without PROFILE_VERIFIED. The actual
    driver E2E currently refuses mismatched provider proposal/backend/class (AKU-07k); a permissive
    settlement-validator lambda or private receipt seeding cannot satisfy acceptance.
    Source/build input consumption is published as AKU-06g, not a complete authoring pipeline.
    Finish separately contained patch authoring with a fresh attempt/reservation, immutable source
    context and owner-assigned scope; authenticated bounded output constructs the native manifest.
    Persist advice → authored patch → source commit → real build identity through native ownership,
    then refresh planner prerequisites from verified results. Never reuse a finished advice grant,
    invent patch bytes from prose or treat a forwarded build-runner return as verified build identity.
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-06l — install source/build dispatch and original outcome settlement**:
    implement the [proposed multi-child accounting contract](../../docs/design/autokernel-source-build-accounting-v2-proposal.md)
    only after the existing BIND/HELD high-impact approvals. Original child receipts remain separate;
    terminal no-launch cancellation is explicit, not a synthetic zero-cost receipt. Preserve
    exactly-once attempt accounting, ordered admission retries and every durable crash boundary.
    Connect the published owner to startup/standalone work-kind dispatch; retain exact selected
    request, original actor/build terminal and held-cost references through retries/restart.
    Complete owning scheduler settlement and candidate feedback without synthesizing composite
    receipts or treating enrollment as execution completion. Bind actual source authoring output
    to its original guarded manifest before build; no caller-authored mapping becomes authority.
    Preserve OP-AKU-BIND/HELD and ENROLL approval boundaries and existing native refusals. Prove
    actual startup→profile→actor/source/build→settlement through the same installed entrypoint.
    - 2026-11-18 (autokernel, AKU bulk pass): still needs OP-AKU-BIND (paired with HELD; HELD now approved 2026-11-02, BIND is not); not implemented.
    - 2026-11-18 operator decision (decision tool): OP-AKU-BIND approved as packaged (option A: additive versioned records, legacy preserved). [no-belief: operator decision]
    - 2026-11-19 (autokernel) PARTIAL (code-only; box stays OPEN): research `epyc-inference-research` `768249e16` (with AKU-07k): `StageAdmission.denial_class` + `AdmissionDenied`; `SchedulerEngine.account_operation` (ordered original child receipts, one attempt, partition-checked overlap, no composite receipt, cross-role refusal) and `cancel_operation_before_launch` (explicit zero-cost no-receipt cancellation, additive `cancelled_operations`); `test_operation_accounting.py` 15 passed. Remaining: Journal `UNIFIED_DRIVER_CHILD_ACCOUNTED.v1`/`SETTLED.v2` kinds, persisting/replaying `cancelled_operations`, typed denial through `ActorAdmissionDenied`, wiring through actor/source/build/driver/standalone paths, and the installed-entrypoint proof (one contained fixture campaign, tiny child; stop when the transition settles as `prerequisite` with all original child costs durable, or on first refusal). [no-belief: tooling landing]
    - 2026-11-19 (autokernel) PARTIAL (code-only; box stays OPEN): research `epyc-inference-research` `93445e31e`: new `loop/operation_accounting.py` with additive Journal kinds `UNIFIED_DRIVER_CHILD_ACCOUNTED.v1` and `UNIFIED_DRIVER_SETTLED.v2` (legacy kinds untouched, old readers refuse); atomic scheduler preview/apply; `cancelled_operations` persisted and replayed; `denial_class` carried through `ActorAdmissionDenied`/`PreparationDenied`; actor, source/build and runtime-driver paths account children/cancel; hermetic installed profile->planner->critic->build test settles `prerequisite` with three original child receipts durable, exact retry `duplicate`, restart digest identical. 20 new tests. Remaining: registered execution validator is still v1-only (v2 validated in the controller); one planner/critic per operation (fallback invocations land in `unaccounted_children`); `WORKER_HELD_RECEIPT.v1`/build-intent-before-launch events not added; standalone profile/runtime settlements stay v1; real actor/build/provider launch proof. Row `aku-wiring-hashseed-exercise-20261119` (model: none, pure-Python harness; stop-on-answer: all 10 hash-seed iterations of the new wiring tests run, outcome PASS; stop-on-futility: missing input or first failing iteration; gate-class futility-only) repeats the wiring tests at the pinned commit. [no-belief: code]
        · roll-up: non-dispatchable — children carry the work
    - [ ] **AKU-06l4** [non-inference] candidate feedback consumes the v2 prerequisite settlement and its enrollment reference
          · done when: planner/candidate feedback refreshes from a v2 prerequisite settlement through its enrollment_ref, with tests
          · gate: none
          · note: parent AKU-06l's OP-AKU-BIND operator approval exists (approved 2026-11-18, option A); no longer gated on it. (corrected 2026-11-22)
- [ ] **AKU-07 — standalone campaign lifecycle** (AK-AUTO-11): fenced single writer, durable controls,
  launch intent before spawn, owned-child reconciliation, exact resume membership and expiry handling;
  test worker/provider faults hermetically before attaching real compute.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-07h — finish standalone run-level recovery and service composition**: automatically
    retry the retained exact transaction/execution after transient authority or reply loss with
    bounded backoff; preserve unresolved ownership, stop responsiveness and no duplicate child.
    Connect the service-owned run thread and typed process-restart reconstruction of unsettled
    work. Source composition is accepted under AKU-07p; finish installed provider bindings,
    durable held-cost restart settlement (07j), all selected work-kind dispatch and native-v2
    scientific adapter configuration. A source-level runtime_factory is not standalone acceptance.
    - 2026-11-18 (autokernel, AKU bulk pass): unblocked in part by AKU-07j's lifecycle record (`82bbc6e92`); still needs the installed provider bindings, the service-owned run thread and the restart settlement consumer. Not done in this pass.
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-07o — connect owning scientific and GPU witness verifiers**: use existing
    correctness, purpose, contention and GPU protocols with original in-window parent evidence.
    Derive each required witness from the actual held allocation and measured lifecycle; no
    generic success, late sample, synthetic telemetry or reduced required-witness list may
    substitute for the owning protocol. Coordinate ROOT per-witness receipt reopening under
    VB-AK-UNIFIED-PARENT and real standalone wiring before mixed CPU/GPU acceptance.
    - 2026-11-18 operator decision (decision tool): OP-AKU-PROMPT approved as packaged (option A: additive versioned records, legacy preserved). [no-belief: operator decision]
    - 2026-11-19 (autokernel) PARTIAL (code-only; box stays OPEN): research `epyc-inference-research` `0ceb376cb`: frozen-prompt v2 (seed/ignore_eos/return_tokens) already existed in `planned_serving.py`; added a pinned v1 byte test, old-reader refusal of v2, and `loop/native_server_token_evidence.py` joining v2 fields to reopened responses and a same-server repeat-token witness (identical/diverged/unknown; always `is_t0_pass: False`). 14 new tests. Remaining: feed the witness into `NativeServerT0WitnessAdapter._observe` (re-pin source identities; fix the `top_p` KeyError in `_generation` for v2 requests that omit it), purpose/contention/GPU witnesses, actual scheduling and ROOT receipt consumption; a real same-server v2 planned unit (greedy, seed fixed, >=2 repeats per prompt) is the eventual evidence run. [no-belief: tooling landing]
    - 2026-11-19 (autokernel) PARTIAL (code-only; box stays OPEN): research `epyc-inference-research` `74e09ab48`, `2a208a221`: same-server repeat-token witness fed into `NativeServerT0WitnessAdapter` (v1 receipts byte-identical; diverged -> scope defect, never PASS; 7th source pin, historical 6 accepted); `top_p` KeyError fixed with a reproducing regression test; `native_observation_witnesses.ObservationWitnessAdapter` derives contention and GPU/CPU residency from the sealed in-window observation (registry schema v3, v1/v2 unchanged). Remaining: purpose (a policy decision, not a sealed fact), foreign GPU consumers, node bandwidth/LLC stay `unknown` (listed in `UNCAPTURED`); ROOT consumption is BLOCKED on a root-side change to `scripts/vidya/adapters/autokernel_unified_arm.py` (read per-witness statuses incl. `same_server_token_witness`, accept registry v3 and the 7-module pin set); real same-server v2 unit and real GPU unit are live evidence runs. [no-belief: code]
    - 2026-11-19 (autokernel) PARTIAL (code-only; box stays OPEN): the ROOT-side change that blocked consumption is DONE in `scripts/vidya/adapters/autokernel_final_trial.py` (root commit of this edit): per-witness readback (each parent finding must equal the issued witness status/reference; a concrete contention/residency receipt must reopen, rehash and mirror its finding and recorded adapter source; an unconfigured slot may only be unknown), registry schema v3 accepted (additive; purpose never concrete; observation sources only under v3), the historical 6- and current 7-module owning pin sets accepted, and the optional `same_server_token_witness` reopened (verdicts rederived from its own rows, `is_t0_pass` must be false, divergence must be a recorded failure, requires the 7th pin). Adapter projects only; `claim_tuple.grade()` unchanged, no new ladder. Tests in `tests/vidya/test_autokernel_final_trial.py` (34 hermetic grammar/mutation tests plus the existing actual-producer conformance against research `origin/main`). Still open (box NOT ticked): purpose witness (policy decision), foreign GPU consumers and node bandwidth/LLC (stay unknown), actual same-server v2 scheduling and a real GPU unit (live evidence runs), mixed CPU/GPU acceptance; a v3-registry final trial with real contention/residency receipts has not been produced by the actual producer, so ROOT's v3 path is exercised on synthetic records only. [no-belief: code]
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-07n — build real standalone startup inputs and dry-run the installed chain**:
    add the non-test bounded factory/CLI from sealed production campaign_cli export and explicit
    candidate/resource configuration to typed StartupManifest (scheduler, anchors, profile requests,
    plans/execution inputs, evidence and installed provider/verifier identifiers). Factory code
    is accepted under AKU-07q, but no real export-backed manifest currently exists; hermetic CLI
    tests are not installed acceptance and do not prove dashboard projection. Reuse canonical recipe and
    campaign resolution; do not invent profiles, grants or witness receipts. Retain exact real
    input/output paths and a runnable command; satisfy AKU-12a's full chain after separately gated
    generated-export repair. Provider absence is reported debt, not permission to fabricate it.
        · roll-up: non-dispatchable — children carry the work
    - [ ] **AKU-07n-b** [non-inference] real export-backed startup manifest and AKU-12a installed dry run (blocked on AKU-12c export repair)
          · done when: a real sealed export produces startup.json plus startup-record.json and the AKU-12a installed dry run passes on it
          · gate: none
          · 2026-11-23 (pipeline-mgmt, AK loop-infra ruling) NOT TICKED, live clause: no real sealed export exists. The orchestrator exporter (`scripts/server/autokernel_enrollment.py --instance-mode both`) refuses today on the master registry (hand-carried LEGACY drafter fields on architect_general/frontdoor/coder_escalation/ingest_long_context vs DRAFT-SEL-1, plus the stale descriptor/priors provenance listed under AKU-12c, routed to bb). Factory + CLI (`47c8ad540`, 34 tests) already cover everything downstream; once bb lands the AKU-12c repair, run `--production-export --resolved-export --startup-config --out-dir`, then the recorded `--dry-run` command, and tick. [no-belief: software]
- [x] **AKU-08 — prospective Vidya and scoped retrieval** (AK-AUTO-08): register current-loop source ✓ 2026-11-29 [quarantined: vidya-belief-quarantine]
  before writing new measurements; reuse SC75, shared grader and existing journal/cursors; mandatory
  pre-top-k conflicts, local invalidation generations and bounded asynchronous projection/outage recovery.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-08c — connect canonical v2 grade receipts and bounded live evidence feedback**:
    retain the registered projector and sole ClaimTuple grader; write immutable receipts from
    reopened native-v2 artifacts and reproject them at eligibility, discharging only the exact
    missing-adapter refusal. No actor string/dict supplies grading authority. Complete actual
    feed/frontier/ACK/invalidation consumers and the final producer-to-projector path. Main's 56
    projector tests include resealed PID mismatch refusal and existing v1 producer compatibility;
    the published native fixture also passes actual ROOT reopening, but remains fixture-only.
    The canonical receipt/readiness/LOO source bridge is published at research dc580b75 / ad86b9e3;
    the published ROOT v2 projector and exact default verifier pins are AKU-08e/08f. Old receipts
    remain compatibility-only until original-run producer capture is proved (AKU-08g). Connect
    typed receipt eligibility, owning comparison/validation decisions and incremental feedback.
    Keep experimental champion selection
    separate from deployment authority; always-Unavailable adapters do not complete this task.
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-08m — connect qualified serving decisions to the registered semantic consumer**:
    supply original qualified calibration/control and measurement evidence through the same
    registered verifier/evaluator; prove actual required-row completion and restart. Diagnostic
    receipt replay alone does not authorize ranking, validation, or production promotion.
        · roll-up: non-dispatchable — children carry the work
- [ ] **AKU-09 — coherent existing dashboard/control surface** (AK-AUTO-11): producer-owned authenticated
  commands, ordered full snapshots, separate heartbeat/activity/science clocks, lifecycle-aware semantic
  health, hub registry/probes/freshness; no hub proxy or second dashboard.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-09g — connect remaining aggregate producer state and finish dashboard acceptance**:
    replace remaining not_connected sections with bounded evidence-frontier, preparation/actor,
    resource and candidate projections from their actual owning indexes. Keep original expiry,
    settlement and validation authority distinct; no publisher-thread SQLite or artifact reopening.
    Runtime observation alone is not aggregate readiness. Finish existing service configuration,
    health/freshness/control acceptance and monitored reliability under AKU-12; do not create a
    second page or treat transport health as proof of scientific progress.
        · roll-up: non-dispatchable — children carry the work
    - [ ] **AKU-09g5** [non-inference] service configuration, health/freshness/control acceptance and monitored reliability for the v4 producer (executes under AKU-12, HELD with it)
          · done when: the AKU-12 monitored run shows hub health/freshness/control acceptance for the v4 producer
          · gate: none
          · 2026-11-23 (pipeline-mgmt, AK loop-infra ruling) NOT TICKED, live clause: done-when is observed hub health/freshness/control acceptance for the v4 producer inside the AKU-12 monitored run (needs compute authority, a running service and the hub reloaded onto 09g2). Producer (09g1/09g3/09g4) and hub (09g2) code are all landed with tests; nothing further is buildable offline without faking the monitored run. [no-belief: software]
- [ ] **AKU-10 — reproducible migration and artifact retention** (AK-AUTO-12): versioned import without
  invented provenance, unsupported-schema rollback refusal, retained ref/build closure, budgeted storage
  maintenance and documented validated CLI/config examples.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-10d — finish native maintenance ownership and uncertain-provider recovery**:
    complete fresh admission and real execution using the native catalog and provider below.
    The durable ownership/replay slice is published as AKU-10e; absence of the remaining roots
    or actual provider must continue to refuse fresh cleanup, not become an eligibility bypass.
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-10f — connect complete native retained-artifact/dependency catalog**: populate the
    controller-owned catalog from existing worker/evidence/candidate/DSO/RUNPATH/physical-root
    write hooks; prove completeness and exact protected/live dependencies before fresh admission.
    CandidateTransactions.retention_view currently verifies candidate manifests, then refuses
    incomplete external coverage. Caller-supplied roots or membership cannot replace owner records.
        · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-10g — connect real maintenance holds and accounting**: implement the broker-owned
    hold/refresh/settlement provider and concrete controller backend, preserving bounded unlocked
    I/O, exact abort/completion receipts and uncertain replay. Default execution remains unavailable;
    source publication does not authorize live deletion or provider activation.
        · roll-up: non-dispatchable — children carry the work
- [ ] **AKU-11 — real resource-provider/broker integration** (AK-AUTO-03/05): retained OP-41 ownership and
  finalise → promote → reboot gate. Implementation is authorized by the operator's instruction
  to implement this handoff; do not reopen broker-code authorization as a pending choice.
  other separately gated live activation still require their original authority. The serial selector
  now transports exact selections and the final v6 owner demonstrated live CPU/GPU rotation with
  exact held-resource settlement. The remaining broad finalise/promote/reboot scope is separate from
  the completed unified-loop trial and did not authorize production mutation.
      · roll-up: non-dispatchable — children carry the work
  - [ ] **AKU-11b** [non-inference] real-manifest standalone dry run with --provider-factory host_claim_v1
        · done when: the AKU-07n-b real startup manifest dry-runs with host_claim_v1 named and reports the provider as gated-unavailable, never fabricated
        · gate: none
        · 2026-11-23 (pipeline-mgmt, AK loop-infra ruling) NOT TICKED (needs the real AKU-07n-b manifest). Offline part built: research `8561c8217` `startup_factory.provider_debt` now reads `host_claim_provider.activation()` (never constructs) and reports `--provider-factory host_claim_v1` as `gated_unavailable` + `gate_reason` (`activation_absent` by default), `launchable:false`; `test_host_claim_v1_named_is_gated_unavailable_never_fabricated` runs it end to end on the fixture export incl. the dry-run command (35 passed). Remaining clause: rerun on the real manifest after AKU-07n-b. [no-belief: software]
- [ ] **AKU-12 — live cutover and unattended acceptance** (AK-AUTO-12): separate research-relaunch and
  compute authority; applicable post-BIOS calibration and owning serving protocol. Bounded mixed campaign
  and eventual soak demonstrate the actual CPU/GPU/candidate paths, not only helpers or fixtures.
      · roll-up: more than 6 child boxes carry the work; this parent closes when they do
  - [ ] **AKU-12c — repair and verify canonical generated export inputs**: real production export
    - *(2026-11-19, bb / orchestrator owner)* OP-AKU-STACK scope is provenance-only: `stack_change_pipeline.py check --numa-mode both` fails only on stale descriptors; `update --numa-mode both` changes only compiled_at, repo_commit fields and the research pin sha in 3 derived files (lean/enums/priors role content byte-identical; must be `both`, `full` strips frontdoor 8080/8180). No stack-change signature needed. Procedure: run `update --numa-mode both` and commit the 3 derived files immediately before the AKU-12a export (pin goes stale on every research registry change); bb can commit it at that moment on request. runtime_attestation failure is unrelated live drift (:8000 listeners, :9003). [no-belief: routing]
    currently refuses stale descriptor/compiled-priors provenance. The supported writer is
    stack_change_pipeline.py update, regenerating lean registry, descriptors, priors, procedure
    enums and summary while preserving declared full/split instance mode; bare compile_stack_priors
    would lose the split mode. The isolated generated-file repair awaits explicit approval for its
    HIGH-impact scope (66 upstream); no compiler logic, service reload or frozen kernel change.
    Verify reproducibility and exporter closure, then supply exact artifact pins/configs to AKU-12a.
    See OP-AKU-STACK in the router; no stale digest bypass or fabricated export is permitted.
    The generated full-SMT campaign resolves seven production workloads plus the explicit GLM
    candidate and passes original-owner preflight. Final closure awaits the persisted final-code
    dry-run artifact and repair of the full-suite speculation-identity regression it exposed.
    - 2026-11-18 (autokernel, AKU bulk pass): still needs OP-AKU-STACK approval (generated-stack repair, HIGH 66 upstream) in the isolated orchestrator lane; not done.
    - 2026-11-18 operator decision (decision tool): OP-AKU-STACK NOT approved by the autokernel session; the operator ruled orchestrator work belongs to the autopilot session ("bb"). AKU-12c is ROUTED to the autopilot/bb session; the autokernel session does not implement it. [no-belief: operator decision]
- [ ] **AKU-RED-LOOP — triage the red research AutoKernel loop suites** (filed 2026-09-17; handed over by
  - 2026-11-23 pipeline-mgmt triage (research `023eea7f4`; held fix `/mnt/raid0/llm/tmp/pm-redloop/held-campaign-identity-fix.patch`): fresh-worktree `pytest autokernel/loop` BEFORE = 4 failed, 3 errors, 7,241 passed, 90 skipped, 1 xfailed (3,037 s, origin/main `96c5d2d95`). `test_gpu_phases`, `test_serving_stderr_tail` and `test_diagnostic_override_expiry` pass; no ordering leak reproduced. Classified: stale test, FIXED (`test_gpu_counter` guard text; `test_scratch` two durable O_APPEND journals reviewed as evidence); REAL BUG, fix written and passing but NOT pushed (`campaign_control` split `db848d9f6` narrowed `_loaded_producer_build_identity` to the new module's globals, dropping CampaignController/TrustedGrant code from the producer-build hash; the fix costs +1 code line against the zero-headroom loop/ total_ceiling 126598, so it waits for the ratified raise); NOT RESOLVED: `test_native_final_trial::..._original_issuer_final_pair_capture_and_restart` plus its 3 dependent `test_feed_root_projection` errors (parent `lifecycle_observation.verify_container` stats the MockOwnedContainer dir after teardown; mock also masks `st_mode & 0o777` while the probe compares full `st_mode`; needs the owner). Done-when not met: clause 'every red suite classified AND fixed/skip-marked' is open for that cluster plus the unpushed real-bug fix; no after-count yet. [no-belief: software]
  - 2026-11-23 pipeline-mgmt note [no-belief: annotation]: the campaign-control producer-build identity fix landed in research `4f2715a79` (guard 0 violations; test_campaign_control + test_runtime_aggregates 64 passed). Still open: the native-final-trial test and its 3 `feed_root_projection` errors, which need an owner.
  `sub-redtests`, see `progress/2026-09/2026-09-16-sub-redtests.md` → *Handover*). Under python3,
  `scripts/kernel_rnd/autokernel/loop` shows 30 failed and 30 errors. Clusters: the `test_serial_run.py`
  settlement refusal; `ProducerSourceRefused` in 13 errors; `test_seed.py` prompt text; missing
  `samples_ts`/`n_threads`/`build_commit`; and one test path in a removed worktree. Classify each by reason
  (stale test, code bug, environment), then fix or delete.
  · history: notes moved to autokernel-loop-box-history-20261122.md

## Track: autokernel-concurrent-target-coordination

### Backlog
- [ ] **CTC-2** [non-inference] add stage admission and remove conflicting whole-batch physical claims (§4): stage(kind, target, attempt, footprint) context over a parent/child control channel bound to the captured child identity; FIFO among compatible requests without starvation; transactional acquisition order admission -> CPU regions -> devices; no second scheduler daemon.
      · done when: fake-child callback-boundary tests pass for exclusion, FIFO non-starvation and partial-claim release, and whole-batch physical claims are gone from the loop code (§9 'Exclusion and fairness').
      · gate: CTC-1
      · est: 3 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
      · partial 2026-11-22 (owner ruling: stays open): part 1 research 472781ddb (`loop/stage_admission.py`: parent Admission queue, FIFO without starvation, child-identity binding, transactional acquire, stage(); `test_stage_admission.py` 8 passed). Part 2 on research main as a5bc0a32d (rebased from branch 512df158b onto 80409e77a after the code-budget sign, root 44bcd0eef; branch deleted; run.py custody re-pinned post-rebase; stage+discard+serial+legacy suites 308 passed) (`loop/stage_coordination.py` socketpair channel + run.py StageScope; under `--max-active-targets > 1` the whole-batch claims are skipped and gate/measure/confirm/reprofile/champion builds run as admitted stages; runtime admission, source LOO, interval v2 and `--gpu-window required` refused in that mode; run.py custody re-pinned; 346 passed). Remaining: the default path still takes whole-batch claims → CTC-2b.
  - [ ] **CTC-2b** [non-inference] [class: code] runtime admission/restore and source LOO receive the claims held at execution time (design §2), then remove whole-batch claims from the default path.
        · done when: `runtime_admission.RuntimeAdmission`, `restore_selection` and `source_loo.execute_surface` take the current stage's held claim objects instead of `original_claims[0]`/`[-1]` (no released claim kept in a long-lived owner, no fabricated still-held wrapper); run.py's outer `claim.hold_cpu`/`claim.hold` in the ownership ExitStack are deleted in every mode; the coordinated-mode refusals for runtime/LOO are removed; fake-child tests show runtime calibration and LOO running inside admitted stages; custody re-pin with review note.
        · gate: none (CTC-2 part 2 landed a5bc0a32d)
        · est: 2 agent-days
        · partial 2026-11-23 (pipeline-mgmt, offline only): slice 1 on research main as e42480316: source LOO now runs inside an admitted build stage and takes `StageScope.claims()` (the stage's held objects) instead of `original_claims[0]/[-1]`, and its coordinated-mode refusal is removed (`test_stage_coordination.py` 192 passed with discard/serial/legacy/LOO suites; run.py custody re-pinned with review note). NOT met: (a) `RuntimeAdmission`/`restore_selection` still take run-long claims (DirectCalibration frames, direct_gpu_control, direct_historical_control, runtime_recovery holder identity all bind them; a per-stage rebinding needs hardware-validated recovery semantics), so the runtime coordinated refusal stays; (b) the outer `claim.hold_cpu`/`claim.hold` in the default path are not deleted: they also back interval v2 (`publish_held_claims`), `--gpu-window required`, `cpu_win.bind` and `gfx_counter`, all refused in coordinated mode until CTC-4; (c) no fake-child test of runtime calibration inside admitted stages. Box stays open.
- [ ] **CTC-3** [non-inference] extend the existing supervisor for concurrent target preparation and fair stage admission (§4/§7): serial_run._drive holds active records keyed by target identity with versioned state (old single-active state reads as one entry); profile/calibration/correctness/anchor-rebuild/guard calls all pass through admission.
      · done when: tests pass for 'Useful overlap' (one target admitted while its peer prepares; whole-batch serialization fails the test) and 'Hidden work' (§9), with the existing supervisor suite green.
      · gate: CTC-2
      · est: 3 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-4** [non-inference] extend original interval accounting and continuation recovery for multiple stage windows (§7): versioned multi-window claim.publish_intervals / serial_scheduling.reopen_held_receipts keeping v1 readers; GPU intervals nested in host coverage; queue/actor waits uncharged; each attempt settled once; router-restart drain to a new state with imported continuations.
      · done when: tests pass for 'Accounting' and 'Recovery' (§9): multi- and zero-window batches settle once, queued time excluded, v1 records still read, stop-while-queued/crash-in-stage/out-of-order completion/router restart create no duplicate children.
      · gate: CTC-3
      · est: 3 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-5** [non-inference] integrate existing cold-load/hot-residency admission and evaluate coexistence applicability (§5/§6): route HotResidencyRunner cold start through stage admission, keep idle residency owned, force cold admission on identity loss, and refuse active CPU/GPU measurement overlap unless an applicable existing coexistence record authorizes it (search records first; no new hardware run in this box).
      · done when: 'Hot session' tests pass (§9) and a written applicability finding lists which existing coexistence records (if any) authorize overlap for the current recipes; with none, measurements stay serialized while preparation overlaps.
      · gate: CTC-4
      · est: 2 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-6** [non-inference] preserve target histories, accumulators, anchor reuse and pruning through rollout (§7): separate writable stores per target, archive.SharedHistory reads without regrading, pool.promote_anchor / prune_anchor_generations semantics kept, live anchor/COR builds protected.
      · done when: 'Accumulation' tests pass (§9) and the existing accumulator, continuation-binding, anchor-guard and pruning suites stay green with coordination enabled.
      · gate: CTC-5
      · est: 2 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-7** [non-inference] publish accurate per-target phase, waiting reason and resource ownership in the dashboard (§8): extend the loop status.py, heartbeat.py, run.py and serial-supervisor producers; show GPU occupancy separately from active measurement; a queued target reads live/waiting; no new dashboard service; register any new evidence producer in `scripts/vidya/adapters/README.md`.
      · done when: status-producer tests show per-target phase, heartbeat, waiting reason/owner and GPU occupancy, and the existing autokernel registry page renders them with its health probe green.
      · gate: CTC-6
      · est: 2 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-8** [non-inference] complete focused integration for CTC-1..7 (§9 table, all synthetic rows) and prepare the hardware-acceptance brief (GLM CPU + Qwen GPU, >=2 valid A/B paths each, ten stage handoffs). Running that hardware acceptance or any live loop campaign is NOT in this box: it needs the AK launch hold lifted and its own row.
      · done when: the §9 synthetic acceptance cases all pass in one integration run on the implementation branch, and the hardware-acceptance brief is filed as a separate held [inference] box.
      · gate: CTC-7
      · est: 2 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **CTC-Q-D** [non-inference] sweep-merge pass at registration: list rows with the same (model, build, argv-hash) or the same DS41-class server; a new row must join that session (shared load/anchors) or state why not. Builds on the merged checker 688973660 and CTC-Q-D-PREP's control-tested packet; remaining work is binding producers and adoption at a writer-restart boundary. (proposed to workspace-58/stage-3 2026-10-21; source: /mnt/raid0/llm/tmp/inference-backlog-audit-20261021/REPORT.md §4)
      · done when: registration refuses (or records a stated reason for) a new row matching an existing session in a fixture test, and the check is wired into the live registration path.
      · gate: CTC-8
      · est: 2 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
  - *(2026-10-26, ws58.)* registration sweep checker merged 688973660; live integration not active.
- [ ] **CTC-Q-F** [non-inference] gating probe first by rule: any booking with a numeric bar lists a <=30-min pre-check whose failure cancels the block; the launcher runs it first and aborts (e.g. the 7b AK Q38FN SPEC needs the TOP_K share measurement and the abort). (proposed to workspace-58/stage-3 2026-10-21; source: /mnt/raid0/llm/tmp/inference-backlog-audit-20261021/REPORT.md §4)
      · done when: the booking validator refuses a numeric-bar booking without a pre-check field, and a launcher fixture test shows a failing pre-check aborts the block before the main run.
      · gate: CTC-Q-D
      · est: 1 agent-days; proposal: this track §§3-10 (folded from autokernel-concurrent-target-coordination.md)
- [ ] **AKU-27** GPUQUIET-WRITER-PREFERENCE: gpu-quiet EXCLUSIVE starves under AK lanes' back-to-back shared claims (timed out at 600 s on 2026-10-07 02:42Z, FIFO off). Needs FIFO default-on or writer preference. Owner: workspace-ec, coordinate with workspace-89. Done when an EXCLUSIVE acquire succeeds within its timeout while AK shared lanes are running.
  - 2026-11-23 (pipeline-mgmt): writer preference is now active by default (AKU-25 flip, orchestrator `b39c2debccdf`; `TestGpuQuietFifoOrdering::test_writer_preference` passes in the 187-test run). NOT ticked: the done-when clause "an EXCLUSIVE acquire succeeds within its timeout while AK shared lanes are running" needs a live gpu-quiet EXCLUSIVE acquire under running AK shared lanes, which is a compute/live check. [no-belief: software]
  - 2026-11-22 (autokernel triage; NOT ticked, not ours): owner is workspace-ec; writer preference exists but is gated on the `EPYC_LOCK_FIFO` default flip (sibling box AKU-25), whose named event is the live AK loop restart. Pipeline/workspace-ec closes it after the live EXCLUSIVE check. [no-belief: ownership routing]
  - 2026-11-19 GPUQUIET-WRITER-PREFERENCE: writer preference already exists (orchestrator `11e6d86`, `gpu_quiet_lock.py`) and passes `TestGpuQuietFifoOrdering::test_writer_preference` (re-run 2026-11-19: passed), but only under `EPYC_LOCK_FIFO=1`, default OFF. The remaining step is the sibling box at the FIFO section ("Flip `EPYC_LOCK_FIFO` default ON only after both live AK loops have restarted on the new code", because old clients barge); the named event is that loop restart. The done condition (EXCLUSIVE succeeds within its timeout under live AK shared lanes) is a live check after the flip.
- [ ] **INF-74-CGROUP-ROOT — land the root-owned cgroup delegation script.** (filed 2026-10-28, workspace-58 wrap-up) Operator chose root-owned cgroup delegation as the fix for the same-UID descendant escape above. Codex delivers the script (operator runs it, it is a protected-authority change); then add the escape/cleanup tests named above and re-run the INF-74 gate before any cutover. Cutover stays rejected until this box and the owner-bound grant→quiet→receipt handoff land. [no-belief: not-a-result]

## Track: autokernel-orchestrator-actor-backend

### Backlog
- [ ] **OAB-4 — A/B against the bounded seat on the same driver.** Extend
  `/mnt/raid0/llm/tmp/ak-seat-ab/driver.py` with an `orch` arm; same prompt, same 27B :8083 (via the
  orchestrator's `x_force_role` / `force_role` if needed), one arm at a time, report steps / tool calls
  / decoded tokens / wall / compactions / schema-valid. Acceptance: three paired runs per arm (host
  drift ~3% over hours; alternate ABAB). GPU inference, campaign-idle window only.
  **Status 2026-09-25: every prerequisite is deployed** (OAB-1/2/3, OAB-7, OAB-8, the architect scoped exception;
  orchestrator `b9e004e3`, API pid 2517073 since 14:40:38Z). Arms: 27B plain seat vs 27B orchestrator REPL +
  scouts + context variable. Pause run 10 through its control listener for it, or run it concurrently and
  alternate arms; the CPU is never left idle (operator 2026-09-25).
  - PARKED 2026-09-27 (operator): every prerequisite is deployed (orchestrator `b9e004e3`: OAB-1/2/3/7/8), but `/mnt/raid0/llm/tmp/ak-seat-ab/driver.py` has NO `orch` arm yet (only the 2026-09-24 plain and bounded results exist), and zero paired runs have been made; resume by adding the `orch` arm to driver.py (27B :8083, KV mode pinned per OAB-4a) and running three ABAB pairs in a campaign-idle GPU window.
- [ ] **OAB-4a — pin and record :8083's KV mode in every OAB-4 arm** (filed 2026-09-24, RTG-57). Unified vs
  split KV changes outputs at the same seed, because float summation order changes. It also moves the per-request
  ceiling from 98,304 to 196,608 tokens once the `-kvu` package lands. An arm pair that straddles the :8083 reload
  compares two servers, not two backends. Record `kv_unified` from the launch log and `/props` `n_ctx` per arm,
  and run both arms of a pair on the same server generation. OAB-7's "~38k of the 98k slot" is the split-KV
  ceiling.
- **[declined: ws58 2026-11-03 content-review: merged into OAB-4 as its promotion rule]** **OAB-5 — promotion rule.** The `orchestrator` kind becomes the campaign default only if OAB-4
  shows wall ≤ bounded seat AND schema-valid rate ≥ bounded seat over the paired runs; otherwise it
  stays an opt-in `--planner-model orch:auto` and this handoff records the gap. Zero compute.
- [ ] **OAB-7 — the context bundle is a REPL variable, not an inlined prompt.** The rendered context is ~38k tokens
  of the 98k slot before step 1 (75.9k chars after the seat's diet). In the orchestrator REPL it becomes a `context`
  object the model inspects (`peek`/`grep`/field access), so the root context carries only what the model prints —
  the RLM pattern — and tool output lands in variables instead of the conversation. This is the structural answer to
  DS41-C18: in the seat A/B every arm compacted once however tool output was capped (append-only conversation).
  Acceptance: OAB-4's `orch` arm reports first-step context and max context well below the plain seat's 39k / 93k
  with no compaction. Zero inference to build; OAB-4 measures it.
  **Status 2026-09-25: the seat-side precursor was built and A/B'd, and it LOSES on the 27B plain seat.** OAB-7s
  merged to research main `30631761`. In OAB-9 it halved first-step context, but it raised peak context
  (163k/118k vs 104k/92k), steps, tool calls and wall in both pairs. The model read the whole bundle back, then
  explored more. OAB-7 therefore stays open only as an orchestrator design that must carry what the seat lacked:
  - exact pulls counted and capped (OAB-12);
  - scouts that pull for the planner (OAB-8).

  It should not be built as "move the context out of the prompt" alone. See §Techniques learned → 4.
  **Built 2026-09-25 (orchestrator side), with both missing pieces.** Orchestrator `88e22777` + `1d0ab2f5`,
  research `79231b0f`, merged via the integration lanes (orchestrator `db36edca` → `b9e004e3`, research
  `30ac7293`). `ChatRequest.context_bundle` becomes the REPL variable `context`. Pulls land in variables, and only
  a per-turn print cap (default 4,096 B) and 80-char state previews reach the root prompt; `context_pulls` echoes
  exact per-section pull accounting, and `context_pull_budget_bytes` caps pulls per call. On the DS41 run-8
  control prompt the turn-1 root prompt fell 30,106 → 7,810 tokens (−74%), and a pulled sentinel never reaches any
  prompt (test). Acceptance still waits on OAB-4's live `orch` arm.
  Found and fixed on the way, and **production-visible after the reload**: `auto_wrap_final` turned a one-line
  `print(...)` into `FINAL(None)`; the output-schema preamble and the schema-retry message never reached the model
  (`1d0ab2f5`; only when `final_schema_validation` is on); the proactive stage answered COMPLEX prompts before the
  REPL even for scoped or bundle requests; the REPL sandbox now refuses frame attributes, `cell_contents`,
  `operator.attrgetter`/`methodcaller` and dunder-reaching `str.format` for every REPL execution (`86cdeaf3`).
  - 2026-11-19 OAB-7: built and deployed 2026-09-25 (above); the open acceptance is OAB-4's `orch` arm measuring first-step and max context with no compaction, which is an inference run.
- [ ] **OAB-8 — fan-out is the orchestrator's decision, not the model's.** Offered an allowed `task` tool plus
  fan-out guidance, the 27B never delegated once in 69 bounded steps (DS41-C20c). Splitting is orchestration: for a
  proposal, the orchestrator (`repos/epyc-orchestrator/src/repl_environment/parallel_dispatch.py`) runs one read-only scout per top profile
  hotspot / candidate file concurrently (≤ server slots) and hands the planner their summaries; the loop sends ONE
  request and never implements fan-out itself (operator, 2026-09-24: this is the orchestrator's job, not the
  harness's). Acceptance: OAB-4 `orch` arm shows ≥2 concurrent scout calls on :8083 per proposal and a planner
  context built from their summaries.
  **Built 2026-09-25**: orchestrator `813e0135`, research `571160bc` (planner scout targets + scout provenance on
  the metrics row), merged via `9dabd7be` / `9cd7c743`; composition test `c754c987` / `806e29d7`. Scouts are
  direct-completion read-only loops, capped by live `/slots` (reserve ≥ 1), and they finish before the planner
  turn. Governance note: they bypass the `LLMPrimitives` gates (contention, region lock, inference tap) → OAB-16.
  Acceptance still waits on OAB-4's live `orch` arm.
  - 2026-11-23 OAB-8 (pipeline-mgmt): offline clauses verified, not ticked. `test_oab8_scouts.py` 39 tests pass (concurrency via `test_scouts_run_concurrently`, launch cap by free slots, read-only confinement, planner context built from scout summaries). Remaining clause needs a live run: OAB-4 `orch` arm showing >=2 concurrent scout calls on :8083 per proposal. [no-belief: software]
- [ ] **OAB-12 — pull accounting: count and cap what the planner pulls from the bundle.** opencode cannot report
  which bundle files a model read, or how many bytes, except by parsing `read`/`grep` tool parts after the fact.
  First, have the metrics exporter derive per-section pull counts and bytes from the export's tool parts. Then
  make it a first-class orchestrator feature: exact pulls logged per call, and a byte cap per call. Acceptance:
  OAB-9's report carries per-section pull bytes; OAB-7's orchestrator design names the cap.
  **Progress 2026-09-25.** OAB-9 ran without this. The A/B driver derived per-section read COUNTS from the tool
  parts (`bundle.access`: every file-only section read once, `INDEX.md` never re-read), plus total
  `tool_output_chars`, but no per-section bytes. The seat exporter (`actor_call_metrics.v1`) carries only
  `bundle_tool_calls`. OAB-9's result makes this task the precondition for any retry of context-as-files (OAB-9b):
  the arm lost because nothing capped what it pulled.
  **Orchestrator half built 2026-09-25 (OAB-7, `88e22777`):** `ChatResponse.context_pulls`
  (`epyc.orchestrator.context_pulls.v1`) logs offered vs pulled bytes, unique coverage and per-turn records for
  each section, and `context_pull_budget_bytes` is the per-call cap. Still open: the seat exporter's per-section
  pull bytes.
  · history: notes moved to autokernel-loop-box-history-20261122.md
  - PARKED 2026-09-27 (operator): the orchestrator half is done (`88e22777`: `ChatResponse.context_pulls` with per-section offered and pulled bytes, plus the `context_pull_budget_bytes` cap). The seat exporter (`actor_call_metrics.v1`) still carries only `bundle_tool_calls`, with no per-section pull bytes; resume by deriving per-section pull counts and bytes from the export's `read`/`grep` tool parts in the seat metrics exporter.
- [ ] **OAB-15 — operator decisions on the opencode store** (decision package; OP-59 when the index row lands).
  (a) Global `snapshot: false` for every opencode use: per-call configs already carry it; making it global
  would disable TUI undo. Recommendation: keep it per-call only. (b) A store retention policy: `opencode.db` is
  10.8 GB of live data plus a 10.9 GB WAL, so VACUUM cannot shrink it; only retention can. Recommendation: age out
  sessions older than N days for headless actor runs only. Blocks nothing else on this page.
  - PARKED 2026-09-27 (operator): the decision package above is complete: (a) keep `snapshot: false` per-call only; (b) age out headless-actor sessions older than N days. There is no operator ruling yet, and nothing has been applied; resume when the operator answers OP-59, by applying (a) and (b) as ruled.
  - 2026-11-02 operator decision: (a) per-call only + (b) age out headless-actor sessions older than N days (decisions-batch2-4-20261102.json)
- [ ] **OAB-16 — give scouts an inference-tap record.** OAB-8 scouts are direct completions that bypass the
  `LLMPrimitives` gates (contention, region lock, inference tap), so their tokens are missing from the tap's
  accounting. Emit one tap record per scout call (role, slot, prompt/decoded tokens, wall), tagged with the parent
  request id. Acceptance: an OAB-4 `orch`-arm call shows its scout calls in the tap next to the planner turn.
  - PARKED 2026-09-27 (operator): not started. OAB-8 scouts still bypass `LLMPrimitives`, and no tap record exists for a scout call; resume by emitting one inference-tap record per scout call (role, slot, prompt and decoded tokens, wall, parent request id) from the orchestrator scout stage, then checking it on an OAB-4 `orch`-arm call.
  - 2026-11-19 OAB-16 (2026-11-19): scouts already write one `serving_call.v1` record per call (role scout, slot via timings, tokens, wall; UFH14-LB6.2). The missing piece was the parent id: `run_scouts(parent_request_id=...)` now stamps `notes.parent_request_id` on every scout record (chat.py passes `request.request_id`; contextvar copied into the scout threads); orchestrator `c84de235`, `test_oab16_scout_tap_parent.py` 3 passed. Open: the acceptance check on a live OAB-4 `orch`-arm call.
  - 2026-11-23 OAB-16 (pipeline-mgmt): offline clauses verified, not ticked. orchestrator `c225c55a` adds `test_oab16_scout_tap_join.py` (real serving_calls writer, no mock): two concurrent scout records (role scout, slot, prompt/decoded tokens, wall) carry `notes.parent_request_id` that equals the planner turn record's `caller.parent_request_id`, so they join next to it; with `test_oab16_scout_tap_parent.py` 5 tests pass. Remaining clause needs a live run: the same join on an OAB-4 `orch`-arm call. [no-belief: software]
- [ ] **OAB-18 — turn on `PREFIX_STABLE_ORDER` for scoped REPL calls, or measure why not.** With the prod default
  (off), each turn's state block precedes the task, so the whole task is re-prefilled every turn: measured on the
  DS41 control prompt, 27,803 → 6,555 uncached tokens per turn with the bundle, and 122 → 1,201 with the flag on
  (`88e22777`). On :8083 that is ~92 s of prefill per turn. Acceptance: a scoped OAB-4 call shows per-turn
  uncached prefill near the flag-on number, with unchanged replies on the REPL suites.
  · history: notes moved to autokernel-loop-box-history-20261122.md
  - PARKED 2026-09-27 (operator): `PREFIX_STABLE_ORDER` is still OFF in production (`src/features.py`, `prefix_stable_order` defaults to False). The only data is the `88e22777` DS41 control-prompt measurement quoted above. No scoped OAB-4 call and no REPL-suite reply check has run; resume by enabling the flag for scoped REPL calls and verifying per-turn uncached prefill and unchanged REPL-suite replies.
- [ ] **OAB-34 — actor calls end `output_capped_empty` at the 16384-token output cap.** Reported by ak-ds41-main on
  2026-09-27 for the planner (planner and critic output are capped at 16384 since the `ak-author-medium` lane). The loop
  record read during the wrap-up shows the same class on the a1-medium author in run 10k `batch-000000` ("3 step(s) hit
  the 16384-token output cap", report missing, uncharged). A capped step with no final report wastes the whole call.
  Measure the cap-hit rate per role from `actor_metrics` (`output_capped_empty`, `output_capped_steps`). Then pick
  one: raise the per-step cap for the affected role within the context budget; instruct the seat to emit its report
  before long reasoning; or salvage the last complete JSON block. Acceptance: the cap-hit rate per role is recorded
  here, and the chosen fix drives `output_capped_empty` to ~0 over the next batches without raising
  `budget_exhausted`. Tie the per-role budget to OAB-32.
  · history: notes moved to autokernel-loop-box-history-20261122.md
  - 2026-11-23 OAB-34 (pipeline-mgmt; research `96147502e`): disposition recorded. The applied per-role caps are planner 32,000, critic 32,000 (it takes the planner's limit), author 40,960 (medium; 16,384 only in best-of `off` mode); the planner has the DS41-C70 salvage turn and critic pass 1 retries `CRITIC1_RETRIES`. `call_budget.DEFAULT_OUTPUT_TOKENS` still said 16,384 for author/critic; it now derives from the `actor_opencode_config` constants, with a test (59 pass). Cap-hit rate per role is recorded in the 2026-11-19 note (0 of 14 calls). NOT ticked: the acceptance clause "`output_capped_empty` ~0 over the next batches without `budget_exhausted`" needs live batches (`python3 -m autokernel.loop.actor_metrics <state_dir>`).
- [ ] **GPS-PIN-3 — AutoKernel GPU A/A re-check, then the ROCr env knob in the AK loader (operator D2, 2026-10-22).** At the next GPU AK window, run one GPU serving A/A under the re-pinning loader (research `loop/serving.py` layer 2) and compare against the stored GPU floor; every existing GPU floor was calibrated with one ROCr thread free on 0-191. Then add `HSA_OVERRIDE_CPU_AFFINITY_DEBUG=0` as a loader-owned key (this also covers `direct_gpu_control.py`, moved here from GPS-PIN-2: its llama-bench env is the AK bench instrument's `residency.loader_env` and its T0 replay compares env exactly, so the knob goes in with the same identity change), threading it through `resolved_recipe` (two allowlists), `unified_planner`, `production_enrollment`, `runtime_identity` and `legacy_targets` as one AK identity change (a first attempt without that threading broke ~173 AK tests). Owner: the AutoKernel session. After GPS-PIN-1 lands. (filed 2026-10-22, workspace-58)
  - 2026-11-24 autokernel: code half landed research `e700f82c3` (knob loader-owned via `serving.LOADER_SET_ENV`, set on pinned launches + bench taskset argv, threaded through the five identity sites; 16+29+35+54+25+11+31+51+8 tests pass). Live half (GPU A/A) blocked on OP-AK-HOLD window. [no-belief: code]
  - *Moved 2026-11-05 from mi210-serving-program.md: this is an AutoKernel identity change executed by the AK session at its next GPU window; the serving program's pinning work (GPS-PIN-1/2) is done independently of it.*
- [ ] **AK-DEDUP-CROSS-CUTTING — remove the cross-cutting duplications the 2026-11-19 review lists.** [code, refactor] (1) The denial triplet: `worker_lifecycle.AdmissionDenied` and `actor_preparation.PreparationDenied` still each define a `denial_class` exception (actor_lifecycle's copy was removed 2026-11-19); give them one shared base. (2) `AccountingBinding.from_selection(... snapshot_version == 3 ...)` derived three times (worker_lifecycle, source_build_execution, driver_execution) and `settle_selected` hand-building the settlement dict `driver_execution` builds: one helper each. (3) The two inline llama-bench argvs in gates.py bypass `bench.llama_bench_argv`: route both through it (divergence risk, not only size).
      · class: non-inference (code refactor; no measurement)
- [ ] **AK-TRIM-OR-SPLIT-SMALL-20261119 — trim each small twice-ratcheted file back under its ratified cap.** [code, refactor] Each file was ratcheted on 2026-11-09 and again on 2026-11-19; this box closes when each is trimmed or split. Tick a sub-item when its file is at or under its pre-ratchet cap, or when a split lands:
  - actor_metrics.py · actor_orchestrator.py (collapse `_scouts_from_env`) · archive.py · bench.py · claim.py · cpu_route_witness.py (one-element family loop) · dispatch_guard.py (double `in OUTCOME_STATUS_VALUES`) · gpu_serving_profile.py (`gap_histogram` to its own module) · lane_watchdog.py · planner_only.py · production.py · resolved_recipe.py · roofline_coverage.py · unified_driver.py
- [ ] **AK-STATIC-REGISTRY-CGROUP-NLINK-FLAKE — make `controller/test_discovery_static_registry.py` deterministic under load.** [code, tests] Reproducer: run the full per-file loop+controller suite 4-6 files in parallel on research `1108b6ec1`; 1-4 of the 54 `StaticBuildCacheTests` fail with `supervised controller cgroup identity changed` (`discovery_static_registry.py` ~L560), a different set each run; the file alone passes 54/54. Likely cause: the identity compares the cgroup directory `nlink`, which changes whenever a sibling creates or removes a child cgroup under the shared container cgroup, so it is host churn and not a controller identity change. Done when dev/ino/uid/mode (the identity-bearing fields) are compared and nlink is dropped or snapshotted per transaction, with a test that creates a child cgroup mid-transaction, and the full suite is 0 failed on two consecutive parallel runs. Owner: autokernel. (filed 2026-11-20) [no-belief: tooling-repair]

### Done
- [ ] **AK-GVFATTN-LONGCTX — MI210 GQA verify attention (`gv_fattn`) occupancy at long context** [inference] Census (G3-KTRACE-LONGCTX, root 861a83bb0, `/mnt/raid0/llm/tmp/ak-g3-kvquant-longctx-gpu-20261123/out/results.jsonl`, n-max 7, 16 calls/round, n_kv_head 4, head_dim 256): q8_0 KV 135.4 us/call (133 GB/s) at 8k and 169.8 us (211 GB/s) at 16k; f16 KV 163.2 us (207 GB/s) and 205.8 us (327 GB/s); 13-34% of the ~1 TB/s floor, 1.26x time for 2x ctx. Source read (fork tip 37c3322d0, `ggml/src/ggml-cuda/fattn-gqa-verify.cu` gv_run): the kernel ALREADY splits KV across workgroups (grid = n_splits x n_head_kv x n_vseq, LSE merge kernel; auto n_splits = min(ceil(2*104/4)=52, n_kv/256) -> 32 at 8k, 52 at 16k; env override `GGML_CUDA_FA_GQA_VERIFY_SPLITS`), so a split-K prototype is moot. The limiter is residency: LDS per WG = 43,520 B (sK 16,896 + sVt 20,480 + sP 5,120 at 4 waves + mask 2,048) against 64 KiB/CU -> 1 WG/CU; R = gqa*n_q <= 32 -> 2 tiles -> 4 waves/WG = 4 of 32 wave slots (12.5%) per CU. 8k: 128 WGs on 104 CUs = 1.23 dispatch waves (24-CU tail); 16k: 208 WGs = 2 full waves at 8-10 chunks (256-320 keys) each, i.e. latency-bound short WGs. Question: does (a) a split count that fills exactly one dispatch wave (GGML_CUDA_FA_GQA_VERIFY_SPLITS=26 -> 104 WGs; and 52 at 16k) or (b) an LDS cut below 32 KiB/WG (V not transposed through LDS, or K/V chunk 16 keys) so 2 WGs/CU co-reside, cut gv_fattn us/call at 16k n8 by >= 1.5x? model: GPU 27B verify path (as census); build: C19 fork 37c3322d0 HIP; metric: gv_fattn mean us/call, lower = better, plus test-backend-ops FLASH_ATTN_EXT GQA-verify shapes. Step 1 (no build): splits sweep 13/26/52/104 at 8k/16k/32k, n 1/4/8 via the env knob. Step 2 only if step 1 < 1.5x: LDS-cut variant on llama.cpp-experimental-gvfattn-lds-<date> behind a default-OFF knob. stop-on-answer: 16k n8 >= 1.5x faster with all test-backend-ops cases passing -> KEEP; stop-on-futility: best arm < 1.15x after step 2, or wall > 2 h. Owner: autokernel. (filed 2026-11-23) [no-belief: hypothesis-not-yet-measured]
      · done when: a published GPU row's RESULT.json records KEEP or DROP for the splits sweep (and, if run, the LDS-cut arm) with per-cell us/call and test-backend-ops pass counts.
      · result 2026-11-24 (row `ak-gvfattn-splits-gpu-20261123`, filed fail, NOT ticked: step 1 closed CLOSE_STEP2, step 2 LDS-cut arm still to run; C19 store gpu-20261123-37c3322d0-c19, 5 interleaved reps, correctness 68/68 per arm, residency ok): pre-registered rule needs speedup - aa >= 1.5 at kv32768 nb8 q8_0; best arm S26 (GGML_CUDA_FA_GQA_VERIFY_SPLITS=26) 342.90 -> 292.57 us = 1.172x (aa 0.0003, bootstrap 95% CI of ratio of medians 1.09-1.24, excludes 1.5); S13 0.665x, S52 0.998x, S104 0.770x. Across kv32768 q8_0 nb1-8 S26 is 1.17-1.18x; f16 kv32768 nb2-8 S26 is 1.09-1.16x, nb1 null 1.00x. Side observation, not the decision cell: at kv8192 S26 gives 1.48-1.65x (q8_0 nb1-8 1.56-1.62x, f16 nb2-8 1.48-1.65x; auto picks 32 splits there), so a split-count default change is a candidate separate from step 2. Next: step 2 = LDS < 32 KiB/WG variant (default-OFF knob, branch from C19), owner autokernel. [no-belief: row verdict filed by autokernel]
      · result 2026-11-24 (row `ak-gvfattn-lds-gpu-20261124`, filed fail rc=0, NOT ticked; step 2 LDS-cut closed CLOSE_BELOW_BAR; store gpu-20261124-c9d3fb29c-gvfattn-lds, 5 interleaved reps, correctness 82/82 per arm, witnesses ok (cut arms cut=1 kc=16 smem=24832, base smem=44544), residency ok): decision cell q8_0 kv32768 nb8 us A0 343.57 -> CUT 283.83 (1.2105x), CUTS26 371.64 (0.9245x), M26 292.00 (1.1766x), aa 0.0036; best CUT speedup-aa 1.207 < 1.5 (above the 1.15 futility floor). kv16384 nb8 q8_0 (A0 218.59 us): CUT 1.2229x, CUTS26 1.0642x, M26 1.3223x; kv16384 nb4 q8_0: CUT 1.3068x, CUTS26 1.0059x, M26 1.3367x; f16 kv16384 nb8: CUT 1.170x, CUTS26 1.307x, M26 1.290x. kv8192 nb8 q8_0: CUT 1.2974x, CUTS26 1.3633x, M26 1.6151x (q8_0 nb1-8 M26 1.56-1.62x; f16 nb2-8 CUT 1.51-1.65x, CUTS26 1.53-1.59x, M26 1.47-1.55x); nb1 null control ~1.00x on f16. LDS cut alone (2 WG/CU) gives 1.21-1.34x on q8_0 kv32768 nb1-8 and 1.27-1.43x on f16 nb2-8, and combining it with S26 hurts q8_0 at kv32768 (0.86-0.92x). RESULT SHA-256 40077f1088a6b11b12f479086d4670518fdc1cff07485eda363a366d2c846096 at `/mnt/raid0/llm/tmp/ak-gvfattn-lds-gpu-20261124/out/RESULT.json`. Next: the supported lever is the split-count default at kv8192 (M26 1.56-1.62x q8_0, 1.47-1.55x f16), a separate small default-change candidate; owner autokernel. [no-belief: row verdict filed by autokernel]
  - 2026-11-24 (autokernel) served follow-up row `ak-gvfattn-served-gpu-20261124-r6` NEUTRAL (AUTO store gpu-20261124-069c343f9-gvfattn-autotune, GGML_CUDA_FA_GQA_AUTO_TUNE=1 vs C20, 27B DFlash2 np1 served recipe, 6 rounds, every visit valid and resident, both AUTO_TUNE regime lines witnessed): the op cell is 1.34x faster (302 -> 227 us) but served tok/s is about 1.00x at 8k/16k/32k (B/A 0.999, 1.001, 1.009), every CI includes 1; np1 plain-decode arm NP1_NEUTRAL; test-backend-ops 3436/3436 pass; greedy identity OK (B divergences all within the A/A margin 0.056 nat). The op gain does not reach e2e on this recipe. Not ticked: this box's done-when (splits sweep and LDS-cut KEEP/DROP) is unchanged by this row. Result `/mnt/raid0/llm/tmp/ak-gvfattn-served-gpu-20261124-r6/out/RESULT.json`. [no-belief: box open]

## Track: autokernel-roofline-surface-loop

### Backlog
- [ ] **RSL-R6 PER-MODEL TIMING GATE** [non-inference] (widened by operator 2026-11-24 to EVERY served model) The chain times only 27B. Since AKPL-P3 (research 48a660cd2, 2026-11-21), `TIMING_MODEL` has been a constant at stage_bodies.py:58-59, with no stated rationale. `ab-timing` sits in GPU_STAGES, so only an MI210-served model could be timed, and 27B was the only one. KLD policy covers only q38_27b and q38fn. Fix: derive the timed set from the registry server_mode via census_coverage.served_set, not a hand list. Today's set: 27B on the MI210 (architect_critic :8083); Qwen3.8-Flash-Next on the CPU (architect_general :8074, NUMA_FULL); A3B on the CPU (frontdoor :8070) plus A3B on the MI210 as planned next-GPU at its RSL-R4 weight; and any further served host the registry gains. DS41-Flash is out of scope (operator 2026-11-24; the registry has only catalogue and graveyard rows for it). worker_vision (:8086) has no model_role and shows as unmapped until classified. Each surface gets a greedy speed cell on its own served device and shape, with its own A/A floor; CPU cells run on that host's served topology and claim, not on the GPU lane.
      · done when: stage_bodies takes the timing model and device from the candidate's path via served_set; every live and planned path has a timing cell with its own A/A floor; a path with no cell shows `ungated` on /loop; --test-mode runs no binary
      · owner: autokernel
- [ ] **RSL-R6-A3B-FLOOR A3B CPU tg128 A/A timing floor on the served :8070 topology** [inference] What are the 1-pair and 24-pair floors of the tg128 timing instrument (llama-bench -p 0 -n 128, the chain ab-timing surface) for the A3B frontdoor path, on its own served topology (registry path a3b-q8_0-cpu|cpu: whole host, two NUMA-half instances launched concurrently), via the canonical runner `python3 -m autokernel.loop.cpu_timing_runner --calibrate --pairs 24` (research 1146bbbd1), quiet host, unit=process, n>=24 pairs? Without it the A3B path reads `ungated` and fold-check refuses keeps on it (RSL-R6). model: Qwen3.6-35B-A3B-MTP-Q8_0 (served argv from the registry via mk_ak_row --served-ref frontdoor); build: C21 store cpu-20261124-98ff8a42a-c21 in both arms, no knob; metric: tg128 aggregate tok/s, pair sd of ln(B/A), higher = better; stop-on-answer: quiet cpu-aa-calibration floor file written (24 pairs); stop-on-futility: missing input, runner refusal (FUTILITY_HARNESS_*); gate-class = futility-only; row `ak-a3b-cpu-aa-floor-20261124`. est 10000 s.
      · done when: floor filed into the chain gate
      · owner: autokernel
- [ ] **RSL-R6-Q38FN-FLOOR Q38FN CPU tg128 A/A timing floor on the served :8074 NUMA_FULL topology** [inference] What are the 1-pair and 24-pair floors of the tg128 timing instrument (llama-bench -p 0 -n 128) for the Qwen3.8-Flash-Next CPU path on its served topology (registry path q38fn-ud-iq4xs-cpu|cpu: :8074 NUMA_FULL whole host), via the canonical runner `python3 -m autokernel.loop.cpu_timing_runner --calibrate --pairs 24`, quiet host, unit=process, n>=24 pairs? Whole-host row, published with STOP in its row dir. model: Qwen3.8-Flash-Next UD-IQ4_XS (served argv from the registry via mk_ak_row --served-ref architect_general); build: C21 store cpu-20261124-98ff8a42a-c21 in both arms, no knob; metric: tg128 tok/s, pair sd of ln(B/A), higher = better; stop-on-answer: quiet cpu-aa-calibration floor file written (24 pairs); stop-on-futility: missing input, runner refusal (FUTILITY_HARNESS_*); gate-class = futility-only; row `ak-q38fn-cpu-aa-floor-20261124`. est 14700 s.
      · done when: floor filed into the chain gate
      · owner: autokernel
- [ ] **RSL-R6-OPPERF-CAL-27B-GPU 27B MI210 op-perf A/A floor over the served Q8_0 MUL_MAT grid** [inference] What is the per-cell A/A op-perf floor (p95 |median effect| % at 5/9/20 pairs) of the RSL-R6 op-perf gate for path 27b-q8_0|mi210 over its full served grid (9 Q8_0 MUL_MAT shapes x n 1..8 = 72 cells, ROCm0), via the canonical runner `python3 -m autokernel.loop.op_perf_runner --calibrate --pairs 24` (research f24b5eb47 export), unit=process, n=24 pairs, quiet MI210 + q3? Without it every 27B op-perf cell is UNMEASURED. build: gpu-20261124-5d85e7e73-servedperf (llama.cpp-experimental-c22-served-perf-20261124 = C21 98ff8a42a + perf-mode served-shape registration `served_shape_perf_v1`, no kernel change) in both arms; metric: us/run per cell, lower = better; stop-on-answer: op-perf-aa floor file written; stop-on-futility: missing input, runner refusal (FUTILITY_HARNESS_*); gate-class = futility-only; row `ak-opperf-cal-27b-gpu-20261124`, priority_rank 20. est 5400 s.
      · done when: floor filed into the op-perf gate (op-perf-aa.27b-q8_0_mi210.json under loop-memory/calibration, 72 cells, n_pairs 24)
      · owner: autokernel
- [ ] **RSL-R6-OPPERF-CAL-Q38FN-CPU Q38FN CPU op-perf A/A floor over the served UD-IQ4_XS expert grid** [inference] What is the per-cell A/A op-perf floor of the RSL-R6 op-perf gate for path q38fn-ud-iq4xs-cpu|cpu over its full served grid (shexp MUL_MAT + expert MUL_MAT_ID 16/10, n 1..5 = 20 cells, each the sum over its UD-IQ4_XS routed types), on the served :8074 NUMA_FULL topology, via `python3 -m autokernel.loop.op_perf_runner --calibrate --pairs 24` (research f24b5eb47 export), unit=process, n=24 pairs, whole-host quiet? Whole-host row, published with STOP in its row dir. build: cpu-20261124-5d85e7e73-servedperf in both arms; metric: us/run per cell, lower = better; stop-on-answer: op-perf-aa floor file written; stop-on-futility: missing input, runner refusal (FUTILITY_HARNESS_*); gate-class = futility-only; row `ak-opperf-cal-q38fn-cpu-20261124`. est 10800 s.
      · done when: floor filed into the op-perf gate (op-perf-aa.q38fn-ud-iq4xs-cpu_cpu.json under loop-memory/calibration, 20 cells, n_pairs 24)
      · owner: autokernel
- [ ] **RSL-R8 PER-MODEL QUALITY GATE** [non-inference] (operator 2026-11-24, sibling of RSL-R6) The chain's KLD and quality policy (loop/graph_kld_policy.json) covers only q38_27b and q38fn, so A3B has no quality gate. Add A3B for the CPU-served frontdoor path and for the planned MI210 path, each with its own KLD floor, and derive the set of gated models from census_coverage.served_set so that a newly served model with no policy entry shows as `quality-ungated` instead of passing silently.
      · done when: graph_kld_policy covers every live and planned served path, each with its own floor; a fixture test fails when a served path has no policy entry; --test-mode runs no binary
      · owner: autokernel
- [ ] **AK-BNSIG-PRUNE-REFUSE** [operator-decision] Promote bottleneck-signature pruning from WARN to refusal after signatures are validated on about 3 more kernels (autokernel condition) NEEDS-OWNER
      · done when: autokernel confirms the classes on >=3 further kernels and the pruning ladder is set to refuse
      · gate: AK-BNSIG-CENSUS-TOPN
      · note (2026-11-26, autokernel): the condition counts kernels whose signature is CONFIRMED by an independent diagnosis or a lever outcome, not merely classified. Confirmed 1/3: q8mf6 issue_bound (VALU/issue analysis, issue 0.46; lean/wt levers that ignored it failed). Classified only: q8sk (skinny-balance 0% served is consistent but weak), rms_norm, silu. Autokernel reports further confirmations (post-reboot).
      · operator decision (2026-11-26, AskUserQuestion): refuse only after 3 CONFIRMED signatures; stay advisory until then. On the 3rd confirmation, set the --signature-prune default to refuse and tick this box.
- [ ] **AK-BNSIG-GDN-DECODE** [inference] Measure the bottleneck signature of the served 27B gated_delta_net decode kernel (gated_delta_net_cudaILi128ELb0ELb0EfLb0E at grid 3072) with a decode-shaped signature row, since llama-bench pp8 dispatches it only at grid 393216
      · done when: a signature row files with gated_delta_net witnessed at grid 3072 and its class applied to the census record
      · gate: AK-BNSIG-CENSUS-TOPN
