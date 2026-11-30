# EPYC Root — AI Assistant Guide

## Purpose

Umbrella repository for cross-repo coordination and governance. No application code lives here — orchestrator code is in `epyc-orchestrator`, research in `epyc-inference-research`, llama.cpp patches in `epyc-llama`.

## 2026-11-29 Reset Directive (Authoritative Override)

Ratified per operator-approved 3-month forensic audit (`epyc_3month_forensic_audit_20261129.md`):

- **Post-2026-11-29 Memory-BW Era (`E22-cpu-membw-ddr5-5600-20261129`):** DDR5-5600 + DF channel interleave ON (`117.8-124.8 GB/s` 24T, `248.8 GB/s` 48T, `485.9-539.3 GB/s` 96T). All pre-2026-11-29 CPU bandwidth/NUMA timings are invalid for cross-era comparison. Run `scripts/session/preflight_membw.sh` before any CPU benchmark (`hsmp.py` retired). Do NOT reopen DF-interleave/APBDIS/FCLK. Monitor host `DIMMA~F` (<85°C alarm). Re-test `--interleave=all` vs local/quarter/half placement.
- **Vidya Belief Kernel QUARANTINED (`vidya-belief-quarantine`):** Do NOT require `[belief: ...]` or `[no-belief: ...]` tick tags, do NOT create `VB-*-WIRE` adapter tasks, and skip `cite-check` in `index_state.py`. Record commit SHA + artifact path directly on benchmark verdicts.
- **Autonomous Loops Held:** Keep `autokernel/loop/` (`op-ak-hold`) and unbudgeted Codex/Claude dispatchers (`op-token-dispatcher-restart`) permanently stopped; use `region-lock` + slim `rowflow` only for compute-slot mutual exclusion.
- **Research Intake Digestion (High Volume, High Conversion):** Keep research ingestion active, and route promising leads directly into crisp, smoke-testable handoff rows eligible for bounded keeper smoke slots rather than stalling as unexecuted prose.
- **Orchestrator Non-Inference Flag Development:** Code-only feature flags in `epyc-orchestrator/src/features.py` may continue landing behind default-`False` switches pending the 2nd GPU, model reshuffle, and AutoPilot relaunch; track activation readiness cleanly without blocking non-inference implementation.
- **Narrowed Ratification Scope:** Operator ratification scripts apply strictly to (a) production kernel/stack promotions, (b) `MEASUREMENT.md` protocol math & `instrument_eras.yaml`, and (c) filesystem/security boundaries — NOT agent prose tweaks or internal code-line budgets.

## Act, Don't Defer — read this before deciding to stop

**The default is ACT.** Escalation is the exception and must earn itself. Before deferring, escalating, or
writing anything into a "Deferred / Open / Awaiting operator" list:

> **Name the specific decision only the operator can make, or the external event you are waiting on.**
> If you cannot name one in a single sentence, you are not blocked — **finish the work.**

- **Find a bug → fix it.** **Find a gap → close it.** Neither is an "open item".
- **Work the operator already approved is not re-openable** by restating it as a question.
- A genuine choice → decision package (options + tradeoffs + recommendation) — and **keep going on
  everything that does not depend on the answer.** A pending decision blocks its own item, never the rest.
- **Recurrence check:** an item appearing in two consecutive wrap-ups or status reports with an unchanged
  blocker is proof it was never blocked. Do it *before* writing anything else.
- Mentioning something in passing is fine. Mentioning it **instead of doing it** is the failure.
- **Reporting and acting (2026-11-21):** an authorized action is executed, not re-asked; a report's last line
  is `Next:` + owner; re-probe a blocker older than 1 h (`scripts/session/recheck_blocker.py`) before
  repeating it. Report shape: `.claude/skills/report-format/`. Canonical: `OPERATING_CONSTRAINTS.md` →
  *Act, Don't Defer* → *Reporting and acting*.

