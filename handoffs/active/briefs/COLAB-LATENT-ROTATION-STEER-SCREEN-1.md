---
schema: epyc.brief.v1
id: COLAB-LATENT-ROTATION-STEER-SCREEN-1
box_text_sha: t:a38a2a4f0047088e
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-inference-research:scripts/preflight_canonical.py
- epyc-llama:src/models/qwen4exp.cpp
- epyc-llama:src/models/deepseek41.cpp
- epyc-root:handoffs/active/colab-training-program.md
- epyc-root:research/deep-dives/intake-20261222-dec22/path1_hybrid_latent_steering.md
approach: 'Build a self-contained Colab notebook package and paired dataset runner to settle whether latent steering carries
  genuine instance-specific dead-end avoidance beyond generic mode shift. Construct 120 verifiable coding and math problems
  where an initial failed trajectory is captured, compute contrast activation differences at mid-network residual layers,
  and project them into additive rank-1 steering vectors applied on-the-fly during decoding. Evaluate eight experimental treatments
  side-by-side: bare prompt, minimal dead-end reminder bullets, exact-vector steering, matched-norm permuted-vector steering
  (directly isolating generic behavioral drift seen in December 20 recall runs), and hybrid combinations. Enforce an automatic
  kill switch at 1.5 compute hours; drop immediately if exact steering fails to outperform both permuted controls and concise
  reminder bullets. Only upon clearing the single-model ceiling, compile an isolated scratch CPU binary with control-vector
  injection enabled for qwen4exp layers and measure closed-form orthogonal Procrustes alignment from the 35B frontdoor to
  the 190B critic and 404GB architect.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_colab_latent_steer_pkg.py
new_tests:
- tests/test_colab_latent_steer_pkg.py
non_goals:
- Do not test soft-prefix llama_batch.embd injection (explicitly DROPPED).
- Do not exceed 1.5 G4-h Colab Phase 0A cap or write production per-request cvec C++ before Phase 0B passes GO.
tier: terra
grounded:
  at: '2026-12-22'
  blobs:
    epyc-inference-research:scripts/preflight_canonical.py: 436a3410368cf059128c818508e6fe1710c2b567
    epyc-llama:src/models/qwen4exp.cpp: 501fc2aa34c72f3f83449d5ecad5ec057164608a
    epyc-llama:src/models/deepseek41.cpp: 07b1f1d61f59ba1288b5c0ed990c2690520bbba1
    epyc-root:handoffs/active/colab-training-program.md: f5065817e74356bd741b3c8c3d10404cc4d52749
    epyc-root:research/deep-dives/intake-20261222-dec22/path1_hybrid_latent_steering.md: 6c0d7f4019bd1895c71ffea1cda6a4496ac160dc
---
