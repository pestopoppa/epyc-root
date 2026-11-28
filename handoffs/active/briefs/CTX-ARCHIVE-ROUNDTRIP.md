---
schema: epyc.brief.v1
id: CTX-ARCHIVE-ROUNDTRIP
box_text_sha: t:7ece9e766feb960e
author: intake
written: '2026-11-28'
accepted: auto
where:
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3041.md
- epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3049.md
- epyc-orchestrator:src/graph/compaction.py@59a1d469
approach: 'Root 1f30474ac. epyc-orchestrator 59a1d469 src/graph/compaction.py::_maybe_compact_context; existing NOOA record
  and pinned EventManager.collapse. Replay range collapse and tagged original-event retrieval against the incumbent compactor
  on frozen tool-use histories, measuring evidence recovery, task correctness and total tokens.

  The current index-summary flow and W66 stable-prefix preservation do not measure replacing a selected event range and retrieving
  original evidence under a fixed token budget.

  Use immutable same-input histories, held-out sessions, 80%-style matched-budget baseline plus no-collapse where feasible.
  Exercise overlap, nesting, repeated range, missing IDs and abstention. Maintain format and tool-state checks, successful
  artifacts, all invalid/censored/failed runs, compactor compute and model call count; early failure cannot count as savings.
  Bind authorization separately before live activation.

  '
acceptance: CTX-ARCHIVE-ROUNDTRIP.json contains the pinned incumbent, inputs, per-item outcomes, missing cases and disposition
  under the acceptance conditions above.
non_goals: []
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3041.md: 967764ef7a1980ea0adcac87be6ab9419f549286
    epyc-root:research/deep-dives/intake-nov28-gdn-serving/intake-3049.md: 213fc4f491737c459c639bca280a4ff4c0948abe
    epyc-orchestrator:src/graph/compaction.py@59a1d469: ccecf4da2a308dadd6ec5dd262135dff40bb0bd4
---
