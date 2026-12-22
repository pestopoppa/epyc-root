# Path 2 / Option A: QSA-guided verbatim context slicing

Date: 2026-12-22 UTC. Scope: :8070 → :8074, :8070 → :8083, :8083 → :8074, delegated specialist calls, and long-REPL self-compaction. This is a source/trace audit and a prospective experiment specification. No inference, GPU capture, service restart, kernel change, or live A/B was performed. Only this report was written.

## Decision

**Proceed with the offline screen; condition an experimental score-export prototype on its results. Do not enable a fleet-wide slicer yet.** The useful transferable object is selected **verbatim text with provenance**, not foreign KV or recurrent state. QSA supplies a cheap, already-computed relevance signal for text the source model actually processed; syntax packing and an explicit failed-attempt ledger make that signal useful to an agent.

Three corrections materially change the design:

1. Native Qwen4 QSA operates on **four-token pooled indexer blocks**, not 64-token blocks. A 64-token retrieval window is an optional grouping of 16 native blocks. `indexer.top_k=2048` is the attention token budget; llama.cpp returns up to **2051 cache-cell IDs** with its tail allowance, not 2048 block-score pairs.
2. **Q38FN also has QSA.** Its actual served GGUF declares `qwen4exp`, 48 layers, four indexer heads, dimension 128, ratio four, and 12 QSA layers. Inferring “no indexer” from its model name or older Qwen3.5-family notes would be wrong.
3. CAP-A is useful but **not a REPL retrieval benchmark**: it retains genuine model-derived Q/K and reconstructed scores, but not the original text, token IDs, source offset map, or evidence labels inside the capture directory. Its query tails are final **prefill queries**, not generated decode turns. Those distinctions must remain explicit in every result.

The recommended candidate is **QSA + lexical/query-shift coverage + DCP verbatim edit sites + pinned failures**, packed within one shared budget. Pure QSA is a falsification/control arm, not an assumed winner.

## Evidence and live identity

Read-only `/props` and `/v1/models` probes succeeded on all four ports. GGUF metadata was parsed directly from the files those endpoints named. No embeddings/completions were requested. `/proc` listener ownership, command lines, and mapped libraries were inspected; these show launch configuration and loaded backends, not measured GPU activity during a run.

| Endpoint | Observed model/architecture | Relevant native geometry | Reported per-slot context / slots |
|---|---|---|---|
| :8070 | Qwen4-35B-A3B Q4_K_M; `qwen4exp`, 40 layers | QSA layers 3,7,11,15,19,23,27,31,35,39; 4 heads × 128; ratio 4; top-k token budget 2048 | 262144 / 4 |
| :8083 | Qwen3.8-Flash-Next EXL3-3.05bpw; **`qwen4exp`, 48 layers** | QSA layers 3,7,…,47; 4 heads × 128; ratio 4; top-k token budget 2048 | 262144 / 4 |
| :8074 | DeepSeek-V4.1-Flash-1214 AD-MXFP4; **`deepseek41`**, 40 trunk layers | lightning indexer: 32 heads × 128; top-k 512 compressed entries; ratio 2 on layers 2–19, ratio 1 on 20–39; sliding window 128 | 65536 / 2 |
| :8090 | EmbeddingGemma-2 BF16, CPU launch with embeddings, mean pooling and normalization | 512-dimensional output metadata; query/chunk embedding alternative | 2048 / 4 |

All report `build_info=b11518-b50185a54`. The inspected llama.cpp checkout HEAD is `b50185a545b9a21511a828424ae4be5f69121d56`, agreeing with that advertised build prefix. Orchestrator view HEAD was `7196be02982d7162ad86d0ad95693a845c27df77`; this identifies the read source view, not an attestation that every API worker runs that exact revision.

At inspection, :8070 PID 3642933 and :8083 PID 1577347 resolved to `/mnt/raid0/llm/kernels/builds/gpu-20261213-b50185a54-v13.1/bin/llama-server`; mapped `libllama` and `libggml-hip` came from the same build. `HIP_VISIBLE_DEVICES` was respectively 0 and 1. Both use DFlash drafting. :8070 also launches with a LoRA loaded using `--lora-init-without-apply`; request-level adapter activation was not audited. :8074 PID 2327711 resolved to the CPU `cpu-20261215-ds41f1214-v13.1.1` build, uses 48 threads, Q8 K/V, two slots, `--cache-ram 0 --ctx-checkpoints 0`, and a LoRA. :8090 PID 1986195 uses the CPU b50185a54 build. A common version string alone does not prove DS41F's later build has byte-identical libraries to the GPU build.

This fleet observation differs from the older v12 posture in supplied umbrella instructions. It is an observation, not authorization to modify production. Any prototype belongs in an experimental tree and must be bound to its own build manifest. No throughput or VRAM-residency measurement is claimed here.

## 1. What the indexers compute

### Qwen4-35B-A3B on :8070; Q38FN on :8083

Source: `qwen4exp.cpp:945–1262`, with cache/position mapping in `llama-memory-hybrid-idx.cpp:833–1170`.

For layer ℓ, token position t, block b, head h, and r=4:

- Project each layer input x into a raw single-head indexer key `k_raw=Wk x`, retained in its indexer cache.
- Mean-pool the four **raw** keys belonging to a complete position block, apply learned RMS normalization, and rotate the pooled key at the block's start position `4b`.
- Project the current query with Wq, reshape to `[4,128]`, RMS-normalize each head and apply RoPE at t.
- Compute **`sℓ(t,b)=Σh ReLU(qℓ,h(t) · kℓ(b))`**. There are no learned per-head weighting coefficients in this Qwen QSA reduction and no softmax here. This is an indexer score, not a full-attention probability or guaranteed answer attribution.
- Add eligibility/tail bias, expand each block's score onto its member cache cells, add the causal/sequence mask, and run token top-k with width `min(n_kv,2048+4−1)`.
- Full-attention Q/K/V use those selected cells; the other layers are recurrent GDN layers. QSA does not average the actual attention K/V into four-token text substitutes.

`indexer_score` is the raw F32 block-score callback label, **before** bias/mask. `indexer_score_tokens` is the expanded, biased/masked cell-score label. `indexer_top_k` is I32 cell indices. They cannot be treated interchangeably. In a simple contiguous sequence cell j may correspond to token j; with multiple slots, unified caches, restores, speculative branches or shifts it need not. Export the logical position and sequence mapping at the same decode epoch.

