# w1c — Stage-2b Wave-1c Expansion Dive: DFlow & NVIDIA Model-Optimizer SoloSpec / TreeHead PRs (2026-12-15)

- **Lane Head:** `258f084d0e03589afe2afb3d9cb1c6e04bbcbeb2`
- **Live Production `llama.cpp` Reference:** `production-consolidated-v13.1@b50185a54` (`/mnt/raid0/llm/llama.cpp`)
- **Assigned Expansion Intake IDs (`discovered_via: "expansion"`):** `intake-4083` (DFlow), `intake-4084` (Model-Optimizer PR `#3712`), `intake-4085` (Model-Optimizer PR `#3714`)
- **Surfaced From:** `d03` (`intake-4052..4057`, SoloSpec & LiteTree series)
- **Primary Artifacts Audited:**
  - `w1c_arxiv_2609.06498_html.html.txt` (`https://arxiv.org/html/2609.06498v1`, `entry_url = https://arxiv.org/abs/2609.06498v1`)
  - `w1c_modelopt_3712_pr.json.txt` + `w1c_modelopt_3712_files.json` (`https://api.github.com/repos/NVIDIA/Model-Optimizer/pulls/3712`, `entry_url = https://github.com/NVIDIA/Model-Optimizer/pull/3712`, head `59bb0070cf893e1038b81b81afcceeb24556c4d5`)
  - `w1c_modelopt_3714_pr.json.txt` + `w1c_modelopt_3714_files.json` (`https://api.github.com/repos/NVIDIA/Model-Optimizer/pulls/3714`, `entry_url = https://github.com/NVIDIA/Model-Optimizer/pull/3714`, head `aabf34d0e79ea07d412a809e83b7e352ee881388`)

---

## Executive Synthesis & Required Grounding

1. **DFlow (`intake-4083`, `arXiv:2609.06498v1`) vs. `COLAB-DF2-BLOCK16-SWEEP-1` & MI210 DFlash2 Inference:**
   - **Mechanism:** Block diffusion drafters (DFlash/DFlash2) discard verifier hidden states at rejected suffix positions ($\hat{\mathbf{y}}^{(r)}_{a_r+2:K}$) and reset overlapping future positions to $\mathbf{E}_{\mathrm{mask}}$. DFlow reuses those already-computed frozen verifier hidden states at zero extra target forward passes by projecting them through DFlash's shared $\mathbf{W}_c + \operatorname{RMSNorm}$, shifting by $+1$ position to align causal next-token verification with masked same-position drafting, and applying a reject-conditioned $\operatorname{MLP}_\phi([\mathbf{E}(b^{(r)}); \mathbf{E}(\hat{y}^{(r)}_{a_r+1}); \mathbf{h}^{(r)}_i])$ to emit channel-wise scale $\bm{\beta}^{(r)}_i$ and shift $\bm{\gamma}^{(r)}_i$ over $\mathbf{E}_{\mathrm{mask}}$.
   - **Why it does NOT apply zero-training to our current DFlash2 stack:** DFlow is **not** a plug-in inference trick for frozen DFlash2 weights (`Qwen3.8-27B-DFlash2` or `RadixArk/Qwen4-35B-A3B-DFlash2`), nor is it compatible with `COLAB-DF2-BLOCK16-SWEEP-1`'s current ~1 G4-h offline-feature trainer (`df2_colab_trainer.py` / `train_df2.py`):
     1. **Training mismatch:** DFlow's *Multi-Round Self-Conditioned Training* unfolds $k=2$ reject-conditioned rounds requiring **live frozen-target verification passes** per training step (plus Trajectory-Guided Transition). On `Qwen4-35B-A3B` (~35B MoE), running live target forward passes during single-GPU Colab training violates the precomputed offline-feature memory/time budget of the 1 G4-h Phase-1 sweep.
     2. **Runtime `llama.cpp` mismatch (`v13.1@b50185a54`):** Direct audit of `/mnt/raid0/llm/llama.cpp/common/speculative.cpp` shows `common_speculative_process(spec, proc_view)` (`:2021-2081`) extracts target hidden taps (`llama_get_embeddings_layer_inp`) **only for accepted tokens** (not the rejected suffix), and `draft_impl` (`:2521`) builds the draft block strictly from token IDs (`i == 0 ? dp.id_last : mask_token_id`). Supporting DFlow would require extracting rejected-suffix target taps without committing them into `ctx_dft`'s KV cache, running $\operatorname{MLP}_\phi$, and passing modulated float embeddings via `batch.embd`.
     3. **Scope limits:** Evaluated only on small dense `Qwen3-1.7B/4B/8B` with plain 5-layer block-16 DFlash (`80K` ShareGPT, `8× A800`) and `Domino` on `1.7B` — zero MoE (`Qwen4-35B-A3B`), zero GDN hybrid (`Qwen3.8-27B`), zero DFlash2 dynamic-conv/top-16 selector interaction, and no public code/checkpoints. On the positive side, DFlow preserves **fixed block size** (avoiding the dynamic-verify-$M$ MI210 HIP-graph thrashing that killed `DF2-CONFIDENCE-TRUNC-SCREEN-1`), making it worth bookmarking only for a future *online-target* drafter retrain rather than `COLAB-DF2-BLOCK16-SWEEP-1`.

