---
schema: epyc.brief.v1
id: LOD-OFFLINE-FRONTIER-AND-PAGEMEAN-1
box_text_sha: t:578e83e91046a6e5
author: intake
written: '2026-12-09'
accepted: auto
where:
- epyc-inference-research:scripts/benchmark/kvq_kmean_sim.py
- epyc-root:research/deep-dives/intake-20261209-dec9/d01-lod-attention.md
- epyc-root:research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md
approach: 'Build a pure offline Python harness on Zen 5 against saved 27B full-attention dumps without altering frozen fdfabc802;
  benchmark matched-byte sparse selection and residual clustering strategies before any kernel prototype.

  '
acceptance: Offline JSON receipt in epyc-inference-research reports per-layer output KL, MK-NIAH needle-position recall, and
  semantic vs chronological INT4 residual error at matched byte budgets with GO/DROP verdict.
non_goals:
- Do not modify frozen champion fdfabc802 or touch MI210 before v12 promotion.
tier: terra
grounded:
  at: '2026-12-09'
  blobs:
    epyc-inference-research:scripts/benchmark/kvq_kmean_sim.py: fe22c9b8cd2d4df8f64ff68af818516a812a2acd
    epyc-root:research/deep-dives/intake-20261209-dec9/d01-lod-attention.md: 6265d4025fdd94399451c849023d448c2163d123
    epyc-root:research/deep-dives/intake-20261209-dec9/w2a-lod-priors.md: 3294b8e018f7df6a44139ba81a14bf82d322be83
---