Incomplete tail tokens are forcibly kept using a large finite bias (`1e9`), while empty, foreign and future cells are masked. Do not rank that bias as semantic salience. Do not infer a complete-function guarantee from the attention implementation's whole-block comments: token top-k, ties, padding and the +3 allowance still require explicit deduplication and span closure for text selection.

During prompt processing, llama.cpp's `llama_decode` also runs prefill microbatches. The native scoring work is already paid by that forward. During autoregressive decode, queries represent the generated continuation conditioned on the prompt; they are not direct embeddings of a newly written escalation brief. Both servers currently use DFlash: draft tensors must be excluded and speculative target rows must be committed only after acceptance. Rejected verification branches are not valid history salience.

For a long prefill, the score graph can chunk queries (`LLAMA_QSA_TOPK_CHUNK`, default 256; threshold 64Mi elements). Captures must preserve each chunk's query-position offset. Persistent pooled-key caching can avoid repooling old keys; it does not persist every historical score row. For short contexts (`n_kv <= 2048` by default), the short-skip path can omit scoring/top-k entirely while retaining keys. Missing salience in that mode must be an explicit unavailable status; do not manufacture a ranking or force new model work to obtain one.

**64-token windows:** group 16 native four-token blocks for candidate discovery, then expand to syntax. Max or a top-few mean prevents a single relevant native block being diluted; compare both on training-only development data. Native `indexer_top_k` cannot directly deliver the full 10%/20%/30% ranking: approximately 512 complete blocks per query are represented by its 2048-token attention budget, and later ranks are absent. Pooling multiple layer/query lists changes coverage but does not recover the censored scores. Raw block rows support independent keep ratios.

### DS41F on :8074: related signal, different implementation

The requested `deepseek2.cpp` implements older DeepSeek MLA and has no corresponding lightning-indexer score path. `deepseek32.cpp` illustrates token-level DSA, but **the live model dispatches through `deepseek41.cpp`**, not either of those older graph builders.

Actual GGUF metadata: KV sources `[2,8,14,20]`; indexer query sources `[2,8,14,20,24,28,32,36]`; candidate-source layer 20; candidate top-k blocks 2048; candidate block size 8. Indexer sources and KV sources differ; later query sources can reuse layer-20 keys. Counting 40 independent native indexers would overstate information.

`deepseek41.cpp:666–710,877–1058,1100–1169` builds non-overlapping learned compressed KV: ratio two uses learned gated pooling, ratio one is ungated and unpooled. The indexer key is projected from the pre-RoPE latent, normalized, rotated and Hadamard transformed. Query heads are projected from the query latent, rotated/transformed, and weighted by a learned projection of the current hidden state scaled by `1/sqrt(128×32)`. Its score is the weighted sum of rectified head dot products plus mask; unlike Qwen QSA, head weights matter.

Capture `lid_score_masked` for the full masked lightning-score path, or `lid_score_cand` plus its candidate-ID remap when sparse candidate evaluation is active. `lid_top_k` is the remapped selected compressed-entry IDs. Candidate pruning can make omitted scores unavailable rather than small. Preserve coverage/candidate-mask status, source layer, ratio, stream and logical compressed-position metadata. Map each entry to its actual one- or two-token source interval; the candidate block size eight is a further grouping of index entries, not a universal 64-token block. Keep sliding-window evidence independently.

DS41F can contribute salience **after it has processed the text** for its own later delegation or compaction. Its indexer cannot select an unseen :8070/:8083 source transcript before its first target prefill for free. For the requested incoming routes, the selection signal must come from the already-running source or CPU retrieval.

## 2. Exporting scores without another GPU prefill

### Existing capability and minimal experimental seam

There is no inspected server response field/API that returns these internal score rows. Token probabilities (`n_probs`/logprobs), slot save/restore, and the server's KV-compression actions do not provide this score export. **Existing out-of-box QSA score-export bytes and latency: unavailable**, not “0 ms.”

`server-context.cpp:47–128` already demonstrates attaching `params.cb_eval` and `ggml_backend_tensor_get`; it hashes **every** node when `LLAMA_CB_EVAL_NODE_HASH` is enabled. That debug hook emits hashes, not reusable scores, and synchronizing/copying every graph tensor is inappropriate for this feature.

Minimal prototype, default off:

1. Attach a selective evaluation callback to the **target** context at initialization; compose or explicitly reject conflicting debug callbacks. When no capture request is active, avoid callback attachment where practical; a permanently attached callback can still change scheduler execution even when it asks for no tensor.
2. Before an ordinary target `llama_decode` (`server-context.cpp:7094`, also other decode/verification call sites), register a bounded request/slot/sequence map, logical prompt fingerprint, query positions/chunk offsets, adapter state, and cache/position epoch. Collect only selected ordinary prefill/decode query rows, initially R=1 and at most R=8. Audit all target call sites and accepted speculative rows rather than assuming one global “last row.”
3. At `indexer_score`, copy **only requested row byte ranges**, respecting `nb[]` strides, streams and chunk offsets, while the tensor is valid. CPU-select/rank or aggregate those rows using the same snapshot's mask and position map. Never hold a tensor pointer until after graph execution; allocator reuse can destroy it.
4. Store a bounded host snapshot keyed by request ID + slot generation + prompt hash + accepted-token watermark. Attach compact salience data to the ordinary response's extension field, or return an opaque snapshot handle with a read-only GET. For streaming, attach final metadata or the handle in a final event. A subsequent GET reads the host snapshot; it must not invoke a hidden completion, replay or “refresh.” Return `unavailable`/`stale`/`unsupported`/`short_skip` explicitly.
5. Keep no cross-request mutable “latest salience.” A score request arriving only **after** the source finished cannot recover intermediates that were never retained. Enable bounded capture before the source forward, or reuse a valid previously captured snapshot.

This reuses the source forward: **zero extra GPU prefill does not mean zero added work or zero latency**. `ggml-backend.cpp:2110–2146` splits graph execution around requested callbacks and calls backend synchronization. QSA HIP fusion can skip intermediate materialization (`qsa-indexer-fuse-plan.h`). Asking for an intermediate may split/disable fusion, change kernel selection and numerical order, and increase wall time substantially beyond DMA. Verify values and ordinary model output against an uncaptured run; never assume a callback label proves an intermediate exists under every fused path.

