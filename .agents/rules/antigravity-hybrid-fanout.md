---
trigger: always_on
description: Antigravity multi-provider hybrid fan-out (host claude -p sonnet/opus/haiku + host codex exec role-based luna/sol/astra from models_cache.json + Hydrogen/flash_lite), tunable thinking effort, static 4-slot NUMA/port partitioning, and immediate per-task wrap-ups.
---

# Antigravity Multi-Provider Hybrid Fan-Out & Resource Partitioning

**Goal:** Preserve Antigravity's main-thread Gemini/Pro quota for coordination, review, Stage-3 synthesis, and git/wrap-up while leaning heavily on the host's wide **Claude** (`sonnet` / `opus` / `haiku`) and active **Codex** (role-based latest slugs from `~/.codex/models_cache.json`: `gpt-6-luna` / `gpt-6.2-sol` / `gpt-6.3-astra`) subscriptions plus `Gemini 4 Hydrogen (Low)` (`flash_lite`/`flash`) workers, with zero cross-session silicon or git interference.

## 1. Static 4-Slot Hardware & Port Partitioning (Zero Cross-Session Poisoning)

Every concurrent Antigravity session owns an **exclusive** hardware + port + repo-write slice:

| Track / Session | Exclusive Compute Partition | Spare-Core `taskset` Band (for `claude -p` / `codex exec` / `pytest` / `ruff`) | Port Band | Repo Write Scope |
|---|---|---|---|---|
| **S1: MI210 Pure-GPU** | `MI210` (`HIP_VISIBLE_DEVICES=0`) + Node 0 `0-15` (run) & `16-23` (`-j 8` build) | `16-23` (or `12-15` when idle) | `18300-18399` | `llama.cpp` GPU CoW worktree, `epyc-inference-research/data/` |
| **S2: Pure E22 CPU** | Node 1 `24-47` (`-j 16` build / 24T) + Nodes 2+3 `48-95` (48T bench); `HIP_VISIBLE_DEVICES=-1` | `24-31` (keep `48-95` 100% clean for 48T bench!) | `18400-18499` | `llama.cpp` CPU CoW worktree, `epyc-inference-research/data/` |
| **S3: Orchestrator / SSOT / Web** | Light CPU only (`nice -n 19`, ZERO GPU, ZERO heavy benchmarks) | `20-23` (or `24-27` if S2 idle) | `18500-18599` | `epyc-orchestrator`, `epyc-web`, `model_registry.yaml`, hub indexes |

- **Cross-slot rule:** Never touch another track's NUMA node, GPU, port band, or active worktree. If S2 needs a **96T full-box** CPU run, acquire `region-lock` across all CPU slots first. Never mutate a worktree while a binary from it is executing.
- **Pipeline builds vs. runs:** Compile the next kernel wave on build cores while the current wave benchmarks on run cores.

## 2. Multi-Provider Model Routing & Flexible Wave Width (No 3+2 Cap)

- **Main Thread (Antigravity coordinator — Gemini / Neon):** Keep context lean. Use ONLY for planning, scoping disjoint file surfaces, reviewing diffs/test counts, Stage-3 synthesis, committing/pushing, and per-task wrap-up coordination. Never do bulk code edits or multi-file refactors in the main thread.
- **Flexible Wave Width:** There is **no hard `3+2` cap**. Dispatch as many concurrent workers per wave as you have **strictly disjoint file surfaces** and spare-core headroom (e.g., 4–8+ parallel workers mixing Claude, Codex, and Hydrogen/flash_lite). Because the host Claude allowance is wide and Codex is a separate active subscription, lean heavily on both host CLI pools rather than spending main-thread tokens.
- **Host `claude -p` (wide weekly Claude pool — choose `sonnet`, `opus`, or `haiku` freely):**
  - `--model sonnet`: default workhorse for code edits, refactors, tests, audits, and multi-file implementations.
  - `--model opus`: choose freely whenever a slice involves hard ISA/kernel math, aliasing/NUMA/memory-ordering proofs, subtle bug hunts, or deep architecture/security reviews.
  - `--model haiku`: fast mechanical sweeps, log extraction, per-task wrap-ups, and per-claim second-reader entailment checks.
  ```bash
  cd <repo> && nice -n 19 taskset -c <CORES> claude -p --model <sonnet|opus|haiku> \
    --effort <low|medium|high> --max-turns 20 --no-session-persistence \
    --permission-mode bypassPermissions --setting-sources user "<BRIEF>"
  ```
