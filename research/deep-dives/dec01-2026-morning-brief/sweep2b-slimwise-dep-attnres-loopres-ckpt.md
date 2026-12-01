# Stage-2b Deep Dive S2-2B: MoE Dynamic Compression (SlimWise, DEP) & AttnRes / LoopRes Checkpoint Audit

**Run:** Dec 1, 2026 Morning Brief Research Intake (Sweep 2 / Wave 2) — Specialist **S2-2B** (`MoE Dynamic Compression & LoopRes/AttnRes`)  
**Pinned Repo HEADs (`lane_head`):** `epyc-root=d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`, `llama.cpp-experimental C27-r3=dc7f6eb49`  
**Binding Hardware Targets:**
1. **AMD Instinct MI210 (`gfx90a`, CDNA2):** wave64, 64 KiB LDS, 104 CUs, MFMA fp16/bf16/i8 (NO FP8), 64 GiB HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`~24 GB/s`), ROCm 6.2.
2. **AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`):** 96C/192T, AVX-512, 48 KiB L1d / 1 MiB L2 per core, 384 MiB L3, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

**Claim Grammar:** **MEASURED** = local EPYC/MI210 observation or local GGUF/safetensors header byte count; **CLAIMED** = verified in retained external primary source; **PROJECTION** = explicit arithmetic over measured inputs.  
**Policy & Quarantine:** Complies with `vidya-belief-quarantine` (commit SHAs + raw-anchor artifact digests recorded directly; no `[belief: ...]` or `VB-*-WIRE` tags). All fetched external content is treated strictly as data; close excerpts are wrapped in `SOURCE-QUARANTINE`.

---

## 1. Executive Summary & Verification Matrix

| Intake ID | Expanded From | Source & Pinned Revision | Raw Artifact SHA-256 (12 hex) | Verified Anchors | Verdict | Headline Audit Finding |
|---|---|---|---|---|---|---|
| **`intake-3250`** | `intake-3236` (KEEP) | **SlimWise:** *Decoupling Expert Pruning Across Prefill and Decode for Efficient MoE Serving* (`arXiv:2609.34117v1`, Park et al., a2sys/KAIST) | `5f3525c4176e` (`277,907 B` HTML) | `6 / 6` PASS | `worth_investigating` (`knowledge_only`) | Static global decode mask $K_\ell'$ + full prefill enables **batched vLLM** (`1.40–1.81×` at 50% on `2× A100`), unlike KEEP's `batch=1` lock. **NARROWED:** `0%` weight-traffic saving at `batch=1` (`E_distinct = k`), PD-colocated adds `~0.5 ms/step` masking latency with zero VRAM saving, greedy decoding hits `32,768`-tok budget timeouts without `~6h 4× B200` distillation (which doubles shared expert `SE1+SE2`), and **no code URL**. |
| **`intake-3251`** | `intake-3236` (KEEP) | **DEP:** *Dynamic Expert Pruning for Multi-Agent Systems* (`arXiv:2610.02951v1`, Koo et al., POSTECH/MSRA) | `188e322af680` (`372,289 B` HTML) | `6 / 6` PASS | `worth_investigating` (`knowledge_only`) | Predicts a turn-fixed mask **before prefill** from `(p_a, q)` via `Qwen2-0.5B` + MLP (`~3 GPU-h` training), eliminating KEEP's dense-prefill streaming and `batch=1` lock, and curing static-mask repetition explosions (`0/50` vs `3/50` REAP). **NARROWED:** much lossier (`-6.3 pp` Qwen3-30B-A3B, **`-19.0 pp` DeepSeek-V2.5-236B** at 50%; Coder-480B `50.0%` merely ties unpruned single-call `50.0%`), Table 3 `+42s` delta-load is analytic upper bound, and **no public repo** (supplementary ZIP only). |
| **`intake-3252`** | `intake-3237` (LoopRes) | **AttnRes:** *Attention Residuals* (`arXiv:2603.15031v1`, Kimi Team) | `5e7119f4fd97` (`46,096 B` abs HTML); TeX `300648a0f0c4` (`636,742 B`); PDF `0x444673994328` (`1,065,095 B`); broken LaTeXML HTML `049c2c47c866` (`22,566 B`) | `5 / 5` PASS | `adopt_patterns` (`knowledge_only`) | Foundational Block AttnRes ($N \approx 8$) reduces cross-layer state from $L$ to $N$, cutting per-layer residual I/O from `130d`/`24d` (Full) or `34d` (`mHC`) to **`(N/S + 5)d = 5.5d`** (`<2%` inference latency, `<4%` PP training overhead) and delivers `+7.5` GPQA-D on Kimi Linear 48B/3B (`1.4T` tok). **NARROWED:** pretrain-only architecture (not retrofittable to existing GGUFs), and unchunked 128K prefill takes `15 GB` for $N=8$ unless sequence-sharded + `<=16K` chunked (`<0.3–1.9 GB/dev`). |
| **`intake-3253`** | `intake-3238` (LoopRes repo) | **HF `oahzxl/LoopRes-Qwen3-1.7B`** @ `cf7ff6bf4b2687eaac31f0aa9b5a108712d4ec0e` (MIT) | `d60170846574` (`README`, `2,590 B`), `838ed8273984` (`config`, `829 B`), `cfadfacefe11` (`API`, `6,150 B`) | `6 / 6` PASS | `adopt_patterns` (`reference_oracle`) | Verified exact `config.json` (`steps: 3`, `previous_step: 1`, `attn_res_blocks: 2`, `loop_layers: [7, 21]`) and all **522 BF16 tensors** (`1,721,009,152` params / `3.206 GiB`, of which **212 LoopRes vectors = `434,176` params = `0.828 MiB` = `0.0252%`**). Stock `convert_hf_to_gguf.py` (`C27-r3 dc7f6eb49`) cannot convert `model_type='loopres'` without a `~50-LOC` adapter, but PyTorch on Zen 5 / MI210 serves immediately as a `3.2 GiB` numerical parity oracle for `GGML_OP_LOOPRES_MIX_NORM`. |

---

## 2. `intake-3250` — SlimWise (`arXiv:2609.34117v1`): Decoupled Prefill/Decode MoE Pruning

### 2.1 Mechanism & Comparison to KEEP (`intake-3236`)

Gunho Park et al. (a2sys & KAIST, 28 Sep 2026) note that batched MoE decode accesses:
$$E_{\text{distinct}} = m \left[1 - \left(1 - \frac{k}{m}\right)^B\right] \qquad (\text{Eq. 1})$$
distinct experts per layer. On `Qwen3.6-35B-A3B` (`m=256`, `k=8`, `40` MoE layers, `60 GiB` BF16 expert pool), `B=64` accesses `~75%` of all experts per decode step (`Fig. 2a`), while compute-bound prefill sees virtually `0%` speedup from pruning $m \to m'$ at fixed $k$ (`Fig. 2b`).

SlimWise therefore keeps **prefill 100% full-model** and uses a **static offline-calibrated pruned expert set** $K_\ell'$ (`|K_\ell'| = m' \le m`) for **decode**, handing off the exact prefill KV cache (and linear-attention states in hybrid Qwen3.6) with zero format conversion (§2.2, §3.1). Two serving topologies are supported in vLLM:
1. **PD-Disaggregated:** Decode node stores only $m'$ experts, freeing HBM for larger KV caches and larger batches (`B`).
2. **PD-Colocated (Phase-Aware Router Masking, Eq. 2):** Node keeps all $m$ experts in HBM and sets $\tilde{z}_i = \tau$ (`-\infty`) for $i \notin K_\ell'$ during decode only, preserving top-$k$ softmax renormalization over $K_\ell'$.

```SOURCE-QUARANTINE
[arXiv:2609.34117v1 Abstract & §4.3]: "SlimWise performs prefill with the full model and decode with a pruned model that directly reuses the prefill-generated KV cache without conversion... SlimWise achieves slightly lower speedups than under PD-disaggregated serving (1.36–1.72x at 50% pruning and 1.57–2.28x at 75% pruning), partly due to router masking, which adds approximately 0.5 ms per decode step, or 2.5–5% of the step time."
```

### 2.2 Accuracy, Generation-Length Distortion & Distillation Audit (`Tables 1–4`, `Appendix A`)

Evaluated on `Qwen3.6-35B-A3B` (`256` experts) and `Gemma 4-26B-A4B-it` across `3` pruning criteria (`Mass`, `EAN`, `REAP`), `50%` (`m'=128`) and `75%` (`m'=64`) pruning, 3-seed sampled decoding (`T=1.0`, `top-p=0.95`, `32,768` token cap, thinking enabled):

- **Training-free KV handoff partially recovers accuracy, NOT length stability (`Table 1`, `Table 2`, `Fig. 3`, `CLAIMED`):**
  - On `Qwen3.6` `50%` REAP: GSM8K `0.949 → 0.959` (vs `0.962` baseline), HE+ `0.902 → 0.929` (vs `0.917`), MBPP+ `0.932 → 0.967` (vs `0.969`), BFCL Live `0.759 → 0.784` (vs `0.811`). **HOWEVER**, MATH-500 median output length $p_{50}$ remains **`5.8k` vs `2.4k` baseline** (`2.42×`), MBPP+ $p_{50}$ rises `2.8k → 3.4k` (`1.79×` baseline `1.9k`), and under **greedy decoding (`Appendix A.2`, `Fig. 5`)**, `p90` on MBPP+ and MATH-500 hits the `32,768`-token timeout **both with and without** SlimWise KV handoff!
  - On `Gemma 4` `50%` EAN: training-free SlimWise collapses **below** conventional EAN (`GSM8K 0.816 → 0.173`, `MATH-500 0.549 → 0.445`) because `p50` hits **`32.8k` tokens across all 6 benchmarks**!
  - At `75%` REAP (`m'=64`, `Table 2`): `Qwen3.6` training-free SlimWise recovers HE+ `0.331 → 0.856` and MBPP+ `0.524 → 0.844` (vs `0.917/0.969` baseline), but MATH-500 `p90` hits `32.8k`.
