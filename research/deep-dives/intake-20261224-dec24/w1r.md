# Stage-2b Wave-1 — worker w1r (run intake-20261224-dec24, policy stage2-quality/v1)

Two Wave-1 expansions from intake-4508 (DraftPort, which transfers parallel drafters across models). Both are Hugging Face drafter checkpoints for the same target, `Qwen/Qwen3-4B`: z-lab's original DFlash drafter at block size 16, and Red Hat's DFlash2 speculator at block size 9. FULL read receipts cover all 5,156 extracted characters of intake-4543 and all 4,558 of intake-4544. I also inspected both `extras/*__config.txt` files. Grounding revisions: epyc-root c84f3f5, orchestrator c7e062a, llama.cpp b50185a54 (read-only source review). Every recommendation below is a proposal.

<!-- ENTRY: intake-4543 -->
## intake-4543 — z-lab/Qwen3-4B-DFlash-b16 (DFlash drafter for Qwen3-4B)

**What it is.** This model card is for a drafter checkpoint. DFlash is described as "a novel speculative decoding method that utilizes a lightweight block diffusion model for drafting", and the card says the drafter "must be used in conjunction with the target model `Qwen/Qwen3-4B`". The extras config gives the architecture:
- `DFlashDraftModel`, built on the `qwen3` layer type.
- 5 full-attention layers. Hidden size 2560, intermediate size 9728, 32 query heads and 8 KV heads of dimension 128.
- `block_size: 16` and `mask_token_id: 151669`.
- `target_layer_ids: [1, 9, 17, 25, 33]` out of `num_target_layers: 36`. Embeddings are tied, the dtype is BF16, and the checkpoint was saved with transformers 4.57.3.

So the drafter reads hidden states from five evenly spaced layers of the 36-layer target. It denoises a 16-token masked block in one forward pass, conditioned on those taps, and the target then verifies the block. My parameter estimate from the config (my arithmetic, not a card figure): each layer has about 26.2 M attention and 74.7 M MLP weights. That gives roughly 0.50 B parameters for the five layers, plus about 33 M for a 12,800→2,560 tap-fusion projection, if it follows the reference design. That is about 1.1 GB in BF16, excluding the vocabulary matrix it shares with the target. Relative to a 4B target this drafter is heavy, which matters for where the cost lands on our hardware (see below).

**Serving recipes.**
- **SGLang:** install from SGLang pull request 20547, then launch with `--speculative-algorithm DFLASH`, `--tp-size 1`, `--dtype bfloat16` and `--attention-backend fa3`. Three overlap-scheduling environment flags are marked "experimental, may not be stable".
- **vLLM nightly:** `{"method": "dflash", ..., "num_speculative_tokens": 15}` with `flash_attn`. The 15 speculative tokens equal block size 16 minus the anchor.
- **Transformers:** a custom `spec_generate` method, loaded with `trust_remote_code=True`.

Two internal inconsistencies are worth recording:
- The prose says the example loads "the Qwen3-8B target model", but the code loads `Qwen/Qwen3-4B`.
- The evaluation environment is stated as torch 2.9.0, while the install line pins torch 2.9.1.

The card also says "this draft model is used for thinking mode disabled". Acceptance under `enable_thinking=True` is out of the training distribution, which matches our standing Qwen3.x thinking-off serving rule.

**Quantitative claims.** The card has one headline: "up to 6.17x lossless acceleration for Qwen3-8B", and "nearly 2.5x faster" than EAGLE-3. Both figures concern the 8B target rather than this 4B checkpoint, and their measurement setup is documented in the DFlash paper rather than on this card. I treat them as paper-level context (intake-158, arXiv 2602.06036) rather than as evidence about this drafter. Acceptance evidence for the 4B pair lives in the paper and repo, so 4B acceptance is a Stage-4 measurement item.

