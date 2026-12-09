# Wave 2d: KV recomputation and memory benchmarks

Lane HEAD: `88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262`. Targeted partial reads, 2026-12-09; results are author claims, not local measurements. The manifest omits the model-card title and authors: title is from the card and authors unspecified.

## Per-claim table

| Entry / index | Claim | Evidence |
|---|---|---|
| intake-3805 / 0 | A 7.5M-parameter retention gate is hosted; backbone is separate. | model card; exact extract quote in JSON |
| intake-3805 / 1 | Gate scores entries at creation for eviction without recomputation. | model card; exact extract quote in JSON |
| intake-3805 / 2 | RULER 8K is 90.14 versus full-KV 93.86 at 75% compression. | model card; exact extract quote in JSON |
| intake-3806 / 0 | 500 manually created questions test five memory abilities. | §3.2–3.3; exact extract quote in JSON |
| intake-3806 / 1 | S is about 115k tokens per question; M is 500 sessions, about 1.5M tokens. | §3.2–3.3; exact extract quote in JSON |
| intake-3806 / 2 | The original evaluator uses gpt-4o-2024-08-06; authors report over 97% human agreement. | §3.2–3.3; exact extract quote in JSON |
| intake-3807 / 0 | SCBench analyzes generation, compression, retrieval and loading. | abstract / §3; exact extract quote in JSON |
| intake-3807 / 1 | Multi-turn caches within one session; multi-request caches across sessions. | abstract / §3; exact extract quote in JSON |
| intake-3807 / 2 | It reports 931 sessions and 4,853 queries. | abstract / §3; exact extract quote in JSON |
| intake-3807 / 3 | Authors find sublinear-memory methods suffer in multi-turn scenarios. | abstract / §3; exact extract quote in JSON |
| intake-3808 / 0 | Query attention determines layerwise context-token importance; fused scores select a common recomputation set. | §4–5; exact extract quote in JSON |
| intake-3808 / 1 | Remaining cached KV entries are reused. | §4–5; exact extract quote in JSON |
| intake-3808 / 2 | Authors report up to 5x TTFT speedup at 20% recomputation for 8K/16K. | §4–5; exact extract quote in JSON |
| intake-3808 / 3 | Idealized selection uses oracle information from separate full-prefill and naive-reuse passes. | §4–5; exact extract quote in JSON |

## Mechanisms and local implications

ProphetKV scores query-induced attention across layers and fuses token importance into one recomputation set. The oracle-selection experiment separately executes full prefill and naive reuse; it is not serving cost. The up-to-5x TTFT result is on H100 at 20% recomputation for 8K/16K; short contexts are overhead limited. QCFuse (intake-3791, `e07_qcfuse.txt` §§3–4) uses query probes conditioned on chunk anchors and a profiled small set of critical layers, targeting a pipeline-compatible compressed view. Both are query-aware selection methods; neither result establishes EPYC speed.

KPF-62's chunk design uses content-keyed chunks, positional RoPE shift, head window/check-layer deviation and sparse explicit-position recomputation. Historical implementation notes explicitly refuse hybrid/recurrent/SWA; its affine-state phase is subject to a separate drift decision. Attention KV selection and injection do not establish parity for the order-dependent GDN recurrent state. Compare on attention-only models first and preserve G0 identity and G3 quality gates; hybrid use needs separately validated recurrent composition and full-state parity/drift. See `research/kpf-analysis/ak-intake-20261121/cacheclip-DESIGN.md` and `handoffs/archived/2026-11-pre-reset/kv-cache-program.md`.

SCBench exposes later-query losses and task-dependent compressibility across shared contexts, and reports attention shifts for long generations. Appendix F contrasts generated prior answers with gold-answer context and observes error propagation; report these settings separately. The slug `w2_16_momentkv` names SCBench in the manifest, not MomentKV.

LongMemEval has seven question types, five abilities and 500 questions, with S ≈115k tokens per question and M 500 sessions ≈1.5M tokens. Its original evaluator uses `gpt-4o-2024-08-06`; annotated locations support retrieval recall and NDCG. FlashMEM (`14_flashmem.txt` §6/A.2/A.4) uses 500 S questions, O evidence-only in component studies, token F1 and a method-blind GLM-5.3 judge. MemDelta (`e08_memdelta.txt` §2/A.3) uses S and a GPT-4o-mini binary judge seeing reference and response, paired comparisons, 2,000 bootstrap resamples and McNemar tests. Its six-type accounting should remain tied to its protocol. Different judges and conditions preclude direct score pooling; paired judge-bias cancellation is an assumption.

IndexMem's card describes `indexmem.pt`, a 7.5M gate, not the backbone. It requires separate frozen Qwen3-8B and external kvpress code. Model tree metadata differs from explicit inference instructions; verify checkpoint and revisions before implementation. This trained eviction policy is distinct from CalKV's compensation of discarded information; matched budget and quality controls are needed to compare or combine them.

## Derived-Actionables Ledger

- **W2D-A1 — KPF-62 (proposed screen):** Compare ProphetKV all-layer, QCFuse anchor/critical-layer and current selectors with full-prefill and naive reuse at matched recomputation budgets on attention-only models; measure selector, loading, TTFT and quality. Require G0/G3 and separately establish GDN recurrent-state parity and drift before hybrid use.
- **W2D-A2 — INF-59 / KPF-62 (proposed screen):** Compare full-cache and candidate methods on multi-turn and shared-prefix multi-request cases with different later queries; retain per-turn outcomes and separately test gold and generated prior answers.
- **W2D-A3 — EVL-14 / EVL-10 (proposed evaluation):** Pin LongMemEval-S items, retrieval, model, answer prompt and judge; compare matched full-context and verbatim RAG, evaluate O separately, report per-type, abstention and paired uncertainty.
- **W2D-A4 — INF-59 / CalKV (monitor):** When an owner-ready Qwen3-8B evaluation exists, inspect checkpoint, code, provenance and license, then compare trained IndexMem eviction with full-KV and CalKV under matched budgets and quality gates.

Proposals for Stage 3, not filed tasks. Before any screen, freeze model/build, inputs and baselines; preserve per-item raw outputs and all invalid, failure and abstention denominators, use held-out requests, and predeclare quality margin and stop/promotion rules.

## Dive-Surfaced Sources List

- QCFuse: existing intake-3791; query-aware compressed-view comparator; /mnt/raid0/llm/tmp/dive-20261209/extracted/e07_qcfuse.txt.
- FlashMEM: LongMemEval S/O, GLM-5.3 judge; /mnt/raid0/llm/tmp/dive-20261209/extracted/14_flashmem.txt.
- MemDelta: LongMemEval-S, GPT-4o-mini judge; /mnt/raid0/llm/tmp/dive-20261209/extracted/e08_memdelta.txt.
- IndexMem inference code: model card references main branch; not audited; https://github.com/Chooovy/kvpress.

## Artifact audit: clean

Every JSON claim-anchor quote was checked as an exact substring of its corresponding extracted text. This dive wrote only the requested report and ledger; existing dirty files were already present. No handoff or intake index was changed by this dive.