2. **NVIDIA Model-Optimizer PR `#3712` (`intake-4084`) vs. `COLAB-SOLOSPEC-QWEN4-ADAPTER-1`:**
   - **Critical Misattribution Corrected (`d03` & `SoloSpec/docs/TRAINING.md`):** `NVlabs/SoloSpec/docs/TRAINING.md` links `#3712` as *"the public PR revision that contains the recipes, corpus generator and evaluator"*, and `d03` summarized `#3712` as the distributed/offline hybrid training PR. **Direct inspection of `#3712`'s PR metadata (`base = NVIDIA:haoguo/solospec-tools`) and 10-file diff (`+824/-37`) proves `#3712` is `[9/12] SoloSpec: a PyTorch reference decoder that measures acceptance length`** (`solospec_generate` in `solospec_decode.py` + `measure_acceptance.py` + `hf_solospec.py` `_draft`/`_verify_block`/`_next_windows` refactor + `solospec_draft.py` `block_kv` capture).
   - **Where the actual training setup lives:** Training config, LoRA, objective, Nemotron/Qwen3/Qwen3.5/Qwen3.5-MoE/Gemma-4 recipes, packed flash attention + CUDA graphs, and corpus builders live in the **stacked ancestor PRs `#3708` `[1/12]`, `#3835..#3838` `[2..5/12]`, `#3709` `[6/12]`, `#3710` `[7/12]`, and `#3711` `[8/12]`** (all open/unmerged; `#3712` has `state=open`, `mergeable_state=unstable`). Checking out `#3712`'s commit head pulls the cumulative stack, but `#3712`'s own diff contains **no GPU-hour cost, step count, or LoRA rank tables**.
   - **What `#3712`'s diff still confirms for `COLAB-SOLOSPEC-QWEN4-ADAPTER-1`:** `hf_solospec.py` and `README.md` confirm SoloSpec keeps the PEFT LoRA **unmerged** (`set_lora_enabled(self, True/False)`), advances recurrent GDN/Mamba states via `recurrent.advance` on committed verifier tokens, uses `DraftGraphs` CUDA graphs and `_soft_rows` top-$k$ carry, and runs **live frozen-verifier + LoRA-drafter passes on the full base model** (not decoupled offline-feature training). Combined with `d03`'s finding that fine-grained MoE (`Qwen4-35B-A3B`) incurs `3.2–3.7×` AR verify cost on tree verification and `Qwen4-27B` dense is unreleased, **`COLAB-SOLOSPEC-QWEN4-ADAPTER-1` remains strictly BLOCKED (`0` G4-h)**. Furthermore, `measure_acceptance.py` is `batch=1`, eager PyTorch, chains-only, and measures **zero speed** — unusable as a substitute for our `llama.cpp` MI210/Zen 5 throughput gates.