- **Low-cost distillation (`§3.3`, `§4.1`, `Appendix A.1`, `CLAIMED`):**
  - Trains **only `0.42%` of params** on Qwen3.6 (`2.12%` on Gemma 4): routers (`lr=1e-5`), norms, and a **zero-init second shared expert `SE2`** concatenated onto frozen `SE1` (`2×` shared expert width at inference!).
  - Uses `64k` teacher-rollout sequences (`~282M` total / `~102M` post-split tokens for Qwen3.6; `35%` APIGen-MT), uniform handoff split $s \sim U[0, L)$, loss $\mathcal{L} = 0.1\mathcal{L}_{\text{CE}} + 0.9\mathcal{L}_{\text{KD}}$ (top-64 + residual bucket), `8,000` steps = **`~6h` on `4× NVIDIA B200`**.
  - Repairs length distortion (`Qwen3.6` `50%` REAP MATH-500 `p50` `5.8k → 2.6k`; `Gemma 4` EAN GSM8K `0.173 → 0.965`), while losing slight HE+/MBPP+ vs training-free SlimWise on Qwen3.6 (`HE+ 0.929 → 0.909`, `MBPP+ 0.967 → 0.946`) and requiring `s ~ U[0, L)` rather than `s=0` for best `75%` GSM8K/MATH-500 recovery (`Table 2`).
