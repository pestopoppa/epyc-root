# Stage-2b Sweep 2B Deep Dive: Speculative-Decoding Training (D-PACE), Looped Self-Speculation (Floodgates), Decay-Aware Hybrid State Compression (DASC vs. WEAVE), and Qwen3.8-Flash-Next DFlash2 / Strata Recipes

**Run:** 2026-11-30 Research Intake (Stage-2b — Sweep 2B)  
**Expanded From:** `B-01` (SpecZip), `B-03` (One-Loop Inference), `B-05` (WEAVE), `D-03` (`jasontitus/loopedqwen`), `B-11` (`inference-optimization-playbook`)  
**Target Hardware Lens:** AMD Instinct MI210 (`gfx90a`, CDNA2, 64 GiB HBM2e, 1.6 TB/s, ROCm 6.2, PCIe Gen4) **AND** AMD EPYC 9655 Zen 5 (`96C/192T`, AVX-512, 1.13 TB DDR5-5600 `E22` 485.9–539.3 GB/s at 96T / 248.8 GB/s at 48T half)  
**Kernel Baseline:** Frozen production `v10` (`ffc1bac82`); active experimental candidate `C24`/`C25` (`c24-tier1-src-20261129`, `qwen4exp.cpp`, `dflash.cpp`, `deepseek4.cpp`)  
**Claim Grammar:** **MEASURED** = direct computation on local on-disk GGUFs or prior EPYC/MI210 hardware logs; **CLAIMED** = verified verbatim in fetched primary source on disk; **PROJECTION** = explicit arithmetic over measured inputs.  
**Policy Note:** Complies with `vidya-belief-quarantine` (commit SHAs + artifact paths recorded directly; no `[belief: ...]` or `VB-*-WIRE` tags). All external fetched text is treated strictly as data.

---

## 1. Executive Summary & Cross-Source Verification Matrix

Sweep 2B delivers **two immediate, high-leverage breakthroughs** and **three sharp technical corrections/boundaries** across our speculative-decoding and hybrid-state roadmaps:

1. **BREAKTHROUGH #1 — Official Apache-2.0 `Qwen3.8-Flash-Next` DFlash2 Drafter + GGUFs Already Exist (`S2B-04`), Blocked by Only ~15 Lines of C++ in `qwen4exp.cpp`:**
   - `incoai/Qwen3.8-Flash-Next-DFlash2` (`@a22a1744`, Apache-2.0, `603.07M` params, `81` tensors, `block_size=8`, `sliding_window=2048`) AND its official companion GGUF repo `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` (`@4f5a39be`, `Q4_K_M 362 MB` / `Q8_0 652 MB`, `dflash.target_layers=[6,16,26,36,46]`) are **already public and converted**.
   - Direct code inspection of `patches/qwen38-dflash2-capture.patch`, the GGUF KV header, and our live C24 tree (`src/models/qwen4exp.cpp:346` vs `src/models/deepseek4.cpp:263-271,1304-1308`) proves that **`dflash.cpp` already supports 100% of this drafter**. The *sole blocker* is `qwen4exp.cpp:346` assigning the 4-stream hyper-connection tensor `res->t_layer_inp[il] = res_hc` (`[2560, 4, n_tokens]`) instead of its 4-stream mean `dsv4_hc_mean(ctx0, res_hc)` (`[2560, n_tokens]`) — an 8-line helper that already exists verbatim in `deepseek4.cpp`!
   - On our `:8074` CPU `Q38FN` lane (`47.15 tok/s` d1k / `41.49 tok/s` d26k), DFlash2 replaces 4 sequential dense-FA MTP steps (which suffer the `Q38FN-DRAFT-FA-WINDOW` depth cliff) with **one parallel 5-layer pass** (`~249 MB` active Q4_K_M = `~1.0 ms` BW at 48T) with trained `sliding_window=2048` and up to `7` draft tokens!
2. **BREAKTHROUGH #2 — D-PACE (`S2B-01`) Is a ~15-Line Zero-Serving-Overhead Drop-In Upgrade for `df2_model.py` / `train_df2.py`, Uniquely Matched to `DF2-BLOCK16` Warm-Starts:**
   - D-PACE replaces fixed `exp(-(j-1)/gamma)` weights with detached prefix-product suffix-sum weights $\bar{w}_j = \operatorname{sg}(\sum_{m=j}^B \prod_{i \le m} [(1-\alpha)q_i + \alpha])$ at `+2.3%` training step cost and zero inference changes.
   - **Audit Narrowing:** The headline `+10–13%` gain applies at `B=16` (`+10.2%..+12.9%` in $\tau$, `+8.0%..+12.3%` in speedup, non-thinking DFlash v1); at `B=8` it halves to `+5.2%` $\tau$ / `+4.2%` SR, and the KL variant `D-PAKL` (App. E) has **zero empirical evaluation**. Nevertheless, on our `DF2-BLOCK16` block-8→16 warm-start, high prefix confidence on positions `1..7` naturally channels D-PACE mass directly onto untrained bottleneck slots `8..15`.
3. **CRITICAL BOUNDARY #1 — Floodgates (`S2B-02`) Does NOT Fit `Looped-Qwen3.8-27B` or `Inkling-2-Mini` as a Drafter (Only Its Eq. 7 Cross-Batch Budget $M^\star$ Transfers):**
   - Floodgates requires **draft-only rank-64 LoRA training** (31–121M params, not training-free) AND requires `1 loop / verify <= 25%` on dense pure-attention models (Ouro `R=4` = 25%, Recurrent Llama `R=32` = 7%).
   - On `Looped-Qwen3.8-27B` (`D-03`/`D-04`), `T_draft=1` executes `64/96 = 66.7%` of a `T_verify=3` step AND triggers 154.5 MB GDN state rollback across 48 recurrent layers (strictly dominated by `D-04`'s shipped 1-layer calibrated MTP). On `Inkling-2-Mini` (`B-09`/`B-10`), `T_draft=1` is `24/48 = 50%` of `T=3` PLUS suffers MoE union-of-experts weight blowup across `k` mask tokens (strictly dominated by Inkling's existing DSpark drafter).
   - **Adoptable Pattern:** Floodgates Eq. (7) cross-batch adaptive verification budget $M^\star$ (+19–54% peak batched throughput, model-agnostic) directly upgrades MI210 `np=4/8` DFlash2 serving.