3. **NVIDIA Model-Optimizer PR `#3714` (`intake-4085`) vs. Queued `COLAB-SELECTOR-FIT-1` (`4–12 G4-h`):**
   - **Exact implementation (`[11/12]`, 24 files, `+1604/-49`):** Adds `TreeHead` (`modelopt/torch/speculative/tree_head.py`, 595 lines), `TreeHeadConfig`, `train_tree_head.py` (206 lines), `tree_head:` sections (`n_nodes: 12`, `candidates: 20`, `stock_candidates: 6`) across all 6 `solospec.yaml` recipes (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, Gemma-4, Nemotron-3.5), `TreeHead.backend` enforcement, and a 4-task launcher (`hf_solospec_tree_head.yaml`). Crucially, PR `#3722` (`[12/12] DFlash, DFlash2 and LiLiCorr: tree decoding with the re-scorer head`) extends this exact head to DFlash/DFlash2.
   - **Direct comparison against `COLAB-SELECTOR-FIT-1` (`colab-training-program.md`):**

| Dimension | Queued `COLAB-SELECTOR-FIT-1` (`4–12 G4-h`) | Model-Optimizer PR `#3714` (`TreeHead`) | Assessment for Our Stack |
|---|---|---|---|
| **Target & Regime** | `Qwen4-35B-A3B` DFlash2 (post-`QWEN4-DFLASH-TAP-SOURCE-1`, verifying top-16 lattice first); chain decoding (`T=0`/`T=1`) | Nemotron-3.5-Lightning-30B-A3B SoloSpec (`T=1`, `top_p=0.95`, **12-node trees**); DFlash2 in `#3722` | `AK-DTREE-1/2` is **PARKED** on MI210 and MoE tree verify pays `3.2–3.7×` AR expert-union cost; chain mode is our primary serving regime |
| **Head Architecture** | Native DFlash2 `candidate_selector` (`selector_top_k=16`, `rank=256` codebooks, already wired in `dflash.cpp` + `LLAMA_DFLASH_DEV_SELECT=1`) | `TreeHead` (`K=20`, `rank=512`, `mlp_dim=512`, `hidden_features=32`, 4 `WIDE` BF16 projections `token_prior`, `cand_proj`, `parent_proj`, `hidden_proj`, `slot_table`, `neighbor_rank`, `repeat_bias`) | Switching to `TreeHead` requires new GGUF converter + `llama.cpp` ops, whereas `COLAB-SELECTOR-FIT-1` drops straight into `v13.1` |
| **Training Cost & Memory** | `4–12 G4-h` single-GPU Colab session on recorded lattice steps | Single GPU (`gpus_per_node: 1`), entire dataset in GPU RAM at **~65 KB/step** (`100K` steps $\approx 6.5\text{ GB}$), `epochs=90`, `patience=30`, `batch_size=256` | **Fits Colab Ultra 20x single-GPU envelope effortlessly** |
| **Optimization & Validation Hygiene** | Fail-closed `0`-mismatch offline parity replay; local MI210/Zen 5 gate (`acc >= +0.02`, `decode >= 1.05x`, `KLD <= 0.005`) | Split LR (`lr_wide=6e-5`, `lr=3e-4`), SWA from epoch 2, salted prompt-group split (`_validation`), `>= 99.9%` `_check_replay` gate, FP32 validation replay | **Adopt training hygiene directly** (`SWA`, split LR on wide vocab/hidden projections, salted group split) inside `COLAB-SELECTOR-FIT-1` at `0` added GPU-h |
| **Measured Gain** | `DF2-LAT` `GO` (`27B`: `H=+0.274`, `LB95=+0.217`, `tau_B: 5.647 -> 7.193` oracle headroom) | Nemotron-H GB300 (`T=1`, 64 prompts): `4.963 -> 5.172` replay (`+4.2%`), `4.927 -> 5.120` E2E (`+3.9%` vs `4.618` chains); 8×B300 `3.94 -> 4.26` | Modest `+3.9%` E2E AL lift at `T=1` trees (no `tok/s` reported); test offline against `DF2Drafter` top-16 selector before touching C++ |

---

## Entry-by-Entry Audit

