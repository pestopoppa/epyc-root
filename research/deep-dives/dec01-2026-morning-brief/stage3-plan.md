# Dec 1, 2026 Morning Brief — Stage-3 Audited Action Plan (Pre-Approval)

**Status:** PROPOSED (awaiting operator approval via Stage-3 review gate; **zero writes** to `handoffs/`, `*-index.md`, `progress/`, or `scripts/coordination/`).
**Repo HEADs Read (`lane_head`):** `epyc-root@d5a7bb942`, `epyc-orchestrator@d451cadc9`, `epyc-inference-research@75edfa2f3`, frozen `v10` `ffc1bac82`, champion `C27-r3` `dc7f6eb49`.
**Hardware Targets (Dual-HW Binding):** AMD Instinct MI210 (`gfx90a`, CDNA2, wave64, 64 KiB LDS, 8 MiB L2, 104 CUs, no FP8, 64 GiB HBM2e `1.6 TB/s`, PCIe Gen4 `~24 GB/s`, ROCm 6.2) **AND** AMD EPYC 9655 (`Zen 5`, Era `E22-cpu-membw-ddr5-5600-20261129`, 96C/192T, AVX-512, NPS4, 1.13 TB DDR5-5600 `485.9–539.3 GB/s` 96T / `248.8 GB/s` 48T / `117.8–124.8 GB/s` 24T).
**Reset Directive Compliance (2026-11-29):** `vidya-belief-quarantine` enforced (zero Vidya belief tags or `VB-*-WIRE` tasks); `op-ak-hold` & `autopilot-loop-hold` respected; non-inference orchestrator work placed behind default-`False` switches; all inference work scoped into crisp, bounded keeper smoke slots.

## Subagent Fan-Out Accounting (Tiered Model Routing)

| Tier / Model | Count | Role |
|---|---:|---|
| `flash_lite` | **6** | 4 Stage-1 fetch/dedup/metadata workers (`S1-A..D`) + 2 Per-Claim Second-Reader entailment checkers (`SR-A`, `SR-B`: **317/317 `yes`**, `0` partial, `0` no) |
| `flash` | **8** | Stage-2 Sweeps 1–4 systems/harness/KV/memory/safety deep dives (`S2-1C`, `S2-1D`, `S2-2B`, `S2-2C`, `S2-2D`, `S2-3B`, `S2-3C`, `S2-4B`) |
| `inherit` | **5** | Hard kernel math / ISA / spec-dec / MoE bandwidth dives (`S2-1A`, `S2-1B`, `S2-2A`, `S2-3A`, `S2-4A`) |
| **Total** | **19** | **4 Stage-2 sweeps completed (Wave Cap 4 closed); 56 new entries (`intake-3229`..`intake-3284`) + 5 existing updates (`intake-1400`, `2753`, `3037`, `3057`, `352`); 317/317 new + 11 updated = 328 verified raw anchors (`validate_intake.sh` exit 0, 0 errors)** |

## Work Packets, Monitors & Closures (Priority Order)

| Packet | Task or Posture | Owner | Class / Posture |
|---|---|---|---|
| P1 | **FA-MMA-DEQ-D512-1** — Implement zero-extra-LDS nstages==0 Q8_0/Q4_0 KV loader in C27-r3 fattn-mma-f16.cuh (D=512 & D=576/512 MLA) and fix 2 residual kv_rows guards | `handoffs/active/rocm-kernel-authoring.md` | `[inference]` |
| P2 | **CPU-SUMROWS-MT-AVX512-1** — Fix live single-threaded ggml_compute_forward_sum_rows_f32 (ops.cpp:1579 idling 95/96 Zen 5 cores) with thread partitioning + 16-row AVX-512 batching | `handoffs/active/cpu-decode-roofline-program.md` | `[inference]` |
| P3 | **SHORTROW-HIP-WAVE64-1** — Fix C27-r3 sumrows.cu:19-47 bypass & 32-bit reduce_rows indexing and port PR #33187 one-thread-per-row + fastdiv sweeping wave64 ncols<=8 vs <=16 on MI210 | `handoffs/active/autokernel-loop.md` | `[inference]` |
| P4 | **HIP-DISASM-WAITCNT-AUDIT-1** — Extend C24-HIP-STATIC-SPILL-GATE (check_hip_kernel_resources.py @ f465e0aa) with opt-in read-only --disasm-audit for gfx90a s_waitcnt/AGPR/VGPR + Zen 5 llvm-mca companion | `handoffs/active/rocm-kernel-authoring.md` | `[non-inference]` |
| P5 | **INK2-INLINE-BIAS-COMPACT-1** — Inline Inkling-2 relative bias inside FA (-48 launches, -1.54 GiB/verify) and fuse gate+up+SITU+Q8_1 into c27r3-mmid-compact + Zen 5 #35g IQ4_XS/Q4_K/Q8_0 | `handoffs/active/rocm-kernel-authoring.md` | `[inference]` |
| P6 | **DF2-SINGLE-SYNC-RING-1** — Collapse speculative.cpp:1700-2025 2-3 host-GPU syncs into single-sync HIP pipelining, assert SWA ring_cap>=n_swa+block_size, and add O(K) lossless SpecFit depth stopper on hybrid DS41+DSpark | `handoffs/active/speculative-decoding.md` | `[inference]` |
| P7 | **AKX-QD-NICHE-ARCHIVE-1** — Implement per-niche MAP-Elites kernel archive with bit-exact/KLD admission, >=3 interleaved A/B rounds (>max(1%,2x spread)), and clean-room cluster-collapsed NonWinnerHoldout | `handoffs/active/autokernel-akx-program.md` | `[non-inference]` |
| P8 | **KVQ-CAUSAL-LEAK-GATE-1** — Add 3-test KV-quant causality leakage gate (coprime suffix-V intervention, prefix-vs-full flip/KL, MatX parallel-vs-AR NLL gap) to INF-80 KLD suite | `handoffs/active/quantization-and-low-bit.md` | `[non-inference]` |
| P9 | **MOE-CACHE-KEEP-ELDR-1** — Prototype zero-KLD KEEP linear predictor (r_p T) + ELDR block-granular int8 counts + h3-ncnn lifetime budget estimator on llama-moe-cache MCT1 traces | `handoffs/active/deepseek-v41-flash-evaluation.md` | `[non-inference]` |
| P10 | **KPF-TOKENCAKE-OFFLOAD-1** — Replay GDN-safe TokenCake tool-stall DDR5 offload (replacing blind cache_idle_slots D2H churn) and add RebaseKV EXACT_AGENTS format-fixer bypass + logit-margin monitor for A3B-PRESERVATION | `handoffs/active/kv-cache-program.md` | `[non-inference]` |
| P11 | **HARNESS-ADAPTER-MERGE-EVAL-1** — Offline BF16-merge Qwen3.8-27B super-adapter (:8083 thinking-med) & opencode-adapted (:8080 thinking-off) -> Q8_0 (never runtime --lora), run qualified-task OpenCode A/B & re-measure DFlash2 acceptance | `handoffs/active/harness-program.md` | `[inference]` |
| P12 | **HARNESS-ATIF-SAFE-CRC-1** — Port MIT atif-scan (126 stdlib tamper/code detectors) + safeagents dual raw/decoded selfprotect & offline TRACE CRC calibration for tool_picker.py behind default-False flags | `handoffs/active/harness-program.md` | `[non-inference]` |
| P13 | **EV-THINKLEAK-PARSER-GUARD-1** — Fix confirmed live stray-</think> & unclosed-<think> parser bug in debug_scorer.py:388-389,741 and wire think-leakage MARKERS + frac_think_close_no_open telemetry lints | `handoffs/active/eval-tower-program.md` | `[non-inference]` |
| P14 | **MEM-DSWAP-BIAS-AUDIT-1** — Adopt MemT eval_v2.py dswap/dzero (warn_mode_bias) specificity check in MemRL evals and run bounded HIP/CPU build + zero-state vs swapped-state recall audit on memt.gguf | `handoffs/active/memory-program.md` | `[non-inference]` |
| P15 | **PM-WORKTREE-DISK-RECLAIM-1** — Reclaim 100-140 GiB on 94%-full /dev/md127 (ext4) by dry-run auditing and removing the 79/131 already-merged /workspace worktrees and orphaned build* trees (git-coworktree saves 0 B on ext4) | `handoffs/active/coordination-and-churn-pipeline.md` | `[non-inference]` |
| M1 | Monitor: LoopRes + AttnRes clean-room GGML_OP_LOOPRES_MIX_NORM (gated on INF-50 LOOPED-QWEN38-K0-SMOKE GO or GDN/MoE LoopRes checkpoint) | `handoffs/active/speculative-decoding.md` | `monitor` (no checkbox) |
| M2 | Monitor: ExFold clean-room zero-leakage prefill/np16-CPU folding (gated on clean calibration passing P-KLD-1 + QUANT-LOOPCHK-1) | `handoffs/active/deepseek-v41-flash-evaluation.md` | `monitor` (no checkbox) |
| M3 | Monitor: METRO activated-expert EP routing & ELDR multi-replica router (gated on 2nd GPU arrival or R>1.0x NPS4 EP=4) | `handoffs/active/numa-placement-and-contention.md` | `monitor` (no checkbox) |
| M4 | Monitor: OasisKV sparse lookahead KV prefetch & TokenDance/RelayCaching pure-attention cross-agent KV sharing (gated on pure-attention HBM saturation or multi-agent KPF-62 bottleneck) | `handoffs/active/kv-cache-program.md` | `monitor` (no checkbox) |
| M5 | Monitor: BridgeKV cross-model KV translation (PDF-only stage1-unverified; gated on HTML/code release + GDN recurrent-state support beating DFlash2) | `handoffs/active/routing-program.md` | `monitor` (no checkbox) |
| K1 | Knowledge-only: RLD (intake-3239) & Variational Decoding (intake-3265) — overturned for EPYC runtime/DFlash2 replacement | `handoffs/active/speculative-decoding.md` | `knowledge-only` (no checkbox) |
| K2 | Knowledge-only: SlimWise (intake-3250) & DEP (intake-3251) — static/pre-prefill lossy MoE pruning bounds | `handoffs/active/deepseek-v41-flash-evaluation.md` | `knowledge-only` (no checkbox) |
| K3 | Knowledge-only: Zero-App OS / ZeroApp-2B (intake-3231/3232) & quarantined nanoattention X thread (intake-3230) | `handoffs/active/cpu-decode-roofline-program.md` | `knowledge-only` (no checkbox) |
| K4 | Knowledge-only: e-means (intake-3271) & h3-ncnn-vulkan non-planner video patterns (intake-3234) | `handoffs/active/quantization-and-low-bit.md` | `knowledge-only` (no checkbox) |
| K5 | Knowledge-only: FastMAS/KVCOMM (intake-3276) & DroidSpeak (intake-3284) — multi-agent KV sharing negative close-out | `handoffs/active/kv-cache-program.md` | `knowledge-only` (no checkbox) |

### Safe Concurrency & Dependency Ordering
- **Independent Non-Inference Lane (run immediately in parallel, zero GPU/CPU benchmark contention):** `P4`, `P7`, `P8`, `P9` (offline trace replay), `P10` (offline trace replay), `P12`, `P13`, `P14`, `P15`.
- **MI210 GPU Compute Lane (serialized through `region-lock` / `rowflow`):** `P1` (`FA-MMA-DEQ-D512-1`) -> `P3` (`SHORTROW-HIP-WAVE64-1`) -> `P5` (`INK2-INLINE-BIAS-COMPACT-1`) -> `P6` (`DF2-SINGLE-SYNC-RING-1`) -> `P11` (`HARNESS-ADAPTER-MERGE-EVAL-1`, re-measuring `DFlash2`).
- **Zen 5 E22 CPU Compute Lane (gated on `scripts/session/preflight_membw.sh`):** `P2` (`CPU-SUMROWS-MT-AVX512-1`) -> `P5` Zen 5 `#35g` arm (independent of MI210 GPU lane).

## Detailed Immediate Work Packets (`P1`–`P15`) — Paste-Ready Boxes, Briefs & Six-Control Rigor

### P1 — FA-MMA-DEQ-D512-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: rocm-verify-profile-backend`)