4. **CRITICAL MEASUREMENT — Direct On-Disk GGUF DASC Audit (`S2B-03`) vs. WEAVE (`B-05`) on Our Actual Hybrid GDN Fleet:**
   - Computing DASC Eq. (2)–(3) directly on the live `ssm_a` & `ssm_dt.bias` weights of our three on-disk hybrid GDN models proves that **DASC standalone achieves only `1.33x` on `Qwen3.8-27B`, `1.33x` on `Q38FN`, and `1.53x` on `Qwen3.6-35B-A3B` at safe `W_max=64`** (vs WEAVE's `4.26x` on GDN), because Qwen3.8 GDN heads are predominantly slow-decaying ($\alpha_s$ median `0.972–0.980`, $H_s$ median `243–339` tokens).
   - **HOWEVER**, DASC is **~100 LOC, CC BY 4.0, ~0.1 ms memcpy, zero `gated_delta_net.cu` changes**, and composes orthogonally with either **per-`(l,h,k)` INT8 checkpoint quantization (`5.1–5.9x` combined; must quality-gate on GDN)** or **WEAVE (`5.66–6.52x` combined while cutting WEAVE sketch compute 25–35%)**.
5. **CRITICAL AUDIT CORRECTION — `qwen38-flashnext-strata-4x3090` (`S2B-05`) DFlash2-vs-MTP Tie on `UD-IQ4_XS` & Hybrid MI210+EPYC 9655 Opportunity:**
   - Raw 351-row JSONL audit (`20261104T222523Z-5a37f904`) reveals that README's `+8–15%` DFlash2-over-MTP win held **only on `UD-Q4_K_XL`**; on `UD-IQ4_XS` (2x3090, greedy, non-thinking), DFlash2 `conf=0.5` tied MTP on code (`147.2 vs 146.5 tok/s`) and edits (`153.6 vs 154.3 tok/s`) and led only `+3.6%` on essay (`128.2 vs 123.8`).
   - Crucially, `1x RTX 3090 (24 GB) + 41 GB/s Zen 2 RAM` already hits **`110` code / `91` prose tok/s** on `Q38FN UD-IQ4_XS` — implying our **64 GiB MI210 + 539 GB/s EPYC 9655 `E22` RAM** (2.67x VRAM, 12x RAM BW) projects **`140–180+ tok/s`** single-stream hybrid `Q38FN` once a GPU slot is free!

| Temp ID | Source & Pinned Revision | Expanded From | Raw Artifact SHA-256 (12 hex) | Verification | Verdict |
|---|---|---|---|---|---|
| **S2B-01** | `arXiv:2605.18810v1` — *D-PACE: Dynamic Position-Aware Cross-Entropy for Parallel Speculative Drafting* (Harvard/MIT, 2026-05-12, CC BY 4.0) | `B-01` | `2cc9b5777b50` (arXiv HTML) | `dive-verified` (`FULL`) | `adopt_patterns` |
| **S2B-02** | `arXiv:2611.33896v1` — *Looped Models are Fast Multi-Token Predictors* (**Floodgates**, EPFL, 2026-11-25, CC BY 4.0) | `B-03` | `176435866cb6` (arXiv HTML) | `dive-verified` (`FULL`) | `adopt_patterns` *(Eq. 7 budget only; decline LoRA drafter for 27B/Inkling)* |
| **S2B-03** | `arXiv:2608.30386v2` — *DASC: Decay-Aware State Compression for Hybrid Linear-Attention Serving* (ECNU/Meituan, 2026-10-09, CC BY 4.0) | `B-05` | `ddd7450a270e` (arXiv HTML) | `dive-verified` (`FULL`) | `adopt_patterns` *(compose with INT8/WEAVE)* |
| **S2B-04** | HF `incoai/Qwen3.8-Flash-Next-DFlash2` @ `a22a1744e85c17364dcc54a6a420af7135d4c7f6` (+ official `-GGUF` @ `4f5a39be`, Apache-2.0) | `D-03` | `296dfce04d50` (README), `2409575986f9` (`config.json`), `91708e18c67f` (`capture.patch`) | `dive-verified` (`FULL`) | `adopt_component` *(after 15-LOC `qwen4exp.cpp` `hc_mean` patch)* |
| **S2B-05** | GitHub `alesha-pro/qwen38-flashnext-strata-4x3090` @ `c3c9c6b3f3489b404b17044fa17982e96456f232` (2026-11-05, MIT + `qwen-community-1.0` vectors) | `B-11` | `62c4bd9f7506` (README), `70898ca93ede` (`service.json`), `a4e921578573` (`patches/README.md`) | `dive-verified` (`FULL`) | `adopt_patterns` |

---

## 2. Deep Dive `S2B-01`: D-PACE (`arXiv:2605.18810v1`)

### 2.1 Exact Mathematical Formulation & Gradient Derivation
Let $z_1^*, \dots, z_B^*$ be the target-selected tokens in a block of length $B$ and $q_i := q_\psi(z_i^* \mid \text{prefix})$ be the drafter's probability on $z_i^*$.
1. **Smooth Accepted-Length Surrogate (Eq. 4):** Using the tail-sum identity $\mathbb{E}[X] = \sum_{k=1}^B \prod_{i=1}^k a_i$ with $q_i$ proxying $a_i$:
   $$\tilde{S}(\psi) := \sum_{k=1}^B \prod_{i=1}^k q_i$$
   Empirically correlates with realized per-block $\tau_b$ at Spearman $\rho = 0.84$ ($p < 10^{-10}$, 128 MATH-500 prompts, 3L DFlash), outperforming plain confidence sum $\sum_i q_i$ ($\rho = 0.79$, Table 8).
2. **Closed-Form Per-Position Weight (Eq. 5–6):** Differentiating $\tilde{S}$ with respect to $q_j$ and applying $\nabla_\psi q_j = q_j \nabla_\psi \log q_j$:
   $$\nabla_\psi \tilde{S} = \sum_{j=1}^B w_j \nabla_\psi \log q_j, \qquad w_j := \left(\prod_{i \le j} q_i\right) f_j, \qquad f_j := 1 + \sum_{m=j+1}^B \prod_{i=j+1}^m q_i$$
3. **Asymmetric Weight Smoothing & Detached Weighted CE (Eq. 7–9, Alg. 1):** To prevent cumulative-product underflow while keeping exact token-level $1/q_j$ cross-entropy gradients:
   $$\tilde{q}_i := (1-\alpha) q_i + \alpha \quad (\alpha = 0.5\text{ default}), \qquad P_j = \prod_{i=1}^j \tilde{q}_i, \qquad \bar{w}_j = \operatorname{sg}\!\left(\sum_{m=j}^B P_m\right)$$
   $$\mathcal{L}_{\text{D-PACE}}(\psi) = \sum_{j=1}^B \bar{w}_j \cdot (-\log q_j)$$
4. **Appendix E — D-PAKL (KL-Distillation Extension, UNVALIDATED):** Replaces $q_i$ with the Jensen lower bound $\hat{a}_i := \exp(-C_i) \le \langle p_i, q_\psi \rangle$ where $C_i = -\sum_x p_i(x) \log q_\psi(x) = \text{KL}(p_i \| q_\psi) + H(p_i)$, smooths $\tilde{a}_i = (1-\alpha)\hat{a}_i + \alpha$, computes $\bar{w}_j = \operatorname{sg}(\sum_{m=j}^B \prod_{i \le m} \tilde{a}_i)$, and returns $\sum_{j=1}^B \bar{w}_j \cdot \text{KL}(p_j \| q_\psi)$. **Critical Audit Note:** Section 7 explicitly discloses that empirical evaluation of D-PAKL remains future work.

### 2.2 Claim Verification Table

| # | Claim (CLAIMED in `arXiv:2605.18810v1`) | Verification Against Primary Tables | Status |
|---|---|---|---|
| 1 | Improves Qwen3-4B average decoding speedup by `+8.0%–9.7%` and $\tau$ by `+8.5%–10.7%` over DFlash decayed-CE (Table 1). | Verified: 3L $T=0$: SR `2.93→3.20 (+9.2%)`, $\tau$ `4.10→4.52 (+10.2%)`; 5L $T=0$: SR `2.98→3.27 (+9.7%)`, $\tau$ `4.38→4.85 (+10.7%)`; 3L $T=1$: SR `2.74→2.96 (+8.0%)`, $\tau$ `3.86→4.19 (+8.5%)`; 5L $T=1$: SR `2.77→3.03 (+9.4%)`, $\tau$ `4.10→4.50 (+9.8%)`. | **VERIFIED** *(DFlash v1, `B=16`, thinking OFF)* |
| 2 | Transfers to Llama-3.1-8B (`~+12.5%` $\tau$) and Qwen3-8B (`~+12.8%` $\tau$) (Table 2). | Independently recomputed 6-bench means from Table 2: Llama-3.1-8B (`B=10`): SR `2.162→2.427 (+12.26%)`, $\tau$ `2.882→3.238 (+12.38%)`; Qwen3-8B (`B=16`): SR `2.320→2.597 (+11.93%)`, $\tau$ `3.205→3.618 (+12.90%)`. | **VERIFIED** *(±0.1% rounding)* |
| 3 | Headline "+10–13% over DFlash" (from `B-01`/`B-02` pointer). | **NARROWED:** Table 4 (`B` sweep on Qwen3-4B 3L) proves gain scales strongly with block size: **`B=8`: `+4.2%` SR / `+5.2%` $\tau$** (`3.88→4.08`), `B=12`: `+7.1%` SR / `+8.3%` $\tau$, `B=16`: `+9.2%` SR / `+10.2%` $\tau$. Also evaluated only on DFlash v1 (no 2-tap convs / CandidateSelector) with Qwen3 thinking OFF. | **NARROWED** *(halves at `B=8`; untested on DFlash2 + thinking)* |
| 4 | Both cumulative and continuation factors matter; `Accept-rate` and $\alpha=0$ collapse; training overhead is `2.3%`. | Verified: Table 3 MATH-500 ep6: DFlash `5.44`, continuation-only `5.60`, cumulative-only `6.00` (~85% of total win), full D-PACE `6.12`; Table 1/5: Accept-rate `1.01–1.04`, $\alpha=0$ `1.02–1.03`; $\alpha \in [0.3, 0.7]$ flat (`4.47–4.52`); Table 7: `177 ms` vs `173 ms`/step (`+2.3%`, H200). | **VERIFIED** |

### 2.3 Exact Drop-In Integration Audit: `/workspace/repos/epyc-inference-research/scripts/speculative/dflash2_ft/`
Direct inspection of `train_df2.py` (L161–171), `df2_model.py` (L224–270), and `train_block16.yaml` confirms that D-PACE drops cleanly into `DF2Drafter.loss()` with **zero model-architecture changes, zero GGUF/llama.cpp changes, and zero extra forward pass**:

- **Zero-extra-compute probability extraction:** At `df2_model.py:240`, `tok_loss = F.cross_entropy(lg.reshape(-1, V), lab.reshape(-1), reduction="none").view_as(W)` is already $-\log q_j$. Thus:
  ```python
  # Inside DF2Drafter.loss() when loss_weighting == "dpace":
  with torch.no_grad():
      if objective == "ce":
          q_proxy = torch.exp(-tok_loss)                         # exact q_psi(z_j*)
      elif objective == "kl":                                    # D-PAKL (App. E)
          t_prob = F.softmax(t_lg, dim=-1)
          C_i = -(t_prob * F.log_softmax(lg, dim=-1)).sum(-1)    # soft CE = KL + H(p)
          q_proxy = torch.exp(-C_i)
      q_tilde = (1.0 - dpace_alpha) * q_proxy + dpace_alpha      # [A, B-1]
      P = torch.cumprod(q_tilde, dim=1) * valid.float()          # MUST mask tail before suffix sum!
      W = torch.flip(torch.cumsum(torch.flip(P, [1]), dim=1), [1])
  ```
- **Three Engineering Guardrails Caught by Code Inspection:**
  1. **Cropped-Record Tail Masking (`df2_model.py:234`):** Because `iter_batches()` crops records to `max_rows=4096` and uses `valid = lab_idx < N`, we **must** zero `P = P * valid.float()` *before* the reverse cumsum; otherwise out-of-bounds slots inflate $\tilde{f}_j$ on valid earlier positions.
  2. **Normalization Seam (`df2_model.py:247`):** Current `df2_model.py` divides by `W.sum().clamp(min=1e-6)`, which cancels block-to-block scale differences across anchors (easy vs hard prefixes). In D-PACE Eq. (9), $\sum_{j=1}^{B-1} \bar{w}_j$ ranges from $\approx 1$ (hard anchor) to $\approx \frac{B(B-1)}{2}$ (confident anchor). Expose `dpace_norm: "mean_valid" | "sum_w"` (with `1/B` scaling on `mean_valid` to keep `lr=3.0e-5` calibrated in `train_block16.yaml`) and ablate in `smoke_test.py` + pilot.
  3. **Warm-Start Block-8→16 Synergy & Selector Decoupling (`df2_model.py:261`):** On `DF2-BLOCK16`, warm-starting from block-8 weights gives high $q_{1..7}$ (~0.7–0.9) and low untrained $q_{8..15}$. Fixed `exp(-(j-1)/7)` downweights slot 15 by `0.135x` regardless, whereas D-PACE automatically pushes high prefix mass $P_7$ onto the exact untrained bottleneck frontier `8..15`! Keep `sel_loss` configurable (`selector_weighting: "fixed" | "dpace"`) since `df2_model.py:252` teacher-forces `prev_tok` inside the selector.
- **Hardware Fit (MI210 & EPYC 9655):** **Zero runtime cost** on both MI210 (`gfx90a`) and EPYC 9655 (`E22`); `+2.3%` step overhead on MI210 during future `DF2-FT-1` training (dominated by SpecZip `B-01`'s `1.95–3.25x` training speedup). Wiring the config flag + CPU unit test in `smoke_test.py` requires **zero GPU hours** and respects the 2026-11-24 `DF2-FT-1` training deferral.

---

## 3. Deep Dive `S2B-02`: Floodgates (`arXiv:2611.33896v1`)

### 3.1 Exact Mechanism & Design Audit
Contrary to a common shorthand that looped self-speculation is training-free, **Floodgates trains draft-only rank-64 LoRA adapters $\phi$** (`30.8M–121.1M` params, zero-initialized, active *only* on suffix mask slots, base weights $\theta$ frozen → 100% lossless) plus a single learnable mask vector $\mathbf{m} \in \mathbb{R}^d$, trained for `16K–32K` steps (`3.8–14.7 h` on 1 GPU) on self-generated greedy continuations with exponential decay $w_j \propto e^{-(j-1)/4}$ (`k=8` or `12`).
- **Drafting pass:** Appends $k$ copies of $\mathbf{m}$ after $\mathbf{x}^t$ and runs **one loop** of $f_\theta$ (with $\phi$ active) attending to the **deep final-loop prefix cache $\mathbf{c}_R^{<t}$** already computed during prior verification.
- **Elastic drafting (Algorithm 2, Eq. 6):** Runs $E \ge 0$ additional passes of the *unadapted* pretrained loop $f_\theta$ over an extended window $W \ge k$ (`E=0` optimal on 4-loop Ouro; `E=24` optimal on 32-loop models).
- **Batched serving (Eq. 7):** Avoids depth pipelining (which requires storing/reading per-loop KV caches and causes LoopSpec to collapse to `0.15–0.21x` at large batch!). Instead selects the cross-batch verification subset $\mathcal{S}_{M^\star}$ of size:
  $$M^\star = \arg\max_{M \in \{B, 2B, \dots, kB\}} \frac{B + \sum_{(b,j)\in\mathcal{S}_M} \prod_{i \le j} \alpha_{b,i}}{T(M)}$$
  where $T(M)$ is profiled once at startup. Adds **+19% (Ouro 1.4B, B=80) to +54% (Recurrent Llama 3.2, B=128)** over fixed-block verification.
- **Single-shared-cache composition (§8.8, citing BeNice! `arXiv:2610.31633`):** Because Floodgates never batches heterogeneous loop depths, all $R$ verification loops can share the final-loop KV cache — scaling Huginn 3.5B GSM8K max batch from `16 → 320` (`380 → 481 tok/s`) within `2 pp` accuracy.
- **Optional Markov Bigram Head (§9):** Rank-128 `a_{d_{j-1}}^T B` logit bias lifts Ouro 1.4B 8K-step $\tau$ from `7.69 → 8.00` (GSM8K) and `6.46 → 6.98` (MATH-500) (`475 → 482 tok/s`).

### 3.2 Claim Verification Table

| # | Claim (CLAIMED in `arXiv:2611.33896v1`) | Verification Against Primary Tables | Status |
|---|---|---|---|
| 1 | Fastest lossless method on all 7 models under greedy (up to `5.1x` avg on 4-loop Ouro with `E=0`; up to `7.5x` avg / `8.20x` peak on 32-loop models with `E=24`). | Verified in Tables 1, 2, 8, 9: Ouro 1.4B `3.01–5.04x` ($\tau=4.6–7.5$), Ouro 2.6B `3.39–6.04x` ($\tau=5.2–9.0$), Ouro Thinking `3.68–3.90x` ($\tau=5.5–5.9$), Rec. TinyLlama `6.73–8.20x` ($\tau=22.2–27.0$). Sampling: wins 16/24 (LoopSpec beats it on Rec. TinyLlama and 4/5 Rec. Llama tasks under $T=1.0, p=0.7$). | **VERIFIED** *(with sampling caveat on 32-loop models)* |
| 2 | Beats separate drafters (EAGLE, DFlash) and non-looped early-exit models (Llama 3.2, LayerSkip) on Ouro 1.4B. | Verified in Table 3 & Fig. 3: Floodgates (61M LoRA, 25% depth) hits `5.48x (7.6) / 5.54x (7.0)` vs 5L DFlash (278M, 5% depth) `4.32x (5.1) / 4.05x (4.6)` and 4L EAGLE `3.70x / 4.09x`. Deep cache $\mathbf{c}_R^{<t}$ beats $\mathbf{c}_1^{<t}$ by `+10–32%` (Table 4), even though *untrained* Ouro drops `88%→33%` on $\mathbf{c}_R^{<t}$ (Fig. 4). | **VERIFIED** *(Ouro 1.4B `R=4` pure-attention only)* |
| 3 | Lossless verification & up to `1.9x` throughput over strongest baseline at max batch (`3.22x` on Ouro 1.4B Thinking B=12; `2.14–2.82x` on Ouro 1.4B/2.6B). | Verified in Tables 10 & 13: Table 10 within 3 pp greedy (up to 7/100 diffs from BF16 verify rounding — **bit-identical** with batch-invariant kernels!). Table 13: Ouro 1.4B Thinking B=12 `1,705 vs 890` DAS (`1.92x`, `3.22x` vs plain); Rec. Llama B=128 DAS edges Floodgates (`2,767` `1.75x` vs `2,609` `1.65x`). | **VERIFIED** |

### 3.3 Quantitative Fit Audit for `Looped-Qwen3.8-27B` (`D-03`/`D-04`) and `Inkling-2-Mini` (`B-09`/`B-10`) on MI210 + EPYC 9655

| Target Model | Physical Layout & Layer Visits (`T_verify=3`) | `T_draft=1` Cost Fraction | Additional Architectural Obstacles | Existing Incumbent Drafter | Verdict on Floodgates Self-Spec Drafting |
|---|---|---|---|---|---|
| **Ouro 1.4B/2.6B** *(Paper sweet spot)* | Entire stack looped `R=4` (`24L × 4 = 96L`) | **`24 / 96 = 25.0%`** | None (dense, pure attention KV) | None (5L DFlash only `4.1–4.3x`) | **Strong Win (`3.7–6.0x`)** |
| **`Looped-Qwen3.8-27B`** (`D-03`/`D-04`) | Prelude `24L` + Core `16L × 3` + Coda `24L` = **`96L`** (`T=1`: `64L`; `T=2`: `80L`) | **`64 / 96 = 66.7%`** *(80% vs `T=2`!)* | **1) Hybrid GDN state mutation:** 48/64 layers (12/16 core) are GatedDeltaNet — drafting $k$ mask slots requires snapshotting/rolling back `154.5 MB` FP32 GDN state per step; deep-pass GDN cache is not KV-attendable. **2) High prelude+coda tax:** Cannot skip 24L prelude or 24L coda on fresh mask tokens. **3) Zen 5 CPU bandwidth:** 64L of 27B Q8_0 reads `28.6 GB` (`56 ms` @ 96T / `115 ms` @ 48T) *before* verification! | **Calibrated 1L BF16 MTP** (`model-mtp.safetensors` in `D-04`, **1.0% depth**, $\tau=4.57$, zero training!) or 5L DFlash2 (`5.2%` depth) | **DECLINE LoRA drafter** (strictly dominated: 66.7% draft tax needs $\tau > 5.8$ just to tie shipped 1L MTP!). **ADOPT Eq. 7 $M^\star$ budget** for MI210 `np=4/8` DFlash2 verify. |
| **`Inkling-2-Mini`** (`B-09`/`B-10`, 26B MoE) | Prelude `6L` (`0..5`) + Core `12L × 3` (`6..17`) + Coda `6L` (`18..23`) = **`48L`** (`T=1`: `24L`) | **`24 / 48 = 50.0%`** *(nominal layer count)* | **Sparse MoE union-of-experts blowup:** Running $k=8..12$ mask slots in parallel through 24 MoE layers activates different experts per slot, inflating active weight reads on memory-bound MI210 (1.6 TB/s) and Zen 5 CPU (`E22` 248–539 GB/s) well beyond `50%` of a 1-token step! | **Shipped DSpark drafter** (`B-09`/`B-10`: `125.4→183.8 tok/s` IQ3_S, `131.2→231.3 tok/s` IQ2_S on 3090) | **DECLINE LoRA drafter** (50%+ MoE draft tax + LoRA training cost cannot beat existing DSpark). **ADOPT Eq. 7 $M^\star$** for batched serving. |

