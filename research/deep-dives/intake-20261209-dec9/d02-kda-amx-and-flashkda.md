# d02 — KDA on AMX CPUs (2612.12960) + Kimi Linear + FlashKDA

- **Lane HEAD:** 88a8d96e2bfcee3796ed6a4d0a62b6eb9be6c262 · **Champion audited:** llama.cpp `fdfabc802` (read-only `git show`) · FlashKDA `b8a96a6`
- **Entries:** intake-3761 (05_kda_amx, FULL), intake-3786 (e02_kimi_linear, PARTIAL), intake-3787 (e03_flashkda, FULL + repo)
- **Bottom line:** principles are sound, but our champion already implements 4 of 5 of them. The residual CPU decode headroom is about 0.3% of token time. **Pre-v12 squeeze-in: NO.**

## 1. Per-claim verification

| # | Claim | Verdict | Evidence / correction |
|---|---|---|---|
| 1 | 2.66–3.21× prefill-kernel speedup (2.94× GM), 1K–32K tokens, 64 Xeon 6982P-C cores | Verified, **narrowed** | Sec 5.2. The baseline is the authors' own CPU port of the SGLang v0.5.23 GPU dataflow (C=64 three-stage graph). It is not llama.cpp or an independent CPU-native kernel. Layer gain 1.14–1.28×, TTFT 1.11–1.18×. |
| 2 | 1.17–1.59× decode-kernel speedup (1.33× GM), B=1–16 | Verified, **narrowed** | Sec 5.4. Measured with a per-call cold-cache flush. The decoder layer gains only **1.002–1.012×** because the kernel is 2.26–2.85% of layer time. |
| 3 | 100% output-token parity | Verified | "All evaluated variants achieve 100% output token-ID parity" (Sec 5.1). This is parity of token IDs, not of the numerics. |
| 4 | Head-owned chunk-serial recurrence | Verified | Sec 4.1. C=32, W=8 window (~244 KiB/head), register-resident forward substitution with no A⁻¹. This is the main lever (2.13–2.50×). Most of the gain comes from removing inversion and staging; C=64→32 adds only 0.99–1.07×. |
| 5 | Value-dimension split without sync | Verified | Sec 4.2. Pv=2 (32 KiB of state per worker) adds 1.18–1.29× at B=1, because H=32 < 64 cores. |
| 6 | Barrier-free decode fusing conv + gate + state update + RMSNorm | Verified | Sec 4.3 (FuseRow1). It removes 2 barriers and the 4× duplicated preparation. Fusion alone is worth +15.1 µs (1.14×); register residency is 0.99× (neutral) (App C). |
| 7 | Per-head state resident in private L2 | Verified, **narrowed** | 64 KiB FP32 state against a **2 MiB** Xeon L2 (Zen 5 has 1 MiB). It only matters inside prefill; in decode the state is cold from DRAM/L3 on every step. |
| 8 | NUMA-local pinning | **Overstated** | The setup is just "single OS NUMA node, 64 bound inference cores" (of 120). The paper contributes no NUMA technique. No code is released. |
| 9 | Kimi Linear: channel-wise gate, 3:1 KDA:MLA, d_k=d_v=128, up to 75% KV cut, up to 6× decode at 1M | Verified | The 6× is TPOT at 1M context against full MLA on GPU. It does not transfer to our stack. |
| 10 | FlashKDA: CHUNK=16 keeps the bf16 range; K=V=128 | Verified, **conditional** | The bf16 argument (deep-dive doc :16–19) holds only because KDA clamps the gate at `lower_bound=-5`. Qwen GDN has no such clamp. The doc says "SM80-only MMA", but the README requires SM90+. The repo is forward/prefill only (`fwd_kernel1.cuh:5` `CHUNK = 16`). It is 1.85–2.31× faster than FLA on H20. |

## 2. Champion fdfabc802 CPU/GPU GDN code audit

