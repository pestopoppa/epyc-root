---
schema: epyc.brief.v1
id: AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1
box_text_sha: t:96d23f5333b27ad1
author: intake
written: '2026-12-07'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'Curate >= 20 positive/negative HIP and CPU source examples (hardcoded 32-lane shuffles, unguarded LDS reductions,
  silent fallback to unmodified code, unpinned hyperparameters), score each candidate regex/AST check offline without enabling
  any permissive shell hook, verify emitted artifact SHA matches dispatched binary, and publish confusion-matrix denominators.

  '
acceptance: Labeled corpus receipt reports precision, recall, false-alarm rate, and missed hazards across >= 20 real HIP/CPU
  fixtures plus emitted-source hash/dispatch witness check, with GO/HOLD decision on promoting any rule to blocking.
non_goals: []
tier: local
grounded:
  at: '2026-12-07'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 6b8f4d43925bcc30f07f510c42e9b3220b0432f7
---