- **Project decision:** Eliminate F16 KV scratch conversion and 2x HBM trips on MI210 gfx90a D=512 (Gemma-4 global) and D=576/512 (DS41 MLA) MMA Flash Attention and unlock RF7/np4 in-place Q8_0 kv_rows decode without overflowing CDNA2 64 KiB LDS.
- **Pinned implementation gap:** epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{fattn-mma-f16.cuh,fattn-gqa-verify.cu:909-1006,1825,1928-1929,fattn.cu:1662}; verified against PRs #32520 (5b1ba66b), #31802 (636c0079), #31234, #30792 (fbb6a26b). — C27-r3 avoids full F16 conversion at np4 D=256 via UP-FAROWS-HIP/KPF-41, but (1) D=512/576 MMA FA still materializes ~0.5-1.0 GiB F16 KV scratch on MI210 because #31802 clamps nstages==0 to NONE and overflows 64 KiB LDS (66.53 KiB), (2) fattn-gqa-verify.cu:1825 hard-disables RF7 when rows!=nullptr, and (3) fattn.cu:1662 r7 parity rejects np4 n_q=1 Q8_0 D=256.
- **Operational change & benefit direction:** Implement zero-extra-LDS register-to-LDS Q8_0/Q4_0 loader (#31234 4-thread unroll + gv7_deq4 + #30792 D=512/576 & F16K/Q8V dispatch) inside wave64 MFMA fattn-mma-f16.cuh and remove the 2 unnecessary kv_rows dispatch guards. (Eliminates ~0.5-1.0 GiB F16 KV scratch and 2 HBM passes on D=512/576 MI210 FA while preserving 49.5-52.7 KiB <= 64 KiB LDS (zero Zen 5 change; CPU FA ops.cpp:9996 already uses direct quantized vec_dot) and <=0.0005 KLD parity.)
- **Execution & activation conditions:** Implementation on llama.cpp-experimental branch from C27-r3; isolated probe via test-backend-ops + check_hip_kernel_resources.py + paired 16c-KLD on MI210; production v10 remains frozen (promotion gated on OP-V11-PROMOTE).
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **FA-MMA-DEQ-D512-1** [inference] Port zero-extra-LDS register-to-LDS Q8_0/Q4_0 KV dequant (#31234 4-thread ds_write_b128 + C27-r3 gv7_deq4 + #30792 F16K/Q8V and D=512/D=576 MLA dispatch) into C27-r3 fattn-mma-f16.cuh (nstages==0, <=52.7 KiB LDS) and close fattn-gqa-verify.cu:1825 RF7 / fattn.cu:1662 r7 kv_rows guards.
      · done when: test-backend-ops FLASH_ATTN_EXT passes on MI210 gfx90a for D=128/256/512/576 (Q8_0/Q4_0/F16K-Q8V), static LDS <= 54 KiB via check_hip_kernel_resources.py, and paired 16c-KLD + np4/D=512 decode/prefill JSON shows <=0.0005 KLD with positive or neutral throughput.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md, research/deep-dives/dec01-2026-morning-brief/sweep2a-pr31802-qwegn-matx-keep-engine.md, research/deep-dives/dec01-2026-morning-brief/sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md, research/deep-dives/dec01-2026-morning-brief/sweep4a-pr30792-monomoe-specfit-exfold-code.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/fattn-mma-f16.cuh, epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu::1825, epyc-llama:ggml/src/ggml-cuda/fattn.cu::1662` · `--approach` "Implement zero-extra-LDS register-to-LDS Q8_0/Q4_0 loader (#31234 4-thread unroll + gv7_deq4 + #30792 D=512/576 & F16K/Q8V dispatch) inside wave64 MFMA fattn-mma-f16.cuh and remove the 2 unnecessary kv_rows dispatch guards." · `--acceptance` "test-backend-ops FLASH_ATTN_EXT passes on MI210 gfx90a for D=128/256/512/576 (Q8_0/Q4_0/F16K-Q8V), static LDS <= 54 KiB via check_hip_kernel_resources.py, and paired 16c-KLD + np4/D=512 decode/prefill JSON shows <=0.0005 KLD with positive or neutral throughput."

### P2 — CPU-SUMROWS-MT-AVX512-1 (`handoffs/active/cpu-decode-roofline-program.md` · `## Track: cpu-decode-roofline-program`)

- **Project decision:** Eliminate single-thread bottleneck on Zen 5 EPYC 9655 (Era E22 539 GB/s) for short-row SUM_ROWS operations emitted by DS41 and Inkling-2.
- **Pinned implementation gap:** epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cpu/ops.cpp:1579 (ggml_compute_forward_sum_rows_f32); intake-3037 (PR #33187 merged 019951ec). — ggml_compute_forward_sum_rows_f32 explicitly returns on params->ith != 0, executing all SUM_ROWS work on 1 of 96 Zen 5 cores regardless of row count.
- **Operational change & benefit direction:** Partition rows across OpenMP/ggml threads and batch 16 contiguous short rows (ncols <= 16) in ZMM AVX-512 registers with FP32 accumulation parity. (Unlocks full 96-core / 539 GB/s E22 DDR5-5600 bandwidth for DS41/Inkling short-row SUM_ROWS while preserving exact FP32 summation order per row.)
- **Execution & activation conditions:** Implementation on llama.cpp-experimental; isolated probe requires scripts/session/preflight_membw.sh pass (E22 >=420 GB/s 96T) and test-backend-ops parity; production v10 stays frozen.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **CPU-SUMROWS-MT-AVX512-1** [inference] Parallelize ggml_compute_forward_sum_rows_f32 (ggml/src/ggml-cpu/ops.cpp:1579 currently returns if params->ith != 0, idling 95/96 Zen 5 cores) with row-striped multithreading and 16-row AVX-512 batching for ncols<=16, validated under preflight_membw.sh (E22).
      · done when: test-backend-ops SUM_ROWS passes bit-identically on CPU, and paired 96T/48T E22 microbenchmark JSON records >=5x speedup on >=1M x 4..16 float rows with zero regression on single-row cases.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cpu/ops.cpp::ggml_compute_forward_sum_rows_f32` · `--approach` "Partition rows across OpenMP/ggml threads and batch 16 contiguous short rows (ncols <= 16) in ZMM AVX-512 registers with FP32 accumulation parity." · `--acceptance` "test-backend-ops SUM_ROWS passes bit-identically on CPU, and paired 96T/48T E22 microbenchmark JSON records >=5x speedup on >=1M x 4..16 float rows with zero regression on single-row cases."

### P3 — SHORTROW-HIP-WAVE64-1 (`handoffs/active/autokernel-loop.md` · `## Track: autokernel-research-loop`)

- **Project decision:** Eliminate 93.75% wave64 lane waste on MI210 gfx90a for short-row soft_max and sum_rows in DS41 (deepseek41.cpp:678-684) and Inkling-2 (dflash-inkling2.cpp:250-252).
- **Pinned implementation gap:** epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{sumrows.cu:19-47,softmax.cu,reduce_rows.cuh:20}, src/models/{deepseek41.cpp:678-684,dflash-inkling2.cpp:250-252}; PR #33187 (019951ec + 0ad82ed9). — C27-r3 launches 64-lane wavefronts per 4-column row (60/64 lanes idle), sumrows.cu:19-47 bypasses sum_rows_f32_cuda so a naive cherry-pick is dead code, and reduce_rows.cuh:20 uses 32-bit row*ncols indexing.
- **Operational change & benefit direction:** Wire ggml_cuda_op_sum_rows through the short-row path, widen row*ncols to int64_t, and port one-thread-per-row + fastdiv broadcast-mask indexing with an empirical wave64 threshold sweep (8 vs 16). (Eliminates wave64 underutilization on DS41 KV compression and Inkling-2 DSpark short-row reductions while preventing 32-bit index overflow.)
- **Execution & activation conditions:** Implementation on llama.cpp-experimental; isolated MI210 microbenchmark + test-backend-ops; autonomous autokernel/loop/ daemon stays held (op-ak-hold).
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **SHORTROW-HIP-WAVE64-1** [inference] Fix C27-r3 sumrows.cu:19-47 bypassing sum_rows_f32_cuda and 32-bit reduce_rows.cuh:20 indexing, then port PR #33187 (019951ec + fastdiv 0ad82ed9) one-thread-per-row soft_max/sum_rows to MI210 gfx90a sweeping wave64 cutoffs ncols<=8 vs <=16 (float4) on DS41/Inkling shapes.
      · done when: test-backend-ops SOFT_MAX & SUM_ROWS pass on MI210 including >2^31-element 64-bit offsets, and paired gfx90a timing JSON reports best wave64 cutoff (8 vs 16) with latency on 3.4M x 4 and DS41/Inkling indexer shapes.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/sumrows.cu::19-47, epyc-llama:ggml/src/ggml-cuda/softmax.cu, epyc-llama:ggml/src/ggml-cuda/reduce_rows.cuh::20` · `--approach` "Wire ggml_cuda_op_sum_rows through the short-row path, widen row*ncols to int64_t, and port one-thread-per-row + fastdiv broadcast-mask indexing with an empirical wave64 threshold sweep (8 vs 16)." · `--acceptance` "test-backend-ops SOFT_MAX & SUM_ROWS pass on MI210 including >2^31-element 64-bit offsets, and paired gfx90a timing JSON reports best wave64 cutoff (8 vs 16) with latency on 3.4M x 4 and DS41/Inkling indexer shapes."

### P4 — HIP-DISASM-WAITCNT-AUDIT-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: agentic-rocm-kernel-authoring`)

- **Project decision:** Give kernel engineers a zero-GPU static diagnostic for s_waitcnt stalls, AGPR/VGPR pressure cliffs, and Zen 5 scheduling bottlenecks before spending GPU compute on manual kernel edits.
- **Pinned implementation gap:** epyc-inference-research@75edfa2f3 scripts/utils/check_hip_kernel_resources.py (commit f465e0aa, L916-1082 clang-offload-bundler unbundling); intake-1400 (AsmEvo v1 unchanged). — check_hip_kernel_resources.py inspects NT_AMDGPU_METADATA register/LDS/scratch counts but does not inspect compiled ISA s_waitcnt barriers, v_accvgpr move density, or Zen 5 libggml-cpu.so llvm-mca port saturation.
- **Operational change & benefit direction:** Add strictly read-only --disasm-audit and --cpu-mca-audit CLI flags (no HSACO binary rewriting, preserving intake-1400/AK-QL-8 limits). (Surfaces compiler wait-state and register-cliff regressions statically in <10 s on CPU before launching paired MI210/Zen 5 benchmarks.)
- **Execution & activation conditions:** Non-inference Python tooling + unit tests in epyc-inference-research; zero GPU execution; op-ak-hold unaffected because no autonomous loop is started.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **HIP-DISASM-WAITCNT-AUDIT-1** [non-inference] Extend epyc-inference-research/scripts/utils/check_hip_kernel_resources.py (f465e0aa) with an opt-in read-only --disasm-audit pass (llvm-objdump -d --mcpu=gfx90a) reporting s_waitcnt vmcnt(0)/lgkmcnt(0) density, v_accvgpr copies, and VGPR/LDS cliff headroom on C27-r3 MMQ/MMVQ/FA .co objects plus a Zen 5 llvm-mca companion over libggml-cpu.so.
      · done when: pytest tests/test_check_hip_kernel_resources.py passes with new disassembly-audit fixtures, and a dry run over C27-r3 GPU/CPU builds emits a deterministic JSON report in <10 s with zero GPU usage.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/utils/check_hip_kernel_resources.py, epyc-inference-research:tests/test_check_hip_kernel_resources.py` · `--approach` "Add strictly read-only --disasm-audit and --cpu-mca-audit CLI flags (no HSACO binary rewriting, preserving intake-1400/AK-QL-8 limits)." · `--acceptance` "pytest tests/test_check_hip_kernel_resources.py passes with new disassembly-audit fixtures, and a dry run over C27-r3 GPU/CPU builds emits a deterministic JSON report in <10 s with zero GPU usage."

### P5 — INK2-INLINE-BIAS-COMPACT-1 (`handoffs/active/rocm-kernel-authoring.md` · `## Track: mi210-q8-dequant-gemv-roofline`)

- **Project decision:** Close the two highest-ROI remaining Inkling-2 / MoE kernel gaps on MI210 (8 MiB L2, 64 KiB LDS) and Zen 5 E22 DDR5-5600 identified across qwegn, Expert Bytes (2610.34440v1), and MonoMoE (2609.04244v1).
- **Pinned implementation gap:** llama.cpp-experimental@dc7f6eb49 (GGML_CUDA_INK2_FUSE=1, c27r3-mmid-compact 2d0054710 mmvq.cu:4066); intakes 3229, 3247, 3264, 3278. — C27-r3 still materializes 1.54 GiB/verify of F16 relative-bias masks across 48 visits at 32K T=8, c27r3-mmid-compact enforces fusion==nullptr (preventing fused gate+up+SITU+Q8_1 epilogue), and Zen 5 #35g L1d fusion only covers MXFP4.
- **Operational change & benefit direction:** Compute relative bias inline in FA, lift fusion==nullptr in mmid-compact with a 20-min 1-layer r(n)=beta_dedup/beta_slot screen, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0. (Eliminates 96+ launches and 1.54 GiB mask traffic per verify on MI210, raises r(n)->1 on MI210 8 MiB L2, and reduces DDR5-5600 intermediate traffic on Zen 5 MoE verify.)
- **Execution & activation conditions:** Experimental branch from C27-r3; MI210 compute slot + E22 preflight_membw.sh for CPU arm; production v10 untouched.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **INK2-INLINE-BIAS-COMPACT-1** [inference] Inline dist<relExtent bias + sink init inside C27-r3 fattn-vec/fattn-gqa-verify (removing 48 k_ink2_rel_bias_fa_mask launches & 1.54 GiB/verify at 32K T=8), lift fusion==nullptr in c27r3-mmid-compact (mmvq.cu:4066) for fused gate+up+SITU+Q8_1 epilogue with 1-layer r(n) MI210 microbench, and extend Zen 5 #35g L1d fused up+gate+SwiGLU from MXFP4 to IQ4_XS/Q4_K/Q8_0.
      · done when: MI210 paired Inkling-2-Mini & Qwen3.6-35B-A3B 1-layer r(n) + 32K verify benchmark passes 16c-KLD <=0.0005 with >=10% verify reduction or documented stop-on-futility, and Zen 5 E22 #35g extension passes test-backend-ops + paired bandwidth check.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep2a-pr31802-qwegn-matx-keep-engine.md, research/deep-dives/dec01-2026-morning-brief/sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md, research/deep-dives/dec01-2026-morning-brief/sweep4a-pr30792-monomoe-specfit-exfold-code.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:ggml/src/ggml-cuda/fattn-gqa-verify.cu, epyc-llama:ggml/src/ggml-cuda/mmvq.cu::4066, epyc-llama:ggml/src/ggml-cpu/iqk/` · `--approach` "Compute relative bias inline in FA, lift fusion==nullptr in mmid-compact with a 20-min 1-layer r(n)=beta_dedup/beta_slot screen, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0." · `--acceptance` "MI210 paired Inkling-2-Mini & Qwen3.6-35B-A3B 1-layer r(n) + 32K verify benchmark passes 16c-KLD <=0.0005 with >=10% verify reduction or documented stop-on-futility, and Zen 5 E22 #35g extension passes test-backend-ops + paired bandwidth check."

### P6 — DF2-SINGLE-SYNC-RING-1 (`handoffs/active/speculative-decoding.md` · `## Track: dflash2-block-drafter-experimental-build`)

- **Project decision:** Cut per-cycle speculative dispatch latency on MI210 DFlash2/DSpark and prevent wasted high-cost draft verify steps on hybrid PCIe-offloaded DS41+DSpark without sacrificing lossless greedy parity.
- **Pinned implementation gap:** llama.cpp-experimental@dc7f6eb49 common/speculative.cpp:1700-2025 (L1884 llama_synchronize(ctx_dft)); intakes 3229 (nanoattention Lean 4 ring proof & single-sync pipeline), 3264 (Expert Bytes), 3279 (SpecFit). — common/speculative.cpp executes 2-3 host-GPU syncs and host features_buf D2H/H2D transfers per cycle, lacks an explicit ring_cap >= n_swa + block_size assertion for speculative SWA commits, and verifies fixed draft lengths on hybrid DS41 regardless of incremental expert-byte cost.
- **Operational change & benefit direction:** Pipeline Verify+Accept+Commit+Propose behind one HIP stream sync for greedy single-slot, assert SWA ring sizing, and add a ~30-LOC O(K) calibrated-time depth stopper in DSpark. (Reduces host-GPU synchronization overhead (~0.5-1.5 ms/cycle) on MI210, prevents silent SWA ring overwrite bugs, and improves hybrid DS41+DSpark tok/s at zero quality loss.)
- **Execution & activation conditions:** Experimental branch from C27-r3; bounded MI210 greedy parity + latency probe; production v10 stays frozen.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **DF2-SINGLE-SYNC-RING-1** [inference] Collapse common/speculative.cpp:1700-2025 multi-sync host-GPU round-trips (incl. llama_synchronize(ctx_dft) at L1884) into single-sync HIP stream pipelining for greedy single-slot DFlash2/DSpark, add ring_cap >= n_swa + block_size SWA safety assert, and add O(K) (<1 us) lossless SpecFit adaptive depth stopper on hybrid -ncmoe 37 DS41+DSpark.
      · done when: Paired MI210 greedy DFlash2 (Qwen3.8-27B) and DSpark (Inkling-2-Mini + hybrid DS41 -ncmoe 37) runs prove 100% greedy token parity, confirm <=1 host sync/cycle via HIP profiler/instrumentation, and log cycle ms + tok/s delta.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md, research/deep-dives/dec01-2026-morning-brief/sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md, research/deep-dives/dec01-2026-morning-brief/sweep4a-pr30792-monomoe-specfit-exfold-code.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:common/speculative.cpp::1700-2025, epyc-llama:src/llama-kv-cache.cpp` · `--approach` "Pipeline Verify+Accept+Commit+Propose behind one HIP stream sync for greedy single-slot, assert SWA ring sizing, and add a ~30-LOC O(K) calibrated-time depth stopper in DSpark." · `--acceptance` "Paired MI210 greedy DFlash2 (Qwen3.8-27B) and DSpark (Inkling-2-Mini + hybrid DS41 -ncmoe 37) runs prove 100% greedy token parity, confirm <=1 host sync/cycle via HIP profiler/instrumentation, and log cycle ms + tok/s delta."

### P7 — AKX-QD-NICHE-ARCHIVE-1 (`handoffs/active/autokernel-akx-program.md` · `## Track: autokernel-cross-workload-keep-gate`)

- **Project decision:** Stop context-dependent kernel wins in C26/C27 (short vs 32K context, MI210 vs Zen 5) from being discarded or mis-promoted by a single global champion scalar.
- **Pinned implementation gap:** epyc-root@d5a7bb942 data/c26-campaign-20261130/; intakes 3229 (nanoattention docs/QD.md) and 3262 (codegraff learn_tournament.zig clean-room invariants; AGPL-3.0 code excluded). — Current C26/C27 keep-gate collapses multi-context/multi-device telemetry into one champion decision without per-niche elites, interleaved spread thresholds, or cluster-collapsed NonWinnerHoldout checks.
- **Operational change & benefit direction:** Build a deterministic offline MAP-Elites niche-archive scorer and replay it over retained C26/C27 campaign artifacts. (Eliminates false kernel rejections/promotions across prompt-length and device niches with zero GPU compute cost.)
- **Execution & activation conditions:** Non-inference Python tooling + offline replay on retained C26/C27 logs; op-ak-hold remains respected (no autonomous search loop launched); strict clean-room implementation (zero AGPL-3.0 code).
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **AKX-QD-NICHE-ARCHIVE-1** [non-inference] Implement a per-niche MAP-Elites qualification archive keyed by (device, workload, prompt_len_bucket, quant, np) requiring bit-exact/KLD admission, >=3 interleaved A/B rounds clearing >max(1%, 2x spread), and clean-room statistical_unit_id cluster collapse + NonWinnerHoldout replay on retained C26/C27 data.
      · done when: Unit tests + replay over retained data/c26-campaign-20261130 logs pass cleanly, emit niche-level elite table distinguishing MI210 vs Zen 5 and short vs 32K context winners, and verify zero AGPL-3.0 code copied from codegraff.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md, research/deep-dives/dec01-2026-morning-brief/sweep2d-rebasekv-code-relaycaching-kvcomm-codegraff.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/autokernel/, epyc-root:data/c26-campaign-20261130/` · `--approach` "Build a deterministic offline MAP-Elites niche-archive scorer and replay it over retained C26/C27 campaign artifacts." · `--acceptance` "Unit tests + replay over retained data/c26-campaign-20261130 logs pass cleanly, emit niche-level elite table distinguishing MI210 vs Zen 5 and short vs 32K context winners, and verify zero AGPL-3.0 code copied from codegraff."

### P8 — KVQ-CAUSAL-LEAK-GATE-1 (`handoffs/active/quantization-and-low-bit.md` · `## Track: tq3-quantization-evaluation`)

- **Project decision:** Prevent silent future-token quantization leakage from breaking causal prefix/full-sequence parity in any future token-axis or <=4-bit KV cache quantization on MI210 or Zen 5.
- **Pinned implementation gap:** llama.cpp-experimental@dc7f6eb49 src/llama-model.cpp:2456 (attn_v_trans=!cparams.flash_attn), src/llama-kv-cache.cpp:1489-1496; intakes 3233 (2611.36044v1) and 3248 (matx.com/research/leaky_quantization). — Current INF-80 KLD gates measure perplexity/KL on fixed full sequences only, which can miss future-token scale leakage (MatX proved leaky MXFP4 looks better in parallel NLL 2.56 while failing AR 2.66).
- **Operational change & benefit direction:** Implement the 3-test causality probe with a planted leaky-scale negative control so any future token-axis V quantization (MI210 MFMA i8 or Zen 5 AVX-512 VNNI) must prove <=1e-4 AR-vs-parallel gap. (Guarantees zero silent causality violations in low-bit KV research with zero runtime overhead on current head-dim-blocked -fa on serving.)
- **Execution & activation conditions:** Non-inference test harness + synthetic negative-control verification; live GPU/CPU invocation runs only when evaluating a new KV-quant kernel.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **KVQ-CAUSAL-LEAK-GATE-1** [non-inference] Add a reusable 3-test KV-quant causality gate to INF-80 KLD suites — (A) 2^10 suffix-V intervention at coprime cuts c_b=32b+((7b+1)%32), (B) full-vs-prefix top-1 flip rate & KL vs F16, and (C) MatX parallel-vs-AR NLL gap (|dNLL|<=1e-4) — with synthetic leaky-block negative control and FP16/BF16 diagonal requirement for any future <=4-bit token-axis V kernel.
      · done when: Pytest/unit harness passes on synthetic leaky vs head-dim-blocked fixtures (catching planted 1-block future scale leak with 100% detection) and documents current C27-r3 -fa on (v_trans=false) structural immunity.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1a-kernels-fa-shortrow-nanoattention-mxfp8.md, research/deep-dives/dec01-2026-morning-brief/sweep2a-pr31802-qwegn-matx-keep-engine.md
```
- **Brief (`--brief-author intake`):** `--where epyc-inference-research:scripts/benchmark/, epyc-llama:src/llama-kv-cache.cpp::1489-1496` · `--approach` "Implement the 3-test causality probe with a planted leaky-scale negative control so any future token-axis V quantization (MI210 MFMA i8 or Zen 5 AVX-512 VNNI) must prove <=1e-4 AR-vs-parallel gap." · `--acceptance` "Pytest/unit harness passes on synthetic leaky vs head-dim-blocked fixtures (catching planted 1-block future scale leak with 100% detection) and documents current C27-r3 -fa on (v_trans=false) structural immunity."

### P9 — MOE-CACHE-KEEP-ELDR-1 (`handoffs/active/deepseek-v41-flash-evaluation.md` · `## Track: Tasks`)

- **Project decision:** Improve MI210 64 GiB HBM + 1.13 TB EPYC DDR5 hybrid MoE cache hit rate without incurring KEEP's KLD degradation, token bloat (+5-66%), or 1.4-1.6 s PCIe bulk pre-warm stall.
- **Pinned implementation gap:** llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp:25-235 (ClassLRU crf), 640-700 (MCT1 traces); intakes 3236 (KEEP), 3249 (keep-engine empty repo), 3267 (ELDR v3), 3234 (h3-ncnn-vulkan memory_budget.cpp). — llama-moe-cache.cpp ClassLRU starts cold on every request and lacks a prefill-conditioned lossless warm-seeder, block-granular --cache-reuse count persistence, and graph-lifetime HBM/DDR5 dry-run budget estimator.
- **Operational change & benefit direction:** Fit and replay r_p T warm-seeding + ELDR int8 block counts offline against retained MCT1 traces (zero router masking) and build the HBM/DDR5 lifetime budget dry-run estimator. (Raises HBM expert hit rate on hybrid MI210+DDR5 serving with 0.0000 KLD and 0.00 s pre-warm stall (declined for pure-CPU E22 DS41 serving where active expert bytes are unchanged).)
- **Execution & activation conditions:** Non-inference offline trace replay & estimator build; live llama-moe-cache C++ wiring gated on C24-MOE-CACHE-CPUSHARE-SMOKE verdict.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **MOE-CACHE-KEEP-ELDR-1** [non-inference] Offline-fit KEEP's GCV-regularized ridge predictor r_p T (<15 ms/layer) WITHOUT router masking (0.0000 KLD) plus ELDR's block-granular additive int8 expert-count cache (<=6 KiB/block) on retained llama-moe-cache.cpp MCT1 traces to warm-seed ClassLRU crf priorities, paired with an h3-ncnn-style HBM/DDR5 lifetime memory estimator (--estimate-memory).
      · done when: Offline replay JSON on held-out MCT1 traces (DS41/Q38FN) compares cold ClassLRU vs r_p T warm-seeded ClassLRU HBM hit rate & projected PCIe misses (complete denominator) with 0 router masking (0.0000 KLD) and passes lifetime estimator unit tests.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1b-keep-moe-loopres-rld.md, research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md, research/deep-dives/dec01-2026-morning-brief/sweep2a-pr31802-qwegn-matx-keep-engine.md, research/deep-dives/dec01-2026-morning-brief/sweep3a-pr31234-expertbytes-vardec-exfold-eldr.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/llama-moe-cache.cpp::25-235,640-700, epyc-inference-research:scripts/benchmark/` · `--approach` "Fit and replay r_p T warm-seeding + ELDR int8 block counts offline against retained MCT1 traces (zero router masking) and build the HBM/DDR5 lifetime budget dry-run estimator." · `--acceptance` "Offline replay JSON on held-out MCT1 traces (DS41/Q38FN) compares cold ClassLRU vs r_p T warm-seeded ClassLRU HBM hit rate & projected PCIe misses (complete denominator) with 0 router masking (0.0000 KLD) and passes lifetime estimator unit tests."

### P10 — KPF-TOKENCAKE-OFFLOAD-1 (`handoffs/active/kv-cache-program.md` · `## Track: kv-prefix-fork-and-paged-attention`)

- **Project decision:** Eliminate blind synchronous cache_idle_slots PCIe churn on MI210 (24 GB/s -> 1.13 TB DDR5) during agent tool stalls without breaking GDN recurrent states, and fix A3B-PRESERVATION's 1/4 acceptance (0/4 strict PFXC) on format-fixing roles.
- **Pinned implementation gap:** llama.cpp-experimental@dc7f6eb49 tools/server/server-context.cpp:582-625,3769-3803, llama-memory-recurrent.cpp:832 (can_shift=false); artifacts/analysis/v11-currentboot-20261128/A3B-PRESERVATION.md; intakes 3243, 3259, 3261, 3275. — C27-r3 cache_idle_slots synchronously dumps idle slots over PCIe without tool-duration windowing or critical-path reservation, and A3B-PRESERVATION applies prefix reuse uniformly even to format-fixing roles that suffer literal-wrapper hijack.
- **Operational change & benefit direction:** Replay TokenCake event-driven DDR5 offload policy (zero RoPE shift, 100% GDN-safe with KPF-RS-1) and enforce EXACT_AGENTS routing + Prop 3 free logit-margin monitoring on format-fixing roles. (Cuts PCIe preemption thrash during multi-turn tool calls on MI210+DDR5 and lifts A3B-PRESERVATION strict acceptance while preserving zero-shift GDN correctness.)
- **Execution & activation conditions:** Non-inference offline trace replay + orchestrator policy wiring behind default-False feature flag (heterogeneous-slot-fabric-residency launch-only hold does not block individual boxes).
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **KPF-TOKENCAKE-OFFLOAD-1** [non-inference] Replay TokenCake's GDN-hybrid-safe intra-agent tool-stall DDR5 offload (first_fit + margin>=max(0.05, 2*transfer_time) + [0.05,0.30] critical-slot reserve over C27-r3 prompt_save/KPF-RS-1 replacing blind cache_idle_slots D2H churn) and wire RebaseKV §7.1 EXACT_AGENTS format-fixer bypass + Prop 3 free logit-margin telemetry into A3B-PRESERVATION.
      · done when: Offline trace replay JSON over frozen multi-turn tool-stall logs reports D2H/H2D PCIe bytes, preemptions, and tail latency vs incumbent cache_idle_slots (including variance-margin check against s=0.25 cliff), and A3B-PRESERVATION fixture replay clears 4/4 format-fixer exact-path routing.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md, research/deep-dives/dec01-2026-morning-brief/sweep2d-rebasekv-code-relaycaching-kvcomm-codegraff.md, research/deep-dives/dec01-2026-morning-brief/sweep3c-relaycaching-tokencake-kvcomm.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:tools/server/server-context.cpp::582-625,3769-3803, epyc-orchestrator:src/prefix_history.py` · `--approach` "Replay TokenCake event-driven DDR5 offload policy (zero RoPE shift, 100% GDN-safe with KPF-RS-1) and enforce EXACT_AGENTS routing + Prop 3 free logit-margin monitoring on format-fixing roles." · `--acceptance` "Offline trace replay JSON over frozen multi-turn tool-stall logs reports D2H/H2D PCIe bytes, preemptions, and tail latency vs incumbent cache_idle_slots (including variance-margin check against s=0.25 cliff), and A3B-PRESERVATION fixture replay clears 4/4 format-fixer exact-path routing."

### P11 — HARNESS-ADAPTER-MERGE-EVAL-1 (`handoffs/active/harness-program.md` · `## Track: opencode-shell-integration`)

- **Project decision:** Determine whether Apache-2.0 harness-trained RL LoRAs on our exact Qwen3.8-27B base improve OpenCode task accuracy and cut tool calls without breaking MI210/Zen 5 fusion or DFlash2 speculative acceptance.
- **Pinned implementation gap:** llama.cpp-experimental@dc7f6eb49 src/models/qwen35.cpp:590, ggml-cuda.cu:1888, llama-adapter.cpp:337-350; intakes 3235, 3254 (0 GDN / 0 lm_head, 256 modules), 3255 (standalone F16 LoRA GGUF, thinking-off). — No harness-adapted Qwen3.8-27B checkpoint has been merged offline to Q8_0 or measured under our OpenCode harness and DFlash2 drafter; naive runtime --lora breaks critical MI210/Zen 5 kernel fusions.
- **Operational change & benefit direction:** Merge offline in BF16 on CPU, requantize to Q8_0, and execute a bounded paired A/B screen on qualified held-out tasks plus DFlash2 acceptance telemetry. (Tests +8 to +16 pp agentic pass@1 and -31% to -56% tool-call reduction at 0% kernel-fusion penalty on MI210 and Zen 5, while catching any DFlash2 acceptance drop before activation.)
- **Execution & activation conditions:** Offline BF16 merge on EPYC CPU + bounded MI210 keeper smoke slot; live serving switch gated on paired A/B + DFlash2 acceptance + thinking-leakage parity.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **HARNESS-ADAPTER-MERGE-EVAL-1** [inference] Offline BF16-merge harness-hub/Qwen3.8-27B-super-adapter (for :8083 thinking-medium) and opencode-adapted (for :8080 thinking-off) -> Q8_0 GGUF (forbidding runtime --lora which disables LLAMA_QKV_CONCAT, ffn_up+gate+SwiGLU & Zen 5 repacking), run paired OpenCode A/B on qualified tasks (filtering always-pass/always-fail), and re-measure INF-50 DFlash2 acceptance.
      · done when: Paired A/B JSON records pass@1, tool calls, tokens, thinking-leakage rate, and DFlash2 mean accepted tokens vs base Qwen3.8-27B-Q8_0 on frozen held-out OpenCode tasks (complete denominator) with stop-on-futility if pass@1 gain <+5 pp or DFlash2 acceptance drops >15%.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1c-harness-adapters-bridgekv-memt.md, research/deep-dives/dec01-2026-morning-brief/sweep2c-harness-artifacts-thinking-leak-memt-pt.md
```
- **Brief (`--brief-author intake`):** `--where epyc-llama:src/models/qwen35.cpp::590, epyc-llama:src/llama-adapter.cpp::337-350, epyc-orchestrator:src/` · `--approach` "Merge offline in BF16 on CPU, requantize to Q8_0, and execute a bounded paired A/B screen on qualified held-out tasks plus DFlash2 acceptance telemetry." · `--acceptance` "Paired A/B JSON records pass@1, tool calls, tokens, thinking-leakage rate, and DFlash2 mean accepted tokens vs base Qwen3.8-27B-Q8_0 on frozen held-out OpenCode tasks (complete denominator) with stop-on-futility if pass@1 gain <+5 pp or DFlash2 acceptance drops >15%."

### P12 — HARNESS-ATIF-SAFE-CRC-1 (`handoffs/active/harness-program.md` · `## Track: agentic-serving-harness-fixes`)

- **Project decision:** Harden orchestrator tool-call safety/anti-tamper auditing at zero LLM cost (~10-20 ms CPU) and certify tool-schema pruning risk in tool_picker.py without breaking prefix-KV caching.
- **Pinned implementation gap:** epyc-orchestrator@d451cadc9 src/prompt_builders/tool_picker.py, src/features.py:359 (prompt_stable_prefix), orchestration/tool_registry.yaml (56 tools); intakes 3244 (TRACE), 3256 (qwen-safeagents-plugin), 3268 (safeagents), 3269 (atif-scan), 3283 (safeagents-judge-bench). — epyc-orchestrator lacks channel-typed ARGUMENTS/PAYLOAD tamper scanning (atexit/excepthook/escape smuggling) and assistant-turn-excluded grounding, and tool_picker.py lacks distribution-free conformal risk calibration (CRC).
- **Operational change & benefit direction:** Embed deterministic stdlib atif-scan/selfprotect checks in-process via asyncio.to_thread (no extra proxy hop) and add offline CRC calibration to ORCHESTRATOR_TOOL_SELECTOR behind default-False feature flags. (Closes Unicode-escape and grader-tamper blind spots with zero GPU overhead and certifies prefix-token pruning risk under existing prompt_stable_prefix.)
- **Execution & activation conditions:** Non-inference code-only orchestrator work behind default-False flags (permitted under 2026-11-29 Reset Directive); live activation gated on post-reshuffle evaluation; note safeagents-judge-bench has 0 exfiltration rows so kernel/unshare egress boundaries stay mandatory.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **HARNESS-ATIF-SAFE-CRC-1** [non-inference] Port MIT atif-scan channel-typed tamper/code detectors + safeagents dual raw/decoded selfprotect & assistant-turn-excluded host grounding into epyc-orchestrator (evaluated offline on frozen safeagents-judge-bench holdout + cross-family gemma-4-26B judge per EV-6), and add offline TRACE Conformal Risk Control (alpha=0.10 + breakage-loss check) calibration to tool_picker.py behind default-False flags.
      · done when: Pytest passes on inert tamper/escape-smuggling fixtures, offline safeagents-judge-bench holdout JSON reports balanced accuracy/FPR (zero leakage), and offline CRC replay on frozen orchestrator tool logs outputs calibrated k(alpha) + retained prefix token ratio under prompt_stable_prefix.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md, research/deep-dives/dec01-2026-morning-brief/sweep2c-harness-artifacts-thinking-leak-memt-pt.md, research/deep-dives/dec01-2026-morning-brief/sweep3b-safeagents-atif-thinkleak-emeans-attnres.md, research/deep-dives/dec01-2026-morning-brief/sweep4b-metro-oasiskv-safeagents-bench-droidspeak.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/prompt_builders/tool_picker.py, epyc-orchestrator:src/features.py::359, epyc-orchestrator:src/builtin_tools.py` · `--approach` "Embed deterministic stdlib atif-scan/selfprotect checks in-process via asyncio.to_thread (no extra proxy hop) and add offline CRC calibration to ORCHESTRATOR_TOOL_SELECTOR behind default-False feature flags." · `--acceptance` "Pytest passes on inert tamper/escape-smuggling fixtures, offline safeagents-judge-bench holdout JSON reports balanced accuracy/FPR (zero leakage), and offline CRC replay on frozen orchestrator tool logs outputs calibrated k(alpha) + retained prefix token ratio under prompt_stable_prefix."

### P13 — EV-THINKLEAK-PARSER-GUARD-1 (`handoffs/active/eval-tower-program.md` · `## Track: scoring-infra-standardization`)

- **Project decision:** Eliminate silent eval-scoring corruption when RL-trained or thinking-off models emit stray </think> or truncated unclosed <think> blocks.
- **Pinned implementation gap:** epyc-orchestrator@d451cadc9 scripts/benchmark/debug_scorer.py:388-389,741; intakes 3257 (2610.14270v1) and 3270 (WenxuanZhu1103/think-leakage MIT). — debug_scorer.py strips only paired <think>...</think>, leaving pre-</think> reasoning or unclosed <think> tokens inside scored answers and omitting thinking-leakage telemetry.
- **Operational change & benefit direction:** Patch debug_scorer.py to handle asymmetric/unclosed think tags cleanly and add zero-cost MIT reflection-marker + stray-close telemetry counters. (Prevents false scorer failures and detects hidden RL thinking leakage on :8080/:8070 thinking-off evals at zero inference cost.)
- **Execution & activation conditions:** Non-inference scorer bugfix + unit/replay tests in epyc-orchestrator; immediate fix permitted under Act, Don't Defer.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **EV-THINKLEAK-PARSER-GUARD-1** [non-inference] Fix live parser bug in epyc-orchestrator/scripts/benchmark/debug_scorer.py:388-389,741 (re.sub('<think>.*?</think>') silently fails to strip pre-</think> leaked reasoning on stray </think> or unclosed <think>) and wire MIT think-leakage MARKERS regex + frac_think_close_no_open telemetry lints onto thinking_off() evals.
      · done when: Pytest covers matched, stray-</think>, unclosed-<think>, and nested-tag fixtures with 100% pass, and offline replay over retained thinking_off() eval logs reports baseline leakage rate and affected score deltas.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep2c-harness-artifacts-thinking-leak-memt-pt.md, research/deep-dives/dec01-2026-morning-brief/sweep3b-safeagents-atif-thinkleak-emeans-attnres.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:scripts/benchmark/debug_scorer.py::388-389,741` · `--approach` "Patch debug_scorer.py to handle asymmetric/unclosed think tags cleanly and add zero-cost MIT reflection-marker + stray-close telemetry counters." · `--acceptance` "Pytest covers matched, stray-</think>, unclosed-<think>, and nested-tag fixtures with 100% pass, and offline replay over retained thinking_off() eval logs reports baseline leakage rate and affected score deltas."

### P14 — MEM-DSWAP-BIAS-AUDIT-1 (`handoffs/active/memory-program.md` · `## Track: memory-program`)

- **Project decision:** Give MemRL a rigorous counterfactual specificity diagnostic (dswap/dzero) and settle the open MemT sidecar-memorization question before spending GPU cycles wiring MemT alongside DFlash2.
- **Pinned implementation gap:** epyc-root@d5a7bb942 handoffs/active/memory-program.md; kabedayo/llama.cpp-memt@60a5fc44 (server-context.cpp:1093-1103 proving read-only generation state & 0 CUDA-only ops); intakes 3241, 3242, 3258 (Plan-A EMA centering update). — MemRL evaluations lack automated dswap/dzero mode-bias checks, and MemT's withheld dev-200 episodes + 20% empty-state answering leave sidecar memorization unverified while llama.cpp-memt omits the 2026-11-30 Plan-A EMA centering buffers.
- **Operational change & benefit direction:** Add dswap/dzero diagnostics to MemRL evals and run a bounded zero-state/swapped-state verification of memt.gguf on CPU/HIP. (Improves MemRL evaluation rigor immediately and gates any MemT+DFlash2 integration on verified live-state recall rather than sidecar priors.)
- **Execution & activation conditions:** Non-inference MemRL diagnostic + bounded CPU/HIP build check; MemRL remains primary; DFlash2 coexistence probe fires only if live-minus-empty recall clears +30 pp.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **MEM-DSWAP-BIAS-AUDIT-1** [non-inference] Adopt MemT eval_v2.py's dswap/dzero (warn_mode_bias) memory-specificity check in MemRL evaluation suites, and run a bounded HIP/CPU build + zero-state/swapped-state recall check on memt.gguf to verify whether recall comes from live state.gguf vs sidecar prior before any INF-50 DFlash2 coexistence test.
      · done when: MemRL eval suite emits dswap/dzero mode-bias diagnostics on frozen test episodes (pytest pass), and the memt.gguf audit JSON confirms HIP/CPU compilation (0 CUDA-only ops) and records exact empty/swapped/live recall deltas (stop-on-futility if live-minus-empty <+30 pp).
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1c-harness-adapters-bridgekv-memt.md, research/deep-dives/dec01-2026-morning-brief/sweep2c-harness-artifacts-thinking-leak-memt-pt.md
```
- **Brief (`--brief-author intake`):** `--where epyc-orchestrator:src/, external:kabedayo/llama.cpp-memt@60a5fc44::src/llama-memt.cpp` · `--approach` "Add dswap/dzero diagnostics to MemRL evals and run a bounded zero-state/swapped-state verification of memt.gguf on CPU/HIP." · `--acceptance` "MemRL eval suite emits dswap/dzero mode-bias diagnostics on frozen test episodes (pytest pass), and the memt.gguf audit JSON confirms HIP/CPU compilation (0 CUDA-only ops) and records exact empty/swapped/live recall deltas (stop-on-futility if live-minus-empty <+30 pp)."

### P15 — PM-WORKTREE-DISK-RECLAIM-1 (`handoffs/active/coordination-and-churn-pipeline.md` · `## Track: coordination-and-churn-pipeline`)

- **Project decision:** Reclaim critical disk headroom on /dev/md127 (3.3T/3.7T = 94% used, 238G free) in response to the operator's worktree disk reclamation question.
- **Pinned implementation gap:** Host live df -Th /mnt/raid0/llm/worktrees (/dev/md127 ext4, 151 GiB across 226 dirs + 40 GiB /workspace/.worktrees across 33 dirs, 79/131 merged into HEAD d5a7bb942); intake-3245 (git-coworktree reflink_linux.go:142). — git-coworktree returns EOPNOTSUPP on ext4, hits EXDEV across a loopback XFS mount, and cannot deduplicate ignored build* trees (>=13 GiB); meanwhile 79 already-merged worktrees sit unreclaimed on disk.
- **Operational change & benefit direction:** Execute a verified dry-run-first git worktree remove sweep over merged, clean worktrees and stale orphaned build trees instead of deploying reflink tooling on ext4. (Frees 100-140 GiB immediately on /dev/md127 with zero filesystem migration risk and zero data loss.)
- **Execution & activation conditions:** Non-inference host hygiene script; dry-run manifest reviewed first; never use --force, git worktree prune, or git gc; skip locked/dirty/unmerged worktrees.
- **Six-control rigor & sufficiency:** Frozen input manifest/commits pinned above; incumbent baseline is `C27-r3` (`dc7f6eb49`) or current `epyc-orchestrator@d451cadc9`; retain per-item JSON outcomes with complete denominator (invalids/timeouts counted); held-out splits/synthetic negative controls as specified in `done when`; stop-on-answer / stop-on-futility enforced (zero paper-wide reproduction).

```text
- [ ] **PM-WORKTREE-DISK-RECLAIM-1** [non-inference] Run a dry-run-first audit and safe cleanup (git worktree remove without --force, verifying git cherry origin/main empty and clean status) of the 79/131 already-merged worktrees and orphaned ignored build* trees across /mnt/raid0/llm/worktrees (151 GiB) and /workspace/.worktrees (40 GiB) to reclaim 100-140 GiB on 94%-full ext4 /dev/md127.
      · done when: Audit manifest JSON lists every candidate with merge-check/dirty-check status, post-cleanup df -h /mnt/raid0/llm confirms >=100 GiB reclaimed (<=90% used) with zero force-removals and zero unmerged commits lost.
      · gate: none
      · inputs: research/deep-dives/dec01-2026-morning-brief/sweep1d-rebasekv-trace-h3-zeroapp-coworktree.md
```
- **Brief (`--brief-author intake`):** `--where epyc-root:/mnt/raid0/llm/worktrees, epyc-root:/workspace/.worktrees` · `--approach` "Execute a verified dry-run-first git worktree remove sweep over merged, clean worktrees and stale orphaned build trees instead of deploying reflink tooling on ext4." · `--acceptance` "Audit manifest JSON lists every candidate with merge-check/dirty-check status, post-cleanup df -h /mnt/raid0/llm confirms >=100 GiB reclaimed (<=90% used) with zero force-removals and zero unmerged commits lost."

## Durable Monitors (`M1`–`M5`, No Active Checkboxes) & Knowledge-Only Closures (`K1`–`K5`)

- **M1 (`handoffs/active/speculative-decoding.md`):** LoopRes + AttnRes clean-room GGML_OP_LOOPRES_MIX_NORM (gated on INF-50 LOOPED-QWEN38-K0-SMOKE GO or GDN/MoE LoopRes checkpoint) (intake-3237, intake-3238, intake-3252, intake-3253, intake-3272). *Trigger:* Trigger: INF-50 LOOPED-QWEN38-K0-SMOKE passes GO with DFlash2 amortization OR an open-weight Qwen3.5/GDN or MoE LoopRes/AttnRes checkpoint is released. *Basis:* Closed as dormant monitor: no active Qwen3.5/MoE LoopRes model exists today and Gate K0 has not passed.
- **M2 (`handoffs/active/deepseek-v41-flash-evaluation.md`):** ExFold clean-room zero-leakage prefill/np16-CPU folding (gated on clean calibration passing P-KLD-1 + QUANT-LOOPCHK-1) (intake-3266, intake-3280). *Trigger:* Trigger: prefill TTFT on Q38FN/DS41 or np>=16 pure-CPU DS41 batched decode becomes a measured bottleneck AND a zero-leakage calibration pass clears P-KLD-1 + QUANT-LOOPCHK-1. *Basis:* Closed as dormant monitor: 0% gain at B=1 decode, 0 GiB VRAM saved, and severe upstream calibration/artifact defects.
- **M3 (`handoffs/active/numa-placement-and-contention.md`):** METRO activated-expert EP routing & ELDR multi-replica router (gated on 2nd GPU arrival or R>1.0x NPS4 EP=4) (intake-3267, intake-3281). *Trigger:* Trigger: 2nd MI210/GPU installed and stack reshuffle selects K>=2 independent TP=1 MoE replicas or R>1.0x EP=2/NPS4 EP=4 replicated experts. *Basis:* Closed as dormant monitor: hardware topology precondition (G>=2 with R>1.0x or K>=2 replicas) is not yet present.
- **M4 (`handoffs/active/kv-cache-program.md`):** OasisKV sparse lookahead KV prefetch & TokenDance/RelayCaching pure-attention cross-agent KV sharing (gated on pure-attention HBM saturation or multi-agent KPF-62 bottleneck) (intake-3260, intake-3273, intake-3274, intake-3282). *Trigger:* Trigger: pure-attention/MLA serving (DS41F/Qwen3-VL-30B-A3B) hits 64 GiB HBM KV saturation at N>=32 under an explicit lossy-KV waiver (OasisKV) or multi-agent pure-attention TTFT dominates KPF-62 (TokenDance/RelayCaching). *Basis:* Closed as dormant monitor: GDN hybrids block RoPE-shift methods and lossless TokenCake (P10) covers current MI210+DDR5 workloads.
- **M5 (`handoffs/active/routing-program.md`):** BridgeKV cross-model KV translation (PDF-only stage1-unverified; gated on HTML/code release + GDN recurrent-state support beating DFlash2) (intake-3240). *Trigger:* Trigger: verified HTML or open-source code release adds hybrid SSM/GDN state translation AND demonstrates quality/latency superiority over DFlash2 on MI210+EPYC. *Basis:* Closed as dormant monitor: unverified PDF-only status, zero code, and hard architectural gap on GDN hybrids.
- **K1 (`handoffs/active/speculative-decoding.md`):** RLD (intake-3239) & Variational Decoding (intake-3265) — overturned for EPYC runtime/DFlash2 replacement (intake-3239, intake-3265). *Basis:* Closed knowledge-only: both primary claims overturned for EPYC serving in Sweeps 1B and 3A.
- **K2 (`handoffs/active/deepseek-v41-flash-evaluation.md`):** SlimWise (intake-3250) & DEP (intake-3251) — static/pre-prefill lossy MoE pruning bounds (intake-3250, intake-3251). *Basis:* Closed knowledge-only: zero B=1 speedup, severe quality loss, and no code release.
- **K3 (`handoffs/active/cpu-decode-roofline-program.md`):** Zero-App OS / ZeroApp-2B (intake-3231/3232) & quarantined nanoattention X thread (intake-3230) (intake-3230, intake-3231, intake-3232). *Basis:* Closed knowledge-only: non-serving bare-metal AVX2 demo and unverified companion social thread.
- **K4 (`handoffs/active/quantization-and-low-bit.md`):** e-means (intake-3271) & h3-ncnn-vulkan non-planner video patterns (intake-3234) (intake-3271, intake-3234). *Basis:* Closed knowledge-only: non-EXL3 clustering domain and held video scope (transferable memory planner already in P9).
- **K5 (`handoffs/active/kv-cache-program.md`):** FastMAS/KVCOMM (intake-3276) & DroidSpeak (intake-3284) — multi-agent KV sharing negative close-out (intake-3276, intake-3284). *Basis:* Closed knowledge-only: superseded by offline BF16 merge (P11) and GDN-safe TokenCake offload (P10).

## Explicit Declines & Wave-Cap-4 / Anti-Bot Refusals
- **`RI-DEC01-26` (`git-coworktree` on ext4):** Declined for deployment on `/mnt/raid0/llm/worktrees` because `/dev/md127` is `ext4` (`FICLONE` returns `EOPNOTSUPP`), loopback XFS hits `EXDEV` across filesystems, and ignored `build*` trees are unshared. Reopen only if worktrees migrate to a native XFS `reflink=1` or btrfs volume. Operator disk-reclamation goal is fulfilled immediately by **`P15` (`PM-WORKTREE-DISK-RECLAIM-1`)**.
- **Unverified-Contract Compliance:** `intake-3230` (quarantined inline X thread) and `intake-3240` (PDF-only BridgeKV) remain `stage1-unverified`; **zero figures** from either entry are cited in this Stage-3 plan.
- **Refusal Log:** `https://openreview.net/forum?id=AGJomYSrUG` refused due to anti-bot challenge redirect (`openreview.net/challenge`). Wave Cap 4 closed cleanly after Sweep 4; all remaining secondary links are recorded in their bearing entries' `dive_corrections`.

## Steering Reconciliation (All 18 Verbatim Operator Notes)

| Seq | Disposition | Plan Ref | Grounded Reason |
|---:|---|---|---|
| 1 | `context-only` | — | Scoped the 19 submitted URLs + 1 quarantined inline text source (intake-3230), enforced External Content Quarantine, and executed all four Stage-2 sweeps cleanly through Wave Cap 4 (56 new entries intake-3229..3284 + 5 existing updates; 317/317 verified anchors). No handoffs/indices modified before Stage-3 approval. |
| 2 | `planned` | K3 | Persisted as quarantined stage1-unverified entry intake-3230 with locator_note (following intake-1351/1398/3186 precedent), reconciled claim-by-claim against primary repo intake-3229 (confirming Splash comparison & 28.6->27.7 ms exist only in the thread), and closed under K3 with zero thread-only numbers cited in Stage-3 plans. |
| 3 | `planned` | P4 | Verified arXiv v1 unchanged, updated intake-1400 without minting a duplicate, preserved all CDNA3-only/no-HSACO-rewrite limits, and mapped read-only --disasm-audit extension of check_hip_kernel_resources.py (f465e0aa) + Zen 5 llvm-mca companion to P4 (HIP-DISASM-WAITCNT-AUDIT-1). |
| 4 | `planned` | P1 | Updated intake-2753 on merged 5b1ba66b, proved C27-r3 dc7f6eb49 already avoids full F16 conversion at np4 (UP-FAROWS-HIP + KPF-41 FAROWS-INPLACE), caught 3 residual C27-r3 gaps, and synthesized PRs #32520/#31802/#31234/#30792 into P1 (FA-MMA-DEQ-D512-1) with 16c-KLD gating. |
| 5 | `planned` | P3 | Updated intake-3037 on merged 019951ec + folded fastdiv 0ad82ed9; caught live GPU sumrows.cu:19-47 bypass (mapped to P3 SHORTROW-HIP-WAVE64-1) AND live single-threaded Zen 5 CPU bug ggml-cpu/ops.cpp:1579 idling 95/96 cores (mapped to P2 CPU-SUMROWS-MT-AVX512-1). |
| 6 | `planned` | P6 | Dived intake-3229 + expanded qwegn (intake-3247) & codegraff (intake-3262): mapped single-sync HIP spec-dec pipelining & ring_cap=n_swa+block_size to P6 (DF2-SINGLE-SYNC-RING-1), inline relative-bias + compact MoE fusion to P5 (INK2-INLINE-BIAS-COMPACT-1), and MAP-Elites per-niche bit-exact archive to P7 (AKX-QD-NICHE-ARCHIVE-1). |
| 7 | `planned` | K3 | Filed intake-3231 & intake-3232 + cross-linked intake-3057; verified 256-bit AVX2 only (non-Zen-5), caught cold-vs-warm 142.8x comparison and missing eval JSON logs, and closed under K3 as a Zen 2 roofline data point and executable-oracle GRPO reference. |
| 8 | `planned` | P8 | Dived intake-3233 + MatX leaky_quantization (intake-3248); proved current -fa on (v_trans=false) is head-dim-blocked/immune and mapped the 3-test causality probe (coprime suffix-V intervention, prefix-vs-full flip/KL, parallel-vs-AR NLL gap) + FP16/BF16 diagonal rule for future <=4-bit token-axis V to P8 (KVQ-CAUSAL-LEAK-GATE-1). |
| 9 | `planned` | P9 | Dived intake-3234: confirmed Vulkan on Instinct is out of scope, mapped lifetime-based HBM/DDR5 memory budget dry-run planning into P9 (MOE-CACHE-KEEP-ELDR-1) for INF-77 hybrid MI210+DDR5 serving, and retained tiled VAE / FNV-1a modulation banks under K4 for OP-29/INF-79. |
| 10 | `planned` | P11 | Dived intake-3235 + super-adapter (3254), opencode-GGUF (3255), qwen-safeagents-plugin (3256), safeagents/atif-scan/judge-bench (3268/3269/3283), and Thinking Leakage (3257/3270). Proved runtime --lora disables LLAMA_QKV_CONCAT, ffn_up+gate+SwiGLU & Zen 5 repacking; mapped offline BF16 merge -> Q8_0 + OpenCode A/B + DFlash2 acceptance to P11, atif-scan/safeagents to P12, and debug_scorer.py stray-</think> bug fix to P13. |
| 11 | `planned` | P9 | Dived intake-3236 + empty keep-engine (3249) + SlimWise/DEP/ExFold/ELDR/METRO (3250/3251/3266/3267/3280/3281). Proved router masking fails KLD & bloats tokens up to +66% and DS41 75% still overflows 1x MI210; extracted KEEP's ridge predictor WITHOUT router masking (0.0000 KLD) + ELDR block-granular int8 counts into P9 (MOE-CACHE-KEEP-ELDR-1) on llama-moe-cache.cpp. |
| 12 | `planned` | M1 | Dived intake-3237 (v2), intake-3238, intake-3253 (safetensors header), and AttnRes (3252/3272). Public repo is dense Qwen3-only (0 GDN/MoE), uses 2x KV cache, and loses IMO-AnswerBench vs 8B SFT; mapped clean-room ~90-LOC GGML_OP_LOOPRES_MIX_NORM (preferring Table 5 zero-softmax loop-aware weights) to monitor M1 gated on LOOPED-QWEN38-K0-SMOKE GO. |
| 13 | `planned` | K1 | OVERTURNED as zero-overhead runtime guard in Sweep 1B (intake-3239): requires 4-8h 4x A800 random-depth SFT, trails vanilla LoopVL on 9/9 benchmarks at default depth, adds +1.4-4.8% TPOT with zero early-exit savings, and releases zero code. Closed under K1 (keep training-free LoopCD-Hidden + BeNice!). |
| 14 | `planned` | M5 | PDF-only arXiv paper (HTML 404, ar5iv 307->abs, no code repo); filed honestly as stage1-unverified / PARTIAL (intake-3240) with zero unverified numbers cited in Stage-3 plans. Structurally blocked on our 48-GDN hybrid Qwen3.8-27B and dominated by lossless DFlash2; retained as dormant monitor M5. |
| 15 | `planned` | P14 | Dived intake-3241/3242/3258: proved ZERO CUDA-only kernels and proved (S,z) is strictly read-only during generation (server-context.cpp:1093-1103 MTP/spec-dec disable is defensive — DFlash2 needs zero rollback!). Mapped MemRL dswap/dzero specificity diagnostic + zero-state HIP/CPU smoke on memt.gguf to P14 (MEM-DSWAP-BIAS-AUDIT-1). |
| 16 | `planned` | P10 | Dived RebaseKV paper+code (3243/3259) + expanded TokenDance/TokenCake/RelayCaching/KVCOMM/OasisKV/DroidSpeak (3260/3261/3273/3274/3275/3276/3282/3284). RoPE-shifted drafting fails on GDN hybrids (can_shift=false), but RebaseKV §7.1 EXACT_AGENTS format-fixer bypass + GDN-safe TokenCake tool-stall DDR5 offload map directly to P10 (KPF-TOKENCAKE-OFFLOAD-1). |
| 17 | `planned` | P12 | Dived intake-3244 and audited epyc-orchestrator tool_picker.py + prompt_stable_prefix (features.py:359) which already prevent per-turn prefix-KV thrash across 56 tools (~9,429 -> ~595 Root LM tokens); mapped offline Conformal Risk Control (CRC) calibration for ORCHESTRATOR_TOOL_SELECTOR into P12 (HARNESS-ATIF-SAFE-CRC-1). |
| 18 | `planned` | P15 | Dived intake-3245 + live /dev/md127 disk audit: confirmed ext4 (94% full, 238G free) returns EOPNOTSUPP on FICLONE and loopback XFS hits EXDEV; found 191 GiB across 259 worktree dirs with 79/131 /workspace worktrees already merged into HEAD. Mapped immediate 100-140 GiB merged-worktree reclamation sweep to P15 (PM-WORKTREE-DISK-RECLAIM-1). |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-DEC01-01 | intake-2753#record | Synthesize PRs #32520/#31802/#31234/#30792 into zero-extra-LDS nstages==0 Q8_0/Q4_0 MI210 MMA FA (D=512 & D=576/512 MLA) and fix 2 residual C27-r3 kv_rows guards | P1 / FA-MMA-DEQ-D512-1 |
| RI-DEC01-02 | intake-3037#record | Fix live single-threaded CPU bug in ggml_compute_forward_sum_rows_f32 (ops.cpp:1579) with thread partitioning and 16-row AVX-512 batching on Zen 5 E22 | P2 / CPU-SUMROWS-MT-AVX512-1 |
| RI-DEC01-03 | intake-3037#record | Fix C27-r3 sumrows.cu:19-47 bypass and 32-bit reduce_rows indexing, then port PR #33187 one-thread-per-row + fastdiv sweeping wave64 cutoffs ncols<=8 vs <=16 on MI210 | P3 / SHORTROW-HIP-WAVE64-1 |
| RI-DEC01-04 | intake-1400#record | Extend check_hip_kernel_resources.py (f465e0aa) with opt-in read-only --disasm-audit for gfx90a s_waitcnt/AGPR/VGPR and Zen 5 llvm-mca companion | P4 / HIP-DISASM-WAITCNT-AUDIT-1 |
| RI-DEC01-05 | intake-3247#record | Inline Inkling-2 relative bias in C27-r3 FA (-1.54 GiB/verify), lift fusion==nullptr in c27r3-mmid-compact for gate+up+SITU+Q8_1 + r(n) microbench, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0 | P5 / INK2-INLINE-BIAS-COMPACT-1 |
| RI-DEC01-06 | intake-3229#record | Collapse common/speculative.cpp:1700-2025 multi-sync round-trips into single-sync HIP pipelining, assert SWA ring_cap>=n_swa+block_size, and add O(K) lossless SpecFit depth stopper on hybrid DS41+DSpark | P6 / DF2-SINGLE-SYNC-RING-1 |
| RI-DEC01-07 | intake-3229#record | Implement per-niche MAP-Elites qualification archive with bit-exact/KLD admission, >=3 interleaved A/B rounds, and clean-room cluster-collapsed NonWinnerHoldout | P7 / AKX-QD-NICHE-ARCHIVE-1 |
| RI-DEC01-08 | intake-3233#record | Add 3-test KV-quant causality gate (coprime suffix-V intervention, prefix-vs-full flip/KL, MatX parallel-vs-AR NLL gap) with FP16/BF16 diagonal rule for future <=4-bit token-axis V | P8 / KVQ-CAUSAL-LEAK-GATE-1 |
| RI-DEC01-09 | intake-3236#record | Offline-fit zero-KLD KEEP ridge predictor r_p T (no router masking) + ELDR block-granular int8 counts on MCT1 traces to warm-seed ClassLRU crf, paired with h3-ncnn HBM/DDR5 lifetime budget estimator | P9 / MOE-CACHE-KEEP-ELDR-1 |
| RI-DEC01-10 | intake-3275#record | Replay GDN-safe TokenCake tool-stall DDR5 offload over C27-r3 prompt_save/KPF-RS-1 replacing blind cache_idle_slots churn, and add RebaseKV EXACT_AGENTS format-fixer bypass + logit-margin telemetry | P10 / KPF-TOKENCAKE-OFFLOAD-1 |
| RI-DEC01-11 | intake-3235#record | Offline BF16-merge Qwen3.8-27B super-adapter (:8083) & opencode-adapted (:8080) to Q8_0 (never runtime --lora), run qualified-task OpenCode A/B, and re-measure DFlash2 acceptance | P11 / HARNESS-ADAPTER-MERGE-EVAL-1 |
| RI-DEC01-12 | intake-3269#record | Port MIT atif-scan channel-typed tamper/code detectors + safeagents dual raw/decoded selfprotect (evaluated on frozen safeagents-judge-bench) and offline TRACE CRC calibration for tool_picker.py | P12 / HARNESS-ATIF-SAFE-CRC-1 |
| RI-DEC01-13 | intake-3270#record | Fix live stray-</think> and unclosed-<think> parser bug in debug_scorer.py:388-389,741 and wire MIT think-leakage MARKERS + frac_think_close_no_open telemetry lints | P13 / EV-THINKLEAK-PARSER-GUARD-1 |
| RI-DEC01-14 | intake-3242#record | Adopt MemT eval_v2.py dswap/dzero mode-bias check in MemRL evals and run bounded HIP/CPU build + zero-state/swapped-state recall verification on memt.gguf | P14 / MEM-DSWAP-BIAS-AUDIT-1 |
| RI-DEC01-15 | intake-3245#record | Execute dry-run-first safe cleanup of 79/131 already-merged worktrees and orphaned build* trees across /mnt/raid0/llm/worktrees and /workspace/.worktrees to reclaim 100-140 GiB on ext4 /dev/md127 | P15 / PM-WORKTREE-DISK-RECLAIM-1 |
| RI-DEC01-16 | intake-3237#record | Monitor LoopRes + AttnRes for clean-room GGML_OP_LOOPRES_MIX_NORM once INF-50 Gate K0 passes GO or a GDN/MoE LoopRes checkpoint releases | M1 |
| RI-DEC01-17 | intake-3266#record | Monitor ExFold for clean-room zero-leakage clipped [-4,4] prefill/np16-CPU folding gated on P-KLD-1 and QUANT-LOOPCHK-1 | M2 |
| RI-DEC01-18 | intake-3281#record | Monitor METRO activated-expert EP routing and ELDR multi-replica router until 2nd GPU lands or R>1.0x NPS4 EP=4 is evaluated | M3 |
| RI-DEC01-19 | intake-3282#record | Monitor OasisKV sparse lookahead KV prefetch and TokenDance/RelayCaching pure-attention KV sharing until pure-attention/MLA contexts saturate 64 GiB HBM or trigger KPF-62 | M4 |
| RI-DEC01-20 | intake-3240#record | Monitor BridgeKV (PDF-only unverified) until an anchorable HTML/code release adds hybrid SSM/GDN state translation beating lossless DFlash2 | M5 |
| RI-DEC01-21 | intake-3239#record | Retain RLD and Variational Decoding (intake-3265) as overturned negative references confirming LoopCD-Hidden and DFlash2 posture | K1 |
| RI-DEC01-22 | intake-3250#record | Retain SlimWise and DEP as lossy MoE pruning bounds justifying lossless warm-pinning over router masking | K2 |
| RI-DEC01-23 | intake-3231#record | Retain 06-zero-app-os/ZeroApp-2B as Zen 2 AVX2 roofline & KVM GRPO oracle reference and intake-3230 as quarantined inline reconciliation | K3 |
| RI-DEC01-24 | intake-3271#record | Retain e-means as non-EXL3 offline RAG-IVF note and h3-ncnn-vulkan tiled VAE/FNV-1a modulation banks for OP-29 | K4 |
| RI-DEC01-25 | intake-3276#record | Retain FastMAS/KVCOMM and DroidSpeak as negative multi-agent KV close-out on single-MI210 GDN hybrids | K5 |
| RI-DEC01-26 | intake-3245#record | Deploy git-coworktree reflink cloning on /mnt/raid0/llm/worktrees without migrating off ext4 | decline: /dev/md127 is ext4 where FICLONE returns EOPNOTSUPP, loopback XFS hits EXDEV across filesystems, and ignored build trees are unshared; reopen only if worktrees migrate to a native XFS reflink=1 or btrfs volume |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-1400",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-01 Dec 1 morning brief Stage-3: P4 HIP-DISASM-WAITCNT-AUDIT-1 read-only --disasm-audit extension of check_hip_kernel_resources.py (f465e0aa); CDNA3-only / HSACO-rewrite-declined limits preserved."
      ]
    },
    {
      "id": "intake-2753",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md",
        "handoffs/active/kernel-champion-and-promotion.md",
        "handoffs/active/kv-cache-program.md",
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-01 Dec 1 morning brief Stage-3: merged 5b1ba66b audited vs C27-r3 dc7f6eb49; P1 FA-MMA-DEQ-D512-1 closes residual kv_rows guards and synthesizes #31802/#31234/#30792."
      ]
    },
    {
      "id": "intake-3037",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md",
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-01 Dec 1 morning brief Stage-3: merged 019951ec + fastdiv 0ad82ed9 mapped to P2 CPU-SUMROWS-MT-AVX512-1 (live ops.cpp:1579 single-thread bug) and P3 SHORTROW-HIP-WAVE64-1 (sumrows.cu bypass + wave64 sweep)."
      ]
    },
    {
      "id": "intake-3057",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-01 Dec 1 morning brief Stage-3: 05-ebpf-jev unchanged; cross-linked to new 06-zero-app-os subproject intake-3231/3232."
      ]
    },
    {
      "id": "intake-3229",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md",
        "handoffs/active/autokernel-akx-program.md",
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P6 DF2-SINGLE-SYNC-RING-1 (single-sync HIP spec-dec + Lean 4 SWA ring proof), P7 AKX-QD-NICHE-ARCHIVE-1 (MAP-Elites bit-exact archive), P5 INK2-INLINE-BIAS-COMPACT-1."
      ]
    },
    {
      "id": "intake-3230",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K3: quarantined stage1-unverified inline X thread reconciled against primary repo intake-3229; Splash 1.7.4 and 28.6->27.7 ms claims absent from repo and excluded from Stage-3 plans."
      ]
    },
    {
      "id": "intake-3231",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K3: 256-bit AVX2 bare-metal OS (not Zen 5 AVX-512) with cold-vs-warm LCP comparison; retained as Zen 2 roofline bound and executable-oracle KVM GRPO reference."
      ]
    },
    {
      "id": "intake-3232",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K3: 2.50 GiB Q8_0 MiniCPM5-2B NVDIMM weights for x86-64 bare-metal demo have no EPYC serving consumer."
      ]
    },
    {
      "id": "intake-3233",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P8 KVQ-CAUSAL-LEAK-GATE-1 adds prefix-vs-full flip/KL and coprime suffix-V causality probe; current -fa on (v_trans=false) verified structurally immune."
      ]
    },
    {
      "id": "intake-3234",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: transferable graph-lifetime HBM/DDR5 budget planner routed to P9 MOE-CACHE-KEEP-ELDR-1; Vulkan on Instinct out of scope, tiled VAE/FNV-1a banks archived under K4 for OP-29."
      ]
    },
    {
      "id": "intake-3235",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P11 HARNESS-ADAPTER-MERGE-EVAL-1 (offline BF16 merge -> Q8_0 + qualified-task OpenCode A/B + DFlash2 acceptance; runtime --lora rejected on C27-r3 fusion evidence)."
      ]
    },
    {
      "id": "intake-3236",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P9 MOE-CACHE-KEEP-ELDR-1 extracts KEEP ridge predictor WITHOUT router masking (0.0000 KLD) to warm-seed ClassLRU crf; lossy router masking rejected on KLD/bloat/MI210-sizing evidence."
      ]
    },
    {
      "id": "intake-3237",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M1: dense-Qwen3-only LoopRes v2 (2x KV cache, loses IMO-AnswerBench vs 8B SFT); revisit for clean-room GGML_OP_LOOPRES_MIX_NORM only when INF-50 Gate K0 passes GO or GDN/MoE LoopRes checkpoint lands."
      ]
    },
    {
      "id": "intake-3238",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M1: NUS-HPC-AI-Lab/LoopRes code is dense-Qwen3-only with grid=(1,) Triton kernel; monitor for clean-room ggml lowering alongside intake-3237/3253."
      ]
    },
    {
      "id": "intake-3239",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K1: RLD overturned as zero-overhead runtime guard (requires 4-8h 4x A800 SFT, trails vanilla LoopVL on 9/9 benchmarks at default depth, zero code); keep LoopCD-Hidden + BeNice!."
      ]
    },
    {
      "id": "intake-3240",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M5: PDF-only stage1-unverified BridgeKV (no code, blocked on 48-GDN hybrid Qwen3.8-27B, superseded by lossless DFlash2); zero unverified figures cited."
      ]
    },
    {
      "id": "intake-3241",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P14 MEM-DSWAP-BIAS-AUDIT-1 verifies zero-state vs swapped-state recall on memt.gguf before any DFlash2 coexistence work."
      ]
    },
    {
      "id": "intake-3242",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P14 MEM-DSWAP-BIAS-AUDIT-1 uses verified finding (0 CUDA-only ops, strictly read-only (S,z) during generation) for bounded HIP/CPU build & recall audit while keeping MemRL primary."
      ]
    },
    {
      "id": "intake-3243",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P10 KPF-TOKENCAKE-OFFLOAD-1 adopts RebaseKV \u00a77.1 EXACT_AGENTS format-fixer bypass + Prop 3 free logit-margin monitor for A3B-PRESERVATION; RoPE-shifted drafting blocked on GDN hybrids."
      ]
    },
    {
      "id": "intake-3244",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P12 HARNESS-ATIF-SAFE-CRC-1 adds offline TRACE Conformal Risk Control (alpha=0.10 + breakage-loss) calibration to existing tool_picker.py / prompt_stable_prefix."
      ]
    },
    {
      "id": "intake-3245",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/coordination-and-churn-pipeline.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: git-coworktree declined on ext4 /dev/md127 (EOPNOTSUPP/EXDEV/ignored build trees), but host disk audit directly drove P15 PM-WORKTREE-DISK-RECLAIM-1 reclaiming 100-140 GiB from 79/131 merged worktrees."
      ]
    },
    {
      "id": "intake-3246",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P1 FA-MMA-DEQ-D512-1 uses #31802 audit (disabled at nstages==0, 66.53 KiB LDS overflow on MI210) to design zero-extra-LDS MI210 D=512 MMA FA loader."
      ]
    },
    {
      "id": "intake-3247",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P5 INK2-INLINE-BIAS-COMPACT-1 ports qwegn's uncaptured relative_inline_bias (-1.54 GiB/verify) and expert_compact_tiles fusion onto C27-r3."
      ]
    },
    {
      "id": "intake-3248",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P8 KVQ-CAUSAL-LEAK-GATE-1 adds MatX Test C parallel-vs-AR NLL gap (<=1e-4) and FP16/BF16 diagonal tile mandate for <=4-bit token-axis V."
      ]
    },
    {
      "id": "intake-3249",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: verified IST-DASLab/keep-engine is empty (0 commits); unblocked P9 MOE-CACHE-KEEP-ELDR-1 using local llama-moe-cache.cpp MCT1 traces directly."
      ]
    },
    {
      "id": "intake-3250",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K2: SlimWise delivers 0% B=1 bandwidth savings and hits 32K greedy timeouts without distillation; retained as lossy MoE pruning bound."
      ]
    },
    {
      "id": "intake-3251",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K2: DEP loses -19.0 pp on DeepSeek-V2.5-236B with no code release; retained as lossy pre-prefill MoE pruning bound."
      ]
    },
    {
      "id": "intake-3252",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M1: Block AttnRes (N~8, 5.5d I/O) is pretrain-only; monitor for clean-room ggml two-phase online-softmax + <=16K chunked prefill if AttnRes/LoopRes model lands."
      ]
    },
    {
      "id": "intake-3253",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M1: MIT oahzxl/LoopRes-Qwen3-1.7B safetensors header audited (522 tensors, 212 LoopRes vectors); retained as numerical oracle once INF-50 Gate K0 triggers GGML_OP_LOOPRES_MIX_NORM."
      ]
    },
    {
      "id": "intake-3254",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P11 HARNESS-ADAPTER-MERGE-EVAL-1 offline BF16-merges rank-96 super-adapter (0 GDN / 0 lm_head, 256 modules) for :8083 thinking-medium Q8_0 evaluation."
      ]
    },
    {
      "id": "intake-3255",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P11 HARNESS-ADAPTER-MERGE-EVAL-1 offline BF16-merges standalone F16 LoRA GGUF (trained thinking-off) for :8080 OpenCode Q8_0 evaluation."
      ]
    },
    {
      "id": "intake-3256",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P12 HARNESS-ATIF-SAFE-CRC-1 adopts qwen-safeagents-plugin's channel-typed Allowance pattern and harbor.debug_excepthook tamper checks."
      ]
    },
    {
      "id": "intake-3257",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P13 EV-THINKLEAK-PARSER-GUARD-1 fixes stray-</think> parsing and adds non-thinking RL leakage telemetry grounded in 2610.14270v1."
      ]
    },
    {
      "id": "intake-3258",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P14 MEM-DSWAP-BIAS-AUDIT-1 adopts eval_v2.py dswap/dzero mode-bias diagnostics and tracks Plan-A EMA centering gap vs llama.cpp-memt."
      ]
    },
    {
      "id": "intake-3259",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P10 KPF-TOKENCAKE-OFFLOAD-1 adopts EXACT_AGENTS bypass after auditing jiayujack/rebasekv's untimed proxy and GDN can_shift=false block."
      ]
    },
    {
      "id": "intake-3260",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M4: TokenDance (<TTSEP> hashing + 32-tok Master-Mirror diff) blocked on GDN hybrids; monitor for pure-attention/MLA KPF-62 host offload."
      ]
    },
    {
      "id": "intake-3261",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P10 KPF-TOKENCAKE-OFFLOAD-1 replays GDN-safe intra-agent tool-stall DDR5 offload and [0.05,0.30] critical-path reservation."
      ]
    },
    {
      "id": "intake-3262",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P7 AKX-QD-NICHE-ARCHIVE-1 adopts clean-room statistical_unit_id cluster collapse & NonWinnerHoldout invariants (AGPL-3.0 code strictly excluded)."
      ]
    },
    {
      "id": "intake-3263",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P1 FA-MMA-DEQ-D512-1 transplants PR #31234's zero-cp.async, zero-extra-LDS 4-thread ds_write_b128 loader into wave64 MFMA fattn-mma-f16.cuh."
      ]
    },
    {
      "id": "intake-3264",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md",
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: Expert Bytes r(n) bandwidth law grounds P5 1-layer MI210 microbench (c27r3-mmid-compact) and P6 calibrated O(K) depth stopper on hybrid DS41+DSpark."
      ]
    },
    {
      "id": "intake-3265",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K1: Variational Decoding overturned as AR/hybrid MTP alternative (from-scratch dense pretraining, lossy rho=0.94 verification, App. E.4 AR conversion fails); keep DFlash2."
      ]
    },
    {
      "id": "intake-3266",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M2: ExFold has +11% PPL, Appendix F transductive calibration leakage, and 0% B=1 decode gain; monitor only for clean-room zero-leakage prefill/np16-CPU probe."
      ]
    },
    {
      "id": "intake-3267",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P9 MOE-CACHE-KEEP-ELDR-1 extracts ELDR's lossless block-granular additive int8 expert-count cache for --cache-reuse; K-replica router deferred to M3 pending 2nd GPU."
      ]
    },
    {
      "id": "intake-3268",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P12 HARNESS-ATIF-SAFE-CRC-1 ports safeagents dual raw+decoded selfprotect, assistant-turn-excluded grounding, and asyncio.to_thread scanning into epyc-orchestrator."
      ]
    },
    {
      "id": "intake-3269",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P12 HARNESS-ATIF-SAFE-CRC-1 ports MIT atif-scan pure-Python stdlib channel-typed tamper/code detectors at zero LLM cost."
      ]
    },
    {
      "id": "intake-3270",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P13 EV-THINKLEAK-PARSER-GUARD-1 fixes live debug_scorer.py:388-389,741 stray-</think> bug and wires MIT think_leak_gen.MARKERS."
      ]
    },
    {
      "id": "intake-3271",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K4: e-means overturned for INF-80 EXL3/SHVQ (unweighted high-d Euclidean clustering, NVIDIA CuTe FP8); retained solely as offline Zen 5 RAG-IVF reference."
      ]
    },
    {
      "id": "intake-3272",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M1: MoonshotAI/Attention-Residuals contains only a 39-line naive snippet and no LICENSE; monitor cleanly alongside intake-3252."
      ]
    },
    {
      "id": "intake-3273",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M4: RelayCaching runs sequentially (2.6x TTFT growth A2->A5) and requires RoPE shifts blocked on GDN hybrids; monitor for pure-attention KPF-62 only."
      ]
    },
    {
      "id": "intake-3274",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M4: YingshengGeng/RelayCaching is pure PyTorch/HF with stubbed record_deep_layer_similarity; monitor clean-room _fused_deviation_select for pure-attention KPF-62 only."
      ]
    },
    {
      "id": "intake-3275",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P10 KPF-TOKENCAKE-OFFLOAD-1 maps pku-lemonade/TokenCake's Apache-2.0 event-driven offload onto C27-r3 prompt_save/--cache-ram + KPF-RS-1."
      ]
    },
    {
      "id": "intake-3276",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K5: FastMAS/KVCOMM has no LICENSE, zero serving engine integration, synthetic benchmark tokens, and RoPE shifts blocked on GDN hybrids."
      ]
    },
    {
      "id": "intake-3277",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P1 FA-MMA-DEQ-D512-1 adopts #30792's F16K/Q8V and D=512/576 MLA dispatch while rejecting its uncoalesced 1-thread/block inner loop (-77.5% Gemma-4 regression)."
      ]
    },
    {
      "id": "intake-3278",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/rocm-kernel-authoring.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P5 INK2-INLINE-BIAS-COMPACT-1 harvests MonoMoE's fused epilogue + Zen 5 #35g extension while rejecting FP8/TMA/184 KiB SMEM on MI210."
      ]
    },
    {
      "id": "intake-3279",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P6 DF2-SINGLE-SYNC-RING-1 distills SpecFit into a ~30-LOC O(K) zero-predictor lossless adaptive depth stopper on hybrid DS41+DSpark (-ncmoe 37)."
      ]
    },
    {
      "id": "intake-3280",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M2: Time-Rune/ExFold-MoE code audit confirmed Appendix F leakage, unbounded [-52.8,+98.8] scalars, static_norm speed-vs-quality swap, and CUB E<=256/topk<=8 limits; monitor clean-room clipped path only."
      ]
    },
    {
      "id": "intake-3281",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M3: METRO requires G>=2 EP ranks with R>1.0x expert replication (0% on 1x MI210 or DS41); monitor for 2nd GPU Q38FN/A3B at batch>=128 or NPS4 EP=4."
      ]
    },
    {
      "id": "intake-3282",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 M4: OasisKV is lossy (-6.66 pts AIME25 pass@8) and targets off-HBM pure-attention KV at N>=32; monitor behind explicit KLD waiver with hipMemcpyAsync + DFlash2 lookahead."
      ]
    },
    {
      "id": "intake-3283",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3: P12 HARNESS-ATIF-SAFE-CRC-1 adopts Apache-2.0 safeagents-judge-bench (661 test rows) as an offline static holdout fixture paired with cross-family gemma-4-26B judge (EV-6)."
      ]
    },
    {
      "id": "intake-3284",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Dec 1 Stage-3 K5: DroidSpeak disqualified on single-MI210 48-GDN hybrids (E-cache exceeds Q8_0 KV in 4 layers; offline BF16 merge eliminates cross-sibling handoff)."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Eliminate F16 KV scratch conversion and 2x HBM trips on MI210 gfx90a D=512 (Gemma-4 global) and D=576/512 (DS41 MLA) MMA Flash Attention and unlock RF7/np4 in-place Q8_0 kv_rows decode without overflowing CDNA2 64 KiB LDS.",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{fattn-mma-f16.cuh,fattn-gqa-verify.cu:909-1006,1825,1928-1929,fattn.cu:1662}; verified against PRs #32520 (5b1ba66b), #31802 (636c0079), #31234, #30792 (fbb6a26b).",
      "gap": "C27-r3 avoids full F16 conversion at np4 D=256 via UP-FAROWS-HIP/KPF-41, but (1) D=512/576 MMA FA still materializes ~0.5-1.0 GiB F16 KV scratch on MI210 because #31802 clamps nstages==0 to NONE and overflows 64 KiB LDS (66.53 KiB), (2) fattn-gqa-verify.cu:1825 hard-disables RF7 when rows!=nullptr, and (3) fattn.cu:1662 r7 parity rejects np4 n_q=1 Q8_0 D=256.",
      "operational_change": "Implement zero-extra-LDS register-to-LDS Q8_0/Q4_0 loader (#31234 4-thread unroll + gv7_deq4 + #30792 D=512/576 & F16K/Q8V dispatch) inside wave64 MFMA fattn-mma-f16.cuh and remove the 2 unnecessary kv_rows dispatch guards.",
      "benefit_direction": "Eliminates ~0.5-1.0 GiB F16 KV scratch and 2 HBM passes on D=512/576 MI210 FA while preserving 49.5-52.7 KiB <= 64 KiB LDS (zero Zen 5 change; CPU FA ops.cpp:9996 already uses direct quantized vec_dot) and <=0.0005 KLD parity.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Implementation on llama.cpp-experimental branch from C27-r3; isolated probe via test-backend-ops + check_hip_kernel_resources.py + paired 16c-KLD on MI210; production v10 remains frozen (promotion gated on OP-V11-PROMOTE).",
      "closure_basis": "Immediate MI210 kernel primitive retained; upstream #31802/#30792 slow/overflowing paths rejected cleanly."
    },
    "P2": {
      "project_objective": "Eliminate single-thread bottleneck on Zen 5 EPYC 9655 (Era E22 539 GB/s) for short-row SUM_ROWS operations emitted by DS41 and Inkling-2.",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cpu/ops.cpp:1579 (ggml_compute_forward_sum_rows_f32); intake-3037 (PR #33187 merged 019951ec).",
      "gap": "ggml_compute_forward_sum_rows_f32 explicitly returns on params->ith != 0, executing all SUM_ROWS work on 1 of 96 Zen 5 cores regardless of row count.",
      "operational_change": "Partition rows across OpenMP/ggml threads and batch 16 contiguous short rows (ncols <= 16) in ZMM AVX-512 registers with FP32 accumulation parity.",
      "benefit_direction": "Unlocks full 96-core / 539 GB/s E22 DDR5-5600 bandwidth for DS41/Inkling short-row SUM_ROWS while preserving exact FP32 summation order per row.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Implementation on llama.cpp-experimental; isolated probe requires scripts/session/preflight_membw.sh pass (E22 >=420 GB/s 96T) and test-backend-ops parity; production v10 stays frozen.",
      "closure_basis": "Immediate verified live CPU defect fix retained; independent of GPU short-row port (P3)."
    },
    "P3": {
      "project_objective": "Eliminate 93.75% wave64 lane waste on MI210 gfx90a for short-row soft_max and sum_rows in DS41 (deepseek41.cpp:678-684) and Inkling-2 (dflash-inkling2.cpp:250-252).",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{sumrows.cu:19-47,softmax.cu,reduce_rows.cuh:20}, src/models/{deepseek41.cpp:678-684,dflash-inkling2.cpp:250-252}; PR #33187 (019951ec + 0ad82ed9).",
      "gap": "C27-r3 launches 64-lane wavefronts per 4-column row (60/64 lanes idle), sumrows.cu:19-47 bypasses sum_rows_f32_cuda so a naive cherry-pick is dead code, and reduce_rows.cuh:20 uses 32-bit row*ncols indexing.",
      "operational_change": "Wire ggml_cuda_op_sum_rows through the short-row path, widen row*ncols to int64_t, and port one-thread-per-row + fastdiv broadcast-mask indexing with an empirical wave64 threshold sweep (8 vs 16).",
      "benefit_direction": "Eliminates wave64 underutilization on DS41 KV compression and Inkling-2 DSpark short-row reductions while preventing 32-bit index overflow.",
      "owner": "handoffs/active/autokernel-loop.md",
      "execution_conditions": "Implementation on llama.cpp-experimental; isolated MI210 microbenchmark + test-backend-ops; autonomous autokernel/loop/ daemon stays held (op-ak-hold).",
      "closure_basis": "Immediate MI210 port and bug fix retained; Metal/Vulkan siblings (#33189/#33197) declined."
    },
    "P4": {
      "project_objective": "Give kernel engineers a zero-GPU static diagnostic for s_waitcnt stalls, AGPR/VGPR pressure cliffs, and Zen 5 scheduling bottlenecks before spending GPU compute on manual kernel edits.",
      "implementation_ref": "epyc-inference-research@75edfa2f3 scripts/utils/check_hip_kernel_resources.py (commit f465e0aa, L916-1082 clang-offload-bundler unbundling); intake-1400 (AsmEvo v1 unchanged).",
      "gap": "check_hip_kernel_resources.py inspects NT_AMDGPU_METADATA register/LDS/scratch counts but does not inspect compiled ISA s_waitcnt barriers, v_accvgpr move density, or Zen 5 libggml-cpu.so llvm-mca port saturation.",
      "operational_change": "Add strictly read-only --disasm-audit and --cpu-mca-audit CLI flags (no HSACO binary rewriting, preserving intake-1400/AK-QL-8 limits).",
      "benefit_direction": "Surfaces compiler wait-state and register-cliff regressions statically in <10 s on CPU before launching paired MI210/Zen 5 benchmarks.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Non-inference Python tooling + unit tests in epyc-inference-research; zero GPU execution; op-ak-hold unaffected because no autonomous loop is started.",
      "closure_basis": "Read-only diagnostic primitive retained; AsmEvo HSACO binary rewriting remains declined per intake-1400."
    },
    "P5": {
      "project_objective": "Close the two highest-ROI remaining Inkling-2 / MoE kernel gaps on MI210 (8 MiB L2, 64 KiB LDS) and Zen 5 E22 DDR5-5600 identified across qwegn, Expert Bytes (2610.34440v1), and MonoMoE (2609.04244v1).",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 (GGML_CUDA_INK2_FUSE=1, c27r3-mmid-compact 2d0054710 mmvq.cu:4066); intakes 3229, 3247, 3264, 3278.",
      "gap": "C27-r3 still materializes 1.54 GiB/verify of F16 relative-bias masks across 48 visits at 32K T=8, c27r3-mmid-compact enforces fusion==nullptr (preventing fused gate+up+SITU+Q8_1 epilogue), and Zen 5 #35g L1d fusion only covers MXFP4.",
      "operational_change": "Compute relative bias inline in FA, lift fusion==nullptr in mmid-compact with a 20-min 1-layer r(n)=beta_dedup/beta_slot screen, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0.",
      "benefit_direction": "Eliminates 96+ launches and 1.54 GiB mask traffic per verify on MI210, raises r(n)->1 on MI210 8 MiB L2, and reduces DDR5-5600 intermediate traffic on Zen 5 MoE verify.",
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "execution_conditions": "Experimental branch from C27-r3; MI210 compute slot + E22 preflight_membw.sh for CPU arm; production v10 untouched.",
      "closure_basis": "Immediate dual-HW kernel screen retained; MonoMoE FP8/TMA/184 KiB SMEM design rejected as incompatible with MI210."
    },
    "P6": {
      "project_objective": "Cut per-cycle speculative dispatch latency on MI210 DFlash2/DSpark and prevent wasted high-cost draft verify steps on hybrid PCIe-offloaded DS41+DSpark without sacrificing lossless greedy parity.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 common/speculative.cpp:1700-2025 (L1884 llama_synchronize(ctx_dft)); intakes 3229 (nanoattention Lean 4 ring proof & single-sync pipeline), 3264 (Expert Bytes), 3279 (SpecFit).",
      "gap": "common/speculative.cpp executes 2-3 host-GPU syncs and host features_buf D2H/H2D transfers per cycle, lacks an explicit ring_cap >= n_swa + block_size assertion for speculative SWA commits, and verifies fixed draft lengths on hybrid DS41 regardless of incremental expert-byte cost.",
      "operational_change": "Pipeline Verify+Accept+Commit+Propose behind one HIP stream sync for greedy single-slot, assert SWA ring sizing, and add a ~30-LOC O(K) calibrated-time depth stopper in DSpark.",
      "benefit_direction": "Reduces host-GPU synchronization overhead (~0.5-1.5 ms/cycle) on MI210, prevents silent SWA ring overwrite bugs, and improves hybrid DS41+DSpark tok/s at zero quality loss.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental branch from C27-r3; bounded MI210 greedy parity + latency probe; production v10 stays frozen.",
      "closure_basis": "Immediate lossless speculative pipelining & adaptive depth packet retained; lossy Variational Decoding (intake-3265) closed under K1."
    },
    "P7": {
      "project_objective": "Stop context-dependent kernel wins in C26/C27 (short vs 32K context, MI210 vs Zen 5) from being discarded or mis-promoted by a single global champion scalar.",
      "implementation_ref": "epyc-root@d5a7bb942 data/c26-campaign-20261130/; intakes 3229 (nanoattention docs/QD.md) and 3262 (codegraff learn_tournament.zig clean-room invariants; AGPL-3.0 code excluded).",
      "gap": "Current C26/C27 keep-gate collapses multi-context/multi-device telemetry into one champion decision without per-niche elites, interleaved spread thresholds, or cluster-collapsed NonWinnerHoldout checks.",
      "operational_change": "Build a deterministic offline MAP-Elites niche-archive scorer and replay it over retained C26/C27 campaign artifacts.",
      "benefit_direction": "Eliminates false kernel rejections/promotions across prompt-length and device niches with zero GPU compute cost.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Non-inference Python tooling + offline replay on retained C26/C27 logs; op-ak-hold remains respected (no autonomous search loop launched); strict clean-room implementation (zero AGPL-3.0 code).",
      "closure_basis": "Immediate offline qualification primitive retained; autonomous loop stays held under op-ak-hold."
    },
    "P8": {
      "project_objective": "Prevent silent future-token quantization leakage from breaking causal prefix/full-sequence parity in any future token-axis or <=4-bit KV cache quantization on MI210 or Zen 5.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 src/llama-model.cpp:2456 (attn_v_trans=!cparams.flash_attn), src/llama-kv-cache.cpp:1489-1496; intakes 3233 (2611.36044v1) and 3248 (matx.com/research/leaky_quantization).",
      "gap": "Current INF-80 KLD gates measure perplexity/KL on fixed full sequences only, which can miss future-token scale leakage (MatX proved leaky MXFP4 looks better in parallel NLL 2.56 while failing AR 2.66).",
      "operational_change": "Implement the 3-test causality probe with a planted leaky-scale negative control so any future token-axis V quantization (MI210 MFMA i8 or Zen 5 AVX-512 VNNI) must prove <=1e-4 AR-vs-parallel gap.",
      "benefit_direction": "Guarantees zero silent causality violations in low-bit KV research with zero runtime overhead on current head-dim-blocked -fa on serving.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Non-inference test harness + synthetic negative-control verification; live GPU/CPU invocation runs only when evaluating a new KV-quant kernel.",
      "closure_basis": "Immediate reusable causality gate retained; current head-dim-blocked Q8_0/Q4_0 KV verified structurally immune."
    },
    "P9": {
      "project_objective": "Improve MI210 64 GiB HBM + 1.13 TB EPYC DDR5 hybrid MoE cache hit rate without incurring KEEP's KLD degradation, token bloat (+5-66%), or 1.4-1.6 s PCIe bulk pre-warm stall.",
      "implementation_ref": "llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp:25-235 (ClassLRU crf), 640-700 (MCT1 traces); intakes 3236 (KEEP), 3249 (keep-engine empty repo), 3267 (ELDR v3), 3234 (h3-ncnn-vulkan memory_budget.cpp).",
      "gap": "llama-moe-cache.cpp ClassLRU starts cold on every request and lacks a prefill-conditioned lossless warm-seeder, block-granular --cache-reuse count persistence, and graph-lifetime HBM/DDR5 dry-run budget estimator.",
      "operational_change": "Fit and replay r_p T warm-seeding + ELDR int8 block counts offline against retained MCT1 traces (zero router masking) and build the HBM/DDR5 lifetime budget dry-run estimator.",
      "benefit_direction": "Raises HBM expert hit rate on hybrid MI210+DDR5 serving with 0.0000 KLD and 0.00 s pre-warm stall (declined for pure-CPU E22 DS41 serving where active expert bytes are unchanged).",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Non-inference offline trace replay & estimator build; live llama-moe-cache C++ wiring gated on C24-MOE-CACHE-CPUSHARE-SMOKE verdict.",
      "closure_basis": "Immediate zero-KLD replay & budget primitive retained; lossy KEEP router masking, SlimWise, and DEP declined/closed under K2."
    },
    "P10": {
      "project_objective": "Eliminate blind synchronous cache_idle_slots PCIe churn on MI210 (24 GB/s -> 1.13 TB DDR5) during agent tool stalls without breaking GDN recurrent states, and fix A3B-PRESERVATION's 1/4 acceptance (0/4 strict PFXC) on format-fixing roles.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 tools/server/server-context.cpp:582-625,3769-3803, llama-memory-recurrent.cpp:832 (can_shift=false); artifacts/analysis/v11-currentboot-20261128/A3B-PRESERVATION.md; intakes 3243, 3259, 3261, 3275.",
      "gap": "C27-r3 cache_idle_slots synchronously dumps idle slots over PCIe without tool-duration windowing or critical-path reservation, and A3B-PRESERVATION applies prefix reuse uniformly even to format-fixing roles that suffer literal-wrapper hijack.",
      "operational_change": "Replay TokenCake event-driven DDR5 offload policy (zero RoPE shift, 100% GDN-safe with KPF-RS-1) and enforce EXACT_AGENTS routing + Prop 3 free logit-margin monitoring on format-fixing roles.",
      "benefit_direction": "Cuts PCIe preemption thrash during multi-turn tool calls on MI210+DDR5 and lifts A3B-PRESERVATION strict acceptance while preserving zero-shift GDN correctness.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Non-inference offline trace replay + orchestrator policy wiring behind default-False feature flag (heterogeneous-slot-fabric-residency launch-only hold does not block individual boxes).",
      "closure_basis": "Immediate GDN-safe offload replay & format-fixer bypass retained; RoPE-shifted RebaseKV/RelayCaching/TokenDance/OasisKV deferred under M4; KVCOMM/DroidSpeak closed under K5."
    },
    "P11": {
      "project_objective": "Determine whether Apache-2.0 harness-trained RL LoRAs on our exact Qwen3.8-27B base improve OpenCode task accuracy and cut tool calls without breaking MI210/Zen 5 fusion or DFlash2 speculative acceptance.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 src/models/qwen35.cpp:590, ggml-cuda.cu:1888, llama-adapter.cpp:337-350; intakes 3235, 3254 (0 GDN / 0 lm_head, 256 modules), 3255 (standalone F16 LoRA GGUF, thinking-off).",
      "gap": "No harness-adapted Qwen3.8-27B checkpoint has been merged offline to Q8_0 or measured under our OpenCode harness and DFlash2 drafter; naive runtime --lora breaks critical MI210/Zen 5 kernel fusions.",
      "operational_change": "Merge offline in BF16 on CPU, requantize to Q8_0, and execute a bounded paired A/B screen on qualified held-out tasks plus DFlash2 acceptance telemetry.",
      "benefit_direction": "Tests +8 to +16 pp agentic pass@1 and -31% to -56% tool-call reduction at 0% kernel-fusion penalty on MI210 and Zen 5, while catching any DFlash2 acceptance drop before activation.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Offline BF16 merge on EPYC CPU + bounded MI210 keeper smoke slot; live serving switch gated on paired A/B + DFlash2 acceptance + thinking-leakage parity.",
      "closure_basis": "Immediate controlled merge-and-eval probe retained; runtime --lora deployment explicitly rejected on dual-HW evidence."
    },
    "P12": {
      "project_objective": "Harden orchestrator tool-call safety/anti-tamper auditing at zero LLM cost (~10-20 ms CPU) and certify tool-schema pruning risk in tool_picker.py without breaking prefix-KV caching.",
      "implementation_ref": "epyc-orchestrator@d451cadc9 src/prompt_builders/tool_picker.py, src/features.py:359 (prompt_stable_prefix), orchestration/tool_registry.yaml (56 tools); intakes 3244 (TRACE), 3256 (qwen-safeagents-plugin), 3268 (safeagents), 3269 (atif-scan), 3283 (safeagents-judge-bench).",
      "gap": "epyc-orchestrator lacks channel-typed ARGUMENTS/PAYLOAD tamper scanning (atexit/excepthook/escape smuggling) and assistant-turn-excluded grounding, and tool_picker.py lacks distribution-free conformal risk calibration (CRC).",
      "operational_change": "Embed deterministic stdlib atif-scan/selfprotect checks in-process via asyncio.to_thread (no extra proxy hop) and add offline CRC calibration to ORCHESTRATOR_TOOL_SELECTOR behind default-False feature flags.",
      "benefit_direction": "Closes Unicode-escape and grader-tamper blind spots with zero GPU overhead and certifies prefix-token pruning risk under existing prompt_stable_prefix.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Non-inference code-only orchestrator work behind default-False flags (permitted under 2026-11-29 Reset Directive); live activation gated on post-reshuffle evaluation; note safeagents-judge-bench has 0 exfiltration rows so kernel/unshare egress boundaries stay mandatory.",
      "closure_basis": "Immediate non-inference safety & CRC calibration primitive retained."
    },
    "P13": {
      "project_objective": "Eliminate silent eval-scoring corruption when RL-trained or thinking-off models emit stray </think> or truncated unclosed <think> blocks.",
      "implementation_ref": "epyc-orchestrator@d451cadc9 scripts/benchmark/debug_scorer.py:388-389,741; intakes 3257 (2610.14270v1) and 3270 (WenxuanZhu1103/think-leakage MIT).",
      "gap": "debug_scorer.py strips only paired <think>...</think>, leaving pre-</think> reasoning or unclosed <think> tokens inside scored answers and omitting thinking-leakage telemetry.",
      "operational_change": "Patch debug_scorer.py to handle asymmetric/unclosed think tags cleanly and add zero-cost MIT reflection-marker + stray-close telemetry counters.",
      "benefit_direction": "Prevents false scorer failures and detects hidden RL thinking leakage on :8080/:8070 thinking-off evals at zero inference cost.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Non-inference scorer bugfix + unit/replay tests in epyc-orchestrator; immediate fix permitted under Act, Don't Defer.",
      "closure_basis": "Confirmed live scorer defect fixed and retained."
    },
    "P14": {
      "project_objective": "Give MemRL a rigorous counterfactual specificity diagnostic (dswap/dzero) and settle the open MemT sidecar-memorization question before spending GPU cycles wiring MemT alongside DFlash2.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/memory-program.md; kabedayo/llama.cpp-memt@60a5fc44 (server-context.cpp:1093-1103 proving read-only generation state & 0 CUDA-only ops); intakes 3241, 3242, 3258 (Plan-A EMA centering update).",
      "gap": "MemRL evaluations lack automated dswap/dzero mode-bias checks, and MemT's withheld dev-200 episodes + 20% empty-state answering leave sidecar memorization unverified while llama.cpp-memt omits the 2026-11-30 Plan-A EMA centering buffers.",
      "operational_change": "Add dswap/dzero diagnostics to MemRL evals and run a bounded zero-state/swapped-state verification of memt.gguf on CPU/HIP.",
      "benefit_direction": "Improves MemRL evaluation rigor immediately and gates any MemT+DFlash2 integration on verified live-state recall rather than sidecar priors.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Non-inference MemRL diagnostic + bounded CPU/HIP build check; MemRL remains primary; DFlash2 coexistence probe fires only if live-minus-empty recall clears +30 pp.",
      "closure_basis": "Immediate diagnostic & bounded verification retained; MemT production integration remains trigger-gated."
    },
    "P15": {
      "project_objective": "Reclaim critical disk headroom on /dev/md127 (3.3T/3.7T = 94% used, 238G free) in response to the operator's worktree disk reclamation question.",
      "implementation_ref": "Host live df -Th /mnt/raid0/llm/worktrees (/dev/md127 ext4, 151 GiB across 226 dirs + 40 GiB /workspace/.worktrees across 33 dirs, 79/131 merged into HEAD d5a7bb942); intake-3245 (git-coworktree reflink_linux.go:142).",
      "gap": "git-coworktree returns EOPNOTSUPP on ext4, hits EXDEV across a loopback XFS mount, and cannot deduplicate ignored build* trees (>=13 GiB); meanwhile 79 already-merged worktrees sit unreclaimed on disk.",
      "operational_change": "Execute a verified dry-run-first git worktree remove sweep over merged, clean worktrees and stale orphaned build trees instead of deploying reflink tooling on ext4.",
      "benefit_direction": "Frees 100-140 GiB immediately on /dev/md127 with zero filesystem migration risk and zero data loss.",
      "owner": "handoffs/active/coordination-and-churn-pipeline.md",
      "execution_conditions": "Non-inference host hygiene script; dry-run manifest reviewed first; never use --force, git worktree prune, or git gc; skip locked/dirty/unmerged worktrees.",
      "closure_basis": "Immediate safe reclamation retained; git-coworktree declined on ext4 (reopen only if worktrees migrate to a native XFS reflink=1 or btrfs volume)."
    },
    "M1": {
      "project_objective": "Prepare looped-transformer attention-residual serving readiness for INF-50 without spending engineering effort before looped Qwen3.8 clears Gate K0.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 convert_hf_to_gguf.py; NUS-HPC-AI-Lab/LoopRes@3e94a59d (dense Qwen3 only); oahzxl/LoopRes-Qwen3-1.7B@cf7ff6bf (522 tensors, 212 LoopRes vectors); MoonshotAI/Attention-Residuals@85e22310 (pseudocode only, no LICENSE).",
      "gap": "Public LoopRes supports dense Qwen3 only (zero Qwen3.5 GDN / MoE), doubles KV cache per token, and loses IMO-AnswerBench vs 8B SFT; AttnRes repo ships zero kernels.",
      "operational_change": "Dormant monitor prose only; no active checkbox until trigger fires.",
      "benefit_direction": "When triggered, ~90-LOC fused GGML_OP_LOOPRES_MIX_NORM (preferring Table 5 zero-softmax static loop-aware weights) verified against oahzxl/LoopRes-Qwen3-1.7B avoids Triton BLOCK=next_pow2 37.5% waste and grid=(1,) MI210 underutilization.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger: INF-50 LOOPED-QWEN38-K0-SMOKE passes GO with DFlash2 amortization OR an open-weight Qwen3.5/GDN or MoE LoopRes/AttnRes checkpoint is released.",
      "closure_basis": "Closed as dormant monitor: no active Qwen3.5/MoE LoopRes model exists today and Gate K0 has not passed."
    },
    "M2": {
      "project_objective": "Track training-free MoE expert folding for Q38FN/DS41 prefill (ExFold-P3/P4) and opt-in np=16 pure-CPU DS41 batched decode while rejecting contaminated/unbounded upstream artifacts.",
      "implementation_ref": "Time-Rune/ExFold-MoE@f81bf72e (Appendix F IFEval/IFBench leakage, unbounded [-52.8,+98.8] .pt scalars, NVIDIA CUB kExperts=256/kMaxTopK=8); intakes 3266, 3280.",
      "gap": "Upstream ExFold fails zero-KLD (+11% PPL), leaks benchmark prompts into calibration, swaps static_norm D32 speed against dynamic D64 quality, and hardcodes E<=256/topk<=8 (breaking DS41 E=384 and Q38FN E=512, topk=10).",
      "operational_change": "Dormant monitor prose only; no active checkbox until clean-room clipped [-4,4] PairwiseScalarStats calibration is prioritized after P9.",
      "benefit_direction": "Could cut prefill MoE FLOPs ~50% (both MI210 and Zen 5) and cap np=16 pure-CPU DS41 active expert union if clean calibration clears P-KLD-1 and QUANT-LOOPCHK-1.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Trigger: prefill TTFT on Q38FN/DS41 or np>=16 pure-CPU DS41 batched decode becomes a measured bottleneck AND a zero-leakage calibration pass clears P-KLD-1 + QUANT-LOOPCHK-1.",
      "closure_basis": "Closed as dormant monitor: 0% gain at B=1 decode, 0 GiB VRAM saved, and severe upstream calibration/artifact defects."
    },
    "M3": {
      "project_objective": "Preserve multi-rank EP and multi-replica MoE routing designs for the post-2nd-GPU stack reshuffle without premature single-GPU work.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/CURRENT-CAMPAIGN.md (1x MI210 today, 2nd GPU pending); intakes 3267 (ELDR v3) and 3281 (METRO).",
      "gap": "METRO collapses to no-op at G=1 (1x MI210) or R=1.0x (DS41 on 2x MI210); ELDR K-worker clustering yields 0% on a single GPU or pooled TP=2/EP=2.",
      "operational_change": "Dormant monitor prose only; single-MI210 lossless int8 block count cache from ELDR is already extracted immediately into P9.",
      "benefit_direction": "On 2x MI210 with R>1.0x replicated Q38FN/A3B at batch>=128 (METRO) or K=2 independent TP=1 replicas (ELDR), cuts activated experts and TPOT without KLD loss.",
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "execution_conditions": "Trigger: 2nd MI210/GPU installed and stack reshuffle selects K>=2 independent TP=1 MoE replicas or R>1.0x EP=2/NPS4 EP=4 replicated experts.",
      "closure_basis": "Closed as dormant monitor: hardware topology precondition (G>=2 with R>1.0x or K>=2 replicas) is not yet present."
    },
    "M4": {
      "project_objective": "Retain off-HBM sparse KV prefetch (OasisKV) and pure-attention cross-agent KV sharing (TokenDance/RelayCaching) for future pure-attention/MLA workloads without jeopardizing GDN correctness or lossless KLD gates.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 llama-memory-recurrent.cpp:832 (can_shift=false); intakes 3260 (TokenDance), 3273/3274 (RelayCaching), 3282 (OasisKV).",
      "gap": "TokenDance and RelayCaching rely on RoPE shifts blocked on GDN hybrids; OasisKV is lossy (-6.66 pts AIME25 pass@8) and only needed when pure-attention KV overflows 64 GiB HBM at N>=32.",
      "operational_change": "Dormant monitor prose only; GDN-safe lossless tool-stall offload and format-fixer exact routing are already routed to P10.",
      "benefit_direction": "Provides 5.6-6.7x diff-compressed host offload (TokenDance) or pinned-DMA sparse HBM extension (OasisKV, 3.99 MB/step/req over 24 GB/s PCIe) when pure-attention/MLA concurrency saturates 64 GiB HBM.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Trigger: pure-attention/MLA serving (DS41F/Qwen3-VL-30B-A3B) hits 64 GiB HBM KV saturation at N>=32 under an explicit lossy-KV waiver (OasisKV) or multi-agent pure-attention TTFT dominates KPF-62 (TokenDance/RelayCaching).",
      "closure_basis": "Closed as dormant monitor: GDN hybrids block RoPE-shift methods and lossless TokenCake (P10) covers current MI210+DDR5 workloads."
    },
    "M5": {
      "project_objective": "Track asymmetric large-prefill/small-decode KV translation as a routing alternative only if it becomes verifiable and supports hybrid recurrent architectures.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/routing-program.md; intake-3240 (arXiv:2611.11761v1 PDF-only, stage1-unverified \u2014 zero numbers cited in plan); intake-1081.",
      "gap": "Source is PDF-only with no public code repo (unanchored under anchor gate), lacks recurrent-state support for our 48-GDN Qwen3.8-27B and hybrid MoE models, and sacrifices exact target distribution unlike DFlash2.",
      "operational_change": "Dormant monitor prose only; no numbers cited from stage1-unverified intake-3240.",
      "benefit_direction": "Would only justify evaluation if a verified release handles hybrid GDN+FA states and beats lossless DFlash2 latency/quality Pareto frontier.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Trigger: verified HTML or open-source code release adds hybrid SSM/GDN state translation AND demonstrates quality/latency superiority over DFlash2 on MI210+EPYC.",
      "closure_basis": "Closed as dormant monitor: unverified PDF-only status, zero code, and hard architectural gap on GDN hybrids."
    },
    "K1": {
      "project_objective": "Document why neither RLD nor Variational Decoding replaces training-free LoopCD-Hidden or lossless DFlash2 in INF-50.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/speculative-decoding.md; intakes 3239 (RLD) and 3265 (2610.26693v1).",
      "gap": "RLD requires 4-8h 4x A800 SFT, degrades 9/9 benchmarks at default depth, adds TPOT overhead with zero early-exit savings, and ships no code; Variational Decoding is from-scratch dense pretraining with lossy verification (App. E.4 proves AR conversion fails).",
      "operational_change": "Knowledge-only retention in deep-dive & intake metadata; no active task.",
      "benefit_direction": "Prevents wasted engineering on training-heavy or lossy alternatives to DFlash2 and LoopCD-Hidden.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "No execution needed; reopen only if training-free runtime stabilization or lossless AR-converted parallel drafting is published.",
      "closure_basis": "Closed knowledge-only: both primary claims overturned for EPYC serving in Sweeps 1B and 3A."
    },
    "K2": {
      "project_objective": "Retain empirical failure bounds of static and pre-prefill lossy MoE expert pruning to justify P9's zero-KLD warm-pinning posture.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/deepseek-v41-flash-evaluation.md; intakes 3250 (SlimWise) and 3251 (DEP).",
      "gap": "SlimWise saves 0% bandwidth at B=1 and hits 32K timeouts without 6h 4x B200 distillation; DEP drops -19.0 pp on DeepSeek-V2.5-236B and releases no code; both still overflow 1x MI210 on DS41.",
      "operational_change": "Knowledge-only retention; no implementation task.",
      "benefit_direction": "Documents why EPYC rejects lossy MoE expert pruning in favor of lossless warm-pinning (P9).",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "No execution; reference only for future MoE tiering reviews.",
      "closure_basis": "Closed knowledge-only: zero B=1 speedup, severe quality loss, and no code release."
    },
    "K3": {
      "project_objective": "Preserve Zen 2 AVX2 NASM vs GCC -O3 reference bounds, executable-oracle KVM GRPO methodology, and quarantined inline thread reconciliation without contaminating Zen 5 E22 or Stage-3 citations.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/cpu-decode-roofline-program.md; alesha-pro/llm.asm@02ac9694 (zapp_llm.asm 256-bit AVX2); intake-3230 (quarantined inline paste).",
      "gap": "06-zero-app-os uses 256-bit AVX2 (not Zen 5 AVX-512 VNNI), compares cold non-cached GCC vs warm LCP-cached NASM, and omits eval JSON logs; intake-3230 carries unverified thread-only claims (Splash 1.7.4 / 28.6->27.7 ms) absent from intake-3229.",
      "operational_change": "Knowledge-only retention; zero runtime code adopted and zero unverified intake-3230 figures cited.",
      "benefit_direction": "Prevents Zen 2 AVX2 numbers from being mis-cited on Zen 5 E22 and keeps executable-oracle GRPO as an eval-tower reference.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "No execution; archival reference only.",
      "closure_basis": "Closed knowledge-only: non-serving bare-metal AVX2 demo and unverified companion social thread."
    },
    "K4": {
      "project_objective": "Record e-means non-applicability to EXL3/SHVQ weight quantization and archive h3-ncnn-vulkan tiled VAE / FNV-1a modulation banks for OP-29/INF-79.",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/quantization-and-low-bit.md, handoffs/active/model-evaluation-queue.md (OP-29 open); intakes 3271 (e-means) and 3234 (h3-ncnn-vulkan@c416e9d9).",
      "gap": "e-means targets high-d (d=96..3072) unweighted Euclidean clustering with NVIDIA CuTe FP8 kernels (inapplicable to EXL3 trellis / low-d Hessian VQ and unsupported on MI210); Vulkan on Instinct is out of scope while OP-29 video download stays on hold.",
      "operational_change": "Knowledge-only retention (h3-ncnn's transferable HBM/DDR5 lifetime planner is already extracted into P9).",
      "benefit_direction": "Prevents misapplying embedding k-means to EXL3 and preserves tiled VAE + FNV-1a constant-bank patterns if OP-29 opens.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "No execution; revisit video tiling patterns only if operator lifts OP-29.",
      "closure_basis": "Closed knowledge-only: non-EXL3 clustering domain and held video scope (transferable memory planner already in P9)."
    },
    "K5": {
      "project_objective": "Close the 7-system cross-agent KV sharing comparison by documenting why KVCOMM code and DroidSpeak are disqualified on EPYC single-MI210 GDN hybrids.",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 llama-memory-recurrent.cpp:832 (can_shift=false); FastMAS/KVCOMM@48ca0b37 (no LICENSE); intake-3284 (DroidSpeak v4).",
      "gap": "KVCOMM has no LICENSE, zero serving engine integration, synthetic benchmark tokens, and RoPE shifts blocked on GDN; DroidSpeak fails on 48-layer GDN hybrids where LoRAs mutate all 64 MLP layers, E-cache exceeds Q8_0 KV in 4 layers, and offline BF16 merge into one server eliminates cross-sibling handoff.",
      "operational_change": "Knowledge-only closure; actionable GDN-safe offload and format-fixer bypass are already in P10.",
      "benefit_direction": "Prevents future re-litigation of RoPE-shift or E-cache multi-sibling KV transfer on GDN hybrids.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "No execution; archival close-out of 7-system KV sharing matrix.",
      "closure_basis": "Closed knowledge-only: superseded by offline BF16 merge (P11) and GDN-safe TokenCake offload (P10)."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-2753#record",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{fattn-mma-f16.cuh,fattn-gqa-verify.cu:909-1006,1825,1928-1929,fattn.cu:1662}; verified against PRs #32520 (5b1ba66b), #31802 (636c0079), #31234, #30792 (fbb6a26b).",
      "mechanism": "Implement zero-extra-LDS nstages==0 Q8_0/Q4_0 KV loader in C27-r3 fattn-mma-f16.cuh (D=512 & D=576/512 MLA) and fix 2 residual kv_rows guards",
      "consumer": "handoffs/active/rocm-kernel-authoring.md",
      "application": "Synthesize PRs #32520/#31802/#31234/#30792 into zero-extra-LDS nstages==0 Q8_0/Q4_0 MI210 MMA FA (D=512 & D=576/512 MLA) and fix 2 residual C27-r3 kv_rows guards",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-01"
      ],
      "basis": "C27-r3 avoids full F16 conversion at np4 D=256 via UP-FAROWS-HIP/KPF-41, but (1) D=512/576 MMA FA still materializes ~0.5-1.0 GiB F16 KV scratch on MI210 because #31802 clamps nstages==0 to NONE and overflows 64 KiB LDS (66.53 KiB), (2) fattn-gqa-verify.cu:1825 hard-disables RF7 when rows!=nullptr, and (3) fattn.cu:1662 r7 parity rejects np4 n_q=1 Q8_0 D=256."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-3037#record",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cpu/ops.cpp:1579 (ggml_compute_forward_sum_rows_f32); intake-3037 (PR #33187 merged 019951ec).",
      "mechanism": "Fix live single-threaded ggml_compute_forward_sum_rows_f32 (ops.cpp:1579 idling 95/96 Zen 5 cores) with thread partitioning + 16-row AVX-512 batching",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Fix live single-threaded CPU bug in ggml_compute_forward_sum_rows_f32 (ops.cpp:1579) with thread partitioning and 16-row AVX-512 batching on Zen 5 E22",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-02"
      ],
      "basis": "ggml_compute_forward_sum_rows_f32 explicitly returns on params->ith != 0, executing all SUM_ROWS work on 1 of 96 Zen 5 cores regardless of row count."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-3037#record",
      "implementation_ref": "epyc-root@d5a7bb942; llama.cpp-experimental@dc7f6eb49 ggml/src/ggml-cuda/{sumrows.cu:19-47,softmax.cu,reduce_rows.cuh:20}, src/models/{deepseek41.cpp:678-684,dflash-inkling2.cpp:250-252}; PR #33187 (019951ec + 0ad82ed9).",
      "mechanism": "Fix C27-r3 sumrows.cu:19-47 bypass & 32-bit reduce_rows indexing and port PR #33187 one-thread-per-row + fastdiv sweeping wave64 ncols<=8 vs <=16 on MI210",
      "consumer": "handoffs/active/autokernel-loop.md",
      "application": "Fix C27-r3 sumrows.cu:19-47 bypass and 32-bit reduce_rows indexing, then port PR #33187 one-thread-per-row + fastdiv sweeping wave64 cutoffs ncols<=8 vs <=16 on MI210",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-03"
      ],
      "basis": "C27-r3 launches 64-lane wavefronts per 4-column row (60/64 lanes idle), sumrows.cu:19-47 bypasses sum_rows_f32_cuda so a naive cherry-pick is dead code, and reduce_rows.cuh:20 uses 32-bit row*ncols indexing."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-1400#record",
      "implementation_ref": "epyc-inference-research@75edfa2f3 scripts/utils/check_hip_kernel_resources.py (commit f465e0aa, L916-1082 clang-offload-bundler unbundling); intake-1400 (AsmEvo v1 unchanged).",
      "mechanism": "Extend C24-HIP-STATIC-SPILL-GATE (check_hip_kernel_resources.py @ f465e0aa) with opt-in read-only --disasm-audit for gfx90a s_waitcnt/AGPR/VGPR + Zen 5 llvm-mca companion",
      "consumer": "handoffs/active/rocm-kernel-authoring.md",
      "application": "Extend check_hip_kernel_resources.py (f465e0aa) with opt-in read-only --disasm-audit for gfx90a s_waitcnt/AGPR/VGPR and Zen 5 llvm-mca companion",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-04"
      ],
      "basis": "check_hip_kernel_resources.py inspects NT_AMDGPU_METADATA register/LDS/scratch counts but does not inspect compiled ISA s_waitcnt barriers, v_accvgpr move density, or Zen 5 libggml-cpu.so llvm-mca port saturation."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-3247#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 (GGML_CUDA_INK2_FUSE=1, c27r3-mmid-compact 2d0054710 mmvq.cu:4066); intakes 3229, 3247, 3264, 3278.",
      "mechanism": "Inline Inkling-2 relative bias inside FA (-48 launches, -1.54 GiB/verify) and fuse gate+up+SITU+Q8_1 into c27r3-mmid-compact + Zen 5 #35g IQ4_XS/Q4_K/Q8_0",
      "consumer": "handoffs/active/rocm-kernel-authoring.md",
      "application": "Inline Inkling-2 relative bias in C27-r3 FA (-1.54 GiB/verify), lift fusion==nullptr in c27r3-mmid-compact for gate+up+SITU+Q8_1 + r(n) microbench, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-05"
      ],
      "basis": "C27-r3 still materializes 1.54 GiB/verify of F16 relative-bias masks across 48 visits at 32K T=8, c27r3-mmid-compact enforces fusion==nullptr (preventing fused gate+up+SITU+Q8_1 epilogue), and Zen 5 #35g L1d fusion only covers MXFP4."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-3229#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 common/speculative.cpp:1700-2025 (L1884 llama_synchronize(ctx_dft)); intakes 3229 (nanoattention Lean 4 ring proof & single-sync pipeline), 3264 (Expert Bytes), 3279 (SpecFit).",
      "mechanism": "Collapse speculative.cpp:1700-2025 2-3 host-GPU syncs into single-sync HIP pipelining, assert SWA ring_cap>=n_swa+block_size, and add O(K) lossless SpecFit depth stopper on hybrid DS41+DSpark",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Collapse common/speculative.cpp:1700-2025 multi-sync round-trips into single-sync HIP pipelining, assert SWA ring_cap>=n_swa+block_size, and add O(K) lossless SpecFit depth stopper on hybrid DS41+DSpark",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-06"
      ],
      "basis": "common/speculative.cpp executes 2-3 host-GPU syncs and host features_buf D2H/H2D transfers per cycle, lacks an explicit ring_cap >= n_swa + block_size assertion for speculative SWA commits, and verifies fixed draft lengths on hybrid DS41 regardless of incremental expert-byte cost."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-3229#record",
      "implementation_ref": "epyc-root@d5a7bb942 data/c26-campaign-20261130/; intakes 3229 (nanoattention docs/QD.md) and 3262 (codegraff learn_tournament.zig clean-room invariants; AGPL-3.0 code excluded).",
      "mechanism": "Implement per-niche MAP-Elites kernel archive with bit-exact/KLD admission, >=3 interleaved A/B rounds (>max(1%,2x spread)), and clean-room cluster-collapsed NonWinnerHoldout",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "Implement per-niche MAP-Elites qualification archive with bit-exact/KLD admission, >=3 interleaved A/B rounds, and clean-room cluster-collapsed NonWinnerHoldout",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-07"
      ],
      "basis": "Current C26/C27 keep-gate collapses multi-context/multi-device telemetry into one champion decision without per-niche elites, interleaved spread thresholds, or cluster-collapsed NonWinnerHoldout checks."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-3233#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 src/llama-model.cpp:2456 (attn_v_trans=!cparams.flash_attn), src/llama-kv-cache.cpp:1489-1496; intakes 3233 (2611.36044v1) and 3248 (matx.com/research/leaky_quantization).",
      "mechanism": "Add 3-test KV-quant causality leakage gate (coprime suffix-V intervention, prefix-vs-full flip/KL, MatX parallel-vs-AR NLL gap) to INF-80 KLD suite",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Add 3-test KV-quant causality gate (coprime suffix-V intervention, prefix-vs-full flip/KL, MatX parallel-vs-AR NLL gap) with FP16/BF16 diagonal rule for future <=4-bit token-axis V",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-08"
      ],
      "basis": "Current INF-80 KLD gates measure perplexity/KL on fixed full sequences only, which can miss future-token scale leakage (MatX proved leaky MXFP4 looks better in parallel NLL 2.56 while failing AR 2.66)."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-3236#record",
      "implementation_ref": "llama.cpp-experimental@b04c41f30 src/llama-moe-cache.cpp:25-235 (ClassLRU crf), 640-700 (MCT1 traces); intakes 3236 (KEEP), 3249 (keep-engine empty repo), 3267 (ELDR v3), 3234 (h3-ncnn-vulkan memory_budget.cpp).",
      "mechanism": "Prototype zero-KLD KEEP linear predictor (r_p T) + ELDR block-granular int8 counts + h3-ncnn lifetime budget estimator on llama-moe-cache MCT1 traces",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Offline-fit zero-KLD KEEP ridge predictor r_p T (no router masking) + ELDR block-granular int8 counts on MCT1 traces to warm-seed ClassLRU crf, paired with h3-ncnn HBM/DDR5 lifetime budget estimator",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-09"
      ],
      "basis": "llama-moe-cache.cpp ClassLRU starts cold on every request and lacks a prefill-conditioned lossless warm-seeder, block-granular --cache-reuse count persistence, and graph-lifetime HBM/DDR5 dry-run budget estimator."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3275#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 tools/server/server-context.cpp:582-625,3769-3803, llama-memory-recurrent.cpp:832 (can_shift=false); artifacts/analysis/v11-currentboot-20261128/A3B-PRESERVATION.md; intakes 3243, 3259, 3261, 3275.",
      "mechanism": "Replay GDN-safe TokenCake tool-stall DDR5 offload (replacing blind cache_idle_slots D2H churn) and add RebaseKV EXACT_AGENTS format-fixer bypass + logit-margin monitor for A3B-PRESERVATION",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Replay GDN-safe TokenCake tool-stall DDR5 offload over C27-r3 prompt_save/KPF-RS-1 replacing blind cache_idle_slots churn, and add RebaseKV EXACT_AGENTS format-fixer bypass + logit-margin telemetry",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-10"
      ],
      "basis": "C27-r3 cache_idle_slots synchronously dumps idle slots over PCIe without tool-duration windowing or critical-path reservation, and A3B-PRESERVATION applies prefix reuse uniformly even to format-fixing roles that suffer literal-wrapper hijack."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3235#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 src/models/qwen35.cpp:590, ggml-cuda.cu:1888, llama-adapter.cpp:337-350; intakes 3235, 3254 (0 GDN / 0 lm_head, 256 modules), 3255 (standalone F16 LoRA GGUF, thinking-off).",
      "mechanism": "Offline BF16-merge Qwen3.8-27B super-adapter (:8083 thinking-med) & opencode-adapted (:8080 thinking-off) -> Q8_0 (never runtime --lora), run qualified-task OpenCode A/B & re-measure DFlash2 acceptance",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Offline BF16-merge Qwen3.8-27B super-adapter (:8083) & opencode-adapted (:8080) to Q8_0 (never runtime --lora), run qualified-task OpenCode A/B, and re-measure DFlash2 acceptance",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-11"
      ],
      "basis": "No harness-adapted Qwen3.8-27B checkpoint has been merged offline to Q8_0 or measured under our OpenCode harness and DFlash2 drafter; naive runtime --lora breaks critical MI210/Zen 5 kernel fusions."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3269#record",
      "implementation_ref": "epyc-orchestrator@d451cadc9 src/prompt_builders/tool_picker.py, src/features.py:359 (prompt_stable_prefix), orchestration/tool_registry.yaml (56 tools); intakes 3244 (TRACE), 3256 (qwen-safeagents-plugin), 3268 (safeagents), 3269 (atif-scan), 3283 (safeagents-judge-bench).",
      "mechanism": "Port MIT atif-scan (126 stdlib tamper/code detectors) + safeagents dual raw/decoded selfprotect & offline TRACE CRC calibration for tool_picker.py behind default-False flags",
      "consumer": "handoffs/active/harness-program.md",
      "application": "Port MIT atif-scan channel-typed tamper/code detectors + safeagents dual raw/decoded selfprotect (evaluated on frozen safeagents-judge-bench) and offline TRACE CRC calibration for tool_picker.py",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-12"
      ],
      "basis": "epyc-orchestrator lacks channel-typed ARGUMENTS/PAYLOAD tamper scanning (atexit/excepthook/escape smuggling) and assistant-turn-excluded grounding, and tool_picker.py lacks distribution-free conformal risk calibration (CRC)."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3270#record",
      "implementation_ref": "epyc-orchestrator@d451cadc9 scripts/benchmark/debug_scorer.py:388-389,741; intakes 3257 (2610.14270v1) and 3270 (WenxuanZhu1103/think-leakage MIT).",
      "mechanism": "Fix confirmed live stray-</think> & unclosed-<think> parser bug in debug_scorer.py:388-389,741 and wire think-leakage MARKERS + frac_think_close_no_open telemetry lints",
      "consumer": "handoffs/active/eval-tower-program.md",
      "application": "Fix live stray-</think> and unclosed-<think> parser bug in debug_scorer.py:388-389,741 and wire MIT think-leakage MARKERS + frac_think_close_no_open telemetry lints",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-13"
      ],
      "basis": "debug_scorer.py strips only paired <think>...</think>, leaving pre-</think> reasoning or unclosed <think> tokens inside scored answers and omitting thinking-leakage telemetry."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3242#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/memory-program.md; kabedayo/llama.cpp-memt@60a5fc44 (server-context.cpp:1093-1103 proving read-only generation state & 0 CUDA-only ops); intakes 3241, 3242, 3258 (Plan-A EMA centering update).",
      "mechanism": "Adopt MemT eval_v2.py dswap/dzero (warn_mode_bias) specificity check in MemRL evals and run bounded HIP/CPU build + zero-state vs swapped-state recall audit on memt.gguf",
      "consumer": "handoffs/active/memory-program.md",
      "application": "Adopt MemT eval_v2.py dswap/dzero mode-bias check in MemRL evals and run bounded HIP/CPU build + zero-state/swapped-state recall verification on memt.gguf",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-14"
      ],
      "basis": "MemRL evaluations lack automated dswap/dzero mode-bias checks, and MemT's withheld dev-200 episodes + 20% empty-state answering leave sidecar memorization unverified while llama.cpp-memt omits the 2026-11-30 Plan-A EMA centering buffers."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3245#record",
      "implementation_ref": "Host live df -Th /mnt/raid0/llm/worktrees (/dev/md127 ext4, 151 GiB across 226 dirs + 40 GiB /workspace/.worktrees across 33 dirs, 79/131 merged into HEAD d5a7bb942); intake-3245 (git-coworktree reflink_linux.go:142).",
      "mechanism": "Reclaim 100-140 GiB on 94%-full /dev/md127 (ext4) by dry-run auditing and removing the 79/131 already-merged /workspace worktrees and orphaned build* trees (git-coworktree saves 0 B on ext4)",
      "consumer": "handoffs/active/coordination-and-churn-pipeline.md",
      "application": "Execute dry-run-first safe cleanup of 79/131 already-merged worktrees and orphaned build* trees across /mnt/raid0/llm/worktrees and /workspace/.worktrees to reclaim 100-140 GiB on ext4 /dev/md127",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-DEC01-15"
      ],
      "basis": "git-coworktree returns EOPNOTSUPP on ext4, hits EXDEV across a loopback XFS mount, and cannot deduplicate ignored build* trees (>=13 GiB); meanwhile 79 already-merged worktrees sit unreclaimed on disk."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3237#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 convert_hf_to_gguf.py; NUS-HPC-AI-Lab/LoopRes@3e94a59d (dense Qwen3 only); oahzxl/LoopRes-Qwen3-1.7B@cf7ff6bf (522 tensors, 212 LoopRes vectors); MoonshotAI/Attention-Residuals@85e22310 (pseudocode only, no LICENSE).",
      "mechanism": "LoopRes + AttnRes clean-room GGML_OP_LOOPRES_MIX_NORM (gated on INF-50 LOOPED-QWEN38-K0-SMOKE GO or GDN/MoE LoopRes checkpoint)",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Monitor LoopRes + AttnRes for clean-room GGML_OP_LOOPRES_MIX_NORM once INF-50 Gate K0 passes GO or a GDN/MoE LoopRes checkpoint releases",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-16"
      ],
      "basis": "Closed as dormant monitor: no active Qwen3.5/MoE LoopRes model exists today and Gate K0 has not passed."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3266#record",
      "implementation_ref": "Time-Rune/ExFold-MoE@f81bf72e (Appendix F IFEval/IFBench leakage, unbounded [-52.8,+98.8] .pt scalars, NVIDIA CUB kExperts=256/kMaxTopK=8); intakes 3266, 3280.",
      "mechanism": "ExFold clean-room zero-leakage prefill/np16-CPU folding (gated on clean calibration passing P-KLD-1 + QUANT-LOOPCHK-1)",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Monitor ExFold for clean-room zero-leakage clipped [-4,4] prefill/np16-CPU folding gated on P-KLD-1 and QUANT-LOOPCHK-1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-17"
      ],
      "basis": "Closed as dormant monitor: 0% gain at B=1 decode, 0 GiB VRAM saved, and severe upstream calibration/artifact defects."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-3281#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/CURRENT-CAMPAIGN.md (1x MI210 today, 2nd GPU pending); intakes 3267 (ELDR v3) and 3281 (METRO).",
      "mechanism": "METRO activated-expert EP routing & ELDR multi-replica router (gated on 2nd GPU arrival or R>1.0x NPS4 EP=4)",
      "consumer": "handoffs/active/numa-placement-and-contention.md",
      "application": "Monitor METRO activated-expert EP routing and ELDR multi-replica router until 2nd GPU lands or R>1.0x NPS4 EP=4 is evaluated",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-18"
      ],
      "basis": "Closed as dormant monitor: hardware topology precondition (G>=2 with R>1.0x or K>=2 replicas) is not yet present."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-3282#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 llama-memory-recurrent.cpp:832 (can_shift=false); intakes 3260 (TokenDance), 3273/3274 (RelayCaching), 3282 (OasisKV).",
      "mechanism": "OasisKV sparse lookahead KV prefetch & TokenDance/RelayCaching pure-attention cross-agent KV sharing (gated on pure-attention HBM saturation or multi-agent KPF-62 bottleneck)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Monitor OasisKV sparse lookahead KV prefetch and TokenDance/RelayCaching pure-attention KV sharing until pure-attention/MLA contexts saturate 64 GiB HBM or trigger KPF-62",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-19"
      ],
      "basis": "Closed as dormant monitor: GDN hybrids block RoPE-shift methods and lossless TokenCake (P10) covers current MI210+DDR5 workloads."
    },
    {
      "scan_id": "S20",
      "source_ref": "intake-3240#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/routing-program.md; intake-3240 (arXiv:2611.11761v1 PDF-only, stage1-unverified \u2014 zero numbers cited in plan); intake-1081.",
      "mechanism": "BridgeKV cross-model KV translation (PDF-only stage1-unverified; gated on HTML/code release + GDN recurrent-state support beating DFlash2)",
      "consumer": "handoffs/active/routing-program.md",
      "application": "Monitor BridgeKV (PDF-only unverified) until an anchorable HTML/code release adds hybrid SSM/GDN state translation beating lossless DFlash2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-20"
      ],
      "basis": "Closed as dormant monitor: unverified PDF-only status, zero code, and hard architectural gap on GDN hybrids."
    },
    {
      "scan_id": "S21",
      "source_ref": "intake-3239#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/speculative-decoding.md; intakes 3239 (RLD) and 3265 (2610.26693v1).",
      "mechanism": "RLD (intake-3239) & Variational Decoding (intake-3265) \u2014 overturned for EPYC runtime/DFlash2 replacement",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "Retain RLD and Variational Decoding (intake-3265) as overturned negative references confirming LoopCD-Hidden and DFlash2 posture",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-21"
      ],
      "basis": "Closed knowledge-only: both primary claims overturned for EPYC serving in Sweeps 1B and 3A."
    },
    {
      "scan_id": "S22",
      "source_ref": "intake-3250#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/deepseek-v41-flash-evaluation.md; intakes 3250 (SlimWise) and 3251 (DEP).",
      "mechanism": "SlimWise (intake-3250) & DEP (intake-3251) \u2014 static/pre-prefill lossy MoE pruning bounds",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "Retain SlimWise and DEP as lossy MoE pruning bounds justifying lossless warm-pinning over router masking",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-22"
      ],
      "basis": "Closed knowledge-only: zero B=1 speedup, severe quality loss, and no code release."
    },
    {
      "scan_id": "S23",
      "source_ref": "intake-3231#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/cpu-decode-roofline-program.md; alesha-pro/llm.asm@02ac9694 (zapp_llm.asm 256-bit AVX2); intake-3230 (quarantined inline paste).",
      "mechanism": "Zero-App OS / ZeroApp-2B (intake-3231/3232) & quarantined nanoattention X thread (intake-3230)",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "Retain 06-zero-app-os/ZeroApp-2B as Zen 2 AVX2 roofline & KVM GRPO oracle reference and intake-3230 as quarantined inline reconciliation",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-23"
      ],
      "basis": "Closed knowledge-only: non-serving bare-metal AVX2 demo and unverified companion social thread."
    },
    {
      "scan_id": "S24",
      "source_ref": "intake-3271#record",
      "implementation_ref": "epyc-root@d5a7bb942 handoffs/active/quantization-and-low-bit.md, handoffs/active/model-evaluation-queue.md (OP-29 open); intakes 3271 (e-means) and 3234 (h3-ncnn-vulkan@c416e9d9).",
      "mechanism": "e-means (intake-3271) & h3-ncnn-vulkan non-planner video patterns (intake-3234)",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "Retain e-means as non-EXL3 offline RAG-IVF note and h3-ncnn-vulkan tiled VAE/FNV-1a modulation banks for OP-29",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-24"
      ],
      "basis": "Closed knowledge-only: non-EXL3 clustering domain and held video scope (transferable memory planner already in P9)."
    },
    {
      "scan_id": "S25",
      "source_ref": "intake-3276#record",
      "implementation_ref": "llama.cpp-experimental@dc7f6eb49 llama-memory-recurrent.cpp:832 (can_shift=false); FastMAS/KVCOMM@48ca0b37 (no LICENSE); intake-3284 (DroidSpeak v4).",
      "mechanism": "FastMAS/KVCOMM (intake-3276) & DroidSpeak (intake-3284) \u2014 multi-agent KV sharing negative close-out",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "Retain FastMAS/KVCOMM and DroidSpeak as negative multi-agent KV close-out on single-MI210 GDN hybrids",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-DEC01-25"
      ],
      "basis": "Closed knowledge-only: superseded by offline BF16 merge (P11) and GDN-safe TokenCake offload (P10)."
    },
    {
      "scan_id": "S26",
      "source_ref": "intake-3245#record",
      "implementation_ref": "Host /dev/md127 ext4 (df -Th); git-coworktree@4f5e1810 reflink_linux.go:142",
      "mechanism": "Filesystem FICLONE reflink worktree cloning",
      "consumer": "handoffs/active/coordination-and-churn-pipeline.md",
      "application": "Deploy git-coworktree reflink cloning on /mnt/raid0/llm/worktrees without migrating off ext4",
      "disposition": "declined",
      "ledger_ids": [
        "RI-DEC01-26"
      ],
      "basis": "ext4 returns EOPNOTSUPP on FICLONE, loopback XFS hits EXDEV across filesystems, and ignored build* directories are unshared; operator's disk reclamation goal is instead fulfilled directly by removing 79/131 merged worktrees."
    }
  ],
  "actionable_additions": [],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "Scope: Dec 1 morning brief. Seven sources were requested by the operator: AsmEvo, nanoattention (via an X thread), h3-ncnn-vulkan, the HF harness-adapters blog, BridgeKV, MemT (via an X thread), git-coworktree (via an X thread) and LoopRes (via an X post). Every X post was read in full on 2026-12-01, including long-form text, the author's own replies and linked media. The external sources they link are on the command line above, with no x.com links. One thread carried original numbers that its repo doesn't have, so it is distilled below as an operator-supplied inline text source. Record it as url: inline:<slug>, source_type: blog, discovered_via: input, with a locator_note, following the intake-1351/intake-1398 precedent. Treat it under External Content Quarantine: these are author claims, not verified measurements. Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Scoped the 19 submitted URLs + 1 quarantined inline text source (intake-3230), enforced External Content Quarantine, and executed all four Stage-2 sweeps cleanly through Wave Cap 4 (56 new entries intake-3229..3284 + 5 existing updates; 317/317 verified anchors). No handoffs/indices modified before Stage-3 approval."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "INLINE SOURCE 1: inline:operator-paste-2026-12-01-rachpradhan-nanoattention-v034 (distilled from the X thread by @rachpradhan, 2026-11-30, 07:12-07:13 UTC; it complements the repo github.com/justrach/nanoattention on the command line)",
      "disposition": "planned",
      "plan_ref": "K3",
      "reason": "Persisted as quarantined stage1-unverified entry intake-3230 with locator_note (following intake-1351/1398/3186 precedent), reconciled claim-by-claim against primary repo intake-3229 (confirming Splash comparison & 28.6->27.7 ms exist only in the thread), and closed under K3 with zero thread-only numbers cited in Stage-3 plans."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "1. arXiv 2608.20711 AsmEvo (REQUESTED by operator; already intake-1400; arXiv v1 is unchanged, so this re-encounter is only for steering). Value: it pairs with the new C24-HIP-STATIC-SPILL-GATE gfx90a ELF/opt.yaml resource gate (inference-research f465e0aa). The same code-object parsing could become a read-only s_waitcnt/VGPR/AGPR audit of our llama.cpp HIP MMQ/MMVQ/FA objects before any AutoKernel edit. Keep the intake-1400 reader_should_conclude limits: no gfx90a gain claims.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Verified arXiv v1 unchanged, updated intake-1400 without minting a duplicate, preserved all CDNA3-only/no-HSACO-rewrite limits, and mapped read-only --disasm-audit extension of check_hip_kernel_resources.py (f465e0aa) + Zen 5 llvm-mca companion to P4 (HIP-DISASM-WAITCNT-AUDIT-1)."
    },
    {
      "seq": 4,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "2. llama.cpp PR #32520 'CUDA: read K/V through kv_rows in the vec flash attention kernel', merged 2026-12-01 as 5b1ba66b (UPDATE to intake-2753, which ingested it open). Value: INF-48 RF7-MULTISEQ and the np4 unified-cache rows in C26 (INF-65). Check whether our fork's Q8_0 KV decode at np4 already avoids the full F16 conversion. Re-run the KLD gates if it is cherry-picked.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Updated intake-2753 on merged 5b1ba66b, proved C27-r3 dc7f6eb49 already avoids full F16 conversion at np4 (UP-FAROWS-HIP + KPF-41 FAROWS-INPLACE), caught 3 residual C27-r3 gaps, and synthesized PRs #32520/#31802/#31234/#30792 into P1 (FA-MMA-DEQ-D512-1) with 16c-KLD gating."
    },
    {
      "seq": 5,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "3. llama.cpp PR #33187 'CUDA: one thread per row for soft_max and sum_rows on short rows', merged 2026-11-30 as 019951ec (UPDATE to intake-3037). Hardware: CUDA-measured, shared source with HIP. On gfx90a, wave64 leaves even more lanes idle on rows shorter than a wavefront, so the fix should matter at least as much. Value: indexer and short-row softmax paths in the DS41 (INF-77) and Inkling ports.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Updated intake-3037 on merged 019951ec + folded fastdiv 0ad82ed9; caught live GPU sumrows.cu:19-47 bypass (mapped to P3 SHORTROW-HIP-WAVE64-1) AND live single-threaded Zen 5 CPU bug ggml-cpu/ops.cpp:1579 idling 95/96 cores (mapped to P2 CPU-SUMROWS-MT-AVX512-1)."
    },
    {
      "seq": 6,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "4. justrach/nanoattention @ main (REQUESTED by operator, via the @rachpradhan thread, 2026-11-30; see INLINE SOURCE 1). Value: INF-50 DFlash2, by collapsing our verify/accept/draft-propose host syncs into one HIP stream wait per cycle. AutoKernel: adopt per-niche elites with bit-exact admission instead of one global champion, to explain the context-dependent wins in C26.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Dived intake-3229 + expanded qwegn (intake-3247) & codegraff (intake-3262): mapped single-sync HIP spec-dec pipelining & ring_cap=n_swa+block_size to P6 (DF2-SINGLE-SYNC-RING-1), inline relative-bias + compact MoE fusion to P5 (INK2-INLINE-BIAS-COMPACT-1), and MAP-Elites per-niche bit-exact archive to P7 (AKX-QD-NICHE-ARCHIVE-1)."
    },
    {
      "seq": 7,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "5. alesha-pro/llm.asm 06-zero-app-os (new subproject, added in commit 02ac969 on 2026-11-30; UPDATE to intake-3057) + HF alesha-pro/I-Deleted-Linux-ZeroApp-2B. Value: low for serving. The verifier-oracle GRPO recipe (assemble, survive 60 frames, react to input) is a template for AutoKernel's correctness-gated RL. The NASM vs GCC delta is a small-model, Zen 2 data point for the CPU decode roofline lane (INF-70), not a Zen 5 claim.",
      "disposition": "planned",
      "plan_ref": "K3",
      "reason": "Filed intake-3231 & intake-3232 + cross-linked intake-3057; verified 256-bit AVX2 only (non-Zen-5), caught cold-vs-warm 142.8x comparison and missing eval JSON logs, and closed under K3 as a Zen 2 roofline data point and executable-oracle GRPO reference."
    },
    {
      "seq": 8,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "6. arXiv 2611.36044 'A Masked Future Is Not a Hidden Future: Keeping MXFP8 Attention Causal'. Value: KLD gates and EXL3/low-bit KV work (INF-80). Any KV quant whose scale block spans the token axis (transposed V layouts, block-scaled KV experiments) can leak future tokens into prefill and break prefix/full-sequence parity. Add a prefix-vs-full disagreement probe like theirs to the KV-quant gates.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Dived intake-3233 + MatX leaky_quantization (intake-3248); proved current -fa on (v_trans=false) is head-dim-blocked/immune and mapped the 3-test causality probe (coprime suffix-V intervention, prefix-vs-full flip/KL, parallel-vs-AR NLL gap) + FP16/BF16 diagonal rule for future <=4-bit token-axis V to P8 (KVQ-CAUSAL-LEAK-GATE-1)."
    },
    {
      "seq": 9,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "7. nihui/h3-ncnn-vulkan @ main (REQUESTED by operator). Value: transferable principles only. A memory planner computed from graph tensor sizes and allocation lifetimes under explicit --ram-budget/--vram-budget, with disk weight streaming, fits large models across the MI210 64 GB + 1.13 TB host split (INF-77 hybrid MI210). Precomputed, fingerprint-checked portable 'modulation banks' are a cache-the-schedule-dependent-constants pattern. Rough K/V reuse modes are capped by --kv-cache-mib.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Dived intake-3234: confirmed Vulkan on Instinct is out of scope, mapped lifetime-based HBM/DDR5 memory budget dry-run planning into P9 (MOE-CACHE-KEEP-ELDR-1) for INF-77 hybrid MI210+DDR5 serving, and retained tiled VAE / FNV-1a modulation banks under K4 for OP-29/INF-79."
    },
    {
      "seq": 10,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "8. HF blog 'Introducing harness adapters' (Lewis Tunstall, 2026-11-20; REQUESTED by operator). Value: LoRAs on our exact base model, loadable in our llama.cpp fork. Evaluate the pi/OpenCode adapters under the orchestrator's own harness through ms.search/ms.expand-style A/B, with DFlash2 acceptance re-measured (INF-50), since a LoRA shifts the target distribution. The 'qualified-task' filter is a cheap eval-rigor rule for our own RL tasks. Builds on intake-1856 (multi-harness RL).",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Dived intake-3235 + super-adapter (3254), opencode-GGUF (3255), qwen-safeagents-plugin (3256), safeagents/atif-scan/judge-bench (3268/3269/3283), and Thinking Leakage (3257/3270). Proved runtime --lora disables LLAMA_QKV_CONCAT, ffn_up+gate+SwiGLU & Zen 5 repacking; mapped offline BF16 merge -> Q8_0 + OpenCode A/B + DFlash2 acceptance to P11, atif-scan/safeagents to P12, and debug_scorer.py stray-</think> bug fix to P13."
    },
    {
      "seq": 11,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "9. arXiv 2611.36547 KEEP: Dynamic Expert Sparsification for MoE (Kleinegger, Alistarh). Value: INF-77 hybrid MI210 llama-moe-cache. Per-request expert selection after prefill could decide which experts live in the 64 GB of MI210 HBM vs EPYC DDR5 for DS41/A3B-class MoEs. Check it against KLD gates rather than accuracy only.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Dived intake-3236 + empty keep-engine (3249) + SlimWise/DEP/ExFold/ELDR/METRO (3250/3251/3266/3267/3280/3281). Proved router masking fails KLD & bloats tokens up to +66% and DS41 75% still overflows 1x MI210; extracted KEEP's ridge predictor WITHOUT router masking (0.0000 KLD) + ELDR block-granular int8 counts into P9 (MOE-CACHE-KEEP-ELDR-1) on llama-moe-cache.cpp."
    },
    {
      "seq": 12,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "10. arXiv 2611.31094 LoopRes + github NUS-HPC-AI-Lab/LoopRes (REQUESTED by operator, via @askalphaxiv post, 2026-11-29). Value: INF-50 LOOPED-QWEN38-K0-SMOKE. It is a trained alternative to the adapter-only looped Qwen3.8-27B retrofit from the Nov 30 brief. Note that looping multiplies per-token weight reads, so on our memory-bound decode the 2x compute is roughly 2x decode cost unless drafted (DFlash2) or batched.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Dived intake-3237 (v2), intake-3238, intake-3253 (safetensors header), and AttnRes (3252/3272). Public repo is dense Qwen3-only (0 GDN/MoE), uses 2x KV cache, and loses IMO-AnswerBench vs 8B SFT; mapped clean-room ~90-LOC GGML_OP_LOOPRES_MIX_NORM (preferring Table 5 zero-softmax loop-aware weights) to monitor M1 gated on LOOPED-QWEN38-K0-SMOKE GO."
    },
    {
      "seq": 13,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "11. arXiv 2611.37814 Rectifying Latent Dynamics inside Looped Transformers (RLD). Value: INF-50 looped-Qwen work. It is a cheap guard for variable loop depth if loop count becomes a routing/escalation knob in the orchestrator.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "OVERTURNED as zero-overhead runtime guard in Sweep 1B (intake-3239): requires 4-8h 4x A800 random-depth SFT, trails vanilla LoopVL on 9/9 benchmarks at default depth, adds +1.4-4.8% TPOT with zero early-exit savings, and releases zero code. Closed under K1 (keep training-free LoopCD-Hidden + BeNice!)."
    },
    {
      "seq": 14,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "12. arXiv 2611.11761 BridgeKV (REQUESTED by operator). Value: routing/escalation in the orchestrator (prefill with Qwen3.8-27B on the MI210, decode with a small Qwen on the EPYC or the same card). It sits next to intake-1081 (closed-form cross-model KV mapping). Measure it against DFlash2, which already gets large-model quality at small-model decode cost.",
      "disposition": "planned",
      "plan_ref": "M5",
      "reason": "PDF-only arXiv paper (HTML 404, ar5iv 307->abs, no code repo); filed honestly as stage1-unverified / PARTIAL (intake-3240) with zero unverified numbers cited in Stage-3 plans. Structurally blocked on our 48-GDN hybrid Qwen3.8-27B and dominated by lossless DFlash2; retained as dormant monitor M5."
    },
    {
      "seq": 15,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "13. HF kabe0515/memt-Qwen3.8-27b-nf4-gguf + github kabedayo/llama.cpp-memt (REQUESTED by operator, via @bebuu_ai thread, 2026-11-29). Value: MemRL / orchestrator memory lane as a weight-level alternative to retrieval memory. Practical only if it coexists with INF-50 MTP/DFlash2, which it currently does not.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Dived intake-3241/3242/3258: proved ZERO CUDA-only kernels and proved (S,z) is strictly read-only during generation (server-context.cpp:1093-1103 MTP/spec-dec disable is defensive \u2014 DFlash2 needs zero rollback!). Mapped MemRL dswap/dzero specificity diagnostic + zero-state HIP/CPU smoke on memt.gguf to P14 (MEM-DSWAP-BIAS-AUDIT-1)."
    },
    {
      "seq": 16,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "14. arXiv 2611.35764 RebaseKV. Value: orchestrator multi-model handoffs and the A3B prefix-preservation work, which accepted only 1 of 4 opportunities. It is a way to hide TTFT without trusting the stale cache.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Dived RebaseKV paper+code (3243/3259) + expanded TokenDance/TokenCake/RelayCaching/KVCOMM/OasisKV/DroidSpeak (3260/3261/3273/3274/3275/3276/3282/3284). RoPE-shifted drafting fails on GDN hybrids (can_shift=false), but RebaseKV \u00a77.1 EXACT_AGENTS format-fixer bypass + GDN-safe TokenCake tool-stall DDR5 offload map directly to P10 (KPF-TOKENCAKE-OFFLOAD-1)."
    },
    {
      "seq": 17,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "15. arXiv 2611.34954 TRACE: Tool-Relevance-Aware Cache Eviction with Conformal Guarantees. Value: the orchestrator's MCP tool surface. Prune tool schemas per turn before prefill, which cuts our prefill, the current variance-bound bottleneck, at a certified task-success risk.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Dived intake-3244 and audited epyc-orchestrator tool_picker.py + prompt_stable_prefix (features.py:359) which already prevent per-turn prefix-KV thrash across 56 tools (~9,429 -> ~595 Root LM tokens); mapped offline Conformal Risk Control (CRC) calibration for ORCHESTRATOR_TOOL_SELECTOR into P12 (HARNESS-ATIF-SAFE-CRC-1)."
    },
    {
      "seq": 18,
      "stage": 1,
      "ts": "2026-12-01T08:35:23Z",
      "verbatim": "16. dwisiswant0/git-coworktree (REQUESTED by operator, via @dwisiswant0 thread, 2026-11-30, with the operator's question on reclaiming worktree disk). Value: /mnt/raid0/llm/worktrees sits on md127, recorded as ext4 RAID0 in our notes (see intake-3117 BranchFS, which was picked precisely because ext4 can't reflink). So it would save nothing there unless worktrees move to an XFS reflink=1 or btrfs volume or loop image. Build trees, which are probably the bulk of worktree disk, are ignored files and not shared either way.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Dived intake-3245 + live /dev/md127 disk audit: confirmed ext4 (94% full, 238G free) returns EOPNOTSUPP on FICLONE and loopback XFS hits EXDEV; found 191 GiB across 259 worktree dirs with 79/131 /workspace worktrees already merged into HEAD. Mapped immediate 100-140 GiB merged-worktree reclamation sweep to P15 (PM-WORKTREE-DISK-RECLAIM-1)."
    }
  ],
  "outcome_reviews": {
    "RI-DEC01-01": {
      "required_outcome": "Implement zero-extra-LDS register-to-LDS Q8_0/Q4_0 loader (#31234 4-thread unroll + gv7_deq4 + #30792 D=512/576 & F16K/Q8V dispatch) inside wave64 MFMA fattn-mma-f16.cuh and remove the 2 unnecessary kv_rows dispatch guards.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms FA-MMA-DEQ-D512-1 in handoffs/active/rocm-kernel-authoring.md (rocm-verify-profile-backend) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "FA-MMA-DEQ-D512-1",
          "task_text": "- [ ] **FA-MMA-DEQ-D512-1** [inference] Port zero-extra-LDS register-to-LDS Q8_0/Q4_0 KV dequant (#31234 4-thread ds_write_b128 + C27-r3 gv7_deq4 + #30792 F16K/Q8V and D=512/D=576 MLA dispatch) into C27-r3 fattn-mma-f16.cuh (nstages==0, <=52.7 KiB LDS) and close fattn-gqa-verify.cu:1825 RF7 / fattn.cu:1662 r7 kv_rows guards.",
          "acceptance": "test-backend-ops FLASH_ATTN_EXT passes on MI210 gfx90a for D=128/256/512/576 (Q8_0/Q4_0/F16K-Q8V), static LDS <= 54 KiB via check_hip_kernel_resources.py, and paired 16c-KLD + np4/D=512 decode/prefill JSON shows <=0.0005 KLD with positive or neutral throughput."
        }
      ]
    },
    "RI-DEC01-02": {
      "required_outcome": "Partition rows across OpenMP/ggml threads and batch 16 contiguous short rows (ncols <= 16) in ZMM AVX-512 registers with FP32 accumulation parity.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms CPU-SUMROWS-MT-AVX512-1 in handoffs/active/cpu-decode-roofline-program.md (cpu-decode-roofline-program) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-SUMROWS-MT-AVX512-1",
          "task_text": "- [ ] **CPU-SUMROWS-MT-AVX512-1** [inference] Parallelize ggml_compute_forward_sum_rows_f32 (ggml/src/ggml-cpu/ops.cpp:1579 currently returns if params->ith != 0, idling 95/96 Zen 5 cores) with row-striped multithreading and 16-row AVX-512 batching for ncols<=16, validated under preflight_membw.sh (E22).",
          "acceptance": "test-backend-ops SUM_ROWS passes bit-identically on CPU, and paired 96T/48T E22 microbenchmark JSON records >=5x speedup on >=1M x 4..16 float rows with zero regression on single-row cases."
        }
      ]
    },
    "RI-DEC01-03": {
      "required_outcome": "Wire ggml_cuda_op_sum_rows through the short-row path, widen row*ncols to int64_t, and port one-thread-per-row + fastdiv broadcast-mask indexing with an empirical wave64 threshold sweep (8 vs 16).",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms SHORTROW-HIP-WAVE64-1 in handoffs/active/autokernel-loop.md (autokernel-research-loop) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "SHORTROW-HIP-WAVE64-1",
          "task_text": "- [ ] **SHORTROW-HIP-WAVE64-1** [inference] Fix C27-r3 sumrows.cu:19-47 bypassing sum_rows_f32_cuda and 32-bit reduce_rows.cuh:20 indexing, then port PR #33187 (019951ec + fastdiv 0ad82ed9) one-thread-per-row soft_max/sum_rows to MI210 gfx90a sweeping wave64 cutoffs ncols<=8 vs <=16 (float4) on DS41/Inkling shapes.",
          "acceptance": "test-backend-ops SOFT_MAX & SUM_ROWS pass on MI210 including >2^31-element 64-bit offsets, and paired gfx90a timing JSON reports best wave64 cutoff (8 vs 16) with latency on 3.4M x 4 and DS41/Inkling indexer shapes."
        }
      ]
    },
    "RI-DEC01-04": {
      "required_outcome": "Add strictly read-only --disasm-audit and --cpu-mca-audit CLI flags (no HSACO binary rewriting, preserving intake-1400/AK-QL-8 limits).",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HIP-DISASM-WAITCNT-AUDIT-1 in handoffs/active/rocm-kernel-authoring.md (agentic-rocm-kernel-authoring) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "HIP-DISASM-WAITCNT-AUDIT-1",
          "task_text": "- [ ] **HIP-DISASM-WAITCNT-AUDIT-1** [non-inference] Extend epyc-inference-research/scripts/utils/check_hip_kernel_resources.py (f465e0aa) with an opt-in read-only --disasm-audit pass (llvm-objdump -d --mcpu=gfx90a) reporting s_waitcnt vmcnt(0)/lgkmcnt(0) density, v_accvgpr copies, and VGPR/LDS cliff headroom on C27-r3 MMQ/MMVQ/FA .co objects plus a Zen 5 llvm-mca companion over libggml-cpu.so.",
          "acceptance": "pytest tests/test_check_hip_kernel_resources.py passes with new disassembly-audit fixtures, and a dry run over C27-r3 GPU/CPU builds emits a deterministic JSON report in <10 s with zero GPU usage."
        }
      ]
    },
    "RI-DEC01-05": {
      "required_outcome": "Compute relative bias inline in FA, lift fusion==nullptr in mmid-compact with a 20-min 1-layer r(n)=beta_dedup/beta_slot screen, and extend Zen 5 #35g fusion to IQ4_XS/Q4_K/Q8_0.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms INK2-INLINE-BIAS-COMPACT-1 in handoffs/active/rocm-kernel-authoring.md (mi210-q8-dequant-gemv-roofline) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/rocm-kernel-authoring.md",
          "task_id": "INK2-INLINE-BIAS-COMPACT-1",
          "task_text": "- [ ] **INK2-INLINE-BIAS-COMPACT-1** [inference] Inline dist<relExtent bias + sink init inside C27-r3 fattn-vec/fattn-gqa-verify (removing 48 k_ink2_rel_bias_fa_mask launches & 1.54 GiB/verify at 32K T=8), lift fusion==nullptr in c27r3-mmid-compact (mmvq.cu:4066) for fused gate+up+SITU+Q8_1 epilogue with 1-layer r(n) MI210 microbench, and extend Zen 5 #35g L1d fused up+gate+SwiGLU from MXFP4 to IQ4_XS/Q4_K/Q8_0.",
          "acceptance": "MI210 paired Inkling-2-Mini & Qwen3.6-35B-A3B 1-layer r(n) + 32K verify benchmark passes 16c-KLD <=0.0005 with >=10% verify reduction or documented stop-on-futility, and Zen 5 E22 #35g extension passes test-backend-ops + paired bandwidth check."
        }
      ]
    },
    "RI-DEC01-06": {
      "required_outcome": "Pipeline Verify+Accept+Commit+Propose behind one HIP stream sync for greedy single-slot, assert SWA ring sizing, and add a ~30-LOC O(K) calibrated-time depth stopper in DSpark.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms DF2-SINGLE-SYNC-RING-1 in handoffs/active/speculative-decoding.md (dflash2-block-drafter-experimental-build) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "DF2-SINGLE-SYNC-RING-1",
          "task_text": "- [ ] **DF2-SINGLE-SYNC-RING-1** [inference] Collapse common/speculative.cpp:1700-2025 multi-sync host-GPU round-trips (incl. llama_synchronize(ctx_dft) at L1884) into single-sync HIP stream pipelining for greedy single-slot DFlash2/DSpark, add ring_cap >= n_swa + block_size SWA safety assert, and add O(K) (<1 us) lossless SpecFit adaptive depth stopper on hybrid -ncmoe 37 DS41+DSpark.",
          "acceptance": "Paired MI210 greedy DFlash2 (Qwen3.8-27B) and DSpark (Inkling-2-Mini + hybrid DS41 -ncmoe 37) runs prove 100% greedy token parity, confirm <=1 host sync/cycle via HIP profiler/instrumentation, and log cycle ms + tok/s delta."
        }
      ]
    },
    "RI-DEC01-07": {
      "required_outcome": "Build a deterministic offline MAP-Elites niche-archive scorer and replay it over retained C26/C27 campaign artifacts.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms AKX-QD-NICHE-ARCHIVE-1 in handoffs/active/autokernel-akx-program.md (autokernel-cross-workload-keep-gate) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-QD-NICHE-ARCHIVE-1",
          "task_text": "- [ ] **AKX-QD-NICHE-ARCHIVE-1** [non-inference] Implement a per-niche MAP-Elites qualification archive keyed by (device, workload, prompt_len_bucket, quant, np) requiring bit-exact/KLD admission, >=3 interleaved A/B rounds clearing >max(1%, 2x spread), and clean-room statistical_unit_id cluster collapse + NonWinnerHoldout replay on retained C26/C27 data.",
          "acceptance": "Unit tests + replay over retained data/c26-campaign-20261130 logs pass cleanly, emit niche-level elite table distinguishing MI210 vs Zen 5 and short vs 32K context winners, and verify zero AGPL-3.0 code copied from codegraff."
        }
      ]
    },
    "RI-DEC01-08": {
      "required_outcome": "Implement the 3-test causality probe with a planted leaky-scale negative control so any future token-axis V quantization (MI210 MFMA i8 or Zen 5 AVX-512 VNNI) must prove <=1e-4 AR-vs-parallel gap.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms KVQ-CAUSAL-LEAK-GATE-1 in handoffs/active/quantization-and-low-bit.md (tq3-quantization-evaluation) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "KVQ-CAUSAL-LEAK-GATE-1",
          "task_text": "- [ ] **KVQ-CAUSAL-LEAK-GATE-1** [non-inference] Add a reusable 3-test KV-quant causality gate to INF-80 KLD suites \u2014 (A) 2^10 suffix-V intervention at coprime cuts c_b=32b+((7b+1)%32), (B) full-vs-prefix top-1 flip rate & KL vs F16, and (C) MatX parallel-vs-AR NLL gap (|dNLL|<=1e-4) \u2014 with synthetic leaky-block negative control and FP16/BF16 diagonal requirement for any future <=4-bit token-axis V kernel.",
          "acceptance": "Pytest/unit harness passes on synthetic leaky vs head-dim-blocked fixtures (catching planted 1-block future scale leak with 100% detection) and documents current C27-r3 -fa on (v_trans=false) structural immunity."
        }
      ]
    },
    "RI-DEC01-09": {
      "required_outcome": "Fit and replay r_p T warm-seeding + ELDR int8 block counts offline against retained MCT1 traces (zero router masking) and build the HBM/DDR5 lifetime budget dry-run estimator.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms MOE-CACHE-KEEP-ELDR-1 in handoffs/active/deepseek-v41-flash-evaluation.md (Tasks) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "MOE-CACHE-KEEP-ELDR-1",
          "task_text": "- [ ] **MOE-CACHE-KEEP-ELDR-1** [non-inference] Offline-fit KEEP's GCV-regularized ridge predictor r_p T (<15 ms/layer) WITHOUT router masking (0.0000 KLD) plus ELDR's block-granular additive int8 expert-count cache (<=6 KiB/block) on retained llama-moe-cache.cpp MCT1 traces to warm-seed ClassLRU crf priorities, paired with an h3-ncnn-style HBM/DDR5 lifetime memory estimator (--estimate-memory).",
          "acceptance": "Offline replay JSON on held-out MCT1 traces (DS41/Q38FN) compares cold ClassLRU vs r_p T warm-seeded ClassLRU HBM hit rate & projected PCIe misses (complete denominator) with 0 router masking (0.0000 KLD) and passes lifetime estimator unit tests."
        }
      ]
    },
    "RI-DEC01-10": {
      "required_outcome": "Replay TokenCake event-driven DDR5 offload policy (zero RoPE shift, 100% GDN-safe with KPF-RS-1) and enforce EXACT_AGENTS routing + Prop 3 free logit-margin monitoring on format-fixing roles.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms KPF-TOKENCAKE-OFFLOAD-1 in handoffs/active/kv-cache-program.md (kv-prefix-fork-and-paged-attention) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KPF-TOKENCAKE-OFFLOAD-1",
          "task_text": "- [ ] **KPF-TOKENCAKE-OFFLOAD-1** [non-inference] Replay TokenCake's GDN-hybrid-safe intra-agent tool-stall DDR5 offload (first_fit + margin>=max(0.05, 2*transfer_time) + [0.05,0.30] critical-slot reserve over C27-r3 prompt_save/KPF-RS-1 replacing blind cache_idle_slots D2H churn) and wire RebaseKV \u00a77.1 EXACT_AGENTS format-fixer bypass + Prop 3 free logit-margin telemetry into A3B-PRESERVATION.",
          "acceptance": "Offline trace replay JSON over frozen multi-turn tool-stall logs reports D2H/H2D PCIe bytes, preemptions, and tail latency vs incumbent cache_idle_slots (including variance-margin check against s=0.25 cliff), and A3B-PRESERVATION fixture replay clears 4/4 format-fixer exact-path routing."
        }
      ]
    },
    "RI-DEC01-11": {
      "required_outcome": "Merge offline in BF16 on CPU, requantize to Q8_0, and execute a bounded paired A/B screen on qualified held-out tasks plus DFlash2 acceptance telemetry.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-ADAPTER-MERGE-EVAL-1 in handoffs/active/harness-program.md (opencode-shell-integration) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ADAPTER-MERGE-EVAL-1",
          "task_text": "- [ ] **HARNESS-ADAPTER-MERGE-EVAL-1** [inference] Offline BF16-merge harness-hub/Qwen3.8-27B-super-adapter (for :8083 thinking-medium) and opencode-adapted (for :8080 thinking-off) -> Q8_0 GGUF (forbidding runtime --lora which disables LLAMA_QKV_CONCAT, ffn_up+gate+SwiGLU & Zen 5 repacking), run paired OpenCode A/B on qualified tasks (filtering always-pass/always-fail), and re-measure INF-50 DFlash2 acceptance.",
          "acceptance": "Paired A/B JSON records pass@1, tool calls, tokens, thinking-leakage rate, and DFlash2 mean accepted tokens vs base Qwen3.8-27B-Q8_0 on frozen held-out OpenCode tasks (complete denominator) with stop-on-futility if pass@1 gain <+5 pp or DFlash2 acceptance drops >15%."
        }
      ]
    },
    "RI-DEC01-12": {
      "required_outcome": "Embed deterministic stdlib atif-scan/selfprotect checks in-process via asyncio.to_thread (no extra proxy hop) and add offline CRC calibration to ORCHESTRATOR_TOOL_SELECTOR behind default-False feature flags.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms HARNESS-ATIF-SAFE-CRC-1 in handoffs/active/harness-program.md (agentic-serving-harness-fixes) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-ATIF-SAFE-CRC-1",
          "task_text": "- [ ] **HARNESS-ATIF-SAFE-CRC-1** [non-inference] Port MIT atif-scan channel-typed tamper/code detectors + safeagents dual raw/decoded selfprotect & assistant-turn-excluded host grounding into epyc-orchestrator (evaluated offline on frozen safeagents-judge-bench holdout + cross-family gemma-4-26B judge per EV-6), and add offline TRACE Conformal Risk Control (alpha=0.10 + breakage-loss check) calibration to tool_picker.py behind default-False flags.",
          "acceptance": "Pytest passes on inert tamper/escape-smuggling fixtures, offline safeagents-judge-bench holdout JSON reports balanced accuracy/FPR (zero leakage), and offline CRC replay on frozen orchestrator tool logs outputs calibrated k(alpha) + retained prefix token ratio under prompt_stable_prefix."
        }
      ]
    },
    "RI-DEC01-13": {
      "required_outcome": "Patch debug_scorer.py to handle asymmetric/unclosed think tags cleanly and add zero-cost MIT reflection-marker + stray-close telemetry counters.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms EV-THINKLEAK-PARSER-GUARD-1 in handoffs/active/eval-tower-program.md (scoring-infra-standardization) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EV-THINKLEAK-PARSER-GUARD-1",
          "task_text": "- [ ] **EV-THINKLEAK-PARSER-GUARD-1** [non-inference] Fix live parser bug in epyc-orchestrator/scripts/benchmark/debug_scorer.py:388-389,741 (re.sub('<think>.*?</think>') silently fails to strip pre-</think> leaked reasoning on stray </think> or unclosed <think>) and wire MIT think-leakage MARKERS regex + frac_think_close_no_open telemetry lints onto thinking_off() evals.",
          "acceptance": "Pytest covers matched, stray-</think>, unclosed-<think>, and nested-tag fixtures with 100% pass, and offline replay over retained thinking_off() eval logs reports baseline leakage rate and affected score deltas."
        }
      ]
    },
    "RI-DEC01-14": {
      "required_outcome": "Add dswap/dzero diagnostics to MemRL evals and run a bounded zero-state/swapped-state verification of memt.gguf on CPU/HIP.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms MEM-DSWAP-BIAS-AUDIT-1 in handoffs/active/memory-program.md (memory-program) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-DSWAP-BIAS-AUDIT-1",
          "task_text": "- [ ] **MEM-DSWAP-BIAS-AUDIT-1** [non-inference] Adopt MemT eval_v2.py's dswap/dzero (warn_mode_bias) memory-specificity check in MemRL evaluation suites, and run a bounded HIP/CPU build + zero-state/swapped-state recall check on memt.gguf to verify whether recall comes from live state.gguf vs sidecar prior before any INF-50 DFlash2 coexistence test.",
          "acceptance": "MemRL eval suite emits dswap/dzero mode-bias diagnostics on frozen test episodes (pytest pass), and the memt.gguf audit JSON confirms HIP/CPU compilation (0 CUDA-only ops) and records exact empty/swapped/live recall deltas (stop-on-futility if live-minus-empty <+30 pp)."
        }
      ]
    },
    "RI-DEC01-15": {
      "required_outcome": "Execute a verified dry-run-first git worktree remove sweep over merged, clean worktrees and stale orphaned build trees instead of deploying reflink tooling on ext4.",
      "review_status": "preserved",
      "review_basis": "Independent source/consumer review confirms PM-WORKTREE-DISK-RECLAIM-1 in handoffs/active/coordination-and-churn-pipeline.md (coordination-and-churn-pipeline) covers the required dual-HW operational behavior under bounded keeper execution conditions.",
      "task_refs": [
        {
          "owner": "handoffs/active/coordination-and-churn-pipeline.md",
          "task_id": "PM-WORKTREE-DISK-RECLAIM-1",
          "task_text": "- [ ] **PM-WORKTREE-DISK-RECLAIM-1** [non-inference] Run a dry-run-first audit and safe cleanup (git worktree remove without --force, verifying git cherry origin/main empty and clean status) of the 79/131 already-merged worktrees and orphaned ignored build* trees across /mnt/raid0/llm/worktrees (151 GiB) and /workspace/.worktrees (40 GiB) to reclaim 100-140 GiB on 94%-full ext4 /dev/md127.",
          "acceptance": "Audit manifest JSON lists every candidate with merge-check/dirty-check status, post-cleanup df -h /mnt/raid0/llm confirms >=100 GiB reclaimed (<=90% used) with zero force-removals and zero unmerged commits lost."
        }
      ]
    },
    "RI-DEC01-16": {
      "required_outcome": "LoopRes + AttnRes clean-room GGML_OP_LOOPRES_MIX_NORM (gated on INF-50 LOOPED-QWEN38-K0-SMOKE GO or GDN/MoE LoopRes checkpoint)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: no active Qwen3.5/MoE LoopRes model exists today and Gate K0 has not passed.",
      "task_refs": []
    },
    "RI-DEC01-17": {
      "required_outcome": "ExFold clean-room zero-leakage prefill/np16-CPU folding (gated on clean calibration passing P-KLD-1 + QUANT-LOOPCHK-1)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: 0% gain at B=1 decode, 0 GiB VRAM saved, and severe upstream calibration/artifact defects.",
      "task_refs": []
    },
    "RI-DEC01-18": {
      "required_outcome": "METRO activated-expert EP routing & ELDR multi-replica router (gated on 2nd GPU arrival or R>1.0x NPS4 EP=4)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: hardware topology precondition (G>=2 with R>1.0x or K>=2 replicas) is not yet present.",
      "task_refs": []
    },
    "RI-DEC01-19": {
      "required_outcome": "OasisKV sparse lookahead KV prefetch & TokenDance/RelayCaching pure-attention cross-agent KV sharing (gated on pure-attention HBM saturation or multi-agent KPF-62 bottleneck)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: GDN hybrids block RoPE-shift methods and lossless TokenCake (P10) covers current MI210+DDR5 workloads.",
      "task_refs": []
    },
    "RI-DEC01-20": {
      "required_outcome": "BridgeKV cross-model KV translation (PDF-only stage1-unverified; gated on HTML/code release + GDN recurrent-state support beating DFlash2)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed as dormant monitor: unverified PDF-only status, zero code, and hard architectural gap on GDN hybrids.",
      "task_refs": []
    },
    "RI-DEC01-21": {
      "required_outcome": "RLD (intake-3239) & Variational Decoding (intake-3265) \u2014 overturned for EPYC runtime/DFlash2 replacement",
      "review_status": "closed-with-basis",
      "review_basis": "Closed knowledge-only: both primary claims overturned for EPYC serving in Sweeps 1B and 3A.",
      "task_refs": []
    },
    "RI-DEC01-22": {
      "required_outcome": "SlimWise (intake-3250) & DEP (intake-3251) \u2014 static/pre-prefill lossy MoE pruning bounds",
      "review_status": "closed-with-basis",
      "review_basis": "Closed knowledge-only: zero B=1 speedup, severe quality loss, and no code release.",
      "task_refs": []
    },
    "RI-DEC01-23": {
      "required_outcome": "Zero-App OS / ZeroApp-2B (intake-3231/3232) & quarantined nanoattention X thread (intake-3230)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed knowledge-only: non-serving bare-metal AVX2 demo and unverified companion social thread.",
      "task_refs": []
    },
    "RI-DEC01-24": {
      "required_outcome": "e-means (intake-3271) & h3-ncnn-vulkan non-planner video patterns (intake-3234)",
      "review_status": "closed-with-basis",
      "review_basis": "Closed knowledge-only: non-EXL3 clustering domain and held video scope (transferable memory planner already in P9).",
      "task_refs": []
    },
    "RI-DEC01-25": {
      "required_outcome": "FastMAS/KVCOMM (intake-3276) & DroidSpeak (intake-3284) \u2014 multi-agent KV sharing negative close-out",
      "review_status": "closed-with-basis",
      "review_basis": "Closed knowledge-only: superseded by offline BF16 merge (P11) and GDN-safe TokenCake offload (P10).",
      "task_refs": []
    },
    "RI-DEC01-26": {
      "required_outcome": "Avoid deploying non-functional reflink worktree tooling on ext4 while fulfilling worktree disk reclamation via merged-worktree cleanup.",
      "review_status": "closed-with-basis",
      "review_basis": "Live host audit confirmed /dev/md127 is ext4 (EOPNOTSUPP on FICLONE) and loopback XFS hits EXDEV; actionable 100-140 GiB disk reclamation is preserved separately via merged-worktree cleanup.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **FA-MMA-DEQ-D512-1** [inference] Port zero-extra-LDS register-to-LDS Q8_0/Q4_0 KV dequant (#31234 4-thread ds_write_b128 + C27-r3 gv7_deq4 + #30792 F16K/Q8V and D=512/D=576 MLA dispatch) into C27-r3 fattn-mma-f16.cuh (nstages==0, <=52.7 KiB LDS) and close fattn-gqa-verify.cu:1825 RF7 / fattn.cu:1662 r7 kv_rows guards."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-SUMROWS-MT-AVX512-1** [inference] Parallelize ggml_compute_forward_sum_rows_f32 (ggml/src/ggml-cpu/ops.cpp:1579 currently returns if params->ith != 0, idling 95/96 Zen 5 cores) with row-striped multithreading and 16-row AVX-512 batching for ncols<=16, validated under preflight_membw.sh (E22)."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **SHORTROW-HIP-WAVE64-1** [inference] Fix C27-r3 sumrows.cu:19-47 bypassing sum_rows_f32_cuda and 32-bit reduce_rows.cuh:20 indexing, then port PR #33187 (019951ec + fastdiv 0ad82ed9) one-thread-per-row soft_max/sum_rows to MI210 gfx90a sweeping wave64 cutoffs ncols<=8 vs <=16 (float4) on DS41/Inkling shapes."
    },
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **HIP-DISASM-WAITCNT-AUDIT-1** [non-inference] Extend epyc-inference-research/scripts/utils/check_hip_kernel_resources.py (f465e0aa) with an opt-in read-only --disasm-audit pass (llvm-objdump -d --mcpu=gfx90a) reporting s_waitcnt vmcnt(0)/lgkmcnt(0) density, v_accvgpr copies, and VGPR/LDS cliff headroom on C27-r3 MMQ/MMVQ/FA .co objects plus a Zen 5 llvm-mca companion over libggml-cpu.so."
    },
    {
      "owner": "handoffs/active/rocm-kernel-authoring.md",
      "task_text": "- [ ] **INK2-INLINE-BIAS-COMPACT-1** [inference] Inline dist<relExtent bias + sink init inside C27-r3 fattn-vec/fattn-gqa-verify (removing 48 k_ink2_rel_bias_fa_mask launches & 1.54 GiB/verify at 32K T=8), lift fusion==nullptr in c27r3-mmid-compact (mmvq.cu:4066) for fused gate+up+SITU+Q8_1 epilogue with 1-layer r(n) MI210 microbench, and extend Zen 5 #35g L1d fused up+gate+SwiGLU from MXFP4 to IQ4_XS/Q4_K/Q8_0."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **DF2-SINGLE-SYNC-RING-1** [inference] Collapse common/speculative.cpp:1700-2025 multi-sync host-GPU round-trips (incl. llama_synchronize(ctx_dft) at L1884) into single-sync HIP stream pipelining for greedy single-slot DFlash2/DSpark, add ring_cap >= n_swa + block_size SWA safety assert, and add O(K) (<1 us) lossless SpecFit adaptive depth stopper on hybrid -ncmoe 37 DS41+DSpark."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-QD-NICHE-ARCHIVE-1** [non-inference] Implement a per-niche MAP-Elites qualification archive keyed by (device, workload, prompt_len_bucket, quant, np) requiring bit-exact/KLD admission, >=3 interleaved A/B rounds clearing >max(1%, 2x spread), and clean-room statistical_unit_id cluster collapse + NonWinnerHoldout replay on retained C26/C27 data."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **KVQ-CAUSAL-LEAK-GATE-1** [non-inference] Add a reusable 3-test KV-quant causality gate to INF-80 KLD suites \u2014 (A) 2^10 suffix-V intervention at coprime cuts c_b=32b+((7b+1)%32), (B) full-vs-prefix top-1 flip rate & KL vs F16, and (C) MatX parallel-vs-AR NLL gap (|dNLL|<=1e-4) \u2014 with synthetic leaky-block negative control and FP16/BF16 diagonal requirement for any future <=4-bit token-axis V kernel."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **MOE-CACHE-KEEP-ELDR-1** [non-inference] Offline-fit KEEP's GCV-regularized ridge predictor r_p T (<15 ms/layer) WITHOUT router masking (0.0000 KLD) plus ELDR's block-granular additive int8 expert-count cache (<=6 KiB/block) on retained llama-moe-cache.cpp MCT1 traces to warm-seed ClassLRU crf priorities, paired with an h3-ncnn-style HBM/DDR5 lifetime memory estimator (--estimate-memory)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KPF-TOKENCAKE-OFFLOAD-1** [non-inference] Replay TokenCake's GDN-hybrid-safe intra-agent tool-stall DDR5 offload (first_fit + margin>=max(0.05, 2*transfer_time) + [0.05,0.30] critical-slot reserve over C27-r3 prompt_save/KPF-RS-1 replacing blind cache_idle_slots D2H churn) and wire RebaseKV \u00a77.1 EXACT_AGENTS format-fixer bypass + Prop 3 free logit-margin telemetry into A3B-PRESERVATION."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ADAPTER-MERGE-EVAL-1** [inference] Offline BF16-merge harness-hub/Qwen3.8-27B-super-adapter (for :8083 thinking-medium) and opencode-adapted (for :8080 thinking-off) -> Q8_0 GGUF (forbidding runtime --lora which disables LLAMA_QKV_CONCAT, ffn_up+gate+SwiGLU & Zen 5 repacking), run paired OpenCode A/B on qualified tasks (filtering always-pass/always-fail), and re-measure INF-50 DFlash2 acceptance."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-ATIF-SAFE-CRC-1** [non-inference] Port MIT atif-scan channel-typed tamper/code detectors + safeagents dual raw/decoded selfprotect & assistant-turn-excluded host grounding into epyc-orchestrator (evaluated offline on frozen safeagents-judge-bench holdout + cross-family gemma-4-26B judge per EV-6), and add offline TRACE Conformal Risk Control (alpha=0.10 + breakage-loss check) calibration to tool_picker.py behind default-False flags."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EV-THINKLEAK-PARSER-GUARD-1** [non-inference] Fix live parser bug in epyc-orchestrator/scripts/benchmark/debug_scorer.py:388-389,741 (re.sub('<think>.*?</think>') silently fails to strip pre-</think> leaked reasoning on stray </think> or unclosed <think>) and wire MIT think-leakage MARKERS regex + frac_think_close_no_open telemetry lints onto thinking_off() evals."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-DSWAP-BIAS-AUDIT-1** [non-inference] Adopt MemT eval_v2.py's dswap/dzero (warn_mode_bias) memory-specificity check in MemRL evaluation suites, and run a bounded HIP/CPU build + zero-state/swapped-state recall check on memt.gguf to verify whether recall comes from live state.gguf vs sidecar prior before any INF-50 DFlash2 coexistence test."
    },
    {
      "owner": "handoffs/active/coordination-and-churn-pipeline.md",
      "task_text": "- [ ] **PM-WORKTREE-DISK-RECLAIM-1** [non-inference] Run a dry-run-first audit and safe cleanup (git worktree remove without --force, verifying git cherry origin/main empty and clean status) of the 79/131 already-merged worktrees and orphaned ignored build* trees across /mnt/raid0/llm/worktrees (151 GiB) and /workspace/.worktrees (40 GiB) to reclaim 100-140 GiB on 94%-full ext4 /dev/md127."
    }
  ]
}
```