**Transfer to our stack.** The mechanism is already in production. llama.cpp b50185a54 registers `LLM_ARCH_DFLASH` and implements `common_speculative_impl_draft_dflash` in `common/speculative.cpp`. `conversion/qwen.py:633` registers both `DFlashDraftModel` and `DFlash2DraftModel` and reads `dflash_config.target_layer_ids` and `mask_token_id`, which is exactly this config's layout. The production 27B architect runs the DFlash2 drafter (`stack_topology.yaml` `drafter_selection.architect_critic: dflash2`). So intake-4543 can be converted directly with `--target-model-dir`.

What matters for us is where the cost lands on our hardware:
- **On the MI210** (BF16 MFMA, wave64), a 16-wide draft block across 5 layers of hidden 2560 is a small prefill-shaped GEMM. It stays MFMA-friendly in BF16 or FP16, and FP8 is never needed.
- **On Zen 5**, the drafter's roughly 0.5 B dense weights plus the 4B target fit easily in L3/DDR bandwidth budgets. However, a drafter at about 13% of target size cuts into the net speedup when decode is bandwidth-bound, because each draft step streams the drafter weights.

Qwen3-4B is not a live role in the current lineup, so this checkpoint is reference material only.

**Recommendation.** Verdict `already_integrated`, relevance low. Keep it as a conversion-compatibility fixture: it is the canonical z-lab config layout our converter expects, and that layout contrasts with the speculators layout in intake-4544. Local MI210/EPYC acceptance and throughput evaluation of a 4B pair is deferred to Stage 4 and should run only if a 4B worker role is proposed. Expansion candidates: `github:z-lab/dflash` is already in the KB (intake-297). SGLang PR 20547 is a CUDA/fa3 serving runtime that our llama.cpp-based serving does not consume.

<!-- ENTRY: intake-4544 -->
## intake-4544 — RedHatAI/Qwen3-4B-speculator.dflash2 (speculators-format DFlash2)

**What it is.** This is a DFlash2 speculator for `Qwen/Qwen3-4B`, trained with vLLM's Speculators library on the `inference-optimization/Qwen3-8B-Regenerated-Collection` dataset. The card states that "DFlash2 extends DFlash with local dynamic convolutions and a candidate selector for improved token prediction". The KB already holds the merged vLLM implementation of that mechanism as intake-1723 (PR #52816): grouped dynamic depthwise convolutions wrap attention and the MLP, and a top-k selector scores adjacent-token transitions.

**Training recipe.** The `<details>` block is the most informative part of the card:
- **Data:** 13 regenerated JSONL shards (AutoIF, Evol-CodeAlpaca, LMSYS Arena, Magpie, MetaMathQA, the Nemotron chat/math/STEM sets, Orca-Math, Tulu3, UltraChat, UltraFeedback, UltraInteract), prepared at `--seq-length 8192`.
- **Hidden-state source:** an online vLLM server running `--enforce-eager`, `--max-model-len 8194` and taps at layers `1 9 17 25 33`.
- **Training:** 4-process FSDP torchrun with `--block-size 9`, `--max-anchors 512`, `--num-layers 5`, `--conv-kernel-size 2`, `--conv-group-size 16`, `--selector-rank 256` and `--selector-top-k 16`.
- **Loss:** a mixed loss `{"ce": 0.1, "tv": 0.9}` with `--dflash-decay-gamma 4.0` and fixed exponential-decay per-position weights.
- **Optimizer:** AdamW at lr 6e-4 with a cosine schedule, warmup ratio 0.04 and 1 epoch.

`--on-missing generate` means hidden states are generated on demand from the live verifier rather than precomputed. This is the same online-capture pattern DraftPort relies on.

**Config differences from intake-4543.** Several differences have direct integration consequences:
1. `block_size` is 9, and deployment uses `num_speculative_tokens: 8` (anchor plus 8), versus 16/15 for the z-lab drafter.
2. All five layers are `sliding_attention` with `sliding_window: 2048`, and the top level sets `sliding_window_non_causal: true`.
3. `tie_word_embeddings: false` with a full `draft_vocab_size: 151936`.
4. The layout is the speculators layout:
   - conv and selector hyperparameters sit at the top level;
   - the tap list is `aux_hidden_state_layer_ids`, not `dflash_config.target_layer_ids`;
   - the Qwen3 body is nested under `transformer_layer_config`.