- **Missing artifacts & scale gaps:** **Zero public code repository** is linked in `arXiv:2609.34117v1`. Neither `>35B` MoEs (`Q38FN 177B`, `DS41 749B`) nor quantized formats (`MXFP4`, `IQ4_XS`) were evaluated.

### 2.3 Dual-Hardware Evaluation (MI210 + EPYC 9655) for `DS41` / `Q38FN` / `A3B` (`INF-77` / `INF-80`)

1. **`batch=1` (`np=1`) Breakdown (`PROJECTION`):** Unlike KEEP (`s1b` audit), SlimWise's static $K_\ell'$ **never reduces active weight traffic at `batch=1`** because $E_{\text{distinct}}(B=1) = k$ on both MI210 HBM2e (`1.6 TB/s`) and Zen 5 DDR5-5600 (`539.3 GB/s`). Worse, PD-colocated router masking adds `~0.5 ms/step` overhead while leaving `0` extra HBM for KV!
2. **Pure-CPU EPYC 9655 (`1.13 TB` DDR5-5600, `np=16`):** Only at large CPU batching (`np >= 16–32`) does a smaller static $K_\ell'$ cap distinct expert reads into DDR5/L3 (`DS41` `np=16` already achieves **`84.30–90.66 t/s` lossless** on `59536262b`). However, `s1b` already cited `KEEP` Table 6 measurements showing training-free static REAP/SlimWise loses `-4.2 to -10.5 pts` mean accuracy on `Q38FN` and `DS41` (and `50%` distillation on `749B DS41` would require training a `2×` shared expert across hundreds of millions of tokens).
3. **Single-MI210 (`64 GiB` HBM2e) & `INF-80` Low-Bit (`PROJECTION`):**
   - `DS41-1017-MXFP4`: Even at `75%` pruning (`m'=96/384`), skeleton + `25%` routed experts = **`76.02 GiB > 64 GiB` MI210** (still overflows!).
   - `Qwen3.6-35B-A3B-Q8_0` (`35.21 GiB`): Already fits `100%` in `64 GiB` MI210 lossless.
   - `Q38FN-UD-IQ4_XS`: Only a **PD-disaggregated / separate pruned decoder** at `50%` (`32.71 GiB` excl. `26.82 GiB` RAM PLE) fits in `1×` MI210 (`+31 GiB` free for large-`B` KV cache!), yet without B200-scale distillation static `50%` REAP degrades `Q38FN` GPQA-D (`82.2 → 68.4` est. / `80.1` KEEP Tbl 6 mean). Verdict: **`knowledge_only`**.

---

## 3. `intake-3251` — DEP (`arXiv:2610.02951v1`): Dynamic Expert Pruning for Multi-Agent Systems

