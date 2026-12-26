---
schema: epyc.brief.v1
id: INTAKE-INDEX-SHARD-1
box_text_sha: t:54d09efb5af10c42
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/engineering-hygiene-backlog.md
- epyc-root:.claude/skills/research-intake/scripts/validate_intake.py
- epyc-root:scripts/research/intake_dive_digests.py
approach: '1) Introduce a shared research-index loader helper supporting both monolithic and directory-sharded range files
  (1,000-entry chunks under research/intake_index/) so every shard stays well below 15 MB.

  2) Migrate validate_intake.py, audit_stage2_quality.py, resolve_intake_id.py, intake_dive_digests.py, and hub dashboard
  readers onto the shared loader while keeping textual anchor-mark updates scoped to the single shard owning each entry.

  3) Verify byte-for-byte logical equivalence against pre-shard YAML across all 4,831+ entries and add unit tests covering
  shard discovery, ID allocation, and write_anchor_marks.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_intake_index_sharding.py
new_tests:
- tests/test_intake_index_sharding.py
non_goals:
- Do not introduce Git LFS or rewrite historical git commits; keep plain UTF-8 YAML shards.
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/engineering-hygiene-backlog.md: ccac94e912f9c73e245484328c01bada5bd024b0
    epyc-root:.claude/skills/research-intake/scripts/validate_intake.py: 6322cc9ddb80dc09f465bd7b42c50d11858bc976
    epyc-root:scripts/research/intake_dive_digests.py: aace516841efacc26d76d6a5bf624c20bba6499f
---
