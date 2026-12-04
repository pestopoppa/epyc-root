# Wave 1A — Qwen4-35B-A3B core, llama.cpp PR #33626, ggml-org GGUF, RadixArk DFlash2

lane_head `5c00afcea55ad5593770f39084647bcb210fd2de` · fork grounding `epyc-llama production-consolidated-v11 @ 32a68f0` · 2026-12-04
Sources were read in full from `/mnt/raid0/llm/tmp/dive-dec04-2026/sources/` and `repos/`. All 32 claim anchors pass the verbatim check and the numeric check. The spec's `check_quote.py` was missing from the dive dir, so I rebuilt it from `scripts/vidya/machine_anchor.numeric_agreement` and `canonical.normalized_quote`.

## Settled questions

**Q1: Parameter count.** I rebuilt the split by arithmetic from `config.json`.
- Routed experts: 40 × 256 × 3 × 2048 × 512 = **32.21B**.
- GDN: 30 layers × ~33.6M = 1.01B.
- QSA (gated Q): 10 layers × ~27M = 0.27B.
- Shared experts: 0.13B.
- Token embedding and untied head: 0.51B each.
- ViT: ~0.41B.
- Total: ~**35.1B**.

How the published figures fit:
- The card's **"3B active"** is the text path excluding embeddings and vision, ≈2.94B. Use this figure for bandwidth math.
- The blog's **"~3.8B active"** counts every parameter that is not a routed expert (embeddings, ViT) plus 8 routed experts, ≈3.87B. This is an accounting difference, not a contradiction.
- The **PLE table** is 10,000,000 × 2048 = 20.48B. It is read as 16 rows per token, so it costs capacity, not bandwidth.
- The **"2B MTP"** matches the BF16 sidecar: 3,763,560,448 B = 1.88B parameters. That is more than one MoE layer (~0.84B), so the sidecar probably carries its own copy of the embedding and output head. This is inferred, not checked against the tensor list.

The rest of the architecture matches the config exactly:
- 10 × (3 GDN + 1 QSA) layers.
- QSA: 16 Q / 2 KV heads, head_dim 256, 64 RoPE dims.
- Indexer: 4 query heads / 1 key head at 128 dims. The budget is 2048 tokens = 512 blocks of 4 tokens, plus up to 3 tail tokens.
- 4-branch hyper-connection (HC) residual, rank 256.
- Context window: 1,048,576.

**Q2: What PR #33626 changes relative to our fork (32a68f0).** The PR has 9 files, +451/−10, no kernels and no new arch: `Qwen4Moe*`/`Qwen4*` map onto `qwen4exp`.

Deltas:
- **(a)** `case 40 → LLM_TYPE_35B_A3B`. Our fork has only `case 48` (L107).
- **(b)** Guard `max(n_expert_used,1)`. Ours has no guard (L159).
- **(c)** Dense-FFN path when `n_expert==0`, replacing the assert at L1271. This serves dense Qwen4 variants; the 35B-A3B does not need it.
- **(d)** `tokenizer_pre "qwen4"` → QWEN35 **plus `ignore_merges=true`**. Our fork has neither (L2217).
- **(e)** Converter changes:
  - fallback to `tokenizer-compat/`
  - detection of `qwen4` via `ignore_merges`
  - `compress_ratios` now `0 if linear_attention`
  - `ple_layer_ids` guarded with `.get()`
- **(f)** Chat changes: compact `<think></think>` parsing, the `<|im_start|>tool\n` role, `reasoning_effort "off"`, and the Qwen4 Jinja template.

**Two premises are OVERTURNED:**
- **PLE conv1d `{k,1,hc_dim}`:** the `{k,1,hc_dim}`+`TENSOR_ALLOW_RESHAPE` line is unchanged context in this PR. It came in with upstream **#33380** (7dca4a8da).
- **HIP lightning indexer:** the `!GGML_USE_HIP` gate in `lightning-indexer.cu` exists only in our fork. At the PR base 45b8962 the indexer was rewritten on `ggml_cuda_mma` tiles and has no HIP gate.

Also, `test_qsa_sparse_attn` no longer exists at the base; it is `test_topk_qsa` there, and `qsa-sparse.cu` was deleted. The base is **not** an ancestor of 32a68f0:
- Merge-base: a8dc0e326 (2026-07-16).
- 2,923 upstream commits in between.
- 1,358 changed lines in `qwen4exp.cpp`.

