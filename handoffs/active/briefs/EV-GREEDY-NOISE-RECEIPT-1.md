---
schema: epyc.brief.v1
id: EV-GREEDY-NOISE-RECEIPT-1
box_text_sha: t:eb06320f72682645
author: intake
written: '2026-12-02'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py
- epyc-inference-research:scripts/benchmark/answer_scoring.py
approach: 'Inspect ABBA, KLD, and eval-tower receipt/scorer modules to enforce explicit device/concurrency/cache-state/A-A-floor
  metadata, disallow single-device A/A thresholds on MI210-vs-EPYC cross-device comparisons, and replace any global RNG usage
  with explicit local random.Random(seed).

  '
acceptance: Audit report + schema validator pytest pass across active ABBA/KLD receipt emitters and eval scorers, confirming
  required provenance fields, cross-device floor guard, and zero global random.* state mutations in benchmark scorers.
non_goals: []
tier: local
grounded:
  at: '2026-12-02'
  blobs:
    epyc-inference-research:scripts/benchmark/autokernel_aa_noise_floor.py: e60644a24838befcb33eee9bb8dac6d6ff9a19be
    epyc-inference-research:scripts/benchmark/answer_scoring.py: bb1e0fe958e16a945df56dc373cdfa7dfb1a1f90
---
