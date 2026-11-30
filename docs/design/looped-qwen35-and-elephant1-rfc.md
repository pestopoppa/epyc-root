# RFC: Native Looped-Layer Execution in `epyc-llama` (`qwen35.cpp`) & the `elephant-1` Quality-Boost Program

| Field | Value |
|---|---|
| **Document ID** | `RFC-LOOPED-QWEN35-ELEPHANT1-20261130` |
| **Status** | Operator-Ratified Scope (`Phase 1 #40a` & `Phase 2 #40b` APPROVED; `Phase 3` Distillation SKIPPED; CPU `Q8_0` Target Hosting) |
| **Date** | 2026-11-30 |
| **Repos Touched (Planned)** | `epyc-llama` (fresh `llama.cpp-experimental` branch off `C26` — **never** frozen `v10`), `epyc-inference-research` (eval & Phase 3 optional distillation), `epyc-orchestrator` (`typed_decisions` routing policy) |
| **Target Hardware** | AMD Instinct MI210 (`gfx90a`, CDNA2, `64 GiB` HBM2e, `1638 GB/s` peak, ROCm 6.2) & AMD EPYC 9655 Zen 5 (`96C/192T`, AVX-512, `1.13 TB` DDR5-5600 `E22` `485.9–539.3 GB/s`) |
| **Kernel Baselines** | Frozen production `v10` (`ffc1bac82`, binary `10303`); experimental `C25` (`e2248eb21`, `10784`) & `C26` (`cfaaa871f`, `10802`; source base `c24-tier1-src-20261129` `b541fe68d`) |
| **Claim Grammar** | **MEASURED** = verified local EPYC/MI210 observation; **CLAIMED** = audited external primary source on disk; **PROJECTION** = explicit arithmetic over measured inputs. |
| **Policy Compliance** | Complies with `vidya-belief-quarantine` (commit SHAs + artifact paths cited directly; no `[belief: ...]` or `VB-*-WIRE` tags) and `2026-11-24` GPU-training hold (`Phase 3` strictly trigger-gated). |

