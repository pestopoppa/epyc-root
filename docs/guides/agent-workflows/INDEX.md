# Agent Workflows

Operational detail for *how a kind of work is done* lives here, not in agent prompts.

## Guides

- `docs/guides/agent-workflows/research-writer.md`
- `docs/guides/agent-workflows/benchmark-analyst.md`
- `docs/guides/agent-workflows/safety-reviewer.md`
- `docs/guides/agent-workflows/verification-failure-catalogue.md` — eight measured ways a check passes for the WRONG reason, each with its own tell and test; mutation-test the guard, and confirm the mutation is visible AND counted
- `docs/guides/agent-workflows/ratify-script-authoring.md` — landing rules for operator ratify/apply scripts: fetch and rebase immediately before the push, prove the commit is on `origin/main`, no TTY under `!`.
- `docs/guides/agent-workflows/coordinator-escalation.md` — the canonical ladder for unreachable sessions, guard refusals and nudge rate limits, with its timer constants; four other files defer to it as the full ladder
- `docs/guides/agent-workflows/handoff-index-authoring.md` — the thin-row contract for authoring and editing handoff domain indices: an index is a dispatch surface, not a status report or an evidence ledger
- `docs/guides/agent-workflows/handoff-closure-audit.md` — `scripts/handoffs/closure_audit.py`: verifies that the code a TICKED box cites exists on `origin/main` (classes a/b/c/d/e, `--strict-idents`, the triage-override file, and how to reopen a phantom closure)
- `docs/guides/agent-workflows/orchestrator-lifecycle.md` — lifecycle and stabilization-closure guidance for orchestrator work in `epyc-orchestrator`: API-only reload, contention probes, response diagnostics as acceptance criteria
- `docs/guides/agent-workflows/test-suite-conventions.md` — the two measured vacuous-pass shapes, the `test_*.py` = must-be-collectable naming rule, the sanctioned bridge stanzas, and why an exemption can be correct
- `cleanup-reference-check.md` (this folder) — before any cleanup or reclaim removes a path, check live process environments and argv, launch and watchdog scripts, crontab and campaign state for it, and hold a live run's watchdog first; idle, clean and landed is not unused (INC-20261004-cleanup-removed-load-bearing-worktree)
- `docs/guides/agent-workflows/filesystem-containment-guard.md` — the INC-20260823 mechanical guard: one shared scanner, two surfaces (Claude PreToolUse hook + opencode plugin), the CLASS A/B policy, and the operator ack/allowlist override forms
- `docs/guides/agent-workflows/compute-fillers.md` — the filler protocol: `<block>_FREED`, `grants/<id>.grant`, build-role resumable STOP-file-honouring fillers killed by captured PID, registry `/mnt/raid0/llm/tmp/compute-flags/FILLERS.md`; no grant, no run; Codex NI client contract; packing/report skill `.claude/skills/inference-backlog-scheduling/` (calendar plan derived from `handoffs/active/backlog-priority.json`)
- `docs/guides/agent-workflows/epyc-mi210-experiment-hygiene.md` — compact (<80-line) on-demand EPYC 9655 `E22` DDR5-5600 / MI210 `gfx90a` ROCm 6.2 experiment-hygiene checklist distilled from `intake-3106` + `MEASUREMENT.md`, explicitly excluding all 6 Zen 2 / GeForce inversions (OP-D3 option A)
- `docs/guides/agent-workflows/cross-campaign-ops-rules.md` — three cross-campaign operational rules (`WRAP-6`): digest `.o` objects rather than linked `.so`, queue via `region-lock run` rather than polling, and verify `git bundle --all` ref counts against `git for-each-ref | wc -l`

## Design Rule

- Keep `agents/*.md` concise and scoped to the roster roles assigned in
  `coordination/session-bus/config.yaml` (`main`, `coordinator-agent`, `reviewer`, `retired`,
  `service`) — not to task personas; splitting work into per-task personas is a measured
  anti-pattern (`agents/shared/OPERATING_CONSTRAINTS.md` → *Parallel Subagent Fan-Out*, "When NOT
  to fan out").
- Keep durable, procedure-heavy guidance in this folder.

## Scope Note (2026-08-16)

These guides are workflow depth docs, not persona prompts. The eight task-based persona files
moved to `agents/archived/` under the Loop-Owned Fleet doctrine collapse (P1-5). Guides named
after a former persona keep their name for continuity — read them as *how this kind of work is
done*, not as *who does it*. Assignment is roster id plus lane plus typed brief; see
`agents/archived/README.md`.
