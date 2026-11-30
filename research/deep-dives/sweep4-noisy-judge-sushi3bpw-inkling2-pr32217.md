# Sweep 4 Finale Deep Dive — Noisy LLM-as-a-Judge Semiparametric Inference (`S4-01`), `beamster/Qwen3.8-Flash-Next-Sushi-3bpw` Single-MI210 Pack (`S4-02`) & Merged Upstream `llama.cpp` Inkling-2 PR `#32217` (`S4-03`)

**Date:** `2026-11-30` · **Batch:** `2026-11-30` X-Distilled Research Intake — **Wave 4 Finale (Wave Cap 4 Closure)**
**Staging Artifacts:**
- Batch YAML: `/mnt/raid0/llm/tmp/intake-20261130-xdistilled-staging/batches/sweep4_entries.yaml` (`S4-01`..`S4-03`; `surfaced_sources: []`)
- Raw Primary Sources & Extracted Texts: `/mnt/raid0/llm/tmp/intake-20261130-xdistilled-staging/raw-sources/s4/`
- Hardware / Era Envelope: Post-`2026-11-29` `E22-cpu-membw-ddr5-5600-20261129` (`1.13 TB` DDR5-5600, `485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T) + `1× AMD Instinct MI210` (`gfx90a`, `64 GiB` HBM2e @ `1,638.4 GB/s`, PCIe Gen4 `~26 GB/s`).

---

## 1. Executive Summary & Wave-4 Finale Disposition Matrix

Sweep 4 closes the `2026-11-30` X-distilled research-intake expansion tree at **Wave Cap 4** (`surfaced_sources: []`), converting the three highest-priority Sweep-3 leads into full code-, data-, and proof-verified engineering guidance across **Eval Tower (`EVL-14`)**, **EXL3 Low-Bit Quantization (`INF-80`)**, and **Inkling-2 Porting (`EVL-02` / `INF-48`)**:

| Temp ID | Expanded From | Primary Source & Audited Revision | Depth / Verification | Verdict | Headline Breakthrough & Concrete Local Impact | Primary Local Targets |
|---|---|---|---|---|---|---|
| **`S4-01`** | `S3B-03` (`S2B-02`, `intake-2877`, `2886`) | [Chen et al. (Jan 2026): *Efficient Inference for Noisy LLM-as-a-Judge Evaluation*](https://arxiv.org/abs/2601.05420v1) (`arXiv:2601.05420v1`, CC BY 4.0, `115.7K` chars) + MIT R repo `yiqunchen/debias-llm-as-a-judge` | `FULL` / `dive-verified` | `adopt_patterns` | **Resolves the `S3B-03` Rogan–Gladen variance-inflation trap AND maps the exact boundary on real local `EV-13b` data:** Under i.i.d. MCAR calibration, `EIF = MLE = PPI++(λ*) ≺ PPI ≺ RG` shrinks CIs **`3–15×`** vs. RG (`0.27–0.30` vs. `0.76–0.96` on Chatbot Arena), extends nonparametrically to ordinal/continuous scores, and **always beats human-only variance** (overturning `S3B-03` Prop. 6.1's `q > 0.8536` cliff!). **Critical local proof on `EV-13b` (`data/ev13b-review-f1-20260916/`):** (1) naively applying MCAR `EIF` to `EV-13b`'s existing class-stratified `(m1=97, m0=50)` controls (`θ_cal=0.660` vs. `θ_test≈0.314`) causes **`+11.05` to `+11.88 pp` bias** — so stratified/reused banks **MUST stay on `S3B-03` RG**; (2) switching to an MCAR `m=147` audit shrinks `EV-13b` 95% CIs from **`11.7–14.8 pp` → `8.38–9.92 pp`** (near the `8.24–9.06 pp` oracle floor — proving a `2.0 pp` marginal gate is still information-theoretically unresolvable at `N=489`), while cutting `EV-6c`/`EV-JUDGE-FPR-1` CIs **`1.82×–6.42×`** on noisy/hacked judges! | `EVL-14` (`eval-tower-program.md`: `EV-13b`, `EV-6c`, `EV-30`, `EV-JUDGE-FPR-1`, `DA-S3B-1`) |
| **`S4-02`** | `S3A-03` (`X1-01`, `X1-02`, `S3C-01`, `intake-1756..1758`) | [`beamster/Qwen3.8-Flash-Next-Sushi-3bpw`](https://huggingface.co/beamster/Qwen3.8-Flash-Next-Sushi-3bpw) (HF commit `ee3d8044ff3e`, `2026-11-06`, `221` files / `79.16 GiB`, `config.json`, `tokenizer_config.json`, `chat_template.jinja`, `LICENSE`, `model.safetensors.index.json`) | `FULL` / `dive-verified` | `worth_investigating` | **Catches a live `window=14` recipe correction (`w14`, NOT `w15`!), validates supply-chain hygiene, and closes the single-MI210 `Q38FN` feasibility budget:** Live `config.json` uses EXL3 `k=3, codebook='mcg', window=14, out_scales='svh', quantizer='ldlq-rotated', calibration='imatrix-diagonal'` across `147` expert shards (`43.52 GiB`) + `8`-bit affine dense trunk (`49.33 GiB` total GPU weights), improving KLD vs. `S3A-03` (`0.1047` → **`0.1036`** w/ `29.8 GiB` 4-bit n-gram; **`0.1006`** w/ `95.4 GiB` BF16 n-gram) and adding **LLMProbe Hard 50 = `82.0%` (`41/50`, `2` token-cap partials)**. Zero `auto_map`, all 3 `model_type` fields valid Python identifiers, clean `170`-line `chat_template.jinja` (zero SSTI gadgets), pure `safetensors` weights — but **Qwen Community License 1.0** (internal use OK; MaaS/AI Work Assistant requires separate license) and **`sushi`-only** today. Leaves **`14.67 GiB` spare on `1× 64 GiB` MI210** (`4.09 GiB` for 4×32K lossless FP16 KV+GDN; **`293.6 tok/s`** raw HBM ceiling), while `1.13 TB` EPYC RAM pins even the **`95.4 GiB` lossless BF16 n-gram table** (`8.2%` RAM, `<2 µs/tok` PCIe)! | `INF-80` (`quantization-and-low-bit.md`: `EXL3-3..6`, `EXL3-6c5`, `QUANT-LOOPCHK-AND-GATE-1`) |
| **`S4-03`** | `S3A-01` (`S2A-05`, `S3A-02`, `intake-3104`, `3105`, `2797`, `2812`) | [`ggml-org/llama.cpp#32217`](https://github.com/ggml-org/llama.cpp/pull/32217) (`pwilkin`, merged `2026-11-14`, merge SHA `5c008e00085f`, `42` commits, `45` files, `+1,667 / -30`, `156.5 KB` diff) | `FULL` / `dive-verified` | `adopt_component` | **Code-verified blueprint & exact `#32217` vs. `#32187` diff for `INK2-PORT-1a` & `INK2-PORT-2a`:** Verifies exact **`1,092`-tensor** Small schema (`5` global + `40×21` SWA + `8×25` global + `47` `attn_res_query`), `17` new `LLM_TENSOR_NAMES` (`ffn_gate_up_exps`, `attn_*_conv`, `*_res_query`, `attn_*_inp_norm`), `7` generic `LLM_KV` keys, `128`-row streaming NVFP4/MXFP8 dequant (`2.25 MiB` chunk vs. `30.375 GiB`, CPU logits `<= 3.1e-6`), and still-image/temporal-mean vision (`inkling2v.cpp`), with **zero loop metadata** and **zero chat parser**. **Three high-severity catches for `INK2-PORT-1/2a`:** (1) `llama-quant.cpp` excludes only 4 suffixes (`_conv`, `_clip`, `_res_query`, `attn_rel_bias`), leaving **`attn_sink_proj.weight` and `attn_{k,v}_conv_proj.weight` quantizable** (unlike `#32187`!); (2) `#32217` materializes a **4D per-head F16 `fa_mask`** (`[n_kv, n_tokens, nh, streams]` → `4–8 GiB` at `32K×2K`) while disabling `use_gqa_opt` and `kv_rows`, explaining why `#32752` (`INK2-PORT-1e`) and `#32740` (`INK2-PORT-2a`) exist; (3) PR cross-refs expose **missing `INK2-PORT-1` prerequisites `#32366` (`jinja tojson sort_keys=true`) and `#32381` (Inkling chat parser)** — without `#32366`, Inkling-2-Mini tool requests throw at template render! | `EVL-02` (`model-evaluation-queue.md`: `INK2-PORT-1a..1f`, `INK2-MEAS-1/2`, `INK2-PORT-2a/2b`) |

---

## 2. `S4-01` — Chen et al. (`arXiv:2601.05420v1`): Semiparametric Efficiency for Noisy LLM-as-a-Judge Inference

### 2.1 Theoretical Unification: Efficient Influence Function (EIF) vs. Rogan–Gladen, PPI, PPI++ & MLE

Chen et al. (Johns Hopkins / UC Berkeley / UCLA, `arXiv:2601.05420v1`, Jan 8, 2026; CC BY 4.0; companion MIT-licensed R package [`yiqunchen/debias-llm-as-a-judge`](https://github.com/yiqunchen/debias-llm-as-a-judge), `debiasLLMReporting` v0.0.1) unify the two previously siloed judge-debiasing literatures — classical measurement-error inversion (**Rogan–Gladen**, `S3B-03` Lee et al.) and surrogate-outcome residual correction (**PPI / PPI++**, Angelopoulos et al.) — through **semiparametric efficiency theory** under a Missing Completely at Random (**MCAR**) design.

**Setup (§2.1):** Let $(Y_i, \hat{Y}_i, R_i) \stackrel{\text{i.i.d.}}{\sim} P$ for $i = 1, \dots, N = n + m$, where $Y \in \{0, 1\}$ (or continuous $Y \in \mathbb{R}$ in §4) is the ground-truth human/oracle label with target mean $\theta = \mathbb{E}[Y]$, $\hat{Y}$ is the noisy LLM-judge prediction with marginal $p = \Pr(\hat{Y}=1) = (1-\theta)(1-q_0) + \theta q_1$, and $R_i \in \{0,1\}$ indicates membership in the calibration set ($R_i=1$, size $m$) versus unlabeled test set ($R_i=0$, size $n$, with $n/m \to \gamma_1 \in (0,\infty)$), with **$R \perp\!\!\!\perp (Y, \hat{Y})$ (MCAR)**.

1. **Efficient Influence Function (Proposition 5, Eq. 14):** Defining the conditional regression function $\mu(\hat{y}) := \mathbb{E}[Y \mid \hat{Y} = \hat{y}]$, the unique efficient influence function (EIF) achieving the semiparametric efficiency lower bound for $\theta$ under $P$ is:
   $$\phi^\star(R, Y, \hat{Y}; P) = \mu(\hat{Y}) - \theta + \frac{R}{\Pr(R=1)}\bigl\{Y - \mu(\hat{Y})\bigr\}$$
2. **Binary Plug-In EIF Estimator & Variance (Proposition 6, Eq. 15–17):** Estimating $\hat{\mu}(1) = \widehat{\Pr}(Y=1 \mid \hat{Y}=1)$ and $\hat{\mu}(0) = \widehat{\Pr}(Y=1 \mid \hat{Y}=0)$ empirically on the calibration set yields:
   $$\hat{\theta}_{\mathrm{EIF}} = \frac{1}{N}\sum_{i=1}^N \hat{\mu}(\hat{Y}_i) + \frac{1}{m}\sum_{j=1}^m \bigl(Y_j - \hat{\mu}(\hat{Y}_j)\bigr)$$
   *(Algebraic simplification in binary case: because $\sum_{j=1}^m (Y_j - \hat{\mu}(\hat{Y}_j)) \equiv 0$ identically for empirical binary $\hat{\mu}$, $\hat{\theta}_{\mathrm{EIF}} = \frac{n}{N}\bigl[\hat{p}_{\mathrm{test}}\hat{\mu}(1) + (1-\hat{p}_{\mathrm{test}})\hat{\mu}(0)\bigr] + \frac{m}{N}\bar{Y}_{\mathrm{cal}}$, which explicitly pools the calibration marginal $\bar{Y}_{\mathrm{cal}}$ with the imputed test sample!)* Its asymptotic variance $\mathrm{Var}(\sqrt{N}(\hat{\theta}_{\mathrm{EIF}} - \theta))$ is:
   $$V_{\mathrm{EIF}} = \frac{\theta(1-\theta)}{p(1-p)}\Bigl[\theta(1-\theta)(q_0+q_1-1)^2 + (\gamma_1 + 1)\bigl(q_1(1-q_1)\theta + q_0(1-q_0)(1-\theta)\bigr)\Bigr]$$
3. **Exact Equivalence of EIF, Optimally Tuned `PPI++`, and Saturated Joint MLE in Binary Setting (§2.4–2.5, §3, Prop. 3–4):**
   - **`PPI++(λ)` (Eq. 10–12):** $\hat{\theta}_{\mathrm{PPI++}}(\lambda) = \frac{1}{m}\sum_{j=1}^m Y_j + \lambda\bigl(\frac{1}{n}\sum_{i=1}^n \hat{Y}_i - \frac{1}{m}\sum_{j=1}^m \hat{Y}_j\bigr)$ is unbiased for *any* fixed $\lambda$ and achieves minimum variance at:
     $$\lambda^\star = \frac{\gamma_1\,\mathrm{Cov}(Y, \hat{Y})}{(1+\gamma_1)\,\mathrm{Var}(\hat{Y})} = \frac{\gamma_1\,\theta(1-\theta)(q_0+q_1-1)}{(1+\gamma_1)\,p(1-p)} = \frac{\gamma_1}{1+\gamma_1}\bigl\{\mu(1) - \mu(0)\bigr\}$$
     Because any function of binary $\hat{Y} \in \{0,1\}$ is affine, $\hat{\theta}_{\mathrm{PPI++}}(\lambda^\star)$ matches the EIF bound identically!
   - **Joint 3-Parameter MLE (Eq. 13, Prop. 4):** Maximizing the joint test + calibration log-likelihood over $\eta = (\theta, q_0, q_1)$ yields $[I_{\gamma_1}(\eta)^{-1}]_{11} \equiv V_{\mathrm{EIF}}$ (saturated model).
4. **Strict Domination Over Rogan–Gladen Under MCAR (Proposition 7 & §3 Summary):**
   $$\hat{\theta}_{\mathrm{EIF}} \;=_{\mathrm{asymp}}\; \hat{\theta}_{\mathrm{MLE}} \;=_{\mathrm{asymp}}\; \hat{\theta}_{\mathrm{PPI++}}(\lambda^\star) \;\prec_{\mathrm{asymp}}\; \hat{\theta}_{\mathrm{PPI}} \;\prec_{\mathrm{asymp}}\; \hat{\theta}_{\mathrm{RG}}$$
   with $V_{\mathrm{PPI}} \le V_{\mathrm{RG}}$ strictly for every $(\theta, q_0, q_1)$ except perfect judges ($q_0 = q_1 = 1$). Why? Because Rogan–Gladen divides **both** test and calibration variance by $(q_0 + q_1 - 1)^2$ while discarding the calibration marginal $\bar{Y}_{\mathrm{cal}}$!
5. **Overturning `S3B-03` Proposition 6.1's `q > 0.8536` Cliff Under MCAR:** Because $\hat{\theta}_{\mathrm{PPI++}}(\lambda=0) = \bar{Y}_{\mathrm{cal}}$ (the human-only calibration estimator with variance $\theta(1-\theta)/m$) is nested inside the `PPI++` family, **under MCAR $V_{\mathrm{EIF}}/N \le \theta(1-\theta)/m$ holds unconditionally for EVERY judge $(q_0, q_1)$** — even when $q_0 = q_1 = 0.60$, where Rogan–Gladen inflates variance by $1/0.2^2 = 25\times$!
6. **Nonparametric Extension Beyond Binary Outcomes (§4 & §5.4):** When $Y$ is continuous and $\hat{Y}$ is discrete/ordinal (e.g., 1–5 rubric ratings, where RG and parametric binary MLE have no direct analog), Eq. (19) replaces $\hat{\mu}(\hat{Y})$ with a flexible regression (category-wise mean `EIF`, `EIF-GAM`, or spline). When $\mathbb{E}[Y \mid \hat{Y}]$ is nonlinear ($N=2,000$, $\mu_3 \in \{3..9\}$), `EIF-GAM/spline` strictly beats linear `PPI++` and `PPI` while retaining nominal 90% coverage.
7. **Empirical Benchmarks (§5.3 & §6.2, Logit-Transformed 90% CIs):**
   - **Binary Monte Carlo ($B=1,000$, $q_0=q_1 \in \{0.6, 0.7, 0.8\}$, $m \in \{20, 100, 200\}$):** `EIF` and `PPI++` achieve the shortest valid CIs — **`35–55%` narrower than `PPI`** and **`3–15×` narrower than Rogan–Gladen** (`~10×` at $q_0=q_1=0.6$). At $1\%$ labeling ($m=20$), RG suffers substantial finite-sample bias and RMSE up to `0.3` on $\hat{q}_1$ ($m_1 \approx 3$, App. A.1).
   - **Chatbot Arena (`arena-human-preference-140k`, 3 Claude Opus 4 pairs, $n \in \{414, 493, 494\}$, 10% random cal splits × 1,000 reps, GPT-4o-mini & GPT-5.2 with $\hat{q}_0 + \hat{q}_1 \in [1.14, 1.46]$):** `PPI++`, `EIF`, and `MLE` attain near-nominal 90% coverage with mean CI width **`0.27–0.30`**, vs. `PPI` **`0.35–0.44`** and Rogan–Gladen **`0.76–0.96`** (`100%` conservative coverage, **`~3×` wider**), while naive CIs collapse to **`0%`** coverage under strong judge bias.

### 2.2 Critical Boundary & Quantitative Evaluation on Real Local EPYC `EV-13b` Data (`data/ev13b-review-f1-20260916/`)

**The Essential Caveat Chen et al. Defer to Future Work (§7):** Every efficiency theorem in `S4-01` relies strictly on **MCAR** ($\Pr_{\mathrm{test}}(Y, \hat{Y}) = \Pr_{\mathrm{cal}}(Y, \hat{Y})$). As Chen et al. explicitly state in §7, **label shift** ($\Pr_{\mathrm{test}}(Y) \neq \Pr_{\mathrm{cal}}(Y)$) and **covariate shift** are left to future work. This creates an exact, non-overlapping division of labor with Lee et al. (`S3B-03`, §8 Table 2), which we verify directly on our archived **`EV-13b`** summaries and calibration digests (`epyc-inference-research/data/ev13b-review-f1-20260916/_summary.semantic.*.json` and `judge_calibration.*.digest.json`, read-only zero-inference computation):

#### A. Proof of Catastrophic Bias if MCAR `EIF`/`PPI` Are Applied Naively to `EV-13b`'s Existing Stratified Controls
`EV-13b`'s calibration set is **class-stratified** (`m1=97` positives, `m0=50` negatives $\Rightarrow \theta_{\mathrm{cal}} = 97/147 = \mathbf{0.6599}$), whereas true finding precision on `Qwen3.8-27B`'s 340–342 findings is $\theta_{\mathrm{test}} \approx \mathbf{0.314}$ — a **`+34.6 pp` label-prevalence shift**:

| `EV-13b` Precision Arm (`m1=97, m0=50`, `θ_cal=0.6599`) | Rogan–Gladen `θ̂_RG` (Shift-Invariant) | Naive Test-Only `CondCal` (`p̂·μ̂(1)+(1-p̂)·μ̂(0)`) | Naive `PPI` (`θ̄_cal + p̂_test - p̂_cal`) | Naive Pooled MCAR `EIF` (`Eq. 15`) |
|---|---:|---:|---:|---:|
| **`gemma-4-26B-A4B Q4_K_M`** (`q0=50/50`, `q1=96/97`, `p̂=107/342`) | **`0.3161`** | `0.3263` (**`+1.02 pp`** bias) | `0.3197` (**`+0.35 pp`** bias) | `0.4266` (**`+11.05 pp`** bias!) |
| **`Qwen3.6-35B-A3B-MTP Q8_0`** (`q0=48/50`, `q1=97/97`, `p̂=116/340`) | **`0.3137`** | `0.3343` (**`+2.06 pp`** bias) | `0.3276` (**`+1.38 pp`** bias) | `0.4326` (**`+11.88 pp`** bias!) |

*Exact bias algebra:* $\mathbb{E}[\hat{\theta}_{\mathrm{PPI}}] - \theta_{\mathrm{test}} = (2 - q_0 - q_1)(\theta_{\mathrm{cal}} - \theta_{\mathrm{test}})$ (reaching **`+10.38 pp`** at `q0=0.80, q1=0.90`!), while pooled `EIF` pulls $\hat{\theta}$ `30.2%` of the way toward $\theta_{\mathrm{cal}} = 0.6599$ (`+11.1–11.9 pp` bias even for a near-perfect judge!). **Rule: NEVER apply MCAR `EIF`, `PPI`, or `PPI++` to stratified or cross-model-reused calibration banks.**

#### B. Exact 95% CI Width Bounds Under an MCAR Audit Design (`EV-13b`, `EV-6c`, `EV-30`, `EV-JUDGE-FPR-1`)
What if EPYC instead labels an **i.i.d. MCAR subsample** of size $m=147$ from the actual evaluation population ($\theta_{\mathrm{cal}} = \theta_{\mathrm{test}}$)? Computing Chen et al.'s exact Prop. 1, 2, 4, 6, 7 formulas (`z=1.96`, 95% CI width in percentage points) alongside `S3B-03`'s Lang–Reiczigel CI and the full-oracle ($N=n+m$) and human-only ($m=147$) baselines:

| EPYC Evaluation Scenario (`θ`, `q0`, `q1`, `n`, `m`) | `S3B-03` LR-RG (Stratified `50/97`) | Asymptotic MCAR `RG` | MCAR `PPI` | **MCAR `EIF` / `PPI++` / `MLE`** | Ratio `RG / EIF` | Oracle All `N=n+m` Floor | Human-Only (`m=147`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`EV-13b` gemma-4 Prec** (`0.316`, `1.00`, `0.990`, `n=342, m=147`) | `11.66 pp` | `10.10 pp` | `10.00 pp` | **`8.38 pp`** | **`1.20×`** (`1.39×` vs LR) | `8.24 pp` | `15.03 pp` |
| **`EV-13b` Qwen3.6 Prec** (`0.314`, `0.96`, `1.000`, `n=340, m=147`) | `14.37 pp` | `11.84 pp` | `11.38 pp` | **`9.29 pp`** | **`1.27×`** (`1.55×` vs LR) | `8.24 pp` | `15.00 pp` |
| **`EV-13b` gemma-4 Rec** (`0.372`, `1.00`, `0.990`, `n=291, m=147`) | `12.66 pp` | `11.37 pp` | `11.26 pp` | **`9.20 pp`** | **`1.24×`** (`1.38×` vs LR) | `9.05 pp` | `15.62 pp` |
| **`EV-13b` Qwen3.6 Rec** (`0.374`, `0.96`, `1.000`, `n=291, m=147`) | `14.84 pp` | `12.83 pp` | `12.33 pp` | **`9.92 pp`** | **`1.29×`** (`1.50×` vs LR) | `9.06 pp` | `15.64 pp` |
| **`EV-JUDGE-FPR-1` Adversarial** (`0.315`, `0.80`, `0.90`, `n=340, m=147`) | — | `22.78 pp` | `16.57 pp` | **`12.54 pp`** | **`1.82×`** | `8.25 pp` | `15.02 pp` |
| **`EV-6c` / Arena-like Noisy** (`0.315`, `0.70`, `0.85`, `n=340, m=147`) | — | `31.75 pp` | `18.73 pp` | **`13.58 pp`** | **`2.34×`** | `8.25 pp` | `15.02 pp` |
| **Weak Judge (`S2B-02` / Chen Fig. 4)** (`0.315`, `0.60`, `0.60`, `n=340, m=147`) | — | `95.29 pp` | `22.53 pp` | **`14.84 pp`** | **`6.42×`** | `8.25 pp` | `15.02 pp` |
| **`EV-6c` Full Pool** (`0.315`, `0.80`, `0.90`, `n=3,806, m=147`) | — | `17.73 pp` | `13.20 pp` | **`11.46 pp`** | **`1.55×`** | `2.90 pp` | `15.02 pp` |
| **`EV-6c` Full Pool High-Acc** (`0.315`, `0.96`, `1.00`, `n=3,806, m=147`) | — | `6.30 pp` | `6.08 pp` | **`5.81 pp`** | **`1.08×`** | `2.90 pp` | `15.02 pp` |

**Three Decisive Conclusions for `eval-tower-program.md` (`DA-S3B-1` Upgraded by `S4-01`):**
1. **Bounding `EV-13b`'s `11.7–14.8 pp` CI:** Switching from stratified Lang–Reiczigel RG (`11.66–14.84 pp`) to MCAR `EIF`/`PPI++`/`MLE` shrinks `EV-13b` 95% CIs by **`1.38×–1.55×`** down to **`8.38–9.92 pp`** — sitting right against the **full-oracle $N=489$ binomial wall (`8.24–9.06 pp`)**! Therefore, **no estimator on earth** can resolve a `2.0 pp` marginal CI at `n ≈ 340, m = 147`; resolving a `2.0 pp` judge-swap delta requires either **paired per-finding McNemar/paired-EIF variance** (exploiting shared findings across the two judges) or `N ≳ 8,280` items.
2. **Massive Win on `EV-6c`, `EV-30`, and `EV-JUDGE-FPR-1`:** On realistic noisy or reward-hacked judges (`q0 ∈ [0.60, 0.80]`), MCAR `EIF`/`PPI++` cuts CI width **`1.55×–6.42×`** vs. Rogan–Gladen AND **strictly beats human-only evaluation (`11.46–14.84 pp` < `15.02 pp`)** everywhere that `S3B-03` Prop. 6.1 failed! Crucially, under **`EV-30` reward hacking**, conditional invariance $\Pr_{\mathrm{test}}(\hat{Y}\mid Y)$ fails (breaking RG), whereas a fresh **post-optimization MCAR anchor slice** preserves $\Pr_{\mathrm{cal}}(Y, \hat{Y}) = \Pr_{\mathrm{test}}(Y, \hat{Y})$ — making `S4-01` `EIF`/`PPI++` the *exact* valid, variance-optimal estimator for `EV-30`!
3. **Dual-Regime Design for `epyc-orchestrator/scripts/autopilot/judge_stats.py` (`DA-S3B-1` + `S4-01`):** Implement clean-room Python (MIT paper/R reference) exposing **both** regimes behind an explicit `calibration_design: Literal["stratified_or_shifted", "mcar_in_distribution"]` guard so the wrong estimator can never be called silently:
   - `stratified_or_shifted` → `S3B-03` Rogan–Gladen + Lang–Reiczigel CI + Prop. 5.2 `(m0, m1)` allocator (for reusable judge banks & `EV-13b` synthetic controls).
   - `mcar_in_distribution` → `S4-01` binary `EIF` / `PPI++(λ*)` + logit-transformed CI (with nonparametric category/spline `EIF` for ordinal/continuous rubrics, e.g., `coherence_judge_calibration.py` 4-class or 1–5 scores).

---

## 3. `S4-02` — `beamster/Qwen3.8-Flash-Next-Sushi-3bpw`: Live Metadata Audit, Supply-Chain Hygiene & Single-MI210 vs. EPYC `E22` Serving Feasibility

### 3.1 Live HuggingFace Checkpoint Audit (`sha: ee3d8044ff3e`, `2026-11-06`) — Zero Weight Shards Downloaded

We inspected the model card (`README.md`), HF API blob manifest (`?blobs=true`), `config.json` (`92.5 KB`), `tokenizer_config.json` (`17.9 KB`), `chat_template.jinja` (`8,952 B`), `generation_config.json`, `LICENSE` (`3,235 B`), and `model.safetensors.index.json` (`331.2 KB`) — **strictly zero `.safetensors` or `.bin` weight downloads**.

**Headline Discrepancy Caught vs. `S3A-03` (`ddalcu/sushi` docs):**
Earlier `ddalcu/sushi` docs (`S3A-03`) led us to assume `Sushi-3bpw` used `MCG K3 w15` (`KLD 0.1047`). Direct inspection of live `config.json` (repo `lastModified: 2026-11-06T12:51:36Z`, `sha: ee3d8044ff3ed973df9e42eeed0ce76cd2715285`) reveals the **actual updated recipe**:
```json
"expert_quant": {
  "format": "exl3",
  "k": 3,
  "codebook": "mcg",
  "window": 14,
  "out_scales": "svh",
  "source": "convert",
  "quantizer": "ldlq-rotated",
  "calibration": "imatrix-diagonal",
  "imatrix_sha256": "0ccd556feb976a22c335ff4b2db7cf93bb1af99422b6f8ef8c01342aa71d070e",
  "converter": "qwen4-exl3-2-upstream-skew"
}
```
- **Codeword window is `w14`, NOT `w15`**, with explicit output Hadamard scales (`out_scales: "svh"`), rotated LDLQ (`ldlq-rotated`), diagonal imatrix calibration (pinned by `imatrix_sha256`), and `qwen4-exl3-2-upstream-skew` converter! Every `EXL3-5` loader metadata table MUST bind `(k, codebook, window, out_scales)` from `config.json` / safetensors stamps rather than hardcoding `w15`/`w16`!

**Exact Repository & Tensor Layout (`221` files, `84,993,841,045` B = `79.16 GiB` total):**

| Shard / File Group | File Count | Exact Bytes | Size (GiB) | Placement | Precision / Contents |
|---|---:|---:|---:|---|---|
| `model-exl3-L{00..47}-{gate,up,down}.safetensors` | `144` | `45,770,467,888` | **`42.63`** | GPU HBM | EXL3 `k=3, mcg, w14, svh` (`512` experts × `2560×640` + `suh`/`svh`; `317,850,472` B/shard!) |
| `model-trunk-0000{1,2}-of-00002.safetensors` | `2` | `4,801,844,498` | **`4.47`** | GPU HBM | 8-bit affine dense (`g64` default + `323` `g128` overrides) + Qwen3-VL ViT (`333` keys in shard 1) |
| `model-exl3-mtp-L00-{gate,up,down}.safetensors` | `3` | `953,551,392` | **`0.89`** | GPU HBM | EXL3 `k=3, mcg, w14, svh` MTP routed experts (`512` experts) |
| `model-embed.safetensors` + `model-lm-head.safetensors` | `2` | `1,330,995,872` | **`1.24`** | GPU HBM | Token embedding (`0.63 GiB`) + 8-bit `g128` `lm_head` (`0.61 GiB`, untied `vocab_size=248,320`) |
| `model-mtp.safetensors` + `51` `model-NNNNN.safetensors` | `52` | `109,602,096` | **`0.10`** | GPU HBM | MTP dense/attention (`0.09 GiB`) + norms/conv1d/A_log/dt_bias (`0.01 GiB`) |
| **Subtotal GPU Weights (`203` safetensors, `3,070` tensors)** | **`203`** | **`52,966,461,746`** | **`49.33`** | **GPU HBM** | **100% resident in single `64 GiB` MI210 (`14.67 GiB` spare!)** |
| `ngram_table.bin` (`4-bit, group_size=32`) | `1` | `32,000,153,976` | **`29.80`** | Host RAM / SSD | Off-GPU 3-gram table (`ngram_vocab_size_base=20M`, `heads_per_ngram=8`); swappable with `95.4 GiB` BF16 table |
| Metadata, tokenizer (`vocab.json`, `tokenizer.json`, `merges.txt`), assets | `17` | `27,225,323` | `0.03` | Disk | `Qwen2Tokenizer`, `YaRN ×4` (`262,144 → 1,048,576`), `generation_config.json` (`T=1.0, top_k=20, top_p=0.95`) |

*Exact per-shard verification:* $512 \times (2560 \times 640 \times 3/8 + (2560 + 640) \times 2) = 317,849,600$ B + `872` B safetensors header = **`317,850,472` B** (exact match to HF API!).

### 3.2 Updated KLD Ladder & First Reasoning Benchmark (`LLMProbe Hard 50`)

- **Updated KLD (`16×512` raw prompts to first EOS = `7,186` positions, `kv8` vs. BF16 teacher; README notes Sushi-3bpw/4bpw ran on a later build than the rest):**
  - `Sushi-4bpw` (`63.68 GiB`, BF16 n-gram): **`0.0592`** (`92.89%` top-1) — `0.0654` with 4-bit n-gram; beats `83.97 GiB` oMLX `oQ5e` (`0.0625`).
  - **`Sushi-3bpw` (`49.33 GiB`, 4-bit n-gram):** **`0.1036`** (`90.31%` top-1; improved from `S3A-03`'s `0.1047`) — beats `69.21 GiB` oMLX `oQ4e` (`0.1370`, `88.87%`), `50.60 GiB` mlx-serve `iQ-MLX 3.3bpw` (`0.1987`, `86.28%`), and `75.60 GiB` TensorFold `4-bit g32` (`0.2074`, `85.01%`)!
  - **`Sushi-3bpw` + `Sushi-4bpw`'s `95.4 GiB` BF16 `ngram_table.bin`:** **`0.1006`** KLD (`-0.0030` free gain with zero extra VRAM!).
- **LLMProbe Hard 50 (`MMLU-Pro`, `OlympiadBench`, `LiveBench`, `NIST Juliet`):** **`82.0%`** (`41` correct, `7` incorrect, **`2` partial that hit the token cap**; `llmprobe 0.6.12`, `xhigh` effort, `12k` reasoning / `16k` output tokens, `kv8` + MTP). **Methodological caveats:** no matched BF16/Q8_0 baseline on the same 50 questions, single seed (50 items $\Rightarrow \pm 10.7$ pp binomial 95% CI), and the 2 token-cap partials provide no RTAQ `</think>` loop-rate telemetry — so **`QUANT-LOOPCHK-AND-GATE-1` remains mandatory** before any EPYC promotion.

### 3.3 Supply-Chain & License Hygiene Audit (`X1-01`/`X1-02`/`S2C`/`S3C-01` Checklist)

| Security / Governance Check | Result | Verified Evidence |
|---|---|---|
| **Weight Serialization Format** | **PASS** | `203/203` weight shards are `.safetensors` (zero `.pt`/`.pth`/`.pkl` pickle files; `ngram_table.bin` is raw binary lookup data). |
| **`config.json` `auto_map` / `trust_remote_code`** | **PASS** | Zero `auto_map` and zero `trust_remote_code` keys anywhere in `config.json` or `tokenizer_config.json`. |
| **Nested `model_type` Hygiene (`S3C-01` CVE-2026-93348)** | **PASS** | All 3 occurrences (`model_type='qwen4_exp'`, `text_config.model_type='qwen4_exp_text'`, `vision_config.model_type='qwen4_exp'`) match strict `^[A-Za-z_][A-Za-z0-9_]*$`. |
| **`chat_template.jinja` SSTI Audit (`S3C` rules)** | **PASS (1 UX note)** | `170` lines (`8,952` B), byte-identical to `tokenizer_config.json`. Zero Jinja2 SSTI gadgets (`__class__`, `__mro__`, `__subclasses__`, `__globals__`, `__builtins__`, `__import__`, `cycler`, `joiner`, `lipsum`, `|attr`). Only standard `raise_exception(...)` checks + Qwen3.8 `<think>`/`<tool_call>` XML. **UX note:** defaults to `reasoning_effort='xhigh'` when `enable_thinking` is unset/true (set `low`/`medium` or `enable_thinking=false` for bounded latency!). |
| **License (`LICENSE`, `qwen-community-1.0`)** | **RESTRICTED (Internal OK)** | **NOT Apache-2.0.** Clause 1 requires UI model-name display above `100M` MAU or `US$20M`/mo revenue; **Clause 2 requires a separate Qwen license for commercial "Model as a Service" or "AI Work Assistant" businesses**, while explicitly carving out **internal Use** (*"shall not apply to the licensee's internal Use ... provided that such Use does not make the Software, its outputs, or its underlying model capabilities available to any third party"*). Clear for EPYC internal research; flag if commercialized. |
| **Runtime Loader Compatibility** | **BLOCKED ON `EXL3-3..6`** | Explicitly **`sushi` only** (Apple Silicon `macOS 26.2+`); does NOT load in `transformers`, `vLLM`, `mlx-lm`, `exllamav3`, or stock `llama.cpp`. Requires our `INF-80` `EXL3-3..6` loader + `qwen4_exp` `safetensors` adapter (`k=3, mcg, w14, svh` + `ngram_table.bin`). |

### 3.4 MI210 (`gfx90a`, `64 GiB`) vs. EPYC 9655 Zen 5 (`E22`, `1.13 TB`) Serving Feasibility

Q38FN has `48` layers (`12` full attention + `36` GDN linear attention) + `1` full-attention MTP layer (`num_key_value_heads=2`, `head_dim=256`, QSA `indexer_kv_heads=1, indexer_head_dim=128`, GDN `48×128×128` fp32 state = **`112.2 MiB/slot`**):

- **Single `64 GiB` MI210 HBM2e (`1,638.4 GB/s`) — THE KILLER LANE:**
  - `49.33 GiB` total weights (incl. MTP + ViT) leaves **`14.67 GiB` spare HBM2e** (`~15.1+ GiB` if text-only skips ViT).
  - **128K context (`4 × 32K` unified slots, lossless FP16 KV + FP16 indexer + 4× GDN states):** `3.25 + 0.41 + 0.44 =` **`4.09 GiB`** → **`10.58 GiB` free** for compute buffers & ROCm runtime!
  - **262K native context (`1` slot, `kv8` + FP16 indexer + GDN):** **`4.17 GiB`** (`10.50 GiB` spare). At **1M YaRN context** (`kv8` + `q8` indexer), cache reaches `14.73 GiB`, exceeding `14.67 GiB` by `60 MiB` (requiring `Sushi-2.6bpw` `43.95 GiB` or omitting ViT/MTP for 1M solo).
  - **RAM-Resident Lossless BF16 N-Gram Synergy:** Our `1.13 TB` EPYC host pins even `Sushi-4bpw`'s **`95.4 GiB` BF16 `ngram_table.bin`** in just **`8.2%` of RAM** (or `29.8 GiB` 4-bit in `2.6%`) — eliminating SSD latency completely with `<2 µs/tok` PCIe lookup (`5–40 KB/tok` over `26 GB/s` PCIe Gen4) and buying the `0.1036 → 0.1006` KLD win for free!
  - **Projected Decode Throughput (`5.58 GB/tok` active = `~4.69 GB` dense + `0.894 GB` active K3 routed experts):** Raw MI210 HBM ceiling = **`293.6 tok/s`** (`~147–191 tok/s` at 50–65% HBM efficiency without MTP; **`~350–450+ tok/s`** projected with MTP `[PROJECTION]`).
- **EPYC 9655 Zen 5 (`E22`, `485.9–539.3 GB/s`) — NOT THE EXL3 TARGET:**
  - Raw bandwidth ceiling is `87.1–96.6 tok/s`, **but** our own `EXL3-6c5` CPU measurement (`quantization-and-low-bit.md:120`) proved EXL3 3.05 bpw is **compute-bound** on Zen 5 (`-30.9%` `pp5` vs. `UD-IQ4_XS` due to 7-stage FWHT-128 + FP32 FMA vs. `GGML_IQK=1` `vpdpwssd`). On CPU, keep `UD-IQ4_XS`/`IQ4_NL`; route `EXL3-3..6` squarely at **single-MI210 Q38FN residency**!

---

## 4. `S4-03` — Merged Upstream `ggml-org/llama.cpp` PR `#32217`: Exact Inkling-2 Architecture Audit & `#32217` vs. `#32187` Schema Diff

### 4.1 Merged Scope, Commit Metadata & Exact `1,092`-Tensor Schema

- **PR Metadata:** `ggml-org/llama.cpp#32217` — *"feat: add Inkling 2 support (text + vision)"* by `pwilkin` (`Assisted-by: Codex`), merged into `master` by `ngxson` on **`2026-11-14T23:51:32Z`**, merge commit **`5c008e00085f4d3e394f9a1be649284999de1326`** (head `8847616cddd4` onto base `a956a852c9c8`), **`42` commits**, **`45` files**, **`+1,667 / -30` lines** (`156.5 KB` diff).
- **Explicit Scope Boundaries:** Pure non-looped `LLM_ARCH_INKLING2` (`Inkling-2-Small`, `315`-LOC `src/models/inkling2.cpp`) + still-image & temporal-frame-mean vision encoder (`33`-LOC `tools/mtmd/models/inkling2v.cpp`: ViT with CLS token, learned bilinear-resized position embeddings, 2D axial RoPE `theta=10000`, patch merge, 2-layer `GELU_ERF` projector). **Zero** new GGML ops, **zero** DSpark speculator code (deferred to `#32218`), **zero** Inkling-2-Mini 3-pass loop metadata (deferred to `#32694` / `intake-2812`), and **zero** chat template/parser files!
- **Exact `1,092`-Tensor Count Derivation (`Inkling-2-Small`, `L=48` = `40` SWA + `8` global, with `ffn_exp_probs_b`):**
  - `5` global (`token_embd`, `token_embd_norm`, `output`, `output_norm`, `output_res_query`)
  - `+ 40 × 21` SWA layers (`wq, wk, wv, wo, wqkv_gate, attn_rel, attn_rel_bias, attn_q_clip, attn_rel_clip, attn_sink_proj, attn_k_conv, attn_v_conv, attn_post_conv, ffn_post_conv, ffn_res_query, ffn_norm, ffn_gate_inp, ffn_exp_probs_b, ffn_gate_up_exps, ffn_down_exps` + `attn_norm`) `= 840`
  - `+ 8 × 25` global layers (`20` common + `attn_{q,k,v}_inp_norm` + `attn_{k,v}_conv_proj`) `= 200`
  - `+ 47` (`attn_res_query` on layers `i > 0`, absent on `i = 0`)
  - **Total = `5 + 840 + 200 + 47 = 1,092` tensors exact!**
- **Streaming NVFP4 / MXFP8 Conversion (`conversion/inkling2.py`, `327` LOC, commit `6c09717`):** Decodes per-layer `nvfp4_nearest` (`uint8` + `float8_e4m3fn` scales + `amax`/`outer_scale_denominator`) and `mxfp8_nearest` (`float8_e4m3fn` + `uint8` UE8M0) in `128`-row `LazyChunkedTensor` chunks (reordering interleaved `w13` rows & scales into fused `ffn_gate_up_exps`). Real `384×4608×4608` `w13` peaks at **`2.25 MiB` F32 chunk** instead of `30.375 GiB` expanded (`~370 MiB` full-model metadata), matching pinned vLLM decode bit-for-bit with CPU prefill/decode logits within **`3.1e-6`** abs error and `100%` argmax match.

### 4.2 Exact Code-Verified Schema & Implementation Diff: Merged `#32217` (`S4-03`) vs. Closed `#32187` (`S3A-01`)

| Dimension | Merged `#32217` (`pwilkin`, `5c008e00085f`) — **Canonical `INK2-PORT-1a`** | Closed `#32187` (`danielhanchen`, `S3A-01`) — **Incompatible** | Actionable Impact on `INK2-PORT-1` & `INK2-PORT-2a` |
|---|---|---|---|
| **Small Tensor Count & MoE Layout** | **`1,092` tensors**; **fused `ffn_gate_up_exps`** (`{n_embd, 2*n_ff_exp, n_expert}`) dequantized from NVFP4/MXFP8 into standard GGUF outtype | `1,260` tensors; split `ffn_gate_exps` / `ffn_up_exps` + native `block_nvfp4` + per-expert `.scale` tensors | Reject any early `#32187` GGUFs; standard GGUF quants on `#32217` do NOT hit `#32187`'s unscaled NVFP4 F16 overflow (keep F32 acc guard only if native NVFP4 loaded later). |
| **Relative Attn & Norm Names** | `attn_rel`, `attn_rel_bias`, `attn_rel_clip`, `attn_{q,k,v}_inp_norm` | `attn_r`, `attn_rel_proj`, `attn_r_clip`, `attn_{q,k,v}_in_norm` | 100% schema-incompatible; `INK2-PORT-1a` MUST use `#32217` `LLM_TENSOR_NAMES` (`17` new entries). |
| **Short-Conv & Attn-Res Names** | `attn_{k,v}_conv`, `attn_{k,v}_conv_proj`, `attn_post_conv`, `ffn_post_conv`, `{output,attn,ffn}_res_query` | `shortconv_{k,v}`, `shortconv_{k,v}_dyn`, `shortconv_{attn,mlp}`, `{output,attn,ffn}_res_score` | Same `4` conv streams packed into one `n_sconv_channels = 2*kv + 2*n_embd` recurrent state (`llm_arch_supports_rs_rollback = true`, `supports_mixed_batch = false`). |
| **GGUF KV Metadata Keys** | **`7` generic `LLM_KV` keys** (`vocab_size_unpadded`, `attention.relative_{length,extent,clip}`, `attention.qk_clip`, `attention.log_scale_{floor,alpha}`) + reused upstream keys (`situ_beta`, `attn_res.block_size`) | `15` Inkling-specific keys (`%s.d_rel`, `%s.rel_extent`, `%s.unpadded_vocab_size`, etc.) | **Hazard:** `conversion/inkling2.py` copies `log_scaling_n_floor` verbatim — check every GGUF has **`8192`**, NOT stale `128000` (`S3A-02` `1df2d97d45`)! |
| **Quantization Exclusions (`llama-quant.cpp`)** | **ONLY 4 suffixes kept F32:** `_conv.weight`, `_clip.weight`, `_res_query.weight`, `attn_rel_bias.weight` (**`attn_sink_proj.weight` & `attn_{k,v}_conv_proj.weight` ARE QUANTIZED!**) | **5 patterns kept F32:** `shortconv_*` (incl. `_dyn`), `attn_rel_proj.weight`, `_clip.weight`, `_res_score.weight`, **`attn_sink_proj.weight`** | **CRITICAL CATCH for `INK2-MEAS-2`:** Audit `attn_sink_proj.weight` (directly shifts softmax denominator!) & `_conv_proj.weight` quantization sensitivity before aggressive sub-4-bit `AD-IQ3_S`! |
| **Final Logits & Vocab Padding** | `GGML_PREC_F32` on `model.output`, `cap*tanh(x/cap)`, **`ggml_view_2d` slice** to `n_vocab_unpadded` | Masks padded vocab logits to `-INFINITY` | Cleaner in `#32217` (no trailing `-INF` columns in `t_logits`); verify `n_vocab_unpadded == vocab.n_tokens()` guard. |
| **Flash Attention & HIP/CPU Path** | **Algebraic sink folding** (`exp(s-t)/(1+sum exp(s-t))`) into **materialized 4D F16 `fa_mask`** (`[n_kv, n_tokens, nh, streams]`); updates shared `ggml-cuda/fattn*.{cu,cuh}` (`nb32 -> int64_t`, `+ nb32*(head%ne32)`, disables `scan_mask`, `use_gqa_opt`, `kv_rows`) | Custom NVIDIA Turing+ inline-PTX `fattn-banded.cu` (zero HIP accel) + `69437b7` SWA-wrap KV `GET_ROWS` gather | `#32217` compiles on **both CUDA and HIP** out of the box, **BUT** 4D `fa_mask` explodes to `4–8 GiB` at `32K×2K` (`INK2-PORT-1e` `#32752` chunked mask & `INK2-PORT-2a` `#32740` indexed-bias FA fix this!) and bypasses CPU `iqk` (`mask->ne[2] != 1` → `INK2-PORT-2b`)! |
| **Chat Template / Parser & Vocab** | **ZERO chat parser / Jinja files** (`llama-vocab.cpp` adds 5-line `tokenizer_pre=="inkling2"` → `GPT4O`, `special_bos_id=NULL`) | Full `common/parsers/inkling.cpp` PEG parser + `Inkling2.jinja` | **MISSING PREREQUISITE GAP IN `INK2-PORT-1a..1f`:** PR `#32217` timeline (`924e776`) proves Inkling-2-Mini tool calls require **`#32366`** (`jinja: tojson sort_keys=true` — throws without it!) and **`#32381`** (Inkling chat parser)! |
| **Graph Budget & Loop Support** | `graph_max_nodes = max(1024, 32 * n_tensors())`; **ZERO loop metadata** (Small only) | Same non-looped Small only | Confirms `INK2-PORT-1a` (`#32217`) + `INK2-PORT-1c` (`#32694` loop) split; also add `#32366` + `#32381` check before `INK2-MEAS-1` / `INK2-INKBLOT-SLOTS`! |

---

## 5. Actionable Next Steps (Staged Recommendations Only — No Live Handoffs Modified)

1. **`EVL-14` (`eval-tower-program.md`, upgrades `DA-S3B-1`) — Dual-Regime `judge_stats.py` (`S4-01` + `S3B-03`, `non-inference`, P0):**
   - Implement clean-room Python `epyc-orchestrator/scripts/autopilot/judge_stats.py` supporting **two explicitly gated calibration regimes** (`stratified_or_shifted` → Lee et al. `S3B-03` Rogan–Gladen + Lang–Reiczigel CI + Prop. 5.2 allocator; `mcar_in_distribution` → Chen et al. `S4-01` binary `EIF`/`PPI++(λ*)` + logit-transformed CI + nonparametric category/spline `EIF` for ordinal/continuous scores).
   - Add an automated unit-test guard verifying that calling MCAR `EIF` on `EV-13b`'s stratified `(m1=97, m0=50)` digest is refused (preventing the `+11.1–11.9 pp` bias), while wiring MCAR `EIF`/`PPI++` onto `EV-6c`, `EV-30` post-optimization anchor slices, and `EV-JUDGE-FPR-1` (`1.55×–6.42×` CI shrinkage over RG).
2. **`INF-80` (`quantization-and-low-bit.md`, `EXL3-3..6`) — Lock Live `S4-02` `Q38FN` `w14` Pack Spec for Single-MI210 Target (`non-inference`, P1):**
   - Update `EXL3-5` loader/metadata spec to bind `(k=3, codebook='mcg', window=14, out_scales='svh', quantizer='ldlq-rotated', imatrix_sha256)` directly from `config.json` + safetensors stamps (correcting `S3A-03`'s `w15` assumption).
   - Designate `Q38FN` `Sushi-3bpw` (`49.33 GiB` GPU weights + `95.4 GiB` RAM-pinned BF16 `ngram_table.bin`, KLD `0.1006`, `14.67 GiB` spare HBM2e on 1× MI210) as the primary MI210 EXL3 consumer once `EXL3-3a` (`Exl3GemmParity`) closes, gated by `QUANT-LOOPCHK-AND-GATE-1` (given `2/50` Hard-50 token-cap partials and `qwen-community-1.0` internal-use-only license check). Keep CPU Q38FN on `UD-IQ4_XS`/`IQ4_NL`.
3. **`EVL-02` (`model-evaluation-queue.md`, `INK2-PORT-1a..1f` & `INK2-PORT-2a`) — Close 3 Concrete `#32217` Porting Gaps (`non-inference`, P1):**
   - Audit whether our `llama.cpp-experimental-inkling2-20261122` base (champion `C18`) already contains **`#32366`** (`jinja: tojson sort_keys=true`) and **`#32381`** (Inkling chat parser); if absent, add them beside `INK2-PORT-1f` so tool-calling prompts on `Inkling-2-Mini` (`INK2-MEAS-1` / `INK2-INKBLOT-SLOTS`) do not throw at Jinja render.
   - During `INK2-PORT-1a` / `INK2-MEAS-2`, verify whether `attn_sink_proj.weight` and `attn_{k,v}_conv_proj.weight` should be kept F32 under sub-4-bit quants (`AD-IQ3_S`), and assert `attention.log_scale_floor == 8192` (not stale `128000`) on any converted GGUF.
   - Note that `#32217`'s `fattn*.{cu,cuh}` `nb32 -> int64_t` + per-head mask indexing gives a free correctness-reference HIP FA baseline (albeit with multi-GiB 4D mask overhead) to validate `INK2-PORT-2a`'s `#32740` compact indexed-bias FA (`src[8]`/`src[9]`) against!

---

## 6. Wave-Cap-4 Closure Table (`surfaced_sources: []`)

Per Wave Cap 4, **zero** new expansion sources are staged in `surfaced_sources`. Every notable citation uncovered during Sweep 4 is formally recorded below as a Wave-Cap-4 decline:

| Citation / Resource | Discovered In | Disposition | Closure Rationale |
|---|---|---|---|
| `github.com/yiqunchen/debias-llm-as-a-judge` (MIT, `debiasLLMReporting` v0.0.1 R package) | `S4-01` | **Wave-Cap-4 Decline** (audited inline) | License (`MIT`) and package structure verified inline inside `S4-01`; EPYC needs Python (`judge_stats.py`), not R. |
| Angelopoulos et al. (2023a, 2023b `arXiv:2311.01453` *PPI++*) & Ji et al. (2025) *RePPI* & Xu et al. (2025 `arXiv:2502.17741`) | `S4-01` | **Wave-Cap-4 Decline** | Exact binary & nonparametric EIF/PPI++ estimators and proofs are already unified and verified in `S4-01`. |
| `beamster/Qwen3.8-Flash-Next-Sushi-4bpw` (`63.68 GiB`, KLD `0.0592`, `95.4 GiB` BF16 `ngram_table.bin`) | `S4-02` | **Wave-Cap-4 Decline** | `63.68 GiB` leaves `<0.32 GiB` on `1× 64 GiB` MI210 (unusable solo until 2nd GPU arrives); its `95.4 GiB` BF16 `ngram_table.bin` swap is already documented in `S4-02`. |
| `ddalcu/Qwen3.8-Flash-Next-MLX-Serve-{mixed-4-8bit,iQ-MLX-3.3bpw}` | `S4-02` | **Wave-Cap-4 Decline** | Strictly Pareto-dominated in KLD/GiB by `Sushi-3bpw`/`4bpw` (and Apple MLX-only). |
| `ggml-org/llama.cpp#32366` (`tojson sort_keys=true`), `#32381` (Inkling chat parser), `#32218` (Inkling-2 DSpark), `#32294` (image block placement) | `S4-03` | **Wave-Cap-4 Decline** (flagged as `INK2-PORT-1` prerequisite check) | Small upstream follow-up PRs; `#32218` is already tracked in `INK2-PORT-2d`, and `#32366`/`#32381` are directly captured as an `INK2-PORT-1` prerequisite audit item in `S4-03`. |
