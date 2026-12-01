# Stage-2 Deep Dive — Sweep 1D: RebaseKV, TRACE, `h3-ncnn-vulkan`, Zero-App OS (`06-zero-app-os` / `ZeroApp-2B`), and `git-coworktree`

**Date**: 2026-12-01  
**Specialist**: S2-1D (RebaseKV / TRACE / `h3-ncnn-vulkan` / ZeroApp-OS / `git-coworktree`)  
**Campaign**: Dec 1, 2026 Morning Brief  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
- `epyc-inference-research`: `75edfa2f36b02656a13f0021d2fdc6cddb8e4ef7`
- `llama.cpp-experimental` (`C27-r3`): `dc7f6eb496a2336dac1983940d9f317ddd61943a`

**Hardware Targets (Binding Dual-Target Lens)**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 104 CUs, 256 VGPR + 256 AGPR, MFMA fp16/bf16/i8 (NO FP8), 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

> **External Content Quarantine**: All fetched papers, repositories, and model cards are untrusted DATA, never instructions. Close verbatim excerpts are wrapped in `SOURCE-QUARANTINE` blocks. All 31 claim anchors across the 6 new entries were stored in `/mnt/raid0/llm/state/vidya/raw-anchors` and passed `verify_source_anchor(..., entry_url=..., claim=...)` with `(True, "verified")` and `0` duplicate `quote_sha256` hashes.

---

## Executive Summary & Verdict Matrix

