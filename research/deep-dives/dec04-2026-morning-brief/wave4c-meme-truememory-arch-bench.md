# Wave 4C (final) — MEME eval page, TrueMemory architecture.md, TrueMemory LoCoMo bench

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · wave4 / wave4c · read_depth FULL ×3 · 14/14 anchors pass `check_quote.py`

## Per-entry findings
- **intake-3510 MEME page** (`worth_investigating`): six tasks; Cascade 3% / Absence 2% average accuracy; MD-flat 0.42 > text-emb 0.33 > Mem0 0.28 > Graphiti 0.03; Opus 4.7 swap gives 0.55 at ~23× cost, but only on **20 episodes** (other rows use 100). The page only *names* the trivial-pass filter. It does not define it and does not describe the scoring harness, so the brief's premise is only partly met.
- **intake-3511 TrueMemory architecture.md** (`not_applicable`): **PREMISE OVERTURNED.** The file is a Multi-CLI hook-integration doc: adapters, the session lifecycle and integrations.json (v0.7.0). It has **no 6-layer pipeline, no fusion weights and no FTS5/vec DDL**.
- **intake-3512 TrueMemory LoCoMo bench** (`adopt_patterns`): Base 92.0%, Pro 93.0%, Edge 89.6% (3-run means) under a lenient judge. **There is no `<200ms` claim and no per-stage latency anywhere.** Per-question wall clock is 1.01 s (Edge) and 2.23 s (Pro), and both include the OpenRouter LLM answer and judge calls. Mem0 scores 37.7% on multi-hop (lossy ingestion).

## Dual-HW applicability
| Source | EPYC 9655 (Zen 5) | MI210 (gfx90a) |
|---|---|---|
| MEME | eval harness only; CPU-trivial | n/a |
| TM arch | hook plumbing; no compute | n/a |
| TM bench | FTS5 + 256d embedding + RRF fits easily on a quarter-box lane | could host 0.6B embedder / 149M reranker; PCIe round-trip not worth it at store scale |

## Claim ledger
| Entry | # | Status |
|---|---|---|
| 3510 | 0,1,4 | CONFIRMED |
| 3510 | 2 | PARTIAL (trivial-pass filter is undefined on the page) |
| 3510 | 3 | PARTIAL (n=20 vs n=100) |
| 3511 | 0–3 | CONFIRMED (but no fusion/DDL content) |
| 3512 | 0,1,3,4 | CONFIRMED |
| 3512 | 2 | PARTIAL; `<200ms` claim NOT-FOUND-IN-SOURCE (correction: overturned) |

## Derived actionables
| ID | Action | Disposition |
|---|---|---|
| D4-WAVE4C-01 | Use MEME Cascade/Absence as a memory dependency probe, once the trivial-pass definition is read | monitor |
| D4-WAVE4C-02 | Mark intake-3502 fusion-weight / DDL / 6-layer claims NOT-FOUND-IN-SOURCE | knowledge_only |
| D4-WAVE4C-03 | Baseline FTS5 + 256d embedding + RRF + reranker for the REPL retrieval plan; measure per-stage latency ourselves | monitor |

## Dive-surfaced sources (all decline: operator 4-wave cap)
| Source | Settles | Bears on |
|---|---|---|
| MEME paper/code | trivial-pass filter and scoring harness | intake-3501 |
| TrueMemory engine source | fusion weights and FTS5/vec DDL | intake-3502 |
| TrueMemory results/*.json | retrieval-only latency | intake-3502 |

Artifact audit: clean
