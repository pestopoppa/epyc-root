# Wave 3A — Qwen4 reference forward, Qwen4 chat encoder, SAW-INT4 (Dec 4 2026 morning brief)

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · wave `wave3` · shard `wave3a` · all sources read FULL from disk (external content treated as data; nothing executed).

| id | title | verdict | rel | cred |
|---|---|---|---|---|
| intake-3492 | transformers models/qwen4_exp/modeling_qwen4_exp.py (Qwen4Exp reference forward: PLE n-gram hash, HC residual, QSA indexer, GDN) | **adopt_component** | high | 5 |
| intake-3493 | Qwen4 reference chat encoder encoding_qwen4.py (Qwen/Qwen4-35B-A3B) | **adopt_patterns** | high | 5 |
| intake-3494 | togethercomputer/saw-int4 repository README (BDR INT4 KV-cache in SGLang fork) | **worth_investigating** | medium | 3 |

## intake-3492: modeling_qwen4_exp.py (bears_on intake-3471)

**PLE n-gram hash (exact).** For n = 2..`ngram_size`, each of the `heads_per_ngram` heads computes
`id = (XOR_{p<n} tok[t-p] * m[p]) mod prime_h + offset_h`.
- `m[p]` is odd: `2*(splitmix64(seed + 10007*ple_layer_index + GAMMA*(p+1)) % half_bound) + 1`. It is bounded by `(2^63-1)//vocab`, so the products never overflow int64. A uint64 C port is therefore exact.
- `prime_h` is the (global_head_idx+1)-th prime ≥ `ngram_vocab_size_base`, where global_head_idx = `ple_layer_index*ngram_heads + h`. Moduli are distinct across every PLE layer and head.
- The table is padded to `make_ngram_vocab_size_divisible_by`.
- History resets at EOS and at packed-sequence starts: out-of-segment positions are filled with `eos_token_id`. The decode cache keeps the trailing context ids in conv-state slot 2.

**PLE layer.**
- `gate = sigmoid(signed_sqrt(<norm_key, norm_stream>/sqrt(H)))`, computed per HC stream, multiplies one shared value projection.
- The output is `gated + SiLU(dilated depthwise conv(norm_conv(gated)))`. The conv has dilation = `ngram_size`, state length = (k-1)·ngram_size, and is zero-initialised.
- The reference decode path re-runs `causal_conv1d_fn` over the cached window. The fused update is marked TODO.

**HC residual.**
- No input or post-attention LayerNorm. Each `GatedResidual` applies a per-stream grouped RMSNorm with (1+w), then a low-rank SiLU→sigmoid mix and a stream mean to form the sublayer input.
- Injection is `2·sigmoid(logit/hc_count)`, added to the **un-normed** streams.
- Embeddings are `repeat`ed hc_count× at entry. The final mixer (no combine) feeds `lm_head` directly; there is no final norm.
- **The brief's '4-branch' premise is NOT in the code**: `hc_count` is a config field (PARTIAL).

**QSA indexer.**
- Single indexer KV head. Keys are mean-pooled per `compress_ratio` group, then `k_layernorm`, then RoPE at the group-start position.
- Score = Σ_heads relu(q·k)/√d.
- The budget is counted in tokens over complete groups only. With `include_tail`, up to group_size-1 tokens of the open group are added *outside* the budget.

**Other.**
- The PLE table is "~95 GiB" (code comment; checkpoint not named) and is excluded from `device_map`.
- `mtp.*` weights are ignored on load.
- Attention uses a sigmoid output gate (q_proj emits 2×), q/k RMSNorm, and interleaved M-RoPE [11,11,10].

## intake-3493: encoding_qwen4.py (bears_on intake-3472)

**Anti-injection is structural.** Segments carry `allow_special`. Only scaffolding is True. All user, system and tool content, reasoning and tool schemas are tokenized with allow_special=False.

**Brief premise overturned/reattributed.** There is **no sanitize logic and no numeric control-token ID** in this file. The parser obtains the IDs for `<think>`, `</think>`, `<tool_call>`, `</tool_call>` and `<|im_end|>` from the tokenizer and asserts each is one distinct token. Sanitize behaviour belongs to the compat Jinja path (intake-3472).

