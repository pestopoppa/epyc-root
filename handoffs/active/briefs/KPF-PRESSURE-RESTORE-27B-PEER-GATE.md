---
schema: epyc.brief.v1
id: KPF-PRESSURE-RESTORE-27B-PEER-GATE
box_text_sha: t:d433d72c31e5a802
author: wrap-up
written: '2026-11-28'
accepted: auto
where:
- epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/REPORT.md
- epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/functional_replay.py
- epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/c22-server-pressure-recovery.patch
approach: 'Bind Qwen3.8-27B Q8_0, DF2, current unified-KV/RAM/eager-off recipe, exact C22 and isolated ad4f4cae1-derived stores,
  and qualified MI210 placement. Freeze matched return and peer bodies with pressure, no-pressure and draft-load-failure controls.

  Measure repeat-calibrated return prefix reuse/TTFT and peer TTFT/SSE gaps with live residency, return/peer grades, actual
  target/draft/victim bytes and blocked time. Preserve both idle policies if exact historical comparison is possible, and
  retain historical missing custody explicitly.

  Freeze the pairing, thresholds and stop conditions before native candidate outputs. Close on a scoped carry/retain decision
  or a justified futility disposition.

  '
acceptance: A pinned paired 27B replay reports prefix reuse, independent return and peer outcomes, restore and victim-save
  bytes/times, and peer TTFT/SSE gaps against repeat-calibrated limits, with a scoped carry or retain decision or explicit
  custody/futility outcome.
non_goals:
- Do not change the serving default, production kernel, deployed KV/RAM settings or signed C22 release decision.
tier: local
grounded:
  at: '2026-11-28'
  blobs:
    epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/REPORT.md: cea445afe59bdbf5ca9e8af5f29cc6cbacfce235
    epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/functional_replay.py: 0cca03aa67f87668ae62250656bdfde46c5c4351
    epyc-root:artifacts/analysis/p15-idle-recovery-c22-20261128/c22-server-pressure-recovery.patch: 593ce1ac916b17877c63d08119c9286d039eea62
---
