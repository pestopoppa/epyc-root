# Cluster D Deep Dive: Looped Qwen3.8-27B, Recurrent Depth, Apple LoopCD & DFlash2 Recalibration Plan

**Run:** 2026-11-30 Research Intake (Sweep 1 — Cluster D)  
**Target Hardware Lens:** AMD Instinct MI210 (`gfx90a`, CDNA2, 64 GiB HBM2e, 64 KiB LDS, wave64, ROCm 6.2) **AND** AMD EPYC 9655 Zen 5 (`96C/192T`, AVX-512, 1.13 TB DDR5-5600 `E22` 485.9–539.3 GB/s)  
**Kernel Baseline:** Frozen production `v10` (`ffc1bac82`); active experimental candidate `C25` (`e2248eb21`, `llama-server --version` `10784`, permanent stores `{cpu,gpu}-20261130-e2248eb21-c25`)  
**Claim Grammar:** **MEASURED** = local EPYC/MI210 hardware observation; **CLAIMED** = verified in fetched external primary source on disk; **PROJECTION** = explicit arithmetic over measured inputs.  
**Policy Note:** Complies with `vidya-belief-quarantine` (commit SHAs + artifact paths recorded directly; no `[belief: ...]` or `VB-*-WIRE` tags). All external fetched text is treated strictly as data.

---

## 1. Executive Summary & Cross-Source Verification Matrix

Cluster D evaluates a tight 5-source ecosystem centered on retrofitting **recurrent latent depth** onto frozen `Qwen/Qwen3.8-27B` (`jasontitus/loopedqwen` / `sliderforthewin/Looped-Qwen3.8-27B`, MIT-licensed) paired with Apple's training-free **LoopCD** contrastive decoding (`arXiv:2610.02185v1`), and produces the operator-requested grounded engineering and MI210 card-day estimate for **DFlash2 drafter recalibration**.

| Temp ID | Source & Pinned Revision | Raw Artifact SHA-256 (12 hex) | Verification State | Key Verified Takeaway |
|---|---|---|---|---|
| **D-01** | X post `https://x.com/NFT_Chen/status/2126980106841436446` (fetched via `publish.x.com/oembed`, 2026-11-29) | `31e0c78f0dff` | `stage1-unverified` (JSON oEmbed; core "adaptive depth" claim **OVERTURNED** by `D-03`) | Chinese-language hype summary citing `+6.3` coding pts and `-52%` think tokens for `0.23%` (`240 MB`) params; **falsely claims** dynamic per-task adaptive looping. |
| **D-02** | Jason Titus blog: *Looped Qwen3.8-27B: Retrofitting Recurrent Depth onto a Frozen Open Model* (`blog.tiltastech.com/projects/looped-qwen38-recurrent-depth/`, updated 2026-11-29) | `ab356bba0930` | `dive-verified` (`FULL`) | Author's technical write-up of `v3`/`v3.1.2`, paired `LoopCD-Hidden` ablations (`+3.2 pp` across 314 thinking items), and 18-cell low-bit/Bonsai grid. **Two technical misstatements** caught in sub-note against `D-03` code (FP32 vs BF16 storage; no SwiGLU in `WorkspaceEntry`). |
| **D-03** | GitHub `jasontitus/loopedqwen` @ **`7c8cecca78e74cb7c4532446d1d1fbbae367efd9`** (`@7c8cecc`, MIT) | `8929da890917` (README), `7a0cb5a0e6d1` (`looped_qwen38.py`), `b197c4a63e04` (`train_drafter.py`), `ebd64f2ced2c` (`modeling_looped_qwen3_5.py`) | `dive-verified` (`FULL`) | Complete MLX training + `vllm_looped_qwen38` CUDA plugin + `mlx-serve` Zig plugin (`v0.3.5`) + log-space WY GDN scan + `train_drafter.py` (`mtp` and `dflash_bridge`) + `build_loop_mixed_pack.py` + `qwen4_exp` Flash-Next loop scaffolding. Zero `llama.cpp` integration. |
| **D-04** | HuggingFace `sliderforthewin/Looped-Qwen3.8-27B` @ `121768407da1c98dc883dc5b2390cfaa06d234a3` (MIT) | `9e35cb133272` (README), `6087606feb63` (`ckpt_final.json`), `01e3d0977358` (`v3.1/ckpt_200.json`) | `dive-verified` (`FULL`) | Drop-in overlay repo (**no `config.json`** — uses `ckpt_*.json` metadata): `ckpt_final.safetensors` (`240 MB`, `682` tensors, `62,853,632` params), `v3.1/ckpt_200.safetensors` (`--lam-stop 0.50`), calibrated `model-mtp.safetensors` (`810 MB`, 15 BF16 tensors), prebuilt macOS `liblooped_qwen38.dylib`. |
| **D-05** | Apple Research: *Decoding Looped Transformers Better for (Almost) Free* (**LoopCD**, `arXiv:2610.02185v1`, 2026-10-01) | `170075f9eac7` | `dive-verified` (`FULL`) | **Training-free inference-time contrastive decoding** (NOT continual depth training): contrasts final recurrent state $h_R$ against early iteration $h_1$ via `LoopCD-Hidden` ($1.000\times$ FLOPs) or `LoopCD-Logits` (1 extra coda+head pass). Lifts Ouro-2.6B-Thinking AIME24 `61.88% → 73.33%`, Huginn HumanEval `22.56% → 31.71%`, and matches full-depth unguided accuracy at half iterations (`22.5%–48.2%` FLOP reduction). |

### Four Primary-Source Audit Corrections Caught by Code Inspection

1. **`D-01` (`@NFT_Chen`) overstates adaptive per-task looping (OVERTURNED):** The X post claims *"stronger adaptive compute depth, the model dynamically loops and refines in latent space according to task difficulty — more rounds on complex data, fast convergence on simple data."* **False for every shipped checkpoint and serving plugin.** `Looped-Qwen3.8-27B` (`v3`/`v3.1.2`) runs a **static integer depth `T`** fixed at server launch in both `vllm_looped_qwen38` (`VLLM_LOOPED_NUM_PASSES`) and `mlx-serve` (`LOOPED_QWEN38_NUM_PASSES`), or per forward call in Python `mlx-lm`. Per-token adaptive halting (`ACT` / `EchoLock`) is explicitly listed as unimplemented future work in `docs/TO_EXPLORE.md` §3 and `docs/V4_DEEP_PLAN.md` §3.3 (`norm_gated_echolock_halt` in `loop_guards.py` is an opt-in utility not called by `LoopedQwen3_5Model.forward()`). What adapts dynamically per prompt is the **emitted `<think>` length** (`</think>` emission timing), not internal loop depth `T`.
2. **`D-02` blog sub-note misstates adapter precision and `WorkspaceEntry` nonlinearity (CORRECTED):** The blog sub-note writes *"The 62.85M-param BF16 adapter adds a per-pass RMSNorm + SwiGLU workspace entry gate."* Line-by-line inspection of `looped_qwen38.py:428-493` and `vllm_looped_qwen38/layers.py:249-326` proves:
   - Stored checkpoint weights are **FP32**, not BF16: $62{,}853{,}632 \times 4\text{ B} = 251{,}414{,}528\text{ B} = \mathbf{239.77\text{ MiB}} \approx 240\text{ MB}$ (BF16 would be `119.88 MiB`). `PreFoldedWorkspaceEntry` and `PreFoldedCrossPassMixer` execute in **FP32** at inference; only `SlicedLoRALinear` casts folded LoRA factors to BF16 during `eval()` (`fp32_lora_eval: false`).
   - `WorkspaceEntry` has **no SwiGLU** anywhere: it is pure linear rank-128 bottleneck `(cat([norm_s(s_prev), norm_a(anchor)]) @ entry_a.T) @ entry_b.T` plus `tanh(gs) * (rms_match(norm_s(s_prev), anchor) - anchor)`.
3. **`D-04` HF summary omits coda LoRAs on `L40..51` (NARROWED):** The HF top-level bullets describe the `240 MB` adapter as wrapping middle layers `24..39`. In code (`looped_qwen38.py:657-666`, `ckpt_final.json`), **`15,939,072` parameters (`25.4%` of the adapter, `144` tensors)** are **rank-16 coda LoRAs on layers `L40..51`** (`coda_lora_layers=12`), active whenever `T > 1` and disabled at `T = 1`.
4. **`D-05` (`arXiv:2610.02185v1`, LoopCD) scope clarification:** LoopCD is **pure inference-time contrastive decoding**, not continual depth adaptation training. It cannot retrofit loops onto a non-looped model by itself (though it pairs orthogonally with Chen et al.'s training-free damped-residual loop `arXiv:2605.23872` and Jason Titus's trained gated-workspace retrofit `D-03`).

---

## 2. Line-by-Line Code Audit of `jasontitus/loopedqwen` (`@7c8cecc`)

### 2.1 Exact 62,853,632-Parameter / 682-Tensor Gated-Workspace Architecture

Base trunk `Qwen/Qwen3.8-27B` (verified against local `/mnt/raid0/llm/models/Qwen3.8-27B-Q8_0.gguf` header):
- `64` trunk decoder blocks (`block_count = 65` incl. 1 NextN MTP layer), `16` hybrid macro-blocks of `3× GatedDeltaNet + 1× Gated Full Attention` (`48` GDN + `16` FA).
- `hidden_size = 5120`, `intermediate_size = 17408`, `vocab_size = 248320`.
- Full Attention: `24` Q heads (doubled for output gate: `q_proj` out `24 × 256 × 2 = 12288`), `4` KV heads, `head_dim = 256` (`kv_dim = 1024`), `o_proj` in `6144`.
- GatedDeltaNet: `16` key heads × `128` (`key_dim = 2048`), `48` value heads × `128` (`val_dim = 6144`), `in_proj_qkv` out `10240`, `in_proj_a`/`in_proj_b` out `48`, `conv_kernel = 4`, `out_proj` in `6144`.

