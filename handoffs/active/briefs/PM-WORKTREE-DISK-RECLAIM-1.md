---
schema: epyc.brief.v1
id: PM-WORKTREE-DISK-RECLAIM-1
box_text_sha: t:3b5e45bfd670cdbf
author: intake
written: '2026-12-01'
accepted: auto
where:
- epyc-root:handoffs/active/coordination-and-churn-pipeline.md
approach: 'Execute a verified dry-run-first git worktree remove sweep over merged, clean worktrees and stale orphaned build
  trees instead of deploying reflink tooling on ext4.

  '
acceptance: Audit manifest JSON lists every candidate with merge-check/dirty-check status, post-cleanup df -h /mnt/raid0/llm
  confirms >=100 GiB reclaimed (<=90% used) with zero force-removals and zero unmerged commits lost.
non_goals: []
tier: local
grounded:
  at: '2026-12-01'
  blobs:
    epyc-root:handoffs/active/coordination-and-churn-pipeline.md: 9c857e8953693b08e599eb8c30d725d791ecd27f
---
