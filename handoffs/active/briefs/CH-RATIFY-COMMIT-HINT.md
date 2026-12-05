---
schema: epyc.brief.v1
id: CH-RATIFY-COMMIT-HINT
box_text_sha: t:ddb2db30d24b6a28
author: wrap-up
written: '2026-12-05'
accepted: owner
where:
- epyc-root:scripts/operator/lib/ratify_receipt.sh
- epyc-root:scripts/operator/ratify_20261204_champion_branch_rule.sh
approach: 'The champion-branch ratifier printed a commit command listing its own already-committed script, so commit_paths.py
  refused the whole commit (2026-12-05). Add a helper in lib/ratify_receipt.sh that drops paths unchanged versus HEAD (git
  diff --quiet HEAD -- p, and not untracked), and use it when printing the commit hint.

  '
acceptance: grep -q ratify_changed_paths scripts/operator/lib/ratify_receipt.sh
non_goals: []
tier: local
grounded:
  at: '2026-12-05'
  blobs:
    epyc-root:scripts/operator/lib/ratify_receipt.sh: deabfe9883abb6853c8c8561dd805ff7e5da5e8e
    epyc-root:scripts/operator/ratify_20261204_champion_branch_rule.sh: 39fc64a6ad6ad074db47f4cb9edfe07dc49860d2
---
