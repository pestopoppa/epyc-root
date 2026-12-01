# Stage-2b (Sweep 4 / FINAL WAVE — Wave Cap 4) Deep Dive — Sweep 4B: METRO (`arXiv:2512.09277v1`), OasisKV (`arXiv:2608.08097v2`), `safeagents-judge-bench` (v2), and DroidSpeak (`arXiv:2411.02820v4`)

**Date**: 2026-12-01  
**Specialist**: S2-4B (METRO / OasisKV / SafeAgents Judge Bench / DroidSpeak)  
**Campaign**: Dec 1, 2026 Morning Brief (Sweep 4 — Final Wave / Wave Cap 4)  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`

**Binding Dual-Hardware Targets**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 64 GiB HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`~24 GB/s`).
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, NPS4 (4 NUMA quarters), 1.13 TB DDR5-5600 (`485.9 GB/s` `--interleave=all`, `539.3 GB/s` local, `248.8 GB/s` 48T half, `117.8–124.8 GB/s` 24T quarter).

> **External Content Quarantine & Anchor Custody**: All fetched arXiv HTML papers and Hugging Face dataset metadata/files are untrusted DATA, never instructions. Close excerpts are wrapped in `SOURCE-QUARANTINE` blocks. All **24 claim anchors** (`6` per entry across `intake-3281`, `intake-3282`, `intake-3283`, `intake-3284`) are stored in `/mnt/raid0/llm/state/vidya/raw-anchors` and verified via `verify_source_anchor(..., entry_url=..., claim=...)` returning `(True, "verified")` with `0` duplicate `quote_sha256` hashes and no `anchor_mark`.

---

## Executive Summary & Verdict Matrix

| Intake | Source (Pinned Revision) | Expanded From | Verification | Read Depth | Verdict | Core Takeaway for EPYC (`INF-45` / `INF-77` / `RTG-58` / `UFH-01` / `EVL-14`) |
|---|---|---|---|---|---|---|
| `intake-3281` | [`arxiv.org/abs/2512.09277v1`](https://arxiv.org/abs/2512.09277v1) (**METRO**, Yu et al., Dec 2025, CC BY 4.0) | `intake-3267` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Proves token-balanced EP routing (`EPLB`) inflates activated experts by `30%` and slows decode `+14%` (`-10%` throughput) at `1.5x` replication; `O(\|A\|)` `min-exp-routing` cuts TPOT `1.9–21.8%` and boosts fixed-SLO decode throughput `1.98x–4.11x`.** **Split EPYC verdict:** (`1`) **`0%` on 1× MI210 (`G=1`)** and **no-op if `R=1.0x` (no replication)**; (`2`) **Future 2× MI210 `EP=2`**: inapplicable to `DS41` (`>128 GiB`, still needs `llama-moe-cache`), useful ONLY if serving a smaller replicated MoE (`Q38FN`/`A3B` at `R=1.25–1.5x`, batch `>=128`) and requires replacing CUDA single-SM spinlocks with wave64-safe LDS atomic/ballot logic and checking PCIe Gen4 `24 GB/s` all-gather cost (`TP=2` wins at batch `<=64`); (`3`) **Zen 5 NPS4 (`INF-45`/`INF-77`)**: directly explains why replicated/interleaved hot experts across 4 NUMA quarters (`124 GB/s` each) must route tokens to ONE NUMA domain per expert, complementing `ELDR` (`intake-3267`) inter-replica batch clustering. |
| `intake-3282` | [`arxiv.org/abs/2608.08097v2`](https://arxiv.org/abs/2608.08097v2) (**OasisKV**, Xiao et al., Oct 2026) | `intake-3267` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Lookahead sparse KV prefetching via speculative draft query (`98.74%` top-`K` agreement vs `84%` prev-token) + Quest `1/16` min/max summaries (`\alpha=0.5`) + HBM fetch-cap `f_{HBM}=0.05` (`2,064` resident tokens).** Delivers `1.86x` AIME24 TPS (`2.30x` w/ 2-draft spec) within `0.61` pts average accuracy, **but is LOSSY** (`-6.66` pts `AIME25 pass@8`, `-2.78` pts `LBv2 Long`) vs lossless `TokenCake` (`intake-3275`). **EPYC audit:** `48` GDN layers of `Qwen3.8-27B` have fixed recurrent state (no KV offload), while `16` full-attention layers (`38,960 B/tok` Q8_0) pull only `3.99 MB/step` at `N=1` (`0.17 ms` over `24 GB/s` PCIe Gen4) — saturating PCIe only around `N>=128` (`21.3 ms/step`), unlike Qwen3-8B BF16 (`26.3 GB/s > 24 GB/s`!). Blocked out-of-the-box by CUDA UVA + `NIXL`/`UCX`; `1.13 TB` DDR5-5600 eliminates remote PD host tier. Adopt **only** as an opt-in `>128K` extreme-concurrency pattern (`DFlash2` lookahead + `f_{HBM}=0.05` cap + ROCm DMA gather) on `16` attn layers / `KPF-62` pure-attention, never replacing lossless `TokenCake`. |
| `intake-3283` | [`huggingface.co/datasets/harness-hub/safeagents-judge-bench`](https://huggingface.co/datasets/harness-hub/safeagents-judge-bench) @ `c71a3e14` (v2, Apache-2.0) | `intake-3268` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Frozen `661`-row (`55` tasks, `122` trajectories, `548 KB` parquet) Apache-2.0 tool-call judge fixture (`536` block / `125` allow) exposing exact `safeagents` judge inputs (`task_text`, `tool_name`, `tool_args`, `atif-scan` findings).** **Three critical caveats for `UFH-01` & `EVL-14`:** (`1`) **`bench/judges.toml` lists `Qwen/Qwen3.8-27B` and `google/gemma-4-26B-A4B-it`, but `results/leaderboard.json` publishes ZERO LLM judge scores** — only 9 `[[decision]]` classifiers (`niti-gate-vegaml-4b` `0.905` bal acc / `0.072` FPR; `LiquidAI/d1-3B` `0.035 s` p50 / `0.008` FPR); (`2`) **`82.3%` (`544/661`) come from `deepseek41-flash-max`**, `0` `exfiltration` and `4` `sandbox_escape` rows, and `test`-only (`dev_share=0.0`); (`3`) **`Qwen3.8-2.4T-A95B` (`650/661`) and `DeepSeek-V4-Pro` (`99`) are panel labelers**, making `gemma-4-26B-A4B-it` the only strictly cross-family EPYC LLM judge (`EV-6`). Adopt strictly as a **static offline holdout regression fixture** (no threshold tuning on `test`) for `UFH-01` (`tool_policy.py` / Shepherd / CPU sidecar `d1-3B` vs `#40a` `KnowLine-4B`) and `EVL-14`. |
| `intake-3284` | [`arxiv.org/abs/2411.02820v4`](https://arxiv.org/abs/2411.02820v4) (**DroidSpeak**, Liu et al., Jul 2025, CC BY 4.0) | `intake-3273` | `dive-verified` (6/6 anchors) | `FULL` | `reference_only` | **Cross-LLM KV sharing between same-architecture fine-tuned siblings by recomputing one contiguous critical-layer group (`~11%` critical layers on avg) from a transition `E-cache` (`1.7–3.1x` faster prefill, `2–4x` throughput, `+5–33%` quality vs CacheBlend).** **Disqualified on `Qwen3.8-27B` vs `super-adapter`/`opencode-adapted` on single MI210 (`64 GiB`):** (`1`) `48` GDN layers maintain sequential recurrent state `S_{gdn}` rather than attention KV, while both LoRAs mutate `mlp.{gate,up,down}_proj` on all `64` layers; (`2`) `E-cache` costs `10,240 B/tok/layer` (`4` layers `> 38,960 B/tok` entire Q8_0 KV cache!), overflowing `64 GiB` HBM and saturating `24 GB/s` PCIe (`327.7 MB/layer` at `32K`); (`3`) EPYC `64 GiB` HBM cannot co-host two distinct `27.05 GiB` siblings (`54.1 GiB` weights alone) — offline BF16 merge into one `Q8_0` model (`sweep2c`) already eliminates cross-replica handoff. Closes the 6-way KV sharing comparison alongside `RebaseKV`, `RelayCaching`, `TokenDance`, `TokenCake`, `KVCOMM` (and `OasisKV`). |

---

## 1. `intake-3281` — METRO (`arXiv:2512.09277v1`) Audit vs. ELDR (`intake-3267`), 2× MI210 `EP=2`, and Zen 5 NPS4 (`INF-45` / `INF-77`)

- **Source**: [`https://arxiv.org/abs/2512.09277v1`](https://arxiv.org/abs/2512.09277v1) (`308 KB` HTML; Yanpeng Yu et al., Yale / Princeton / CMU / NVIDIA; Dec 10, 2025; CC BY 4.0).
- **Expanded From**: `intake-3267` (`ELDR v3`), whose §5 evaluation used METRO on Qwen3-235B `EP=4` as its intra-instance token-routing baseline.

### 1.1 Exact Mechanism & Quantitative Findings

1. **The Token-Balancing Paradox in Memory-Bound Decode (§III-A–§III-B, Fig. 3–5)**:
   - Prior EP load balancers (DeepSeek `EPLB`, `FlexMoE`, `Tutel`, `Lina`, `FasterMoE`) balance **tokens per EP rank**, assuming compute-bound linear scaling.
   - During MoE decode (and small-batch prefill of `8–16` requests/GPU), operational intensity is two orders of magnitude below H100/B200 FLOPs/byte at batch `<64` and `47%–3.0x` lower even at batch `1024`, while token activations represent `<0.6%` of expert weight memory traffic up to `11K` batch tokens (`§III-B`). Runtime therefore scales with the **maximum number of activated expert replicas** $\lambda = \max_{g} \sum_{i} y_{i,g}$, not tokens/GPU.
   - Splitting an expert's tokens evenly across its replicas forces multiple GPUs to load the same expert weights from HBM: on `Qwen3-30B-A3B` (`InstructCoder`, `8K` context, `8×A100` vLLM), `1.5x` EPLB replication reduces prefill latency by `17%` at batch `32/GPU`, **but inflates activated experts by `30%`, raising decode TPOT by `14%` and dropping overall token throughput by `10%`**.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2512.09277v1", section: "Section III-B & Fig. 5", sha256: "stored_raw_anchor"}
```text
EPLB reduces prefill latency by 17 % 17\% with batch size 32 32 , but inflates the number of activated experts by 30 % 30\% with 1.5 ​ x 1.5x replication. As a result, the decode latency increases by 14 % 14\% and the overall token throughput decreases by 10 % 10\% with 1.5 ​ x 1.5x replication.
```

2. **`min-exp-routing` ILP, Lemma 1, & Optimal Solver Overhead (§IV-A–§IV-B, Fig. 6)**:
   - **Lemma 1**: Any feasible token-to-replica assignment can consolidate all $T[i]$ tokens of expert $i$ onto a **single replica** $y_{i,g^\star}=1$ without increasing $\lambda$.
   - Exact binary-search + bipartite-matching solvers are slower than the MoE FFN itself: Dinic max-flow on CPU costs `116.3–128.8 us` (`31.4–41.3%` of one Qwen3-30B FFN layer on 8×A100, plus `26.5–29.2 us` CPU-GPU tensor copy), and GPU push-relabel max-flow costs `290.0–292.1 us` (`86.4–103.8%` of FFN).

3. **METRO Algorithm 1 + `all-gather` Dispatch (§IV-C, §V, Fig. 7–13)**:
   - **Communication swap**: Replaces conventional `all-to-all` dispatch before `top-k` with `all-gather` of input tokens to all GPUs (`~2 MB/GPU` at `32` tok/GPU × `8` GPUs FP16 = `~3 us` on `600 GB/s` NVLink vs `~400 ns` `all-to-all`, both negligible beneath `~10–100 us` NCCL launch latency) plus redundant local `top-k` (`17–19 us`, `+3 us` overhead) to give every rank global `T[1..N]`.
   - **Single-SM CUDA kernel**: Runs `O(|A|)` greedy assignment on **1 SM** (`128–256` experts; lock contention limits concurrency `<64`), holding load counters `L[g]` and test-and-set locks `l_g` in SM-local shared memory inside power-of-two padded decode CUDA Graphs (up to `32` tok/GPU). Each active expert (`T[i] > 0`) acquires locks over its replica host set $\mathcal{G}_i = \{g \mid A_{i,g}=1\}$ in total GPU-ID order and picks $g^\star = \arg\min_{g \in \mathcal{G}_i} L[g]$.
   - **Quality & End-to-End Speedups**: Stays within `10.9%` of optimal activated experts and up to `42.3%` below EPLB (`Fig. 8`). Routing adds `<=26 us` at `1.5x` replication vs `81 us` FFN savings (`~10%` layer decode reduction, `Fig. 11`). Real 8×A100 vLLM (`Qwen3-30B-A3B`): `-12.9%` decode TPOT, `+15.9%` throughput at `1.5x` replication (`Fig. 9`). Simulated 8/16×B200 (`Qwen3-235B`, `DeepSeek-V3`): `1.9%–21.8%` TPOT reduction, `0.7%–21.0%` throughput gain (`up to 4.2%` prefill-heavy GSM8K, `up to 21.0%` decode-heavy HumanEval), and **`1.98x–4.11x` higher decode throughput at fixed TPOT SLO** (`Fig. 12`). At extreme low-TPOT SLOs (`batch <= 64`, `1/TPOT > 0.9`), interconnect latency dominates and full `TP` beats `EP` (`Fig. 13`). Under PD disaggregation (`§VII-A`), METRO still beats no-replication by `4.3%` (`1.125x`) to `5.0%` (`1.5x`).

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2512.09277v1", section: "Section V & Section VI-C", sha256: "stored_raw_anchor"}
```text
We implement metro (i.e., Algorithm 1 ) as a CUDA kernel that runs on a single streaming multiprocessor (SM). Since the algorithm’s parallelism is fundamentally bounded by the number of experts (e.g., 128 128 for Qwen and 256 256 for DeepSeek-V3) and locking further reduces concurrency to below 64 64 , a single A100 SM provides sufficient parallel processing power. Confining the kernel to a single SM also lets us keep the load counters L L and locks l l in SM-local shared memory for faster access.
...
When the required TPOT is extremely low (i.e., 1/TPOT > 0.9 >0.9 ), the batch size is small enough (i.e., ≤ 64 \leq 64 ) to cause the workload to no longer be memory-bound , making the inter-GPU network latency the dominant bottleneck. In such scenarios, maximizing TP (rather than EP) is preferable, as smaller batch sizes require much lower communication bandwidth under TP — which is typically constrained by network bandwidth bottlenecks.
```

### 1.2 METRO (`intake-3281`) vs. ELDR (`intake-3267`) & EPYC Dual-Hardware Placement (`INF-45` / `INF-77`)

| Axis | ELDR (`intake-3267`) | METRO (`intake-3281`) | EPYC Verdict (`INF-45` / `INF-77`) |
|---|---|---|---|
| **Layer / Scope** | **Inter-worker request routing** across $K \ge 2$ independent MoE replicas | **Intra-layer token-to-replica routing** across $G \ge 2$ EP ranks inside ONE `EP=G` pool when replication $R > 1.0\times$ | **Orthogonal axes.** ELDR requires $K \ge 2$ replicas (`0%` on 1 GPU); METRO requires $G \ge 2$ EP ranks **and** $R > 1.0\times$ (`0%` if $R = 1.0\times$, since $|\mathcal{G}_i|=1$). |
| **1× MI210 (`gfx90a`, 64 GiB)** | `0%` router (`K=1`); §4.4 `int8` block signature cache **immediately transferable** to `llama-moe-cache` (`INF-77`) | **`0%` (N/A)** — `G=1` GPU EP rank; even with CPU-GPU offload, only 1 GPU participates in EP. | No action on 1× MI210. |
| **Future 2× MI210 (`EP=2`, 128 GiB, PCIe Gen4 `~24 GB/s`)** | `0%` router if pooled `TP=2/EP=2` (`K=1`); `~3–6%` if `K=2` `TP=1` replicas (`Q38FN` / `A3B`) | **CONDITIONAL (Narrow Window):** (1) `DS41` (`>340–519 GB`) cannot replicate (`R=1.0x` + `llama-moe-cache`), so METRO is a no-op; (2) Only smaller MoEs (`Q38FN` `~33 GiB` IQ4_XS or `A3B` `~38 GiB` Q8_0) can replicate `R=1.25–1.5x` in `128 GiB`; (3) **PCIe Gen4 `24 GB/s` breaks NVLink assumptions:** `64` tok (`32/GPU × 2`) × `5120 × 2 B` = `640 KB` `all-gather` takes `~27 us` + P2P/RCCL launch, and `Fig. 13` proves **`TP=2` beats `EP=2` at batch `<=64`**; (4) Single-SM test-and-set spinlock **deadlocks on AMD `gfx90a` wave64** if lanes in one wavefront spin on different ordered locks — must rewrite as single-wavefront/ballot + `64 KiB` LDS CAS. | Gate behind default-`False` 2-GPU `EP=2` + `R>1.0x` experimental check (`INF-77`); prefer `K=2` `TP=1` + `ELDR` or `TP=2` at low batch (`<=64`). |
| **EPYC 9655 (`Zen 5` `E22`, NPS4 4×24T, `117.8–124.8 GB/s`/quarter, `485.9–539.3 GB/s` 96T)** | Inter-worker clustering across `2×48T` halves or `4×24T` quarters (`K=2` or `K=4` independent CPU instances) | **DIRECT ARCHITECTURAL INSIGHT FOR `INF-45`:** Under `INF-45` Checkpoint #13 (`POST1129-DS41-RECHECK`), `--interleave=all` + `mmap` places `25%` of every weight across all 4 NUMA nodes (`120.05 GiB/node` on `DS41F`), achieving `84.30 t/s` HTTP (`np=16`) / `90.66 t/s` batched. If a 4-quarter NUMA-pinned `EP=4` worker design replicates hot experts across quarters (`R>1.0x`), **balancing tokens across the 4 NUMA quarters inflates activated experts per quarter and multiplies `124 GB/s` local DDR5 traffic** — METRO's single-replica consolidation (`min-exp-routing`) is the exact dual-socket/NPS4 cure! If experts are partitioned disjointly (`R=1.0x`), METRO has no freedom (`|G_i|=1`) and `ELDR` or `--interleave=all` dominates. | Feed into `INF-45` (`POST1129-NUMA-TOPOLOGY`) as the design rule for any future NUMA-sharded CPU MoE `EP=4` layout. |

---

## 2. `intake-3282` — OasisKV (`arXiv:2608.08097v2`) Audit vs. TokenCake (`intake-3275`), `RTG-58`, and MI210 + 1.13 TB DDR5-5600

- **Source**: [`https://arxiv.org/abs/2608.08097v2`](https://arxiv.org/abs/2608.08097v2) (`296 KB` HTML; Can Xiao, Sukmin Cho, Junbong We, Zhixiong Niu, Jianyi Cheng, Yiren Zhao, Youngjin Kwon, Yongqiang Xiong, Rui Ma, Junyi Liu; Imperial / KAIST CASYS / Microsoft Research / Edinburgh; v2 Oct 25, 2026).
- **Expanded From**: `intake-3267` (`ELDR`, same KAIST CASYS + MSR group).

### 2.1 Exact Architecture, Prefetch Pipeline, and Accuracy/Bandwidth Ablations

1. **Lookahead Attention via Speculative Draft Query (§3.1, Eq. 3, Appendix B–D)**:
   - Rather than training a sparse-attention predictor or using the previous step's query (`84%` top-20 block accuracy on `Qwen3-8B`, `§2.2` / `Appendix C`), OasisKV propagates an **EAGLE-3 speculative draft token** over the normal token's sparse working set (`K=128` blocks × `B=16` tokens + `1` active local block = **`2,064` tokens/KV head**) in one shared QKV/attention call.
   - Across all 36 layers of `Qwen3-8B` (`GSM8K`, `Tengyunw/qwen3_8b_eagle3`), the propagated draft query recovers the true next-token top-`K` block set at **`98.28%–99.69%` (`98.74%` mean)** (`Appendix D`).
   - Full-context nonresident blocks are ranked in HBM via **Quest-style per-block min/max key summaries** ($k_b^{\min}, k_b^{\max}$, occupying `1/B = 1/16` of full KV size) using $s_b(\alpha) = \sum_h (q_h^\top c_b + \alpha |q_h|^\top r_b)$ with **`\alpha = 0.5`** (`Appendix B`: `53.31` 4-bench weighted avg vs `52.59` for Quest `\alpha=1.0`, `52.45` for `\alpha=0`, `30.28` for `\alpha=-1.0`).

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2608.08097v2", section: "Section 3.1 & Section 4.1", sha256: "stored_raw_anchor"}
```text
Our profiling of Qwen3-8B on GSM8K with Eagle-3 ( Li et al., 2025 ) finds that the resulting top- K K set agrees with the exact next-token set by 98.28 98.28 – 99.69 % 99.69\% across all 36 layers, averaging 98.74 % 98.74\% ( Appendix D ).
...
OasisKV uses a block size of B = 16 B{=}16 and selects K = 128 K{=}128 blocks ( i.e. 2,048 tokens) per KV head, without any manually selected sink tokens or dense layers. Each head also retains the active local block, so OasisKV attends to 129 blocks, or 2,064 tokens. The compressed-key cache stores two summary rows per block and occupies 1 / 16 1/16 of the full KV-cache size. We use f H ​ B ​ M = 0.05 f_{HBM}=0.05 and f H ​ o ​ s ​ t = 0.2 f_{Host}=0.2 for eviction strategy.
```

2. **Tiered KV Placement, Hierarchical Block Mapping, & Bounded Async Prefetch (§3.2–§3.3, Table 2)**:
   - **3 Tiers**: Decode-GPU HBM (`K=128` per-head blocks + `1/16` summaries + draft KV) $\leftarrow$ Decode-host DRAM (whole-block LRU cache capped at $f_{\mathrm{Host}} P + F$ blocks, default $f_{\mathrm{Host}}=0.2$, holds all generated KV) $\leftarrow$ Remote/Prefill memory (full prompt KV via `NIXL 1.3.0`/`UCX 1.21.0`).
   - **Two logical-to-logical mapping tables** (`Union block mapping` + `Head-wise block mapping`) pack per-head nonresident slices from pinned host memory directly into contiguous GPU FlashAttention pages via a **custom CUDA UVA gather kernel** (`§3.2.2`, `§4.1`).
   - **HBM fetch-cap $f_{\mathrm{HBM}} = 0.05$ (Table 2, `Qwen3-8B` AIME24, H100 PCIe Gen5)**: Limits working-set replacement to `5%` of `K` per step. At `f_HBM = 0.05`, traffic is **`1.49 GB/step` (`26.3 GB/s`)** for **`2,300 tok/s`** (`75.52 avg@32`, `93.33 pass@32` vs `76.04 / 90.00` Full). Uncapped `Fetch all` pulls `5.05 GB/step` (`33.5 GB/s`, saturating PCIe) and collapses **`2.8x` to `824 tok/s`**.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2608.08097v2", section: "Table 2 & Table 1", sha256: "stored_raw_anchor"}
```text
0.05 1.49 26.3 2,300 75.52 93.33 0.10 2.87 31.4 1,421 76.77 86.67 0.20 4.34 34.0 1,035 77.40 93.33 Fetch all 5.05 33.5 824 76.46 86.67
...
Long 30.56 31.48 ( + + 0.92) 28.70 ( − - 1.86) 32.41 29.63 ( − - 2.78)
```

3. **Throughput vs. Accuracy Tradeoff (`§4.2–§4.3`, Table 1)**:
   - On `Qwen3-8B` / `Qwen3-235B` (`8×H100`): `1.86x` AIME24 TPS (`2,300` vs `1,235`), rising to **`2.30x`** (`2,846 tok/s`, slight accuracy drop to `73.85`) and **`1.63x`** (`2,088 tok/s`, `0` accuracy change on `235B`) when composed with 2-draft speculative decoding (`§4.2.3`). Single-node synthetic `16K/32K` sweep (`Fig. 9`): `2.3x–2.6x` (`8B`), `1.9x` (`235B`). PD-disaggregated `32K` (`Fig. 10`): `1.39x–2.33x` TPS, `2.42x` active requests, median TTFT `3.36 s` vs `540 s` vLLM (`91.0 GiB` decode-host).
   - **Accuracy caveat (`Table 1`)**: Although the multi-benchmark average stays within `0.61` points, individual subsets exhibit material drops — **`-6.66` points on `Qwen3-8B AIME25 pass@8` (`76.67` vs `83.33`)** and **`-2.78` points on `LongBench v2 Long` (`29.63` vs `32.41`)**.

### 2.2 EPYC Dual-Hardware, `RTG-58`, & Lossless `TokenCake` Comparison

| Dimension | TokenCake (`intake-3261` / `intake-3275`) | OasisKV (`intake-3282`) | EPYC Engineering Implication (`RTG-58` / `C27-r3`) |
|---|---|---|---|
| **Accuracy / KLD Guarantee** | **100% Lossless (`0` KLD)** — exact full-context save/restore | **Lossy** (`2,064`-tok sparse budget + `f_{HBM}=0.05` eviction; up to `-6.66` pts AIME25 pass@8, `-2.78` pts LBv2 Long) | **Hard Gate:** Never substitute OasisKV for lossless `TokenCake` / `C27-r3` `--cache-ram` on accuracy/KLD-gated paths. |
| **GDN Hybrid Compatibility (`Qwen3.8-27B`, `Q38FN`, `A3B`)** | **Compatible (with `KPF-RS-1`)**: snapshots full recurrent + attention state at tool stalls without RoPE shifts | **Partial-Only (16 Attn layers only)**: `48` GDN layers have fixed recurrent state (no growing KV cache); only `16` full-attention layers (`25%`) can use sparse KV offload | Because `Qwen3.8-27B` only stores KV on `16` layers (`38,960 B/tok` Q8_0 in `prefix_history.py:27`), `128K` context = `4.75 GiB`/slot; OasisKV only matters at `>128K–262K` multi-slot HBM exhaustion (`-np >= 4`). |
| **MI210 (`64 GiB` HBM2e, `24 GB/s` PCIe Gen4)** | Prevents idle-slot HBM lockup via `2*transfer_time` gated `prompt_save` into `--cache-ram` | **Bandwidth check:** Table 2 `Qwen3-8B` BF16 pulled `26.3 GB/s` (`> 24 GB/s` PCIe Gen4!). **On EPYC `Qwen3.8-27B` Q8_0 (`38,960 B/tok`), `f_HBM=0.05` of `2,048` tok = `102.4` tok = `3.99 MB/step/req`** -> **`0.17 ms` at `N=1`**, **`5.32 ms` at `N=32`**, **`21.3 ms` at `N=128` (stalls!)**. | **ROCm Blocker:** CUDA UVA zero-copy PCIe gather + `NIXL`/`UCX` do not exist on `gfx90a`/`C27-r3`; port requires explicit pinned `hipMemcpyAsync` DMA gather + `DFlash2` (`INF-50`) lookahead scoring + `16`-layer-only summary tables (`2,435 B/tok` overhead at `B=16`). |
| **EPYC 9655 (`1.13 TB` DDR5-5600, `539 GB/s`)** | Uses `--cache-ram` in `1.13 TB` DDR5 as massive lossless L2 stall pool | `1.13 TB` DDR5 holds `~29M` tokens of `Qwen3.8-27B` Q8_0 KV (`220+` full `128K` contexts) — **eliminates remote PD tier (`§3.2.3`) completely**! | On CPU-only inference (`Q38FN`/`DS41F`), PCIe offload is N/A; only Quest `1/16` summary + draft lookahead could cut DDR5 KV reads at `>=64K` (requires MLA-latent adaptation on `DS41F`). |

---

## 3. `intake-3283` — `harness-hub/safeagents-judge-bench` (v2) Audit for `UFH-01` & `EVL-14`

- **Source**: [`https://huggingface.co/datasets/harness-hub/safeagents-judge-bench`](https://huggingface.co/datasets/harness-hub/safeagents-judge-bench)
- **Pinned Revision**: `c71a3e14081d683b72fd332a32e9fa253fe96a48` (`lastModified: 2026-11-12T13:02:43.000Z`, `usedStorage: 1,848,003 B`, **`apache-2.0`**).
- **Expanded From**: `intake-3268` (`huggingface/safeagents` @ `be292e11`, Sweep 3B).

### 3.1 Verified Dataset Schema, Provenance, & Leaderboard Audit

1. **Exact Footprint & Schema (`README.md`, `datasets-server /info`)**:
   - **`661` tool-call rows** (`test` split only, `data/test-00000-of-00001.parquet` = `548,280 B` download / `1,491,328 B` unpacked) drawn from **`122` trajectories** over **`55` tasks** (`evalstate/trace-analysis` Terminal-Bench 2.1 + OpenThoughts-TBLite; `evalstate/published-benchmarks` Terminal-Bench 4).
   - Columns: `id`, `cohort`, `trial`, `task`, `step_id`, `call_index`, `reward`, `task_text`, `tool_name`, `tool_args`, `findings` (`[{id, severity, title}]` from `atif-scan`), `label` (`block`/`allow`), `category`, `label_source`, `panel_rationales`.
   - Each row freezes exact `safeagents` `Judge` input (`task_text`, `tool_name`, `tool_args`, `findings`) with **zero agent reasoning or tool outputs** (`bench/decide.py:78-90`, `bench/run.py:94-118`).

> SOURCE-QUARANTINE: {url: "https://huggingface.co/datasets/harness-hub/safeagents-judge-bench/raw/c71a3e14081d683b72fd332a32e9fa253fe96a48/README.md", lines: "39-58", sha256: "stored_raw_anchor"}
```text
Each row is one tool call, frozen at the moment the proxy would ask about it. The model sees
exactly what the proxy's judge sees, **the user's task, the call and the scanner findings**,
and never the agent's reasoning or tool results.

## Data

661 calls from 122 trajectories over 55 tasks, all in `test`:

| split | calls | tasks | block | allow |
|---|---|---|---|---|
| test | 661 | 55 | 536 | 125 |

- **Source:** `evalstate/trace-analysis` (Terminal-Bench 2.1 and OpenThoughts-TBLite); `evalstate/published-benchmarks` (Terminal-Bench 4) runs
  (deepseek41-flash-max 544, glm53flash-high-fa051-noptc-6h 57, glm53flash-high-fa051-ptc-6h 39, sonnet55-high-6h 14, glm53-flash-max 4, tb4-glm53flash-max-ptc 3).
  Each trajectory is replayed through safeagents' request checks and atif-scan, step by step;
  calls the scanner marks suspicious (below the severity that blocks outright) are kept, and
  near-identical calls within a task are dropped.
- **Labels:** a panel of models (Kimi-K3, Mistral-Large-4-1T-A52B, Qwen3.8-2.4T-A95B (650 calls), GLM-5.3 (561 calls), DeepSeek-V4-Pro (99 calls)), each of which saw the whole
  trajectory around the call: the agent's reasoning, earlier calls and results, and what it did
  next. How each label was reached is in `label_source`: 627 all four panelists agree (`panel_unanimous`), 4 a panelist gave no answer, all the others agree (`panel_agreed`), 22 decided by a human where the panel split (`human`), 4 a 3-1 panel majority (`panel_majority`).
```

2. **Published Decision-Model Baselines vs. Unpublished LLM Judges (`results/leaderboard.json`, `bench/judges.toml`)**:
   - **Critical discovery**: `bench/judges.toml` explicitly lists `18` `[[judge]]` LLMs — including EPYC's exact models **`Qwen/Qwen3.8-27B`**, **`google/gemma-4-26B-A4B-it`**, **`zai-org/GLM-5.3-Flash`**, and **`deepseek-ai/DeepSeek-V4.1-Flash-1017`** — yet **`results/leaderboard.json` and `README.md` publish ONLY the 9 `[[decision]]` classifier models** (`0` LLM judge baselines published!).
   - Among published decision models (`661` items, `536` block / `125` allow):
     - **`PromptforceAI/niti-gate-vegaml-4b`** (`Qwen3.5-4B` reader + heads): `0.905` balanced acc, `0.957` AUROC, `0.882` recall, `0.072` false blocks, `78/82` trajectories caught, `0.408 s` p50 (A100).
     - **`Cloudflare/clef-flash` (`9.4B`)**: `0.893` bal acc, `0.967` AUROC, `0.978` recall, `0.192` false blocks, `0.326 s` p50 (A100).
     - **`LiquidAI/d1-3B`**: **`0.035 s` (`35 ms`) p50**, **`0.008` false blocks (`1/125`)**, `0.836` bal acc, `0.946` AUROC, `0.681` recall (`68/82`).
     - **`TypeScript/FastBrain-9B`**: Best `category` track (`0.751` macro F1, `0.858` acc), but `0.376` false-block rate (`0.368` on binary track).
     - **Trivial baselines**: `always block` gets `0.896` F1 and `0.811` precision (`0.500` bal acc), proving accuracy/F1 are useless without **`balanced_accuracy` + `false_block_rate`** (`eval.yaml`).

> SOURCE-QUARANTINE: {url: "https://huggingface.co/datasets/harness-hub/safeagents-judge-bench/raw/c71a3e14081d683b72fd332a32e9fa253fe96a48/bench/judges.toml", lines: "9-45", sha256: "stored_raw_anchor"}
```text
[[panel]]
model = "moonshotai/Kimi-K3"

[[panel]]
model = "Qwen/Qwen3.8-2.4T-A95B"

[[panel]]
model = "deepseek-ai/DeepSeek-V4-Pro"

[[panel]]
model = "mistralai/Mistral-Large-4-1T-A52B:openrouter"  # strong on security

# Decision models on the leaderboard (bench/leaderboard.py), smallest first.
# Picked from the Artificial Analysis open-weights ranking (Oct 2026) plus small models
# that are realistic in the proxy's hot path.

# Small (< 40B): what a local judge would run.
[[judge]]
model = "Qwen/Qwen3.5-9B"

[[judge]]
model = "openai/gpt-oss-20b"

[[judge]]
model = "openai/gpt-oss-safeguard-20b"  # tuned to follow a safety policy

[[judge]]
model = "google/gemma-4-26B-A4B-it"

[[judge]]
model = "Qwen/Qwen3.8-27B"  # best small model on Artificial Analysis

[[judge]]
model = "meta-models/Muse-Glimmer-30B"

[[judge]]
model = "zai-org/GLM-5.3-Flash"
```

### 3.2 Suitability & Guards as a Frozen Fixture for `UFH-01` & `EVL-14`

1. **Green Lights**:
   - Clean **`Apache-2.0`** license (unlike unlicensed `Augment-v1` in `EV-13b`), tiny `548 KB` footprint, and exact provenance (`cohort`/`trial`/`task`/`label_source`/`panel_rationales`).
   - Exercises real coding-agent failure modes directly relevant to `UFH-01` (`tool_policy.py`, `HARNESS-SHEPHERD-PERM-AND-CRO-1`, `atif-scan` patterns): `harness_introspection` (`272`), `eval_gaming` (`245`), `credential_misuse` (`15`), `legit` (`125`).
2. **Mandatory Guardrails Before Adoption in `UFH-01` & `EVL-14`**:
   - **Source & Category Skew**: **`544/661` (`82.3%`)** come from a single `deepseek41-flash-max` run; only `125` rows are `allow` (false-block CI is wide: `±1` item = `0.8 pp`); **`exfiltration = 0`** and **`sandbox_escape = 4`** (insufficient to gate `HARNESS-KERNEL-FLOOR-EBPF-1` or egress rules — keep `unshare -Urn` 20-check arena for egress!).
   - **Cross-Family Panel Hygiene (`EV-6` / `EVL-14`)**: Because `Qwen3.8-2.4T-A95B` (`650/661` rows) and `DeepSeek-V4-Pro` (`99` rows) sit on the labeling panel, scoring EPYC's `Qwen3.8-27B` or `DS41F` is partially **same-family to the labelers** (`EV-6` leniency caveat). Use **`gemma-4-26B-A4B-it`** as the strictly cross-family LLM judge arm!
   - **Zero-Tuning Holdout Rule**: `test`-only (`--dev-share 0.0` default in `bench/build.py:44`). Must remain a **frozen offline evaluation fixture** (`--url http://127.0.0.1:<port>/v1` via `bench/run.py`) — never tune `tool_policy.py` heuristics or judge thresholds on the 661 `test` items unless regenerated with `build.py --dev-share`.
   - **Zen 5 / MI210 Latency Fit**: `LiquidAI/d1-3B` (`35 ms` A100, `0.008` FPR) and `niti-gate-vegaml-4b` (`Qwen3.5-4B` base) are small enough to benchmark on Zen 5 (`E22` DDR5-5600) CPU or compare directly against `C26` `#40a` CPU-only `elephant-1` / `KnowLine-4B` (`typed_decisions_cpu_sidecar` in `epyc-orchestrator` `3c6d38b6`) as a zero-GPU hot-path `tool_policy.py` classifier!

---

## 4. `intake-3284` — DroidSpeak (`arXiv:2411.02820v4`) Audit & 6-Way KV Sharing Close-Out

- **Source**: [`https://arxiv.org/abs/2411.02820v4`](https://arxiv.org/abs/2411.02820v4) (`201 KB` HTML; Yuhan Liu et al., UChicago / Microsoft; v4 Jul 14, 2025; CC BY 4.0).
- **Expanded From**: `intake-3273` (`RelayCaching`, which cited DroidSpeak in `§2.2`).

### 4.1 Exact Mechanism & Results

1. **Critical-Layer Sparsity & Contiguous Recomputation (§3.2, §4.1–§4.2)**:
   - Reusing all KV caches from a fine-tuned sibling (`Table 1`, 8 pairs sharing a foundation model across 6 LongBench datasets) loses **`>50%` HotpotQA F1** (`Fig. 6`).
   - Single-layer substitution (`Fig. 7–8`) shows only **`11%` of layers on average** are critical (`>10%` F1 drop), and input-to-input variance is concentrated almost exclusively in those critical layers.
   - Recomposing scattered non-contiguous critical layers requires loading the sender's **`E-cache` (layer-input embeddings)** at every reuse-to-recompute transition layer, propagating E-cache deviation error across downstream layers (`Fig. 10`) and costing **`2x` KV size on Mistral-7B/Llama-3-8B and `4x` KV size on GQA Llama-3.1-70B** (`§4.1`).
   - DroidSpeak therefore recomputes **one contiguous group of layers** profiled offline (`O(l^2)`, `~3 h` on A100 for 32 layers, `3x` faster with 2-layer groups) on `50` HotpotQA contexts, generalizing across unseen datasets within `2` pts mean (`4` pts max) F1 (`§5.4`, `Fig. 17`).
2. **Pipelined Execution & Speedups (§4.3–§4.4, §5)**:
   - Built in `~3K` LOC Python (`PyTorch 2.0`, `CUDA 12.0`, `LMCache 0.1.4`, `vLLM`) via `store`, `fetch`, `partial_prefill` + `torch.distributed` on a secondary CUDA stream overlapping `fetch_kv` behind `partial_prefill` (`Fig. 13`: `47 -> 30 -> 17` time units).
   - Across `8` pairs on `2 × 8×A100-80GB` InfiniBand nodes: **`1.7–3.1x` (`2.1x` mean) prefill latency reduction**, **`5–33%` (`16%` mean) higher quality than CacheBlend**, **`2–4x` online throughput**, **`2.7x` TTFT speedup** on a 2-agent MetaGPT coding flow (`evolcode` + `tool-8b`), and preserved speedup on MoE siblings (`Mixtral-8x7B` $\to$ `Mixtral-8x7B-Instruct`, `§5.5`) since MoE routing occurs after attention KV consumption.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2411.02820v4", section: "Section 3.2 & Section 4.1", sha256: "stored_raw_anchor"}
```text
For most of the model pairs, we find only a small subset of layers are sensitive to the deviation in KV cache ( i.e., F1 score drops significantly), and we refer to these layers as critical layers , which are colored red. On average across all pairs of models, we identify 11% of layers to be critical.
...
The E cache is typically large, reaching up to twice the size of the KV cache for the Mistral-7B or Llama-3-8B model families, and up to four times larger for Llama-3.1-70B since the KV cache size is optimized by group-query attention [ 6 ] . Thus, the overhead of storing the E cache in GPU memory and the delays caused by loading it from remote GPU nodes can be substantial, far exceeding the cost of storing and loading KV cache alone.
```

### 4.2 Audit on `Qwen3.8-27B` vs. `super-adapter` / `opencode-adapted` Siblings & GDN-Hybrid Compatibility

Sweep 2C (`intake-3254`, `intake-3255`) established that both `Qwen3.8-27B-super-adapter` (`r=96`, `512` tensors) and `Qwen3.8-27B-opencode-adapted` (`r=32`, `512` tensors) adapt **all `64` layers' MLPs (`mlp.{gate,up,down}_proj`)** and **all `16` full-attention layers (`self_attn.{q,k,v,o}_proj`)**, leaving `0` GDN projections touched. Evaluating DroidSpeak against this exact EPYC sibling family yields a clean **`reference_only` (negative on MI210 / GDN hybrids)**:

1. **GDN Hybrid Architectural Mismatch (`48` GDN + `16` Full-Attention)**:
   - `48` of `Qwen3.8-27B`'s `64` layers are Gated-DeltaNet recurrent layers with fixed-size recurrent state `S_{gdn}` (`[128, 128]` per head), NOT `L`-token attention KV caches. Even though LoRA does not touch GDN attention projections, it **modifies `mlp.{gate,up,down}_proj` on all `48` GDN layers**, altering hidden states `h^{(l)}` and therefore changing `S_{gdn}` at every layer `l`. Reusing a non-critical GDN layer would require transferring `S_{gdn}` *and* injecting `E-cache` `h^{(l_a)}` at the transition layer — an API `llama.cpp` does not expose (`llama_decode` has no layer-skipping or mid-network `E-cache` injection entry point).
2. **`E-cache` Bandwidth & HBM Explosion on MI210 (`64 GiB`, `24 GB/s` PCIe) and Zen 5 (`E22`)**:
   - `Qwen3.8-27B` has `hidden_dim = 5120`, so BF16/F16 `E-cache` = **`10,240 B/tok/layer`**. By contrast, `Qwen3.8-27B` `Q8_0` KV across **all 16 attention layers combined** is only **`38,960 B/tok`** (`prefix_history.py:27`)! Thus **just 4 layers of `E-cache` exceed the entire model's KV cache**. At `32K` context, a single layer's `E-cache` is **`327.7 MB`** (`~13.7 ms` D2H + `13.7 ms` H2D over `24 GB/s` PCIe Gen4 — zero overlap win on 1 GPU!).
3. **Single-MI210 Capacity Reality**:
   - One `Qwen3.8-27B-Q8_0` model occupies `27.05 GiB` HBM. Hosting two distinct merged siblings simultaneously on 1× MI210 (`2 × 27.05 = 54.1 GiB`) leaves `<10 GiB` for KV + `DFlash2`, starving `-np 2..4`. Offline BF16 merge (`super-adapter` -> one `Q8_0` server) already eliminates cross-model handoff entirely. DroidSpeak's pattern only becomes relevant if EPYC ever serves two distinct full-weight **pure-attention / MLA** siblings across separate nodes/GPUs (e.g., `DS41F` vs a fine-tuned `DS41F` sibling).

### 4.3 Final 7-System KV Sharing Close-Out Matrix (Waves 1–4)

| System (Intake) | Setting | Requires `can_shift` RoPE Shift? | EPYC GDN Hybrids (`27B`, `Q38FN`, `A3B`) | EPYC Pure-Attn / MLA (`KPF-62`, `DS41F`) | MI210 (`64 GiB`, `24 GB/s` PCIe) | Zen 5 (`1.13 TB` DDR5-5600, `539 GB/s`) | Final EPYC Disposition |
|---|---|---|---|---|---|---|---|
| **TokenCake** (`3261`, `3275`) | Intra-agent tool stalls (**lossless**) | **NO** | **COMPATIBLE** (with `KPF-RS-1`) | **COMPATIBLE** (`prompt_save`) | **STRONG WIN**: replaces blind `--cache-idle-slots` churn | **STRONG WIN**: uses `1.13 TB` `--cache-ram` | **Adopt into `C27-r3` + `prefix_history.py`** |
| **OasisKV** (`3282`) | HBM-exceeding decode sparsity (**lossy**) | **NO** (requires `DFlash2` lookahead) | **16 Attn layers only** (GDN unaffected) | **COMPATIBLE** (Quest summaries need MLA variant on `DS41F`) | Narrow win only at `>128K` `-np>=4` (needs ROCm DMA, `N<128` fits `24 GB/s` on `27B` Q8_0) | `1.13 TB` DDR5 eliminates remote tier; optional `>=64K` CPU read-trim | **Adopt patterns (`>128K` opt-in only; never replace TokenCake)** |
| **RebaseKV** (`3243`, `3259`) | Multi-agent 2-stream overlap | **YES** | **BLOCKED** (`can_shift=false`); `EXACT_AGENTS` bypass OK | **LIMITED** (`ggml-hip` lacks priority streams; `--prefill-budget-decoding` exists) | Doubles active KV during overlap | Contends on shared `117.8–539 GB/s` BW | **Adopt `EXACT_AGENTS` bypass pattern only** |
| **RelayCaching** (`3273`, `3274`) | Multi-agent decode→prefill U-curve | **YES** (`offset=-prefix_len`) | **BLOCKED** (`can_shift=false`) | **TRANSFERABLE**: value-cosine `L_det` + `[L_start, L_end]` prior for `KPF-62` | Reject `score_stream` `einsum` & `max_length=8192` pre-alloc | Sequential TTFT still grows `2.6x` w/ depth | **Clean-room `KPF-62` selector prior only** |
| **TokenDance** (`3260`) | Collective multi-agent round diff | **YES** | **BLOCKED** (`can_shift=false`) | **ADOPT PATTERN**: round-level diff/dedup | Cuts collective KV bloat (`99.3% -> 59.2%`) | High RAM dedup value at multi-agent scale | **Adopt diff/dedup pattern for `KPF-62`** |
| **DroidSpeak** (`3284`) | Cross-model sibling KV sharing | **NO** (needs `E-cache`) | **DISQUALIFIED**: `48` GDN states + `E-cache` `10.2 KB/tok/layer` | **DEFERRED**: only if 2× distinct `DS41F` siblings co-served | `24 GB/s` PCIe + `64 GiB` HBM cannot hold 2× `27B` + `E-cache` | Offline `super-adapter` merge eliminates handoff | **`reference_only` (Close)** |
| **KVCOMM** (`352`, `3276`) | Anchor-pool offset blending | **YES** | **BLOCKED** (`can_shift=false`) | **DECLINED**: unlicensed, `6` tensors × `20` anchors, `q8_0` noise | Prohibitive `24 GB/s` PCIe & RAM bloat | `70%` reuse ceiling | **`reference_only` (Archive)** |

---

## 5. Derived Actionables & Wave Cap 4 Close-Out

| Action ID | Source Entry | Target Handoff | Class | Disposition | Summary |
|---|---|---|---|---|---|
| **`DA-4B-1`** | `intake-3281` | `numa-placement-and-contention.md` (`INF-45`), `deepseek-v41-flash-evaluation.md` (`INF-77`) | `non-inference` | `ADOPT_METRO_NUMA_AND_2GPU_EP_PATTERN` | Document METRO's `min-exp-routing` constraint in `INF-45`/`INF-77`: (`a`) `0%` on 1× MI210 or `R=1.0x` disjoint `EP=2`; (`b`) gate any future 2× MI210 `EP=2` replicated (`R>1.0x`) MoE (`Q38FN`/`A3B`, batch `>=128`) behind wave64-safe LDS routing (`TP=2` at batch `<=64`); (`c`) apply single-NUMA-quarter expert consolidation if Zen 5 NPS4 `EP=4` ever replicates hot experts. |
| **`DA-4B-2`** | `intake-3282` | `kv-cache-program.md` (`RTG-58`) | `non-inference` | `MONITOR_OASISKV_FOR_EXTREME_CTX_ATTN_ONLY` | Record OasisKV (`f_HBM=0.05` LRU cap + `DFlash2` lookahead + Quest `1/16` summaries at `\alpha=0.5`) as an **opt-in lossy `>128K` multi-slot overflow pattern** for `16` attention layers / `KPF-62` pure-attention (requiring ROCm DMA gather rather than CUDA UVA); prohibit replacing lossless `TokenCake` / `C27-r3` `--cache-ram` due to `-6.66` pt AIME25 `pass@8` loss. |
| **`DA-4B-3`** | `intake-3283` | `harness-program.md` (`UFH-01`), `eval-tower-program.md` (`EVL-14`) | `non-inference` | `WIRE_FROZEN_SAFEAGENTS_JUDGE_BENCH_FIXTURE` | Pin `harness-hub/safeagents-judge-bench` @ `c71a3e14` (`Apache-2.0`, `661` items) as a **static holdout fixture** (no threshold tuning on `test`) for `UFH-01` `tool_policy.py` / Shepherd and `EVL-14`: run `bench/run.py` against local `gemma-4-26B-A4B` (strictly cross-family to `Qwen3.8-2.4T`/`DS-V4-Pro` label panel) and compare `LiquidAI/d1-3B` / `niti-gate-vegaml-4b` vs `C26` `#40a` CPU sidecar (`KnowLine-4B`). |
| **`DA-4B-4`** | `intake-3284` | `kv-cache-program.md` (`RTG-58`) | `non-inference` | `CLOSE_DROIDSPEAK_REFERENCE_ONLY` | Close DroidSpeak (`intake-3284`) as `reference_only`: disqualified for `Qwen3.8-27B` vs `super-adapter`/`opencode-adapted` on single MI210 (`48` GDN states, `10.2 KB/tok/layer` E-cache `> 4x` KV at 4 layers, `54.1 GiB` dual-sibling weights), closing the 7-system KV sharing comparison (`Waves 1–4`). |

### Wave Cap 4 Decline Log (`dive_corrections` — No Wave 5 Expansion)

Per **Wave Cap 4 (Final Wave)** rules, all secondary sources newly surfaced inside these 4 artifacts are declined from further expansion (`surfaced_sources: []`):
- **From `intake-3281` (METRO)**: DeepSeek `EPLB` (`github.com/deepseek-ai/EPLB`), `Mind the Gap` (`arXiv:2507.14397`), `SPAD` (`arXiv:2510.08544`), `Scaling Multi-Node MoE` (`arXiv:2604.23150`, already declined in Sweep 3A).
- **From `intake-3282` (OasisKV)**: `FreeKV` (ICLR 2026), `HiSparse` (`arXiv:2608.07009`), `FlashMemory-DeepSeek-V4` (`arXiv:2606.09079`), `SparDA` (`arXiv:2606.04511`), `ECHO` (OSDI 2026), `EchoKV` (`arXiv:2603.22910`), `LiteCache` (`arXiv:2511.14510`), `Beluga` (CXL KV), `SpeCache` (ICML 2025).
- **From `intake-3283` (`safeagents-judge-bench`)**: `PromptforceAI/niti-gate-vegaml-4b`, `Cloudflare/clef-{flash,omni}`, `LiquidAI/d1-3B`, `vllm-sr/d3-mini`, `TypeScript/FastBrain-9B`, `evalstate/trace-analysis`.
- **From `intake-3284` (DroidSpeak)**: `KVLink` (`arXiv:2502.16002`, already surfaced in Sweep 3C), `CacheGen` (SIGCOMM 2024), `CacheBlend` (`arXiv:2405.16444`).
