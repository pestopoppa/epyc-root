---
schema: epyc.brief.v1
id: NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1
box_text_sha: t:b547e3f8ee9d7a9d
author: intake
written: '2026-12-24'
accepted: owner
where:
- epyc-root:handoffs/active/numa-placement-and-contention.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w0d.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w1e.md
- epyc-root:research/deep-dives/intake-20261224-dec24/w2a.md
approach: '1) Build AMDResearch/AMD-DMA-Latte for gfx90a and run p2p sDMA latency phase breakdowns (control, schedule, copy,
  sync) across our 2x MI210 PCIe Gen4 pair and host-pinned buffers. 2) Compare Push vs Pull transfers and back-to-back SDMA
  copy batching against ggml_backend_cuda_cpy_tensor_async and CU gather under concurrent compute load. 3) Map PCIe root-complex
  / NPS4 locality and physical SDMA queue serialization limits into a machine-readable JSON receipt extending HIP-AR-SDMA-AND-LAYOUT-PROXY-1.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_numa_mi210_sdma_latte.py
new_tests:
- tests/test_numa_mi210_sdma_latte.py
non_goals:
- Do not test MI300X CPX/xGMI multi-XCD topologies (monitored in M6) or interrupt active live MI210 serving windows.
tier: luna
grounded:
  at: '2026-12-24'
  blobs:
    epyc-root:handoffs/active/numa-placement-and-contention.md: af29126532f40a102aee5ea5463f22d51447523e
    epyc-root:research/deep-dives/intake-20261224-dec24/w0d.md: 78fd15c3d948eadb52319d7f9cee3d0306414bb5
    epyc-root:research/deep-dives/intake-20261224-dec24/w1e.md: 4bbeed240e140f07d15883164211898c5b3ca2b6
    epyc-root:research/deep-dives/intake-20261224-dec24/w2a.md: 1c41444a136158809f08edb09924f819a503bf46
---