So cherry-picking #33626 alone will not load the ggml-org GGUFs. The fix is a full qwen4exp sync covering #33380, #33626, #31185 and the indexer rewrite.

**Q3: MI210 and CPU fit.** The **"PLE ≈ 11.5 GB quantized" premise is OVERTURNED.** The shipped PLE is 21.8 GB in Q8_0/Q6_K and 14.1 GB in Q4_K_M (Q5_0). 11.5 GB would require a 4.5 bpw PLE we would have to build ourselves.

MI210 options (64 GiB = 68.7 GB HBM):

| Placement | HBM used | Headroom | KV capacity |
|---|---|---|---|
| Q8_0 without PLE (37.6 GB) + MTP Q8_0 (2.02 GB) | 39.6 GB | ~29 GB | One 1M-token sequence: QSA KV 20,480 B/token f16 ≈ 21.5 GB, indexer ≈ 0.7 GB, GDN state 63 MB |
| Q8_0 including PLE | ~61.4 GB | ~7 GB | ~330K tokens |

- **Recommendation:** Q8_0 with the PLE host-resident. Moving the gathered rows over PCIe costs about 32–64 KB per token, which is negligible.
- **Flag name:** the card says `--lazy-mode auto`; our fork's flag is `--tensor-read-lazy` (auto = tensors > 4 GiB).

EPYC quarter box (24 threads):
- Roofline estimates, not measured (np=1, tg): Q4_K_M ~65–75 tok/s, Q8_0 ~40 tok/s.
- Key roles use Q8_0/Q6_K, under the "no Q4 on key roles" rule.
- Q4_K_M or a self-built IQ4_XS are for non-key lanes only. Build IQ4_XS from the BF16 GGUF with the published imatrix (389 MB), keep `hc_*`/`ssm_*`/`ple_conv1d` in BF16, and gate it on KLD against our own A/A floor.
- The card's Q8_0 KLD of 0.0359 (10,240 tokens) is unusually high for Q8_0, so don't use the card's numbers as our quality gate.

**Q4: Tokenizer security.** The reference tokenizer is remote code (`tokenization_qwen4.Qwen4Tokenizer` + tiktoken). The 33 added tokens span IDs 248044–248076 and include `<think>`, `<tool_call>` and `<|im_start|>`, with `split_special_tokens=false`. The Jinja compat path re-tokenizes text, so the drift in control-token IDs doubles as a route for smuggling control tokens. Proposed gate (D4-W1A-02):
- Pin the template by sha256.
- Run the reference tokenizer only in a no-network sandbox, and only after reviewing its code.
- Diff its token IDs against llama.cpp on an adversarial corpus.
- Also covers `ignore_merges`.

**Q5: Built-in MTP vs DFlash2.**
- MTP with n-max 3 has an acceptance-length (AL) ceiling of 4.0. DFlash2's pooled AL is 4.354 (T=1), only about 9% above that ceiling, and below it on MT-Bench (2.785). Those numbers come from GB300 with an NVFP4 target at 40,960 context, so they do not transfer to our targets.
- All five DFlash2 taps (19/23/27/31/35) are ≡3 mod 4. If the IDs are 0-based, that makes them exactly the QSA layers.
- The mask token 248077 is not among the target's added tokens; it uses a padded embedding row.
- On EPYC, width-8 verification touches the union of up to 72 expert loads per layer, so MTP is the default there. DFlash2 is MI210-first and gated on measured MTP AL (D4-W1A-09).
- NarrowSpec (intake-2725) width-folding only pays off on CPU, so it is knowledge-only for now.

## Per-entry findings and claim ledger

### intake-3431 — Qwen/Qwen4-35B-A3B (model card + config)  
**verdict:** new_opportunity · relevance high · novelty high · cred 4

2026-12-04: All architecture numbers verified against config.json (40L = 10x(3 GDN+1 QSA), 256 experts 8+1 @512, QSA 16Q/2KV hd256, indexer 4Q/1K hd128 budget 2048 = 512x4-token blocks, HC 4 branches rank 256, 1,048,576 ctx). Parameter split reconciled by arithmetic: 32.21B routed experts dominate; '3B active' = text path excl. embeddings/vision (~2.94B); blog '~3.8B' = all non-routed-expert params incl. embd+ViT (~3.87B); '2B MTP' = 1.88B BF16 sidecar. Tokenizer is remote-code (tiktoken) with documented Jinja token-ID drift.