The operator should not have to hand-hold a workflow to a clean conclusion. Full rule, with the admission
test and its origin: [`agents/shared/OPERATING_CONSTRAINTS.md` → *Act, Don't
Defer*](agents/shared/OPERATING_CONSTRAINTS.md#act-dont-defer--the-admission-test-for-escalating-at-all).

## Repository Map

| Repo | Working path | Contents |
|---|---|---|
| epyc-root (this) | `/workspace` | Governance, handoffs, measurement constitution, agent files |
| epyc-orchestrator | `/workspace/repos/epyc-orchestrator` | Orchestrator, API, autopilot, registries |
| epyc-inference-research | `/workspace/repos/epyc-inference-research` | Benchmarks, canonical recipes, research |
| epyc-web | `/workspace/repos/epyc-web` | AMD AI Lab website and GitHub Pages publication |
| epyc-llama | `/workspace/repos/epyc-llama` → `/mnt/raid0/llm/llama.cpp` | Production llama.cpp kernel tree (FROZEN) |
| epyc-whisper | `/mnt/raid0/llm/whisper.cpp` | Production STT kernel (FROZEN, `production-speech-v1`) |
| epyc-qwentts | `/mnt/raid0/llm/qwentts.cpp` | Production TTS kernel (FROZEN, `production-speech-v1`) |

Coupling edges: `.claude/dependency-map.json`.

**2026-09-22 v10 final freeze**: production runs ONE kernel, **production-consolidated-v10** (canonical tree `/mnt/raid0/llm/llama.cpp`, frozen at `ffc1bac82eeca6f9099e1ccd9ba49703c460a115`, `llama-server --version` reports `10303`). Ratification: [`artifacts/operator/ratify_v10_final_freeze_20260922.json`](artifacts/operator/ratify_v10_final_freeze_20260922.json), SHA-256 `4a0e6c832bb34cb587de38574e3e163be6b14f6ff598c2e3044a1815e99526d8`. v9 (`0db32c06e3e550065b78311a6031ef3dd2c4f27c`, binary `10125`) is the rollback anchor, archived under `kernels/archive/{cpu,gpu}-20260810-0db32c06e`. **v10 is the first production kernel served from the KERNEL STORE, not from the source tree's own `build/` and `build-hip/`** — `kernels/production/{cpu,gpu}` are the serving path, the frozen tree's in-tree build dirs still hold the v9 binaries, and anything that hardcodes `llama.cpp/build/bin` is reading a kernel that serves nothing. `scripts/session/verify_llama_cpp.sh` enforces branch, commit and clean tracked state on the tree plus version, digest and ggml linkage on the store; `scripts/session/verify_kernel_store.sh` walks the store's own integrity. **ik_llama.cpp is fully deprecated as a serving path** (tree on disk = reference/measurement instrument only).

**iqk coverage (v10, inherited unchanged from v9/v8)**: `GGML_IQK=1` accelerates supported K/legacy quants plus IQ2/IQ3 and IQ4_XS; **IQ1 remains stubbed**. See [`handoffs/active/tq3-quantization-evaluation.md`](handoffs/active/tq3-quantization-evaluation.md).

### Experimental Kernel Workflow & Production-Kernel Immutability

**2026-09-22 production kernel set**: the freeze covers a production **KERNEL SET**, not one kernel — `llama.cpp` @ `production-consolidated-v10`, `whisper.cpp` @ `production-speech-v1` (`b30737922`, ggml 0.18.0, STT), `qwentts.cpp` @ `production-speech-v1` (`2c1b5182e`, ggml 0.17.0, TTS). The speech-kernel ratification remains [`artifacts/operator/ratify_speech_kernel_freeze_20260731.json`](artifacts/operator/ratify_speech_kernel_freeze_20260731.json). Both speech kernels carry load-bearing gfx90a/ROCm-6.2 patches. The three trees run three different ggml generations, so **every launcher must set its own `LD_LIBRARY_PATH`** and prove it with `epyc-inference-research/scripts/utils/verify_ggml_linkage.sh` (it lives in the research repo, not root) — a binary that inherits another tree's ggml runs silently wrong. `scripts/session/verify_speech_kernels.sh` enforces the speech branches.

**Production kernels are FROZEN.** `production-consolidated-v10` (and future `-v11`, …) must NEVER be modified, rebased, built, or committed to unless the operator EXPLICITLY authorizes it. We *version past* production — never patch it in place. ALL kernel/benchmarking work happens on `llama.cpp-experimental` branches. Every new kernel feature follows four steps, in order:

1. **Pull fresh production → `llama.cpp-experimental`** — start from the *current* production tip so all its optimizations are present; never accumulate on a long-lived branch forked from an old tip (origin: INC-20260706-iqk-missing-subsystem, `docs/reference/agent-config/INCIDENT_LOG.md`).
2. **Build** in `llama.cpp-experimental`.
3. **Validate no regressions** vs production (GPU + CPU).
4. **Deploy** as a NEW production version. The candidate must be the FULL build (fresh production + all new features) validated as a whole — never reconciled via cherry-picks at promotion time; bench numbers come from the full candidate binary. Promotion checklist includes baking the project agent-file overlay (`docs/reference/agent-config/llama-tree-overlay/`) into the candidate so the new production tree ships freeze-aware agent files.

Champion contents and promotion presence gates: [`docs/reference/kernel-manifests/`](docs/reference/kernel-manifests/README.md).

**Forward-port rule (V6R-4b / OP-58).** Forward-port one feature per commit. Before reverting a bundled commit, split it and revert only the gated-out parts. A feature's test travels with it through every consolidation (enforced in code by the DS41-C116 kernel-preservation gate, `kernel_coverage.py`). Origin: INC-20260925, our own OpenMP parallel repack (`52ddd3200`) lost in the bundled v6 Stage 1a revert (`docs/reference/agent-config/INCIDENT_LOG.md`).

## Working-tree identity

**Single source of truth**: `/workspace/repos/<name>` is a symlink to `/mnt/raid0/llm/<name>` (`/mnt/raid0/llm/llama.cpp` for `epyc-llama`) — parallel sessions on either path share one clone, branch, and staging area. Identity check: `stat -c %i /workspace/repos/<name>/.git` equals the target's. `scripts/clone-repos.sh` (idempotent, `DRY_RUN=1` to preview) creates/repairs the symlinks and backs up divergent clones — if the two paths ever show divergent commits, push unique commits from both sides first, then re-run it.

## Handoff Workflow

- `handoffs/active/` — In-progress · `handoffs/blocked/` — Waiting · `handoffs/completed/` — Done · `handoffs/archived/` — Historical
- **Start here**: [`handoffs/active/master-handoff-index.md`](handoffs/active/master-handoff-index.md) — **router only** (~70 lines): a domain table, the operator decision queue, and a generated backlog rollup. It owns no backlog rows. Live campaign posture is in [`handoffs/active/CURRENT-CAMPAIGN.md`](handoffs/active/CURRENT-CAMPAIGN.md).
- **Six domain indices** carry the work, one thin row per handoff (`ID | Track | Handoff | Next action | Deps`). **Every active handoff is owned by exactly one index** — a second row is a defect. Liveness (`open`, `last_advanced`, blocked) is **generated**, never hand-written: `python3 scripts/handoffs/index_state.py` writes `handoffs/active/.index-state.json` + the master rollup; `--check` gates coverage/schema/freshness and must exit 0 before committing.
- Standing strategic assessment (2026-06-12): `handoffs/completed/fable5-findings-*`, start at the executive summary.
- **Checkbox discipline**: the dashboard counts checkbox state ONLY. Canonical, with the never-tick scope, the frozen-handoff exception and the blocked/partial checkpoint states: `agents/shared/SESSION_LIFECYCLE.md` → *Two axioms*.
- **Dispatching or claiming a row: the task TEXT is the identity, `file.md:LINE` is only a hint**;
  if they disagree the text wins, and a screener proves WELL-FORMED, not STILL-NEEDED. Anchor rot,
  the measured rates, the re-resolution command and the AUD-2 schema enforcement are canonical in
  [Dispatching Backlog
  Work](agents/shared/OPERATING_CONSTRAINTS.md#dispatching-backlog-work--the-task-text-is-the-identity).
- **Handoff standard (2026-11-19/20)**: thin rows are being GENERATED by `index_state.py` (hub regen only) beside the hand-written ones, from each handoff's `**Row**`/`**Domain**` header and its top dispatchable box (`.box-index.json`); the hand rows stay authoritative until the handoff-standard hand-row drop (C6) lands. Sessions never edit generated blocks. `--check` is diff-scoped for boxes (a new box, or one whose own field lines were edited, needs `· done when:`). `handoffs/active/holds.yaml` is the single operator-exclusion source; a missing or unreadable one fails closed.
- Authoring/editing an index: `docs/guides/agent-workflows/handoff-index-authoring.md` — the thin-row contract. Rows carry a pointer and a next step; **status, evidence and history never go in a row**. On completion, extract findings to docs, move to `completed/`, and delete the row.

## Dashboards

Adding or changing a dashboard surface? The **plane rule** is one paragraph in
[`dashboard/README.md`](dashboard/README.md): data contracts live with the subsystem they observe;
pages, nav and the registry live with the hub (`:8100`); every new dashboard needs a registry entry
**plus** a health probe **plus** a freshness envelope; no unregistered pages. Note which probe:
`/health` is transport-only (*the process is serving*) and stays green over a dead producer —
`/api/health` is the three-valued fold that answers *is what this page shows still true*.

## Progress Tracking

Daily progress in `progress/YYYY-MM/YYYY-MM-DD.md`. Always update after significant work.

## Agent Logging

```bash
source scripts/utils/agent_log.sh
agent_session_start "Session purpose"
agent_task_start "Description" "Reasoning"
agent_task_end "Description" "success|failure"
```

Audit trail in `logs/agent_audit.log`; analysis via `scripts/utils/agent_log_analyze.sh --summary`.

## Measurement & Claims

The [measurement constitution](MEASUREMENT.md) is authoritative (protocol annexes in `measurement/protocols/`); use its agent digest, [MEASUREMENT_POLICY.md](agents/shared/MEASUREMENT_POLICY.md), for claim grammar, era handling, codified recipes, deterministic replay, and consolidated ratification. The measurement trust boundary is human-amendment-only.

**Measurement sufficiency:** every measurement states its question, expected effect versus sample-size error, checkpoints, and stop-on-answer / stop-on-futility rules; reuse valid evidence first, save incremental results, and stop when the scoped question is answered. Formal-gate cells stay futility-only at interim looks until OP-ABSEQ / OP-PQP / OP-ALPHAWIN are decided. Canonical: [`measurement-sufficiency.md`](docs/guides/agent-workflows/measurement-sufficiency.md).

## Session Management

- `scripts/session/session_init.sh` — discover models, verify llama.cpp
- `scripts/session/health_check.sh` — system health
- `scripts/session/verify_llama_cpp.sh` — branch safety
- `scripts/nightshift/` — autonomous overnight runs
- **Never stop readying inference tasks** while any un-readied one exists; no gate (park, stuck rule, target, cooldown) may override it — [backlog-churn-flow.md → *The one rule no gate may break*](docs/guides/agent-workflows/backlog-churn-flow.md).
- **Inference backlog piling up / compute idle while rows are queued?** The packing discipline (bins, derived
  booking class, grant-writer invariants, the operator STATUS/ETA report) is the project skill
  `.claude/skills/inference-backlog-scheduling/` on top of `docs/guides/agent-workflows/compute-fillers.md`;
  `scripts/queue_status.py` there prints COMPLETE / RUNNING / BOOKED / ARMED-UNBOOKED / BACKLOG read-only.

## Historical Documentation Warning

`handoffs/archived|completed/`, `progress/`, and `CHANGELOG.md` describe historical state (possibly the pre-2026-02-25 monorepo at `/mnt/raid0/llm/claude`). **Verify against actual code before trusting archived descriptions.**

## Code Style

- Shell: `#!/bin/bash` with `set -euo pipefail`
- Run validation after producing artifacts

## Process Management

- **Kill only PIDs you captured yourself. NEVER `pkill`/`pgrep` on a name pattern on this host** — it is a shared box, so any name pattern is a wildcard over other sessions' processes, and a guard process's argv necessarily contains the names it guards (origin: INC-20260731-broad-process-pattern-kills — `llama-server -m` killed another agent's server twice, and `earlyoom` died because its command line contains `--ignore ^(llama-server|sd-server)$`).
- After killing a process, **verify it is dead** (`ps -p <pid>`); escalate SIGTERM → SIGKILL; never report success until confirmed.
- Before declaring a fix deployed to a long-lived process, check the running process isn't stale (`ps -o lstart -p <pid>` vs file mtimes); restart if needed.
- **A build path or directory name does not identify the binary it contains.** Any brief that names a
  build artifact must require a content-based freshness proof before anyone reasons from it: bind the
  artifact to an approved source commit/build manifest or verify a fix-specific symbol/setting in the
  binary (for example, `strings <lib> | grep <KNOB>`). A version string counts only when it uniquely
  identifies the expected source commit. **mtime, directory names, and the command used to invoke a build
  are not proof of its contents**; mtime can flag a stale artifact but cannot establish freshness. In
  particular, before diagnosing a kernel/GEMM/library bug, prove the running binary contains the fix —
  a null from a knob that is not compiled in is not evidence about that knob. After reverting diagnostic
  instrumentation, rebuild and verify the revert structurally (`strings` shows zero instrumentation
  symbols), never by assertion. Origin: HYG-1 / INF-70 C9 (2026-09-04) — `libggml-cpu.so` predated its
  own fix by two days, so source inspection exonerated code the running library never contained, and two
  agents spent two days diagnosing a live kernel defect that did not exist. The remedy was a rebuild.
- **API reload vs full stack**: orchestrator API (uvicorn :8000) restarts via `orchestrator_stack.py reload orchestrator` — do NOT reload the whole stack. API-only: do NOT stop autopilot (it reconnects). Full stack: stop autopilot first.
- **Reload ownership**: HOW above ≠ WHO/WHEN — if a session owns the inference, all reloads are executed by that session at its own boundary. Full rule: `agents/shared/OPERATING_CONSTRAINTS.md` → *Inference and Benchmarks*.

## Research Intake

- **Never dismiss a research source, model, or technique as "not applicable" without asking the user first** — existing infrastructure often makes things feasible. When in doubt, flag for review.
- **Missing software, plumbing, kernels, server features, platform ports or upstream "not supported" are never a decline reason** — they are build costs to estimate and plan (operator, 2026-10-21). Only real technical constraints limit; they call for a workaround design. See `agents/shared/OPERATING_CONSTRAINTS.md` → *Act, Don't Defer*.

## Belief Kernel — wiring new sources

If a process you are working on produces **measurements or verified findings**, surface the wiring
task *immediately*: add a row to the source table in
[`scripts/vidya/adapters/README.md`](scripts/vidya/adapters/README.md) and a task in
[`handoffs/active/vidya-belief-substrate-program.md`](handoffs/active/vidya-belief-substrate-program.md).
Not later, not "when the substrate is ready".

Wiring the **write** side is cheap and permanent; retrofitting the **read** side is impossible — a
tuple invented on read claims warrant the original run never captured. `benchmarks/results` is the
standing proof: 4,562 files, no write-side hook, 0 of 200 sampled carry a usable claim tuple, so
they can never gate a decision.

That forbids inventing a run's **measurement** warrant. It does not forbid recording what was
**concluded**: a conclusion committed to a handoff or progress report enters as an OBSERVATION
(`Judged/Located`) with its commit, path and line, through the committed-conclusion register. A
result tick carries `[belief: clm_<id>]`, `[belief: cc]` or `[no-belief: <reason>]` (wrap-up
belief-capture gate; `agents/shared/SESSION_LIFECYCLE.md` → *Two axioms*). A loop is "wired"
only when its planning-context canary passes
(`docs/guides/agent-workflows/agent-loop-design.md` → *"Wired" is a canary result*).

**Do not write a new grading rule.** An adapter *projects* its native record into a `ClaimTuple`
and `claim_tuple.grade()` decides; the carrier is shared but each source class has exactly one
ladder, and the registry refuses a second. Contract: `docs/design/vidya-pilot-spec.md` §4.7.

**Citing an intake entry as rationale?** `python3 scripts/vidya/cli.py cite-check --as-of <ts>`
gates `intake-NNN` citations in handoffs, wiki and docs (exit 3 on a refuted, conflicted, or
dangling one). Three forms: `intake-896` relies on the whole entry and **inherits every defect of
every claim in it**; `intake-896#03` relies on one claim; `intake-896#record` *discusses* the record
and asserts nothing. Prefer the precise forms — and note that writing *about* an entry in prose is
itself a citation, so a findings write-up needs `#record` or it flags its own report. The consumer
table is in [`scripts/vidya/adapters/README.md`](scripts/vidya/adapters/README.md).

## Debugging

- **Always confirm metric direction** (higher/lower=better) and correct baselines before proposing fixes; identify root cause, don't patch symptoms.
- If unsure about objective or metric semantics, ask before proceeding.
- **A measurement whose window does not overlap the phenomenon is not evidence of its absence.**
  Sample DURING, never after. The persistence requirement, the two-samples-to-act versus
  name-your-count-to-claim split, and why `llama-bench` makes 0% VRAM the *normal* reading are
  canonical in [Observation
  Windows](agents/shared/OPERATING_CONSTRAINTS.md#observation-windows--a-sample-that-misses-the-phenomenon-proves-nothing).
- **"I invoked the HIP build" is not evidence of a HIP run, and `ldd` cannot prove one** —
  llama.cpp *dlopens* `libggml-hip.so`, so the executable shows zero HIP linkage either way while
  `/etc/environment` puts the CPU build early in `LD_LIBRARY_PATH` (the three-ggml-generations
  hazard above). Prove residency: `verify_ggml_linkage.sh`, non-zero VRAM sampled during the run,
  KFD process count. Full rule: [Inference and
  Benchmarks](agents/shared/OPERATING_CONSTRAINTS.md#inference-and-benchmarks).

## Agents & Automation

- **Fan out subagents when the work is genuinely parallel — width is a ceiling, not a floor.** Your own thread is for
  review, integration and task boundaries; execution goes to subagents, **up to 3–5 concurrently as a ceiling, never a floor**, on the cheapest capable
  model and lowest adequate effort, set explicitly.
  The width, the model/effort matching, the PROPOSED-work review gate **and the ratified
  *When NOT to fan out* exceptions** (sequential phases, tightly coupled components, shared state,
  and decomposition by ROLE — a measured anti-pattern) are canonical in [Parallel Subagent
  Fan-Out](agents/shared/OPERATING_CONSTRAINTS.md#parallel-subagent-fan-out--the-default-working-mode-of-every-main).
  Read the exceptions there before deciding not to fan out — do not infer them.
  Main thread = management + review of completed work; each subagent runs on the cheapest capable
  model/effort, set explicitly (`agents/README.md` → Model Routing); never `fork` for cheap work;
  no recurring LLM polling, use zero-token watchers (`agents/shared/OPERATING_CONSTRAINTS.md` → *Token-Efficiency
  Operating Rules*).
- **Index rows, intake entries and handoff stubs: a subagent may PREPARE, the owning session
  APPLIES.** Drafting the row text, running `scripts/handoffs/index_state.py --check` and reporting
  the exact diff is preparation. Adding, deleting or re-pointing a row is never a subagent's own
  write; widening that needs explicit user approval. (ruling (b), 2026-08-16 —
  `agents/shared/OPERATING_CONSTRAINTS.md` → *Doctrine rulings*)
- **Codex delegation & long-horizon throughput contract**: `agents/shared/OPERATING_CONSTRAINTS.md` → *Codex Delegation & Long-Horizon Throughput*.
- **Bus drain (M1)**: at every task boundary run `scripts/coordination/session_bus.py drain --agent <your-roster-id> --triage`; act on assignments/nudges; write acks to **your own** outbox with `corr_id` for routed items; never write another agent's file. Contract: [`coordination/session-bus/BUS_PROTOCOL.md`](coordination/session-bus/BUS_PROTOCOL.md).
  Push, don't wait to be noticed: a cross-session handoff is `SendMessage` plus a flag file
  touched on success AND failure — see `agents/shared/OPERATING_CONSTRAINTS.md` → *Token-Efficiency
  Operating Rules*.
- **The 15 coordination invariants are canonical in [`agents/shared/INVARIANTS.md`](agents/shared/INVARIANTS.md)** — single writer, never block on the bus, claims acquired never observed, trust boundaries human-only, never tick another agent's checkbox, two-sample persistence, and the rest. Cite that file; never restate an invariant.
- **Doctrine rulings (2026-08-16)** — wrap-up cadence, subagent index edits, role-based decomposition: `agents/shared/OPERATING_CONSTRAINTS.md` → *Doctrine rulings — 2026-08-16*.
- **Wrap-up cadence: one task done = one wrap-up, AS YOU GO.** Only index PRUNING and the wiki compilation sweep wait for an operator-invoked `/wrap-up`, and nothing may auto-trigger the routine. Full contract: `agents/shared/SESSION_LIFECYCLE.md` → *Wrap-up cadence*.
- **Coordinating other sessions?** Role file: [`agents/coordinator-agent.md`](agents/coordinator-agent.md). Session lifecycle (wrap-up, `/clear`, close, idle-main axiom): `agents/shared/SESSION_LIFECYCLE.md`.
- **Refresh your heartbeat at the same boundary**: `session_bus.py append --agent <id> --target heartbeat --json '{"state":"working","task_id":"<id>"}'` (`idle`|`working`|`draining`). Written once it is a birth certificate, not a liveness signal, and a stale one is worse than none.
- **Reading ANOTHER session's state? Three states, not two — working / compacting / idle**, and
  pane text can never clear a main. The instrument, the adapter-refusal rule and the
  hardware-wins-if-it-persists arbitration are canonical in [Reading another session's
  liveness](agents/shared/SESSION_LIFECYCLE.md#reading-another-sessions-liveness--three-states-not-two).

## Operator Decision Requests

See **Act, Don't Defer** at the top of this file before escalating anything. When a choice genuinely is
the operator's, use the canonical [operator decision-package contract](agents/shared/OPERATING_CONSTRAINTS.md#operator-decision-requests). In Claude Code, deliver it through the **AskUserQuestion tool**: context in the question,
tradeoffs in each option, recommended option first. Never as prose alone.

<!-- gitnexus:start -->
<!-- gitnexus:keep -->
# GitNexus — Code Intelligence

Indexed as **epyc-root** (42864 nodes, 57165 edges, 462 clusters, 300 execution flows). Use the `gitnexus` CLI; `gitnexus-*` skills auto-surface in the Skill tool.

**Re-index when stale:** `scripts/gitnexus-analyze.sh` — NOT bare `gitnexus analyze` (re-installs skills into a nested subdir and rewrites this block). The wrapper takes a nonblocking per-repo lock at `/tmp/gitnexus-<repo>-analyze.lock`; exit `75` means another analyze is already running — wait/retry, never delete `.gitnexus/` metadata.

## Required before editing

- Run `gitnexus impact <symbol> --direction upstream`. Report blast radius + risk to the user. STOP and warn if HIGH or CRITICAL.
- Run `gitnexus status` once per session; re-analyze via wrapper if stale.

## Required for renames / refactors

- Run `gitnexus context <symbol>` to enumerate every caller/file BEFORE editing. Find-and-replace alone is unsafe.
- See the `gitnexus-refactoring` skill for the full workflow.

## Skills (invoke via Skill tool)

`gitnexus-exploring` · `gitnexus-impact-analysis` · `gitnexus-debugging` · `gitnexus-refactoring` · `gitnexus-guide` · `gitnexus-cli`

## Additional CLI

`gitnexus query <concept>` (execution flows) · `gitnexus cypher <query>` (graph) · `gitnexus wiki` (docs)
<!-- gitnexus:end -->
