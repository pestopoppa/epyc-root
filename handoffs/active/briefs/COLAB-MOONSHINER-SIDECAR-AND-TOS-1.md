---
schema: epyc.brief.v1
id: COLAB-MOONSHINER-SIDECAR-AND-TOS-1
box_text_sha: t:b82d4f3a8388defa
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-inference-research:scripts/preflight_canonical.py
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261222-dec22/w0_6_moonshiner_jill.md
approach: 'Create a fail-closed teacher top-K logprob Parquet sidecar schema module and validator under epyc-inference-research/scripts/colab_prep/
  enforcing int32 token IDs, explicit assistant_generated segment spans, top_k_requested equality without renormalization,
  and explicit judge.bypassed/unjudged-distillation-v1 provenance tags. Pair it with DISTILL-TEACHER-TOS-GATE-1 blocking Codex,
  Claude Code, and proxied commercial-API subscription CLI traces from entering Qwen4 LoRA/distillation corpora by default
  (allowing self-hosted open-weight teachers :8070/:8074/:8083 only unless an explicit signed operator ToS clearance record
  is attached). Zero Colab GPU hours spent in this prep box.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_logprob_sidecar_and_tos.py
new_tests:
- tests/test_colab_logprob_sidecar_and_tos.py
non_goals:
- Do not launch Colab GPU jobs or spend any of the 2,091.85 CU budget in this box.
- Do not export commercial subscription trajectories under CC BY 4.0.
tier: luna
grounded:
  at: '2026-12-22'
  blobs:
    epyc-inference-research:scripts/preflight_canonical.py: 436a3410368cf059128c818508e6fe1710c2b567
    epyc-root:handoffs/active/colab-training-program.md: f5065817e74356bd741b3c8c3d10404cc4d52749
    epyc-root:research/deep-dives/intake-20261222-dec22/w0_6_moonshiner_jill.md: 5e2d46d8677f9ed1f74d9655369294d40f90d3b4
---