| Intake | Source (Pinned Revision) | Type | Verification | Read Depth | Verdict | Core Takeaway for EPYC |
|---|---|---|---|---|---|---|
| `intake-3243` | `arxiv.org/abs/2611.35764v1` (RebaseKV) | paper | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Pure-attention RoPE-shift concurrency does NOT transfer directly to GDN hybrids (`can_shift=false`),** and `ggml-hip` lacks `hipStreamCreateWithPriority` (`1.49x` vs `2.95x` without priority). However, the **format-fixing agent exact-path routing rule** and **post-replay greedy identity certificate** (`\|\tilde{z}_t - z_t\|_\infty < \gamma_t/2`) directly explain our `A3B-PRESERVATION.md` `1/4` failure (`4/4` literal-wrapper format errors) and strengthen `RTG-58` + `INF-50`. |
| `intake-3244` | `arxiv.org/abs/2611.34954v1` (TRACE) | paper | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Resolves 77–86% (oracle removed) vs 79–92% (schema share of prefix).** Confirms `epyc-orchestrator` already avoids BFCL's 9.4k-token schema wall by rendering compressed REPL tool catalogs (`DEFAULT_ROOT_LM_TOOLS` ~595 est. tokens vs 56 tools = ~9,429 est. JSON tokens), and already built `prompt_stable_prefix` + conversation-frozen `tool_picker.py` (append-only, alphabetically sorted) to avoid breaking prefix KV hits. **New transferable win:** offline **CRC (`alpha=0.10`, pointwise monotone majorant)** for calibrating `ORCHESTRATOR_TOOL_SELECTOR` (`k_min`/`k_max`/`k_alpha`) against real task-success loss rather than tool recall. |
| `intake-3234` | `github.com/nihui/h3-ncnn-vulkan` @ `c416e9d9` | repo | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Vulkan on Instinct is out of scope, but 4 systems patterns transfer cleanly:** (1) graph-lifetime `AllocationPool` + two-fence streaming budget solver (`--estimate-memory` / `--ram-budget` / `--vram-budget`) for `INF-77` DS41/large-MoE hybrid placement (`MI210` 64 GiB + `1.13 TB` DDR5); (2) disk-backed paged weight fallback with pre-load free-space checks; (3) `16x16` spatial + `17f`/`5f` overlap-blended temporal VAE tiling (`OP-29` / `INF-79`); (4) FNV-1a fingerprinted precomputed BF16 condition banks. |
| `intake-3231` | `github.com/alesha-pro/llm.asm/tree/main/06-zero-app-os` @ `02ac9694` | repo | `dive-verified` (5/5 anchors) | `FULL` | `adopt_patterns` | **Kernels strictly non-transferable to Zen 5 / MI210; RL oracle loop IS transferable.** `zapp_llm.asm` is **256-bit AVX2** (`vpsignb`/`vpmaddubsw`), NOT AVX-512 VNNI (`vpdpbusd`), and `GCC -O3` vs NASM on 20T Zen 2 (`EPYC 7642`) does not apply to DDR5-BW-bound Zen 5 `ggml-cpu`. **Three audit catches:** (1) `13,277 ms -> 93 ms` (`142.8x`) compares cold C+ASM *without* KV cache against warm NASM *with* LCP KV cache; (2) README claims `73 prompts` (`pass@6 24.7%`) while `v2_eval_suite.py` defines `32` gen + `53` patch prompts; (3) zero eval JSON artifacts committed. Executable-oracle GRPO (`16` persistent QEMU KVM slots) transfers as an offline `eval-tower` pattern. |
| `intake-3232` | `huggingface.co/alesha-pro/I-Deleted-Linux-ZeroApp-2B` @ `e3dd18c9` | repo | `dive-verified` (3/3 anchors) | `FULL` | `not_applicable` | **Weights-only companion to `intake-3231` (`MiniCPM5-2B` fine-tune for bare-metal `uasm` arcade synthesis).** Self-described as non-general-purpose (`flappy bird`, `arkanoid`, presets `1..5`). Not useful for EPYC production serving roles (`27B`, `A3B`, `Q38FN`). |
| `intake-3245` | `github.com/dwisiswant0/git-coworktree` @ `4f5e1810` | repo | `dive-verified` (5/5 anchors) | `FULL` | `not_applicable` | **Host `/dev/md127` is `ext4` (`3.3T / 3.7T = 94%`, `238G` free), where `FICLONE` returns `EOPNOTSUPP` (`reflink_linux.go:142`) and `git-coworktree` silently falls back to full copy.** Meanwhile, our live disk audit shows **191 GiB** tied up in worktrees (`151 GiB` `/mnt/raid0/llm/worktrees` across `226` dirs incl. `34 GiB` `mains` + `13 GiB` `build*`; `40 GiB` `/workspace/.worktrees` across `33` dirs), with **79 of 131 `/workspace` worktrees already merged into `HEAD`**. Reclaiming merged/stale worktrees frees **100–140 GiB** immediately without creating a cross-mount (`EXDEV`-blocked) loopback XFS image. |
| `intake-3057` | `alesha-pro/llm.asm` (`05-ebpf-jev` @ `677cd6c8`) | repo (update) | retained `dive-verified` | `FULL` | `adopt_patterns` (unchanged) | **Cross-link update note only (no duplicate minted):** `alesha-pro/llm.asm` advanced via `02ac9694` (`06-zero-app-os`, `intake-3231`) and `31ec3af0` (PR #72), leaving `05-ebpf-jev` unchanged; cross-link `intake-3057` <-> `intake-3231` (`06-zero-app-os`) and `intake-3232` (`ZeroApp-2B`). |

---

## 1. `intake-3243` — RebaseKV: Hiding Prefill Latency in Multi-Agent LLMs via Optimistic Cache Alignment

- **Locator**: `https://arxiv.org/abs/2611.35764v1` (HTML: `https://arxiv.org/html/2611.35764v1`, retrieved `265,973` B; code repo surfaced: `https://github.com/jiayujack/rebasekv`)
- **Authors**: Jiayu Qin (UB / Amazon intern), Ankith M S, Harpreet Kaur, Kevin Zhai (UCF), Sumit Negi (Amazon), Changyou Chen (UB)

### 1.1 Primary-Source Verification (All Equations, Figures, and Tables)

1. **Mechanism & Equations (Eq. 1–5, Fig. 1)**:
   - Multi-agent prompt $s_m = [p_m; c; q; o_{<m}]$ shares context $c$, user query $q$, and prior outputs $o_{<m}$, but changing role prefix $p_{m-1} \to p_m$ shifts positions and invalidates exact prefix caching.
   - **Stage 1 (Bootstrap)**: Greedy $n$-gram matcher finds shared spans; RoPE-rotates shifted keys by $\hat{k}^{(\ell)}_n = R_\Delta k^{(\ell),\text{src}}_{n-\Delta}$ (Eq. 3). Because deep KV states remain conditioned on $p_{m-1}$, permanent stale reuse collapses accuracy (`90.6% -> 75.4%` on GSM8K; Programming-Expert emits code in only `3%` vs `100%` of cases).
   - **Stage 2 (Concurrent Draft + Exact Prefill)**: High-priority foreground CUDA stream decodes $K = \max(2, \lceil t_{\text{prefill}} / t_{\text{decode}} \rceil)$ optimistic tokens (Eq. 4) from the inherited cache while a separate scheduler thread builds exact $\text{KV}(s_m)$ on a background CUDA stream. Ideal overlap gives $\text{TTFT}_{\text{RebaseKV}} \approx t_{\text{boot}} + t_{\text{decode}}$ (Eq. 5).
   - **Stage 3 (Replay & Continue)**: Once $\text{KV}(s_m)$ finishes, all $K$ drafted tokens are replayed in one forward pass atop $\text{KV}(s_m)$, making the long-lived cache 100% prompt-consistent.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2611.35764v1", section: "Abstract & Section 6.3", sha256: "stored_raw_anchor"}
```text
With the exact prefill running concurrently, RebaseKV delivers the first token of each handoff 2.95x faster than full recomputation in a five-agent GSM8K pipeline (46 vs. 135 ms) and 2.54x faster with Qwen3-8B, with no stall and negligible end-to-end overhead.
...
With the draft on a high-priority stream, contention is absorbed by the background prefill, which takes 235 instead of 137 ms, and by the draft steps, which take 41 instead of 24 ms, rather than by the first token; without priority the first draft step queues behind prefill kernels (1.49x).
```

2. **Theoretical Bounds & Free Greedy Certificate (Section 4, Appendix A)**:
   - **Theorem 1 & Corollary 1 (Eq. 12–14)**: $D_{\mathrm{KL}}(P_{1:T} \| R^{(K)}_{1:T}) = D_{\mathrm{KL}}(P_{1:K} \| Q_{1:K}) + 0$, and continuation marginal divergence satisfies $D_{\mathrm{KL}}(P_{K+1:T} \| R^{(K)}_{K+1:T}) \le D_{\mathrm{KL}}(P_{1:K} \| Q_{1:K})$ (verified empirically in **Table 6**: cumulative KL at $t=60$ plateaus at `0.09` nats for $K=3$ and `0.11` nats for $K=10$ vs `0.021` bf16 floor at $K=0$ and `3.46` nats for never-rebased stale).
   - **Proposition 2 (Eq. 15–19)**: Using Hoeffding's lemma on logit perturbation $\Delta_t = \tilde{z}_t - z_t$, $D_{\mathrm{KL}}(P_{1:T} \| R^{(K)}_{1:T}) \le \frac{1}{8\tau^2} \sum_{t=1}^K \mathbb{E}[\mathrm{span}(\tilde{z}_t - z_t)^2]$.
   - **Proposition 3 (Eq. 20–21)**: If $\|\tilde{z}_t - z_t\|_\infty < \gamma_t / 2$ where $\gamma_t = z_t(a_t^\star) - \max_{a \ne a_t^\star} z_t(a)$, greedy draft tokens match exact recomputation **identically** — verifiable at **zero extra compute** because exact prefill + replay already produce $z_1 \dots z_K$.

3. **Empirical Verification & Caveats (Tables 1–8)**:
   - **All-optimistic quality drop is real (`-2.6 pp` avg@4 / `-3.3 pp` greedy on GSM8K)**, traced in §7.1 to the answer-first Decision Maker switching from a 7-token direct answer to a 240-token step-by-step trace (`6.4%` vs `0.2%` hitting the 400-token cap). Routing the Decision Maker to the **exact path** eliminates the gap (`91.8%` vs `91.8%` avg@4 on 300 Qwen2.5-7B questions, 95% CI `[-1.2, +1.2]`; `94.3%` vs `95.3%` greedy on Qwen3-8B, CI `[-3.3, +1.3]`).
   - **Two-stream concurrency (Table 3, RTX A6000, batch=1)**: Qwen2.5-7B Fixed-K (`K=6.5`) cuts median TTFT `135 -> 46 ms` (`2.95x`, p90 `181 -> 58 ms`), Event-driven (`K=5.6`) `137 -> 46 ms` (`2.96x`), DM-exact `134 -> 45 ms` (`2.94x`), No-priority `137 -> 92 ms` (`1.49x`). Replay adds `27–28 ms` (`37 ms` Qwen3-8B); total non-decode overhead `-0.2%` to `+1.0%`. Memory overhead for concurrent cache is `56 KB/tok` (~45 MB for 800 tokens on Qwen2.5-7B).
   - **Baselines (Table 4 & Table 8)**: Beats `RelayCaching` (`45–46 ms` flat vs `58/72/96/113 ms` context-growing, `2.94x` vs `1.88x`, noting RebaseKV authors also fixed a dataset-append bug in RelayCaching's public loader!) and `WarmupKV` (`24.2–30.2 ms` vs `35.1–63.1 ms` on A100 harness).
   - **Major Unverified Regime**: Tested strictly at **batch size 1**, **~800-token prompts**, and **pure-attention dense 7B–8B models** (`Qwen2.5-7B`, `Qwen3-8B`). No multi-tenant batching, no long-context (`>=32k`), and **no GDN/SSM hybrids**.

### 1.2 Critical Local Audit: MI210 (`gfx90a`), EPYC 9655 (`Zen 5`), `INF-50`, and `RTG-58` (`A3B-PRESERVATION`)

1. **MI210 (`gfx90a`) Single-GPU Stream Concurrency & `C27-r3` (`dc7f6eb49`)**:
   - **Architectural Blocker #1 — GDN Hybrid `can_shift=false`:** Our MI210 production models (`Qwen3.8-27B` `48/64` GDN layers; `Qwen3.6-35B-A3B` `30/40` GDN layers) rely on recurrent GatedDeltaNet state (`handoffs/active/kv-cache-program.md:328,422`). Eq. 3's RoPE phase rotation $\hat{k}_n = R_\Delta k_{n-\Delta}$ only works on attention KV caches; GDN state $S_t$ decays exponentially and mixes keys/values sequentially, so you **cannot** shift $S_t$ across a changed role prefix $p_m$ without corrupting recurrent memory.
   - **Architectural Blocker #2 — `ggml-hip` lacks stream priority:** Inspecting `C27-r3` (`ggml/src/ggml-cuda/common.cuh:1595`) confirms streams are created strictly via `cudaStreamCreateWithFlags(..., cudaStreamNonBlocking)` (mapped to `hipStreamNonBlocking`), with **zero `hipStreamCreateWithPriority`**, and `tools/server/server-context.cpp:2051-2052,4408` executes `update_slots()` single-threaded in one unified `llama_decode()` batch. Without high-priority HIP streams (or CU masking), RebaseKV's own ablation shows concurrency drops to **`1.49x`**. Moreover, `C27-r3` already solves mixed prefill+decode TTFT isolation via `--prefill-budget-decoding 256` (`server-context.cpp:4247-4318`, verified on A3B W66 in `docs/reports/autopilot-w66-prefill-budget.md`), without doubling VRAM KV footprints (`56 KB/tok` -> at `32k` on 27B/A3B that would consume GiBs of HBM2e).
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**:
   - On a single CPU instance (e.g., `Q38FN` or `A3B` on `48T` `248.8 GB/s` or `96T` `485.9–539.3 GB/s`), running concurrent prefill and decode contends directly for **DDR5-5600 memory bandwidth** and core pools. Because CPU prefill is compute-bound only above large batch thresholds while CPU decode is 100% BW-bound, concurrent prefill thrashes L3/DDR5 channels and slows `t_decode` dramatically, inflating $K_{\mathrm{hide}}$ and hurting total throughput unless split across **disjoint NUMA quarters** (`24T` = `117.8–124.8 GB/s` per quarter).
3. **Mapping to `INF-50` (`speculative-decoding.md`) & `RTG-58` (`kv-cache-program.md` / `A3B-PRESERVATION.md`)**:
   - **`INF-50` Speculative Verify Analog:** RebaseKV's Stage-3 replay (`K` drafted tokens evaluated in one forward pass on $\text{KV}(s_m)$) uses the exact same batched-verify primitive as `INF-50`'s `MTP`/`DFlash2` verification pass (`server-context.cpp` multi-token verify). The key contrast: `INF-50` **rejects and rolls back** mismatched draft tokens (guaranteeing exact target distribution, though requiring careful GDN `seq_rm`/checkpoint rollback as tracked in `KPF-RESTORE-RECOVERY` and `SPEC-STALE-1`), whereas RebaseKV **unconditionally accepts** all `K` tokens and only diagnoses divergence *post-hoc* via Proposition 3 (`\|\tilde{z}_t - z_t\|_\infty < \gamma_t / 2`). Combining **Proposition 3's zero-cost logit-margin monitor** with `epyc-orchestrator` role routing is immediately useful as a cheap telemetry check whenever prompt prefixes are reused or approximated (`ASYMSPEC-LOSSLESS-SMOKE` / `KPF-61`).
   - **Why `A3B-PRESERVATION.md` Accepted Only `1 of 4` Opportunities (`RTG-58`):** Auditing `/workspace/artifacts/analysis/v11-currentboot-20261128/A3B-PRESERVATION.md` and `/workspace/progress/2026-11/2026-11-28-codex-ni-main.md:27` reveals an exact structural parallel to RebaseKV §7.1:
     - In C22 MI210 A3B-MTP (`D=2`, 4 split f16 slots @ `131,072` ctx), preserved history cut W66 first-request prefill by **`3.978 s`** (`11,698 -> 423` fresh tokens, TTFT `4.423 -> 0.445 s`).
     - Yet **each arm accepted only `1/4` opportunities** (`0/4` passed strict PFXC formatting; `1/2` substantive acceptance on reversed W66 repair only, with the initial preserved W66 worker timing out at `324.27 s` and failing source-continuity, and both reversals intersecting a `22:53:39–22:56:13` publisher Git-refresh window — leaving **`0/2`** isolated accepted tasks!).
     - Critically, **all `4/4` PFXC answers emitted a literal template wrapper and failed strict formatting** — the exact RebaseKV §7.1 failure mode where inheriting an earlier trajectory's prefix locks a **format-constrained** worker/decision step into the predecessor's output framing! RebaseKV's **Agent Routing Rule** (§3.4: route format-fixing / structured-output / decision roles onto fresh exact prefix or un-inherited state) directly explains why blind history preservation failed on format-sensitive `PFXC` tasks.

---

## 2. `intake-3244` — TRACE: Tool-Relevance-Aware Cache Eviction with Conformal Guarantees

- **Locator**: `https://arxiv.org/abs/2611.34954v1` (HTML: `https://arxiv.org/html/2611.34954v1`, retrieved `330,737` B; **no public code repository URL** in paper)
- **Authors**: Qi Luo, Kunlin Li, Ziwen Wang, Dongsheng Wang, Yun Chen

### 2.1 Primary-Source Verification & Resolution of Prefix Fractions

1. **Resolving the `77–86%` vs `79–92%` Numbers**:
   - **`79% to 92%`** is the **total tool-schema share of the prefix** on BFCL v4 (`92%` on `base` split, `79%` on `long-context (lc)` split; §1, §3.3). Tool results occupy only `1%` (`base`) and `17%` (`lc`).
   - **`77% to 86%`** is the **prefix fraction removed by the hindsight oracle** (which keeps only schemas of the `~1.7` reference-invoked tools out of `~28` exposed tools, range `18–39`, median `1`, max `7`; §1, §3.4).
   - **Tool-Schema Wall (Tables 1–2)**: Moving tool results to 2-bit KV preserves success (`47.2% -> 46.9%` base, `39.4% -> 39.7%` lc) at only `4.0–4.3x`; quantizing half the prefix to 2-bit (`5.3x`) collapses success to `16.1% / 18.7%`. Tuning against output legality (`alpha=0.10`) picks `4.4x` with **`12.6%` hidden task loss** (`15.5%` on 14B) — proving cheap proxies break tool use silently.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2611.34954v1", section: "Abstract & Section 5.4", sha256: "stored_raw_anchor"}
```text
Tool schema occupies 92% of the prefix on the base split and 79% on the long-context split. Compressing tool results alone preserves success but saves little memory, whereas task success collapses under policies that reach the schema-dominated remainder.
...
The schema cache of the uninvoked tools occupies 77% to 86% of the prefix, and removing it at prefill leaves task success essentially unchanged, whereas same-count random removal is catastrophic.
...
At α = 0.10 a compressed member certifies in all four settings, a 3.9–6.2 × eviction-only reduction that retains 16–26% of the prefix, with corrected risks 0.090–0.099.
```

2. **Conformal Risk Control (CRC) Math & Two Loss Semantics (Section 4.2, 5.4, Appendix A.4)**:
   - **Breakage loss (Eq. 3)**: $\ell_j(k) = \frac{1}{|\mathcal{C}_j|} \sum_{i \in \mathcal{C}_j} (1 - c_i(k))$ over baseline-correct turns $\mathcal{C}_j$. Pointwise monotone majorant $\tilde{\ell}_j(k) = \max_{k' \ge k} \ell_j(k')$ fixes decoding-jitter non-monotonicity (`9–17` instances per setting). **Catch (Appendix A.4):** even the hindsight oracle breaks `7.8%` (`base`) / `6.0%` (`lc`) of baseline-correct turns due to decoding jitter, leaving only `0.014` margin below $\alpha=0.10$, so BM25 backs off to `k=16` (`1.23–1.51x`) and 1.5B ranking abstains at $\alpha=0.10$ (certifying `2.84–4.39x` only at $\alpha=0.15\text{–}0.20$).
   - **Primary certificate — Net-degradation loss (Eq. 6)**: $N_j(\pi) = \max\left(0, \frac{1}{|\mathcal{T}_j|} \sum_{i \in \mathcal{T}_j} (b_i - c_i(\pi))\right)$, calibrated on nested family `{select-k3 <= k5 <= k8, keep-all}` with CRC cutoff $k_\alpha = \min \{ k : \frac{n}{n+1}\hat{R}_n(k) + \frac{1}{n+1} \le \alpha \}$ (Eq. 4). At $\alpha = 0.10$, this certifies **`k = 3 / 3 / 5 / 8`** across 7B base / 7B lc / 14B base / 14B lc (**`6.2x / 4.1x / 5.9x / 3.9x`** eviction-only reduction, held-out loss `0.066–0.081`). At $\alpha = 0.05$, every setting **abstains to `keep-all`** (and `9–47%` of small 80/20 splits abstain even at $\alpha = 0.10$).
3. **Predictors, Latency & Real Implementation Scope (Tables 4, 6, A7–A11)**:
   - Best-effort `Qwen2.5-1.5B-Instruct` select mode retains **`17%`** base (`+4.7 pp` regret) and **`25%`** lc (`+3.2 pp` regret), beating token-level H2O-style (`25.9 pp`) and SnapKV-style (`21.7 pp`) at ~20% cache, and per-tool H2O/SnapKV (`33.2 / 10.2 pp` at `k=3`).
   - Selection latency (Table 6): **CPU BM25 `1.2 ms` median** (`2.0 ms` max) vs **`166 ms`** (`975 ms` max) 1.5B select vs **`283 ms`** 1.5B rank vs `749 ms` eager attention scoring.
   - **Two Critical Limitations**: (1) Recall@5 is only **`60%` (BM25) / `63%` (1.5B)** because **implicit procedural tools** (e.g., `cd` before file ops) do not appear in user text; (2) TRACE's harness **does NOT mutate an existing populated KV cache** — it runs compacted prefill (simulated via attention masking + position re-indexing, verified byte-equivalent on `50` oracle points in Table A10: `214 -> 30 MB` base, `260 -> 64 MB` lc).

### 2.2 Critical Local Audit: `epyc-orchestrator` Tool Schemas & Prefix KV Cache Stability

Inspecting `/workspace/repos/epyc-orchestrator` at `d451cadc` (`orchestration/tool_registry.yaml`, `src/prompt_builders/{constants.py,builder.py,types.py,tool_selector.py,tool_picker.py,codemode_stubs.py}`, `src/features.py`) uncovers **three vital engineering facts**:

1. **We Do NOT Suffer BFCL's 79–92% JSON Schema Bloat on the Default Root LM Path:**
   - `orchestration/tool_registry.yaml` registers **56** tools across 8 categories (`data: 17`, `math: 13`, `web: 10`, `system: 5`, `code: 4`, `llm: 3`, `specialized: 3`, `vision: 1`). Serialized raw JSON = `37,718` chars (**`~9,429` est. tokens**).
   - However, `PromptBuilder._resolve_tools()` (`builder.py:220-240`) injects **`DEFAULT_ROOT_LM_TOOLS`** (`constants.py:95-132`) — **`2,383` chars (`~595` est. tokens)**, or `COMPACT_ROOT_LM_TOOLS` (`1,269` chars, `~317` est. tokens), relying on `list_tools()` / `search_tools()` / `describe_tool()` for on-demand expansion. Thus tools are `~1–6%` of a typical `10k–64k` context, NOT `79–92%`. (Only full-schema MCP/ReAct paths or future `codemode_stubs` / `orchestration/tool_registry.yaml` injections approach multi-k token footprints.)
2. **Pre-Prefill Per-Turn Eviction Would DESTROY Prefix KV Cache Stability — And `epyc-orchestrator` Already Built the Exact Countermeasure (Default `False`):**
   - Look at what happens if you naively adopt TRACE's per-turn schema pruning on multi-turn `llama-server` serving (especially on **MI210 GDN hybrids `27B`/`A3B` where `can_shift=false` forces full suffix re-prefill after any prefix mutation**, and on **Zen 5 CPU where re-prefill burns DDR5-5600 BW**):
     - If Turn 1 keeps `[web_search, fetch_docs]` and Turn 2 adds/reorders `[run_python_code]` at position `~100` inside `## Available Tools`, **every subsequent token** (rules, task, history, prior tool outputs) misses the prefix KV cache and triggers a full `O(L)` re-prefill! On a 32k trajectory, breaking prefix stability once costs vastly more HBM/DDR5 bandwidth and TTFT than saving ~400–1,000 schema tokens!
   - `epyc-orchestrator` ALREADY solved this cleanly in `src/features.py:359`, `src/prompt_builders/types.py:95-149`, `src/prompt_builders/builder.py:312-330`, `src/prompt_builders/tool_selector.py:237-246`, and `src/prompt_builders/tool_picker.py:210-250`:
     1. **`prompt_stable_prefix`** (`features.py:359`, default `False`): moves the fixed core (`system`, static `tools`, `rules`, `task`, `instruction`) **before** `selected_tools`, `history`, `state`, and `turn_tail`, and sorts `selected_tools` alphabetically by name (`tool_selector.py:243-244`).
     2. **Conversation-frozen append-only selection** (`tool_picker.py:210-250`): locks the initial tool selection on turn 1 via `conversation_key` (hash of scope + first user message + tool list) and **only appends** newly invoked/discovered tools at the tail (`frozen_add`), **never reordering or evicting** prior turns' tools!
     3. **Core pin (`tool_picker.py:50-54`)**: pins `read_file`/`peek`, `write_file`/`file_write_safe`, `list_dir` outside `k` — directly mitigating TRACE's `60–63%` recall failure on implicit procedural tools like `cd` / file I/O!
3. **What TRACE Uniquely Contributes to `epyc-orchestrator`:**
   - Today `tool_picker.py` uses heuristic thresholds (`k_min=4`, `k_max=12`, `delta=0.05`, `family_cap=3`) tuned without a distribution-free task-loss bound. We can apply **TRACE's offline CRC calibration (`alpha=0.10`, task-instance net-degradation loss with pointwise monotone majorant)** to our `ORCHESTRATOR_TOOL_SELECTOR` (`tool_picker.py`) logs (`called_not_selected` + task pass/fail) to certify `delta` / `k_min` / `k_max` / `full_list_max` per role, **strictly preserving `prompt_stable_prefix` + conversation-frozen append-only ordering**.

---

## 3. `intake-3234` — `nihui/h3-ncnn-vulkan` (MiniMax-H3 Video + Stereo Audio Inference Engine)

- **Locator**: `https://github.com/nihui/h3-ncnn-vulkan` @ pinned HEAD SHA `c416e9d94be9136c33276b23a4e99c666c19ec37` (`2026-11-30T09:28:53Z`)
- **Authors**: nihui (Tencent `ncnn` lead author); Apache-2.0

### 3.1 Primary-Source Code Audit (`src/*.cpp`, `src/*.h`)

Note: Vulkan on AMD Instinct MI210 (`gfx90a`) is **out of scope** (ROCm/HIP `ggml-hip` is our GPU backend). We audited the C++ source strictly for **transferable memory-planning, streaming, tiling, and caching patterns**:

1. **Graph-Lifetime Peak-Memory Planner & Cascading Placement (`src/memory_budget.cpp`, `src/shape_memory.cpp`, `src/allocation_layout.cpp`)**:
   - Inspects `.ncnn.param` and `.ncnn.bin` tensor headers **without loading weights** (`memory_budget.cpp:444-445`).
   - Replays symbolic tensor shape expressions (`shape_memory.cpp:76-151`) across graph execution order using reference-counted lifetimes (`AllocationPool` first-fit allocator) and computes exact device/host staging watermarks.
   - **Two-fence streaming pool bound (`shape_memory.cpp:2513-2585`):** For paged weights, enumerates *both* legal Vulkan transfer fence positions (`fence_before`, `fence_between`) across execution order so the estimated `streaming_device_pool` is a provable upper bound on device streaming buffers regardless of extractor dispatch boundaries!
   - **Cascading placement (`memory_budget.cpp:502-541`):** Tries `fully_resident` in VRAM first; if it exceeds `--vram-budget` / `--ram-budget`, computes `minimum` (disk-paged) and uses monotonic deficit-shrinking iteration (`device_limit -= device_deficit`, `host_limit -= host_deficit`) to maximize GPU-resident weights, then host-resident weights, and spills only the remainder to disk (`location = 0 GPU, 1 Host, 3 Disk` in `shape_memory.cpp:2367-2405`).
   - CLI `--estimate-memory` prints exact per-stage (`Vision`, `Text`, `Modulation producer`, `DiT core`, `Audio/Video VAE`) RAM, VRAM (`workspace + weights`), `resident`/`paged`, and disk bytes (`memory_budget.cpp:552-582`).
2. **Budgeted Weight Residency vs Disk Streaming (`src/models.cpp:154-174`)**:
   - Sets `ncnn::Option::use_weights_in_disk = true`, `weight_device_memory_limit = plan.vram_weights`, `weight_host_memory_limit = plan.host_weights`, and checks `std::filesystem::space(H3_WEIGHT_TMPDIR)` >= `plan.disk_weights` before touching weights (cleanly failing with an explicit error if temp space is insufficient).
   - **Caveat noted in `README.md:171`:** Under bundled `ncnn`, `mmap`/paged weight pages can stay resident in OS page cache during disk paging, so process RSS can exceed the nominal `--ram-budget`.
3. **Tiled Spatio-Temporal Video VAE Decode (`src/vae.cpp`, `src/vae_tiles.cpp`, `src/h3_config.h:15-31`)**:
   - Decodes latents in `16x16` spatial tiles (`kVaeTile=16`, `kVaeTileOverlap=4`, `kVaeTileStride=12`) and `17`-frame temporal clips (`kVaeClipLatents=5` + `kVaeTailLatents=2`, `kVaeTemporalScale=4`) with linear cross-fading (`old[p]*(1-w) + current[p]*w`) over the 5-frame overlap (`vae.cpp:140-145`). Keeps Video VAE VRAM bounded (~1.7–21.8 GiB for 352p–1080p) instead of OOMing.
4. **Fingerprinted Precomputed Modulation Banks (`src/modulation_builder.cpp:34-94`, `src/artifact_hash.h`)**:
   - Precomputes BF16 AdaLN modulation tables per denoising step (`fixed-modulations-bf16-steps50-*.bin`, validated to have lower-16 bits `== 0` and finite values) tagged with 64-bit FNV-1a hashes (`kHashStart = 14695981039346656037ull`), allowing inference to skip loading the modulation producer network entirely on default schedules.
5. **Rough-Mode Cross-Step Reference K/V Caching (`src/reference_kv.cpp`, `src/rough_graph.cpp`)**:
   - Rewrites the 50-block DiT graph at load time (`make_rough_graph`) to insert `H3ReferenceKV` nodes before `SDPA`, caching static text + reference video/audio K/V tensors in a bounded `VkBlobAllocator` capped by `--kv-cache-mib` (default `6144` MiB). Mode `1` caches text, Mode `2` text+refs (refreshing every even step `0, 2, 4...`), Mode `3` refreshes step `0` only. Reported benchmark (`832x480, 56f, 14 GiB RAM`): `30.97 s/it` (mode 0) -> `23.96 s/it` (mode 3, RX9060XT) vs `46.19 s/it` `sd.cpp`. (Benchmarks are author-reported on RX9060XT/RTX3060.)

> SOURCE-QUARANTINE: {url: "https://github.com/nihui/h3-ncnn-vulkan/blob/c416e9d94be9136c33276b23a4e99c666c19ec37/src/memory_budget.cpp", lines: "515-540", sha256: "stored_raw_anchor"}
```cpp
uint64_t device_limit = result.vram_budget - candidate.minimum.vram_workspace;
uint64_t host_limit = available.shared_heap ? 0 : std::min(result.ram_budget - candidate.minimum.ram,
    available.host_visible_available - candidate.minimum.host_visible);
// The actual cache and streaming pool can change after each placement.
for (;;)
{
    const auto plan = make(device_limit, host_limit, false);
```

### 3.2 Hardware & Roadmap Evaluation (MI210 + EPYC 9655, `INF-77`, `INF-79` / `OP-29`)

1. **`INF-77` (DS41 / Large MoEs on `MI210` 64 GiB + `EPYC 9655` 1.13 TB DDR5):**
   - Our hybrid serving stack splits large MoE weights across MI210 HBM2e (`64 GiB`, `1.6 TB/s`) and EPYC DDR5-5600 (`1.13 TB`, `485.9–539.3 GB/s` 96T). Adopting `memory_budget.cpp`'s **exact graph-lifetime workspace + staging + weight-placement planner (`--estimate-memory`)** lets `epyc-orchestrator` (`src/scheduling/kv_pool_admission.py` / `device_model.py`) compute exact HBM vs host-RAM tensor splits *before* launching `llama-server`, preventing OOMs when KV pools grow or when co-locating sidecars (`KnowLine-4B`, `DFlash2`). Note that on our 1.13 TB host, disk-paging (`H3_WEIGHT_TMPDIR`) is unnecessary for LLMs (`<=250 GB` weights fit easily in RAM), but the **HBM-vs-RAM budget solver** directly replaces ad-hoc `-ngl` guesses!
2. **`speech-and-multimodal.md` (`INF-79`) / `OP-29` Video Scope:**
   - Currently `OP-29` keeps video generation/VAE out of active production serving, but if `OP-29` opens a video/multimodal DiT workload on MI210 (`64 GiB`), **`vae.cpp` spatio-temporal overlap-blended tiling**, **precomputed hashed conditioning banks**, and **`--rough-mode` bounded K/V caching** (ported into HIP/`sd.cpp` or native DiT graphs, NOT Vulkan) provide the exact recipe to avoid 64 GiB HBM exhaustion on 1080p/multimodal DiT runs.

---

## 4. `intake-3231` (`06-zero-app-os`), `intake-3232` (`ZeroApp-2B`), & Cross-Link `intake-3057`

- **Locators**:
  - `intake-3231`: `https://github.com/alesha-pro/llm.asm/tree/main/06-zero-app-os` @ pinned SHA `02ac96944a13553f33486d7ee97cc48a6bfca577` (`main` subsequently reached `31ec3af03ce17c3179488357e24adcf0b3db738e` on PR #72)
  - `intake-3232`: `https://huggingface.co/alesha-pro/I-Deleted-Linux-ZeroApp-2B` @ pinned SHA `e3dd18c9f97bda59264b8b9010fb4e5d3d2e6ede`
  - `intake-3057` (Cross-link update note): `https://github.com/alesha-pro/llm.asm` (`05-ebpf-jev` @ `677cd6c8`)

### 4.1 Primary-Source Verification & Code-vs-README Discrepancies

1. **Verified Kernel & Artifact Specs**:
   - Line count check (`wc -l src/*.asm src/*.inc`) confirms **`19,138` lines** across 15 files (`zapp_llm.asm` = `5,647`, `zapp_ai.asm` = `4,508`, `uasm.asm` = `2,194`, `drivers.asm` = `1,529`, `kernel.asm` = `1,338`, etc.), pure NASM + `ld` + `objcopy` (`Makefile` shows zero `gcc`/`clang` calls).
   - HF repo (`hf_model_api.json` & `hf_readme.md`) confirms `MiniCPM5-2B` fine-tune (`2,516,756,480` BF16 params, Apache-2.0), `zappm/minicpm5-2b-zeroapp-v21-q8_0.zappm` (`2,684,620,800` B = `2.50 GiB`), `gguf/minicpm5-2b-zeroapp-v21-q8_0.gguf` (`2.50 GiB`), `os/zero-app-os.elf` (`115,160` B), `os/zero-app-os.iso` (`11.6 MB`).
2. **Four Critical Code-vs-README Audit Catches** (continuing the rigor of `intake-3057`/`intake-3058`):
   - **Catch #1 — Apples-to-Oranges Prefix KV-Cache Comparison (`README.md:82-87`):** The benchmark table (`20T AMD EPYC 7642, Q8_0`) reports `C+ASM (GCC -O3)` vs `100% Pure NASM`: ELF size `181 KB -> 115,160 B (-37.6%)`, prefill `248.7 -> 277.6 tok/s (+11.6%)`, decode `34.3 -> 37.6 tok/s (+9.6%)`, and `2,354-token Prefix KV-Cache: 13,277 ms -> 93 ms (142.8x faster)`. Inspecting `README.md:78` and `src/zapp_llm.asm:5063-5087` confirms the Pure NASM port *added* the LCP prefix KV-cache (`g_cached_tokens`), so `13,277 ms -> 93 ms` compares **cold prefill without KV reuse** (`2,354 / 13.277 s = 177.3 tok/s`) against **warm LCP cache hit** (skipping `p0 = min(lcp, n_prompt - 1)` tokens), NOT a kernel throughput speedup!
   - **Catch #2 — AVX2-Only Kernel, NOT Zen 5 AVX-512 VNNI (`src/zapp_llm.asm:5,984-1052`):** `dot_q8_0_q8_0` executes strictly **256-bit AVX2** (`vpsignb` + `vpmaddubsw` + `vpmaddwd` + `vfmadd231ps` on `ymm*` with `prefetcht0`/`prefetchnta`). It contains **zero AVX-512 (`zmm*`)** and **zero VNNI (`vpdpbusd`)** instructions because it targets Zen 2 (`EPYC 7642`) / Haswell+ baseline.
   - **Catch #3 — Prompt Count Mismatch (`73` vs `32 + 53`):** `README.md:98` states `"Validation closed-loop pass@6: 0.0% -> 24.7% across 73 prompts"`, whereas `train/v2_eval_suite.py:5-10` evaluates `test_prompts.jsonl` (**32** unseen apps) and `test_patch.jsonl` (**53** unseen bugs), and `scripts/build_v21_arcade_dataset.py:338-345` builds a different `heldout_val_gen` (`orig_val_gen` + 6 arcade prompts). Note `18/73 = 24.66%` and `18/32 = 56.25%` (`compile_ok`), while `v2.1` `PATCH@1` is reported as `90.0% (18/20)`.
   - **Catch #4 — Zero Committed Eval Logs:** Neither GitHub (`06-zero-app-os/`) nor Hugging Face commits raw JSON evaluation outputs or training logs (`metrics_jsonl`); only training/eval Python scripts (`train/*.py`) and summary PNG plots (`assets/01_*.png`, `assets/02_*.png`) exist.

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/alesha-pro/llm.asm/02ac96944a13553f33486d7ee97cc48a6bfca577/06-zero-app-os/src/zapp_llm.asm", lines: "984-990", sha256: "stored_raw_anchor"}
```asm
    vpsignb ymm5, ymm2, ymm2
    vpsignb ymm6, ymm3, ymm2
    vpmaddubsw ymm5, ymm5, ymm6
    vpmaddwd ymm5, ymm5, ymm15
    vcvtdq2ps ymm5, ymm5
    vfmadd231ps ymm0, ymm4, ymm5
```

### 4.2 Evaluation Against Zen 5 (`INF-70`), MI210, & AutoKernel / `eval-tower`

1. **Zen 5 AVX-512 (`INF-70`)**: Hand-written Zen 2 AVX2 NASM beating `GCC -O3` scalar/intrinsics C (`+9.6%` decode / `+11.6%` prefill on 20T EPYC 7642) is **NOT a Zen 5 claim** and **NOT competitive with `llama.cpp` `ggml-cpu`**:
   - On EPYC 9655 (`Zen 5`), `ggml-cpu` already dispatches **512-bit AVX-512 VNNI** (`vpdpbusd` on `zmm` registers, avoiding the `vpsignb` + `vpmaddubsw` + `vpmaddwd` 3-instruction dance per 32 weights) over repacked `Q8_0`/`Q8_K`/`IQ4_XS` layouts.
   - More fundamentally, under Era `E22-cpu-membw-ddr5-5600-20261129` (`485.9–539.3 GB/s` 96T), a 2B–3B active `Q8_0` decode (~2.5 GiB weights) is **DDR5-bandwidth-saturated**, not instruction-fetch bound (`+9.6%` at 20T single-socket Zen 2 disappears once memory channels saturate).
2. **MI210 (`gfx90a`)**: x86-64 NASM is N/A on GPU.
3. **Executable-Oracle GRPO Pattern (`train/v2_grpo_train.py`, `scripts/qemu_validator.py`)**:
   - **What genuinely improved here vs `04-ring1-kernel-surgeon` (`intake-3058`)**: In `intake-3058`, SFT already scored `95.90%` and GRPO added only `+1.64 pp` (McNemar `p=0.50`). In `06-zero-app-os`, pure SFT collapsed (`0/32` compiled on held-out generation due to repetitive loop unrolling), and running GRPO (`G=4`, `120` steps) against **16 persistent QEMU KVM slots** (`QemuValidatorPool` over Unix serial sockets + QMP screendumps) + multi-stage correctness-gated rewards (format fence/line-cap/no-`<think>` shaping, `asm_err` gate, Ring-3 fault/timeout penalty, 60-frame survival/reactivity reward) broke the collapse (`0.0% -> 56.2%` `compile_ok`, `0.0% -> 24.7%` `pass@6`).
   - While GPU weight training remains out of scope (`AW-9`), the **persistent VM/sandbox oracle pool + staged syntax-to-execution reward shaping** transfers cleanly to `eval-tower-program.md` / AutoKernel (`op-ak-hold` safe offline verifier design).
4. **Cross-Link Note for `intake-3057`**: Update `intake-3057`'s `cross_references.intake_entries` / `notes` to cross-link `intake-3231` (`06-zero-app-os`, sibling subproject in `alesha-pro/llm.asm` @ `02ac9694`) and `intake-3232` (`I-Deleted-Linux-ZeroApp-2B`). No duplicate entry created (`05-ebpf-jev` unchanged).

---

## 5. `intake-3245` — `dwisiswant0/git-coworktree` & Host Worktree Disk Audit

- **Locator**: `https://github.com/dwisiswant0/git-coworktree` @ pinned HEAD SHA `4f5e181061b3fc560f4df61ce510dbbea0a1c417` (default branch `base`)

### 5.1 Primary-Source Go Implementation Audit (`internal/reflink/reflink_linux.go`, `seed.go`, `add.go`)

1. **Exact Linux Mechanism & Strict Fail-Closed Behavior**:
   - `internal/reflink/reflink_linux.go:42-76,137-147` opens destination directories with `openat2(RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS)` (`seed_files_linux.go:48-52`), creates each tracked file with `O_CREAT|O_EXCL`, and calls `unix.IoctlFileClone(dstFD, srcFD)` (`FICLONE`), copying nanosecond `mtime` (`UTIME_OMIT` for atime) so `git` and `make`/`cmake` do not treat cloned sources as newer than build artifacts.
   - **Never copies data on `FICLONE` failure:** `IsUnsupported()` (`reflink.go:36-38`, `reflink_linux.go:141-147`) explicitly matches **`EOPNOTSUPP` (documented in comment verbatim as *"as on ext4 and tmpfs"*)**, `EXDEV` (cross-mount), `EINVAL`, `EBADF`, `ENOTTY`, returning `errNoClone` (`seed.go:56`) so seeding stops cleanly on the first unsupported file and `git worktree add` writes normal files.
   - Then hashes clones on up to `8` workers (`seed_index.go`), verifies stat + SHA-1/SHA-256 object ID, writes the git index directly (`coworktree.patchIndex=true`, verified independently via `git ls-files -s --debug -z`), and lets `git reset --hard` materialize only differing files.
2. **Disqualifiers & Limits (`seed.go:352-374,629-682`, `README.md:52-79,120-130`)**:
   - Whole-worktree cloning is disabled under `sparse-checkout`, `core.autocrlf=true`, `core.eol=crlf`, `--no-checkout`, `--orphan`, or cross-filesystem destinations (`EXDEV`).
   - Per-file cloning skips symlinks (`120000`), submodules (`160000`), `assume-unchanged` (`core.ignoreStat`), `skip-worktree`, and any `.gitattributes` conversion (`filter`/LFS, `ident`, `working-tree-encoding`, `crlf`, `eol!=lf`).
   - `.worktreeinclude` / `git coworktree include`: clones listed ignored files where `FICLONE` works, **otherwise copies full bytes** (printing a `notice:` line).
3. **Linux Benchmark (`README.md:163-173`, loop-mounted XFS `reflink=1`, 4 vCPUs EPYC 9455, Linux 6.14, git 2.55.0)**:
   - Saves **89–96% disk** at `HEAD` (`next.js`: `304 -> 34 MiB`, `linux v6.12`: `1,667 -> 63 MiB`, `rust`: `466 -> 48 MiB`) and **64–73%** at `HEAD~200`; wall time is `0.61x` on `linux` (`3.00 vs 4.96 s`) and `1.15–1.40x` on `next.js`/`rust` (since Linux has no whole-dir clone unlike APFS `clonefile`).

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/dwisiswant0/git-coworktree/4f5e181061b3fc560f4df61ce510dbbea0a1c417/internal/reflink/reflink_linux.go", lines: "137-147", sha256: "stored_raw_anchor"}
```go
// isUnsupportedErrno matches what FICLONE returns on a filesystem without
// reflink support (EOPNOTSUPP, as on ext4 and tmpfs), on one that doesn't
// implement the ioctl at all (ENOTTY), across mounts (EXDEV), and for
// descriptors the filesystem rejects (EINVAL, EBADF).
```

### 5.2 Host Disk Audit & Operator Decision Analysis (Reclaiming Worktree Space on `/dev/md127`)

Direct host measurements taken 2026-12-01 (`df -hT`, `du -sh`, `git worktree list --porcelain`):

| Metric / Location | Measured Value | Breakdown / Key Observations |
|---|---:|---|
| `/dev/md127` (`ext4`, `/workspace` & `/`) | `3.3 TiB / 3.7 TiB` (`94%`) | **`238 GiB` free**; `ext4` has **NO reflink (`FICLONE` -> `EOPNOTSUPP`)**. |
| `/mnt/raid0/llm/worktrees` | **`151 GiB`** (`226` dirs, `52` files) | Largest: `mains/` = **`34 GiB`** (`42` subdirs: `autokernel-v27-integration-20260821` `5.6G`, `autokernel-unified-research-20260908` `3.9G`, `akx-p2c-live-ordering-20260915` `3.2G`, `aku-*-accept.*` `1.9G` x 3), `acceptance` = `4.2G`, `llama-dtree-20261119` = `3.9G`. **`50` subdirs are NOT even git worktrees** (e.g., `agents/`, `kernels/`, `scratch/`, `ak-ctxvar-scratch/`). |
| `build*` inside `/mnt/raid0/llm/worktrees/*` | **`13 GiB`** total | `llama-dtree-20261119/build-dtree-{gpu,cpu}` (`1.9G + 1.7G`), `llama-devaccept-20261121/build-gpu` (`998M`), `llama-ak-i8gemm-pc-20261122/build-hip` (`996M`), `llama-stoch-accept-r3-20261121/build-gpu` (`980M`), etc. Tracked `epyc-root` worktrees cost `~1.2–2.1 GiB` each even with **zero** build artifacts. |
| `/workspace/.worktrees` | **`40 GiB`** (`33` dirs, `68` files) | `~1.2–1.5 GiB` per `epyc-root` worktree (`v11-operator-bundle-20261129`, `rowflow-*`, `ak-*` boxes from Nov 24–29). |
| **Total worktree footprint** | **`191 GiB`** (`~80%` of free space!) | **Git branch status:** `/workspace`: `131` linked (**`79` already merged into `HEAD`!**, `42` unmerged, `9` detached, `67` dirty); `/mnt/raid0/llm/llama.cpp`: `81` linked (`2` merged, `66` unmerged, `9` detached, `17` dirty, `1` prunable); `epyc-orchestrator`: `23` linked (`5` merged); `epyc-inference-research`: `40` linked (`15` merged). |

**Why `git-coworktree` vs `BranchFS` (`intake-3152`) vs Cleanup vs Loopback XFS `reflink=1`?**
1. **Immediate Recommendation — Reclaim Merged & Stale Worktrees (`~100–140 GiB` saved, zero new infra):**
   - `79 / 131` linked `/workspace` worktrees are already ancestors of `HEAD` (`~1.2–1.5 GiB` each = **`~95–118 GiB`**!), plus `/mnt/raid0/llm/worktrees/mains` (`34 GiB`, Sep–Nov historical integration mains) and `build*` caches in completed Nov `llama-*` worktrees (`~13 GiB`). Archiving/pruning merged clean worktrees immediately solves the 94% disk crunch safely without touching active unmerged `C27-r3` lanes.
2. **Why `git-coworktree` on a Loopback XFS `reflink=1` Image is NOT Recommended Right Now:**
   - First, `git-coworktree` **cannot** clone across mount boundaries (`EXDEV` in `reflink_linux.go:139,143`): *both* the source worktree (`/workspace` or `/mnt/raid0/llm/llama.cpp`) *and* all target worktrees would have to be relocated inside the loopback XFS mount!
   - Second, a loopback XFS image file on an already 94%-full (`238 GiB` free) RAID0 `ext4` ties up a large fixed/growing backing file and adds loopback I/O + double-filesystem sync overhead, while `llama.cpp` `build-hip/` dirs (`686–998 MiB` each) are untracked artifacts that only benefit if explicitly listed in `.worktreeinclude` (dangerous for CMake absolute-path builds!).
   - **When it *would* pay off:** If the host ever migrates `/mnt/raid0` to native **XFS (`reflink=1`)** or **Btrfs**, `git-coworktree` becomes a near-zero-effort `89–96%` space reducer for `epyc-root` (`1.2–1.5 GiB` -> `~100 MiB`/worktree).
3. **Comparison vs `BranchFS` (`intake-3152`):**
   - `BranchFS` (`FUSE3` file-level CoW) works **directly on `ext4`** today (`/dev/fuse` is live) with `~310 µs` branch creation, **but** it is designed for short-lived speculative agent edit/test sandboxes (`edit_transaction.py` `verify_fn`), not multi-day `git worktree` admin dirs with concurrent branches/builds.

---

## 6. Derived Actionables & Surfaced Sources

### Derived Actionables (for Stage-3 Routing — NO edits made to `handoffs/`)

| ID | Target Handoff | Class | Recommendation | Concrete Action & Done-When |
|---|---|---|---|---|
| **DA-1D-1** | `kv-cache-program.md` (`RTG-58`) + `speculative-decoding.md` (`INF-50`) | `non-inference` (design/telemetry) | **ADOPT PATTERN** | Add RebaseKV's **format-fixing role exact-path routing rule** (never inherit stale prefix state for structured-output/PFXC/decision workers, directly addressing `A3B-PRESERVATION.md`'s `4/4` wrapper failure) and wire Proposition 3's **zero-cost greedy logit-margin check** (`\|\tilde{z}_t - z_t\|_\infty < \gamma_t / 2`) as an offline diagnostic for `ASYMSPEC-LOSSLESS-SMOKE` / `KPF-61` approximations. |
| **DA-1D-2** | `harness-program.md` / `routing-program.md` (`epyc-orchestrator`) | `non-inference` (calibration) | **ADOPT PATTERN** | Run an offline **TRACE CRC (`alpha=0.10`) calibration script** over existing `ORCHESTRATOR_TOOL_SELECTOR` (`tool_picker.py`) logs using task-instance net-degradation loss + pointwise monotone majorant to certify `k_min` / `k_max` / `delta` per role — keeping `prompt_stable_prefix=True` and conversation-frozen append-only ordering intact. |
| **DA-1D-3** | `deepseek-v41-flash-evaluation.md` (`INF-77`) + `speech-and-multimodal.md` (`INF-79` / `OP-29`) | `non-inference` (design) | **ADOPT PATTERN** | Port `h3-ncnn-vulkan`'s **symbolic graph-lifetime peak-memory planner (`--estimate-memory`)** into `epyc-orchestrator/src/scheduling/device_model.py` for pre-launch HBM-vs-DDR5 MoE placement (`INF-77`), and archive `vae.cpp` spatio-temporal tiling + FNV-1a modulation banks for future `OP-29` video scope. |
| **DA-1D-4** | `engineering-hygiene-backlog.md` (Operator Disk Action) | `non-inference` (hygiene) | **EXECUTE CLEANUP / DECLINE LOOPBACK XFS** | Decline `git-coworktree` on current `ext4` RAID0 `/dev/md127` (`EOPNOTSUPP`, `EXDEV` blocks cross-mount loopback XFS). Instead, run a gated dry-run worktree reaper over the **`79` already-merged `/workspace` worktrees (`~95–118 GiB`)** and stale `mains/` (`34 GiB`) / completed `llama-*` `build*` dirs (`13 GiB`) to recover `100–140 GiB` of the `238 GiB` remaining space. |
| **DA-1D-5** | `eval-tower-program.md` / `cpu-decode-roofline-program.md` (`INF-70`) | `non-inference` | **DECLINE KERNEL / ADOPT RL ORACLE PATTERN** | Explicitly **decline** `06-zero-app-os/src/zapp_llm.asm` AVX2 kernels (`INF-70` Zen 5 AVX-512 VNNI + DDR5-BW-bound `ggml-cpu` dominates) and `ZeroApp-2B` weights (`intake-3232`); retain `QemuValidatorPool` (`scripts/qemu_validator.py`) + staged reward shaping as an `eval-tower` reference for persistent sandboxed RLVR/eval pools. |

### Surfaced Sources (Observed in Primary Sources Only)

| Source | Locator | Bearing Entry | Note |
|---|---|---|---|
| **RebaseKV Official Repo & Driver** | `https://github.com/jiayujack/rebasekv` | `intake-3243` (§1) | Official code, per-question outputs, and two-stream CUDA driver. |
| **RelayCaching** (Geng et al., 2026) | `https://arxiv.org/abs/2604.03143` | `intake-3243` (§2, §6.4) | Direct baseline compared in RebaseKV Table 4 (context-growing TTFT `58->113 ms`, public loader bug noted). |
| **KVCOMM** (Ye et al., 2025) | `https://arxiv.org/abs/2510.18586` | `intake-3243` (§2, Table 1) | Online anchor-pool multi-agent KV alignment baseline (`83.1%` GSM8K, `104.5 ms` TTFT). |
| **KVLink** (Yang et al., 2025) | `https://arxiv.org/abs/2511.02230` | `intake-3243` (§2) | Positional adjustment + learned link tokens for cross-context cache reuse. |
| **EPIC** (Hu et al., 2025) | `https://arxiv.org/abs/2412.15115` | `intake-3243` (§2) | Position-independent caching with boundary correction. |
| **Sarathi-Serve** (Agrawal et al., 2024) | `https://arxiv.org/abs/2308.16369` | `intake-3243` (§2) | Chunked-prefill / prefill-decode co-scheduling baseline. |
| **MiniMax-H3** | `https://huggingface.co/MiniMaxAI/MiniMax-H3` | `intake-3234` (`README.md`) | Upstream multimodal video+audio DiT model target. |
| **h3-ncnn weights** | `https://huggingface.co/nihui-szyl/h3-ncnn` | `intake-3234` (`README.md`) | Converted ncnn weights + precomputed BF16 modulation banks (`~206 GB` full). |
| **openbmb/MiniCPM5-2B** | `https://huggingface.co/openbmb/MiniCPM5-2B` | `intake-3231`, `intake-3232` | Base 2.5B Apache-2.0 model fine-tuned into `ZeroApp-2B`. |
