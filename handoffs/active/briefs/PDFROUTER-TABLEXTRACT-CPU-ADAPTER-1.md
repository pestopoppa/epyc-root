---
schema: epyc.brief.v1
id: PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1
box_text_sha: t:57286f17cea2660a
author: intake
written: '2026-12-28'
accepted: owner
where:
- epyc-root:handoffs/active/knowledge-pipelines.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md
- epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md
- epyc-orchestrator:src/services/pdf_router.py@de44ed29b
approach: '1) Add an env-gated Node subprocess adapter invoking pinned MIT @context-dot-dev/tablextract JSON CLI (with SHA-256
  verified weights and pinned pdfjs-dist) strictly on born-digital text-layer pages in PDFRouter.

  2) Enforce fail-closed routing tests proving scanned/low-text pages always fall through to LightOnOCR and malformed subprocess
  outputs degrade cleanly to incumbent parsers.

  3) Benchmark held-out born-digital, scanned, clinical, and timetable manifests against opendataloader_structured and pdftotext
  on pinned CPU cores, recording record F1 and p50/p95 page latency including startup.

  '
acceptance: pytest -p no:cacheprovider -o addopts='' --tb=short tests/unit/test_pdfrouter_tablextract_adapter.py
new_tests:
- tests/unit/test_pdfrouter_tablextract_adapter.py
non_goals:
- Never route scanned PDF pages around LightOnOCR or enable Tablextract by default before held-out F1 parity.
tier: sol
grounded:
  at: '2026-12-28'
  blobs:
    epyc-root:handoffs/active/knowledge-pipelines.md: 30d81a7694a4bd19d8be8d072931910119b3457b
    epyc-root:research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md: 328fda4647b60f472cff1671ba77c4cd4f1f38f8
    epyc-root:research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md: c96d1238dc67fd5fe7cd2f9562d109b3a0760f59
    epyc-orchestrator:src/services/pdf_router.py@de44ed29b: fa83fc5fb3085bb889655c7a1cddf453e6968004
---