Partitioning (`ckpt_final.json` & `v3.1/ckpt_200.json`: `core_start=24, core_end=40, mode="gated_workspace", entry_rank=128, mixer_rank=128, lora_rank=16, lora_alpha=32.0, lora_targets="routing_and_out", coda_lora_rank=16, coda_lora_layers=12, per_pass_conditioning=true, max_passes=8`, `T_max=4`):
- **Prelude (`L0..23`, 24 layers = 18 GDN + 6 FA):** 100% frozen, run once, outputs `anchor = h_23`.
- **Pass-0 Core (`L24..39`, 16 layers = 12 GDN + 4 FA):** 100% frozen with **core LoRA OFF** (`_set_core_lora_active(False)`), outputs `m_0 = s_0`. When `T = 1`, coda LoRA is also OFF (`_set_coda_lora_active(T > 1)`), guaranteeing **bit-exact Stock `Qwen3.8-27B` identity**.
- **Extra Core Passes (`p = 1 .. T-1`, `p_idx = p - 1`, `rem_idx = T - 1 - p`, clamped to `max_slot = T_max - 2 = 2`):**
  1. **`WorkspaceEntry`** (`looped_qwen38.py:428-492`, FP32):
     $$n_s = \text{RMSNorm}_s(s_{p-1}), \quad n_a = \text{RMSNorm}_a(a), \quad \hat{s} = \text{rms\_match}(n_s, a)$$
     $$x_0^{(p)} = a + \tanh\!\big(g_{\text{state}}(p,r)\big)\odot(\hat{s} - a) + g_{\text{mix}}(p,r)\odot\big([n_s, n_a] E_A^\top E_B^\top\big)$$
     Zero-init on `g_state_*` and `g_mix_*` gives step-0 exact identity while preserving full-rank 5120-d gradient on step 0 (`dL/dg_state != 0`).
  2. **`CrossPassMixer`** (`looped_qwen38.py:495-541`, 1 per core layer, FP32):
     $$x' = x + \delta\kappa(p,r)\odot x + \gamma(p,r)\odot\big(\text{RMSNorm}(s_{p-1}) M_A^\top M_B^\top\big)$$
     Note: `m_prev` is the **core-exit state `s_{p-1}`** broadcast to all 16 layers of pass `p` (not per-layer previous states), and `1 + delta_kappa` prevents AdamW weight decay from shrinking the residual stream (`is_no_weight_decay_key` also exempts all norms/gates/pass deltas).
  3. **Pass-Gated `LoRALinear`** (`looped_qwen38.py:342-425`): Rank-16 (`alpha/r = 2.0`), modulated by `1 + pass_delta[pi] + rem_delta[ri]` (`7` extra-pass slots since `max_passes = 8`). Applied to `routing_and_out` projections (`in_proj_qkv, in_proj_b, in_proj_a, out_proj` on GDN; `q, k, v, o` on FA; `up_proj, down_proj` on MLP — **`gate_proj` and GDN `in_proj_z` are NOT LoRA-wrapped**).
- **LoopCD-Hidden Exit** (`looped_qwen38.py:1298-1312`, `modeling_looped_qwen3_5.py:1006-1045`): Right before Coda `L40`, for thinking tokens only (`thinking=False → ω=0`):
  $$h_{\text{cd}} = \text{rms\_match}\!\big(m_{T-1} + \omega(m_{T-1} - m_{\text{ref}}),\, m_{T-1}\big)$$
  Default at `T=3`: `ω = 0.15`, `ref = "prev"` ($m_{T-2}$). At `T=2`: `ω = 0.25`, `ref = "first"` ($m_0$). Optional `loop_guards.py` adds FP32 massive-outlier channel preservation (`outlier_rms_thresh`, default `0.0`) and Riccati contraction damping for `p >= 3` (`riccati_rho_guard < 0.618034`, default `0.0`).
- **Coda (`L40..63`, 24 layers = 18 GDN + 6 FA):** Layers `L40..51` (`9` GDN + `3` FA) carry unconditioned rank-16 LoRAs (active iff `T > 1`); layers `L52..63` are 100% frozen.

#### Exact Verified Parameter & Tensor Count Breakdown (Reproduced Independently from `looped_qwen38.py` + Local GGUF Dims)

