---
schema: epyc.brief.v1
id: S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1
box_text_sha: t:b4c03cb301522280
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_forecast_stablereinf.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_neuroevo_rlvr.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_selfforge_tinker.md
approach: '1) Modify the off-policy reinforcement-learning objective in epyc-inference-research to expose four configurable
  clipping strategies (hard drop, symmetric upper bound, mild attenuation, and advantage-entropy sign-conditioned truncation)
  backed by per-batch counters tracking discarded positive trajectories, plus sequence-bound cryptographic logprob digests,
  KL divergence penalties, and proper-scoring calibration mixes with strict temporal cutoffs.

  2) Author two standalone post-checkpoint verification utilities: an unbiased multi-sample estimator quantifying base-versus-tuned
  frontier shifts up to sixty-four draws per prompt, and a factual-retention evaluator stratifying entity recall across five
  popularity quintiles alongside distribution-sharpening metrics.

  3) Update the evolution-strategy configuration template to sweep three perturbation-scale multipliers on a held-out split
  with automatic abort on collapsed reward spread, implement a host-side random-noise adapter stability check, and validate
  every module through deterministic synthetic fixtures.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_s4_rl_stability_tam_passk64_tail_gates.py
new_tests:
- tests/test_s4_rl_stability_tam_passk64_tail_gates.py
non_goals:
- Zero Colab CU inside this code+audit-gate bundle; unblocks safe Wave-C2 RL training immediately.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 3f7f0b8fe40d7b0c63501bca516af39569bb6705
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_forecast_stablereinf.md: 259501c0a1fb69e319bd4048eca523c091223b56
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_rl_neuroevo_rlvr.md: 9411c1ea718eacc5ed702b90d4352bdd44599dea
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_selfforge_tinker.md: db6e4a64e3640047360b051cdc9f0b66f7bbbddb
---