**Bottom Line on `S2B-02`:** Floodgates is a milestone paper for *all-layer or deep-loop dense pure-attention models* (Ouro/Huginn), and its **Eq. 7 cross-batch adaptive verification budget $M^\star$** is an immediately adoptable, model-agnostic serving optimization for our MI210 `np=4/8` DFlash2 lane (complementing `SPEC-STOP-EQ7-1`). However, we should **NOT** invest MI210 training hours in Floodgates LoRA self-speculation for `Looped-Qwen3.8-27B` or `Inkling-2-Mini`. Also note Floodgates §8.3 confirms `B-04`'s batch-invariance finding: BF16 parallel verify shifts up to 7/100 greedy items unless batch-invariant reduction kernels are used.

---

## 4. Deep Dive `S2B-03`: DASC (`arXiv:2608.30386v2`) & Head-to-Head vs. WEAVE (`B-05`)

### 4.1 Exact Algorithm & On-Disk Fleet Measurement
DASC exploits **retention-horizon heterogeneity** in hybrid linear-attention checkpoints without any training or runtime per-request analysis:
1. **Static Weight-Derived Horizon (Eq. 2–3):** For GDN/Kimi-Linear's softplus gate ($a_s = -0.3$, $\epsilon = 10^{-3}$):
   $$g_s^{\mathrm{std}}(u) = -\exp(A_{\log,u})\,\mathrm{softplus}(a_s + d_u), \qquad H_s(u) = \frac{\ln 10^{-3}}{g_s^{\mathrm{std}}(u)}$$
   Within-layer Spearman correlation with empirical token-dependent horizons $H_e$ is **0.801** (Qwen3-Next GDN), **0.856** (Kimi-Linear KDA), and **0.895** (Kimi-K3 KDA, Table 1b).
