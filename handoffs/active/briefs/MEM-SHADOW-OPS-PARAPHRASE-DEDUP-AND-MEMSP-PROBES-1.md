---
schema: epyc.brief.v1
id: MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1
box_text_sha: t:25c5a05282208ab4
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_hindsight_rulings.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_dreaming_selfplay.md
approach: '1) Add shadow-only EXTEND, multi-parent DERIVE, and optional forget_after operations to epyc-orchestrator MemoryEngine
  without mutating live stores, paired with a Learner-1 corruption perturbation gate requiring drop/invent/swap-people/hedge
  perturbations to score strictly below reference.

  2) Build an N=30 simulated daily paraphrase-restatement dedup harness over ScopedSlotLineageStore.observe with a compatible()
  callback tuned for DS41F-1214 and Qwen4-35B-A3B extraction patterns.

  3) Port Apache-2.0 Memory Self-Play Eq.-6 debiased between-branch variance d(q) and blind-reader recall-probe verification
  (correctness, uniqueness, list-item support) over EO session_log segments and verify via pytest and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_mem_shadow_ops_paraphrase_memsp_probes.py
new_tests:
- tests/unit/test_mem_shadow_ops_paraphrase_memsp_probes.py
non_goals:
- Shadow/offline pure-CPU verification only; zero live memory-store mutations.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 1650cc38507c77f7bf510dab326b07f13fcf5161
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_hindsight_rulings.md: 246e99bcd0faa473e666150bb66983aaf3cf2c99
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_memory_dreaming_selfplay.md: 471bef5f6bf9bac87d3902935b1e048905b4a5ea
---