5. The default proposal is greedy with `verifier_accept_k: 1`, recorded as speculators 0.7.0.dev194 and transformers 5.14.1.

**Quantitative findings.** The card's acceptance table, collected on H100 validation hardware, is the evidence that transfers. Average acceptance length runs from 3.18 on summarization to 5.85 on math_reasoning. HumanEval reaches 5.14. The four conversational categories cluster tightly: qa 4.21, question 4.25, rag 4.25 and writing 4.24. Tool_call is 4.07 and translation is 4.42. The per-position decay is steep for summarization: 74.5% at position 0 falls to 6.6% at position 6. Math holds 47.8% at position 6.

By my arithmetic (not a card figure), math_reasoning's mean accepted length is about 1.84 times summarization's. The table lists positions 0–6 even though deployment drafts 8 tokens, so the final position's rate is unstated. These are per-position acceptance figures for this drafter. Wall-clock speedup on our hosts depends on the drafter-to-target cost ratio and on verify-batch efficiency, and local MI210/EPYC empirical evaluation is deferred to Stage 4.

**Transfer to our stack.** The DFlash2 mechanism is already in llama.cpp b50185a54:
- `llama-model.h` declares `dflash_attn_conv_*`, `dflash_ffn_conv_*` and `dflash_selector_*` tensors.
- `llama-arch.cpp` registers `%s.conv_kernel_size` and `%s.selector_rank`.
- `llama-context.cpp` branches on `dflash_selector_rank > 0`.

The production 27B architect already runs `Qwen3.8-27B-DFlash2-Q8_0.gguf`.

The gap is format ingestion. `DFlashModel.set_gguf_parameters` reads conv and selector keys only from inside `dflash_config`, and reads taps from `dflash_config.target_layer_ids`. The speculators layout stores conv and selector keys at the top level and keeps the layer body under `transformer_layer_config`. A direct conversion would therefore probably either fail or silently emit a DFlash1-shaped GGUF without the convolution and selector parameters. That failure mode is exactly what PR #52816 guards against on the vLLM side by forcing the V2 path.

A second gap is semantic. An rg over `src/models/dflash.cpp` finds zero sliding-window references, while this drafter was trained with a 2048-token non-causal window. Below 2048 tokens of context the two behave the same. Beyond that, the drafter would attend to more context than it saw in training, which could lower acceptance on long agentic contexts.

On hardware: the selector and grouped convolutions are tiny depthwise ops. The vLLM PR measured them as launch-bound on H200. On the MI210 they should sit inside the existing HIP-graph-captured draft step, and on Zen 5 they vectorize trivially under AVX-512. Neither needs FP8.

**Recommendations.**
- **W1R-A1:** do a read-only review and a dry-run converter remap of speculators-format DFlash2 configs: lift top-level conv/selector keys, map `aux_hidden_state_layer_ids` to target_layer_ids and flatten `transformer_layer_config`. Add a hard check that a `DFlash2DraftModel` GGUF carries `selector_rank > 0`. This makes the whole RedHatAI speculator catalogue convertible, including future checkpoints for targets we do serve.
- **W1R-A2:** compare the sliding-window semantics in `src/models/dflash.cpp` against the speculators model definition, with zero device time, before any long-context use of speculators-trained drafters.
- **W1R-A3:** record the per-category acceptance profile as a monitoring prior for task-aware draft length. Summarization-heavy traffic gains little from longer blocks, while math and code traffic sustains them.

Verdict `worth_investigating`, relevance medium. All expansion candidates are excluded: the target model and the dataset are baseline dependencies, Speculators is already in the KB, and vLLM PR #52816 is already in the KB as intake-1723.
