# Unified Local Qwen3.8-27B Tune & Model-Merging Foundations (Cluster E Deep Dive)

**Date:** 2026-11-30
**Sweep:** 2026-11-30 Research Intake — Sweep 1, Cluster E (`E-01`..`E-12`, 12 primary sources, `read_depth: FULL`)
**Baseline Hardware Era:** `E22-cpu-membw-ddr5-5600-20261129` — AMD EPYC 9655 (96C/192T Zen 5, 1.13 TB DDR5-5600, `485.9–539.3 GB/s` 96T DF-interleave ON) + AMD Instinct MI210 (`gfx90a`, 64 GB HBM2e, ROCm 6.2)
**Production Baseline:** Frozen `v10` (`ffc1bac82`), serving `Qwen3.8-27B` (`qwen35` 3:1 Gated-DeltaNet / Gated-Attention hybrid, 64 decoder layers + 1 MTP layer) with DFlash2 (`2.38×`, ~72 tok/s on MI210)
**Governance Posture:** Prepared under `AGENTS.md` ruling (b) (staged outside `/workspace/` for owning-session Stage-4 application) and 2026-11-29 reset directives (`vidya-belief-quarantine`: no `VB-*-WIRE` tasks; bounded keeper smoke specs).
**Operator Steering Implemented:** Fold all 12 sources into **ONE Unified Local Qwen3.8-27B Tune Pipeline** (zero-rewrite parameterized for `Qwen4-27B`); **do NOT propose testing each community model separately**; enforce the **2026-10-27 operator exclusion of Qwopus** strictly unless explicitly lifted.

---

## 1. Executive Summary & Seven Load-Bearing Stage-2 Discoveries

Primary-source inspection of all 12 URLs — including raw `README.md`, `config.json`, `EDIT_SPEC.json`, `abliteration_metadata.json`, `chat_template.jinja`, 1,199-key `model.safetensors.index.json` schemas, 64 KB HTTP-ranged GGUF headers (zero weight downloads), full `arcee-ai/mergekit` (`0f1423e`) & `conceptcountry/weight-space-programming` (`01b8389`) source trees, and all four foundational papers (`2212.04089v3`, `2306.01708v2`, `2311.03099v3`, `2203.05482v3`) — uncovered **seven load-bearing architectural findings** that fundamentally reshape the unified pipeline:

1. **Signal-3.8-27B (`E-03`/`E-04`) edits ONLY ONE TENSOR: `lm_head.weight` (`\|\Delta\|_F / \|W\|_F = 4.1%`).** Every other tensor (all 64 hybrid decoder layers, embeddings, norms, vision encoder, and MTP head) is claimed byte-identical to `Qwen/Qwen3.8-27B`. **Consequence:** A naive `mergekit` recipe that freezes `lm_head.weight` from base while merging Signal-3.8-27B + base silently **discards 100% of Signal-3.8-27B** and outputs unmodified base weights! Signal's delta must be blended explicitly on `lm_head.weight` ($W'_{\text{head}} = W^{\text{base}}_{\text{head}} + \beta \Delta_{\text{Signal}}$), where it composes with **zero tensor overlap** against `qwen-concept-27b`.
2. **`ConceptCountry/qwen-concept-27b` (`E-01`/`E-02`) edits ONLY 9 EVEN `linear_attention` (GDN) `mlp.down_proj` layers (`[32, 34, 36, 38, 40, 42, 44, 46, 48]`), NOT full-attention layers.** The edit is a gradient-free rank-1 additive write ($W \leftarrow W + \alpha n_w d u^T / \|u\|^2$, $\alpha = 0.1$, $\|\Delta W\|_F/\|W\|_F \approx 0.40\text{–}0.57\%$) extracted from 288 MATH train forward passes. A norm-matched orthogonal random control straddles zero across GPQA Diamond, LiveCodeBench v6, and IFBench, proving the effect is genuinely directional rather than perturbation noise. **Two catches surfaced by our audit:** (a) ranged GGUF header inspection revealed that the **exact benchmarked `qwen-concept-27b-Q8_0.gguf` has `851` tensors (`block_count=64`, NO MTP head)** while the unbenched `Q4_K_M` has `866` tensors (`block_count=65`, `nextn_predict_layers=1`), and (b) **4 of the 9 edited layers (`32, 34, 36, 38`) fall directly inside Cluster D `Looped-Qwen3.8-27B`'s looped core (`layers 24..39`)**, meaning naive $T=3$ looping executes those 4 rank-1 writes $3\times$ per token unless loop-compensated!
3. **`arcee-ai/mergekit` @ `0f1423ecf0f0` (`E-08`) lacks a native `qwen3_5.json` definition but auto-infers `Qwen3_5ForConditionalGeneration` with four code-verified caveats.** `arch_info_for_config()` misses `Qwen3_5ForConditionalGeneration` and falls through to `infer_architecture_info()` (`mergekit/architecture/auto.py:178-304`), which splits the 1,199 keys into 4 modules (`model.language_model.layers`, `model.visual.blocks`, `mtp.layers`, `default`) and marks heterogeneous 3:1 `linear_attn.*` (48L) and `self_attn.*` (16L) templates `optional=True` so `plan_tensor()` handles the hybrid stack cleanly while streaming 1 shard/model on CPU (`<25 GB` peak RSS on our 1.13 TB EPYC host). **Four concrete gotchas verified in code:** (i) top-level YAML `slices:` crashes on multi-module inferred models (`plan.py:106-111` — must use `models:` or `modules:`); (ii) `tagalong_files` is empty, dropping `preprocessor_config.json` and `vocab.json`; (iii) `_model_out_config()` requires `transformers >= 5.x` (`qwen3_5`), which is NOT installed in our orchestrator `.venv`; and (iv) `mergekit-pytorch` (`merge_raw_pytorch.py:57`) calls `ShardedTensorIndex.from_file()` and cannot read sharded 18-file BF16 safetensors directories! Cleanest fix: invoke `mergekit.merge_methods.merge_tensors()` directly (or thin `qwen3_5.json` + streaming `safetensors.safe_open`) inside our single CPU-streaming Python pipeline script.
4. **Hard Operator Exclusion on `Jackrong/Qwopus3.8-27B-Flash` (`E-05`/`E-06`) is reinforced by three independent technical defects.** The operator explicitly cancelled Qwopus on 2026-10-27 (*"We are not using Qwopus... do not download"*; `speculative-decoding.md:1551`, `model-evaluation-queue.md:618`). Zero-download inspection confirms: (i) its `chat_template.jinja` (`4,718 B`, sha256 `f2e03cfd...`, byte-identical to `Qwopus3.6-27B-Coder` in `intake-924`) switches tool calls from stock Qwen3.8 XML (`<function=NAME><parameter=P>`) to JSON (`{"name": ..., "arguments": ...}`), creating a live harness parse confound; (ii) MMLU-Pro regresses `-1.45 pp` (`92.73% -> 91.28%`, n=2,500) with a self-disclosed Python indentation bug and a single-draw 13/14 SWE battery (T07 non-termination loop on 2/7 retries); and (iii) in-house measurements already proved base-trained DFlash2 acceptance collapses to `0.356` on Qwopus (`speculative-decoding.md:1563`). Qwopus stays **disabled by default** (`--enable-qwopus` hard-gated on explicit operator lift of the 2026-10-27 exclusion).
5. **`OBLITERATUS/Qwen3.8-27B-OBLITERATED` (`E-07`) self-reports `kl_divergence = 0.9624` and `spectral_certification: "RED"` — proving pre-abliterated weights MUST NEVER be merged.** `abliteration_metadata.json` reveals 5-direction whitened SVD across 39 layers (`25..63`, `refinement_passes: 3`) with `use_kl_optimization: false`, `cot_aware: false`, and `harmless_pc_count: 0`, incurring `-2.12 pp` MMLU (`-3.3 pp` STEM), mandatory `temp=0` + `repetition_penalty=1.15` loop workarounds, and a stripped 506-byte `chat_template.jinja` that deletes all tool-calling and vision tags. Cross-referencing `intake-2202` (Arditi et al. `KL < 0.1` filter) and Cluster B (`maya-inkling-mini`: per-quant, per-visit dual `none+high` orthonormal banks yielding code KLD `0.028–0.071` and `0.000000` DSpark parity drift) establishes that **post-merge, per-quant, per-loop-visit Arditi refusal-direction refitting (Stage 4)** strictly dominates merging pre-abliterated weights.
6. **DARE (`E-11`, §4.6) has a hard $|\Delta w| \lesssim 0.002$ validity boundary that gates our Stage 0 `weight_delta_geometry` preflight.** DARE drops 90–99% of SFT delta parameters cleanly when $|\Delta w| \le 0.002$, but collapses catastrophically (`63.4 -> 0.0` at `p = 0.1`!) when deltas reach `0.01–0.03` (continual pretraining / heavy RL). Combined with TIES-Merging (`E-10`, sign conflict reaching ~80% without top-20% trimming), Task Arithmetic (`E-09`, high-LR barrier sensitivity), and Model Soups (`E-12`, Greedy Soup validation-monotonic admission), this yields an **exact algorithmic selector** driven by our existing in-house `epyc-inference-research/scripts/benchmark/weight_delta_geometry.py` (`f640286a`) before any merge executes.
7. **Dual-Device Hardware Split (`EPYC 9655` + `MI210`) turns a multi-day multi-GPU workflow into a bounded single-box pipeline.** Stages 0–1 (delta geometry + CPU streaming BF16 safetensors merge + rank-1 `down_proj` patch + GGUF conversion/quantization) run **100% CPU-only on EPYC 9655** (`1.13 TB DDR5-5600`, `485–539 GB/s` 96T, `<25 GB` peak RSS or OS-page-cached at ~160 GB, zero MI210 contention). Stages 2–6 (288-pass optional WSP refit, KLD/loop smoke gate, Arditi refusal-direction capture, Looped adapter smoke, and single end-of-pipeline DFlash2 recalibration with Cluster B SpecZip compressed hidden-state cache in EPYC RAM) execute cleanly on the single **MI210 64 GB HBM2e** (at Q8_0 ~27 GB or BF16 layer-streamed, with zero duplicate drafter training runs).

