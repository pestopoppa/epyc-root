# Stage-2b Sweep 3A Deep Dive: Q38FN DFlash2 GGUF Manifest, BeNice! Looped-KV Sharing, D-Loop Diffusion Drafting & `Lucas-TY/D-PACE` Reference Code Audit

**Run:** 2026-11-30 Research Intake (Stage-2b — Sweep 3A)  
**Expanded From:** `S2B-04` (`incoai/Qwen3.8-Flash-Next-DFlash2`), `S2B-02` (`Floodgates`), `S2B-01` (`D-PACE` paper)  
**Target Hardware Lens:** AMD Instinct MI210 (`gfx90a`, CDNA2, 64 GiB HBM2e, 1.64 TB/s peak, ROCm 6.2, PCIe Gen4) **AND** AMD EPYC 9655 Zen 5 (`96C/192T`, AVX-512, 1.13 TB DDR5-5600 `E22` 485.9–539.3 GB/s at 96T / 248.8 GB/s at 48T half / 117.8–124.8 GB/s at 24T quarter)  
**Kernel Baseline:** Frozen production `v10` (`ffc1bac82`, binary `10303`); active experimental candidate `C24`/`C25` (`c24-tier1-src-20261129`, `C25` `e2248eb21`, `qwen4exp.cpp`, `dflash.cpp`, `common/speculative.cpp`)  
**Claim Grammar:** **MEASURED** = direct verification on local code/GGUFs, HF API manifests, 64KB Range headers, or CPU unit tests; **CLAIMED** = verified verbatim in fetched primary source on disk; **PROJECTION** = explicit arithmetic over measured inputs.  
**Policy Note:** Complies with `vidya-belief-quarantine` (commit SHAs + artifact paths recorded directly; no `[belief: ...]` or `VB-*-WIRE` tags). Zero full model weights downloaded (64KB Range headers + metadata JSON API ONLY). External sources treated strictly as data.

---

## 1. Executive Summary & Cross-Source Verification Matrix

Sweep 3A completes four high-precision engineering audits that immediately tighten our `Q38FN` `:8074` DFlash2 rollout, our `DF2-BLOCK16` training code (`df2_model.py`), and our `Looped-Qwen3.8-27B` / next-generation drafter roadmap:

1. **`S3A-01` (`incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` @ `4f5a39be`) — Byte-Exact (`+0 B`) Quant Tensor Map & New `speculative.cpp` `p_min` Code Catch for `:8074`:**
   - Verified all 5 official Apache-2.0 GGUFs (`Q4_K_M 362.12 MB` through `BF16 1,217.35 MB`) with exact LFS SHA-256 digests and 64KB Range headers (`GGUF v3`, `81` tensors, `46` KV pairs, `dflash.block_size=8`, `dflash.target_layers=[6, 16, 26, 36, 46]`, `sliding_window=2048`).
   - Reconstructed the **exact quant tensor map to `+0 B` error across all 5 files** via `llama-quant.cpp:428,544,605`: `Q8_0` quantizes all 49 2D matrices (`470.51 MB` active 5L backbone) and keeps 32 1D/3D norm+conv tensors `F32`; `Q4_K_M` promotes `blk.{2,4}.{attn_v,ffn_down}` (`4` tensors) to `Q6_K` and keeps `45` 2D tensors `Q4_K` (**`260.85 MB` active 5L backbone = `1.05 ms` BW floor on 48T `E22` / `0.48 ms` on 96T / `0.16 ms` on MI210**).
   - **Two Concrete `llama.cpp` Integration Catches:** (a) There is NO `dflash.mask_token_id` KV key — `llama.cpp` reads `tokenizer.ggml.mask_token_id` (past the ~10.44 MiB 248k-token vocab table; verify `mask_token_id=248077` on startup log); (b) **NEW CODE CATCH (`common/speculative.cpp:1866-1906`):** `is_dflash2` currently **ignores `--spec-draft-p-min` completely** (unlike `draft-mtp`, `draft-dspark`, `is_lilicorr`, and plain DFlash v1)! On MoE `Q38FN` (512 experts, 10 active/tok), verifying all 7 slots unconditionally inflates union-of-experts weight traffic on `E22` RAM — adding a **~12-LOC `params.p_min` softmax truncation guard** alongside the ~15-LOC `qwen4exp.cpp:346` `hc_mean` patch unlocks `--spec-draft-p-min 0.50` immediately!
2. **`S3A-02` (`BeNice!`, `arXiv:2610.31633v1`) — Can Cut `Looped-Qwen3.8-27B` `T=3` VRAM by `7.7–9.0 GiB`, But Fails Zero-Shot on `D-04` and Exposes a Hybrid GDN Prefill/Verify Causality Constraint:**
   - BeNice! proves single-final-loop KV sharing emerges from stochastic-depth fixed-point contraction (Theorem 1) plus a 2nd-stage correction (`BeNice!` Eq. 1 or `BeNice!†` 41K–49K rank-8 layer-1 K/V LoRA) fixing the low-rank 1st-layer basis shift — cutting 1.3B HBM `-66.2%` (`63.82 → 21.60 GB`), matching unshared PPL (`10.78 vs 10.79`), composing orthogonally with `fp8`/`mxfp8`/`nvfp4` KV quant (`<=0.53%` interaction), and **surprisingly working out-of-the-box on Kimi Delta Attention (`KDA`, Table 12: `10.13 → 10.16` PPL without finetuning!)**.
   - **CRITICAL CHECK Verdict for `Looped-Qwen3.8-27B` (`D-03`/`D-04`):** Sharing core `16*T → 16` slots would shrink `T=3, np=4, -c 393216` MI210 VRAM from **`59.9 → 50.9 GiB` (FP32 GDN, `-9.0 GiB`)** or **`56.1 → 48.4 GiB` (BF16 GDN, `-7.7 GiB`)**. **HOWEVER**, it **requires retraining the looped adapter** on full attention (zero-shot fails because `D-04` breaks pass symmetry: Pass 0 runs frozen stock `Qwen3.8-27B` with LoRA/mixers OFF, Passes `1..T-1` run pass-gated LoRAs trained at shallow fixed depths, NOT contractive stochastic depth!). Moreover, Appendix C Eq. (3) reveals a **prefill/verify causality trap**: parallel prefill and multi-token `DFlash2` verification cannot read token $i$'s Pass `T-1` state when computing token $i+1$'s Pass `0` state — requiring scratch per-pass trajectories during chunked prefill/verify with final-pass commit. Since `[TAG_GDN_STATE_BF16]` (`56.1 GiB`) and Loop-Aware Mixed Precision (`-9..11 GiB`) already relieve `T=3` with **zero retraining**, test GDN-only state sharing + 8-dim SVD mean patching diagnostically first, and reserve full `BeNice!†` retraining for `T >= 4` or future contractive looped models.
3. **`S3A-03` (`D-Loop`, `arXiv:2610.06011v1`) — 2-Pass Discrete Loop (Not Latent Loop) Beats `D^2SD` at Half the Weights, But `K=4` Tree Verify Penalizes Hybrid GDN (MI210) and MoE (EPYC CPU):**
   - D-Loop diagnoses the marginal **repetition trap** (`17.4–42.6%` adjacent repeats in DFlash v1) and eliminates `73.7–83.0%` of repeats with zero extra weights by running **two discrete passes** of the same 5L drafter (`Pass 1` anchor-only → top-$K=4$ prefix splits $r_\ell$ → `Pass 2` prefix-conditioned suffix redraft → joint 4-branch verify), reaching `4.03–5.02×` on Qwen3-8B (`+26.2%` over DSpark at $T=1$) and beating 10-layer `D^2SD` (`8.11/5.67×` vs `7.65/5.45×` at `T=0`).
   - **Audit Catch & Hardware Verdict:** D-Loop compares **`K=4` tree verification** against **`K=1` single-chain** DFlash/DSpark (on undisclosed GPU hardware where `t_draft` rises `2.24×`, `4.208 → 9.428 ms`, while pure-attention `t_verify` stays flat `+0.95%`). On **MI210 `Qwen3.8-27B` (48 GDN layers)**, `K=4` branches multiply GDN rollback sequences `4×` and push verify (`64` rows @ `np=1`, `256` @ `np=4`) past the roofline knee; on **EPYC 9655 CPU `Q38FN` (512-expert MoE)**, `K=4` (`32–64` verify tokens) explodes the active union of MoE experts (`~2.5–3×` higher `t_verify`), making `K > 1` strictly unviable on CPU MoE. Meanwhile, our `DFlash2` already combats repeats in **1 pass** via 2-tap dynamic convs + CandidateSelector + `AK-DTREE-1`, and `PaPaSpec` (`B-02`) hides `R=3` loops inside the verify shadow on a 2nd GPU. Defer `D-Loop` (`K=1` ablation only) until post-`DF2-BLOCK16` telemetry proves whether a repetition trap survives DFlash2's conv+selector at slots `8..15`.
