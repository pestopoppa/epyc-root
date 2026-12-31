---
schema: epyc.brief.v1
id: MEM-WEAVE-PREREASONING-GRAPH-PASS-1
box_text_sha: t:83a74d2c65c16519
author: intake
written: '2026-12-31'
accepted: owner
where:
- epyc-root:handoffs/active/memory-program.md
- epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md
approach: '1) Set up a reproducible offline evaluation script targeting multi-document synthesis questions assembled from
  fifty to two hundred retrieved fragments, keeping all model weights frozen and cleanly separated from our retired memory-ranking
  experiment.

  2) Execute three matched prompt pipelines on both fast and primary reasoning tiers: untouched raw fragments, fragments annotated
  by a deterministic lexical deduplication and link heuristic, and fragments preceded by a single neural relational-graph
  pass tagging duplicates, dependencies, ordering, and conflicting stances.

  3) Record exact answer scores, generated chain-of-thought token counts, and total wall-clock seconds including preprocessing
  overhead on idle local silicon or a minimal remote L4 run, backed by parser unit tests.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_mem_weave_prereasoning_graph_pass.py
new_tests:
- tests/test_mem_weave_prereasoning_graph_pass.py
non_goals:
- Inference-only offline evaluation; zero training; never reopen dropped MemRL top-k selection replacement.
tier: sol
grounded:
  at: '2026-12-31'
  blobs:
    epyc-root:handoffs/active/memory-program.md: 0c66e4659ee54defde6b1d153edbb7b4ae61d297
    epyc-root:research/deep-dives/intake-20261231-dec31/stage3-plan.md: 71d7329220d34f5f63ecb42a347784403b077dee
---