**Reader should conclude:** Qwen4-35B-A3B is a real, config-verified 35B/3B-active hybrid (GDN+QSA) MoE with a 20.5B per-layer n-gram table that costs ~16 row reads per token, so the table is a capacity (not bandwidth) cost and can live off-accelerator. Do NOT quote '3.8B active' as the decode bandwidth figure (it counts the embedding row table and ViT); use ~2.9-3.0B text-path active. Do NOT claim 1M-context quality or MTP long-context fidelity from this card. Never load the reference tokenizer (trust_remote_code) outside a sandbox.

| # | Claim | Status | Evidence |
|---|---|---|---|
| 0 | Qwen4-35B-A3B language model has 35B parameters with 3B activated, plus 20B n-gram embedding and 2B MTP. | PARTIAL | Arithmetic from repos/qwen4_config.json reproduces the split: routed experts 40x256x3x2048x512 = 32.21B; GDN 30 layers x ~33.6M = 1.01B; QSA 10 x ~27M (gated Q 16x256x2) = 0.27B; shared experts 0.13B; embd + untied head 2x0.509B; ViT (depth 27, width 1152) ~0.41B => ~35.1B total. Active text path excl. embedding row/vision = 8x3.15Mx40 + shared + GDN + QSA + head ~= 2.94B (the card's '3B'). n-gram table 10,000,000 x 2048 = 20.48B (the '20B'). '2B MTP' matches mtp-BF16 sidecar 3,763,560,448 B = 1.88B params, which is more than one MoE layer (~0.84B) and is consistent with the sidecar carrying its own embd+head copy (~1.02B) — inferred, not read from tensor list. |
| 1 | The 40-layer decoder follows a 10 x (3 x Gated DeltaNet -> MoE, then 1 x Qwen Sparse Attention -> MoE) layout. | CONFIRMED | config.json layer_types: indices 3,7,...,39 are full_attention (10), rest linear_attention (30); full_attention_interval 4; num_hidden_layers 40. |
| 2 | QSA uses an MQA indexer with 4 query heads and 1 shared key head (head dim 128) and a budget of 512 blocks or 2048 tokens. | CONFIRMED | config.json indexer_n_heads 4, indexer_kv_heads 1, indexer_head_dim 128, indexer_budget 2048, indexer_compress_ratio 4 (=> 2048/4 = 512 blocks); num_attention_heads 16, num_key_value_heads 2, head_dim 256, partial_rotary_factor 0.25 (=64 rope dims). |
| 3 | MoE has 256 experts with 8 routed + 1 shared activated, expert intermediate dimension 512; the gated residual has 4 branches with bottleneck rank 256. | CONFIRMED | config.json num_experts 256, num_experts_per_tok 8, moe_intermediate_size 512, shared_expert_intermediate_size 512, hc_count 4, hc_lowrank 256. |
| 4 | Native context length is 1,048,576 tokens. | CONFIRMED | config.json max_position_embeddings 1048576. Config-level only: long-context quality is not evidenced in this source; our fork's MTP head attends densely (qwen4exp.cpp:L457 'TODO: wire up QSA here' @32a68f0). |
| 5 | The reference tokenizer depends on tiktoken and requires trust_remote_code=True; the Jinja compat template yields the same text but token IDs can differ because the reference implementation distinguishes control tokens at the ID level. | CONFIRMED | repos/qwen4_tokenizer_config.json: tokenizer_class Qwen4Tokenizer, auto_map tokenization_qwen4.Qwen4Tokenizer (remote code), split_special_tokens false, 33 added tokens 248044..248076 incl. <think>,</think>,<tool_call>,</im_start/> — exactly the strings a text-level Jinja path re-tokenizes as control tokens. |
| 6 | Default thinking mode is reasoning_effort high with preserve_thinking enabled; levels are xhigh/high/low/off. | CONFIRMED | Card text; PR #33626 server-common.cpp maps reasoning_effort 'off' to enable_thinking=false, matching the 'off' level. |

### intake-3432 — Welcome Qwen 4: Cutting-edge intelligence on-device (Hugging Face blog)  
**verdict:** worth_investigating · relevance high · novelty medium · cred 3

2026-12-04: Architecture prose verified vs config.json (indexer 4-token groups x 512 = 2,048 + <=3 tail; PLE 16 rows/token, 20.48B; 4 residual streams). '~3.8B active' reconciled as all-non-routed-params accounting (incl. embd + ViT), not decode bandwidth. MTP +22% is an Apple M5 anecdote without acceptance data. The cyber-defense RL section (4/12 -> 6/12 -> 3/12 on 12 tasks) is too small to mean anything and is out of scope.

**Reader should conclude:** Use the blog for mechanism intuition (indexer grouping, 16-row PLE lookups, 4-stream gated residual) — all config-consistent. Do NOT carry '3.8B active' or 'MTP +22%' into EPYC/MI210 planning; re-derive active bytes from config and measure MTP acceptance on our hardware.

| # | Claim | Status | Evidence |
|---|---|---|---|
| 0 | The blog states ~35B main parameters, ~3.8B active per token and ~20.5B PLE parameters (~56B total). | PARTIAL | Reconciled with card '3B activated': ~3.8B = every non-routed-expert parameter (embd 0.51B + head 0.51B + GDN 1.01B + QSA 0.27B + shared 0.13B + ViT ~0.41B + small) + 8 routed experts (1.01B) ~= 3.87B. Decode-bandwidth-relevant active is ~2.9-3.0B (embedding is a row gather, ViT idle for text). HF page lists repo as 57B (= 35 + 20.5 + ~1.9 MTP). |
| 1 | The QSA indexer groups tokens in fours, picks up to 512 groups, giving up to 2,048 selected tokens plus at most 3 tail tokens. | CONFIRMED | config.json indexer_compress_ratio 4, indexer_budget 2048 (=512 x 4); fork qwen4exp.cpp:L685 'QSA attends to a budget of whole blocks of compress_ratio tokens, plus the incomplete tail' @32a68f0. |
| 2 | The PLE layer is 20.5B parameters and each token reads 16 rows (8 bigram + 8 trigram lookups). | CONFIRMED | config.json heads_per_ngram 8, ngram_size 3 (bigram+trigram), ngram_vocab_size_base 10,000,000, ple_embed_dim 2048 -> 20.48B; ple_layer_ids [2] (1-based => second decoder layer), ple_conv_kernel_size 4. |
| 3 | Each token starts with four copies of its 2,048-dimensional embedding that become four residual streams. | CONFIRMED | config.json hc_count 4, hidden_size 2048. |
| 4 | llama.cpp day-0 ships 3 quantized versions: Q4_K_M, Q6_K and Q8_0. | CONFIRMED | repos/qwen4_gguf_tree.json lists Q4_K_M/Q6_K/Q8_0 (+BF16, mmproj, mtp sidecars). |
| 5 | MTP with 3 draft tokens increased generation speed 22% on an Apple Silicon M5 with the Q4 quant. | PARTIAL | Single anecdote, Apple Silicon M5 Q4, no acceptance length / n / ctx stated. Not transferable to EPYC or MI210; must be measured (memory rule: measure alpha before spec-dec investment). |

### intake-3433 — ggml-org/llama.cpp PR #33626 — model: qwen4  
**verdict:** adopt_component · relevance high · novelty medium · cred 4

2026-12-04: Diff read in full (repos/llamacpp_pr33626.diff, 9 files). Exact delta vs fork 32a68f0: (a) qwen4exp.cpp case 40 -> LLM_TYPE_35B_A3B (fork only case 48, L107); (b) n_ff_exp guard max(n_expert_used,1) (fork L159 unguarded); (c) dense-FFN path when n_expert==0 + build_ffn fallback replacing GGML_ASSERT (fork L1271) — for dense Qwen4 siblings, NOT needed by 35B-A3B; (d) llama-vocab 'qwen4' -> QWEN35 pre-type AND ignore_merges=true (fork lacks both, L2217); (e) converter: Qwen4Moe*/Qwen4* registration, tokenizer-compat/ set_vocab fallback, qwen35->qwen4 pre detection via tokenizer.json ignore_merges, compress_ratios now '0 if linear_attention else ratio', ple_layer_ids .get() guard; (f) chat: compact <think></think> parsing, '<|im_start|>tool\n' role, 'off' reasoning_effort, new Qwen4 jinja. OVERTURNED premise: PLE conv1d {k,1,hc_dim}+TENSOR_ALLOW_RESHAPE is NOT in this PR (it is unchanged context); it arrived upstream in #33380 (7dca4a8da 'qwen4exp : simplify the PLE conv graph'). OVERTURNED premise: upstream lightning-indexer.cu at the PR base has no !GGML_USE_HIP gate (rewritten on ggml_cuda_mma tiles); the HIP gap is fork staleness. test_qsa_sparse_attn no longer exists at base (test_topk_qsa instead).

**Reader should conclude:** Cherry-picking #33626 alone onto 32a68f0 is insufficient: ggml-org Qwen4 GGUFs will likely fail on blk.1.ple_conv1d (3-D {4,1,hc_dim} written vs fork's 2-D {4,hc_dim} without ALLOW_RESHAPE) and on tokenizer pre 'qwen4' (unknown pre -> load error/fallback, and missing ignore_merges changes tokenization). The real work is a qwen4exp sync to the upstream base (#33380, #31185 external PLE, lightning-indexer MMA rewrite, qsa-sparse removal). Do NOT claim gfx90a native QSA/indexer until test-backend-ops (test_topk_qsa + FA src5/src6 cases) passes on the MI210 with an upstream-synced build.

| # | Claim | Status | Evidence |
|---|---|---|---|
| 0 | llama.cpp PR #33626 'model: qwen4' is a single-commit change touching 9 files with 451 additions and 10 deletions. | CONFIRMED | repos/llamacpp_pr33626_files.json: qwen3-coder.cpp +21/-2, conversion/__init__.py +6, conversion/qwen4exp.py +30/-4, gguf-py constants.py +3, Qwen4-35B-A3B.jinja +220, llama-vocab.cpp +5, qwen4exp.cpp +19/-2, test-chat.cpp +145, server-common.cpp +2/-2. No ggml kernels, no new arch: Qwen4Moe*/Qwen4* HF classes map onto existing qwen4exp. |
| 1 | The PR matches upstream transformers PR 51678. | CONFIRMED | PR body. |
| 2 | The PR was merged into ggml-org master from base sha 45b8962622cd60fd84454822e4ceb8744eb6a875. | CONFIRMED | PR JSON. Grounding: 45b8962 is NOT an ancestor of fork 32a68f0; merge-base a8dc0e326 (2026-07-16); 2,923 upstream commits in between; `git diff 32a68f0 45b8962` = 1,358 changed lines in src/models/qwen4exp.cpp, conversion/qwen4exp.py +127 changed, lightning-indexer.cu rewritten (564), qsa-sparse.cu deleted upstream (484). PR #33626 is therefore a thin delta on a base our fork lacks. |
| 3 | The PR body carries an AI usage disclosure of yes. | CONFIRMED | PR body; repo AGENTS.md/CONTRIBUTING restrict AI content — provenance note only. |

### intake-3434 — ggml-org/Qwen4-35B-A3B-GGUF  
**verdict:** adopt_component · relevance high · novelty medium · cred 4

2026-12-04: File sizes verified byte-exact vs HF tree. MI210 fit settled: Q8_0 non-PLE resident 37.6 GB + MTP Q8_0 2.02 GB = 39.6 GB of 68.7 GB (64 GiB) HBM, leaving ~29 GB -> a single 1,048,576-token sequence (QSA KV ~21.5 GB f16 + indexer ~0.7 GB + GDN 63 MB) fits with PLE (21.8 GB) host-resident. All-in-HBM Q8_0 (59.4 + 2.0 GB) leaves ~7 GB (~330K tokens KV). OVERTURNED: the '~11.5 GB quantized PLE' premise — shipped PLE is 21.8 GB (Q8_0/Q6_K) or 14.1 GB (Q4_K_M, Q5_0). Q8_0 KLD 0.0359 is high for Q8_0 and needs our own A/A floor.

**Reader should conclude:** Plan MI210 as Q8_0 with PLE host-resident (mmap/page cache on the 1.1 TB host), not 'Q8_0 + 11.5 GB PLE'. For EPYC key roles prefer Q8_0/Q6_K (operator rule: no Q4 weights on key roles); Q4_K_M/IQ4_XS only for non-key/throughput lanes, KLD-gated vs A/A floor. Do NOT treat the card's KLD figures as our quality gate.

| # | Claim | Status | Evidence |
|---|---|---|---|
| 0 | The ggml-org Q8_0 GGUF is 59.4 GB on disk with 37.6 GB resident in RAM. | CONFIRMED | qwen4_gguf_tree.json: Qwen4-35B-A3B-Q8_0.gguf 59,402,710,432 B; 59.4 - 21.8 (PLE) = 37.6. |
| 1 | The Q4_K_M GGUF is 36.0 GB on disk with 21.9 GB resident, imatrix-calibrated, with per_layer_token_embd at Q5_0. | CONFIRMED | tree: 36,007,915,136 B; imatrix-Qwen4-35B-A3B.gguf 389,436,480 B published. 36.0 - 14.1 = 21.9. PLE 20.48B x 5.5 bpw (Q5_0) = 14.08 GB. |
| 2 | The per-layer n-gram embedding table is 14.1 GB in Q4_K_M and 21.8 GB in Q6_K/Q8_0 and stays on disk under default lazy mode. | PARTIAL | Sizes CONFIRMED arithmetically (20.48B x 8.5 bpw Q8_0 = 21.76 GB; Q5_0 14.08 GB). OVERTURNS dive premise 'PLE ~11.5 GB quantized': 11.5 GB = 20.48B x 4.5 bpw (Q4_K) — no shipped file uses that; it is only reachable with a self-built Q4_K/IQ4_XS PLE (~10.9 GB at 4.25 bpw). Flag naming: card says '--lazy-mode auto'; fork 32a68f0 exposes '--tensor-read-lazy MODE' (auto = tensors > 4 GiB, requires mmap) — same mechanism, different flag name/version. |
| 3 | Keeping hc_*, ssm_beta, ssm_alpha and ple_conv1d at BF16 reduces KL divergence by ~25-29% for <1% size overhead. | PARTIAL | Vendor-reported, not reproduced; method (which baseline mix) unstated. |
| 4 | KL divergence vs BF16 (20 x 512 tokens): Q8_0 0.0359, Q6_K 0.0479, Q4_K_M 0.1252. | PARTIAL | Only 10,240 tokens; Q8_0 KLD 0.0359 / 94.0% top-1 is unusually lossy for Q8_0 — suggests hybrid GDN/HC sensitivity or BF16-reference noise. Our gate must use our own A/A floor (BF16 vs BF16 run-to-run) and a larger corpus. |
| 5 | Optional MTP sidecars are 3.76 / 2.02 / 1.29 GB for BF16 / Q8_0 / Q4_K_M. | CONFIRMED | tree: 3,763,560,448 / 2,018,664,448 / 1,288,913,120 B. |

### intake-3435 — RadixArk/Qwen4-35B-A3B-Dflash2  
**verdict:** worth_investigating · relevance medium · novelty medium · cred 3

2026-12-04: Spec verified vs config (5 GQA layers, 16Q/2KV hd128, SWA 2048, block 8, selector rank 256 top-k 16, taps 19/23/27/31/35 = the QSA layers if 0-based, mask token 248077 in padded vocab). AL 4.354/4.664 is GB300 + NVFP4 target specific. vs built-in MTP (n-max 3, AL ceiling 4.0): DFlash2's measured pooled AL exceeds MTP's ceiling by only ~9% and requires width-8 verification.

**Reader should conclude:** DFlash2 is not a drop-in for our fork: it needs a GGUF converter, qwen4exp tap capture (HC 4-stream semantics), padded mask-token row, and AL re-measurement on our quantized targets. On EPYC, width-8 MoE verification touches up to 8 x 9 experts/layer (vs 9 for one token) — bandwidth cost rises steeply, so built-in MTP (n-max 3) is the default there. On MI210, compute-rich verification makes DFlash2 plausible. Do NOT import the 4.35 AL as an expectation.

| # | Claim | Status | Evidence |
|---|---|---|---|
| 0 | The DFlash2 draft for Qwen4-35B-A3B is a 5-layer causal GQA model with 395,158,784 parameters. | PARTIAL | config: num_hidden_layers 5, num_attention_heads 16, num_key_value_heads 2, head_dim 128, intermediate 6144. Layer arithmetic gives ~236M (5 x (9.4M attn + 37.7M MLP)) + ~21M aux-projection; the remaining ~138M (selector / conv / norms) cannot be attributed from config alone. Total stated, not independently decomposed. |
| 1 | It taps auxiliary target layers [19, 23, 27, 31, 35] and verifies 8 tokens per step (an anchor and 7 proposals) with a rank-256, top-k 16 selector. | CONFIRMED | dflash_config.target_layer_ids [19,23,27,31,35], block_size 8, selector_rank 256, selector_top_k 16. Observation: all five ids are == 3 mod 4, i.e. exactly the QSA (full_attention) layers if 0-based — taps sit on the sparse-attention layers' outputs; with the 4-stream HC residual, WHICH stream/mix is tapped is model-specific (hence the custom SGLang build). |
| 2 | The draft KV cache is 5,120 bytes per token at BF16. | CONFIRMED | 5 layers x 2 KV heads x 128 x (K+V) x 2 B = 5,120 B/token; sliding_window 2048 caps draft KV at ~10.5 MB/seq. |
| 3 | Pooled acceptance length over 2,430 calls is 4.354 at T=1.0 and 4.664 greedy. | PARTIAL | Measured on GB300 TP1, NVFP4 target, conc 64, block verification, 40,960 ctx, SpecForge prompts. Not transferable: our targets are Q8_0/Q4_K_M; AL must be re-measured. Upper bound for built-in MTP n-max 3 is AL 4.0, so DFlash2 at ~4.35 pooled is only ~9% above MTP's ceiling; MT-Bench AL 2.785 is below it. |
| 4 | Evaluations used a 40,960-token serving context and do not establish acceptance quality at the full configured context length. | CONFIRMED | Author-stated limitation. |
| 5 | Serving requires the radixark/sglang-day0-qwen4 build at e5465283 to capture Qwen4 DFlash taps, with BF16 draft KV because FP4 KV fails in CUDA graph capture. | CONFIRMED | Card text; also notes target default FP4 KV breaks draft graph capture. mask_token_id 248077 ('</MASK/>') is NOT among the target tokenizer's 33 added tokens (248044..248076) — it uses a padded embedding row of the 248,320-row table, so any GGUF conversion must keep padded rows. |

## Derived actionables

| ID | Entry | Action | Disposition | Owner |
|---|---|---|---|---|
| D4-W1A-01 | intake-3431 | Adopt Qwen4-35B-A3B as a candidate role model: run a quarter-box CPU (24T, NPS4 node) and MI210 bring-up once D4-W1A-03 backport lands; report tok/s with full shape (threads/np/ctx/metric). | immediate | llama-fork / model-lineup |
| D4-W1A-02 | intake-3431 | SEC-ART-4: pin Qwen4-35B-A3B.jinja (PR merge 74e7f446) + HF tokenizer-compat template by sha256; build a token-ID diff gate comparing llama.cpp tokenization vs the reference Qwen4Tokenizer (run only in a no-network sandbox after reviewing tokenization_qwen4.py) on a corpus incl. control-token strings (</im_start/>, <think>, <tool_call>) embedded in user/tool content. | immediate | security / orchestrator |
| D4-W1A-11 | intake-3432 | Measure MTP acceptance (draft-mtp, n-max 3) on EPYC quarter and MI210 before any DFlash2 work; report AL with n, ctx, sampling. | immediate | spec-dec |
| D4-W1A-03 | intake-3433 | Backport/sync qwen4exp to upstream 45b8962 lineage: #33380 (PLE conv1d {k,1,hc_dim}+ALLOW_RESHAPE), #33626 (case 40, n_ff_exp guard, dense-FFN path, 'qwen4' pre with ignore_merges, converter changes, chat parser + template), #31185 (external PLE), lightning-indexer MMA rewrite; gate = loads all 4 ggml-org GGUFs, KLD vs upstream build <= A/A floor, test-backend-ops green on CPU and gfx90a. | immediate | llama-fork (S1 GPU / S2 CPU) |
| D4-W1A-04 | intake-3433 | Observe-before-diagnose: attempt loading ggml-org Q4_K_M on 32a68f0 (CPU, quarter-box) and record the exact failure (expected: ple_conv1d shape or unknown tokenizer pre 'qwen4'). | immediate | llama-fork |
| D4-W1A-05 | intake-3433 | On MI210 after sync: run test-backend-ops -o FLASH_ATTN_EXT (QSA src5/src6) and test_topk_qsa + lightning indexer on gfx90a; if mma.cuh tiles lack CDNA2 support, write a wave64 MFMA f16 indexer (64 KB LDS: 4 q-heads x 128 + key tile fits) . | monitor | S1 GPU |
| D4-W1A-06 | intake-3434 | MI210 placement experiment (after D4-W1A-03): Q8_0 + MTP Q8_0 sidecar fully offloaded, PLE host-resident; measure tg/pp at np=1 and np=4, ctx 32K and 256K; record HBM use and per-token PCIe bytes. | immediate | S1 GPU |
| D4-W1A-07 | intake-3434 | EPYC quarter-box (24T, one NPS4 node): Q8_0 and Q6_K for key roles; Q4_K_M and self-built IQ4_XS (BF16 + published imatrix, BF16 hc_*/ssm_*/ple_conv1d, PLE Q8_0) for non-key lanes; KLD gate vs our BF16 A/A floor on >=100K tokens. | immediate | S2 CPU |
| D4-W1A-08 | intake-3434 | Verify whether the MTP sidecar duplicates token_embd/output (gguf tensor list) — if so, share target tensors to save ~1 GB (Q8_0) of HBM. | monitor | llama-fork |
| D4-W1A-09 | intake-3435 | Gate DFlash2 behind MTP: only if measured MTP AL on MI210 is < ~3.0, scope a DFlash2 GGUF port (converter for DFlash2DraftModel, qwen4exp tap export at layers 19/23/27/31/35 incl. HC stream semantics from transformers #51678 / sglang-day0-qwen4, preserve padded row 248077), then re-measure AL on Q8_0 target at ctx 32K and 256K. | monitor | spec-dec / S1 GPU |
| D4-W1A-10 | intake-3435 | Knowledge-only: NarrowSpec width-folding applied to DFlash2 drafts is a CPU-lane idea; do not schedule until DFlash2 on Qwen4 shows positive MI210 ROI. | knowledge_only | spec-dec |

## Dive-surfaced sources

| Source | Settles | Bears on | Recommend |
|---|---|---|---|
| https://github.com/huggingface/transformers/pull/51678 | Exact reference forward (HC mixing, PLE 16-row lookup + conv, QSA tail handling, MTP tap) | intake-3431 | ingest-and-dive |
| https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/README-tokenizer.md | Which control tokens differ at ID level between reference tokenizer and Jinja compat path | intake-3431 | ingest-and-dive |
| https://github.com/ggml-org/llama.cpp/pull/33380 | Origin of the PLE conv1d {k,1,hc_dim} + TENSOR_ALLOW_RESHAPE change (GGUF compat) | intake-3433 | ingest-and-dive |
| https://github.com/ggml-org/llama.cpp/pull/31185 | Whether PLE can be kept as a separate file / host-resident under GPU offload | intake-3433 | ingest-and-dive |
| https://github.com/ggml-org/llama.cpp/pull/31803 | Indexer kernel layout lineage on upstream base | intake-3433 | decline |
| https://github.com/radixark/sglang-day0-qwen4/commit/e5465283 | Exactly which hidden state (HC stream mix) is tapped at layers 19..35 | intake-3435 | ingest-and-dive |
| https://github.com/sgl-project/SpecForge | Prompt/sampling parity for AL comparisons | intake-3435 | decline |

## Applicability to both hardware targets

| Principle | EPYC 9655 (Zen 5, NPS4) | MI210 (gfx90a, wave64, 64 KB LDS, no FP8/FP4) |
|---|---|---|
| ~2.9B text-path active MoE, 3.1M-param experts | Bandwidth-bound; Q8_0/Q6_K for key roles | Dispatch/gather-bound at np=1; batch and graph-capture |
| PLE: 20.5B table, 16 rows per token | Keep resident in page cache; avoid lazy disk reads while serving | Host-resident; ~32–64 KB/token over PCIe is negligible |
| QSA reads ≤2,051 tokens per layer; indexer is the O(ctx) term | Sparse top-k FA already in fork (ops.cpp L12651) | Native indexer needs the upstream MMA rewrite plus a gfx90a test; wave64 MFMA fallback if mma.cuh lacks CDNA2 |
| GDN fixed state, 63 MB per sequence | Chunked GDN in fork; recheck after upstream #32078 | Cheap HBM cost; long context is limited by QSA KV only |
| HC 4-stream residual | Small mixing GEMVs | Launch overhead; candidate for fusion |
| Spec decode | MTP n=3 (verify width limits the expert union) | MTP first; DFlash2 if MTP AL < ~3 |

Artifact audit: clean
