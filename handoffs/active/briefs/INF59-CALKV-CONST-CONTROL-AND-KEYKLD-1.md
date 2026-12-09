---
schema: epyc.brief.v1
id: INF59-CALKV-CONST-CONTROL-AND-KEYKLD-1
box_text_sha: t:8acc0789a67ea631
author: intake
written: '2026-12-09'
accepted: owner
where:
- epyc-inference-research:scripts/colab_prep/colab_photon_kv_compressor_27b.py@3247cbd22
- epyc-root:research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md
- epyc-root:handoffs/active/long-context-program.md
approach: 'Require every learned KV compressor candidate in the approved 1-2 G4-h smoke to outperform a zero-architecture
  jointly calibrated per-head constant baseline on long-context-dependent tokens before approving full training spend.

  '
acceptance: INF-59 offline evaluator and colab_photon_kv_compressor_27b.py emit key-token KLD and enforce C0/C1/C2/C3 comparison
  with unit tests passing and zero ruff errors.
non_goals:
- Do not launch paid Colab runs or change full-scale Qwen4-27B training schedules.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-inference-research:scripts/colab_prep/colab_photon_kv_compressor_27b.py@3247cbd22: ba8b0f6d1653c8ef0b50643cdaac4c7f010c8446
    epyc-root:research/deep-dives/intake-20261209-dec9/d06-calkv-and-residual-mass.md: cec5a21a71dcd088c05954a9792c5f9c6e7aa16c
    epyc-root:handoffs/active/long-context-program.md: 4044c134b77c7c1c962df20ec64ed5e094824449
---