| Component | Module Count | Tensors / Mod | Total Tensors | Exact Parameters | Share | Storage (FP32) | Pre-Folded Serving Footprint (per extra pass `p >= 1`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `WorkspaceEntry` (`r=128, M=7`) | 1 | 10 | 10 | `2,129,920` | 3.39% | `8.13 MiB` | `7.58 MiB` (FP32) |
| `CrossPassMixer` (`L24..39, r=128, M=7`) | 16 | 9 | 144 | `23,511,040` | 37.41% | `89.69 MiB` | `80.94 MiB` (FP32) |
| Core LoRAs (`L24..39`: 12 GDN + 4 FA, `r=16, M=7`) | 96 linears | 4 | 384 | `21,273,600` | 33.85% | `81.15 MiB` | `40.54 MiB` (BF16) |
| Coda LoRAs (`L40..51`: 9 GDN + 3 FA, `r=16, M=0`) | 72 linears | 2 | 144 | `15,939,072` | 25.36% | `60.80 MiB` | `30.40 MiB` (BF16, once for `T > 1`) |
| **TOTAL** | — | — | **`682`** | **`62,853,632`** | **100.00%** | **`239.77 MiB`** | **`129.05 MiB × (T-1) + 30.40 MiB`** |

Matches the HuggingFace model card (`682` tensors, `62,853,632` params, `240 MB`) **to the single parameter and single tensor**.

#### Dynamic `T` Switchability Audit Across Runtimes

| Runtime | Weight Reload Needed to Change `T`? | Per-Request Dynamic `T`? | Live Hot-Swap Without Restart? | Mechanism & Limitation |
|---|---|---|---|---|
| **Python MLX** (`looped_qwen38.py`) | No | **Yes** (between requests) | Yes (`num_passes=T`) | `make_loop_cache(T)` allocates `48 + 16*T` slots; LoRA/mixer dynamically index `(p_idx, rem_idx)`. Cannot change `T` mid-stream without cache migration. |
| **vLLM Plugin** (`vllm_looped_qwen38`, `modeling_looped_qwen3_5.py`) | **Yes (restart)** | **No** | `ckpt` (`0.2s`), `ω` (`0.001s`), `thinking` only | `T` is fixed in `__init__` (`VLLM_LOOPED_NUM_PASSES`), which instantiates `T-1` virtual `Qwen3_5DecoderLayer`s sharing base modules by reference (`_share_layer_base_modules`) with unique cache prefixes (`loop_pass_{tag}.layers.{lid}`) and pre-folded CUDA-Graph buffers. Setting `ckpt="none"` recovers `T=1` outputs while still burning `T`-pass compute/cache. Currently requires `TP=1, PP=1`. |
| **mlx-serve Zig Plugin** (`plugins/looped_qwen38/config.zig`) | **Yes (restart)** | **No** | No | `LOOPED_QWEN38_NUM_PASSES` fixed at model load (`cacheLayers() = 48 + 16*T <= 128`). |
| **Proposed `llama.cpp` Native Design** (see §4) | No (up to `T_max`) | **Possible (per-request up to `T_max`)** | Yes (per-request `T ∈ [1, T_max]`) | Pre-allocate `48 + 16*T_max` hybrid cache slots at load; pass active `T` into `llm_graph_params` + dynamic `(p_idx, rem_idx)` or pre-folded tables indexed by `(T, p)`. Note: prefix cache entries must be namespaced by `(T, ω)`. |

#### Verification of `v3.1` `</think>` Stop-Guard (`train_loop.py:328-345`)
`v3` over-compressed GPQA Diamond (`18.7k → 4.9k` tok, `-4.6 pp` at `80k`, while tying `80.8%` at `24k`) because `--match-effort-to-len` bucketed by *characters* (`>2,200` chars ≈ 550 tok → `xhigh`) and RLVR capped rollouts at `4,096` tok with a `+0.05` brevity bonus (`docs/V3_OUTCOME_AND_RECOVERY_PLAN.md`). `v3.1` (`ckpt_200.safetensors`) adds true BPE token-count effort buckets plus a **one-sided quadratic log-prob guard** inside `chunked_sparse_kl_loss` (`train_loop.py:342-344`):
$$\mathcal{L}_{\text{stop}} = \lambda_{\text{stop}} \cdot \max\!\big(0,\; \log p_{\text{loop}}(\texttt{</think>}) - \log p_{T=1}(\texttt{</think>})\big)^2, \quad \lambda_{\text{stop}} = 0.50$$
Combined with `T=3 + LoopCD (ω=0.15, ref="prev")`, GPQA Gate-50 recovered from `68.0% → 80.0%` (`+12.0 pp`, `82.0%` at `T=4`), `LiveCodeBench v6` (`sub40` @ 24k) hit `77.5%` (`+22.5 pp` over 24k Stock), and `AIME 2025` @ 24k hit `90.0%` (tying 80k Stock in `1.9×` fewer tokens). Note that uncapped `80k` full `GPQA Diamond` (`n=198`) was **not** re-evaluated with `v3.1 T=3 + LoopCD` (only `v3.1 T=2 ω=0` at `80.8%` vs Stock `86.4%` at 64k), so the `80k` science gap remains partially open.

---

### 2.2 Exact Audit of `train_drafter.py --mode dflash_bridge` vs `--mode mtp`

Reading `train_drafter.py:1-363` and `speculative.py:950-1115` line-by-line reveals a **critical architectural contrast**:

1. **`--mode mtp` (`train_drafter.py:196-316`) — Production-Verified & Shipped (`model-mtp.safetensors`, `810 MB`):**
   - Loads stock 15-tensor BF16 Qwen3.8 MTP head (1 Full-Attention decoder layer + `fc: 10240 → 5120` + norms), wraps rank-16 LoRA on `fc`, `q/k/v/o`, `up/down`, unfreezes `pre_fc_norm_hidden`, `pre_fc_norm_embedding`, `norm`.
   - Runs frozen `LoopedQwen38` at target depth `T` (`return_hidden=True`, `mtp_hidden_state_mode="pre_norm"`), extracts `t_hid[:, :-2]` + `ids[:, 1:-1]` to predict `ids[:, 2:]`.
   - **Loss:** `0.5 * CE(logits, tgt_tok) + 0.5 * sparse_kl_div(logits, top128_teacher_T)`.
   - Merges LoRA deltas back into a standard 15-tensor BF16 `model-mtp.safetensors` (`export_merged_mtp_safetensors`).
   - **Result (CLAIMED, `D-02`/`D-03`/`D-04`):** `3.57` accepted drafts/round (`4.57` tok/step), `36.7 tok/s` at `T=2` vs `37.1 tok/s` stock `T=1` on M5 Max (`99%` tok/s parity); `85–90%` top-1 agreement (`docs/V3_OUTCOME_AND_RECOVERY_PLAN.md:25`). Note in `docs/ESTIMATION_POSTMORTEM.md:13,48`: calibrating MTP for 400 steps (`grad_accum=4` = `1,600` 27B `T=2` forwards) actually took **`2.5 hrs` on Secure H100** (`5.5×` over the naive 0.5-hr estimate).

2. **`--mode dflash_bridge` (`train_drafter.py:317-360`, `looped_qwen38.py:544-561`) — Prototype Only, Unshipped, Fundamentally Limited:**
   - **Tapped layers:** `DFLASH2_DEFAULT_LAYERS = (5, 19, 33, 47, 61)` (HF 0-indexed layer *outputs* — identical to `z-lab/Qwen3.8-27B-DFlash2` `target_layer_ids`, which map to `llama.cpp` layer *inputs* `[6, 20, 34, 48, 62]`!). Notice `5` and `19` lie in the frozen prelude (`L0..23`), so `ResidualTapBridge` (zero-init rank-64 `RMSNorm → proj_a [64, 5120] → proj_b [5120, 64]`) is unfrozen **only on `[33, 47, 61]`** (`3 × 660,480 = 1.98M` params).
   - **Exact loss (`train_drafter.py:331-351`):**
     $$\mathcal{L}_{\text{bridge}} = \frac{1}{3}\sum_{\ell \in \{33, 47, 61\}} \frac{\mathrm{mean}\big((h^{(T)}_\ell + \Delta_\ell(h^{(T)}_\ell) - h^{(1)}_\ell)^2\big)}{\mathrm{mean}\big((h^{(1)}_\ell)^2\big) + 10^{-6}}$$
   - **Also wired as auxiliary term in `train_loop.py:420-431` (`--lam-dflash 0.02`):** cosine distance + `0.25 * relative_norm` between looped taps and `T=1` taps on retention items.
   - **CRITICAL ARCHITECTURAL FLAW:** `ResidualTapBridge` projects looped hidden states $h^{(T)}_\ell$ **backward toward stock `T=1` hidden states $h^{(1)}_\ell$** so a *frozen* `z-lab/Qwen3.8-27B-DFlash2` drafter stays in-distribution. **Even if MSE reached 0.0, a frozen `T=1` drafter fed $\tilde{h}^{(1)}$ will still draft from the stock `T=1` token distribution $p_{T=1}$ — NOT from the looped distribution $p_T$!** Because `Looped-Qwen3.8-27B` intentionally alters next-token distributions (cutting `<think>` tokens `-52%` to `-68%`, sharpening coding/math trajectories, shifting `</think>` timing, plus applying `LoopCD-Hidden` at `L40` right between taps `33` and `47`), feature-only regression has a hard acceptance ceiling bounded by $1 - \mathrm{TV}(p_T, p_{T=1})$.
   - **Code evidence of unshipped status:** `enable_dflash_bridges` is **`false`** in both `ckpt_final.json` and `v3.1/ckpt_200.json`; `train_drafter.py --mode dflash_bridge` lacks `grad_accum`, never loads an actual DFlash2 drafter to measure acceptance, trains only at `seq_len=512`, and `vllm_looped_qwen38` does not even load `dflash_bridges.*` tensors (though `plugins/looped_qwen38/config.zig:502` exposes `.dflash_capture = true` for `mlx-serve`).
   - **Implication for EPYC MI210:** `ResidualTapBridge` is **not** a substitute for recalibrating our `1.9B` `Qwen3.8-27B-DFlash2` drafter (`DF2-FT-1` / `scripts/speculative/dflash2_ft/`). At most it is a 10-minute diagnostic ablation alongside the **zero-shot stock DFlash2 control** before committing GPU card-days.

---

### 2.3 Log-Space Chunkwise WY GatedDeltaNet Scan — `gfx90a` & Zen 5 Feasibility/Precision

In `looped_qwen38.py:73-274`, `install_chunked_gated_delta_training(chunk_size=64)` replaces sequential Python GDN token loops with a checkpointed FP32 log-space WY parallel chunk scan:
- Computes $\log g_t = -\exp(A_{\log})\,\mathrm{softplus}(a_t + \mathrm{dt\_bias}) \le 0$ directly in FP32 (`line 260`), avoiding `exp → log` float32 underflow (`1/g → Inf/NaN` in VJP).
- Prefix sums $c_t = \sum_{s \le t} \log g_s$; strictly lower-triangular decay matrix $\Gamma^{\text{strict}}_{ij} = \exp(c_i - c_j)$ for $i > j$ (guaranteed $\in (0, 1]$ since $c_i \le c_j$, zero FP32 overflow!).
- Forms $L = \beta \odot \Gamma^{\text{strict}} \odot (K K^\top) \in \mathbb{R}^{B \times 48 \times 64 \times 64}$ and inverts $(I + L)$ via **`O(\log C) = 6` stages of `2×2` block recursion** (`_solve_unit_tril_batched`, lines `73-111`), using only batched GEMMs (`BL = -(T11_inv @ (L10 @ T00_inv))`).
- Updates chunk output $Y = \gamma_{\text{init}} Q S^\top + (\Gamma^{\text{incl}} \odot Q K^\top)\Delta$ and end-of-chunk recurrent state $S' = e^{c_{C-1}} S + (w_{\text{end}} \odot \Delta)^\top K$, wrapped in `mx.checkpoint`.

**Crucial Inference vs. Training Distinction:**
- **NOT needed for inference in `llama.cpp`!** Look at `looped_qwen38.py:249-253`: during `eval()` / inference, it explicitly bypasses the WY scan and calls the fused Metal GDN kernel. In `llama.cpp`, `qwen35.cpp:369-374` **already** computes `gate = -exp(A_log) * softplus(a + dt_bias)` in log-space, and `C25` (`e2248eb21`) already runs our fused CDNA2 `GDN-FUSED` kernel (`915 GB/s` on MI210!) and AVX-512 GDN on Zen 5.
- **High value IF we train/fine-tune looped adapters on ROCm MI210:**
  - **MI210 (`gfx90a`, 64 KiB LDS, wave64, ROCm 6.2):** Remember `docs/design/df2-qwopus-scoping-20260915.md:261-264` flagged `flash-linear-attention` (FLA) Triton kernels on ROCm as unproven/declined (`K28-R2`). Porting `_wy_scan_logg` + `_solve_unit_tril_batched` to pure PyTorch (`torch.bmm` / rocBLAS strided batched GEMM + `torch.utils.checkpoint`) is **~80 LOC with zero Triton/FLA dependency**!
    - *Precision:* FP32 throughout avoids BF16 catastrophic cancellation in `-(T11_inv @ (L10 @ T00_inv))` and guarantees zero `1/g` NaN. Peak FP32 throughput on MI210 is `22.6 TFLOPS` (vs `181 TFLOPS` BF16 MFMA), acceptable for `64×64` chunk inversions on `L24..51` during adapter training where frozen `40`-layer stem runs under `torch.no_grad()`.
    - *LDS Fit (if ever fused to HIP):* One `64×64` FP32 matrix is `16 KiB`; holding `L` + `inv` = `32 KiB` fits **2 WGs/CU** cleanly inside `gfx90a`'s `64 KiB` LDS (with wave64 matching 64-column chunk rows naturally!).
    - *VRAM constraint for looped-adapter training on 64 GiB MI210:* Full BF16 27B (`54 GB`) cannot fit alongside autograd; training looped adapters on MI210 requires frozen 8-bit/Q4/FP8 base weights (`~15–28 GB`) + FP32 adapter (`0.24 GB`) + detached 40-layer stem + gradient checkpointing — the exact recipe `train_loop.py` uses on 8-bit MLX.
  - **EPYC 9655 Zen 5 (`96C/192T`, AVX-512, 48 KiB L1d/core, 1.13 TB DDR5-5600):**
    - One `64×64` FP32 `L` + `inv` pair (`32 KiB`) fits **entirely inside one Zen 5 core's `48 KiB` L1d cache**, and the `48` value heads parallelize embarrassingly across 48 of 96 cores with exact IEEE-754 AVX-512 FP32 FMA rounding — serving as a fast, bit-exact numerical oracle for validating any `gfx90a` PyTorch/HIP port.

---

### 2.4 Per-Pass KV & GDN State Slot Memory Math on 64 GiB MI210 (`T = 1..4`) & Zen 5 Roofline

#### MI210 (`64 GiB` HBM2e) Exact Serving VRAM Budget Alongside `Qwen3.8-27B-Q8_0` + `DFlash2-Q8_0`

Exact verified sizes from local `/mnt/raid0/llm/models/` GGUFs and `model_registry.yaml:1458,1516`:
- `Qwen3.8-27B-Q8_0.gguf`: **`27.052 GiB`** (`29,047,086,048 B`)
- `Qwen3.8-27B-DFlash2-Q8_0.gguf`: **`1.915 GiB`** (`2,056,414,752 B`) + DFlash2 sliding-window (`2048`) KV = `0.156 GiB` @ `np=4`
- Pre-folded Looped adapter: **`0.156 GiB` (`T=2`), `0.282 GiB` (`T=3`), `0.408 GiB` (`T=4`)**
- Logical layers = `48 + 16*T` (`12 + 4*T` Full-Attn KV layers; `36 + 12*T` GDN recurrent layers)
- **Full-Attn KV rate:** `4` KV heads × `256` head_dim × 2 (`K,V`) = `2,048` elems/tok/FA-layer:
  - `Q8_0` KV (`34 B / 32 elems = 2,176 B/tok/FA-layer`): **`34.0 / 42.5 / 51.0 / 59.5 KiB/tok`** (`+8.5 KiB/tok` per extra pass)
  - `F16` KV (`4,096 B/tok/FA-layer`): **`64.0 / 80.0 / 96.0 / 112.0 KiB/tok`** (`+16.0 KiB/tok` per extra pass)
- **GDN state rate (`llama_memory_recurrent`):** Per GDN layer: `s_l = 48 × 128 × 128` (`3.00 MiB` FP32 / `1.50 MiB` BF16) + `r_l = 3 × 10,240` (`0.117 MiB` FP32) = `3.117 MiB` FP32 (`1.617 MiB` BF16). At `T=1`, `48` layers = **`156,893,184 B` (`149.6 MiB`)** — matching `model_registry.yaml:1458` to the exact byte!
- **CRITICAL LLAMA.CPP SPECULATIVE ROLLBACK MULTIPLIER:** Under `DFlash2` block-8 (`n-max 7`, `n_rs_seq = 8`), `llama_memory_recurrent` widens state tensors by **`(1 + n_rs_seq) = 9×`** per slot! (At block-16 `n_rs_seq = 16`, this becomes **`17×`** — a major VRAM constraint at `np=4`!)

| Depth `T` | Eff. Layers (`FA` / `GDN`) | Adapter (GiB) | GDN `np=1, r8` FP32 | GDN `np=4, r8` FP32 / **BF16** | `Q8_0` KV `128k` / `384k` pool | Total `np=4, 128k` (FP32 GDN) | Total `np=4, 384k` (**BF16 GDN**) | Max Unified `Q8_0` KV @ `np=4` (FP32 / **BF16 GDN**) | Max `np=1` `Q8_0` / `F16` KV (FP32 GDN) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`T=1`** (Stock) | `64` (`16` / `48`) | `0.000` | `1.32 GiB` | `5.26` / `2.73 GiB` | `4.25` / `12.75 GiB` | `42.13 GiB` | `48.10 GiB` | `787k` / **`863k`** | `909k` / `483k` |
| **`T=2`** | `80` (`20` / `60`) | `0.156` | `1.64 GiB` | `6.58` / `3.41 GiB` | `5.31` / `15.94 GiB` | `44.67 GiB` | `52.13 GiB` | `594k` / **`670k`** | `715k` / `380k` |
| **`T=3`** (Default) | `96` (`24` / `72`) | `0.282` | `1.97 GiB` | `7.89` / `4.09 GiB` | `6.38` / `19.12 GiB` | `47.17 GiB` | `56.12 GiB` | `466k` / **`542k`** | `587k` / `312k` |
| **`T=4`** | `112` (`28` / `84`) | `0.408` | `2.30 GiB` | `9.21` / `4.78 GiB` | `7.44` / `22.31 GiB` | `49.67 GiB` | `60.12 GiB` | `375k` / **`451k`** | `495k` / `263k` |

*(Includes `27.05 GiB` 27B Q8_0 + `1.92 GiB` DFlash2 Q8_0 + `0.16 GiB` DFlash2 KV + `3.50 GiB` compute/HIP scratch. Host `--ctx-checkpoints 32` uses `5.0 / 6.3 / 7.5 / 8.8 GiB` host RAM out of `64 GiB` `--cache-ram` / `1.13 TB` DDR5 — negligible.)*

**MI210 Capacity Verdict:**
- **`T=2` and `T=3` FIT the production `:8083` `architect_critic` envelope (`np=4`, `-c 393216`, `Q8_0` KV, `DFlash2` block-8) on a single 64 GiB MI210!** At `T=3`, total VRAM is `59.9 GiB` with FP32 GDN state (tight) and **`56.1 GiB` with BF16 GDN state** (`[TAG_GDN_STATE_BF16]`, already in `qwen35.cpp:387`, saving `3.8 GiB`!).
- **`T=4` at `np=4, -c 393216` requires BF16 GDN state** (`60.1 GiB`, vs `64.6 GiB` OOM in FP32 GDN) or trimming `-c` to `327680` (`320k`).
- **Warning if combining `T=3` + `DF2-BLOCK16` (`n_rs_seq = 16`, `17×` GDN snapshots):** At `np=4`, FP32 GDN alone jumps to `72 × 4 × 17 × 3.117 MiB = 14.90 GiB` (`7.73 GiB` in BF16 GDN), which still fits `-c 262144`–`327680` in BF16 GDN (`~54–57 GiB`) but would OOM at `384k` in FP32 GDN!

#### Dual-Hardware Throughput & Time-to-Answer Projections (MI210 vs. EPYC 9655 Zen 5)

| Device & Mode | `T=1` Raw / Spec `tok/s` | `T=2` Proj. `tok/s` (`0.80×` weight BW) | `T=3` Proj. `tok/s` (`0.67×` weight BW) | **End-to-End Answer Speedup at `-52%` to `-68%` `<think>` Tokens** |
|---|---|---|---|---|
| **MI210 `Qwen3.8-27B Q8_0` + Recalibrated DFlash2 (`C25` base `143.7 t/s` @ d4k)** | `143.7 t/s` (**MEASURED**, `C25` `e2248eb21`) | `~105–118 t/s` (**PROJECTION**, `α≈0.55–0.62`) | `~85–98 t/s` (**PROJECTION**, `α≈0.55–0.62`) | **`T=2`: `1.5×–2.6×` faster**; **`T=3`: `1.2×–2.1×` faster** (plus `+6.3 pp` LCB v6) |
| **MI210 `Qwen3.8-27B Q8_0` + Calibrated Native MTP (`model-mtp`, 0 GPU train hrs)** | `~55–65 t/s` (`v9`/`C25`) | `~45–55 t/s` (**PROJECTION**, `3.57` acc/round) | `~38–46 t/s` (**PROJECTION**) | **`T=2`: `1.7×–2.6×` faster vs stock MTP** (trails stock DFlash2 per-token, beats stock DFlash2 on total latency at `-60%+` tok) |
| **EPYC 9655 Zen 5 `E22` (`96T` `539.3 GB/s`, `27B Q8_0` plain)** | `~16–18 t/s` (**PROJECTION**, `29.05 GB / 539 GB/s`) | `~12.8–14.4 t/s` (**PROJECTION**) | `~10.7–12.0 t/s` (**PROJECTION**) | **`T=2`: `1.67×–2.50×` faster wall-clock**; **`T=3`: `1.39×–2.08×` faster** even without spec-dec! |
| **EPYC 9655 Zen 5 `E22` (`Q38FN` `125B-A6B` MoE if future flash-loop trained)** | `~33.7–50.1 t/s` (**MEASURED**, `C25` `48T`/`96T` + MTP) | `~27–40 t/s` (**PROJECTION**) | `~22–33 t/s` (**PROJECTION**) | **`1.4×–2.5×` faster wall-clock**; `loopedqwen` already ships full `qwen4_exp` training + vLLM scaffolding! |

*Hardware lens takeaway:* Even on bandwidth-bound Zen 5 CPU (`E22` 539 GB/s), paying `+25%` (`T=2`) or `+50%` (`T=3`) extra weight reads per token is **net-faster in wall-clock** whenever token compression exceeds `-20%` (`T=2`) or `-33%` (`T=3`), and empirical compression on coding/math/reasoning is `-49%` to `-73%`! On MI210, **recalibrating the drafter (MTP immediately, DFlash2 when gated) is essential** so `T=2/3` does not surrender the `C25` `143.7 t/s` DFlash2 baseline.

---

### 2.5 Loop-Aware Mixed Precision (`4/6/8-bit`) & Offline `G1–G3` Gauge Folding

Auditing `scripts/build_loop_mixed_pack.py` (651 lines) and `docs/TO_EXPLORE.md` §1 reveals two immediately transferable techniques that work with **zero adapter retraining** and map cleanly onto `llama.cpp` GGUF (`--tensor-type` in `llama-quantize`):

1. **Loop-Aware Bit-Width Allocation (`~4.65 bpw`, `~17.2 GB` vs `27.05 GiB` uniform `Q8_0`):**
   - **Boundary cliffs (`L0`, `L23` anchor seam, `L63` exit/MTP seam, `lm_head`):** `8-bit` (`Q8_0`).
   - **Recurrent core (`L24..39`, executed `T=3×` per token so quantization error compounds as $1 + \rho + \rho^2$):** `6-bit` (`Q6_K`, or `Q8_0` on MI210!).
   - **Single-pass prelude/coda (`L1..22`, `L40..62`):** `4-bit` (`Q4_K_M` / `IQ4_XS`).
   - **Adapter weights (`WorkspaceEntry`, `CrossPassMixer`, `LoRA`):** Always stay FP32/BF16 (`0.16–0.41 GiB`), completely decoupled from trunk quant!
   - **MI210 & EPYC Synergy:** On 64 GiB MI210, a `Q4/Q6/Q8` loop-aware GGUF (`~16–18 GiB` vs `27.05 GiB` Q8_0) frees **`+9–11 GiB` HBM2e** — enough to run `np=8`, `DF2-BLOCK16`, or co-host a second model! On EPYC Zen 5 CPU (`539 GB/s`), it raises `27B` decode speed by **`~1.6×`** while protecting the triple-executed core.
2. **Offline Monotone-Verified `G1`/`G2` Diagonal Gauge Equilibration + Exact LoRA Conjugation (`0` runtime FLOPs):**
   - Within each 64-element quantization group, equilibrates column RMS across projections sharing `input_layernorm` (`G1`) or `post_attention_layernorm` (`G2`) via $s_j = \text{clip}((\bar{\sigma}_g/\sigma_j)^\alpha, 1/4, 4)$, sets $\text{norm} \leftarrow \text{norm}/s$, $W \leftarrow W\cdot\mathrm{diag}(s)$, and **conjugates `lora_a' = lora_a @ diag(s)`** so $(WS + \frac{\alpha}{r}B(AS))(S^{-1}x) \equiv (W + \frac{\alpha}{r}BA)x$ with zero retraining, guarded by held-out probe MSE monotonicity (`build_loop_mixed_pack.py:201-239`).
   - **Verified Qwen3.8 Architectural Gotcha (`docs/TO_EXPLORE.md:31`):** **Do NOT apply `G4` (`v ↔ o` Walsh-Hadamard)** on Qwen3.8/3.5 Gated Attention — elementwise `⊙ sigmoid(gate)` sits between SDPA and `o_proj`, and $(uH)\odot\sigma(g) \neq (u\odot\sigma(g))H$.
3. **Low-Bit / 1.76-Bit Bonsai 2.5 Empirical Caveat:** While the headline claims `1.76-bit` Looped Bonsai (`T=2+CD`, `12.3–17.1 GB`) beats `8-bit` and `BF16` Non-Looped (`50.0%` vs `44.4%`) and cuts KL drift `-26%` (`0.217 → 0.160`), note the small sample size (`Hard-18` has **$n=18$**, so `9/18` vs `8/18` is a single problem!) and on `1.76-bit` Bonsai `T=4` *degrades* sharply (`44.4% → 27.8%` unguided; `38.9%` with LoopCD) while `tok/s` drops `20.36 → 10.42` (`-49%`), making `T=2+CD` slower per question (`322.1s` vs `182.5s`) than `T=1` on Bonsai. In contrast, **`4-bit` Looped (`T=3+CD`)** and **`8-bit` Looped (`T=2+CD` / `T=4+CD`)** are strictly faster *and* higher-scoring.

---

## 3. Apple's LoopCD (`arXiv:2610.02185v1`) Theoretical & Empirical Audit

### 3.1 Method & Theoretical Mechanism
Apple's **LoopCD** (*Decoding Looped Transformers Better for (Almost) Free*, Liu et al., `arXiv:2610.02185v1`) exploits the fact that a looped Transformer's early recurrent pass $h_1$ and final pass $h_R$ share the exact same parameter block and representation space, naturally providing an aligned weak-to-strong contrastive pair with **zero auxiliary models and zero extra training**:
- **LoopCD-Hidden (Eq. 2):** $h' = h_R + \omega(h_R - h_1)$ before coda & `lm_head` → **`1.000×` FLOPs** (pure vector arithmetic, zero extra output pass, zero extra KV cache).
- **LoopCD-Logits (Eq. 3):** $z' = z_R + \omega(z_R - z_1)$ (equivalently $p'(v) \propto p_R(v)(p_R(v)/p_1(v))^\omega$, App. A.3) → 1 extra coda + `lm_head` pass (`1.010×` on Ouro-2.6B with 0 coda layers, `1.022×` on Huginn-0125 with 2 coda layers, `1.119×` on Parcae-1.3B with 8 coda layers, **`1.306×` on Looped-Qwen3 with 17 coda layers**, Table A7).
- **Adaptive Top-2 Margin Gating (Eq. 4, LoopCD-Logits only):** $\omega = \omega_{\max}[1 - (p_{R,(1)} - p_{R,(2)})]$ concentrates guidance on uncertain tokens (the least confident fifth of ARC-Challenge gets `+6.4` to `+13.3 pp` while the most confident fifth gets `0.0` to `+0.4 pp`, Table A12) and prevents high-$\omega$ overshoot.

