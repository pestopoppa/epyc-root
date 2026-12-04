# Wave 2C: DSpine2 code, SpecForge DSpine, and GTO

**Lane head:** `5c00afcea55ad5593770f39084647bcb210fd2de` · **Shard:** wave2/wave2c · **JSON:** `/mnt/raid0/llm/tmp/dive-dec04-2026/wave2_shards/wave2c.json`
**Anchors:** 19 of 19 pass `check_quote.py` (exit 0, found and numeric_ok, sha256 matches).

## Headline

- **DSpine2 (intake-3479)** is SpecForge's DFlash2 backbone with an *AdjacentInjection* added after every layer. Each block position gets a gated, rank-1024 message from the previous position's feature. Position 1 instead gets the transfer code of the already-accepted anchor token. Attention stays bidirectional.
  - DSpine2 also has `refine()`/`transition_scores`, which rescore top-16 × top-16 adjacent candidate pairs.
  - **This is the transferable idea for us:** a learned first-order correction to the per-position independence that DDTree assumes over DFlash2 marginals.
- **SpecForge @2dadea10 (intake-3480)** trains **DSpine v1** (DFlash base), not DSpine2.
  - The registry whitelists only `DSpineDraftModel`.
  - The only overrides are `num_hidden_layers` and `block_size`, so there is no width override.
  - `spec_generate` raises NotImplementedError, so there is no reference serving path.
  - It does have a STREAMING (server-capture) feature contract.
- **GTO (intake-3481)** is the tree-aware sibling of VSD (intake-3464).
  - It trains on an LSE draft-tree reward with group-debiased PPO.
  - Gain over EAGLE-3 is +7.7% speedup at T=0 and only +5.6% at T=1, at A100 batch 1.
  - It needs no serving change.
  - It needs online target probabilities for every tree token at training time: about 200 A100-h at 8B.

## Per-entry findings

### intake-3479: `dspine2_model.py` · adopt_patterns · relevance medium · credibility 4
- `DSpine2DraftModel(DFlash2DraftModel)`. `_init_draft_head` is a no-op: the DFlash2 head is replaced by injection, `transfer_codes` and `refine()`.
- Backbone per the docstring and `glm53_dspine_config.json`: 2-tap grouped dynamic conv, `is_causal=false`, sliding window 2048, rope 1e4, 5 layers, hidden 4096, block 16.
  - Estimated size: about 1.05B params, about 2.1 GB bf16.
  - Plus a `transfer_codes` buffer of 154880×1024: about 634 MB fp32, or 317 MB bf16.
- **"Causal spine"** means a chain within the block from each predecessor to its successor (zero-init writes, sigmoid gate). It is *not* causal attention.
- **Leakage:** forced `replace_mask=None` when not causal, plus `replacement_probability 0.0` in the config. SpecForge's own defaults are 0.5 and 3 layers. With no replacement, the only token read is the anchor, so the leak-free claim is confirmed.
- **"Bit-identical at step 0"** is PARTIAL. The zero-init writes make the hidden path exact, but the head is replaced. Not executed here.
- **NarrowSpec (intake-2725):** blocked. The readouts are `Linear(hidden_size, rank)` initialised from the lm_head width, and SpecForge asserts head shape == (vocab, hidden). This confirms the wave1e finding.

### intake-3480: SpecForge `algorithms/dspine` listing · adopt_patterns · relevance medium · credibility 4
- The anchored source is the GitHub API listing only: 4 files (`model.py` 11491 B, `providers.py` 8015 B, `strategy.py` 3877 B, `__init__.py` 116 B).
- **Limitation:** the listing contains no code. I fetched the raw files at the same SHA as supplementary, unanchored material (`repos_w2/specforge_dspine_2dadea10/`) and read them in full.
- **Loss:**
  - `0.1·CE + 0.9·teacher_L1`.
  - A top-16 refinement term (CE + L1, gated on candidate mass > 1e-4).
  - A β-scheduled alignment term: 1 − cos(layer features, code[label]).
  - `lm_head` and `embed` are frozen; decay γ=7.
  - The strategy runs a no-grad CE prepass over the grad-accumulation window, then replays with RNG restore.
- dspine-trainer (intake-3440) imports `specforge.modeling.draft.dspine.DSpineDraftModel`, so it trains v1, not the DSpine2 on the card.

### intake-3481: GTO (arXiv 2509.22134v2) · worth_investigating · relevance high · credibility 4
- **Misalignment** (EAGLE-3, LLaMA-3.1-8B): 19–34% of greedy paths are pruned, and the accepted path equals the greedy one only 36–49% of the time.
- **Reward:** r = LSE_η=1 over branches of L_i, where L_i is the sum of products of target probabilities along branch i. It is sampling-free.
- **Theorem 1:** for T>0, a higher r gives strictly higher expected acceptance length. For T=0, this only holds beyond the smooth-max slack.
- **Phase II:**
  - K=16 groups of m=8 adjacent prefixes per sequence.
  - Reward R = r(M) − r(M₀ frozen), z-scored within each group.
  - PPO clip on the geometric-mean ratio along the longest accepted sequence.
  - Combined loss: L_tok + 0.5·L_GTO.
  - Tree settings: top-k 10, g=60, depth 7.
- **Results:**
  - Qwen3-8B average SR 2.50→2.72 at T=0 and 2.36→2.47 at T=1.
  - LLaMA-3.3-70B 4.06→4.22.
  - GRIFFIN/HASS + GTO: +7.8% and +8.3%.
