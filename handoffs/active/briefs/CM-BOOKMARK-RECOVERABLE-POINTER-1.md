---
schema: epyc.brief.v1
id: CM-BOOKMARK-RECOVERABLE-POINTER-1
box_text_sha: t:8f04bfa579ecfcc3
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-orchestrator:src/context_compression.py
- epyc-orchestrator:src/context_manager.py
- epyc-root:research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md
approach: 'Implement a deterministic replay harness over frozen multi-turn tool trajectories comparing current lossy/spill
  compaction against typed pointer placeholders with one-call restoration, explicitly accounting for server KV prefix invalidation.

  '
acceptance: Offline trajectory replay JSON receipt compares incumbent CM-COMPACT/REPL spill vs typed recoverable bookmarks
  on accuracy, recovery fidelity, prefix-cache hit delta, and token/wall cost with GO/DROP verdict.
non_goals:
- Do not flip default production compaction flags before held-out replay clears GO.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-orchestrator:src/context_compression.py: 323a8b8920213929feea749afbdbe4f84c23ed3c
    epyc-orchestrator:src/context_manager.py: 2e7407f8653c60e4dc8cb1dd17a3a44908443306
    epyc-root:research/deep-dives/intake-20261209-dec9/d07-context-bookmarking-flashmem-qcfuse.md: a3932047445011b75c7a16504c3095b2564413ec
---
