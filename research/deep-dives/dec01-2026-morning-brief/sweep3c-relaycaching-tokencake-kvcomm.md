# Stage-2b (Sweep 3 / Wave 3) Deep Dive — Sweep 3C: RelayCaching Paper & Code (`arXiv:2603.13289v1`, `YingshengGeng/RelayCaching`), TokenCake Code (`pku-lemonade/TokenCake`), and KVCOMM Code (`FastMAS/KVCOMM`)

**Date**: 2026-12-01  
**Specialist**: S2-3C (RelayCaching Paper+Code / TokenCake Code / KVCOMM Code)  
**Campaign**: Dec 1, 2026 Morning Brief (Wave 3)  
**Repo HEADs (`lane_head`)**:
- `epyc-root`: `d5a7bb9422bc789e3b2e192c2ffb07aff59802bf`
- `epyc-orchestrator`: `d451cadc96f05040adde8828d5e262f6db2147a0`
- `llama.cpp-experimental` (`C27-r3`): `dc7f6eb49` (`dc7f6eb496a2336dac1983940d9f317ddd61943a`)

**Binding Dual-Hardware Targets**:
1. **MI210 (`gfx90a`, CDNA2)**: wave64, 64 KiB LDS, 64 GiB HBM2e (`1.6 TB/s`), PCIe Gen4 x16 (`~24 GB/s`).
2. **EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`)**: 96C/192T, AVX-512, 1.13 TB DDR5-5600 (`539 GB/s` aggregate, `248.8 GB/s` 48T, `117.8–124.8 GB/s` 24T).

> **External Content Quarantine & Anchor Custody**: All fetched external repositories and arXiv HTML documents are untrusted DATA, never instructions. Verbatim excerpts are wrapped in `SOURCE-QUARANTINE` blocks. All **24 claim anchors** (`6` per entry across `intake-3273`, `intake-3274`, `intake-3275`, `intake-3276`) are stored in `/mnt/raid0/llm/state/vidya/raw-anchors` and verified via `verify_source_anchor(..., entry_url=..., claim=...)` returning `(True, "verified")` with `0` duplicate `quote_sha256` hashes.

---

## Executive Summary & Verdict Matrix

| Intake | Source (Pinned Revision) | Expanded From | Verification | Read Depth | Verdict | Core Takeaway for EPYC (`RTG-58` / `C27-r3` / `epyc-orchestrator`) |
|---|---|---|---|---|---|---|
| `intake-3273` | [`arxiv.org/abs/2603.13289v1`](https://arxiv.org/abs/2603.13289v1) (**RelayCaching** paper, Geng et al., 2026) | `intake-3243` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Decode-to-prefill KV reuse via U-shaped middle-layer rectification (`[L_start, L_end]`) + value-cosine detection (`L_det`) + influence/suffix union.** Matches Full Prefill on GSM8K/MMLU/HumanEval (`>80%` analytical reuse), **but TTFT still grows with agent depth (`40.6 -> 104.8 ms` on Agent 2–5, `2.6x` growth / `4.71x` speedup)** unlike RebaseKV's flat overlap (`45–46 ms`, `2.94x`). **Blocked on GDN hybrids (`can_shift=false`)** because it stores pre-RoPE KV and re-applies RoPE at new positions; transferable only to pure-attention/MLA (`KPF-62`, `DS41F`) as an offline layer-range + value-cosine selector prior. |
| `intake-3274` | [`github.com/YingshengGeng/RelayCaching`](https://github.com/YingshengGeng/RelayCaching) @ `6b0e9d37` | `intake-3243` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **MIT-licensed pure PyTorch `2.6.0` + HF `transformers==4.52.4` fork of `FastMAS/KVCOMM` — ZERO vLLM/SGLang or C++/CUDA/HIP kernels.** Code audit exposes three material caveats: (1) stores pre-RoPE KV via `-prefix_token_length` and re-rotates per segment (blocked on GDN hybrids); (2) pre-allocates contiguous `max_length=8192` buffers and spawns a secondary `score_stream` running dense `einsum` attention every decode step (anti-pattern on MI210 64 GiB HBM2e & Zen 5); (3) truncates downstream influence candidates to `cand_k=256` and stubs `record_deep_layer_similarity` as a no-op. |
| `intake-3275` | [`github.com/pku-lemonade/TokenCake`](https://github.com/pku-lemonade/TokenCake) @ `1901ebf3` | `intake-3261` | `dive-verified` (6/6 anchors) | `FULL` | `adopt_patterns` | **Apache-2.0 ongoing migration onto vLLM v0.22.0 (`vllm/tokencake/`).** Implements event-driven tool-stall offload (`/v1/tokencake/events`, `first_fit`, `margin >= max(0.05, 2*transfer_time)`, `CPUOffloadingManager._free_list`) and `[0.05, 0.30]` critical-path DAG reservations, but **defers predictive prefetching** (demand-triggered H2D restore) and explicitly fences off Mamba/hybrid groups (`FullAttentionSpec` only + `not need_mamba_block_aligned_split`). **Directly bridges to `C27-r3` `slot.prompt_save(*prompt_cache)` (`--cache-ram` 1.13 TB DDR5) + `KPF-RS-1` without any RoPE shift**, curing `--cache-idle-slots` synchronous D2H churn on MI210 (`24 GB/s` PCIe). |
| `intake-3276` | [`github.com/FastMAS/KVCOMM`](https://github.com/FastMAS/KVCOMM) @ `48ca0b37` | `intake-3261` | `dive-verified` (6/6 anchors) | `FULL` | `reference_only` | **Companion repo to `intake-352` (`arXiv:2510.12872`): NO `LICENSE` file in root, pure PyTorch `2.1.0` + HF `transformers==4.50.2` (`DynamicCache`), zero serving-engine integration.** Materializes 6 stacked tensors per placeholder anchor (`max_anchor_num=20`), runs all-layer $L_2$ entropy gating (`predict_as_anchor`), rotates keys via `apply_rotary_pos_emb`, and benchmarks `7.8x` TTFT on synthetic random `"Δ"`/`"Ω"` symbol prompts (`--kv-threshold 1.0`). **Inapplicable to GDN hybrids (`can_shift=false`), vulnerable to `q8_0`/`q4_0` KV quantization noise, and superseded on `KPF-62` by RelayCaching.** |

---

## 1. Cross-Cutting Architectural Synthesis: Position-Shifted Multi-Agent Reuse vs. Position-Preserving Tool-Stall Offload

Across all four Wave-3 artifacts and Wave-2's `RebaseKV` (`intake-3259`) / `TokenDance` (`intake-3260`) / `TokenCake` paper (`intake-3261`), a hard structural divide separates **inter-agent text splicing** from **intra-agent lifecycle offload** on EPYC's `C27-r3` (`dc7f6eb49`) stack:

| Mechanism | Method / Source | Requires RoPE Shift (`get_can_shift()`)? | EPYC GDN Hybrids (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Q38FN`) | EPYC Pure-Attn / MLA (`DS41F`, `Qwen3-VL-30B-A3B` / `KPF-62`) | MI210 (`64 GiB` HBM2e, `24 GB/s` PCIe) Fit | Zen 5 (`1.13 TB` DDR5-5600, `539 GB/s`) Fit |
|---|---|---|---|---|---|---|
| **Decode→Prefill U-Curve Sparse Rectification** | RelayCaching (`intake-3273` / `intake-3274`) | **YES** (`offset=-prefix_token_length` then `+start`) | **BLOCKED** (`can_shift=false` at `llama-memory-recurrent.cpp:832`) | **TRANSFERABLE (Pattern)**: middle-layer `[L_start, L_end]` + value cosine `L_det` prior in `KPF-62` selector | High HBM pressure if caching `L_start` hidden states + `max_length=8192` buffers; avoid `score_stream` dense `einsum` | Sequential compute on shared DDR5-5600 BW still grows `2.6x` with depth unless isolated to 24T quarter |
| **Anchor-Pool Online Offset Blending** | KVCOMM (`intake-352` / `intake-3276`) | **YES** (`apply_rotary_pos_emb`) | **BLOCKED** (`can_shift=false`) | **DECLINED**: 6 tensors × 20 anchors/placeholder floods memory; `|offset|<0.1` lost in `q8_0`/`q4_0` KV quant | Prohibitive PCIe H2D/D2H (`24 GB/s`) & pinned CPU RAM bloat | All-layer `torch.stack` $L_2$ scans waste DDR5 BW; `70%` reuse ceiling |
| **Two-Stream Speculative Overlap + RoPE Rebase** | RebaseKV (`intake-3243` / `intake-3259`) | **YES** (`assemble_bootstrap` RoPE delta) | **BLOCKED** (`can_shift=false`); `EXACT_AGENTS` bypass transfers cleanly | **LIMITED**: `C27-r3` `ggml-hip` lacks `hipStreamCreateWithPriority` (`1.50x` vs `2.95x`); `--prefill-budget-decoding` already bounds TTFT | Doubles HBM KV footprint during parallel prefill+decode | Contends on shared L3/DDR5-5600 channels (`117.8–539.3 GB/s`) |
| **Tool-Stall Lifecycle Offload + DAG Reservation** | TokenCake (`intake-3261` / `intake-3275`) | **NO** (appends to same prefix; exact `llama_state_seq_get_data_ext`) | **COMPATIBLE (with `KPF-RS-1`)**: exact attention+GDN snapshot via `prompt_save` into `--cache-ram` | **COMPATIBLE**: native `server_prompt_cache` + `prefix_history.py` | **STRONG WIN**: prevents idle-slot HBM lockup (`64 GiB`) and `--cache-idle-slots` synchronous PCIe churn (`24 GB/s`) | **STRONG WIN**: exploits `1.13 TB` DDR5-5600 (`--cache-ram`) as high-capacity L2 stall buffer |

