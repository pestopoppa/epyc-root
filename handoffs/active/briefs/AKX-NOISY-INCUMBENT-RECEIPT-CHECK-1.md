---
schema: epyc.brief.v1
id: AKX-NOISY-INCUMBENT-RECEIPT-CHECK-1
box_text_sha: t:155077e75097db18
author: intake
written: '2026-12-18'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
approach: 'Fold the noisy-incumbent warning from intake-4249 into bounded manual kernel receipt review, reusing the existing
  alternating A/A noise-floor harness and frozen gate-parameter snapshots.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_akx_noisy_incumbent_receipt.py
new_tests:
- tests/test_akx_noisy_incumbent_receipt.py
non_goals:
- Keep the retired AutoKernel autonomous search loop hard-held.
tier: local
grounded:
  at: '2026-12-18'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: d2a85401bf03b84bd03c2f0d3fff7dbb6222166f
quality_override: intake-stage4-new-box-brief
---
