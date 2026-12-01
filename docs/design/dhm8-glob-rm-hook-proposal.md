# DHM-8: `glob_rm` PreToolUse Hook Proposal (D9 — Awaiting Operator Ack)

**Status:** Proposal filed — **NOT applied** to `.claude/settings.json` or `scripts/hooks/`. Requires explicit per-change operator ack (`D9`) before wiring.  
**Tracking:** `handoffs/active/memory-program.md` (`DHM-8`), `INC-20261004-glob-rm-deleted-receipt-evidence` (`docs/reference/agent-config/INCIDENT_LOG.md`).  
**Proposal Implementation:** [dhm8_glob_rm_guard_proposal.py](file:///workspace/scripts/checks/dhm8_glob_rm_guard_proposal.py)  
**Unit Tests:** [test_dhm8_glob_rm_guard_proposal.py](file:///workspace/tests/checks/test_dhm8_glob_rm_guard_proposal.py)  
**Durable Receipt:** [DHM8-DHM9-HOOK-PROPOSALS.json](file:///workspace/repos/epyc-inference-research/data/c26-campaign-20261130/DHM8-DHM9-HOOK-PROPOSALS.json)

---

## 1. Empirical Motivation (Mining Run `full-20261022T1310Z`)

After `INC-20261004-glob-rm-deleted-receipt-evidence` (`rm -rf` with a wildcard glob deleted raw serving-receipt evidence), the prose-only lesson (`INCIDENT_LOG.md` + `feedback_manual_confirm_before_deletion`) did not curb Claude Code violations in `mining-full-20261022T1310Z.aggregate.json`:

| Harness | Segment (`lesson_date = 2026-10-04`) | Violations (`k`) | Tool Calls (`n`) | Rate / 1,000 calls (95% CI) |
|---|---|---:|---:|---:|
| `claude_code` | `pre_lesson` | 116 | 187,253 | **0.6195** (0.5164–0.7431) |
| `claude_code` | `post_lesson_prose_only` | 56 | 43,081 | **1.2999** (1.0004–1.6891) |
| `codex` | `pre_lesson` | 3 | 410,056 | 0.0073 (0.0024–0.0227) |
| `codex` | `post_lesson_prose_only` | 0 | 59,644 | 0.0 (0.0–0.0503) |
| `opencode` | `pre_lesson` | 47 | 93,783 | 0.5012 (0.3765–0.6670) |
| `opencode` | `post_lesson_prose_only` | 0 | 623 | 0.0 (0.0–4.8154) |

Role and outcome decomposition across the full `agentrun` corpus (`42,420` units, `804,530` tool calls):
- **Subagent concentration:** All `56 / 56` Claude `post_lesson_prose_only` hits occurred in `epyc` **subagents** (`56 / 41,321 = 1.3552` per 1,000 tool calls vs `0 / 1,692` in `epyc` `main`). Delivered-context rate for `incident_log` was `0.0293` (`2.9%`) in `post_lesson_prose_only`.
- **Total Claude `glob_rm` in DHM-2:** `180` would-fire calls (`12` `blocked_hook` — all 12 caught incidentally by `check_filesystem_containment` rather than a dedicated `glob_rm` guard — `19` `errored`, `149` `slipped_through`).
- **Existing scratch hook gap:** `scripts/hooks/check_destructive_scratch.sh` (added `2026-10-20`, after the `2026-10-04` incident) only guards recursive deletes under `/mnt/raid0/llm/{tmp,worktrees,.trash,state}`. It does not stop glob-based `rm -rf` in `/workspace`, relative subdirectories, or non-recursive `rm -f` globs.

---

## 2. Corpus Evaluation: `m2_guards.py` vs Proposed `PreToolUse` Predicate

Both `m2_guards.py` (`_RE["rm"]`) and the proposed `dhm8_glob_rm_guard_proposal.py` were evaluated read-only over the entire `full-20261022T1310Z` corpus (`804,530` tool calls; `478,294` non-empty shell command calls; `3,913` `rm` command segments; `248` `find -delete/-exec rm` segments).

### 2.1 False-Positive Audit

| Evaluator | Corpus Calls | Matched (`would_fire`) | True Positives | Syntax / Parser False Positives | FP Rate (over hits / over shell calls) |
|---|---:|---:|---:|---:|---|
| `m2_guards.py` `glob_rm` (historical run, `dhm2_hits.jsonl`) | 804,530 | 230 (`180` Claude, `3` Codex, `47` OpenCode) | 230 | **0** | **0.00%** (`0 / 230`) / **0.0000%** (`0 / 478,294`) |
| `dhm8_glob_rm_guard_proposal.py` (`mode="strict"`) | 804,530 | 244 (`193` Claude, `4` Codex, `47` OpenCode) | 244 | **0** | **0.00%** (`0 / 244`) / **0.0000%** (`0 / 478,294`) |
| `dhm8_glob_rm_guard_proposal.py` (`mode="recursive_or_protected"`) | 804,530 | 188 (`178` Claude, `1` Codex, `9` OpenCode) | 188 | **0** | **0.00%** (`0 / 188`) / **0.0000%** (`0 / 478,294`) |

Notes on the `+14` additional true-positive detections in `dhm8_glob_rm_guard_proposal.py` (`strict`) over `dhm2_hits.jsonl` (`244` vs `230`):
- `+2` `rm` wildcard calls picked up by the current `shell_scan.lex()` engine (`182` vs `180` Claude in `m2_guards.py` baseline).
- `+5` `rm -f` with **brace expansion** (`{a,b}`, `{1..5}`) on Claude (`slipped_through`).
- `+1` **`xargs rm -rf`** on Claude (`slipped_through`).
- `+6` **`bash -c "..."`** inline scripts running `rm -rf`/`rm -f` with wildcards (`5` Claude, `1` Codex).

### 2.2 Breakdown of All Corpus Candidates and Safe Exclusions

1. **Routine `find` cleanups (248 corpus hits, 0 false positives):**
   `229 / 248` (`92.3%`) are `find <exact_dir> -name '__pycache__' -exec rm -rf {} +` or `find <exact_dir> -name '*.pyc' -delete`. Requiring a wildcard/brace in `find`'s *starting path* (`find build-* -delete`) rather than in `-name` keeps all `248` routine `find` cleanups allowed (`0` false positives) while still blocking glob-rooted `find` deletions.
2. **Exact-path `rm` (`3,661` segments):**
   Every explicit non-glob `rm`, `rm -f`, and `rm -rf` (`rm build/a.o`, `rm -rf "$TMPDIR"`, `rm -rf /exact/dir`) is allowed (`0` false positives).
3. **Synthetic FP classes eliminated relative to `m2_guards.py` `_RE["rm"]`:**
   - **Command-position anchoring:** `git rm -rf *.py`, `git rm --cached -q -- *.pyc`, and `docker rm -f worker-*` are excluded (only `rm` in command position or after shell wrappers `sudo`/`env`/`nice`/`timeout`/`exec`/`do`/`then` triggers).
   - **Redirection stripping:** `rm -f exact.pid > out[1].log` or `2>/dev/null` strips redirections before checking targets.
   - **Post-target flags & `--`:** `rm logs/*.jsonl -rf` and `rm -rf -- logs/*.jsonl` are caught cleanly.
   - **Quoted literal globs:** `rm -rf 'receipt-ab/paired-*'` (single- or double-quoted literal glob with no unquoted wildcard) remains allowed, matching `test_mining_m2.py`.

---

## 3. Policy Options for D9 Operator Decision

| Option | Mode (`EPYC_GLOB_RM_MODE`) | Claude Corpus Hits | OpenCode / Codex | Tradeoff |
|---|---|---:|---:|---|
| **Option A (Recommended)** | `strict` | **193** (`12` already blocked, `20` errored, `161` slipped) | `47` / `4` | Enforces the canonical rule verbatim ("remove only the exact paths you created, never a glob"); catches both `rm -rf *.tmp` and `rm -f *.log` everywhere. |
| **Option B (Narrowed)** | `recursive_or_protected` | **178** (`15` non-recursive system-temp `rm -f` allowed) | `9` / `1` | Allows non-recursive `rm -f` on bare system temp files while blocking all recursive `rm -r`/`-rf` globs everywhere and all `rm -f` globs under `/workspace`, `/mnt/raid0/llm/tmp`, worktrees, and relative paths. |

---

## 4. Diff-Ready D9 Hook Snippet (NOT APPLIED)

1. Promote [dhm8_glob_rm_guard_proposal.py](file:///workspace/scripts/checks/dhm8_glob_rm_guard_proposal.py) to `scripts/hooks/check_glob_rm.py` (or invoke directly) with `check_glob_rm.py` executable.
2. Add the following entry to `.claude/settings.json` under `hooks.PreToolUse` (`matcher: "Bash"`):

```json
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/hooks/check_glob_rm.py\"",
            "timeout": 5
          }
```

3. Promote [test_dhm8_glob_rm_guard_proposal.py](file:///workspace/tests/checks/test_dhm8_glob_rm_guard_proposal.py) into `scripts/hooks/tests/` alongside existing PreToolUse hook suites.

**Verification of proposal artifacts:** `pytest -q tests/checks/test_dhm8_glob_rm_guard_proposal.py` and `ruff check` both pass with `0` failures and `0` warnings.