### 3.2 Key Verified Empirical Findings & Pitfalls

| Finding (Verified in `arxiv_2610.02185v1`) | Exact Reported Numbers (CLAIMED) | Engineering Relevance to EPYC (`Looped-Qwen3.8-27B` & Future Looped Models) |
|---|---|---|
| **Full-depth math & code gains** (Table 1, Table 3) | Ouro-2.6B-Thinking AIME24 pass@1: **`61.88% → 73.33%`** (`+11.45 pp`, adaptive); AIME25 **`49.58% → 56.88%`** (`+7.30 pp`). Huginn `R=32` HumanEval `LoopCD-Hidden`: **`22.56% → 31.71%`** (`+9.15 pp`). | Proves gains generalize across 4 distinct looped families (Ouro, Huginn, Parcae, training-free Looped-Qwen3) regardless of pretraining objective. |
| **Half-depth compute savings** (Fig. 4, Table A9) | Halving iterations with LoopCD matches/exceeds full-depth unguided 7-benchmark MC mean across all 6 settings, cutting forward FLOPs **`22.5% to 48.2%`** (`Looped-Qwen3` `8→4` hidden: `23.6%` FLOPs saved at `+0.00 pp`). | Directly validates using `T=2+LoopCD` or `T=3+LoopCD` on bandwidth-constrained MI210/EPYC instead of paying for `T=4..6`! |
| **Orthogonal re-ranking vs sharpening** (App. F.2–F.3) | `LoopCD-Hidden` cosine similarity with pure orthogonal logit re-ranking is **`0.96`** on Ouro (`0.89` on Huginn $h_6$), because final RMSNorm strips radial temperature scaling. | Explains why `LoopCD-Hidden` avoids logit-sharpening collapse on generative code tasks (beating fixed `LoopCD-Logits` `+5.13` vs `+3.97` on Huginn code). |
| **Deep-coda attenuation** (App. D.3, Fig. A2, Table A10) | Behind an 8-layer coda (`Parcae-1.3B`), `LoopCD-Hidden` retains `~60%` of logit MC gain (`0.85` vs `1.38`) and moves output JSD less (`0.021` vs `0.030` bits). | `Qwen3.8-27B` has a **24-layer coda** (`L40..63`) — `LoopCD-Logits` would cost `+35%` FLOPs + duplicate coda KV/GDN caches, so `LoopCD-Hidden` + **`_rms_match`** (`D-03`) is the only practical form! |
| **Intra-iteration layers catastrophically fail** (App. E.3) | Contrasting internal layers inside a pass (`DoLa`-style) drops ARC-Challenge by **`-20.6 pp`** (Ouro-1.4B) and **`-24.9 pp`** (Ouro-2.6B). | **Never** contrast intermediate layers inside `L24..39`; contrast only completed-iteration exits $m_p$. |
| **Narrow generative $\omega$ stability band** (App. G.1, Fig. A9) | Generation peaks at **`ω ∈ [0.2, 0.3]`** and collapses steeply beyond `ω ≈ 0.6` (`-20` to `-22 pp` at `ω = 1.0`). Also on `Looped-Qwen3` math (Table A6), LoopCD **lowered pass@1 (`-1.11` to `-1.67 pp`) while raising pass@10 (`+1.90` to `+3.18 pp`)**. | Validates `D-03`'s conservative `ω = 0.15` (`ref="prev"` at `T=3`), `thinking`-only gating, and requiring paired `pass@1` + coherence checks (never assume `ω` transfers blindly across tasks). |

