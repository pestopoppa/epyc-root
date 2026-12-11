# W3A: BellowsKV and transformer-FSQ released repositories

Date: 2026-12-11 · Stage-2b Wave 3 · discovered_via: expansion · lane_head: c887004f4e4e6382a29effad82190f434dd7ee1f

Pins: intake-3905 MorrisZJ/BellowsKV @ 74cefc5b3e0dafc249e3f5ca7477f9726eb0c809 (PARTIAL; unread parts listed in the JSON notes). intake-3906 ASzecsenyi/transformer-fsq, no commits (FULL). Static reading only; nothing was executed.

## intake-3905 BellowsKV

| # | Claim | Verdict | Evidence and locator |
|---|---|---|---|
|1|Code implements a full-width quantized consensus latent|PARTIAL|A: value width = per-layer kv width, key width 2.5x, INT4, 4 layers (`config.py:12-48`, `fit.py`). Flash is a narrow 512+64 fp8 record per layer pair (`flash/config.py:22-23`)|
|2|Exact tail policy|CONFIRMED|A: sink 4 + recent 64; generated tokens are compressed in blocks of 128, so the exact tail floats (`config.py:24-29`, `runtime.py` commit). Paper-style all-generated-exact needs `decode_block=None`. Flash: sink 4 + recent 123 + current = 128 (`flash/config.py:13-15`)|
|3|Fused decode kernel exists|CONFIRMED|A: INT4 absorbed score/value Triton kernels, used at S=1 (`kernels.py`, `runtime.py`). Flash: FlashMLA over the record plus `q_prep`, `tail_merge`, `rec_write` (`flash/kernels.py:18-157`); needs Hopper|
|4|Training-free|OVERTURNED for Flash|Lite is closed-form init plus block-wise distillation; Turbo adds on-policy distillation. A is fit-only|
|5|Works on frozen Qwen3.8-27B / Qwen4|NOT-FOUND|A rejects non-Llama/Mistral and QK-norm (`api.py:14-30`). Flash conversion is Llama only (`flash/convert.py:27,63-69`). A Qwen3.5-9B reader and params exist, but no Qwen3.5 conversion script. Base weights stay frozen|
|6|Apache-2.0|CONFIRMED|`LICENSE`; Llama-derived params are under the Llama license|
|7|Chunked prefill is safe|OVERTURNED|95.1 to 87.6 retention; `_chunk_attention` is approximate (`flash/vllm/op.py:59`)|
|8|Qwen3.5 n=1 mode runs|OVERTURNED (static)|`qwen35.py:235` passes `e1=None`; `flash/kernels.py:153-155` dereferences `e1.stride`|

**PiedPiperKV critique (intake-3881_pdf.txt, d02).** "Released code supports two models at about 9x" holds for BellowsKV-A. It is incomplete for the repo as a whole: Flash ships Llama-3.1-8B and Qwen3.5-9B at about 13.5x. The unreleased high-compression settings are confirmed (README TODO). The head-to-head accuracy numbers were not re-checked here. The Qwen3.5 99.0 figure comes from the Transformers reference decode with an fp32 query, not the deployed fp8 vLLM path.

## intake-3906 transformer-fsq

| # | Claim | Verdict | Evidence and locator |
|---|---|---|---|
|1|Code accompanies the paper|OVERTURNED|Page says the repository is empty; the clone has no commits, license or kernel|

## Hardware principles

- Layout: one record of 576 elements per token per layer pair; exact window in a ring; absorbed query so keys and values are never rebuilt.
- MI210: no FP8, FlashMLA is unavailable. A bf16 record doubles to 1152 B; int8 with static scales would keep 576 B but its quality is unmeasured. The 16-row padded `tl.dot` per KV group needs a wave64 rewrite. A is closer to portable (INT4 unpack plus GEMV), at 4-layer sharing.
- Zen 5 NPS4: AVX-512 VNNI/BF16 can score an int8 or INT4 latent. Each layer in a group re-reads the record, so sharing saves capacity more than read bandwidth. Keep records on the NUMA node that reads them.
- Estimate for Qwen3.8-27B (derived, not measured): 16 attention layers as 8 pairs give 4,608 B/token fp8, against 26,624 B/token for the served q8 K / q4 V (416 B per KV head), excluding the exact window. The released n=2 pairing would span intervening GDN layers; quality there is unknown.
- Port estimate: 2-4 engineer-weeks (reader, record cache, conversion, rollback).

## Local grounding

- `handoffs/active/colab-training-program.md:L21,L46,L52 @ c887004`: Qwen3.8-27B has 16 full-attention layers, 24Q/4KV/d256; no new multi-hour training on it; PHOTON plumbing exists.
- `handoffs/active/kv-cache-program.md:L824 @ c887004`: served q8_0 K / q4_0 V is 416 B per token per KV head, the matched-byte baseline.
- llama.cpp `production-consolidated-v12` @ fdfabc8 has qwen35 architectures (`src/llama-arch.cpp:L42-43`). No BellowsKV reader was looked for beyond that.

## Derived-actionables ledger

- W3A-A1 (actionable) → `handoffs/active/long-context-program.md`: Amend W2B-A1/D02-A3 draft (no new row): take BellowsKV fit.py complex per-band regression as the pre-RoPE-commuting arm and A/Flash exact-window settings as controls; for partial-RoPE Qwen apply it to rotary dims only and fit the rest as unrotated. Reason: Released math is Apache-2.0 and small; Qwen q_norm/k_norm blocks BellowsKV-A absorption, so the screen must place norms explicitly.
- W3A-A2 (decline) → `handoffs/active/long-context-program.md`: Do not port the Triton/FlashMLA/vLLM runtime to HIP or llama.cpp now. Reason: Estimated 2-4 engineer-weeks for reader, record cache and conversion, with no quality evidence on the target hybrid; wait for the matched-byte screen.
- W3A-A3 (monitor) → `handoffs/active/colab-training-program.md`: Note in the W2B-A2 draft that no upstream FSQ code exists, so the pilot estimate must include reimplementation. Reason: Linked repo is empty.

## Dive-surfaced sources

- https://github.com/MorrisZJ/BellowsKV (intake-3905): this dive. Decline.
- https://arxiv.org/abs/2610.35023 (intake-3905): the paper, already dived as intake-3898. Decline.

No Wave-4 expansion is recommended.

Artifact audit: clean
