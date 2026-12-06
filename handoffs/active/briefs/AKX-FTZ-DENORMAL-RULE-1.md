---
schema: epyc.brief.v1
id: AKX-FTZ-DENORMAL-RULE-1
box_text_sha: t:8c943983f26c42b0
author: intake
written: '2026-12-06'
accepted: auto
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'The flush is documented for MI200 and was already met in the EXL3 fp16 work, but it is recorded only inside the
  EXL3 notes. Octave''s MI300 decode kernel encodes codebook bytes as fp16 denormals, which would silently zero V on gfx90a.
  One paragraph in the checklist stops that class of port at review time. This is the authoring rule; the gate-side class
  (FTZ-MULADD) comes from AK-KEEPGATE-NUMERIC-CLASS-AND-CANARIES-1 and the measured device behavior from MMASIM-CDNA2-MI210-EQUIV-1
  and FA-VERIFY-P-TAIL-FTZ-PROBE-1. Cite them once they report.

  '
acceptance: the checklist section of the handoff carries the rule with both citations and names the Octave decode V widening
  as the worked example of a blocked port.
non_goals: []
tier: local
grounded:
  at: '2026-12-06'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: 949635f23490d05d0cadc2da7e84fd0a8419038d
---