**Already fused or implemented on CPU (Zen 5 AVX-512):**
- **Head ownership:** the GDN op partitions rows over (head, seq): `ops.cpp:22289` `_one_chunk`, with `iv1 = ir % H`.
- **Value-row split without sync (the KDA §4.2 analogue):** Wave 25 row tile, `ops.cpp:22735-22742`, default ON. It splits a head into 64-row slabs when nth > H·n_seqs (96T on Q38FN H=48 gives 2 halves), with no barriers (`:22777`, `:22839-22859`). Colshard variant: `ops.cpp:23201-23205`. Dispatch: `ops.cpp:24113/24119`.
- **Fused decode state update:** Wave 11 runs a single-pass decay·S, k-dot, delta, rank-1 update and q-readout with NT-stream snapshots. It keeps a 4-row (2 KiB) L1d tile carried across tokens.
- **Gate:** Wave 19A ADD→SOFTPLUS→MUL (`ops.cpp:6714-6716`, `ggml-cpu.c:10815`). CAFE-5 raw gates are folded into the GDN op (`ops.cpp:22155`).
- **Conv:** Wave 13 SSM_CONV→SILU→L2(q)→L2(k) (`ggml-cpu.c:10544`). Wave 20B conv-state scatter (`ops.cpp:6848-6850`, `ggml-cpu.c:10929`). AK-CPU-CONV-STATE-FWD skips GET_ROWS (`ggml-cpu.c:4330`).
- **State I/O:** Wave 20A reads directly from the cache and writes back directly when K=1, saving 216 MiB/tok and 36 barriers/tok (`ggml-cpu.c:4600`, `ops.cpp:22383`).
- **Norm:** Wave 15C / OPT-204 gated RMSNorm: RMS_NORM→MUL→SIGMOID/SILU→MUL (`ggml-cpu.c:10685`, `:7434`).
- **Chunked prefill:** OPT-229 `GGML_CPU_GDN_CHUNK_OPT` (`ops.cpp:23388`) is a chunked WY prefill with forward substitution, per head plus a 16-column value slab. It is default **OFF** and not bit-exact (max_abs ~1e-6).

**Still unfused on CPU:** the per-layer GDN decode still crosses about 3–4 graph-node barriers that a single-region kernel would not need: CONCAT, [conv+L2], GDN, [gated RMSNorm], conv-scatter CPY. The measured cost is ~2.4 µs per node barrier at t48 (`ggml-cpu.c:4143`). So 3 barriers × 2.4 µs × 36 layers ≈ **0.26 ms/token, ≈0.3% of a ~96 ms token**. Prefill is token-serial by default (OPT-229 is off).

**MI210 (gfx90a):**
- `gdn-sublayer.cu:1-16` already runs a single-launch 10-op decode/verify fusion (CONCAT, conv rollback, SSM_CONV+SILU, L2×2, gate, sigmoid β, GDN, RMSNorm+MUL+SILU+MUL), default ON. This is exactly FuseRow1.
- `gated_delta_net.cu:24-41` (C8-6) is a chunk-64 WY prefill with fp32 MFMA `v_mfma_f32_16x16x4f32`. `gdn_ch_scan` has grid (H, n_seqs, S_v/(16·NCT)), which is head-owned plus a value-column split, the same structure as FlashKDA K2. Optional BF16 state via `GGML_CUDA_GDN_STATE_BF16` (`:14`).

**State size against Zen 5 L2:**

| Model | Heads | State/head | Per layer | Per token, all GDN layers |
|---|---|---|---|---|
| Q38FN | H=48 value heads, 36 GDN layers | 128×128×4 B = **64 KiB** (6.25% of a 1 MiB L2) | 3 MiB | **108 MiB** (matches the code comment "108 MiB/tok") |
| Qwen4-35B-A3B (assumed 32 V-heads × 128², 30 GDN layers; geometry not verified from the GGUF) | 32 | 64 KiB | 2 MiB | 60 MiB |

At 48T each core sees 36 × 64 KiB = 2.25 MiB/token, more than the 1 MiB L2, and MoE weights stream through in between. So decode L2 residency across layers or tokens is impossible. Only the within-prefill head-owned window fits (64 KiB state + a ≤244 KiB window < 1 MiB).

## 3. Hardware principles matrix

