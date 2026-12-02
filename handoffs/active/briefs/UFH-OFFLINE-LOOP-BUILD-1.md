---
schema: epyc.brief.v1
id: UFH-OFFLINE-LOOP-BUILD-1
box_text_sha: t:35d744122177332b
author: planning
written: '2026-12-02'
accepted: owner
where:
- epyc-orchestrator:src/harness_loop/editor.py
- epyc-orchestrator:src/harness_loop/interfaces.py
- epyc-orchestrator:src/harness_loop/driver.py
approach: 'Implement four cohesive modules reusing existing src/harness_loop/ primitives: (1) opencode_trace_adapter.py opening
  opencode-db SQLite files strictly via URI ?mode=ro plus benchmark JSONL with allow_personal_traces=False enforcement and
  TripwireTripped scanning; (2) scoped_composer.py wrapping ReferenceEditorProposer with INV/DOM prompts, KEEP_BASE decision-line
  parsing, cost caps, and 1-retry fallback; (3) explicit UFH_SKILL and UFH_PROMPT_ADDENDUM allowlist validation in interfaces.py
  keeping AGENTS.md/CLAUDE.md/hooks denied; and (4) CLI scripts/harness/ufh_offline_refine.py supporting --dry-run review-bundle
  output and refusing live runs without WINDOW_CONFIRMED=1 and egress clearance.

  '
acceptance: 'Verified unit tests: read-only DB extraction, decoy-canary refusal, allow_personal_traces=False fail-closed guard,
  zero-failure KEEP_BASE, policy-file refusal, and end-to-end --dry-run PR review bundle emission with mocked cloud proposer
  and mocked local A/B evaluator.'
non_goals:
- Do not run live cloud egress or live local inference without explicit WINDOW_CONFIRMED=1 and egress clearance.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/harness_loop/editor.py: 829dd215c67c464cf0606f31610018eb514a6155
    epyc-orchestrator:src/harness_loop/interfaces.py: c40bc0f40befc314719261f792e418cafa6a1804
    epyc-orchestrator:src/harness_loop/driver.py: 581ebda429e7393d4583827c76a380021b585bc1
---
