---
schema: epyc.brief.v1
id: S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1
box_text_sha: t:e5c0181bd4197726
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_skill2env.md
approach: '1) Pull Apache-2.0 skill2env-lite from Harbor Hub and execute a 50-task stratified CPU Docker sample under Cool-48T
  affinity verifying offline Oracle=1.0 and NOP=0.0 reproduction alongside baseline Qwen4-35B-A3B pass@1.

  2) Port the model-free Oracle=1/NOP=0 acceptance validator and static test/rubric leakage detector into orchestrator synthesized-eval
  CI tests.

  3) Produce a verified single-GPU 4B LoRA FlashREINFORCE memory/CU budget report gating whether M1 should ever be un-held.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_s2e_oracle_nop_gate.py
new_tests:
- tests/unit/test_s2e_oracle_nop_gate.py
non_goals:
- Spend strictly 0.00 CU Colab during this task (RL execution stays held in M1).
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 9471cb5ffd93c1fb3f5dede002624b14597c5ae0
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_skill2env.md: 33d04f39ea1ff45fbcbccaa6cd589da59224d32b
---