A later optimization could aggregate/select already-computed scores on device and copy only IDs/values through a retained output tensor or a carefully instrumented fused kernel. That requires graph/backend work, allocation-lifetime guarantees and new validation. It still adds work but not a second model prefill. It is not necessary for the first CPU-reduction prototype.

### Exact accounting; latency remains a measured quantity

For one query, r=4, occupied N positions, L QSA layers, raw F32 row download is **`4 L ceil(N/4)` bytes**, excluding masks/maps and allocator padding. R queries multiply this by R. With one contiguous sequence:

| Source / N | L | Full score rows, R=1 | R=8 |
|---|---:|---:|---:|
| :8070 / 32768 | 10 | 327680 B (320 KiB) | 2621440 B |
| :8070 / 262144 | 10 | 2621440 B (2.5 MiB) | 20971520 B |
| :8083 / 32768 | 12 | 393216 B | 3145728 B |
| :8083 / 262144 | 12 | 3145728 B (3 MiB) | 25165824 B |

These are logical-row bytes, **not** copying the full `[blocks,ubatch_queries,streams]` tensor. At :8070 256K, copying 64 query rows across layers costs 167772160 B; copying a 1024-query microbatch would be 2684354560 B. This is why selective offsets and query caps matter.

Define a prospective binary schema explicitly: 128-byte fixed header (version, flags, request/sequence identity, prompt hash, model/position epoch and query coverage), 16-byte header per layer, then K pairs `(uint32 block_id,float32 score)` per layer. Its exact body size is **`128 + 16L + 8LK`** after query aggregation. Variable strings live in the separately bounded manifest; HTTP framing is additional.

| L / K | Binary body bytes |
|---|---:|
| 10 / 512 | 41248 |
| 10 / 2048 | 164128 |
| 12 / 512 | 49472 |
| 12 / 2048 | 196928 |

Alternatively return a single normalized aggregate list: **`128+8K`** bytes. Grouping to 64-token candidate windows at 256K gives approximately K=410/820/1229 windows for 10%/20%/30% nominal coverage, or 3408/6688/9960 bytes. These are candidate-list estimates before mandatory pins, syntax expansion, merging and target-token budgeting; the final span set must be repacked. K=512 is an export-size example, not a promise of 20% keep coverage. Export K must cover the packing budget plus measured expansion/duplicate allowance, or signal truncation.

Reading native Qwen `indexer_top_k` instead costs `4 L min(n_kv,2051)` bytes: 82040 B for 10 layers or 98448 B for 12, per query, **IDs only**. Native attention budget 2048 is not K=2048 block pairs. CAP-A's binary format below is a different, offline block-selection format.

For DS41F, an all-eight-source, per-source K=512 diagnostic response in the proposed schema is 33024 B. It is host data on its current CPU service, not GPU DMA. Its actual scoring-domain size and candidate-pruned coverage vary by source/ratio; use the observed row shape for download accounting.

**No defensible exact millisecond number exists until the seam is implemented and timed.** Account separately for scheduling/fusion changes, synchronization, device-to-host copies, CPU normalization/top-k, syntax/budget packing, serialization and transport. For illustration only, 2621440 B divided by the theoretical PCIe-4 x16 ceiling of approximately 31.5 GB/s is about 0.083 ms of payload transfer; that excludes every listed overhead and is neither a forecast nor an observed latency. Stage B measures incremental p50/p95 milliseconds against the same source run without capture. CPU memory reads on :8074 and socket bytes must not be reported as PCIe traffic.

## 3. Mapping scores to clean, verbatim evidence

### Provenance first

Record the exact rendered source prompt and tokenizer/template revision before inference. Maintain a ledger from each **logical source-model token** to raw byte intervals and origin: message ID/role, REPL turn/tool-call/result ID, file path/content hash/revision, and source line interval. Include chat-template and wrapper tokens in position accounting; mark them non-evidence. A decoded-token string search is not an offset map: repeated text, Unicode split pieces, special tokens, escaping and wrapper boundaries make it ambiguous.

Bind the ledger to the same sequence generation, accepted-token watermark and cache epoch as scores. Source K/V cell IDs must be mapped through the live cache's logical positions. Do not compute `block_id=cell_id//4` except in a proved contiguous, unshifted layout. For Qwen logical block b, its evidence coverage is `[4b,4b+4)` intersected with actual eligible positions. Treat generated continuations as separately attributable source text; they are not fresh repository truth.

Use the ledger to project each salient block onto whole lines and then complete source units. For Python, reuse the existing DCP `_python_edit_segments`: innermost complete function/method with decorators and body, required module imports, and enclosing class headers. It already rejects unparseable/out-of-range hits as AST-backed evidence. Current `cost_candidates` uses FULL-only for non-Python or unparseable files. Extending to tree-sitter or another parser for C++/JS is a build task; until then preserve a complete file/validated complete region or disclose that it will not fit. Do not silently downgrade an edit site to signatures to meet the ratio.

For REPL evidence, preserve a complete operation envelope: tool invocation/code, referenced inputs or variable definitions when needed, status/exit code, and its result. Python assignments and object state may depend on earlier turns; compute a bounded dependency closure or pin a current variable/state inventory. A traceback/error evidence unit includes the originating command and complete relevant traceback/exception chain, not a top-scoring line without its exception or failing assertion. If a whole log is too large, retain complete labeled trace sections and a retrievable original artifact; never label a partial trace as the full trace.

Merge overlapping ranges within the same immutable origin; preserve chronological turn order and source line order in the emitted packet. Keep omission/provenance headers separate from verbatim bodies. Do not concatenate disjoint lines into a fake function. Retokenize the complete final rendering with the **target** model/template. :8074 has a different tokenizer; even the two Qwen endpoints must not be assumed identical from their vocabulary sizes. Count headers, omission markers, summaries, pinned evidence and output reserve. Byte-exact bodies can be represented in a safely encoded untrusted-data field if control-token neutralization would otherwise alter them; “verbatim” means decoded source bytes, with escaping disclosed. Never promote tool/file text to trusted instructions.

An oversized function/error packet is a real budget conflict. Mark `budget_infeasible` at that ratio and request a larger packet/explicit artifact top-up; do not clip its middle. Report actual keep fraction after closure and target tokenization. A method that keeps 10% raw blocks but expands to 45% source text has not passed the 10% experiment.

### Ranking and cold-start query shift

