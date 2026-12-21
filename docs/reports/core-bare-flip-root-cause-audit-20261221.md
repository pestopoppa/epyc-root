# CORE-BARE-FLIP-ROOT-CAUSE forensic audit (2026-12-21)

Scope: read-only audit of what can set `core.bare=true` on the shared clones (`/workspace`, `epyc-orchestrator`, `epyc-inference-research`), and whether the current guards close each vector. Tracking box: `handoffs/active/engineering-hygiene-backlog.md:115` (`CORE-BARE-FLIP-ROOT-CAUSE`).

## Verdict
**The writer was never captured. This report gives a hypothesis, not a proof.** The only captured evidence is circumstantial: the 2026-11-06 21:19Z incident followed a subagent's `git worktree repair` in `epyc-inference-research` (cited in `scripts/hooks/check_destructive_git.sh:7-10`). I found no `events.log` at `/mnt/raid0/llm/tmp/git-config-watch/` from this worktree, so the watcher has captured nothing here. The box should stay OPEN. Closing it needs a captured event (`scripts/coordination/watch_git_config.py:6-8` admits its process list is best-effort and may miss the writer; only auditd gives identity).

## Preconditions present in the shared clone
- `/workspace/.git/config` sets `extensions.worktreeconfig=true`, `extensions.relativeworktrees=true`, `worktree.userelativepaths=false`. `/etc/gitconfig` sets `worktree.userelativepaths=true`, which conflicts with the clone setting. The effective value of `core.bare` is currently `false`, read from `/workspace/.git/config`.
- `/workspace/.git/config.worktree` exists. With `extensions.worktreeConfig`, git keeps per-worktree `core.bare` and `core.worktree` there. Commands that manipulate worktree metadata (`worktree add/repair/move`, `init`) can therefore write `core.bare` into the shared `config` or the per-worktree file. The shared-config write is the hazard.
- Both relative-path settings are in play (the clone says false, `/etc/gitconfig` says true), and the repo is reachable at two path depths (`scripts/coordination/WORKTREE_MIGRATION.md:192`). `worktree repair` rewrites gitdir links and is therefore the most plausible writer.

## Candidate mechanisms
| # | Mechanism | Evidence | Status |
|---|---|---|---|
| 1 | `git worktree repair` run in a shared clone | `scripts/hooks/check_destructive_git.sh:7-10`; commit b1a763a6a (incident 2026-11-06 21:19Z) | **Guarded for agent Bash only** |
| 2 | `git worktree prune` / `git gc` / `maintenance run` rewriting worktree registrations | `check_destructive_git.sh:25` (RE); befd08c2b, c3efeb6a7 | Guarded for agent Bash only. These are not a proven `core.bare` writer, but they were blocked for lane destruction. |
| 3 | `git worktree add` / `move` / `remove` with `extensions.worktreeConfig` | `scripts/nightshift/run_wrapper.sh:258-262` (`worktree add --detach`, `worktree remove --force`); `scripts/coordination/rowflow/deploy_rowflow.sh:209` (`worktree move`) | **UNGUARDED.** `check_destructive_git.sh:25` does not match them, and nothing watches them. |
| 4 | `git init` / `git clone --bare` / `--separate-git-dir` aimed at a shared path or with leaked `GIT_DIR` | Scripts set or strip `GIT_DIR`/`GIT_WORK_TREE` only in some places (`scripts/git/commit_paths.py:57`, `scripts/handoffs/index_state.py:220`, `scripts/coordination/taskflow/brief.py:234`). `task_lint.py:455` strips only two variables. | Partly mitigated. No central wrapper enforces it. |
| 5 | Manual or tool `git config core.bare true` | No such writer found in `scripts/` (grep: only reads and the alarm text) | No scripted writer found |
| 6 | Non-agent callers (cron, daemons, codex/opencode harness, sub-shells, `-c` aliases) | The hook only sees agent-typed Bash tool calls (`check_destructive_git.sh:13`, "Scope: agent-typed Bash only") | **UNGUARDED.** The 2026-11-06 23:04Z second flip occurred after b1a763a6a landed at 23:01Z. |

## Guard coverage
- **Health alarm** `scripts/session/check_core_bare.sh:13-21` detects the flip. It is wired into `scripts/session/health_check.sh:159`. It only alarms and does not repair. Its default clone list is hard-coded to three paths, so lane worktrees and the `/mnt/raid0/llm/worktrees` clones are not covered.
- **Hook** `check_destructive_git.sh` blocks `repair|prune|gc|maintenance run`. The `RE` pattern (line 25) misses `git worktree add|move|remove`, absolute-path git invocations such as `/usr/bin/git`, and anything run through `bash -c`, `python subprocess`, `xargs` or cron.
- **serialized_push** `scripts/coordination/serialized_push.py:961-965` refuses a bare repo with a `bare-repository` condition. That reports the damage but does not prevent it.
- **Watcher** `scripts/coordination/watch_git_config.py` is log-only, started by `scripts/coordination/churn/churn_up.sh:216` (commits 91f711e27, 07b7c91ce). Its default log directory (`/mnt/raid0/llm/tmp/git-config-watch/`) is absent from this host snapshot.

## Unguarded vectors, ranked
1. **Non-agent or subprocess git calls** (`run_wrapper.sh`, `deploy_rowflow.sh`, harness workers) can reach `worktree add/move/remove` or `repair` with no hook. Both nightshift and deploy run unattended against the shared repo.
2. **`worktree add` / `move` under `extensions.worktreeConfig`**, which are not in the hook's regex.
3. **Config conflict** (`/etc/gitconfig` `userelativepaths=true` against clone `false`), a standing trigger for repair-like rewrites.

## Recommendations (not implemented; outside this task's scope)
- Install `auditd` rules on the three `.git/config` files and on `config.worktree`. Nothing else will name the writer.
- Add a git wrapper or `PATH` shim, or a `core.hooksPath` hook, so the repair/prune/gc ban holds for non-agent callers as well.
- Add `worktree add|move` to the audit trail, since they are the unguarded config-touching verbs used by `run_wrapper.sh` and `deploy_rowflow.sh`.
- Make `check_core_bare.sh` iterate `git worktree list` as well as the three fixed paths, and let it optionally auto-reset `core.bare=false`.
- Reconcile `worktree.userelativepaths` between `/etc/gitconfig` and the clone.

## Not verified
I did not reproduce a flip by running git commands, because that would touch shared clones. The mechanism ranking is inferred from the incident text in b1a763a6a, the hook source and git's documented `extensions.worktreeConfig` behaviour.
