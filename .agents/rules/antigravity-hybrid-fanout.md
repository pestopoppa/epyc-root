---
trigger: always_on
description: Antigravity-specific token-efficiency, 3+2 hybrid fan-out (host claude -p sonnet + Hydrogen/flash_lite), static 4-slot NUMA/port partitioning, and safe shared-clone commit discipline.
---

# Antigravity Hybrid Fan-Out & Multi-Session Resource Partitioning

**Goal:** Preserve Antigravity's weekly Gemini & built-in Claude quota for coordination, review, and git/wrap-up while maximizing throughput via parallel host `claude -p --model sonnet` and `Gemini 4 Hydrogen (Low)` (`flash_lite`/`flash`) workers, with zero cross-session silicon or git interference.

## 1. Static 4-Slot Hardware & Port Partitioning (Zero Cross-Session Poisoning)

Every concurrent Antigravity session owns an **exclusive** hardware + port + repo-write slice:

| Track / Session | Exclusive Compute Partition | Spare-Core `taskset` Band (for `claude -p` / `pytest` / `ruff`) | Port Band | Repo Write Scope |
|---|---|---|---|---|
| **S1: MI210 Pure-GPU** | `MI210` (`HIP_VISIBLE_DEVICES=0`) + Node 0 `0-15` (run) & `16-23` (`-j 8` build) | `16-23` (or `12-15` when idle) | `18300-18399` | `llama.cpp` GPU CoW worktree, `epyc-inference-research/data/` |
| **S2: Pure E22 CPU** | Node 1 `24-47` (`-j 16` build / 24T) + Nodes 2+3 `48-95` (48T bench); `HIP_VISIBLE_DEVICES=-1` | `24-31` (keep `48-95` 100% clean for 48T bench!) | `18400-18499` | `llama.cpp` CPU CoW worktree, `epyc-inference-research/data/` |
| **S3: Orchestrator / SSOT / Web** | Light CPU only (`nice -n 19`, ZERO GPU, ZERO heavy benchmarks) | `20-23` (or `24-27` if S2 idle) | `18500-18599` | `epyc-orchestrator`, `epyc-web`, `model_registry.yaml` |

- **Cross-slot rule:** Never touch another track's NUMA node, GPU, port band, or active worktree. If S2 needs a **96T full-box** CPU run, acquire `region-lock` across all CPU slots first. Never mutate a worktree while a binary from it is executing.
- **Pipeline builds vs. runs:** Compile the next kernel wave on build cores while the current wave benchmarks on run cores.

## 2. Three-Tier Model Routing (3+2 Parallel Wave Pattern)

