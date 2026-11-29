---
schema: epyc.brief.v1
id: PERF20-C22-N512-DOWN-FTZ
box_text_sha: t:5ebc369f05307293
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-attribution-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/README.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/admission-v3
approach: 'Keep the exact C22 library, GEMM calls, generated operands, flags and incumbent CSV.

  Compare both arms against the signed binary16 input-FTZ double oracle and retain the original IEEE comparison separately.

  Require unchanged C9 full-pair limits and exact-zero reference bitwise parity before a single local fixed-shape search.

  File only the source-bound local outcome with the recorded limits and retired device custody.'
acceptance: /usr/bin/python3 -I -B /mnt/raid0/llm/tmp/v11-native-matrix-packet-20261128/perf20-screen/perf20-c22-n512-down-ftz-20261129/row_job.py
  --complete
non_goals:
- IEEE qualification or reinterpretation of the predecessor failure
- model release or 20% served-speed claim
- alternate BF16 solution path, serving override application or global futility from a sample
tier: local
---

## Owner filing

Owner applied alongside the reviewed box as `handoffs/active/briefs/PERF20-C22-N512-DOWN-FTZ.md`. Project the sealed source and bounded evidence under `artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/ftz-successor/`. This is a successor to the typed IEEE readiness failure. Actual device stress, dispatch, workspace and timing remain unverified.

Source seal `f88c1c47ab056dd902be1d116cae59c5af3b187c14c6d18aa1c583c3501c84c8`. Client `42e8bae9808827cb299d083cd55f0fec084017ec2e490194638a2533ee51af51`. Immutable upstream C22 HIP and original receipt bindings are sealed in the packet.

R2 lineage `perf20-c22-n512-down-ftz-20261129-r2` preserves r1 FAIL. The numerical client is byte-identical. A captured-child-only KFD teardown wait is bounded at3seconds, requires two50ms-spaced empty samples, records process/KFD/clock evidence, and rejects foreign clients, STOP or deadline. R1 did not record the transient nonempty IDs; its cause remains unverified.