---

## 4. `llama.cpp` Native Support Gap (`C24+` / `C25` `e2248eb21`)

Auditing `/mnt/raid0/llm/llama.cpp` (`src/models/qwen35.cpp`, `src/llama-kv-cache.{h,cpp}`, `src/llama-memory-recurrent.{h,cpp}`, `src/llama-memory-hybrid.{h,cpp}`) pinpoints the exact surgical changes needed to serve `Looped-Qwen3.8-27B` natively on both MI210 HIP and EPYC Zen 5 CPU (on a fresh `llama.cpp-experimental` branch off `C25` `e2248eb21` — never touching frozen `v10`):

| Subsystem / File | Current `llama.cpp` Assumption | Required Change for Native `Looped-Qwen3.8-27B` | Risk / Complexity |
|---|---|---|---|
| **1. Hyperparams & Adapter Sidecar** (`src/llama-hparams.h`, `src/llama-adapter.{h,cpp}`, `convert_looped_adapter_to_gguf.py`) | `llama_adapter_lora` applies one static LoRA globally to a physical layer tensor (`build_lora_mm`). No concept of `WorkspaceEntry`, `CrossPassMixer`, pass-gating `(p_idx, rem_idx)`, or `LoopCD`. | Add `llama_loop_config` (`core_start=24, core_end=40, num_passes=T, t_max, cd_omega, cd_ref, cd_rms_match, coda_lora_layers=12`) + sidecar GGUF loader for `ckpt_200.safetensors` (`682` tensors -> pre-folded per-pass tensors or raw FP32/BF16 sidecar, zero base GGUF duplication!). | Low–Medium (~250 LOC + ~120 LOC Python converter) |
| **2. Hybrid KV Cache Indexing** (`src/llama-kv-cache.{h,cpp}` L173–256) | Iterates `il ∈ [0, n_layer)`, indexes `map_layer_ids[il]`, assumes 1 KV slot per physical layer. | Introduce `n_cache_slots = n_layer + (T_max - 1) * (core_end - core_start)` (`48 + 16*T_max`) and helper `phys_layer(slot)`. Allocate `12 + 4*T_max` logical KV layers keyed by `slot_id`, reading head/dim hparams from `phys_layer(slot)`. | Medium (~80–120 LOC) |
| **3. Recurrent GDN State & Rollback** (`src/llama-memory-recurrent.{h,cpp}` L73–82, L1281–1291) | `r_l`, `s_l`, `p_l` resized to `n_layer`; `get_r_l(il)` / `get_s_l(il)` indexed by physical `il`. | Resize `r_l`, `s_l`, `p_l` to `n_cache_slots` (`36 + 12*T_max` active GDN slots), map `filter_recr(slot) → hparams.is_recr(phys_layer(slot))`. Automatically preserves `(1 + n_rs_seq)` DFlash2/MTP rollback snapshot groups AND `state_write`/`state_read` (`--ctx-checkpoints 32`)! Recommend enabling `[TAG_GDN_STATE_BF16]` when `T >= 3, np >= 4`. | Medium (~80–120 LOC; must pass `test-recurrent-state-rollback` dirty-context check & `DF2-12.1` np4 parity!) |
| **4. Hybrid Memory Wrapper** (`src/llama-memory-hybrid.{h,cpp}` L48–65) | Passes `hparams.is_recr(il)` directly to `mem_attn` and `mem_recr`. | Pass `phys_layer`-aware filter lambdas and `n_cache_slots`; verify `split_equal` rollback guard (`[TAG_RECURRENT_ROLLBACK_SPLITS]`) unchanged. | Low (~30 LOC) |
| **5. `qwen35.cpp` Graph Builder** (`src/models/qwen35.cpp` L155–225, L254–480) | Single linear loop `for (int il = 0; il < n_layer; ++il)` calling `build_layer_attn(..., il)` and `build_layer_attn_linear(..., il)` with physical `il` for BOTH weights and cache. | Split `build_layer_attn` / `build_layer_attn_linear` signatures to take `(phys_il, cache_slot, pass_adapter)`. Execute: (a) Prelude `0..23` (slot `0..23`, LoRA OFF) → save `anchor`; (b) Pass 0 Core `24..39` (slot `24..39`, LoRA OFF) → `m_0`; (c) Passes `p = 1..T-1`: `build_workspace_entry(anchor, m_prev)` → for `i=0..15`: `build_cross_pass_mixer(cur, m_prev)` + layer `24+i` with `slot = 24 + 16*p + i` and pass-`p` LoRA; (d) `build_loop_cd_hidden(m_{T-1}, m_ref, omega)` (ggml ops: `sub`, `scale`, `add`, `rms_norm`-based `rms_match`, gated by thinking state or per-batch toggle); (e) Coda `40..63` (`slot = 24 + 16*T + (il - 40)`, coda LoRA on `40..51` iff `T > 1`). | Medium–High (~250–350 LOC; zero new custom HIP/AVX kernels needed — all ops are existing `ggml_mul_mat`, `ggml_rms_norm`, `ggml_tanh`, `ggml_add`, `ggml_mul`!) |
| **6. DFlash2 Tap Capture Alignment** (`src/models/qwen35.cpp:156`, `df2_feature_dump.cpp`) | `res->t_layer_inp[il] = inpL` written once per physical `il`. | For `il ∈ [core_start, core_end)` (specifically DFlash2 tap `il = 34`, i.e., HF layer `33` output), **write `res->t_layer_inp[il]` ONLY on the final pass `p = T - 1`** (matching `looped_qwen38.py:1224-1225`). Tap `48` (HF `47`) and `62` (HF `61`) are written in Coda after `LoopCD-Hidden` + coda LoRA. Zero changes needed to `df2_feature_dump.cpp`! | Low (~10 LOC, **critical correctness invariant**!) |
| **7. Prefix Cache & Slot Isolation** (`tools/server/server-context.cpp`) | Prefix cache keys only on token IDs. | Namespace slot/RAM prefix cache compatibility check by `(loop_passes, loop_cd_omega, adapter_sha)` if per-request `T` switching is enabled; otherwise static at server launch matches `vllm_looped_qwen38`. | Low (~40 LOC) |

