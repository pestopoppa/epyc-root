---
schema: epyc.brief.v1
id: CM-PREFIX-FREEZE-AND-AUTHORITY-AUDIT-1
box_text_sha: t:f876ac497a280637
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-orchestrator:src/context_assembly.py
- epyc-orchestrator:src/graph/compaction.py
approach: 'Audit live request assembly against volatile-prefix, history-rewrite, and tool-catalog-drift checks; add authentic
  untrusted-tool conflict fixtures to the pinned-governance compaction test suite without copying any CC-BY 3.0 mcode-stack
  assets.

  '
acceptance: Prefix-stability audit receipt + targeted pytest + ruff PASS with zero mid-window mutation and zero CC-BY imports.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-orchestrator:src/context_assembly.py: cc4a34df5bc4dc2e867c368431458c063a9c082a
    epyc-orchestrator:src/graph/compaction.py: 2041bbd81f3f961e14bba5d0df997a16f7c7cd7d
---