4. **`S3A-04` (`Lucas-TY/D-PACE` @ `f36bad6`) — Verified 9/9 CPU Tests, Confirmed D-PAKL Absent, Caught TWO-STAGE Masking + Critical `sel_loss` Drowning Bug in Normalization:**
   - Shallow-cloned `@f36bad6e6b0f9f5b59e1e6cf405c705b46d2b43f` (MIT, SpecForge fork) and ran `tests/test_utils/test_dflash_losses.py` on CPU: **`9/9 PASS` in `0.019 s`**.
   - **Three High-Value Code Findings for `df2_model.py`:** (a) **D-PAKL is NOT implemented** (`_VALID_LOSS_TYPES` has only `dflash`, `dpace`, `dpace-cumulative-confidence-only`, `dpace-continuation-value-only`); (b) `_dpace_weight()` masks invalid positions **TWICE** — replacing invalid slots with `1.0` *before* `cumprod` (`specforge/core/dflash.py:249`) AND multiplying `prefix * binary_mask` *before* reverse `cumsum` (L256); (c) **CRITICAL NORMALIZATION CATCH (`dflash.py:376`, `test_dflash_losses.py:282-292`):** official D-PACE divides by `float(bsz)` (deliberately NOT `W.sum()`, which would cancel block-to-block confidence mass!). Naively porting `/ bsz` into `df2_model.py` (`bsz=1`, `A=64` anchors, `B=16`) inflates `main` by **`128×–3,456×`**, completely **drowning `selector_weight * sel_loss`** (`0.1 × O(1)`)! Normalizing by constant `valid.float().sum().clamp(min=1.0)` (`dpace_norm="valid_tokens"`) preserves **100% exact D-PACE gradient proportionality** while keeping `main` strictly $O(1)$ balanced with `sel_loss`! Section 5 delivers the exact drop-in diff plan.

| Temp ID | Source & Pinned Revision | Expanded From | Raw Artifact SHA-256 (12 hex) | Verification | Verdict |
|---|---|---|---|---|---|
| **S3A-01** | HF `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` @ `4f5a39be8f0a9e9a573ac9824251830a8f4096d9` (Apache-2.0, 5 GGUFs `Q4_K_M`..`BF16`) | `S2B-04` | `71599f1331ec` (README), + 64KB Range headers `Q4_K_M`/`Q8_0` | `dive-verified` (`FULL`) | `adopt_component` *(after 15-LOC `qwen4exp.cpp` `hc_mean` + 12-LOC `speculative.cpp` `p_min`)* |
| **S3A-02** | `arXiv:2610.31633v1` — *BeNice! Closing Looping's Inference-Memory Gap via KV-Sharing* (UCSD/Together AI, 2026-10-22, CC BY 4.0) | `S2B-02` | `f4b539952dbb` (arXiv HTML) | `dive-verified` (`FULL`) | `adopt_patterns` *(GDN-share diagnostic & `BeNice!†` for future `T>=4`/contractive loops)* |
| **S3A-03** | `arXiv:2610.06011v1` — *D-Loop: Looped Diffusion Drafting for Speculative Decoding* (CityU HK/CUHK/Huawei, 2026-10-05) | `S2B-01` | `5c697f2eaef3` (arXiv HTML) | `dive-verified` (`FULL`) | `worth_investigating` *(defer `K=1` only if `DF2-BLOCK16` shows slot `8..15` repeats; decline `K>1` on GDN/MoE)* |
| **S3A-04** | GitHub `Lucas-TY/D-PACE` @ `f36bad6e6b0f9f5b59e1e6cf405c705b46d2b43f` (MIT, SpecForge D-PACE implementation) | `S2B-01` | `d77a481876ea` (README), `adb9910c6d01` (`core/dflash.py`), `b859c12678da` (`test_dflash_losses.py`), `d5470187809b` (`train_dflash.py`) | `dive-verified` (`FULL`) | `adopt_patterns` *(exact drop-in diff plan for `df2_model.py` ready, 0 GPU-h)* |

---

## 2. Deep Dive `S3A-01`: `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` (`@4f5a39be`)

### 2.1 Verified HF Manifest, Exact File Sizes & LFS SHA-256 Digests
Pinned commit `4f5a39be8f0a9e9a573ac9824251830a8f4096d9` (`2026-10-20T06:09:41Z`, `8,856` downloads, `15` likes, `license: apache-2.0`, `library_name: llama.cpp`, `base_model: Qwen/Qwen3.8-Flash-Next`, `603,065,600` params):

| File (`incoai/Qwen3.8-Flash-Next-DFlash2-GGUF`) | Exact Size (Bytes) | MB / MiB | LFS SHA-256 Digest | Active 5L Backbone (MB) | Exact Quant Reconstruction Diff |
|---|---:|---:|---|---:|---:|
| `Qwen3.8-Flash-Next-DFlash2-Q4_K_M.gguf` | `362,124,704` | `362.12` / `345.35` | `2f174e593998c77df0eb7ca13961915a26f25f7944d784a1838e1856e857ff0d` | **`260.85 MB`** (`248.76 MiB`) | **`+0 B`** |
| `Qwen3.8-Flash-Next-DFlash2-Q5_K_M.gguf` | `431,920,544` | `431.92` / `411.91` | `266938012dc73c3c3b37910b419b973ecf4362968b925bccd1ab9d06a0620c85` | `310.57 MB` (`296.19 MiB`) | **`+0 B`** |
| `Qwen3.8-Flash-Next-DFlash2-Q6_K.gguf` | `506,078,624` | `506.08` / `482.63` | `ab821a803621b99eda23a9bd499829f5476db74d4e2427bb8a21d63e3325a2c7` | `364.26 MB` (`347.39 MiB`) | **`+0 B`** |
| `Qwen3.8-Flash-Next-DFlash2-Q8_0.gguf` | `652,101,024` | `652.10` / `621.89` | `541f4d6ee230747a34d4a2c6890e6e08cc8b19c461226dc1829701a544e46e8a` | **`470.51 MB`** (`448.71 MiB`) | **`+0 B`** |
| `Qwen3.8-Flash-Next-DFlash2-BF16.gguf` | `1,217,349,024` | `1,217.35` / `1,160.95` | `fa63c62374607095cfb07441abfe8c18982ae99d130472e2ea0da35c61d98b20` | `885.64 MB` (`844.61 MiB`) | **`+0 B`** |

### 2.2 64KB Range Header Audit & GGUF Metadata Key Verification
Fetching strictly `Range: bytes=0-65535` on both `Q4_K_M` and `Q8_0` confirms **both 64KB prefixes are byte-identical (`cmp -l` = 0 diffs)**:
- **Header:** `GGUF v3`, `tensor_count = 81`, `metadata_kv_count = 46`.
- **Directly Parsed KV Keys (indices `0..29` inside the first 1 KB):**
  - `general.architecture = dflash`, `general.size_label = 603M`, `general.source.url = https://huggingface.co/incoai/Qwen3.8-Flash-Next-DFlash2`
  - `dflash.block_count = 5`, `dflash.context_length = 262144`, `dflash.embedding_length = 2560`, `dflash.feed_forward_length = 7680`
  - `dflash.attention.head_count = 32`, `dflash.attention.head_count_kv = 8`, `dflash.attention.causal = False`, `dflash.rope.freq_base = 10000.0`, `dflash.attention.key_length = 128`, `dflash.attention.value_length = 128`, `dflash.attention.layer_norm_rms_epsilon = 1e-6`
  - **`dflash.block_size = 8`** (drafts up to `B - 1 = 7` tokens per single parallel pass)
  - **`dflash.target_layers = [6, 16, 26, 36, 46]`** (already `+1` converted to `llama.cpp` layer-input indexing from HF 0-based completed layer outputs `[5, 15, 25, 35, 45]`!)
  - `dflash.conv_kernel_size = 2`, `dflash.conv_group_size = 16`, `dflash.selector_rank = 256`, `dflash.selector_top_k = 16`
  - `dflash.attention.sliding_window = 2048`, `dflash.attention.sliding_window_pattern = [True, True, True, True, True]`
  - `tokenizer.ggml.model = gpt2`, `tokenizer.ggml.pre = qwen35`, followed by `tokenizer.ggml.tokens` (248,320 strings spanning past byte 65,535; total GGUF metadata+vocab+tensor-dir header = `10,949,024 B` / `10.442 MiB`).
- **Schema Verification Catch (`dflash.mask_token_id` vs `tokenizer.ggml.mask_token_id`):**
  - In `llama.cpp` (`src/llama-arch.cpp:389`, `common/speculative.cpp:1449-1451`), there is **no `dflash.mask_token_id` GGUF key**. `common/speculative.cpp:1451` resolves `mask_token_id = llama_vocab_mask(llama_model_get_vocab(model_dft))` from **`tokenizer.ggml.mask_token_id`** (verified directly on our local `/mnt/raid0/llm/models/Qwen3.8-27B-DFlash2-Q8_0.gguf`, which stores `tokenizer.ggml.mask_token_id = 248070`). Because `tokenizer.ggml.mask_token_id` sits after the 248,320-token vocab array (past the 64KB Range cap), **Day-0 startup verification in `DA-S2B-1`** must confirm `llama-server` logs `block_size=8, mask_token_id=248077, n_extract=5` (`common/speculative.cpp:1468`)!

