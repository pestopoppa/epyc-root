---
schema: epyc.brief.v1
id: SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1
box_text_sha: t:073d6db900b444c3
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md
approach: '1) Prototype BIFOCAL decoupled near/far KV drafting on DF2Drafter for Qwen4-35B-A3B: keep the 2,048-token sliding
  window as the near private ring and append up to 496 far slots read from target QSA-layer K/V selected by one target layer''s
  attention mass at refresh stride s=4.

  2) Instrument drafter private KV memory footprint and draft-KV initialization latency after prefill at 32K, 64K, and 128K
  context on an experimental MI210 v14.2.3 port without touching sealed :8083.

  3) Replay the long-lag retrieval prompts that triggered SPEC-DSPINE2-LITE-TRIGGER-1 (36.26% acceptance cliff) and file paired
  acceptance, latency, and VRAM receipts.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_bifocal_farslot_kv_budget.py
new_tests:
- tests/test_spec_bifocal_farslot_kv_budget.py
non_goals:
- Zero Colab CU spend; keep target weights frozen and sealed production servers untouched.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 9506b4c1e7d1a63b9fa0d7c022c0e5ad0d3c9cd7
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_spec_relayspec_bifocal.md: 96bdb030b9b442a63ad2fbd39fcc49c618dab190
---