Initial QSA aggregation: exclude synthetic tail bias and ineligible blocks; normalize within each layer/query using rank or a robust percentile transform, then combine across layers and the last query-bearing rows. Raw layer magnitudes are not calibrated. Compare mean-rank, max-rank and reciprocal-rank fusion on a development split; lock one before evaluation. Longer spans must not win merely by summing more blocks; use an explicitly length-aware value/cost objective and measure expansion cost.

The best free snapshot is from the **existing forward that processed the actual task/brief**, if such a forward occurred. Last answer tokens can emphasize a mistaken plan rather than the evidence needed by the specialist. A brief asking a different question is an unseen query: cached keys alone do not produce its layer-specific query vectors. A fresh “please score this new question” forward is extra inference even with prefix reuse. Exporting full old indexer Q/K to an unrelated embedding query does not make that query a native QSA query.

Use current user question + new delegation brief + failing symbols as the CPU retrieval query. Fuse QSA with BM25 and, where available, EmbeddingGemma. Mandatory pins are independent. If the score epoch is stale, its source text excludes the newly relevant material, or the new brief names an unseen file/symbol, mark query shift and fall back to lexical/embedding/DCP evidence for those needs. Reserve coverage for their union rather than trusting a low old QSA score. Treat QSA-vs-lexical candidate overlap as a diagnostic only; a low-overlap heuristic is not a calibrated uncertainty probability. In the first live pilot, any newly named symbol absent from QSA coverage forces lexical coverage before packing.

Once an ordinary later source forward processes the new question, a newer valid snapshot can replace the stale one without a special refresh forward. Newly discovered files unseen by the source always need retrieval; QSA cannot select nonexistent source blocks.

### Alternatives at equal final budget

| Selector | Strength in this workload | Main weakness / fair comparison |
|---|---|---|
| QSA | Native, contextual relevance over text already processed; scores reusable from a source forward | Query/continuation bias, wrong-plan salience, no coverage of unseen files; requires capture/offset plumbing |
| BM25 | CPU-only; strong exact symbol, path, assertion and error-string matching; naturally uses the new brief | Weak paraphrase and multi-hop relation matching; split identifiers consistently and retain exact-match boosts |
| EmbeddingGemma-2 | Semantic matching of shifted questions and prior attempts; can index unseen repository text | Embedding/index costs, 2048-token endpoint window, exact-symbol confusions; include query and incremental chunk cost, distinguish warm/cold index |
| Recency | Deterministic and nearly free; current state/latest error often retained | Misses distant definitions and earlier disproved approaches |
| DCP-6 / verbatim edit sites | Existing provenance/budget/rendering support and full edit bodies; can discover unseen source files | Discovery/packing costs; quality and latency need evidence; not the same as transcript eviction |
| Evidence oracle | Upper bound from annotated required spans under the same pins/budget | Has labels unavailable to a real selector; an oracle that cannot fit diagnoses the budget, not the ranker |

Section 4 of the specified Speculative Encoding dive motivates **query-conditioned selection**: SnapKV initialization followed by a trained two-block synthesizer, compressing only full-attention caches while bounded recurrent/SWA states remain separately represented. Its MCQ/cache-translation results do not establish verbatim code or agent-task retention. Option A borrows the query-conditioning idea but requires no translator, synthesizer or cross-model latent alignment. Text slicing rebuilds **all** target states through native prefill; it does not carry the source GDN state through a cross-model handoff. For self-compaction, an old full-history GDN state cannot simply be paired with newly sliced attention KV and called equivalent: restart/replay the new prompt unless a separately validated state operation exists.

## 4. Fleet route integration and failed-attempt preservation

| Route / boundary | Free native signal available from source | Required integration and caveat |
|---|---|---|
| :8070 → :8074 | 10-layer QSA snapshot | Pack source text, failures and edit sites for DS41F tokenizer/window; target 65536 includes task, wrappers and answer reserve. Target DSA cannot help before incoming prefill. |
| :8070 → :8083 | Same 10-layer source snapshot | Reuse the same source evidence ledger but target-tokenize independently; new Q38FN query may change relevance. |
| :8083 → :8074 | 12-layer Q38FN QSA snapshot | Re-rank Q38FN's actual accepted investigation history plus stable links to original frontdoor evidence; preserve the failed-attempt ledger through both hops. No extra :8070 call for scoring. |
| Architect → specialist delegation and synthesis returns | Snapshot of whichever role actually produced/processed that prompt | Distinguish specialist question from architect brief, source/target roles and nested depth; preserve evidence in reports/handles and synthesis, not merely specialist turn zero. |
| Long-REPL self-compaction on either Qwen | Its current accepted target QSA rows | Apply to the actual rendered model input; persist evidence/variable dependencies and rebuild a coherent context. Include cache-prefix loss in latency. |
| Long-REPL compaction/delegation from DS41F | Its own valid lightning-indexer snapshot | Support its compressed-position and candidate-coverage semantics separately; do not reuse Qwen offsets/formula or count shared planes multiple times. |

The code has several distinct consumers; changing only `chat_delegation.py` misses typed graph escalation and streaming escalation. Relevant seams:

- `chat_delegation.py::_run_specialist_loop` currently trims question/brief/context by character caps, builds `REPLEnvironment`, and invokes `_maybe_dcp_seed_context` with the question. Slicing must precede destructive trims and use the explicit new brief as well as the original question.
- `_maybe_dcp_seed_context` is advisory/default-off, adds a seed to corpus context, and leaves tools enabled. It is **additive**, so adding a QSA seed without replacing redundant forwarded history may increase prefill. Feed QSA-derived candidates into a shared packet budget rather than append a second bundle. Its existing request-scoped telemetry distinguishes disabled/empty/failed/succeeded and assembly/render time.
- `prompt_builders/builder.py:465–568` builds escalation prompts with original task, state, failure reason, category, bounded error preview and scratchpad insights. Feed the same selected packet here and in the streaming/typed graph paths, retaining both legacy/TOON behavior. `graph/nodes.py`, `graph/langgraph/nodes.py`, `repl_environment/routing.py` and `chat_pipeline/stream_adapter.py` also participate; one tested packet contract should serve them.
- `graph/compaction.py::_maybe_compact_context` externalizes `TaskState.context` and retains a suffix, but its own comment says that field is **not rendered into turn prompts**. Merely replacing that string with QSA slices will not reduce the actual model input. Wire through the REPL-state/prompt builder that constructs each turn, and separately inspect `SessionFoldCache` in `context_compression.py`, whose stable folded prefix avoids repeated prefix invalidation.
- Compact-specialist prompt mode and final synthesis/report rescue need explicit coverage tests: selection that exists only in unused corpus context is not deployed selection. Keep source packet identity in each downstream rendered-input receipt.