**`parse_assistant_response_ids` semantics:**
- Truncates at the first `<|im_end|>`.
- Extracts reasoning only if ids[0] is `<think>`.
- Raises on unclosed blocks.
- Drops text between and after tool calls.
- Types values via bare `json.loads`, falling back to str, with **no schema**. A string arg `"75001"` therefore comes back as int.

**Tool-call body risk.** The body is unescaped XML-ish plain text, so `</parameter>` inside a value splits the value.

**Rendering:**
- `encode()` **always** prepends a `Reasoning effort is set to X.` system turn (default high). Tools attach to that turn, and a user system message becomes a second system turn.
- The generation suffix is `<|im_start|>assistant\n<think>` with no newline. Effort off pre-fills `</think>`.
- Historical assistant turns are outer-whitespace-stripped. Reasoning is preserved by default.

## intake-3494: saw-int4 README (bears_on intake-3476)

**Accuracy.** GPQA (Qwen3-4B-Thinking): BF16 66.6667, naive INT4 **0**, BDR K-only 65.8249.

**Throughput (1×H100, Qwen3-8B).**
- Long context, conc 64: job TPS 471 → 666 (+41.4%) and TTFT 44.8 s → 19.4 s.
- **But** in the same row, per-request output TPS goes 32.7 → 14.7 and mean E2E 76.91 → 90.46 s. The gain is admission capacity.
- Short context, conc 32: INT4 *loses* (3,687 vs 3,795; TTFT 225 vs 196 ms).

**Constraints.** MHA only, fa3 prefill (Hopper-only), Triton decode, and the CUDA `fast-hadamard-transform` extension.

**Gaps.** The k-means ablation table is unfilled and the reproduction bundle is TBD.

## Performance principles & Dual-HW applicability

| principle | source | EPYC 9655 (Zen 5, AVX-512, NPS4) | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4) |
|---|---|---|---|
| Overflow-free int64 multiplicative-XOR hash with prime moduli | 3492 | Precompute Lemire/Barrett constants per prime. AVX-512 has no 64-bit div; cost is negligible either way | Scalar 64-bit VALU or host-side. Negligible |
| Huge sparse PLE table, few rows per token | 3492 | Interleave across NPS4. Latency-bound gathers; measure share at np=1 | ~95 GiB > 64 GiB HBM, so keep it host-resident and send per-token gathered rows over PCIe (small); external PLE |
| Dilated depthwise conv (dilation=ngram_size) | 3492 | Strided tap gather. ggml_ssm_conv lacks dilation, so it needs a custom op or a view | Same; keep the conv state in registers/LDS per channel |
| QSA mean-pooled compressed keys + relu-sum top-k + tail | 3492 | Tail parity at group edges | f16 MFMA scoring fits 64 KB LDS (D4-W1A-05) |
| Structural anti-injection (parse_special=false per data span) | 3493 | Hardware-neutral | Hardware-neutral |
| Byte-stable render (effort turn, stripped history) for prefix-cache reuse | 3493 | Saves re-prefill at long ctx | Same |
| Rotate K (block-128 Hadamard) before INT4; rotate Q in-kernel | 3494 | AVX-512 FWHT: 8 zmm, 7 stages, negligible vs KV streaming | Wave64 FWHT via DPP/ds_swizzle, 2 elems/lane, no MFMA. INT4 unpack is VALU |
| INT4 KV gains = capacity at high concurrency | 3494 | Low-np lanes gain only KV bytes/token | Same; 64 GiB HBM capacity could matter for multi-slot serving |

## Per-claim ledger

