# W17 planner efficiency audit (read-only; repo: /mnt/raid0/llm/views/epyc-orchestrator-main)

## 1. Current roster: scripts/autopilot/planner_rosters/
Only roster file present: `codex2_no_claude_20260813.json` (622 B). No other roster JSONs.
- Cells: `scripts/autopilot/planner_rosters/codex2_no_claude_20260813.json:4` draft = `gpt-5.6-sol`, provider `codex`, effort `high`; `:5` critic = `gpt-5.6-terra`, provider `codex_critic`, effort `high`.
- Constraints (2 Codex / 0 Claude, fail_closed): `:7-12`. Activation reason `:2`; expiry `manual_unset_or_reset` `:13`.
- Pins: file sha256 `a5896d4ebe9dc018cdd8d1d110d21904cebcaf1d938db3764defa06221b98f02`; internal `self_sha256` `38d3d824…a946d` at `:16` (canonical hash of the unsigned payload, checked at `planner_roster.py:80-87`).
- Runtime pins: `planner_roster.py:14` `SHA_ENV`, `:16-18` `DEFAULT_ROSTER` path, `:61-62` file hash, `:153-155` launch-seal compare. `start_authority_daemon.py:110` sets `AUTOPILOT_PLANNER_ROSTER_POLICY_ACTIVE=1`; `:152-159` `apply_roster`. No hard-coded file sha256 exists in code.
- Validator hard-codes the exact models and effort: `planner_roster.py:113-115` (effort must be `high`), `:116-117` (models must be `gpt-5.6-sol`/`gpt-5.6-terra`). **Any upgrade or tunable effort requires editing the validator AND re-sealing `self_sha256`.**

## 2. CLI flag construction
- Codex: `scripts/autopilot/planner_providers.py:292-298` builds `codex exec --json -s read-only -`; `:301` `-m <model>`; `:303` `--config model_reasoning_effort="<effort>"`. **No `--ephemeral`, no session-persistence flag.**
- Claude: `scripts/autopilot/controller_io.py:553-575` builds `claude -p <prompt> --output-format stream-json --verbose --permission-mode default --safe-mode --tools Read,Grep,Glob --allowedTools ... --disallowedTools ...`; `:574-575` `--model` from `AUTOPILOT_CLAUDE_MODEL`. **No `--effort`, `--max-turns`, `--setting-sources`, or `--no-session-persistence`.** `planner_providers.py:699` `"max_turns": 1` is a payload field, not a CLI flag.
- Provider routing: `planner_providers.py:1023-1029`.

## 3. Prompt construction and ceremony
- Planner prompt is `ctx.prompt` (`planner_coordinator.py:438`, `:516`); critique prompt via `build_critique_prompt` at `planner_coordinator.py:1147`, with critique sections capped at `:_CRITIQUE_SECTION_CHAR_LIMIT = 1600` (`:~90s`).
- Claude drafts are documented as ~80 KB with tool access (`planner_coordinator.py:102-106`). `program.md` is 76,153 B; `planner_coordinator.py` is 91,587 B. I did not confirm that `program.md` is injected verbatim into planner prompts; it is referenced at `program.md:329`.

## 4. Recommended upgrades (hybrid-fanout parity)
1. **Model names:** `gpt-6.1-sol` / `gpt-6.1-terra` do not appear anywhere in this repo (0 hits). Confirm availability before editing `planner_roster.py:117`.
2. **Effort tiering:** `low` default for numeric, menu, and critic proposals; `medium` only for structural/code edits. Requires relaxing `planner_roster.py:113-115` and adding a per-role effort field.
3. **Ephemeral / no persistence:** Codex `--ephemeral` and Claude `--no-session-persistence` are not in code. Add them at `planner_providers.py:292-298` and `controller_io.py:553-575` after verifying the CLI versions support them.
4. **`--setting-sources user`:** add to `controller_io.py:553-575` (also unverified against the installed CLI).
5. **Anti-Ceremony header:** prepend a short fixed header in `planner_coordinator.py` prompt build (`:438`, `:1147`). Keep it under 1 KB.
6. **Cross-family roster:** `claude_codex_hybrid_20261213.json` schema, mirroring the v1 keys (`schema`, `policy_id`, `activation_reason`, `cells[{role,provider,model,effort}]`, `constraints`, `expires_when`, `self_sha256`):
   - draft: `provider=claude`, `model=sonnet`, `effort=low|medium`
   - critic: `provider=codex_critic`, `model=gpt-6.1-terra`, `effort=low`
   - A `haiku` cell is possible for cheap menu scoring.
   Needs a validator branch in `planner_roster.py:94-118`, since it currently forbids Claude.

## Not done / caveats
No files modified. No runs or CLI probes. Model availability and CLI flag support are unverified.