### `intake-4083` — DFlow: Enabling Verifier Information Flow in Block Diffusion Speculative Decoding (`arXiv:2609.06498v1`)
- **URL:** `https://arxiv.org/abs/2609.06498v1` | **arXiv:** `2609.06498` | **Type:** `paper` | **Date:** Sep 06, 2026
- **Authors:** Yaojie Zhang, Linfeng Zhang, Bin Cui, Xupeng Miao (PKU, UESTC, SJTU)
- **Discovered via:** `expansion` (from `d03` / `intake-4054` Ref `[23]`)
- **Verdict:** `worth_investigating` | **Relevance:** `high` | **Novelty:** `high` | **Credibility:** `4/5` | **Verification:** `dive-verified` | **Read depth:** `FULL`
- **Categories:** `speculative_decoding`, `training_distillation`, `inference_serving`, `hardware_optimization`

#### Claim-by-Claim Audit
| # | Claim | Audit | Evidence / Notes |
|---:|---|---|---|
| 0 | Reuses frozen target verifier hidden states from the rejected suffix (via shared $\mathbf{W}_c + \operatorname{RMSNorm}$, $+1$ causal-to-mask shift, and reject-conditioned $\operatorname{MLP}_\phi$ modulating $\mathbf{E}_{\mathrm{mask}}$) at zero extra target passes and `0.51 ms` (`1.2%`) overhead. | **NARROWED** | Verbatim in Abstract, Sec. 4.2, Sec. 5.3. Narrowed for our stack: cannot run zero-training on frozen `DFlash2` GGUFs or `COLAB-DF2-BLOCK16-SWEEP-1`, and `llama.cpp` `common/speculative.cpp:2021-2081, 2521` currently processes accepted rows only and passes `mask_token_id` tokens rather than modulated `batch.embd`. |
| 1 | Multi-Round Self-Conditioned Training unfolds $k=2$ reject-conditioned rounds after the initial mask round using Trajectory-Guided Transition with detached verifier states/transitions (`80K` ShareGPT, `6` epochs, `lr=6e-4`, `8× A800`). | **CONFIRMED** | Verified in Sec. 4.3, Sec. 5.1, Appendix A.1. Requires live frozen target passes during training rather than offline precomputed hidden states. |
| 2 | Improves $T=0$ average acceptance length over DFlash by `+10.4%` (`3.56->3.93`, 1.7B), `+13.2%` (`3.71->4.20`, 4B), `+13.4%` (`3.66->4.15`, 8B), increases SGLang concurrency `1–32` throughput, and lifts Domino (`1.7B`) `4.02->4.50` with online rollout (`2.22` without). | **NARROWED** | Verified in Table 1, Table 2, Table 4. Narrowed: dense `Qwen3-1.7B/4B/8B` with plain 5-layer block-16 DFlash only; zero MoE (`Qwen4-35B-A3B`), hybrid GDN (`Qwen3.8-27B`), DFlash2 conv/top-16 selector, or AMD/CPU measurements. |
| 3 | Evaluated without public code/checkpoints, without MoE/GDN/DFlash2 ablations, and requires retraining + runtime feature extraction changes. | **CONFIRMED** | Verified across Sec. 5–7 and Appendix A.1 (no repo URL released; `AngelSlim` URL is only for EAGLE-3 baseline). |

#### Verified Anchors (`w1c_arxiv_2609.06498_html.html.txt`, `url = https://arxiv.org/html/2609.06498v1`)
- `[0]` (direct, Abstract): `"DFlow reuses the hidden states produced by the target verifier for the rejected suffix to guide subsequent drafting without additional target computation."`
- `[0]` (direct, Sec. 5.3 Runtime Overhead Analysis): `"verifier information relay introduces only 0.51 ms of additional latency, corresponding to merely 1.2% overhead over DFlash."`
- `[1]` (direct, Sec. 4.3 Multi-Round Rollout): `"In practice, we unfold k = 2 k=2 reject conditioned rounds after the initial mask prediction."`
- `[1]` (direct, Sec. 4.3 Target Trajectory Transition): `"The target model remains frozen throughout training, while the verifier representations and round transitions are detached from the computation graph"`
- `[2]` (direct, Sec. 1 Introduction): `"Under greedy decoding, DFlow improves the average acceptance length over DFlash by 10.4% , 13.2% , and 13.4% on the three model scales, respectively."`
- `[2]` (direct, Sec. 6 Compatibility with Domino): `"On Qwen3 1.7B at T = 0 T=0 , Domino achieves an average acceptance length of 4.02 4.02 , compared with 3.56 3.56 for DFlash, while adding DFlow further improves it to 4.50 4.50 ."`
- `[3]` (direct, Sec. 5.1 Training and Implementation Details): `"We train a DFlash drafter with five layers and a draft block size of 16 from scratch for all target models. We use 80K samples from ShareGPT"`