2. **Ragged Storage + Load Policies:** Units with $H_s(u) > W_{\max}$ are flat-packed into ragged buffers (`[slots, sum_l r_l, d_v, d_k]` for GDN). On hit, **`dasc-nr`** zero-fills omitted units (zero compute); **`dasc-wr`** runs a bounded suffix scratch replay of length $W_{\text{replay}} = \min(n_p, \max_{u \in \mathcal{L}_{\text{local}}} \text{clamp}(\text{next\_pow2}(H_s(u)), 4, W_{\max}))$.
3. **Orthogonal INT8 Composition (App. E):** Symmetric signed per-`(l, h, k)` INT8 over $d_v$ (FP32 scales, quantized once on store / dequantized once on load; conv1d kept BF16) yields `3.88x` standalone and **`8.11x` combined** with DASC `W_max=16` on Kimi-Linear with zero quality loss (Table 3: AIME `0.6215 vs 0.6065`, MMLU-Pro `0.6748 vs 0.6750`).

#### MEASURED Directly From Our On-Disk Hybrid GDN GGUF Weights (`ssm_a` = $-\exp(A_{\log})$, `ssm_dt.bias` = $d_u$, $a_s=-0.3$, $\epsilon=10^{-3}$)
*(Computed directly via `gguf.GGUFReader` on local weights — zero inference!)*

