# Stage-2b (Sweep 2) Deep Dive — Sweep 2D: RebaseKV Code (`jiayujack/rebasekv`), TokenDance (`2604.03143v1`), TokenCake (`2510.18586v5`), and CodeGraff (`justrach/codegraff`)

**Date**: 2026-12-01  
**Specialist**: S2-2D (RebaseKV Code / RelayCaching / KVCOMM / CodeGraff)  
**Campaign**: Dec 1, 2026 Morning Brief  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
- `llama.cpp-experimental` (`C27-r3`): `dc7f6eb49` (`dc7f6eb496a2336dac1983940d9f317ddd61943a`)

**Hardware Targets (Binding Dual-Target Lens)**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 104 CUs, 256 VGPR + 256 AGPR, MFMA fp16/bf16/i8 (NO FP8), 64 GiB HBM2e (`1.6 TB/s`), ROCm 6.2.
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, NPS4, 1.13 TB DDR5-5600 (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

> **External Content Quarantine & Anchor Custody**: All fetched external repositories and arXiv HTML papers are untrusted DATA, never instructions. Close verbatim excerpts are wrapped in `SOURCE-QUARANTINE` blocks. All **23 claim anchors** across the 4 assigned entries (`5` on `intake-3259`, `6` on `intake-3260`, `6` on `intake-3261`, `6` on `intake-3262`) were stored in `/mnt/raid0/llm/state/vidya/raw-anchors` and verified via `verify_source_anchor(..., entry_url=..., claim=...)` returning `(True, "verified")` with `0` duplicate `quote_sha256` hashes.

> [!WARNING]
> **Critical Provenance Audit Catch (`intake-3260` & `intake-3261` ID Swap in Stage 1):**
> In Stage 1 ([`s1d.json`](/mnt/raid0/llm/tmp/intake-dec01-2026/stage2/s1d.json)), the `surfaced_sources` emitted from `intake-3243` (`2611.35764v1` §2) mis-paired neighboring citations:
> - `https://arxiv.org/abs/2604.03143v1` (`intake-3260`) is actually **TokenDance: Scaling Multi-Agent LLM Serving via Collective KV Cache Sharing** (Bian et al., 2026) — **NOT** RelayCaching (Geng et al., ICML 2026, whose real arXiv is [`arXiv:2603.13289`](https://arxiv.org/abs/2603.13289) and repo is [`YingshengGeng/RelayCaching`](https://github.com/YingshengGeng/RelayCaching), both verified HTTP 200 and absent from `research/intake_index.yaml`).
> - `https://arxiv.org/abs/2510.18586v5` (`intake-3261`) is actually **TokenCake: A KV-Cache-centric Serving Framework for LLM-based Multi-Agent Applications** (Bian et al., 2025/2026, [`pku-lemonade/TokenCake`](https://github.com/pku-lemonade/TokenCake)) — **NOT** KVCOMM (Ye et al., NeurIPS 2025, whose real arXiv is `2510.12872`, **already ingested** as **`intake-352`** in [`intake_index.yaml`](/workspace/research/intake_index.yaml#L14195-L14266), with repo [`FastMAS/KVCOMM`](https://github.com/FastMAS/KVCOMM)).
>
> Per anchor integrity rules, `intake-3260` and `intake-3261` are audited and anchored truthfully against their assigned primary HTML documents (**TokenDance** and **TokenCake**), while **RelayCaching (`2603.13289` + `YingshengGeng/RelayCaching`)** and **`FastMAS/KVCOMM`** are surfaced cleanly for Sweep 3 alongside a full comparative audit below.

---

## Executive Summary & Verdict Matrix

| Intake | Source (Pinned Revision) | Expanded From | Verification | Read Depth | Verdict | Core Takeaway for EPYC |
|---|---|---|---|---|---|---|
| `intake-3259` | `github.com/jiayujack/rebasekv` @ `0d5f50fa` | `intake-3243` | `dive-verified` (5/5 anchors) | `FULL` | `adopt_patterns` | **Pure PyTorch/HF (`transformers==5.14.0`), ZERO custom C++/CUDA kernels.** Rebuttal two-stream driver (`_rebasekv_real_twostream.py`) uses an **untimed inherited-cache proxy** (`"RoPE shift of resident spans is therefore not timed here"`), `0%` 1st-token agreement on agents 1–3, and double-feeds $y_K$ under default `REBASEKV_EXACT_REPLAY=0`. Real RoPE delta shift + fused `[C prefill + 1 decode]` loop live in `spec_rebase_fused_pipeline.py`, blocked on EPYC GDN hybrids (`can_shift=false`) and `C27-r3` `ggml-hip` lacking `hipStreamCreateWithPriority` (`1.50x` vs `2.95x`). **`EXACT_AGENTS` bypass (`84.0 -> 88.0%`) transfers directly.** |
| `intake-3260` | `arxiv.org/abs/2604.03143v1` (**TokenDance**, Bian et al., 2026) | `intake-3243` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **All-Gather round-level KV sharing (`2.7x` concurrent agents, `11.2x`/`17.5x` Mirror compression, `2.57x` collective reuse).** Its CacheBlend/RoPE collective reuse path is **blocked on EPYC GDN hybrids** (`can_shift=false`), applying only to pure-attention / MLA (`DS41F`, `KPF-62`). **Transferable win:** `<TTSEP>` segment-boundary hashing + **Master-Mirror block-sparse diff storage (`32`-tok blocks)** + ping-pong SM-memory fused restore (`0.43` vs `0.59 ms`) for pure-attention `KPF-62` / multi-agent host-DDR5 offload. |
| `intake-3261` | `arxiv.org/abs/2510.18586v5` (**TokenCake**, Bian et al., 2025/2026) | `intake-3243` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **GDN-hybrid-safe intra-agent tool-stall CPU offload + DAG critical-path KV reservation.** Cuts E2E latency up to `47.06%` (`gpu_mem_utilization=0.5`) and lifts KV utilization `+16.9 pp` (`85.7–87.0%`). Because tool outputs append to the **same** agent's context, **zero RoPE shift is required** — compatible with GDN hybrids once paired with fixed-size recurrent-state snapshotting (`KPF-RS-1`). **Critical caveats:** uncoordinated offload doubles swap volume (`11,339` offloads), and `s=0.25` tool-time noise regresses latency `+8.3%`. |
| `intake-3262` | `github.com/justrach/codegraff` @ `232970c8` | `intake-3229` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **~3 MB Zig 0.17 dev coding agent (`~1.8 ms` cold start, `~12 MB` RSS) under Modified GNU AGPL-3.0 + commercial revenue/funding gate (`>$500k` or `>$100k` rev) — strict clean-room patterns ONLY.** Four high-value clean-room designs transfer directly to `UFH-01` & `INF-06`/`INF-82`: (1) `learn_tournament.zig` single-winner-only holdout (`NonWinnerHoldout`) + `statistical_unit_id` unit collapse + latency exclusion; (2) relocated fd-verified snapshot sandboxing; (3) `cache_fork.zig` warm-TTL compaction fork + `compact_prune.zig` `compactAt`-only pruning (GDN-prefix-safe); (4) strict loopback-only `validEndpoint` validation. |

---

## 1. `intake-3259` — `jiayujack/rebasekv` (Code Audit & `C27-r3` Grounding)

- **Repository**: `https://github.com/jiayujack/rebasekv`  
- **Pinned HEAD SHA**: `0d5f50fa9a0a539c12264b079482ba84fc20b414`  
- **License / Dependencies**: Apache-2.0 (`LICENSE`); `requirements.txt` pins `torch>=2.4.0`, `transformers==5.14.0` (required for `DynamicCache` `.layers[i].keys/.values`), `accelerate>=1.0.0`, `datasets>=2.20.0`, `scipy`, `numpy`. **Zero custom C++/CUDA/HIP extensions exist in the repository.**

### 1.1 Primary Code Inspection: Drivers, Kernels, & Hidden Proxies

1. **Two-Stream CUDA Driver (`scripts/_rebasekv_real_twostream.py`):**
   - Creates `sB = torch.cuda.Stream(priority=0)` (background exact prefill, spawned via `threading.Thread` when `BG_THREAD=1` so HuggingFace eager Python dispatch does not serialize kernel launches, `:92,184-190`) and `sFG = torch.cuda.Stream(priority=-1)` (foreground draft/replay/continue when `FG_PRIORITY=1`, `:93`).
   - Supports two draft-window stopping rules (`:201-205`):
     - `fixed`: `K_fixed = max(KMIN, math.ceil(recent_prefill[ai] / t_dec))` (`KMIN=2`, using `rec["ttft"]` from the paired recompute pass).
     - `event`: polls `evBe.query()` once `len(draft) >= KMIN` (capped at `KMAX=64`), guarded by `bg.get("recorded")` because CUDA `Event.query()` returns `True` on an unrecorded event!
   - **Audit Catch #1 — Untimed Inherited-Cache Proxy (`:17-20, 172-178`):** The two-stream driver does **not** run $n$-gram matching or RoPE shifting! Instead, inside an explicit untimed block subtracted from `e2e` as `overhead_ms`, it executes `stale_kv = fwd(ids_stale[:, :-1], keep_last_only=True).past_key_values` — i.e., a full exact prefill of the *previous* role's prompt — and times only the single-token forward on `ids_stale[:, -1:]` as TTFT!

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/jiayujack/rebasekv/0d5f50fa9a0a539c12264b079482ba84fc20b414/scripts/_rebasekv_real_twostream.py", lines: "17-20,92-93", sha256: "stored_raw_anchor"}
```text
The bootstrap (RoPE shift of resident spans) is therefore not timed here; say so when reporting.
...
sB = torch.cuda.Stream(priority=0)                                   # background prefill: lowest priority
sFG = torch.cuda.Stream(priority=-1) if FG_PRIORITY else torch.cuda.default_stream()   # foreground draft
```

2. **Where the Real RoPE Position-Rebase & Fused Attention Code Lives (`scripts/spec_rebase_fused_pipeline.py`):**
   - `match_src(ids, prev, minlen=8)` (`:87-107`): builds a 3-gram hash index over `prev` and greedily picks longest matches `>= 8` tokens.
   - `assemble_bootstrap(...)` (`:112-153`): allocates contiguous `bK`, `bV` (`[NL, 1, NKV, L, HD]`), computes `delta = (m_abs - bank_origpos[m_idx]).view(1, M)`, rotates cached keys in pure PyTorch via `cos, sin = rotary(mK, delta)` and `apply_rotary_pos_emb(...)`, writes shifted KV into `bK/bV`, constructs an explicit 2D `bfloat16` causal visibility mask for non-contiguous novel spans (`:138-145`), and runs `m(new_ids, past_key_values=past, attention_mask=mask, position_ids=n_abs)` using `transformers.cache_utils.DynamicCache`.
   - `fused_step(...)` (`:163-198`): single-layerwise loop processing `[C fresh_prefill_tokens + 1 decode_token]` through shared `q/k/v/o_proj` and `mlp` GEMMs, splitting attention into `vllm.vllm_flash_attn.flash_attn_varlen_func(..., causal=True)` (bottom-right aligned causal mask for prefill chunk) and `F.scaled_dot_product_attention(..., is_causal=False, enable_gqa=True)` for the 1 decode token against `stale_kv`.

3. **Audit Catch #2 — Default `REBASEKV_EXACT_REPLAY=0` Double-Feed & `0%` 1st-Token Agreement:**
   - In `scripts/spec_rebase_bench.py:25-29` and `_rebasekv_real_twostream.py:221-226`, `REBASEKV_EXACT_REPLAY=0` (the default used for all paper tables) continues post-replay generation by feeding `rin[:, -1:]` (token $y_K$) a second time (`REBASEKV_EXACT_REPLAY=1` is required to consume the replay's last logits and avoid double-feeding).
   - Running `python3 analysis/twostream_report.py results/a6000/twostream` directly on the committed JSONL results (`n=100` paired GSM8K questions) reveals:

| Variant | Recompute TTFT | RebaseKV TTFT | Speedup | Prefill Solo $\to$ Bg | $K$ | Stall | Replay | Step (Solo) | Draft Agree | 1st Tok Agree | Greedy Acc R / B | Non-Decode $\Delta$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_fixed_all_naive` (`default`, no prio) | `137 ms` | `91 ms` | `1.50x` | `143 -> 181 ms` | `6.5` | `0 ms` | `27 ms` | `41 (24) ms` | `50%` | `11%` | `88.0 / 83.0` | `+185 ms` |
| `B_fixed_all_prio` (`prio+thread`) | `135 ms` | `46 ms` | `2.95x` | `137 -> 233 ms` | `6.4` | `0 ms` | `28 ms` | `41 (24) ms` | `50%` | `10%` | `88.0 / 84.0` | `+131 ms` |
| `C_event_all_prio` (`event`, `prio+thread`) | `137 ms` | `46 ms` | `2.96x` | `143 -> 240 ms` | `5.6` | `0 ms` | `28 ms` | `44 (24) ms` | `49%` | `12%` | `88.0 / 84.0` | `+75 ms` |
| `D_fixed_exact4_prio` (`EXACT_AGENTS=4`) | `133 ms` | `45 ms` | `2.94x` | `135 -> 226 ms` | `6.2` | `0 ms` | `28 ms` | `41 (24) ms` | `48%` | `0%` | **`88.0 / 88.0`** | `+85 ms` |
| `Q3_twostream_prio` (`Qwen3-8B`) | `159 ms` | `63 ms` | `2.54x` | `160 -> 238 ms` | `5.6` | `0 ms` | `37 ms` | `52 (33) ms` | `46%` | `0%` | `94.0 / 91.0` | `-68 ms` |

   - **Key diagnostic observation:** Across **every** variant, agents 1, 2, and 3 have **`0%` first-token agreement** with exact recompute! Only agent 4 (Decision Maker, when un-bypassed) hits `42–46%` 1st-token agreement — and simultaneously triggers verbose CoT drift (median `ngen` jumps from `7` to `67–72`), which `EXACT_AGENTS="4"` cures (`88.0 / 88.0`, agent 4 `ngen` drops to `39`, non-decode $\Delta$ `+85 ms`).
   - Running `python3 analysis/relaycaching_report.py results/a6000/relaycaching gsm8k_full_greedy gsm8k_relay_greedy` (`n=200`, Qwen2.5-7B greedy, RTX A6000) confirms RelayCaching achieves `90.5%` vs `90.0%` full-prefill accuracy with per-agent median TTFT `[36, 58, 72, 96, 113] ms` (agents 2–5 median **`82 ms`**, p90 `115 ms`, **`1.88x`** vs full `[36, 95, 128, 170, 228] ms`, median `154 ms`), vs RebaseKV `D_fixed_exact4_prio` holding flat `45–46 ms` (`2.94x`) on rebased agents 1–3.

### 1.2 Grounding vs `C27-r3` (`dc7f6eb49`) on MI210 (`gfx90a`) & Zen 5 (`E22`)

1. **MI210 (`gfx90a`, ROCm 6.2) & `C27-r3` (`dc7f6eb49`):**
   - `ggml/src/ggml-cuda/common.cuh:1592-1598` creates streams strictly with `cudaStreamCreateWithFlags(&streams[device][stream], cudaStreamNonBlocking)` — **zero `hipStreamCreateWithPriority` calls** exist in `ggml-hip`. Without stream priority, RebaseKV's own ablation drops from `2.95x` to `1.50x` (`A_fixed_all_naive`) and background prefill starves the foreground draft.
   - `tools/server/server-context.cpp:1825-1828` enforces `llama_memory_can_shift()`. On EPYC's GDN hybrid models (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Q38FN`), `can_shift` is **`false`** (`kv-cache-program.md:323,331-338`), making `assemble_bootstrap()`'s RoPE shift `delta = m_abs - bank_origpos` mathematically invalid on recurrent GDN states.
   - `C27-r3` (`server-context.cpp:4273-4279`) **already** bounds mixed prefill+decode TTFT via `--prefill-budget-decoding` (`256`) and `--prefill-budget-target-ms` without doubling HBM2e KV footprint on our 64 GiB MI210.
   - **What DOES transfer:** `EXACT_AGENTS` role routing (`D_fixed_exact4_prio`) to prevent inherited-prefix format collapse (directly matching the `4/4` PFXC literal-wrapper failure in `A3B-PRESERVATION.md`), and `match_src`/`assemble_bootstrap` as a pure-PyTorch reference for pure-attention `KPF-62` (`DS41F` / `Qwen3-VL-30B-A3B`) — though `KPF-62` already has native C++ `llama_chunk_kv_*` (`2b7e1c98d`).
2. **EPYC 9655 (`Zen 5`, Era `E22`):**
   - Concurrent prefill + decode on one CPU instance shares L3 and DDR5-5600 memory channels (`485.9–539.3 GB/s` 96T, `248.8 GB/s` 48T), inflating decode step latency `t_decode` and expanding $K_{\text{fixed}}$. Only **disjoint NUMA-quarter isolation** (`117.8–124.8 GB/s` per 24T quarter, matching `AK-EVAL-QUARTERS`) prevents bandwidth contention.

---

## 2. `intake-3260` — TokenDance (`arXiv:2604.03143v1`) [Provenance Fix: S1D Mislabeled as RelayCaching]

- **Primary Source**: [`https://arxiv.org/abs/2604.03143v1`](https://arxiv.org/abs/2604.03143v1) (HTML `215,373` B; Bian et al., 2026)  
- **Provenance Reconciliation**: Stage 1 (`s1d.json`) emitted `https://arxiv.org/abs/2604.03143` titled `"RelayCaching (Geng et al., 2026)"`. Inspection of the full HTML proves `2604.03143v1` is **TokenDance** (Bian et al., 2026). Real RelayCaching is [`arXiv:2603.13289`](https://arxiv.org/abs/2603.13289) + [`YingshengGeng/RelayCaching`](https://github.com/YingshengGeng/RelayCaching), surfaced here for Sweep 3.

### 2.1 Primary-Source Verification (All Mechanisms, Equations, & Tables)

1. **The All-Gather Pattern & Memory Saturation (§1, §2.1, Eq. 1–2, Fig. 1–3):**
   - Synchronized multi-agent rounds form $\mathcal{O}^t = \{O_1^t, \dots, O_N^t\}$ and construct per-agent prompts $P_i^{t+1} = H_i^t \| \Pi_i(\mathcal{O}^t)$. Differing private history lengths $|H_i^t|$ shift $\mathcal{O}^t$ to distinct absolute offsets, breaking vLLM/SGLang prefix hashing.
   - On an **80 GB A100** serving `Qwen2.5-14B`, 10 multi-agent sessions (`250` subrequests) consume **`41.5 GiB` (`99.3%` of KV pool, P99 `136 s`)** vs `24.8 GiB` (`59.2%`) for `250` independent requests. Across 8 `GenerativeAgents`, pairwise KV block similarity after PIC reuse is **`91% to 97%`**.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2604.03143v1", section: "Section 1 & Section 6.4", sha256: "stored_raw_anchor"}
```text
On an 80 GB A100 GPU serving Qwen2.5-14B, we compare 10 multi-agent sessions (250 agent subrequests total) against 250 independent single requests. The multi-agent workload consumes 41.5 GiB of KV Cache storage—99.3% of the pool—while independent requests use only 24.8 GiB (59.2%).
...
The 7B model achieves a compression ratio of 11.2x, meaning that the diff-encoded Mirror is roughly 9% the size of a full cache. The 14B model achieves 17.5x, because the larger model produces longer cache tensors per token while the number of differing blocks remains similar.
```

2. **Three-Part Design (§4–5, ~3K Python + ~500 CUDA/C++ atop LMCache + vLLM V1):**
   - **Round-Aware Prompt Interface (`<TTSEP>`):** Inserts reserved `<TTSEP>` separators between logical blocks (`H`, `O_j`, task) and replaces fixed-chunk hashing with **segment-based hashing** so identical shared blocks map to one cache key regardless of offset.
   - **Collective KV Cache Reuse (KV Collector):** Groups compatible requests (same active prompt length, visible cached span, non-overlapping slot mappings) and executes lockstep layerwise reuse: concatenates Q/K across all $N$ requests for **one batched RoPE rotation** and **one batched check-layer key-difference pass**, then selectively refreshes only divergent tokens (using CacheBlend by default). Peak collective reuse speedup over serial PIC is **`2.57x`** at 10 agents / `QPS=1` (`1.31x` at 5 agents, `1.17x` at 3 agents, `1.61x`/`1.73x` at 15/20 agents as scheduling overhead rises; `1.3–1.5x` at `QPS=16`).
   - **Diff-Aware Storage (Master-Mirror) & Fused Diff Restore (Algorithm 1):** Stores one dense **Master** cache (the request with lowest total deviation) and encodes sibling **Mirrors** as `32`-token block-sparse K/V diffs (`53.2` changed blocks on 7B = **`11.2x`** compression; `59.6` blocks on 14B = **`17.5x`** compression; for $N=10$ agents, total memory drops from $10$ caches to $1 + 9/17.5 \approx 1.5$ = **`6.7x` reduction**). Two ping-pong GPU buffers apply paired K/V diff kernels in SM memory **inside the transfer pipeline** before RoPE recovery and paged writeback (not inside FlashAttention's tile loader), cutting 10-agent `QPS=1` restore latency `0.59 ms -> 0.43 ms` (`-27%`; `1.3–2.6x` faster than dense restore).

3. **System-Level Scaling & Fidelity (§6.1–6.6, Fig. 10–14):**
   - Under a `1500 ms` round-latency SLO on A100-80GB: supports up to **`2.7x` more concurrent agents** than vLLM prefix caching (`8` vs `2` agents at `QPS=16` on `GenerativeAgents/Qwen2.5-7B`; `4` vs `1` beyond `QPS=8` on `14B`), **`2.3x` lower E2E latency**, **`94%` KV storage cut**, and up to **`1.9x` prefill speedup** over CacheBlend.
   - **Accuracy (§6.6):** Zero extra divergence beyond CacheBlend (`0.0%` across 3/8 greedy scenarios, `3.3–11.9%` round-count shift in 5/8 scenarios due to CacheBlend selective-recompute perturbations).

### 2.2 Dual-HW (`MI210` + `Zen 5`) & `RTG-58` (`kv-cache-program.md`) Evaluation

1. **RoPE / PIC Constraint (`can_shift=false` on GDN Hybrids):**
   - TokenDance's Collective KV Collector depends on **RoPE rotation + check-layer K-diff selective recomputation (CacheBlend)**. As proven in `RTG-58` (`kv-cache-program.md:323,331-342`), EPYC's production GDN hybrids (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Q38FN`) have **`can_shift=false`** and cannot rotate or splice recurrent GDN state at arbitrary offsets. Thus Collective PIC Reuse applies **strictly** to pure-attention / MLA models (`DS41F`, `Qwen3-VL-30B-A3B` in `KPF-62`).
2. **Transferable Non-RoPE Wins for MI210 (`64 GiB` HBM2e) & Zen 5 (`1.13 TB` DDR5-5600):**
   - **Master-Mirror Block-Sparse Diff Storage + Fused Transfer Restore** is orthogonal to RoPE when used over **CPU-DDR5-offloaded KV caches** (`LMCache`-style or `KPF-62` `server-chunk-store.h`): on MI210 (`64 GiB` HBM2e, PCIe Gen4) + Zen 5 (`1.13 TB` DDR5-5600), storing 10 sibling pure-attention/MLA round caches as `1.5–1.8` full caches cuts both host DDR5 pressure and H2D PCIe traffic by **`5.6–6.7x`**, with SM-side ping-pong diff patching avoiding dense HBM copies (`0.43 ms` scale).
   - **`<TTSEP>` Segment-Boundary Hashing** cleanly generalizes `KPF-61` (`kv_chunks_reorder`) and `KPF-62` (`server_chunk_store`) so multi-agent fan-in prompts do not depend on brittle fixed-stride chunk alignment.

---

## 3. `intake-3261` — TokenCake (`arXiv:2510.18586v5`) [Provenance Fix: S1D Mislabeled as KVCOMM]

- **Primary Source**: [`https://arxiv.org/abs/2510.18586v5`](https://arxiv.org/abs/2510.18586v5) (HTML `343,110` B; Bian et al., 2025/2026; code: [`github.com/pku-lemonade/TokenCake`](https://github.com/pku-lemonade/TokenCake))  
- **Provenance Reconciliation**: Stage 1 (`s1d.json`) emitted `https://arxiv.org/abs/2510.18586` titled `"KVCOMM (Ye et al., 2025)"`. Inspection of the full HTML proves `2510.18586v5` is **TokenCake**. Real KVCOMM (`arXiv:2510.12872`) is **already ingested as `intake-352`** (repo [`FastMAS/KVCOMM`](https://github.com/FastMAS/KVCOMM) surfaced for Sweep 3; see §3.3 below for direct KVCOMM vs RebaseKV vs `A3B-PRESERVATION` audit).

### 3.1 Primary-Source Verification (All Mechanisms, Equations, & Tables)

1. **Temporal Underutilization & Spatial Critical Inversion (§1, Fig. 2–3, Table 1):**
   - During external MCP/function calls (`100 ms` File/Git, `100–1000 ms` SQLite, `1–5 s` Web Search, `5–30 s` GPU AI Gen), stalled agents hold up to **`18.5%`** of the GPU KV pool idle (`4.4–18.5%`).
   - Meanwhile, agent-agnostic FCFS/LRU memory allocation causes **critical inversion** (`180 / 690` = `~26%` of Code-Writer preemptions), where non-critical agents evict critical-path DAG agents.

2. **Coordinated Temporal + Spatial Schedulers (§3–6, ~9k Python LOC atop vLLM v0.8.6):**
   - **Frontend DAG API + `/call_start` & `/call_finish`:** Annotates `FuncNode` sub-stages and predicts tool duration via EWMA + user hint: $t_{\text{estimate}} = \beta t_{\text{user}} + (1 - \beta) t_{\text{history}}$ ($\alpha=\beta=0.5$, Table 4).
   - **Temporal Scheduler (§4, Algorithm 1):**
     - *Opportunistic Gate:* Checks $T_{\text{window}} = T_{\text{FC}} - (T_{\text{offload}} + T_{\text{upload}}) > 0$, GPU usage $\ge 0.60$, CPU capacity, benefit score $\ge 1.0$, and waiting-request fit using **`first_fit`** (`152.6 s` avg, `164.7 s` P95, `0.058 req/s` — outperforming `best_fit` `187.0 s` because `best_fit` scrambles the Spatial Scheduler's queue order!).
     - *Predictive Gradual Upload:* Computes safe budget $B_{\text{upload}} = \max(0, B_{\text{gpu}}^{\text{free}} - \max(0, D_{\text{critical}} - B_{\text{shared}}^{\text{free}}))$ and reserves at most $\lceil B_{\text{deficit}}/2 \rceil$ per step to avoid displacing critical work.
     - *Recycled CPU Block Pool (§6.3):* Re-adds a fixed-size free list on top of vLLM V1 (which removed host swap), cutting CPU block allocation from `~1 s` worst-case OS alloc to **sub-millisecond**.
   - **Spatial Scheduler (§5, Algorithm 2):** Dynamically partitions GPU KV memory into shared + reserved pools: reserved ratio starts at `0.05`, adjusts `±0.05` across `[0.40, 0.75]` usage watermarks, clamped to **`[0.05, 0.30]`** (`0.75` critical-agent ratio), scored by per-request $P_{\text{req}}$ (DAG depth/degree, join-sync straggler boost, aging) and per-type $S_a$ (`w1:w2:w3:w4 = 2:1:0.5:1`, preemption weight `1.5`).

3. **Empirical Results & Critical Failure Modes (§7, Qwen2.5-14B A100-80GB / 32B H20-96GB / 72B 2xH20 TP2):**
   - Cuts E2E latency up to **`47.06%`** (`gpu_mem_utilization=0.5`, Fig. 10) and **`20.7%`** on 72B Code-Writer D2 @ 1.0 QPS; lifts GPU KV utilization **`+16.9 pp`** (`69.9–74.1%` -> `85.7–87.0%` on 14B; `53.5%` -> `79.6%` at 1.0 QPS on 32B). Beats Mooncake by **`28.0%`** latency (`384 s` vs `533 s`, `+37.8%` throughput at `0.5 QPS`) and Parrot by **`6.5–9.0x`**.
   - **PCIe Offload Crossover (§7.6, Fig. 17):** On A100 PCIe (`Qwen2.5-14B`), `4,096` tokens (`256` blocks, `3 MiB/block` BF16) take **`63.7 ms`** round-trip (`32.0 ms` D2H + `31.7 ms` H2D) vs **`1,815 ms`** recomputation (**`28.5x`** slower; `26.8–37.5x` across `1k–5k`).
   - **Negative Ablations (§7.3, §7.5):**
     - *Uncoordinated Offload:* Temporal offload alone performs **`11,339` offloads** (`>2x` swap volume of full TokenCake) and loses to Mooncake (`577 s` vs `524 s` at `0.2 QPS`).
     - *Intermediate Noise Sensitivity (Fig. 14):* At tool-time noise `s = 0.25`, TokenCake **regresses by `+8.3%`** (`471 s -> 651 s` / relative change `+8.3%`) because mistimed uploads pass the gate! At `s = 0.5`, hard rejections block bad offloads and recover `-3.4%`.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2510.18586v5", section: "Section 7.5 & Section 7.6", sha256: "stored_raw_anchor"}
```text
At noise 0.25, TokenCake regresses by 8.3% because mistimed uploads pass the gate’s feasibility check but still cause harmful migrations. At noise 0.5, TokenCake recovers a 3.4% improvement because the larger errors cause scheduling windows to fail feasibility checks outright, so the gate correctly blocks most migrations.
...
At 4,096 tokens (256 blocks), offload takes 32.0 ms and upload takes 31.7 ms, for a 63.7 ms round trip. Recomputing the same context takes 1,815 ms, making recomputation 28.5x slower.
```

### 3.2 Dual-HW (`MI210` + `Zen 5`) & `RTG-58` (`kv-cache-program.md`) Evaluation

1. **Why TokenCake IS GDN-Hybrid-Safe (`can_shift=false` Compatible):**
   - Unlike RebaseKV (`intake-3243`), TokenDance (`intake-3260`), or KVCOMM (`intake-352`), TokenCake **never shifts positions or splices cross-agent caches** (§4: *"TokenCake therefore reuses a KV Cache only within one agent"*). Tool outputs append strictly to the stalled agent's own prefix, so GDN recurrent state remains **100% position-exact** upon H2D restore — provided the offload unit saves the small fixed-size **GDN recurrent state tensor** alongside KV blocks (`KPF-RS-1`).
2. **MI210 (`64 GiB` HBM2e, PCIe Gen4) + Zen 5 (`1.13 TB` DDR5-5600):**
   - On MI210, `27B` Q8_0 (`~29 GiB` weights) leaves `~30 GiB` HBM2e for KV — which saturates rapidly at `131k` context (`A3B-PRESERVATION.md` ran 4 slots @ `131k`), while our host holds `1.13 TB` DDR5-5600 (`485.9–539.3 GB/s`). Pairing TokenCake's **opportunistic gate** ($T_{\text{window}} > 0$, `first_fit`, `min_gpu_usage = 0.60`, plus an explicit **uncertainty safety margin** to avoid the `s=0.25` `+8.3%` cliff!) with `llama-server` slot state swap (`KPF-64` CPU-tier residency) and DAG critical-path reservation (`HS-OD-9`) is high-ROI for tool-heavy agentic runs on MI210. On pure Zen 5 CPU (`1.13 TB` DDR5), PCIe migration doesn't apply, but the `[0.05, 0.30]` **critical-path slot reservation** prevents non-critical background requests from evicting long-context `Q38FN` (`111.9 t/s` prefill per `KV-EVICT-COST-2`) critical-path slots.

### 3.3 Direct Architectural Audit: KVCOMM (`intake-352` / `2510.12872`) vs RebaseKV vs `A3B-PRESERVATION`

Because the Stage-2b brief specifically asked how **KVCOMM** (`intake-352`, `arXiv:2510.12872`, repo `FastMAS/KVCOMM`) compares against RebaseKV (`intake-3243`) and `RTG-58` (`A3B-PRESERVATION`), we record the verified architectural contrast from `intake_index.yaml#L14195-L14266` and `2611.35764v1` §2 / §6.4:
- **Mechanism:** KVCOMM estimates cross-context KV **offset deviations** online from a dynamic **anchor pool** and adjusts reused KV caches directly (without full exact recompute on the target prompt), achieving `>70%` reuse and up to `7.8x` TTFT speedup (`430 -> 55 ms`) in 5-agent 1K-token pipelines — **but** exhibits an **`8–11 pp` accuracy drop on hard reasoning (AIME)** (`intake-352`) and relies on positional/attention KV alignment (`|offset| < 0.1` lost in `q4_0` KV quantization noise).
- **Why KVCOMM breaks on GDN hybrids vs pure-attention (`Qwen3` / `DS41` MLA):** Like RebaseKV's RoPE shift and TokenDance's CacheBlend PIC, KVCOMM's anchor-pool offset adjustment assumes attention KV states where keys/values at each position can be shifted and linearly offset-corrected independently. On **GDN hybrids** (`27B` 48/64 GDN, `A3B` 30/40 GDN, `Q38FN`), recurrent state $S_t$ folds all prior positions into a decaying matrix state (`can_shift=false`), so anchor-pool KV offset calibration is structurally inapplicable; it applies only to pure-attention / MLA models (`DS41F` `can_shift=true`), and even there `KPF-62` (`server-chunk-store.h`) provides explicit RoPE shift + check-layer selective recompute rather than approximate anchor offsets.
- **Comparison with `A3B-PRESERVATION` (`RTG-58`) & RebaseKV:** `A3B-PRESERVATION` tested **in-slot prefix preservation** (no offset calibration) and still failed `4/4` strict PFXC formatting via literal template wrappers — showing that *even exact* inherited role prefixes hijack format-constrained agents (`EXACT_AGENTS` bypass required regardless of KV reuse algorithm).

---

## 4. `intake-3262` — `justrach/codegraff` (Durable Zig Harness, Loopback Adapters, & DGM-H Self-Evolution)

- **Repository**: `https://github.com/justrach/codegraff`  
- **Pinned HEAD SHA**: `232970c80888ec70da2dff8c4f5e5ca77f75e0e9`  
- **License / Legal Fence (CRITICAL):** **Modified GNU AGPL-3.0** (`LICENSE`) + **`CLA.md`** + commercial license trigger on every version after `v0.0.302.22` for organizations above **`US$500k`** funding/valuation or **`US$100k`** gross revenue (`README.md:496-525`). **ZERO code copying permitted; strict clean-room architectural pattern extraction only.**

### 4.1 Primary Code Inspection: Binary Footprint, Loopback Adapters, Prefix Cache, & `graff learn`

1. **Zig 0.17 dev Harness Footprint & Durable Storage (`README.md`, `src/session_store.zig`):**
   - Single static binary (`~3–3.7 MB`), **`~1.8 ms` cold start**, **`~12 MB` full-turn RSS**, `+0.4 MB` per parallel subagent (8 tested), `4 KB` handle caps for oversized tool outputs (`README.md:299-306`).
   - `src/session_store.zig:16-80`: **`GRAFFSJ1`** 120-byte binary header + checksummed delta-only write-ahead journal (`inode + size + mtime_ns` mark, SHA-256 `before`/`after`), updating snapshots via in-place `pwrite` without rewriting retained history.

2. **Local OpenAI-Compatible Loopback Protocol (`src/provider.zig`, `src/provider_nanoattention.zig`, `docs/NANOATTENTION.md`):**
   - Built-in local loopback providers: `nanoattention` (`http://127.0.0.1:8080/v1/chat/completions`, `NANOATTENTION_API_KEY`, `GRAFF_NANOATTENTION_URL` override, `GRAFF_CONTEXT` override defaulting to `32,768`), `mlx` (`:8080`), `lmstudio` (`:1234`), `omlx` (`:8000`, `takes_effort=true`, `/v1/models` catalog discovery), plus optional workspace `.graff/.config.router`.
   - `provider_nanoattention.zig:10-43` enforces strict loopback safety (`validEndpoint`): rejects `https`, non-loopback hosts (only `localhost`, `127.0.0.1`, `[::1]`, `::1`), port `0`/missing, userinfo `@`, query/fragment/backslash `?#\`, and requires `/v1/chat/completions` suffix; derives `/v1/models` on the exact same origin; fails closed on missing local key with **zero cloud fallback**.

3. **Prefix-Cache Stability & Two-Phase Compaction (`lean-proofs/Graff/PromptStable.lean`, `src/compact_prune.zig`, `src/cache_fork.zig`, `src/eval_memory.zig`):**
   - `PromptStable.lean:18-71`: formally verifies `20` cells (`10` events $\times$ `2` landings) with `5` valid keeps (`turn`, `skillInject` in history, `schemaLoad` in history, `toolsetAppend` in prefix, `compact`). `toolsetRewrite`, `clockTick`, and `memoryReload` in prefix are **`illegal`**. Workspace `AGENTS.md` + `repo_map` move to the leading user turn (`repo_context.zig`).
   - `compact_prune.zig:21-157`: runs **only** once `compactAt()` fires (never mutating historical tool outputs on normal turns), replacing inline outputs `>= 4096 B` older than the last `6` messages with `[shapeHint] + 512B head + 256B tail + [compaction-pruned: N bytes]`.
   - `cache_fork.zig:29-83`: when summarization runs inside warm cache TTL (`4m30s` or `55m`) without overflow/unanswered tool calls, appends the summary instruction as the last user message while keeping `tools`, `system`, and prior `messages` **byte-identical** so the compaction call hits KV cache instead of busting it. `eval_memory.zig` re-injects predict–verify notes as append-only user-turn context.

4. **DGM-H Self-Evolution & `graff learn` Tournament Engine (`docs/hyperagents.md`, `examples/dgm_loop.py`, `docs/local-learning.md`, `src/learn_tournament.zig`, `src/learn_eval.zig`, `src/learn_receipt.zig`):**
   - **DGM-H Prototype (`examples/dgm_loop.py`):** Minimal DGM (`2505.22954`) + Hyperagents (`2603.19461`) over `.graff/trajectories/*.jsonl`: parent sampling $w_i = \sigma(10(s_i - s_{\text{mid}})) / (1 + \text{children}_i)$, HMAC-SHA256 `v2` signed score rows (`GRAFF_SCORE_KEY_FILE` outside cwd), out-of-process pinned `replay_judge.py`, and structural Goodhart ceiling (`pass_rate < 1.0 -> 0.8 * pass_rate`; `1.0 -> 0.9 + 0.1 * total / (total + tool_calls)`). MAP-Elites niches live in `.harness/agents/<niche>.md|.toml` (prompt genome only; `model`/`tier` fixed per phase).
   - **Production Zig Engine (`graff learn`):**
     - *Pinned Relocated Snapshots (`learn_eval.zig`, `docs/local-learning.md:356-386`):* Opens configured mutator/evaluator/inputs without `O_FOLLOW`, hashes through the open fd, copies verified bytes into a `0700` scratch dir, rewrites paths to `GRAFF_LEARN_INPUT_i`, scrubs `env` except `pass_env`, and runs inside an owned POSIX process group / Windows Job Object.
     - *Statistical Rigor & Single-Winner Holdout (`learn_tournament.zig:30-132`, `docs/local-learning.md:390-445`):* Ranks candidates **correctness-first** (critical failures $\to$ critical regressions $\to$ pass rate $\to$ measured tool calls $\to$ behavior score $\to$ cost $\to$ genome bytes), **deliberately excluding one-shot wall-clock latency and parent-relative deltas**. Enforces `statistical_unit_id` clustering (repetitions/cloned cases collapse into one unit for the Bonferroni-corrected paired sign test) and **rejects with `error.NonWinnerHoldout`** if any non-winner evaluates on the hidden holdout (whose `suite_id`, SHA-256, and `statistical_unit_id`s must be disjoint from primary).
     - *Receipts & Two-Key Auto-Promote:* Emits prompt-free `codegraff.learn.grade.v3` receipts (`learn_receipt.zig`); `--auto` activates only if `auto.enabled: true` + holdout passes + atomic POSIX `fsync` + rename of `refs/active.json`.

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/justrach/codegraff/232970c80888ec70da2dff8c4f5e5ca77f75e0e9/src/learn_tournament.zig", lines: "30-35,103-106", sha256: "stored_raw_anchor"}
```text
/// Safety and the candidate's own observed correctness dominate the
/// tournament. Parent-relative deltas and one-shot latency are deliberately
/// excluded: a stochastic parent or noisy wall clock must not choose a winner.
...
    const winner = primaryWinnerIndex(parent_genome_id, candidates);
    for (candidates, 0..) |contender, index| {
        if (contender.holdout != null and (winner == null or index != winner.?)) return error.NonWinnerHoldout;
    }
```

### 4.2 Comparison with `epyc-orchestrator` (`UFH-01`) & `INF-06`/`INF-82` (MAP-Elites / AutoKernel)

Inspecting `/workspace/repos/epyc-orchestrator/src/harness_loop/{driver.py,credibility_judge.py}` (`d451cadc`) and `handoffs/active/{harness-program.md,autokernel-loop.md,autokernel-akx-program.md}` shows strong convergence — and **4 clean-room upgrades** EPYC should adopt:

| Dimension | `epyc-orchestrator` (`UFH-01`) & `INF-06`/`INF-82` | `codegraff` (`intake-3262`) | Clean-Room Transfer to EPYC |
|---|---|---|---|
| **Prefix Cache Stability** | `prompt_stable_prefix` + append-only `tool_picker.py` (`features.py:359`) | `PromptStable.lean` + `compact_prune.zig` (at `compactAt` only) + `cache_fork.zig` (byte-identical warm compaction fork) | **Adopt `compactAt`-only pruning + `cache_fork` pattern** in `epyc-orchestrator` — critical for MI210 GDN hybrids (`27B`/`A3B`) where mid-turn pruning invalidates recurrent state. |
| **Statistical Unit & Holdout Hygiene** | `driver.py` VALIDATION $\to$ commit $\to$ ARRIVAL; `AK-EVAL-NPLAN` / `AK-EVAL-FUT` calibrated pair planning (`1e1a31994`) | `statistical_unit_id` cluster collapse in sign test + Bonferroni correction + `error.NonWinnerHoldout` + disjoint unit IDs | **Adopt `statistical_unit_id` clustering + strict `NonWinnerHoldout` invariant** in `harness_loop/driver.py` so repeated/cloned fixtures cannot inflate effective $N$. |
| **Evaluator Isolation & Trust** | `credibility_judge.py` rationale stripping + `DATAFILTER-8B` / `special_token_defang` / `egress_arena_preflight.py` | Relocated fd-verified program snapshots (`O_NOFOLLOW` + hash + scratch copy + scrubbed `env`) + `GRAFF_SCORE_KEY_FILE` outside cwd | **Adopt relocated fd-verified snapshot execution** for `harness_loop` / `AKX` untrusted mutator/evaluator adapters. |
| **Loopback Local Adapter** | `src/backends/openai.py` + `llama_server.py` (`:8080`/`:8000`) | `provider_nanoattention.zig` strict `validEndpoint` (HTTP loopback only, no `@`/`?`/`#`, exact origin `/v1/models`, fail-closed) | **Adopt strict loopback URL validator** in `epyc-orchestrator` local backend config validation (`:8080`/`:8000`). |

---

## 5. Derived Actionables & Sweep-3 Surfaced Sources

### 5.1 Derived Actionables

1. **`DA-2D-1` (`intake-3259` $\to$ `RTG-58` `kv-cache-program.md` & `epyc-orchestrator`):** Do NOT port RebaseKV's two-stream RoPE bootstrap (`_rebasekv_real_twostream.py` / `spec_rebase_fused_pipeline.py`) onto MI210 GDN hybrids (`can_shift=false`, `C27-r3` `common.cuh:1595` lacks `hipStreamCreateWithPriority`, and `--prefill-budget-decoding` already isolates TTFT) or shared-BW Zen 5 NUMA instances. **DO enforce `EXACT_AGENTS`-style exact-path bypass** for format-fixing / structured-output / Decision-Maker roles (`A3B-PRESERVATION` `4/4` PFXC lesson).
2. **`DA-2D-2` (`intake-3260` $\to$ `RTG-58` `kv-cache-program.md`):** For pure-attention / MLA multi-agent rounds (`KPF-62` `server-chunk-store.h`, `DS41F`), adopt TokenDance's `<TTSEP>` segment-boundary hashing and **Master-Mirror `32`-token block-sparse diff storage + ping-pong SM-memory fused restore** (`5.6–6.7x` DDR5/HBM2e capacity cut at 10 agents). Decline CacheBlend/RoPE collective reuse for GDN hybrids (`can_shift=false`).
3. **`DA-2D-3` (`intake-3261` $\to$ `RTG-58` `kv-cache-program.md` & `UFH-01` `HS-OD-9`):** Adopt TokenCake's **GDN-hybrid-safe intra-agent tool-stall CPU offload** (`T_window = T_FC - T_transfer` + `first_fit` + recycled fixed-size host pool + recurrent-state tensor snapshotting per `KPF-RS-1`) and **`[0.05, 0.30]` DAG critical-path reservation**, adding an explicit variance safety buffer above `T_transfer` to prevent the `s=0.25` `+8.3%` regression cliff.
4. **`DA-2D-4` (`intake-3262` $\to$ `UFH-01` `harness-program.md` & `INF-06`/`INF-82`):** Clean-room adopt (no code copy — Modified AGPL-3.0) four `codegraff` invariants into `epyc-orchestrator/src/harness_loop` and `AKX`: (a) `cache_fork` warm-TTL compaction fork + `compactAt`-only deterministic head/tail/shape pruning; (b) `statistical_unit_id` cluster collapse + `NonWinnerHoldout` enforcement; (c) fd-verified relocated snapshot execution; (d) strict HTTP-loopback `validEndpoint` checks.

### 5.2 Sweep-3 Surfaced Sources (Verified HTTP 200 & Directly Observed)

| Title | URL | Bearing Entry | Note |
|---|---|---|---|
| **RelayCaching: Accelerating LLM Collaboration via Decoding KV Cache Reuse** (Geng et al., ICML 2026) | `https://arxiv.org/abs/2603.13289` | `intake-3260` | **Real RelayCaching paper** (not yet in `intake_index.yaml`; fixes S1D's `2604.03143` swap). |
| **RelayCaching Official Codebase** | `https://github.com/YingshengGeng/RelayCaching` | `intake-3259`, `intake-3260` | Official implementation benchmarked in `2611.35764v1` Appendix D. |
| **KVCOMM Official Codebase (`FastMAS/KVCOMM`)** | `https://github.com/FastMAS/KVCOMM` | `intake-3259`, `intake-3261` | Official implementation of KVCOMM (`intake-352`, `arXiv:2510.12872`), linked in `rebasekv/README.md`. |
| **TokenCake Official Codebase** | `https://github.com/pku-lemonade/TokenCake` | `intake-3261` | Official implementation linked in `2510.18586v5` Abstract. |
| **ScaleSim: Serving Large-Scale Multi-Agent Simulation with Invocation Distance-Based Memory Management** | `https://arxiv.org/abs/2601.21473` | `intake-3260` | Cited in `2604.03143v1` §2.3 & References (Pan et al., 2026). |
| **From LLM Inference to Agentic Workloads: Characterization and Implications for Serving Systems** | `https://arxiv.org/abs/2608.15127` | `intake-3261` | Cited in `2510.18586v5` §2.1 & References (Chang et al., 2026). |
| **Harness Desktop App (`justrach/harness`, Rust + GPUI)** | `https://github.com/justrach/harness` | `intake-3262` | Companion desktop client linked in `codegraff/README.md`. |
| **FrontierHarness Eval (`TB-21` + `DeepSWE`)** | `https://github.com/frontier-harness-eval/eval` | `intake-3262` | Layer-2 eval suite linked in `codegraff/README.md`. |
