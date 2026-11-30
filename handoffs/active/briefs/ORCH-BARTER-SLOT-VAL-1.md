---
schema: epyc.brief.v1
id: ORCH-BARTER-SLOT-VAL-1
box_text_sha: t:31ea8667219fd07c
author: intake
written: '2026-11-30'
accepted: owner
where:
- epyc-orchestrator:src/features.py
- epyc-orchestrator:src/prefix_cache.py
- epyc-orchestrator:orchestration/model_registry.yaml
- epyc-root:research/deep-dives/intake-nov30-mega-batch/specdec-hybrid-state-and-serving.md
approach: 'Add a default-False feature flag in src/features.py guarding a <50 us whole-slot joint (ready, victim)

  recovery-unit valuation heuristic in PrefixRouter inspired by Barter. Preserve <1 s short-wait TTL hold

  and forbid arbitrary GDN suffix truncation; validate with offline tool-interleaved trace replay.

  '
acceptance: Default-False feature flag and unit tests pass, scheduler decision latency <= 50 us, and offline replay reports
  P90 JCT and short-wait mean JCT vs LRU/TTL.
non_goals:
- Do not enable the flag by default or run live server inference.
tier: local
grounded:
  at: '2026-11-30'
  blobs:
    epyc-orchestrator:src/features.py: 6d23ada2011711ec6bc2659fe01af3eaa4759613
    epyc-orchestrator:src/prefix_cache.py: b78a2259242c1a0581bebbb9715e6b5905598b92
    epyc-orchestrator:orchestration/model_registry.yaml: 67ce9849e5f1c21b84796aa186a29395acc56868
    epyc-root:research/deep-dives/intake-nov30-mega-batch/specdec-hybrid-state-and-serving.md: bf7866ad9ff1fc7853a76e2de6e668765e36f83d
---