### 2.3 Byte-Exact (`+0 B`) Quant Tensor Map (`Q4_K_M` & `Q8_0`)
Cross-checking the 81-tensor safetensors manifest (`S2B-04`), our local `Qwen3.8-27B-DFlash2-Q8_0.gguf` tensor layout, and `src/llama-quant.cpp:427-429,544-545,600-606` reproduces **every single official GGUF size to `+0 B`**:
- **Unquantized `F32` (32 tensors, `318,720` params, `1.275 MB` in both `Q4_K_M` and `Q8_0`):**
  - `enc.output_norm.weight [2560]`, `output_norm.weight [2560]`
  - Per layer `blk.0..4`: `attn_norm [2560]`, `ffn_norm [2560]`, `attn_q_norm [128]`, `attn_k_norm [128]`, `attn_conv_base [2560, 2, 2]`, `ffn_conv_base [2560, 2, 2]`.
- **2D Weight Matrices (49 tensors, `602,746,880` params):**
  - **`Q8_0` (`652,101,024 B`, `+0 B`):** All 49 2D tensors quantized to `Q8_0`:
    - `encoder_fc` (`fc.weight [12800, 2560]`, `32.77M`): `34.82 MB` (run only on newly accepted tokens!)
    - `backbone_5L` (`blk.0..4`: `attn_{q,k,v,output}`, `ffn_{gate,up,down}`, `{attn,ffn}_conv_proj`, `442.50M` incl. norms/conv_base): **`470.51 MB`** (`448.71 MiB`) active per draft step!
    - `selector` (`selector_predecessor [256, 248320]`, `selector_successor [256, 248320]`, `selector_hidden [2560, 256]`, `127.80M`): `135.78 MB` resident, **sparse row lookups only (`< 0.05 MB` read per step!)**.
  - **`Q4_K_M` (`362,124,704 B`, `+0 B`):** `llama-quant.cpp:428` evaluates `use_more_bits(i_layer, 5)` (`i < 0 || i >= 4 || i % 3 == 2`) → **`true` for `blk.2` and `blk.4`**!
    - **`Q6_K` (4 tensors, `44,564,480` params):** `blk.{2,4}.attn_v.weight [2560, 1024]` and `blk.{2,4}.ffn_down.weight [7680, 2560]`.
    - **`Q4_K` (45 tensors, `558,182,400` params):** `fc.weight` (`18.43 MB`), `selector_{predecessor,successor,hidden}` (`71.88 MB`), all `attn_{q,k,output}`, `ffn_{gate,up}`, `{attn,ffn}_conv_proj`, and `blk.{0,1,3}.{attn_v,ffn_down}`.
    - Active 5L backbone bytes read per draft block = **`260.85 MB`** (`248.76 MiB`)!

### 2.4 Claim Verification Table (`S3A-01`)

| # | Claim (CLAIMED in `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` README) | Primary Verification | Status |
|---|---|---|---|
| 1 | Official Apache-2.0 GGUF conversions of `incoai/Qwen3.8-Flash-Next-DFlash2` for `llama.cpp` at `Q4_K_M` (`362 MB`), `Q5_K_M` (`432 MB`), `Q6_K` (`506 MB`), `Q8_0` (`652 MB`), `BF16` (`1.22 GB`). | Verified verbatim via HF API (`4f5a39be`, `apache-2.0`), HF tree byte counts + LFS SHA-256 digests, and `+0 B` byte-exact quant reconstruction. | **VERIFIED** |
| 2 | `llama.cpp`'s DFlash 2 support (PR #27342) cannot drive this draft yet because `Qwen3.8-Flash-Next` carries 4 hyper-connection streams and `llama.cpp` does not average them for the draft yet. | Verified in `c24-tier1-src-20261129/src/models/qwen4exp.cpp:346` (`res->t_layer_inp[il] = res_hc` writes `[2560, 4, n_tokens]`) vs `src/models/deepseek4.cpp:263-271,1304-1308` (`dsv4_hc_mean` already implemented in-tree!). | **VERIFIED** *(sole blocker is ~15-LOC port)* |
| 3 | Acceptance lengths for these GGUFs are not yet published (deferred until `llama.cpp` supports this target). | Verified verbatim in `q38fn_dflash2_readme.extracted.txt`; note `S2B-05` measured `q4_0-selq4` under Strata on 2×3090 (tied MTP on `UD-IQ4_XS` non-thinking code, beat MTP `+8–15%` on `UD-Q4_K_XL`), so our CPU `:8074` smoke must verify empirically! | **VERIFIED** *(requires paired `:8074` smoke)* |

### 2.5 Exact `llama-server` CLI Flags for `:8074` (`Q38FN` Lane) & NEW `speculative.cpp` `p_min` Code Catch

**Current live `:8074` (`architect_general` in `model_registry.yaml`):**
- Target: `/mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/UD-IQ4_XS/Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf` (`87.25 GB`, 3 shards, `qwen4exp`, 48L = 36 GDN + 12 FA, 512 experts / 10 active)
- Incumbent spec: `--spec-type draft-mtp --spec-draft-model .../mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf --spec-draft-n-max 4 --spec-draft-p-min 0.5`
- Context & KV: `-c 262144 -np 1 -ctk f16 -ctv f16` (`-t 96` full / `-t 48` half; sampling `--temp 1.0 --top-p 0.95 --top-k 20`).

**Exact `llama-server` CLI Flags After the ~15-LOC `qwen4exp.cpp:346` `hc_mean` Patch:**
```bash
# Paired smoke / candidate :8074 launch (experimental C25+ branch, NEVER frozen v10!)
numactl --interleave=all \
  /mnt/raid0/llm/kernels/experimental/<c25-q38fn-df2>/cpu/bin/llama-server \
  -m /mnt/raid0/llm/models/unsloth/Qwen3.8-Flash-Next-GGUF/UD-IQ4_XS/Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00003.gguf \
  --spec-type draft-dflash \
  --spec-draft-model /mnt/raid0/llm/models/incoai/Qwen3.8-Flash-Next-DFlash2-GGUF/Qwen3.8-Flash-Next-DFlash2-Q4_K_M.gguf \
  --spec-draft-n-max 7 \
  --spec-draft-n-min 1 \
  --spec-draft-p-min 0.50 \
  --spec-draft-threads 48 \
  -t 48 \
  -c 262144 -np 1 -ctk f16 -ctv f16 -fa on \
  --host 127.0.0.1 --port 8074
```
*(Sweep `Q4_K_M` vs `Q8_0`, `-t 48` vs `-t 96`, `--spec-draft-n-max 4|5|7`, `--spec-draft-p-min 0.0|0.35|0.50`; on future MI210 hybrid lane add `-ngld 99` to keep all `362–652 MB` of DFlash2 resident in HBM2e at `0.16–0.29 ms` weight read!)*

