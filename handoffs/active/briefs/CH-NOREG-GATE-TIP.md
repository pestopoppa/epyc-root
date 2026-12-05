---
schema: epyc.brief.v1
id: CH-NOREG-GATE-TIP
box_text_sha: t:5e07fd90d5394671
author: wrap-up
written: '2026-12-05'
accepted: owner
where:
- epyc-root:scripts/kernel/champion.py
- epyc-root:docs/reference/kernel-manifests/README.md
approach: 'Last required gate before promotion. Run after CH-CPU-GATE-TIP on the same tip commit; any merge into the branch
  resets all gates.

  '
acceptance: python3 scripts/kernel/champion.py verify
non_goals: []
tier: local
grounded:
  at: '2026-12-05'
  blobs:
    epyc-root:scripts/kernel/champion.py: 4fe692fae00435a00db5247566ef4bd0f2599a02
    epyc-root:docs/reference/kernel-manifests/README.md: e75b2debe1737abee7bdd8bdca523e8f895cf70c
---
