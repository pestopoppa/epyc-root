# Session efficiency review — why agent sessions burned tokens and moved slowly (2026-12-01)

Measured from 3,946 retained Claude Code transcripts for `/workspace` (October to 1 December 2026:
14 main sessions, 3,932 subagents) and from the Antigravity/Gemini session of 2026-11-29..12-01.
Scan scripts were ad hoc; the numbers below are the record. Gemini token counts are not stored
locally, so nothing here claims Gemini used fewer tokens.

## What was measured (Claude sessions)

| Measure | Value |
|---|---|
| Total tokens | 39.8B |
| Share that was re-reading cached context | 97.4% |
| Share that was model output | 0.33% |
| Average context per turn — main sessions | ~423k tokens |
| Average context per turn — subagents | ~157k tokens |
| Main-session tokens by model | Opus 5.5 99.9% (every large main peaked near 967k context) |
| Subagent tokens by model | Opus 61%, Sonnet 35%, Fable 3.3%, Haiku 0.2% |
| Subagent spawns (3,759) by requested model | sonnet 2,093 · opus 854 · unset 673 · fable 78 · haiku 61 |
| Tool calls blocked by a hook | 6,044 of ~191,700 |
| Shell commands in mains that were scheduling | 38.0% (12,158 commands; 9,767 touched `compute-flags/`) |
| Shell commands in mains that were builds, benchmarks or tests | 1.9% |
| Polling commands (`sleep` / `until` / `while`) in mains | 3,268 |

Blocked calls by cause: filesystem containment 2,858 (47%); destructive scratch delete 710;
commit-form rules (pathspec refused on a shared repo, wholesale `git add`, commit in a worktree,
`git stash`, `git checkout`) about 800; the rest small.

## Findings

1. **Cost is context size times turn count, and mains maximised both.** Three mains ran
   8,800–10,800 turns each at roughly 4–5B tokens apiece. Any small step in a 400k-token session
   costs 400k tokens of reading.
2. **Mains did the scheduler's clerical work by hand.** The keeper is deterministic, but its
   interface is a directory of flag files. Publishing a row, proving it queued, watching for
   `.ended`, triaging, filing a verdict and ticking the box are each LLM turns at full context.
3. **The fan-out policy was not followed and was never enforced.** The rule says every spawn sets
   model, effort and a token budget. 18% of spawns set no model, 23% chose Opus, 1.6% chose Haiku,
   and most set no effort. `check_agent_dispatch.py` was warn-only and is no longer wired at all.
   Hooks also reach only Claude Code, not Codex or Gemini.
4. **One hook produced about half of all blocks.** Filesystem containment refuses any write whose
   target is a shell variable, including the session's own scratch directory.
5. **Wrap-ups needed repeated prompting.** In the three largest mains, user-role messages
   mentioning wrap-up (101–150 each; this count includes pasted and injected text) outnumbered
   wrap-up runs (12–91 each).
6. **Fable was rarely the model in use.** Only two short mains ran on Fable; 78 spawns requested it.
   The transcripts show the model that answered, and show no silent substitution.

## How the Gemini session differed

- One main session with the whole host, so no arbitration between sessions was needed. Strings in
  its conversation log are dominated by direct runs (`llama-server`, `llama-bench`, `numactl`,
  `cmake --build`) and mention `publish_row` and `grants/` far less. It mostly bypassed the keeper.
- No permission prompts and no Claude hook plane.
- Antigravity loads only the first 24,000 bytes of `AGENTS.md`. The file is about 26.6 KB, so the
  tail (operator decision requests and the GitNexus section) is never seen by Gemini.
- The operator asked for periodic wrap-ups by subagent once, at the start, and it held for 48 hours.
- It was not lean in structure: 546 subagents and 62 wrap-up checkpoints in 48 hours.

## Proposed changes (none applied by this report)

1. **One blocking scheduler call.** `submit --wait` that publishes a row, blocks until it ends, applies
   the row's predeclared verdict rule, files the result and returns one JSON line. No flag-file reads
   by an LLM. Callable from any harness.
2. **A session context budget.** Checkpoint and start fresh at a fixed context size instead of running
   a 1M-context main for 10,000 turns; run mains on the standard context window.
3. **`AGENTS.md` at or under 24,000 bytes, most important rules first,** so every harness loads all of it.
   This file is the only harness-agnostic project memory; it is human-amendment-only.
4. **Dispatch through a wrapper that refuses a spawn without model and effort,** instead of a prose
   rule plus a warn-only hook.
5. **Fix the containment hook's false positives** (resolve literal variable assignments in the same
   command; allow the session scratch directory), and replace the commit-form blocks with one
   commit helper that is correct in every repo.
6. **Make the per-task checkpoint a cheap script call** so it does not compete with work for context.
