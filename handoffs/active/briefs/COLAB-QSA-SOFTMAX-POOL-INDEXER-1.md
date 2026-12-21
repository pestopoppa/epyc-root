---
schema: epyc.brief.v1
id: COLAB-QSA-SOFTMAX-POOL-INDEXER-1
box_text_sha: t:2661f9ce2cd46005
author: intake
written: '2026-12-21'
accepted: owner
where:
- epyc-root:handoffs/active/colab-training-program.md
approach: 'Package frozen-trunk 10-layer QSA 4x Softmax-Pool indexer distillation trainer + unit tests in epyc-inference-research/scripts/colab_prep/ (mirroring colab_photon_kv_compressor_27b.py with 20/10 bit-exact resume smoke), then execute a capped 2-6 G4-h Colab Ultra run evaluating held-out 32K-64K top-k recall and MK retrieval vs unpooled QSA.'
acceptance: pytest -p no:cacheprovider -o addopts='' tests/test_colab_qsa_softmax_pool_indexer.py
new_tests:
- tests/test_colab_qsa_softmax_pool_indexer.py
non_goals:
- Do not run 420B-token continued pretraining or unfreeze Qwen4 base weights.
- Do not train 2-layer lookahead (1M/2M QSA already fits resident on 1x MI210) or use native FP4.
tier: local
grounded:
  at: '2026-12-21'
  blobs:
    epyc-root:handoffs/active/colab-training-program.md: 23311c2a94d2488913f651d27eb6deb97fe36dc6
---
