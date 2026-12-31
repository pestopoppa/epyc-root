---
schema: epyc.brief.v1
id: CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1
box_text_sha: t:76a9b45e3cb2f462
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_sglang_vllm_prs.md
- epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md
approach: '1) Construct a pure-CPU threading prototype on our dual-NUMA benchmark partition that merges parallel launch barriers
  into one persistent region, synchronizes workers via cache-line-isolated atomic flags with spin-wait hints, converts bfloat16
  partials using native wide vector instructions, and accumulates shards in deterministic thread order.

  2) Build an isolated dispatch test comparing multi-instruction-set packed sparse-expert kernels and spare compressed-cache
  workspace reuse for frequently activated experts against our baseline compiled CPU binary.

  3) Assert zero numeric drift on reference matmul tensors and capture paired interleaved throughput and microsecond latency
  distributions to issue a clear keep-or-drop decision.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_nps4_fused_reduce_tundra_lane.py
new_tests:
- tests/test_cpu_nps4_fused_reduce_tundra_lane.py
non_goals:
- Strictly HIP_VISIBLE_DEVICES=-1 CPU-only benchmarking on Cool-48T; never disturb MI210 or live E24 servers.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: b7057fc9279838ca435328fc22b9d365bb4128ac
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_sglang_vllm_prs.md: 03b56a9c8395b45fe39b4fd7f750ceb38a59eac7
    epyc-root:research/deep-dives/intake-20261231-dec31/w0_tundra_commits.md: 8461d205e2315ef6e46a9a8d9b318ca347c38d5a
---