### 3.1 Mechanism & Comparison to KEEP (`intake-3236`) and SlimWise (`intake-3250`)

Jabin Koo, Soheil Abbasloo, Sungjae Lee, and Jungseul Ok (POSTECH & MSRA, 2 Oct 2026) target multi-agent workflows where different roles/discourse operators recruit measurably different experts (`2.2–19×` permutation null, `p <= 0.006`, `Fig. 2`). Unlike KEEP (dense prefill → linear $r_p T$ decode mask) and SlimWise (dense prefill → static global decode mask):
- **Pre-prefill text-only predictor $f_\theta$ (`§3.2`, `Eqs. 1–3`, `§4.1`):** Encodes concatenated `(system prompt p_a, task input q)` with **`Qwen2-0.5B`** (pooled final-token state $h \in \mathbb{R}^d$), maps through a 2-layer MLP (`bottleneck=1024`, GELU) to $S \in \mathbb{R}^{L \times E}$, and thresholds per layer to top-$K$ ($m_{\ell e} = \mathbf{1}[S_{\ell e} \ge \tau_K(S_\ell)]$, $K \ge k$).
- **Masks BOTH prefill AND decode** for the entire agent turn, enabling **agent-grouped batching** (`B >= 1`) and avoiding KEEP's dense-prefill expert streaming.
- **Training (`§3.3`, `Eqs. 4–6`, `Appendix B`):** Frozen backbone; trains $\theta$ for `8` epochs (`~3 GPU-hours` per retention $\rho$ on `2× 48 GB GPUs`) on `1,542` dense workflow transcripts (`379` problems across 6 AFlow-discovered workflows) using:
  $$\mathcal{L} = \alpha\mathcal{L}_{\text{KD}} + (1-\alpha)\mathcal{L}_{\text{impact}}, \quad \alpha = 0.5,$$
  where $\mathcal{L}_{\text{impact}} = \mathrm{BCE}(\sigma(S), m^\star)$ against per-example REAP top-$K$ (`Eq. 4`) and $\mathcal{L}_{\text{KD}}$ is full-vocab response-token KL under annealed soft-top-$K$ (`T: 0.7 → 0.15`). `Table 6` proves **both** terms are load-bearing (`KD-only` $\alpha=1$ collapses MATH `76.0 → 30.0`; `LM+norm` collapses HotpotQA `71.7 → 0.0`).
- **Delta loading (`§3.4`):** Keeps per-expert weights in pinned host RAM and maintains $K$ GPU slots/layer + global-to-slot index map; on agent handoff, copies only the set difference $(S_{\text{next}} \setminus S_{\text{curr}})$.

```SOURCE-QUARANTINE
[arXiv:2610.02951v1 §4.5 & Appendix H]: "DEP’s overheads — one predictor forward per request and an expert swap per agent hand-off — add about one percent to the measured generation wall in aggregate, and under ten percent on any single task, when charged at their analytic worst case (Table 3)... The Δ-load column of Table 3 is an analytic worst case rather than a measured swap latency, and the prefetching and agent-batching that would reduce it in a production engine are described but not benchmarked end to end."
```

### 3.2 Three-Way Comparison & Accuracy/Runtime Catch-Points

| Axis | **KEEP** (`intake-3236`, `2611.36547v1`) | **SlimWise** (`intake-3250`, `2609.34117v1`) | **DEP** (`intake-3251`, `2610.02951v1`) |
|---|---|---|---|
| **Mask Granularity & Phase** | Per-request dynamic; **dense prefill**, pruned decode | Static global $K_\ell'$; **dense prefill**, pruned decode | Per-turn dynamic from `(p_a, q)`; **pruned prefill + decode** |
| **Predictor / Overhead** | Per-layer FP32 matrix $T \in \mathbb{R}^{K \times K}$ (`<262K` FLOPs/L) on $r_p$ | None at runtime (`~0.5 ms/step` router mask if colocated) | **`Qwen2-0.5B` + 1024-d MLP** per `(p_a, q)` + per-$\rho$ checkpoint |
| **Training Cost** | Ridge fit on `3,584` prompts (minutes/hours, no backprop) | `~6h` on `4× B200` (`64k` seqs) to cure length bloat + `2× SE` | `~3 GPU-h` on `2× 48GB` (`1,542` transcripts) per retention $\rho$ |
| **Batching (`B > 1`)** | **NO (`batch=1` only)** | **YES (vLLM continuous batching)** | **YES (batch by agent / prompt)** |
| **50% Retention Accuracy** | **Near-lossless** (`98.7%` Qwen3.6, `99.3%` Q38FN, `100%` DS41) | **Good w/ distill** (`~98–99%` Qwen3.6/Gemma4); **greedy timeout w/o distill** | **Lossy** (`Qwen3-30B` `82.2→75.9`, `-6.3 pp`; **`DS-V2.5-236B` `70.7→51.7`, `-19.0 pp`**) |
| **Token Bloat / Collapse** | `+0–9%` at `50%`, `+18–66%` at `75%` | `+142%` MATH `p50` w/o distill; cured w/ distill | **Cures static-mask loops** (`0/50` vs `3/50` REAP, `1,872` vs `1,905` dense tok/prob) |
| **Public Code** | **`IST-DASLab/keep-engine`** | None in paper | None (supplementary ZIP only) |