**Total `llama.cpp` Native Loop Support Estimate:** **`~650–900 LOC` + tests (`test-looped-qwen35` verifying `T=1` bit-exact identity, `T=2/3` logit parity vs PyTorch/vLLM reference within FP16/Q8 tolerance, and `test-recurrent-state-rollback` across `72` GDN slots) = `~4–7 engineer-days`.**

---

## 5. Operator-Requested Grounded Effort & Cost Estimate for DFlash2 Drafter Recalibration

### 5.1 Current Local Readiness Inventory (Verified 2026-11-30)

A major finding of this audit is that **most of the `DF2-FT-1` / `DF2-BLOCK16` training pipeline is ALREADY implemented and unit-tested on disk** in `epyc-inference-research` (`8798d2612`, `scripts/speculative/dflash2_ft/`):

| Component | Status on Disk (2026-11-30) | Evidence Path |
|---|---|---|
| Out-of-tree feature dumper (`df2_feature_dump.cpp`) | **Code-complete**, builds against store `libllama.so` (no llama.cpp patch needed for stock 27B; supports `--generate`, replay, `--final` `61,440 B/tok`) | `repos/epyc-inference-research/scripts/speculative/dflash2_ft/df2_feature_dump.cpp` |
| Shard format & verifier (`df2_dump_format.py`) | **Code-complete**, `df2-feat-v1` writer/reader/seal/check/prep-requests | `repos/epyc-inference-research/scripts/speculative/dflash2_ft/df2_dump_format.py` |
| PyTorch DFlash2 drafter + losses (`df2_model.py`, `train_df2.py`, `train_block16.yaml`) | **Code-complete**, mirrors `src/models/dflash.cpp` (CE Arm H, KL Arm K via frozen `lm_head(final)`, top-16 selector loss, `{8,16}` curriculum, rolling shard resume); **18/18 CPU smoke tests PASS** | `repos/epyc-inference-research/scripts/speculative/dflash2_ft/{df2_model.py,train_df2.py,smoke_test.py}` |
| Warm-start & GGUF round-trip (`gguf_to_hf.py`, `export_gguf.sh`, `verify_drafter_gguf.py`) | **Code-complete**, inverts local BF16/Q8 drafter GGUF → HF → GGUF Q8_0 (verified exact round-trip; update `STORE` path in `export_gguf.sh` from C14 to `C25` `e2248eb21`) | `repos/epyc-inference-research/scripts/speculative/dflash2_ft/{gguf_to_hf.py,export_gguf.sh,verify_drafter_gguf.py}` |
| **Missing Dependency #1: ROCm PyTorch Training Venv** | **NOT installed** for DFlash2 (`llama-gguf-convert` has CPU torch 2.6 only; `ml-training` venv is empty; `geak-v1-rocm62-py312` has torch `2.5.1+rocm6.2` — must NOT be modified; need new ROCm venv or operator-cleared clone + HIP `sdpa` backward check) | `handoffs/active/kernel-champion-and-promotion.md:91`, `ls /mnt/raid0/llm/tools/` |
| **Missing Dependency #2: Disk & Corpus** | **`228 GiB` free on `/mnt/raid0/llm`** (`94%` used; `150 GiB` disk floor leaves only **`~78 GiB`** usable RAID0 headroom!). DS41-C95 wire corpus is only `~630k` tokens (needs `1.5M` for pilot / `3–5M` for full run). **EPYC 9655 has `1.13 TB` DDR5-5600 RAM (`/dev/shm` tmpfs)!** | Live `df -h /mnt/raid0/llm` (2026-11-30) |
| **Standing Operator Deferral (2026-11-24)** | `DF2-FT-1` & `DF2-BLOCK16` both carry: *"DEFERRED: no training until kernel effective-bandwidth/roofline parity with best CUDA kernels; Qwen4-27B upgrade expected."* | `handoffs/active/speculative-decoding.md:237`, `kernel-champion-and-promotion.md:88` |

### 5.2 SpecZip (`arXiv:2611.35534v1`) Offline Compressed Cache Synergy on 1.13 TB EPYC RAM / 228 GiB Free Disk

Our sibling Cluster B intake (`arXiv:2611.35534v1`, **SpecZip**, NAVER Cloud) directly solves our biggest physical bottleneck (`78 GiB` usable RAID0 headroom above the `150 GiB` floor) for offline DFlash2 feature caching:
- **Uncompressed BF16 feature cache (`df2-feat-v1`):** `5` taps × `5120` × `2 B` = `51,200 B/tok` (CE Arm H) or `+10,240 B` final hidden = **`61,440 B/tok`** (KL Arm K).
  - `1.5M` tokens (Pilot) = **`92.2 GB`** (already breaches the `78 GiB` RAID0 floor headroom → requires 2 rolling shards, re-captured every epoch!).
  - `4.0M` tokens (`DF2-FT-2` / `DF2-BLOCK16` scale) = **`245.8 GB`** (exceeds entire `228 GiB` free disk → requires 5 rolling `50 GB` shards, forcing `~4–6 MI210-h` of repeated target prefills across 2–3 epochs!).
