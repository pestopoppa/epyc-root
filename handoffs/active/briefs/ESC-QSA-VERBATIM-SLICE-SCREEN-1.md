---
schema: epyc.brief.v1
id: ESC-QSA-VERBATIM-SLICE-SCREEN-1
box_text_sha: t:2296aaf4a775b870
author: intake
written: '2026-12-22'
accepted: owner
where:
- epyc-inference-research:scripts/preflight_canonical.py
- epyc-llama:src/models/qwen4exp.cpp
- epyc-root:research/deep-dives/intake-20261222-dec22/path2_qsa_verbatim_slicing.md
approach: 'Execute Path 2 Stage A purely offline on idle CPU cores (0 GPU, 0 G4-h). First recover document/offset provenance
  for qsa_wave6_captures/ against photon_v3_longctx_docs.json and assert strict causal block indexing (4b+3<=t) with score
  replay parity <=1e-3. Then evaluate 4-token native QSA blocks and 64-token grouped spans as verbatim supporting-context
  selectors supplementing Arm 1 mandatory edit sites and pinned dead-end briefs across 60 dev + 120 held-out multi-turn tasks
  at 10%/20%/30% keep ratios against pure QSA, BM25, EG2, recency, DCP-6, and oracle. Emit a signed GO/DROP verdict gating
  Stage B experimental :8070/:8083 QSA score export (41-49 KB / 3.4-9.9 KB grouped, preserving HIP graphs and qsa-indexer-fuse-plan.h
  fusion within <=10 ms and <=5% p95).

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/test_qsa_verbatim_slice_screen.py
new_tests:
- tests/test_qsa_verbatim_slice_screen.py
non_goals:
- Do not use cb_eval in live HIP serving or modify frozen v13.1@b50185a54 before Stage A passes GO.
- Do not replace mandatory verbatim edit sites with QSA summaries.
tier: terra
grounded:
  at: '2026-12-22'
  blobs:
    epyc-inference-research:scripts/preflight_canonical.py: 436a3410368cf059128c818508e6fe1710c2b567
    epyc-llama:src/models/qwen4exp.cpp: 501fc2aa34c72f3f83449d5ecad5ec057164608a
    epyc-root:research/deep-dives/intake-20261222-dec22/path2_qsa_verbatim_slicing.md: aa269bc25826d85627c19a26f7537122c495f4f6
---
