---
schema: epyc.brief.v1
id: PERF20-C22-N512-DOWN
box_text_sha: t:f3b737020ad15ccd
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-attribution-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/README.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/review-v2/MEMBERS.json.gz
approach: 'Use same-library unscored QKV/down symbol and bitwise parity before the plain N512 TN search.

  Apply unchanged C9 limits to the full pair and each independent reference stratum before timing.

  Use warmed HIP event pairs with held-out confirmation and compare with both A/A cohorts.

  File only the scoped local result after all captured GPU children retire.'
acceptance: Owner files one typed local outcome or factual failure/refusal and verifies source, coverage and retirement.
  The keeper complete predicate remains success-only; failure is not a numerical or timing pass.
non_goals:
- served 1.20x speed or model quality qualification
- production, keeper or library changes
- global solution futility from partial coverage
- a second FFN shape or candidate CSV application
tier: sol
grounded:
  at: '2026-11-29'
  blobs:
    epyc-root:docs/reports/perf20-c22-attribution-20261129.md: c1031fe0e5d43d2f44f57cf782c8ce6d3b815d21
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/README.md: 5afd5f1e610731c1df30c1dc36b814f94edb9def
    epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/gpu-prefill-solution-prep/review-v2/MEMBERS.json.gz: bbd9ca683b2cac8286b7b859a014cf559d55d7e1
---
