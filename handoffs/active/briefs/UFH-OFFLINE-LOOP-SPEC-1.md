---
schema: epyc.brief.v1
id: UFH-OFFLINE-LOOP-SPEC-1
box_text_sha: t:a5cb70891a6e8427
author: planning
written: '2026-12-02'
accepted: owner
where:
- epyc-root:docs/design/unified-harnessing-roadmap-20261202.md
- epyc-orchestrator:src/harness_loop/editor.py
- epyc-orchestrator:src/harness_loop/interfaces.py
approach: 'Read src/harness_loop/interfaces.py, editor.py, driver.py, and transport.py to map exact extension seams without
  breaking HIL-1 orchestrator boundaries. Document in docs/design/ufh-cloud-offline-refinement-loop-20261202.md: (1) narrow
  skill/prompt allowlist vs immutable HS-7 policy forbidlist; (2) read-only SQLite ingestion from /mnt/raid0/llm/opencode-db
  and quarantine-clean benchmark sets plus Phase 2 allow_personal_traces=False scrubber gate; (3) INV/DOM proposer, KEEP_BASE
  composer, and AK-PM-18 lesson schemas; (4) sandboxed headless local A/B gate rules; and (5) sealed PR review bundle artifact
  layout.

  '
acceptance: 'Verified doc: docs/design/ufh-cloud-offline-refinement-loop-20261202.md covers mutable surface allowlist and
  forbidlist, two-phase privacy contract, INV/DOM + KEEP_BASE + NO_ENTRY schemas, local A/B gate rules, and human-review PR
  bundle format.'
non_goals:
- Do not adopt or execute google-research/harness2 or authorize auto-merging of cloud-proposed diffs.
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-root:docs/design/unified-harnessing-roadmap-20261202.md: 7b0857d5ef51d5e8f67e0c7317b119f7a227ecce
    epyc-orchestrator:src/harness_loop/editor.py: 829dd215c67c464cf0606f31610018eb514a6155
    epyc-orchestrator:src/harness_loop/interfaces.py: c40bc0f40befc314719261f792e418cafa6a1804
---
