# Stage 2 — worker w0j (run intake-20261225-dec25, policy stage2-quality/v1)

Lane heads: epyc-root `1cccfaf3c`, epyc-orchestrator `64cabac49`, epyc-inference-research `478a77892`, llama.cpp `b50185a54`.

<!-- ENTRY: intake-4581 -->
## intake-4581 — Ash-Eriga/Qwen4-35B-A3B-Thinkingless

**Verdict: worth_investigating (relevance high).** It is a 72 KB edit to the model that already serves `:8070`, so it can be measured on hardware we already run.

### Mechanism

The author applies "Weight-Space Programming" (WSP): a closed-form, gradient-free rank-1 update `W <- W + s·b·aᵀ` to the `shared_expert.down_proj` matrix in 7 of the 40 decoder layers (L = 22, 23, 24, 26, 27, 29, 30). Because the update is rank-1, its contribution on a token is `s·b·(aᵀx)`. Here `x` is the 512-dim shared-expert activation, so the edit only fires when that activation projects onto `a`. The README says `a` was chosen to stay silent during prompt reading, early reasoning and answer generation, and to push only toward the late-stage `</think>` direction. In effect it is a learned-free "close the thought earlier" bias, placed in mid-to-late layers on the one FFN path every token takes. Routed experts are left untouched. The shared expert is the one deterministic path in the MoE, which is why it is a natural place for a global behavioural steer.

`config.json` (extra file) gives `hidden_size 2048` and `shared_expert_intermediate_size 512`, so each down_proj is 512→2048. A rank-1 F32 pair is (512 + 2048) × 4 B = 10,240 B, and over 7 layers that is 71,680 B. This matches the advertised 72 KB GGUF adapter, a useful sanity check that the file is exactly what the card says. The PEFT copy (283 KB) has the scale pre-baked, while the GGUF needs `--lora-scaled …:2.0`. A norm-matched orthogonal control adapter ships alongside it, which makes a proper placebo arm free.

### Results and how much to trust them

GPQA-Diamond, BF16, n = 198, paired seeds, 64k cap:

- **Thinkingless at `high`:** 84.85% at 4,423 mean total tokens.
- **Base at `high`:** 87.37% at 6,921 tokens. Thinkingless uses 36.1% fewer tokens at −2.52 pp, with p = 0.359.
- **Base at `low`:** 82.32% at 5,670 tokens. Thinkingless is +2.53 pp better with 22% fewer tokens.

The operator's "97.1% accuracy" is the relative retention 84.85 / 87.37. With n = 198 the test is underpowered: p = 0.359 means "not distinguishable", not "equal". A 2.5 pp loss on hard science QA is plausible and must be re-measured. The comparison point the author cites, ThinkingCap-Qwen4-35B-A3B (a full fine-tune), reaches 84.22% at 4,009 tokens. So zero-training WSP lands in the same Pareto region as a trained compressor. Fixed-budget and LiveCodeBench v6 results are published only as images, and the README text gives no numbers for them. No per-phase activation traces back up the "silent until `</think>`" claim, so I mark it PARTIAL.

### Stack grounding

`:8070` runs Qwen4-35B-A3B Q4_K_M on MI210 GPU0 (stack_capabilities `text-serving`). KVU-20 closed today on Qwen4-35B-A3B-Q8_0 + DFlash2-BF16. In our llama.cpp fork (`b50185a54`), `src/models/qwen4exp.cpp` builds the shared expert through `build_ffn(..., ffn_down_shexp, ...)`. `llm_graph_context::build_ffn` applies the down projection via `build_lora_mm` (`src/llama-graph.cpp:2445`), so a `--lora-scaled` adapter on `ffn_down_shexp` is honoured on the graph path for both HIP and CPU.

**One trap:** the opt-in fused batch-1 CPU decoder (`src/models/qwen4exp-fused.cpp`, enabled by `GGML_FUSED_DECODE_ON=1`) uses its own `lora_mm` vec_dot helper, which despite the name never consults adapters. On that path the edit would apply during prefill (graph path) but vanish on every decode token. That is exactly where `</think>` is emitted, so an A/B run there would wrongly show "no effect". The orchestrator already plumbs `--lora` / `--lora-scaled` for the DS41F heretic adapter (`scripts/server/stack_commands.py::build_cpu_48t_cool_nodes23_command`), so attaching this adapter is a launch-argv change, not new code. The request-local thinking-budget clamp (`src/backends/repl_thinking_budget.py::effective_request_budget`) truncates thinking. Thinkingless instead shortens thinking within the model's own distribution, so the two compose rather than compete.

