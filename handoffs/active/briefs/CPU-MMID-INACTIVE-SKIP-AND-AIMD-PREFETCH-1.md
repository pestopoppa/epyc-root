---
schema: epyc.brief.v1
id: CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1
box_text_sha: t:0f28a7cf59e641b6
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/cpu-decode-roofline-program.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_hopt_llamacpp_moe.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_llamacpp_moe_prs.md
- epyc-inference-research:scripts/benchmark/run_v141_moe_topr_48t.py@520484fcb
- epyc-inference-research:scripts/benchmark/ds41_cafe7_hybrid_parity_contract.py@520484fcb
approach: '1) Apply the upstream host-backend patch bypassing quantization of empty expert-indexed activation rows on a scratch
  worktree, compile for Zen 5, and benchmark pinned 48-thread hybrid offload runs checking zero logit drift and per-operator
  wall-time savings.

  2) Implement an additive-increase multiplicative-decrease DMA transfer throttle coupled with bounded NUMA-affine pinned
  staging arenas in the experimental device expert cache prefetcher.

  3) Measure host-to-device transfer throughput against default interleaved allocations and execute three paired latency blocks
  under constrained VRAM budgets confirming greedy token equivalence.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_cpu_mmid_inactive_skip_aimd_prefetch.py
new_tests:
- tests/test_cpu_mmid_inactive_skip_aimd_prefetch.py
non_goals:
- Never modify sealed v14.2.1 binaries or enable 96T full-box benchmarks without region-lock.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/cpu-decode-roofline-program.md: cd376fd5c0abe1ce4339ecb7664a9fe8905bc1cf
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_hopt_llamacpp_moe.md: 375713c809d04ea6cacdf7c8ac75cc9cc386ee8f
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_llamacpp_moe_prs.md: aa0f95193837793b1d191ff751d17095c31a979e
    epyc-inference-research:scripts/benchmark/run_v141_moe_topr_48t.py@520484fcb: 503c5d9a0c23c14d59903752b3d4f0197321f8d8
    epyc-inference-research:scripts/benchmark/ds41_cafe7_hybrid_parity_contract.py@520484fcb: 3f77a0b9e37c6f3efa435241daf85185ca60e63a
---
