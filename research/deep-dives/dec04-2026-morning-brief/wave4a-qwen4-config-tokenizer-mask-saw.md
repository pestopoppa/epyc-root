# Wave 4A (final) — Qwen4 config, tokenizer, compression mask, saw-int4 BDR

Shard `wave4a`, lane_head `5c00afcea55a`. 4 entries, 18 anchors. Every anchor passed `check_quote.py` (found=true, numeric_ok=true). No new sources surfaced; under the operator's 4-wave cap, any new source would have been marked decline.

## Findings
- **intake-3503 (config.json → 3492):** hc_count 4, hc_lowrank 256, head_dim 256, ngram_size 3, heads_per_ngram 8, split_ngram_parts 128, ple_conv_kernel_size 4, ple_embed_dim 2048, ple_layer_ids [2], indexer budget 2048 / compress_ratio 4 / head_dim 128 / 1 kv head / 4 heads, 40 layers, full_attention_interval 4, 256 experts with top-8 routing, vocab 248320. **There is no `seed` key in the config** (NOT-FOUND).
- **intake-3504 (masking_utils → 3492):** **Premise OVERTURNED.** `create_compression_mask` returns right-aligned cumulative valid-token counts. Its negative entries mean unused static capacity; it takes no topk input. The -1 topk-padding handling is in `build_selection_mask`: an index is valid only if `ge(0) & lt(kv_length)`, invalid indices are clamped and add 0 via scatter_add, and the mask is `counts.ne(0)`.
- **intake-3505 (tokenizer → 3493):** The file contains no literal control-token IDs. Special tokens occupy a contiguous block of 276 IDs starting at 248044, and their names come from `added_tokens_decoder`. With `allow_special=False` the tokenizer uses `disallowed_special=()`, so special-token strings in input text are encoded as plain text. **SEC-ART-4 risk:** bare `encode()` and `_tokenize()` allow specials by default. The NUL byte token (id 188) is masked as an XGrammar special.
- **intake-3506 (BDR env → 3494):** `HADAMARD_ORDER` is the block size and must divide head_dim. `ROTATE_V=1` also rotates V and applies the inverse rotation to the attention output. K rotation includes a matching Q correction. A divisor of 16 fits both of Qwen4's head dims (256 and 128); this follows by arithmetic and is not stated in the source.

## Dual-HW applicability
| Entry | EPYC 9655 | MI210 gfx90a |
|---|---|---|
| 3503 | small experts (512-wide), bandwidth-bound decode | head_dim 256 BF16 tiles fit 64KB LDS |
| 3504 | port rule: mask idx<0 or idx>=kv_len | same rule; do not rely on clamp alone |
| 3505 | no perf impact (security) | no perf impact |
| 3506 | 16-lane AVX-512 FWHT | 16-block Hadamard via wave64 shuffles; INT4 path needs no FP4 MFMA |

## Claim ledger
3503: C0–C3 CONFIRMED, C4 PARTIAL (no seed). 3504: C0 OVERTURNED, C1–C3 CONFIRMED. 3505: C0, C2–C4 CONFIRMED, C1 PARTIAL. 3506: C0–C2 CONFIRMED, C3 PARTIAL.

## Derived actionables
D4-WAVE4A-01..04 — knowledge_only: fold these values and semantics into the dive records for 3492, 3492, 3493 and 3494.

## Dive-surfaced sources
None.

Artifact audit: clean
