---
schema: epyc.brief.v1
id: UFH-TAIL-SPILL-AND-FAILCLOSED-GATE-1
box_text_sha: t:e684a4dcee5705e3
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-orchestrator:src/tool_policy.py
- epyc-orchestrator:src/session/side_effect_journal.py
- epyc-orchestrator:src/tool_output/compress.py
approach: 'Step 1: Add a bounded shell-output handler in compress.py that retains the trailing byte window while writing full
  stdout/stderr to a temp spill file whose path is surfaced to the agent. Step 2: Inspect tool_policy.py and session/side_effect_journal.py
  error paths to ensure any I/O failure while persisting a decision record aborts tool execution rather than failing open.
  Step 3: Enforce monotonic deny-only policy narrowing whenever spawning child agents.

  '
acceptance: Targeted pytest + ruff clean on tail-spill truncation tests, fail-closed journal/policy write-error refusal tests,
  and monotonic child-policy inheritance tests in epyc-orchestrator.
new_tests:
- Targeted pytest + ruff covering tail-retention spill files, forced journal write-error refusal, and child-policy tightening.
non_goals:
- Do not rewrite the harness in Rust, do not adopt Podman sandboxing, and do not cite unverified intake-3944 PDF numbers.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-orchestrator:src/tool_policy.py: c7c5462ed97e837f41246a37111025043de76253
    epyc-orchestrator:src/session/side_effect_journal.py: 4e7116210d183380c89215fd1a97a1a504cd5d2d
    epyc-orchestrator:src/tool_output/compress.py: 4743d237a9cb8c8b7c73bfef5925f12ea7c2cae2
---
