---
schema: epyc.brief.v1
id: MOBIUS-PREFIX-BIDIR-SINGLEPASS-MASK-1
box_text_sha: t:076c4c81569c02ac
author: wrap-up
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/routing-program.md
- epyc-inference-research:data/mobius_flash_rocm62_v5_paired/RECEIPT.json
approach: 'Build the combined KQ mask in the server-mobius graph builder, then route single-question requests through it and
  keep the 2-call path for multi-question. Validate against the 2-call path on frozen fixtures, then time T4 p50 per quant.

  '
acceptance: Parity max_abs_prob_diff<=1e-3 over 32 fixtures; T4 p50 latency down >=30% on BF16 and Q4_K_M; 0.0 adapted=false
  drift.
non_goals: []
tier: local
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/routing-program.md: e0cbace51b5fcab26d6f93e5dbf8d57617a1cfd5
    epyc-inference-research:data/mobius_flash_rocm62_v5_paired/RECEIPT.json: null
---
