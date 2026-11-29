---
schema: epyc.brief.v1
id: C22-Q38FN-CPU96-NODEPROF
box_text_sha: t:15e1c375f9b7929f
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/q38fn-joint-quality-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/cpu96-nodeprof-packet/README.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/cpu96-profidentity-build/README.md
approach: Hold the quality-selected original 5b1 recipe fixed and use the separate exact 8ba profiling image only
  as an instrument. Run the frozen shallow/deep three-arm cohorts, requiring both observer comparisons and output/round
  parity. Attribute only source-grounded node/graph/server membership; preserve unsupported ownership and invalid
  or truncated intervals as UNKNOWN. No speed or release inference.
acceptance: The sealed worker check_complete.py accepts the six fixed visits or an explicit scoped unknown/futility
  receipt with retained source, output, trace and retirement custody.
non_goals:
- No production change, broad quality verdict, statistical speed promotion or threshold amendment.
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/q38fn-joint-quality-20261129.md: 8167e270f81329ac5bc6c98c4a7a01be90de4881
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/cpu96-nodeprof-packet/README.md: 11eaa39aa4f9fe8bc8ee03caa328fddb10b9a889
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/cpu96-profidentity-build/README.md: 75421462ec2efd40660e9c71e2c8d91e7675f20d
---
