# Stage 3 Research-Intake Plan — 2026-12-27 (`intake-20261227-dec27`)

> [!IMPORTANT]
> **Stage-3 Approval Gate:** No `research/intake_index/` shards, handoffs, stubs, or commits have been written yet. Reviewing and approving this plan authorizes Stage 4 filing of all **51** audited entries (`intake-4836`..`4885` new + `intake-4608` mandatory FULL re-encounter) and the **14** paste-ready tasks across **10** compressed immediate packets (`P1`–`P10`).

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Lane Head** | `intake-20261227-dec27` / `epyc-root@397e4d005` (`origin/main@9cba114fc`, `epyc-orchestrator@ac86af640`, `epyc-inference-research@f1368a71d`) |
| **Corpus Scope (Waves `k=0..4`)** | **`51` total sources**: `23` Wave `k=0` (`22` external URLs + `1` inline X text `[INLINE-1]`; `1` mandatory FULL re-encounter `intake-4608`) + `15` Wave `k=1` + `11` Wave `k=2` + `1` Wave `k=3` + `1` Wave `k=4` (`intake-4836`..`4885` new; `10` run-level expansion skips logged cleanly) |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — `0` unwaived findings, `0` capability drift, **`0` waivers**. `report_sha256`: `ba2c0ea824b06ef7fe3a7d27b121c19f4946016906d870d338cd43985d031b41` · file SHA-256: `70bea02addc8cc0585eb6654206e6eed91ab27efdfafa2758ddc180cc0757d9d` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol --effort medium`, `16` shards — 100% MITNC-1.0 compliant!)** — **`378 / 378` anchored claim groups**: `266` entailed, `112` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates, `0` rc_fail. `sc76_audit_sha256`: `70d9dea65d003a7b31734b0e1acd7fa2df3065a89f89fb0ff32e159e8930a7e4` · `inputs_sha256`: `6871bdef212bda74a79c654bd412a93f226b9d8f82a0c2659938b47e60f41029` |
| **Subagent Dispatch Count by Model** | **Initial Stage-2/2b dives (`24` workers, 100% first-try pass, `0` retries):** `10` `claude opus` (`high`, `--max-turns 70`, clean Apache-2.0/MIT/arXiv only) · `14` `codex gpt-6.1-sol` (`high`/`medium`, covering 100% of MITNC-1.0 / OctaQuanta / Strata / libdense / CUA / vLLM diffs). **SC76 sanctioned polish passes:** `15` `claude opus` (`high`) · `12` `codex gpt-6.1-sol` (`medium`). **SC76 second-reader shards:** `16` Codex `gpt-6.2-sol` (`medium`) shards per round (zero Claude contact with any MITNC-1.0 source!). **Main thread (`Gemini`):** coordination, live consumer grounding, Stage-3 synthesis only. |
| **License & Quarantine Firewalls** | **MITNC-1.0 (`mhndayesh/OctaQuanta` `4838`, `alesha-pro/llm.asm` `4843`, `AtomODM` `4864`, `AtomODC` `4881`):** 100% Codex-isolated during intake, zero code/weight reuse (`D1`), file-level provenance gate `OCTA-LICENSE-PROVENANCE-GATE-1` blocks OctaQuanta execution until cleared. **`libdense/*` (`4851`..`4854`):** strictly passive skeptic watchlist `M1` / `D2` (`0` handoffs, `0` installs, `0` CU). |
| **Colab Budget Available** | **`1,661.82 CU`** (`0.00 CU/hr` idle); only one budgeted Colab execution task proposed (**`P6`**: **`~2–4 G4-h` / `<=60 CU`** OpenFrontier-10K Gemini-only re-pilot, `<3.6%` of balance), plus zero-CU drafter-replay infra (`P5`). |
| **Compression Ratio** | `82` raw worker candidates -> **`10` Immediate Work Packets (`P1`–`P10`, `14` paste-ready tasks)** + **`5` Observable Monitors (`M1`–`M5`)** + **`1` Knowledge-Only (`K1`)** + **Explicit Declines (`D1`–`D4`)**. |

### Top Grounded Findings That Shaped the Plan
1. **`InferSSD` (`Apache-2.0`) PRs `#988`/`#990`/`#991`/`#1016` + `llama.cpp #35618` hit live gaps verified in our `llama.cpp-experimental` fork (`P1`):** Our fork still runs two serial wave64 reductions in `gated_delta_net.cu:612-800`, leaves `Q6_K`/`Q2_K` A-side scales un-hoisted in `mmq-vec-dot.cuh:741,1018-1070`, uses `get_int_b1` 17-byte gathers for MXFP4 in `vecdotq.cuh`, lacks `ncols_dst 2..8` hoisting in `mmvq.cu`, and lacks capture-safe cross-stream waits around `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`).
2. **`OpenFrontier-10K` v1.1.1 + HF Discussion `#4` root-caused our Dec-25 `NO_GO` (`P6`):** `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` failed its EOS/integrity gate (`think_integrity=0.15`, `17/20` unended loops) because `72.1%` (`7,249/10,051`) of the dataset are API thinking summaries — only `25.3%` (`2,542`) are unsummarized `antigravity/gemini-4-neon` derivations! Discussion `#4` also proved `>=145/184` `math_mismatch` DPO pairs are LaTeX false negatives. Filtering strictly to `antigravity/gemini-4-neon` + adding a CPU normalize-then-SymPy verifier cleanly sets up the operator-approved `~2–4 G4-h` re-pilot.
3. **Three `MITNC-1.0` repos (`4838`/`4843`/`4864`/`4881`) vs MIT runtime forks (`4837`/`4862`) & `apache-2.0`-declared GGUFs (`4836`/`4863`) require an explicit admission gate (`P2`/`D1`):** Every OctaQuanta/Strata/MITNC source stayed 100% Codex-isolated, and `OCTA-LICENSE-PROVENANCE-GATE-1` strictly gates `OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1` so zero unverified toolkit-exported artifacts enter clean implementation lanes.
4. **`TernaryNet` commit `4fa92f14` (`PR #37`, MIT) is CPU-only (`ggml-cpu` AVX-512 `P5_4`/`T3_7`) and must pair with a `20K–60K` long-reasoning collapse gate (`P3`):** `[INLINE-1]` (`intake-4857`) exposed severe long-reasoning ternary collapse (`35–41%` vs `80.5%` BF16 / `85.0%` IQ2_XS) despite matching BF16 on 1-turn tool calls, and `4839` itself reversed quality at a 32K cap (`98.9%` only at 262K). Extending `quant_loopchk.py::evaluate_reasoning_accuracy_guard` with depth-stratified `8K/32K/65K+` checks guards all `INF-80` low-bit arms.
5. **`TorchSpec` + `tokenspeed#1016` + `kimi-mtp-dataset` directly fix the exact data defects that failed `DS41F-DF2 v1` (`P5`) while `vllm#722`/`#720` harden `INF-50` verifiers (`P4`/`K1`):** Offline CRC32C replay with packed assistant-only loss masks, `fc_norm`/stream startup assertions, and target-regenerated prompts directly unblock `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2 & `DF2-FT-1`. Meanwhile, full diff inspection of `vllm#720` (`intake-4885`) proved `AdaptiveVerificationManager` has `0` occurrences there (`K1`).
6. **`epyc-orchestrator@ac86af640` ALREADY landed `src/cua/linux_sandbox_harness.py` (`AtSpiLinuxCuaAdapter`, `verify_screen_generation`, `execute_action_plan`), so `QwenDive` + PR `#2` (`P9`) is a surgical delta:** Loopback-only TLS (rejecting QwenDive's `0.0.0.0` default), per-seat duplex steering (`barge_in`/`live_steering`/`turn_queue`), PR `#2` bounded held-input ledger + sticky `req_id` cancellation, and MI210 `json_schema` planning.
7. **`libdense/*` (`intake-4851`..`4854`) confirmed passive skeptic watchlist (`M1`/`D2`):** `kv_cavity_o1.cuh` hardcodes `KV_O1_MAX_ACTIVE = 4160` (`64` sink + `2048` retrieved + `2048` local) and README labels `58.3/35.3 min` as analytical projections — zero handoffs, zero host installs, zero Colab spend.

## Work Packets (`P1`–`P10` Immediate · `M1`–`M5` Monitors · `K1` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1 | `cheap-screen-now` | `handoffs/active/kernel-champion-and-promotion.md` | MI210 gfx90a v14.1 HIP Kernels: GDN Single-Reduction Fusion, InferSSD MMQ/MMVQ/MXFP4/Sparse-FA & Capture-Safe Waits |
| P2 | S3/S1/S2 | `cheap-screen-now` | `handoffs/active/quantization-and-low-bit.md` | OctaQuanta / Strata Provenance Firewall (MITNC-1.0 vs MIT/Apache-2.0) & Post-Clearance INF-80 gfx90a/Zen 5 Screen |
| P3 | S3/S2/S1 | `primitive-now` | `handoffs/active/quantization-and-low-bit.md` | INF-80 Deep-Reasoning Collapse Guard (32K/65K+) & TernaryNet T3_7/P5_4 Zen 5 / MI210 Screen |
| P4 | S1/S2/S3 | `primitive-now` | `handoffs/active/speculative-decoding.md` | INF-50 Speculative Verification Parity: Clean-Room Q/K Norm Batch-Invariance & DFlash2/DSpark Support/Recovery/Graph-Cost Contracts |
| P5 | S4 | `primitive-now` | `handoffs/active/colab-training-program.md` | TorchSpec Offline Hidden-State Replay, CRC32C Packed-Mask Store, fc_norm Capture Contract & kimi-mtp-dataset Prompt Mix |
| P6 | S4/S3 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Operator-Approved ~2-4 G4-h OpenFrontier-10K Gemini-Only Re-Pilot, Normalize-Then-SymPy Verifier & Axyndra-4B-R2 Reference |
| P7 | S1/S2 | `cheap-screen-now` | `handoffs/active/kv-cache-program.md` | HorizonKV Transferable Primitives for KVU-20 & DS41F: Staggered Async Refresh, Layerwise Recall Gate & FADV_DONTNEED Spill |
| P8 | S3/S1 | `primitive-now` | `handoffs/active/memory-program.md` | T-MEM Scoped Semantic-Slot Supersession, kb_rag Claim-Family Validity Sidecar & 4-Factor Confidence |
| P9 | S3/S1 | `primitive-now` | `handoffs/active/harness-program.md` | QwenDive Duplex Steering, PR #2 Bounded Held-Input Cancellation & MI210 json_schema Planner on linux_sandbox_harness.py |
| P10 | S1/S3 | `primitive-now` | `handoffs/active/speech-and-multimodal.md` | Vision/Multimodal Encoder Reserve-to-Cap Alignment & Qwen4-35B-A3B-FP8 Control-Token / Placeholder Parity Audit |
| M1 | S2 | `monitor` | `handoffs/active/kv-cache-program.md` | Passive Skeptic Watchlist: libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) under External Content Quarantine |
| M2 | S2 | `monitor` | `handoffs/active/routing-program.md` | Exploratory CPU-Only Monitor: Generative Manifold Networks (GMN bioRxiv v2 & pao-unit/GMN) |
| M3 | S3 | `monitor` | `handoffs/active/quantization-and-low-bit.md` | Monitor: AtomODM/AtomODC On-Demand Construction Principles (MITNC-1.0 Firewall) & Strata Companion Packs |
| M4 | S2 | `monitor` | `handoffs/active/speech-and-multimodal.md` | Monitor: Optional Local SenseVoice int8 4-Thread Edge ASR/Addressee Comparator |
| M5 | S4/S1 | `monitor` | `handoffs/active/speculative-decoding.md` | Monitor: TorchSpec Undocumented Selector/Conv Internals, attn_res Tap Mode & Batch-Global Verification Buckets |
| K1 | S3 | `knowledge-only` | `handoffs/active/speculative-decoding.md` | Knowledge-Only: vLLM PR #720 AVM Attribution Correction & OpenFrontier-10K v1.1.1 Provenance Audit |

## Detailed Immediate Work Packets (`P1`–`P10`)

### P1 — MI210 gfx90a v14.1 HIP Kernels: GDN Single-Reduction Fusion, InferSSD MMQ/MMVQ/MXFP4/Sparse-FA & Capture-Safe Waits
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1` · posture `cheap-screen-now`)
- **Project decision:** Deliver immediate Apache-2.0/MIT gfx90a HIP kernel speedups and eliminate HIP-graph capture race 905 across hybrid offload on MI210.
- **Pinned implementation gap:** `llama.cpp-experimental ggml-cuda/gated_delta_net.cu:612-800, mmq-vec-dot.cuh:741,1018-1070, vecdotq.cuh, mmvq.cu, ggml-cuda.cu:800-810` — Our fork still runs two serial wave64 reductions in GDN, leaves Q6_K/Q2_K A-side scales un-hoisted, uses get_int_b1 byte gathers for MXFP4, lacks MMVQ ncols 2..8 hoisting, and lacks capture-safe cross-stream event waits.
- **Operational opportunity & benefit:** Fuse GDN reductions into one 3-wide wave64 DPP reduction, add ggml_cuda_stream_wait_event_capture_safe(), and port InferSSD #990/#1016/#988 with gfx90a-derived gates. Faster Qwen4/Qwen3.6 GDN decode/verify, faster Q6_K/Q8_0/MXFP4 verify widths 2..8, faster quantized-KV sparse FA, and zero error-905 HIP graph capture races.
- **Execution & rigor controls (6-control floor):** Implementation: experimental v14.1 HIP branch; Probe: isolated MI210 test-backend-ops + ABBA + 20-pass capture stress; Activation: INF-65 champion checklist. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1** [inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`) — done when: `test-backend-ops GATED_DELTA_NET` passes bitwise state equality with `>=5%` MI210 op-time win at decode/verify shapes (or stops at `<3%`/VGPR occupancy drop) AND 4-pass HIP graph capture-overlap stress test passes `>=20/20` without error 905.
- **Immediate deliverable (`RI-261227-02`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1** [inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`) — done when: `test-backend-ops` passes bitwise, VGPR/scratch counts stay non-regressing (`Q4_K n=64` within `+-1%`), and winning `(type, N)` cells clear `>=3%` MI210 ABBA gain (`>=1.3x` at 64K 50%-skip sparse FA if quantized DSA KV is active) while dropping non-winning cells.

### P2 — OctaQuanta / Strata Provenance Firewall (MITNC-1.0 vs MIT/Apache-2.0) & Post-Clearance INF-80 gfx90a/Zen 5 Screen
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md` (`S3/S1/S2` · posture `cheap-screen-now`)
- **Project decision:** Enforce strict license provenance segregation before benchmarking E8P12/QTIP/S4_K (types 47-50) against EXL3-4.00bpw and Q4_K_M on Qwen4-35B-A3B.
- **Pinned implementation gap:** `handoffs/active/quantization-and-low-bit.md (INF-80); epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.frontdoor` — OctaQuanta toolkit & AtomODM carry MITNC-1.0 while runtime forks declare MIT and GGUF cards declare apache-2.0; no gfx90a sdot4 or Cool-48T full-vocab KLD measurement exists.
- **Operational opportunity & benefit:** Complete per-file/per-shard provenance matrix first (OCTA-LICENSE-PROVENANCE-GATE-1), then run scalar oracle, multi-GPU RHT validation, full-vocab KLD, and ABBA only on cleared arms. Eliminates legal/license contamination while cleanly testing whether QTIP/S4_K beats Q4_K_M/EXL3 on MI210 or Zen 5 under full-vocab KLD.
- **Execution & rigor controls (6-control floor):** Implementation: S3 non-inference provenance matrix first; Probe: gated S1/S2 MI210 + Cool-48T KLD/ABBA screen; Activation: >=5% speed or capacity win at matched KLD. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-03`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **OCTA-LICENSE-PROVENANCE-GATE-1** [non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`) — done when: every runtime source file, generated LUT header, and GGUF shard has either affirmative independent/compatible provenance clearance or an explicit rights-holder hold blocking downstream execution.
- **Immediate deliverable (`RI-261227-04`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1** [inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`) — done when: cleared arms either achieve `>=5%` paired speed win (or measured capacity win) at matched KLD/deep-reasoning quality or stop cleanly on first oracle mismatch, `KLD > 0.05`, or `>=10 pp` reasoning loss.

### P3 — INF-80 Deep-Reasoning Collapse Guard (32K/65K+) & TernaryNet T3_7/P5_4 Zen 5 / MI210 Screen
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md` (`S3/S2/S1` · posture `primitive-now`)
- **Project decision:** Catch post-training low-bit long-reasoning collapse invisible to PPL and 1-turn tool checks, and screen MIT TernaryNet T3_7/P5_4 on Zen 5 & MI210.
- **Pinned implementation gap:** `epyc-inference-research@f1368a71d scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard; handoffs/active/quantization-and-low-bit.md` — quant_loopchk lacks mandatory 20K-60K depth-stratified paired long-reasoning accuracy & loop-exhaustion panels, and TernaryNet 4fa92f14 AVX-512/lazy-n-gram/gfx90a coverage is unmeasured locally.
- **Operational opportunity & benefit:** Add depth-stratified 8K/32K/65K+ paired collapse guard to quant_loopchk.py and benchmark TernaryNet 4fa92f14 P5_4/T3_7 CPU offload, lazy n-gram reads, and 1xMI210 tile coverage under that gate. Protects all INF-80 low-bit promotions from catastrophic 40% long-reasoning drops while testing whether 2.41 bpw TernaryNet beats IQ4_XS/EXL3 hybrid offload.
- **Execution & rigor controls (6-control floor):** Implementation: S3 non-inference quant_loopchk extension + planted collapse canary; Probe: S2 Cool-48T & S1 gfx90a screen; Activation: >=98% 262K / >=97% 32K retention. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-05`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **INF80-DEEP-REASONING-COLLAPSE-GUARD-1** [non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`) — done when: unit/canary suite catches a planted long-depth collapse fixture despite passing PPL & 1-turn tool checks, passes matched reference control, and rejects runs with missing depth strata.
- **Immediate deliverable (`RI-261227-06`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1** [inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`) — done when: Zen 5 correctness passes `100%`, warm `--lazy-mode` stays within `2%` of RAM-pinned decode, CPU hybrid beats `IQ4_XS` by `>=1.1x` (`>=40 tok/s`), and paired long-reasoning retention stays `>=98%` at 262K (`>=97%` at 32K) or stops cleanly.

### P4 — INF-50 Speculative Verification Parity: Clean-Room Q/K Norm Batch-Invariance & DFlash2/DSpark Support/Recovery/Graph-Cost Contracts
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S1/S2/S3` · posture `primitive-now`)
- **Project decision:** Prevent silent MTP/DFlash2 greedy divergence from batch-dependent Q/K norm reduction order and harden sampled-verifier support, NaN recovery, and graph-cost accounting.
- **Pinned implementation gap:** `epyc-llama@fdfabc802 common/speculative.cpp:2546-2608, src/models/dflash.cpp:690-716, src/llama-sync-plan.h::llama_specfit_select_depth, ggml_cuda_graph_update_required` — INF-50 lacks B=1..16 Q/K RMSNorm batch-invariance regression tests, top-k-only vs unary-tail support fixtures, malformed-row verifier recovery checks, and physical graph-width/sunk-draft-cost fixtures.
- **Operational opportunity & benefit:** Add clean-room HIP & Zen 5 Q/K norm invariance tests (zero MITNC reuse) and model-free DFlash2/DSpark verifier support, NaN-recovery, allocation-census, and SpecFit graph-cost fixtures. Eliminates silent speculative parity bugs and ensures dynamic-depth/SpecFit evaluations measure real physical graph-bucket cycle throughput.
- **Execution & rigor controls (6-control floor):** Implementation: clean-room fixtures & unit suites; Probe: MI210 HIP & Cool-48T CPU parity runs; Activation: mandatory INF-50 gate. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-07`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **INF50-QKNORM-BATCH-INVAR-PARITY-1** [inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`) — done when: planted perturbation fails deterministically while both MI210 HIP and Zen 5 CPU experimental builds pass bitwise same-backend norm invariance and `0` greedy token divergences across all `B=1..16` frozen and held-out trajectories.
- **Immediate deliverable (`RI-261227-08`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1** [non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`) — done when: all model-free support, non-finite recovery, allocation-census, and graph-cost fixtures execute deterministically and any demonstrated gap has a minimal regression fix.

### P5 — TorchSpec Offline Hidden-State Replay, CRC32C Packed-Mask Store, fc_norm Capture Contract & kimi-mtp-dataset Prompt Mix
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `primitive-now`)
- **Project decision:** Eliminate redundant multi-epoch target regeneration and Stage-1 prompt-mask/template bugs across DF2-FT-1, DSpark, and DS41F-DF2 v2 Colab drafter runs.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md (COLAB-DS41F-1214-DFLASH2-DRAFTER-1 v2, DF2-FT-1); epyc-inference-research df2_dump_format.py` — DS41F-DF2 v1 failed live acceptance due to prompt loss_mask=1 & template mismatch; df2_dump_format lacks per-record CRC32C, packed masks, E(S-R)>=P break-even logs, and fc_norm/stream assertions.
- **Operational opportunity & benefit:** Implement CRC32C packed-mask offline replay store, E(S-R)>=P budget sheet, tokenspeed#1016 fc_norm/stream assertions, target-regenerated kimi-mtp-dataset prompt manifest, and optional 4xSWA+1xFull / DSpark loss arms. Cuts multi-epoch Colab drafter CU burn and directly prevents template/tap/mask defects from recurring in DS41F-DF2 v2 and DF2-FT-1.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference unit & PyTorch-to-llama.cpp <=1e-2 bf16 parity tests; Probe: Colab replay pilot; Activation: default Colab drafter pipeline. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-09`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1** [non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`) — done when: CRC32C/packed-mask/capture-contract unit tests pass `100%`, PyTorch-to-`llama.cpp` `fc_norm` feature parity stays `<=1e-2` bf16 on 8 prompts, and `P/R/S` budget sheet + clean prompt manifest unblock DS41F-DF2 v2 and multi-epoch DF2 replay.

### P6 — Operator-Approved ~2-4 G4-h OpenFrontier-10K Gemini-Only Re-Pilot, Normalize-Then-SymPy Verifier & Axyndra-4B-R2 Reference
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4/S3` · posture `cheap-screen-now`)
- **Project decision:** Re-pilot COLAB-OPENFRONTIER-10K-SFT-PILOT-1 using strictly the 2,542 unsummarized gemini-4-neon traces (fixing prior think_integrity 0.15 NO_GO) and clean up LaTeX math verification.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md (COLAB-OPENFRONTIER-10K-SFT-PILOT-1 open NO_GO EIR@0bcf13b55)` — Prior pilot trained on mixed OpenFrontier rows where 72.1% are API thinking summaries (causing 17/20 unended think loops), and 145+/184 math_mismatch pairs are LaTeX false negatives.
- **Operational opportunity & benefit:** Add CPU normalize-then-SymPy verifier, run <=4 G4-h (<=60 CU) Gemini-only 4B Colab re-pilot (optional JEPA aux arm), and evaluate at 2K/4K/8K budgets vs local Axyndra-4B-R2 Q8_0 reference. Tests whether clean unsummarized reasoning traces lift 4B reasoning without verbosity collapse or PPL/KLD regression at <4% of Colab balance.
- **Execution & rigor controls (6-control floor):** Implementation: CPU SymPy verifier first; Probe: <=4 G4-h Blackwell G4 run + local Cool-48T KLD/PPL check; Activation: think_integrity >= 0.9 & zero PPL/KLD regression. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-10`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1** [non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`) — done when: SymPy verifier clears Discussion `#4` unit tests AND re-pilot achieves `think_integrity_rate >= 0.9` with zero held-out PPL/KLD regression vs base (or stops cleanly at `<=4 G4-h` with unended-count receipt).

### P7 — HorizonKV Transferable Primitives for KVU-20 & DS41F: Staggered Async Refresh, Layerwise Recall Gate & FADV_DONTNEED Spill
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1/S2` · posture `cheap-screen-now`)
- **Project decision:** Cut long-context decode tail latency on DS41F/Qwen4 QSA, gate eviction tiers against streaming needle collapse, and stop KV session saves from evicting weight pages.
- **Pinned implementation gap:** `handoffs/active/kv-cache-program.md (KVU-20, KV-STRIDEKV-S2-QSA-DS41F-1); handoffs/active/deepseek-v41-flash-evaluation.md` — DS41F/QSA index refresh can spike decode p99, kv-cache-program lacks an automated 8-needle 128K/256K layerwise-vs-streaming recall gate, and KV session saves pollute host page cache.
- **Operational opportunity & benefit:** Implement <=1-layer/step double-buffered async index refresh composed with StrideKV s=2, 8-needle 128K/256K layerwise recall gate, and page-aligned fdatasync+POSIX_FADV_DONTNEED KV saves. Lower decode p99/p50 (>=30% target), early detection of streaming eviction recall collapse (0/8 vs 8/8), and flat host RAM page cache across persisted sessions.
- **Execution & rigor controls (6-control floor):** Implementation: KVU-20 & harness code; Probe: 48T ABBA at 32K/128K + 10-save RSS test; Activation: >=30% p99/p50 drop & bit-exact parity. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-11`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-HKV-STAGGER-LAYERWISE-FADV-1** [inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`) — done when: paired 48T ABBA cuts decode `p99/p50` by `>=30%` at `32K`/`128K` with bit-exact greedy parity (`tok/s >= baseline - 1%`, or stops at `<10%`), layerwise recall gate reports both modes cleanly, and 10 KV saves keep page-cache growth `<256 MiB` with bit-exact restore.

### P8 — T-MEM Scoped Semantic-Slot Supersession, kb_rag Claim-Family Validity Sidecar & 4-Factor Confidence
- **Primary owner:** `handoffs/active/memory-program.md` (`S3/S1` · posture `primitive-now`)
- **Project decision:** Eliminate stale-fact contamination in MEM-SWM-LITE and kb_rag without suppressing valid coexisting scoped facts, tested locally with Qwen4-35B-A3B and KnowLine.
- **Pinned implementation gap:** `epyc-orchestrator@ac86af640 orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore, src/retrieval/kb_rag.py; handoffs/active/memory-program.md` — CompressiveRuleStore uses exact-text dedup and kb_rag relies on recency/MaxSim without typed confirm/coexist/supersede version links or calibrated support confidence.
- **Operational opportunity & benefit:** Add offline semantic-slot supersession adapter, kb_rag claim-family validity sidecar, and 4-factor confidence (compatible with JEPA semantic ranker), evaluated on frozen histories and local Pack 2 v3. Expected >=5 pp reduction in stale-current answers at fixed 2,523-token evidence cap with zero false suppression of coexisting historical/scoped facts.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference offline adapter & 60-history fixture tests; Probe: 60-item paired local Qwen4/KnowLine Pack 2 v3 run; Activation: >=5 pp stale drop, <=2 pp answerability loss. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-12`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1** [non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`) — done when: offline transition/kb_rag fixtures achieve `0` false supersessions on held-out coexisting facts and paired MemoryAgentBench reduces stale-answer rate by `>=5 pp` with `<=2 pp` answerability loss (or stops cleanly retaining incumbent).

### P9 — QwenDive Duplex Steering, PR #2 Bounded Held-Input Cancellation & MI210 json_schema Planner on linux_sandbox_harness.py
- **Primary owner:** `handoffs/active/harness-program.md` (`S3/S1` · posture `primitive-now`)
- **Project decision:** Bring full-duplex barge-in/steering, safe held-input release, atomic freshness checks, and local MI210 json_schema planning to our existing Linux CUA sandbox.
- **Pinned implementation gap:** `epyc-orchestrator@ac86af640 src/cua/linux_sandbox_harness.py (AtSpiLinuxCuaAdapter, execute_action_plan, verify_screen_generation, verify_seat_approval)` — linux_sandbox_harness.py lacks per-seat barge_in/live_steering/turn_queue, PR #2 held-input reverse release + sticky req_id cancellation, atomic freshness envelope, and MI210 json_schema action planner.
- **Operational opportunity & benefit:** Extend linux_sandbox_harness.py with loopback-only TLS gateway, opt-in duplex steering, bounded gesture owner, atomic freshness envelope, and closed-allowlist InferenceRequest.json_schema planner. Safe interruptible desktop automation with zero leaked held keys, zero stale-generation actions, and 100% schema-constrained local Qwen4 MI210 planning.
- **Execution & rigor controls (6-control floor):** Implementation: non-inference harness code + positive/negative trace suites; Probe: isolated Wayland/AT-SPI + MI210 json_schema run; Activation: opt-in UFH CUA profile. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-13`, owner `handoffs/active/harness-program.md`):**
  - [ ] **UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1** [non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`) — done when: deterministic positive/negative trace suites pass `100%` with zero post-cancel side effects, zero stale-generation/unauthorized dispatches, zero leaked held inputs, and valid MI210 `json_schema` action plans.

### P10 — Vision/Multimodal Encoder Reserve-to-Cap Alignment & Qwen4-35B-A3B-FP8 Control-Token / Placeholder Parity Audit
- **Primary owner:** `handoffs/active/speech-and-multimodal.md` (`S1/S3` · posture `primitive-now`)
- **Project decision:** Prevent max-resolution image/video OOMs on live vision/OCR servers and verify Qwen4 multimodal control-token, placeholder, and KV-boundary contracts.
- **Pinned implementation gap:** `handoffs/active/speech-and-multimodal.md; epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.qwen4_35b_a3b_q4km_local` — Live vision server launch configs have not been audited for worst-case reserve == request max_pixels/max_frames caps (vLLM #34330), nor checked against official Qwen4-35B-A3B-FP8 tokenizer/config contracts.
- **Operational opportunity & benefit:** Audit vision encoder memory reservations against per-modality caps, verify Qwen4 control-token IDs & block-FP8 metadata, and check vllm#720 placeholder/KV-boundary invariants. Eliminates silent multimodal OOMs and tokenizer/placeholder edge-case mismatches across live vision/OCR and Qwen4 hybrid lanes.
- **Execution & rigor controls (6-control floor):** Implementation: read-only config audit + contract fixture tests; Probe: max-cap image/video zero-OOM check; Activation: close on verified parity or minimal fix. Frozen input manifests/digests, incumbent baseline comparison, retained per-item raw outputs, held-out splits/deterministic negative canaries, complete failure/invalid denominators, and predeclared stop/promotion gates are embedded directly in each task's `done when` contract.
- **Immediate deliverable (`RI-261227-14`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1** [non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`) — done when: max-cap image/video fixtures run with zero OOM matching logged worst-case token reserves and all tokenizer/placeholder/KV-boundary contract checks pass.

## Durable Monitors (`M1`–`M5`), Knowledge-Only (`K1`) & Explicit Declines (`D1`–`D4`)

- **`M1` (`handoffs/active/kv-cache-program.md`, `monitor`):** Passive Skeptic Watchlist: libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) under External Content Quarantine — Closed as passive skeptic watchlist M1 per operator steering #11. Trigger/condition: Monitor-only; trigger: operator-authorized reopening after independent multi-needle, held-out quality, and inclusive wall-time receipts.
- **`M2` (`handoffs/active/routing-program.md`, `monitor`):** Exploratory CPU-Only Monitor: Generative Manifold Networks (GMN bioRxiv v2 & pao-unit/GMN) — Closed as exploratory monitor M2 per operator steering #10 (0 CU Colab). Trigger/condition: Monitor-only; trigger: full v2 manuscript recovery + confirmed non-commercial research fit + >=5% MAE gap over persistence/EWMA/linear AR.
- **`M3` (`handoffs/active/quantization-and-low-bit.md`, `monitor`):** Monitor: AtomODM/AtomODC On-Demand Construction Principles (MITNC-1.0 Firewall) & Strata Companion Packs — Closed as durable monitor M3 with strict MITNC-1.0 zero-reuse firewall. Trigger/condition: Monitor-only; trigger: P2 provenance clearance + active Hy4/Inkling serving need or independent clean-room capacity study.
- **`M4` (`handoffs/active/speech-and-multimodal.md`, `monitor`):** Monitor: Optional Local SenseVoice int8 4-Thread Edge ASR/Addressee Comparator — Closed as durable monitor M4 decoupled from P9. Trigger/condition: Monitor-only; trigger: measured voice/CUA addressee-routing latency bottleneck after P9 lands.
- **`M5` (`handoffs/active/speculative-decoding.md`, `monitor`):** Monitor: TorchSpec Undocumented Selector/Conv Internals, attn_res Tap Mode & Batch-Global Verification Buckets — Closed as durable monitor M5. Trigger/condition: Monitor-only; trigger: TorchSpec DFlash2 code release, AttnRes target adoption, or batched DF2 bucket thrash.
- **`K1` (`handoffs/active/speculative-decoding.md`, `knowledge-only`):** Knowledge-Only: vLLM PR #720 AVM Attribution Correction & OpenFrontier-10K v1.1.1 Provenance Audit — Closed as knowledge-only K1 with permanent archival receipts. Trigger/condition: Knowledge-only; no active checkbox or execution trigger.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`intake-4838`, `4843`, `4864`, `4881` — `OctaQuanta` toolkit, `llm.asm`, `AtomODM`, `AtomODC`):** Code/kernel/weight/dataset reuse declined on **`MITNC-1.0` license flow-down firewall** (clean-room Q/K norm invariance isolated in `P4`; independent file-level provenance audit for MIT runtime forks & `apache-2.0` cards isolated in `P2`).
  - **`D2` (`intake-4851`..`4854` — `libdense/*`):** Host installs, active handoffs, and Colab spend declined under **External Content Quarantine** (hardcoded `KV_O1_MAX_ACTIVE = 4160`, analytical projections, `54,056`-tok 1-needle cert only — parked in skeptic watchlist `M1`).
  - **`D3` (`intake-4855`, `4868`, `4869`, `4873`, `4874` — `TorchSpec` / `TokenSpeed` / `kimi-mtp-dataset`):** 40-GB200 online training topologies, two-node GB300 TP8 / 4×GB200 TP16 serving stacks, and direct Kimi-K2.5 response labels declined on **hardware-envelope mismatch & target tokenizer distribution mismatch** (offline replay recipe & stripped prompts adopted in `P5`).
  - **`D4` (`intake-4844`, `4848`, `4859`, `4861`):** NVMe-primary L4 KV offload on our 1.13 TB DDR5 host (`5×` slower than RAM L4: `139.84s` vs `27.98s`), certified QBox pruning (`0/5,160` pruned on 128-D normalized keys), RDNA4 native FP8 / Blackwell FP4 MMA / NVIDIA `__ldcs` kernel paths (missing hardware on `gfx90a`), and QwenDive's unauthenticated `0.0.0.0` bind & direct host shortcut bypasses — all declined on concrete empirical, architectural, or security grounds.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261227-01 | intake-4841 | [inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`) | P1 / V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1 |
| RI-261227-02 | intake-4859 | [inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`) | P1 / V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1 |
| RI-261227-03 | intake-4838 | [non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`) | P2 / OCTA-LICENSE-PROVENANCE-GATE-1 |
| RI-261227-04 | intake-4836 | [inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`) | P2 / OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1 |
| RI-261227-05 | intake-4857 | [non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`) | P3 / INF80-DEEP-REASONING-COLLAPSE-GUARD-1 |
| RI-261227-06 | intake-4839 | [inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`) | P3 / TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1 |
| RI-261227-07 | intake-4843 | [inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`) | P4 / INF50-QKNORM-BATCH-INVAR-PARITY-1 |
| RI-261227-08 | intake-4884 | [non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`) | P4 / INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1 |
| RI-261227-09 | intake-4855 | [non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`) | P5 / COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1 |
| RI-261227-10 | intake-4608 | [non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`) | P6 / COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1 |
| RI-261227-11 | intake-4844 | [inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`) | P7 / KV-HKV-STAGGER-LAYERWISE-FADV-1 |
| RI-261227-12 | intake-4845 | [non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`) | P8 / MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1 |
| RI-261227-13 | intake-4848 | [non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`) | P9 / UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1 |
| RI-261227-14 | intake-4877 | [non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`) | P10 / MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1 |
| RI-261227-15 | intake-4851 | Keep libdense/* (lifting-the-cat-publication, softspace-local-ai, qwen4-35b-a3b-softspace-1t, hyperfactored-ipr; intake-4851..4854) on passive skeptic watchlist under External Content Quarantine alongside Merc with zero handoffs, zero host installs, and zero Colab spend. | M1 |
| RI-261227-16 | intake-4849 | Retain Generative Manifold Networks (bioRxiv v2 abstract-only intake-4849 + pao-unit/GMN non-commercial research repo intake-4850) as an exploratory CPU-only telemetry monitor (0 CU Colab spend). | M2 |
| RI-261227-17 | intake-4864 | Retain AtomODM/AtomODC storage-vs-transient-compute concurrency crossover principles (strictly zero MITNC-1.0 code/weight reuse) and companion Hy4-Flash/Inkling-2-Mini Strata cards as provenance-gated monitors. | M3 |
| RI-261227-18 | intake-4848 | Monitor optional local 4-thread SenseVoice int8 edge ASR/addressee gating comparator against Whisper :9000 + CS-22 Silero VAD + D5 pre-router on Cool-48T. | M4 |
| RI-261227-19 | intake-4868 | Monitor TorchSpec undocumented dflash_config selector_rank=256/top_k=16 & grouped conv internals, attn_res cross-block tap mode for future AttnRes targets, and DF2-GRAPH-BUCKET-K-NP-SCREEN-1 batch-global buckets. | M5 |
| RI-261227-20 | intake-4885 | Record ground-truth attribution correction for vLLM PR #720 (0 occurrences of AdaptiveVerificationManager; PR covers DS4 Vision + fixed model-specific spec depth) and OpenFrontier-10K v1.1.1 provenance breakdown (25.3% native vs 72.1% summaries; 13,841 config sum). | K1 |
| RI-261227-21 | intake-4838 | Decline any reuse of source code, kernels, weights, datasets, or derived artifacts from MITNC-1.0 repositories (mhndayesh/OctaQuanta, alesha-pro/llm.asm, mhndayesh/AtomODM-on-demand-construct, AtomODC). | decline: mitnc license flow-down firewall prohibits code, weight, or derivative reuse |
| RI-261227-22 | intake-4851 | Decline host installs, active handoffs, and Colab spend on libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) under External Content Quarantine. | decline: unverified analytical projections and hardcoded 4160 active window under external content quarantine |
| RI-261227-23 | intake-4855 | Decline 40-gpu online frontier training topologies, multi-node serving stacks, and direct cross-model Kimi-K2.5 response labels for Qwen/DS41F drafters. | decline: hardware envelope mismatch and wrong target tokenizer distribution for local drafters |
| RI-261227-24 | intake-4844 | Decline nvme-primary l4 kv offload on 1.13 tb ddr5 host, certified qbox pruning on 128-d normalized keys, non-cdna fp8/fp4/ldcs kernel paths, and unauthenticated 0.0.0.0 cua binds or direct host shortcut bypasses. | decline: empirically slower nvme tier vs host ram, zero qbox pruning on normalized keys, missing gfx90a fp8/fp4 hardware, and loopback security boundary |

## Stage-4 Corpus Disposition Summary (All 51 Audited Sources)

Upon approval of this Stage 3 plan, Stage 4 will append all **50** new audited entries (`intake-4836`..`4885`, Waves `k=0..4`) and update the **1** mandatory FULL re-encounter (`intake-4608`) in the sharded intake index (`research/intake_index/part-4501-5000.yaml` + `manifest.yaml` via `scripts/research/intake_index_io.py`) with complete `claim_anchors`, `stage2_quality_sha256`, `sc76_audit_sha256`, and `integration_disposition` mappings:
- **`integrated` (mapped to `P1`–`P10`):** `37` entries (`intake-4608`, `4836`, `4837`, `4839`..`4842`, `4844`..`4848`, `4855`..`4863`, `4865`..`4877`, `4882`..`4884`).
- **`monitor` (mapped to `M2`, `M3`, `M4`, `M5`, plus `D1`-firewalled clean-room parity reference):** `6` entries (`intake-4843`, `4849`, `4850`, `4878`..`4880`).
- **`knowledge_only` (mapped to `K1`):** `1` entry (`intake-4885` `vllm#720` AVM attribution correction; multimodal contract invariants folded into `P4`/`P10`).
- **`not_applicable` (mapped to passive skeptic watchlist `M1` / `D2`):** `4` entries (`intake-4851`..`4854` `libdense/*`).
- **`declined` (mapped to `MITNC-1.0` firewall `D1` / principles-only `M3`):** `3` entries (`intake-4838`, `4864`, `4881`).
- **Exact total:** `37 + 6 + 1 + 4 + 3 = 51` audited sources (`0` overlaps, `0` dropped).

## Operator Decisions to Confirm Before Stage 4

1. **Full Stage-4 filing scope (`51` entries -> sharded `research/intake_index/part-4501-5000.yaml` + `manifest.yaml`, `24` deep dives, `14` tasks across `P1`–`P10`):** Confirm filing `P1`–`P10` (`14` paste-ready checkboxes), `M1`–`M5`, `K1`, and `D1`–`D4` cleanly into `epyc-root` via `scripts/research/intake_index_io.py`, followed by `S0` dispatch.
2. **Colab spend (`P6` `COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1`):** Confirm **`~2–4 G4-h` (`<=60 CU` of `1,661.82 CU`)** for the strictly `antigravity/gemini-4-neon`-filtered 4B re-pilot (replacing mixed-summary prior `NO_GO` `think_integrity=0.15`), gated on `think_integrity >= 0.9` and zero held-out PPL/KLD regression (plus optional `--jepa-aux-lambda 0.25` anti-forgetting arm). Confirm `0 CU` spend on `M2` (`GMN`) and `M1`/`D2` (`libdense/*`).
3. **`MITNC-1.0` & OctaQuanta admission firewall (`P2` & `D1`):** Confirm keeping `OCTA-LICENSE-PROVENANCE-GATE-1` as a hard prerequisite blocking `OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1` until file- and shard-level provenance separates MIT runtime forks / `apache-2.0`-declared GGUFs from `MITNC-1.0` toolkit/AtomODM flow-down restrictions (zero `MITNC-1.0` code/weight reuse; clean-room Q/K norm invariance only in `P4`).

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-4608",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "2026-12-27 mandatory FULL re-encounter of aimar00/OpenFrontier-10K v1.1.1 (rev 9464ec5b: 2,542/10,051 [25.3%] antigravity/gemini-4-neon unsummarized derivations vs 7,249 [72.1%] API summaries) + HF Discussion #4 (intake-4846) + Axyndra-4B-R2 (intake-4847) distilled into P6 (COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1) and K1."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Deliver immediate Apache-2.0/MIT gfx90a HIP kernel speedups and eliminate HIP-graph capture race 905 across hybrid offload on MI210.",
      "implementation_ref": "llama.cpp-experimental ggml-cuda/gated_delta_net.cu:612-800, mmq-vec-dot.cuh:741,1018-1070, vecdotq.cuh, mmvq.cu, ggml-cuda.cu:800-810",
      "gap": "Our fork still runs two serial wave64 reductions in GDN, leaves Q6_K/Q2_K A-side scales un-hoisted, uses get_int_b1 byte gathers for MXFP4, lacks MMVQ ncols 2..8 hoisting, and lacks capture-safe cross-stream event waits.",
      "operational_change": "Fuse GDN reductions into one 3-wide wave64 DPP reduction, add ggml_cuda_stream_wait_event_capture_safe(), and port InferSSD #990/#1016/#988 with gfx90a-derived gates.",
      "benefit_direction": "Faster Qwen4/Qwen3.6 GDN decode/verify, faster Q6_K/Q8_0/MXFP4 verify widths 2..8, faster quantized-KV sparse FA, and zero error-905 HIP graph capture races.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: experimental v14.1 HIP branch; Probe: isolated MI210 test-backend-ops + ABBA + 20-pass capture stress; Activation: INF-65 champion checklist.",
      "closure_basis": "Two tightly bounded S1 tasks retained (V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1, V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1) with explicit bitwise and <3% futility stop rules."
    },
    "P2": {
      "project_objective": "Enforce strict license provenance segregation before benchmarking E8P12/QTIP/S4_K (types 47-50) against EXL3-4.00bpw and Q4_K_M on Qwen4-35B-A3B.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.frontdoor",
      "gap": "OctaQuanta toolkit & AtomODM carry MITNC-1.0 while runtime forks declare MIT and GGUF cards declare apache-2.0; no gfx90a sdot4 or Cool-48T full-vocab KLD measurement exists.",
      "operational_change": "Complete per-file/per-shard provenance matrix first (OCTA-LICENSE-PROVENANCE-GATE-1), then run scalar oracle, multi-GPU RHT validation, full-vocab KLD, and ABBA only on cleared arms.",
      "benefit_direction": "Eliminates legal/license contamination while cleanly testing whether QTIP/S4_K beats Q4_K_M/EXL3 on MI210 or Zen 5 under full-vocab KLD.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Implementation: S3 non-inference provenance matrix first; Probe: gated S1/S2 MI210 + Cool-48T KLD/ABBA screen; Activation: >=5% speed or capacity win at matched KLD.",
      "closure_basis": "Two strictly ordered tasks retained (OCTA-LICENSE-PROVENANCE-GATE-1 gating OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1); MITNC-1.0 toolkit/AtomODM declined in D1."
    },
    "P3": {
      "project_objective": "Catch post-training low-bit long-reasoning collapse invisible to PPL and 1-turn tool checks, and screen MIT TernaryNet T3_7/P5_4 on Zen 5 & MI210.",
      "implementation_ref": "epyc-inference-research@f1368a71d scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard; handoffs/active/quantization-and-low-bit.md",
      "gap": "quant_loopchk lacks mandatory 20K-60K depth-stratified paired long-reasoning accuracy & loop-exhaustion panels, and TernaryNet 4fa92f14 AVX-512/lazy-n-gram/gfx90a coverage is unmeasured locally.",
      "operational_change": "Add depth-stratified 8K/32K/65K+ paired collapse guard to quant_loopchk.py and benchmark TernaryNet 4fa92f14 P5_4/T3_7 CPU offload, lazy n-gram reads, and 1xMI210 tile coverage under that gate.",
      "benefit_direction": "Protects all INF-80 low-bit promotions from catastrophic 40% long-reasoning drops while testing whether 2.41 bpw TernaryNet beats IQ4_XS/EXL3 hybrid offload.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Implementation: S3 non-inference quant_loopchk extension + planted collapse canary; Probe: S2 Cool-48T & S1 gfx90a screen; Activation: >=98% 262K / >=97% 32K retention.",
      "closure_basis": "Two complementary tasks retained (INF80-DEEP-REASONING-COLLAPSE-GUARD-1 and TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1)."
    },
    "P4": {
      "project_objective": "Prevent silent MTP/DFlash2 greedy divergence from batch-dependent Q/K norm reduction order and harden sampled-verifier support, NaN recovery, and graph-cost accounting.",
      "implementation_ref": "epyc-llama@fdfabc802 common/speculative.cpp:2546-2608, src/models/dflash.cpp:690-716, src/llama-sync-plan.h::llama_specfit_select_depth, ggml_cuda_graph_update_required",
      "gap": "INF-50 lacks B=1..16 Q/K RMSNorm batch-invariance regression tests, top-k-only vs unary-tail support fixtures, malformed-row verifier recovery checks, and physical graph-width/sunk-draft-cost fixtures.",
      "operational_change": "Add clean-room HIP & Zen 5 Q/K norm invariance tests (zero MITNC reuse) and model-free DFlash2/DSpark verifier support, NaN-recovery, allocation-census, and SpecFit graph-cost fixtures.",
      "benefit_direction": "Eliminates silent speculative parity bugs and ensures dynamic-depth/SpecFit evaluations measure real physical graph-bucket cycle throughput.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Implementation: clean-room fixtures & unit suites; Probe: MI210 HIP & Cool-48T CPU parity runs; Activation: mandatory INF-50 gate.",
      "closure_basis": "Two focused tasks retained (INF50-QKNORM-BATCH-INVAR-PARITY-1, INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1); MITNC-1.0 llm.asm code declined in D1."
    },
    "P5": {
      "project_objective": "Eliminate redundant multi-epoch target regeneration and Stage-1 prompt-mask/template bugs across DF2-FT-1, DSpark, and DS41F-DF2 v2 Colab drafter runs.",
      "implementation_ref": "handoffs/active/colab-training-program.md (COLAB-DS41F-1214-DFLASH2-DRAFTER-1 v2, DF2-FT-1); epyc-inference-research df2_dump_format.py",
      "gap": "DS41F-DF2 v1 failed live acceptance due to prompt loss_mask=1 & template mismatch; df2_dump_format lacks per-record CRC32C, packed masks, E(S-R)>=P break-even logs, and fc_norm/stream assertions.",
      "operational_change": "Implement CRC32C packed-mask offline replay store, E(S-R)>=P budget sheet, tokenspeed#1016 fc_norm/stream assertions, target-regenerated kimi-mtp-dataset prompt manifest, and optional 4xSWA+1xFull / DSpark loss arms.",
      "benefit_direction": "Cuts multi-epoch Colab drafter CU burn and directly prevents template/tap/mask defects from recurring in DS41F-DF2 v2 and DF2-FT-1.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: non-inference unit & PyTorch-to-llama.cpp <=1e-2 bf16 parity tests; Probe: Colab replay pilot; Activation: default Colab drafter pipeline.",
      "closure_basis": "Single unified Colab drafter-infra task COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1 retained; frontier 40-GB200 stacks & direct Kimi labels declined in D3."
    },
    "P6": {
      "project_objective": "Re-pilot COLAB-OPENFRONTIER-10K-SFT-PILOT-1 using strictly the 2,542 unsummarized gemini-4-neon traces (fixing prior think_integrity 0.15 NO_GO) and clean up LaTeX math verification.",
      "implementation_ref": "handoffs/active/colab-training-program.md (COLAB-OPENFRONTIER-10K-SFT-PILOT-1 open NO_GO EIR@0bcf13b55)",
      "gap": "Prior pilot trained on mixed OpenFrontier rows where 72.1% are API thinking summaries (causing 17/20 unended think loops), and 145+/184 math_mismatch pairs are LaTeX false negatives.",
      "operational_change": "Add CPU normalize-then-SymPy verifier, run <=4 G4-h (<=60 CU) Gemini-only 4B Colab re-pilot (optional JEPA aux arm), and evaluate at 2K/4K/8K budgets vs local Axyndra-4B-R2 Q8_0 reference.",
      "benefit_direction": "Tests whether clean unsummarized reasoning traces lift 4B reasoning without verbosity collapse or PPL/KLD regression at <4% of Colab balance.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: CPU SymPy verifier first; Probe: <=4 G4-h Blackwell G4 run + local Cool-48T KLD/PPL check; Activation: think_integrity >= 0.9 & zero PPL/KLD regression.",
      "closure_basis": "Single bounded task COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1 retained resolving intake-4608 re-encounter, 4846, and 4847."
    },
    "P7": {
      "project_objective": "Cut long-context decode tail latency on DS41F/Qwen4 QSA, gate eviction tiers against streaming needle collapse, and stop KV session saves from evicting weight pages.",
      "implementation_ref": "handoffs/active/kv-cache-program.md (KVU-20, KV-STRIDEKV-S2-QSA-DS41F-1); handoffs/active/deepseek-v41-flash-evaluation.md",
      "gap": "DS41F/QSA index refresh can spike decode p99, kv-cache-program lacks an automated 8-needle 128K/256K layerwise-vs-streaming recall gate, and KV session saves pollute host page cache.",
      "operational_change": "Implement <=1-layer/step double-buffered async index refresh composed with StrideKV s=2, 8-needle 128K/256K layerwise recall gate, and page-aligned fdatasync+POSIX_FADV_DONTNEED KV saves.",
      "benefit_direction": "Lower decode p99/p50 (>=30% target), early detection of streaming eviction recall collapse (0/8 vs 8/8), and flat host RAM page cache across persisted sessions.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: KVU-20 & harness code; Probe: 48T ABBA at 32K/128K + 10-save RSS test; Activation: >=30% p99/p50 drop & bit-exact parity.",
      "closure_basis": "Single unified task KV-HKV-STAGGER-LAYERWISE-FADV-1 retained; NVMe-primary L4 and certified QBox explicitly declined in D4."
    },
    "P8": {
      "project_objective": "Eliminate stale-fact contamination in MEM-SWM-LITE and kb_rag without suppressing valid coexisting scoped facts, tested locally with Qwen4-35B-A3B and KnowLine.",
      "implementation_ref": "epyc-orchestrator@ac86af640 orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore, src/retrieval/kb_rag.py; handoffs/active/memory-program.md",
      "gap": "CompressiveRuleStore uses exact-text dedup and kb_rag relies on recency/MaxSim without typed confirm/coexist/supersede version links or calibrated support confidence.",
      "operational_change": "Add offline semantic-slot supersession adapter, kb_rag claim-family validity sidecar, and 4-factor confidence (compatible with JEPA semantic ranker), evaluated on frozen histories and local Pack 2 v3.",
      "benefit_direction": "Expected >=5 pp reduction in stale-current answers at fixed 2,523-token evidence cap with zero false suppression of coexisting historical/scoped facts.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Implementation: non-inference offline adapter & 60-history fixture tests; Probe: 60-item paired local Qwen4/KnowLine Pack 2 v3 run; Activation: >=5 pp stale drop, <=2 pp answerability loss.",
      "closure_basis": "Single unified memory task MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1 retained covering all T-MEM consumer gaps."
    },
    "P9": {
      "project_objective": "Bring full-duplex barge-in/steering, safe held-input release, atomic freshness checks, and local MI210 json_schema planning to our existing Linux CUA sandbox.",
      "implementation_ref": "epyc-orchestrator@ac86af640 src/cua/linux_sandbox_harness.py (AtSpiLinuxCuaAdapter, execute_action_plan, verify_screen_generation, verify_seat_approval)",
      "gap": "linux_sandbox_harness.py lacks per-seat barge_in/live_steering/turn_queue, PR #2 held-input reverse release + sticky req_id cancellation, atomic freshness envelope, and MI210 json_schema action planner.",
      "operational_change": "Extend linux_sandbox_harness.py with loopback-only TLS gateway, opt-in duplex steering, bounded gesture owner, atomic freshness envelope, and closed-allowlist InferenceRequest.json_schema planner.",
      "benefit_direction": "Safe interruptible desktop automation with zero leaked held keys, zero stale-generation actions, and 100% schema-constrained local Qwen4 MI210 planning.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: non-inference harness code + positive/negative trace suites; Probe: isolated Wayland/AT-SPI + MI210 json_schema run; Activation: opt-in UFH CUA profile.",
      "closure_basis": "Single unified CUA delta task UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1 retained; 0.0.0.0 bind/host bypasses declined in D4; optional SenseVoice ASR monitored in M4."
    },
    "P10": {
      "project_objective": "Prevent max-resolution image/video OOMs on live vision/OCR servers and verify Qwen4 multimodal control-token, placeholder, and KV-boundary contracts.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md; epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.qwen4_35b_a3b_q4km_local",
      "gap": "Live vision server launch configs have not been audited for worst-case reserve == request max_pixels/max_frames caps (vLLM #34330), nor checked against official Qwen4-35B-A3B-FP8 tokenizer/config contracts.",
      "operational_change": "Audit vision encoder memory reservations against per-modality caps, verify Qwen4 control-token IDs & block-FP8 metadata, and check vllm#720 placeholder/KV-boundary invariants.",
      "benefit_direction": "Eliminates silent multimodal OOMs and tokenizer/placeholder edge-case mismatches across live vision/OCR and Qwen4 hybrid lanes.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Implementation: read-only config audit + contract fixture tests; Probe: max-cap image/video zero-OOM check; Activation: close on verified parity or minimal fix.",
      "closure_basis": "Single crisp reliability task MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1 retained covering intake-4872, 4876, 4877, and 4885 multimodal invariants."
    },
    "M1": {
      "project_objective": "Record libdense claims strictly under External Content Quarantine alongside Merc with zero handoffs, zero host installs, and zero Colab spend.",
      "implementation_ref": "handoffs/active/kv-cache-program.md (M4 Merc watchlist); intake-4851..4854",
      "gap": "Code inspection confirmed kv_cavity_o1.cuh hardcodes KV_O1_MAX_ACTIVE=4160, README labels 58.3/35.3 min as analytical projections, and only 54,056-tok 1-needle cert exists.",
      "operational_change": "Passive monitor only; zero host installs, zero handoffs, zero Colab spend.",
      "benefit_direction": "Protects engineering and compute budgets from unverified analytical projections while preserving falsifiable reopening criteria.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Monitor-only; trigger: operator-authorized reopening after independent multi-needle, held-out quality, and inclusive wall-time receipts.",
      "closure_basis": "Closed as passive skeptic watchlist M1 per operator steering #11."
    },
    "M2": {
      "project_objective": "Track GMN as a low-medium exploratory CPU-only delay-manifold telemetry predictor candidate with zero Colab budget.",
      "implementation_ref": "handoffs/active/routing-program.md (RoutingStageTiming.telemetry); intake-4849, intake-4850",
      "gap": "Retained bioRxiv HTML carried only 5,962 B abstract/metadata, and pao-unit/GMN carries a non-commercial research/educational copyright notice.",
      "operational_change": "Monitor only (0 CU Colab spend); trigger bounded 30-min CPU screen only after full v2 body recovery and verified telemetry forecasting gap.",
      "benefit_direction": "Avoids spending GPU/Colab resources on incomplete exploratory preprints while keeping a clean CPU-only evaluation path.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; trigger: full v2 manuscript recovery + confirmed non-commercial research fit + >=5% MAE gap over persistence/EWMA/linear AR.",
      "closure_basis": "Closed as exploratory monitor M2 per operator steering #10 (0 CU Colab)."
    },
    "M3": {
      "project_objective": "Preserve storage-vs-transient-compute concurrency crossover principles (zero MITNC-1.0 reuse) and track Hy4-Flash/Inkling-2-Mini Strata companion packs.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (P2 OCTA-LICENSE-PROVENANCE-GATE-1); intake-4864, 4878..4881",
      "gap": "AtomODM/AtomODC are MITNC-1.0 360M/3B-tok PoCs; Hy4-Flash & Inkling-2-Mini Strata packs await P2 provenance clearance and active serving demand.",
      "operational_change": "Monitor only; maintain strict MITNC-1.0 segregation (D1) and reopen only via an independently cleared design or after P2 clears Strata provenance.",
      "benefit_direction": "Preserves architectural insight on persistent-vs-transient memory without violating MITNC-1.0 or expanding unprioritized model families.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Monitor-only; trigger: P2 provenance clearance + active Hy4/Inkling serving need or independent clean-room capacity study.",
      "closure_basis": "Closed as durable monitor M3 with strict MITNC-1.0 zero-reuse firewall."
    },
    "M4": {
      "project_objective": "Track SenseVoice int8 4-thread edge ASR/addressee gating as an optional comparator against Whisper :9000 + CS-22 Silero VAD + D5 pre-router.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md (CS-21/CS-22); intake-4848",
      "gap": "Live Whisper :9000 + CS-22 Silero VAD cascade already satisfies current voice EOT targets; duplex steering priority is P9.",
      "operational_change": "Monitor only; benchmark 4-thread Cool-48T SenseVoice vs Whisper only if duplex wake/addressee latency becomes a bottleneck after P9.",
      "benefit_direction": "Keeps P9 tightly focused on duplex harness contracts while retaining an optional low-latency ASR comparator.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Monitor-only; trigger: measured voice/CUA addressee-routing latency bottleneck after P9 lands.",
      "closure_basis": "Closed as durable monitor M4 decoupled from P9."
    },
    "M5": {
      "project_objective": "Track TorchSpec's dflash_config selector_rank=256/top_k=16 & grouped conv code release, AttnRes tap capture, and batch-global verification buckets.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (DF2-GRAPH-BUCKET-K-NP-SCREEN-1); intake-4868, 4873, 4885",
      "gap": "dflash_config selector/conv semantics are undocumented pending code release, Qwen targets use plain prefix residuals (not AttnRes), and batch-global buckets already have a monitor.",
      "operational_change": "Monitor only; fold into DF2-FT-1 / INF-50 once upstream releases DFlash2 model code or an AttnRes target enters our serving matrix.",
      "benefit_direction": "Avoids speculative reverse-engineering of undocumented config fields while capturing exact upgrade triggers.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Monitor-only; trigger: TorchSpec DFlash2 code release, AttnRes target adoption, or batched DF2 bucket thrash.",
      "closure_basis": "Closed as durable monitor M5."
    },
    "K1": {
      "project_objective": "Preserve exact attribution receipts correcting two upstream summary claims: PR #720 contains zero AdaptiveVerificationManager code, and OpenFrontier-10K default split is 72.1% API summaries.",
      "implementation_ref": "handoffs/active/speculative-decoding.md & colab-training-program.md; intake-4608, intake-4885",
      "gap": "Downstream planners could otherwise assume vLLM #720 implements dynamic AVM or treat OpenFrontier-10K's 13,841 config sum as native traces.",
      "operational_change": "Knowledge-only permanent record in research/intake_index/ and Stage-4 deep-dive archive.",
      "benefit_direction": "Prevents recurring attribution errors across INF-50 dynamic-depth and Colab SFT data selection.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Knowledge-only; no active checkbox or execution trigger.",
      "closure_basis": "Closed as knowledge-only K1 with permanent archival receipts."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-4841",
      "implementation_ref": "llama.cpp-experimental ggml-cuda/gated_delta_net.cu:612-800, mmq-vec-dot.cuh:741,1018-1070, vecdotq.cuh, mmvq.cu, ggml-cuda.cu:800-810",
      "mechanism": "MI210 gfx90a v14.1 HIP Kernels: GDN Single-Reduction Fusion, InferSSD MMQ/MMVQ/MXFP4/Sparse-FA & Capture-Safe Waits",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-01"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/kernel-champion-and-promotion.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-4859",
      "implementation_ref": "llama.cpp-experimental ggml-cuda/gated_delta_net.cu:612-800, mmq-vec-dot.cuh:741,1018-1070, vecdotq.cuh, mmvq.cu, ggml-cuda.cu:800-810",
      "mechanism": "MI210 gfx90a v14.1 HIP Kernels: GDN Single-Reduction Fusion, InferSSD MMQ/MMVQ/MXFP4/Sparse-FA & Capture-Safe Waits",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-02"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/kernel-champion-and-promotion.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-4838",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.frontdoor",
      "mechanism": "OctaQuanta / Strata Provenance Firewall (MITNC-1.0 vs MIT/Apache-2.0) & Post-Clearance INF-80 gfx90a/Zen 5 Screen",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-03"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/quantization-and-low-bit.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-4836",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.frontdoor",
      "mechanism": "OctaQuanta / Strata Provenance Firewall (MITNC-1.0 vs MIT/Apache-2.0) & Post-Clearance INF-80 gfx90a/Zen 5 Screen",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-04"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/quantization-and-low-bit.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-4857",
      "implementation_ref": "epyc-inference-research@f1368a71d scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard; handoffs/active/quantization-and-low-bit.md",
      "mechanism": "INF-80 Deep-Reasoning Collapse Guard (32K/65K+) & TernaryNet T3_7/P5_4 Zen 5 / MI210 Screen",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-05"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/quantization-and-low-bit.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-4839",
      "implementation_ref": "epyc-inference-research@f1368a71d scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard; handoffs/active/quantization-and-low-bit.md",
      "mechanism": "INF-80 Deep-Reasoning Collapse Guard (32K/65K+) & TernaryNet T3_7/P5_4 Zen 5 / MI210 Screen",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-06"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/quantization-and-low-bit.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-4843",
      "implementation_ref": "epyc-llama@fdfabc802 common/speculative.cpp:2546-2608, src/models/dflash.cpp:690-716, src/llama-sync-plan.h::llama_specfit_select_depth, ggml_cuda_graph_update_required",
      "mechanism": "INF-50 Speculative Verification Parity: Clean-Room Q/K Norm Batch-Invariance & DFlash2/DSpark Support/Recovery/Graph-Cost Contracts",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-07"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/speculative-decoding.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-4884",
      "implementation_ref": "epyc-llama@fdfabc802 common/speculative.cpp:2546-2608, src/models/dflash.cpp:690-716, src/llama-sync-plan.h::llama_specfit_select_depth, ggml_cuda_graph_update_required",
      "mechanism": "INF-50 Speculative Verification Parity: Clean-Room Q/K Norm Batch-Invariance & DFlash2/DSpark Support/Recovery/Graph-Cost Contracts",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-08"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/speculative-decoding.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-4855",
      "implementation_ref": "handoffs/active/colab-training-program.md (COLAB-DS41F-1214-DFLASH2-DRAFTER-1 v2, DF2-FT-1); epyc-inference-research df2_dump_format.py",
      "mechanism": "TorchSpec Offline Hidden-State Replay, CRC32C Packed-Mask Store, fc_norm Capture Contract & kimi-mtp-dataset Prompt Mix",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-09"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/colab-training-program.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-4608",
      "implementation_ref": "handoffs/active/colab-training-program.md (COLAB-OPENFRONTIER-10K-SFT-PILOT-1 open NO_GO EIR@0bcf13b55)",
      "mechanism": "Operator-Approved ~2-4 G4-h OpenFrontier-10K Gemini-Only Re-Pilot, Normalize-Then-SymPy Verifier & Axyndra-4B-R2 Reference",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-10"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/colab-training-program.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-4844",
      "implementation_ref": "handoffs/active/kv-cache-program.md (KVU-20, KV-STRIDEKV-S2-QSA-DS41F-1); handoffs/active/deepseek-v41-flash-evaluation.md",
      "mechanism": "HorizonKV Transferable Primitives for KVU-20 & DS41F: Staggered Async Refresh, Layerwise Recall Gate & FADV_DONTNEED Spill",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-11"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/kv-cache-program.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-4845",
      "implementation_ref": "epyc-orchestrator@ac86af640 orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore, src/retrieval/kb_rag.py; handoffs/active/memory-program.md",
      "mechanism": "T-MEM Scoped Semantic-Slot Supersession, kb_rag Claim-Family Validity Sidecar & 4-Factor Confidence",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-12"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/memory-program.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-4848",
      "implementation_ref": "epyc-orchestrator@ac86af640 src/cua/linux_sandbox_harness.py (AtSpiLinuxCuaAdapter, execute_action_plan, verify_screen_generation, verify_seat_approval)",
      "mechanism": "QwenDive Duplex Steering, PR #2 Bounded Held-Input Cancellation & MI210 json_schema Planner on linux_sandbox_harness.py",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-13"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/harness-program.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-4877",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md; epyc-orchestrator@ac86af640 orchestration/model_registry.yaml roles.qwen4_35b_a3b_q4km_local",
      "mechanism": "Vision/Multimodal Encoder Reserve-to-Cap Alignment & Qwen4-35B-A3B-FP8 Control-Token / Placeholder Parity Audit",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261227-14"
      ],
      "basis": "Verified Stage-2/2b evidence mapped to live consumer gap in handoffs/active/speech-and-multimodal.md; zero overlap with existing open checkboxes."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-4851",
      "implementation_ref": "handoffs/active/kv-cache-program.md (M4 Merc watchlist); intake-4851..4854",
      "mechanism": "Keep libdense/* (lifting-the-cat-publication, softspace-local-ai, qwen4-35b-a3b-softspace-1t, hyperfactored-ipr; intake-",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-15"
      ],
      "basis": "Monitor M1 owned by handoffs/active/kv-cache-program.md; confirmed KV_O1_MAX_ACTIVE=4160, analytical projections, and 54,056-tok 1-needle cert only."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-4849",
      "implementation_ref": "handoffs/active/routing-program.md (RoutingStageTiming.telemetry); intake-4849, intake-4850",
      "mechanism": "Retain Generative Manifold Networks (bioRxiv v2 abstract-only intake-4849 + pao-unit/GMN non-commercial research repo in",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-16"
      ],
      "basis": "Monitor M2 owned by handoffs/active/routing-program.md; trigger: body-bearing v2 manuscript recovery, non-commercial scope fit, and measured MAE gap over EWMA/AR on RoutingStageTiming.telemetry."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-4864",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (P2 OCTA-LICENSE-PROVENANCE-GATE-1); intake-4864, 4878..4881",
      "mechanism": "Retain AtomODM/AtomODC storage-vs-transient-compute concurrency crossover principles (strictly zero MITNC-1.0 code/weigh",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-17"
      ],
      "basis": "Monitor M3 owned by handoffs/active/quantization-and-low-bit.md; AtomODM is 360M/3B-tok PoC under MITNC-1.0 firewall (D1); companion Strata packs wait on P2 provenance clearance."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-4848",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md (CS-21/CS-22); intake-4848",
      "mechanism": "Monitor optional local 4-thread SenseVoice int8 edge ASR/addressee gating comparator against Whisper :9000 + CS-22 Siler",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-18"
      ],
      "basis": "Monitor M4 owned by handoffs/active/speech-and-multimodal.md; trigger: live duplex voice/CUA addressee-routing latency becomes a measured bottleneck after P9 lands."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-4868",
      "implementation_ref": "handoffs/active/speculative-decoding.md (DF2-GRAPH-BUCKET-K-NP-SCREEN-1); intake-4868, 4873, 4885",
      "mechanism": "Monitor TorchSpec undocumented dflash_config selector_rank=256/top_k=16 & grouped conv internals, attn_res cross-block t",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "M5",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-19"
      ],
      "basis": "Monitor M5 owned by handoffs/active/speculative-decoding.md; triggers: TorchSpec releases DFlash2 model code, future AttnRes target adoption, or batched DF2 bucket thrash."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-4885",
      "implementation_ref": "handoffs/active/speculative-decoding.md & colab-training-program.md; intake-4608, intake-4885",
      "mechanism": "Record ground-truth attribution correction for vLLM PR #720 (0 occurrences of AdaptiveVerificationManager; PR covers DS4",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261227-20"
      ],
      "basis": "Knowledge-only archival K1 owned by handoffs/active/speculative-decoding.md; prevents future attribution drift across INF-50 and Colab SFT planning."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-4838",
      "implementation_ref": "epyc-root@9cba114fc & epyc-orchestrator@ac86af640",
      "mechanism": "Decline any reuse of source code, kernels, weights, datasets, or derived artifacts from MITNC-1.0 repositories (mhndayes",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "decline: mitnc license flow-down firewall prohibits code, weight, or derivative reuse",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-21"
      ],
      "basis": "Explicit license-firewall decline D1; clean-room Q/K norm invariance isolated in P4 and independent provenance audit for MIT forks / apache-2.0 cards isolated in P2."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-4851",
      "implementation_ref": "epyc-root@9cba114fc & epyc-orchestrator@ac86af640",
      "mechanism": "Decline host installs, active handoffs, and Colab spend on libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) un",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "decline: unverified analytical projections and hardcoded 4160 active window under external content quarantine",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-22"
      ],
      "basis": "Explicit quarantine decline D2 aligned with operator steering #11; passive evidence tracking retained in M1."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-4855",
      "implementation_ref": "epyc-root@9cba114fc & epyc-orchestrator@ac86af640",
      "mechanism": "Decline 40-gpu online frontier training topologies, multi-node serving stacks, and direct cross-model Kimi-K2.5 response",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "decline: hardware envelope mismatch and wrong target tokenizer distribution for local drafters",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-23"
      ],
      "basis": "Explicit technical non-transfer decline D3; offline capture-once/replay-many recipe and stripped prompts adopted in P5."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-4844",
      "implementation_ref": "epyc-root@9cba114fc & epyc-orchestrator@ac86af640",
      "mechanism": "Decline nvme-primary l4 kv offload on 1.13 tb ddr5 host, certified qbox pruning on 128-d normalized keys, non-cdna fp8/f",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "decline: empirically slower nvme tier vs host ram, zero qbox pruning on normalized keys, missing gfx90a fp8/fp4 hardware, and loopback security boundary",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261227-24"
      ],
      "basis": "Explicit empirical, architectural, and security decline D4 — zero build-cost-only excuses; every transferable primitive is adopted in P1, P7, and P9."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261227-01",
      "source": "intake-4841",
      "action": "[inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`)",
      "terminal_mapping": "P1 / V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1"
    },
    {
      "ledger_id": "RI-261227-02",
      "source": "intake-4859",
      "action": "[inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`)",
      "terminal_mapping": "P1 / V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1"
    },
    {
      "ledger_id": "RI-261227-03",
      "source": "intake-4838",
      "action": "[non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`)",
      "terminal_mapping": "P2 / OCTA-LICENSE-PROVENANCE-GATE-1"
    },
    {
      "ledger_id": "RI-261227-04",
      "source": "intake-4836",
      "action": "[inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`)",
      "terminal_mapping": "P2 / OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1"
    },
    {
      "ledger_id": "RI-261227-05",
      "source": "intake-4857",
      "action": "[non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`)",
      "terminal_mapping": "P3 / INF80-DEEP-REASONING-COLLAPSE-GUARD-1"
    },
    {
      "ledger_id": "RI-261227-06",
      "source": "intake-4839",
      "action": "[inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`)",
      "terminal_mapping": "P3 / TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1"
    },
    {
      "ledger_id": "RI-261227-07",
      "source": "intake-4843",
      "action": "[inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`)",
      "terminal_mapping": "P4 / INF50-QKNORM-BATCH-INVAR-PARITY-1"
    },
    {
      "ledger_id": "RI-261227-08",
      "source": "intake-4884",
      "action": "[non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`)",
      "terminal_mapping": "P4 / INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1"
    },
    {
      "ledger_id": "RI-261227-09",
      "source": "intake-4855",
      "action": "[non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`)",
      "terminal_mapping": "P5 / COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1"
    },
    {
      "ledger_id": "RI-261227-10",
      "source": "intake-4608",
      "action": "[non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`)",
      "terminal_mapping": "P6 / COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1"
    },
    {
      "ledger_id": "RI-261227-11",
      "source": "intake-4844",
      "action": "[inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`)",
      "terminal_mapping": "P7 / KV-HKV-STAGGER-LAYERWISE-FADV-1"
    },
    {
      "ledger_id": "RI-261227-12",
      "source": "intake-4845",
      "action": "[non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`)",
      "terminal_mapping": "P8 / MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1"
    },
    {
      "ledger_id": "RI-261227-13",
      "source": "intake-4848",
      "action": "[non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`)",
      "terminal_mapping": "P9 / UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1"
    },
    {
      "ledger_id": "RI-261227-14",
      "source": "intake-4877",
      "action": "[non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`)",
      "terminal_mapping": "P10 / MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1"
    },
    {
      "ledger_id": "RI-261227-15",
      "source": "intake-4851",
      "action": "Keep libdense/* (lifting-the-cat-publication, softspace-local-ai, qwen4-35b-a3b-softspace-1t, hyperfactored-ipr; intake-4851..4854) on passive skeptic watchlist under External Content Quarantine alongside Merc with zero handoffs, zero host installs, and zero Colab spend.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261227-16",
      "source": "intake-4849",
      "action": "Retain Generative Manifold Networks (bioRxiv v2 abstract-only intake-4849 + pao-unit/GMN non-commercial research repo intake-4850) as an exploratory CPU-only telemetry monitor (0 CU Colab spend).",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261227-17",
      "source": "intake-4864",
      "action": "Retain AtomODM/AtomODC storage-vs-transient-compute concurrency crossover principles (strictly zero MITNC-1.0 code/weight reuse) and companion Hy4-Flash/Inkling-2-Mini Strata cards as provenance-gated monitors.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261227-18",
      "source": "intake-4848",
      "action": "Monitor optional local 4-thread SenseVoice int8 edge ASR/addressee gating comparator against Whisper :9000 + CS-22 Silero VAD + D5 pre-router on Cool-48T.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261227-19",
      "source": "intake-4868",
      "action": "Monitor TorchSpec undocumented dflash_config selector_rank=256/top_k=16 & grouped conv internals, attn_res cross-block tap mode for future AttnRes targets, and DF2-GRAPH-BUCKET-K-NP-SCREEN-1 batch-global buckets.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "RI-261227-20",
      "source": "intake-4885",
      "action": "Record ground-truth attribution correction for vLLM PR #720 (0 occurrences of AdaptiveVerificationManager; PR covers DS4 Vision + fixed model-specific spec depth) and OpenFrontier-10K v1.1.1 provenance breakdown (25.3% native vs 72.1% summaries; 13,841 config sum).",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261227-21",
      "source": "intake-4838",
      "action": "Decline any reuse of source code, kernels, weights, datasets, or derived artifacts from MITNC-1.0 repositories (mhndayesh/OctaQuanta, alesha-pro/llm.asm, mhndayesh/AtomODM-on-demand-construct, AtomODC).",
      "terminal_mapping": "decline: mitnc license flow-down firewall prohibits code, weight, or derivative reuse"
    },
    {
      "ledger_id": "RI-261227-22",
      "source": "intake-4851",
      "action": "Decline host installs, active handoffs, and Colab spend on libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) under External Content Quarantine.",
      "terminal_mapping": "decline: unverified analytical projections and hardcoded 4160 active window under external content quarantine"
    },
    {
      "ledger_id": "RI-261227-23",
      "source": "intake-4855",
      "action": "Decline 40-gpu online frontier training topologies, multi-node serving stacks, and direct cross-model Kimi-K2.5 response labels for Qwen/DS41F drafters.",
      "terminal_mapping": "decline: hardware envelope mismatch and wrong target tokenizer distribution for local drafters"
    },
    {
      "ledger_id": "RI-261227-24",
      "source": "intake-4844",
      "action": "Decline nvme-primary l4 kv offload on 1.13 tb ddr5 host, certified qbox pruning on 128-d normalized keys, non-cdna fp8/fp4/ldcs kernel paths, and unauthenticated 0.0.0.0 cua binds or direct host shortcut bypasses.",
      "terminal_mapping": "decline: empirically slower nvme tier vs host ram, zero qbox pruning on normalized keys, missing gfx90a fp8/fp4 hardware, and loopback security boundary"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed across Waves k=0..4 (23 + 15 + 11 + 1 + 1 = 51 audited sources across 24 workers, 0 initial retries; audit_stage2_quality PASS exit 0 with 0 findings and 0 waivers; SC76 378/378 exit 0 with 0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "Cluster 1: OctaQuanta Qwen4-35B-A3B GGUF + octaquanta-llama.cpp + OctaQuanta toolkit (custom types 47-50 E8P12/QTIP/S4_K, Kronecker RHT, 16 KiB pair-LUT, 256 B LDS Gaussian LUT, S4_K SWAR, per-device RHT sign copies; toolkit MITNC-1.0) — INF-80 comparator gated with full-vocab KLD vs EXL3-4.00bpw and Q4_K_M on MI210.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Adopted into P2 with strict 2-stage gating: OCTA-LICENSE-PROVENANCE-GATE-1 (S3 file-level provenance matrix reconciling MIT runtime forks & apache-2.0 cards vs MITNC-1.0 toolkit/AtomODM flow-down) gates OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1 (S1/S2 full-vocab KLD + ABBA). MITNC-1.0 toolkit/AtomODM code/weights declined (D1)."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "Cluster 2: TernaryNet T-Qwen3.8-Flash-Next-GGUF + TernaryNet llama.cpp fork (2.41 bpw, 37.81 GB core + 28.8 GB n-gram table in RAM; T3_0/T3_1/P5/U9 & Release 2 T3_7/P5_4; lazy n-gram reads; AVX-512 CPU experts vs IQ4_XS/EXL3 hybrid offload; pair with [INLINE-1] long-reasoning collapse check).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Adopted into P3 (TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1 covering 4fa92f14 AVX-512 P5_4/T3_7 benchmarks, --lazy-mode/--ple host DDR5 reads, ggml-cuda gfx90a tile audit, and mandatory INF80-DEEP-REASONING-COLLAPSE-GUARD-1 32K/65K/262K gate)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "Cluster 3: llama.cpp Vulkan GATED_DELTA_NET #35618 (commit a08d6ab72) — fuse two sequential warp reductions into one 3-wide reduction in HIP gated_delta_net.cu for Qwen3.6/Qwen4 GDN layers (checking interaction with MFMA GDN path).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Adopted into P1 (V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1): replaces serial warp_reduce_sum<64> calls in ggml-cuda/gated_delta_net.cu:612-800 with one interleaved 3-wide wave64 DPP reduction while keeping C8-6 chunked WY MFMA prefill intact."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "Cluster 4: InferSSD (github.com/wici-ai/inferssd, Apache-2.0) — mine #988 gather-dequantize active KV rows in sparse FA, #991 serialize ROCm release waits with HIP graph capture, #990 AMD MMQ scale hoist for Q2_K/Q6_K, #1016 aligned MXFP4 loads and MMVQ multi-column hoisting.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "All four PRs (#988/#990/#991/#1016) expanded in Wave k=1 and adopted into P1 (V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1 for #991 capture-safe wait; V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1 for #990/#1016/#988 on gfx90a; RDNA4 native FP8 / Blackwell FP4 / __ldcs declined in D4)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "Cluster 5: alesha-pro/llm.asm MTP parity fix #644 (commit a1bd9cb, watched @superalesha, MITNC-1.0) — extract batch-size-invariance check for Q/K RMSNorm in INF-50 DFlash2/MTP greedy parity tests on HIP and Zen 5.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "MITNC-1.0 code/artifact reuse strictly declined (D1); clean-room batch-size-invariance regression fixture (B=1,2,4,8,16 + planted perturbation canary) adopted into P4 (INF50-QKNORM-BATCH-INVAR-PARITY-1) for both MI210 HIP and Cool-48T Zen 5."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "Cluster 6: [INLINE-1] @superalesha ternary Glimmer post-mortem (watched) — ternary 1.58-bit collapsed to 41.6%/40.7%/35.4% vs BF16 80.5% and IQ2_XS 85.0% on GPQA Diamond xhigh while matching BF16 on 1-turn tool calling; include long-reasoning tasks in INF-80 & TernaryNet evals.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Adopted into P3 (INF80-DEEP-REASONING-COLLAPSE-GUARD-1) extending scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard with 8K/32K/65K+ depth-stratified paired long-reasoning evaluation and full terminal/loop accounting."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "Cluster 7: HorizonKV v0.3.0 (github.com/ashhart/HKV) — extract B=16 int8 blocks, DC-Box selection, staggered async prefetch, layerwise prefill, and page-aligned fdatasync + POSIX_FADV_DONTNEED for KVU-20 and DS41F (compare recall latency, not only memory).",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Transferable primitives (staggered <=1-layer/step async index refresh composed with StrideKV s=2, 8-needle 128K/256K layerwise-vs-streaming recall gate, and fdatasync + POSIX_FADV_DONTNEED KV spill) adopted into P7; NVMe-primary L4 (5x slower than 1.13 TB DDR5) and certified QBox (0/5,160 pruned on 128-D normalized keys) declined in D4."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "Cluster 8: T-MEM (arXiv:2612.34037) — slot/fact-family canonicalization, confirming/coexisting/superseding version links, constraint grounding; test supersession labelling with local Qwen4-35B-A3B / KnowLine for MEM-SWM-LITE, Pack 2 v3 MemoryAgentBench, and KB stale-claim handling.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Adopted into P8 (MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1) targeting orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore, src/retrieval/kb_rag.py validity sidecar, and 60-item paired Pack 2 v3 MemoryAgentBench local Qwen4/KnowLine probe."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "Cluster 9: QwenDive (github.com/SSS-Sunshine/QwenDive) — full-duplex CUA (barge_in/live_steering/turn_queue), check llama-server json_schema on MI210 GGUF and AT-SPI grounding via UFH-LINUX-CUA-SANDBOX-HARNESS-1; gateway binds 0.0.0.0 by default.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Adopted into P9 (UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1) extending live epyc-orchestrator@ac86af640 src/cua/linux_sandbox_harness.py with loopback-only TLS gateway (rejecting 0.0.0.0 default in D4), per-seat duplex steering, PR #2 bounded held-input gestures + sticky req_id cancel, and closed-allowlist json_schema MI210 planner; optional SenseVoice ASR monitored in M4."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "Cluster 10: Generative Manifold Networks (bioRxiv v2 + pao-unit/GMN) — exploratory low-medium priority cheap CPU forecaster for orchestrator telemetry; do NOT spend Colab budget.",
      "disposition": "planned",
      "plan_ref": "M2",
      "reason": "Retained as exploratory CPU-only monitor M2 (0 CU Colab spend) pending body-bearing bioRxiv v2 full-text recovery (retained HTML had 5,962 B abstract only) and non-commercial copyright clearance (pao-unit/GMN Gerald Pao 2023)."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "Cluster 11: Lifting the cat / softspace (libdense repos) — STRICT SKEPTIC WATCHLIST under External Content Quarantine; NO handoffs, NO host installs, NO Colab spend; group with Merc O(1) watchlist.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Confirmed kv_cavity_o1.cuh hardcodes KV_O1_MAX_ACTIVE=4160 and README labels 58.3/35.3 min as analytical projections; locked strictly to passive skeptic watchlist M1 (declined from installs/handoffs/Colab in D2)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "Cluster 12: TorchSpec (arXiv:2612.40677 + lightseekorg/TorchSpec) — design reference for DF2-FT-1 hidden-state regeneration/replay on Colab (not a frontier-scale job).",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Adopted into P5 (COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1) combining offline CRC32C replay, packed assistant-only loss mask, E(S-R)>=P budget model, tokenspeed#1016 fc_norm/stream capture assertions, and kimi-mtp-dataset prompt mix; Wave k=3..4 verifier contracts (vllm#722/#720) folded into P4; frontier 40-GB200/TP16 stacks declined in D3."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Cluster 13 (Colab ~1,661.82 CU): OpenFrontier-10K delta (re-encounter intake-4608 rev 9464ec5b v1.1.1: 25.3% gemini-4-neon unsummarized derivations vs 72.1% API summaries) + Discussion #4 + Axyndra-4B-R2 — ~2-4 G4-h 4B re-pilot of COLAB-OPENFRONTIER-10K-SFT-PILOT-1 gated on think_integrity >= 0.9 and no PPL regression.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Adopted into P6 (COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1, <=4 G4-h / <=60 CU): strictly filters model==antigravity/gemini-4-neon (2,542 rows), adds Discussion #4 normalize-then-SymPy math re-verifier, compares 2K/4K/8K budgets & Axyndra-4B-R2 local Q8_0 PPL/KLD reference, gated on think_integrity >= 0.9 and zero PPL/KLD regression."
    }
  ],
  "outcome_reviews": {
    "RI-261227-01": {
      "required_outcome": "Bitwise-equal GDN single-reduction speedup (`>=5%` or clean `<3%` stop) plus `>=20/20` zero-905 HIP graph capture-overlap pass on MI210.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1",
          "task_text": "- [ ] **V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1** [inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`) — done when: `test-backend-ops GATED_DELTA_NET` passes bitwise state equality with `>=5%` MI210 op-time win at decode/verify shapes (or stops at `<3%`/VGPR occupancy drop) AND 4-pass HIP graph capture-overlap stress test passes `>=20/20` without error 905.",
          "acceptance": "Bitwise-equal GDN single-reduction speedup (`>=5%` or clean `<3%` stop) plus `>=20/20` zero-905 HIP graph capture-overlap pass on MI210."
        }
      ]
    },
    "RI-261227-02": {
      "required_outcome": "Bitwise-exact `gfx90a` MMQ/MMVQ/MXFP4/sparse-FA gather ports keeping only ABBA-winning `(type, N)` cells with zero `Q4_K` regression.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1",
          "task_text": "- [ ] **V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1** [inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`) — done when: `test-backend-ops` passes bitwise, VGPR/scratch counts stay non-regressing (`Q4_K n=64` within `+-1%`), and winning `(type, N)` cells clear `>=3%` MI210 ABBA gain (`>=1.3x` at 64K 50%-skip sparse FA if quantized DSA KV is active) while dropping non-winning cells.",
          "acceptance": "Bitwise-exact `gfx90a` MMQ/MMVQ/MXFP4/sparse-FA gather ports keeping only ABBA-winning `(type, N)` cells with zero `Q4_K` regression."
        }
      ]
    },
    "RI-261227-03": {
      "required_outcome": "Pinned per-file and per-shard OctaQuanta/Strata provenance matrix segregating cleared implementer inputs from MITNC-1.0 restricted material.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox OCTA-LICENSE-PROVENANCE-GATE-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "OCTA-LICENSE-PROVENANCE-GATE-1",
          "task_text": "- [ ] **OCTA-LICENSE-PROVENANCE-GATE-1** [non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`) — done when: every runtime source file, generated LUT header, and GGUF shard has either affirmative independent/compatible provenance clearance or an explicit rights-holder hold blocking downstream execution.",
          "acceptance": "Pinned per-file and per-shard OctaQuanta/Strata provenance matrix segregating cleared implementer inputs from MITNC-1.0 restricted material."
        }
      ]
    },
    "RI-261227-04": {
      "required_outcome": "Post-clearance scalar oracle, multi-GPU RHT safety, full-vocab KLD, deep-reasoning guard, and MI210/Cool-48T ABBA comparison vs Q4_K_M/EXL3.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1",
          "task_text": "- [ ] **OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1** [inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`) — done when: cleared arms either achieve `>=5%` paired speed win (or measured capacity win) at matched KLD/deep-reasoning quality or stop cleanly on first oracle mismatch, `KLD > 0.05`, or `>=10 pp` reasoning loss.",
          "acceptance": "Post-clearance scalar oracle, multi-GPU RHT safety, full-vocab KLD, deep-reasoning guard, and MI210/Cool-48T ABBA comparison vs Q4_K_M/EXL3."
        }
      ]
    },
    "RI-261227-05": {
      "required_outcome": "Depth-stratified (`8K`/`32K`/`65K+`) paired long-reasoning accuracy & loop-collapse guard integrated into `quant_loopchk.py` passing planted collapse canary.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox INF80-DEEP-REASONING-COLLAPSE-GUARD-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "INF80-DEEP-REASONING-COLLAPSE-GUARD-1",
          "task_text": "- [ ] **INF80-DEEP-REASONING-COLLAPSE-GUARD-1** [non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`) — done when: unit/canary suite catches a planted long-depth collapse fixture despite passing PPL & 1-turn tool checks, passes matched reference control, and rejects runs with missing depth strata.",
          "acceptance": "Depth-stratified (`8K`/`32K`/`65K+`) paired long-reasoning accuracy & loop-collapse guard integrated into `quant_loopchk.py` passing planted collapse canary."
        }
      ]
    },
    "RI-261227-06": {
      "required_outcome": "Verified TernaryNet `4fa92f14` AVX-512 correctness, Cool-48T hybrid + lazy-n-gram throughput, `gfx90a` GPU tile map, and paired 32K/65K/262K collapse check.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1",
          "task_text": "- [ ] **TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1** [inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`) — done when: Zen 5 correctness passes `100%`, warm `--lazy-mode` stays within `2%` of RAM-pinned decode, CPU hybrid beats `IQ4_XS` by `>=1.1x` (`>=40 tok/s`), and paired long-reasoning retention stays `>=98%` at 262K (`>=97%` at 32K) or stops cleanly.",
          "acceptance": "Verified TernaryNet `4fa92f14` AVX-512 correctness, Cool-48T hybrid + lazy-n-gram throughput, `gfx90a` GPU tile map, and paired 32K/65K/262K collapse check."
        }
      ]
    },
    "RI-261227-07": {
      "required_outcome": "Clean-room HIP & Zen 5 Q/K RMSNorm batch-invariance regression suite integrated into INF-50 greedy parity catching planted perturbation canaries.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox INF50-QKNORM-BATCH-INVAR-PARITY-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-QKNORM-BATCH-INVAR-PARITY-1",
          "task_text": "- [ ] **INF50-QKNORM-BATCH-INVAR-PARITY-1** [inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`) — done when: planted perturbation fails deterministically while both MI210 HIP and Zen 5 CPU experimental builds pass bitwise same-backend norm invariance and `0` greedy token divergences across all `B=1..16` frozen and held-out trajectories.",
          "acceptance": "Clean-room HIP & Zen 5 Q/K RMSNorm batch-invariance regression suite integrated into INF-50 greedy parity catching planted perturbation canaries."
        }
      ]
    },
    "RI-261227-08": {
      "required_outcome": "Model-free DFlash2/DSpark proposal-support, non-finite recovery, encoder temp-storage census, and physical graph-cost fixtures in INF-50.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1",
          "task_text": "- [ ] **INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1** [non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`) — done when: all model-free support, non-finite recovery, allocation-census, and graph-cost fixtures execute deterministically and any demonstrated gap has a minimal regression fix.",
          "acceptance": "Model-free DFlash2/DSpark proposal-support, non-finite recovery, encoder temp-storage census, and physical graph-cost fixtures in INF-50."
        }
      ]
    },
    "RI-261227-09": {
      "required_outcome": "CRC32C + packed assistant-only mask replay store, enforced `fc_norm`/stream contract, `E(S-R)>=P` budget tool, and target-regenerated prompt manifest.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1",
          "task_text": "- [ ] **COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1** [non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`) — done when: CRC32C/packed-mask/capture-contract unit tests pass `100%`, PyTorch-to-`llama.cpp` `fc_norm` feature parity stays `<=1e-2` bf16 on 8 prompts, and `P/R/S` budget sheet + clean prompt manifest unblock DS41F-DF2 v2 and multi-epoch DF2 replay.",
          "acceptance": "CRC32C + packed assistant-only mask replay store, enforced `fc_norm`/stream contract, `E(S-R)>=P` budget tool, and target-regenerated prompt manifest."
        }
      ]
    },
    "RI-261227-10": {
      "required_outcome": "SymPy math re-verifier + `<=4 G4-h` Gemini-only OpenFrontier-10K re-pilot + local Axyndra-4B-R2 KLD reference gated on `think_integrity >= 0.9`.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1",
          "task_text": "- [ ] **COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1** [non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`) — done when: SymPy verifier clears Discussion `#4` unit tests AND re-pilot achieves `think_integrity_rate >= 0.9` with zero held-out PPL/KLD regression vs base (or stops cleanly at `<=4 G4-h` with unended-count receipt).",
          "acceptance": "SymPy math re-verifier + `<=4 G4-h` Gemini-only OpenFrontier-10K re-pilot + local Axyndra-4B-R2 KLD reference gated on `think_integrity >= 0.9`."
        }
      ]
    },
    "RI-261227-11": {
      "required_outcome": "Staggered async index refresh (`>=30%` p99/p50 drop), 8-needle 128K/256K layerwise recall gate, and low-pollution `fdatasync+FADV_DONTNEED` KV spill.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-HKV-STAGGER-LAYERWISE-FADV-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-HKV-STAGGER-LAYERWISE-FADV-1",
          "task_text": "- [ ] **KV-HKV-STAGGER-LAYERWISE-FADV-1** [inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`) — done when: paired 48T ABBA cuts decode `p99/p50` by `>=30%` at `32K`/`128K` with bit-exact greedy parity (`tok/s >= baseline - 1%`, or stops at `<10%`), layerwise recall gate reports both modes cleanly, and 10 KV saves keep page-cache growth `<256 MiB` with bit-exact restore.",
          "acceptance": "Staggered async index refresh (`>=30%` p99/p50 drop), 8-needle 128K/256K layerwise recall gate, and low-pollution `fdatasync+FADV_DONTNEED` KV spill."
        }
      ]
    },
    "RI-261227-12": {
      "required_outcome": "Scoped confirm/coexist/supersede memory & `kb_rag` sidecar with `0` held-out false supersessions and `>=5 pp` stale-answer reduction on local Pack 2 v3.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1",
          "task_text": "- [ ] **MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1** [non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`) — done when: offline transition/kb_rag fixtures achieve `0` false supersessions on held-out coexisting facts and paired MemoryAgentBench reduces stale-answer rate by `>=5 pp` with `<=2 pp` answerability loss (or stops cleanly retaining incumbent).",
          "acceptance": "Scoped confirm/coexist/supersede memory & `kb_rag` sidecar with `0` held-out false supersessions and `>=5 pp` stale-answer reduction on local Pack 2 v3."
        }
      ]
    },
    "RI-261227-13": {
      "required_outcome": "Loopback-TLS duplex steering, PR #2 bounded held-input cancellation, atomic freshness envelope, and MI210 `json_schema` planner on `linux_sandbox_harness.py`.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1",
          "task_text": "- [ ] **UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1** [non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`) — done when: deterministic positive/negative trace suites pass `100%` with zero post-cancel side effects, zero stale-generation/unauthorized dispatches, zero leaked held inputs, and valid MI210 `json_schema` action plans.",
          "acceptance": "Loopback-TLS duplex steering, PR #2 bounded held-input cancellation, atomic freshness envelope, and MI210 `json_schema` planner on `linux_sandbox_harness.py`."
        }
      ]
    },
    "RI-261227-14": {
      "required_outcome": "Verified encoder-reserve-to-request-cap alignment, Qwen4 control-token/FP8 metadata parity, and multimodal placeholder/KV-boundary contract tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1",
          "task_text": "- [ ] **MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1** [non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`) — done when: max-cap image/video fixtures run with zero OOM matching logged worst-case token reserves and all tokenizer/placeholder/KV-boundary contract checks pass.",
          "acceptance": "Verified encoder-reserve-to-request-cap alignment, Qwen4 control-token/FP8 metadata parity, and multimodal placeholder/KV-boundary contract tests."
        }
      ]
    },
    "RI-261227-15": {
      "required_outcome": "Keep libdense/* (lifting-the-cat-publication, softspace-local-ai, qwen4-35b-a3b-softspace-1t, hyperfactored-ipr; intake-4851..4854) on passive skeptic watchlist under External Content Quarantine alongside Merc with zero handoffs, zero host installs, and zero Colab spend.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M1 owned by handoffs/active/kv-cache-program.md; confirmed KV_O1_MAX_ACTIVE=4160, analytical projections, and 54,056-tok 1-needle cert only.",
      "task_refs": []
    },
    "RI-261227-16": {
      "required_outcome": "Retain Generative Manifold Networks (bioRxiv v2 abstract-only intake-4849 + pao-unit/GMN non-commercial research repo intake-4850) as an exploratory CPU-only telemetry monitor (0 CU Colab spend).",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M2 owned by handoffs/active/routing-program.md; trigger: body-bearing v2 manuscript recovery, non-commercial scope fit, and measured MAE gap over EWMA/AR on RoutingStageTiming.telemetry.",
      "task_refs": []
    },
    "RI-261227-17": {
      "required_outcome": "Retain AtomODM/AtomODC storage-vs-transient-compute concurrency crossover principles (strictly zero MITNC-1.0 code/weight reuse) and companion Hy4-Flash/Inkling-2-Mini Strata cards as provenance-gated monitors.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M3 owned by handoffs/active/quantization-and-low-bit.md; AtomODM is 360M/3B-tok PoC under MITNC-1.0 firewall (D1); companion Strata packs wait on P2 provenance clearance.",
      "task_refs": []
    },
    "RI-261227-18": {
      "required_outcome": "Monitor optional local 4-thread SenseVoice int8 edge ASR/addressee gating comparator against Whisper :9000 + CS-22 Silero VAD + D5 pre-router on Cool-48T.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M4 owned by handoffs/active/speech-and-multimodal.md; trigger: live duplex voice/CUA addressee-routing latency becomes a measured bottleneck after P9 lands.",
      "task_refs": []
    },
    "RI-261227-19": {
      "required_outcome": "Monitor TorchSpec undocumented dflash_config selector_rank=256/top_k=16 & grouped conv internals, attn_res cross-block tap mode for future AttnRes targets, and DF2-GRAPH-BUCKET-K-NP-SCREEN-1 batch-global buckets.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitor M5 owned by handoffs/active/speculative-decoding.md; triggers: TorchSpec releases DFlash2 model code, future AttnRes target adoption, or batched DF2 bucket thrash.",
      "task_refs": []
    },
    "RI-261227-20": {
      "required_outcome": "Record ground-truth attribution correction for vLLM PR #720 (0 occurrences of AdaptiveVerificationManager; PR covers DS4 Vision + fixed model-specific spec depth) and OpenFrontier-10K v1.1.1 provenance breakdown (25.3% native vs 72.1% summaries; 13,841 config sum).",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only archival K1 owned by handoffs/active/speculative-decoding.md; prevents future attribution drift across INF-50 and Colab SFT planning.",
      "task_refs": []
    },
    "RI-261227-21": {
      "required_outcome": "Decline any reuse of source code, kernels, weights, datasets, or derived artifacts from MITNC-1.0 repositories (mhndayesh/OctaQuanta, alesha-pro/llm.asm, mhndayesh/AtomODM-on-demand-construct, AtomODC).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit license-firewall decline D1; clean-room Q/K norm invariance isolated in P4 and independent provenance audit for MIT forks / apache-2.0 cards isolated in P2.",
      "task_refs": []
    },
    "RI-261227-22": {
      "required_outcome": "Decline host installs, active handoffs, and Colab spend on libdense/* (lifting-the-cat, softspace, hyperfactored-ipr) under External Content Quarantine.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit quarantine decline D2 aligned with operator steering #11; passive evidence tracking retained in M1.",
      "task_refs": []
    },
    "RI-261227-23": {
      "required_outcome": "Decline 40-gpu online frontier training topologies, multi-node serving stacks, and direct cross-model Kimi-K2.5 response labels for Qwen/DS41F drafters.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit technical non-transfer decline D3; offline capture-once/replay-many recipe and stripped prompts adopted in P5.",
      "task_refs": []
    },
    "RI-261227-24": {
      "required_outcome": "Decline nvme-primary l4 kv offload on 1.13 tb ddr5 host, certified qbox pruning on 128-d normalized keys, non-cdna fp8/fp4/ldcs kernel paths, and unauthenticated 0.0.0.0 cua binds or direct host shortcut bypasses.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit empirical, architectural, and security decline D4 — zero build-cost-only excuses; every transferable primitive is adopted in P1, P7, and P9.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-HIP-GDN-VEC3-AND-CAPTURE-SAFE-1** [inference] Port `llama.cpp #35618` (`a08d6ab72`, MIT) single 3-wide interleaved wave64 DPP reduction (`sum s*k, sum s*q, sum k*q`) into `ggml-cuda/gated_delta_net.cu:612-800` (non-KDA & KDA, keeping C8-6 chunked WY MFMA prefill intact) and port Apache-2.0 `InferSSD PR #991` HIP-only `ggml_cuda_stream_wait_event_capture_safe()` reusing `ggml_cuda_lock/_cv/_counter` (`ggml-cuda.cu:800-810`) across all hybrid offload/mirror/allreduce cross-stream waits with 4-pass capture-overlap stress test (`intake-4841`, `intake-4842`, `intake-4860`) — done when: `test-backend-ops GATED_DELTA_NET` passes bitwise state equality with `>=5%` MI210 op-time win at decode/verify shapes (or stops at `<3%`/VGPR occupancy drop) AND 4-pass HIP graph capture-overlap stress test passes `>=20/20` without error 905."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-HIP-INFERSSD-MMQ-MMVQ-MXFP4-1** [inference] Port Apache-2.0 `InferSSD` PRs `#990`/`#1016`/`#988` onto `gfx90a` experimental v14.1: hoist `Q6_K`/`Q2_K` A-side scales in `mmq-vec-dot.cuh:741,1018-1070` (leaving `Q4_K`/`Q8_0` untouched), replace `get_int_b1` MXFP4 loads with aligned `load_mxfp4_block` (3×u32+2×u16+u8), add `mmvq_supports_hoisted_ncols` (`ncols_dst 2..8` for `Q6_K`/`Q8_0`/`MXFP4` verify widths with `gfx90a`-derived gates), update branchless software `ue4m3` fallback (`common.cuh:842-853`), and screen compact-then-gather-dequantize active KV rows (`[D, ne12, gathered_kv, ne13]`, `int32` guard) for DS41F/DSA quantized-KV sparse FA (`intake-4842`, `intake-4858`, `intake-4859`, `intake-4861`) — done when: `test-backend-ops` passes bitwise, VGPR/scratch counts stay non-regressing (`Q4_K n=64` within `+-1%`), and winning `(type, N)` cells clear `>=3%` MI210 ABBA gain (`>=1.3x` at 64K 50%-skip sparse FA if quantized DSA KV is active) while dropping non-winning cells."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **OCTA-LICENSE-PROVENANCE-GATE-1** [non-inference] Execute file- and artifact-level provenance & license audit separating MIT runtime forks (`octaquanta-llama.cpp`, `octaquanta-Strata`) and `apache-2.0`-declared GGUF shards (`Qwen4-35B-A3B-OctaQuanta-GGUF`, Strata Tier-2 v5, shared PLE/MTP) from `MITNC-1.0` toolkit (`mhndayesh/OctaQuanta`) and `AtomODM`/`AtomODC` Sections 1–2 flow-down restrictions; produce pinned SHA/commit/GGML-enum (`47..50`) admission matrix segregating independently cleared inputs from restricted audit material (`intake-4836`..`4838`, `4862`..`4867`, `4878`..`4883`) — done when: every runtime source file, generated LUT header, and GGUF shard has either affirmative independent/compatible provenance clearance or an explicit rights-holder hold blocking downstream execution."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **OCTA-QWEN4-GFX90A-ZEN5-INF80-SCREEN-1** [inference] Strictly gated behind `OCTA-LICENSE-PROVENANCE-GATE-1` clearance: verify scalar format oracle for cleared `E8P12`/`QTIP-2.5/3.0`/`S4_K` (`types 47..50`), profile `gfx90a` wave64 `sdot4` decode (`16 KiB` pair-LUT vs `256 B` Gaussian LDS, `S4_K` SWAR, `NT=16` prefill), validate per-buffer-type multi-MI210 + CPU RHT sign ownership with graphs on/off, run Cool-48T Zen 5 AVX-512 screen, and execute `INF-80` full-vocab KLD (`<=0.03` initial target vs `Q8_0`), `QUANT-LOOPCHK` deep-reasoning guard, and 3× paired ABBA (`pp512`/`tg128`, `np=1/4`, plain vs calibrated `blk.40` MTP + host PLE) against `Q4_K_M` and `EXL3-4.00bpw` (`intake-4836`, `4837`, `4862`, `4863`, `4865`..`4867`, `4882`, `4883`) — done when: cleared arms either achieve `>=5%` paired speed win (or measured capacity win) at matched KLD/deep-reasoning quality or stop cleanly on first oracle mismatch, `KLD > 0.05`, or `>=10 pp` reasoning loss."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **INF80-DEEP-REASONING-COLLAPSE-GUARD-1** [non-inference] Extend `scripts/benchmark/quant_loopchk.py::evaluate_reasoning_accuracy_guard` (`EIR@f1368a71d`) with depth-stratified (`8K`/`32K`/`65,536`+ ceilings, `20K–60K` actual-token bins) paired-by-question long-reasoning evaluation against matched BF16/Q8_0 reference at `xhigh`-equivalent effort, retaining full terminal accounting (correct, wrong, budget-exhausting loops, cutoffs, invalids, abstentions, length ratio, SE), keeping 1-turn tools and PPL/KLD as separate panels, and freezing `5 pp` flag / `10 pp` fail gates (`intake-4857`, `intake-4839`) — done when: unit/canary suite catches a planted long-depth collapse fixture despite passing PPL & 1-turn tool checks, passes matched reference control, and rejects runs with missing depth strata."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **TERNARY-T3P5-ZEN5-GFX90A-SCREEN-1** [inference] Build MIT `TernaryNet/llama.cpp@4fa92f14` on EPYC 9655 (`test-fork-vec-dot` 480/480 & `test-fork-repack` 824/824), benchmark repacked `P5_4`/`T3_7` AVX-512 CPU routed experts (Cool-48T Nodes 2+3) and `--lazy-mode`/`--ple` host-DDR5 n-gram table reads against `IQ4_XS`/`EXL3` hybrid offload, audit `4fa92f14` `ggml-cuda` `gfx90a` MMQ coverage for 1×MI210 (`37.81 GB` core + `28.8 GB` host RAM), and run `INF80-DEEP-REASONING-COLLAPSE-GUARD-1` (`32K`/`65K`/`262K` budgets) against `Q8_0` (`intake-4839`, `4840`, `4871`, `4875`) — done when: Zen 5 correctness passes `100%`, warm `--lazy-mode` stays within `2%` of RAM-pinned decode, CPU hybrid beats `IQ4_XS` by `>=1.1x` (`>=40 tok/s`), and paired long-reasoning retention stays `>=98%` at 262K (`>=97%` at 32K) or stops cleanly."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-QKNORM-BATCH-INVAR-PARITY-1** [inference] Implement clean-room batch-size-invariance fixtures and regression tests (zero `MITNC-1.0` code reuse) comparing identical Q and K RMSNorm rows at `B=1,2,4,8,16` and row permutations on both MI210 `gfx90a` HIP and Zen 5 AVX-512 (Cool-48T), integrated into `INF-50` DFlash2/MTP 128-token greedy parity tests with A/A repeat controls and a planted batch-order perturbation canary (`intake-4843`) — done when: planted perturbation fails deterministically while both MI210 HIP and Zen 5 CPU experimental builds pass bitwise same-backend norm invariance and `0` greedy token divergences across all `B=1..16` frozen and held-out trajectories."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **INF50-DF2-VERIFIER-SUPPORT-AND-GRAPHCOST-1** [non-inference] Audit `epyc-llama` `common/speculative.cpp:2546-2608` and `src/models/dflash.cpp:690-716` against `vllm#722`/`#720` contracts: (a) model-free proposal-support parity fixture comparing top-k-only `dp.dists` vs retained unary tail outside top-k; (b) sampled-verifier malformed-distribution matrix (NaN/Inf/all-masked later row after finite row 0 -> recover from first target distribution); (c) tap-projection temporary allocation census; and (d) extend `llama_specfit_select_depth` cost fixtures with physical verify-row shape, `ggml_cuda_graph_update_required` bucket/UID transitions, and full-block sunk draft cost (`intake-4884`, `intake-4885`) — done when: all model-free support, non-finite recovery, allocation-census, and graph-cost fixtures execute deterministically and any demonstrated gap has a minimal regression fix."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-TORCHSPEC-REPLAY-AND-TAP-CONTRACT-1** [non-inference] Upgrade Colab drafter dump/trainer pipeline (`df2_dump_format.py`, `DF2-FT-1`, `COLAB-DS41F-1214-DFLASH2-DRAFTER-1` v2): (a) capture-once/replay-many offline hidden-state store with per-record CRC32C fail-closed verification, alternating-span packed assistant-only loss masks, fixed anchors, and `E(S-R)>=P` break-even `P`/`R`/`S` instrumentation; (b) enforce declared `fc_norm` + `aux_hidden_stream` (`prefix` for Qwen; `attn_res` for AttnRes targets) startup assertions and pre-split incremental-projection stand-down when `fc_norm=True`; (c) build stratified target-regenerated prompt manifest from Apache-2.0 `kimi-mtp-dataset` (discarding Kimi responses, remapping tool tokens to Qwen/DS templates); and (d) add configurable 4×SWA(4096)+1×full-attention hybrid drafter & DSpark loss (`gamma=4.0`, CE 0.1/L1 0.9, Markov rank 256) arms (`intake-4855`, `4856`, `4868`, `4869`, `4873`, `4874`) — done when: CRC32C/packed-mask/capture-contract unit tests pass `100%`, PyTorch-to-`llama.cpp` `fc_norm` feature parity stays `<=1e-2` bf16 on 8 prompts, and `P/R/S` budget sheet + clean prompt manifest unblock DS41F-DF2 v2 and multi-epoch DF2 replay."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-OPENFRONTIER-GEMINI-REPILOT-AND-SYMPY-1** [non-inference] Resolve open `COLAB-OPENFRONTIER-10K-SFT-PILOT-1` (`NO_GO` `think_integrity=0.15`, `EIR@0bcf13b55`): (a) implement CPU normalize-then-SymPy math equivalence re-verifier (reproducing `>=38/184` `math_mismatch` flips and all 5 Discussion `#4` Table-1 IDs) gating any DPO/GRPO use; (b) run operator-approved `~2-4 G4-h` (`<=60 CU` of `1,661.82 CU`) 4B Colab re-pilot filtering strictly to `model == antigravity/gemini-4-neon` (`2,542` unsummarized traces, sealed 500-row holdout, Drive-checkpointed, `0 CU/hr` teardown, optional `--jepa-aux-lambda 0.25` anti-forgetting arm); and (c) evaluate at matched `2,048`/`4,096`/`8,192` think budgets alongside local Q8_0 GGUF `Axyndra-4B-R2` PPL/KLD reference on Cool-48T (`intake-4608`, `intake-4846`, `intake-4847`) — done when: SymPy verifier clears Discussion `#4` unit tests AND re-pilot achieves `think_integrity_rate >= 0.9` with zero held-out PPL/KLD regression vs base (or stops cleanly at `<=4 G4-h` with unended-count receipt)."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-HKV-STAGGER-LAYERWISE-FADV-1** [inference] Port HorizonKV's three EPYC/MI210-transferable primitives into `KVU-20` and `DS41F`: (a) staggered (`<=1` layer/decode step) double-buffered async index refresh composed with `StrideKV s=2` on DS41F CPU lightning indexer and Qwen4 QSA; (b) 8-needle `128K`/`256K` layerwise-prefill vs streaming-eviction recall gate blocking any offload/eviction tier losing `>=2/8` needles; and (c) page-aligned `fdatasync + POSIX_FADV_DONTNEED` for `KVU-20` slot-fork / KV-state saves (`intake-4844`) — done when: paired 48T ABBA cuts decode `p99/p50` by `>=30%` at `32K`/`128K` with bit-exact greedy parity (`tok/s >= baseline - 1%`, or stops at `<10%`), layerwise recall gate reports both modes cleanly, and 10 KV saves keep page-cache growth `<256 MiB` with bit-exact restore."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-TMEM-SUPERSESSION-AND-CONFIDENCE-1** [non-inference] Implement offline `T-MEM` scoped semantic-slot supersession in `orchestration/repl_memory/skill_evolution.py::CompressiveRuleStore` and a claim-family validity sidecar for `src/retrieval/kb_rag.py` (`epyc-orchestrator@ac86af640`): stable entity/predicate/type/scope keys, confirming/coexisting/superseding links with recoverable history, and 4-factor support confidence (calibrated on dev only, compatible with `JEPA` semantic ranker); evaluate on frozen 60-history transition/coexistence fixtures and a 60-item paired Pack 2 v3 MemoryAgentBench probe using local `Qwen4-35B-A3B` and `KnowLine` at fixed `2,523`-token evidence caps (`intake-4845`) — done when: offline transition/kb_rag fixtures achieve `0` false supersessions on held-out coexisting facts and paired MemoryAgentBench reduces stale-answer rate by `>=5 pp` with `<=2 pp` answerability loss (or stops cleanly retaining incumbent)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-QWENDIVE-DUPLEX-GESTURE-SCHEMA-1** [non-inference] Extend `epyc-orchestrator/src/cua/linux_sandbox_harness.py` (`ac86af640`) with `QwenDive` + PR `#2` transferable deltas: loopback-only TLS/credentialed CUA gateway (rejecting `0.0.0.0`/unauthenticated/`bg_subtask`/host-shortcut paths), opt-in per-seat `barge_in`/`live_steering`/`turn_queue` invalidating pending approvals and stale replies, batch-owned held-input ledger with receipt-time monotonic deadline + reverse release + sticky `req_id` cancellation + gesture-aware repetition signatures, atomic screenshot/AT-SPI/generation freshness envelope, and closed-allowlist `InferenceRequest.json_schema` action planner wired to MI210 Qwen4 GGUF `llama-server` (`intake-4848`, `intake-4870`) — done when: deterministic positive/negative trace suites pass `100%` with zero post-cancel side effects, zero stale-generation/unauthorized dispatches, zero leaked held inputs, and valid MI210 `json_schema` action plans."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **MM-VISION-RESERVE-CAPS-AND-QWEN4-PARITY-1** [non-inference] Audit live vision/OCR server launch configs so worst-case encoder/compute memory reservation derives from the same per-modality `max_pixels`/`max_frames`/`longest_edge` caps applied at request time (`vLLM #34330`, `SGLang #18467`), verify Qwen4 tokenizer control-token IDs, long-video frame budgets, and block-FP8 (`128x128` dynamic, excluding GDN/attn/norm/router/PLE/MTP/vision) semantics against live `qwen4_35b_a3b_q4km_local` (`Qwen4-35B-A3B-FP8` `config.json`), and check `vllm#720` absent-image-placeholder and image-past-KV-boundary invariants (`intake-4872`, `intake-4876`, `intake-4877`, `intake-4885`) — done when: max-cap image/video fixtures run with zero OOM matching logged worst-case token reserves and all tokenizer/placeholder/KV-boundary contract checks pass."
    }
  ]
}
```