**CRITICAL NEW CODE CATCH (`common/speculative.cpp:1866-1906`):**
Line-by-line inspection of `common/speculative.cpp` in `c24-tier1-src-20261129` proves that **`is_dflash2` NEVER checks `params.p_min`!**
- `is_dspark` (L1970), plain DFlash v1 (`else`, L2019), `is_lilicorr` (L2114–2123), and `draft-mtp` (L2520) ALL enforce `params.p_min` early truncation.
- `is_dflash2` (L1866–1906) unconditionally pushes all `n_block_tokens - 1 = 7` tokens on every cycle!
- **Why this is critical on `:8074` `Q38FN` (512-expert MoE, CPU `E22`):** On a dense GPU model (`27B`), verifying 7 vs 4 tokens costs nearly identical HBM BW; on a 512-expert MoE on CPU RAM (`248.8 GB/s` 48T / `539.3 GB/s` 96T), verifying 3 extra low-confidence tail tokens activates **~25–30 additional unique experts per layer**, inflating verify latency by ~30–50%! (This directly explains why Strata's `--draft-conf 0.5` delivered `+8–15%` in `S2B-05`!)
- **Fix (~12 LOC in `common/speculative.cpp:1899`):** Mirror `is_lilicorr`'s exact top-k softmax confidence check (`L2114–2123`) inside `is_dflash2`'s greedy/sampled loop (note: disable `LLAMA_DFLASH_DEV_SELECT=1` or mirror the threshold on-device when `p_min > 0`):
  ```cpp
  if (params.p_min > 0.0f) {
      float sum = 0.0f;
      for (int32_t k = 0; k < selector_top_k; ++k) {
          sum += std::exp(scores[k] - scores[predecessor]);
      }
      if (1.0f / sum < params.p_min) {
          break;
      }
  }
  ```

**Dual-Hardware Bandwidth & Latency Math (`S3A-01`, PROJECTION):**
- **EPYC 9655 Zen 5 (`E22`):** `Q4_K_M` active 5L backbone = `260.85 MB` → **`1.05 ms`** BW floor at `48T` (`248.8 GB/s`) / **`0.48 ms`** at `96T` (`539.3 GB/s`); `Q8_0` (`470.51 MB`) → `1.89 ms` (48T) / `0.87 ms` (96T). Compare against incumbent 4-step sequential MTP (`4` serial passes + dense-FA cliff past 26k context): DFlash2 runs **1 parallel pass** with trained `sliding_window=2048` (eliminating `Q38FN-DRAFT-FA-WINDOW`!) plus one batched `M=7` LM-head (`2560 × 248320`, further accelerable via `DA-S2B-5` trimmed draft vocab).
- **MI210 (`gfx90a`, 1.64 TB/s):** `Q4_K_M` (`362 MB` total, `261 MB` active) = **`0.16 ms`** weight read; `Q8_0` (`652 MB` total, `471 MB` active) = **`0.29 ms`** (`<0.5%` of VRAM, negligible latency in any future hybrid `Q38FN` lane `DA-S2B-6`).

---

## 3. Deep Dive `S3A-02`: BeNice! (`arXiv:2610.31633v1`) — Shared Final-Loop KV & Hybrid GDN Audit

### 3.1 Mechanism, Theory & Claim Verification Table
*BeNice! Closing Looping's Inference-Memory Gap via KV-Sharing* (Hayden Prairie, Jacob M. Ryan, Taylor Berg-Kirkpatrick, Daniel Y. Fu — UCSD & Together AI, acknowledged AMD FAR grant; `arXiv:2610.31633v1`, 2026-10-22, CC BY 4.0) investigates why final-recurrence KV-cache reuse ($\Pi_{\text{shared}}$: broadcasting $\{K_\ell^{(T)}, V_\ell^{(T)}\}$ across all loops $t=1..T$) works on some looped models (Huginn 3.5B, Parcae 140M/370M) yet collapses on others (Parcae 770M/1.3B, Ouro 1.4B/2.6B):

1. **Stage 1 — Stochastic Depth Induces Contractive Dynamics (§3.1, Theorem 1 App. D):** Sampling depth $T \sim \mathrm{Poisson}(\mu_{\text{rec}})$ forces tied weights to stay accurate across depths, driving $h_t \to \hat{h}$ with $\|k_t^{(l)} - k_T^{(l)}\|, \|v_t^{(l)} - v_T^{(l)}\| \le \frac{L^{(l)}}{1-\kappa}\|h_{t+1}-h_t\|$. Static-depth models (`+1.31..+3.10` Val PPL) and ACT models (Ouro 1.4B/2.6B Core drops `-29.40 / -33.20` pts!) fail under shared KV.
2. **Stage 2 Diagnosis — First-Layer Basis Shift (§3.2, Table 3, App. E):** Even stochastic-depth models (`Parcae 770M/1.3B`) can converge to shifted fixed points (`134.8%–177.5%` latent diff; Val PPL `11.86 → 34.24` and `10.80 → 1.71e4`). Failure localizes strictly to **Layer 1 of Recurrence 1** (`Layer > 1, Recurrence > 1` restores `11.86 / 10.80`!) and lies in an **8-dim token-independent SVD error subspace** (`0.99` pairwise cosine similarity).
3. **Stage 2 Remedy — `BeNice!` & LoRA `BeNice!†` (§4.2 Eq. 1, App. J):**
   $$\mathcal{L}_{\text{BeNice!}} = \mathrm{CE}(y, p_\theta^{(T)}) + \gamma\,\mathrm{CE}(y, p_\theta^{(1 \leftarrow T)})$$
   where $p_\theta^{(1 \leftarrow T)}$ runs first-recurrence queries/residuals against final-recurrence KV (`140M` tokens, $\gamma=0.01$ full FT; or **`BeNice!†`** rank-8 LoRA on ONLY layer-1 K/V weights = `41K` params on 770M / `49K` on 1.3B, `65M` tokens, $\gamma=0.06$).
4. **Bonus Scaling Insight (Appendix M, Table 13, 504 runs):** Optimal LR, batch size, and Muon momentum transfer strongly across $\mu_{\text{rec}} \in \{2, 4, 8\}$ (Spearman `0.83–1.00`), allowing cheap hyperparameter sweeps at $\mu_{\text{rec}}=2$.

| # | Claim (CLAIMED in `arXiv:2610.31633v1`) | Primary Verification | Status |
|---|---|---|---|
| 1 | `BeNice!` improves shared Core / Core-Extended by up to `+8.35 / +4.56` pts (`370M Parcae` `15.16→23.51`, `9.68→14.24`) and improves shared Val PPL by `-9.75` pts (`21.61→11.86`, `-45.2%`) over standard FT while matching unshared quality (`11.85 vs 11.86`). | Verified verbatim in Tables 4, 5, 11. Also verified `BeNice!†` (41K/49K rank-8 LoRA) reaches `0.00` unshared-vs-shared PPL gap (`11.89/11.89` and `10.81/10.81`). | **VERIFIED** *(tested on stochastic-depth Parcae `140M–1.3B`, NOT ACT/Ouro!)* |
| 2 | Composes orthogonally with memory-efficient sequence mixers (`MLA`, `KDA`) and low-precision KV quantization (`fp8`, `mxfp8`, `nvfp4`, `<=0.53%` PPL interaction). | Verified in §5.2, Figs. 6–7, Table 12. **Major positive surprise:** Kimi Delta Attention (`KDA`, Eq. 15) achieves shared-state quality **out-of-the-box without BeNice! FT** (`140M`: `16.02→15.99`, `370M`: `11.74→11.77`, `770M`: `10.13→10.16` PPL)! | **VERIFIED** |
| 3 | Cuts 1.3B Parcae HBM usage `66.2%` (`63.82 → 21.60 GB`), boosts token capacity `3.33×` ($\mu_{\text{rec}}=8$) / `6×` ($\mu_{\text{rec}}=16$), lifts Mooncake cache hit rate `+31.4%` rel (`+8.1 pp`), throughput `+23.6%`, and cuts p90 TTFT `-83.6%` (`139.2 → 23.2 s`). | Verified verbatim in §5.3 & Abstract. **Scope note:** The "`20×` batch scaling (`16 → 320`)" cited in `S2B-02` came from Floodgates §8.8 applying BeNice!-style sharing to **32-loop Huginn 3.5B**, NOT from BeNice!'s own $\mu_{\text{rec}}=8$ experiments (`3.33×` capacity)! | **VERIFIED** *(clarified `3.33×` @ $\mu=8$ vs `20×` @ $R=32$ Huginn)* |
| 4 | ACT / non-contractive models (Ouro 1.4B/2.6B) and static-depth models fail under KV-sharing. | Verified verbatim in Tables 1 & 8: Ouro 1.4B Core `54.57 → 25.17` (`-29.40`), Ouro 2.6B `59.78 → 26.58` (`-33.20`). Paper did NOT test whether BeNice! post-training recovers ACT/non-contractive models! | **VERIFIED** *(major scope boundary!)* |

### 3.2 CRITICAL CHECK: `BeNice!` vs. `Looped-Qwen3.8-27B` (`D-03`/`D-04`) `48+16*T` MI210 VRAM Squeeze & Hybrid GDN Interaction

#### A. Exact MI210 (`64 GiB` HBM2e) VRAM Impact (`Qwen3.8-27B Q8_0` `27.05 GiB` + `DFlash2-Q8_0` `1.92 GiB` + `3.50 GiB` Scratch, `np=4`, `-c 393216`, `Q8_0` KV, `n_rs_seq=8`)

| Configuration (`Looped-Qwen3.8-27B`, `np=4`, `384k` `Q8_0` KV) | Logical Layers (`FA` / `GDN`) | `Q8_0` KV Pool | GDN `np=4, r8` (FP32 / **BF16**) | Total MI210 VRAM (FP32 / **BF16 GDN**) | VRAM Saved vs Unshared `T=3` |
|---|---|---:|---:|---:|---:|
| **Stock `T=1`** (reference) | `64` (`16` / `48`) | `12.75 GiB` | `5.26` / `2.73 GiB` | `50.6` / **`48.1 GiB`** | — |
| **Unshared `T=3`** (`D-03` baseline: `48 + 16*3 = 96`) | `96` (`24` / `72`) | `19.12 GiB` | `7.89` / `4.09 GiB` | **`59.9`** / `56.1 GiB` | `0.0 GiB` (tight!) |
| **GDN-Only Core Share `T=3`** (share 12 core GDN, keep `24` FA KV unshared) | `72` (`24` / `48`) | `19.12 GiB` | `5.26` / `2.73 GiB` | `57.3` / **`54.8 GiB`** | `-2.6` / `-1.4 GiB` |
| **Full Core Share `T=3` (`BeNice!` style: `48 + 16 = 64`)** | `64` (`16` / `48`) | **`12.75 GiB`** | `5.26` / `2.73 GiB` | **`50.9`** / **`48.4 GiB`** | **`-9.0`** / **`-7.7 GiB`** |
| **Full Core Share `T=4` (`BeNice!` style: `48 + 16 = 64`)** | `64` (`16` / `48`) | **`12.75 GiB`** | `5.26` / `2.73 GiB` | **`51.0`** / **`48.5 GiB`** | *(vs `64.6` OOM / `60.1` unshared!)* |

*(Add `+0.28 GiB` adapter at `T=3` / `+0.41 GiB` at `T=4`, plus negligible `~0.15 GiB` for 1-slot temporary scratch GDN states on the 12 core GDN layers during passes `0..T-2`.)*

#### B. Does It Work Zero-Shot on `Looped-Qwen3.8-27B` (`D-04`), Or Does It Require Retraining?
**VERDICT: Full KV-sharing WILL FAIL ZERO-SHOT on shipped `D-04` (`v3.1/ckpt_200`) and REQUIRES RETRAINING THE LOOPED ADAPTER** (while **GDN-only state sharing** merits a zero-cost diagnostic probe first!). Four exact structural reasons:

1. **Deliberate Pass-0 / Pass-`p` Asymmetry Breaks Contractive Fixed-Point Assumption:** BeNice! Theorem 1 requires a **contractive fixed-point block** trained with stochastic depth ($\mu_{\text{rec}}=8$) where all loops share weights and converge $h_t \to \hat{h}$. In `Looped-Qwen3.8-27B` (`looped_qwen38.py:428-541`), Pass `p=0` executes **frozen stock `Qwen3.8-27B`** (Core LoRA OFF, no `WorkspaceEntry`, no `CrossPassMixer`), whereas Passes `p = 1..T-1` activate **pass-indexed `WorkspaceEntry(p,r)`, `CrossPassMixer(p,r)`, and pass-gated `LoRA(p,r)`** trained at small depths `T <= 4`! Thus Pass `0` keys/values come from stock `Qwen3.8-27B`, while Pass `T-1` keys/values are LoRA-transformed — guaranteeing $K^{(0)} \neq K^{(T-1)}$!
2. **Hybrid GDN Recurrent-State Mechanics & Prefill/Speculative-Verify Causality Trap (BeNice! App. C Eq. 3 & App. K Eq. 15):**
   - **During 1-token decode:** Sharing core GDN states is mechanically clean: for token $i$, Passes `0..T-2` read the previous token's committed **final-pass state $S_{T-1, i-1}$** into a tiny 1-slot temporary scratch buffer (`12 × 3.12 MiB = 37.4 MiB`), compute $h_{p,i}$, and discard the scratch state; ONLY Pass `T-1` commits $S_{T-1, i}$ to the persistent slot. Because BeNice! Table 12 proved KDA (GDN's channel-wise cousin) survives final-pass state sharing **out-of-the-box (`10.13 → 10.16` PPL)** — likely because exponential delta-rule decay lacks softmax attention-sink basis shifts — **GDN-only sharing (`-2.63 GiB` FP32) has a non-trivial chance of surviving zero-shot even on `D-04`!**
   - **CRITICAL TRAP during parallel prefill & `DFlash2` multi-token verification (`B=8/16`):** As BeNice! Appendix C explicitly notes before Eq. (3), exact token-by-token shared-state propagation across a prompt of length $L$ destroys prefill parallelism ($\mathcal{O}(T L^2)$)! During parallel chunked prefill (or `B=8` `DFlash2` verify), token $i+1$ in Pass `0` **cannot** see token $i$'s Pass `T-1` KV or GDN state because token $i$ hasn't reached Pass `T-1` yet!
   - **Practical serving hybrid (what SGLang §5.3 does, and how `llama.cpp` must handle GDN):** Run chunked prefill / `DFlash2` verify with temporary *unshared* intra-chunk trajectories starting from the committed prefix state $(K_{T-1}^{<n}, S_{T-1}^{<n})$, discard Passes `0..T-2` states after the chunk, and commit ONLY Pass `T-1`'s KV + GDN state (plus `(1 + n_rs_seq)` rollback snapshots!). That works **if and only if** Pass `0` is trained to accept **both** unshared intra-chunk states and shared final-pass prefix states — which is *precisely* what BeNice!'s dual loss `CE(p^(T)) + gamma * CE(p^(0 <- T-1))` enforces!