**Authoritative Ground-Truth Sources Audited:**
1. Cluster D Deep Dive: [looped-qwen38-recurrent-depth-and-df2-plan.md](file:///workspace/research/deep-dives/intake-nov30-mega-batch/looped-qwen38-recurrent-depth-and-df2-plan.md) (`jasontitus/loopedqwen@7c8cecc`, `sliderforthewin/Looped-Qwen3.8-27B@1217684`, Apple `LoopCD` `arXiv:2610.02185v1`, `DF2` recalibration & `model-mtp.safetensors`).
2. Research Intake `intake-1269`: [intake_index.yaml](file:///workspace/research/intake_index.yaml#L112204-L112350) (`arXiv:2605.23872`, *Training-Free Looped Transformers*, Chen et al., 2026).
3. Paired 5-Split TD-19 Measurements: [td19_paired_synthesis_20261130.json](file:///mnt/raid0/llm/tmp/td19-open-deciders-smoke/td19_paired_synthesis_20261130.json), per-arm `results_*.json` & graft receipts in `/mnt/raid0/llm/tmp/td19-open-deciders-smoke/`.
4. Live `qwen35.cpp` & Hybrid Memory Implementation: [qwen35.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/models/qwen35.cpp) (`684` LOC), [delta-net-base.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/models/delta-net-base.cpp) (`873` LOC), [llama-graph.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/llama-graph.cpp), [llama-kv-cache.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/llama-kv-cache.cpp) (`3,929` LOC), [llama-memory-recurrent.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/llama-memory-recurrent.cpp) (`1,529` LOC), [llama-memory-hybrid.cpp](file:///mnt/raid0/llm/tmp/c24-tier1-src-20261129/src/llama-memory-hybrid.cpp) (`290` LOC).

---

## 1. Executive Decision Summary & Model Fleet Disposition

### 1.1 Strategic Objective

In our verified `2026-11-30` 5-split TD-19 open-deciders evaluation (`300/300` tickets, `900/900` questions on `known`/`fresh_known`/`tier_ablated`, `300/300` on `priority_forced_choice`/`priority_with_unknown`, `0` invalid responses across every arm), **`elephant-1` (`9.53 GB` Q8_0, `13.47 GB` peak MI210 VRAM)** emerged as the highest-efficiency typed decider in the fleet: it beats the incumbent `Qwen3.6-35B-A3B` (`37.80 GB`) by **`+8.79 pp`** on `known` (`80.23%` vs `71.44%`), cuts ECE by **`4.4×`** (`0.0405` vs `0.1789`), runs **`1.36×` faster** (`372.7 ms` vs `507.6 ms`), and already outperforms the `3×`-larger **`mammoth-1` (`28.60 GB`, `1,056.1 ms`)** on BOTH priority splits and on `known` calibration (`0.0405` vs `0.0654` ECE).

The remaining accuracy gap between `elephant-1` and `mammoth-1` is narrow and localized strictly to the main factual/routing splits: **`-2.96 pp`** on `known` (`80.23%` vs `83.19%`), **`-1.11 pp`** on `fresh_known` (`81.44%` vs `82.55%`), and **`-0.28 pp`** on `tier_ablated` (`79.29%` vs `79.57%`). Because both `elephant-1` (`Qwen3.5-9B`, `32L`) and `mammoth-1` (`Qwen3.5-27B`, `64L`) share the exact `qwen35` hybrid GatedDeltaNet + Full-Attention architecture as `Looped-Qwen3.8-27B` (`64L`), building native looped-layer execution in `epyc-llama` (`src/models/qwen35.cpp`) yields a **staged, kill-gated dual-payoff program**:

1. **Phase 1 (`#40a`, ~0.5 eng-day, 0 train hrs, ~15 min MI210):** Training-free damped Forward-Euler mid-stack looping (`arXiv:2605.23872`) + `LoopCD-Hidden` (`arXiv:2610.02185v1`) inside `qwen35.cpp` with strict hybrid GDN/non-causal FA state isolation. Tests immediately whether `elephant-1` closes `>= +1.5 pp` of the `mammoth-1` gap for zero training cost and zero extra KV/GDN VRAM.
2. **Phase 2 (`#40b`, ~650–900 LOC, 4–7 eng-days, 0 train hrs):** Full native `LoopedQwen35` runtime (`48 + 16*T` logical hybrid cache slots, `WorkspaceEntry`, `CrossPassMixer`, pass-gated LoRA sidecar GGUF, `LoopCD-Hidden`, final-pass DFlash2 tap `il=34`). Immediately unlocks MIT **`Looped-Qwen3.8-27B`** (`v3.1/ckpt_200.safetensors` + zero-train calibrated `model-mtp.safetensors`), unlocks Phase 3 `elephant-1` adapters, and carries **`~85%` forward-portability to `Qwen4`**.
3. **Phase 3 (SKIPPED per Operator 2026-11-30T17:39Z):** Kept below as archived cost reference only (`~2.5–4 eng-days`, `~4.5–13.0 MI210-h`). Operator elected to skip `mammoth-1 → elephant-1` distillation training and instead tune `elephant-1` purely via zero-training Phase 1 (`#40a` damped-Euler + `LoopCD-Hidden`), experimenting on MI210 (`~12 min` sweep) and targeting **EPYC CPU `Q8_0` hosting (`0` MiB GPU VRAM, `24T`/`48T`)** so MI210 stays dedicated to flagship generation.

### 1.2 Verified 5-Split TD-19 Benchmark Matrix (**MEASURED**, 2026-11-30)

All values extracted directly from [td19_paired_synthesis_20261130.json](file:///mnt/raid0/llm/tmp/td19-open-deciders-smoke/td19_paired_synthesis_20261130.json) and `/mnt/raid0/llm/tmp/td19-open-deciders-smoke/results_*.json` (`n=300` paired tickets per split; McNemar $p$-values paired against `incumbent_qwen36_35b`).

| Model / Arm (Build) | Disk (GB) | Device / Peak VRAM | `known` Clean% / ECE / p50 | `fresh_known` Clean% / ECE | `tier_ablated` Clean% / ECE | `pfc` Clean% / ECE / p50 | `pwu` Clean% / ECE | `known` Allowed Mass |
|---|---:|---|---|---|---|---|---|---:|
| **`mammoth-1` Q8_0** (`C26` `cfaaa871f`, non-causal) | `28.60` | MI210 / `33.36 GB` | **`83.19%`** / `0.0654` / `1,056.1 ms` | **`82.55%`** / `0.0416` | **`79.57%`** / `0.0515` | `44.68%` / `0.1549` / `295.3 ms` | `44.73%` / `0.1263` | `0.5152` |
| **`elephant-1` Q8_0** (`C26` `cfaaa871f`, non-causal) | `9.53` | MI210 / `13.47 GB` | **`80.23%`** / **`0.0405`** / `372.7 ms` | `81.44%` / `0.0458` | `79.29%` / `0.0553` | `46.00%` / `0.1241` / `107.9 ms` | `47.38%` / `0.1201` | `0.5285` |
| **`KnowLine-4B-header` Q8_0** (`v10` `ffc1bac82`, causal) | `4.61` | MI210 / `5.80 GB` | `75.43%` / `0.0514` / `291.2 ms` | `79.83%` / **`0.0331`** | `78.97%` / `0.0517` | **`54.52%`** / `0.0812` / `99.9 ms` | **`53.74%`** / `0.0793` | **`0.9778`** |
| **`KnowLine-4B-rt` Q8_0** (`v10`, causal) | `4.61` | MI210 / `5.80 GB` | `73.40%` / **`0.0396`** / `390.9 ms` | `77.25%` / `0.0431` | `78.92%` / `0.0500` | `48.38%` / `0.0575` / `123.2 ms` | `49.20%` / **`0.0282`** | `0.9852` |
| **`KnowLine-4B-no_rt` Q8_0** (`v10`, causal) | `4.61` | MI210 / `5.80 GB` | `71.59%` / `0.0534` / `252.8 ms` | `75.51%` / `0.0442` | `74.41%` / `0.0504` | `43.98%` / `0.0663` / `81.3 ms` | `45.62%` / `0.0347` | `0.9880` |
| **`KnowLine-4B-no_rt` CPU-q0** (`v10`, `24T` 1 quarter) | `4.61` | CPU q0 / `0 GB` VRAM | `71.59%` / `0.0515` / `1,834.1 ms` | `75.67%` / `0.0473` | `74.51%` / `0.0510` | `43.75%` / `0.0706` / `513.5 ms` | `45.81%` / `0.0379` | `0.9879` |
| **`KnowLine-35B-rt` Q4_K_M** (`v10`, causal) | `21.71`* | CPU 48T / `0 GB` VRAM | `72.21%` / `0.0516` / `2,086.3 ms` | `75.75%` / `0.0481` | `72.28%` / `0.0725` | `33.46%` / `0.1937` / `624.8 ms` | `32.73%` / `0.1992` | `0.9987` |
| **`KnowLine-35B-no_rt` Q4_K_M** (`v10`, causal) | `21.71`* | CPU 48T / `0 GB` VRAM | `71.52%` / `0.0459` / `1,096.6 ms` | `75.49%` / `0.0466` | `72.10%` / `0.0758` | `34.12%` / `0.1934` / `345.0 ms` | `33.34%` / `0.1764` | `0.9986` |
| **Incumbent `Qwen3.6-35B-A3B` Q8_0** (`v10`, causal) | `37.80` | MI210 / `36.01 GB` | `71.44%` / `0.1789` / `507.6 ms` | `73.15%` / `0.1703` | `73.34%` / `0.1609` | `38.64%` / `0.3968` / `173.4 ms` | `38.16%` / `0.3883` | `0.9999` |

*\*Disk note: `/mnt/raid0/llm/models/mradermacher/KnowLine-35B-A3B-Gen1-GGUF/KnowLine-35B-A3B-Gen1.Q4_K_M.gguf` occupies `21.71 GB` (`20.22 GiB`) on disk; its `Q8_0` variant is `37.9 GB` (same `~38 GB` `35B-A3B` MoE footprint class as incumbent `Qwen3.6-35B-A3B-MTP-Q8_0.gguf` at `37.80 GB`) and was never pulled.*  
*Statistical note (`known` vs incumbent): `mammoth-1` McNemar `b/c = 92/23`, $p = 5.79\times 10^{-11}$ (cluster 95% CI `[+0.1149, +0.3103]`); `elephant-1` `b/c = 64/26`, $p = 7.66\times 10^{-5}$ (`fresh_known` `68/24`, $p = 4.94\times 10^{-6}$, CI `[+0.0335, +0.2906]`); `KnowLine-4B-header` `pfc` `83/45`, $p = 9.96\times 10^{-4}$ (CI `[+0.0196, +0.2826]`); `KnowLine-35B-rt` `pfc` `24/43`, $p = 0.0271$ (**worse** than incumbent).*

### 1.3 Model Fleet Disposition

| Model | On-Disk Size (Class) | Disposition | Verified Engineering Rationale |
|---|---|---|---|
| **`KnowLine-35B-A3B-Gen1`** | `21.71 GB` Q4_K_M (`37.9 GB` Q8_0 class) | **DEPRECATE & DELETE NOW** | **Strictly Pareto-dominated on every split and latency axis.** `KnowLine-4B-header` (`4.61 GB`, `291.2 ms`) beats `KnowLine-35B-rt` (`2,086.3 ms`) by `+3.22 pp` `known`, `+4.08 pp` `fresh_known`, `+6.69 pp` `tier_ablated`, **`+21.06 pp` `pfc`** (`54.52%` vs `33.46%`), and **`+21.01 pp` `pwu`** (`53.74%` vs `32.73%`), in `7.2×` lower latency and `4.7×` smaller disk (`8.2×` vs Q8_0). Even `KnowLine-35B` `pfc`/`pwu` loses to incumbent `Qwen3.6-35B` (`-5.18 pp` / `-5.43 pp`). Immediate deletion reclaims **`21.71 GB` (`20.22 GiB`)** of scarce RAID0 headroom (`228 GiB` free / `150 GiB` floor); never pull the `37.9 GB` Q8_0 quant. |
| **`KnowLine-4B-Gen5.5` Q8_0** | `4.61 GB` | **KEEP (Permanent Fleet Specialist)** | Unmatched on priority splits (**`54.52%`** `pfc`, **`53.74%`** `pwu` in `--header` mode, beating `mammoth-1` by `+9.84 pp` / `+9.01 pp` and `elephant-1` by `+8.52 pp` / `+6.36 pp`), supports standard **causal KV prefix caching**, runs on **frozen production `v10`** (`ffc1bac82`) with zero kernel upgrade dependency, exhibits **`0.978`–`0.989` allowed-token mass** (`0.9778` `known`, `0.9829` `pfc`, vs `0.24–0.53` for openjev non-causal models), and runs cleanly on **1 EPYC CPU quarter (`q0`, `24T`)** with zero GPU footprint (`71.59%` / `75.67%` bit-consistent with MI210). |
| **`mammoth-1` Q8_0** | `28.60 GB` (+`28.60 GB` grafted tmp) | **HOLD → RETIRE AFTER KILL-GATE** | Retained strictly as (a) the accuracy ceiling comparator (`83.19%` `known`, `82.55%` `fresh_known`), and (b) the optional Phase 3 offline soft-logit KL distillation teacher. **Retirement trigger:** once looped `elephant-1` reaches **`>= 82.5%`** clean balanced accuracy on `known` (within `<= 0.7 pp` — comfortably inside `<= 1.0 pp` — of `mammoth-1`) with `ECE <= 0.0505` and `p50 <= 550 ms`, retire and delete `mammoth-1` (`+28.60 GB` model disk + `+28.60 GB` tmp reclaim), consolidating the typed-decision fleet to `elephant-1` + `KnowLine-4B` (`14.14 GB` total). |
| **`elephant-1` Q8_0** | `9.53 GB` | **KEEP & BOOST (Primary Decider Target)** | Already `2.83×` faster (`372.7 ms` vs `1,056.1 ms`), `3.0×` smaller on disk (`9.53` vs `28.60 GB`), `2.5×` smaller in VRAM (`13.47` vs `33.36 GB`), and `38%` better calibrated (`0.0405` vs `0.0654` ECE) than `mammoth-1`, while trailing only `-2.96 pp` on `known` and `-1.11 pp` on `fresh_known`. Target of Phases 1 & 3. |

---

## 2. Phase 1 (`#40a`): Training-Free Damped-Euler + `LoopCD-Hidden` in `qwen35.cpp`

**Effort:** `~0.5 eng-day` (`~90–130 LOC`) · **Training Cost:** `0` GPU-h · **Eval Budget:** `~15 min` MI210 · **Extra VRAM:** `0 B`

### 2.1 Exact Architecture Comparison (`qwen35` Family)

All dimensions verified directly from local GGUF headers (`elephant-1.Q8_0.grafted.gguf`, `mammoth-1.Q8_0.grafted.gguf`, `Qwen3.8-27B-Q8_0.gguf`).

| Architectural Parameter | `elephant-1` (Phase 1 & 3 Target) | `mammoth-1` (Comparator / Teacher) | `Qwen3.8-27B` (Phase 2 Target) |
|---|---|---|---|
| Base Trunk & GGUF Arch | `Qwen3.5-9B` (`qwen35`) | `Qwen3.5-27B` (`qwen35`) | `Qwen3.8-27B` (`qwen35`) |
| Trunk Blocks (`GDN` / `FA`, 3:1 pattern) | **`32`** (`24 GDN + 8 FA`; FA at `3,7,11,15,19,23,27,31`) | **`64`** (`48 GDN + 16 FA`; FA at `4i+3`) | **`64`** + `1` MTP (`48 GDN + 16 FA`) |
| `embedding_length` ($d$) / `ffn` ($d_{\text{ff}}$) | **`4096`** / **`12288`** | **`5120`** / **`17408`** | **`5120`** / **`17408`** |
| Full Attention (`n_head` / `n_kv` × `head_dim`) | `16 Q` (gated `q_proj` `8192`) / `4 KV × 256` | `24 Q` (gated `q_proj` `12288`) / `4 KV × 256` | `24 Q` (`12288`) / `4 KV × 256` |
| GatedDeltaNet (`n_k` / `n_v` × `d_state`, `conv`) | `16 K / 32 V × 128` (`d_inner=4096`, `qkv=8192`, `conv=4`) | `16 K / 48 V × 128` (`d_inner=6144`, `qkv=10240`, `conv=4`) | `16 K / 48 V × 128` (`d_inner=6144`, `qkv=10240`, `conv=4`) |
| `vocab_size` / Total Params / Tensors | `248,320` / **`8,953,803,264` (`8.95B`)** / `427` | `248,320` / **`26,895,998,464` (`26.90B`)** / `851` | `248,320` / `~27.4B` (w/ MTP) / `866` |
| `qwen35.attention.causal` | **`False`** (non-causal two-block) | **`False`** (non-causal two-block) | **`True`** (standard causal) |
| GGUF `Q8_0` Size / BF16 Weight Footprint | **`9.53 GB`** (`8.87 GiB`) / **`16.68 GiB`** | **`28.60 GB`** (`26.63 GiB`) / **`50.10 GiB`** | `29.05 GB` (`27.05 GiB`) / `~50.1 GiB` |
| Per-GDN-Layer State (`s_l` + `r_l`, FP32 / BF16) | `2.094 MiB` / `1.094 MiB` (`32×128² + 3×8192`) | `3.117 MiB` / `1.617 MiB` (`48×128² + 3×10240`) | `3.117 MiB` / `1.617 MiB` |
| Min Kernel Requirement | `C26` (`cfaaa871f`, non-causal + `openjev`) | `C26` (`cfaaa871f`, non-causal + `openjev`) | `v10` (stock) / `C26+` (`LoopedQwen35`) |

### 2.2 Mathematical Formulation

Phase 1 composes two verified, zero-training inference primitives directly onto the frozen `elephant-1` trunk:

#### (A) `1/K` Damped Forward-Euler Mid-Stack Looping (`arXiv:2605.23872`, `intake-1269`)
Viewing a pre-norm residual block (or contiguous window of $W \in \{3, 4\}$ layers) $g(x) = x + F_g(x)$ as a unit-step ($h = 1$) Forward-Euler integration of $\dot{x} = F_g(x)$, re-executing the frozen block $K \in \{2, 3\}$ times with step size $h = 1/K$ yields the damped update:

$$x_{k+1} = \left(1 - \frac{1}{K}\right) x_k + \frac{1}{K}\, g(x_k) = x_k + \frac{1}{K}\big(g(x_k) - x_k\big), \qquad k = 0, \dots, K-1$$

Two execution modes are supported via runtime configuration:
- **`block` mode:** $g = L_{b-1} \circ \dots \circ L_a$ is the entire contiguous window $[a, b)$ of width $W = b - a = 4$, applied $K$ times with damped blending at window exit: $x_{k+1} = (1 - 1/K)\, x_k + (1/K)\, L_{[a,b)}(x_k)$.
- **`layer` mode:** Each individual layer $L_\ell$ ($\ell \in [a, b)$) is damped-iterated $K$ times in place before advancing to $L_{\ell+1}$: $x^{(\ell)}_{k+1} = (1 - 1/K)\, x^{(\ell)}_k + (1/K)\, L_\ell(x^{(\ell)}_k)$.

**Why this exact formulation (audited negative knowledge from `intake-1269`):**
1. **Naive undamped re-application diverges:** `K=4` undamped on `Qwen3-0.6B` blew LAMBADA PPL from `~13` to `1,054.12` (`-10.21 pp`); whole-network looping collapsed PPL to `6.3e5` (`-27.73 pp`).
2. **Higher-order / contractive solvers fail:** The block map is demonstrably non-contractive; Anderson acceleration is the single worst configuration tested (`-18.06 pp`), and all RK/higher-order schemes lose to damped Euler.
3. **Window size & placement:** Canonical `W = 4` centered at fractional depth `0.45–0.60` (`n=6` degrades `-0.82 pp`). On `elephant-1`'s `32`-layer trunk, **all three candidate windows `[12:16)`, `[14:18)`, `[16:20)`** span `0.438–0.563` center depth AND contain **exactly `3 GDN + 1 FA` layers**!
4. **Workload match (key advantage over generative chat):** `intake-1269` Appendix I established that headline `+0.5` to `+2.64 pp` gains occur on **prefill-only loglikelihood evaluation** (no decode-step divergence). TD-19 typed decision scoring (`systemone`) is **100% prefill-only single-token logprob extraction** (`predicted_ms = 0.001 ms`) — the exact regime where training-free damped Euler performs best!

#### (B) `LoopCD-Hidden` Exit Extrapolation (`arXiv:2610.02185v1` + `looped_qwen38.py:1298-1312`)
In `block` mode (where completed-iteration exit states $h_1 = x_1$ and $h_K = x_K$ share identical representation space right before Coda $L_b$), we optionally apply norm-preserving `LoopCD-Hidden` at `1.000×` FLOPs:

$$h_{\text{cd}} = \mathrm{rms\_match}\!\big(h_K + \omega\,(h_K - h_1),\; h_K\big), \qquad \mathrm{rms\_match}(u, v) = u \cdot \frac{\mathrm{RMS}(v)}{\mathrm{RMS}(u) + \epsilon}$$

- **Why `LoopCD-Hidden`, NOT `LoopCD-Logits`:** `elephant-1` has a `12–16`-layer coda after `[12:20)`; `LoopCD-Logits` would cost `+35%–50%` extra FLOPs plus duplicate coda KV/GDN caches (Table A7 of `arXiv:2610.02185v1`). `LoopCD-Hidden` adds `0` matmuls (`5` elementwise ggml ops).
- **Hard guardrails from `arXiv:2610.02185v1`:** (1) Contrast **only completed-iteration window exits** ($h_K$ vs $h_1$); never contrast intra-iteration intermediate layers (`DoLa`-style drops ARC-C `-20.6` to `-24.9 pp`). (2) Restrict $\omega \in \{0.0, 0.15\}$; $\omega \ge 0.6$ collapses generative/calibration accuracy (`-20 pp` at $\omega=1.0$).

### 2.3 Critical Hybrid GDN + Non-Causal FA State-Isolation Invariant

Audit of `results_elephant_1_grafted_gpu_c26.json` (`noncausal_two_block_audit`: `900/900 all_verified=True`) confirms that `elephant-1` executes TD-19 in **two-block non-causal mode**:
- **Block 1 (Context Prefill):** Non-causal prefill of the shared ticket context (`~101` tokens, `pass1_ms ≈ 64 ms`), writing bidirectional FA KV and forward GDN recurrent/conv state into the cache.
- **Block 2 (Question Scoring):** Non-causal prefill of each per-question suffix (`~58–83` tokens, `pass2_ms ≈ 44–60 ms`), reading cached Block-1 KV (`cache_n = 101`) and Block-1's terminal GDN state `S_in`.

Inspecting the live `C26` graph builders reveals **two mandatory state-isolation invariants** for Phase 1 looping in `src/models/qwen35.cpp`:

1. **GDN Recurrent + Conv State Read-Only Invariant (`delta-net-base.cpp:462-575, 764-808`):**
   - Currently, `build_layer_attn_linear` (`qwen35.cpp:412-484`) calls `build_conv_state` (which appends `ggml_cpy(conv_state_last, conv_state_update)` into `conv_states_all` at `delta-net-base.cpp:556`) and `build_recurrent_attn` (which appends `ggml_cpy(new_state, ssm_states_all)` at `delta-net-base.cpp:796-799`).
   - **Hazard if looped naively:** If layer `il` runs `K` times inside one ggml graph without gating writeback, pass `k=0` overwrites `conv_states_all[il]` and `ssm_states_all[il]` with post-sequence state $S_{\text{after}}^{(0)}$. Pass `k=1` then reads $S_{\text{after}}^{(0)}$ as the *initial* state for token 0 of the same ubatch — feeding the end of the sequence back into its beginning (a silent double-evolution corruption!).
   - **Required invariant:** Thread `bool write_state` into `build_layer_attn_linear`, `build_conv_state`, and `build_recurrent_attn` (and hoist/read `S_in` cleanly):
     - Passes `k = 0 .. K-2`: **`write_state = false`** — suppress BOTH `conv_states_all` and `ssm_states_all` writeback `ggml_cpy` nodes. Every pass reads the exact same immutable incoming state `S_in` (`0` on Block 1; Block-1 terminal state on Block 2).
     - Final pass `k = K-1`: **`write_state = true`** — commit `S_out` once so Block 2 inherits the clean final-pass recurrent/conv state.
   - *Note:* In `layer` mode, the same rule holds per layer `il` (`write_state = (k == K - 1)`). Zero extra GDN state buffers are allocated.

2. **Non-Causal Full-Attention KV Isolation (`llama-graph.cpp:3553-3566`):**
   - Currently, `build_attn` unconditionally executes `mctx_cur->cpy_k(ctx0, k_cur, k_idxs, il)` and `cpy_v(...)` before `mctx_cur->get_k/v` and `build_attn_mha`.
   - Add `bool write_kv` to `build_layer_attn` and `build_attn` (default `true` for all non-looped callers):
     - **`kv_mode = overwrite` (`cache=last`):** `write_kv = true` on all `k = 0 .. K-1`. Each pass overwrites the **same** `k_idxs` / `v_idxs` ubatch slice in-place (preserving cached Block-1 prefix cells untouched!), so pass `k` attends bidirectionally over `[K_prefix, K_cur^{(k)}]` and Block 2 inherits Block 1's final `K^{(K-1)}, V^{(K-1)}`.
     - **`kv_mode = first` (`cache=first`, Chen et al.'s robust default for MMLU-Pro `+2.64 pp`):** `write_kv = (k == 0)`. Pass `0` stores `K^{(0)}, V^{(0)}` into `k_idxs/v_idxs`; passes `k = 1 .. K-1` skip `cpy_k`/`cpy_v` and attend with updated `Q^{(k)}` over frozen `[K_prefix, K_cur^{(0)}]` and `[V_prefix, V_cur^{(0)}]`.
     - **`cache=none` is explicitly forbidden** (catastrophic `-58.91` GSM8K / `-23.40` MBPP in `intake-1269`).
   - Both `first` and `overwrite` require **`0 B` extra KV VRAM** and preserve `qwen35.attention.causal = False` two-block semantics identically.

### 2.4 Phase 1 Implementation Scope (`~90–130 LOC`, `~0.5 eng-day`)

Built strictly on a **fresh `llama.cpp-experimental` branch off `C26` (`cfaaa871f` / `b541fe68d`)** — never modifying frozen `v10`:

| File | Exact Change | Est. LOC |
|---|---|---:|
| `src/models/qwen35.cpp` (`684` LOC) | Parse opt-in runtime config (`LLAMA_TF_LOOP_WINDOW=a:b`, `LLAMA_TF_LOOP_K`, `LLAMA_TF_LOOP_MODE=block\|layer`, `LLAMA_TF_LOOP_KV=first\|overwrite`, `LLAMA_TF_LOOP_CD_OMEGA`); wrap `for (int il = 0; il < n_layer; ++il)` (`L155-203`) with damped Euler `ggml_scale`+`ggml_add` + `build_loop_cd_hidden`; pass `write_state` / `write_kv` flags to `build_layer_attn_linear` (`L369`) & `build_layer_attn` (`L256`). | `~65–85` |
| `src/models/delta-net-base.cpp` (`873` LOC) | Add default-`true` `bool write_state = true` to `build_conv_state` (`L462`) and `build_recurrent_attn` (`L764`); guard `conv_states_all` (`L556`) and `ssm_states_all` (`L796`) `ggml_cpy` behind `if (write_state)`. | `~15–20` |
| `src/llama-graph.h` / `src/llama-graph.cpp` | Add default-`true` `bool write_kv = true` to `build_attn` (`L3520`) guarding `cpy_k`/`cpy_v` (`L3558-3559`). | `~10–15` |
| Unit / Parity Canary | Verify (a) `K=1` bit-exact `0.0` logit diff vs unpatched `C26`; (b) `K=2` GPU-vs-CPU canary `|dp| <= 0.02`; (c) `noncausal_two_block_audit` `all_verified=True`. | `~10–15` |
| **Phase 1 Total** | **Zero new HIP/AVX kernels; zero base GGUF changes; zero VRAM increase** | **`~100–135 LOC` (`~0.5 d`)** |

### 2.5 Bounded TD-19 Sweep Matrix & Explicit GO / KILL Gates

#### Latency & MI210 Eval Time Projection (Grounded in Measured `405.7 s` Full 5-Split `elephant-1` Run)
- Measured baseline (`32L`): `405.7 s` for all 5 splits (`3,300` questions → `123 ms/q`), `ticket_p50 = 372.7 ms` (`prompt_p50 = 55.8 ms` per question).
- A `W = 4` window (`3 GDN + 1 FA`) is `4/32 = 12.5%` of trunk compute:
  - **`K=2` (`36` eff. layers, `1.125×` trunk):** projected `ticket_p50 ≈ 400–420 ms` (**PROJECTION**, `2.5×` faster than `mammoth-1`).
  - **`K=3` (`40` eff. layers, `1.250×` trunk):** projected `ticket_p50 ≈ 430–460 ms` (**PROJECTION**, `2.3×` faster than `mammoth-1`).

#### Structured Two-Stage Sweep (`~15 min` Total MI210 Budget — Avoiding `intake-1269` Appendix P Overfitting)

| Stage | Matrix Cells | Denominator & Est. MI210 Time | Purpose |
|---|---|---|---|
| **Stage 1a: Primary Mid-Stack Screen** | Windows **`[12:16)`, `[14:18)`, `[16:20)`** (all `3 GDN + 1 FA`, depth centers `0.44 / 0.50 / 0.56`) × **`K ∈ {2, 3}`** × **`mode ∈ {block, layer}`** (`12` cells, fixed `kv_mode=first, ω=0.0`) | Stratified `100`-ticket `known` screen (`300` q/cell × `~40 s` = **`~8.0 min`**) | Identify top-2 `(window, K, mode)` configurations without touching `fresh_known` or `tier_ablated` (prevents selection bias!). |
| **Stage 1b: Contrastive & KV-Mode Ablation** | Top-2 Stage 1a winners × **`kv_mode ∈ {first, overwrite}`** × **`ω ∈ {0.0, 0.15}`** (`<= 4` incremental cells, `block` mode for `ω=0.15`) | Same `100`-ticket `known` screen (`4 × ~40 s` = **`~2.7 min`**) | Test `LoopCD-Hidden` (`ω=0.15`) and `overwrite` vs `first` KV semantics cleanly. |
| **Stage 1c: Full 5-Split Confirmation** | Single winning configuration (plus `K=1` control check) on **all 5 frozen TD-19 splits** (`1,500` tickets / `3,300` questions) | Full `300/300` per split (`~7.5 min`, or `~4.0 min` for `known`+`fresh_known` first with early-stop kill!) | Unbiased held-out validation on `fresh_known`, `tier_ablated`, `pfc`, `pwu` + GPU-vs-CPU canary (`|dp| <= 0.02`). |

*(Total Stage 1a+1b+early-stop 1c = `~14.7 min`; full 5-split confirmation if Stage 1a/1b clears threshold = `~18.2 min` total MI210 time.)*

#### Phase 1 GO / KILL Thresholds

| Outcome | Exact Quantitative Gate (Full `300/300` Denominators) | Action |
|---|---|---|
| **SHIP + RETIRE `mammoth-1`** | `known` clean bal acc **`>= 82.50%`** (`>= +2.27 pp` over `80.23%`, within `<= 0.7 pp` of `mammoth-1`) AND `fresh_known >= 82.00%` AND `known ECE <= 0.0505` (`<= +0.01`) AND `known p50 <= 550 ms` AND `pfc/pwu` non-regressing (`>= 45.0% / 46.5%`) | Adopt looped `elephant-1` as primary decider; retire & delete `mammoth-1` (`+28.60 GB`); **skip Phase 3 distillation!** |
| **GO (Ship Phase 1 Boost)** | `known` & `fresh_known` clean bal acc **`>= +1.5 pp`** (`known >= 81.73%`) AND `ECE <= 0.0505` (regression `<= +0.01`) AND `p50 <= 550 ms` AND `0` invalid / `all_verified=True` | Ship Phase 1 config on `C26+`; retain `mammoth-1` comparator if gap `> 1.0 pp`; keep Phase 3 optional. |
| **KILL Phase 1 for `elephant-1`** | Best cell **`< +1.5 pp`** on `known`/`fresh_known` (or `< +0.5 pp` in Stage 1a) **OR** `ECE > 0.0505` **OR** `p50 > 550 ms` | **Hard stop** on Phase 1 tuning (do NOT launch an open-ended sweep!). Proceed directly to **Phase 2 (`#40b`)** for `Looped-Qwen3.8-27B` and gate **Phase 3** on operator approval. |

---

## 3. Phase 2 (`#40b`): Full Native `LoopedQwen35` Runtime in `llama.cpp`

**Effort:** `4–7 eng-days` (`~650–900 LOC` + tests) · **Training Cost:** `0` GPU-h · **Target Branch:** fresh `llama.cpp-experimental` off `C26` (`cfaaa871f` / `C25` `e2248eb21`)

### 3.1 Verified `LoopedQwen35` Architecture & Execution Semantics

Audited line-by-line against `jasontitus/loopedqwen@7c8cecc` (`looped_qwen38.py`, `vllm_looped_qwen38/layers.py`) and `sliderforthewin/Looped-Qwen3.8-27B@1217684` (`v3.1/ckpt_200.safetensors`: **`62,853,632` params, `682` tensors, `239.77 MiB` FP32**):

1. **Prelude (`L0 .. core_start-1`, e.g. `L0..23` on 27B / `L0..11` on `elephant-1`):** 100% frozen, executed once; outputs `anchor = h_{core_start - 1}`.
2. **Pass-0 Core (`core_start .. core_end-1`, e.g. `L24..39` on 27B / `L12..19` on `elephant-1`):** Executed with **core LoRA OFF**; outputs `m_0 = s_0`. When `T = 1`, coda LoRAs are also OFF, guaranteeing **bit-exact identity with stock trunk weights**.
3. **Extra Core Passes (`p = 1 .. T-1`, indexing `p_idx = min(p - 1, max_slot)`, `rem_idx = min(T - 1 - p, max_slot)`):**
   - **`WorkspaceEntry` (FP32, no SwiGLU):**
     $$n_s = \mathrm{RMSNorm}_s(s_{p-1}), \quad n_a = \mathrm{RMSNorm}_a(a), \quad \hat{s} = \mathrm{rms\_match}(n_s, a)$$
     $$x_0^{(p)} = a + \tanh\!\big(g_{\text{state}}(p,r)\big)\odot(\hat{s} - a) + g_{\text{mix}}(p,r)\odot\big([n_s, n_a]\, E_A^\top E_B^\top\big)$$
   - **`CrossPassMixer` (1 per core layer, FP32):**
     $$x' = x + \delta\kappa(p,r)\odot x + \gamma(p,r)\odot\big(\mathrm{RMSNorm}(s_{p-1})\, M_A^\top M_B^\top\big)$$
     *(Broadcasts core-exit state `s_{p-1}` to all core layers in pass `p`.)*
   - **Pass-Gated `LoRALinear` (BF16 pre-folded at load, rank-16, `alpha/r = 2.0`):** Modulated by `1 + pass_delta[p_idx] + rem_delta[rem_idx]` across `routing_and_out` (`wqkv, ssm_beta, ssm_alpha, ssm_out` on GDN; `wq, wk, wv, wo` on FA; `ffn_up, ffn_down` on MLP — `ffn_gate` and GDN `wqkv_gate` are NOT wrapped).
   - **Per-Pass Cache Isolation:** Unlike Phase 1's shared-slot overwrite, Phase 2 allocates **dedicated logical KV & GDN cache slots** per pass (`slot = core_start + W_core * p + (il - core_start)`) for autoregressive decode coherence across multi-thousand-token generations!
4. **`LoopCD-Hidden` Exit (before Coda `L_{core_end}`):**
   $$h_{\text{cd}} = \mathrm{rms\_match}\!\big(m_{T-1} + \omega\,(m_{T-1} - m_{\text{ref}}),\, m_{T-1}\big)$$
   Default on `Looped-Qwen3.8-27B` `v3.1`: `T=3, ω=0.15, ref="prev"` (`m_{T-2}`); at `T=2`: `ω=0.25, ref="first"` (`m_0`); disabled when `thinking=False` (`ω=0`).
5. **Coda (`core_end .. n_layer-1`):** Layers `core_end .. core_end + coda_lora_layers - 1` (`L40..51` on 27B = `144` tensors / `15.94M` params, `25.4%` of adapter) apply unconditioned rank-16 LoRAs iff `T > 1`; remaining layers (`L52..63`) run frozen.

### 3.2 Itemized File-by-File LOC & Engineering-Day Breakdown

Verified against actual line counts in `/mnt/raid0/llm/tmp/c24-tier1-src-20261129/`:

| # | File / Artifact (Existing LOC) | Exact Changes & Code Anchors | Est. LOC | Est. Effort | Risk |
|---|---|---|---:|---:|---|
| 1 | `src/llama-hparams.{h,cpp}` | Add `llama_loop_config` (`core_start`, `core_end`, `num_passes`, `t_max`, `coda_lora_layers`, `cd_omega`, `cd_ref`, `cd_rms_match`), `n_cache_slots() = n_layer + (t_max - 1) * (core_end - core_start)`, and `phys_layer(slot)` mapping helper. | `~60–80` | `0.4 d` | Low |
| 2 | `src/llama-adapter.{h,cpp}` (`497` LOC) | Add sidecar GGUF loader `llama_adapter_loop` holding FP32 `WorkspaceEntry`, FP32 per-layer `CrossPassMixer`, and BF16 pre-folded per-`(T, p)` core LoRAs + coda LoRAs (**zero base GGUF duplication**; `129.05 MiB*(T-1) + 30.40 MiB` on 27B). | `~160–200` | `1.0–1.5 d` | Low–Med |
| 3 | `src/llama-kv-cache.{h,cpp}` (`3,929` LOC; `L170-260`) | Size `map_layer_ids` to `n_cache_slots`; iterate `slot ∈ [0, n_cache_slots)`, query `hparams.has_kv(phys_layer(slot))`, `n_embd_k/v_gqa(phys_layer(slot))`, and `model.dev_layer(phys_layer(slot))`; allocate `12 + 4*T_max` logical KV layers. | `~80–110` | `0.6–1.0 d` | Medium |
| 4 | `src/llama-memory-recurrent.{h,cpp}` (`1,529` LOC; `L57-115`) | Resize `r_l`, `s_l`, `p_l`, `spk_l`, `spv_l`, `spgb_l` and `ctx_for_buft` tensor overhead to `n_cache_slots` (`36 + 12*T_max` active GDN slots); resolve `model.dev_layer(phys_layer(slot))`. Automatically preserves `(1 + n_rs_seq)` DFlash2/MTP rollback snapshot groups and `state_write`/`state_read` (`--ctx-checkpoints 32`). | `~80–110` | `0.6–1.0 d` | Medium |
| 5 | `src/llama-memory-hybrid.{h,cpp}` (`290` LOC; `L11-67`) | Pass `phys_layer`-aware `filter_attn` / `filter_recr` lambdas to `mem_attn` and `mem_recr`; verify `[TAG_RECURRENT_ROLLBACK_SPLITS]` (`split_equal`) invariant across logical slot count. | `~25–35` | `0.2 d` | Low |
| 6 | `src/models/qwen35.cpp` (`684` LOC; `L155-518`) | Split `build_layer_attn` (`L256`), `build_layer_attn_linear` (`L369`), and `build_layer_ffn` (`L505`) to take `(phys_il, cache_slot, pass_lora)`; disable `wqkv_cat` (`L271`) whenever active pass has LoRA; add `build_workspace_entry`, `build_cross_pass_mixer`, `build_loop_cd_hidden`; enforce **DFlash2 tap invariant** (`L156`: write `res->t_layer_inp[il]` for `il ∈ [core_start, core_end)` — specifically `il=34` — **only on final pass `p = T - 1`**!). Zero custom HIP/AVX kernels needed. | `~200–280` | `1.2–2.0 d` | Med–High |
| 7 | `tools/server/server-context.cpp` | CLI flags (`--loop-adapter`, `--loop-passes`, `--loop-cd-omega`, `--loop-cd-ref`); namespace slot/RAM prefix-cache compatibility key by `(loop_passes, loop_cd_omega, adapter_sha)` to prevent cross-depth prefix contamination. | `~35–50` | `0.3–0.5 d` | Low |
| 8 | `convert_looped_adapter_to_gguf.py` (new script) | Convert HF `ckpt_*.safetensors` + `ckpt_*.json` (`682` tensors for `Looped-Qwen3.8-27B`, or `346–418` for `elephant-1`) into sidecar GGUF with pre-fold option and SHA/tensor-count verification; also convert `model-mtp.safetensors` (`810 MB`, 15 BF16 tensors) into GGUF for zero-train `draft-mtp`. | `~100–130` | `0.5 d` | Low |
| 9 | `tests/test-looped-qwen35.cpp` + `test-recurrent-state-rollback` | Gate suite: (a) `T=1` bit-exact `0.0` diff vs stock `C26`; (b) `T=2` & `T=3+LoopCD` logit parity vs `vllm_looped_qwen38`/PyTorch reference within FP16/Q8 tolerance; (c) `test-recurrent-state-rollback` dirty-context & `DF2-12.1` `np=4` parity across `72` GDN slots; (d) `t_layer_inp[34]` final-pass capture test. | *(test LOC)* | `0.5–1.0 d` | Medium |
| **TOTAL** | **Native `LoopedQwen35` Runtime (`#40b`)** | **Zero new HIP/AVX kernels; 100% existing ggml ops** | **`~650–900 LOC`** *(excl. tests/Py)* | **`4.0–7.0 eng-days`** | **Medium** |

### 3.3 MI210 64 GiB VRAM Envelope & Zen 5 `E22` Roofline (`Looped-Qwen3.8-27B`)

Verified from [looped-qwen38-recurrent-depth-and-df2-plan.md §2.4](file:///workspace/research/deep-dives/intake-nov30-mega-batch/looped-qwen38-recurrent-depth-and-df2-plan.md#L131-L170) (`Qwen3.8-27B-Q8_0` `27.05 GiB` + `DFlash2-Q8_0` `1.92 GiB` + `DFlash2` KV `0.16 GiB` + `3.50 GiB` compute scratch; block-8 rollback multiplier `(1 + n_rs_seq) = 9×`):

| Depth `T` | Eff. Layers (`FA` / `GDN`) | Adapter (GiB) | GDN `np=4, r8` FP32 / **BF16** | `Q8_0` KV `384k` pool | Total `np=4, 384k` (**BF16 GDN**) | Max `Q8_0` KV @ `np=4` (FP32 / **BF16 GDN**) | MI210 `27B` Proj. `tok/s` (DF2 / MTP) | Zen 5 `96T E22` Proj. `tok/s` (Plain) |
|---:|---|---:|---:|---:|---:|---:|---|---|
| **`T=1`** | `64` (`16` / `48`) | `0.000` | `5.26` / `2.73 GiB` | `12.75 GiB` | `48.10 GiB` | `787k` / **`863k`** | `143.7` (**MEAS**) / `~55–65` | `~16–18` |
| **`T=2`** | `80` (`20` / `60`) | `0.156` | `6.58` / `3.41 GiB` | `15.94 GiB` | `52.13 GiB` | `594k` / **`670k`** | `~105–118` / `~45–55` | `~12.8–14.4` |
| **`T=3`** | `96` (`24` / `72`) | `0.282` | `7.89` / **`4.09 GiB`** | `19.12 GiB` | **`56.12 GiB`** | `466k` / **`542k`** | `~85–98` / `~38–46` | `~10.7–12.0` |
| **`T=4`** | `112` (`28` / `84`) | `0.408` | `9.21` / `4.78 GiB` | `22.31 GiB` | `60.12 GiB` | `375k` / **`451k`** | — | — |

- **MI210 Fit:** Production `:8083` (`np=4, -c 393216, Q8_0 KV, DFlash2 block-8`) fits comfortably at `T=2` (`52.1 GiB`) and `T=3` (`56.1 GiB`) using **`[TAG_GDN_STATE_BF16]`** (already wired at `qwen35.cpp:421`, saving `3.8 GiB` at `T=3`). *Warning:* combining `T=3` with `DF2-BLOCK16` (`17×` GDN rollback) requires BF16 GDN (`7.73 GiB`) and `-c <= 327680` to stay under `64 GiB`.
- **Wall-Clock Speedup Math:** Even on bandwidth-bound EPYC Zen 5 (`539.3 GB/s`), `+25%` (`T=2`) or `+50%` (`T=3`) extra weight reads per token is **net faster in wall-clock** whenever `<think>` compression exceeds `-20%` (`T=2`) or `-33%` (`T=3`); empirical `Looped-Qwen3.8-27B` compression is `-49%` to `-73%` (**CLAIMED**, yielding `1.5×–2.6×` faster answer latency at `T=2` and `1.2×–2.1×` at `T=3`, plus `+6.3 pp` LiveCodeBench v6 / `90.0%` AIME 2025 @ 24k).

### 3.4 Dual Payoff & Forward-Portability

1. **Immediate Zero-Train Payoff (`Looped-Qwen3.8-27B` + `model-mtp.safetensors`):** Unlocks MIT `v3.1/ckpt_200.safetensors` (`240 MB`) **and** the already-calibrated MIT **`model-mtp.safetensors` (`810 MB`, `3.57` accepted drafts/round, `0` MI210 training hours)** immediately after `#40b` lands, plus Gate **K0** zero-shot `DFlash2` screening (`1.5–2.0 MI210-h`) — respecting the `2026-11-24` `DF2-FT-1` GPU-training hold completely.
2. **`elephant-1` Adapter & `Qwen4` Portability (`~85%` Reusable):** Phase 2's `llama_loop_config` + logical hybrid cache slots + `WorkspaceEntry`/`CrossPassMixer`/pass-gated LoRA ops execute **any** `qwen35` looped adapter — including a Phase 3 `elephant-1` adapter (`32L, d=4096`) — with zero extra C++ code, and carry **`~85%` direct reuse into `Qwen4`** (`qwen4_exp` Flash-Next loop scaffolding already exists in `jasontitus/loopedqwen@7c8cecc`).
3. **Zero-FLOP Quantization Synergy (Optional Follow-On):** Offline `G1–G2` diagonal gauge equilibration + LoRA conjugation (`lora_a' = lora_a @ diag(s)`) paired with loop-aware `Q4/Q6/Q8` mixed precision (`L0/L23/L63/lm_head = Q8_0`, triple-executed core `L24..39 = Q6_K/Q8_0`, rest `Q4_K_M`) frees `+9–11 GiB` HBM2e on MI210 and speeds up Zen 5 CPU decode `~1.6×`. *(Hard architectural ban: NEVER apply `G4` `v ↔ o` Walsh-Hadamard on Qwen3.5/3.8 gated attention because `⊙ sigmoid(gate)` breaks Hadamard invariance.)*

---

## 4. Phase 3 (Trigger-Gated): `mammoth-1 → elephant-1` Soft-Logit Distillation

**Effort:** `~2.5–4.0 eng-days` · **MI210 Compute:** `~4.5–13.0 MI210-h` (`0.19–0.54` card-days) · **Status:** **HELD / TRIGGER-GATED**

### 4.1 Trigger Gate & Standing Operator GPU-Training Hold Alignment

Phase 3 is **strictly gated** by two conjunctive conditions — zero GPU training hours are executed until both are met:
1. **Technical trigger:** Phase 1 (`#40a`) fails to lift `elephant-1` to **`>= 82.5%`** clean balanced accuracy on `known` (leaving `> 0.7–1.0 pp` gap to `mammoth-1`'s `83.19%`).
2. **Governance trigger:** Explicit operator authorization lifting (or granting a scoped `<= 0.55` card-day exception to) the standing **`2026-11-24` GPU-training hold** (`handoffs/active/speculative-decoding.md:237`, `kernel-champion-and-promotion.md:88`).

### 4.2 Exact `elephant-1` Gated-Workspace Adapter Architecture (`~115 MB` FP32)

Mirroring `Looped-Qwen3.8-27B`'s proven Prelude / Core / Coda split onto `elephant-1` (`32L`, `d=4096`, `ffn=12288`, `8.954B` params, `entry_rank=128`, `mixer_rank=128`, `lora_rank=16`, `lora_alpha=32.0`, `M=7` extra-pass slots):
- **Prelude (`L0..11`, 12L = 9 GDN + 3 FA, 37.5%):** 100% frozen, detached (`torch.no_grad()`).
- **Recurrent Core (`L12..19`, 8L = 6 GDN + 2 FA, 25.0%):** Pass 0 frozen (LoRA OFF, bit-exact `T=1` identity); Extra Passes `p = 1..T-1` (`T_max = 4`) wrapped with FP32 `WorkspaceEntry`, FP32 `CrossPassMixer`, and pass-gated rank-16 `routing_and_out` LoRAs (`48` linears).
- **Coda (`L20..31`, 12L = 9 GDN + 3 FA, 37.5%):** Unconditioned rank-16 coda LoRAs on **`L20..29`** (`10L = 8 GDN + 2 FA`, leaving `L30..31` frozen for output-head stability; active iff `T > 1`).

| Component (`elephant-1`, `core=8L [12:20)`, `coda_lora=10L [20:30)`) | Modules | Tensors | Exact Parameters | Share | Storage (FP32) | Pre-Folded Serving Footprint |
|---|---:|---:|---:|---:|---:|---:|
| `WorkspaceEntry` (`r=128, M=7`) | `1` | `10` | `1,703,936` | `5.88%` | `6.82 MB` | `6.06 MiB` (FP32 / pass) |
| `CrossPassMixer` (`L12..19, r=128, M=7`) | `8` | `72` | `9,404,416` | `32.47%` | `37.62 MB` | `32.38 MiB` (FP32 / pass) |
| Core LoRAs (`L12..19`: 6 GDN + 2 FA, `r=16, M=7`) | `48` | `192` | `7,946,752` | `27.44%` | `31.79 MB` | `15.13 MiB` (BF16 / pass) |
| Coda LoRAs (`L20..29`: 8 GDN + 2 FA, `r=16, M=0`) | `60` | `120` | `9,904,128` | `34.20%` | `39.62 MB` | `18.89 MiB` (BF16, once for `T>1`) |
| **TOTAL (Recommended Default)** | — | **`394`** | **`28,959,232` (`0.323%`)** | **100%** | **`115.84 MB` (`110.47 MiB`)** | **`53.57 MiB × (T-1) + 18.89 MiB`** |

*(Sizing alternatives verified from exact GGUF dims: `coda_lora=6L [20:26)` → `24,991,232` params / `346` tensors / `99.96 MB` FP32; `coda_lora=8L [20:28)` → `26,991,104` params / `370` tensors / `107.96 MB` FP32; `coda_lora=12L [20:31]` → `30,959,104` params / `418` tensors / `123.84 MB` FP32.)*

### 4.3 Exact BF16 MI210 VRAM Budget (`~23–27 GiB / 64 GiB`)

Unlike `27B` (`50.10 GiB` BF16, which cannot fit alongside autograd on `64 GiB` MI210 without 8-bit/Q4 base quantization), **`elephant-1` (`8.954B`) fits natively in pure BF16 with `>37 GiB` headroom**:

| VRAM Component (`MI210 64 GiB`, ROCm 6.2 PyTorch, `T=3`, `B=4..8`, `seq_len=512`) | Exact Calculation | Footprint (GiB) |
|---|---|---:|
| Frozen `elephant-1` Base Weights (BF16) | `8,953,803,264 × 2 B` | **`16.68 GiB`** |
| Trainable Adapter Weights + Grads + AdamW `(m, v)` (all FP32) | `28,959,232 × (4 + 4 + 8) B` | **`0.43 GiB`** |
| Detached Stem (`L0..11` Prelude + Pass-0 `L12..19` under `torch.no_grad()`) | Zero autograd graph retained | **`0.00 GiB`** |
| Checkpointed Layer Boundaries (`16L` extra core + `12L` coda) | `28 × B(8) × 512 × 4096 × 2 B` | **`0.88 GiB`** |
| Active Recompute Block + FP32 WY Chunk Scan + FFN + Final-Token Sparse Top-128 Logits | WY `8×32×8×64×64×4B×4 ≈ 0.13 GiB` + FFN `0.29 GiB` + SDPA/head buffers | **`~1.5–3.5 GiB`** |
| ROCm 6.2 / HIP Caching Allocator & rocBLAS Workspace | Standard PyTorch/HIP pool headroom | **`~3.5–5.5 GiB`** |
| **TOTAL PEAK MI210 VRAM** | **`37–41 GiB` free headroom (zero base quantization, zero offload)** | **`~23.0–27.0 GiB`** |

### 4.4 Pure-PyTorch FP32 Log-Space WY GatedDeltaNet Scan (`~80 LOC`, Zero FLA/Triton)

Because `flash-linear-attention` (FLA) Triton kernels remain unproven/declined on ROCm 6.2 `gfx90a` (`K28-R2`, `df2-qwopus-scoping-20260915.md:261-264`), Phase 3 ports `_wy_scan_logg` + `_solve_unit_tril_batched` from `jasontitus/loopedqwen@7c8cecc` (`looped_qwen38.py:73-274`) directly to pure PyTorch (`torch.bmm` / rocBLAS + `torch.utils.checkpoint`, **`~80 LOC`, zero external kernel dependencies**):
- **Numerical stability:** Computes $\log g_t = -\exp(A_{\log})\,\mathrm{softplus}(a_t + \mathrm{dt\_bias}) \le 0$ directly in FP32, prefix-sums $c_t = \sum_{s \le t} \log g_s$, forms $\Gamma^{\text{strict}}_{ij} = \exp(c_i - c_j) \in (0, 1]$ for $i > j$ (guaranteed overflow-free), and inverts $(I + L) \in \mathbb{R}^{B \times 32 \times 64 \times 64}$ via **`O(\log 64) = 6` recursive `2×2` batched-GEMM stages** (`BL = -(T11_inv @ (L10 @ T00_inv))`).
- **Bit-exact validation oracle:** One `64×64` FP32 `(L, inv)` pair (`32 KiB`) fits inside a single EPYC Zen 5 core's `48 KiB` L1d cache; validating the `gfx90a` PyTorch WY scan forward & backward gradients against Zen 5 AVX-512 FP32 takes `< 5 min` before launch.
- **Inference path untouched:** At serving time, `llama.cpp` bypasses WY entirely and runs our fused CDNA2 `GDN-FUSED` (`915 GB/s` on MI210) and AVX-512 GDN kernels.

### 4.5 Non-TD-19 Teacher Soft-Logit KL Distillation & Compute Budget

1. **Contamination-Free Corpus Construction (Hard Hygiene Rule):**
   - Generate/curate `20,000–40,000` synthetic & public decision/classification prompts covering `choice`, `score` (0–3 ordinal), and `noul` (boolean) schemas formatted with the exact `systemone` two-block template (`enable_thinking=False`, non-causal attention mask matching production `C26`!).
   - Enforce **strict zero overlap** with frozen `TD-17`/`TD-19` fixtures via exact SHA-256 + 13-gram deduplication audit receipt before running a single forward pass.
2. **Offline `mammoth-1` Teacher Soft-Logit Capture (Zero Co-Residency):**
   - Run `mammoth-1.Q8_0.grafted.gguf` on `C26` MI210 (`1,135.4 s` measured for `3,300` TD-19 questions = `2.91 q/s` = `~10,500 q/h`). Capturing `20k–40k` prompts takes **`~1.9–3.8 MI210-h`**.
   - Store top-128 `(token_id: int32, logit: fp16)` per decision position = `768 B/prompt` → `40k` prompts = **`30.7 MB`** total on disk (zero RAID0 pressure!).
3. **Training Objective & Schedule:**
   - **Loss:** Temperature-scaled sparse top-128 KL distillation $\mathcal{L}_{\text{KL}} = \tau^2\, D_{\text{KL}}\!\big(p_{\text{mammoth}}^{(\tau)} \,\|\, p_{\text{elephant}}^{(T,\tau)}\big)$ at $\tau \in \{1.0, 2.0\}$ on the decision readout position, plus auxiliary calibration cross-entropy on the allowed decision-token subset and `T ∈ {2, 3}` random-depth sampling (with `T=1` frozen identity invariant preserved structurally).
   - **FLOPs/step & MI210-h Arithmetic (**PROJECTION** from exact `6.92B` trunk + `1.017B` `lm_head`):**
     - `T=2` (`40L` fwd, `20L` checkpointed bwd): `49.3 GFLOPs/tok` → `808.5 TFLOPs` per `16,384`-token step (`32` prompts × `512` tok) → `16.2–32.3 s/step` at `25–50` eff. TFLOPS (conservative for FP32 WY scan overhead on `181 TFLOPS` BF16 MI210).
     - `T=3` (`48L` fwd, `28L` checkpointed bwd): `63.2 GFLOPs/tok` → `1,035.3 TFLOPs` per `16,384`-token step → `20.7–41.4 s/step`.
     - **`500–1,000` optimizer steps** (`8.2M–16.4M` tokens = `16k–32k` decision examples @ `512` tok): **`2.3–9.0 MI210-h`** (mixed `T=2/3`, depending on step budget & `seq_len`).

| Phase 3 Work Package | Eng-Days | MI210 Compute (h) | Disk Footprint |
|---|---:|---:|---:|
| 1. Isolated ROCm 6.2 PyTorch venv + pure-PyTorch FP32 WY GDN scan (`~80 LOC`) + Zen 5 parity check | `1.0–1.5 d` | `0.2 h` | `<2 GiB` venv |
| 2. Synthetic/public non-TD-19 decision corpus + dedup receipt + offline `mammoth-1` top-128 logit capture (`20k–40k` prompts) | `0.5–1.0 d` | `1.9–3.8 h` | `~31 MB` logits |
| 3. `elephant-1` BF16 gated-workspace distillation trainer (`500–1,000` steps, `T∈{2,3}`, `~23–27 GiB` VRAM) | `0.7–1.0 d` | `2.3–9.0 h` | `116 MB` ckpt |
| 4. **Pre-Cutover PyTorch TD-19 5-Split Kill-Gate** + GGUF export & `C26+` parity verification | `0.3–0.5 d` | `0.25–0.5 h` | `116 MB` GGUF |
| **Phase 3 Total (Trigger-Gated)** | **`2.5–4.0 eng-days`** | **`~4.7–13.5 MI210-h` (`0.20–0.56` card-days)** | **`~150 MB` artifacts** |

### 4.6 Pre-Cutover PyTorch TD-19 Kill-Gate

Before exporting the adapter to GGUF or modifying any serving config, evaluate the trained PyTorch `Looped-elephant-1` checkpoint directly on the frozen 5-split TD-19 suite (`~15 min` MI210):
- **PASS (Promote & Retire `mammoth-1`):** `known >= 82.50%` (within `<= 0.7 pp` of `mammoth-1`'s `83.19%`), `fresh_known >= 82.00%`, `known ECE <= 0.0500`, `pfc >= 45.0%` & `pwu >= 46.5%` (zero priority collapse), and exported GGUF matches PyTorch within `|dp| <= 0.015` with `ticket_p50 <= 550 ms` (`~470–530 ms` projected at `T=3, 48L`). Upon PASS → cut over serving and delete `mammoth-1` (`+28.60 GB` model + `+28.60 GB` tmp reclaim).
- **KILL (Do Not Ship):** `known < 81.75%` OR `ECE > 0.055` OR priority regression `> 2 pp` → archive training logs and retain baseline `elephant-1` (`80.23%`) + `KnowLine-4B` (`54.52%` priority).

---

## 5. Master Effort, Compute & Risk Rollup + Staged Decision Flow

| Phase / Track | Eng-Days | MI210 Compute | Train GPU-h | Disk Delta | Kill-Gate / Stop Rule | Forward Portability | Hold Status |
|---|---:|---:|---:|---:|---|---|---|
| **Fleet Cleanup (Now)** | `0.05 d` | `0 h` | `0 h` | **`-21.71 GB`** (`KnowLine-35B` del) | Already proven strictly dominated across all 5 splits | N/A | **READY NOW** |
| **Phase 1 (`#40a`)** Training-Free Damped-Euler + `LoopCD-Hidden` | **`0.5 d`** (`~100–135 LOC`) | **`~0.25 h`** (`~15 min`) | **`0 h`** | `0 GB` | GO: `>= +1.5 pp` `known`/`fresh`, `ECE <= 0.0505`, `p50 <= 550 ms`; Retire `mammoth-1` if `>= 82.5%` | `100%` (`qwen35`/`qwen4`) | **READY NOW** (no training) |
| **Phase 2 (`#40b`)** Full Native `LoopedQwen35` in `llama.cpp` | **`4.0–7.0 d`** (`~650–900 LOC`) | **`~1.5–2.0 h`** (parity + K0) | **`0 h`** | `+1.05 GB` (`ckpt_200` + `model-mtp`) | `T=1` bit-exact; `T=2/3` parity vs vLLM; `test-recurrent-state-rollback` PASS; K0 role gate | **`~85%` to `Qwen4`** + unlocks `Looped-Qwen3.8-27B` & `elephant-1` | **READY NOW** (no training) |
| **Phase 3 (Optional)** `mammoth-1 → elephant-1` `115 MB` Adapter | **`2.5–4.0 d`** | **`~4.7–13.5 h`** (`0.20–0.56` cd) | `~2.3–9.0 h` (+`1.9–3.8 h` teacher) | **`-28.60 GB`** net (if `mammoth-1` retired) | PyTorch TD-19 `known >= 82.5%`, `ECE <= 0.050`, `p50 <= 550 ms` BEFORE GGUF export | `100%` WY scan + ROCm venv reusable for `DF2-FT-1` / `Qwen4` | **TRIGGER-GATED** (needs Phase 1 miss + operator hold lift) |

```mermaid
flowchart LR
    A["Fleet Cleanup Now\nDelete KnowLine-35B (+21.71 GB)\nKeep KnowLine-4B + elephant-1"] --> B["Phase 1 (#40a)\n~0.5 eng-day, 0 train h\nDamped Euler + LoopCD-Hidden\n~15 min MI210 TD-19 Sweep"]
    B --> C{"Phase 1 Gate:\nknown >= 82.5%?\nECE <= 0.0505, p50 <= 550ms"}
    C -- "YES (>= 82.5%)" --> D["Ship Phase 1 elephant-1\nRetire mammoth-1 (+28.6 GB)\nSkip Phase 3"]
    C -- "+1.5 to +2.2 pp" --> E["Ship Phase 1 Boost\nHold mammoth-1 Comparator"]
    C -- "KILL (< +1.5 pp)" --> F["Stop Phase 1 Tuning\nKeep Base elephant-1 (80.23%)"]
    E --> G["Phase 2 (#40b): 4-7 eng-days\nNative LoopedQwen35 in llama.cpp\nUnlocks Looped-Qwen3.8-27B + model-mtp"]
    F --> G
    D --> G
    G --> H{"Trigger Gate:\nGap > 1 pp AND Operator\nLifts GPU Training Hold?"}
    H -- "NO" --> I["Done: Looped-Qwen3.8-27B Live\nZero Training Hours Spent"]
    H -- "YES" --> J["Phase 3: ~2.5-4 eng-days\n~4.7-13.5 MI210-h BF16 Distill\nmammoth-1 -> elephant-1 (115 MB)"]
    J --> K{"PyTorch TD-19 Kill-Gate:\nknown >= 82.5%, ECE <= 0.050?"}
    K -- "PASS" --> L["Export GGUF -> Serve on C26+\nRetire mammoth-1 (+28.6 GB)"]
    K -- "FAIL" --> M["Archive & Abort Cutover\nKeep Base elephant-1 + KnowLine-4B"]
```

### Key Risks & Mitigations
1. **GDN Double-Evolution Corruption (Phase 1):** Prevented structurally by `write_state = (k == K - 1)` in `delta-net-base.cpp` and verified by `K=1` bit-exact identity + GPU/CPU canary (`|dp| <= 0.02`) + `noncausal_two_block_audit`.
2. **Hyperparameter Overfitting on `known` (Phase 1, `intake-1269` App. P lesson):** Prevented by locking the search grid to `3` depth-rule windows × `2` `K` values × `2` modes on a 100-ticket `known` slice, holding `fresh_known`, `tier_ablated`, `pfc`, and `pwu` strictly untouched for Stage 1c confirmation, and enforcing a hard `< +1.5 pp` kill bar.
3. **GDN Rollback & Multi-Slot State Regressions (Phase 2):** Prevented by extending `test-recurrent-state-rollback` to `72` GDN slots (`T=3`), enforcing `[TAG_GDN_STATE_BF16]` for `np=4, -c 393216` MI210 headroom (`56.12 GiB < 64 GiB`), and guarding `res->t_layer_inp[34]` capture strictly to final pass `p = T - 1`.
4. **TD-19 Benchmark Contamination (Phase 3):** Prevented by synthetic/public-only distillation prompt construction with automated hash + 13-gram deduplication against frozen `TD-17`/`TD-19` fixtures prior to teacher capture.

**Next:** Operator sign-off to (1) execute immediate `KnowLine-35B-A3B-Gen1` deletion (`+21.71 GB` RAID0 reclaim), (2) authorize `#40a` Phase 1 implementation + `~15 min` MI210 sweep on a fresh `C26` experimental branch (`kernel-champion-and-promotion.md` / `routing-program.md`), and (3) queue `#40b` Phase 2 native `LoopedQwen35` implementation (`4–7 eng-days`, zero training hours).
