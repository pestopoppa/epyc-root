---
schema: epyc.brief.v1
id: KV-BLOOD-SHARED-PREFIX-AND-HYBRID-CKPT-SPEC-1
box_text_sha: t:9ea14b72269162f0
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_llmasm_mitnc.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_tundra_llmasm_mitnc.md
- epyc-orchestrator:src/routing/dfly21_shared_kv_spec.py@ecc70ee5e
approach: '1) Author an original serialization schema and atomic restart-manifest specification covering recurrent convolution
  buffers, sparse-attention indices, per-layer embedding rings, and cryptographic model/tokenizer identity bindings, ensuring
  clean-room independence from non-commercial third-party assembly codebases.

  2) Build a host AVX-512 batched-query attention prototype that amortizes shared system-prompt cache and weight loads across
  up to eight concurrent sessions before combining per-session suffixes via numerically stable streaming softmax.

  3) Write deterministic mock-server replay benchmarks isolating HTTP serialization overhead from compute time, plus unit
  tests verifying truncated-file rejection, ABI mismatch invalidation, and exact greedy decode equivalence.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_blood_shared_prefix_hybrid_ckpt.py
new_tests:
- tests/test_kv_blood_shared_prefix_hybrid_ckpt.py
non_goals:
- 'STRICT D1 MITNC-1.0 FIREWALL: zero code, assembly, or test reuse from alesha-pro/llm.asm.'
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: edc62defab6f12b608906c8acd722fcd5500b010
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md: 5841723e1ef31c1d4e2862b01730fda14da19e05
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_llmasm_mitnc.md: 345dbaa82d3583d1191578f846fa45a651930f21
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_tundra_llmasm_mitnc.md: c5576b7377df6294415732b5314a45b68a176886
    epyc-orchestrator:src/routing/dfly21_shared_kv_spec.py@ecc70ee5e: 7415ccf645ed17775fe675d5e0da8c66ef0e78bb
---