---

### `intake-4084` — NVIDIA/Model-Optimizer PR `#3712`: `[9/12] SoloSpec: a PyTorch reference decoder that measures acceptance length`
- **URL:** `https://github.com/NVIDIA/Model-Optimizer/pull/3712` | **Type:** `repo` | **State:** `open` (`mergeable_state: unstable`, head `59bb0070cf893e1038b81b81afcceeb24556c4d5`, 10 files, `+824/-37`)
- **Author:** `h-guo18` (NVIDIA)
- **Discovered via:** `expansion` (from `d03` / `intake-4053` `docs/TRAINING.md`)
- **Verdict:** `not_applicable` | **Relevance:** `medium` | **Novelty:** `low` | **Credibility:** `4/5` | **Verification:** `dive-verified` | **Read depth:** `FULL`
- **Categories:** `speculative_decoding`, `ssm_hybrid`, `training_distillation`, `local_inference`

#### Claim-by-Claim Audit
| # | Claim | Audit | Evidence / Notes |
|---:|---|---|---|
| 0 | PR `#3712` is `[9/12]` (PyTorch reference AL decoder `solospec_generate` + `measure_acceptance.py`) stacked on `#3711` (`haoguo/solospec-tools`); actual training recipes, LoRA, objective, and CUDA-graph/packed-FA trainer live in PRs `#3708..#3711` and `#3835..#3838`. | **REATTRIBUTED** | Overturns `SoloSpec/docs/TRAINING.md` and `d03.md`'s description of `#3712` as the training-recipe PR: PR `#3712`'s own diff has 10 files focused solely on `solospec_decode.py`, `measure_acceptance.py`, and refactoring `hf_solospec.py`/`solospec_draft.py` for decoding. |
| 1 | `solospec_generate` drafts a block with unmerged LoRA enabled and verifies with LoRA disabled through the training passes, returning exact greedy or speculative-sampled base completions. | **CONFIRMED** | Verified in PR body (`Fix`), `solospec_decode.py`, and `hf_solospec.py` (`set_lora_enabled(self, True/False)`). |
| 2 | Evaluates batch 1, eager PyTorch, chains only, FP32 adapter, with **no speed measured**; 696 CPU unit tests pass and pooled AL matches the authors' unreleased evaluator within a few percent across 6 checkpoints on GB300 (71 coding prompts). | **NARROWED** | Verified in PR body (`Testing`) and `doc/solospec.md` diff. Not usable for MI210/Zen 5 throughput gates; `COLAB-SOLOSPEC-QWEN4-ADAPTER-1` remains strictly BLOCKED (`0` G4-h) as `hf_solospec.py` confirms live full-model training with `recurrent.advance` + `DraftGraphs`. |
| 3 | Cumulative stack confirms unmerged LoRA design across `Nemotron-3.5-Lightning`, `Qwen3.8-27B`, `Qwen3.6-35B-A3B`, and `Gemma-4`, with `#3712` open/unmerged and omitting standalone training GPU-hour tables. | **CONFIRMED** | Verified in `CHANGELOG.rst`, `README.md`, `hf_solospec.py`, and PR JSON metadata (`state: open`, `mergeable_state: unstable`). |

