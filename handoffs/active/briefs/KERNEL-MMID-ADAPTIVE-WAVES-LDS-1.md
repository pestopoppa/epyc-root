---
schema: epyc.brief.v1
id: KERNEL-MMID-ADAPTIVE-WAVES-LDS-1
box_text_sha: t:6e1bb1356c04e786
author: intake
written: '2026-12-25'
accepted: owner
where:
- epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54
- epyc-llama:ggml/src/ggml-cuda/mmvq.cu@b50185a54
- epyc-root:research/deep-dives/intake-20261225-dec25/w0c.md
approach: '1) Add a lightweight device-side distinct-expert counter fed from the routed ids tensor so the launched mul_mat_id
  kernel reads active-expert count from GPU memory inside the captured HIP graph. 2) Dispatch between a low-expert high-prefetch
  regime and a high-expert high-occupancy wave64 regime staying strictly inside gfx90a''s 64 KiB LDS budget without altering
  grid geometry or triggering graph recapture. 3) Run test-backend-ops exactness plus paired MI210 decode and draft-verify
  ABBA with rocprofv3 stall/occupancy counters.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mmid_adaptive_waves_lds.py
new_tests:
- tests/test_mmid_adaptive_waves_lds.py
non_goals:
- Do not introduce Hopper PDL or exponential-race tree coupling (held in M1).
tier: terra
grounded:
  at: '2026-12-25'
  blobs:
    epyc-llama:ggml/src/ggml-cuda/mmq.cu@b50185a54: 06df47741da609324c2f716d75e5ed6788e56355
    epyc-llama:ggml/src/ggml-cuda/mmvq.cu@b50185a54: d8a754d9231d6b4101232afa7dd086af2d16681b
    epyc-root:research/deep-dives/intake-20261225-dec25/w0c.md: 1beb2511e814d33bd8fcd35cb82d416ec0a76acb
---