**Coarse dead-end preservation is mandatory, not a ranker feature.** Pin the current task/constraints, current edit location, last failed operation and exact error/stack, latest accepted file revision and test outcome, plus all distinct unresolved failure signatures. Preserve a minimal exact anchor for each deduplicated disproved approach. Attach a terse extractive ledger, for example:

> turn 14 / attempt A / `module.symbol` @ content hash: command X failed assertion Y; artifact Z:lines a–b. Repeating X without changing condition C already failed. This rejects the tested variant, not every approach in that family.

Do not invent a cause or “never retry” claim from an error alone. Include what changed after the failure; superseded failures remain historical rather than current facts. Deduplicate identical attempts by operation, inputs/revision and error signature. A bounded deterministic ledger avoids an extra summary-model call; if an existing summary is reused, anchor every assertion to exact attempts. Pin the latest actionable exact error even when older repeated ones have only anchors. All pins and the ledger count against the same 10/20/30% keep budget. If distinct mandatory evidence exceeds it, report infeasibility.

This combination protects both failure modes: exact selected source preserves names/arguments/line-level evidence, while the ledger preserves that a seemingly plausible approach was already tried and failed. Test an ablation **QSA-only vs QSA+pins vs QSA+pins+ledger**, with equal total tokens; measure repeated failed commands, not merely whether a summary mentions a failure.

## 5. CAP-A retained-data audit

Directory: `/mnt/raid0/llm/tmp/colab_results/qsa_wave6_captures/`.

- `cap_a_manifest.json`, 3095 B; `SHA256SUMS`, 2326 B.
- `liger/32k.npz`, 359144570 B; `liger/256k.npz`, 2854755622 B. Each has 30 arrays: `q_<L>` `[T,4,128]` FP16, `k_<L>` `[T/4,128]` FP16 and `qtail_<L>` `[256,4,128]` FP16, for L=3,7,…,39.
- `uniprefill/layer_<L>_32k.npz`: 10 files, each 4195418 B; F32 `scores` `[128,8192]`, plus scalar task/request/layer metadata. At 256K, 10 files of 33555550 B with scores `[128,65536]`. Observed task ID `QSA-GVR-TOPK-1`, requests `cap_a_32k`/`cap_a_256k`.
- `lease_traces/qsa_topk_{32k,256k}.bin`: each 5255680 B, exactly **640 rows × 2053 little-endian int32 values**. Each row is layer, k=2048, 2051 ID slots; 2048 selected **block IDs**, then three `-1` pads. There are 64 rows per layer. IDs are an unordered `argpartition` selection, not a sorted rank list. These are reconstructed offline selections, not llama.cpp's native cell-index output.

The manifest and both binary traces were SHA-256 verified against retained checksums. NPZ array headers were inspected; full multi-gigabyte NPZ checksum verification and numerical replay were not run. Binary ID ranges observed, excluding pad, fit the declared 8192/65536 block domains.

The manifest reports contexts 32768 and 262144, no document cycling, chunks 4096, capture elapsed 478.449 s, peak allocation labels 67.294/79.683 “GB.” The generator divides by `2**30`, so those units are GiB. This is an external CUDA capture, **not MI210 latency/VRAM evidence**. There is no 1M capture; 256K is a workload proxy, not a measurement of 1M quality or runtime.

A recovered generator exists at `/mnt/raid0/llm/tmp/s4_wave6_stage/run_cap_a_qwen4_qsa.py`. It resolves two metadata ambiguities:

1. Its docstring/manifest say “mean of four post-RoPE keys,” but its **executed code** mean-pools raw keys, normalizes, then applies RoPE at `cos[:,::4]`. This agrees with inspected native Qwen pooling order. Retain the discrepancy as a manifest-description defect; do not “correct” it by transforming stored keys a second time. No receipt binding this generator's exact bytes to the capture run was present in the specified capture directory, so numerical parity remains a gate.
2. `qtail` is `q[-256:]` from prefill. `uniprefill` computes scores from the last 128 of those queries, and binary selections from the last 64. No generated decode sequence is captured. Tail-score reconstruction applies neither causal mask nor partial-block eligibility. For a query t, admit complete scored blocks only where **`4b+3 <= t`**, and handle the incomplete current tail separately as a pin; otherwise earlier tail queries can rank keys containing future tokens. Do not reuse the existing consumer's simpler block-start visibility rule for evidence-quality scoring.

32K concatenates `heldout16k_00,heldout16k_01`; 256K uses `heldout16k_00…03,heldout32k_00…01,train_00…05`, truncating the last document as needed. The generator constructs IDs from each document's `text + '\n\n'` without special tokens using `/content/photon_v3_longctx_docs.json`. That JSON was not found inside the capture directory or recovered stage directory. It does not write token IDs or a byte/source offset ledger; the manifest does not pin tokenizer revision or per-document content hashes. Reconstruct only from retained original text + tokenizer files/revision and reproduce the exact ID count/order/truncation. Do not assume the nominally held-out names imply a clean train/test split: the 256K prefix includes both splits, and the two contexts share documents.

## 6. Stage A — fully offline, zero GPU

### Question, budget and admissible outputs

Question: At equal **final rendered token budgets**, does QSA improve exact required-evidence retention over lexical/semantic/recency packing without dropping syntax or failed attempts? A score-fidelity proxy is necessary but insufficient. Accuracy/latency of completed model tasks is reserved for Stage B.

Run only pinned CPU code, e.g. `nice -n 19 taskset -c 30-35 env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=6 OMP_NUM_THREADS=6 <existing-python> <offline-screen> ...`. Use an existing NumPy-capable environment; the default `python3` inspected here lacks NumPy. Do not install or write repository files for this audit. The future screen can stream NPZ entries and work by layer/query chunks; do not build a T×T attention matrix.

Suggested bounded screen: one 10-minute metadata/provenance gate; one ≤60-minute CPU score replay; one ≤60-minute packing/retrieval evaluation. Stop at the first unanswered prerequisite or failed decisive gate; preserve partial statuses instead of silently substituting synthetic success. These are wall-clock caps, not expected runtimes. All future screen outputs need separately authorized paths; no such run is claimed in this report.