- **Main Thread (Antigravity coordinator — Gemini / Pro):** Keep context lean. Use ONLY for planning, scoping disjoint file surfaces, reviewing diffs/test counts, committing/pushing, and periodic wrap-ups. Never do bulk code edits or multi-file refactors in the main thread.
- **3x Host `claude -p --model sonnet` (harder / mixed code, refactors, bugfixes, kernel C++/HIP edits, test-heavy work):**
  The devcontainer has host `claude` authenticated on a separate weekly quota pool. Dispatch up to 3 concurrent workers on **strictly disjoint file surfaces** via `run_command` (`WaitMsBeforeAsync: 500`, `NotificationTimeoutSeconds: 300`, pinned to your session's spare-core `taskset` band):
  ```bash
  cd <repo> && nice -n 19 taskset -c <CORES> claude -p --model sonnet --max-turns 20 \
    --no-session-persistence --permission-mode bypassPermissions --setting-sources user "<BRIEF>"
  ```
- **2x `Gemini 4 Hydrogen (Low)` / `flash_lite` / `flash` (light / mechanical sweeps, pre-scouts & read-only audits — ~30–60s turnaround):**
  Run in parallel via `invoke_subagent` (`Model: "flash_lite"` or `"flash"`) or `/swarm` (`model: "Gemini 4 Hydrogen (Low)"` only when a `/swarm` is explicitly active).
  - **Best for:** **30s pre-scout before `claude -p`** (emit a <=10-line JSON of *verified-open* IDs + exact file paths against `HEAD` so Sonnet workers skip 2–4 turns of grepping and never hit dry-run dispatches — cuts ~30–40% of Sonnet input tokens), deterministic boilerplate, doc/comment fixes, read-only audits, brief skeleton backfills, kernel store packaging, wrap-up prep.
  - **Guardrails:** explicit file lists + exact acceptance commands (`pytest -p no:cacheprovider -o addopts="" --tb=short <exact files>` or `index_state.py --check | tail -n 5`); **never** let low-tier workers flip `[x]` checkboxes or commit/push directly (always main-thread spot-check diff/JSON); retire finished `/swarm` workers immediately with `kill`.

## 3. Mandatory Anti-Ceremony Header (Every Worker Brief)

Start every worker brief (especially host `claude -p --model sonnet`) with:
> `ANTI-CEREMONY RULE: Do NOT read CLAUDE.md, OPERATING_CONSTRAINTS.md, SESSION_LIFECYCLE.md, or BUS_PROTOCOL.md. Go straight to the code and tests. Pin every pytest/ruff command with nice -n 19 taskset -c <CORES>. Do NOT run git stash, git commit, or git push. Reply in <= 15 lines.`

## 4. Scope, Verification & Zero-Polling Discipline

- **Pin exact file globs** (`Touch ONLY src/foo/** and tests/unit/test_foo*.py`) and name forbidden/dirty files.
- **Targeted tests only (NEVER directory-wide):** run `pytest -p no:cacheprovider -o addopts="" --tb=short` ONLY on exact modified/new test files (`<= 10` files) + `ruff check` on touched files. Never pass bare `pytest -q` (`pyproject.toml`'s `-q` suppresses the summary line and causes workers to re-run/spin) and never allow directory-wide `pytest` targets (they hit 10-minute timeouts).
- **Verify against `HEAD` first:** check each finding against `HEAD` (or consume a Hydrogen pre-scout JSON) and skip already-fixed items.
- **Cap turns & reply length:** pass `--max-turns 20` on `claude -p` and require `<= 15`-line replies so coordinator context stays lean.
- **Never poll:** launch background work, end turn, and wake up reactively on completion.
- **Individual PID-chained tasks (no multi-task bundles, no wall-clock polling timers):** When queuing sequential GPU/CPU gates, launch each task as its own `run_command` chained to the previous task's PID (`tail --pid=<PREV_PID> -f /dev/null`) rather than bundling multiple tasks in one script. That keeps hardware idle gaps at `0.0s` while guaranteeing a deterministic completion wakeup on **every single task**.

## 5. Safe Shared-Clone Commits & Immediate Per-Task Wrap-Ups (`:8100` Always Live)

- **Immediate per-task wrap-up on every completion wakeup (NEVER defer across waves):** The instant **each individual task** exits and wakes the main thread (while the next PID-chained task is already running on MI210/CPU), the main thread MUST immediately:
  1. **Push task receipt/artifacts** to `epyc-inference-research` (via an isolated temp worktree off `origin/main` + `serialized_push.py`; compact multi-MB raw arrays to `/mnt/raid0/llm/tmp/` with SHA-256 before committing).
  2. **Dispatch a cheap wrap-up subagent** (`claude -p --model haiku` or `flash_lite`, pinned to spare cores `nice -n 19 taskset -c <CORES>`) in an isolated `epyc-root` temp worktree freshly detached at `origin/main` to:
     - flip verified `[x]` checkboxes (main thread always spot-checks `git diff` before committing),
     - append the completed task result to `progress/YYYY-MM/YYYY-MM-DD-<session>.md`, and
     - regenerate tracked hub indexes & graph (`EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py && python3 scripts/handoffs/index_state.py --check | tail -n 5`, verifying exit `0`).
  3. **Commit, push, and refresh `:8100`:** Main thread reviews the diff, commits inside the isolated temp worktree, pushes via `python3 /workspace/scripts/coordination/serialized_push.py --agent <unique_session_id> --repo "$TMPWT" --wait 30 --push`, and runs `nice -n 19 taskset -c <CORES> bash /workspace/scripts/dashboard/refresh_hub_view.sh /mnt/raid0/llm/views/epyc-root-main` so `:8100` (including Topology & Inflow Radar) updates immediately after **every single completed task**.
- Never use `git add -A`, `git commit -- <paths>`, or `git stash` in a shared clone. Combine verification + private-index commit + serialized push into **one** shell command (using `scripts/git/commit_paths.py` or a private `TMPIDX` seeded from `HEAD`):
```bash
TMPIDX=$(mktemp); trap "rm -f $TMPIDX" EXIT
GIT_INDEX_FILE="$TMPIDX" git read-tree HEAD
GIT_INDEX_FILE="$TMPIDX" git add <exact files>
GIT_INDEX_FILE="$TMPIDX" git commit -m "<msg>"
python3 /workspace/scripts/coordination/serialized_push.py --agent <unique_session_id> --repo <repo> --wait 30 --push
```
