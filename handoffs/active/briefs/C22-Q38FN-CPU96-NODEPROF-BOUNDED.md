---
schema: epyc.brief.v1
id: C22-Q38FN-CPU96-NODEPROF-BOUNDED
box_text_sha: t:31f2da7d882ee72c
author: owner
written: '2026-11-29'
accepted: owner
where:
- epyc-root:docs/reports/perf20-c22-cpu96-attribution-20261129.md
- epyc-root:artifacts/analysis/v11-currentboot-20261128/perf20-screen/cpu96-nodeprof-native/bounded-writer-v1/README.md
approach: Preserve selected5b1 recipe and fixed stock/twin-OFF/twin-ON panels. Bind the separately built bounded instrument and new reader. Require exact output and draft-round parity, both phase observer gates and complete capture trailers. Attribute target verify conservatively against full phase wall; group anchors never imply individual exclusive kernel time.
acceptance: Six fixed visits with complete source-bound bounded captures and retirement, or an explicit terminal UNKNOWN preserving original failed checks and raw partials.
non_goals:
- production change, served speed claim, oracle or5% threshold change
- reinterpretation of the original truncated writer or shallow visits that never ran
tier: local
---