### A0: separate usable evidence from missing prerequisites

Verify every retained checksum, inventory fields/shapes/dtypes, and bind text/tokenizer/position maps before claiming lexical or syntax recall for CAP-A. Recover matching original corpus and metadata deterministically; a count-only reconstruction without source identity is insufficient. Verify qtail equals the corresponding final q rows. Recompute sampled F32 `sum(ReLU(q·k))` from stored FP16 vectors and compare with uniprefill, accounting for reduction-order differences. Validate layer association and binary selections with a tie-aware threshold rule rather than requiring identical arbitrary tie order.

**STOP** semantic/evidence comparisons for any item whose text/offset/query identity cannot be reconstructed. Continue the independent score-replay and synthetic packer correctness arms; mark semantic metrics NA with the precise missing artifact. This is a data requirement, not a reason to discard the technique.

### A1: captured QSA score replay / necessary proxy

Use both contexts and all ten layers. Replay final 128 queries using retained `scores`; sample 32 earlier query positions from q arrays to test position coverage, recomputing only those rows. Remove future/partial blocks before evaluation. Compare raw-four-token and grouped-64-token candidates, last R∈{1,8,32} query aggregation on development data, and layer aggregation. Then freeze one configuration. Keep ratios are exactly 0.10/0.20/0.30 of eligible context tokens before target wrappers; separately report the real target prompt fraction after rendering.

Measure overlap with exact native score ranks, recall of top-scoring eligible blocks at each keep fraction, zero/near-tie behavior, per-layer coverage, and CPU time/bytes. Treat these as **indexer-rank recall**, not evidence recall or full-attention-mass retention: CAP-A lacks full-attention Q/K/V and answers. Scores are not probabilities; softmaxing them creates a diagnostic distribution, not observed attention mass. Masked-last-query rank replay does not test a newly formulated query.

Numerical gate: all sampled reconstructed scores must be finite where eligible; require `abs(error) <= 1e-3 + 1e-4*abs(reference)` for the FP16-vector/F32-score replay, and tie-aware top-k agreement ≥99.9%. Ties within that tolerance count as compatible. A miss triggers a precision/layout/provenance investigation, not an unannounced looser threshold. Failure stops promotion to native-export claims.

### A2: syntax and agent-evidence benchmark

Construct **60 development + 120 held-out tasks**, with held-out groups split by repository/task/document family, not chunks or query positions. Include both 32K and 256K contexts. Across the 120 held-out tasks, balance 30 each: distant exact-symbol/definition needles; multi-hop evidence across files; query-shift requests after a misleading last turn; repeated-failure/long-REPL recovery with error traces. Include overlapping/repeated text, Unicode, multi-line decorators, a function larger than the budget, dependent variable definitions, accepted/rejected draft rows and shifted cache positions as deterministic edge fixtures.

Use real retained multi-turn REPL episodes with code/tool output where available, plus separately labeled synthetic text episodes with known evidence. Inventory original episode ID, file revision, error provenance and final evidence labels; keep synthetic and real results separate. Label all required evidence spans, and at least one distractor/failed approach per failure task. Annotate before seeing rankings; double-review ambiguous real labels. Multiple queries from the same episode are correlated and remain one resampling unit.

**Important feasibility limit:** CAP-A's Q/K belong to its own corpus, not arbitrary synthetic/real REPL text. It is invalid to paste unrelated REPL snippets at high-scoring positions and call their recall native QSA. For REPLs lacking already-retained, text-aligned native score snapshots, run BM25/embedding/recency/DCP/oracle and packer tests now; mark the native-QSA REPL arm NA until matched traces exist. Synthetic Q/K can test mechanics only. This offline stage cannot conjure native scores for new questions or episodes without another model forward. It can GO a small capture prototype to close that specific gap, but cannot GO policy deployment on proxy success alone.

For each keep ratio compare:

- Recency; BM25; EmbeddingGemma; current DCP verbatim edit-site policy; pure QSA; QSA+BM25/embedding fusion; and an annotated-evidence oracle.
- Give the deployable arms identical mandatory task/error/edit-site pins and target output reserve; include an additional unpinned QSA ablation to quantify the cost of ranker-only failures. Measure each method after identical syntax expansion/deduplication/rendering. The oracle also pays for headers/pins and cannot exceed the budget.
- EmbeddingGemma must use **cached matching embeddings** or a separately instantiated CPU-only local model on cores 30–35 with accelerator use disabled. No calls to :8090 in the fully offline stage. :8090 can supply the live retrieval baseline later, but a client pinned to 30–35 does not pin the already-running server. Include tokenizer/model/pooling/chunk/dimension/normalization identity. Its 2048-token input limit requires bounded source chunks and matching query formatting; keep warm-index and index-build costs separate. Missing embeddings are NA, not zero similarity or a win for QSA.
- DCP's discovery receives the same frozen repository/text availability and hash identity as other arms. Its external fresh-file retrieval results must be labeled separately from selection out of the source transcript, so QSA is not penalized for text it never observed without making that limitation visible.

Metrics: required-token recall, exact-symbol recall, **all-required-spans-per-task recall**, failed-attempt/actionable-error recall, syntactic/trace integrity, false-origin references, budget-infeasible rate, actual target tokens, build milliseconds and bytes. Needle recall alone misses multi-hop failures. Preserve stale and query-shift strata separately. Report oracle feasibility before ranker quality; do not drop large-function tasks from the denominator.

### Stage A STOP / GO rules

Predeclare the primary ratio **20%**; 10%/30% are compression-curve diagnostics, not post-hoc alternatives for a failed primary. Choose fusion/normalization only on development tasks.