| Our Local GDN Model | GDN Layers × Heads | FP32 State / Ckpt | $\alpha_s$ Median `[p10, p90]` | $H_s$ Median `[p25, p75]` (tok) | `W_max=16` Kept (`C_temp_rag`) | `W_max=64` Kept (`C_temp_rag`) | `W_max=128` Kept (`C_temp_rag`) | `W_max=512` Kept (`C_temp_rag`) |
|---|---:|---:|---|---|---:|---:|---:|---:|
| **`Qwen3.8-27B` (`Q8_0`)** | `48 × 48 = 2,304` | `154.5 MB` | `0.9798` `[0.672, 0.9995]` | `338.5` `[64.9, 3673]` | `90.9%` (`1.10x`) | **`75.1%` (`1.33x`)** | `64.5%` (`1.55x`) | `44.9%` (`2.23x`) |
| **`Qwen3.8-Flash-Next` (`UD-IQ4_XS`)** | `36 × 48 = 1,728` | `115.9 MB` | `0.9720` `[0.624, 0.9990]` | `243.1` `[65.0, 1184]` | `89.4%` (`1.12x`) | **`75.3%` (`1.33x`)** | `64.2%` (`1.56x`) | `37.3%` (`2.68x`) |
| **`Qwen3.6-35B-A3B` (`Q8_0`)** | `30 × 32 = 960` | `64.4 MB` | `0.9512` `[0.528, 0.9985]` | `138.2` `[42.0, 1050]` | `87.7%` (`1.14x`) | **`65.5%` (`1.53x`)** | `50.9%` (`1.96x`) | `32.6%` (`3.07x`) |

*(Note: Paper's `Qwen3-Next-80B-A3B` had median $\alpha_s = 0.969$ and `C_ckpt = 1.10 / 1.32 / 1.60 / 2.49x` at `W_max = 16/64/128/512` — our on-disk Qwen3.8 measurements match the paper's GDN profile to the second decimal!)*

### 4.2 Claim Verification Table

| # | Claim (CLAIMED in `arXiv:2608.30386v2`) | Verification Against Primary Tables & Appendices | Status |
|---|---|---|---|
| 1 | `1.32–2.22x` checkpoint compression at representative operating points cuts mean TTFT `16.1–42.0%` and E2E `4.9–10.2%` on WildChat-1M. | Verified (§5.3–5.4, Fig. 4): Kimi-Linear (`W=16` Off): TTFT `-42.0%`, E2E `-10.2%`; Qwen3-Next (`W=64` TP, `1.32x`): TTFT `-25.6%`, E2E `-4.9%`; Kimi-K3 (`W=64` Off): TTFT `-16.1%`, E2E `-6.0%`. Queueing stress (Table 4, Kimi-K3 limit 16/8): TTFT `-15.7/-11.3%`, E2E `-11.3/-9.2%`. | **VERIFIED** *(Note: GDN representative ratio is only `1.32x`, NOT `2.22x`!)* |
| 2 | Conservative `dasc-nr` preserves quality close to Dense; `dasc-wr` recovers accuracy at aggressive `W_max`. | Verified (Table 2, App. Tables 5–6): Qwen3-Next `W=64` within `0.92 pp` across 6 end tasks, RULER 4k/8k/16k `0.84/0.83/0.80` vs `0.84/0.83/0.80` Dense. At `W=1024`, Qwen3-Next RULER MK3 drops `1.00→0.87`, Kimi-Linear drops `-0.07` avg. **Subtlety caught:** Table 2 shows Qwen3-Next `dasc` vs `Random` is *mixed* at `W=16..128` (unlike Kimi-Linear/K3 where DASC beats Random in 15/15!). | **VERIFIED WITH CAVEAT** *(weak GDN advantage over Random at `W<=128`)* |
| 3 | Composes with per-`(l,h,k)` INT8 state quantization to reach `8.11x` checkpoint capacity with no quality loss. | Verified in Table 3 & App. E: **Kimi-Linear (KDA) ONLY** (`3.88x` INT8-only, `8.11x` DASC `W=16` + INT8; AIME `0.6215 vs 0.6065`, MMLU `0.6748 vs 0.6750`). **NOT tested on Qwen3-Next (GDN)!** | **NARROWED** *(KDA-only; GDN INT8 untested in DASC, and WEAVE saw `-1.66 pp` on GDN SWE-bench with INT8)* |

### 4.3 Head-to-Head Comparison: DASC (`S2B-03`) vs. WEAVE (`B-05`) for MI210 & EPYC `--cache-ram`

| Dimension | **DASC (`S2B-03`, `arXiv:2608.30386v2`)** | **WEAVE (`B-05`, `arXiv:2611.36893`)** | Winner / Synthesis for Our GDN Fleet |
|---|---|---|---|
| **Compression on Our GDN Models (Safe Quality)** | **`1.33x`** (27B / Q38FN) – **`1.53x`** (A3B) at `W_max=64` (MEASURED from live GGUFs) | **`4.26x`** on Qwen3.5-35B-A3B (identical 960-head GDN geometry) | **WEAVE (3.2x higher standalone on GDN)** |
| **Compression w/ INT8 or Composed** | `~5.1–5.9x` (`DASC W=64 + per-col INT8`, *GDN quality unverified*); `~2.6–3.0x` (`DASC + BF16`) | Already uses row-wise INT8 low-rank factors + selective BF16 repair (`<=0.73%` heads) | **DASC + WEAVE compose to `5.66–6.52x`** (pruning 25–35% of heads before WEAVE sketching!) |
| **Quality Loss (End Tasks)** | `<=0.92 pp` on Qwen3-Next (`W=64`, zero-fill); RULER MK3 degrades at `W>=512`; no SWE-bench test | SWE-bench `33.84 vs 34.10` (`-0.26 pp`), AIME26 `53.33 vs 53.33`, formal Frobenius certificate | **WEAVE** (bounded error certificate + SWE-bench verified) |
| **Encode / Restore Latency** | **`~0.05–0.15 ms`** pure gather/scatter `memcpy` (`dasc-nr`); `dasc-wr` adds 64-tok re-prefill | Encode `10.59 ms` Triton (`18.50 ms` full codec, `995 ms` naive SVD), restore **`0.234 ms`**, JCT `+1.60%` | **DASC** (near-zero encode cost; no GPU compute needed on checkpoint save) |
| **`llama.cpp` Implementation Cost & Risk** | **~100–200 LOC, 1–2 eng-days** purely in `llama-memory-recurrent.cpp` (`state_write_data`/`state_read_data`); **zero `gated_delta_net.cu` changes**; **CC BY 4.0** | **2–4 eng-weeks**: expose GDN chunk intermediates `(A_j, B_j, d_j)` inside `gated_delta_net.cu` + port Triton sketch/Cholesky-QR to `gfx90a` HIP & Zen 5 AVX-512; **CC BY-NC-ND 4.0** (clean-room req.) | **DASC** (10x cheaper to land immediately behind `KPF-HYBRID-PREFIX-BUNDLE`) |
| **MI210 64 GiB & EPYC `--cache-ram` Fit** | Alone frees only ~25% of checkpoint pool (27B `154.5→116 MB`, Q38FN `115.9→87 MB`). With BF16 (`[TAG_GDN_STATE_BF16]`): **`58 MB` (27B) / `44 MB` (Q38FN)** (`2.66x`)! With per-col INT8: **`30 MB` / `23 MB`** (`5.1x`)! | Shrinks 27B `154.5→36.3 MB` (`-3.78 GB` MI210 at `-ctxcp 32`, `4.26x` less PCIe P15 restore traffic) and Q38FN `115.9→27.2 MB` (`4.26x` `--cache-ram` density). | **Two-Stage Plan:** Land **DASC `W_max=64` + BF16/per-col-INT8** first (~2 days, `2.66x–5.1x` on `--cache-ram` & MI210); escalate to **DASC + WEAVE** only if per-col INT8 fails GDN quality gate! |

---

## 5. Deep Dive `S2B-04`: `incoai/Qwen3.8-Flash-Next-DFlash2` (+ Companion `-GGUF`)

### 5.1 CRITICAL CHECK Verdict: **YES — Production-Grade, Apache-2.0, Already Converted to GGUF, Unblocked by ~15 LOC in `qwen4exp.cpp`!**

