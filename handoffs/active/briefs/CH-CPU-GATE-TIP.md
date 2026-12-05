---
schema: epyc.brief.v1
id: CH-CPU-GATE-TIP
box_text_sha: t:b9f387c3eb97774a
author: wrap-up
written: '2026-12-05'
accepted: owner
where:
- epyc-root:scripts/kernel/champion.py
- epyc-root:dashboard/data/champion_policy.json
approach: 'Existing cpu-gate pass is at 96dc34adc, 18 commits behind tip 9811e364a, so it does not count. Build the tip, run
  the standard CPU gate, then champion.py receipt --gate cpu-gate --status pass|fail --evidence <artifact> --commit <tip>.

  '
acceptance: python3 scripts/kernel/champion.py status
non_goals: []
tier: local
grounded:
  at: '2026-12-05'
  blobs:
    epyc-root:scripts/kernel/champion.py: 4fe692fae00435a00db5247566ef4bd0f2599a02
    epyc-root:dashboard/data/champion_policy.json: ec708ee3e7c0f6498c81a4e636f66a3e7deb77be
---