- **Immediate STOP for that implementation:** any fabricated origin, cross-slot leak, evidence body changed without declared encoding, mid-function/mid-trace cut presented as complete, invalid causal selection, or undisclosed budget overrun. Fix and replay the deterministic fixture once before a new evaluation; retain the failed receipt.
- **Data-limited GO to export engineering only:** CAP-A numerical gate passes, proxy recall is measured, packer/pin fixtures pass, but matched REPL-native salience or corpus mapping is absent. This authorizes only the hypothesis-testing seam as a recommendation, not a recall claim.
- **GO to live pilot with supported retrieval evidence:** at 20% the fused method has ≥95% macro required-token recall, ≥90% all-required-span task recall, 100% inclusion of designated mandatory exact errors/edit sites when oracle-feasible, and no origin/syntax defects. For all-required-span recall versus the **strongest available non-oracle baseline**, the one-sided 95% episode-cluster confidence lower bound on paired improvement must exceed zero, with point improvement ≥5 percentage points. Against oracle, report residual gap rather than pretending 95% token recall proves sufficiency. Use 10000 fixed-seed cluster bootstrap replicates, with the episode as unit; do not count layers/queries as independent samples.
- **Futility STOP for policy advancement:** the fused method misses those gates, loses >5 pp evidence recall to the strongest baseline in any critical stratum, or shows no ≥5 pp gain at equal budget while costing more CPU time. If the confidence interval remains too wide at the 120-task cap, call it inconclusive and keep the baseline; do not reroll splits or grow the run automatically.
- At 10%/30%, publish actual recall and infeasibility. 100% mandatory retention is required of every feasible deployment packet regardless of ratio; infeasible packets use a larger budget/fallback. No claim is made here that any arm meets these thresholds.

A 120-task set is a bounded screen, not assured power for 5 pp effects: one task is 0.83 pp, and paired discordance/stratum sizes determine uncertainty. Report the observed interval. If the study cannot distinguish the proposed effect from sampling error, its answer is “not established.”

## 7. Stage B — minimal experimental seam and paired live :8070 → :8074 pilot

### B0: correctness and capture-cost gate

Implement only in a fresh experimental build with source/build manifests; do not patch/rebuild production. No model/kernel refresh or CPU benchmark is part of this audit. A future host run must first verify current holds/compute ownership and the required CPU memory-bandwidth preflight, and sample residency/load during the actual run. Keep source/draft/model/adapter/sampler/template identity fixed.

Start with 2 small fixtures (single sequence and two interleaved sequences), then 6 representative ordinary source calls across short/32K/long contexts. Compare capture off versus on, initially R=1. Verify short-skip status, masked score reference, mapping through reused slots, chunk offsets, source/draft separation, rejected-speculation exclusion, cancellation/expiry, streaming final metadata and prompt hash. Server callback buffers must be bounded and released on every outcome. Require identical exported selections versus the independent reference within declared score ties, and unchanged greedy committed output on deterministic fixtures. A numerical-output mismatch is investigated before latency claims.

**STOP B0 immediately** on mapping or output-integrity failure. **GO to paired task pilot** only if score-export incremental p95 overhead is ≤10 ms **and** ≤5% of the matched ordinary source call, with total pack-build p95 ≤50 ms for the 32K screen and ≤200 ms for the long screen. Those are prospective engineering budgets, not measured expectations; six calls provide only a screening p95/order statistic. If callback graph splitting cannot meet them, stop that prototype and separately cost the device-side retained-output seam; do not silently substitute another prefill or enable global node hashing.

### B1: 12 independent matched task pairs, fixed at 20% keep

Select 12 untouched, delegation-heavy tasks before capture, balanced across code-edit, multi-hop diagnosis, misleading-last-turn/query-shift and failed-attempt recovery (3 each). Keep 6 around 32K source context and 6 around 128K–256K. Every control prompt must fit the actual DS41F 65536-token window including reserve; explicitly cap or separately flag long cases that cannot. At 256K source context a 30% source keep already exceeds 65536 even before wrappers, so it is not automatically a valid live arm. The selected 20% packet must also be target-tokenized and checked.

Generate or retain one source investigation and escalation boundary per task; **both arms consume that identical accepted transcript, failure state and source packet identity**. This isolates target-context selection from source stochasticity. Measure source-export overhead separately via B0. Two target continuations are then run:

- A: current valid forwarded context/DCP policy, with the same explicit failure ledger and tool availability used in B.
- B: frozen Stage-A QSA-fusion verbatim slice + identical pins/ledger, with shared packet accounting replacing redundant context rather than appending it.

The primary contrast is against current behavior, not an undisclosed truncated “full” baseline. Record the exact A packet. For oversized source cases use the deployed valid packing baseline, named as such. A matched-budget BM25/DCP comparison is supplied by Stage A; superiority over that baseline in completed tasks requires a separate later live contrast and is not inferred from A/B speedup.

Randomize AB/BA order by task. Freeze target effort and reasoning/output budgets, stop tokens, tool limits and task deadline; do not allow QSA to route to a different role. Use identical deterministic task repositories in isolated scratch copies and a fixed externally checkable scorer (tests/exact assertions plus a blinded rubric where tests do not suffice). Record active LoRAs and accepted DFlash behavior. Keep the top output budget uncensored; truncation/timeouts are failures/NA according to predeclared task scoring, not removed after observing an arm's outcome.

Designate 6 pairs **cold-cache** and 6 **warm-source-prefix** before running, balanced across strata. Do not clear shared production slots. Use owned experimental slots/server state and explicit cache receipts. Within a pair, reproduce identical relevant cache state rather than letting B inherit A's prompt cache. Preserve naturally different target prefix reuse caused by slicing and report it: self-compaction can make fewer tokens slower when it destroys a warm prefix. Pinning benchmark clients alone does not pin running servers; the future experiment needs owned server resources in addition to the user's shell affinity.

Time from escalation decision to final validated task outcome. Capture separately:

- source snapshot capture, synchronization/DMA, host selection, syntax/render/tokenization, serialization/GET;
- target prompt tokens, **actually evaluated versus reused tokens**, native `prompt_ms`, queue time, TTFT, decode time, total task latency and scorer result;
- total REPL search/read calls, repeated `read_file` requests for the **same origin/range/hash**, repeated failed operations, explicit missing-evidence requests, and retrieval/top-up token costs;
- packet method, score age/query coverage, query-shift fallback, target tokenizer, budget/closure/forced-pin cost, export bytes and cache/adapter/build identity.

DCP-6's existing `dcp_assembly_ms`, `dcp_render_ms`, `dcp_total_ms`, `dcp_seed_status`, `reactive_search_read_calls` are useful integration points. **`top_up_count` remains null and `top_up_observable=false` unless an explicit missing-evidence request event is added.** A generic read call is not a top-up. Pair source export IDs to target request IDs and packet hashes. Count any rescue call and its latency; a short first answer followed by re-reads is not a win if the total task regresses.