| entry | # | status | correction | claim |
|---|---|---|---|---|
| intake-3492 | 0 | CONFIRMED | unaffected | PLE n-gram ids are a multiplicative-XOR hash: for an n-gram, mixed = XOR over positions p of (token[t-p] * layer_multipliers[p]); id = mixed mod head_vocab_size[h] + head_offset[h]. |
| intake-3492 | 1 | CONFIRMED | unaffected | Each n-gram head gets its own prime vocabulary: size = the (global_head_idx+1)-th prime at or above ngram_vocab_size_base, where global_head_idx = ple_layer_index*ngram_heads + head_idx, so no two heads in any PLE layer share a modulus. |
| intake-3492 | 2 | CONFIRMED | unaffected | Per-layer multipliers are odd splitmix64 outputs seeded by seed + 10007*ple_layer_index and bounded by (2^63-1)//vocab_size, so token*multiplier never overflows signed int64. |
| intake-3492 | 3 | CONFIRMED | unaffected | The n-gram history resets at EOS (and at packed-sequence starts): shifted positions before the segment start are replaced by eos_token_id, and the cache keeps the trailing n-gram context ids (EOS-padded) in an extra conv-state slot. |
| intake-3492 | 4 | CONFIRMED | unaffected | The PLE short conv is a depthwise conv over hc_count*hidden channels with dilation = ngram_size, state length (kernel-1)*ngram_size, SiLU activation, zero-initialised weights, applied to the normed gated value and added to the un-normed gated value. |
| intake-3492 | 5 | CONFIRMED | unaffected | The PLE gate is a signed square root of (normed key . normed stream)/sqrt(hidden), passed through sigmoid; one shared value projection is broadcast to every hyper-connection stream. |
| intake-3492 | 6 | PARTIAL | narrowed | Hyper-connection residual: a grouped RMSNorm (per stream, (1+w) weight) feeds a low-rank SiLU/sigmoid mixer whose stream-mean is the sublayer input; injection weights are 2*sigmoid(logit/hc_count); the residual adds to the UN-normed hyper_input. The stream count is config hc_count, not a constant in the code. |
| intake-3492 | 7 | CONFIRMED | unaffected | Embeddings are repeated hc_count times at entry, there is no per-layer input_layernorm, and the final hyper_connection_mixer (no combine) output goes straight to lm_head with no separate final norm. |
| intake-3492 | 8 | CONFIRMED | unaffected | QSA indexer keys are mean-pooled over compress_ratio-token groups, then k_layernorm, then RoPE at the group-start position; group score = sum over indexer heads of relu(q.k)/sqrt(index_head_dim). |
| intake-3492 | 9 | CONFIRMED | unaffected | QSA tail handling: the budget counts tokens over complete groups only, and with include_tail=True up to group_size-1 tokens of the unfinished group are attended outside the token budget. |
| intake-3492 | 10 | CONFIRMED | narrowed | The PLE n-gram embedding is ~95 GiB in the reference checkpoint and is deliberately kept off the accelerator device_map. |
| intake-3492 | 11 | CONFIRMED | unaffected | The reference ignores mtp.* weights on load and its PLE decode path recomputes the dilated conv via causal_conv1d_fn over the cached window (fused update path is a TODO). |
| intake-3493 | 0 | CONFIRMED | unaffected | Anti-injection is structural: rendered conversation is a list of segments; only protocol delimiters are tokenized with allow_special=True, and all data (user/system/tool content, reasoning, tool schemas) uses allow_special=False. |
| intake-3493 | 1 | CONFIRMED | reattributed | encoding_qwen4.py has no sanitize step and no hard-coded control-token IDs: the parser discovers <think>, </think>, <tool_call>, </tool_call>, </im_end/> IDs from the tokenizer and requires each to be one distinct token. |
| intake-3493 | 2 | CONFIRMED | unaffected | The tool-call body (<function=...>, <parameter=...>, values) is one allow_special=False data segment with no escaping, so a value containing '</parameter>' or '</function>' is rendered verbatim. |
| intake-3493 | 3 | CONFIRMED | unaffected | parse_assistant_response_ids types arguments by json.loads on each parameter value, falling back to the raw string; it applies no tool schema, so a string-typed value that looks like JSON becomes a non-string. |
| intake-3493 | 4 | CONFIRMED | unaffected | The parser truncates at the first </im_end/> ID and extracts reasoning only if the body starts with the <think> ID; malformed or unclosed think/tool blocks raise ValueError. |
| intake-3493 | 5 | CONFIRMED | unaffected | Text between consecutive tool calls and after the last </tool_call> is silently dropped: after each call the parser jumps to the next <tool_call> ID. |
| intake-3493 | 6 | CONFIRMED | unaffected | encode() always inserts a 'Reasoning effort is set to X.' system turn at the front (default high when both controls are None), and tools attach to that first system turn, so a user system message becomes a second system turn. |
| intake-3493 | 7 | CONFIRMED | unaffected | The generation prompt ends with '</im_start/>assistant\n<think>' with no padding newline; with effort off it pre-fills '</think>'. |
| intake-3493 | 8 | CONFIRMED | unaffected | Every historical assistant turn renders exactly one tight think block, with outer whitespace stripped from reasoning and content; preserve_thinking defaults to True, so all past reasoning is kept. |
| intake-3494 | 0 | CONFIRMED | unaffected | On GPQA with Qwen3-4B-Thinking-2507 (temp 0.6, 32k), BF16 KV scores 66.6667, plain INT4 KV scores 0, and BDR (K-only) INT4 scores 65.8249. |
| intake-3494 | 1 | CONFIRMED | unaffected | The BDR serving path supports MHA models only (no MLA) and assumes an fa3 prefill backend and a triton decode backend. |
| intake-3494 | 2 | CONFIRMED | unaffected | Install requires Dao-AILab fast-hadamard-transform built from git. |
| intake-3494 | 3 | CONFIRMED | unaffected | Long context D(16384,1024) at concurrency 64: job output throughput is 471 tok/s for BF16 vs 666 for INT4 and 663 for INT4+BDR, with mean TTFT 44,798 ms vs 19,398 ms. |
| intake-3494 | 4 | CONFIRMED | narrowed | In the same row, per-request output throughput falls from 32.7 (BF16) to 14.7 (INT4) tok/s and mean E2E rises from 76.91 s to 90.46 s: the INT4 gain is admission capacity, not per-request decode speed. |
| intake-3494 | 5 | CONFIRMED | unaffected | Short context D(256,1024) at concurrency 32: INT4 is slower than BF16 (3,687 vs 3,795 output tok/s; TTFT 225 vs 196 ms). |
| intake-3494 | 6 | CONFIRMED | unaffected | All speed results are from 1x H100 80 GB, TP=1, Qwen3-8B, using genai-bench. |
| intake-3494 | 7 | CONFIRMED | unaffected | The k-means / k-means+BDR ablation accuracy table is unfilled and the full reproduction bundle URL is TBD. |

