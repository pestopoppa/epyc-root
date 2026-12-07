---
schema: epyc.brief.v1
id: SPEC-SUFFIX-V5-PORTABLE-ARM-1
box_text_sha: t:290935185e190b17
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-llama:common/speculative.cpp
- epyc-root:handoffs/active/speculative-decoding.md
approach: 'Write a minimal C++17 suffix-automaton/longest-suffix cursor drafter behind an opt-in draft strategy flag with
  zero CUDA dependencies, verify 100% greedy exact-match parity against unspeculated decode, and benchmark multi-turn code-edit
  sessions on both devices separately against incumbent prompt-lookup and built-in MTP.

  '
acceptance: Paired JSON receipt on MI210 and Zen 5 reports acceptance rate, net tok/s, greedy exact-match rate, and wall-time
  vs incumbent prompt-lookup and MTP on held-out agentic edits with GO/DROP decision (>= 5% net tok/s win to integrate).
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-llama:common/speculative.cpp: 3c2aadda3c2c04936dc01af38dc7a7629aa97eb9
    epyc-root:handoffs/active/speculative-decoding.md: d1f2c706e5612ec35e53a52b1c07d67f0ac120b6
---