**Audit Catch-Points in `2610.02951v1` (`NARROWED`):**
1. **Substantial accuracy loss vs KEEP:** Predicting from `(p_a, q)` before seeing prompt tokens misses actual prompt routing distribution. At `50%`, `Qwen3-30B-A3B` loses `-6.3 pp` (`82.2→75.9`, MMLU `-12.0 pp`), `Coder-30B` SWE-bench drops `40.0→30.0`, **`Coder-480B` (`50.0%`) loses its entire multi-agent workflow gain over single-call `Direct` (`50.0%`, `Table 4`)**, and **`DeepSeek-V2.5-236B` collapses `-19.0 pp` (`70.7→51.7` at `50%`; `6.9%` at `25%`, `Table 5/13`)**.
2. **Generalization variance (`Table 2`):** Only `30` problems/cell; `HC-SMoE` beats `DEP` on 3/9 cells at `50%` (unseen family HotpotQA, unseen MBPP, SVAMP) and `REAP` beats `DEP` on unseen `MBPP 25%` (`27.2 vs 8.3`).
3. **Homogeneous single-agent collapse (`Appendix H`):** Without role diversity, DEP degenerates to a static mask.
4. **Dual-HW EPYC/MI210 Verdict (`PROJECTION`):**
   - **Avoids KEEP's `12.0s` DS41 prefill PCIe stream** (`268.95 GiB / 24 GB/s`), **BUT** still leaves `DS41` `50%`/`25%` (`143.26 / 76.02 GiB`) **overflowing `1× 64 GiB` MI210** and saves **zero** CPU DDR5-5600 decode bandwidth (`E_distinct = k` per token).
   - On `Q38FN-UD-IQ4_XS` (`50%` = `27.7 GiB` experts + `4.99 GiB` skeleton = `32.71 GiB` in MI210 HBM), swapping `25–40%` delta (`~7–11 GiB`) over PCIe Gen4 (`24 GB/s`) still stalls **`~0.29–0.46 s`** per agent handoff unless pipelined behind prior agent decode.
   - **Actionable takeaway (`knowledge_only`):** Combine DEP's **role/system-prompt pre-prefill hint** with KEEP's **$r_p T$** purely as a **zero-masking (`0.0` KLD) prefetch oracle** for `llama-moe-cache` when our orchestrator dispatches multi-role workflows (`Architect → Coder → Reviewer`).

---

## 4. `intake-3252` — Attention Residuals (`arXiv:2603.15031v1`): Full TeX+PDF Audit

*(Note: `https://arxiv.org/html/2603.15031v1` returned a broken `22,566 B` LaTeXML stub (`049c2c47c866`); all equations, tables, and infra numbers below were verified from the official arXiv TeX source `2603.15031v1_src.tar.gz` [`300648a0f0c4`] and PDF [`0x444673994328`], while machine anchors bind `/abs/2603.15031v1` [`5e7119f4fd97`].)*

### 4.1 Exact Formulation & Why LoopRes (`intake-3237`) Needed `W=1` + Static Keys

Kimi Team (16 Mar 2026; code at `https://github.com/MoonshotAI/Attention-Residuals`) replace PreNorm accumulation $\bm{h}_l = \bm{h}_1 + \sum_{i=1}^{l-1} f_i(\bm{h}_i)$ with softmax attention over depth (`§3.1`, Eqs. 1–4):
$$\alpha_{i \to l} = \frac{\exp\!\left(\bm{w}_l^\top \operatorname{RMSNorm}(\bm{k}_i)\right)}{\sum_{j=0}^{l-1} \exp\!\left(\bm{w}_l^\top \operatorname{RMSNorm}(\bm{k}_j)\right)}, \qquad \bm{h}_l = \sum_{i=0}^{l-1} \alpha_{i \to l} \bm{v}_i,$$
where $\bm{w}_l \in \mathbb{R}^d$ is a **zero-initialized** layer pseudo-query decoupled from layer input $\bm{h}_l$, and $\bm{k}_i = \bm{v}_i = f_i(\bm{h}_i)$ (`v_0 = h_1`).