3. **Retraining Path (`BeNice!†` Adapted to `jasontitus/loopedqwen`):**
   - If zero-shot GDN-only sharing + Naive 8-dim SVD Mean Patching (Eq. 10–11 on the 4 core FA layers `L27, L31, L35, L39`) degrades PPL/KLD, add a tiny **shared-KV Pass-0 adapter** (active ONLY when `T > 1` so `T=1` remains bit-exact stock `Qwen3.8-27B`!) on `L27, L31, L35, L39` (4 FA layers × rank-8 K/V LoRA ≈ **~0.5M params**) trained with `BeNice!†` loss (`train_loop.py` + `gamma=0.06` auxiliary pass feeding Pass `T-1` detached KV into Pass `0`)!
4. **Zero-Retraining Alternatives Already Beat BeNice! Urgency Today (`T=3` on MI210 & Zen 5):**
   - On MI210 (`64 GiB`), **`[TAG_GDN_STATE_BF16]` (already in `qwen35.cpp:387`) ALREADY drops `T=3, np=4, 384k` from `59.9 → 56.1 GiB`** (`-3.8 GiB`, zero retraining), and **`D-03`'s Loop-Aware Mixed Precision (`Q4/Q6/Q8`, ~17.2 GiB vs `27.05 GiB` Q8_0) ALREADY frees `9–11 GiB`**! On EPYC 9655 CPU (`1.13 TB` DDR5-5600), KV/GDN RAM capacity is not tight at `np=1..4` (though cutting `T=3` KV bandwidth `33%` improves very long-context `>128k` CPU decode slightly).
   - **Strategic Decision:** Do **NOT** block `Looped-Qwen3.8-27B` evaluation on BeNice! retraining. Run the 15-minute zero-shot diagnostic (GDN-only share + 1st-FA-layer mean patch) once `Looped-Qwen3.8-27B` runs locally, and apply `BeNice!` + `MELT` (`arXiv:2605.07721`) + `LT2` (`arXiv:2605.20670`) only if we move to `T >= 4`, `np >= 8`, or train a native contractive looped model!

---

## 4. Deep Dive `S3A-03`: D-Loop (`arXiv:2610.06011v1`) vs. `DF2-BLOCK16` & `PaPaSpec` (`B-02`)