- **Ablations** (one model only):
  - LSE beats Max by 2.1% and Sum by 4.8%.
  - Debiasing adds +5.0%.
  - Best group size is m ∈ [4,8].
  - Depth-8 extrapolation sometimes beats the training depth of 7.
- **Weak spot:** the continual-training control (+200 GPU-h of EAGLE-3) covers only one target, DeepSeek-R1-Distill-8B.

## Performance principles and dual-hardware applicability

| Principle | MI210 gfx90a (wave64, 64 KB LDS, no FP8/FP4) | EPYC 9655 Zen 5 | ROI |
|---|---|---|---|
| Pairwise transition rescoring over block top-k (DSpine `refine`) | about 2 GFLOP and about 14 MB of weights per block; fuses as gated low-rank GEMV; bf16 MFMA | weights fit in L3; about 4 ms per 1B-drafter block at about 500 GB/s dominates, refine is negligible | Medium: needs training. Price it first with D4-W2C-3479-01 |
| DFlash2 backbone (bidirectional block attention + 2-tap conv) | already in our HIP lane; conv is elementwise | already in CPU lane | n/a (in production) |
| Tree-reward drafter fine-tune (GTO) | zero serving cost. Training: 8B target bf16 + 2 drafters fits 64 GiB; 27B bf16 does not, so it needs quantised or cached target probabilities | zero serving cost; training impractical | Medium-high: about 5–9% at no runtime cost, gated on a trainer |
| SpecForge streaming/offline capture contract | ROCm PyTorch eager/sdpa OK; flex/Triton/liger need a gfx90a smoke | llama.cpp capture shim → `specforge_hidden_states_v1` | Enabler |
| Narrow drafter (NarrowSpec × DSpine) | blocked: width tied to the target | blocked | Low; close the thread |

## Claim ledger

| Entry | Claim | Status |
|---|---|---|
| 3479 | 0 subclass/head replacement | CONFIRMED |
| 3479 | 1 DFlash2 backbone (2048 window, rope 10000) | CONFIRMED |
| 3479 | 2 per-layer injection + features | CONFIRMED (narrowed: chain within block, not causal attention) |
| 3479 | 3 whitened-PCA transfer codes | CONFIRMED |
| 3479 | 4 zero future leakage | CONFIRMED (narrowed: replacement disabled vs SpecForge default) |
| 3479 | 5 refine = predecessor-code correction | CONFIRMED |
| 3479 | 6 bit-identical at step 0 | PARTIAL (hidden path only; not executed) |
| 3480 | 0 four-file package @2dadea10 | CONFIRMED |
| 3480 | 1–3 file sizes / roles | CONFIRMED (code from unanchored raw fetch) |
| 3481 | 0 misalignment 19–34% / 36–49% | CONFIRMED |
| 3481 | 1 LSE tree reward, η=1 | CONFIRMED |
| 3481 | 2 grouping m=8, ω=0.5, PPO clip | CONFIRMED |
| 3481 | 3 +7.4% τ / +7.7% SR | PARTIAL (T=0; T=1 is +5.6%) |
| 3481 | 4 continual-training control | PARTIAL (single model) |
| 3481 | 5 200/400/900 GPU-h | CONFIRMED |
| 3481 | 6 ablations (LSE, debias +5.0%) | CONFIRMED (single model) |
| 3481 | 7 tree-config robustness (depth 6–8, 50–70 tokens) | CONFIRMED |

**Corrections to prior entries:**
- **intake-3440:** "SpecForge supplies model and loss" applies to DSpine v1, not DSpine2.
- **intake-3439:** DSpine2 training needs an out-of-tree fork; it is not in upstream registration.
- **Wave1e's "not on-policy" note:** SpecForge has a server-streaming capture contract, but whether the data is on-policy still depends on who generates the text.

## Derived actionables

| ID | Action | Disposition | Owner |
|---|---|---|---|
| D4-W2C-3479-01 | Replay logged DFlash2+DDTree rounds to bound what a pairwise transition rescorer could add | monitor | handoffs/active/speculative-decoding.md |
| D4-W2C-3479-02 | Close NarrowSpec × DSpine2 width-folding (width tied to the target) | knowledge_only | handoffs/active/speculative-decoding.md |
| D4-W2C-3480-01 | MI210 smoke of SpecForge dspine: sdpa without liger first, then flex/Triton | monitor | handoffs/active/speculative-decoding.md |
| D4-W2C-3480-02 | Spec a llama.cpp capture writer that emits `specforge_hidden_states_v1` | monitor | handoffs/active/speculative-decoding.md |
| D4-W2C-3481-01 | Replicate GTO Fig. 2(a) on DFlash2+DDTree verify logs (greedy-chain pruned/accepted rates) | monitor | handoffs/active/speculative-decoding.md |
| D4-W2C-3481-02 | GTO Phase II with DDTree as the tree policy G, with an equal-GPU-h control and a VSD arm, after the baseline trainer exists | monitor | handoffs/active/speculative-decoding.md |

## Dive-surfaced sources

| Source | Bears on | What it settles | Recommendation |
|---|---|---|---|
| SpecForge `modeling/draft/dflash2.py` @2dadea10 | 3479 | the DFlash2 head/selector that DSpine2 removes; whether "bit-identical" covers the logits | ingest-and-dive |
| SpecForge `core/fused_loss.py` @2dadea10 | 3480 | whether `teacher_l1` is the TV/acceptance surrogate | ingest-and-dive |
| github.com/hsj576/GTO | 3481 | real per-step tree-scoring cost; whether it adapts to block drafters | ingest-and-dive |

Artifact audit: clean
