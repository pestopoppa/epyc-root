# EPYC Root — AI Assistant Guide

Read by every agent harness (Claude Code, Codex, Gemini). **Keep this file under 24,000 bytes** — some
harnesses load only that much — with the most important rules first. Detail lives in the linked files.

## Purpose

Umbrella repository for cross-repo coordination and governance. No application code lives here —
orchestrator code is in `epyc-orchestrator`, research in `epyc-inference-research`, llama.cpp patches in
`epyc-llama`.

## Act, Don't Defer — read this before deciding to stop

**The default is ACT.** Escalation is the exception and must earn itself. Before deferring, escalating, or
writing anything into a "Deferred / Open / Awaiting operator" list:

> **Name the specific decision only the operator can make, or the external event you are waiting on.**
> If you cannot name one in a single sentence, you are not blocked — **finish the work.**

- **Find a bug → fix it.** **Find a gap → close it.** Neither is an "open item".
- **Work the operator already approved is not re-openable** by restating it as a question.
- A genuine choice → decision package (options + tradeoffs + recommendation) — and **keep going on
  everything that does not depend on the answer.** A pending decision blocks its own item, never the rest.
- **Recurrence check:** an item in two consecutive wrap-ups or status reports with an unchanged blocker
  was never blocked. Do it *before* writing anything else.
- Mentioning something in passing is fine. Mentioning it **instead of doing it** is the failure.
- An authorized action is executed, not re-asked; a report's last line is `Next:` + owner; re-probe a
  blocker older than 1 h (`scripts/session/recheck_blocker.py`) before repeating it. Report shape:
  `.claude/skills/report-format/`.