### Hardware analysis

- **MI210 (gfx90a):** the base Q4_K_M is already resident. The adapter adds about 72 KB of F32 and, per decoded token, two rank-1 GEMVs (512→1, 1→2048) on 7 layers. That is noise next to one 3B-active MoE step, and no FP8 path is involved. Decode on MI210 is HBM-bandwidth-bound, so a 36% cut in tokens is close to a 36% cut in wall-clock per answer for reasoning-heavy frontdoor turns.
- **DFlash2 drafter interaction:** the drafter was distilled from base outputs. The edit could lower acceptance around the thought-closing region, so acceptance rate must be logged in the A/B.
- **Zen 5 EPYC:** on the graph path the adapter costs nothing measurable. On the fused path it is silently ignored (see the trap above).

### Actionables

- **w0j-A1:** paired GPQA-D plus frontdoor-slice A/B of base vs adapter at scale 2.0 vs control at scale 2.0. Record tokens, accuracy with CI, DFlash2 acceptance, and top-1/KLD outside thinking spans.
- **w0j-A2:** make `supports_fused_decode()` refuse whenever adapters or control vectors are attached.
- **Expansion:** add ThinkingCap-Qwen4-35B-A3B (wave 1) for a head-to-head comparison.

<!-- ENTRY: intake-4582 -->
## intake-4582 — FuseSpec (arXiv 2612.37709, NVIDIA / Cornell Tech)

**Verdict: worth_investigating (relevance high).** It targets two models we serve (Qwen3.8-27B, Gemma4-26B-A4B), and checkpoints are announced. Adoption is gated on that release and on three llama.cpp features we lack.

### Mechanism

FuseSpec turns the frozen target into its own block drafter:

- **Drafting adapter:** a rank-512 LoRA (α = 1024) on attention q/k/v/o. On the hybrid Qwen3.8-27B it also covers the gated-delta-net `in_proj_qkv` and `out_proj`. This adds 370M–990M parameters, versus 564M–2.0B for DSpark.
- **Row gate:** the adapter is switched on per row by a deterministic gate, `h = 0` on next-token verification rows and `h = 1` on mask-token drafting rows (Eq. 3–4).
- **Fused pass:** each forward packs `[x¹:ᴮ ∘ m_{k̂₁} ∘ … ∘ m_{k̂_M}]`.
  - Verification rows keep causal attention with the adapter off, so the target distribution is exact.
  - Each of the M drafting blocks sees the cache, its own provisional prefix `x¹:ᵏ̂ⁱ`, and its own 16 query rows (bidirectional), isolated from other blocks (Suppl. D.3).
  - This costs `B(M+1)` query rows instead of the `B²` rows quadratic (TiDAR-style) decoding needs.
- **Choosing the prefixes:**
  - A 2.5–3.3M-parameter micro-verifier (4 layers, width 176, 8 heads, 32-token context) reads first- and last-layer draft features and predicts per-token acceptance.
  - That estimate is fused with drafter confidence in logit space (0.8 / 0.2, upward-only, Eq. 19–20).
  - A dynamic program over `S_k = ∏ṽ_i` maximises expected progress + coverage − γ_t·M (Eq. 9, 21–24).
  - γ_t is calibrated online from measured ms per extra draft (EMA weight 1/8, λ_lat = 0.5).
- **Bigram head (2.4–4.2M parameters):** rescores the top-256 draft candidates left to right, conditioned on the previous token. It is a nonlinear cousin of DSpark's Markov head.
- **Training:** about 1.58M self-generated trajectories per target (Nemotron post-training v2 prompts) and 20K–50K updates. Training uses two self-conditioned drafting rounds per prefix and a TV + CE loss (weights 2.7 / 0.3, positional decay exp(−j/7)).

### Quantitative results

**Acceptance length per target forward (BF16, portable to our hardware):**

