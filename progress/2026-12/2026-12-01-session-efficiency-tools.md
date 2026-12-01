# Progress Report — 2026-12-01 (session-efficiency review and tools)

Review: `docs/reports/coordination/session-efficiency-review-20261201.md` (`d29257140`).

Landed (each committed through `scripts/git/commit_paths.py`, repo hooks running):

- `670c4e8cb` stale-index pre-commit guard (`scripts/hooks/check_stale_index.py`), after `152953c06` reverted two checkpoints (restored in `1b7eb3383`).
- `fe44893fc` `scripts/git/commit_paths.py` — commit exactly the named files; 16 tests.
- `996c43025` `scripts/session/context_budget.py` — 250k-token session budget notice; 5 tests.
- `42c46efd6` `scripts/hooks/check_agent_dispatch.py` now denies a spawn with no model or effort; 51 tests.
- `baf157a39` `scripts/coordination/churn/checkpoint.py` one-line checkpoint; belief tag optional under `vidya-belief-quarantine`; 133 tests across the touched suites.
- `445303fbb` `.claude/settings.json` wires the dispatch check (PreToolUse `Agent|Task`) and the budget notice (UserPromptSubmit).
- `778506a4a` `scripts/coordination/rowflow/submit_wait.py` — publish, wait, verdict, file in one blocking call; 22 tests. Not yet run against a real row.

Prepared for operator ratification (dry-run only, `--apply` not exercised):

- `scripts/operator/ratify_20261201_agents_md_trim.sh` — `CLAUDE.md`/`AGENTS.md` 26,587 → 13,999 bytes.
- `scripts/operator/ratify_20261201_containment_static_vars.sh` — containment guard resolves literal same-command variables.

Known gaps: rows decided by their smoke cannot be filed by `file_result.py` (no `grants/<id>.ended`); a prose `decision_rule` still needs a judgment step; `agents/shared/SESSION_LIFECYCLE.md` and `OPERATING_CONSTRAINTS.md` still carry pre-quarantine belief-tag text.