## Derived actionables

| ledger_id | entry | disposition | owner | action |
|---|---|---|---|---|
| D4-W3A-01 | intake-3492 | immediate | qwen4-bringup | Write a golden unit test for the llama.cpp qwen4exp PLE hash. Use reference _build_layer_multipliers, the _find_nth_prime_after sizes/offsets and _shift_right_ignore_eos (run sandboxed, CPU, taskset 24T quarter-box) to emit ngram_ids for a 4k-token corpus with embedded EOS and packed boundaries. Require exact equality with our C hash, per PLE layer and per head. |
| D4-W3A-02 | intake-3492 | immediate | qwen4-bringup | Before the D4-W2A-01 KLD oracle, extract hc_count, ngram_size, heads_per_ngram, ple_conv_kernel_size, ple_layer_ids, seed, ngram_vocab_size_base, make_ngram_vocab_size_divisible_by, indexer_compress_ratio and indexer_budget from the Qwen4-35B-A3B config.json. Assert that the GGUF KV metadata matches. |
| D4-W3A-03 | intake-3492 | immediate | llama-fork (S1 GPU / S2 CPU) | QSA tail-parity test: for prompt lengths not divisible by compress_ratio, and across decode steps that cross a group boundary, compare the llama.cpp attended KV index set against the reference select_compression_indices (include_tail=True). Run on CPU and on gfx90a. |
| D4-W3A-04 | intake-3492 | monitor | qwen4-bringup | PLE residency plan: on MI210, keep ngram_embedding host-resident and transfer per-token gathered rows (n_ple_layers*ple_embed_dim bf16) over PCIe, overlapped with layer compute. On EPYC, interleave the table across NPS4 nodes. Measure gather latency share at decode (np=1, 24T and 96T). |
| D4-W3A-05 | intake-3492 | knowledge_only | qwen4-bringup | Record that the transformers reference drops mtp.* weights. Any Qwen4 MTP speculative path needs its own acceptance-rate gate rather than reference-logit parity. |
| D4-W3A-06 | intake-3493 | immediate | sec-art-4 | Extend the SEC-ART-4 gate (D4-W2A-03). (a) Feed tool-arg values containing '</parameter>', '</function>' and '<parameter=x>' through llama.cpp's qwen4 chat parser and through the reference parser, and record the divergence. (b) Typed-args test: a string-schema arg whose value is '75001', 'true' or 'null' must remain a string after orchestrator parsing. Apply schema typing ourselves, never bare json.loads. |
| D4-W3A-07 | intake-3493 | immediate | qwen4-bringup | Render-parity test: llama-server /apply-template versus reference render_string for (no system, user system, tools, effort off/low/high/xhigh, multi-turn with reasoning). Require byte-identical output, including the injected effort system turn and the '<think>' generation suffix with no newline. |
| D4-W3A-08 | intake-3493 | knowledge_only | qwen4-bringup | Orchestrator tool-call consumer: treat text after the first <tool_call> as discarded, consistent with the reference. Do not surface or act on inter-call prose. |
| D4-W3A-09 | intake-3494 | monitor | kv-cache-program.md | If D4-WAVE2B-02 shows K-Hadamard reduces KLD at q4_0 KV: implement a fused wave64 128-pt FWHT (DPP/ds_swizzle, 2 elems/lane) in the llama.cpp HIP K-cache write path plus in-register Q rotation, and an AVX-512 FWHT on CPU. Gate on KLD vs A/A floor and tok/s with shape (np, ctx 32k). |
| D4-W3A-10 | intake-3494 | knowledge_only | kv-cache-program.md | Annotate intake-3476: the +41.4% long-context TPS is batch-admission capacity at conc>=16 on 80 GB. Per-request decode TPS and mean E2E regress. Do not cite it for single-stream lanes. |

