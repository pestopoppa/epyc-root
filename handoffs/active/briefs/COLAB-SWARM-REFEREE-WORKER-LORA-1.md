---
schema: epyc.brief.v1
id: COLAB-SWARM-REFEREE-WORKER-LORA-1
box_text_sha: t:011ee6c5764186a7
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:handoffs/active/harness-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_envs.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md
approach: '1) Wait for P8 external hidden-state MCP referee wiring to land, then package deterministic multi-agent problem
  episodes where candidate workers emit concise profiling traces and failed-hypothesis messages scored solely by the isolated
  referee.

  2) Train a compact uniform rank-16 Qwen adapter on Colab S4 using our winning SDPO lambda-1 recipe, P12 retention guards,
  and 20/10 Drive resume smoke under a four-to-six GPU-hour budget.

  3) Export a SHA-256-verified GGUF adapter and evaluate locally against untrained explorers at matched WeightedTokenLedger
  budgets tracking solve rate, chatter overhead, KLD, and decode speed.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_swarm_referee_worker_lora.py
new_tests:
- tests/test_colab_swarm_referee_worker_lora.py
non_goals:
- Sequenced behind P8 MCP referee; off-host Colab S4 training only; zero Gemma.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: a3b7043ea374455357286fc6ecb91123dd1e72a5
    epyc-root:handoffs/active/harness-program.md: 93bc12aa010940d2b3571e8090b100e69a9d8f48
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_neuralswarms_envs.md: ddbea72a31c80afc47b51ca19ddd478c923f425c
    epyc-root:research/deep-dives/intake-20270101-jan01/w1_swarms_hermes_ext.md: 1e2ac9c97c491548c314dd8c0849f8843991c083
---
