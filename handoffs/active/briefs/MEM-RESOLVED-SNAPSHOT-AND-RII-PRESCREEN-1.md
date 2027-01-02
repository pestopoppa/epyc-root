---
schema: epyc.brief.v1
id: MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1
box_text_sha: t:2cf74ca8b415c982
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_rii.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_rii_code.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_rii_2609.md
- epyc-orchestrator:src/graph/session_log.py
approach: '1) Inject deterministic resolved-state supersession snapshots into session log and Interax handoffs alongside operational-history
  overwrite fixtures validating 100% updated-fact adherence.

  2) Add a label-free user-vs-assistant surprisal-gap (>0.5 nats/tok) prescreen and offline MIT dense/sparse CPU oracle into
  our KV control harness.

  3) Verify snapshot resolution and prescreen thresholds under targeted pytest suites.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mem_resolved_snapshot_rii_prescreen.py
new_tests:
- tests/test_mem_resolved_snapshot_rii_prescreen.py
non_goals:
- Explicitly decline attention-suppression RII for Interax mid-flight redirects; zero GPU usage.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 47d5f4ad33dfbbf26d8675e1716ca5c968bd94cc
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_rii.md: 52d6478c06ba2e4650a58584ea19ca4fbfb561eb
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_rii_code.md: 2e3145b8beafc876af2621a48bcfe076e2ca4690
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_rii_2609.md: 573e1e75694b06d0a5038b4cbd2cf8d3b733367e
    epyc-orchestrator:src/graph/session_log.py: 5a7b2a221d7a8372f57af33ef0b2bc78063461f7
---
