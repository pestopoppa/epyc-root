# d07 — Drex Max v2 + claude-memory-bridge

lane_head: b804b1e970e5852ecff83e37da81f34e9f800062
Intake: intake-3999, intake-4000, intake-4001, intake-4002
Revisions: DeepInfra card fetched 2026-12-13 (sha256 3fcbd0f4...); claude-memory-bridge HEAD b128c562988e1e4bc6b2828285d4d755f3d32195; nace.ai blocked (HTTP 429, Vercel checkpoint; not retried or bypassed).

## Claim audit
| Intake | Claim | Status | Evidence |
|---|---|---|---|
| 3999 | any content of nace.ai blog | NOT-FOUND-IN-SOURCE | page never read; stage1-unverified, no anchors, no numbers used |
| 4000 | 27B on Qwen3.8-27B hybrid, 48 GDN + 16 non-causal FA, 255-way readout head | CONFIRMED | card "Model Information" |
| 4000 | $0.06/1M, fp4, 262,144 ctx, multimodal | CONFIRMED | card header |
| 4000 | Decision Index 71.8 vs 67.6 | CONFIRMED (vendor-reported) | card perf table |
| 4000 | long states >8,192 tokens cut to relevant passages | CONFIRMED | card |
| 4000 | latency 171 ms | NOT-FOUND-IN-SOURCE | absent from card (only in 4001 relay) |
| 4000 | v2 dominates | PARTIAL | Jev 1.14 wins MMLU-Pro 82.1 vs 77.7; Decision Bench tie 94.3 |
| 4001 | $0.04/1M; 171 ms; repo-scan results | OVERTURNED (price) / unverified | card says $0.06; scans vendor-run, no precision/recall |
| 4002 | 7 MCP tools | CONFIRMED | 7 registerTool in src/mcp.ts (6 + legacy alias memory_list_projects) |
| 4002 | hourly harvest | CONFIRMED | README table + src/transcripts.ts |
| 4002 | BM25 | CONFIRMED | src/search.ts BM25F, K1=1.2, HEAD_K1=2.5 |
| 4002 | dream consolidation | CONFIRMED | src/cli.ts nightly/weekly/legacy modes; LLM via agy/codex runner |

## Hardware applicability
Drex: API-only, fp4 weights unpublished; MI210 (gfx90a) has no FP4/FP8, so not runnable. Hybrid GDN + non-causal FA would need the non-causal full-attention gate noted for Bison-1 (routing-program.md M2 monitor, intake-3174). EPYC: nothing to run. Memory bridge: CPU-only TypeScript, no GPU/AVX-512 relevance. v13.1@b50185a54 not touched.

## Compare to our stack
Routing: Drex-style typed calibrated readout parallels Bison-1 (intake-3174, 76 AA DI, 0.14 Brier) already under M2 monitor; our MemRL escalation gate/consult_reward head is untouched. Memory: memory-program.md already has FTS5+dense+RRF (MEMRL-RAW-LOG-HYBRID-FTS5, done 2026-12-04); bridge adds BM25F field weighting and harvest/dream maintenance contours, with no retrieval eval.

## Tier-2b adversarial
All Drex numbers are vendor-reported (card) or promoter restatement (4001). No independent evidence. Price conflict between sources. Bridge README claims match code, but there is no benchmark.

## Derived-Actionables Ledger
- D07-A1 monitor: fold Drex v2 into routing-program M2 monitor with Bison-1.
- D07-A2 knowledge-only: calibration (Brier/ECE) as comparator; no adoption.
- D07-A3 decline: repo triage via decision model (unverified).
- D07-A4 cheap-screen-now (memory-program.md): BM25F field-weight arm in REPL raw-log hybrid eval.
- D07-A5 decline: whole-bridge adoption (overlap, no eval, external LLM runner).

## Dive-Surfaced Sources
| URL | Settles | Bearing | Rec |
|---|---|---|---|
| https://api.deepinfra.com/v1/decisions | API shape only | intake-4000 | decline |

Artifact audit: clean
