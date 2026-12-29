---
schema: epyc.brief.v1
id: SPEC-DSPINE2-SPECDIAG-AND-2DSD-ORACLE-1
box_text_sha: t:e8d207b3530c7367
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_dspine2_s3.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_tala_2dsd.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_tala_2dsd_docs.md
- epyc-inference-research:scripts/benchmark/p5_qwen4_dflash2_specfit_audit.py@520484fcb
approach: '1) Parse archived long-context speculative decode traces on host CPU to tag n-gram context-copy distances and categorize
  initial draft rejections into seven failure buckets without touching any GPU.

  2) Execute the open-source cascade-verification unit oracle alongside an early-iteration token-agreement analyzer over recurrent
  checkpoint dumps to check whether shallow passes predict final outputs accurately enough to justify drafting.

  3) Run reference-versus-absorbed incremental forward checks on the shared-latent repo and time multi-state recurrent decoding
  overhead on Zen 5, outputting three independent gate receipts for deferred follow-ons.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_dspine2_specdiag_2dsd_oracle.py
new_tests:
- tests/test_spec_dspine2_specdiag_2dsd_oracle.py
non_goals:
- Strictly zero GPU and 0.00 CU Colab; do not trigger M1/M4 training or MI210 replay automatically.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 5dbbe64123d8fcc567636a7857d7a0cc958194fc
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_dspine2_s3.md: 00dd46195c5040a4f585d14c4a8df023d6ee0ea5
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_tala_2dsd.md: 83aecbaeb022d82076a25720a46702faf7fbc3c5
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_tala_2dsd_docs.md: 6a514d5e2ac6435d7ffcca76b6e889645a1e4266
    epyc-inference-research:scripts/benchmark/p5_qwen4_dflash2_specfit_audit.py@520484fcb: 359ed452222d2488c20274a1609af72bab4263f9
---
