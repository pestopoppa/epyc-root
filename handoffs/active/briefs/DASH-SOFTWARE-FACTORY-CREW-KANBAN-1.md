---
schema: epyc.brief.v1
id: DASH-SOFTWARE-FACTORY-CREW-KANBAN-1
box_text_sha: t:3f49b5a2d2930a1c
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/user-facing-harness-index.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md
- epyc-root:dashboard/server.py
approach: '1) Build a read-only server adapter and static view composing existing bus, queue, handoff-board, pipeline, and
  git-timeline endpoints into four status columns (Todo, Working, Ready, Shipped) with freshness envelopes.

  2) Render a 16-slot agent crew grid showing live card-ID badges, active phase progress indicators, Ready test/diff badges
  linking read-only to the operator token queue, and an agent-versus-operator cards-moved chart.

  3) Add dashboard unit tests verifying schema rendering, empty/stale fallback states, and zero newly added mutating HTTP
  endpoints.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short dashboard/tests/test_crew_kanban.py
new_tests:
- dashboard/tests/test_crew_kanban.py
non_goals:
- Do not add any mutating POST/PUT/DELETE approval endpoints to the read-only :8100 hub server.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/user-facing-harness-index.md: 2cdd20d19cacf810a01c6f1019fc1a988554a556
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_tailscale_mem_kanban.md: 319b40318ac6f65922601798c75eba4b10379b68
    epyc-root:dashboard/server.py: e0147d709152e8862e644d85905c007b0312316b
---
