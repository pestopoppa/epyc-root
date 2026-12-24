# Stage-2b Wave-1 dive — worker w1a (run intake-20261224-dec24, policy stage2-quality/v1)

Lane head `c84f3f5b7`; local llama.cpp grounding at `b50185a54` (production-consolidated v13.1). All three entries were read to 100% receipt coverage (`receipts/w1a_reads.json`), together with each one's extra artifact (config.json, pr.diff, collection_api.json).

<!-- ENTRY: intake-4516 -->
## intake-4516 — deepseek-ai/DeepSeek-V4.1-Flash-1214 (HF model card + config.json)

**Verdict: worth_investigating · relevance high · novelty medium · dive-verified (19 anchored claims)**

### What it is
This is the upstream model card for the 1214 checkpoint. The ISTA GSQ-RCO GGUF in intake-4500 (Wave 0, w0a) quantizes this checkpoint. The card says 1214 builds on DeepSeek-V4.1-Flash and DeepSeek-V4.1-Flash-1017 and "systematically" addresses limitations of earlier versions. The rest of the card covers prompt encoding, a minimal-inference pointer, recommended sampling settings, the MIT license for both the repo and the weights, and a citation titled *"DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression"*. The front matter tags the model `image-text-to-text`, and config.json backs this up with a full `vision_config` (32 layers, hidden 1024, patch 14, max 1024 image tokens, downsample 3).

### Quantitative findings (publisher-reported)
The benchmark table compares 1214 with 1017 and four external models. 1214 beats 1017 on every row:

| Benchmark | 1214 | 1017 | Δ |
|---|---|---|---|
| Terminal-Bench 4.1 | 61.1 | 39.2 | +21.9 |
| Terminal-Bench Science 0.1 | 46.5 | 11.3 | +35.2 |
| SWE-sweep | 13.1 | 4.9 | +8.2 |
| OSWorld V2.1 (offline subset*) | 83.3 | 74.9 | +8.4 |
| THU-ResearchMath | 65.7 | 42.7 | +23.0 |

The footnotes change how far these numbers can be trusted, so they are recorded as separate claims:
- The coding-agent rows were run on the Claude Code harness. This is a harness the model was clearly tuned against, so the numbers may not carry over to a different agent loop such as our orchestrator.
- On OSWorld, starred scores come from the official offline subset of 82 tasks. Unstarred cells are copied from other vendors' reports. Only the starred columns (both DS columns, GPT 6.2 Sol, Claude Opus 5.5) share a protocol. Competitor scores like Minimax M4 at 80.0 are not comparable with 1214's 83.3.
- THU-ResearchMath is private, with 65 problems, so nobody outside can reproduce it.

The efficiency claim is behavioural. 1214 keeps total output length about the same but uses parallel tool calling to cut round trips and wait time. The Pareto figure (`assets/dsv41_pareto.png`, DeepSWE v1.1 and Terminal-Bench 4.1, performance vs wall-clock) is an image asset, so its values are outside the extracted text. The claim is therefore anchored only to the prose.

### Mechanism (from config.json)
The architecture is `deepseek_v41`: 40 layers, hidden 5120, and 384 routed experts plus 1 shared expert. Six experts are active per token, selected with sqrt-softplus scoring and noaux_tc top-k, with a routed scaling factor of 1.5. Attention is MQA (64 query heads, 1 KV head) with head_dim 512, low-rank Q (1280) and grouped low-rank O (1024 × 8 groups).

The "KV cache compression" in the citation title shows up as a per-layer `compress_ratios` vector:
- ratio 0 on layers 0–1 and the last three;
- ratio 2 on layers 2–19;
- ratio 1 on layers 20–39.

It is combined with:
- KV sharing from source layers [2, 8, 14, 20];
- a 32-head × 128-dim indexer that keeps the top 512 entries, sourced from eight layers;
- candidate-block selection at layer 20 (top 2048 blocks of 8 tokens);
- a 128-token sliding window.

Two n-gram Engram tables sit on layers 1 and 14, each with about 384M rows, 8 heads × 256 dims and n-grams up to 4. The built-in DSpark drafter has 3 next-n layers targeting layers 37–39, block size 5, Markov rank 256 and its own 128-expert top-3 MoE. Weights are FP8 with 32×32 blocks and ue8m0 scales; the experts are FP4. The model uses YaRN ×16 over a 65,536 base context to reach 1M tokens.