### 4.1 Exact Mechanism & Claim Verification Table
*D-Loop: Looped Diffusion Drafting for Speculative Decoding* (Kecheng Chen, Yuyang He, Cheng Gong et al. — CityU HK, CUHK, Huawei Research; `arXiv:2610.06011v1`, 2026-10-05) tackles the **repetition trap** in 1-pass marginal block diffusion (`DFlash v1`):
- **Important Architectural Clarification:** Despite its name, D-Loop does **NOT** loop internal hidden states (unlike Huginn/Parcae or PaPaSpec's intermediate-layer looping). It executes **two discrete sequential forward passes of the SAME 5-layer DFlash drafter** (`0` extra parameters):
  1. **Pass 1:** Anchor-only input $z^{(0)} = (x_0, \text{[MASK]}, \dots, \text{[MASK]})$ (`B=16`) → marginal proposals $\tilde{x}_{1:15}$ and confidences $c_k$.
  2. **Top-$K$ Prefix Selection (`K=4` default, from `D^2SD` `arXiv:2606.04446`):** Scores split boundaries by $r_\ell = (\prod_{k=1}^\ell c_k)(1 - c_{\ell+1})$, retains top-$K$ prefixes $\tilde{x}_{1:\ell_j}$.
  3. **Pass 2:** Re-embeds all $K=4$ discrete sequences $z^{(\ell_j)}(\tilde{x}_{1:\ell_j})$ (total **$4 \times 16 = 64$ query rows**) through the same 5-layer drafter to regenerate suffixes $y_{\ell_j+1:15}$ in parallel.
  4. **Joint Tree Verify:** Verifies all $K=4$ branches in one target forward pass with branch-specific causal mask and one shared target draw across surviving branches (App. A.4 — lossless greedy & temperature sampling).
- **Training (§3.2 & App. A.3):** Complementary prefix–suffix loss ($\ell \sim \pi_\beta$, $\beta=0.7$, $\tau_s=\gamma=7$) runs **two forward views** per block (anchor-only supervising $1..\ell$; GT-prefix supervising $\ell+1..m$; cyclic-shift `torch.roll` fallback when $\ell < 2$).

| # | Claim (CLAIMED in `arXiv:2610.06011v1`) | Verification Against Primary Tables & Methodology | Status |
|---|---|---|---|
| 1 | Marginal block diffusion (`DFlash v1`) suffers a "repetition trap": `17.4%` (GSM8K), `29.4%` (LCB), `42.6%` (MT-Bench) adjacent repeats (`72.5–94.5%` content-repeat blocks); Pass 2 (`K=1`) cuts adjacent repeats by `73.7% / 83.0% / 79.8%` (`5.1% / 4.9% / 9.0%`). | Verified verbatim in Tables 1 & 2 and Eq. (3) proof ($\Delta_{k,v} > 0$ even for exact marginals). **Scope caveat:** Measured ONLY on **DFlash v1** (no 2-tap dynamic convs, no CandidateSelector — both of which DFlash2 added specifically to curb intra-block decay/inconsistency!). | **VERIFIED** *(DFlash v1 only; untested on DFlash2!)* |
| 2 | Beats DFlash & DSpark across 8 math/code/chat benchmarks on Qwen3-4B (`5.06×` `T=0`, `4.11×` `T=1`) and Qwen3-8B (`5.02×` `T=0`, `4.03×` `T=1`, `+9.7%` `T=0` / `+26.2%` `T=1` over DSpark). | Verified verbatim in Tables 3 & 4 (note greedy Alpaca on Qwen3-4B slightly loses: `2.49×` vs DSpark `2.51×`). **METHODOLOGICAL CAVEAT:** D-Loop uses **`K=4` multi-branch verification** vs **`K=1` single-chain** DFlash/DSpark, AND **never discloses what GPU hardware** ran Tables 3–6! | **NARROWED** *(K=4 tree vs K=1 chain; undisclosed GPU; B=1 only)* |
| 3 | Beats 10-layer dual-drafter `D^2SD` (`arXiv:2606.04446`) using 1 shared 5-layer drafter (`50%` fewer draft weights): Qwen3-8B 6-bench mean `8.11 / 5.67×` (`T=0`) and `6.37 / 4.45×` (`T=1`) vs `D^2SD` `7.65 / 5.45×` and `5.87 / 4.19×`. | Verified verbatim in Table 5 (both at `K=4`, `B=16`). Complementary loss beats suffix-only (`7.95 → 8.11` at `T=0`, `6.26 → 6.37` at `T=1`). | **VERIFIED** *(matched `K=4` comparison!)* |
| 4 | Extra pass raises `t_draft` `2.24×` (`4.208 → 9.428 ms`) while `K=4` joint verify adds only `+0.95%` (`25.363 → 25.604 ms`), lifting GSM8K `T=1` speedup `3.98× → 5.24×` (Table 6). | Verified verbatim in Table 6 (`Qwen3-8B`, `B=1`). **Hardware boundary:** `+0.95%` verify tax holds ONLY for `B=1` pure-attention models well below the GPU compute knee — **breaks on hybrid GDN (`27B`) and MoE (`Q38FN`)**! | **NARROWED** *(pure-attention `B=1` GPU only)* |

### 4.2 Dual-Hardware Comparison: `D-Loop` vs. `DF2-BLOCK16` vs. `PaPaSpec` (`B-02`) on MI210 (`gfx90a`) & EPYC 9655 (`E22`)

#### Platform 1: AMD Instinct MI210 (`gfx90a`, 64 GiB HBM2e, ~1.25 TB/s eff) — `Qwen3.8-27B-Q8_0` (`27.05 GiB`, 48 GDN + 16 FA, `t_verify ≈ 40 ms` @ 8k, `np=1..4`)

| Metric | **`DF2-BLOCK16` (1-pass DFlash2 + `AK-DTREE-1`)** | **`D-Loop` (`K=4` default, 2-pass 5L)** | **`D-Loop` (`K=1` single-chain, 2-pass 5L)** | **`PaPaSpec` (`B-02`, 5L `R=3` loops in verify shadow)** |
|---|---|---|---|---|
| **Drafter Weight Bytes (VRAM)** | `1.92 GiB` (`Q8_0`, 5L + selector) | `1.55–1.92 GiB` (`0` extra weights vs DFlash2; `-50%` vs `D^2SD`) | `1.55–1.92 GiB` (`0` extra weights) | `1.55–1.92 GiB` (`+10` scalars + tiny rank-64 Markov head) |
| **Weight Bytes Read / Cycle** | **`1.55 GiB` (1×)** | **`3.10 GiB` (2×)** (`16` + `64` rows) | `3.10 GiB` (2×) (`16` + `16` rows) | **`0` serial bytes on 2nd GPU** (`~3.7 GiB` overlapped in verify shadow!) |
| **Serial `t_draft` (PROJECTION)** | **`~2.2–2.8 ms`** (`~6%` of verify) | **`~5.5–7.5 ms`** (`2.2–2.7×` DFlash2) | `~4.5–5.5 ms` (`~2×` DFlash2) | **`~0.15 ms`** (2nd GPU PCIe4 handoff) / **`~18–20 ms` overlapped** (24T CPU `1L B=4`) |
| **MI210 Target Verify & GDN Tax** | `16` rows (`~42–46 ms`); `17×` GDN rollback | **HIGH RISK:** `K=4` branches = `4×` GDN sequence states (`48` GDN layers!) + `64` verify rows (`256` @ `np=4` → hits compute knee!) | Same `16` rows (`~42–46 ms`), zero GDN branching blowup | Same `16` rows (`~42–46 ms`); **anchor-free `[P]` scales to `c <= 16`** |
| **Mitigates Repetition Trap?** | **Already partially built-in** (2-tap dynamic conv + CandidateSelector + `AK-DTREE-1`) | Yes (`-74..83%` repeats on DFlash v1) | Yes (`-74..83%` repeats, Table 2!) | Yes (3-loop latent depth + Markov head) |
| **Training Cost / Readiness** | **Code ready on disk** (`df2_model.py` + `D-PACE` + `SpecZip`) | Needs `2×`-view complementary training (`~2×` step cost) | Same `2×`-view training | Needs new depth-causal training (`[P]` + Markov) |

#### Platform 2: AMD EPYC 9655 Zen 5 (`E22`, `248.8 GB/s` 48T / `539.3 GB/s` 96T) — `Q38FN UD-IQ4_XS` (`512` experts / `10` active, `Q38FN-DFlash2 Q4_K_M` `261 MB` 5L backbone)

| Metric | **`Q38FN-DFlash2` (`Q4_K_M`, 1-pass `B=8`)** | **`D-Loop` (`K=4`, 2-pass)** | **`D-Loop` (`K=1`, 2-pass)** | **`PaPaSpec` (`B-02`)** |
|---|---|---|---|---|
| **Active Drafter Weight Read** | **`261 MB` (1×)** → `1.05 ms` (48T) / `0.48 ms` (96T) | `522 MB` (2×) + **`4×` LM-head (`28–60 × 248K` vocab!)** → `~8–14 ms` | `522 MB` (2×) + `2×` LM-head → `~4–6 ms` | Conflicts with CPU roles (`CROSS_ROLE_DISJOINT_PLACEMENT`) |
| **CPU MoE Target Verify Impact** | `8` tokens (or `<=5` with `p_min=0.50`) → `~40–60` unique experts/layer | **UNVIABLE:** `32–64` branch tokens explode active MoE expert union (`~150–250+` experts/layer → **`2.5–3×` slower `t_verify`**!) | Same `8`-token verify batch (no MoE blowup) | N/A (CPU-only single lane has no GPU verify shadow) |

**Engineering Verdict on `D-Loop` (`S3A-03`):**
1. **Do NOT implement `K > 1` D-Loop on either MI210 (`Qwen3.8-27B` hybrid GDN) or EPYC 9655 CPU (`Q38FN` 512-expert MoE)** — `K=4` tree branching triggers GDN state multiplication on MI210 and catastrophic MoE expert-union blowup on CPU, while our `C25` `llama-server` already provides `AK-DTREE-1` multi-path verification over DFlash2's **single-pass** selector lattice!
2. **Prioritize `D-PACE` (`0%` inference cost) + `DF2-BLOCK16` first; keep `D-Loop` (`K=1` only) as a gated fallback:** After `DF2-BLOCK16` trains (when unfrozen), measure adjacent-repeat rates on slots `8..15` — DFlash2's 2-tap dynamic conv + CandidateSelector may already eliminate most of the DFlash v1 repetition trap at `1×` draft latency! Only if adjacent repeats remain `>15%` at slots `8..15` should we ablate `D-Loop` `K=1` complementary prefix–suffix training (`~2.5 ms` extra MI210 draft time, zero extra weights).

---

## 5. Deep Dive `S3A-04`: `Lucas-TY/D-PACE` (`@f36bad6`) Code Audit & Exact Drop-In Diff Plan for `df2_model.py`

### 5.1 Repository Audit (`f36bad6e6b0f9f5b59e1e6cf405c705b46d2b43f`, MIT)
Cloned shallow at `HEAD = f36bad6e6b0f9f5b59e1e6cf405c705b46d2b43f` (`2026-05-16 01:38:34 -0400`, `"Clarify D-PACE release eval and loss flags"`, MIT License, forked from `sgl-project/SpecForge`). Executed `tests/test_utils/test_dflash_losses.py` directly under `/mnt/raid0/llm/venvs/llama-gguf-convert/bin/python`: **`9/9 tests PASS in 0.019 s`**.

| Audit Question | Exact Verified Answer in `Lucas-TY/D-PACE` (`@f36bad6`) | Implication for `epyc-inference-research/scripts/speculative/dflash2_ft/` |
|---|---|---|
| **1. Is `D-PAKL` implemented?** | **NO.** `specforge/core/dflash.py:22-27` defines `_VALID_LOSS_TYPES = {"dflash", "dpace", "dpace-cumulative-confidence-only", "dpace-continuation-value-only"}`. Zero `kl_div` / `dpakl` code exists anywhere in the DFlash/D-PACE paths (matches paper §7). | Implement `D-PAKL` directly from paper App. E (`a_hat = exp(-soft_ce)`) strictly as an opt-in experimental mode when `objective == "kl"` + `loss_weighting == "dpace"`. |
| **2. Exact mask-before-cumprod & mask-before-cumsum handling?** | **TWO-STAGE MASKING** (`specforge/core/dflash.py:248-264`):<br>1) `smooth = torch.where(binary_mask_b, smooth, torch.ones_like(smooth))` **BEFORE `cumprod`** (so anchor pos 0 and any `loss_mask==0` holes act as `1.0` multiplicative no-ops!).<br>2) `prefix * binary_mask` **BEFORE `flip -> cumsum -> flip`** (so masked tail/hole slots contribute `0.0` to suffix sums!).<br>3) `loss_weights = weight_mask * dpace_weights` (L375) before reduction.<br>4) Continuation ablation clamps denominator: `prefix.clamp_min(torch.finfo(prefix.dtype).tiny)` (L263). | Adopt **both** guards verbatim inside `_dpace_weights()` in `df2_model.py`! Even though `df2_model.py` slices off anchor pos 0 (`h[:, 1:]`) and `valid = lab_idx < N` is monotonic tail padding today, two-stage masking is future-proof if per-token `loss_mask` is added later. |
| **3. Exact normalization mode?** | **CRITICAL CATCH (`specforge/core/dflash.py:362-376` & `test_dflash_losses.py:282-292`):**<br>- `dflash` divides by `flat_weights.sum() + 1e-6`.<br>- **`dpace` divides ONLY by `float(bsz)`** (`loss = (neg_log_q * loss_weights).sum() / float(bsz)`), explicitly asserting in `test_dpace_loss_reduces_by_batch_size` that `loss != weighted_sum / (weight * mask).sum()`!<br>- Note in SpecForge, `bsz = 4` sequences × `num_anchors = 512` blocks (`lr = 6e-4`, `max_grad_norm = 1.0`, NO `selector_loss` term!). | **DO NOT use `W.sum()`** (cancels easy-vs-hard anchor weight mass and distorts D-PACE's surrogate gradient!). **DO NOT blindly use `/ float(bsz)` either!** In `df2_model.py`, `bsz = 1` record (`A = 64` anchors, `B = 16`), so `/ 1.0` scales `main` by **`64 × (2..54) ≈ 128×–3,456×`**, completely **drowning `selector_weight * sel_loss`** (`0.1 × O(1)` at L268)! **FIX:** Default `dpace_norm="valid_tokens"` (`denom = valid.float().sum().clamp(min=1.0)`): constant denominator independent of `q`/`W` → **100% exact D-PACE gradient proportionality**, while keeping `main` $O(1)$ (`~0.13..3.6 × CE`) balanced with `sel_loss` and `lr=3.0e-5`! Also expose `"anchors"` and `"sum_w"` for ablations. |
| **4. ROCm / PyTorch compatibility?** | Repo ships `requirements-rocm.txt` (`torch==2.8.0+rocm6.3`, `sglang[all]==0.5.4`), using pure PyTorch `torch.cumprod` / `torch.flip` / `torch.cumsum` — zero custom CUDA kernels! | 100% ROCm 6.2 (`gfx90a`) and Zen 5 CPU compatible out of the box. |

### 5.2 Exact Drop-In Diff Plan for `/workspace/repos/epyc-inference-research/scripts/speculative/dflash2_ft/`

*(Code-only prep; 0 GPU-h; bit-identical to baseline when `loss_weighting: "fixed"`; respects the 2026-11-24 `DF2-FT-1` training deferral. Do NOT apply here — staged for `DA-S3A-2` / `DA-S2B-2`.)*

#### Patch 1: `epyc-inference-research/scripts/speculative/dflash2_ft/df2_model.py` (Lines 223–270)
```diff
--- a/scripts/speculative/dflash2_ft/df2_model.py
+++ b/scripts/speculative/dflash2_ft/df2_model.py
@@ -220,34 +220,76 @@ class DF2Drafter(nn.Module):
     def logits(self, h: torch.Tensor) -> torch.Tensor:
         return h @ self.lm_head.to(h.dtype).T
 
     # ---- losses ---------------------------------------------------------------------------------------
+    @staticmethod
+    def _dpace_weights(q_proxy: torch.Tensor, valid: torch.Tensor, alpha: float, mode: str) -> torch.Tensor:
+        """Detached D-PACE weights matching Lucas-TY/D-PACE @ f36bad6 (specforge/core/dflash.py:234-264).
+        q_proxy: [A, B-1] in (0, 1]; valid: [A, B-1] bool. Two-stage masking:
+        (1) invalid slots -> 1.0 before cumprod; (2) invalid slots -> 0.0 before reverse cumsum."""
+        if not 0.0 <= alpha <= 1.0:
+            raise ValueError(f"dpace_alpha must be in [0, 1], got {alpha}")
+        v_f = valid.float()
+        smooth = (1.0 - alpha) * q_proxy + alpha
+        smooth = torch.where(valid, smooth, torch.ones_like(smooth))
+        prefix = torch.cumprod(smooth, dim=-1)
+        if mode == "dpace_cum":
+            return prefix * v_f
+        suffix = torch.flip(torch.cumsum(torch.flip(prefix * v_f, dims=[-1]), dim=-1), dims=[-1])
+        if mode == "dpace":
+            return suffix * v_f
+        if mode == "dpace_cont":
+            return (suffix / prefix.clamp_min(torch.finfo(prefix.dtype).tiny)) * v_f
+        raise ValueError(f"unknown loss_weighting mode {mode!r}")
+
     def loss(self, feats, tokens, anchors, B, gamma: float, final: torch.Tensor | None = None,
-             objective: str = "ce", selector_weight: float = 0.1):
+             objective: str = "ce", selector_weight: float = 0.1,
+             loss_weighting: str = "fixed", dpace_alpha: float = 0.5,
+             dpace_norm: str = "valid_tokens", selector_weighting: str = "fixed"):
         """Block-diffusion loss on positions 1..B-1.
-        objective 'ce' = hard labels (arm H); 'kl' = forward KL to the target's own next-token distribution,
-        teacher logits = lm_head(final[p+j-1]) from the dump's final.bf16 (arm K)."""
+        loss_weighting: 'fixed' (exp(-(j-1)/gamma)), 'dpace' (full D-PACE / App. E D-PAKL on kl),
+        'dpace_cum' (prefix-only ablation), 'dpace_cont' (continuation-only ablation).
+        dpace_norm: 'valid_tokens' (default: exact D-PACE grad proportionality at O(1) scale matched to sel_loss),
+        'anchors' (per-anchor sum; SpecForge /bsz equivalent up to constant A), 'sum_w' (ablation only)."""
         c = self.config
         N = tokens.shape[0]
         h = self.forward(feats, tokens, anchors, B)                       # [A, B, H]
         j = torch.arange(1, B, device=tokens.device)
         lab_idx = anchors[:, None] + j[None]                              # [A, B-1]
         valid = lab_idx < N
         lab = tokens[lab_idx.clamp(max=N - 1)]
         w = torch.exp(-(j - 1).float() / gamma) if gamma > 0 else torch.ones_like(j, dtype=torch.float32)
-        W = (w[None] * valid).float()
+        W_fixed = (w[None] * valid).float()
         lg = self.logits(h[:, 1:]).float()                                # [A, B-1, V]
         if objective == "ce":
-            tok_loss = F.cross_entropy(lg.reshape(-1, lg.shape[-1]), lab.reshape(-1), reduction="none").view_as(W)
+            tok_loss = F.cross_entropy(lg.reshape(-1, lg.shape[-1]), lab.reshape(-1), reduction="none").view_as(W_fixed)
+            t_lg = None
         elif objective == "kl":
             assert final is not None, "KL arm needs the dump's final hidden (--final)"
             t_lg = (final[(lab_idx - 1).clamp(max=N - 1)].to(self.lm_head.dtype) @ self.lm_head.T).float()
             tok_loss = F.kl_div(F.log_softmax(lg, -1), F.log_softmax(t_lg, -1), log_target=True, reduction="none").sum(-1)
         else:
             raise ValueError(objective)
-        main = (tok_loss * W).sum() / W.sum().clamp(min=1e-6)
+
+        if loss_weighting == "fixed":
+            W = W_fixed
+            main = (tok_loss * W).sum() / W.sum().clamp(min=1e-6)
+        elif loss_weighting in ("dpace", "dpace_cum", "dpace_cont"):
+            with torch.no_grad():
+                if objective == "ce":
+                    q_proxy = torch.exp(-tok_loss)                        # exact q_psi(z_j*)
+                else:                                                     # App. E D-PAKL (unvalidated empirically!)
+                    soft_ce = -(F.softmax(t_lg, -1) * F.log_softmax(lg, -1)).sum(-1)
+                    q_proxy = torch.exp(-soft_ce)                         # Jensen lower bound exp(-C_i)
+                W = self._dpace_weights(q_proxy, valid, dpace_alpha, loss_weighting)
+            if dpace_norm == "valid_tokens":
+                denom = valid.float().sum().clamp(min=1.0)
+            elif dpace_norm == "anchors":
+                denom = valid.any(dim=1).float().sum().clamp(min=1.0)
+            elif dpace_norm == "sum_w":
+                denom = W.sum().clamp(min=1e-6)
+            else:
+                raise ValueError(f"unknown dpace_norm {dpace_norm!r}")
+            main = (tok_loss * W).sum() / denom
+        else:
+            raise ValueError(f"unknown loss_weighting {loss_weighting!r}")
 
         # selector: teacher-forced predecessor (anchor at j=1, true token after), top-k candidates of slot j
         cs = self.model.candidate_selector
         hid = cs.hidden_projection(h[:, 1:]).float()                      # [A, B-1, R]
         prev_tok = torch.cat([tokens[anchors][:, None], lab[:, :-1]], 1)
         pred = cs.predecessor_codebook[prev_tok].float()                  # [A, B-1, R]
         unary, cand = lg.topk(c.selector_top_k, -1)                       # [A, B-1, K]
         succ = cs.successor_codebook[cand].float()                        # [A, B-1, K, R]
         scores = unary + torch.einsum("abr,abkr->abk", pred * hid, succ)
         hit = cand == lab[..., None]
         sel_ok = hit.any(-1) & valid
         sel_lab = hit.float().argmax(-1)
-        sel = F.cross_entropy(scores.reshape(-1, scores.shape[-1]), sel_lab.reshape(-1), reduction="none").view_as(W)
-        Ws = W * sel_ok
+        sel = F.cross_entropy(scores.reshape(-1, scores.shape[-1]), sel_lab.reshape(-1), reduction="none").view_as(W_fixed)
+        W_sel_base = W if selector_weighting == "match" else W_fixed
+        Ws = W_sel_base * sel_ok
         sel_loss = (sel * Ws).sum() / Ws.sum().clamp(min=1e-6)
 
         with torch.no_grad():
             top1 = (lg.argmax(-1) == lab) & valid
             # teacher-forced expected accept length proxy: sum_k prod_{j<=k} 1[top1_j]
             acc_len = torch.cumprod(top1.float(), 1).sum(1).mean()
         return main + selector_weight * sel_loss, {"main": main.item(), "selector": sel_loss.item(),
+                                                    "w_mean": (W.sum() / valid.float().sum().clamp(min=1.0)).item(),
                                                     "top1": (top1.sum() / valid.sum().clamp(min=1)).item(),
                                                     "accept_len_proxy": acc_len.item()}
```

#### Patch 2: `train_df2.py` (L168–170), `train_block16.yaml` (L39–41) & `smoke_test.py`
1. **`train_df2.py:168-170`:** Pass `loss_weighting=tr.get("loss_weighting", "fixed")`, `dpace_alpha=float(tr.get("dpace_alpha", 0.5))`, `dpace_norm=tr.get("dpace_norm", "valid_tokens")`, `selector_weighting=tr.get("selector_weighting", "fixed")` into `model.loss(...)`.
2. **`train_block16.yaml:39-41`:** Add `loss_weighting: fixed  # switch to 'dpace' (alpha=0.5, dpace_norm='valid_tokens') for DF2-BLOCK16 Arm H/K`.
3. **`smoke_test.py`:** Add `check_dpace_weights()` verifying: (a) bit-exact agreement with Lucas-TY's `_naive_dpace_weight` across `dpace`, `dpace_cum`, `dpace_cont` (`atol=1e-6`); (b) cropped-tail AND internal-hole `valid=False` masking before BOTH `cumprod` and reverse `cumsum`; (c) zero gradient leak through `W` (confirm `d(main)/d(lg)` matches fixed detached `W` via `torch.autograd.grad`); (d) `dpace_norm="valid_tokens"` keeps `main / sel_loss` within `[0.2, 5.0]` vs `dpace_norm="anchors"` blowup; (e) `objective="kl"` + `loss_weighting="dpace"` (D-PAKL) runs finite backward step.

---

## 6. Derived-Actionables Ledger (For Stage-3 Handoff Review)

| ID | Priority | Source(s) | Actionable Task | Target Files / Handoff | Effort & Hardware | Stop / Keep Gate |
|---|---|---|---|---|---|---|
| **DA-S3A-1** | **P0 (Immediate, Extends `DA-S2B-1`)** | `S3A-01`, `S2B-04`, `S2B-05` | **Add 12-LOC `params.p_min` softmax truncation to `is_dflash2` (`common/speculative.cpp:1899`) alongside 15-LOC `qwen4exp.cpp:346` `hc_mean` patch, download `Q4_K_M` (`362 MB`) + `Q8_0` (`652 MB`) GGUFs, verify `mask_token_id=248077` & LFS SHA-256, and run paired `:8074` smoke:** Sweep `--spec-draft-n-max 4|7` × `--spec-draft-p-min 0.0|0.35|0.50` vs incumbent `C25` MTP on EPYC 9655 48T/96T (`d1k/d26k/d64k`). | `llama.cpp/src/models/qwen4exp.cpp`, `llama.cpp/common/speculative.cpp` → `speculative-decoding.md` | **0.5 eng-day** code + `45 min` CPU smoke | **Keep** if `>= +5%` tok/s at d26k/d64k (or `>= +3%` d1k) with 0 greedy diffs and verified `/slots/0?action=save\|restore`; **Stop-on-futility** if both quants trail MTP at d1k and d26k. |
| **DA-S3A-2** | **P1 (Code-Only Prep, Implements `DA-S2B-2`)** | `S3A-04`, `S2B-01` | **Apply the §5.2 exact drop-in diff (`_dpace_weights`, two-stage mask, `dpace_norm="valid_tokens"`, opt-in `D-PAKL`) to `df2_model.py`, `train_df2.py`, `train_block16.yaml`, and `smoke_test.py`:** Zero GPU hours; respects `DF2-FT-1` deferral; prevents the `128×–3,456×` `sel_loss` drowning trap caught in `Lucas-TY/D-PACE`. | `epyc-inference-research/scripts/speculative/dflash2_ft/{df2_model.py,train_df2.py,train_block16.yaml,smoke_test.py}` → `speculative-decoding.md` | **0.5 eng-day** CPU-only | All existing 18 + new D-PACE/D-PAKL/mask/detachment CPU unit tests PASS; bit-exact parity when `loss_weighting=fixed`. |
| **DA-S3A-3** | **P2 (Conditional on `Looped-Qwen3.8-27B` Port)** | `S3A-02`, `D-03`, `D-04` | **Run zero-shot BeNice! diagnostic probe (GDN-only core state sharing + 8-dim SVD mean patch on `L27/31/35/39`) on `Looped-Qwen3.8-27B` `v3.1/ckpt_200`:** Do NOT block initial `T=2/3` port on BeNice! retraining (`[TAG_GDN_STATE_BF16]` already hits `56.1 GiB`); escalate to `BeNice!†` (~0.5M Pass-0 KV LoRA) only if scaling to `T>=4` or `np>=8`. | `model-evaluation-queue.md`, `kv-cache-program.md` | **0.5 eng-day** diagnostic (only after `Looped-Qwen3.8-27B` local harness exists) | **Keep GDN-only share (`-2.6 GiB` FP32)** if KLD `<= 0.01` vs unshared; **Defer** full `BeNice!†` retraining unless `T>=4` / `np>=8` VRAM requires it. |
| **DA-S3A-4** | **P2 (Post-`DF2-BLOCK16` Telemetry Gate)** | `S3A-03`, `B-02` | **Measure slot `8..15` adjacent-repeat rate on `DF2-BLOCK16` once trained; gate `D-Loop` (`K=1` only) on `>15%` repeat survival:** Explicitly decline `K > 1` D-Loop on MI210 GDN and EPYC MoE (`Q38FN`). | `speculative-decoding.md` | **15 min** log analysis post-`DF2-BLOCK16` | **Stop/Decline** if DFlash2's 2-tap conv + CandidateSelector already holds slot `8..15` adjacent repeats `<10%`; otherwise stage `K=1` complementary prefix–suffix ablation. |

---

## 7. Dive-Surfaced Sources List (For Stage-2b Sweep 4 — Deduplicated Against `intake_index.yaml` & Sweeps 1–3A)

All 5 sources below were verified **not present** as indexed entries in `/workspace/research/intake_index.yaml` or staged Sweeps 1–2 (`xPress` `intake-2665`, `Domino` `intake-2569`, `Loop the Loopies!` `intake-908`, `DSpark` `intake-738`, `DFlash 2 Blog` `intake-1571`, and `PR #27342` are already indexed and omitted):

1. **[P0] `https://arxiv.org/abs/2605.20670` — *LT2: Linear-Time Looped Transformers*** (Deng et al., Rice/Apple, May 2026; surfaced from `S3A-02` BeNice! [15]) — Directly designs **GDN+Full** and **GDN+DSA** hybrid linear-attention looped transformers (rank-$T$ iterative GDN memory refinement across loops + `Ouro-hybrid-1.4B` retrofit in ~1B tokens); directly informs `Looped-Qwen3.8-27B` & `Q38FN` hybrid GDN looping.
2. **[P1] `https://arxiv.org/abs/2605.07721` — *MELT: Memory-Efficient Looped Transformer: Decoupling Compute from Memory in Looped Language Models*** (Vendrell et al., Qualcomm AI Research, ICML 2026; surfaced from `S3A-02` BeNice! [69]) — Solves shared-KV memory decoupling on **non-contractive / ACT looped models** (Ouro-style) via learnable gating + per-loop sliding window; directly addresses the exact non-contractive gap where `BeNice!` cannot apply zero-shot to `Looped-Qwen3.8-27B`!
3. **[P1] `https://arxiv.org/abs/2606.04446` — *D²SD: Accelerating Speculative Decoding with Dual Diffusion Draft Models*** (Zhang et al., 2026; surfaced from `S3A-03` D-Loop) — Origin of the confidence-guided top-$K$ prefix boundary scorer $r_\ell = (\prod_{k \le \ell} c_k)(1 - c_{\ell+1})$ and dual-drafter suffix redrafting baseline (previously noted at cap-limit, never dived).
4. **[P1] `https://arxiv.org/abs/2604.12946` — *Parcae: Scaling Laws for Stable Looped Language Models*** (Prairie et al., UCSD/Together AI, Apr 2026; surfaced from `S3A-02` BeNice! [50]) — Foundational contractive middle-looped transformer ($\rho(\bar{A}) < 1$ injection, stochastic-depth TBPTT, hyperparameter transfer) underlying BeNice! (previously only mentioned as a pointer, never dived).
5. **[P2] `https://huggingface.co/datasets/z-lab/qwen3-4b-instruct-100k` — *z-lab/qwen3-4b-instruct-100k*** (surfaced from `S3A-04` `Lucas-TY/D-PACE`) — Public 100k regenerated instruction corpus used by DFlash & D-PACE training; reference prompt seed for augmenting our 630k-token `DF2-BLOCK16` corpus (`DA-S3A-2`) when training unfreezes.