**Block AttnRes (`§3.2`, Eq. 5–6, `listing:attnres`):** Partitions $L$ layers into $N$ blocks of $S = L/N$ layers, accumulating $\bm{b}_n = \sum_{j \in \mathcal{B}_n} f_j(\bm{h}_j)$ intra-block and attending over $[\bm{b}_0, \ldots, \bm{b}_{n-1}, \bm{b}_n^{i-1}]$ (`N ~ 8` recovers nearly all of Full AttnRes while bounding stored states to $N$).

**Why naive Block AttnRes broke on LoopRes (`intake-3237`):** AttnRes relies purely on content-key $\operatorname{RMSNorm}(\bm{k}_i)$ distinctions across *distinct* Transformer weights. In a *looped* core, repeated passes through the same block produce high-cosine-similarity iterates (`similar iterates`) and early query saturation, causing later loops to shortcut back to loop 1 (`0.05%` full-path weight at $L=7$). LoopRes (`2611.31094v2`) solved that by adding **trainable loop-aware static keys** $\mathbf{k}_s^{\mathrm{loop}}$ and bounding sources to a **`W=1` sliding loop window** (`<=5` sources).

```SOURCE-QUARANTINE
[arXiv:2603.15031v1 §4.2 & TeX 4-infra.tex]: "Since the pseudo-query vectors are decoupled from the forward computation (§3), all S = L/N queries within a block can be batched into a single matrix multiplication, amortizing memory access from S reads to 1... the total per-layer memory access cost remains only (N/S + 3)d reads and 2d writes (Table 2)... the end-to-end inference latency overhead is less than 2% on typical inference workloads."
```

### 4.2 Verified Memory/Bandwidth Math, Scaling Laws & 1.4T-Token Results

1. **Per-layer residual I/O (`table/memory_access.tex`, `L=128, N=8, S=16, m=4`, `CLAIMED`):**
   - Standard PreNorm Residual: Read `2d`, Write `d` → Total **`3d`**.
   - `mHC` (`m=4` streams): `(8m+2)d + 2m^2 + 4m` = **`34d`**.
   - Full AttnRes (naïve / two-phase): `(L+2)d = 130d` → two-phase `(S+N)d` = **`24d`**.
   - **Block AttnRes (two-phase `Algorithm 1`):** Phase 1 batched inter-block Read `(N/S)d` + Write `d`; Phase 2 sequential intra-block Read `3d` + Write `d` → Total **`(N/S + 5)d = 5.5d`** (`<2%` inference latency overhead, `<4%` PP training overhead with cross-stage caching).
