---
schema: epyc.brief.v1
id: MEM-WEAVE-8B-RELATIONAL-REPLAY-1
box_text_sha: t:43759f81999413c6
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_weave_nc.md
approach: '1) Stage eltokh7/weave-8b-v0.1 (CC-BY-NC-4.0 explicitly cleared for our non-commercial personal research lab per
  operator 2026-12-30 ruling) on Colab S4 (or MI210) with pinned checkpoint digests and room-prompt formatting.

  2) Replay frozen top-k MemRL and SkillBank candidate sets through Weave-8B as an auxiliary set-to-graph duplicate/conflict
  adjudicator, preserving Q-values as learned utility while comparing adjudication F1 against current semantic-plus-Q selection.

  3) Measure exact room coverage, unmatched output counts, permutation/swap invariance, and directed ranking-cycle rates,
  filing a structured GO/DROP receipt in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mem_weave_8b_relational_replay.py
new_tests:
- tests/test_mem_weave_8b_relational_replay.py
non_goals:
- Offline non-commercial research replay only; never replace live MemRL Q-values without paired lift.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 1650cc38507c77f7bf510dab326b07f13fcf5161
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_weave_nc.md: ef7bb03ace01ec4aa798be8aa33980036b765363
---
