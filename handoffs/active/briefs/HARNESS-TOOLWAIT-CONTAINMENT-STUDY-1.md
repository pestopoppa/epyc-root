---
schema: epyc.brief.v1
id: HARNESS-TOOLWAIT-CONTAINMENT-STUDY-1
box_text_sha: t:ecba4bbae440cd24
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-orchestrator:src/trace/store.py
- epyc-orchestrator:src/registry/tool_registry.py
- epyc-orchestrator:src/trace/replay/driver.py
approach: 'Query retained orchestrator/AutoPilot trace logs offline using the existing SideEffect.READ_ONLY registry metadata
  to measure real Amdahl tool-wait share and read-only containment/prefetch hit rates before writing a single line of runtime
  tool-speculation code.

  '
acceptance: Offline replay JSON (complete denominator across retained orchestrator/AutoPilot episodes) reports exact tool-wait
  share %, READ_ONLY containment hit rate %, and projected shared-MI210 decode cost, with explicit GO/NO-GO gate verdicts
  for M5 containment cache and SPORK/Speculative-Actions.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-orchestrator:src/trace/store.py: 5ac26c2bdc39027e416efd513b5aaa6311d00dd9
    epyc-orchestrator:src/registry/tool_registry.py: 378e4ec06ba992bb803430df3afa22ed3372b7b6
    epyc-orchestrator:src/trace/replay/driver.py: 174440d9170746ba6902a2a4b37a5fe2c5add724
---