---

## 2. Master Audit Matrix (All 12 Assigned Sources)

| ID | Source | Type | Pinned Revision / SHA | Verdict | Cred | Read Depth | Pipeline Role |
|---|---|---|---|---|---:|---|---|
| **E-01** | `ConceptCountry/qwen-concept-27b` | repo (HF) | `4c963730` (2026-11-08) | `adopt_patterns` | 4 | `FULL` | Stage 2 reference artifact (`EDIT_SPEC.json`: 9 GDN `down_proj` rank-1 writes, $\alpha=0.1$) |
| **E-02** | `concept.country/research/weight-space-programming` | blog/paper | v1 2026-11-08 · repo `01b8389d` | `adopt_patterns` | 4 | `FULL` | Stage 2 exact algorithm ($W \leftarrow W + \alpha n_w d u^T/\|u\|^2$) + norm-matched control methodology |
| **E-03** | `agentionai/Signal-3.8-27B-GGUF` | repo (HF) | `44831a2e` (2026-11-23) | `adopt_patterns` | 3 | `FULL` | Updated 2026-09-13 metrics (`-41%` think, MTP d3 `39->45%` / `72->94%`), KV `q8_0` + `--no-spec-draft-backend-sampling` guard |
| **E-04** | `agentionai/Signal-3.8-27B` | repo (HF) | `fb4a0545` (2026-11-23) | `adopt_patterns` | 3 | `FULL` | Stage 1 primary parent (**`lm_head.weight`-only**, 4.1% delta norm, 100% orthogonal to trunk!) |
| **E-05** | `Jackrong/Qwopus3.8-27B-Flash-GGUF` | repo (HF) | `002f131b` (2026-11-07) | `not_applicable` *(excl.)* | 2 | `FULL` | **HARD EXCLUDED** per 2026-10-27 operator ruling; optional `--enable-qwopus` only if lifted |
| **E-06** | `Jackrong/Qwopus3.8-27B-Flash` | repo (HF) | `0f6553d5` (2026-09-06) | `not_applicable` *(excl.)* | 2 | `FULL` | **HARD EXCLUDED** per 2026-10-27 operator ruling; JSON template confound + MMLU-Pro `-1.45 pp` + Python indent bug |
| **E-07** | `OBLITERATUS/Qwen3.8-27B-OBLITERATED` | repo (HF) | `a58c3b53` (2026-08-24) | `not_applicable` *(neg. ref)* | 3 | `FULL` | Stage 4 negative benchmark bar (`-2.12 pp` MMLU, `KL=0.9624`, `RED` cert, stripped 506 B template — DO NOT MERGE) |
| **E-08** | `arcee-ai/mergekit` | repo (GH) | `0f1423ec` (`main`) | `adopt_component` | 5 | `FULL` | Stage 1 CPU-streaming merge engine (`mergekit.merge_methods` API / auto-inferred `qwen3_5` with 4 caveats fixed) |
| **E-09** | `arXiv:2212.04089v3` — Task Arithmetic | paper (ICLR 2023) | `2212.04089v3` (2023-03-31) | `adopt_patterns` | 6 | `FULL` | Theoretical basis for $\tau_t = \theta_{\text{ft}} - \theta_{\text{pre}}$, negation, orthogonality, LR sensitivity |
| **E-10** | `arXiv:2306.01708v2` — TIES-Merging | paper (NeurIPS 2023) | `2306.01708v2` (2023-10-27) | `adopt_patterns` | 6 | `FULL` | Stage 1 multi-parent trunk merge rule (Trim top-20% → Elect magnitude-weighted sign → Disjoint Mean) |
| **E-11** | `arXiv:2311.03099v3` — DARE | paper (ICML 2024) | `2311.03099v3` (2024-06-13) | `adopt_patterns` | 6 | `FULL` | Stage 0 $|\Delta w| \le 0.002$ validity gate + Stage 1 stochastic drop/rescale plug-in for small-delta SFT parents |
| **E-12** | `arXiv:2203.05482v3` — Model Soups | paper (ICML 2022) | `2203.05482v3` (2022-07-01) | `adopt_patterns` | 6 | `FULL` | Stage 3 Greedy-Soup monotonic admission gate + Eq. 1 curvature/variance lens + calibration caveat |

### Zero-Download Structural Verification Matrix (Safetensors + GGUF Ranged Headers + Chat Templates)

All structural checks below were executed strictly via HuggingFace raw JSON metadata and 64 KB HTTP `Range: bytes=0-65535` header reads (**zero model weights downloaded**):

| Model Repo | BF16 Keys (vs Stock 1,199) | `config.json` Diffs vs Stock | `chat_template.jinja` Size & SHA-256 (prefix) | Tool-Call Wire Format | Inspected GGUF File | GGUF `tensor_count` | `block_count` / `nextn_predict_layers` | MTP Status |
|---|---:|---:|---|---|---|---|---|---|
| `Qwen/Qwen3.8-27B` *(stock ref)* | 1,199 (`0/0`) | 0 | 9,004 B (`af16f654`) | **XML** (`<function=NAME>`) | *(ref)* | *(866 w/ MTP)* | 65 / 1 | Native |
| `ConceptCountry/qwen-concept-27b` (`E-01`) | 1,199 (`0/0`) | **0** (`bf16/config.json`) | 8,952 B (`c3cf9e34`) | **XML** (equiv. to stock\*) | `qwen-concept-27b-Q8_0.gguf` | **851** | **64 / absent** | **ABSENT in benched Q8_0!** |
| `ConceptCountry/qwen-concept-27b` (`E-01`) | 1,199 (`0/0`) | **0** | 8,952 B (`c3cf9e34`) | **XML** (equiv. to stock\*) | `qwen-concept-27b-Q4_K_M.gguf` | **866** | **65 / 1** | Present in unbenched Q4_K_M |
| `agentionai/Signal-3.8-27B` (`E-03`/`E-04`) | 1,199 (`0/0`) | **0** | 8,952 B (`c3cf9e34`) | **XML** (equiv. to stock\*) | `Q8_0` & `AP-Q4_K_XL` | **866** | **65 / 1** | **Present** |
| `Jackrong/Qwopus3.8-27B-Flash` (`E-05`/`E-06`) | 1,199 (`0/0`) | 7 (`use_cache=False`, `unsloth_version`) | **4,718 B (`f2e03cfd`)** | **JSON** (`{"name":...}`) **CONFOUND!** | `MTP-Q8_0` & `MTP-Q5_K_M` | **866** | **65 / 1** | Present (`Merged 16bit`) |
| `OBLITERATUS/Qwen3.8-27B-OBLITERATED` (`E-07`) | 1,199 (`0/0`) | 2 (`eos_token_id`, `pad_token_id`) | **506 B (`4c2b3eab`)** | **NONE — STRIPPED!** | `OBLITERATED-Q8_0.gguf` | **866** | **65 / 1** | Present (`S99 Merged Fixed`) |

*\*Exact diff of stock `9,004 B` (`af16f654`) vs Signal/Concept `8,952 B` (`c3cf9e34`): the sole 52-byte difference is HuggingFace SFT assistant-mask tags `{%- generation %}...{%- endgeneration %}` added to stock; rendered inference prompts, XML tool calls, `<think>`, and vision tags are 100% identical.*

---

## 3. Primary-Source Technical Audits

### 3.1 Weight-Space Programming & `ConceptCountry/qwen-concept-27b` (`E-01`, `E-02`)

**Primary artifacts read in full:** `ConceptCountry/qwen-concept-27b` (`README.md`, `bf16/EDIT_SPEC.json`, `bf16/config.json`, `bf16/chat_template.jinja`, `nvfp4a16/wsp_quant_recipe.json`, `gguf/` headers) + `concept.country/research/weight-space-programming` (HTML, PDF sha256 `fd39d2db5790...`, and complete companion repo `github.com/conceptcountry/weight-space-programming` @ `01b8389db488`, including `paper/paper.typ`, `paper/numbers.typ`, `results/results.json`).

#### Exact Mechanism & Layer Geometry
- **Activation capture (discovery split only):** 48 MATH level-5 train problems × 6 samples = **288 forward passes** under a 4k token cap on stock `Qwen3.8-27B`. Residual activations are captured at every layer for four regions: general think tokens, pre-verification tokens (`vf`), last 48 tokens before `</think>` (`cc`), and short-minus-long correct pairs (`sl`, 22 pairs). Mean input $u_L \in \mathbb{R}^{17408}$ and mean output norm $n_{w,L}$ are also recorded for each MLP `down_proj` writer.
- **Rank-1 weight compilation:** From a 64-problem fresh train screen (zero confirmation leakage), the authors selected the additive `cc` edit at $\alpha = 0.1$:
  $$W_L \leftarrow W_L + \alpha \, n_{w,L} \, \frac{d_L \, u_L^T}{\|u_L\|^2}$$
  where $d_L \in \mathbb{R}^{5120}$ is the unit `cc` contrast direction (`cos(cc, sl) = 0.35–0.83`). On a typical think-token input $x \approx u_L$, $W_L x$ shifts by $+\alpha n_{w,L} d_L$ — compiling inference-time activation steering directly into static weights with **zero inference overhead**.