- SPEED-Bench throughput split, greedy: FuseSpec averages 4.6–4.9 versus train-matched DSpark at 2.8–3.8. That is +24–62% over train-matched DSpark and +22–44% over off-the-shelf DSpark.
- Long context is the strength. FuseSpec tau rises to 5.0–5.3 at 8K–16K while DFlash on Qwen3-8B falls to 1.8 at 32K. Low-entropy cells reach 7.4–7.8 on Qwen3.8-27B.
- High-entropy gains are small (Qwen3.8-27B: 2.45–2.58 vs 2.25–2.31).
- On the math/code/chat suite (Table 5) FuseSpec averages 5.51–5.96. On Qwen3.8-27B it is only 5.51 vs DSpark's 5.47, and DSpark wins MATH, AIME and LCB there.
- **Most important for us:** off-the-shelf DFlash-2 on Qwen3.8-27B (the drafter family we run) averages 4.1 versus FuseSpec's 4.7, and is ahead at 1K (4.2 vs 4.1).

**Throughput (FP8 on GB200, concurrency 1, NVFP4 Gemma experts; GB200-specific):** 476–1,159 tok/s versus DSpark's 367–836, or 2.90–3.63× over AR. Per-target gains are +39 / +51 / +30 / +49%.

**Ablations:**

- Fused versus sequential self-speculation: +85–91% tau and +39–43% throughput.
- Selective multi-prefix versus a single fixed prefix: +20–25% tau but only +1.5–4.8% throughput.
- Draft count M: going from 1 to 2 gives +9.7% tau for +1.8% latency; from 5 to 8 gives +1.2% tau for +34% latency.
- Micro-verifier depth (Table 10): 1 vs 4 layers moves acceptance accuracy only 90.30 → 91.06%. A 1-layer verifier would be a cheaper port.
- Micro-verifier overhead is 0.153–0.155 ms, or 1.44–3.71% of a decode round.

**Hybrid-model caveat:** on the hybrid-recurrent Qwen3.8-27B, FuseSpec is capped at M_max = 2, and its per-round latency stays slightly above DSpark (Fig. 9). Every branch needs its own GDN recurrent-state fork.

### Hardware analysis

**MI210 (gfx90a):**

- Only the BF16 acceptance tables carry over. Because gfx90a runs BF16/FP16/INT8 MFMA rather than FP8, the GB200 FP8 throughput figures are context, and the BF16 acceptance tables are the decision input.
- The fused pass processes B(M+1) = 32–96 rows. MI210 has about 181 TFLOPs of BF16 MFMA against about 1.6 TB/s of HBM2e, so for a 27B target the step stays bandwidth-bound only up to roughly a few dozen rows. Like the paper's own hybrid cap, M ≤ 2 is the realistic budget.
- The rank-512 LoRA adds about 2 GB BF16 (or about 1 GB at Q8) of HBM per target. That is affordable next to Qwen3.8-27B Q8 on a 64 GB card, but it competes with the 262k KV budgets.

**Zen 5 EPYC:** a 16-wide verify plus M drafting blocks is a compute-heavy GEMM for AVX-512. Our own recalibration already turns MTP off past d16k on A3B CPU, and DF2 loses to MTP on 48T Q38FN. FuseSpec is therefore a GPU-only lever here.

**llama.cpp gaps:**

- `build_lora_mm` applies an adapter to every row of a ubatch, so a per-row gate (a row-mask multiply on the LoRA branch) is needed.
- A custom block-bidirectional mask is needed.
- Per-branch recurrent-state checkpoints are needed for GDN layers.

KVU-20's recurrent-anchored fork machinery is the closest existing building block for the last item.

### Colab budget

The operator's estimate of 10–25 G4-hours covers at most a downscaled pilot. Generating about 1.58M trajectories of up to 2,048 tokens from a 27B target alone is in the billions of generated tokens. Training then runs 20K updates of about 2.6K draft blocks each through a frozen 27B backbone with up to 6K-token prefixes. That is far beyond 25 hours on one RTX PRO 6000. Released checkpoints would make reproduction unnecessary.

### Actionables

- **w0j-A3:** port the training-free part now: an online latency-calibrated draft-width controller for DFlash2/MTP, replacing hand-tuned n_max/p_min bands.
- **w0j-A4:** watch for the nvidia/FuseSpec-Qwen3.8-27B and -Gemma4-26B-A4B releases (both expanded to wave 1). On release, first measure BF16 tau against DFlash2 on MI210 before any kernel work.
- **w0j-A5:** hold Colab training, and cost a Gemma4 pilot only if the announced nvidia/FuseSpec checkpoints are still unpublished at recheck.

<!-- ENTRY: intake-4583 -->
## intake-4583 — AttuneKV (arXiv 2612.37607, Georgia Tech)

