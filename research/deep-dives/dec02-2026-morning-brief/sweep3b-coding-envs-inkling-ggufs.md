# Sweep 3b — agentic-coding-envs, Inkling-2-Mini GGUFs (2026-12-02)

lane_head: `6218fc00b7f128f711fd33eed1adbc17f949695a`

## Redirect check (intake-3330)

`agentic-coding-envs` raw_sha256 `eafa96a94187301b933e677a3cf792e5d9e864e2a77b7308954162f80588cc0d` is byte-identical to `harness-adapters-ds` (intake-3315); effective URL and length (43365) match. **redirect_duplicate: intake-3315**; no entry minted. See the intake-3315 deep dive (sweep2b) for content.

## intake-3331 — Inkling-2-Mini pi adapter (preview, step 200) — F16 LoRA GGUF for llama.cpp

https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview-GGUF · verdict `adopt_patterns` · expanded_from intake-3316

**Claims & anchors**
1. Single artifact: Inkling-2-Mini-pi-lora-F16.gguf, a LoRA converted with convert_lora_to_gguf.py at llama.cpp commit 33aeb17f85869279e3821f746bc645357139bc2c; loaded over a separate GGUF of the base model (no merged weights in this repo).
   > converted with llama.cpp's `convert_lora_to_gguf.py` at commit `33aeb17f85869279e3821f746bc645357139bc2c`
2. Serve recipe: llama-server -m Inkling-2-Mini-Q8_0.gguf --lora Inkling-2-Mini-pi-lora-F16.gguf --jinja with reasoning_effort none, -c 131072, port 8080.
   > llama-server -m Inkling-2-Mini-Q8_0.gguf --lora Inkling-2-Mini-pi-lora-F16.gguf \ --jinja --chat-template-kwargs '{"reasoning_effort": "none"}' -c 131072 --port 8080
3. --jinja is required for tool calling and reasoning_effort none is the setting the adapter was trained and evaluated with.
   > `--jinja` is required for tool calling, and `"reasoning_effort": "none"` is the setting the adapter was trained and evaluated with.
4. The GGUF version has not been re-evaluated (no llama.cpp numbers); results live on the adapter card (vLLM).
   > as in the adapter's card. The GGUF version has not been re-evaluated.

**Notes:** Distinct repo from intake-3316 (merged-GGUF repo): this -preview-GGUF repo is LoRA-only (step 200) and pins base to ggml-org Q8_0 (27.8 GB per intake-3332). Pinned converter commit gives a reproducibility handle. No ROCm/HIP or CPU statements.

**Conclude:** Cheapest route to test the pi adapter locally: base Q8_0 + F16 LoRA on MI210 via llama-server --lora; quality unmeasured under llama.cpp, so an A/B against the vLLM-reported gains is required before any claim.

## intake-3332 — ggml-org/Inkling-2-Mini-GGUF — BF16/Q8_0/NVFP4/IQ4_NL quants of looped MoE with KLD table

https://huggingface.co/ggml-org/Inkling-2-Mini-GGUF · verdict `adopt_patterns` · expanded_from intake-3316

**Claims & anchors**
1. File sizes: BF16 52.2 GB and Q8_0 27.8 GB (all weight matrices Q8_0).
   > | BF16 | 52.2 GB | 16-bit precision. The NVFP4 and MXFP8 experts of the original checkpoint are upcast to BF16 | | Q8_0 | 27.8 GB | Near-lossless.
2. NVFP4 and IQ4_NL are both 17.6 GB: NVFP4 keeps original NVFP4 experts in layers 0-19 with everything else Q8_0; IQ4_NL is imatrix-calibrated 4-bit experts in layers 0-19, everything else Q8_0.
   > | NVFP4 | 17.6 GB | Original NVFP4 experts in layers 0-19, everything else at Q8_0 | | IQ4_NL | 17.6 GB | imatrix-calibrated. 4-bit experts in layers 0-19, everything else at Q8_0 |
3. KL divergence vs BF16 on wikitext-2 (40 x 512 tokens): Q8_0 0.0030 (97.6% same top token), NVFP4 0.0029 (97.6%), IQ4_NL 0.0095 (95.5%).
   > KL divergence against the BF16 on wikitext-2 (40 x 512 tokens): Q8_0 0.0030 (97.6% same top token), NVFP4 0.0029 (97.6% same top token), IQ4_NL 0.0095 (95.5% same top token).
