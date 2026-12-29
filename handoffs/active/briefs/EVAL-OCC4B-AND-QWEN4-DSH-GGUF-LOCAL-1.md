---
schema: epyc.brief.v1
id: EVAL-OCC4B-AND-QWEN4-DSH-GGUF-LOCAL-1
box_text_sha: t:93d7738d9c885d7f
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/context-and-token-economy.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_occ_4b.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md
- epyc-orchestrator:src/routing/effort_controller.py@ecc70ee5e
approach: '1) Pull the released Apache-licensed 4B navigation checkpoints and evaluate 4-bit versus 8-bit quantized variants
  locally against our incumbent 4B worker across development and held-out trace-retrieval prompts, verifying strict tool-call
  JSON conformance.

  2) Run an isolated local A/B comparing the released harness-adapted 35B MoE GGUF against stock weights across three reasoning-effort
  settings and three token budgets, computing both all-attempt and common-success token efficiency.

  3) Emit paired accuracy, schema-validity, token-economy, and throughput tables governing role promotion without triggering
  any local reinforcement-learning runs.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_eval_occ4b_qwen4_dsh_local.py
new_tests:
- tests/test_eval_occ4b_qwen4_dsh_local.py
non_goals:
- 0.00 CU Colab; do not launch own-harness GRPO/RL training (blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO).
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/context-and-token-economy.md: d25f83b47265228eafe864dc02b4e873c96bedae
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_occ_4b.md: 1a2a6ff64d58eb967dd0af19576ed0acea93fdc6
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_tilda_qwen4dsh.md: 1d38f95103bc8bce754732c3266243e9f941f178
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_torchspec_dsh_skills.md: 99680a7ba721a66a9576d5ee9b8c5d220e737428
    epyc-orchestrator:src/routing/effort_controller.py@ecc70ee5e: fefc9ca9b15e21d59f4c58c2283e9337dd2fe0b3
---
