---
schema: epyc.brief.v1
id: IQ-PAIR1-TRELLIS-AND-ENTROPY-AUDIT-1
box_text_sha: t:8ee7b881a768b40c
author: intake
written: '2026-12-10'
accepted: owner
where:
- epyc-inference-research:scripts/benchmark/
approach: 'Measure empirical Shannon/tANS slack on deployed GGUF tensors first (stop if < 1.5 bpw); independently build a
  standalone PAIR1 codeword parity + Zen 5 AVX-512 single-expert screen without polluting EXL3 mul1/mcg types; document strict
  provenance controls.

  '
acceptance: Entropy-slack JSON receipt + PAIR1 parity/microbench receipt + INF-80 provenance guard filed.
non_goals: []
tier: local
grounded:
  at: '2026-12-10'
  blobs:
    epyc-inference-research:scripts/benchmark/: tree:16cf6d7b947a678d9a1454db1f683d836548b31a
---