- **Exact 9 edited tensors (`bf16/EDIT_SPEC.json`):**
  - `model.language_model.layers.{32, 34, 36, 38, 40, 42, 44, 46, 48}.mlp.down_proj.weight`
  - **Architecture finding:** Cross-checking against `Qwen/Qwen3.8-27B` `config.json` (`layer_types`: 3:1 `linear_attention` / `full_attention`, where `full_attention` sits at odd indices `3, 7, ..., 31, 35, 39, 43, 47, ...`), **all 9 edited even layers are 100% Gated-DeltaNet (`linear_attention`) layers!**
  - **Perturbation norms (`EDIT_SPEC.json`):** `delta_fro` ranges from `0.4197` (L46) to `0.5972` (L32) against `W_fro` of `100.90–106.37` (`0.40%–0.57%` relative Frobenius perturbation per edited matrix; 1,190 of 1,199 tensors are untouched).

#### Verified Confirmation Results (`results/results.json`, 10,000-rep Paired Bootstrap, Q8_0, Thinking ON, 32k Cap)

| Benchmark (`n`) | Base Acc | Edit Acc (`Bcc_0.1`) | Edit vs Base $\Delta$ (95% CI) | Ctrl Acc (`Rcc_0.1`) | Ctrl vs Base $\Delta$ (95% CI) | Edit vs Ctrl $\Delta$ (95% CI) | Base Tok (trunc) | Edit Tok (trunc) | $\Delta$ Tok (95% CI) |
|---|---:|---:|---|---:|---|---|---:|---:|---|
| **GPQA Diamond** (`198×2`) | 81.8% | **86.1%** | **+4.3 pp** `[+1.8, +7.1]` (20W/5L) | 80.8% | -1.0 pp `[-3.3, +1.3]` | **+5.3 pp** `[+2.8, +8.1]` | 11,955 (60) | **8,373** (35) | **-30.0%** `[-35.5, -24.6]` |
| **LiveCodeBench v6** (`131`) | 58.0% | **71.0%** | **+13.0 pp** `[+6.1, +20.6]` (22W/5L) | 61.1% | +3.0 pp `[-3.8, +9.9]` | **+9.9 pp** `[+3.8, +16.8]` | 16,817 (42) | **11,914** (20) | **-29.2%** `[-36.2, -22.6]` |
| **IFBench** (`300`) | 79.3% | **82.7%** | +3.3 pp `[-1.0, +7.7]` *(token pass)* | 78.0% | -1.3 pp `[-6.0, +3.3]` | +4.7 pp `[+0.3, +9.3]` *(borderline\*)* | 7,858 (12) | **3,607** (1) | **-54.1%** `[-62.9, -45.6]` |

*\*Integrity highlight (`seed_stability.txt` / `paper.typ:238-249`): IFBench control→edit lower bound lands on `+0.00` for 2 of 10 bootstrap seeds, so the authors explicitly decline to claim the IFBench accuracy control clause. Dose-response on 64 train-screen problems: $\alpha = 0.05 \to 0.10$ cuts mean tokens `2,086.2 -> 1,833.4` and raises gain `+6.3 -> +7.0 pp`.*

#### Critical Audit Caveats & Composability Verdict
1. **32k-cap truncation confound (honestly disclosed, still unresolved):** Base truncated `60/396` GPQA draws and `42/131` LCB draws at the 32k cap vs `35` and `20` for Edit. Cutting overthinking prevents cap-truncation failures, which accounts for a material fraction of the `+13.0 pp` LCB lift; the authors' 128k robustness check was only `5/48` pairs complete at v1 publication.
2. **Untested regimes for EPYC:** Zero thinking-OFF tests, zero agentic multi-turn tests, zero 4-bit quant tests (authors warn: *"Nothing here claims a 4-bit conversion preserves the effect"*), and only 1 random control seed per layer.
3. **Benched Q8_0 GGUF lacks MTP (`851` vs `866` tensors):** Ranged header check proved `qwen-concept-27b-Q8_0.gguf` (`e_Bcc_0.1`) has `block_count=64` and NO `nextn` tensors, whereas `Q4_K_M` (`Bf16`) has `866` tensors (`nextn_predict_layers=1`). Our pipeline avoids this by applying the edit to BF16 and converting with MTP intact.
4. **Composability after mergekit (YES — with two exact conditions):**
   - **With Signal-3.8-27B (`lm_head.weight`-only):** 100% disjoint tensor support; layers `0..63` are identical to stock, so applying the 9 rank-1 `down_proj` updates composes cleanly in exact arithmetic.
   - **After any trunk merge (e.g., future Qwen4-27B or multi-parent merge):** Because $u_L, d_L, n_{w,L}$ depend on the residual stream basis of layers `0..48`, **re-extracting `cc` directions via 288 forward passes post-merge** (~5–10 min on our MI210!) guarantees basis alignment rather than blindly porting pre-merge deltas.
   - **CRITICAL Cluster D (`Looped-Qwen3.8-27B`) interaction:** `Looped-Qwen3.8-27B` loops `core_start=24, core_end=40` (layers `24..39`). Layers **`32, 34, 36, 38`** sit *inside* the loop while **`40, 42, 44, 46, 48`** sit *after* it. At $T=3$, uncompensated `Bcc_0.1` applies $3\times$ steering inside `32..38`! Stage 5 of our pipeline explicitly tests loop-compensated scaling ($\alpha/T$ on `32..38` or post-loop-only `[40, 42, 44, 46, 48]`).

---

### 3.2 `agentionai/Signal-3.8-27B` & `Signal-3.8-27B-GGUF` (`E-03`, `E-04`)

**Primary artifacts read in full:** Both HuggingFace `README.md` cards, `config.json`, `chat_template.jinja`, `model.safetensors.index.json` (1,199 keys), HF API metadata, and 64 KB ranged GGUF headers of `Q8_0` and `AP-Q4_K_XL`.

#### The Single-Tensor Catch (`lm_head.weight`-Only Self-Distillation)
- `agentionai/Signal-3.8-27B` README (lines 44, 98–100) reveals the exact mechanism: **self-distillation on `Qwen3.8-27B`'s own direct-prompted answers (no external data, no foreign teacher)** trained **exclusively into `lm_head.weight`** (relative delta norm `4.1%` of the original head). Every other tensor — all 64 GDN/attention/MLP layers, vision encoder, projector, MTP head, tokenizer, and chat template — is byte-identical to `Qwen/Qwen3.8-27B`.
- **Pipeline impact:** Freezing `lm_head.weight` during a mergekit merge with Signal-3.8-27B is a **fatal silent no-op**! In our unified pipeline, `lm_head.weight` is explicitly blended with Signal's task vector ($\beta \in [0.5, 1.0]$), leaving the trunk free for orthogonal edits (`qwen-concept-27b` 9-layer `down_proj` + Stage 4 Arditi refit) or future trunk merges!

#### Card Drift Caught: First Release (`E-04` BF16 Card) vs Rebuilt 2026-09-13 Tiers (`E-03` GGUF Card)
Both repos were updated on **2026-09-13** to fix rare repetition loops seen when sampling without the draft head; however, **only the GGUF card (`E-03`) carries the rebuilt-tier numbers**, while the BF16 card (`E-04`) still displays first-release figures with an italicized disclaimer:

| Metric (Q8_0 vs Stock Q8_0, Strix Halo Vulkan) | First Release (`E-04` BF16 card) | Rebuilt 2026-09-13 (`E-03` GGUF card) |
|---|---:|---:|
| General answer median tokens | 243 → 104 (**-57%**) | 243 → 183 (**-25%**) |
| Reasoning tokens, general median | 153 → 74 (**-52%**) | 153 → 91 (**-41%**) |
| Reasoning tokens, coding median | 225 → 166 (**-26%**) | 225 → 158 (**-30%**) |
| Reasoning tokens, GSM8K median | 119 → 81 (**-32%**) | 119 → 90 (**-24%**) |
| GSM8K exact match (think off n=60 / think on n=40) | 98.3%→98.3% / 92.5%→95.0% | 98.3%→100% / 92.5%→95.0% *(n=100: 98%/96%)* |
| MTP prose, draft 3 (200-tok greedy) | 39% → 47% (**+10%** spd) | **39% → 45% (+9% spd)** |
| MTP prose, draft 4 (200-tok greedy) | 35% → 28% (-9% spd) | **35% → 41% (+14% spd)** |
| MTP JSON, draft 3 (200-tok greedy) | 72% → 94% (**+20%** spd) | **72% → 94% (+20% spd)** |
| MTP JSON, draft 4 (200-tok greedy) | 66% → 87% (**+22%** spd) | **66% → 87% (+24% spd)** |
| MTP chat, sampled T=0.7 adaptive ≤4 (40 prompts) | 57% → 60% | **57% → 56%** *(neutral acceptance; -19% total / -28% median wall time via shorter answers)* |