4. Architecture: looped MoE, 128 experts with 8 active per token, 24 layers; layers 6-17 loop 3 times so each token takes 48 layer evaluations, each pass keeping its own KV and convolution cache.
   > looped mixture-of-experts model (128 experts, 8 active per token) with image input. It has 24 layers: layers 6-17 form a loop core that runs 3 times per token, so each token goes through 48 layer evaluations
5. Reasoning depth via reasoning_effort: none, minimal, low, medium, high (default), xhigh, max, or a number 0.0 to 0.99.
   > `high` (the default), `xhigh` or `max`, or a number from 0.0 to 0.99.

**Notes:** KLD sample is small (20k tokens, wikitext only). NVFP4 ~ Q8_0 in KLD because only layers 0-19 experts are 4-bit and they are the original checkpoint's own values (no requantization error). 17.6 GB footprint is far below MI210 64 GiB; native FP4 absent on gfx90a and Zen5 so NVFP4 would need a dequant path (unverified in card). Looped KV: per-pass cache raises KV cost ~3x for the loop core vs a 24-layer model.

**Conclude:** Q8_0 (27.8 GB) is the near-lossless baseline; NVFP4 gives equal KLD at 17.6 GB and is the footprint pick if the backend runs it; IQ4_NL costs ~3x the KLD. Plan KV budget on 48 layer evaluations, not 24.

## Derived actionables

- **S3B-1** (intake-3331/3332, S1/open): MI210 smoke: llama.cpp (ROCm build, gfx90a) load ggml-org Inkling-2-Mini Q8_0 (27.8 GB) + F16 LoRA with --jinja, reasoning_effort none, -c 131072; record decode/prefill tok/s and KV size with n/threads/ctx stated — Both cards omit any backend/hardware numbers; Inkling-2-Mini is live on MI210 so this is a direct, cheap measurement. GPU queue rules apply.
- **S3B-2** (intake-3331, S1/open): Run pi-adapter A/B through llama.cpp (Q8_0+LoRA vs Q8_0 alone) on a small terminal-task subset to check the GGUF reproduces vLLM-reported gains — Card states 'The GGUF version has not been re-evaluated'; adoption of the adapter needs this gate.
- **S3B-3** (intake-3332, S1/open): Check whether our llama.cpp/ik builds execute NVFP4 tensors on gfx90a (no native FP4) and on Zen5 AVX-512; compare NVFP4 vs Q8_0 speed at equal KLD (0.0029 vs 0.0030) — NVFP4 matches Q8_0 KLD at 17.6 GB vs 27.8 GB; value depends on a kernel path the card does not describe. Candidate for EPYC CPU placement, where memory bandwidth bounds decode.
- **S3B-4** (intake-3332, S1/open): Budget KV for looped architecture (48 layer evaluations, per-pass KV+conv cache) when sizing ctx/np on MI210 — Card says each loop pass keeps its own KV; a 24-layer estimate undercounts KV for the loop core.
- **S3B-5** (intake-3330, S3/closed): No new entry: agentic-coding-envs is byte-identical to intake-3315 (harness-adapters); skip duplicate mint — Same raw_sha256; submitted URL aliases to harness-adapters.

## Dive-surfaced sources (all URLs observed in fetched texts)

- https://huggingface.co/thinkingmachines/Inkling-2-Mini — thinkingmachines/Inkling-2-Mini base model card (intake-3332): Original NVFP4/MXFP8 checkpoint details and layers 20-23 MXFP8 handling that the GGUF notes do not specify [fetch]
- https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-preview — pi adapter card (results, training, limitations) (intake-3331): Evaluation numbers and limitations the GGUF card defers to [fetch]
- https://llama.app — llama.app (llama serve entry point) (intake-3332): What 'llama serve -hf' is and whether it supports ROCm/CPU builds [fetch]
- https://github.com/earendil-works/pi — pi agent harness (intake-3331): Harness config for the openai-completions endpoint used in the adapter eval [low priority]
