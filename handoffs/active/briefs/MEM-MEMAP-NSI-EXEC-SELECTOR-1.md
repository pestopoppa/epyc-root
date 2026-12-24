---
schema: epyc.brief.v1
id: MEM-MEMAP-NSI-EXEC-SELECTOR-1
box_text_sha: t:4d6afe900a3a72e6
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-orchestrator:orchestration/repl_memory/swm_lite.py@c7e062aff
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py@c7e062aff
- epyc-orchestrator:orchestration/repl_memory/muse_engram_cmd_recall.py@c7e062aff
- epyc-root:research/deep-dives/intake-20261224-dec24/w0h.md
approach: '1) Build an opt-in host-side executable action controller over our shipped world-model and command-recall modules
  using a five-stage pipeline (propose, score, ground, verify, log) that checks per-candidate applicability, retrieves analogous
  structures, and records rejected options cleanly in Python. 2) Add typed workflow-graph parsing and empirical action-trace
  consistency gates before merging learned rules. 3) Benchmark offline with synthetic distractor-crowding tests and a five-policy
  replay over archived sessions confirming zero regression when disabled.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_memap_nsi_exec_selector.py
new_tests:
- tests/unit/test_memap_nsi_exec_selector.py
non_goals:
- Do not mutate live production routing or depend on skeleton-only upstream MemAP-code stubs.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-orchestrator:orchestration/repl_memory/swm_lite.py@c7e062aff: 9fcc11a42c01975c7c4e4bf336ac82381ffa8dd5
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py@c7e062aff: 3b54c91bb7aeb300053e5436f93b79d27c086d3d
    epyc-orchestrator:orchestration/repl_memory/muse_engram_cmd_recall.py@c7e062aff: 68214295fbee7e458077be744e00c5810a9d183e
    epyc-root:research/deep-dives/intake-20261224-dec24/w0h.md: a2b35c96bba91b0cb0cda60ea4b289fac1191baa
---
