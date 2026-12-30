---
schema: epyc.brief.v1
id: KV-BRACE-CONFORMAL-KEEP-SELECTOR-1
box_text_sha: t:5901ce39ba258ee3
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/kv-cache-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md
approach: '1) Consume archived Qwen4-35B-A3B and Qwen3.8-27B long-context GateSight evaluation traces over the ordered keep
  grid {0.3, 0.4, 0.5, 0.6, 0.75, 1.0} and label each prompt''s stable minimum budget B* under deterministic scorer tolerance
  max(1, 2%).

  2) Implement 15 cheap prompt-level features and fit per-budget logistic release scores on a disjoint calibration split,
  adding Bonferroni Clopper-Pearson joint (UA<=alpha, P[L>10]<=beta) certification reusing serving_gate''s Clopper-Pearson
  helper with FullKV fallback when infeasible.

  3) Evaluate held-out KV memory savings vs tail-loss rates, verify tie/fallback/infeasibility semantics with unit tests,
  and file the calibration receipt.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_kv_brace_conformal_keep_selector.py
new_tests:
- tests/test_kv_brace_conformal_keep_selector.py
non_goals:
- Offline pure-CPU replay only; do not flip default GateSight ratios on live :8070/:8083 servers.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/kv-cache-program.md: 507057293398b4226d83c15abe4819ade91baa73
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_flashlight_bracekv.md: 43e2d16045c21d9e27d464d826b0c5b7018e0ead
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_bracekv_tundra_spec.md: 79052e054b5bd87c1f863e770a334bbc396acec1
---
