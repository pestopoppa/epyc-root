---
schema: epyc.brief.v1
id: LOOP-41
box_text_sha: 0725a540d787d81e
author: backfill
written: '2026-11-20'
accepted: owner
where:
- epyc-root:scripts/system/worktree_gate.py
- epyc-root:scripts/system/worktree_reaper.py
approach: 'Re-run worktree_gate.py after the blocked worktrees age out (about 2026-11-20 to 11-27) and remove only the clean+landed
  ones via the reaper, ledger WORKTREE-WRAP-20261030.md. First step: today''s gate run and a table of which of ~67 are now
  removable. No force removal.

  '
acceptance: grep -q 'LOOP-41.*removed' handoffs/active/engineering-hygiene-backlog.md
non_goals:
- never git worktree remove --force
- no removal of dirty or unlanded trees
tier: local
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:scripts/system/worktree_gate.py: 575b2090822dbb4ace4bd924e9f790c34c16bca3
    epyc-root:scripts/system/worktree_reaper.py: e37d346f6cb945098016d2546b061a5ecb1fd4bf
---
