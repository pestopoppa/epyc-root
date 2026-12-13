# d08 — OpenAI Eval Guides Trio

- lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
- Intakes: intake-4003, intake-4004, intake-4005
- Source revisions: https://developers.openai.com/api/docs/guides/evaluation-best-practices ; https://developers.openai.com/api/docs/guides/agent-evals ; https://developers.openai.com/blog/eval-skills (fetched 2026-12-13, sha256 in fetch_manifest.json)

## Claim audit
| Claim | Status | Evidence |
|---|---|---|
| intake-4003 #0 | CONFIRMED | Intro tips: "Adopt eval-driven development: Evaluate early and often. Write scoped tests at every stage." |
| intake-4003 #1 | CONFIRMED | Evals tips: "Maintain agreement: Use human feedback to calibrate automated scoring." |
| intake-4003 #2 | CONFIRMED | LLM-as-judge: "Once the LLM judge reaches a point where it’s faster, cheaper, and consistently agrees with human annotations, scale up" |
| intake-4003 #3 | CONFIRMED | LLM-as-judge: "Challenges : Position bias (response order), verbosity bias (preferring longer responses)" |
| intake-4003 #4 | CONFIRMED | Single-agent: "Tool selection : Evaluations that test whether the agent is able to select the correct tool to use." |
| intake-4003 #5 | CONFIRMED | Multi-agent: "The decision to use a multi-agent architecture should be driven by your evals." |
| intake-4004 #0 | CONFIRMED | Intro: "Use traces to diagnose failures in individual runs. Turn those failures into repeatable tests so you can detect regressions" |
| intake-4004 #1 | CONFIRMED | Build a repeatable evaluation: "Define checks for the final response and for important intermediate actions, such as a tool call or handoff." |
| intake-4004 #2 | CONFIRMED | Build a repeatable evaluation: "Run the same cases before and after a change. Inspect the traces for regressions to identify which step needs attention." |
| intake-4005 #0 | CONFIRMED | Intro: "an eval is: a prompt → a captured run (trace + artifacts) → a small set of checks → a score you can compare over time." |
| intake-4005 #1 | CONFIRMED | S1 Define success: "Outcome goals: Did the task complete? Does the app run? Process goals: Did Codex invoke the skill" |
| intake-4005 #2 | CONFIRMED | S4: "For a single skill, a small set of 10–20 prompts is enough to surface regressions and confirm improvements early." |
| intake-4005 #3 | CONFIRMED | S4 negative control: "Including at least one should_trigger=false case helps catch false positives" |
| intake-4005 #4 | CONFIRMED | S5 deterministic graders: "use codex exec --json so your eval harness can score what actually happened" |
| intake-4005 #5 | CONFIRMED | S6 rubric: "Codex supports this directly via --output-schema , which constrains the final response to a JSON Schema you define." |
| intake-4005 #6 | CONFIRMED | S7 thrash: "Count command_execution items in the JSONL trace to catch regressions where the agent starts looping or re-running commands." |
| intake-4005 #7 | CONFIRMED | S8: "Every manual fix is a signal. Turn it into a test so the skill keeps getting it right." |

## EPYC coverage comparison
| OpenAI practice | EPYC status |
|---|---|
| Eval-driven development, continuous eval | Covered (eval-tower-program.md EV-* tracks) |
| Human-agreement judge calibration | Covered: EV-16 judge-validity gate, EV-29/EV-30; PABAK/kappa appears once in eval-tower-program.md |
| Position bias | Covered: EVL14-JUDGE-ORDER-SWAP-AUDIT-1 |
| Verbosity bias | Not located (D08-A4) |
| Paired skill efficacy | Covered for orchestrator skills: EV-10a/c, EVL14-SKILL-AB, EVL14-SKILL-REGRESSION-GATE-1, noise-floor ratchet (ASSAY dive) |
| Tool selection / data precision | Partial: ETV-T2 trajectory checks, tools_called in question_results |
| Skill-invocation trigger evals (explicit/implicit/negative) for .claude/skills | **GAP**: .claude/skills has 25 skills; tests/skills holds structural/fixture tests only (e.g. test_research_intake_*.py), none scoring activation. UFH-CLIENT-SPIKE-1 records SKILL.md adoption for third-party clients only. |
| Failure-trace to regression-case promotion | **GAP (partial)**: trace store and replay exist; no promotion pipeline located |
| Efficiency (command count, tokens) and repo-cleanliness checks on skill runs | GAP, low priority |

Method: grep of the three handoffs plus ls of tests/skills and .claude/skills; not an exhaustive code audit.

## Hardware applicability
Methodology only. No MI210 (gfx90a, wave64, 64 KB LDS, no FP8) or Zen 5 kernel content; nothing to compare against v13.1@b50185a54. Eval runs consume agent/CLI time, not GPU kernels.

## Tier-2b adversarial pass
All three are vendor-authored (OpenAI) docs/blog; no independent evidence or measured results. The 10-20 prompt sufficiency claim and bias mitigations are unsupported assertions. Value is as a checklist, not evidence. The best-practices page (intake-4003) mostly restates standard LLM-judge literature already ingested by EPYC. The agent-evals page is a ~150-word stub.

## Derived-Actionables Ledger
- D08-A1 (intake-4005) -> handoffs/active/eval-tower-program.md: Build a skill-trigger eval for .claude/skills (start with research-intake): CSV of id,should_trigger,prompt with explicit/implicit/contextual/negative rows, scored from captured session event traces; report false-positive and false-negative trigger rate per skill. [cheap-screen-now] — Genuine gap; offline except live agent runs (no MI210/EPYC inference needed beyond the CLI agent). First verify the Claude Code headless trace format exposes skill invocation.
- D08-A2 (intake-4005) -> handoffs/active/eval-tower-program.md: Add process/efficiency deterministic checks for skill runs: expected command order, command-count thrash ceiling, token budget from trace, and git-status cleanliness allowlist after the run. [monitor] — Depends on A1 trace capture; low marginal value before A1 lands.
- D08-A3 (intake-4004) -> handoffs/active/harness-program.md: Define a failure-trace to regression-case promotion step: any REPL/skill trace flagged failed gets a manual-fix record appended to a fixed regression CSV (id, source trace sha, check). [primitive-now] — Reuses existing src/trace store; transfer the pattern only after A1 shows the CSV format is workable.
- D08-A4 (intake-4003) -> handoffs/active/eval-tower-program.md: Add judge length/verbosity-bias control (length-matched pair audit) next to EVL14-JUDGE-ORDER-SWAP-AUDIT-1. [monitor] — Small extension of an existing audit; only if a rubric judge gates a decision.
- D08-A5 (intake-4003) -> handoffs/active/eval-tower-program.md: Re-implement generic eval-driven-development, human-agreement calibration, tool-selection/data-precision evals. [decline] — Already covered: EV-16, EV-29/EV-30, EVL14-*, EV-10a/c; PABAK/kappa agreement appears in eval-tower-program.md once; no duplicate work.
- D08-A6 (intake-4005) -> handoffs/active/eval-tower-program.md: Port the Codex-specific harness (codex exec --json, --output-schema). [decline] — Wrong CLI; the pattern, not the tooling, transfers.

## Dive-Surfaced Sources List
None: no arXiv IDs or new external URLs of value were observed beyond the three inputs (pages only link OpenAI Cookbook/Promptfoo navigation, declined).

Artifact audit: clean