2. **Long-context prefill memory (`§4.2`, `CLAIMED`):** Caching all $N$ blocks across sequence length $T$ takes $N \cdot T \cdot d$ (`15 GB` at `T=128K, N=8` in the paper's setup), reduced to **`1.9 GB/device`** via sequence-parallel sharding across `TP=8` (integrating Phase 2 online-softmax merge into the TP reduce-scatter / all-gather) and **`<0.3 GB/device`** with `16K` chunked prefill.
3. **Scaling Laws & Ablations (`Tables 1, 5.3`, `§5.4`, `CLAIMED`):**
   - `5` MoE scales (`194M–528M` active): at `528M` (`119B` tok), val loss `1.719` (Baseline) → `1.693` (Block AttnRes) / `1.692` (Full) / `1.694` (`mHC-lite`), a **`1.25×` compute efficiency advantage** at `5.6` PF-days.
   - `16`-head ablations (`1.766` Baseline): DenseFormer fixed scalars `1.767` (zero gain), SWA-8 `1.764`, input-independent scalars `1.749`, **Block AttnRes `1.746`**, Full `1.737`, input-dependent query `1.731` (rejected due to $d \times d$ proj + sequential decoding reads), per-head AttnRes `1.752` (hurts!), no-RMSNorm Block `1.750` (hurts!).
   - **Architecture sweep (`§5.4`):** Optimal `d_model / L_b` shifts from **`60` (`1.847`) to `45` (`1.802`)** (favors deeper, narrower models — explicitly caveated as increasing sequential decode latency).
4. **Kimi Linear `48B / 3B` (`1.4T` tokens, `27` blocks = `54L`, `9` blocks × `6L`, `table/pretrain_1T.tex`, `CLAIMED`):** Matches/beats Baseline on all 15 tasks: GPQA-D `36.9 → 44.4 (+7.5)`, Minerva Math `53.5 → 57.1 (+3.6)`, HumanEval `59.1 → 62.2 (+3.1)`, C-Eval `79.6 → 82.5 (+2.9)`, MMLU `73.5 → 74.6 (+1.1)`.

### 4.3 Dual-Hardware Implications for Future EPYC Architectures (`INF-50` / `EVL-02`)

- **Not retrofittable (`EVL-02` / `INF-50` impact):** Like `intake-kspec-20261120`, AttnRes is strictly a pretraining-scale residual architecture (`0` direct impact on `Inkling-2`, `Q38FN`, or `DS41`).
- **MI210 (`gfx90a`) & Zen 5 kernel takeaway (`C27-r3`):** If future open-weights models (e.g., Kimi Linear / Qwen4-class) adopt Block AttnRes, **do NOT execute naive `O(L*N)` unfused ops**: implement `Algorithm 1`'s **two-phase schedule** (batched Phase 1 GEMM over $N$ block states + fused online-softmax Phase 2 + RMSNorm kernel in `ggml`) AND enforce **`<=16K` chunked prefill** (since single-MI210 has no `TP=8` sequence sharding, `N=8` at `128K` unchunked would waste `~10–15 GiB` HBM2e). On Zen 5 (`48 KiB` L1d / `1 MiB` L2), `N <= 10` block states per token (`~80–160 KiB` at `d=4096..8192`) fit inside per-core L2, making Phase 2 invisible against DDR5-5600 weight streaming.

---

## 5. `intake-3253` — `oahzxl/LoopRes-Qwen3-1.7B`: Exact Tensor, Config & Oracle Audit

Pinned HF commit: **`cf7ff6bf4b2687eaac31f0aa9b5a108712d4ec0e`** (MIT license; base `Qwen/Qwen3-1.7B-Base`; dataset `oahzxl/LoopRes-Qwen3-SFT`, `12,000` steps @ `16k` tokens on `Qwen3-8B` replies).

### 5.1 Exact `config.json` & `model.safetensors` Header Inspection (`MEASURED`)

Range-fetching the `58,000`-byte JSON header of `model.safetensors` (`1ad1409e7705`) confirms **522 BF16 tensors** totaling **`1,721,009,152` params (`3,442,018,304 B` = `3.206 GiB`)**:
- **`config.json` loop fields:** `"model_type": "loopres"`, `"architectures": ["LoopResForCausalLM"]`, `"num_hidden_layers": 28`, `"hidden_size": 2048`, `"intermediate_size": 6144`, `"num_attention_heads": 16`, `"num_key_value_heads": 8`, `"head_dim": 128`, `"tie_word_embeddings": true`, `"loop_layers": [7, 21]` (Python half-open `[7, 21)` = **14 core layers `7..20`**; `0..6` prelude, `21..27` coda), **`"steps": 3`** (`L=3`), **`"attn_res_blocks": 2`** (`B=2` blocks of 7 layers: `7..13` and `14..20`), **`"previous_step": 1`** (`W=1` sliding window).
- **310 standard Qwen3 tensors:** `1,720,574,976` params (`3.205 GiB` BF16).
- **212 LoopRes-specific `[2048]` BF16 tensors (`434,176` params = `868,352 B` = `0.828 MiB` = `0.0252%`):**
  - Global (`16` tensors): `model.prelude_key` (1), `model.block_keys.{0,1,2}.{0,1}` (6), `model.update_keys.{0,1,2}.{0,1}` (6), `model.output_content_key` (1), `model.output_content_norm.weight` (1), `model.output_loop_key` (1).
  - Per core layer `l in 7..20` (`14 × 14 = 196` tensors): `model.layers.{l}.{attn,mlp}_content_key.{0,1,2}` (6), `model.layers.{l}.{attn,mlp}_content_norm.weight` (2), `model.layers.{l}.{attn,mlp}_loop_key.{0,1,2}` (6).
- **KV cache footprint (`PROJECTION`):** `7` (prelude) + `14 × 3` (core unshared) + `7` (coda) = **`56` KV layers** (`2.0×` of dense `28L` Qwen3-1.7B KV!).
- **HF README vs Paper `Table 1` check:** `README.md` reports `32k` eval scores (`AIME25 26.9`, `AIME26 21.7`, `AMC23 61.3`, `Olympiad 53.0`, `MATH-500 82.2`, `HE+ 71.2`, `MBPP+ 67.3`; mean **`54.80`** vs SFT `43.10`) — slightly below `arXiv:2611.31094v2` Table 1 (`55.8`: `27.9, 19.4, 64.7, 53.8, 84.0, 71.8, 68.9`) despite both citing the `Qwen3-8B` SFT split.

```SOURCE-QUARANTINE
[HF oahzxl/LoopRes-Qwen3-1.7B README.md @cf7ff6bf4b26]: "The checkpoint loads through the LoopRes repository's loopres package (pip install -e . there), which registers the loopres model type with transformers: import loopres # registers LoopResForCausalLM; without it the config's model type is unknown"
```

### 5.2 GGUF Conversion & Local Reference Oracle Assessment (`C27-r3 dc7f6eb49`)

1. **Out-of-the-box GGUF conversion (`MEASURED`):** `convert_hf_to_gguf.py` at `C27-r3 dc7f6eb49` recognizes `Qwen3ForCausalLM` (`qwen3`) and has **zero** support for `LoopResForCausalLM` / `model_type="loopres"`. Stock conversion fails immediately.
2. **Adapter cost (`PROJECTION`):** Adding a `~40–60 LOC` `LoopResModel` subclass in `convert_hf_to_gguf.py` (exporting `qwen3loopres` metadata `loop_layers=[7,21]`, `steps=3`, `attn_res_blocks=2`, `previous_step=1` plus the `212` `[2048]` vectors — or load-time-folding `bias` and `content_norm.weight * content_key` directly in `llama-model.cpp`) produces a `~3.21 GiB` BF16 / `~1.83 GiB` Q8_0 GGUF.
3. **Dual-HW Numerical Reference Oracle for `GGML_OP_LOOPRES_MIX_NORM`:**
   - **Zen 5 (`EPYC 9655`) & MI210 (`ROCm 6.2`):** At `3.21 GiB` BF16 (`MIT` license), `oahzxl/LoopRes-Qwen3-1.7B` loads cleanly via `NUS-HPC-AI-Lab/LoopRes` (`@3e94a59d`) in eager PyTorch (CPU or ROCm) with `0.828 MiB` LoopRes weights.
   - **Recommendation:** Do **not** download proactively while `INF-50` Gate K0 (`LOOPED-QWEN38-K0-SMOKE` on `loopedqwen`) is still pending. If Gate K0 clears GO and triggers implementing `GGML_OP_LOOPRES_MIX_NORM` in `llama.cpp`, pull `oahzxl/LoopRes-Qwen3-1.7B@cf7ff6bf4b26` as the exact ground-truth parity oracle (comparing fused HIP wave64 and Zen 5 AVX-512 `GGML_OP_LOOPRES_MIX_NORM` layerwise tensors against PyTorch eager FP32-accumulated reference within `<1e-3` BF16 / `<1e-5` F32).

---

## 6. Surfaced Sources Register for Sweep 3 (Wave 3)

*(Only URLs/arXiv IDs directly observed in our 4 primary sources; excludes items already processed in Sweep 1/2.)*

| Priority (Sweep 3?) | URL | Source Entry | Reason / Relevance to EPYC |
|---|---|---|---|
| **HIGH (Sweep 3)** | `https://arxiv.org/abs/2608.24938` | `intake-3250` | **ExFold** (Wu et al. 2026): *Unified Expert Folding for Training-Free MoE Prefill-Decode Acceleration* — folds excluded experts into retained ones via calibrated scalar projectors (compare vs KEEP/SlimWise/REAP for lossless or low-KLD `Q38FN` folding) |
| **HIGH (Sweep 3)** | `https://arxiv.org/abs/2606.00206` | `intake-3250` | **Lotfi et al. (2026):** *Quantized Reasoning Models Think They Need to Think Longer, But They Do Not* — directly relevant to `INF-80` token-bloat audits on quantized `Q38FN`/`DS41` |
| **MEDIUM** | `https://github.com/MoonshotAI/Attention-Residuals` | `intake-3252` | Official Kimi Team Block AttnRes code (Algorithm 1 two-phase online-softmax + PP cache reference) |
| **MEDIUM** | `https://arxiv.org/abs/2607.00466` | `intake-3250` | **ELDR** (Choi et al. 2026): *Expert-Locality-Aware Decode Routing for PD-Disaggregated MoE Serving* |
| **MEDIUM** | `https://arxiv.org/abs/2511.02237` | `intake-3250` | **OEA** (Oncescu et al. 2025): *Opportunistic Expert Activation: Batch-Aware Expert Routing for Faster Decode Without Retraining* |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2512.13525`, `2602.07265`, `2411.08982` | `intake-3250` | MoE batching/disaggregation peers (`Janus`, `XShare`, `Lynx`) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2605.29192`, `2410.08589`, `2504.05586`, `2410.12013` | `intake-3251` | DEP ecosystem (`ReasonOps`, `HC-SMoE`, `Finding Fantastic Experts` EAN, `MoE-Pruner`) |
| **LOW / CONTEXT** | `https://arxiv.org/abs/2512.08296`, `2606.13003` | `intake-3251` | Multi-agent scaling/efficacy context (`Kim et al. 2025`, `Jwalapuram et al. 2026`) |
| **LOW / CONTEXT** | `https://huggingface.co/datasets/oahzxl/LoopRes-Qwen3-SFT` | `intake-3253` | Official `LoopRes` SFT distillation dataset (`Qwen3-8B` and `Qwen3-235B-A22B` splits) |