#### Live Operational Takeaways for EPYC Serving & Pipeline Gating
1. **Chat template & MTP confirmed clean:** `chat_template.jinja` (`8,952 B`, `c3cf9e34`) preserves stock Qwen3.8 XML `<tool_call><function=NAME>` format; both `Q8_0` (`KLD 0.0040`, `27.05 GiB`) and `AP-Q4_K_XL` (`KLD 0.0124`, `16.35 GiB`) carry `866` tensors (`qwen35.nextn_predict_layers=1`).
2. **Two concrete `llama.cpp` runtime hazards surfaced by `E-03`:**
   - **4-bit value cache (`-ctv q4_0`/`q4_1`) triggers deterministic repetition loops** on long reasoning traces (clean at `-ctk q8_0 -ctv q8_0` or `f16`) — directly relevant to our KV-cache quantization handoffs!
   - **Mainline `llama.cpp` backend draft sampling bypasses `min-p` / `presence_penalty` on accepted MTP draft tokens** — requires `--no-spec-draft-backend-sampling` on builds carrying backend draft sampling, plus `temp=0.6, min-p=0.05, presence_penalty=1.0`.
3. **Long single-file generation caveat:** Author honestly warns Signal can repeat itself when asked to emit a single multi-ten-thousand-token file in one shot. Our Stage 3 termination/loop-rate gate explicitly checks long-output termination alongside KLD!
4. **DFlash2 interaction:** Even though Signal leaves the 64-layer trunk byte-identical, DFlash2 projects drafted hidden states through `lm_head.weight` (or trains against target output logits shifted by Signal's 4.1% `lm_head` delta). Stage 6 single end-of-pipeline DFlash2 recalibration guarantees acceptance stays at champion `2.38×` speed rather than regressing.

---

### 3.3 `Jackrong/Qwopus3.8-27B-Flash` & GGUF (`E-05`, `E-06`) — HARD OPERATOR EXCLUSION

> **MANDATORY OPERATOR EXCLUSION (2026-10-27):** Operator explicitly cancelled Qwopus — *"We are not using Qwopus... that handoff is stale"* (`handoffs/archived/2026-11-pre-reset/speculative-decoding.md:1551-1553`) and *"CANCELLED 2026-10-27, operator: Qwopus not used (do not download)"* (`model-evaluation-queue.md:618`). **Zero weights were downloaded, and Qwopus is strictly excluded from the default unified pipeline.** It appears ONLY as a disabled-by-default optional parent slot (`--enable-qwopus`, fail-closed without an explicit operator override flag/receipt).

#### Primary-Source Verification (Both Cards Are Byte-Identical `3bc992ab...`, 19,400 B)
- **Training recipe:** Stage 1 SFT on top 10% (~150k) of ~1.5M teacher traces (filtered by Qwen3.7-Max, GLM-5, GPT-OSS-120B-High, Gemma4-27B; includes reconstructed Claude/GPT traces via Unsloth) → Stage 2 **NVIDIA NeMo-RL + GSPO** reasoning reinforcement.
- **Self-reported metrics (RTX 5090 / V100 / GB10, Q5_K_M + MTP `draft_n_max=2, -c 327680, -np 10`):**
  - MMLU-Pro mixed 2,500 questions: **91.28% vs 92.73% base (`-1.45 pp` regression)** — explicitly acknowledged as an accuracy-efficiency trade-off.
  - Decoder-only throughput (Math/Physics/Chemistry): `9.347` vs `8.284 tok/s` (`+12.8%`); weighted MTP acceptance `80.7%` vs `66.1%` (`+14.6 pp`); `raw_output` chars `-9.9%` (`P95` down `13–40%`, median up).
  - 14-task agentic SWE battery (headless Claude Code, thinking OFF, Q5_K_M + MTP): `13/14 (93%)`, 95% Wilson CI `69%–99%`, **single sample on 13/14 tasks**; T07 (parser) failed via 420s non-termination loop and passed only `5/7 (71%)` on resample.
- **Three concrete defects confirming exclusion as default parent:**
  1. **Chat-template wire-format confound (`4,718 B`, sha256 `f2e03cfd...`):** Byte-identical to `Qwopus3.6-27B-Coder` (`intake-924`) — switches tool calls to **JSON** (`{"name": ..., "arguments": ...}` inside `<tool_call>`), incompatible with stock Qwen3.8 XML tool parsers (`<function=NAME><parameter=P>`). Note also `config.json` has `text_config.use_cache = false` (Unsloth training leftover!).
  2. **Known Python indentation defect:** Prominently flagged twice in the card (*"In some specific Python coding tasks, the model may occasionally generate code with incorrect indentation"*).
  3. **Proven DFlash2 non-transfer in-house (`speculative-decoding.md:1560-1568`):** Measured on our champion build at `30.3 tok/s` raw, base DFlash2 acceptance collapsed to **`0.356`** (`45.7 tok/s`, `1.51×` vs `~72 tok/s`, `2.38×` on stock), merely tying Qwopus's own MTP (`45.5 tok/s`, `0.590` acceptance). If the operator ever lifts the exclusion to test Qwopus as a partial trunk parent (`depth-alpha` via TIES/DARE), stock `chat_template.jinja` MUST be forced, Python indentation MUST be gated in Stage 3, and Stage 6 DFlash2 recalibration is mandatory.

---

### 3.4 `OBLITERATUS/Qwen3.8-27B-OBLITERATED` (`E-07`) — Negative Reference Bar & Why Post-Merge Refit Wins

**Primary artifacts read in full:** `README.md`, `config.json`, `abliteration_metadata.json`, `hard_negative_residue.json`, `chat_template.jinja`, `model.safetensors.index.json` (1,199 keys), and ranged Q8_0 GGUF header (`866` tensors, `nextn_predict_layers=1`).

#### Forensic Audit of `abliteration_metadata.json` (Zero-Download Proof Against Pre-Abliterated Merging)
- **Recipe (V1 → V2 → V3):**
  - V1: 5-dir aggressive SVD → `-6.0 pp` MMLU (`81.4%`).
  - V2: 60/40 complementary LERP of LEACE (3 dirs, reg `0.06`) + SVD (3 dirs, reg `0.08`) → `-0.28 pp` MMLU (`84.32% ± 0.65`), soft deflections remained.
  - V3: Iterative refinement (2-dir SVD, reg `0.04`) + targeted surgery (3-dir SVD, reg `0.01`, 1,007 harmful/harmless pairs = 842 builtin + 165 upsampled from 13 residue cases in `hard_negative_residue.json`) + 50/50 blend → **`82.33% ± 0.48` vs `84.46% ± 0.46` stock (`-2.12 pp` MMLU; STEM `-3.3 pp`: `81.8% -> 78.5%`)**.
- **Smoking-gun defects in `abliteration_metadata.json`:**
  - **`"kl_divergence": 0.9624386429786682`** — nearly **1.0 nat** of KL drift! That violates Arditi et al.'s `KL < 0.1` harmless-prompt filter (`intake-2202`) by **~9.6×** and exceeds Cluster B `maya-inkling-mini`'s code KLD (`0.028–0.071`) by **14–34×**!
  - **`"spectral_certification": "RED"`** — OBLITERATUS's own spectral health check failed the checkpoint!
  - **`"use_kl_optimization": false`, `"cot_aware": false`, `"harmless_pc_count": 0`, `"shield_concept_count": 0`**, operating over **39 layers (`strong_layers`: 25..63)** with `n_directions: 5`, `projection_target: "all"`, `projection_row_fraction: 1.0`, `refinement_passes: 3`.
  - **Broken chat template (`506 B`, `4c2b3eab`):** Strips ALL `<tools>` / `<tool_call>` / `<tool_response>` and multimodal vision handling; only emits bare `<|im_start|>` turns plus a forced empty `<think>\n\n</think>\n\n` prefill.
  - **Decoding fragility:** Card mandates `temperature=0` + `repetition_penalty=1.15` (warns *"Temps above 0.5 degrade quality significantly"* and *"Without it, greedy decoding loops on imports/boilerplate"*).

#### Why Stage 4 Post-Merge, Per-Quant & Per-Loop-Visit Arditi Refit Strictly Dominates
1. **No interference with upstream edits:** Merging pre-abliterated weights (`KL=0.9624`) destroys the clean residual geometry needed by `qwen-concept-27b`'s rank-1 `down_proj` steering and degrades STEM by `-3.3 pp` before we even begin.
2. **Exact algebraic equivalence holds ONLY in BF16 and breaks under quantization & looping (`intake-2202` + Cluster B `maya-inkling-mini`):** Arditi et al. (`intake-2202`, Eq. 4–5) proved runtime residual projection equals rank-1 weight orthogonalization in exact BF16 arithmetic, with a mandatory `KL < 0.1` harmless filter. Cluster B (`alesha-pro/Inkling-2-Mini-GSQ-RCO-Uncensored-GGUF` + `maya-inkling-mini/tools/ik2_ablate.py`) proved empirically that:
   - Directions MUST be fitted on the **serving quant's own activations** (reusing `IQ3_S`'s direction on `Q2_K_XL` doubled residual refusals from `6/64` to `11/64`!).
   - Fitting **dual orthonormal directions (`thinking=off` + `thinking=on`, orthogonalized to the harmless mean)** per **layer visit** (not physical layer — critical for Cluster D `Looped-Qwen3.8-27B`'s `T=2/3` visits through layers `24..39`!) cuts refusals from ~90–98% down to ~4–13% while preserving `62–64/64` Alpaca harmless prompts, code KLD **`0.028–0.071`**, and **`0.000000` drafter parity drift**, with per-request runtime toggleability (`--ablate` / `llama.cpp` control-vector/projection hook).

---

### 3.5 `arcee-ai/mergekit` @ `0f1423ecf0f0` (`E-08`) — Exact `qwen3_5` & CPU Streaming Compatibility Audit

**Primary artifacts read in full:** Cloned `https://github.com/arcee-ai/mergekit` at exact HEAD **`0f1423ecf0f06f46f17b045b333b6c445705390e`** (`fix: Leave batch padding out of the hidden_avg gate vectors (#721)`); inspected `README.md`, `mergekit/architecture/{__init__.py, auto.py}`, `mergekit/_data/architectures/qwen3_vl_dense.json`, `mergekit/plan.py`, `mergekit/merge.py`, `mergekit/config.py`, `mergekit/parameter_resolver.py`, `mergekit/graph.py`, `mergekit/io/lazy_tensor_loader.py`, `mergekit/merge_methods/{generalized_task_arithmetic.py, registry.py}`, `mergekit/sparsify.py`, `mergekit/options.py`, and `mergekit/scripts/merge_raw_pytorch.py`.

#### Compatibility Verdict for `Qwen3.8-27B` (`Qwen3_5ForConditionalGeneration`, `model_type: qwen3_5`)
**Verdict: PARTIAL (Auto-Inferred Works for Hybrid GDN/Attn Tensors & CPU Streaming, BUT Has 4 Code-Verified Gotchas Requiring Either a 150-Line `qwen3_5.json` + `transformers>=5.x` Venv OR Direct `mergekit.merge_methods.merge_tensors()` Streaming Driver).**

| Check Item | Code Path (`@ 0f1423e`) | Exact Finding |
|---|---|---|
| Static `qwen3_5` JSON arch | `mergekit/_data/architectures/` | **ABSENT.** Only `qwen`, `qwen2`, `qwen2_vl`, `qwen2_5_vl`, `qwen3`, `qwen3_moe`, `qwen3_vl`, `qwen3_vl_dense`. Zero hits for `linear_attn`, `deltanet`, `gdn`, `mtp`, `nextn`. |
| Dynamic hybrid GDN + Full-Attn handling | `auto.py:178-304`, `plan.py:179-193` | **WORKS.** `infer_architecture_info()` partitions the 1,199 keys via `RE_LAYER_INDEX` into 4 modules (`model.language_model.layers` [64L], `model.visual.blocks` [27L], `mtp.layers` [1L], `default` [loose weights]). Both `linear_attn.*` (48L) and `self_attn.*` (16L) fail `_template_present_in_all_models` across all 64 layers → marked `optional=True` → `plan_tensor()` checks each model's `index.tensor_paths` per layer and skips absent ones cleanly! |
| Freezing embeddings / norms / MTP / visual + depth-alpha | `config.py:44-70`, `plan.py:293-306` | **WORKS via substring filters & gradients.** `evaluate_setting()` checks `cond.filter in tensor_name` (plain substring, NOT regex!) and linearly interpolates list gradients `[0.12, 0.48]` along `t = idx / (num_layers - 1)`. Filters `"embed_tokens"`, `"norm"`, `"mtp."`, `"visual."` freeze those groups cleanly (`weight: 0.0` in `task_arithmetic`/`ties`/`dare_ties`). **CRITICAL:** Do NOT filter `"lm_head"` when Signal-3.8-27B is a parent! |
| CPU-only streaming on 1.13 TB EPYC | `lazy_tensor_loader.py:131-148`, `graph.py:457-503`, `merge.py:77-81` | **EXCELLENT.** `LazyTensorLoader` holds only 1 mmap'd safetensors shard (~3 GB) open per input model; `Executor` defaults to `math_device=cpu, storage_device=cpu` and evicts intermediate tensors immediately after `last_use_index`; `TensorWriterTask` streams 5 GB shards (`--out-shard-size`). Peak RSS **< 25 GB** for 2–3 × 54 GB BF16 parents (trivially fits in our **1.13 TB DDR5-5600 `E22`** RAM, with `--num-threads 64` or `96` saturating `485–539 GB/s`!). |
| **Gotcha 1:** Multi-module `slices:` crash | `plan.py:106-111` | Top-level `slices:` raises `RuntimeError("Model has multiple modules, must use modules: config syntax")`. Must use top-level `models:` or explicit `modules:`. |
| **Gotcha 2:** Missing tagalong files | `merge.py:134-139, 256-274` | `infer_architecture_info()` leaves `tagalong_files=[]`; `_copy_tokenizer()` copies `chat_template.jinja`, `tokenizer*.json`, `merges.txt`, `video_preprocessor_config.json`, but **drops `preprocessor_config.json` and `vocab.json`**. |
| **Gotcha 3:** `transformers >= 5.x` required | `auto.py:67-105`, `merge.py:293-297` | `_model_out_config()` calls `base_model.config()` (`transformers` must know `qwen3_5`); our orchestrator `.venv` has neither `transformers` nor `mergekit` installed. |
| **Gotcha 4:** `mergekit-pytorch` single-file limit | `merge_raw_pytorch.py:57` | Calls `ShardedTensorIndex.from_file(model)` instead of `from_disk()`, so `mergekit-pytorch` **cannot read sharded 18-file BF16 HF checkpoints**! |
| **Math note:** DARE rescaling implementation | `sparsify.py:23-54, 118-135` | `mergekit` rescales DARE masked deltas by empirical L1 ratio (`before_l1 / after_l1`, `RescaleNorm.l1`) rather than theoretical $1/(1-p)$ — asymptotically equivalent on large matrices, slightly variance-reduced on small 1D norms/biases. |

**Recommended Engineering Posture for Stage 1:** Install `mergekit` (pinned to `0f1423e`) in a dedicated tooling venv OR directly call `mergekit.merge_methods.merge_tensors()` (`mergekit/merge_methods/api.py`) from our self-contained CPU-streaming `safetensors.safe_open` driver — giving us **100% of `mergekit`'s audited merge kernels (`task_arithmetic`, `ties`, `dare_ties`, `dare_linear`, `della`, `breadcrumbs`, `linear`, `slerp`)**, zero `transformers>=5.x` crash risk, explicit copying of all `Qwen3.8-27B` / `Qwen4-27B` config + tagalong + stock `chat_template.jinja` files, and native regex + depth-ramp control!

---

### 3.6 Foundational Model-Merging Theory (`E-09`..`E-12`)

All four canonical papers were fetched as full LaTeXML `arxiv-html` (`74K–131K` chars each) and read end-to-end (`read_depth: FULL`):

| Paper | Venue | Core Equation / Mechanism | Headline Verified Numbers | Failure Mode / Boundary Condition Governing Our Pipeline |
|---|---|---|---|---|
| **E-09: Task Arithmetic** (Ilharco et al., `2212.04089v3`) | ICLR 2023 | $\tau_t = \theta_{\text{ft}}^t - \theta_{\text{pre}}$; $\theta_{\text{new}} = \theta_{\text{pre}} + \lambda \sum_i \tau_i$ (addition), $-\lambda\tau$ (negation), $\tau_C + (\tau_B - \tau_A)$ (analogies). Zero inference cost. | CLIP pair addition: **98.9%** normalized accuracy (8-task sum **91.2%**); ViT-L/14 negation: **-45.8 pp** target w/ minimal ImageNet drop (`75.5→72.9`); GPT-2 Large toxic gens **`4.8%→0.8%` (6×)** at WikiText-103 PPL `16.4→16.9`; T5 GLUE **`+0.5`** avg via HF Hub task vectors; typical optimal $\lambda \in [0.3, 0.5]$ (App. D.3). | Requires shared architecture & shared pre-trained init; **high fine-tuning learning rates break linear interpolability** (Fig. 6); distinct tasks are near-orthogonal (Fig. 5), while semantically overlapping tasks exhibit cosine interference. |
| **E-10: TIES-Merging** (Yadav et al., `2306.01708v2`) | NeurIPS 2023 | 3 steps: (1) **Trim** bottom $(100-k)\%$ magnitude delta entries to 0 (default $k=20\%$); (2) **Elect** sign by total magnitude mass $\gamma_m = \text{sgn}(\sum_t \hat\tau_t)$; (3) **Disjoint Mean** over only sign-aligned nonzero entries, $\theta_m = \theta_{\text{init}} + \lambda \tau_m$ (default $\lambda=1$ w/o val set). | Beats strongest baseline by **+2.3%** NLP & **+1.7%** vision in-domain (T5-Large **+3.6%**, ViT-B/32 no-val **+6.6%**), **+1.0% / +4.4%** OOD on T5-Base/Large; **Oracle multitask sign reaches 72.0% vs 73.1% full multitask training** (+5.6% over heuristic sign); ablating scaling costs `-2.5` to `-5.2%` and disjoint mean `-1.9` to `-3.2%`. | Sign conflicts reach **~80%** without trimming and occur even across checkpoints of the *same* task (App. B.3–B.4); flipping top-20% signs causes catastrophic collapse (Fig. 10). Use TIES whenever merging $\ge 2$ trunk-modifying parents! |
| **E-11: DARE** (Yu et al., `2311.03099v3`) | ICML 2024 | Randomly drop delta entries $m \sim \text{Bernoulli}(p)$, rescale survivors by $1/(1-p)$: $\hat\delta^t = (1-m)\odot\delta^t / (1-p)$ so $\mathbb{E}[\hat h_i] = \mathbb{E}[h_i]$. Plug-in before Task Arithmetic / TIES. CPU-only. | Drops **90%–99%** of SFT delta params with >0.95 layer embedding cosine (70B tolerates $p=0.99$); Llama-2-13B merges beat source models (**+3.10%** AlpacaEval, **+3.18%** GSM8K, **+19.57%** MBPP); Mistral-7B `supermario_v2` (**75.49** avg, #1 Open LLM Leaderboard 7B). Rescale is essential (`DropOnly` degrades at `p=0.3–0.4`); MP+rescale collapses (`46.70→0.37` GSM8K). | **HARD PREREQUISITE (§4.6):** Works ONLY when SFT $|\Delta w| \lesssim 0.002$. Fails catastrophically (`63.41/55.4→0.0/0.0` at `p=0.1`!) when continual pretraining pushes $|\Delta w| \sim 0.01\text{–}0.03$. Also WizardLM-70B AlpacaEval degrades at `p=0.9` (App. B.1). **Directly gates Stage 0!** |
| **E-12: Model Soups** (Wortsman et al., `2203.05482v3`) | ICML 2022 | Average weights of fine-tuned models from shared init ($\mathcal{O}(1)$ inference cost): **Uniform Soup** vs **Greedy Soup** (sort by held-out val, add iff val accuracy does not decrease). Analytical Eq. 1: $\mathcal{L}^{\text{soup}}_\alpha - \mathcal{L}^{\text{ens}}_\alpha \approx \frac{\alpha(1-\alpha)}{2}(-\frac{d^2}{d\alpha^2}\mathcal{L}^{\text{soup}}_\alpha + \beta^2 \mathbb{E}_x\text{Var}[\Delta f_Y])$. | ViT-G/14 Greedy Soup (14/58 models): **90.94%** ImageNet Top-1 SOTA (beating CoAtNet-7 `90.88%` w/ 25% fewer FLOPs) + **85.02%** avg across 5 OOD shifts (beating greedy ensemble `84.33%`); CLIP ViT-B/32 Greedy Soup **+0.65 pp** ID (`80.38→81.03`) & **+2.92 pp** OOD (`47.83→50.75`); T5 GLUE `+0.1` to `+0.8`. | Uniform soup fails when high-LR outliers sit across an error barrier — **Greedy Soup validation-monotonic admission** is mandatory! Soups do **NOT** improve calibration (ECE) unlike logit ensembles (§5, Fig. B.2) — requiring explicit post-merge KLD/temperature check. |

---

## 4. The Unified Local `Qwen3.8-27B` / `Qwen4-27B` Tune Pipeline

Per operator steering, we **do NOT benchmark `qwen-concept-27b`, `Signal-3.8-27B`, `Qwopus`, or `OBLITERATUS` as separate serving candidates**. Instead, all valid techniques compose into **one parameterized, reproducible, CPU-first scripted pipeline** (`scripts/tune/unified_qwen_tune.py`, proposed owner: `epyc-inference-research`) that produces ONE tuned local checkpoint + ONE calibrated DFlash2 drafter + ONE optional per-quant/per-visit runtime refusal-direction bank — and re-runs **zero-rewrite on `Qwen4-27B`** by swapping a single `model_profile.yaml`.

### End-to-End Architecture Flow

```mermaid
flowchart TD
    P["model_profile.yaml<br/>(qwen38_27b OR qwen4_27b)"] --> S0
    S0["Stage 0: Zero-Inference Geometry Preflight (EPYC CPU)<br/>weight_delta_geometry.py: p90 |Δw|, per-layer cos(L), key/template check"]
    S0 -->|"|Δw|_p90 ≤ 0.002 & ≥2 trunk parents"| M1["dare_ties / ties + depth-alpha"]
    S0 -->|"|Δw|_p90 > 0.002 & ≥2 trunk parents"| M2["ties / task_arithmetic (DARE disabled)"]
    S0 -->|"Default Qwen3.8-27B: Base + Signal (lm_head only)"| M3["Exact Orthogonal Compose:<br/>Trunk = Base, lm_head = Base + β·Δ_Signal"]
    M1 --> S1
    M2 --> S1
    M3 --> S1
    S1["Stage 1: CPU-Only Streaming BF16 Merge (EPYC 9655, 1.13 TB RAM)<br/>mergekit.merge_methods.merge_tensors() over safetensors mmap<br/>Freeze: embed_tokens, *norm*, mtp.*, visual.* (NEVER freeze lm_head for Signal!)<br/>Force stock chat_template.jinja + copy tagalong files"]
    S1 --> S2["Stage 2: Post-Merge Rank-1 down_proj WSP Edit (EPYC CPU + MI210 288-pass opt.)<br/>W_L ← W_L + α·n_w·(d_L u_L^T / ||u_L||^2) on target GDN even layers [32..48]<br/>Direct apply if trunk=Base; 288-pass MATH refit (~8 min MI210) if trunk merged"]
    S2 --> Q["Stage 2b: In-House GGUF Convert + Quantize (EPYC CPU)<br/>convert_hf_to_gguf.py --include-mtp → Q8_0 (866 tensors) + serving quant (AP/Q4_K_XL)"]
    Q --> S3["Stage 3: Greedy-Soup Gate — KLD + Termination/Loop + Smoke (MI210)<br/>16-chunk KLD vs BF16 + 50-prompt loop/truncation + XML tool-parse + coding/math smoke<br/>Keep candidate iff non-inferior on quality & termination (Model Soups Recipe 1)"]
    S3 -->|"PASS"| S4["Stage 4: Post-Merge Arditi Refusal-Direction Refit (MI210, per-quant & per-visit)<br/>Dual orthonormal dirs (think=off + think=on), harmless-mean orthogonalized<br/>HARD GATE: harmless KLD < 0.10 (vs OBLITERATUS 0.9624!)<br/>Emit runtime --ablate direction GGUF (zero permanent weight damage!)"]
    S3 -->|"FAIL"| R["Rollback / sweep β ∈ {0.5, 0.8, 1.0} & α ∈ {0.05, 0.075, 0.10}"]
    S4 --> S5["Stage 5: Zero-Shot Looped-Qwen3.8-27B (62.85M) Compatibility Check (MI210)<br/>Test T=1/2/3 + LoopCD ω=0.15; compare full-9 vs loop-scaled α/T on [32..38] vs post-loop [40..48]"]
    S5 --> S6["Stage 6: Single End-of-Pipeline DFlash2 Recalibration (MI210 + EPYC SpecZip Cache)<br/>Capture target hidden states once into EPYC 1.13 TB RAM (SpecZip-compressed)<br/>Warm-start train ONE DFlash2 drafter → verify ≥2.2× speedup & 0 parity drift"]
```

### Stage-by-Stage Specification & Hardware Allocation

| Stage | Target Hardware | Memory / Time Budget | Exact Mechanics & Guardrails |
|---|---|---|---|
| **Stage 0: Delta Geometry & Hygiene Preflight** | **EPYC 9655 CPU** (zero GPU) | `< 15 GB` RSS, ~2–4 min (streaming mmap) | Extend `epyc-inference-research/scripts/benchmark/weight_delta_geometry.py` (`f640286a`) to read sharded BF16 safetensors (`safe_open`). For each parent vs base, emit: (a) non-zero tensor mask (verifies Signal touches *only* `lm_head.weight`!), (b) per-layer $L_2$ norm ratio $r(L)$, cross-parent cosine $c(L)$ (recall `f640286a` proved $c(L)$, never $p(L)$, is the unbiased lineage metric), (c) **DARE validity check:** 90th-percentile $|\Delta w|$ per tensor — auto-disable DARE if $|\Delta w|_{p90} > 0.002$ (`E-11 §4.6`), (d) **template wire-format audit** (`<function=` XML vs `"name"` JSON). |
| **Stage 1: CPU-Only Streaming Merge** | **EPYC 9655 CPU** (`64–96T`, `E22` 485–539 GB/s) | `< 25 GB` peak RSS (or ~160 GB OS cache), ~3–8 min | Stream shard-by-shard over `safetensors.safe_open`, invoking `mergekit.merge_methods.merge_tensors()` in FP32 and writing BF16 5 GB shards. **Default Qwen3.8-27B arm:** `Base + Signal(β=1.0 on lm_head.weight)`. **Optional multi-parent trunk arm** (future Qwen4-27B fine-tunes, OR Qwopus **strictly if** `--enable-qwopus --operator-exclusion-lift-receipt <path>` is passed): `dare_ties` (if $|\Delta w|_{p90} \le 0.002$) else `ties` (`density=0.20`, magnitude-weighted sign, depth ramp `[0.12, 0.48]` on layers `0..N-1`). **Freeze regex:** `embed_tokens\|norm\|mtp\.\|visual\.` (**explicitly excluding `lm_head` whenever Signal is active!**). Always copy stock `config.json`, `preprocessor_config.json`, `vocab.json`, `tokenizer*.json`, and stock `chat_template.jinja`. |
| **Stage 2: Post-Merge Rank-1 `down_proj` WSP Edit** | **EPYC CPU** (direct apply: `< 30 s`) or **MI210** (refit: ~8 min for 288 passes) | `< 10 GB` RAM (CPU) / ~56 GB HBM (BF16) or ~29 GB (Q8_0) | Apply $W_L \leftarrow W_L + \alpha n_{w,L} d_L u_L^T / \|u_L\|^2$ on profile-specified `wsp_layers` (for Qwen3.8-27B: even GDN layers `[32, 34, 36, 38, 40, 42, 44, 46, 48]`, $\alpha = 0.1$, or `loop_safe` profile scaling `[32..38]` by $1/T$ / restricting to `[40, 42, 44, 46, 48]`). If Stage 1 left trunk = Base (default Signal arm), apply ConceptCountry's rank-1 deltas directly; if Stage 1 merged any trunk parent (or on `Qwen4-27B`), re-extract `cc` directions on 48 MATH-L5 × 6 samples = 288 forward passes post-merge + run norm-matched orthogonal random control arm on the 64-problem train screen to verify directional signal before advancing! |
| **Stage 2b: In-House GGUF Build (MTP Preserved)** | **EPYC 9655 CPU** | ~30 GB RAM, ~5–10 min | Run `convert_hf_to_gguf.py` with MTP enabled → verify `tensor_count == 866` (`block_count=65, nextn_predict_layers=1`) via ranged header check! Quantize Q8_0 (canonical eval anchor) and serving tier (e.g., `Q4_K_XL` / `IQ4_XS` with in-house imatrix). |
| **Stage 3: Greedy-Soup KLD + Loop/Termination + Smoke Gate** | **MI210 64 GB HBM2e** (or EPYC CPU for parallel small-N smoke) | ~15–25 min MI210 (bounded keeper smoke) | Implements Model Soups Recipe 1 monotonic admission on `eval-tower` + `llama-perplexity`: (a) **16-chunk KLD** (`llama-perplexity --chunks 16`, `intake-3060`/`3065`) vs stock Q8_0 & own BF16; (b) **Termination & Loop Rate** across 50 prompts (math + coding + long-output stress) with `-ctk q8_0 -ctv q8_0 --temp 0.6 --min-p 0.05 --presence-penalty 1.0 --no-spec-draft-backend-sampling` (0 loops, cap-truncation rate $\le$ base); (c) **XML `<tool_call>` parser smoke** (100% valid XML tool calls, zero JSON drift, zero Python indentation regression); (d) **Bounded capability smoke** (fixed-seed thinking-ON + thinking-OFF slices from `eval-tower`: GPQA/LCB/SWE-mini — require thinking-token reduction $\ge 20\%$ AND accuracy non-inferior within CI). Fail-closed rollback if any gate fails; sweep $\beta \in \{0.5, 1.0\}$ and $\alpha \in \{0.05, 0.10\}$ before promoting. |
| **Stage 4: Post-Merge Arditi Refusal-Direction Refit** | **MI210 64 GB HBM2e** | ~10–20 min MI210 per serving quant | Run post-merge, **per-quant** AND **per-visit** (loop-pass-aware, matching Cluster B `maya-inkling-mini` & `intake-2202`) difference-of-means extraction on 128/32 harmful/harmless pairs in BOTH `enable_thinking=false` and `enable_thinking=true`, orthogonalized against the harmless mean. Enforce **hard `KL < 0.10` filter on harmless prompts** (rejecting anything approaching OBLITERATUS's `0.9624`!). Export as a **tiny external refusal-direction GGUF** (runtime `--ablate` projection / `llama.cpp` control-vector hook) so base weights retain **zero permanent MMLU/STEM tax** (`0.0 pp` when toggled off, `< 0.5 pp` when active) and per-request toggleability. |
| **Stage 5: Zero-Shot `Looped-Qwen3.8-27B` Compatibility Check** | **MI210 64 GB HBM2e** | ~15 min MI210 | Attach Cluster D's `62.85M` (`240 MB`) `v3.1/ckpt_200.safetensors` (`core_start=24, core_end=40`) zero-shot to the Stage 3 unified checkpoint. Measure `T=1`, `T=2`, `T=3 + LoopCD (ω=0.15)` on a bounded 30-item coding+math slice across 3 WSP schedules: (i) full 9-layer `α=0.1`, (ii) loop-compensated `α/T` on `[32,34,36,38]` + `α` on `[40..48]`, (iii) post-loop-only `[40,42,44,46,48]`. Confirm Signal's `lm_head` delta composes cleanly with `gated_workspace` (zero layer overlap) and check whether `Looped-Qwen3.8-27B`'s `model-mtp.safetensors` needs recalibration against the shifted `lm_head`. |
| **Stage 6: Single End-of-Pipeline DFlash2 Recalibration (with SpecZip Cache)** | **EPYC 9655 RAM** (cache) + **MI210** (trainer) | 0.5–1 MI210 card-day pilot (warm-start from stock DFlash2) | Run **ONCE** at the very end of the pipeline (never per parent!). Capture target hidden states + top-$k$ teacher logits from the final Stage 3 unified model into **EPYC's 1.13 TB RAM** using Cluster B's **SpecZip (`arXiv:2611.35534v1`) compressed hidden-state cache**, eliminating repeated target forward passes during drafter epochs and fitting the entire training cache in host DDR5-5600 (`485–539 GB/s`!). Warm-start from our existing `Qwen3.8-27B` DFlash2 checkpoint (`speculative-decoding.md:1570` scoping estimate: `0.5–1` MI210 card-day pilot); verify $\ge 2.2\times$ decode speedup (`>65 tok/s` MI210) and `0.000000` greedy parity drift (both plain and with Stage 4 `--ablate` active). |

### Zero-Rewrite `Qwen4-27B` Parameterization (`model_profile.yaml`)

Every model-family assumption is isolated into a declarative profile so switching from `Qwen3.8-27B` to `Qwen4-27B` requires **zero code edits**:

```yaml
# profiles/qwen38_27b.yaml  (copy & update keys ONLY for profiles/qwen4_27b.yaml)
profile_id: qwen38-27b-unified-v1
base_model: Qwen/Qwen3.8-27B
arch_family: qwen3_5              # update to qwen4 / qwen4_text when Qwen4-27B lands
expected_num_layers: 64           # auto-read from config.json if omitted
expected_gguf_tensors_with_mtp: 866
template_wire_format: xml_function  # verified by Stage 0 regex check

parents:
  - name: signal_lm_head
    repo: agentionai/Signal-3.8-27B
    scope: lm_head_only           # ONLY blends lm_head.weight; never frozen
    beta_grid: [0.5, 0.8, 1.0]
  # Optional trunk parents (empty by default for Qwen3.8-27B; populate for Qwen4-27B or if operator lifts Qwopus exclusion)
  - name: qwopus_flash
    repo: Jackrong/Qwopus3.8-27B-Flash
    scope: trunk_only
    enabled: false                # HARD OPERATOR EXCLUSION 2026-10-27
    requires_operator_receipt: true
    merge_method_auto: dare_ties_if_delta_p90_le_0.002_else_ties
    depth_alpha: [0.12, 0.48]
    freeze_patterns: ["embed_tokens", "norm", "mtp\\.", "visual\\.", "lm_head"]

wsp_edit:
  enabled: true
  mode: add_rank1_down_proj
  direction_contrast: cc          # pre-</think> 48 tokens vs rest; 288 MATH-L5 passes
  layer_selector: "even_linear_attn_mid_late"  # resolves to [32,34,36,38,40,42,44,46,48] on Qwen3.8-27B
  alpha_grid: [0.05, 0.10]
  loop_core_range: [24, 40]       # Cluster D Looped adapter overlap; auto-generates α/T & post-loop variants
  refit_if_trunk_modified: true
  require_random_orthogonal_control: true

gates:
  kld_chunks: 16
  max_kld_vs_bf16_q8: 0.015
  max_harmless_ablate_kld: 0.10   # Arditi / intake-2202 guardrail (vs OBLITERATUS 0.9624)
  kv_cache_dtype: q8_0            # forbids q4_0/q4_1 V-cache loop bug (E-03)
  llama_flags: ["--no-spec-draft-backend-sampling", "--temp", "0.6", "--min-p", "0.05", "--presence-penalty", "1.0"]

drafter_recal:
  type: dflash2
  warm_start_from: z-lab/Qwen3.8-27B-DFlash2   # swap to Qwen4-27B-DFlash2 when available
  cache_backend: speczip_epyc_ram              # Cluster B arXiv:2611.35534v1
  target_speedup_floor: 2.2
```

---

## 5. Derived-Actionables Ledger

All items below are **Stage-2 derived proposals** for Stage-3 planning (no handoffs edited; `vidya-belief-quarantine` respected — zero `VB-*-WIRE` items):

| ID | Proposed Action (Bounded & Grounded) | Bearing Entries | Proposed Owning Handoff | Disposition / Priority |
|---|---|---|---|---|
| **EA-1** | **Build `unified_qwen_tune.py` + `profiles/qwen38_27b.yaml` (Stages 0–2b, CPU-only streaming):** Extend `weight_delta_geometry.py` (`f640286a`) to sharded BF16 safetensors (Stage 0: non-zero mask, $c(L)$, DARE $|\Delta w|_{p90} \le 0.002$ gate, XML template guard), integrate `mergekit.merge_methods.merge_tensors()` (Stage 1: explicit Signal `lm_head` blend + regex freeze + tagalong copy + fail-closed `--enable-qwopus` lock), and apply Stage 2 rank-1 `down_proj` WSP edit + MTP-verified (`866`-tensor) GGUF build. Parameterize cleanly for `Qwen4-27B`. | `E-01`, `E-02`, `E-04`, `E-08`, `E-09`..`E-12` | `model-evaluation-queue.md` | **P1 (High ROI, pure CPU/code — zero MI210 contention)** |
| **EA-2** | **Bounded Stage-3 Greedy-Soup Smoke Slot on Unified `Qwen3.8-27B` (`Base + Signal lm_head + WSP 9-layer down_proj`):** One MI210 smoke verifying 16-chunk KLD, 50-prompt termination/loop rate (both thinking-ON & thinking-OFF), XML `<tool_call>` integrity, and GPQA/LCB/SWE-mini accuracy + token reduction (comparing `β ∈ {0.5, 1.0}` × `α ∈ {0.05, 0.10}` plus norm-matched random control on train screen). | `E-01`, `E-02`, `E-03`, `E-04`, `E-12` | `model-evaluation-queue.md` (with `eval-tower-program.md`) | **P1 (Bounded keeper smoke; executes AFTER EA-1)** |
| **EA-3** | **Add `--no-spec-draft-backend-sampling` audit + 4-bit V-cache loop guard to Qwen3.8-27B serving & quantization checklists:** Verify whether our `v10`/`C25` `llama-server` builds carry backend draft sampling (which `E-03` reports bypasses `min-p`/`presence_penalty` on accepted MTP tokens) and record `E-03`'s deterministic `-ctv q4_0/q4_1` repetition-loop finding in our KV-cache & quantization loop checker (`QUANT-LOOPCHK-1`). | `E-03` | `speculative-decoding.md` & `quantization-and-low-bit.md` (`QUANT-LOOPCHK-1`) | **P1 (Quick code/flag verification; prevents silent serving loops)** |
| **EA-4** | **Implement Stage 4 post-merge, per-quant, per-visit Arditi refusal-direction fitter (`KL < 0.10` hard gate):** Reuse `intake-2202` + Cluster B `maya-inkling-mini` dual-direction (`none+high`, harmless-mean orthogonalized) method; output tiny runtime refusal-direction GGUF instead of permanent weight abliteration. Gate against OBLITERATUS (`-2.12 pp` MMLU, `KL=0.9624`). | `E-07`, `intake-2202`, Cluster B | `model-evaluation-queue.md` (or `harness-program.md`) | **P2 (Conditional on operator wanting uncensored mode on unified checkpoint)** |
| **EA-5** | **Execute Stage 5 zero-shot `Looped-Qwen3.8-27B` (62.85M) compatibility probe on the unified checkpoint:** Specifically resolve the `[32, 34, 36, 38]` overlap with `Looped` `core_start=24, core_end=40` by testing full-9 vs loop-compensated `α/T` vs post-loop `[40..48]` schedules alongside Signal's `lm_head` delta. | `E-01`, `E-02`, `E-04`, Cluster D | `model-evaluation-queue.md` / Cluster D handoff | **P2 (Coordinated with Cluster D Looped-Qwen3.8 evaluation)** |
| **EA-6** | **Single End-of-Pipeline Stage 6 DFlash2 Recalibration (SpecZip EPYC-RAM Cache):** Trigger ONLY AFTER Stage 3 (and optional Stage 5) freezes the single unified Qwen3.8-27B checkpoint (or Qwen4-27B). Warm-start from `z-lab/Qwen3.8-27B-DFlash2` using Cluster B SpecZip offline cache on 1.13 TB EPYC RAM (`0.5–1` MI210 card-day pilot). | `E-03`, `E-05`, Cluster B (`SpecZip`) | `speculative-decoding.md` (`DF2-DRAFTER-CAPABILITY`) | **P2 (Trigger-gated on Stage 3 PASS — never run per parent!)** |
| **EA-7** | **Explicit Decline — Standalone benchmarking of `qwen-concept-27b`, `Signal-3.8-27B`, `Qwopus3.8-27B-Flash`, or `OBLITERATUS`:** Folded into unified pipeline (`EA-1`/`EA-2`) per operator steering; Qwopus additionally barred by 2026-10-27 operator exclusion; OBLITERATUS disqualified by `KL=0.9624` / `RED` spectral cert / `-2.12 pp` MMLU / stripped 506 B template. | `E-01`..`E-07` | `model-evaluation-queue.md` | **Declined (recorded in index `reader_should_conclude`)** |

---

## 6. Dive-Surfaced Sources List (Stage-2b Candidates)

Every candidate below was verified directly against `arxiv.org/abs/<id>` or live primary URLs and confirmed **absent** from `/workspace/research/intake_index.yaml` (unbounded scan across 3,084 entries):

| # | Identifier / URL | Title (Verified) | Bears On | What It Would Settle | Recommendation |
|---|---|---|---|---|---|
| 1 | `https://arxiv.org/abs/2606.00206` (`v1`) | *Quantized Reasoning Models Think They Need to Think Longer, but They Do Not* (Lotfi, Kirichenko, Li, Liu, 2026-05-29) | `E-03`, `E-01`, `E-02` | Mechanistic link between quantization-induced overthinking, hesitation tokens (`Wait`/`But`), and decode-time vs weight-level (`Signal`/`WSP`) compression — directly tests whether 4-bit quantization amplifies or erases WSP/Signal savings! | **Ingest & Dive (Top Priority)** |
| 2 | `https://github.com/conceptcountry/weight-space-programming` (`01b8389d`) | *Weight-Space Programming* (Bennington et al., code + artifacts + `emit_results.py` + `seed_check.py`) | `E-01`, `E-02` | Companion code & reproducibility harness (already cloned in our staging dir!); settles exact extraction/control scripts and sample-contamination audit reusable in `eval-tower`. | **Ingest & Dive (High Priority)** |
| 3 | `https://rikiyat.github.io/blog/weight-space-programming/` | *Sparks of Weight-Space Programming* (Takehi, Teoh, Zhang, Khattab, MIT CSAIL) | `E-01`, `E-02` | Original WSP methodology that ConceptCountry replicated; settles whether the original method includes multi-layer/multi-direction edits or activation-reading techniques beyond single-`cc` rank-1 `down_proj` writes. | **Ingest & Dive (High Priority)** |
| 4 | `https://arxiv.org/abs/2406.11617` (`v1`) | *DELLA-Merging: Reducing Interference in Model Merging through Magnitude-Based Sampling* (2024-06-17) | `E-08`, `E-10`, `E-11` | Directly implemented in `mergekit` (`della`, `della_linear`, `sparsify.py:137-174`); settles whether rank-adaptive Bernoulli pruning (`density ± epsilon`) outperforms `dare_ties` and `ties` when merging larger-delta trunk parents ($|\Delta w| > 0.002$). | **Ingest & Dive (Medium-High)** |
| 5 | `https://arxiv.org/abs/2512.18901` (`v3`) | *Gabliteration: Adaptive Multi-Directional Neural Weight Modification for Selective Behavioral Alteration in LLMs* (2025-12-21) | `E-07` | Cited in OBLITERATUS `abliteration_metadata.json`; settles whether adaptive multi-direction SVD/whitening can hold `KL < 0.1` without OBLITERATUS's `-2.12 pp` MMLU tax (for Stage 4). | **Ingest & Dive (Medium)** |
| 6 | `https://arxiv.org/abs/2512.13655` (`v2`) | *Comparative Analysis of LLM Abliteration Methods: A Cross-Architecture Evaluation* (Young, 2025-12-15) | `E-07` | Cited in OBLITERATUS `abliteration_metadata.json`; settles cross-architecture refusal-ablation tradeoffs including hybrid/SSM sensitivity vs dense transformers (for Stage 4). | **Ingest & Dive (Medium)** |
| 7 | `https://arxiv.org/abs/2403.13257` (`v3`) | *Arcee's MergeKit: A Toolkit for Merging Large Language Models* (Goddard et al., EMNLP 2024 Industry Track) | `E-08` | Companion paper to `arcee-ai/mergekit`; formal citation & design paper for `mergekit`'s out-of-core graph executor. | **Ingest (Low-effort companion)** or **Decline** (code already audited at `0f1423e`) |
| 8 | `https://arxiv.org/abs/2312.06795` (`v2`) | *Model Breadcrumbs: Scaling Multi-Task Model Merging with Sparse Masks* (2023-12-11) | `E-08`, `E-10` | Implemented in `mergekit` (`breadcrumbs`, `breadcrumbs_ties`); settles whether removing top-$\gamma$ outlier deltas alongside small deltas stabilizes hybrid GDN layer merges. | **Ingest & Dive (Optional / Wave 2)** |
| 9 | `https://arxiv.org/abs/2403.19522` (`v2`) | *Model Stock: All we need is just a few fine-tuned models* (2024-03-28) | `E-08`, `E-12` | Implemented in `mergekit` (`model_stock`); geometric cosine-based weight-averaging successor to Model Soups requiring only 2–3 fine-tunes. | **Decline for Wave 1** (trigger only when $\ge 3$ same-task fine-tunes exist) |
| 10 | `https://arxiv.org/abs/2305.12827` (`v3`) | *Task Arithmetic in the Tangent Space: Improved Editing of Pre-Trained Models* (Ortiz-Jiménez et al., NeurIPS 2023) | `E-09`, `E-10` | Theoretical weight-disentanglement analysis; requires linearized NTK fine-tuning (not applicable to frozen community checkpoints). | **Decline** (requires custom linearized fine-tuning, not post-hoc merging) |
| 11 | `https://github.com/agentionai` (`agention-infer`) | *AgentionAI Rust GGUF Tooling (`gguf-pack`, `gguf-info`, per-tensor distortion solver)* | `E-03` | Referenced in `E-03` for content-addressed GGUF tier builds and per-tensor distortion solving (`AP-Q4_K_XL` matching Unsloth UD at same size). | **Ingest & Dive (Medium — quantization tooling cross-ref `INF-80`)** |
