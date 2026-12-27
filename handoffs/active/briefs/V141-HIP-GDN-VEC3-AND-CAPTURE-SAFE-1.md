---
schema: epyc.brief.v1
id: V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1
box_text_sha: t:37283bfe3724bc9e
author: intake
written: '2026-12-27'
accepted: owner
where:
- epyc-root:handoffs/active/kernel-champion-and-promotion.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k0_gdn_inferssd.md
- epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_b.md
approach: '1) Inspect the inner token loop of gated_delta_net_cuda on the experimental HIP branch, combine the three dot products
  into a single warp-wide butterfly shuffle before writing delta and output accumulators, and verify register count does not
  break __launch_bounds__(256, 2) occupancy.

  2) Wrap cross-stream synchronization calls across auxiliary offload/mirror threads behind a mutex-guarded capture check
  so concurrent stream capture never triggers hipErrorStreamCaptureIsolation (code 905).

  3) Build a minimal multi-thread capture-overlap stress harness and run paired decode/verify latency benchmarks against the
  current branch baseline.

  '
acceptance: test-backend-ops -o GATED_DELTA_NET && pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_v141_hip_gdn_vec3_capture_safe.py
new_tests:
- tests/test_v141_hip_gdn_vec3_capture_safe.py
non_goals:
- Do not mutate sealed production v14 binaries or alter C8-6 chunked WY MFMA prefill semantics.
tier: sol
grounded:
  at: '2026-12-27'
  blobs:
    epyc-root:handoffs/active/kernel-champion-and-promotion.md: 8d1cd954fa1fb897390eae72ab3fd820f705d026
    epyc-root:research/deep-dives/intake-20261227-dec27/k0_gdn_inferssd.md: b69d7ec319282a2608c79ea8a98fe0a83443462d
    epyc-root:research/deep-dives/intake-20261227-dec27/k1_inferssd_b.md: 8663ec8861a21f3ecfe432dda59bc58669edfdc7
---
