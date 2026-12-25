# w1g — Wave-1 depth dive: Nested-MoE Qwen-family model cards

Scope: three Hugging Face model cards expanded from the Nested-MoE repository (intake-4585), each read in full together with its retained `config.json` extra. Upstream figures are author-reported; local EPYC/MI210 measurement is pending Stage-4.

<!-- ENTRY: intake-4643 -->
## intake-4643 — Nested-MoE · Qwen3-VL-30B-A3B-Thinking

**Verdict: worth_investigating (medium).** The card describes a distilled copy of the Thinking variant of Qwen3-VL-30B-A3B whose 128-expert pool per routed layer is ordered so that any prefix of 8–128 experts can be exported without retraining, while routing still selects 8 experts per token. Distillation used 16K image–question pairs for roughly one epoch (125 steps), jointly sampling two pool sizes per step.

The retained config pins the shape: `Qwen3VLMoeForConditionalGeneration`, 48 text layers, hidden 2048, 32 query / 4 KV heads, `moe_intermediate_size` 768, `num_experts` 128, `num_experts_per_tok` 8, BF16, interleaved M-RoPE sections [24, 20, 20], and a 27-layer vision tower with deepstack taps at 8/16/24. The config describes the full distilled pool; the per-layer expert ranking that defines prefixes is produced by the `nmoe export` tooling, so the ordering file must be located in the export metadata (METHODS.md expansion below).

Quality-versus-size curve: 64 experts give 30.86 GiB and a 62.97 nine-benchmark mean (93.0% of the 67.71 teacher). The curve is steep at the low end — 8 experts land at 7.23 GiB but a 29.92 mean — and flattens above 96 experts (65.86 → 67.07). For our MI210s (64 GB HBM ≈ 59.6 GiB), the full BF16 checkpoint at 57.87 GiB leaves almost zero KV headroom, whereas the 64- or 96-expert prefixes fit one card in BF16 with room for KV.

Stack mapping: production vision (`runtime_quirks.qwen3_vl_30b`) is the **Instruct** checkpoint at Q4_K_M on MI210, and the registry explicitly forbids lowering `expert_used_count`. Nested-MoE operates on a different axis — it shrinks stored experts and keeps top-8 routing — so it is compatible with that rule in principle. However this release is the Thinking sibling, which starts its chat template in thinking mode and would change latency/answer-format behaviour on our vision roles. We therefore monitor for an Instruct release and record the residency-versus-routing distinction as a planning pattern.

<!-- ENTRY: intake-4644 -->
## intake-4644 — Nested-MoE · Qwen3.5-35B-A3B

**Verdict: monitor (medium).** This card is the headline example of the parent repository: keeping 128 of 256 experts cuts BF16 weights from 65.39 to 35.37 GiB and retains 97.1% of the 73.11 teacher mean (70.97). Above the half pool the curve is nearly flat — 192 experts score 73.43 at 50.38 GiB, and the full distilled 256-expert row reaches 73.97, slightly above the frozen teacher, which plausibly reflects the vision-QA distillation data rather than pruning per se.

The config extra confirms the hybrid Qwen3.5 MoE layout: 40 layers repeating three `linear_attention` (gated-delta style, conv kernel 4, 16 key / 32 value heads of width 128) blocks per `full_attention` block, 2 KV heads at head_dim 256 with partial rotary 0.25, 256 routed experts of width 512 plus a 512-wide shared expert, 8 active, and `mtp_num_hidden_layers` 0. Because only a quarter of the layers hold a growing KV cache, any HBM freed by trimming experts converts into unusually long context headroom.

Deployment notes from the card: the planner picks 64 experts (20.36 GiB, 60.60 mean) for a 24 GiB weight budget, the first export streams 65.41 GiB one shard at a time with up to 1.78 GiB scratch, and a 32-expert (12.86 GiB) model can be cut offline from the 64-expert export. Locally the Qwen3.5 copies were reclaimed and the generation superseded by Qwen3.6, so this card's main value is as an architecture-identical control that shows the 3.6 behaviour (next entry) is reproducible across generations.

<!-- ENTRY: intake-4645 -->
## intake-4645 — Nested-MoE · Qwen3.6-35B-A3B

**Verdict: worth_investigating (high).** Qwen3.6-35B-A3B is our frontdoor base (`server_mode.frontdoor`, MTP-Q8_0 GGUF on EPYC), making this the most directly actionable card. The half pool (128/256 experts) weighs 35.37 GiB and keeps 70.29 mean, 97.9% of the 71.78 teacher; the 192-expert export scores 72.94 at 50.38 GiB and the full distilled row 74.71. Retention falls faster below 96 experts (66.72 at 27.87 GiB, 59.42 at 64 experts, 38.16 at 16).

Config agrees with the Qwen3.5 architecture apart from transformers 4.57.1 and explicit `output_router_logits`/`pad_token_id` keys; the card notes the runner loads Qwen3.5 MoE classes and thinking is requested via `--reasoning`. Critical for us: the exported config records `mtp_num_hidden_layers` 0, whereas the frontdoor gains much of its decode rate from MTP speculation. Stage-3 must decide whether the upstream MTP head can be paired with a pruned expert pool (the head itself contains an MoE block whose routing assumes the full pool) or whether the candidate is evaluated on the plain decode path against a plain control.

Expected effect on our stack: on Zen 5 CPU decode, per-token bandwidth is set by the 8 active experts, attention and shared expert, so pool shrinking mainly reduces resident DDR5 footprint (≈ half at M128), page-cache pressure and NUMA spread; tokens/second should be roughly unchanged and must be measured. On one MI210, the full BF16 model (65.39 GiB) exceeds HBM while M128/M192 fit in BF16, opening a GPU-resident unquantized frontdoor candidate. The uniform per-layer expert count keeps the GGUF `expert_count` metadata scalar, so llama.cpp conversion should be mechanical once the export is materialized. Ledger item `w1g-NM-Q36-FD` captures the proposed controlled A/B; INFERENCE.md, MEMORY.md and METHODS.md are queued for Wave-2 from this entry.