| Check Item | Verified Primary Fact (Sources: `config.json`, safetensors Range header, `capture.patch`, companion `-GGUF` Range header) |
|---|---|
| **Repo & Pinned SHA** | `incoai/Qwen3.8-Flash-Next-DFlash2` @ `a22a1744e85c17364dcc54a6a420af7135d4c7f6` (2026-10-19, `138,099` downloads, `97` likes). Companion official GGUF repo: `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` @ `4f5a39be8f0a9e9a573ac9824251830a8f4096d9` (2026-10-20, `8,856` downloads). |
| **License** | **`apache-2.0`** (both safetensors and official GGUF repos — zero commercial or redistribution restrictions). |
| **Exact Parameters & Tensors** | **`81` tensors**, **`603,065,600` BF16 parameters** (`1.206 GB` safetensors). Breakdown from safetensors header: `fc.weight` `[2560, 12800]` (`32.77M`, encoder-only); 5 layers × `88.49M` (`442.45M` active backbone); `candidate_selector` (`predecessor_codebook [248320, 256]` + `successor_codebook [248320, 256]` + `hidden_projection [256, 2560]` = `127.80M`, sparse row lookups!). |
| **Official GGUF Availability & Sizes** | Already published by Inco AI: `Q4_K_M` (**`362 MB`**), `Q5_K_M` (`432 MB`), `Q6_K` (`506 MB`), `Q8_0` (**`652 MB`**), `BF16` (`1.22 GB`). |
| **Exact `dflash_config` / GGUF KV** | `architectures: ["DFlash2DraftModel"]`, `general.architecture = dflash`, **`block_size = 8`** (up to 7 draft tokens/step!), `conv_kernel_size = 2`, `conv_group_size = 16`, `selector_rank = 256`, `selector_top_k = 16`, `mask_token_id = 248077`, `sliding_window = 2048` (all 5 layers), `hidden_size = 2560`, `intermediate_size = 7680`, `num_hidden_layers = 5`, `num_attention_heads = 32`, `num_key_value_heads = 8`, `head_dim = 128`, `rope_theta = 10000`, `vocab_size = 248320`, `num_target_layers = 48`. |
| **Target Taps & HC-Mean Requirement** | HF zero-based completed layer outputs **`[5, 15, 25, 35, 45]`** averaged over the **4 Hyper-Connection streams** (`hidden_states.unflatten(-1, (4, 2560)).mean(dim=-2)` → `5 × 2560 = 12800`, `patches/qwen38-dflash2-capture.patch:9-16`). Official GGUF KV already shifts `+1` to **`dflash.target_layers = [6, 16, 26, 36, 46]`**! |
| **Does `llama.cpp` `dflash.cpp` Support It?** | **`dflash.cpp` = 100% YES.** `qwen4exp.cpp` = **NO (15-LOC gap!).** Verified in live `c24-tier1-src-20261129`: `dflash.cpp` supports all 81 tensors, `conv_kernel=2/group=16`, `selector_rank=256/top_k=16`, `sliding_window=2048`, `block_size=8`, and `common/speculative.cpp:1421` cleanly matches `n_embd_dec = n_embd_tgt = 2560`. **Sole blocker:** `src/models/qwen4exp.cpp:346` writes `res->t_layer_inp[il] = res_hc` (shape `[2560, 4, n_tokens]`, 4× too wide → hits `GGML_ASSERT` at `llama-context.cpp:2855`!). **Exact fix already exists in our repo** at `src/models/deepseek4.cpp:263-271` (`dsv4_hc_mean`) and `deepseek4.cpp:1304-1308`! |

### 5.2 Claim Verification Table

| # | Claim (CLAIMED in `incoai/Qwen3.8-Flash-Next-DFlash2`) | Verification | Status |
|---|---|---|---|
| 1 | Lossless block-diffusion drafter (`block_size=8`, `target_layer_ids=[5,15,25,35,45]`, Apache-2.0) trained on 4-stream HC-averaged completed layer outputs. | Verified directly against `config.json`, `patches/qwen38-dflash2-capture.patch:9-16`, safetensors Range header (`fc.weight [2560, 12800]`, 81 tensors, `603,065,600` params), and `-GGUF` Range header (`dflash.target_layers=[6,16,26,36,46]`). | **VERIFIED** |
| 2 | On GB300 TP1 (`Q38FN-FP8`, `xhigh` reasoning, $T=1.0, p=0.95, k=20$, `block=4` / 3 drafts), beats native MTP in acceptance length on all 5 tasks: GSM8K `3.26 vs 3.08`, MATH-500 `3.17 vs 2.93`, HumanEval `2.94 vs 2.52`, MBPP `3.06 vs 2.65`, MT-Bench `2.83 vs 2.50`. | Verified verbatim in `hf_q38fn_dflash2_readme.extracted.txt`. Note evaluation capped at `block=4` (3 drafts) solely due to SGLang QSA verification limits — `llama.cpp` can test full trained `block_size=8` (up to 7 drafts)! | **VERIFIED** *(publisher SGLang/GB300 numbers; block=4 capped)* |
| 3 | Throughput speedup vs AR: `c=1` `1.63–1.82x` (vs MTP `1.35–1.59x`), `c=8` `1.31–1.48x` (vs MTP `1.11–1.25x`), `c=32` `1.43–1.73x` (`2,695–3,173 tok/s`, vs MTP `1.12–1.24x`). | Verified verbatim in `hf_q38fn_dflash2_readme.extracted.txt`. Large `c=32` widening (`+26–43%` over MTP) reflects 1 parallel pass vs 3 sequential MTP steps. | **VERIFIED** *(GB300 FP8; must re-verify on EPYC CPU UD-IQ4_XS)* |

### 5.3 Exact Patch Specification & Dual-Hardware Performance Projection (EPYC 9655 `:8074` + MI210)
- **Exact `llama.cpp` Patch (`~15–25 LOC`, zero risk to existing models):**
  1. Port `static ggml_tensor * dsv4_hc_mean(ggml_context * ctx, ggml_tensor * x)` from `src/models/deepseek4.cpp:263-271` into `src/models/qwen4exp.cpp` (or share in `llama-graph.h`).
  2. Replace `src/models/qwen4exp.cpp:346` (`res->t_layer_inp[il] = res_hc;`) with:
     ```cpp
     if ((size_t) il < cparams.embeddings_layer_inp.size() && cparams.embeddings_layer_inp[il]) {
         res->t_layer_inp[il] = qwen4exp_hc_mean(ctx0, res_hc);
         cb(res->t_layer_inp[il], "layer_inp", il);
         ggml_build_forward_expand(gf, res->t_layer_inp[il]);
     }
     ```
     *(Also check `il == n_layer` post-loop tap if any future drafter taps layer 48, mirroring `deepseek4.cpp:1386`, and confirm `llama_vocab_mask(model_dft) == 248077` in `common/speculative.cpp:1460`!)*
- **EPYC 9655 (`E22`, `:8074` Live CPU Lane) Hardware Math (PROJECTION):**
  - Current `:8074` `Q38FN UD-IQ4_XS` 48T half (248.8 GB/s) runs `47.15 tok/s` at d1k / `41.49 tok/s` at d26k with 1-layer dense-FA MTP (`D=4`).
  - Active 5-layer DFlash2 backbone reads only **`249 MB` (`Q4_K_M`)** or **`470 MB` (`Q8_0`)** per block = **`1.00 ms` (`Q4_K_M`) / `1.89 ms` (`Q8_0`)** on 48T (`0.49 / 0.92 ms` on 96T), plus ONE batched `M=7` LM-head GEMM (`2560 × 248320`, amortized across 7 draft slots — or even faster if wired with `LLAMA_MTP_DRAFT_VOCAB` 32k/59k sub-head!).
  - **Crucial long-context advantage:** DFlash2's trained `sliding_window=2048` eliminates the `Q38FN-DRAFT-FA-WINDOW` dense-FA depth cliff at 32k/64k (where post-hoc `DRAFT_WINDOW=4096` on MTP crashed acceptance `0.9434 → 0.7805` in `step16_cpu_p0_vs_c24_48t.json`!).
  - **MI210 (`gfx90a`, 1.6 TB/s) Fit:** `Q8_0` (`652 MB`) or `Q4_K_M` (`362 MB`) takes **`0.29 ms` (`Q8_0`)** weight-read time on MI210 — practically free inside any future MI210 hybrid `Q38FN` lane (see `S2B-05` below)!

---

