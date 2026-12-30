---
schema: epyc.brief.v1
id: EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1
box_text_sha: t:6e7491115d130b58
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/model-evaluation-queue.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md
approach: '1) Pin Gemma base checkpoint hashes, tokenizer/chat template, and Apache-2.0 SelfForge-12B-Dense Gen-8.2 attention
  LoRA digests, verify PEFT/GGUF adapter-load and adapter-bypass conformance, and run an isolated patch-and-test coding worker
  comparison against live :8070/:8083 on frozen prompt slices.

  2) Implement a lightweight CPU geometric-decomposition reference computing centered sentence-chain principal mass, leading
  spectral gap, residual spectral entropy, and local orthogonal displacement across pooled-sentence and final-token views
  on existing ESC/PreCogKV traces.

  3) File paired SelfForge-12B transfer and CPU geometric-decomposition receipts in epyc-inference-research.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_eval_selfforge12b_latent_geom_probe.py
new_tests:
- tests/test_eval_selfforge12b_latent_geom_probe.py
non_goals:
- Bounded local screen only; never alter live :8070/:8083 production roles.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/model-evaluation-queue.md: ee3150cb5027d38c35c2112f52d159e2511b203f
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md: e95aa5264725b4c825e1055bf4a911fd984c03aa
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_geom_decomp.md: 5935370ba7945ba190d0a99cf3e97ff53b98a616
---
