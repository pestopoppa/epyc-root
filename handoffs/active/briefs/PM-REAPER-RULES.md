---
schema: epyc.brief.v1
id: PM-REAPER-RULES
box_text_sha: t:eeb0d4cf76e012ac
author: coordinator
written: '2026-12-07'
accepted: owner
where:
- epyc-root:scripts/coordination/rowflow/ws58-calendar-keeper-v13.sh
- epyc-root:scripts/coordination/tests/test_keeper_reap_rules_20261123.py
approach: 'Build a deterministic offline fixture simulating LIVE-but-idle-7d vs KEEP-marked and FILED/STALE-ORPHAN directories
  against the ws58-calendar-keeper-v13.sh:126,274-280 pin/reap policy (replacing absent /mnt/raid0/llm/tmp/tmp-stale-sweep-20261123/reapsim.py)
  and verify fail-closed retention via pytest without starting or deploying the held live keeper.

  '
acceptance: nice -n 19 taskset -c 20-23 pytest -p no:cacheprovider -o addopts='' --tb=short scripts/coordination/tests/test_keeper_reap_rules_20261123.py
  scripts/coordination/tests/test_keeper_reap_ws58_disk.py scripts/coordination/tests/test_keeper_reap_defer_quiet.py
non_goals:
- Do not delete live directories under /mnt/raid0/llm/tmp or deploy/start the held keeper daemon.
tier: terra
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:scripts/coordination/rowflow/ws58-calendar-keeper-v13.sh: 8d210c39f41bf0503f98a7b44bf4ce53acdad517
    epyc-root:scripts/coordination/tests/test_keeper_reap_rules_20261123.py: 7cb980d681b4d14049338472963bd18a0286379e
---
