---
schema: epyc.brief.v1
id: AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1
box_text_sha: t:a7a162614391af3d
author: intake
written: '2026-12-30'
accepted: owner
where:
- epyc-root:handoffs/active/autokernel-akx-program.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_c2a_bench.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_a.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_nano_noether.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md
- epyc-root:research/deep-dives/intake-20261230-dec30/w1_selfforge_tinker.md
approach: '1) Extend Assay/AutoKernel receipt schemas in epyc-inference-research with build-freeze timestamp, dev-pool exposure
  history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share, and separate first_attempt
  vs eventual_pass counters.

  2) Attach a Noether-inspired proof-custody semantic trust ledger binding verified lowering assumptions, compiler flags,
  and reference hashes to assessment receipts.

  3) Author clean-room boundary fixtures (opt-028 5x2050-style tail sensitivity, prime dimensions, causal-mask and rotary-index
  edge shapes) with explicit per-family tolerances and canonical table hashing, passing pytest and ruff.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_akx_assay_lineage_exposure_proof_custody.py
new_tests:
- tests/test_akx_assay_lineage_exposure_proof_custody.py
non_goals:
- Pure-CPU receipt/fixture hardening (Codex-only clean-room authorship); do not overlap AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1.
tier: sol
grounded:
  at: '2026-12-30'
  blobs:
    epyc-root:handoffs/active/autokernel-akx-program.md: c4feff8c5aa01c70a53b98ae0caba6316beb8fd1
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_c2a_bench.md: 5dd114f7333002f2feb252da097498d80020b55d
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_colabfold_a.md: c371ad4f163729dd8fe5d38a5dff84eb35de4809
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_nano_noether.md: 897d303854402ef5cc5b68648b573d0afb8d6f46
    epyc-root:research/deep-dives/intake-20261230-dec30/w0_selfforge_autoclimb.md: e95aa5264725b4c825e1055bf4a911fd984c03aa
    epyc-root:research/deep-dives/intake-20261230-dec30/w1_selfforge_tinker.md: db6e4a64e3640047360b051cdc9f0b66f7bbbddb
---