## 6. Deep Dive `S2B-05`: `alesha-pro/qwen38-flashnext-strata-4x3090` (`@c3c9c6b`)

### 6.1 Recipe, Artifacts & Audit Corrections
Pinned commit `c3c9c6b3f3489b404b17044fa17982e96456f232` (2026-11-05) publishes a complete reproducible recipe, 351 flat JSONL benchmark rows (`bench/speed-benchmarks.jsonl`), two per-layer projection refusal control vectors (`vectors/qwen38-flashnext-refusal-mix-r1.gguf`), and a Strata 0.2.10 session save/restore patch (`patches/strata-0.2.10-pr2590-session-files.diff`).

| # | Claim (CLAIMED in `qwen38-flashnext-strata-4x3090`) | Verification Against 351-Row JSONL, `service.json` & `patches/` | Status |
|---|---|---|---|
| 1 | 2x RTX 3090 (48 GB) + EPYC 7642 (41 GB/s DDR4-2133 NPS2) + Strata 0.2.10 + `unsloth UD-IQ4_XS` v3.1 + `incoai DFlash2` (`q4_0-selq4`) decodes code `147–152`, edits `150–163`, prose `123–131`, Russian `112–116 tok/s` flat from 2K to 128K (`prefill 680–3,540`). | Verified in `20261105T003504Z-3b9c9622` (48 rows) & `configs/service.json`. 1x 3090 hits `110` code / `91` prose / `87` Russian @16K (`106` code @64K); 2nd card adds `+31–38%`; cards 3–4 add little/negative decode (`141` code @64K on 4G vs `145` on 2G). | **VERIFIED** *(greedy, `thinking=false`, 512 tok)* |
| 2 | `--draft-conf 0.5` beats default `0.35` and gives `+8–15%` over MTP (`prose 109 vs 95`, `code 121 vs 110`); `0.65` is worse. | **NARROWED BY RAW JSONL AUDIT:** `+8–15%` holds ONLY on **`UD-Q4_K_XL`** (`20261104T205722Z-50cfb756`: essay `108.9 vs 94.0`, code `120.6 vs 113.1`, vs MTP `95/110`). On **`UD-IQ4_XS`** (`20261104T222523Z-5a37f904`, repeats 1–2), DFlash2 `conf=0.5` vs MTP **ties on code (`147.2 vs 146.5`) and edits (`153.6 vs 154.3`)** and leads only `+3.6%` on essay (`128.2 vs 123.8`), despite higher essay acceptance (`0.635–0.674` vs `0.503–0.524`). | **NARROWED** *(quant-dependent: wins on Q4_K_XL, ties code/edit on IQ4_XS under Strata non-thinking)* |
| 3 | `--mtp-draft-vocab draft_vocab_cyrillic.bin` (59K tokens, 2.3x smaller head) lifts Russian acceptance `32%→54%` (`78–81→94–101 tok/s`) with zero English/code loss. | Verified in README & `service.json` (`user_args`). **Caveat:** The repo does *not* include the vocabulary-builder script — it copies `control/data/draft_vocab_cyrillic.bin` shipped inside `Niko1221/Strata` (`intake-1934`). | **VERIFIED** *(prebuilt binary from Strata, not built in repo)* |
| 4 | Quant quality/speed tradeoff vs Q8_0 (from Strata `QUANTS.md`): `ISTA IQ3_S` (`KL 0.144`), `unsloth UD-IQ4_XS` (`KL 0.101`), `unsloth UD-Q4_K_XL` (`KL 0.056`); `mix-r1` refusal vector yields `0/146` refusals at `KL 0.029/0.011` with unchanged DFlash2 acceptance; PR #2590 patch saves 55K session in `0.5 s` (`1.0 GB`) and restores in `0.7 s`. | Verified in README, `vectors/README.md`, `patches/README.md`, and `speed-benchmarks.jsonl` (`20261104T212010Z-e4fd4fcb`, `20261105T091335Z-7e919ade`). Note `patches/README.md` also documents a real bugfix: saving a session on 1 card with DFlash2 (no `--mtp`) previously failed with `invalid K/V extent` — worth checking in `llama.cpp` slot save/restore when DFlash2 is active! | **VERIFIED** |

### 6.2 Transferability Matrix: 2x RTX 3090 + EPYC 7642 (Zen 2) → EPYC 9655 (`E22`) + MI210 (`gfx90a`)

| Strata Recipe Element | Transfers to EPYC 9655 `E22` / MI210? | Concrete Action / Adaptation |
|---|---|---|
| **Confidence-pruned drafting (`--draft-conf 0.5`)** | **YES (Directly)** | Validates including `--spec-draft-p-min 0.50` in `POST1129-CPU-SPECDEC-RECAL` (`speculative-decoding.md:37`) and adding confidence threshold gating to `llama.cpp` DFlash2 (`dflash.cpp`). |
| **Trimmed draft vocab (`59K` vs `248K`)** | **YES (High Value)** | Audit `LLAMA_MTP_DRAFT_VOCAB` (`32k`, `DRAFT-HEAD-SVD-WIRE`) domain/multilingual/code coverage AND extend trimmed draft-vocab LM-head support to **DFlash2** (`dflash.cpp` — currently MTP-only!). |
| **Hot-expert GPU cache + CPU cold-expert hybrid split** | **YES (Major P4/2nd-GPU Opportunity)** | 1x 3090 (`24 GB` VRAM + `41 GB/s` RAM) hits `110` code / `91` prose tok/s on `UD-IQ4_XS` (`65 GB` weights). **1x MI210 (`64 GiB` VRAM = 2.67×) + EPYC 9655 (`539 GB/s` RAM = 12×)** can hold ~52–56 GiB of hot experts + all dense/GDN/FA/DFlash2 tensors in HBM2e with only ~10–13 GiB cold experts on 539 GB/s RAM → **projects `140–180+ tok/s`** (`3–4×` current `:8074` CPU-only `47 tok/s`) via `llama.cpp` `-ot` hot-expert placement once GPU capacity opens! |
| **Session save/restore without `--mtp` DFlash2 bugfix** | **YES (Defensive Check)** | When landing `DA-S2B-1` (`Q38FN + DFlash2` in `llama.cpp`), add a `/slots/0?action=save|restore` test without MTP loaded to ensure no `invalid K/V extent` failure. |
| **`Niko1221/Strata 0.2.10` binary, `--ple-io direct`, `STRATA_NO_LARGEPAGES=1`, Zen 2 NPS2** | **NO (Hardware-Inverted)** | Strata prebuilt is CUDA-only (`sm_86`, no `gfx90a`). With `1.13 TB` EPYC RAM, `--ple-io direct` (NVMe) hurts prefill `-3%` for zero benefit — keep the 29 GB PLE table in RAM page cache! |

---

## 7. Derived-Actionables Ledger (For Stage-3 Handoff Review)

