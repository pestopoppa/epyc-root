---
schema: epyc.brief.v1
id: SPEC-QWEN4-RETRIEVAL-CLIFF-AND-HSPEC-AUDIT-1
box_text_sha: t:e7f4d5d2f83b272f
author: intake
written: '2026-12-29'
accepted: owner
where:
- epyc-root:handoffs/active/speculative-decoding.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k0_dspine2_s3.md
- epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md
- epyc-inference-research:scripts/benchmark/p5_qwen4_dflash2_specfit_audit.py@520484fcb
- epyc-inference-research:scripts/benchmark/dflash2_parity_client.py@520484fcb
approach: '1) Queue a bounded experimental MI210 sweep outside live production ports running multi-length codebase and retrieval
  prompts through both draft backends, bucketing token acceptance rates by prefix-copy lag while recording drafter VRAM growth.

  2) Profile dense 27B speculative decoding across concurrency levels one, four, and eight to isolate per-token cache storage
  footprints and device write traffic attributable to the drafter relative to the target.

  3) Aggregate three paired trial blocks into a quantitative trigger report determining whether long-range acceptance collapse
  or drafter cache bloat clears thresholds for deferred training work.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_spec_qwen4_retrieval_cliff_hspec.py
new_tests:
- tests/test_spec_qwen4_retrieval_cliff_hspec.py
non_goals:
- Diagnostic measurement only (0.00 CU Colab); never modify live :8083 serving instances.
tier: sol
grounded:
  at: '2026-12-29'
  blobs:
    epyc-root:handoffs/active/speculative-decoding.md: 5dbbe64123d8fcc567636a7857d7a0cc958194fc
    epyc-root:research/deep-dives/intake-20261229-dec29/k0_dspine2_s3.md: 00dd46195c5040a4f585d14c4a8df023d6ee0ea5
    epyc-root:research/deep-dives/intake-20261229-dec29/k1_dspine_photon_tala_lit.md: 2476eb78f49df8c9d058a4bdb6dc45427fd4f75f
    epyc-inference-research:scripts/benchmark/p5_qwen4_dflash2_specfit_audit.py@520484fcb: 359ed452222d2488c20274a1609af72bab4263f9
    epyc-inference-research:scripts/benchmark/dflash2_parity_client.py@520484fcb: 5ec6c44caafb0730cff3e4d9c9ea2041dea83447
---
