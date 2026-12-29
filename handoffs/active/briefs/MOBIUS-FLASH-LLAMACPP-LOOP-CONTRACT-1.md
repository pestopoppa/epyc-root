---
schema: epyc.brief.v1
id: MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1
box_text_sha: t:adb51ac112f74a0b
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_mobius_tala.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md
approach: '1) Specify a fail-closed GGUF metadata schema, converter contract, and graph-execution specification in epyc-inference-research
  grounded in semantic-router #10366/#10372 covering 3-block half-step recurrence, per-pass state isolation, bidirectional
  branch masks, optional LoRA adapter toggle, and zero-decode answer-code readout for gfx90a and Zen 5.

  2) Enforce strict fail-closed validation rejecting unrecognized recurrence metadata or silent unlooped model loads across
  both converter and mock runtime loaders.

  3) Add synthetic multi-pass CPU unit fixtures verifying recurrence pass ordering, state isolation, LoRA toggle invariance,
  and fail-closed rejection.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mobius_llamacpp_loop_contract.py
new_tests:
- tests/test_mobius_llamacpp_loop_contract.py
non_goals:
- Pure CPU spec/contract task (0 GPU, 0 CU); defer C++ llama.cpp implementation until MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1
  clears GO.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: 09712ab3c59933f0c0536da96b7d9e8d9e45b10f
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_mobius_tala.md: 7d405e8c82cc2da97594b6f0b609ae8e0ddc2c6e
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_mobius_contracts.md: e0150a1c667c44f581349cf274cfc3d07469e671
---