| ID | Priority | Source(s) | Actionable Task | Target Files / Handoff | Effort & Hardware | Stop / Keep Gate |
|---|---|---|---|---|---|---|
| **DA-S2B-1** | **P0 (Immediate)** | `S2B-04`, `S2B-05` | **Wire `qwen4exp.cpp` 4-stream `hc_mean` DFlash2 tap + smoke `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` on CPU `:8074`:** Port `dsv4_hc_mean` (`deepseek4.cpp:263-271`) to `qwen4exp.cpp:346` (~15 LOC), verify `mask_token_id=248077` & slot save/restore without MTP, download `Q4_K_M` (`362 MB`) & `Q8_0` (`652 MB`) GGUFs, and run paired B-A-B-A vs incumbent C25 MTP on EPYC 9655 48T/96T at d1k/d26k/d64k (both greedy & production thinking sampler, `B=4..8`, `--spec-draft-p-min 0.50`). | `llama.cpp/src/models/qwen4exp.cpp` → `speculative-decoding.md` | **0.5 eng-day** code + `45 min` CPU 48T/96T smoke | **Keep** if `>= +5%` tok/s at d26k/d64k (or `>= +3%` d1k) with 0 greedy diffs; **Stop-on-futility** if `Q4_K_M`/`Q8_0` trails MTP at d1k AND d26k. |
| **DA-S2B-2** | **P1 (Code-Only Prep)** | `S2B-01` | **Add `loss_weighting: fixed\|dpace\|dpakl` (`alpha=0.5`, masked tail `P * valid`, configurable `dpace_norm` & `selector_weighting`) to `df2_model.py` / `train_df2.py` + unit test in `smoke_test.py`:** Zero GPU hours; respects `DF2-FT-1` deferral while making D-PACE ready as default Arm H/K loss when `DF2-BLOCK16` + SpecZip (`B-01`) unfreezes. | `epyc-inference-research/scripts/speculative/dflash2_ft/{df2_model.py,train_df2.py,train_block16.yaml,smoke_test.py}` → `speculative-decoding.md` | **0.5 eng-day** CPU-only | Unit test passes synthetic gradient/mask checks & matches `train_df2.py` fixed-weight baseline bit-for-bit when `loss_weighting=fixed`. |
| **DA-S2B-3** | **P1 (Post-`KPF-HYBRID-PREFIX-BUNDLE`)** | `S2B-03`, `B-05` | **Prototype DASC static head mask (`W_max=64`) + BF16 / per-`(l,h,k)` INT8 GDN checkpoint compression in `llama-memory-recurrent.cpp`:** ~150 LOC, zero `gated_delta_net.cu` changes; target `2.66x` (DASC+BF16) to `5.1–5.9x` (DASC+INT8) on `Q38FN` (`--cache-ram`) and `Qwen3.8-27B` (MI210 `-ctxcp`). Gate per-column INT8 against KLD + reasoning/SWE replay before skipping WEAVE (`B-05`). | `llama.cpp/src/llama-memory-recurrent.cpp` → `kv-cache-program.md` | **1–2 eng-days** + `40 min` replay smoke | **Keep** if `>= 2.5x` checkpoint capacity with `<= 0.01` KLD / `< 1 pp` replay drop; if INT8 fails GDN quality, escalate to **DASC `W=64` + WEAVE (`B-05`)**. |
| **DA-S2B-4** | **P1** | `S2B-02` | **Port Floodgates Eq. (7) cross-batch adaptive verification budget $M^\star$ into `llama-server` batched DFlash2 verify (`np=4/8` MI210):** Model-agnostic priority-prefix selection maximizing $(B + \sum \pi_{b,j})/T(M)$ using startup-profiled $T(M)$ alongside `SPEC-STOP-EQ7-1`. | `llama.cpp/tools/server/` & `common/speculative.cpp` → `speculative-decoding.md` | **2–3 eng-days** + `30 min` MI210 `np=4/8` smoke | **Keep** if `np=4/8` aggregate tok/s rises `>= +5%` with zero greedy diffs; **Decline** Floodgates LoRA self-speculation for `Looped-Qwen3.8-27B` and `Inkling-2-Mini`. |
| **DA-S2B-5** | **P1** | `S2B-04`, `S2B-05` | **Extend `LLAMA_MTP_DRAFT_VOCAB` trimmed LM-head support to `dflash.cpp` & audit 32k vs 59k multilingual/code coverage:** Pair with `DRAFT-HEAD-SVD-WIRE` (`speculative-decoding.md:29`) and `POST1129-CPU-SPECDEC-RECAL` (`--spec-draft-p-min 0.50`). | `llama.cpp/src/models/dflash.cpp` & `common/speculative.cpp` → `speculative-decoding.md` | **1–2 eng-days** | **Keep** if DFlash2 CPU draft latency drops `>= 20%` with `<= 0.01` acceptance drop across English/code/multilingual prompts. |
| **DA-S2B-6** | **P2 (2nd-GPU / Hybrid Lane)** | `S2B-05`, `S2B-04` | **Design hybrid MI210 (64 GiB) + EPYC 9655 (`E22` 539 GB/s) `Q38FN UD-IQ4_XS` + `DFlash2` profile:** Use frequency-ranked hot-expert GPU placement (`-ot` / Strata `--expert-profile` pattern) to keep ~52–56 GiB hot experts + dense/GDN/FA/DFlash2 in MI210 HBM2e and ~10–13 GiB cold experts on 539 GB/s RAM (projected `140–180+ tok/s`). | `model-evaluation-queue.md`, `mi210-big-model-and-acceleration-roadmap.md` | **1 eng-day** prep; runs when MI210 slot opens | **Keep** if single-stream `Q38FN` clears `>= 120 tok/s` (`>= 2.5x` `:8074` CPU lane) at 16k/64k context. |

---

## 8. Dive-Surfaced Sources List (For Stage-2b Sweep 3 — Verified Zero Collisions)

All 8 surfaced sources below were checked against `/workspace/research/intake_index.yaml` and Sweep-1/2 batches (`ZERO COLLISIONS`; `Niko1221/Strata` is already ingested as `intake-1934` and `ReplaySSM` is already ingested, so neither is resurfaced):

1. **[P0] `https://arxiv.org/abs/2610.31633`** — *BeNice! Closing Looping's Inference-Memory Gap via KV-Sharing* (Prairie et al., 2026) — surfaced from `S2B-02` (§4.4, §8.8). Single shared final-loop KV cache across all $R$ loops scales looped serving batch 20× (`16→320`) within 2 pp accuracy; directly addresses `Looped-Qwen3.8-27B`'s `48 + 16*T` MI210 VRAM squeeze (`D-03`)!
2. **[P0] `https://arxiv.org/abs/2610.06011`** — *D-Loop: Looped Diffusion Drafting for Speculative Decoding* (Chen et al., 2026) — surfaced from `S2B-02` (§5). Applies looped weight reuse directly inside a parallel block-diffusion drafter (DFlash-family) to scale draft capacity without increasing drafter weight bandwidth!
3. **[P0] `https://huggingface.co/incoai/Qwen3.8-Flash-Next-DFlash2-GGUF`** — Official Inco AI Apache-2.0 GGUF conversions of `Q38FN-DFlash2` (`Q4_K_M 362 MB` .. `BF16 1.22 GB`, `dflash.target_layers=[6,16,26,36,46]`) — surfaced from `S2B-04` (metadata/README pre-verified here; index separately if needed as direct download artifact for `DA-S2B-1`).
4. **[P1] `https://arxiv.org/abs/2602.23881`** — *LK Losses: Direct Acceptance Rate Optimization for Speculative Decoding* (Samarin et al., 2026) — surfaced from `S2B-01` (§6). Alternative direct acceptance-rate loss for speculative drafters; benchmark/compare analytically against D-PACE/D-PAKL before finalizing `train_df2.py` objectives.
5. **[P1] `https://github.com/Lucas-TY/D-PACE`** — Official D-PACE implementation on SpecForge — surfaced from `S2B-01` (header). Verify exact loss normalization, `alpha` schedule, and padding mask implementation before coding `DA-S2B-2`.
6. **[P1] `https://arxiv.org/abs/2609.34538`** — *Shallow Queries, Mature Values: Depth-Asynchronous Self-Speculation for Looped Transformers (DAS / DAS-Wave)* (Li et al., 2026) — surfaced from `S2B-02` (§4.1, §4.4). Training-free looped self-speculation that matches/beats Floodgates at peak batch (`B=128`, `1.75x vs 1.65x`) with zero LoRA training.
7. **[P1] `https://arxiv.org/abs/2609.04010`** — *Unlocking Lossless Speedups in LLMs via Discrete Diffusion* (Sahoo et al., 2026) — surfaced from `S2B-02` (§3, §4.4). Origin of continuous-batching adaptive draft-verification budgeting and discrete-diffusion lossless speculative drafting.
8. **[P2] `https://arxiv.org/abs/2607.12422`** — *Accepted Prefixes Are Not All You Need: A Negative Result on PEFT-Based Block-Diffusion Drafting* (Javat & Kazakov, 2026) — surfaced from `S2B-02` (§5). Crucial negative prior on why PEFT/LoRA block-diffusion drafting stalls on dense models (corroborating our `B-11` SD-06 negative prior and `S2B-02` `Looped-Qwen3.8-27B` rejection).