#### Verified Anchors (`w1c_modelopt_3712_pr.json.txt`, `url = https://api.github.com/repos/NVIDIA/Model-Optimizer/pulls/3712`)
- `[0]` (direct, PR body Additional Information): `"Part 9 of 12: SoloSpec training and evaluation, then tree decoding for block drafters."`
- `[0]` (direct, PR body PR stack list): `"9. #3712 [9/12] SoloSpec: a PyTorch reference decoder that measures acceptance length ← this PR"`
- `[1]` (direct, PR body Fix): `"block with the LoRA on and verifies it with the LoRA off through the training passes, greedily at"`
- `[2]` (direct, PR body Testing): `"- **CPU:** 696 tests pass at this head. On tiny models, greedy decoding gives the verifier's greedy"`
- `[3]` (direct, PR body PR stack list): `"6. #3709 [6/12] SoloSpec: support Qwen3, Qwen3.5, Qwen3.5-MoE and Gemma-4"`

---

### `intake-4085` — NVIDIA/Model-Optimizer PR `#3714`: `[11/12] Train a tree re-scorer head for block drafters`
- **URL:** `https://github.com/NVIDIA/Model-Optimizer/pull/3714` | **Type:** `repo` | **State:** `open` (`mergeable_state: unstable`, head `aabf34d0e79ea07d412a809e83b7e352ee881388`, 24 files, `+1604/-49`)
- **Author:** `h-guo18` (NVIDIA)
- **Discovered via:** `expansion` (from `d03` / `intake-4053` `docs/LITETREE_TRAINING.md`)
- **Verdict:** `adopt_patterns` | **Relevance:** `high` | **Novelty:** `medium` | **Credibility:** `4/5` | **Verification:** `dive-verified` | **Read depth:** `FULL`
- **Categories:** `speculative_decoding`, `training_distillation`, `ssm_hybrid`, `inference_serving`

#### Claim-by-Claim Audit
| # | Claim | Audit | Evidence / Notes |
|---:|---|---|---|
| 0 | `TreeHead` (`tree_head.py`) and `train_tree_head.py` train a parent-conditioned re-scorer over each row's top-20 drafter candidates with S&M path-probability-weighted cross-entropy on recorded steps while the drafter stays frozen (`~65 KB/step` in single-GPU memory, SWA from epoch 2, split `lr_wide=6e-5`/`lr=3e-4`). | **CONFIRMED** | Verified in PR body, `tree_head.py:1-595`, `train_tree_head.py:1-206`, `doc/solospec.md`. Directly enriches `COLAB-SELECTOR-FIT-1` training hygiene at `0` added G4-h. |
| 1 | Adds `tree_head` (`n_nodes=12`, `candidates=20`, `stock_candidates=6`) to all 6 SoloSpec recipes (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, Gemma-4, Nemotron-3.5), `TreeHead.backend` enforcement, and 4-task launcher; PR `#3722` (`[12/12]`) extends this head to DFlash, DFlash2, and LiLiCorr. | **CONFIRMED** | Verified in PR body (`Modules touched`, `Additional Information`), `modelopt_recipes/.../solospec.yaml`, `tree_decoding.py:468`. |
| 2 | On GB300 Nemotron 3.5 Lightning 30B-A3B SoloSpec (`T=1`, `top_p=0.95`, 12-node trees, 64 held-out prompts), lifts AL `4.963 -> 5.172` replay (`+4.2%`) and `4.927 -> 5.120` E2E (`+3.9%` vs `4.618` chains); on 8× B300 (300 updates, 128 prompts), `3.94 -> 4.26`. | **NARROWED** | Verbatim in PR body (`Testing`). Narrowed: `T=1` 12-node trees on Nemotron-H SoloSpec on GB300/B300 (no tok/s reported); on our MI210 stack, `AK-DTREE-1/2` is PARKED and MoE tree verify pays `3.2–3.7×` AR cost, so `TreeHead` must not displace `COLAB-SELECTOR-FIT-1`'s wired top-16 rank-256 chain selector without an offline win. |
| 3 | 715 CPU tests pass reproducing the authors' re-scorer bitwise, and training keeps the best replayed epoch after `>=99.9%` replay verification; PR remains open/unmerged and notes MoE batch-dependent near-tie drift requires paired replay. | **CONFIRMED** | Verified in PR body, `train_tree_head.py:_check_replay`, `doc/solospec.md`. |