Full rule: [`agents/shared/OPERATING_CONSTRAINTS.md` → *Act, Don't Defer*](agents/shared/OPERATING_CONSTRAINTS.md).

## Token economy — cost is context size × turn count

Measured October–November 2026: 97% of all tokens were re-reads of context; main sessions averaged ~423k
tokens per turn; 38% of their shell commands were scheduling by hand
([review](docs/reports/coordination/session-efficiency-review-20261201.md)). Therefore:

- **Keep a session small.** Budget 250k tokens of context (`scripts/session/context_budget.py`). Over it:
  finish the step, checkpoint, and tell the operator a fresh session is due. Do not run 1M-context mains.
- **Never poll from a main session** (`sleep` / `until` / `while` loops, re-reading flag files). Use one
  blocking call or a background watcher that notifies on completion.
- **Compute: fixed slices, chained runs, cheap gates first.** No keeper or dispatcher runs while
  `op-token-dispatcher-restart` is in `handoffs/active/holds.yaml`. Each session owns a fixed hardware
  slice (cores, GPU, port band: table in `.agents/rules/antigravity-hybrid-fanout.md` §1) and takes
  `region-lock` only for a whole-host run. Queue runs by chaining each to the previous one's PID
  (`tail --pid=<PID> -f /dev/null && <next>`): no idle gap, and every exit wakes the session.
- **Gate ladder before any long run:** microbenchmark + bit-exactness, then the targeted backend/unit
  tests, then the long A/B. Drop a candidate at the first gate it fails; never re-run a failing smoke.
- **Every subagent spawn sets model and effort explicitly**, cheapest capable first. Reading, searching,
  log and clerical work never goes to a top-tier model. Width 3–5 concurrent is a ceiling, not a floor.
- **Checkpoint after every finished task, unprompted,** with one command:
  `scripts/coordination/churn/checkpoint.py`. The full `/wrap-up` (index pruning, wiki sweep) runs only
  when the operator invokes it; nothing may auto-trigger it.
- **Prefer a deterministic tool to a prose rule.** If a step can be scripted, script it and call it.

## Safety rules that are never optional

**Shared checkout.** Several sessions share one working tree and ONE git index per repo
(`/workspace/repos/<name>` is a symlink to `/mnt/raid0/llm/<name>`; `epyc-llama` → `/mnt/raid0/llm/llama.cpp`).
- Commit with `scripts/git/commit_paths.py -m "<msg>" -- <files>`. Never `git add … && git commit`: it
  records the whole shared index and has reverted other sessions' work. Never pass a directory.
- No `git stash`, `git checkout <path>`, `git clean`, `--amend`, or history rewriting in a shared repo.
- Do not touch anything outside `/mnt/raid0/llm/` and `/workspace`.

**Production kernels are FROZEN.** Production runs ONE kernel set and none of it may be modified,
rebased, built in, or committed to unless the operator EXPLICITLY authorizes it:
- `llama.cpp` @ `production-consolidated-v12` (`fdfabc802ac26c13b1b1bd9dfd6de53508b80972`,
  `llama-server --version` = `11498`, `-DLLAMA_LLGUIDANCE=ON`), served from the KERNEL STORE
  `kernels/production/{cpu,gpu}` — not from the tree's own `build/` dirs. Anything hardcoding
  `llama.cpp/build/bin` reads a kernel that serves nothing. Rollback anchor v11 (`32a68f07a`) is under `kernels/archive/`.
- `whisper.cpp` and `qwentts.cpp` @ `production-speech-v1`. The three trees use three ggml generations:
  every launcher sets its own `LD_LIBRARY_PATH` and proves it with
  `epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`.
- `ik_llama.cpp` is deprecated as a serving path (reference instrument only). IQ1 quants remain stubbed.
- Checks: `scripts/session/verify_llama_cpp.sh`, `verify_kernel_store.sh`, `verify_speech_kernels.sh`.

We *version past* production, never patch it. All kernel and benchmark work happens on
`llama.cpp-experimental` branches, in four steps: (1) pull fresh production into experimental; (2) build
there; (3) validate no regressions vs production, GPU and CPU; (4) deploy as a NEW production version —
the FULL candidate validated as a whole, never reconciled by cherry-picks at promotion. Forward-port one
feature per commit; a feature's test travels with it; split a bundled commit before reverting part of it.
Manifests and promotion gates: [`docs/reference/kernel-manifests/`](docs/reference/kernel-manifests/README.md).
Promotion itself is the operator's call.

**Processes.**
- Kill only PIDs you captured yourself. **NEVER `pkill`/`pgrep` on a name pattern** — this is a shared host.
- After killing, verify it is dead (`test ! -d /proc/<pid>` — authoritative; `ps -p` has documented false negatives); escalate SIGTERM → SIGKILL; report success only then.
- Before calling a fix deployed, check the running process is not stale (`ps -o lstart` vs file mtimes).
- **A path or directory name does not identify the binary in it.** Before reasoning from a build artifact,
  prove its contents: bind it to a source commit or build manifest, or find a fix-specific symbol
  (`strings <lib> | grep <KNOB>`). mtime, names and the build command are not proof.
- Orchestrator API reload: `orchestrator_stack.py reload orchestrator` — never the whole stack for an
  API change. The session that owns the inference executes reloads, at its own boundary.
- "I invoked the HIP build" is not evidence of a GPU run, and `ldd` cannot prove one. Prove residency:
  `verify_ggml_linkage.sh`, non-zero VRAM sampled DURING the run, KFD process count.

## Zero-Missed-Fold Mandatory Rules

Enforced across all harnesses (full spec: [`.agents/rules/zero-missed-fold.md`](.agents/rules/zero-missed-fold.md)):

- **Atomic `GO`-Fold:** Never close a `[x]` box carrying a `GO`/`ADOPT`/`KEEP`/`PROMOTED` verdict without `FOLD: wired@<sha>`, `FOLD: box=<OPEN-ID>` (open in `handoffs/active/`), or `FOLD: superseded|no-code` in the same commit (`python3 scripts/handoffs/index_state.py --check --strict-go-fold --check-staged`).
- **Zero `/tmp/` Serving Paths:** Never serve a promoted model, LoRA, or drafter from `/tmp/` or `/mnt/raid0/llm/tmp/`; copy bit-exact with SHA-256 verification into `/mnt/raid0/llm/models/` (`epyc-orchestrator:scripts/ci/check_runtime_wiring.py`).
- **Zero Live-vs-`origin/main` Drift:** Never mark a promotion complete or start a new AutoPilot wave while live `llama-server` cmdlines or `GET /config` diverge from a clean `origin/main` launch (`epyc-orchestrator:scripts/server/stack_drift_check.py`).
- **Master-vs-Lean Registry Parity:** Keep canonical `epyc-inference-research:orchestration/model_registry.yaml` and lean `epyc-orchestrator:orchestration/{model_registry,launch_manifest}.yaml` synchronized (`check_runtime_wiring.py`).
- **No Unit-Test-Only Wiring & `origin/main` Ground Truth:** Verify production call sites (or classify offline tools in `epyc-orchestrator:orchestration/offline_only_modules.yaml`) and always verify state against `origin/main`, never stale local trees.

## 2026-11-29 Reset Directive (Authoritative Override)

Ratified per the operator-approved 3-month forensic audit:

- **Memory-BW era `E22-cpu-membw-ddr5-5600-20261129`:** DDR5-5600 + DF channel interleave ON
  (`117.8–124.8 GB/s` 24T, `248.8` 48T, `485.9–539.3` 96T). All earlier CPU bandwidth/NUMA timings are
  invalid for cross-era comparison. Run `scripts/session/preflight_membw.sh` before any CPU benchmark
  (`hsmp.py` retired). Do NOT reopen DF-interleave/APBDIS/FCLK. Watch host `DIMMA~F` (<85°C). Re-test
  `--interleave=all` against local/quarter/half placement.
- **Vidya Belief Kernel QUARANTINED (`vidya-belief-quarantine` in `handoffs/active/holds.yaml`):** no
  `[belief: …]` / `[no-belief: …]` tick tags, no `VB-*-WIRE` tasks or adapters, no `cite-check`. A verdict
  or result tick carries its commit SHA and artifact path. Never invent a run's measurement warrant after
  the fact — record only what the run captured.
- **Autonomous loops held:** `autokernel/loop/` (`op-ak-hold`) and unbudgeted Codex/Claude dispatchers
  (`op-token-dispatcher-restart`) stay stopped; use `region-lock` + slim `rowflow` for compute-slot
  mutual exclusion only.
- **Research intake stays active, high conversion:** route promising leads straight into crisp,
  smoke-testable handoff rows eligible for bounded keeper smoke slots, not unexecuted prose.
- **Orchestrator non-inference flags** in `epyc-orchestrator/src/features.py` may keep landing behind
  default-`False` switches pending the 2nd GPU, model reshuffle and AutoPilot relaunch.
- **Ratification scope is narrow:** operator ratify scripts apply only to (a) production kernel/stack
  promotions, (b) `MEASUREMENT.md` protocol math and `instrument_eras.yaml`, (c) filesystem/security
  boundaries, and (d) this file and `agents/shared/*.md` — not agent prose elsewhere or code-line budgets.

## Measurement, claims and debugging

- [`MEASUREMENT.md`](MEASUREMENT.md) is authoritative; its agent digest is
  [`agents/shared/MEASUREMENT_POLICY.md`](agents/shared/MEASUREMENT_POLICY.md). The measurement trust
  boundary is human-amendment-only.
- **Sufficiency:** every measurement states its question, expected effect versus sample-size error,
  checkpoints, and stop-on-answer / stop-on-futility rules. Reuse valid evidence first, save incremental
  results, stop when the question is answered
  ([guide](docs/guides/agent-workflows/measurement-sufficiency.md)).
- Every throughput number states its shape: threads, parallel slots, context, metric, workload, n.
- Confirm metric direction (higher or lower is better) and the baseline before proposing a fix; find the
  root cause, do not patch symptoms. If the objective is unclear, ask.
- **A measurement whose window does not overlap the phenomenon is not evidence of its absence.** Sample
  DURING, never after.

## Handoffs and progress

- `handoffs/active/` in progress · `blocked/` waiting · `completed/` done · `archived/` historical.
- **Start at** [`handoffs/active/master-handoff-index.md`](handoffs/active/master-handoff-index.md) (router
  only). Live posture: [`handoffs/active/CURRENT-CAMPAIGN.md`](handoffs/active/CURRENT-CAMPAIGN.md).
- Six domain indices carry one thin row per handoff; **every active handoff is owned by exactly one
  index.** Rows carry a pointer and a next step — never status, evidence or history. Liveness is
  generated: `python3 scripts/handoffs/index_state.py` writes it; `--check` must exit 0 before committing.
  Never edit generated blocks. Authoring: `docs/guides/agent-workflows/handoff-index-authoring.md`.
- **The dashboard counts checkbox state only.** Recording finished work means flipping `- [ ]` → `- [x]`.
  Never tick another agent's box.
- Dispatching or claiming a row: **the task TEXT is the identity; `file.md:LINE` is only a hint.**
- `handoffs/active/holds.yaml` is the single operator-exclusion source; missing or unreadable fails closed.
- Daily progress: `progress/YYYY-MM/YYYY-MM-DD.md`, one short entry per finished task.
- `handoffs/archived|completed/`, `progress/` and `CHANGELOG.md` are history — verify against code.

## Agents and automation

- Main thread = review, integration and task boundaries; execution goes to subagents when the work is
  genuinely parallel. Do not fan out sequential phases, tightly coupled components, shared state, or by
  ROLE. Exceptions and review gate: `agents/shared/OPERATING_CONSTRAINTS.md` → *Parallel Subagent Fan-Out*.
- Index rows, intake entries and handoff stubs: **a subagent may PREPARE, the owning session APPLIES.**
- Coordination invariants (single writer, never block on the bus, trust boundaries human-only,
  two-sample persistence, …): [`agents/shared/INVARIANTS.md`](agents/shared/INVARIANTS.md) — cite, never
  restate. Session lifecycle: `agents/shared/SESSION_LIFECYCLE.md`. Coordinator role:
  `agents/coordinator-agent.md`.
- When several sessions run: drain the bus at task boundaries
  (`scripts/coordination/session_bus.py drain --agent <id> --triage`) and refresh your heartbeat; write
  only your own outbox ([protocol](coordination/session-bus/BUS_PROTOCOL.md)).
- Inference backlog and compute calendar: `.claude/skills/inference-backlog-scheduling/`;
  `scripts/queue_status.py` there is the read-only status view. **Never stop readying inference tasks**
  while an un-readied one exists.
- Agent audit log: `source scripts/utils/agent_log.sh` (`agent_session_start`, `agent_task_start`,
  `agent_task_end`).

## Research intake

- **Never dismiss a source, model or technique as "not applicable" without asking the operator.**
- **Missing software, plumbing, kernels, server features, ports or upstream "not supported" are never a
  decline reason** — they are build costs to estimate and plan. Only real technical constraints limit.

## Operator decision requests

When a choice genuinely is the operator's, use the
[decision-package contract](agents/shared/OPERATING_CONSTRAINTS.md#operator-decision-requests): context,
options with tradeoffs, recommended option first. In Claude Code deliver it through the AskUserQuestion
tool; never as prose alone.

## Reference

- Repos: `epyc-root` `/workspace` · `epyc-orchestrator`, `epyc-inference-research`, `epyc-web` under
  `/workspace/repos/` · `epyc-llama` → `/mnt/raid0/llm/llama.cpp` (FROZEN) · `whisper.cpp`, `qwentts.cpp`
  under `/mnt/raid0/llm/` (FROZEN). Coupling edges: `.claude/dependency-map.json`.
- Session scripts: `scripts/session/session_init.sh`, `health_check.sh`; overnight: `scripts/nightshift/`.
- Dashboards: plane rule in [`dashboard/README.md`](dashboard/README.md) — every dashboard needs a registry
  entry, a health probe and a freshness envelope; `/health` is transport-only, `/api/health` says whether
  the page is still true.
- Shell style: `#!/bin/bash` with `set -euo pipefail`. Run validation after producing artifacts.
- Code intelligence: the `gitnexus` CLI (index `epyc-root`). Before editing a symbol run
  `gitnexus impact <symbol> --direction upstream` and warn the operator on HIGH or CRITICAL; before a
  rename run `gitnexus context <symbol>`. Re-index with `scripts/gitnexus-analyze.sh`, never bare
  `gitnexus analyze`. Skills: `gitnexus-*`.
