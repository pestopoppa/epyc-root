---
schema: epyc.brief.v1
id: CDOPD-OPSD-GATES-AND-ES-ARM-1
box_text_sha: t:c8a89687010492e7
author: intake
written: '2026-12-12'
accepted: auto
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Step 1: Edit the held COLAB-DISTILL-DWC-CDOPD-PILOT-1 specification and companion prep checklist to insert six
  explicit OPSD collapse and safety kill gates (banning own-rollout teacher context, gating hard-tier length/accuracy collapse,
  testing malicious-context jailbreak delta, and requiring multi-seed held-out confirmation). Step 2: Document forward-only
  Evolution Strategies (pop=30, fixed hyperparams) as a third comparator arm inside the existing held budget.

  '
acceptance: Updated COLAB-DISTILL-DWC-CDOPD-PILOT-1 spec in handoffs/active/colab-training-program.md (and prep manifest if
  present) embeds G1-G6 collapse/jailbreak kill gates + optional ES v3 arm with 0 added Colab GPU-hours.
new_tests:
- Spec/schema verification confirming G1-G6 gates and ES v3 arm are recorded cleanly with zero added Colab burn.
non_goals:
- Do not lift HOLD on COLAB-DISTILL-DWC-CDOPD-PILOT-1 and allocate zero additional Colab GPU-hours.
tier: local
grounded:
  at: '2026-12-12'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 4d06ca59280ac347486236891689bbf9912f715b
---