#### Verified Anchors (`w1c_modelopt_3714_pr.json.txt`, `url = https://api.github.com/repos/NVIDIA/Model-Optimizer/pulls/3714`)
- `[0]` (direct, PR body Fix): ``"drafter's log-probs and hidden states and the verifier's embeddings; `train_tree_head.py` trains it"``
- `[0]` (direct, PR body Fix): `"on recorded steps with the drafter frozen. Verification is unchanged, so decoding stays lossless."`
- `[1]` (direct, PR body Modules touched): ``"- `modelopt/torch/speculative`: `tree_head.py`; `tree_generate` refuses a head of another backend."``
- `[1]` (direct, PR body PR stack list): `"12. #3722 [12/12] DFlash, DFlash2 and LiLiCorr: tree decoding with the re-scorer head"`
- `[2]` (direct, PR body Testing): `"0.95, 12-node trees, 64 held-out prompts: the head lifts AL from 4.963 to 5.172 by paired replay"`
- `[2]` (direct, PR body Testing): `"(+4.2%) and from 4.927 to 5.120 end to end (+3.9%; chains: 4.618)."`
- `[3]` (direct, PR body Testing): `"- **CPU:** 715 tests pass at this head. Checked offline on CPU, the head reproduces the SoloSpec"`

---

## Hardware Principles & Applicability (MI210 `gfx90a` & EPYC 9655 Zen 5)

1. **Fixed-Shape Verification Beats Dynamic Widths on `gfx90a` (`intake-4083`):** Unlike variable-length early truncation (`DF2-CONFIDENCE-TRUNC-SCREEN-1`, dropped after thrashing MI210 HIP-graph reuse `-31.6%..-58.4%`), DFlow preserves a fixed draft block size (`16`), making its `0.51 ms` (`1.2%`) relay overhead HIP-graph-friendly — though `llama.cpp` would need rejected-suffix feature extraction and `batch.embd` block inputs.
2. **Single-GPU In-Memory Step Replay (`intake-4085`):** Storing recorded tree/lattice steps with drafter hidden states at `~65 KB/step` fits cleanly in a single Colab RTX PRO 6000 / G4 VM (`<= 10 GB` for `100K+` steps) with zero target-model residency during head fitting, matching our `COLAB-SELECTOR-FIT-1` offline-replay constraint.
3. **MoE Near-Tie Sensitivity & Chain-vs-Tree Split (`intake-4085`):** `#3714` confirms MoE routing makes near-tie samples sensitive to batch size during tree verification (`doc/solospec.md`), reinforcing our `COLAB-SELECTOR-FIT-1` `0`-mismatch offline parity gate and our `AK-DTREE-1/2` park on MI210 MoE (`Qwen4-35B-A3B`).

---

## Overturns & Corrections

- **`intake-4084` (REATTRIBUTED PR scope):** *Belief (from `SoloSpec/docs/TRAINING.md` & `d03`):* Model-Optimizer PR `#3712` contains the SoloSpec hybrid training recipes, LoRA config, and compute setup. *Actual:* `#3712` is `[9/12]` (PyTorch reference AL evaluator `solospec_generate` + `measure_acceptance.py`, `10` files); training recipes, LoRA, objective, and CUDA-graph/packed-FA trainer reside in stacked ancestor PRs `#3708..#3711` and `#3835..#3838`.
- **`intake-4083` (NARROWED applicability to `COLAB-DF2-BLOCK16-SWEEP-1` & live DFlash2):** *Belief:* DFlow might immediately improve our queued `COLAB-DF2-BLOCK16-SWEEP-1` or MI210 `DFlash2` inference. *Actual:* DFlow requires live frozen-target $k=2$ multi-round training (incompatible with `train_df2.py` offline-feature training) plus `llama.cpp` `common/speculative.cpp` changes to capture rejected-suffix target taps and pass modulated `batch.embd`.
- **`intake-4085` (NARROWED `TreeHead` vs. `COLAB-SELECTOR-FIT-1`):** *Belief:* `#3714` directly replaces `COLAB-SELECTOR-FIT-1`. *Actual:* `#3714`'s `TreeHead` targets 12-node trees at `T=1` (`+3.9%` E2E AL on Nemotron-H) and needs `#3722` + new C++ tensors for DFlash2, whereas `COLAB-SELECTOR-FIT-1` fits the already-wired `dflash.cpp` top-16 rank-256 chain selector; `#3714`'s training hygiene (`SWA`, split `lr_wide`, salted group split, `~65 KB/step` in-RAM replay) transfers immediately at `0` added Colab G4-h.

