---
schema: epyc.brief.v1
id: MHS-13-IMPL-1
box_text_sha: t:b74464e35b8bd16a
author: planning
written: '2026-12-02'
accepted: owner
where:
- epyc-orchestrator:scripts/autopilot/species/prompt_forge.py
- epyc-orchestrator:src/autopilot_core/mutation_guards.py
- epyc-orchestrator:src/autopilot_core/known_null_corpus.py
approach: 'First inspect _build_mutation_prompt and _build_code_mutation_prompt in prompt_forge.py and strip failure presuppositions
  so zero-failure traces allow clean abstention. Second add a scoped-proposer module implementing INV (process-only) and DOM
  (domain-only) prompt builders fed with render_for_prompt(include_scores=False), followed by a composer parser enforcing
  MERGE/ADOPT_INV/ADOPT_DOM/KEEP_BASE with kept/revised/dropped evidence lines and 1-retry-then-inherit fallback. Third wire
  structural pre-flight validation (brace/trigger/script-ref checks) delegating safety/leakage exclusively to src/autopilot_core/mutation_guards.py
  and stamping valid outputs with CodeMutation.screen_stamp behind AUTOPILOT_PROMPTFORGE_SCOPED_COMPOSER=0.

  '
acceptance: 'Verified unit tests: byte-identical flag-off behavior, deterministic KEEP_BASE on zero-failure known_null_corpus
  fixtures, valid MERGE with decision lines on dual-lens fixtures, retry-once-then-inherit on malformed output, and fail-closed
  MHS-3/MHS-8 rejection.'
non_goals:
- Do not launch the AutoPilot daemon or modify live mutation thresholds while autopilot-loop-hold stays active.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:scripts/autopilot/species/prompt_forge.py: 5dc5c01247f1bbffeaa81e82077dffcfdfc0854b
    epyc-orchestrator:src/autopilot_core/mutation_guards.py: c94bcc26d8f0eb620256c787819314ca5c4d5a0d
    epyc-orchestrator:src/autopilot_core/known_null_corpus.py: c6115698410ea735da49dff79b02b4eaabd15989
---
