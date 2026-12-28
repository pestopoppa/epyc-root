# Internal Knowledge-Base RAG

> **Fold destination** (BRF-T1-F8, BRF-T1-1, route 1a, 2026-11-02): renamed from `internal-kb-rag.md`; absorbs 5 handoff(s) as `## Track:` sections at the end of this file (`colbert-reranker-web-research.md`, `document-parser-table-bench.md`, `opendataloader-pipeline-integration.md`, `searxng-search-backend.md`, `sliders-local-validation.md`). The body above the first track is the former `internal-kb-rag.md`.

**Scratch**: `/mnt/raid0/llm/tmp/codex-ni06-kb-20261006/`; owned APP worktrees `/mnt/raid0/llm/worktrees/codex-ni07-k2-20261006/`, `/mnt/raid0/llm/worktrees/codex-ni07-s9-20261006/`.

Retired ROOT publication custody: `/mnt/raid0/llm/tmp/codex-ni-root-legacy-retirement-20261030`; original heads, patches and exact dirty bytes remain preserved there.

**Status**: K1-K7 CERTIFIED 2026-06-13 — `epyc-orchestrator/src/retrieval/` (additive shared `colbert_encoder.py`, `markdown_chunker.py`, `kb_rag.py` build/update/query) + CLI + `.claude/hooks/post_commit_kb_rag_update.sh` + `.claude/skills/kb-search/SKILL.md` + unit tests. **Fresh K7 build**: 577 files / 18,010 chunks / 1,227.6 MiB embeddings, max corpus mtime `2026-06-13T00:26:51Z`. **K7 certification sweep complete** over the final 70-case pool (50 HotpotQA-template + 20 LoCoMo-template): best aggregate recall@10 is `recency_w0.1_s90_rerank_w0.3` at 0.6298, but `recency_w0.3_s90` is within the 2pp noise band at 0.6167 and is the only config with 0 missed-all-evidence cases. Decision: validate the temporal recency signal; do not promote cross-encoder rerank as a default without a consumer that explicitly prefers first-rank/recall@3 over miss-risk. K8 wikilink scorer remains deferred; the next concrete no-inference slice is doc maintenance only, not a retrieval-code change. K11 FTS5 lexical signal is implemented default-off in `epyc-orchestrator` `74120be`; the 2026-07-21 batch sweep found no recall uplift from lexical weights 0.1-0.3, so ColBERT-only `lexical_weight=0` remains the default.
**Row**: PIP-04
**Domain**: pipeline-integration
**Created**: 2026-04-25 (from local-RAG architecture review of friend's stack)
**Categories**: search_retrieval, knowledge_management, document_processing
**Priority**: MEDIUM
**Effort**: ~1–2 inference-free days end-to-end (minimal version)
**Depends on**: shared encoder layer extracted from `colbert-reranker-web-research.md` (S3/S4 ONNX runtime + GTE-ModernColBERT-v1 plumbing already in place)
**Sibling consumer**: [`colbert-reranker-web-research.md`](knowledge-pipelines.md#track-colbert-reranker-web-research) — reuses the same ONNX/MaxSim encoder, but for *external* search snippets gated on AR-3 data. This handoff is for *internal* knowledge and is **not** AR-3-gated.

> **2026-11-29 Compaction Note:** Closed checkboxes (`149`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/knowledge-pipelines.md`](../archived/2026-11-pre-reset/knowledge-pipelines.md). All active open boxes below are preserved intact (including multi-line wrapped text).

### Backlog

- [x] **WIKI-LINT-NONVIDYA-STALENESS-1** [non-inference] Upgrade `lint_wiki.py` to check `wiki/*.md` staleness against `wiki/source_manifest.json`, replace quarantined Vidya `cite-check` / missing `contradiction_queue.jsonl` with direct `research/intake_index.yaml` `dive-overturned` citation checks, and add `--wiki-diff-brief` (`intake-3189`, `intake-3190`). ✅ 2026-11-30 DONE (`epyc-root` `e9ac4c98f`; `.claude/skills/project-wiki/scripts/lint_wiki.py`, `tests/test_lint_wiki_staleness.py`): `12/12` pytest PASS; zero Vidya calls, `source_manifest.json` staleness check, `intake_index.yaml` `dive-overturned` citation checks, and `--wiki-diff-brief` verified
      · done when: `lint_wiki.py` runs cleanly with zero Vidya calls, flags stale `wiki/*.md` pages and `dive-overturned` citations on fixture tests, and emits `--wiki-diff-brief` output
      · gate: none        · inputs: `handoffs/active/knowledge-pipelines.md` `.claude/skills/project-wiki/scripts/lint_wiki.py`
  - 2026-11-30 (Checkpoint #9, `epyc-root` `e9ac4c98f`, `progress/2026-11/2026-11-30.md` §7): Upgraded `.claude/skills/project-wiki/scripts/lint_wiki.py` + `tests/test_lint_wiki_staleness.py` (`12/12` pytest PASS) with zero Vidya calls, `wiki/source_manifest.json` staleness checks, direct `research/intake_index.yaml` `dive-overturned` citation checks, and `--wiki-diff-brief` output.

## Track: colbert-reranker-web-research

### Backlog
- [ ] **AEI-KB-BREADCRUMB-AB** [inference] Build a side kb-search index whose encoded chunk text is prefixed with the file path and full heading breadcrumb, and compare it with the production index on the K7 70-case pool (recall@10) plus an in-document subset, with the production index unchanged (intake-2924#record claims 0-2, intake-2936#record, intake-2912#record).
      · done when: verdict tick records recall@3/5/10 for both indexes on the K7 pool and the in-document subset with the keep/drop decision under the stop rule
      · model GTE-ModernColBERT ONNX · metric recall@10 higher · region CPU quarter · est from the K7 build (18,010 chunks)
      · NEEDS-OWNER: the required brief and current orchestrator code and evaluation paths must be supplied; the former paths are absent from this tree.
      · gate: none
      · stop rule: keep only if recall@10 rises more than the 2-pt K7 noise band and the in-document subset does not fall; drop inside the band; production index unchanged either way
      · 2026-12-25 S3 offline prep (`epyc-orchestrator@a27551f02`): added `scripts/benchmark/aei_kb_breadcrumb_ab.py` (deterministic `#`..`######` breadcrumb prefix encoder `format_breadcrumb_chunk` + fence-safe `chunk_markdown` + paired K7/in-doc `recall@3/@5/@10` & bootstrap 95% CI evaluator + BM25 fixture) and `tests/unit/test_aei_kb_breadcrumb_ab.py` (`4/4` PASS, `0` ruff). Box stays `[ ]` pending GTE-ModernColBERT ONNX side-index build & K7 70-case pool run.
- [x] **MEM-DECKER-CONFLICT-AND-CIRRUS-RRF-1** [non-inference] Prototype DecKER's masked-relation planning plus calibrated top-score/margin hybrid conflict detector (intake-4617/4667) and Cirrus-Search's 3-index weighted BM25 RRF (title/passage/full-page) over kb_rag.query with an offline multi-hop Wikipedia QA harness for MindDR (intake-4614), plus run an isolated offline EPYC DDR5 product-key top-k bandwidth microbench (intake-4619/4668, strictly research-only per CC-BY-NC-4.0 K3). ✅ 2026-12-25 CLOSED (`epyc-orchestrator@60c4c6602`): `src/tools/decker_cirrus_rrf.py` opt-in 3-index weighted BM25 RRF (`CirrusThreeIndexRRF`, MindDR offline fixture recall@1/MRR@1 `0.00 -> 1.00`), DecKER masked-relation query planner + calibrated top-score/margin conflict gate, and clean-room NumPy 1,048,576-key top-32 product-key bench (`0.0481 ms`, `0.340 GB/s`, zero CC-BY-NC code; `14/14` `tests/unit/test_decker_conflict_cirrus_rrf.py` PASS, `0` ruff). [no-belief: build/landing]
      · done when: DecKER conflict detector, 3-index weighted BM25 RRF over kb_rag.query, offline multi-hop QA eval, and isolated research-only DDR5 product-key bandwidth microbench pass pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261225-dec25/w0u.md` `research/deep-dives/intake-20261225-dec25/w0v.md` `research/deep-dives/intake-20261225-dec25/w1o.md`
      · tier: sonnet

## Track: document-parser-table-bench

### Document Parser Table-Extraction Benchmark — PaddleOCR-VL-1.6 pipeline vs ODL
  - [ ] **PIP02-PADDLE-STACK-ENTRY — enter PaddleOCR-VL into the production stack for table regions (ODL stays for everything else).** [inference] Operator 2026-11-10: "PaddleOCR-VL needs to be entered into the production stack ... AFTER production kernel promotion, BEFORE relaunching autopilot". Sequencing gate: do NOT start before the v11 production kernel promotion is frozen; MUST be done before Autopilot is relaunched. Route via the stack-change skill (one multi-repo package, one operator signature). Owner: pipeline-mgmt. [no-belief: operator directive, not a measurement] ✅ 2026-12-25 OPERATOR APPROVED (Round-1: bundled into v14 cutover before AutoPilot relaunch)
      · NEEDS-OWNER: the required sidecar brief must be supplied by the owning session.
      · gate: INF-83
      · done when: the signed stack-change package enters PaddleOCR-VL for table regions in production, retains ODL elsewhere, and records the outcome before Autopilot relaunch
      · class: non-inference
  - **2026-11-09 operator decision (decision tool): option (a), a reduced-n rule on the 65 pages, with a paired CI against a pre-set margin.** **PROPOSED margin, FOR OPERATOR CONFIRMATION (not yet ratified):** the table-path rule is met iff the paired-bootstrap 95 % CI of the table-TEDS difference (PaddleOCR-VL minus ODL, resampled by page, not by table) has a lower bound above 0 AND a lower bound at or above a minimum-effect margin of **0.20 TEDS**; the margin and the bootstrap settings (resamples, seed) are fixed in the scorer BEFORE the CI is computed, and latency and inference-avoidance stay secondary. 0.20 is the example figure from the decision request, chosen as an effect large enough that 52 tables from 65 pages cannot plausibly produce it by chance; confirm or replace it. **No path decision is stated here.** The paired page-clustered CI has not been computed (only the point estimates in the option text exist, and the final record is still scratch-only pending PIP02-PHASEC-65PAGE-FILE), so the rule is not met on the record; the default stays ODL until the rule is confirmed and met. Scope if it is met: PaddleOCR-VL for table regions only, ODL unchanged elsewhere, re-checked by the new-era run. Next: commit the 65-page result durably (PIP02-PHASEC-65PAGE-FILE), then compute the CI once with the confirmed margin. [no-belief: rule proposal, no measurement claim]
- *Moved to [`model-evaluation-queue.md`](model-evaluation-queue.md) § Track: meq-carve-document-parser-table-bench on 2026-11-03 (BRF-T1-MEQ, operator D2): "Only if PaddleOCR-VL underperforms: consider MinerU2.5-Pro or GLM-OCR. Architecture …".*
- **[declined: ws58 2026-11-03 content-review: "not a blocker" by its own text; refile if Phase D picks a parser]** Domain-transfer refinement (**not** a blocker): assemble a modest corpus of the PDF types the orchestrator actually ingests and confirm the OmniDocBench-chosen parser holds up. OmniDocBench's English subset is a legitimate gating instrument on its own; this only checks transfer.

### Research intake 2026-12-28 (`intake-20261228-dec28`)

- [ ] **PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1** [non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores — done when: unit tests verify zero scanned-page OCR bypass and intact bbox/record parsing, and held-out benchmark either meets record F1 noninferiority (`<=1 pp`) with lower p50/p95 page wall (including Node startup) or closes cleanly as non-winning.
      · done when: unit tests verify zero scanned-page OCR bypass and intact bbox/record parsing, and held-out benchmark either meets record F1 noninferiority (`<=1 pp`) with lower p50/p95 page wall (including Node startup) or closes cleanly as non-winning.
      · gate: none        · inputs: `research/deep-dives/intake-20261228-dec28/k0_pix_table_inline.md` `research/deep-dives/intake-20261228-dec28/k1_harness_table_ftlc.md`
      · tier: sonnet