- **With SpecZip `16×` PCA–RWF (`99.0%–100.4%` BF16 acceptance retention across 4 targets incl. `Qwen3.5-122B-A10B` MoE; `1.05×` GPU-only step time via overlapped GPU unpack + folded first-layer projection `W @ B`):**
  - `1.5M` tokens (`5` taps) compresses from `76.8 GB` → **`4.8 GB`** (`+15.4 GB` if `final.bf16` kept uncompressed, or **`5.8 GB`** total if `final` also PCA-RWF / top-K sparse logits!).
  - `4.0M` tokens compresses from `204.8 GB` → **`12.8 GB`** (or **`15.4 GB`** with compressed final/top-K logits) — **fits in `<1.4%` of our `1.13 TB` EPYC DDR5-5600 RAM (`/dev/shm`) AND `<7%` of free RAID0 disk**!
  - **Net Savings:** Eliminates multi-epoch rolling shard deletion/re-capture completely (`-2.5` to `-4.0 MI210-h` saved per 3-epoch run), enables arbitrary hyperparameter/seed sweeps (`Arm H` vs `Arm K`, `seed 1` vs `seed 2`) off ONE single feature dump, and delivers `1.95–3.25×` faster training throughput vs online training! Note: SpecZip codec integration adds `~1.5–2.5 engineer-days` once and carries forward 100% to `Qwen4-27B` and every future model.

### 5.3 Itemized Engineering-Day & MI210 GPU-Hour Cost Breakdown

Checking the operator's prior scoping range (**`~1–1.5 MI210 card-days`, `~8–15 engineer-days`**) across three concrete scopes:

#### Table A: Engineering Effort Breakdown (Desk / Code / Parity Work — Zero GPU Card-Days)

| Work Package | Scenario A: Stock `27B` `DF2-FT-1` / `B16` | Scenario B: `Looped-Qwen3.8` Native `llama.cpp` + `DF2` | Scenario B+SZ: Scenario B + SpecZip `16×` Codec | Forward-Portable to `Qwen4-27B`? |
|---|---:|---:|---:|---|
| 1. New ROCm 6.2/6.3 PyTorch training venv + `train_df2.py` HIP `sdpa` backward & VRAM (`~36 GB`) smoke | `1.0–1.5 d` | `1.0–1.5 d` | `1.0–1.5 d` | **100% Yes** |
| 2. Update `export_gguf.sh` & compile `df2_feature_dump` against `C25` (`e2248eb21`) store + role corpus prep (`1.5–4M` tok) | `0.5–1.0 d` | `0.5–1.0 d` | `0.5–1.0 d` | **100% Yes** |
| 3. **`llama.cpp` Native `LoopedQwen35` Implementation** (§4: `qwen35.cpp`, `llama-kv-cache`, `llama-memory-recurrent`, sidecar GGUF converter, `LoopCD-Hidden`, final-pass tap `il=34`, rollback & parity tests) | `0 d` | **`4.0–7.0 d`** | **`4.0–7.0 d`** | **~85% Yes** (`qwen4`/hybrid reuse) |
| 4. SpecZip `16×` PCA–RWF encoder in `df2_dump_format.py` + GPU-overlapped unpack & folded `W·B` layer in `df2_model.py` + unit tests | `0 d` | `0 d` | `1.5–2.5 d` | **100% Yes** |
| 5. Evaluation harness (K0 zero-shot gate, ABAB DF2-4 + C4 holdout, `DF2-12.1` np4 parity, registry/recipe packaging) | `0.5–1.0 d` | `1.5–2.0 d` | `1.5–2.0 d` | **100% Yes** |
| **TOTAL ENGINEERING EFFORT** | **`2.0–3.5 eng-days`** | **`7.0–11.5 eng-days`** | **`8.5–14.0 eng-days`** | **~90% Reusable** |

*Key finding:* Because `scripts/speculative/dflash2_ft/` already retired `~4–6` desk days of `DF2-FT-1`, stock `27B` recalibration needs only **`2.0–3.5` engineer-days**. Full end-to-end **`Looped-Qwen3.8` native `llama.cpp` + DFlash2 recalibration** lands at **`7.0–11.5` engineer-days** (**`8.5–14.0` engineer-days** with SpecZip) — confirming and tightening the operator's `~8–15 engineer-days` estimate!

#### Table B: MI210 Compute Breakdown (Hours & Card-Days, `1 card-day = 24 MI210-h`)

*(Assumptions grounded in local measurements: `C25` `27B Q8_0` MI210 prefill `~874 t/s` @ `T=1` → `~680 t/s` @ `T=2`, `~560 t/s` @ `T=3`; `np=8` looped decode `~120–160 t/s` with calibrated MTP or stock DFlash2; `1.9B` drafter training `~36 GB` VRAM @ `20–35` eff. BF16 TFLOPS on MI210 = `~0.10–0.15 MI210-h` per 100k tokens/epoch; all runs gated on `~64 GiB` VRAM and `228 GiB` free disk.)*

| Phase | Workload & Kill Gate | Pilot (`1.5M` tok, `B=8` or `{8,16}`) | Full Scoped (`4M` tok, `2–3` ep, Rolling Disk) | Full Scoped + **SpecZip `16×`** (in EPYC RAM/NVMe) |
|---|---|---:|---:|---:|
| **Gate K0 (Zero-Training Screen)** | Convert & test `model-mtp.safetensors` (`0` train hrs) + zero-shot `Qwen3.8-27B-DFlash2-Q8_0` on `Looped-Qwen3.8` (`T=2` & `T=3+CD`) on DF2-4 + role suite (`12` + `40` prompts). **KILL full training if zero-shot DF2 `α >= 0.55` OR if Looped-Qwen3.8 fails quality/latency gate vs stock 27B!** | `1.5–2.0 h` | `1.5–2.0 h` | `1.5–2.0 h` |
| **G1: On-Policy Generation** | Generate `1.5M` (pilot) or `4.0M` (full) looped `T=2/3` completions at `np=8` (`~130–160 t/s`, using calibrated MTP sidecar during gen!) | `2.5–3.5 h` | `7.0–9.5 h` | `7.0–9.5 h` |
| **G2: Target Feature Dump** | `df2_feature_dump` replay (`5` taps + `--final`, `~560–680 t/s` prefill). Rolling re-capture per epoch without SpecZip vs **capture ONCE** with SpecZip (`15.4 GB` fits in `/dev/shm`!). | `0.8–1.5 h` | `4.5–6.5 h` *(3 epochs rolling)* | **`1.8–2.2 h`** *(capture once + PCA fit)* |
| **G3: Warm-Start Drafter Fine-Tune** | `train_df2.py` (`1.9B` drafter, `~36 GB` VRAM, Arm H CE + Arm K KL, `15.6k–25k` steps, `2–3` epochs) | `3.0–5.0 h` | `9.0–14.0 h` | `8.5–13.0 h` *(zero I/O stall)* |
| **E: Export + Acceptance / Parity Gate** | `export_gguf.sh` (CPU `~15 min`) + ABAB DF2-4 & C4 holdout + SL-2 + `DF2-12.1` np4 parity + coherence gate | `1.5–2.0 h` | `2.0–3.0 h` | `2.0–3.0 h` |
| **TOTAL MI210 COMPUTE** | — | **`9.3–14.0 MI210-h` (`0.39–0.58 card-days`)** | **`24.0–35.0 MI210-h` (`1.00–1.46 card-days`)** | **`20.8–29.7 MI210-h` (`0.87–1.24 card-days`)** |

**Cost Estimate Verdict:**
- **Exact confirmation of the operator's `~1–1.5 MI210 card-days` range** for a full production `DF2-FT-2` / `B16` recalibration (`1.00–1.46` card-days rolling; **`0.87–1.24` card-days with SpecZip `16×`**), with an upfront **zero-training K0 screen (`1.5–2.0 MI210-h`)** and a **pilot kill-gate (`0.39–0.58` card-days)** that de-risk the run before committing the full card-day!
- **Important Zero-Training Alternative (Immediate Win):** Jason Titus already trained and MIT-released the calibrated **`model-mtp.safetensors` (`810 MB`)** for `Looped-Qwen3.8-27B`. Converting it to GGUF (`mtp-Looped-Qwen3.8-27B`) costs **`0` MI210 training hours**, runs cleanly on our existing `draft-mtp` path, and delivers `~3.57` accepted drafts/round — allowing us to **evaluate `Looped-Qwen3.8-27B` end-to-end on MI210 & EPYC while strictly respecting the `2026-11-24` `DF2-FT-1` training deferral until `Qwen4-27B` lands or kernel roofline parity lifts the deferral!**

### 5.4 Acceptance-Rate Kill-Gates & `Qwen4-27B` Forward-Portability Decision Rules

| Gate | Trigger / Metric | Pass Threshold | Kill / Stop Action |
|---|---|---|---|
| **K0 (Zero-Training Quality + Zero-Shot DF2)** | `Looped-Qwen3.8-27B` (`v3.1 T=3+LoopCD`) vs Stock `Qwen3.8-27B` on `architect_critic` / `coder_escalation` role suites + DF2-4 zero-shot acceptance | Role quality `>= Stock + 2 pp` OR wall-clock `<= 0.75× Stock` at parity quality. If zero-shot DF2 `α >= 0.55`, **skip training & ship stock DF2!** | If role quality regresses on `architect_critic` (watch GPQA/long-science over-compression!) → **KILL** looped deployment on `:8083`, keep `LoopCD-Hidden` + `G1–G2` gauge folding as reusable primitives for `Qwen4-27B`. |
| **K1 (Pilot `0.39–0.58` Card-Days)** | Held-out C4 / role-matched weighted acceptance & decoded tok/s (`n_max=7` or `15`) | Weighted `α >= incumbent + 0.05` (or `>= 0.50` for looped) AND `tok/s >= +8%` vs calibrated MTP (`>= 1.20×` MTP) AND `DF2-4 >= incumbent - 0.02` + coherence clean | If `α < 0.45` (or `< +0.02` lift on stock 27B) → **KILL** DFlash2 retrain, stay on calibrated `model-mtp`. |
| **Deferral Alignment (`2026-11-24` Ruling)** | `Qwen4-27B` upgrade horizon vs `C25` roofline parity | Build **only reusable, `Qwen4-27B`-portable infrastructure** first (ROCm venv, SpecZip `16×` codec, `llama.cpp` looped-layer + `LoopCD-Hidden` graph ops); hold `1.0–1.4` card-day `Qwen3.8-27B`-specific DFlash2 training until K0 passes AND operator lifts the `2026-11-24` deferral. | Avoids spending `~1.2` MI210 card-days on a `Qwen3.8-27B` drafter checkpoint that would be thrown away on `Qwen4-27B` cutover. |

