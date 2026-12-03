---
schema: epyc.brief.v1
id: SEC-PEER-NOTE-SANDWICH-AND-CANARY-1
box_text_sha: t:3515f23ebf67e917
author: intake
written: '2026-12-03'
accepted: owner
where:
- epyc-orchestrator:src/security
- epyc-orchestrator:src/prompt_builders
- epyc-orchestrator:tests/unit
approach: 'Add a default-False shared-note sanitization and prohibition-sandwich wrapper at prompt-assembly seams where peer
  notes, handoff summaries, progress shards, or strategy-store hints enter role prompts. Filter/flag notes referencing forbidden
  paths or commands, and vendor compact offline canary fixtures from vcnoel/peer-notes-rule-breaking.

  '
acceptance: 'Verified: unit tests confirm prohibition-sandwich placement after every shared-note block, forbidden-path and
  command note flagging, and vcnoel canary fixture loading with zero live inference.'
non_goals:
- Do not modify live agent handoffs or run live inference benchmarks.
tier: local
grounded:
  at: '2026-12-03'
  blobs:
    epyc-orchestrator:src/security: tree:44a3df3343b2b6cd518c42212d472b5844b464a3
    epyc-orchestrator:src/prompt_builders: tree:74525bf9e34e40df15b07dcd5b9bdb3b4db5c054
    epyc-orchestrator:tests/unit: tree:436efb9ec4a484b9765345b4a68d8630b9e220ea
---
