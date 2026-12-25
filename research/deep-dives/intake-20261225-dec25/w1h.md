# Stage-2b Wave-1 dive w1h — Nested-MoE Qwen family model cards (run intake-20261225-dec25, wave 1/4)

Three Hugging Face model cards expanded from the wave-0 repository dive intake-4585 were read in full together with each card's extras config.json. The shared method is the same for all three: experts in every routed layer are ranked once, two sampled pool sizes are jointly distilled per step for 125 steps on 16K image–question pairs, and any integer prefix of the ranking can then be exported as a smaller model. What differs per card is the base architecture, the fixed non-expert floor (notably the n-gram embedding table on the Qwen4-generation models), the license, and how each family maps onto our current registry roles.

<!-- ENTRY: intake-4646 -->
## intake-4646 — Nested-MoE · Qwen4-35B-A3B (relevance high, worth_investigating)

This is the most directly actionable card in the batch, because the frontdoor role already serves Qwen4 Q8 with MTP on MI210 #0. The config confirms a qwen4_moe text stack of 40 layers in a 3:1 linear-attention to full-attention pattern, 256 routed experts with top-8 routing, 512-wide expert and shared-expert FFNs, a single MTP layer, a PLE side-embedding at layer 2, and a trigram n-gram embedding (ngram_vocab_size_base ten million, split into 128 parts). The vision tower is the 27-layer 1152-wide encoder used across the family.

The size table is internally consistent. Going from 16 to 32 experts adds 3.75 GiB, and every further step of 16 experts adds the same increment, so each ranked expert slice across all 40 layers costs roughly 0.23 GiB in BF16. Extrapolating back to zero experts leaves a fixed floor of about 44 GiB, of which the card attributes 38.15 GiB to the n-gram table. That split matters for our placement: if the n-gram table lives in EPYC DDR5 through memory mapping, the M128 export puts only about 36 GiB of BF16 tensors on the accelerator, which fits a single 64 GB MI210 at native BF16 MFMA precision and leaves real room for KV. The trade is a mean score of 74.66 versus 78.01 for the full distilled pool and 76.73 for the frozen teacher.

I checked all seven unsampled sizes against their neighbours and every one lands between the adjacent sampled means, which supports the claim that arbitrary integer prefixes are safe to export. The distilled 256-expert row exceeds the teacher mean slightly, a sign that the distillation itself did some task adaptation on the vision benchmarks.

The main caveat is transfer: every score is an unweighted mean of nine image benchmarks after image-only distillation, while the frontdoor workload is text, tool calls and agentic routing. Expert ranking learned on chart and VQA prompts may drop experts that carry code or long-context behaviour. Converting the prefix into our llama.cpp GGUF path also needs the exact router-slicing and expert-order layout, which is why the deployment and memory docs are scheduled for wave-2. The Apache 2.0 terms, plus a NOTICE about the optional XGrammar tokenizer import, make a derived local artifact straightforward to record.

<!-- ENTRY: intake-4647 -->
## intake-4647 — Nested-MoE · Qwen3.5-122B-A10B (relevance low, monitor)

The card describes the larger previous-generation MoE: qwen3_5_moe with 48 layers in the same 3:1 hybrid attention pattern, 256 experts, top-8, 1024-wide expert and shared-expert FFNs, gated attention output, and zero MTP layers. Its config carries zero n-gram keys and the quick start omits the mmap flag, so the footprint is entirely transformer and expert tensors. Each 16-expert step costs about 13.5 GiB, and the implied fixed floor is near 12 GiB, a very different shape from the Qwen4 card where the n-gram table dominates the floor.

The planner example is the useful part for us: with a 64 GiB weight budget it selects the 48-expert prefix at 52.73 GiB and a 61.52 mean, and it explicitly reports that the next measured size, 64 experts, needs 66.24 GiB. That is exactly the single-MI210 budget question we ask for every candidate, and the card answers it before any download. The quality curve is steep at the low end, falling from 75.76 at full size to 61.52 at the 64 GiB fit, so a one-card 122B prefix trades away far more than the Qwen4 M128 export does.

Locally this family is retired: the architect_critic role moved to Qwen3.8-Flash-Next and the Qwen3.5-122B GGUF copies were deleted after operator review. The verdict is therefore monitor. The planner pattern carries over to the Qwen4 and Qwen3.8 cards, and this entry should be revisited only if a 122B-class role returns. Terms are Apache 2.0 with a NOTICE for modifications.

<!-- ENTRY: intake-4648 -->
## intake-4648 — Nested-MoE · Qwen3.8-Flash-Next (relevance medium, worth_investigating)

This is the newest and largest family in the batch. The config shows a qwen4_exp text stack of 48 layers in which every fourth layer uses indexed attention with a 2048-token indexer budget, 512 routed experts with top-10 normalized routing, 640-wide expert and shared FFNs, one MTP layer, and a trigram n-gram table built on a twenty-million base vocabulary. The card states that every export size includes a 95.37 GiB n-gram table, which explains why even the 32-expert floor occupies 119.37 GiB.

Locally Qwen3.8-Flash-Next runs on the MI210 :8083 process as an EXL3-derived 3.05 bpw GGUF with a DFlash2 Q8 drafter, serving coder_escalation and the critic. The interesting question is whether a Nested-MoE prefix stacks with that low-bit quantization. Subtracting the n-gram table, the M256 export holds about 122 GiB of BF16 transformer and expert tensors and M384 about 179 GiB; at our current bit-width either would shrink well below the full-pool quantized file, freeing HBM for KV and the drafter. The reported quality is strong at the upper end, 77.29 at 256 experts and 80.14 at 384, with the full distilled pool at 80.91 above the 78.93 teacher.

Two risks need a Stage-3 probe rather than paper reasoning. First, compounding errors: the 97.9% retention figure is measured at BF16, and quantization noise on a pruned pool may interact badly. Second, the DFlash2 drafter was trained against the full model's distribution, so acceptance can fall once the routed pool changes. The Qwen Community License 1.0 governs these weights and requires a separate license for certain commercial uses, so any derived artifact needs that term recorded alongside its hashes.

## Expansion decisions summary

Twenty-two link rows are emitted across the three entries. The deployment doc (INFERENCE.md) and the GPU memory doc (MEMORY.md) are expanded once to wave 2 from intake-4646, because mapped CPU inference, install compatibility and per-size runtime accounting decide the n-gram placement and the single-MI210 fit. The other cards mark those same docs as duplicate aliases. Teacher model cards are baselines, the Chinese deployment guide and the Qwen4 results folder are aliases of content already reviewed, the validation page is a one-prompt smoke test, the methods page repeats the wave-0 paper, and the training recipe is outside this intake's authority.
