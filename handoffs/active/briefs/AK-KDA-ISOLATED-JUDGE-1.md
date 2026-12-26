---
schema: epyc.brief.v1
id: AK-KDA-ISOLATED-JUDGE-1
box_text_sha: t:d93dae14e6eb32f3
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_kda.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md
- epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892
approach: '1) Isolate AutoKernel pass/fail evaluation inside a fresh worker process with secret-seeded inputs and hidden holdout
  shapes that candidates never observe during search.

  2) Add Stage-4 perturbed-input HIP-graph replay to reject output-caching cheats, enforce dtype-matched tolerances, and insert
  a 5-10s MI210 thermal-settle delay between candidate timings.

  3) Distill compact gfx90a/znver5 hardware-note skill sheets and verify 100% rejection on planted cached-output and hardcoded-shape
  negative canaries.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_ak_kda_isolated_judge.py
new_tests:
- tests/test_ak_kda_isolated_judge.py
non_goals:
- Do not modify live production /mnt/raid0/llm/kernels/production binaries or bypass INF-65 champion promotion.
- Do not reuse any code or scripts from alesha-pro/llm.asm (MITNC-1.0 firewall).
tier: sol
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 1013a02589b50fd60c765e01b304acc6183d16d2
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_kda.md: cfbbb190ac7f8e501441f4f04e9d3dff2f1dd6a0
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_subcuber_kda.md: 637fd9ad2cde9d8a81fc4762860b1d95ce4cc781
    epyc-inference-research:scripts/analysis/gfx90a_hazard_gate.py@478a77892: 5f34f47b2d70fdae6ca83dd8903806e9966469e1
---