### MI210 / Zen 5 transferability
Our llama.cpp `b50185a54` already has `LLM_ARCH_DEEPSEEK41` and `LLM_ARCH_DEEPSEEK41_DSPARK`. The `deepseek-v41-flash-evaluation` handoff already prepared a matched DS41F-1214 AD-MXFP4 harness, completed 2026-12-17 as DS41F-1214-GAP-96T-DSPARK-PREP-1, with:
- a 48T vs 96T split;
- a DIMM thermal guard;
- a gate that rejects the 1017 DSpark drafter on 1214.

That handoff records 91.47–94.02 GiB of VRAM plus 24.32 GiB of host Engram RAM for the local 1214 build. This does not fit on one 64 GB MI210, so the realistic shapes are a two-GPU split or a `-ncmoe` hybrid with Zen 5.

gfx90a has no FP8 MFMA, which is not a blocker here: FP8 and FP4 weights are already converted offline (AD-MXFP4, or the GSQ-RCO IQ types from intake-4500). On Zen 5, decode is DDR5-bandwidth-bound on 6 of 384 experts per token. The Engram tables are sparse reads of one row per token and should sit in NPS4-interleaved host memory or the page cache.

This card mainly confirms that 1214 is the right DS41F target. It adds two facts we did not have: (a) the parallel-tool-call behaviour change and (b) that `encoding/encoding.py` is the authority on the prompt format, not the Jinja template.

### Recommendations
1. **w1a-A1**: Build a golden prompt-render test. Render conversations with `encoding.py`, compare token IDs against our llama.cpp chat path for the DS41F-1214 GGUF, and cover parallel tool calls, numeric reasoning effort, mid-conversation system messages and images. If the Jinja template drifts from encoding.py, agentic quality would drop with no visible error.
2. **w1a-A2**: When the matched 1214 harness runs, record tool-call round trips and wall-clock per task as well as tokens, since that is the axis the card says improved.
3. Keep the 1017-DSpark rejection in place. The 1214 drafter's config (block 5, rank 256, 128 experts) is the one to test.

<!-- ENTRY: intake-4517 -->
## intake-4517 — ggml-org/llama.cpp PR #32381 "chat : implement inkling parser"

**Verdict: adopt_patterns · relevance medium · novelty medium · dive-verified (10 anchored claims)**

### What it is
This is a one-commit PR by aldehir (commit 83d885a). It was approved by ngxson and merged as `4ddf2b9` on Nov 16, 2026, with 30 checks passing. It implements a chat parser for Inkling 1 and 2 and depends on #32366 (sorted-key `tojson`, which the Inkling templates need). The author disclosed AI use. A downstream sync summary on the same page puts the change at `inkling.cpp +165` replacing a deleted `inkling2.cpp (-46)`. The diff confirms those sizes exactly.

### Mechanism (from the diff)
- **Template detection.** A template is treated as Inkling if it contains both `<|message_user|>` and `<|content_image|>`. The old Inkling-2-only `split_media` call in `common_chat_templates_apply_jinja` is removed and folded into the new init function.
- **Block grammar.** An assistant turn is a list of `<|message_model|>` blocks, each closed by `<|end_message|>`. A block is a thinking block (`<|content_thinking|>…`), a text block (`<|content_text|>…`), or a tool block (`NAME<|content_invoke_tool_json|>{"name":NAME,"args":{…}}`).
  - Each tool gets its own PEG rule, which binds the name in both places.
  - Arguments are parsed with a JSON-aware rule, so an `<|end_message|>` inside a string argument does not end the block. A dedicated test covers this.
  - Tool calls must be the last blocks of the turn. With `parallel_tool_calls`, any number of header+tool blocks can follow.
- **Lazy grammar.** The grammar is active only for tools or response_format, and it is eager only when the output is forced (response_format, or `tool_choice=required`). Otherwise it is lazy, with these triggers:
  - pattern `<\|message_model\|>([^<])`: a header followed by a tool name rather than a content token;
  - for Inkling 1, whose first header is part of the generation prompt, a full-pattern trigger `[^<]+` (skipped for continuations).
