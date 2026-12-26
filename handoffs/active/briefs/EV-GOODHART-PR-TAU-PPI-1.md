---
schema: epyc.brief.v1
id: EV-GOODHART-PR-TAU-PPI-1
box_text_sha: t:d9d75ca297cb2ad4
author: intake
written: '2026-12-26'
accepted: owner
where:
- epyc-root:handoffs/active/eval-tower-program.md
- epyc-orchestrator:src/llm_primitives/inference.py@64cabac49
- epyc-root:research/deep-dives/intake-20261226-dec26/k0_goodhart.md
- epyc-root:research/deep-dives/intake-20261226-dec26/k1_loop_p2.md
approach: '1) Add stratified Oracle-adjudicated P/R/tau and per-candidate R_i/P_i distortion diagnostics plus a Goodhart-mirage
  proxy-vs-Oracle halt monitor to EvalTower.

  2) Replace unweighted All-Pass / AND-stacked dual-judge aggregation with per-item weighted rubric scoring and 5-20% Oracle
  PPI++ confidence-interval debiasing.

  3) Benchmark Keel''s zlib <15% thinking-loop repetition detector offline against _detect_streaming_repetition on frozen
  traces.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_ev_goodhart_pr_tau_ppi.py
new_tests:
- tests/unit/test_ev_goodhart_pr_tau_ppi.py
non_goals:
- Do not mutate archived historical EvalTower scoreboards retroactively; apply as new diagnostic columns and promotion gates.
tier: luna
grounded:
  at: '2026-12-26'
  blobs:
    epyc-root:handoffs/active/eval-tower-program.md: c63d1d891047f9d485f3dc1b7180d939c955e7a1
    epyc-orchestrator:src/llm_primitives/inference.py@64cabac49: 8132c1020ab06de7e3e252c47f516cadfb18422b
    epyc-root:research/deep-dives/intake-20261226-dec26/k0_goodhart.md: 2645ecd70de620d4997d191b5aff4b98b903485d
    epyc-root:research/deep-dives/intake-20261226-dec26/k1_loop_p2.md: 5b2a1481bcacf87aae2d31f3e9e5bfe32f478dc9
---