- **Host `codex exec` (separate active Codex subscription — role-based, NEVER freeze on stale generations):**
  - **Dynamic discovery rule:** Check `~/.codex/models_cache.json` (`visibility == "list"`, lowest `priority` per family) whenever Codex ships a new generation rather than staying pinned to old slugs. Current active roster (`2026-12-22`):
    - **Fast / mechanical (`gpt-6-luna` — Codex counterpart to Claude `haiku`):** mechanical sweeps, log/receipt extraction, wrap-ups, schema/doc checks, and per-claim second-reader entailment checks.
    - **Default workhorse (`gpt-6.2-sol` — Codex counterpart to Claude `sonnet`, set as default in `~/.codex/config.toml`):** focused C++/Python implementations, refactors, unit tests, and verification scripts.
    - **Heavy escalation (`gpt-6.3-astra` — Codex counterpart to Claude `opus`):** hard kernel/systems debugging, complex multi-file diffs, ISA/memory-ordering proofs, and independent adversarial review (cross-family second opinion against Claude!).
  ```bash
  cd <repo> && nice -n 19 taskset -c <CORES> codex exec --ephemeral -C <repo> \
    -c model="gpt-6.2-sol" -c model_reasoning_effort=<low|medium|high|xhigh> "<BRIEF>"
  ```
  (Use `-c model="gpt-6-luna"` for fast/mechanical sweeps or `-c model="gpt-6.3-astra"` for heavy escalation. Note `~/.codex/config.toml` already sets `model = "gpt-6.2-sol"`, `approval_policy = "never"`, `sandbox_mode = "danger-full-access"`, and default `model_reasoning_effort = "low"`.)
- **`Gemini 4 Hydrogen (Low)` / `flash_lite` / `flash` (`invoke_subagent`):**
  - **Best for:** 30–60s pre-scouts before dispatching heavy workers (emit a `<=10`-line JSON of verified-open IDs + exact file paths against `HEAD`), boilerplate, doc/comment fixes, read-only audits, and brief skeleton backfills.
  - **Guardrails:** explicit file lists + exact acceptance commands; **never** let low-tier workers flip `[x]` checkboxes or commit/push directly without main-thread diff review.

## 3. Tunable Thinking Effort (Default `low` on Focused Briefs)

Well-scoped, single-surface subagent briefs (exact file globs + explicit acceptance tests) perform best and fastest at **`low`** reasoning effort:
- **`low` (default for focused tasks):** single-file or tight-surface kernel/C++/HIP edits, unit tests, schema/config patches, pre-scouts, and structured extraction (`--effort low` on `claude -p`, `-c model_reasoning_effort=low` on `codex exec`).
- **`medium`:** multi-file refactors spanning 3+ modules, tricky test-harness debugging, or cross-checking subtle PR diffs.
- **`high` / `xhigh` (selective escalation only):** open-ended root-cause hunts, subtle memory-ordering / aliasing / NUMA / numerical-accuracy proofs, or adversarial architecture/security audits on `opus` or `gpt-6.3-astra`.

## 4. Mandatory Anti-Ceremony Header (Every Worker Brief)

Start every worker brief (both host `claude -p` and host `codex exec`) with:
> `ANTI-CEREMONY RULE: Do NOT read CLAUDE.md, AGENTS.md, OPERATING_CONSTRAINTS.md, SESSION_LIFECYCLE.md, or BUS_PROTOCOL.md. Do NOT run gitnexus or make gates (use grep/rg for caller checks). Go straight to the code and tests. Pin every build/pytest/ruff command with nice -n 19 taskset -c <CORES>. Do NOT run git stash, git commit, or git push. Reply in <= 15 lines.`

## 5. Scope, Verification & Zero-Polling Discipline