- **Grammar trigger fix.** In `llama_grammar_trigger_pattern::find`, a failed `std::regex_match` on a full-pattern trigger now returns `npos` instead of falling through to the search-anywhere path. The reason given is that some `std::regex` implementations match `^`/`$` at line breaks. The author ties the problem to Windows.
- **Continuation.** For `continue_final_message`, the parser rebuilds the generation prompt from the partial message, reopening the thinking block and/or the text block.
- **Media split.** `inkling_split_media` rewrites `<header><|content_text|>{media}text<|end_message|>` into separate media and text blocks, so mtmd opens the media block itself.
- **Templates and tests.** Two Jinja templates are added: Inkling, 129 lines, and Inkling-2-Small, 130 lines. Their `reasoning_effort` maps none/minimal/low/medium/high/max to 0.0/0.1/0.2/0.7/0.9/0.99, and Small also has xhigh at 0.99; the default is 0.9. `test-chat.cpp` adds 12 cases looped over both versions, covering content, thinking, reasoning_format NONE, truncation, single/parallel/forced tools, end-token-in-string and response_format.

### Post-merge signals (from the PR timeline)
- A contributor found that with Inkling 2 Mini, requests that pass a raw grammar come back with empty content, "because nothing starts the reply in the text block". The proposed fix is #32745.
- #32818 reports a tool-call grammar crash with thinking off ("unexpected empty grammar stack"). It is now closed.
- Downstream forks backported the PR: Unsloth, qvac-fabric (which "removes only the split_media call" on their branch), 1bit-MONSTER, and a RISC-V vendor fork. This is good evidence that the parser is stable enough to cherry-pick.

### Local grounding and transferability
Our fork at `b50185a54` has its own `common_chat_params_init_inkling` in `common/chat.cpp:2251`. It uses `standard_json_tools`, a `<|content_model_end_sampling|>` terminator and an until-one-of tool block. It sets preserved tokens and `thinking_end_tag`, but its body sets no `data.grammar` or `grammar_triggers`, so tool arguments and response_format are parsed but never constrained during generation. It also has no media-split step. Our `llama-grammar.cpp:402` still falls through after a failed full match.

On Linux with libstdc++, the default ECMAScript `^`/`$` anchor at string boundaries, so the fall-through is probably harmless for us. The early return is still a 2-line defensive port.

The change touches only the chat layer and host-side sampling, so it behaves the same on the HIP gfx90a build and the Zen 5 CPU build. Lazy triggering keeps per-token grammar cost off plain-text turns, which matters on CPU decode where sampling shares cores with the matmuls.

### Recommendations
- **w1a-A3** (monitor, pending Inkling serving): port the lazy tool-call grammar and the per-tool name binding into our parser, and add the grammar early return. Import upstream's 12 test cases plus regression tests for #32745 and #32818.
- Use the same pattern of a header trigger followed by a non-content token to check our DS41 parser's tool-call grammar, since 1214 relies more on parallel tool calls.

<!-- ENTRY: intake-4519 -->
## intake-4519 — ISTA-DASLab HF collection "GSQ-RCO-GGUF"

**Verdict: worth_investigating · relevance high · novelty medium · dive-verified (10 anchored claims)**

### What it is
This is ISTA-DASLab's collection of GSQ-quantized, RCO-allocated GGUF builds, described as "Non-uniform GGUF quantizations via GSQ + RCO: per-tensor mixed precision in standard GGUF form". It was last updated 2026-12-23 and had 173 upvotes when retrieved. The API extra lists nine repos:

| Repo | Pipeline | numParameters (API) | Downloads | KB |
|---|---|---|---|---|
| Qwen3.8-Flash-Next-GSQ-RCO-GGUF | image-text-to-text | 176,943,899,520 | 8,101,866 | intake-2206 |
| Qwen4-35B-A3B-GSQ-RCO-GGUF | image-text-to-text | 20,480,458,752 | 6,850,627 | intake-3629 |
| DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF | text-generation | 196,613,849,600 | 1,529,566 | intake-2518 |
| Qwen3.8-27B-GSQ-RCO-GGUF | image-text-to-text | 26,895,998,464 | 1,320,472 | intake-2481 |
| Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF | image-text-to-text | 116,514,464,640 | 1,152,389 | **new** |
| Inkling-2-Mini-GSQ-RCO-GGUF | text-generation | 26,070,385,152 | 559,709 | intake-3038 |
| Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF | image-text-to-text | 27,854,794,240 | 304,744 | new (base in intake-4343) |
| DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-GGUF | image-text-to-text | 196,613,849,600 | 229,825 | new |
| DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF | image-text-to-text | 196,613,849,600 | 57,162 | intake-4500 (this run) |