---

## Derived-Actionables / Proposed Recommendations

| ID | Intake(s) | Owner Handoff | Posture | Action & Gate |
|---|---|---|---|---|
| **W1C-A1** | `intake-4085` | `handoffs/active/colab-training-program.md` (`INF-89`, lane S3+S2) | `cheap-screen-now` | **Upgrade `COLAB-SELECTOR-FIT-1` training hygiene (`0` added G4-h):** Adopt `#3714`'s SWA (epoch >= 2), split LR (`lr_wide` on wide projection/codebook weights vs. `lr` on small biases/MLPs), and salted prompt-group split inside `colab_selector_fit.py`; keep the wired `dflash.cpp` top-16 rank-256 selector as primary arm and test `#3714`-style `TreeHead` (plus `#3722` inspection) offline on CPU replay before adding any C++ loader code. |
| **W1C-A2** | `intake-4084` | `handoffs/active/colab-training-program.md` (`INF-89`, lane S3) | `defer` (BLOCKED) | **Keep `COLAB-SOLOSPEC-QWEN4-ADAPTER-1` strictly BLOCKED (`0` G4-h):** Correct `d03`/`TRAINING.md` attribution (training recipes live in `#3708..#3711`/`#3835..#3838`, not `#3712` `[9/12]`). Only inspect stacked training PRs `#3709/#3710/#3711/#3835..#3838` if `D03-A3` (`Qwen3.8-27B-SoloSpec` local `llama.cpp` prototype) first clears `>= 1.15×` over DFlash2 and `Qwen4-27B` dense releases. |
| **W1C-A3** | `intake-4083` | `handoffs/active/speculative-decoding.md` (`INF-50`) + `handoffs/active/colab-training-program.md` | `monitor` | **Monitor DFlow (`2609.06498`) outside `COLAB-DF2-BLOCK16-SWEEP-1`:** Do NOT block or alter the `~1 G4-h` offline-feature `COLAB-DF2-BLOCK16-SWEEP-1` sweep. Revisit DFlow's `+1`-shifted rejected-suffix verifier relay + `MLP_phi` only if a future funded `DFlash2` retrain adopts online frozen-target rollouts and `common/speculative.cpp` adds rejected-suffix tap extraction + `batch.embd` block inputs. |

---

## Dive-Surfaced Sources

1. **`[ingest-and-dive]` NVIDIA Model-Optimizer PR `#3722` (`[12/12] DFlash, DFlash2 and LiLiCorr: tree decoding with the re-scorer head`)** — `https://github.com/NVIDIA/Model-Optimizer/pull/3722` (observed in `w1c_modelopt_3712_pr.json.txt` & `w1c_modelopt_3714_pr.json.txt`): Directly wires `#3714`'s `TreeHead` to our exact `DFlash`/`DFlash2`/`LiLiCorr` drafter family.
2. **`[record-only]` NVIDIA Model-Optimizer SoloSpec training stack PRs `#3709` (`[6/12]` Qwen3/3.5/3.5-MoE/Gemma-4), `#3710` (`[7/12]` packed FA + CUDA graphs), `#3711` (`[8/12]` base & corpus builders), `#3713` (`[10/12]` sample-and-match tree decoding)** — `https://github.com/NVIDIA/Model-Optimizer/pull/{3709,3710,3711,3713}` (observed in `w1c_modelopt_3712_pr.json.txt` & `w1c_modelopt_3714_pr.json.txt`): Required only if `D03-A3` unblocks `COLAB-SOLOSPEC-QWEN4-ADAPTER-1`.
