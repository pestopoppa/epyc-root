---
schema: epyc.brief.v1
id: RTG-STOPHARM-CERT-AND-STREAM-HOOK-1
box_text_sha: t:ebaa7ab5355bc3b9
author: intake
written: '2027-01-01'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md
approach: '1) Implement a standalone statistical certifier computing exact binomial upper confidence bounds over cumulative
  stopping-threshold envelopes so request-level lost-correct error stays provably below target risk.

  2) Wire a default-off causal token-stream cancellation callback into our streaming inference client so certified stop signals
  can terminate redundant reasoning tokens mid-turn cleanly.

  3) Audit feature extraction inside our freshly landed CPU step-error detector to guarantee strictly causal prefix inputs
  with zero future-step leakage, verified by deterministic unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_rtg_stopharm_cert_stream_hook.py
new_tests:
- tests/unit/test_rtg_stopharm_cert_stream_hook.py
non_goals:
- Pure-CPU zero-CU certification and streaming-seam engineering only; keep default-off during live soak.
tier: sol
grounded:
  at: '2027-01-01'
  blobs:
    epyc-root:handoffs/active/routing-program.md: dd6dabb200021734877a53246a147bcbc6bef32a
    epyc-root:research/deep-dives/intake-20270101-jan01/w0_stopharm_premiselift.md: a830043b044cffe25e875d774da60ef4b38c2e5f
---
