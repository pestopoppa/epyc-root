---
schema: epyc.brief.v1
id: QUANT-LLVQ-SPHERICAL-GPTQ-1
box_text_sha: t:c1c9c712d12ef279
author: intake
written: '2026-12-15'
accepted: owner
where:
- epyc-llama:tools/quantize/quantize.cpp
approach: 'Implement a standalone Python ablation isolating Spherical GPTQ''s norm-reset feedback against Euclidean GPTQ at
  2 bpw under identical calibration and gain budgets with and without Hadamard rotations.

  '
acceptance: Ablation script passes targeted pytest + ruff clean and files equal-calibration KLD/PPL comparison between Euclidean
  and spherical error feedback.
non_goals: []
tier: local
grounded:
  at: '2026-12-15'
  blobs:
    epyc-llama:tools/quantize/quantize.cpp: 15ef64c4b0edc8ab0934277df3f7f449aa0861d9
---