| Principle | Zen 5 9655 (AVX-512, no AMX, 1 MiB L2, NPS4) | MI210 gfx90a (wave64, 64 KB LDS, MFMA) |
|---|---|---|
| Head-owned chunk-serial prefill | Exists as OPT-229 (default OFF). Without AMX the chunk GEMMs run on AVX-512 FMA, so the gain should come from cutting the S-pass count, not from matrix-engine throughput. | Done (C8-6 scan, head-serial). |
| Value-dim split without sync | Done (Wave 25 row slabs, colshard). | Done (NCT column blocks). |
| Decode vertical fusion | Partial (4 fused islands, ~3 barriers left, ≈0.3% headroom). | Done (gdn_sublayer, 1 launch). |
| Per-head private-L2 residency | Prefill only. Decode is cold by construction (paper: register residency 0.99×). | Not applicable. State is in HBM, each CTA holds a column slab in LDS/registers, and HOIST W15C hides latency. |
| AMX BF16 tiles + VNNI packing | **Not applicable** (no AMX on Zen 5). AVX-512 BF16 dot products exist but are not bit-exact. | MFMA fp32 is already used. A bf16 chunk-16 needs a gate clamp that Qwen GDN lacks. |
| NUMA pinning | Already our practice (NPS4 / CCD pinning). The paper adds nothing here. | Not applicable. |

## 4. Pre-v12 squeeze-in verdict: **NO**

- **Decode:** the paper's own decode layer gain is 1.002–1.012×. On our champion, 3 of the paper's 4 fusion targets are already fused. Ceiling ≈0.26 ms/token ≈ **+0.3% decode tok/s** (48T, np=1, Q38FN; an estimate, not measured). That is below the A/A noise floor, so it cannot clear a gate.
- **Prefill:** OPT-229 is the only material lever. Assuming GDN is 10–25% of prefill and a 1.5–2.5× kernel gain, that gives roughly **+3–15% Zen 5 prefill tok/s**. The GDN share is unmeasured, so this is a wide band. It is not bit-exact, so it needs a KLD gate and a new default flip in `ggml-cpu`.
- **Risk to v12:** high relative to the gain. W40 changed 0 lines in ggml-cpu. Any change here would reopen the champion, require re-ratification and rerun the gates, for ≤0.3% decode gain.
- **MI210:** nothing to add. FuseRow1 and head-serial/value-split are already shipped, and chunk-16 bf16 is unsafe without a gate clamp.
- **Post-v12 alternative:** D02-A1 first (measure OPT-229 with a KLD gate at 1K/4K/16K), then D02-A2 only if GDN is ≥10% of prefill.

## 5. Derived-actionables ledger

| ID | Action | Disposition |
|---|---|---|
| D02-A1 | Measure OPT-229 (`GGML_CPU_GDN_CHUNK_OPT=1`) on Q38FN prefill at 1K/4K/16K, np=1, 48T/96T, with KLD against the A/A floor and a futility look at n/2. | Queue post-v12 |
| D02-A2 | Add a KDA-style value split, a W-chunk L2 window (≤244 KiB) and a C=32/64 sweep to OPT-229. | Post-v12, conditional on A1 |
| D02-A3 | Single-region CPU GDN decode op (mirroring gdn_sublayer). Ceiling ≈0.3%. | Defer; bundle only with another GDN change |
| D02-A4 | Do not port chunk-16 bf16 to MI210 (no gate clamp in Qwen GDN). | Closed, declined |
| D02-A5 | Add a per-channel decay path if a KDA model enters the stack. | Trigger only |

## 6. Dive-surfaced sources

| Source | Recommendation | Reason |
|---|---|---|
| FlashKDA deep-dive doc (in-repo) | Decline | Already read during this dive |
| SGLang v0.5.23 KDA kernels @297e54f | Decline | Only the paper's baseline source |
| llama.cpp @fac3a89 CPU KDA/AMX | Decline | Revisit only if D02-A5 triggers |
| FLA PR #852 | Decline | NVIDIA-only dispatch plumbing |

**Artifact audit: clean.** No llama.cpp or ggml edits, and no git stash/commit/push. The only files written are this report and `/mnt/raid0/llm/tmp/dive-20261209/wave1/d02.json` (14/14 anchors verified as verbatim substrings).