**Verdict: monitor (relevance medium).** It is a clean idea, but it targets pure-attention models, and our multi-agent handoff runs on hybrid linear-attention models.

### Mechanism

When agents share a model, the sender's message KV is imported into the receiver's prompt with a RoPE remap, `k(p′) = Rot(p′)Rot(p)⁻¹k(p)`; values need no transform. Before any recomputation, AttuneKV forwards one token that already exists in the receiver prompt: the turn-closing `<|eot_id|>` / `<|im_end|>` right after the messages. That one query per layer and head yields two signals:

- **Attention weights `a_i`:** these rank which message positions to recompute. The first-order output change from correcting position i scales with `a_i` (Eq. 2, KVShare-style).
- **CAOTE's exact single-entry removal score, `r_i = a_i/(1−a_i)·‖v_i − o‖`:** this ranks which positions to keep.

Defaults are b = 10% recompute and ρ = 50% retain, with `R ⊆ U`. R is recomputed with the full imported cache visible, the remaining positions M∖U are dropped, and the suffix is rebuilt. The distance term is computed from `‖v‖² − 2vᵀo + ‖o‖²`, so no head × token × channel tensor is ever materialised.

### Results

- **Receiver TTFT at 12,288 incoming tokens (H100, Llama-3.1-8B, BF16, batch 1):** 165.9 ms, versus 484.3 ms for Dense (2.92×), 240.6 ms for RelayCaching (1.45×), 186.3 ms for CacheBlend (1.12×) and 439.8 ms for KVCOMM.
- **Message KV kept:** 0.75 GiB versus 1.50 GiB. KVCOMM's anchor pool is about 24 GiB, and its hit rate falls from 100% to 60% at 12K.
- **Quality:** AttuneKV is within 3.56 pp of Dense in the fully-connected (FC) workflow, and above Dense in 5 of the 6 Independent / two-round (CI2) cells.
- **Long-message handoff (~10K tokens):** 76.95% at 112.92 ms, versus Dense at 77.10% and 432.87 ms.
- **Ablations:**
  - Removing recomputation collapses accuracy (GSM8K 82.9 → 24.9, MMLU 73.9 → 36.6), so recomputation carries the method.
  - A one-token probe matches the full suffix (42.5% vs 42.6% coverage of later attention) and is cheaper (20.8 vs 29.2 ms).
  - The choice of retention score barely moves accuracy (removal score 82.4, VATP-style 82.4, attention-only 82.2).
  - Bolting retention onto CacheBlend or RelayCaching costs about 60 ms, versus about 30 ms for AttuneKV, and loses 4–8 pp.
- **Short inputs:** with only 825–3,725 tokens (Table 9), the savings are a few ms except on CI2 (130.8 → 40.0 ms).

### Stack grounding and decision

Our multi-agent fan-out is served by hybrid models. In Qwen4-35B-A3B, 30 of 40 layers are linear attention (config `layer_types`, 3:1 pattern), and those layers keep one recurrent state per sequence rather than per-token KV. A message span generated under the sender's prefix cannot be spliced into a different receiver prefix for those layers. The receiver would have to re-run the recurrent scan, which means full prefill through the whole stack.

The orchestrator instead uses exact trunk-prefix forks anchored on recurrent checkpoints:

- `src/inference/prefix_index.py::fork_enabled`
- `src/inference/trunk_prefill.py::TrunkPrefillRegistry`

KVU-20 closed today: 24/24 exact matches and a 50.86×–52.00× TTFT speedup at a 31,744-token trunk. That beats AttuneKV's 2.92× without any approximation. I therefore decline the cross-context import for the hybrid frontdoor (concrete technical non-transfer), and monitor the one-probe plus CAOTE retention pattern for any pure-attention worker that reuses message bodies under different prefixes. The KVCOMM-style anchor pool is already covered by intake-352 / intake-3276, and these new measurements reinforce not adopting it.

### Hardware analysis

- **MI210 (gfx90a):** the probe is one query row per layer with an FP32 softmax over the visible domain. That is trivially wave64-friendly, and the gather-recompute of 10% of rows is a small prefill.
- **Zen 5 EPYC:** the one-token forward is a GEMV pass.

Neither device is the constraint; the architecture is.

### Actionables

- **w0j-A6:** record the non-transfer and re-open only for a pure-attention multi-agent role.
- **Expansion:** expand github:hungchun0201/attunekv-release to wave 1, to check license, model coverage and whether any hybrid or GQA-only path exists.
