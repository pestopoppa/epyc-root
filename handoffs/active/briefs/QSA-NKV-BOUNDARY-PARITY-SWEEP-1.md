---
schema: epyc.brief.v1
id: QSA-NKV-BOUNDARY-PARITY-SWEEP-1
box_text_sha: t:97d715c93f7e7248
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-root:handoffs/active/long-context-program.md
- epyc-root:research/deep-dives/intake-20261223-dec23/w0a.md
approach: '1) Implement a deterministic harness script in EIR that constructs exact prompt token lengths landing strictly
  on and around our QSA selection width=2051 boundary (dense-to-sparse transition where cells first begin to be evicted) plus
  multiples up to 12,291. 2) Run paired logits capture against unfused masked reference and Zen 5 CPU sparse attention across
  single-slot and 4-slot concurrency in both single-step decode and chunked-prefill regimes during a quiet GPU slot. 3) Assert
  selected top-k index set agreement, bounded max logit error, KLD tolerance, and identical greedy next-token IDs across every
  point, filing the structured JSON receipt under EIR data/.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qsa_nkv_boundary_parity.py
new_tests:
- tests/test_qsa_nkv_boundary_parity.py
non_goals:
- Do not port llm.asm CUDA code or treat unanchored inline claims from intake-4459 as verified benchmarks.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-root:handoffs/active/long-context-program.md: 776ee67b10ac8c81cc4e5b98513aa243275cea77
    epyc-root:research/deep-dives/intake-20261223-dec23/w0a.md: d29734f77884054ea5d50355e202ecf35fef127b
---
