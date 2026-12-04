# Wave 1H: evolving memory embeddings and LMEB

Source review is **FULL** (verification: dive-verified): full-source reads of all results tables, ablations, sensitivity analyses and limitations for 3457, 3467 and 3468. The restored `check_quote.py` exits 0 on all nine anchors (found=true, numeric_ok=true, SHA-256 matches); every claim_index matches key_claims[i]; each claim has a claim_corrections row.

| Entry | Findings and claim ledger | EPYC 9655 | MI210 gfx90a |
|---|---|---|---|
| 3457 | [0] **narrowed**: the 95.0% LoCoMo figure is from Table 7 (cross-protocol: DeepSeek-V4.1-Flash answering, GPT-4o-mini judge with the Mem0 prompt). Under the controlled protocol (Table 3) Mem-∞-4B scores 87.9%. [1–2] unaffected. Ablations: fixed donor state gives +3.4/+4.0 LoCoMo N@10; history updates add +7.4/+2.5; zero→full state gives +10.3 N@20. Caveats: Mem-∞ trails EvoEmbedding-4B on LongMemEval-S (74.6/72.6 vs 77.6); +1.8 R@10 over the Nemotron base; no limitations section. | Evaluate bandwidth, NPS4 locality and 24/48/96-thread lanes. | Evaluate wave64, 64 KB LDS, BF16/FP16, VRAM and PCIe; no FP8/FP4 MFMA. |
| 3467 | [1] **reattributed**: Table 5 credits the 3.8× speedup (101.4→26.6 h) and +1.9% to segment batching alone. Without the queue, training takes 91.3 h (3.4×) and LoCoMo/LongMemEval collapse by more than 50%. [0,2] unaffected. Context encoding is about 5.8× slower than Qwen3-Emb-4B (22.08 vs 3.80 s), with lower VRAM (20.9 vs 32.3 GB). Queue capacity saturates at C=512, and LoRA rank 16 is enough. Limitations: out-of-domain degradation; no multimodal support. | Measure recurrent state update and CPU embedding costs. | Measure recurrent update kernels, state transfers and GPU occupancy. |
| 3468 | [0–2] unaffected. Over 30 models, the best Mean(DS) is 61.41, and dialogue scores lowest for 24/30. Rerankers add up to +13.81. LMEB correlates only weakly with MTEB (r=0.267, p=0.15); only procedural is significant. Limitations: text-only and English-only. | Run same frozen episodic/procedural fixtures with static and lexical controls. | Same paired fixtures; measure end-to-end costs and resident VRAM. |

Paper accuracy is not a matched comparison against the EPYC/MI210 SQL/FTS5 raw-log, EmbeddingGemma2 or BGE-large baselines. Mem-infinity retains an evidence archive and fixed evidence embeddings: model state size alone is not total storage. Its table reports peak GPU memory rather than separately establishing serialized state size; measure that explicitly. Published comparisons and model-specific hardware do not establish local write or query latency. State update time is only one part of ingestion, not end-to-end write latency. LMEB retrieval relevance is not proof of MemRL policy improvement; separately measure downstream outcomes.

| Ledger | Proposed action | Disposition / owner |
|---|---|---|
| D4-W1H-01 | Paired frozen-history comparison, raw SQL/FTS5, EG2, BGE-large; quality, full write/query cost, persistent state plus archive size, p95, failure/abstention denominators. | Monitor / memory-program |
| D4-W1H-02 | Compare EvoEmbedding queue against static retrieval with zero/swapped-state and eviction controls. | Monitor / memory-program |
| D4-W1H-03 | Adapt held-out LMEB episodic and procedural cases to MemRL, with nDCG@10, recall, temporal changes and task outcomes. | Monitor / memory-program |

Each screen needs frozen inputs, current baseline, per-item outputs, held-out later window, predeclared stop/promotion criteria and a bounded compute allocation before execution. Existing memory-program records an FTS5 trace arm and episodic BGE/EG2 migration; their actual current code state was not inspected.

| Surfaced source | Disposition |
|---|---|
| arXiv:2610.30755 — Bao et al., *Is Complex Agentic Memory Always Needed? Naive RAG Is Stronger Than We Thought* | ingest-and-dive: it directly tests the raw-log/naive-RAG control in D4-W1H-01 (its RAW-RAG scores 53.41 on MemoryAgentBench) |
| arXiv:2605.04897 — Adler & Zehavi, *Storage Is Not Memory* | ingest: a retrieval-centered recall architecture |

Artifact audit: clean