### Findings
1. **HF parameter counts for these GGUF repos are artifacts of file metadata.** Both DeepSeek builds show exactly 196,613,849,600 parameters, which is the Engram-table count (196.6B) that intake-4500 reports for the shared Engram GGUF. The model itself has 763.2B parameters. Qwen4-35B-A3B shows 20.48B against an implied ~35B total. Any intake or sizing heuristic that reads `numParameters` from GGUF repos will misjudge size (w1a-A5).
2. **The Qwen3.8-Flash-Next Coder build is the one item worth expanding.** It shows 116.51B parameters against 176.94B for the general build, a gap of about 60.4B. That points to expert pruning or a different shard layout. Q38FN is a lineup root with an active ceiling program, and a pruned coder MoE would directly cut active-expert bytes per token on bandwidth-bound Zen 5 decode. It could also let both MI210s hold the model at a higher bpw. The collection page cannot tell pruning apart from a layout artifact, so the card is queued for Wave 2 (w1a-A4).
3. **The DS-1017 Coder build is based on a superseded checkpoint.** The DS41F target is now 1214 (intake-4516/4500), so this build would only be a regression baseline.
4. **Muse-Glimmer-1.5-30B** gives the vision-chat lane a GGUF option beside the Strata build in intake-4343. It is deferred to that lane's next candidate sweep.
5. Downloads favour the 35B-A3B and Q38FN builds by an order of magnitude. That suggests these GGUF layouts are the ones being exercised in the wild, which is useful when choosing builds to test.

### MI210 / Zen 5 transferability
Every item is a standard GGUF, so whether it runs on our hardware depends on which quant types have kernels. The w0a/intake-4500 grounding applies:
- HIP has MMQ instances for Q1_0, IQ1_S and IQ2_*, but IQ1_M only has mmvq.
- Zen 5 iqk has tiled GEMM for IQ1_S, IQ1_M and IQ2_*; Q1_0 runs on a row-wise vec_dot.

Sizing:
- 27B-class dense builds at 2–4 bpw fit one 64 GB MI210 with room for KV cache.
- The 177B Q38FN and the DS41 builds need both MI210s or a `-ncmoe` hybrid.
- On Zen 5, bpw sets the active-expert bytes per token and therefore the decode ceiling. Local MI210/EPYC empirical evaluation of any new build is deferred to Stage 4 and gated on KLD against the A/A floor, consistent with the faster-at-equal-quality policy.

### Recommendations
- **w1a-A4**: read the Q38FN-Coder card in Wave 2. If it is pruned, add a low-bit arm to the coder quant decision with a KLD gate and a coder-suite gate.
- **w1a-A5**: stop trusting HF `numParameters` for GGUF repos in intake heuristics.
- Keep this collection as the watch point for ISTA GGUF releases. A 1214 Coder build, if it appears, should reopen the DS-1017-Coder skip.

## Expansion summary
84 candidates were triaged. That is the 48 sidecar candidates plus 36 page links the auditor also flags: fork commits, issues and site chrome. One candidate is expanded to Wave 2: `hf:model:ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF`. The other 83 were skipped, each with a valid `skip_reason`, a predicate and a recheck condition:
- **already_expanded:** KB ids 2118, 3228, 2812, 2813, 2815, 2206, 2481, 3629, 3038, 2518, 2472, 2465 and the ISTA method sweep, plus intake-4500 in this run.
- **duplicate_alias:** the PR's own commit and compare views, and downstream fork cherry-picks of 4ddf2b9.
- **baseline_or_dependency:** #32366, #32354, #32294, #32429, #32657, lemonade, and the parser follow-ups #32745/#32818, which reopen when w1a-A3 activates.
- **outside_authorized_scope:** site assets, login/docs links, the version bump, the NVFP4 converter, training-side collections, Muse-Glimmer GSQ (owned by the vision-chat sweep) and the draft #31809.
- **concrete_technical_nontransfer:** DS-1017 Coder, the RISC-V fork sync.
- **unavailable:** one template placeholder.