---

## 6. Derived-Actionables Ledger (Operator-Review Candidates)

*All items below are operator-review candidate proposals for Stage 3 planning, not authorized edits.*

| Proposal ID | Scope & Target Owner | Hardware Scope | Est. Cost | Concrete Deliverable & Kill Criterion |
|---|---|---|---|---|
| **DA-D1** | **Zero-Training `LoopCD-Hidden` + `LoopedQwen35` Prototype in `llama.cpp` (`C25+`)** (Owner: `kernel-champion-and-promotion.md` / `model-evaluation-queue.md`) | MI210 `gfx90a` + EPYC 9655 Zen 5 (`E22`) | `4–7 eng-days`, `~2 MI210-h` parity + K0 screen | Implement `48+16*T` hybrid cache slots, `WorkspaceEntry`/`CrossPassMixer`/pass-gated LoRA sidecar loader, `LoopCD-Hidden` (`ω=0.15`), and final-pass tap `il=34` on a fresh branch off `C25` (`e2248eb21`). Gate: `T=1` bit-exact identity, `T=2/3` logit parity vs `vllm_looped_qwen38`, `test-recurrent-state-rollback` PASS, K0 role-suite A/B on `architect_critic` & `coder_escalation` (using zero-train converted `model-mtp.safetensors` + zero-shot `DFlash2`). |
| **DA-D2** | **Loop-Aware Mixed-Precision (`Q4/Q6/Q8`) + Offline `G1–G2` Gauge Folding GGUF Script** (Owner: `quantization-and-low-bit.md`) | MI210 (`+9–11 GiB` VRAM headroom) + EPYC 9655 (`~1.6×` CPU BW speedup) | `1–2 eng-days`, `~1 MI210-h` KLD/PPL check | Port `build_loop_mixed_pack.py`'s monotone-verified `G1–G2` column equilibration + `llama-quantize --tensor-type` (`L0/L23/L63/output` = `Q8_0`, `L24..39` = `Q6_K`/`Q8_0`, rest = `Q4_K_M`) + LoRA conjugation (`lora_a' = lora_a @ S`). Explicitly forbid `G4` Hadamard on Qwen3.8 Gated Attention. Gate: KLD vs `Q8_0` and `Hard` coding parity. |
| **DA-D3** | **SpecZip `16×` PCA–RWF Integration into `scripts/speculative/dflash2_ft/` + ROCm Venv Bring-Up** (Owner: `speculative-decoding.md` → `DF2-FT-1`) | MI210 `gfx90a` + EPYC 9655 `1.13 TB` DDR5 (`/dev/shm`) | `2.5–4 eng-days`, `~0.5 MI210-h` HIP smoke | Build isolated ROCm 6.2/6.3 PyTorch venv (without modifying `geak-v1-rocm62-py312`), verify `train_df2.py` HIP `sdpa` backward fits `<40 GiB` VRAM, add SpecZip `16×` PCA–RWF offline cache (`245 GB → 15.4 GB`, fits `/dev/shm`!) so `DF2-FT-1` / `DF2-BLOCK16` / `Qwen4-27B` never stall on `228 GiB` RAID0 space. **Respects `2026-11-24` training deferral** (zero training card-days spent until lifted). |
| **DA-D4** | **Trigger-Gated `Looped-Qwen3.8` DFlash2 Pilot (`0.39–0.58` Card-Days) → Production (`0.87–1.24` Card-Days)** (Owner: `speculative-decoding.md` → `DF2-FT-1` / `DF2-BLOCK16`) | MI210 `gfx90a` | `0.39–0.58` card-days (pilot) / `0.87–1.24` card-days (full) | **Trigger-gated:** fires ONLY if (a) `DA-D1` K0 passes role-suite quality/latency gate, (b) zero-shot DFlash2 acceptance `< 0.55`, AND (c) operator lifts the `2026-11-24` training deferral (or redirects directly to `Qwen4-27B`). |
| **DA-D5** | **Monitor `Looped Qwen3.8-Flash-Next` (`qwen4_exp` 125B-A6B MoE) Training Release** (Owner: `model-evaluation-queue.md`) | EPYC 9655 Zen 5 (`architect_general` `:8074`) + MI210 hybrid | `0` now (monitor trigger) | `jasontitus/loopedqwen@7c8cecc` already merged full `qwen4_exp` loop + vLLM scaffolding (`looped_qwen38_flash.py`, `modeling_looped_qwen4_exp.py`, `docs/QWEN38_FLASH_LOOP_DESIGN.md`). Trigger: if a trained `Looped-Qwen3.8-Flash-Next` adapter drops on HF, evaluate directly on EPYC 9655 (`E22` 539 GB/s) where `-50%` `<think>` tokens on `Q38FN` would cut `:8074` wall-clock latency `~1.5–2×`. |

---

## 7. Dive-Surfaced Sources List (Deduplicated Against `intake_index.yaml`, Ranked for Stage-2b)

All IDs below were verified absent from `/workspace/research/intake_index.yaml` via unbounded regex search on 2026-11-30 (note: `arXiv:2502.05171` Huginn = `intake-905`, Ouro = `intake-332`, `arXiv:2605.23872` Training-Free Looped Transformers = `intake-1269`, `arXiv:2606.18023` LoopCoder-v2 = `intake-2584`, `arXiv:2602.06036` DFlash = `intake-158`, Ternary Bonsai = `intake-384`/`intake-820` are **already indexed** and excluded from Stage-2b).

| Rank | Source Title & Locator | Discovered From | Relevance Rationale (MI210 + EPYC 9655) | Stage-2b Priority |
|---|---|---|---|---|
| **1** | **Moissanite-Labs/siliqwen** (`https://github.com/Moissanite-Labs/siliqwen` — `gauges.py`, offline `G1–G3` diagonal gauge equilibration for Qwen3.5/3.8) | `D-03` (`docs/TO_EXPLORE.md:26`) | Zero-runtime-FLOP offline `RMSNorm ↔ Linear` (`G1–G2`) and `RoPE q ↔ k` (`G3`) equilibration directly usable before `llama-quantize` on `Qwen3.8-27B` and `Q38FN` (`Q4_K_M`/`IQ4_XS`/`Q6_K`) for both MI210 and EPYC CPU. | **HIGH** |
| **2** | **Parcae: Scaling Laws for Stable Looped Language Models** (Hayden Prairie, Zachary Novack, Taylor Berg-Kirkpatrick, Daniel Y. Fu, 2026 — check arXiv ID via Stage-2b search) | `D-05` (Ref `[29]`, Tables 2–3, App. A.2) | Scaling laws & learned linear stability terms for looped prelude-core-coda architectures (`Parcae-370M/1.3B`); directly informs `T=4..8` stability (`v4_deep`) without norm drift. Only mentioned in passing in `intake-420`, not yet ingested! | **HIGH** |
| **3** | **Bridging the Gap Between Latent and Explicit Reasoning with Looped Transformers** (`https://arxiv.org/abs/2606.31779`, Ying Fan, Anej Svete, Kangwook Lee, 2026) | `D-05` (Ref `[13]`) | Supervising latent recurrent steps with explicit CoT reasoning traces; theoretical & training foundation for why looped depth compresses `<think>` tokens without losing reasoning accuracy. | **MEDIUM** |
| **4** | **Thinking by Subtraction: Confidence-Driven Contrastive Decoding for LLM Reasoning** (`https://arxiv.org/abs/2602.18232`, Lexiang Tang et al., 2026) | `D-05` (Ref `[35]`) | Confidence-driven contrastive decoding for reasoning models (non-looped sibling of LoopCD's Eq. 4 top-2 margin gating); potentially applicable to standard non-looped `Qwen3.8-27B` / `Q38FN` today with zero adapter training. | **MEDIUM** |
| **5** | **`ddalcu/mlx-serve#1348` (`LoopCD` PR by `@beamivalice`) & `beamivalice/sushi`** (`https://github.com/ddalcu/mlx-serve/pull/1348`, `https://github.com/beamivalice/sushi`) | `D-02`, `D-03`, `D-04` | Reference systems implementation of `LoopCD-Hidden` in a native compiled serving engine (Zig/Metal), useful design reference for our `llama.cpp` `LoopCD-Hidden` hook (`DA-D1`). | **MEDIUM** |
| **6** | **1.76-Bit Looped Bonsai 2.5 Deep-Dive & Prism 1.76-Bit Ternary Bonsai 2.5 27B (`Had.1024`)** (`blog.tiltastech.com` companion post referenced in `D-02` Nov 29 update) | `D-02`, `D-03`, `D-04` | Evaluates Hadamard-rotated `1.76-bit` ternary weights (`9.0 GB` disk) with looped depth and rotated MTP (`0% → 79%` acceptance fix in `liblooped_qwen38 v0.3.5`); relevant to ultra-low-bit CPU/GPU quantization track (`quantization-and-low-bit.md`). | **LOW–MEDIUM** |
| **7** | **`z-lab/Qwen3.8-27B-DFlash2` & `incoai/Qwen3.8-Flash-Next-DFlash2` (HF)** (`https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2`, `https://huggingface.co/incoai/Qwen3.8-Flash-Next-DFlash2`) | `D-03` (`speculative.py:955`) | Verify whether `incoai/Qwen3.8-Flash-Next-DFlash2` exists publicly for `Q38FN` (`architect_general` `:8074` CPU + hybrid GPU) — could unlock DFlash2 block drafting on `Q38FN` beyond 1-layer MTP! | **HIGH (quick check!)** |