---

## 2. `intake-3273` — RelayCaching Paper (`arXiv:2603.13289v1`) Audit

- **Primary Source**: [`https://arxiv.org/abs/2603.13289v1`](https://arxiv.org/abs/2603.13289v1) (`266 KB` HTML; Yingsheng Geng, Yuchong Gao, Weihong Wu, Guyue Liu, Jiang Liu; Feb 28, 2026)
- **Expanded From**: `intake-3243` (RebaseKV paper, which cited and benchmarked RelayCaching in Appendix D)

### 2.1 Exact Decoding-KV-Cache-Sharing Mechanism & Equations

1. **Three Empirical Findings (§3.1–§3.3, 2WikiMQA, Mistral-7B-Instruct-v0.3, BF16, greedy)**:
   - **Macro-level alignment (§3.1, Fig. 2)**: Decoding KV caches produced under a different upstream prefix retain high cosine similarity with full-prefill KV caches. Keys align closely in both direction and norm, whereas **value cosine similarity** is the lowest metric and primary deviation signal. Conversely, independently encoded KV caches (without prefix) exhibit large **value-norm deviations**, disqualifying pure pre-computed schemes.
   - **U-shaped layer-wise profile (§3.2, Fig. 3)**: Value cosine similarity $s_\ell$ starts high in shallow layers, drops to a minimum $\ell_{\min}$ in middle layers, and partially recovers in deep layers. Oracle substitution confirms that substituting middle layers gives the steepest downstream recovery, with diminishing returns at shallow and deep extremes.
   - **Sparse, inter-layer-correlated token deviations (§3.3, Fig. 4, Appendix A Fig. 9–10)**: Only a small subset of tokens (boundary/prefix-sensitive + content-sensitive tokens) exhibits large value cosine deviation $d_{j,\ell} = 1 - \frac{1}{H}\sum_h \cos(\mathbf{v}^{\text{reuse}}_{h,j,\ell}, \mathbf{v}^{\text{full}}_{h,j,\ell})$, and adjacent-layer Spearman rank correlation $\rho_\ell$ stabilizes rapidly ($> 0.9$ across `Mistral-7B`, `Llama-3.1-8B`, `Qwen2.5-Coder-7B`, `DeepSeek-R1-Distill-Qwen-32B`, `Qwen3-30B-A3B`, and `Qwen3-0.6B`).

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2603.13289v1", section: "Section 3.1 & Section 3.2", sha256: "stored_raw_anchor"}
```text
Notably, keys in Decoding KV align closely with full-prefill keys in both direction and magnitude, whereas values show directional perturbations while largely preserving their magnitudes. In contrast, Independent KV exhibits a distinct pattern: value norms deviate substantially from full-prefill counterparts, indicating that pre-computation schemes relying on independently encoded KV caches are incompatible with decode-to-prefill KV reuse .
...
Figure 3(a) reveals a characteristic U-shaped profile in value cosine similarity: high in shallow layers, dropping to a minimum in middle layers, and partially recovering in deeper layers.
```

2. **Two-Component Architecture (§4.1–§4.3, Fig. 5, Table 4–5)**:
   - **Offline Layer-Range Profiler (§4.2)**: Calibrated once on `2WikiMQA` (`200` samples, $\tau_{\text{low}}=0.99$, $T=5$, $\lambda=2.0$, $N_{\min}=3$, $C=2$):
     - Sets $L_{\text{start}}$ as the deepest shallow layer with $s_\ell \ge \tau_{\text{st}}$ (layers $[0, L_{\text{start}})$ skip recomputation entirely by loading cached hidden states $\mathbf{h}^{(L_{\text{start}})}$ saved during upstream decoding).
     - Sets $L_{\text{end}}$ via a forward scan from $\ell_{\min}$ where $C$ consecutive layers satisfy $s_\ell \ge \mu_{\text{last}} - \lambda \sigma_{\text{last}}$ and $|s_\ell - s_{\ell-1}| < \lambda \sigma_{\text{last}}$ (e.g., `[1, 18]` for `Llama-3.1-8B`, `[3, 22]` for `Qwen2.5-Coder-7B`, `[2, 19]` for `Qwen3-0.6B`).
     - Sets detection layer $L_{\text{det}} = \ell^* + 1$ (`3`, `4`, `3` respectively) where the second-order Spearman correlation difference $\alpha_\ell = \rho_\ell - 2\rho_{\ell-1} + \rho_{\ell-2}$ crosses from positive to negative.
   - **Stage-(i-1) Capture + Stage-i RoPE & Dual-Criterion Token Selector (§4.1, §4.3)**:
     - Stage $i-1$ decoding saves **pre-RoPE KV caches**, hidden states at $L_{\text{start}}$, and cumulative attention influence $s_{\text{inf}}(j) = \sum_{t,\ell,h} \alpha_{t,\ell,h,j}$.
     - Stage $i$ prefilling **re-applies RoPE** to shift reused KV caches to their new absolute positions, fully recomputes $[L_{\text{start}}, L_{\text{det}})$ from $\mathbf{h}^{(L_{\text{start}})}$, selects $\mathbf{I}_{\text{final}} = \mathbf{I}_{\text{dev}} \cup \mathbf{I}_{\text{inf-score}} \cup \mathbf{I}_{\text{inf-suffix}}$ at $L_{\text{det}}$ ($\tau_{\text{dev}}=1.5$, $\tau_{\text{inf}}=1.45$, $L_{\text{suf}}=10$; note §5.1 swaps symbols $\tau_{\text{diff}}=1.5, \tau_{\text{down}}=1.45$), and runs sparse rectification across $[L_{\text{det}}, L_{\text{end}}]$, leaving $(L_{\text{end}}, L-1]$ untouched.

> SOURCE-QUARANTINE: {url: "https://arxiv.org/html/2603.13289v1", section: "Section 4.1 & Appendix C", sha256: "stored_raw_anchor"}
```text
(2) During stage- ( i − 1 ) (i{-}1) decoding, the cache manager stores pre-RoPE KV caches, saves hidden states at L start L_{\text{start}} , and accumulates influence scores s inf ​ ( j ) s_{\text{inf}}(j) . (3) At stage- i i prefilling, RelayCaching re-applies RoPE to align reused KV caches to new positions, performs token selection at L det L_{\text{det}} via combined deviation- and influence-based criteria, and finally applies sparse rectification on selected tokens within [ L start , L end ] [L_{\text{start}},L_{\text{end}}] .
...
Our current framework focuses on homogeneous multi-agent systems where all agents share identical model architectures. In heterogeneous settings—where agents may use different model families or sizes—direct KV cache transfer becomes infeasible due to mismatched hidden dimensions and attention head configurations.
```

### 2.2 Main Benchmarks & Flat `2.94x` (RebaseKV) vs. Growing Handoff Overhead

1. **Accuracy & Reuse (§5.2, Table 1, Fig. 6, H20 96 GB, BF16)**:
   - On `Llama-3.1-8B-Instruct` (GSM8K `84.84 / 85.50 / 85.17%` vs Full Prefill `85.97 / 84.69 / 84.69%`; MMLU `69.28 / 71.90 / 67.97%` vs `71.24 / 73.20 / 66.67%`) and `Qwen2.5-Coder-7B-Instruct` (HumanEval `82.61 / 85.09 / 87.58%` matching Full Prefill), RelayCaching maintains **`>80%` analytical KV reuse**, outperforming `CacheBlend` (`74.73–77.56%` GSM8K using $L_2$ value-norm detection), `EPIC` (`58.42–66.46%` GSM8K), and `KVCOMM` (whose reuse rate degrades `88% -> 70%` on GSM8K as agent count grows from 2 to 4).
   - Ablation (Table 3, 2-agent GSM8K): Layer-range alone gives `85.90%` acc at `46.88%` reuse; adding $\mathbf{I}_{\text{dev}}$ lifts reuse to `90.37%` but drops acc to `79.68%`; adding $\mathbf{I}_{\text{inf-score}}$ recovers `81.65%` (`85.84%` reuse); adding $L_{\text{suf}}=10$ restores **`84.84%`** (`85.35%` reuse).

2. **Why RelayCaching Still Grows With Depth vs. RebaseKV's Flat `2.94x` (§5.3 Table 2, Fig. 8)**:
   - On AIME24 (`Qwen3-0.6B`, 512 prefix + 2,048 output/agent), RelayCaching TTFT increases sequentially from **`40.6 ms`** (Agent 2, `2.10x`) $\to$ `57.0 ms` (`3.16x`) $\to$ `73.2 ms` (`4.39x`) $\to$ **`104.8 ms`** (Agent 5, **`4.71x`** vs Full Prefill `85.2 -> 493.9 ms`) — a **`2.6x` growth** across Agents 2–5 (and `0.42 s` vs `3.89 s` / `9.2x` at 12,288 cumulative tokens in Fig. 8).
   - Why? Unlike `RebaseKV` (`D_fixed_exact4_prio`, `intake-3259`), which hides background exact prefill behind a concurrent speculative draft stream to hold downstream TTFT **flat at `45–46 ms` (`2.94x`)**, RelayCaching executes **synchronously** on the critical path: every new agent must still recompute (a) all `BLANK` tokens (system prompt, templates, user question, inter-agent wrappers) across all layers, (b) all `RELAY` tokens across $[L_{\text{start}}, L_{\text{det}})$ (`1.6 -> 7.9 ms` on `0.6B`), and (c) $\mathbf{I}_{\text{final}}$ + index selection (`0.5 -> 0.8 ms`) across $[L_{\text{det}}, L_{\text{end}}]$.

### 2.3 Dual-Hardware (`MI210` + `Zen 5`) & `RTG-58` Evaluation

- **GDN Hybrid Hard Blocker (`can_shift=false`)**: Both `llama_memory_recurrent::get_can_shift()` ([`llama-memory-recurrent.cpp:832-838`](file:///mnt/raid0/llm/tmp/c27r3-src-20261201/src/llama-memory-recurrent.cpp#L832-L838)) and `llama_memory_hybrid::get_can_shift()` ([`llama-memory-hybrid.cpp:136-139`](file:///mnt/raid0/llm/tmp/c27r3-src-20261201/src/llama-memory-hybrid.cpp#L136-L139)) return **`false`**. Storing pre-RoPE KV and re-applying RoPE at shifted offsets leaves recurrent Gated-DeltaNet state tensors misaligned with the preceding context. RelayCaching is therefore **blocked on EPYC's GDN hybrids** (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Q38FN`).
- **Transferable Prior for Pure-Attention / MLA (`KPF-62`, `DS41F`)**: For pure-attention `Qwen3-VL-30B-A3B` and MLA `DS41F` under `KPF-62` (`kv-cache-program.md:294-297`), RelayCaching's two empirical findings transfer cleanly: (1) **value cosine deviation** ($1 - \cos(\mathbf{v}^{\text{reuse}}, \mathbf{v}^{\text{full}})$) outperforms CacheBlend's value-$L_2$ norm (`84.8–85.5%` vs `74.7–77.6%` on GSM8K), and (2) **restricting selective recomputation to the profiled middle-layer band `[L_start, L_end]`** cuts per-token recompute cost roughly in half without accuracy loss.
- **Dual-HW Limits**: On **MI210 (`64 GiB` HBM2e, `24 GB/s` PCIe)**, caching `L_start` hidden states across multi-agent turns adds `[seq_len, hidden_dim]` activation memory alongside KV cache; on **Zen 5 (`E22` DDR5-5600)**, `L_start` hidden states (`4096–5120` dim $\times 2$ B) equal `8–10 KB/tok` (comparable to or larger than GQA KV!), making hidden-state relay expensive to stream over DDR5/PCIe unless `L_start` is very small (`1–3`) and confined to a 24T NUMA quarter.

---

## 3. `intake-3274` — `YingshengGeng/RelayCaching` Code Audit

- **Repository**: [`https://github.com/YingshengGeng/RelayCaching`](https://github.com/YingshengGeng/RelayCaching)  
- **Pinned HEAD SHA**: `6b0e9d37b74d89cfb0fbad276790150a0d9c0b49`  
- **License / Dependencies**: MIT (`LICENSE`); `requirements.txt` pins `torch==2.6.0`, `transformers==4.52.4`. **Zero vLLM, zero SGLang, and zero C++/CUDA/HIP kernels exist.**

### 3.1 Code Structure & Exact KV / RoPE / Rectification Operations

1. **Built directly atop `FastMAS/KVCOMM` (`GPTSwarm` scaffold)**:
   - `RelayCaching/llm/anchor_engine.py` is a direct evolution of `KVCOMM/llm/kvcomm_engine.py`, retaining KVCOMM's `offset_kv_cache_pair`, `predict_as_anchor`, `set_anchor`, and `update_anchor` while adding `update_kv_cache_segment_relay` (`:1471-1505`) and `fetch_hidden_from_shared_cache` (`:1409-1449`).
   - `RelayCaching/utils/fixed_{llama,mistral,qwen2,qwen3}_hijack.py` monkey-patch HuggingFace `ForCausalLM.prepare_inputs_for_generation`, `Model.forward`, `_update_causal_mask`, `_prepare_4d_causal_attention_mask_with_cache_position`, and `Attention.forward` (forcing `ALL_ATTENTION_FUNCTIONS["sdpa"]`, `fixed_qwen3_hijack.py:85-95`).

2. **Exact Pre-RoPE Capture & Downstream Re-Rotation**:
   - In `RelayCaching/llm/gpt_chat.py:1840-1843`, right after stage $i-1$ decoding finishes, `response_kv_cache` is rotated back to relative position zero via `self.anchor_engine.apply_rotary_pos_emb(response_kv_cache, offset=-prefix_token_length)`.
   - In `RelayCaching/llm/anchor_engine.py:1463-1469`, `_rotate_ph_caches` re-applies positive RoPE `offset = start - drop_num + offset_before` to shift the upstream keys to their new downstream prompt coordinates.

3. **Hidden-State Scatter, Early-Drop, & Pre-Allocated Buffers (`relay_utils.py`)**:
   - `RelayCache.__init__` (`:310-320`) pre-allocates contiguous `(batch_size, num_heads, max_length=8192, head_dim)` `key_cache`/`value_cache` tensors filled with `-1` per request (doubling capacity on overflow via `_expand_cache`, `:557-582`).
   - `fixed_Qwen3Model_forward` (`:152-172`) embeds **only non-relay tokens** at layer 0 when `reusable_hidden_states` is present, `load_hidden_states` (`:584-760`) scatters cached `L_start` hidden states into a pre-allocated merge buffer, `relay_select` (`:1201-1278`) triggers `_fused_deviation_select` (`1 - F.cosine_similarity(...) > mean * tau_dev` in `O(N)` without sort/topk, `:69-126`) at `det_layer`, `pre_drop_process` (`:774-816`) drops unselected relay tokens before `L_det + 1`, and `post_drop_process` (`:818-848`) drops all relay tokens after `L_end`.

### 3.2 Critical Implementation Audit Findings (Open-Source vs. Paper)

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/YingshengGeng/RelayCaching/6b0e9d37b74d89cfb0fbad276790150a0d9c0b49/RelayCaching/utils/relay_utils.py", lines: "955-960", sha256: "stored_raw_anchor"}
```text
            # Perform the actual computation
            attn_probs = self._compute_influence_scores(query_states, key_states_slice)
            scores_to_add = attn_probs.sum(dim=(0, 1, 2))
            self.downstream_influence_scores[:target_end_idx].add_(scores_to_add)
```

Four critical implementation realities govern clean-room transferability:
1. **Dense `einsum` Influence Recomputation on `score_stream` (`relay_utils.py:363, 916-988`)**: Because SDPA does not return attention weights, `update_decode` launches a secondary `torch.cuda.Stream()` at **every decode step across every layer** to compute `torch.einsum('bhqd,bhkd->bhqk', query_states, key_states_expanded) * scale` + `F.softmax` over the decoded slice (`slice_start:slice_end`). On MI210 (`gfx90a`, no stream-priority support in `C27-r3` `ggml-cuda`), this re-materializes explicit $O(L_{\text{gen}})$ attention probabilities every step, hurting decode bandwidth; on `llama.cpp`, influence would instead have to be approximated cheaply (e.g., last-layer or top-head attention summary, or dropped in favor of `L_suf` + `tau_dev`).
2. **Truncated Influence Candidates (`cand_k = 256`, `gpt_chat.py:1808-1827`)**: Code comments explicitly note that an earlier version dropped tensor outputs (`"downstream saw [] => down contribution always 0"`), and the fix truncates ranked influence indices to `cand_k = 256` per response.
3. **Analytical Reuse-Rate Definition (`metrics.py:102-106`)**: `compute_reuse_rate_cost` computes `1 - ((2.0 / L) + ((ed - st - 2) / L) * (recompute_tokens / ph_tokens))` over `RELAY` placeholder tokens only — excluding `BLANK` tokens (system prompt, agent wrappers, user query) and excluding `L_start` hidden-state memory/PCIe cost.
4. **Similarity Stats Disabled (`relay_utils.py:478`)**: `record_deep_layer_similarity` is stubbed (`"Disabled (no-op) in the open-source release"`).

---

## 4. `intake-3275` — `pku-lemonade/TokenCake` Code Audit (`vLLM v0.22.0` vs. Paper & `C27-r3`)

- **Repository**: [`https://github.com/pku-lemonade/TokenCake`](https://github.com/pku-lemonade/TokenCake)  
- **Pinned HEAD SHA**: `1901ebf31fdf63590148e61d5c2f65e9fb7ec010`  
- **License**: Apache-2.0 (`LICENSE`, upstream vLLM)

### 4.1 Repo Reality vs. EuroSys '27 Paper (`intake-3261`)

Inspection of `README.md` (`:15-63`) and `vllm/tokencake/` reveals an essential provenance/implementation delta versus the arXiv paper (`2510.18586v5`):
- **Ongoing Migration to vLLM v0.22.0**: While the paper evaluated a v0.8.6 prototype with predictive CPU→GPU pre-upload (`B_upload`) and a custom recycled host block pool, the public repo is migrated onto **vLLM v0.22.0** and **explicitly defers predictive prefetching**:

> SOURCE-QUARANTINE: {url: "https://raw.githubusercontent.com/pku-lemonade/TokenCake/1901ebf31fdf63590148e61d5c2f65e9fb7ec010/README.md", lines: "15-21", sha256: "stored_raw_anchor"}
```text
The paper describes predictive uploading to hide transfer latency. The current implementation uses vLLM v0.22.0 and performs event-driven preservation with demand-triggered CPU-to-GPU recovery; predictive prefetching and further policy tuning remain ongoing work.
...
This repository contains an ongoing migration of the implementation and experiments to **vLLM v0.22.0**. The paper experiments and the current migration use different runtimes and workloads.
```

- **Dev Benchmarks on vLLM v0.22.0 (`README.md:25-63`, `Qwen2.5-14B-Instruct` BF16, A800-80GB, `gpu_mem_utilization=0.5`, 100 GiB CPU KV)**:
  - *Static 24-DAG workload (`648` calls, `QPS 0.05–1.00`)*: E2E latency drops **`22.71%–34.22%`** (`960.44 s -> 631.77 s` at `1.0 QPS`), P95 drops `34.94%` (`929.12 -> 604.50 s`), first-pass prefill drops `70.97%`, preemptions drop `41 -> 0` (vs `58` preemptions for `offload`-only without spatial scheduling!).
  - *Real 20-task SWE-bench Verified (`mini-swe-agent 2.4.6`)*: Output throughput improves **`+27.6%`** (`46.27 -> 59.02 tok/s/GPU`), mean TPOT drops **`-29.3%`** (`51.73 -> 36.55 ms`), preemptions drop `11 -> 0`, **yet input-cache reuse only moved `9.97% -> 10.39%`** (`123,472` tokens recovered from CPU KV) — proving that **spatial scheduling + preemption elimination** drove most of the SWE-bench gain, not CPU KV offload alone!

### 4.2 Exact Temporal Offload, Recycled Pool, & Spatial Reservation Code

1. **Temporal Opportunistic Gate (`offload_policy.py:44-322`, `offloading.py:268-407`)**:
   - `waiting_pressure()` scans waiting requests using `temporal_selection = "first_fit"` (`config.py:39`) to compute `fit_demand` bounded by available blocks, `uncommitted_blocks`, and `token_budget`.
   - `_preservation_limit()` (`offloading.py:292-306`) bounds offloaded blocks so `remaining - transfer >= max(0.05, 2 * transfer)` (2x transfer safety margin + `0.05 s` floor against the paper's `s=0.25` `+8.3%` regression cliff!).
   - `evaluate_benefit()` (`offload_policy.py:249-322`) gates preservation on `duration - transfer_time >= max(0.05, 2 * transfer_time)`, `pressure.usage >= min_gpu_usage (0.60)` (or emergency `>= 0.85` with `margin >= max(4 * transfer_time, 5.0)`), `cpu_available >= cpu_needed`, `benefit.score >= 1.0`, and churn penalties (`1.5` within 4 steps + recent-store pressure).
   - `LifecycleRegistry` (`lifecycle.py:154-247`) predicts duration via `0.5 * (estimate + history)` (`ewma_alpha=0.5`), retains CPU blocks via `CPUOffloadingManager.retain(keys)`, and releases retention at `release_deadline = started_at + predicted_duration - max(0.10, 1.25 * h2d_seconds)` or `POST /v1/tokencake/events` (`stall_finished`).

2. **Recycled Host Block Pool (`vllm/v1/kv_offload/cpu/manager.py:66-146`)**:
   - Uses vLLM v0.22.0's `CPUOffloadingManager._free_list` stack (`_allocate_blocks` / `_free_block`) with pluggable `LRU` / `ARC` eviction and `ref_cnt`-protected `retain`/`release`.

3. **Spatial DAG Critical-Path Reservation (`scheduling.py:115-325, 533-574`)**:
   - `SchedulingController` adjusts `reserve_ratio` by `±0.05` across `[gpu_usage_low=0.40, gpu_usage_high=0.75]` clamped to **`[0.05, 0.30]`** every `_ADJUSTMENT_WINDOW=500` steps (`config.py:41-52`), partitioning reserved blocks across the top `critical_ratio=0.75` agent types (`partition_capacity`) with `inherit_join_priority=True` and work-conserving idle borrowing (`priority_borrow_score_margin=500`).

4. **Exact GDN/Mamba Guards in TokenCake Code**:
   - `offloading.py:89-93`: `self._shareable_groups = {index for index, group in enumerate(...) if type(group.kv_cache_spec) is FullAttentionSpec}`.
   - `offloading.py:211-218`: skips storing non-`FullAttentionSpec` blocks whenever `ref_cnt != 0`.
   - `scheduling.py:158-161`: disables `_cache_capacity_precheck` whenever any group is not `FullAttentionSpec`.
   - `offload_policy.py:66`: disables TokenCake's prefill budget cap when `scheduler.need_mamba_block_aligned_split` is true.

### 4.3 Concrete Integration Hooks with `C27-r3` `llama-server` + `epyc-orchestrator` + `KPF-RS-1`

In `C27-r3` (`/mnt/raid0/llm/tmp/c27r3-src-20261201/tools/server/server-context.cpp`), our stack **already** has the two primitives TokenCake needs, currently uncoordinated:
1. **`server_prompt_cache` (`--cache-ram`, `server-context.cpp:582-625, 1998`)**: `slot.prompt_save(*prompt_cache)` calls `llama_state_seq_get_size_ext` and `llama_state_seq_get_data_ext` to copy **both** attention KV **and** Gated-DeltaNet recurrent state tensors into host RAM (`1.13 TB` DDR5-5600 on Zen 5) with **zero position shifting**.
2. **Synchronous Idle-Slot Churn (`server-context.cpp:3769-3803`)**: When `params_base.cache_idle_slots` is on, every task launch loops over all idle slots and synchronously executes `prompt_save(*prompt_cache)` + `prompt_clear()` on the main server thread — creating indiscriminate D2H PCIe churn on MI210 (`24 GB/s` PCIe Gen4) analogous to TokenCake's `11,339`-offload ablation failure! Conversely, `--no-cache-idle-slots` holds idle slots resident in MI210 `64 GiB` HBM2e (`prefix_history.py:35-44`).
3. **Exact Integration Design (Zero RoPE Shift, GDN-Safe via `KPF-RS-1`)**:
   - **Orchestrator Side (`epyc-orchestrator/src/scheduling/prefix_history.py` + `src/inference/prefix_index.py`)**: Track tool-call lifecycle (`stall_started` / `stall_finished` with EWMA duration per MCP/REPL tool class) and pass `offload_window` / `priority` / `join_group` hints at dispatch. Apply TokenCake's `first_fit` + `margin >= max(0.05, 2 * transfer_time)` gate (computing MI210 `24 GB/s` D2H+H2D time from `state_size` — e.g., `38,960 B/tok` on Qwen3.8-27B Q8_0 from `prefix_history.py:27`, so `16k` tokens = `~623 MB` $\approx 26\text{ ms}$ each way vs `~19 s` prefill at `838 tok/s`!) plus `[0.05, 0.30]` reserved critical-slot protection.
   - **`C27-r3` `llama-server` Side (`server-context.cpp`)**: Replace blind `cache_idle_slots` eager saves with selective/async stall-gated `prompt_save(*prompt_cache)` + refcount-pinned retention in `server_prompt_cache` (preventing LRU eviction of stalled critical agents on `1.13 TB` DDR5), and validate restore byte/hash fidelity under **`KPF-RS-1`** (`kv-cache-program.md:344`) across both attention KV and GDN recurrent state snapshots.

---

## 5. `intake-3276` — `FastMAS/KVCOMM` Code Audit

- **Repository**: [`https://github.com/FastMAS/KVCOMM`](https://github.com/FastMAS/KVCOMM)  
- **Pinned HEAD SHA**: `48ca0b376c7f4fbf1c24042c1709a6fe4148c959`  
- **Companion Paper**: `intake-352` (`arXiv:2510.12872`, Ye et al., NeurIPS 2025)  
- **License / Dependencies**: **NO `LICENSE` file in repository root** (strictly reference/clean-room only); `requirements.txt` pins `torch==2.1.0`, `transformers==4.50.2`.

### 5.1 Anchor-Pool Calibration & Offset Math Audit (`KVCOMM/llm/kvcomm_engine.py`)

1. **6-Tensor Anchor Materialization (`set_anchor` / `_make_anchor`, `:1082-1170`)**:
   - For each `(agent_node_id, placeholder_id)` up to `max_anchor_num=20` (evicting lowest activation count within `window_length=5` via `update_anchor`), `KVCOMM` stores `ph_key_embedding`, `ph_value_embedding`, `ph_key_delta = real - base`, `ph_value_delta`, `pf_key_delta`, and `pf_value_delta` — **6 full-layer tensors** (`torch.stack` across all layers).
2. **All-Layer Entropy Admission (`predict_as_anchor`, `:991-1060`)**:
   - Stacks all-layer value caches (`torch.stack(candidate_kv_cache.value_cache)[..., :k, :]`), computes pairwise $L_2$ distances against stored anchors of length $\ge k$, applies `softmax(-diff)`, and triggers **dense prefill + new anchor creation** if normalized Shannon entropy exceeds `threshold * log2(N_avail)` (`threshold=0.3` default).
3. **RoPE Rotation & Layer `1..L-1` Blending (`offset_kv_cache_pair` + `apply_rotary_pos_emb`, `:868-989, 1190-1213`)**:
   - Shifts placeholder keys to new positions via `apply_rotary_pos_emb`, computes suffix-$L_2$ weights for prefix deltas and global-$L_1$ weights for placeholder deltas, and adds weighted deltas to layers `1..L-1` (leaving layer `0` unshifted).
4. **Benchmark Caveat (`experiments/benchmark_TTFT.py:5-6, 68, 81-83`)**:
   - The headline `7.8x` TTFT speedup (`430 ms -> 55 ms` on H100) uses synthetic random `"Δ"`/`"Ω"` symbol sequences (`_make_random_token_sequence(1000)`) with `IN_LENGTH=512, OUT_LENGTH=512`, and `--kv-threshold 1.0` (effectively forcing reuse regardless of entropy), whereas realistic reasoning tasks (`threshold=0.3`, RelayCaching Table 1 / Fig. 6) see reuse fall from `88% -> 70%`.

### 5.2 GDN-Hybrid vs. Pure-Attention (`DS41` MLA / `Qwen3`) Compatibility

- **GDN Hybrids (`Qwen3.8-27B`, `Qwen3.6-35B-A3B`, `Q38FN`)**: **Strictly incompatible.** `KVCOMMEngine` requires (1) `apply_rotary_pos_emb` position shifts (`can_shift=false`), and (2) uniform `[NL, B, H_kv, L, D]` KV tensors across every layer (`torch.stack` fails or corrupts recurrent GDN state tensors).
- **Pure-Attention / MLA (`DS41F`, `Qwen3`)**: Even on pure-attention models, `KVCOMM` is **superseded by `RelayCaching` (`intake-3273`)** for accuracy/reuse stability and suffers from three hardware bottlenecks on EPYC: (1) `6` tensors $\times 20$ anchors/placeholder floods DDR5/PCIe (`24 GB/s` MI210), (2) `intake-352` already flagged that `~50%` of offsets have `|offset| < 0.1` which is swamped by `q8_0`/`q4_0` KV quantization noise, and (3) zero vLLM/SGLang/llama.cpp support (`README.md:109-110`).

---

## 6. Sweep 4 (Final Wave) Surfaced Sources

All four URLs below were directly observed in our audited Wave-3 sources, verified HTTP 200, and are not yet main entries in `research/intake_index.yaml`:

1. `https://arxiv.org/abs/2411.02820` — **DroidSpeak: KV Cache Sharing for Cross-LLM Communication and Multi-LLM Serving** (Liu et al., 2024; cited in `2603.13289v1` §2.2 & References)
2. `https://arxiv.org/abs/2502.16002` — **KVLink: Accelerating Large Language Models via Efficient KV Cache Reuse** (Yang et al., 2025; cited in `2603.13289v1` §2.2 & References)
3. `https://github.com/yanweiyue/AgentPrune` — **AgentPrune Official Codebase** (Zhang et al., ICLR 2025; cited in `KVCOMM/README.md:128`)
4. `https://github.com/metauto-ai/GPTSwarm` — **GPTSwarm Official Codebase** (Zhuge et al., ICML 2024; base framework for both `KVCOMM` and `RelayCaching`, cited in `KVCOMM/README.md:129`)