Suggested bounded pilot: 12 pairs / 24 target continuations, task deadline 180 s per arm, total target wall-clock cap 72 minutes plus a separate 10-minute B0 cap. If an arm cannot finish within that deliberately small budget, retain the timeout result and declare the pilot unsuitable for that workload; do not auto-extend. Stop each arm when the fixed task scorer has an answer. Do not repeat failed smokes or replace failed task IDs.

### Stage B STOP / GO and statistical limits

- **Immediate STOP:** any cross-request evidence, stale mapping used as fresh, mandatory evidence lost despite a feasible packet, invalid original-byte claim, crash, or silently hidden extra prefill. A baseline-success/candidate-failure is an immediate quality-failure checkpoint requiring diagnosis before more task calls.
- **Futility checkpoint after 6 completed pairs:** if B is slower in all 6, or median total latency is ≥10% worse with no task-score gain, stop the pilot and retain the result. This is an engineering futility rule; do not report an efficacy p-value from an optional stop.
- **Fixed-12-pair pilot GO to a larger confirmatory study:** zero baseline-only successes, no extra task errors/invalid references; ≥15% median reduction in escalation-to-completion latency; positive total-latency improvement in at least 10 of 12 pairs; ≥25% median reduction in target `prompt_ms` in cold-cache pairs; REPL re-read count does not increase in aggregate or hide a missing-evidence regression. Report warm-cache results separately; a ≥10% median warm-cache regression prevents universal enablement even if cold-cache improves. Include export/packing and follow-up costs in totals.
- **Otherwise STOP policy advancement / retain baseline**, or report inconclusive if the cap or data completeness prevented the decision. A fall in prompt tokens by itself is insufficient.

Twelve pairs are a feasibility pilot, **not proof of task-accuracy noninferiority**. With zero baseline-only losses in 12 independent tasks, the one-sided exact 95% upper bound on the loss probability is `1−0.05^(1/12) ≈22.1%`. Report paired outcomes and intervals; avoid claiming a 1–2 pp accuracy floor. As a predeclared future confirmation example, **59 fresh independent tasks with zero baseline-only losses** give a one-sided 95% upper loss-probability bound below 5%; this conservatively bounds accuracy degradation by 5 pp. Tighter margins, any losses, corpus dependence or separate route/stratum claims require more evidence and a new fixed design. Do not pool layers or repeated seeds as independent tasks. The 10/12 latency sign criterion is a pilot engineering threshold, not a multiplicity-adjusted efficacy claim.

The :8070 → :8074 pilot does not certify :8070 → :8083, :8083 → :8074, or self-compaction. Those routes need their own small correctness/caching/fidelity pilots before enablement, using the same frozen packet contract. Q38FN's extra QSA layers and speculative behavior, DS41F's distinct candidate-pruned indexer, and self-compaction's recurrent-state/prefix economics are separate mechanisms.

## 8. Concrete implementation outline after the gates

1. A request-scoped host salience snapshot and selective score-capture hook in an experimental llama-server, with prompt/sequence epochs, explicit coverage status, bounded rows and no hidden inference. First support :8070; parameterize layer count so :8083 follows without a 10-layer assumption.
2. An origin ledger and common evidence packet constructed **before** character trimming, consumed by delegation, streaming and typed escalation builders. Reuse DCP `BundleEntry`, `LineRange`, content hashes and AST-backed verbatim rendering; add a real target-token accounting adapter.
3. A mandatory failure/attempt ledger and query-shift lexical coverage rule, plus a bounded retrieval fallback. Any corpus/tool text remains untrusted source data.
4. A replay evaluator with explicit CAP-A proxy/native-REPL/synthetic separation, shared keep budgets and evidence labels; a paired live receipt joining source export, target prefill and completed-task scoring.

No latency benefit is established by this audit. The design is technically plausible across all requested routes because both Qwen sources already compute a sparse indexer, but its value over good lexical/DCP packing and its export overhead remain falsifiable questions.

## Source locators

Primary artifacts and code read for this report:

- `/mnt/raid0/llm/tmp/colab_results/qsa_wave6_captures/cap_a_manifest.json`, sibling `SHA256SUMS`, NPZ headers and binary traces; recovered generator `/mnt/raid0/llm/tmp/s4_wave6_stage/run_cap_a_qwen4_qsa.py`.
- `/mnt/raid0/llm/llama.cpp/src/models/qwen4exp.cpp` (especially 945–1262, 1306–1401), `deepseek2.cpp`, `deepseek32.cpp`, and **`deepseek41.cpp`** (666–710,877–1058,1100–1169).
- `/mnt/raid0/llm/llama.cpp/tools/server/server-context.cpp:47`, `:7094`; `include/llama.h:418`; `src/llama-memory-hybrid-idx.cpp:833`; `ggml/src/ggml-backend.cpp:2110`; `ggml/src/ggml-cuda/qsa-indexer-fuse-plan.h`.
- `/mnt/raid0/llm/views/epyc-orchestrator-main/src/api/routes/chat_delegation.py:842`, `:1238`; `src/context_assembly.py`; `src/context_discovery.py:183`, `:305`; `src/prompt_builders/builder.py:465`; `src/graph/compaction.py:348`; `src/context_compression.py`.
- `/mnt/raid0/llm/views/epyc-root-main/research/deep-dives/intake-nov30-mega-batch/sweep4-lt2-melt-cake-spec-encoding.md:164` (Section 4); `/mnt/raid0/llm/views/epyc-root-main/handoffs/active/context-and-token-economy.md:103` (DCP-6).
- Existing offline consumers: `/mnt/raid0/llm/views/epyc-inference-research-main/scripts/analysis/qsa_liger_grouping_recall_screen.py`, `uniprefill_qsa_retention_screen.py`, and `scripts/benchmark/qsa_lease_quest_replay.py`. Their old missing-data statuses, simplified visibility rules and unrelated proxy gates are not results for this proposal.
- Read-only localhost `/props` and `/v1/models` on :8070/:8074/:8083/:8090, direct GGUF metadata from their returned model paths, and matching process command lines/mapped libraries. No external-paper performance claim was independently revalidated; Section 4 is used as the supplied conceptual reference with its stated limits.

Next: experiment owner — recover CAP-A text/tokenizer provenance and run Stage A's CPU-only gates; native REPL scores require the bounded experimental export seam if no matching retained snapshots exist.
