---
schema: epyc.brief.v1
id: MEM-UCE-GEMMA-CPU-CONTRACT-AND-INDEX-1
box_text_sha: t:643de558362a2012
author: intake
written: '2026-12-23'
accepted: owner
where:
- epyc-orchestrator:orchestration/model_registry.yaml@9e51af06e
- epyc-orchestrator:src/embedding_dims.py@9e51af06e
- epyc-orchestrator:orchestration/repl_memory/skill_bank.py@9e51af06e
- epyc-root:research/deep-dives/intake-20261223-dec23/w0g.md
approach: '1) Probe the exact pre-truncation 768-dim seam at TaskEmbedder._generate_embedding_http (before normalise_embedding
  slices to 256) and check mean-vs-cls pooling and ''title: none | text:'' prompt formatting against EG2_REV 914f7f89 so PyTorch
  vs GGUF cosine/logit drift is measured explicitly. 2) Build a default-OFF CPU head module (62,311 x 768 linear projection
  + top-128 sigmoid > 0.92278 filter, pinned to 2 NUMA-local cores with HIP_VISIBLE_DEVICES=-1 and tensor-device assertions
  proving 0 MiB MI210 VRAM) recording cold/warm p95 latency and peak RSS. 3) Apply atomic_theory maximum-matching persistence
  + sibling-cosine diagnostics across disjoint EPYC trace splits, then benchmark a sparse concept side-index and trajectory-cluster
  overlay offline against incumbent dense FAISS/MiniBatchKMeans with lexical controls.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_uce_gemma_cpu_adapter.py
new_tests:
- tests/unit/test_uce_gemma_cpu_adapter.py
non_goals:
- Do not enable live MemRL/LRC-1 routing features (held in M3) or allocate any MI210 GPU VRAM.
tier: luna
grounded:
  at: '2026-12-23'
  blobs:
    epyc-orchestrator:orchestration/model_registry.yaml@9e51af06e: 7a73ab318e84abba082bead824138b78559256e8
    epyc-orchestrator:src/embedding_dims.py@9e51af06e: df6317cac11d953200d8bd4ded4d5097364f31b3
    epyc-orchestrator:orchestration/repl_memory/skill_bank.py@9e51af06e: 3b54c91bb7aeb300053e5436f93b79d27c086d3d
    epyc-root:research/deep-dives/intake-20261223-dec23/w0g.md: ed9d44d378a645795cdbad30b6656a2613571243
---
