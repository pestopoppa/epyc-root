# EVL-SKILL-TRIGGER-AND-REGRESSION-1 receipt (2026-12-13)

**Trace visibility (verified on local session JSONLs, read-only, 15 Skill calls seen):** each line is an object with `message.content[]`; an invoked skill is
`{"type":"tool_use","name":"Skill","input":{"skill":"<name>"}}` (block keys: type,id,name,input,caller). Plugin skills may be `plugin:name`; the parser keeps the last segment.
Fallback: `{"name":"Read","input":{"file_path":".../<name>/SKILL.md"}}`. **Live headless `--output-format stream-json --verbose` verified (2026-12-13):** ran `claude -p --model haiku --max-turns 2 --no-session-persistence --output-format stream-json --verbose` on a read-only `research-intake` prompt (`6` events: `system/init`, `assistant`, `rate_limit_event`, `user`, `assistant`, `result/success`); `scripts/eval/skill_trigger_eval.py::invoked_skills()` extracted `["research-intake"]` directly from the live stream-json JSONL output.

**Data:** `data/eval/skill_trigger_research_intake.csv` — 18 rows (4 explicit, 4 implicit, 4 contextual, 6 negative; cols id,skill,category,prompt,should_trigger).

**CLIs**
- `python3 scripts/eval/skill_trigger_eval.py --cases data/eval/skill_trigger_research_intake.csv --traces DIR [--format table]` (DIR/<case_id>.jsonl) → TP/FP/TN/FN, precision, recall, fp/fn rate, per category.
- `python3 scripts/eval/promote_failure_trace.py T.jsonl... --skill S --expected trigger|no_trigger [--category C --check K --out data/eval/skill_regression_cases.csv]` — sha256 of canonical trace, idempotent, sorted rows.

**Tests:** `tests/skills/test_skill_trigger_and_regression.py` 5 passed; ruff clean. `test_skill_interpreters.py`: 2 failed, pre-existing and unrelated (e.g. coordinator-agent SKILL.md host_hygiene_tick.py import guard); I did not touch them.