## Dive-surfaced sources

| source | bears_on | recommend | settles |
|---|---|---|---|
| https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json | intake-3492 | ingest-and-dive | Actual hc_count, ngram_size, ple_conv_kernel_size, ple_layer_ids, seed, indexer budget/ratio |
| https://github.com/huggingface/transformers/blob/main/src/transformers/masking_utils.py | intake-3492 | ingest-and-dive | How topk indices plus the -1 padding become the attention mask, and the cache update_compressed_states semantics for QSA |
| https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/tokenization_qwen4.py | intake-3493 | ingest-and-dive | Numeric control-token IDs and exactly how allow_special=False treats special-looking substrings |
| https://github.com/togethercomputer/saw-int4/blob/main/docs/bdr_env_vars.md | intake-3494 | ingest-and-dive | HADAMARD_ORDER constraints vs head_dim, and the ROTATE_V semantics |
| https://github.com/togethercomputer/saw-int4/tree/main/third_party | intake-3494 | ingest-and-dive | INT4 packing layout, scale/zero format, and where Q is rotated in the decode kernel (needed to design the wave64 port) |

## What NOT to overclaim

- **intake-3492**: This file is the bit-exact spec for porting Qwen4Exp PLE/HC/QSA to llama.cpp: the hash is pure int64 with no overflow (safe to port as uint64), and every modulus/multiplier is derivable from config (seed, vocab_size, ngram_size, heads_per_ngram, ngram_vocab_size_base, ple_layer_ids) — unit-test our C port against it before any KLD run. Do NOT assume hc_count=4, a kernel size or a dilation: read them from the checkpoint config. Do NOT treat it as perf evidence or as an MTP oracle (mtp.* is dropped on load).
- **intake-3493**: For SEC-ART-4 the reference guarantees only that data cannot become control IDs. Our llama.cpp path must reproduce that with parse_special=false on every data span. The weak spots are the XML-ish tool-call body and json.loads typing, not control IDs. Do NOT claim this file defines numeric IDs or sanitize semantics. Do NOT rely on text after a tool call surviving parse.
- **intake-3494**: BDR's accuracy rescue is real for group-128-style INT4 KV. Its throughput story, however, is about fitting more concurrent long-context requests on an 80 GB H100, not about faster per-token decode. On our low-concurrency llama.cpp lanes, take only the K-rotation principle and gate it on KLD vs q4_0/q8_0 KV. Do NOT port the SGLang fork. Do NOT quote +41% as a decode speedup.

Anchors: 42/42 pass `check_quote.py` (found=true, numeric_ok=true; SHA-256 recorded in JSON).

Artifact audit: clean
