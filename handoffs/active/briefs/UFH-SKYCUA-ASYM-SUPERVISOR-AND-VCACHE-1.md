---
schema: epyc.brief.v1
id: UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1
box_text_sha: t:2f7650d3b82d1b03
author: intake
written: '2027-01-02'
accepted: owner
where:
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w0_skycua.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md
- epyc-root:research/deep-dives/intake-20270102-jan02/w2_skycua_fast.md
approach: '1) Build a deterministic fast-policy escalation gate combining top-2 probability margin, normalized action/spatial
  entropy, and step-stall counters.

  2) Implement the asymmetric background supervisor controller supporting at-most-one concurrent review, bounded 8-step takeover
  after 6 consecutive interventions, and a blocking completion verifier.

  3) Add a pixel-SHA-256 plus encoder-version visual feature LRU cache with fast/native/dual timing metrics and full state-machine
  unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ufh_skycua_asym_supervisor_vcache.py
new_tests:
- tests/test_ufh_skycua_asym_supervisor_vcache.py
non_goals:
- Zero Colab CU or GPU inference; offline orchestrator state-machine and cache tests only.
tier: sol
grounded:
  at: '2027-01-02'
  blobs:
    epyc-root:handoffs/active/harness-program.md: d8b89444bc288001a5466138e95743fb8a99c3da
    epyc-root:research/deep-dives/intake-20270102-jan02/w0_skycua.md: c9557cb24ef6a2bd9f91ac31261aacc847ef1af9
    epyc-root:research/deep-dives/intake-20270102-jan02/w1_skycua_code.md: 29d328065c9e5c7ad9d1b58eaf25660e4d971982
    epyc-root:research/deep-dives/intake-20270102-jan02/w2_skycua_fast.md: 8c49aa5e708900014555caf317cbec1509eeef98
---