- **Pin exact file globs** (`Touch ONLY src/foo/** and tests/unit/test_foo*.py`) and name forbidden/dirty files.
- **Targeted tests only (NEVER directory-wide):** run `pytest -p no:cacheprovider -o addopts="" --tb=short` ONLY on exact modified/new test files (`<= 10` files) + `ruff check` on touched files. Never pass bare `pytest -q` and never run directory-wide `pytest`.
- **Verify against `HEAD` first:** check each finding against `HEAD` (or consume a pre-scout JSON) and skip already-fixed items.
- **Cap turns & reply length:** pass `--max-turns 20` (up to `35` for multi-paper research sweeps) on `claude -p` and require `<= 15`-line replies so coordinator context stays lean.
- **Never poll:** launch background work (`WaitMsBeforeAsync: 500`, `NotificationTimeoutSeconds: 300`), end turn, and wake up reactively on completion.
- **Individual PID-chained tasks (no multi-task bundles, no wall-clock polling timers):** When queuing sequential GPU/CPU gates, launch each task as its own `run_command` chained to the previous task's PID (`tail --pid=<PREV_PID> -f /dev/null`) rather than bundling multiple tasks in one script. That keeps hardware idle gaps at `0.0s` while guaranteeing a deterministic completion wakeup on **every single task**.

## 6. Safe Shared-Clone Commits & Immediate Per-Task Wrap-Ups (`:8100` Always Live)

- **Zero-Missed-Fold Guardrails (mandatory across all harnesses):** Follow [`.agents/rules/zero-missed-fold.md`](zero-missed-fold.md) on every `[x]` close, promotion, and registry update (`FOLD:` provenance + `index_state.py --strict-go-fold`, zero `/tmp/` serving paths, zero live-vs-`origin/main` drift, master-vs-lean registry parity, verified production call sites, `origin/main` ground truth).
- **Immediate per-task wrap-up on every completion wakeup (NEVER defer across waves):** The instant **each individual task** exits and wakes the main thread (while the next PID-chained task is already running on MI210/CPU), the main thread MUST immediately:
  1. **Push task receipt/artifacts** to `epyc-inference-research` (via an isolated temp worktree off `origin/main` + `serialized_push.py`; compact multi-MB raw arrays to `/mnt/raid0/llm/tmp/` with SHA-256 before committing).
  2. **Dispatch a cheap wrap-up subagent** (`claude -p --model haiku`, `codex exec -c model="gpt-6-luna"`, or `flash_lite`, pinned to spare cores `nice -n 19 taskset -c <CORES>`) in an isolated `epyc-root` temp worktree freshly detached at `origin/main` to:
     - flip verified `[x]` checkboxes (main thread always spot-checks `git diff` before committing),
     - append the completed task result to `progress/YYYY-MM/YYYY-MM-DD-<session>.md`, and
     - regenerate tracked hub indexes & graph (`EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py && python3 scripts/handoffs/index_state.py --check --strict-go-fold --check-staged | tail -n 5`, verifying exit `0`).
  3. **Commit, push, and refresh `:8100`:** Main thread reviews the diff, commits inside the isolated temp worktree, pushes via `python3 /workspace/scripts/coordination/serialized_push.py --agent <unique_session_id> --repo "$TMPWT" --wait 30 --push`, and runs `nice -n 19 taskset -c <CORES> bash /workspace/scripts/dashboard/refresh_hub_view.sh /mnt/raid0/llm/views/epyc-root-main` so `:8100` (including Topology & Inflow Radar) updates immediately after **every single completed task**.
- Never use `git add -A`, `git commit -- <paths>`, or `git stash` in a shared clone. Combine verification + private-index commit + serialized push into **one** shell command:
```bash
TMPIDX=$(mktemp); trap "rm -f $TMPIDX" EXIT
GIT_INDEX_FILE="$TMPIDX" git read-tree HEAD
GIT_INDEX_FILE="$TMPIDX" git add <exact files>
GIT_INDEX_FILE="$TMPIDX" git commit -m "<msg>"
python3 /workspace/scripts/coordination/serialized_push.py --agent <unique_session_id> --repo <repo> --wait 30 --push
```
