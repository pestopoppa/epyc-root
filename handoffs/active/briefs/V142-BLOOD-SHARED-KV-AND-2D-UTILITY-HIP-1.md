---
schema: epyc.brief.v1
id: V142-BLOOD-SHARED-KV-AND-2D-UTILITY-HIP-1
box_text_sha: t:62fa3361741eae69
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_llmasm_mitnc.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_tundra_llmasm_mitnc.md
- epyc-inference-research:scripts/benchmark/gfx90a_kv_row_pad_128b.py@520484fcb
approach: '1) On a scratch HIP branch keeping production binaries immutable, author a wave64 multi-query attention kernel
  that loads shared prefix keys/values once per workgroup for up to eight simultaneous sessions and merges private suffix
  blocks through online softmax.

  2) Capture a rocprofv3 kernel-dispatch timeline for multi-token decode steps first; stop early if launch overhead sits below
  three percent, otherwise implement an original clean-room grid-coalescing dispatcher for stateless elementwise transforms
  while keeping stateful ops sequential.

  3) Compare eight-session decode speed and memory bandwidth utilization against standard multi-slot execution, requiring
  exact greedy token parity and clean unit validation.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v142_blood_shared_kv_2d_utility_hip.py
new_tests:
- tests/test_v142_blood_shared_kv_2d_utility_hip.py
non_goals:
- 'STRICT D1 MITNC-1.0 FIREWALL: zero code/assembly/test reuse from alesha-pro/llm.asm; never alter sealed v14.2.1 binaries.'
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 2a7b84ec9725cd34c9e15d21f46ef5424571e8ed
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_spatial_photon_blood.md: 5841723e1ef31c1d4e2862b01730fda14da19e05
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_llmasm_mitnc.md: 345dbaa82d3583d1191578f846fa45a651930f21
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_tundra_llmasm_mitnc.md: c5576b7377df6294415732b5314a45b68a176886
    epyc-inference-research:scripts/benchmark/gfx90a_kv_row_pad_128b.py@520484fcb: 12c59031c00f7cbfb25886b4781ce6ff56a5bc99
---
