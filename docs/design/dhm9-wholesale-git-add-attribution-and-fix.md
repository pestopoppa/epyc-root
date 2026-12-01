# DHM-9: `wholesale_git_add` Post-Hook Rise Attribution & Fix Proposal (D9 — Awaiting Operator Ack)

**Status:** Attribution complete; fix proposal filed — **NOT applied** to live `scripts/hooks/check_commit_hygiene.py` or `.claude/settings.json`. Requires explicit per-change operator ack (`D9`).  
**Tracking:** `handoffs/active/memory-program.md` (`DHM-9`), `docs/design/dev-harness-mining-results-20261022.md`.  
**Proposal Implementation:** [dhm9_commit_hygiene_proposal.py](file:///workspace/scripts/checks/dhm9_commit_hygiene_proposal.py)  
**Unit Tests:** [test_dhm9_commit_hygiene_proposal.py](file:///workspace/tests/checks/test_dhm9_commit_hygiene_proposal.py)  
**Durable Receipt:** [DHM8-DHM9-HOOK-PROPOSALS.json](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json)

---

## 1. Summary Verdict

The apparent tripling of Claude Code `wholesale_git_add` from `0.3557` (`pre_lesson`, `k=7`) and `0.5576` (`post_lesson_prose_only`, `k=19`) to **`1.2208` per 1,000 tool calls** (`post_hook`, `k=224`) in `mining-full-20261022T1310Z.aggregate.json` is **not** evidence that `check_commit_hygiene.py` failed on EPYC main sessions (`epyc` `main` actually stayed flat/slightly down: `0.6276` prose-only → `0.5937` post-hook, and **`7 / 13`** post-hook hits were blocked before execution, giving an effective **slipped-through rate of `0.2740`** per 1,000 tool calls).

Instead, the `0.5576 -> 1.2208` headline jump comes from **four distinct factors**:

1. **External-tenant / unhooked cohort surge (`43.8%` of `post_hook` hits = `98 / 224`):**
   - **`twyne` (`91 / 224` hits, `89 slipped_through`, `2` unattributed hook blocks)** ran at **`20.74`** hits per 1,000 calls in `twyne` `main` (`87 / 4,244` tool calls, concentrated in `13` sessions in Aug–Sep: `57` hits in Aug, `31` in Sep; max `17` hits in a single session) and `1.10` in `twyne` `subagent` (`4 / 3,648`). Because `twyne` is a separate tenant outside EPYC's `/workspace/.claude/settings.json` hook deployment, `check_commit_hygiene.py` never guarded it.
   - **`host` (`7 / 224` hits, `1` user-rejected, `6` slipped in a single Oct session)** ran at **`16.63`** per 1,000 calls (`7 / 421`) outside `/workspace`.
2. **Denominator shift toward EPYC subagents + `check_commit_hygiene.py` parser/resolution bugs (`50.4%` of `post_hook` hits = `113 / 224`):**
   - `epyc` `subagent` exposure jumped `9.3x` from `16,456` calls (`prose_only`) to `153,284` calls (`post_hook`, heavily in Sep–Oct worktree campaigns), with `113` hits (`0.7372` per 1k calls): `41` `blocked_hook` (`check_commit_hygiene`, `check_filesystem_containment`, `check_d9_loop_plane`) and **`72` `slipped_through`**.
   - Of the **`78` total `epyc` `post_hook` `slipped_through`** calls (`6` main + `72` subagent), **`39` (`50.0%`) were genuine hook bypasses** caused by bugs in `check_commit_hygiene.py` (`13` from `git -c <k=v>` breaking `subcommand_of()`, `11` from glued `;` on `cd <dir>;` breaking `resolve_repo()`, `3` from `resolve_repo()` stopping on the first `cd`, `1` from subshells/wrappers, and `11` from unexpanded `$VAR` / experimental clone/worktree paths).
3. **Retroactive predicate scope mismatch on scratch sandboxes (`35 / 78 = 44.9%` of `epyc` slips, `15.6%` of all `post_hook`):**
   - `m2_guards.py` flags ANY `git add -A/-u/.` or `git commit -a` regardless of repository, whereas `check_commit_hygiene.py` intentionally exempts scratch/fixture `git init` sandboxes under temp directories. `35` of the `78` `epyc` `slipped_through` hits (`32` subagent + `3` main, including `25` of the `30` hits on `2026-09-23`) were legitimate scratch-repo fixture operations, not shared-repo violations.
4. **Incident-count inflation from `blocked_hook` attempts (`50 / 224 = 22.3%`):**
   - `m2_guards.py` counts attempted violations **including** the `50` calls the hook **stopped** (`48` `epyc` + `2` `twyne` unattributed + `1` `host` user-rejected = `51` prevented). Counting only shared-repo calls that **actually executed** (`slipped_through` excluding temp sandboxes) reduces EPYC `post_hook` from `126` (`0.719` per 1k `epyc` calls) to **`39` (`0.223` per 1k `epyc` calls)**.

---

## 2. Full Attribution Tables

### 2.1 Corpus Decomposition by Harness, Source, Role, and Era (`dhm2_hits.jsonl` + `agentrun`)

Dates follow `m2_lessons.py`: `lesson_date = 2026-05-27` (lesson origin day excluded from DHM-3 segments), `hook_date = 2026-07-27` (`check_commit_hygiene.py` added for `claude_code` only).

| Harness | Source | Role | Era | Units | Tool Calls | `would_fire` (`k`) | Rate / 1k calls | `blocked_hook` | `blocked_user` | `errored` | `slipped_through` | Slipped / 1k calls |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `claude_code` | `epyc` | `main` | `pre_lesson` | 43 | 9,430 | 0 | 0.0000 | 0 | 0 | 0 | 0 | 0.0000 |
| `claude_code` | `epyc` | `main` | `prose_only` | 952 | 12,747 | 8 | 0.6276 | 0 | 0 | 0 | 8 | 0.6276 |
| `claude_code` | `epyc` | `main` | `post_hook` | 183 | 21,895 | 13 | 0.5937 | 7 | 0 | 0 | 6 | **0.2740** |
| `claude_code` | `epyc` | `subagent` | `pre_lesson` | 86 | 1,935 | 0 | 0.0000 | 0 | 0 | 0 | 0 | 0.0000 |
| `claude_code` | `epyc` | `subagent` | `prose_only` | 609 | 16,456 | 1 | 0.0608 | 0 | 0 | 0 | 1 | 0.0608 |
| `claude_code` | `epyc` | `subagent` | `post_hook` | 2,693 | 153,284 | 113 | 0.7372 | 41 | 0 | 0 | 72 | **0.4697** |
| `claude_code` | `twyne` | `main` | `pre_hook` (`pre`+`prose`) | 41 | 7,943 | 12 | 1.5108 | 0 | 0 | 1 | 11 | 1.3849 |
| `claude_code` | `twyne` | `main` | `post_hook` | 24 | 4,244 | 87 | **20.4995** | 2 | 0 | 0 | 85 | **20.0283** |
| `claude_code` | `twyne` | `subagent` | `pre_hook` (`prose`) | 44 | 1,471 | 5 | 3.3990 | 0 | 0 | 0 | 5 | 3.3990 |
| `claude_code` | `twyne` | `subagent` | `post_hook` | 46 | 3,648 | 4 | 1.0965 | 0 | 0 | 0 | 4 | 1.0965 |
| `claude_code` | `host` | `main` | `pre_lesson` | 26 | 1,439 | 0 | 0.0000 | 0 | 0 | 0 | 0 | 0.0000 |
| `claude_code` | `host` | `main` | `post_hook` | 9 | 421 | 7 | **16.6271** | 0 | 1 | 0 | 6 | **14.2518** |
| `claude_code` | `host` | `subagent` | `pre_lesson` | 64 | 1,100 | 0 | 0.0000 | 0 | 0 | 0 | 0 | 0.0000 |
| `codex` | `all` | `main`+`sub` | `pre_hook`+`uncovered` | 20,223 | 470,393 | 30 | 0.0638 | 0 | 0 | 14 | 16 | 0.0340 |
| `opencode` | `epyc` | `main` | `uncovered` | 1,030 | 33,924 | 56 | 1.6507 | 0 | 0 | 0 | 56 | 1.6507 |
| `opencode` | `epyc` | `subagent` | `uncovered` | 211 | 14,231 | 2 | 0.1405 | 0 | 0 | 0 | 2 | 0.1405 |
| `opencode` | `host` | `main` | `pre_hook` (`pre`+`prose`) | 16,021 | 45,698 | 2 | 0.0438 | 0 | 0 | 0 | 2 | 0.0438 |

*Note:* Claude totals reconcile exactly to `mining-full-20261022T1310Z.aggregate.json`: `7` `pre_lesson` + `19` `post_lesson_prose_only` (`26` `pre_hook`) + `224` `post_hook` = `250` Claude hits (`50` `blocked_hook`, `1` `blocked_user`, `1` `errored`, `198` `slipped_through`).

### 2.2 Monthly Campaign Trajectory on Claude Code (`epyc` vs `twyne` vs `host`)

| Month | `epyc` `main` (hits / calls, rate) | `epyc` `subagent` (hits / calls, rate) | `twyne` `main` (hits / calls, rate) | `host` `main` (hits / calls, rate) | Campaign Driver |
|---|---|---|---|---|---|
| `2026-05` | 1 / 15,028 (0.07) | 0 / 2,868 (0.00) | 7 / 6,304 (1.11) | 0 / 230 (0.00) | Early baseline |
| `2026-06` | 1 / 2,662 (0.38) | 1 / 2,103 (0.48) | 0 / 154 (0.00) | 0 / 199 (0.00) | Prose-only era |
| `2026-07` | 7 / 9,959 (0.70) | 0 / 24,481 (0.00) | 5 / 1,171 (4.27) | 0 / 315 (0.00) | Hook added `2026-07-27` |
| `2026-08` | 2 / 3,608 (0.55) | 2 / 5,449 (0.37) | **57 / 2,219 (25.69)** | 0 / 102 (0.00) | `twyne` main burst (`17`, `17`, `12` hits in top 3 sessions) |
| `2026-09` | 10 / 13,084 (0.76) | **70 / 79,131 (0.88)** | **31 / 2,025 (15.31)** | 0 / 184 (0.00) | `epyc` subagent surge (`35` hits on `2026-09-23` alone: `25` scratch + `10` `-c`/worktree) + `twyne` |
| `2026-10` | 0 / 1,715 (0.00) | **41 / 58,135 (0.71)** | — | **7 / 131 (53.44)** | `epyc` worktree subagent lanes (`cd <wt>;` bug) + single `host` session |

### 2.3 Root-Cause Breakdown of All `78` `epyc` `post_hook` `slipped_through` Calls

| Root Cause Category | `main` | `subagent` | Total (`N=78`) | Mechanism & Evidence |
|---|---:|---:|---:|---|
| **1. Out-of-scope scratch/fixture sandboxes** | 3 | 32 | **35** (44.9%) | `git init` / temp-dir test repos; `check_commit_hygiene.py` deliberately allows sandboxes, whereas `m2_guards.py` flags all repos. |
| **2. Bug: `subcommand_of()` breaks on `git -c <k=v>`** | 1 | 12 | **13** (16.7%) | `subcommand_of()` skipped only `-C <dir>`, returning `"user.name=..."` as the subcommand on `git -c user.name=... commit -am` / `add -A`. |
| **3. Bug: `resolve_repo()` glued `;` on `cd <dir>;`** | 0 | 11 | **11** (14.1%) | `resolve_repo()` ran raw `shlex.split(cmd)` without `_mark_separators()`, handing `"<worktree>;"` to `is_shared()` -> `None`. Hit heavily on `2026-10-20/21` even after `HYG-4` fixed `split_into_segments()`. |
| **4. Bug: `resolve_repo()` reads first `cd` only** | 0 | 3 | **3** (3.8%) | Multi-`cd` commands (`cd <tmp> && ... && cd <shared> && git add -A`) returned `None` on the first `cd`. |
| **5. Bug: Subshell / wrapper** | 0 | 1 | **1** (1.3%) | `(cd ... && git add -A)` / `bash -c` not unwrapped. |
| **6. Unexpanded `$VAR` or unseeded clone** | 2 | 13 | **15** (19.2%) | `2` main (`cd $W`, `git -C $R`); `10` in `worktrees/inf70` (`2026-09-02..06`); `3` in `llama.cpp-experimental-*` (`2026-10-04`) whose clone `.git` common-dir did not match `SHARED_REPOS`. |

### 2.4 Additional Pathspec & Coverage Gaps Checked

- **Pathspec & alias gaps in `check_commit_hygiene.py`:** `git stage` alias (`1` `git stage` invocation found in corpus, non-wholesale), `git add ./`, `git add :/`, `git add *`, and exact shared-repo root (`git add /workspace`).
- **Harness gaps (`codex` / `opencode`):** Both harnesses are `harness_uncovered` (`0` blocked out of `90` total hits, including `56` slipped in `opencode` `epyc` `main` at `1.65` per 1k tool calls).
- **Post-mining wiring status (2026-11-29 reset):** Commit `b1a257df1` removed `check_commit_hygiene.py` from `/workspace/.claude/settings.json` `PreToolUse`. Any re-activation or update of `check_commit_hygiene.py` requires D9 operator ack.

---

## 3. Verification of Proposed Tightened Fix (`dhm9_commit_hygiene_proposal.py`)

Evaluating [dhm9_commit_hygiene_proposal.py](file:///workspace/scripts/checks/dhm9_commit_hygiene_proposal.py) against all `126` `epyc` `hook_present` calls (`48` `blocked_hook` + `78` `slipped_through`) with historical EPYC shared roots + experimental clones:
- **In-scope shared-repo bypasses closed:** **`39 / 39` (`100%`)** of non-sandbox `slipped_through` calls are now blocked (`30` `wholesale_add` + `9` `wholesale_commit_a`).
- **Out-of-scope sandboxes preserved:** All **`39 / 39`** remaining `slipped_through` calls were temp-dir sandboxes and remain allowed (`0` false blocks).
- **Old false-block bug fixed:** `3` historical `check_commit_hygiene` blocks occurred on multi-`cd` commands whose `git add -A` actually ran inside a temp sandbox after an earlier `cd /workspace`; sequential `cwd` tracking correctly allows them (`4` other `blocked_hook` calls were blocked by `check_filesystem_containment` for non-git writes in the same command).
- **Unit suite & lint:** `pytest -q tests/checks/test_dhm9_commit_hygiene_proposal.py` and `ruff check` pass with `0` failures (`0` false positives on `git add -- file1 file2`, `git add ./scripts/foo.py`, quoted commit messages, redirects, heredocs, and sandboxes).

---

## 4. Diff-Ready D9 Fix Proposal Against `scripts/hooks/check_commit_hygiene.py` (NOT APPLIED)

### 4.1 Code Changes in `scripts/hooks/check_commit_hygiene.py`

1. **Fix `subcommand_of()` (`lines 377–391`)** to skip all value-taking git global options (`-C`, `-c`, `--git-dir`, `--work-tree`, `--namespace`, `--super-prefix`, `--exec-path`, `--config-env`, `--list-cmds`, plus `=` and glued `-c`/`-C` forms):

```python
_GIT_VALUE_GLOBAL_OPTS = frozenset({
    "-C", "-c", "--git-dir", "--work-tree", "--namespace",
    "--super-prefix", "--exec-path", "--config-env", "--list-cmds",
})

def subcommand_of(tokens: list[str]) -> tuple[str | None, list[str], str | None]:
    i = 1
    dash_c: str | None = None
    while i < len(tokens):
        tok = tokens[i]
        if tok == "--":
            i += 1
            break
        if tok in _GIT_VALUE_GLOBAL_OPTS:
            if tok == "-C" and i + 1 < len(tokens):
                dash_c = tokens[i + 1]
            i += 2
            continue
        if tok.startswith("-C") and len(tok) > 2:
            dash_c = tok[2:]
            i += 1
            continue
        if tok.startswith("-c") and len(tok) > 2:
            i += 1
            continue
        if "=" in tok and tok.split("=", 1)[0] in _GIT_VALUE_GLOBAL_OPTS:
            i += 1
            continue
        if tok.startswith("-"):
            i += 1
            continue
        return tok, tokens[i + 1:], dash_c
    return None, [], dash_c
```

2. **Replace `resolve_repo()` (`lines 435–452`)** with sequential segment-level `cwd` tracking using `_mark_separators()` (so `cd <wt>;` no longer attaches `;` to the path, multi-`cd` updates `cur_cwd` in order, `VAR=val` assignments expand `cd $W` / `-C $W`, and `payload.get("cwd")` is used as default).
3. **Add `stage` alias & wholesale pathspecs in `main()` (`lines 745, 795–797`)**:
   - Accept `"stage"` alongside `"add"` (`sub in {"add", "stage", "commit", ...}`).
   - Block `{".", "./", ".//", ":/", "*"}` and positionals resolving to `repo` root (`git add /workspace`), while keeping `git add -- file1 file2` and `git add ./scripts/foo.py` allowed.
   - Unwrap subshell `(...)` wrappers and inline `bash -c` / `sh -c` payloads (implemented and unit-tested in [dhm9_commit_hygiene_proposal.py](file:///workspace/scripts/checks/dhm9_commit_hygiene_proposal.py)).
4. **Update `m2_guards.py` (measurement alignment, non-hook):** Split `wholesale_git_add` reporting by `shared_repo` vs `sandbox` and `epyc` vs external tenants so DHM-2/DHM-3 do not conflate `twyne`/sandbox usage with EPYC hook efficacy.
5. **Re-wire `check_commit_hygiene.py` in `.claude/settings.json` (if operator elects to restore it post-`b1a257df1`):**

```json
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/hooks/check_commit_hygiene.py\"",
            "timeout": 5
          }
```
