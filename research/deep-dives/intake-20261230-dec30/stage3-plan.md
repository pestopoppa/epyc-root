# Stage 3 Research-Intake Plan — 2026-12-30 (`intake-20261230-dec30`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`72` deeply dived entries** (`intake-5074`..`5142`, `5145`..`5147` across Waves `k=0..1`) + **`7` exact KB re-encounters** (`K1`, zero duplicate IDs) and **`30` surgical, non-overlapping tasks** (`13` pure-CPU `[non-inference]` immediately dispatchable by `S0` + `17` local MI210/Cool-48T `[inference]`; **`0.00 CU` speculative Colab spend**) across **`15` immediate work packets (`P1`–`P15`)** plus `M1`–`M4`, `K1`–`K2`, and `D1`–`D4`.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Canonical Snapshots** | `intake-20261230-dec30` · `epyc-root@f59e058a7` · `epyc-orchestrator@066641fa0` · `epyc-inference-research@d513991b2` · `llama.cpp@v14.2.3` (`production/gpu`) |
| **Corpus Scope (2 Sweeps -> Saturation)** | **`72` fresh deep-dived entries** (`intake-5074`..`5142`, `5145`..`5147`) + **`7` exact KB re-encounters** (`K1`, zero duplicate IDs) + **`28` ColabFold extras** (`K2`): **Wave `k=0`** (`56` fresh sources across `25` workers) + **Wave `k=1`** (`16` high-ROI companions across `6` workers, `6/6` first-pass `PASS`). (`3` intra-batch fragment/PDF dups collapsed in Stage 1; `3` Wave-1 arXiv companions hit transient HTTP 429 and are logged in `K2`.) |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`WARN_WITH_WAIVER` (`exit 0`)** — **`0` errors**, `0` capability drift, **`1` verified narrow-partial waiver** (`PARTIAL_ASSIGNED_FULL:intake-5123` bound to `raw_sha256` because `html_sidecar.py` mislabels static GitHub Pages optional JS figure fallback as `challenge_wrapper`; root-cause fix scheduled in `T17`). `report_sha256`: `3c1b0dc369214b0d0a6fdde7a67cdb1bf6183165df720840ca3d2457f026490e` · file SHA-256: `d9174ad8ff4d26779a87b98ac42e3852ecf8c0292d6104917523aa7c74475c9f` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol medium`, `16` shards — 100% `MITNC-1.0` compliant!)** — **`643 / 643` anchored claim groups**: `452` entailed, `191` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `6dabf649e01cd1c2a42d2344787f9d7b51514e66225e50203da1d00e11c0deb9` · `inputs_sha256`: `cc4982de30d8a72f7a288d0dd8f2af1d6f4aafe58e7f56006b86a6ad9eb734c9` |
| **License Firewalls (`D1`)** | **`MITNC-1.0` (100% Codex-isolated, ZERO Claude exposure, ZERO code/ASM/test reuse):** `alesha-pro/llm.asm` (`5080`/`5081`). **`CC-BY-NC-4.0` (Codex-only, ZERO commercial/production weight adoption):** `eltokh7/weave-8b-v0.1` & `keltokhy/weave` (`5093`/`5094`). **`BEER-WARE` / unlicensed (Codex-only, ZERO verbatim code copy):** `sokrypton/colabfold-*` (`5088`–`5092`), `TinyTigerPan/C2A-Kernel-Bench` (`5083`/`5084`), `Newiz430/Geometric-Decomposition` (`5121`–`5123`). Verified MIT/Apache-2.0: `llama.cpp`, `sglang`, `Tundra`, `PreCog-kv`, `TensorFold`, `brace-kv`, `MiniCPM-o`, `llama.cpp-omni`, `TinyASR`, `vayl`, `memory-self-play`, `gbasin/rulings`, `noether`, `nanoattention`, `SelfForge-*`, `tinker-cookbook`. |
| **Compute & Colab Budget Split (`30` Tasks)** | **`13` Pure-CPU `[non-inference]`** (`0.00 CU` Colab, zero GPU / zero `48-95` — immediately fanout-eligible across `S3`/`S2`/`S1`/`S5`!) · **`17` Local MI210 / Cool-48T `[inference]`** (`0.00 CU` Colab, sealed `v14.2.3` untouched!) · **`0.00 CU` Speculative Colab Spend** (all Colab GPU pilots — `RelaySpec AUF <=1 G4-h`, `MemSP Qwen3-4B`, `FLASHLight QSD`, `TILDA n=64`, `RA-FFN`, `GD-A4` — cleanly gated behind zero-CU local screens in `M1`!). |
| **Compression Ratio** | `134` raw worker ledger rows across `72` entries -> **`15` Immediate Work Packets (`P1`–`P15`, `30` paste-ready tasks)** + **`4` Durable Monitors (`M1`–`M4`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **`4` Explicit Declines (`D1`–`D4`)**. |

### Top Grounded Findings from Live `origin/main` Inspection & 2 Stage-2 Sweeps
1. **Direct MI210 `gfx90a` & Zen 5 AVX-512 Kernel Gaps Verified on `HEAD` (`P1`–`P2`):** Live `llama.cpp@v14.2.3` has **zero `mmq-few` kernel** (so upstream MIT `#33411` `333ab2e` for `ne11 in [2,16]` speculative verification is a clean net delta, while our custom `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths must be preserved during `#36163`/`#34982` `small_k` extension). On CPU, `ggml-cpu/ops.cpp:22848-24227` already has `colshard`/`chunk`/`rowtile` AVX-512 GDN kernels — so Apache-2.0 `sglang #62804` (`delta_rule_chain_wy2` 2-step register-fused WY chain) is benchmarked directly against our tuned AVX-512 GDN kernels rather than a scalar baseline.
2. **Concrete Apache-2.0 Realization of Daniele's 'Plato's Key' Track on Our Exact Served Models (`P5`):** `b-ostrov/PreCog-kv` (`5097`–`5100`) ALREADY ships pre-trained Apache-2.0 latent KV mappers for frozen **`Qwen4-35B-A3B`** (`328.1 MiB` `NativeMapperV3-8L`, `114/120` blind doc-only Q8_0 Hadamard) and **`Qwen3.8-Flash-Next`** (`316.7 MB` `NativeMapperV3-6L`), while `TensorFold #12032` (`5130`) supplies exact negative-path `.kvpc`/`state_seq` integrity tests pairing cleanly with our shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`. Because `pplx-decider-flash-v1.{2,3}` cards (`5131`/`5132`) are token-gated classifiers with zero PreCogKV splice docs, `P5` runs a zero-training hardware prefill-ratio preflight first (`>=1.5x` gate) before wiring `/internal/swat`.
3. **Direct Solutions to Our Two Open Qwen4 Speculative & KV Frontiers (`P3`, `P4`, `P6`):** `BIFOCAL` (`5102`: `2,048` near private ring + `<=496` far target-QSA K/V slots at stride `s=4`) directly addresses our triggered `36.26%` Qwen4 long-lag DFlash2 cliff (`SPEC-DSPINE2-LITE-TRIGGER-1`); `RelaySpec` (`5101`) tests closed-form ridge maps on Cool-48T at `0.00 CU` before any `<=1 G4-h` Colab AUF fit; `BRACE-KV` (`5104`/`5136`) replaces static GateSight ratios with Bonferroni Clopper-Pearson certified per-request budgets over `{0.3..1.0}`; and `Tundra` (`5076`–`5079`) isolates a rolling exact FP16 KV tail on plain `Q4_0`/`Q8_0` BEFORE touching full KVarN (respecting prior `V142` no-gain) plus tests `PASTree-16` against our Dec-25 INF-50 tree-policy DROP counterevidence.
4. **High-Leverage Pure-CPU Orchestrator, Memory, Duplex-CUA & Assay/S4 Hardening (`P8`–`P14`):** `13` pure-CPU `[non-inference]` tasks are immediately dispatchable by `S0` with zero GPU or `48-95` interference: `.kvpc`/`state_seq` negative-path tests (`P5`), offline `BRACE-KV` conformal selector (`P6`), `DS41F` `LES` lookahead & clean-room prefill crossover (`P7`), `DuFlex` barge-in profiles in `src/cua/android_cua_duplex.py` + offline `TinyASR` WAV comparator (`P8`), declared `single/multi` slot reconciliation + `ProvGauge` `check_before_act` + shadow `EXTEND`/`DERIVE`/`forget_after` + `MemSP` Eq.-6 `d(q)` probes (`P9`), `Obs2Act` typed subtask handoffs + replace-only-if-validated SkillBank gate + Git-backed `gbasin/rulings` ledger + `html_sidecar` wrapper bugfix (`P10`), Assay pool-exposure/lineage/Noether proof-custody/A-B-A resident replay/tail fixtures (`P11`), offline `AutoClimb` contrastive rubric evolution + `RSI-Galaxy` transfer cost (`P12`), stateful snapshot-fork sandbox + `M+N` image composition feeding `DM-REPLAY-GAP-BRANCHING-EVAL-1` (`P13`), and all six zero-CU Colab S4 RL stability/collapse gates (`TAM`/`M`, `pass@64`, closed-book tail, KL provenance, ES sigma guard — `P14`).
5. **Zero-Interference with Live Overnight State (`epyc-root@f59e058a7`):** Respects live Option 2 `v14.2.3 + MOBIUS v5 BF16` cutover, active `E24` AutoPilot (`AutoClimb` strictly offline behind frozen actor!), and `ARC-MOBIUS-PAIRED-2354-CPU-CHECK-1` verdict (holding gated `pplx-decider-flash-v1.3` routing arm in `M3` rather than churning live routing).

## Work Packets (`P1`–`P15` Immediate · `M1`–`M4` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1 | `adopt_component` | `handoffs/active/kernel-champion-and-promotion.md` | CDNA2 Few-Column MMQ, Small-K MMVQ & DFlash2 Window-Aware Split-KV |
| P2 | S2 | `adopt_patterns` | `handoffs/active/cpu-decode-roofline-program.md` | Zen 5 AVX-512 Gated-DeltaNet 2-Step Register-Fused WY Chain & L2 Chunk Sweep |
| P3 | S1+S2 | `adopt_patterns` | `handoffs/active/speculative-decoding.md` | Tundra Exact FP16 KV Tail Isolation, PASTree-16 & Fixed-Order Verification Invariance |
| P4 | S1+S2 | `adopt_patterns` | `handoffs/active/speculative-decoding.md` | Long-Context Speculative Drafting: BIFOCAL Near/Far KV Bridge, RelaySpec Closed-Form Maps & FLASHLight A_k |
| P5 | S1+S2 | `worth_investigating` | `handoffs/active/kv-cache-program.md` | PreCogKV Latent KV Teleportation Preflight & .kvpc/state_seq Negative-Path Integrity |
| P6 | S3+S2 | `adopt_patterns` | `handoffs/active/kv-cache-program.md` | BRACE-KV Conformal Risk-Controlled Per-Request KV Budget Selection |
| P7 | S2 | `worth_investigating` | `handoffs/active/cpu-decode-roofline-program.md` | OpenBMB LES Cross-Layer MoE Expert Lookahead & Clean-Room Prefill-Split Crossover |
| P8 | S3+S2 | `adopt_patterns` | `handoffs/active/speech-and-multimodal.md` | Full-Duplex Speech/CUA: DuFlex Interrupt Profiles, TinyASR CPU Comparator & MiniCPM-o 5.5 MI210 Smoke |
| P9 | S3 | `adopt_patterns` | `handoffs/active/memory-program.md` | Write-Time Memory Schema Reconciliation, check_before_act, Paraphrase Dedup & MemSP Probes |
| P10 | S3+S5 | `adopt_patterns` | `handoffs/active/harness-program.md` | Typed Subtask Handoffs, Replace-Only-If-Validated SkillBank Gate & Operator Rulings Ledger |
| P11 | S1+S3 | `adopt_patterns` | `handoffs/active/autokernel-akx-program.md` | Assay / AutoKernel Receipt Hardening: Pool Exposure, Scorer Lineage, A-B-A Replay & Tail Fixtures |
| P12 | S3 | `adopt_patterns` | `handoffs/active/autopilot-program.md` | AutoClimb Offline Contrastive Rubric Evolution & RSI-Galaxy Frozen-Transfer Cost Accounting |
| P13 | S3 | `adopt_patterns` | `handoffs/active/harness-program.md` | Stateful Snapshot-Fork Sandbox & M+N Independent Task/Harness Image Composition |
| P14 | S4+S2 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | Colab S4 RL Stability & Knowledge-Collapse Promotion Gates (TAM/M, pass@64, Closed-Book Tail, ES Guard) |
| P15 | S1+S2 | `worth_investigating` | `handoffs/active/model-evaluation-queue.md` | Bounded Local Transfer & Representation Screens: SelfForge-12B-Dense & Geometric Decomposition CPU Probe |
| P16 | S4 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition |
| M1 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Legitimately Blocked Colab S4 Monitor (TinyASR Domain QAT Trigger Only) |
| M2 | S1+S2 | `monitor` | `handoffs/active/kernel-champion-and-promotion.md` | Conditional Kernel & Serving Follow-Ups (LES Hybrid MoE, Full KVarN Wave64, nanoattention v0.3.92, C2A 2-MI210, Compile Cache) |
| M3 | S3+S2 | `monitor` | `handoffs/active/routing-program.md` | Conditional Routing, Speech & Memory Follow-Ups (pplx-decider-flash, TinyASR Android, MiniCPM-o UFH/VL, Reflect Arbiter) |
| M4 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Methodological & Training Provenance Monitors (GD Repo Pinning, Tinker StableReinforce Recipes, Continual LoRA Step Budget) |
| K1 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Knowledge-Only: 7 Exact KB Re-Encounters Logged Without Duplicate Entries |
| K2 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Knowledge-Only: Custody Notes (28 ColabFold Extras, 3 arXiv-429 Wave-1 Companions, BIFOCAL PDF Fallback, intake-5123 Waiver, Inlines) |

## Detailed Immediate Work Packets (`P1`–`P16`, `30` Tasks)

### P1 — CDNA2 Few-Column MMQ, Small-K MMVQ & DFlash2 Window-Aware Split-KV
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1` · posture `adopt_component`)
- **Project decision:** Accelerate MI210 gfx90a speculative-verify microbatches (ne11 in [2,16]), batch-1 Q4_K/IQ4_NL/MXFP4 decode, and DFlash2 sliding-window verify attention.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 (ggml/src/ggml-cuda/{mmq.cu,mmvq.cu,fattn*}) & intake-5074/5075/5087/5133/5134/5135` — Live v14.2.3@380a549f0 has zero mmq-few kernel, still executes generic runtime-K loop overhead in small_k MMVQ outside Q8_0 four-row, and distributes gv_fattn splits across full KV prefix rather than min(P, W) sliding-window tail.
- **Operational opportunity & benefit:** Cherry-pick MIT upstream #33411 mmq-few + #36163/#34982 single-iter small_k behind env gates preserving tuned mmq-q8-skinny/mmvq CDNA2 routes, and make gv_fattn split sizing window-aware with 64 KiB LDS audit on DFlash2 draft tiles. Higher MI210 speculative-verify and decode tok/s on Q8_0/Q4_K_M/IQ4_XS/MXFP4 with bit-exact/KLD<=0.001 parity.
- **Execution & rigor controls:** Experimental MI210 gfx90a branch + ABBA timing + KLD<=0.001 gate; sealed /mnt/raid0/llm/kernels/production untouched; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1** [inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`) — done when: paired ABBA throughput + KLD receipt and per-type exclusion list are filed in `epyc-inference-research` with GO/DROP verdict (sealed production kernel store untouched) [owner: S1]
- **Immediate deliverable (`RI-261230-02`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1** [inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material) — done when: experimental MI210 `gfx90a` profile + window-aware split-KV parity/speedup receipt is filed in `epyc-inference-research` [owner: S1]

### P2 — Zen 5 AVX-512 Gated-DeltaNet 2-Step Register-Fused WY Chain & L2 Chunk Sweep
- **Primary owner:** `handoffs/active/cpu-decode-roofline-program.md` (`S2` · posture `adopt_patterns`)
- **Project decision:** Cut CPU memory-bandwidth traffic during MTP/DFlash2 linear-chain verification and long-prompt prefill on hybrid GDN models (Qwen4-35B-A3B, Qwen3.8-Flash-Next).
- **Pinned implementation gap:** `llama.cpp ggml/src/ggml-cpu/ops.cpp:22848-24227 (colshard/chunk/rowtile AVX-512 GDN) & intake-5082 (Apache-2.0)` — Existing Zen 5 AVX-512 GDN kernels stream the [D,D] state per single verify token and have not swept L1d/L2-resident CHUNK_SIZE=32 vs 64 with Dv-split NV=1/2/4.
- **Operational opportunity & benefit:** Port Apache-2.0 sglang #62804 (138122f) 2-step register-fused WY chain (delta_rule_chain_wy2) reading [D,D] state once per two verify steps and run L1d/L2 chunk/Dv-split sweep strictly ABBA against existing AVX-512 GDN paths. Lower Cool-48T GDN MTP verify ms/step and long-prompt TTFT with max_abs parity vs existing AVX-512 reference.
- **Execution & rigor controls:** Experimental CPU-only build on Cool-48T Nodes 2+3 (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-03`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1** [inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`) — done when: parity (`max_abs <= 1e-4`) and ABBA MTP-verify + long-prompt TTFT receipt vs existing AVX-512 GDN paths are filed in `epyc-inference-research` [owner: S2]

### P3 — Tundra Exact FP16 KV Tail Isolation, PASTree-16 & Fixed-Order Verification Invariance
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S1+S2` · posture `adopt_patterns`)
- **Project decision:** Test whether rolling exact KV recency reduces Q4_0/Q8_0 KLD without codec regressions, and whether fixed-shape PASTree-16 + fixed-order RMSNorm improves Qwen4 DFlash2 throughput and verification determinism.
- **Pinned implementation gap:** `llama.cpp v14.2.3 KV & DFlash2 verify paths; intake-5076/5077/5078/5079/5137/5138 (MIT)` — Prior V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 found no Tundra KV gain and Dec-25 INF-50 dropped tree-policy overhead, yet recency-tail KLD isolation on plain Q4_0/Q8_0 and zero-retrain 16-node fixed-shape PASTree-16 (~0.87 MiB) remain untested on MI210/Zen 5.
- **Operational opportunity & benefit:** Isolate rolling FP16 tail (128/512/1024 tokens) on plain Q4_0/Q8_0 KV BEFORE considering full KVarN; prototype fixed-shape 16-node PASTree-16 + fixed-order F32 RMSNorm/residual invariance checks + packed Q4_K embedding gather audit. Quantified KLD vs tok/s frontier on exact-tail KV and verifiable deterministic DFlash2 speedup or clean DROP receipt.
- **Execution & rigor controls:** Experimental MI210 + Cool-48T A/B gated on KLD<=0.01 and exact serial-vs-grouped parity; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-04`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-TUNDRA-EXACT-TAIL-Q4Q8-1** [inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T) — done when: paired exact-tail KLD + throughput receipt with GO/DROP gate for full KVarN (`M2`) is filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`RI-261230-05`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1** [inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`) — done when: MI210/Cool-48T parity, invariance, VRAM, and ABBA throughput receipt vs live linear DFlash2 chain is filed in `epyc-inference-research` [owner: S1+S2]

### P4 — Long-Context Speculative Drafting: BIFOCAL Near/Far KV Bridge, RelaySpec Closed-Form Maps & FLASHLight A_k
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S1+S2` · posture `adopt_patterns`)
- **Project decision:** Resolve the triggered Qwen4-35B-A3B 36.26% long-lag DFlash2 acceptance cliff (SPEC-DSPINE2-LITE-TRIGGER-1) and screen zero-CU drafter alignment/precision levers.
- **Pinned implementation gap:** `handoffs/active/speculative-decoding.md (SPEC-DSPINE2-LITE-TRIGGER-1), EIR df2_model.py / p5_qwen4_dflash2_specfit_audit.py; intake-5101/5102/5103` — Qwen4 DFlash2 uses a 2,048-token sliding window causing sharp acceptance collapse on long-range copies; drafter tap drift under target quantization/tuning and per-position A_k suffix decay under Q8_0 vs Q4_K_M are unmeasured.
- **Operational opportunity & benefit:** Prototype BIFOCAL (2,048 near ring + <=496 far slots read from target QSA K/V at refresh stride s=4) + log draft KV init budget at 32K/64K/128K; run Cool-48T closed-form RelaySpec ridge maps W_i + FLASHLight paired A_k suffix-decay diagnostic. Recovers long-context Qwen4 speculative acceptance without drafter retraining and gates any future Colab CU spend on empirical CPU evidence.
- **Execution & rigor controls:** Zero Colab CU (0.00 CU); offline PyTorch/Cool-48T + experimental MI210 port; Colab AUF/QSD pilots held in M1.
- **Immediate deliverable (`RI-261230-06`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1** [inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched) — done when: long-lag acceptance-recovery A/B and 32K/64K/128K draft-KV memory/init budget receipt are filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`RI-261230-07`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1** [inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier — done when: closed-form ridge acceptance delta and paired `A_k` suffix-decay receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S2]

### P5 — PreCogKV Latent KV Teleportation Preflight & .kvpc/state_seq Negative-Path Integrity
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1+S2` · posture `worth_investigating`)
- **Project decision:** Test concrete Apache-2.0 cross-model latent KV mapping ('Plato's Key' track) directly on frozen Qwen4-35B-A3B and Qwen3.8-Flash-Next, and harden .kvpc/state_seq restore integrity.
- **Pinned implementation gap:** `llama.cpp@a73b55a85 (KRN-KVPC-DISK-SPILL-CAP-1) & llama_state_seq_set_data_ext; intake-5097/5098/5099/5100/5130/5131/5132 (Apache-2.0)` — Daniele's Plato's Key escalation track lacked pre-trained Apache-2.0 mappers for our exact served models; PreCogKV ships NativeMapperV3-8L (328.1 MiB, Qwen4-35B-A3B) and NativeMapperV3-6L (316.7 MB, Qwen3.8-Flash-Next), while state_seq/.kvpc lacks truncated/symlink/FIFO/mismatch atomicity tests.
- **Operational opportunity & benefit:** Run zero-training hardware prefill-ratio preflight (4B sender + mapper vs native receiver on MI210/Cool-48T) gating default-off /internal/swat injection + 120-Q doc-only replay; immediately port TensorFold #12032 negative-path .kvpc/state_seq unit tests. Empirical GO/NO-GO on latent KV prefill teleportation on our exact models plus atomic corruption-proof .kvpc state restore.
- **Execution & rigor controls:** Negative-path .kvpc tests are pure-CPU [non-inference]; PreCogKV preflight is local MI210/Cool-48T (0.00 CU Colab; note pplx-decider-flash-v1.{2,3} access is token-gated).
- **Immediate deliverable (`RI-261230-08`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1** [inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`) — done when: hardware prefill-ratio receipt (and conditional SWAT seam parity/accuracy receipt) with GO/NO-GO verdict is filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]
- **Immediate deliverable (`RI-261230-09`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1** [non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared — done when: CPU unit-test suite passes (`100%` green on Node 1 `HIP_VISIBLE_DEVICES=-1`) on an experimental `llama.cpp` branch with commit SHA logged [owner: S2]

### P6 — BRACE-KV Conformal Risk-Controlled Per-Request KV Budget Selection
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S3+S2` · posture `adopt_patterns`)
- **Project decision:** Replace static per-role GateSight keep ratios with risk-controlled per-request budget selection covering open Qwen4 keep=0.5 and Qwen3.8 keep=0.3 frontiers.
- **Pinned implementation gap:** `epyc-orchestrator serving_gate Clopper-Pearson helper & EIR GateSight Qwen4/Qwen3.8 long-context logs; intake-5104/5136 (CC-BY-4.0 / MIT)` — Static GateSight keep ratios fail unevenly across hard needle/code vs easy retrieval prompts (Qwen4 keep=0.5 dropped at 44/60) with no finite-sample tail-loss certificate.
- **Operational opportunity & benefit:** Build offline BRACE-KV per-request keep selector over {0.3, 0.4, 0.5, 0.6, 0.75, 1.0} using 15 cheap prompt features, stable B* labeling (tol max(1, 2%)), logistic release scores, and Bonferroni Clopper-Pearson joint (UA<=alpha, P[L>10]<=beta) certification with FullKV fallback. Adaptive KV savings on easy prompts with certified low-risk FullKV fallback on fragile prompts.
- **Execution & rigor controls:** Pure-CPU offline sweep over existing receipts/logs [non-inference]; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-10`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-BRACE-CONFORMAL-KEEP-SELECTOR-1** [non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible — done when: offline calibration + held-out KV-savings vs tail-loss receipt and targeted unit tests pass in `epyc-orchestrator`/`epyc-inference-research` [owner: S3+S2]

### P7 — OpenBMB LES Cross-Layer MoE Expert Lookahead & Clean-Room Prefill-Split Crossover
- **Primary owner:** `handoffs/active/cpu-decode-roofline-program.md` (`S2` · posture `worth_investigating`)
- **Project decision:** Quantify cross-layer router predictability on DS41F-1214 and clean-room hybrid prefill/CPU-row-reuse crossover points before touching hybrid MoE dispatch code.
- **Pinned implementation gap:** `epyc-inference-research layer_us replay & DS41F-1214 CPU router; intake-5139 (MIT OpenBMB LES) + strictly clean-room behavioral specs from intake-5080/5081` — Hybrid MoE expert prefetch and prefill CPU/GPU split decisions lack offline DS41F cross-layer top-k lookahead hit rates and explicit activation-gather/row-reuse crossover accounting.
- **Operational opportunity & benefit:** Log 200-prompt CPU-only DS41F router trace to score MIT LES cross-layer lookahead hit rate (layer L hidden -> layer L+1 router) alongside an independently authored clean-room layer_us prefill-split & direct-unpack vs decode-once row-reuse crossover analysis (ZERO code/ASM/test reuse from MITNC-1.0 llm.asm). Decisive quantitative trigger (>=75% lookahead hit rate) before building resident-first async H2D hybrid MoE scheduling (M2).
- **Execution & rigor controls:** Pure-CPU offline trace & replay [non-inference]; strict MITNC-1.0 zero-code-reuse firewall; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-11`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1** [non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`) — done when: DS41F lookahead hit-rate receipt (`>=75%` gate for `M2` resident-first hybrid MoE) and clean-room prefill/row-reuse crossover report are filed in `epyc-inference-research` [owner: S2]

### P8 — Full-Duplex Speech/CUA: DuFlex Interrupt Profiles, TinyASR CPU Comparator & MiniCPM-o 5.5 MI210 Smoke
- **Primary owner:** `handoffs/active/speech-and-multimodal.md` (`S3+S2` · posture `adopt_patterns`)
- **Project decision:** Add declarative interruption/barge-in policies to AndroidCuaDuplexController, benchmark Apache-2.0 TinyASR against live Whisper :9000, and smoke-test native GGUF MiniCPM-o 5.5 on MI210.
- **Pinned implementation gap:** `epyc-orchestrator src/cua/{android_cua_duplex.py,qwendive_duplex_gateway.py}, live :9000/:9002 speech-v2; intake-5107/5108/5109/5110/5111/5140/5141 (Apache-2.0 / MIT)` — AndroidCuaDuplexController hardcodes barge-in handling without session-level DuFlex rule profiles; local Whisper :9000 lacks a lightweight CPU/on-device TinyASR comparator; end-to-end GGUF omni duplex latency on gfx90a vs cascaded STT->LLM->TTS is unmeasured.
- **Operational opportunity & benefit:** Wire DuFlex session interrupt profiles into AndroidCuaDuplexController + add offline TinyASR C-API Transcriber comparator on frozen WAV anchors; run bounded MI210/Zen 5 smoke of MIT tc-mb/llama.cpp-omni loading Apache-2.0 MiniCPM-o-5_5 GGUF. Clean user-configurable voice/CUA interruption semantics, fast CPU STT benchmark receipt, and real MI210 omni duplex viability data.
- **Execution & rigor controls:** DuFlex + TinyASR CPU comparator is pure-CPU [non-inference]; MiniCPM-o smoke is bounded MI210/CPU [inference]; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-12`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1** [non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`) — done when: DuFlex unit tests pass in `epyc-orchestrator` and offline TinyASR WER/RTF/RAM comparator receipt is filed in `epyc-inference-research` [owner: S3]
- **Immediate deliverable (`RI-261230-13`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1** [inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003` — done when: MI210/CPU smoke receipt with GO/HOLD verdict for `M3` (`UFH-DUPLEX-OMNI-FRONTEND-AB-1` & `VL-MINICPMV47`) is filed in `epyc-inference-research` [owner: S2+S1]

### P9 — Write-Time Memory Schema Reconciliation, check_before_act, Paraphrase Dedup & MemSP Probes
- **Primary owner:** `handoffs/active/memory-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Eliminate lost-list / stale-single memory overwrites, guard tool actions on disputed facts, and upgrade MemRL offline evaluation with corruption gates and debiased MemSP d(q) probes.
- **Pinned implementation gap:** `epyc-orchestrator orchestration/repl_memory/{memory_operations.py,memory_actions.py,memory_record.py,distillation/memory_probes.py} & src/typed_decisions/memory_write_record.py; intake-5095/5105/5112/5113/5114/5142 (+ clean-room contract 5093/5094)` — Live ScopedSlotLineageStore implicitly treats all keys as single-valued with _norm-only alias checks, lacks a pre-tool disputed-fact guard, has no paraphrase-restatement dedup harness for DS41F/Qwen4, and lacks corruption/d(q) probe verifiers.
- **Operational opportunity & benefit:** Add optional declared slot cardinality registry (single|multi) + ProvGauge write-adoption & check_before_act rollback guard + Vayl Table 5/6 replay + ID-preserving conflict review records; add shadow EXTEND/DERIVE/forget_after ops, Learner-1 corruption gate, N=30 paraphrase dedup, Apache-2.0 MemSP Eq.-6 d(q) recall-probe verifier, and CC-BY-NC-4.0 Weave-8B relational set-to-graph offline replay (non-commercial research lab cleared). Zero lost-list regressions on multi-valued slots, safer tool execution on disputed state, empirically tested Weave-8B relational memory adjudication, and statistically sharper memory A/B evaluation.
- **Execution & rigor controls:** T14/T15 are 100% pure-CPU [non-inference] in EO; MEM-WEAVE-8B-RELATIONAL-REPLAY-1 runs on Colab S4 or local MI210 under CC-BY-NC-4.0 non-commercial lab clearance.
- **Immediate deliverable (`RI-261230-14`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1** [non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`) — done when: targeted pytest + ruff pass and offline reconciliation replay receipt is filed [owner: S3]
- **Immediate deliverable (`RI-261230-15b`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-WEAVE-8B-RELATIONAL-REPLAY-1** [inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics — done when: offline duplicate/conflict precision-recall and cycle/invariance receipt is filed in `epyc-inference-research` [owner: S4+S3]
- **Immediate deliverable (`RI-261230-15`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1** [non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training) — done when: targeted pytest + ruff pass and offline probe discrimination receipt is filed (`0.00 CU` Colab) [owner: S3]

### P10 — Typed Subtask Handoffs, Replace-Only-If-Validated SkillBank Gate & Operator Rulings Ledger
- **Primary owner:** `handoffs/active/harness-program.md` (`S3+S5` · posture `adopt_patterns`)
- **Project decision:** Cut delegation/CUA handoff token bloat, prevent unverified SkillBank regressions, enforce immutable Git-backed operator rulings, and fix html_sidecar wrapper false positives.
- **Pinned implementation gap:** `epyc-orchestrator src/routing/delegation_handoff_fidelity.py, orchestration/repl_memory/skill_evolution.py; epyc-root scripts/vidya/html_sidecar.py & task_lint.py; intake-5096/5106/5123/5129` — Delegation/CUA episodes pass verbose raw transcripts rather than typed per-subtask records; SkillBank updates lack replace-only-if-validated rollback; [operator-decision] resolutions lack commit-hash integrity verification; html_sidecar flags static GitHub Pages sites with JS figure fallbacks as challenge_wrapper.
- **Operational opportunity & benefit:** Wire Obs2Act typed per-subtask handoff records + replace-only-if-validated SkillBank promotion gate in EO; add MIT gbasin/rulings verbatim Git ledger + task_lint integrity check + cheapest-falsifier rubric + html_sidecar challenge_wrapper fix in epyc-root. Lower delegation token overhead, regression-proof SkillBank evolution, tamper-evident operator rulings, and zero false-positive intake waivers.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] across EO and epyc-root; 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-16`, owner `handoffs/active/harness-program.md`):**
  - [ ] **ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1** [non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision) — done when: targeted pytest + ruff pass and token-cut replay fixture passes [owner: S3]
- **Immediate deliverable (`RI-261230-17`, owner `handoffs/active/engineering-hygiene-backlog.md`):**
  - [ ] **GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1** [non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper` — done when: targeted pytest + `task_lint.py` + `html_sidecar` regression test on `intake-5123` pass [owner: S5+S0]

### P11 — Assay / AutoKernel Receipt Hardening: Pool Exposure, Scorer Lineage, A-B-A Replay & Tail Fixtures
- **Primary owner:** `handoffs/active/autokernel-akx-program.md` (`S1+S3` · posture `adopt_patterns`)
- **Project decision:** Close silent benchmark leakage, scorer drift, resident-state carryover, and boundary-shape gaps in AutoKernel/Assay receipts.
- **Pinned implementation gap:** `epyc-inference-research scripts/benchmark/{autokernel_aa_campaign.py,run_autokernel_oracle_integrity.py} & AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1; intake-5083/5084/5086/5088..5092/5116/5145/5146` — Current receipts do not track build-freeze vs dev-pool exposure, exact requested-item/scorer/binary lineage, first-attempt vs eventual-pass separation, Noether proof-custody hashes, ordered A-B-A failed-middle-job resident replay, or OptBench-v5h/opt-028 tail-sensitivity boundary fixtures.
- **Operational opportunity & benefit:** Extend Assay/AutoKernel receipts with build-freeze/pool-exposure, scorer/item lineage, target-clustered failure-inclusive success share, first-attempt vs eventual-pass columns, Noether proof-custody trust ledger, tail/prime/causal-mask/rotary fixtures, A-B-A resident replay contract, and typed forum lifecycle/ambiguous-send replay. Tamper-proof kernel promotion evidence that eliminates overfit-to-pool and resident-cache illusions.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] harness/receipt/fixture upgrades (strictly Codex-only clean-room patterns; ZERO verbatim copy from BEER-WARE/unlicensed repos); 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-18`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1** [non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored) — done when: schema + fixture + proof-custody unit tests pass (`pytest` + `ruff`, `0.00 CU` Colab) [owner: S1+S3]
- **Immediate deliverable (`RI-261230-19`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1** [non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses — done when: targeted pytest + ruff pass with synthetic failed-middle-job and ambiguous-send replay fixtures green [owner: S1+S3]

### P12 — AutoClimb Offline Contrastive Rubric Evolution & RSI-Galaxy Frozen-Transfer Cost Accounting
- **Primary owner:** `handoffs/active/autopilot-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Improve AutoPilot/GEPA and Linux CUA judging fidelity offline via contrastive rubric evolution and measure true search-cost + second-backbone transfer in RSI-Galaxy.
- **Pinned implementation gap:** `epyc-orchestrator scripts/autopilot/{species/gepa_optimizer.py,eval_tower_rubric.py,rhe_rubric_gate.py} & HarnessRegistry; intake-5117/5127` — GEPA Omni lacks versioned variance-ranked contrastive rubric updates validated against length/position/claim-without-test perturbations under a frozen actor, and RSI-Galaxy local HarnessRegistry lacks trace-driven module-revision + second-backbone transfer cost accounting.
- **Operational opportunity & benefit:** Add offline AutoClimb contrastive rubric candidate loop + held-out cross-family/adversarial judge gate (connecting accepted rubrics to Linux CUA replay) and extend RSI-Galaxy local evaluation with trace-driven revisions, private scalar grading, and frozen second-backbone transfer accounting. Higher judge-to-verifier alignment without live trial contamination and honest search-cost accounting for harness evolution.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] offline harness/replay in EO; frozen actor snapshot (no live rubric mutation during active E24 AutoPilot trials); 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-20`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1** [non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting — done when: targeted pytest + ruff and offline frozen-actor rubric/transfer replay pass [owner: S3]

### P13 — Stateful Snapshot-Fork Sandbox & M+N Independent Task/Harness Image Composition
- **Primary owner:** `handoffs/active/harness-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Unlock live branching-rollout verification for open DM-REPLAY-GAP-BRANCHING-EVAL-1 and decouple Linux CUA task environments from agent harness versions.
- **Pinned implementation gap:** `epyc-orchestrator src/cua/linux_sandbox_harness.py, src/repl_environment/exec_sandbox.py, handoffs/active/routing-program.md (DM-REPLAY-GAP-BRANCHING-EVAL-1); intake-5128` — Branching replay evaluation lacks real checkpoint/restore/fork sandbox primitives, and CUA containers couple task environments with harness code (O(M*N) rebuilds).
- **Operational opportunity & benefit:** Attach deterministic filesystem/process snapshot-restore-fork to linux_sandbox_harness / exec_sandbox reusing BranchCaptureRecord, and support independently pinned task-env + harness image layers (M+N composition) with read-only dataset mounts. Accurate closed-loop post-fork rollout verification and fast orthogonal iteration on CUA harnesses vs benchmark environments.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] sandbox/manifest engineering in EO; clean-room architecture (intake-5128 under External Content Quarantine); 0.00 CU Colab.
- **Immediate deliverable (`RI-261230-21`, owner `handoffs/active/harness-program.md`):**
  - [ ] **UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1** [non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts — done when: targeted pytest + ruff and fork-divergence isolation unit tests pass [owner: S3]

### P14 — Colab S4 RL Stability & Knowledge-Collapse Promotion Gates (TAM/M, pass@64, Closed-Book Tail, ES Guard)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4+S2` · posture `adopt_patterns`)
- **Project decision:** Prevent rare-success deletion, knowledge collapse, sampler-learner drift, and pass@1-vs-pass@64 shrinkage BEFORE launching any future Colab S4 RL or ES LoRA run.
- **Pinned implementation gap:** `epyc-inference-research Colab GRPO/TILDA/CDOPD ES v3 trainer & audit scripts; intake-5118/5119/5120/5125/5126/5147 (CC-BY-4.0 / Apache-2.0)` — Current S4 GRPO/ES trainers lack sign-aware TAM/M importance-ratio capping + deletion ledgers, sampler-learner KL + sequence provenance hashes, proper-scoring reference-mixed rewards, large-k pass@64 RLVR coverage-boundary checks, closed-book 5-bin tail audits, and ES sigma-band/variance freeze guards.
- **Operational opportunity & benefit:** Land all six zero-CU trainer/audit controls cleanly in EIR (TAM/M loss + deletion ledger, k1/k3 sampler-learner KL + provenance hash, reference-mixed log-score reward, pass@{1,4,16,64} coverage gate, PopQA/EntityQuestions 5-bin tail audit + sharpening beta, and CDOPD ES 3-point sigma screen + CPU LoRA neighborhood perturbation probe). Prevents wasted Colab CU on knowledge-collapsing or pass@64-shrinking RL runs and exposes exact diagnostics on saved DM-LoRA v6.1 / TILDA checkpoints.
- **Execution & rigor controls:** 100% pure-CPU [non-inference] code + offline audit tooling (0.00 CU Colab; GPU TILDA n=64 replay held in M1).
- **Immediate deliverable (`RI-261230-22`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1** [non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`) — done when: targeted pytest + ruff and synthetic CPU audit fixtures pass (`0.00 CU` Colab) [owner: S4+S2]

### P15 — Bounded Local Transfer & Representation Screens: SelfForge-12B-Dense & Geometric Decomposition CPU Probe
- **Primary owner:** `handoffs/active/model-evaluation-queue.md` (`S1+S2` · posture `worth_investigating`)
- **Project decision:** Evaluate Apache-2.0 SelfForge-12B-Dense Gen-8.2 coding LoRA against our live coding workers and run a zero-CU CPU reference diagnostic for latent geometric decomposition.
- **Pinned implementation gap:** `live :8070/:8083 coding anchors & PreCogKV/ESC latent logs; intake-5115/5121/5122/5123` — SelfForge-12B-Dense claims strong local 16 GB coding/GPU-opt gains via attention LoRA but base-model terms/export provenance and local patch-and-test transfer vs Qwen4/Qwen3.8 are unverified; Geometric Decomposition principal/orthogonal metrics have not been measured on our latent/PreCogKV traces.
- **Operational opportunity & benefit:** Pin Gemma base license/hashes + Gen-8.2 adapter conformance and run an isolated patch-and-test comparison vs incumbent coding workers on frozen prompts; build a tiny CPU reference computing centered principal mass, spectral gap, residual entropy, and orthogonal displacement across ESC/PreCogKV traces. Empirical GO/NO-GO on 12B coding specialist LoRA and zero-CU diagnostic gating any future GD-A4 latent training (M1).
- **Execution & rigor controls:** Local MI210/CPU bounded screen [inference]; 0.00 CU Colab; strict license check on Gemma base terms before use.
- **Immediate deliverable (`RI-261230-23`, owner `handoffs/active/model-evaluation-queue.md`):**
  - [ ] **EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1** [inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`) — done when: SelfForge-12B transfer verdict and CPU geometric-decomposition diagnostic receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]

### P16 — Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `adopt_patterns`)
- **Project decision:** Aggressively utilize Google AI Ultra 20x Colab S4 CU allowance on all 6 unblocked training, alignment, and diagnostic GPU pilots authorized by operator Stage-3 ruling (2026-12-30).
- **Pinned implementation gap:** `epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126` — All 6 GPU pilots have pinned open repos/models/checkpoints ready to run immediately without waiting on local CPU gates; holding unblocked Colab work wastes monthly CU allowance.
- **Operational opportunity & benefit:** Dispatch all 6 unblocked Colab S4 GPU tasks immediately in parallel/queued waves: RelaySpec AUF maps (<=1 G4-h), MemSP Qwen3-4B replicate on LoCoMo-973, FLASHLight Cayley QSD rotation, TILDA Qwen3-4B n=64 RLVR pass@64 boundary replay, RA-FFN attention-routing linear probe, and Geometric Decomposition L_GD latent SFT ablation. Rapid empirical GO/DROP verdicts across drafter alignment, unsupervised memory self-play, RLVR coverage boundaries, FFN routing blindspots, and latent geometric decomposition.
- **Execution & rigor controls:** Off-host Colab S4 GPU execution only (zero local MI210 / EPYC 48-95 contention); each pilot reports exact CU spend and held-out verification receipts.
- **Immediate deliverable (`RI-261230-34`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-DF2-RELAYSPEC-AUF-MAPS-1** [inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories — done when: Colab receipt (CU spent, AUF loss curve, exported linear maps + held-out acceptance delta vs frozen DFlash2) is filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261230-35`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-MEMSP-QWEN3-4B-REPLICATE-1** [inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem` — done when: Colab training/CU receipt and paired 973-question LoCoMo accuracy/token-budget delta are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261230-36`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-FLASHLIGHT-QSD-ROTATION-1** [inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier — done when: Colab CU/training receipt and held-out per-position `A_k` + mean accepted-length delta vs unrotated quantized draft are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261230-37`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1** [inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions — done when: Colab replay receipt testing whether `k=4` gains (`GRPO 54.33%` vs base `46.67%`) invert at `k=64` is filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261230-38`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-ARC-FFN-ROUTING-PROBE-1** [inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection — done when: layer-by-layer linear-probe R^2/accuracy and RA-FFN signal receipt is filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261230-39`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-GEOM-DECOMP-LATENT-SFT-1** [inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant — done when: paired MATH/NuminaMath-CoT pass@1 + CU receipt is filed in `epyc-inference-research` [owner: S4]

## Durable Monitors (`M1`–`M4`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D4`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Legitimately Blocked Colab S4 Monitor (TinyASR Domain QAT Trigger Only) — Durable monitor M1. Trigger/condition: Blocked strictly on T12 comparator receipt + domain dataset; 0.00 CU until unblocked.
- **`M2` (`handoffs/active/kernel-champion-and-promotion.md`, `monitor`):** Conditional Kernel & Serving Follow-Ups (LES Hybrid MoE, Full KVarN Wave64, nanoattention v0.3.92, C2A 2-MI210, Compile Cache) — Durable monitor M2. Trigger/condition: Monitor-only; zero active kernel work until parent P1/P3/P7 gates return GO.
- **`M3` (`handoffs/active/routing-program.md`, `monitor`):** Conditional Routing, Speech & Memory Follow-Ups (pplx-decider-flash, TinyASR Android, MiniCPM-o UFH/VL, Reflect Arbiter) — Durable monitor M3. Trigger/condition: Monitor-only; activates automatically on parent packet GO receipt.
- **`M4` (`handoffs/active/colab-training-program.md`, `monitor`):** Methodological & Training Provenance Monitors (GD Repo Pinning, Tinker StableReinforce Recipes, Continual LoRA Step Budget) — Durable monitor M4. Trigger/condition: Monitor-only; zero compute.
- **`K1` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Knowledge-Only: 7 Exact KB Re-Encounters Logged Without Duplicate Entries — Closed as knowledge-only K1. Trigger/condition: Knowledge-only; no active checkbox.
- **`K2` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Knowledge-Only: Custody Notes (28 ColabFold Extras, 3 arXiv-429 Wave-1 Companions, BIFOCAL PDF Fallback, intake-5123 Waiver, Inlines) — Closed as knowledge-only K2. Trigger/condition: Knowledge-only; no active checkbox.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`5080`/`5081` `alesha-pro/llm.asm` `MITNC-1.0`; `5093`/`5094` `weave-8b-v0.1` `CC-BY-NC-4.0`; `5083`/`5084`/`5088`–`5092`/`5121`–`5123` `BEER-WARE`/unlicensed):** Strictly declined all code/ASM/kernel/test reuse from `MITNC-1.0` (100% Codex-isolated, zero Claude exposure), declined commercial/production weight adoption from `CC-BY-NC-4.0`, and prohibited verbatim code copy from `BEER-WARE`/unlicensed repos (clean-room behavioral specs isolated in `P7`, `P9`, `P11`).
  - **`D2` (`5087` `sglang #58747` FP8 `gfx950` MI355X Triton kernel; `5076`–`5079` Tundra `sm_86` Windows CUDA binaries; `5107`/`5108` CUDA/vLLM-only MiniCPM-o stack; `5119` hosted Tinker StableReinforce service):** Declined as direct runtime dependencies on **foreign ISA (`gfx950` FP8 / `sm_86`) & local-only sovereignty grounds** (portable algorithms extracted into `P1`, `P3`, `P8`, `P14`).
  - **`D3` (`5112` closed Supermemory Learner-1 model weights; `5131`/`5132` `pplx-decider-flash-v1.{2,3}` cards as PreCogKV sender docs; `5076`/`5137` blind full KVarN codec swap ahead of exact-tail isolation):** Declined on **closed-weight, provenance-accuracy, and empirical prefill-regression (`-20.27%`) grounds**.
  - **`D4` (`5085` redundant `nanoattention v0.3.92` loop-sidecar/layer-ablation tracks; `5119` cloud RL runs; `5117` live online rubric mutation during active `E24` AutoPilot):** Declined on **supersession by `P4`/`SPEC-DSPINE2-LITE-TRIGGER-1`, local/Colab policy, and active `E24` AutoPilot stability grounds**.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261230-01 | intake-5074, intake-5075, intake-5135 | [inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`) | P1 / KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1 |
| RI-261230-02 | intake-5087, intake-5133, intake-5134 | [inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material) | P1 / HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1 |
| RI-261230-03 | intake-5082 | [inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`) | P2 / CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1 |
| RI-261230-04 | intake-5076, intake-5137 | [inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T) | P3 / KV-TUNDRA-EXACT-TAIL-Q4Q8-1 |
| RI-261230-05 | intake-5077, intake-5078, intake-5079, intake-5138 | [inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`) | P3 / SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 |
| RI-261230-06 | intake-5102 | [inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched) | P4 / SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1 |
| RI-261230-07 | intake-5101, intake-5103 | [inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier | P4 / SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1 |
| RI-261230-08 | intake-5097, intake-5098, intake-5099, intake-5100 | [inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`) | P5 / KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1 |
| RI-261230-09 | intake-5130 | [non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared | P5 / KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1 |
| RI-261230-10 | intake-5104, intake-5136 | [non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible | P6 / KV-BRACE-CONFORMAL-KEEP-SELECTOR-1 |
| RI-261230-11 | intake-5139, intake-5080, intake-5081 | [non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`) | P7 / KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1 |
| RI-261230-12 | intake-5110, intake-5111, intake-5141 | [non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`) | P8 / UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1 |
| RI-261230-13 | intake-5107, intake-5108, intake-5109, intake-5140 | [inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003` | P8 / MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1 |
| RI-261230-14 | intake-5105, intake-5142, intake-5093, intake-5094 | [non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`) | P9 / MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1 |
| RI-261230-15b | intake-5093, intake-5094 | [inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics | P9 / MEM-WEAVE-8B-RELATIONAL-REPLAY-1 |
| RI-261230-15 | intake-5095, intake-5112, intake-5113, intake-5114 | [non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training) | P9 / MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1 |
| RI-261230-16 | intake-5106 | [non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision) | P10 / ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1 |
| RI-261230-17 | intake-5096, intake-5123, intake-5129 | [non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper` | P10 / GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1 |
| RI-261230-18 | intake-5083, intake-5084, intake-5086, intake-5088, intake-5092, intake-5116, intake-5145, intake-5146 | [non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored) | P11 / AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1 |
| RI-261230-19 | intake-5089, intake-5091 | [non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses | P11 / AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1 |
| RI-261230-20 | intake-5117, intake-5127 | [non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting | P12 / AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1 |
| RI-261230-21 | intake-5128 | [non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts | P13 / UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1 |
| RI-261230-22 | intake-5118, intake-5119, intake-5120, intake-5125, intake-5126, intake-5147 | [non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`) | P14 / S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1 |
| RI-261230-23 | intake-5115, intake-5121, intake-5122, intake-5123 | [inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`) | P15 / EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1 |
| RI-261230-34 | intake-5101 | [inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories | P16 / COLAB-DF2-RELAYSPEC-AUF-MAPS-1 |
| RI-261230-35 | intake-5113, intake-5114 | [inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem` | P16 / COLAB-MEMSP-QWEN3-4B-REPLICATE-1 |
| RI-261230-36 | intake-5103 | [inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier | P16 / COLAB-FLASHLIGHT-QSD-ROTATION-1 |
| RI-261230-37 | intake-5126 | [inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions | P16 / COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1 |
| RI-261230-38 | intake-5124 | [inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection | P16 / COLAB-ARC-FFN-ROUTING-PROBE-1 |
| RI-261230-39 | intake-5121, intake-5122 | [inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant | P16 / COLAB-GEOM-DECOMP-LATENT-SFT-1 |
| RI-261230-24 | intake-5110 | Hold ONLY legitimately blocked TinyASR domain QAT trigger (intake-5110) in M1 until T12 establishes baseline WER/RTF and identifies a target speech error slice (all 6 unblocked Colab S4 pilots promoted to P16 per operator 2026-12-30 directive). | M1 |
| RI-261230-25 | intake-5076, intake-5077, intake-5079, intake-5083, intake-5085, intake-5090, intake-5137, intake-5138, intake-5139 | Monitor conditional kernel/serving follow-ups in M2: KRN-LES-RESIDENT-FIRST-HYBRID-MOE-1 (gated on T11 >=75% lookahead hit rate), TUNDRA-KVARN-WAVE64-1 (gated on T4 exact-tail KLD), nanoattention v0.3.92 dispatch/ragged-K/compaction microprobes, C2A 2-MI210 comm overlap, Tundra cvec/watchdog reviews, and COLAB-B-COMPILE-CACHE-1. | M2 |
| RI-261230-26 | intake-5095, intake-5107, intake-5108, intake-5111, intake-5131, intake-5132 | Monitor conditional routing/speech/memory integrations in M3: pplx-decider-flash-v1.3 offline routing arm (token-gated HF access; live MOBIUS v5 BF16 stays incumbent), UFH-TINYASR-ANDROID-STREAM-1 (gated on T12 WER/RTF), UFH-DUPLEX-OMNI-FRONTEND-AB-1 & VL-MINICPMV47 (gated on T13 MI210 smoke), and MEM-REFLECT-DECISION-ARBITER-SHADOW-1 (gated on T14/T15). | M3 |
| RI-261230-27 | intake-5122, intake-5125, intake-5147 | Monitor reproducibility & future-pilot prerequisites in M4: GD-A5/A6 flag/revision normalization (5122), Tinker Cookbook recipe-level StableReinforce math disclosure (5147), and folding 1/8-steps continual-LoRA budget ablation (5125) into the next sequential LoRA RL pilot. | M4 |
| RI-261230-28 | intake-3229, intake-4562, intake-4981, intake-4997, intake-4613, intake-3825, intake-2988 | Record all 7 exact KB re-encounters (5 Wave-0 + 2 Wave-1) in K1 without minting duplicate intake IDs. | K1 |
| RI-261230-29 | intake-5088..5092, intake-5102, intake-5123, intake-5128, intake-5129 | Record custody manifest in K2: 28 ColabFold extras retained in extras/colabfold/, 3 transient arXiv-429 Wave-1 companions deferred, BIFOCAL 15-page pdf_fallback, intake-5123 verified narrow-partial waiver (parser fixed in T17), and 2 inline External Content Quarantine sources. | K2 |
| RI-261230-30 | intake-5080, intake-5081 | Keep MITNC-1.0 ('MIT + No Claude', alesha-pro/llm.asm 5080/5081) strictly Codex-isolated with zero Claude exposure and zero verbatim code/ASM copy into public MIT/Apache repos (note: CC-BY-NC-4.0 weave-8b-v0.1 5093/5094 and BEER-WARE colabfold-* are CLEARED for our non-commercial personal research lab per operator ruling 2026-12-30). | decline: mitnc-1.0 is an explicit 'no claude' clause (not non-commercial); clean-room behavioral specs isolated in p7 while cc-by-nc-4.0 weave-8b is promoted to p9 |
| RI-261230-31 | intake-5076..5079, intake-5087, intake-5107, intake-5108, intake-5119 | Decline direct dependency on foreign-ISA/closed-platform artifacts: sglang #58747 FP8 gfx950 MI355X Triton kernel (MI210 gfx90a has no native FP8 MFMA), Tundra Windows CUDA sm_86 binaries (5076..5079), CUDA/vLLM-only MiniCPM-o server stack (using MIT llama.cpp-omni in P8 instead), and hosted server-side Tinker StableReinforce service (5119). | decline: non-transferable foreign target isa (gfx950 fp8 / cuda sm_86) or hosted closed service; portable algorithms extracted into p1/p3/p8/p14 |
| RI-261230-32 | intake-5076, intake-5112, intake-5131, intake-5132, intake-5137 | Decline adopting closed Supermemory Learner-1 model weights (5112), decline treating pplx-decider-flash-v1.{2,3} model cards as PreCogKV sender documentation (cards contain zero KV-splice specs), and decline blind full-codec KVarN KV replacement ahead of plain Q4_0/Q8_0 exact-tail isolation (prior Tundra KV A/B showed no gain and KVarN4 regressed prefill -20.27%). | decline: closed model weights, unsubstantiated card-to-sender attribution, and unisolated codec regression risk; portable principles extracted into p3/p5/p9 |
| RI-261230-33 | intake-5085, intake-5117, intake-5119 | Decline redundant nanoattention v0.3.92 loop-sidecar/layer-ablation tracks superseded by P4 & SPEC-DSPINE2-LITE-TRIGGER-1, decline hosted cloud RL runs outside local/Colab allowance, and decline online live rubric mutation during active E24 AutoPilot trials (AutoClimb strictly offline behind frozen actor in P12). | decline: superseded by live p4/spec-dspine2 track, local-only serving policy, and active e24 autopilot stability boundary |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing Scope (`72` fresh deep-dived entries `intake-5074`..`5142`, `5145`..`5147` + `7` exact KB re-encounters `K1` + `30` tasks `P1`–`P15` + `M1`–`M4`/`K1`–`K2`/`D1`–`D4`):** Confirm filing all `72` entries into `research/intake_index/part-5001-5500.yaml`, archiving `31` Stage-2 dives + `stage3-plan.md`, generating wiki digests, compiling `30` fresh `epyc.brief.v1` sidecars, refreshing `:8100`, and coordinating immediate `S0` fanout dispatch of the **`13` pure-CPU `[non-inference]`** tasks.
2. **Colab S4 Budget (`0.00 CU` Default vs Optional Opt-In):** Default plan keeps **`0.00 CU`** immediate Colab spend, gating all Colab training (`RelaySpec AUF <=1 G4-h`, `MemSP Qwen3-4B`, `FLASHLight QSD`, `TILDA n=64` replay, `RA-FFN`, `GD-A4`) behind zero-CU local screens in `M1` (while `P14` lands all RL stability/collapse gates first). Confirm keeping `0.00 CU` default (recommended) or specify any `M1` pilot you want pre-authorized now.
3. **Strict Clean-Room License Firewalls (`D1`):** Confirm zero code/ASM/test reuse from `MITNC-1.0` (`alesha-pro/llm.asm` `5080`/`5081`, 100% Codex-isolated), zero production weight adoption from `CC-BY-NC-4.0` (`weave-8b-v0.1` `5093`/`5094`), and clean-room-only specs from `BEER-WARE`/unlicensed repos.

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Accelerate MI210 gfx90a speculative-verify microbatches (ne11 in [2,16]), batch-1 Q4_K/IQ4_NL/MXFP4 decode, and DFlash2 sliding-window verify attention.",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml/src/ggml-cuda/{mmq.cu,mmvq.cu,fattn*}) & intake-5074/5075/5087/5133/5134/5135",
      "gap": "Live v14.2.3@380a549f0 has zero mmq-few kernel, still executes generic runtime-K loop overhead in small_k MMVQ outside Q8_0 four-row, and distributes gv_fattn splits across full KV prefix rather than min(P, W) sliding-window tail.",
      "operational_change": "Cherry-pick MIT upstream #33411 mmq-few + #36163/#34982 single-iter small_k behind env gates preserving tuned mmq-q8-skinny/mmvq CDNA2 routes, and make gv_fattn split sizing window-aware with 64 KiB LDS audit on DFlash2 draft tiles.",
      "benefit_direction": "Higher MI210 speculative-verify and decode tok/s on Q8_0/Q4_K_M/IQ4_XS/MXFP4 with bit-exact/KLD<=0.001 parity.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Experimental MI210 gfx90a branch + ABBA timing + KLD<=0.001 gate; sealed /mnt/raid0/llm/kernels/production untouched; 0.00 CU Colab.",
      "closure_basis": "Closes via KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1 and HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1."
    },
    "P2": {
      "project_objective": "Cut CPU memory-bandwidth traffic during MTP/DFlash2 linear-chain verification and long-prompt prefill on hybrid GDN models (Qwen4-35B-A3B, Qwen3.8-Flash-Next).",
      "implementation_ref": "llama.cpp ggml/src/ggml-cpu/ops.cpp:22848-24227 (colshard/chunk/rowtile AVX-512 GDN) & intake-5082 (Apache-2.0)",
      "gap": "Existing Zen 5 AVX-512 GDN kernels stream the [D,D] state per single verify token and have not swept L1d/L2-resident CHUNK_SIZE=32 vs 64 with Dv-split NV=1/2/4.",
      "operational_change": "Port Apache-2.0 sglang #62804 (138122f) 2-step register-fused WY chain (delta_rule_chain_wy2) reading [D,D] state once per two verify steps and run L1d/L2 chunk/Dv-split sweep strictly ABBA against existing AVX-512 GDN paths.",
      "benefit_direction": "Lower Cool-48T GDN MTP verify ms/step and long-prompt TTFT with max_abs parity vs existing AVX-512 reference.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Experimental CPU-only build on Cool-48T Nodes 2+3 (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.",
      "closure_basis": "Closes via CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1."
    },
    "P3": {
      "project_objective": "Test whether rolling exact KV recency reduces Q4_0/Q8_0 KLD without codec regressions, and whether fixed-shape PASTree-16 + fixed-order RMSNorm improves Qwen4 DFlash2 throughput and verification determinism.",
      "implementation_ref": "llama.cpp v14.2.3 KV & DFlash2 verify paths; intake-5076/5077/5078/5079/5137/5138 (MIT)",
      "gap": "Prior V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 found no Tundra KV gain and Dec-25 INF-50 dropped tree-policy overhead, yet recency-tail KLD isolation on plain Q4_0/Q8_0 and zero-retrain 16-node fixed-shape PASTree-16 (~0.87 MiB) remain untested on MI210/Zen 5.",
      "operational_change": "Isolate rolling FP16 tail (128/512/1024 tokens) on plain Q4_0/Q8_0 KV BEFORE considering full KVarN; prototype fixed-shape 16-node PASTree-16 + fixed-order F32 RMSNorm/residual invariance checks + packed Q4_K embedding gather audit.",
      "benefit_direction": "Quantified KLD vs tok/s frontier on exact-tail KV and verifiable deterministic DFlash2 speedup or clean DROP receipt.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental MI210 + Cool-48T A/B gated on KLD<=0.01 and exact serial-vs-grouped parity; 0.00 CU Colab.",
      "closure_basis": "Closes via KV-TUNDRA-EXACT-TAIL-Q4Q8-1 and SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1."
    },
    "P4": {
      "project_objective": "Resolve the triggered Qwen4-35B-A3B 36.26% long-lag DFlash2 acceptance cliff (SPEC-DSPINE2-LITE-TRIGGER-1) and screen zero-CU drafter alignment/precision levers.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (SPEC-DSPINE2-LITE-TRIGGER-1), EIR df2_model.py / p5_qwen4_dflash2_specfit_audit.py; intake-5101/5102/5103",
      "gap": "Qwen4 DFlash2 uses a 2,048-token sliding window causing sharp acceptance collapse on long-range copies; drafter tap drift under target quantization/tuning and per-position A_k suffix decay under Q8_0 vs Q4_K_M are unmeasured.",
      "operational_change": "Prototype BIFOCAL (2,048 near ring + <=496 far slots read from target QSA K/V at refresh stride s=4) + log draft KV init budget at 32K/64K/128K; run Cool-48T closed-form RelaySpec ridge maps W_i + FLASHLight paired A_k suffix-decay diagnostic.",
      "benefit_direction": "Recovers long-context Qwen4 speculative acceptance without drafter retraining and gates any future Colab CU spend on empirical CPU evidence.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Zero Colab CU (0.00 CU); offline PyTorch/Cool-48T + experimental MI210 port; Colab AUF/QSD pilots held in M1.",
      "closure_basis": "Closes via SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1 and SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1."
    },
    "P5": {
      "project_objective": "Test concrete Apache-2.0 cross-model latent KV mapping ('Plato's Key' track) directly on frozen Qwen4-35B-A3B and Qwen3.8-Flash-Next, and harden .kvpc/state_seq restore integrity.",
      "implementation_ref": "llama.cpp@a73b55a85 (KRN-KVPC-DISK-SPILL-CAP-1) & llama_state_seq_set_data_ext; intake-5097/5098/5099/5100/5130/5131/5132 (Apache-2.0)",
      "gap": "Daniele's Plato's Key escalation track lacked pre-trained Apache-2.0 mappers for our exact served models; PreCogKV ships NativeMapperV3-8L (328.1 MiB, Qwen4-35B-A3B) and NativeMapperV3-6L (316.7 MB, Qwen3.8-Flash-Next), while state_seq/.kvpc lacks truncated/symlink/FIFO/mismatch atomicity tests.",
      "operational_change": "Run zero-training hardware prefill-ratio preflight (4B sender + mapper vs native receiver on MI210/Cool-48T) gating default-off /internal/swat injection + 120-Q doc-only replay; immediately port TensorFold #12032 negative-path .kvpc/state_seq unit tests.",
      "benefit_direction": "Empirical GO/NO-GO on latent KV prefill teleportation on our exact models plus atomic corruption-proof .kvpc state restore.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Negative-path .kvpc tests are pure-CPU [non-inference]; PreCogKV preflight is local MI210/Cool-48T (0.00 CU Colab; note pplx-decider-flash-v1.{2,3} access is token-gated).",
      "closure_basis": "Closes via KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1 and KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1."
    },
    "P6": {
      "project_objective": "Replace static per-role GateSight keep ratios with risk-controlled per-request budget selection covering open Qwen4 keep=0.5 and Qwen3.8 keep=0.3 frontiers.",
      "implementation_ref": "epyc-orchestrator serving_gate Clopper-Pearson helper & EIR GateSight Qwen4/Qwen3.8 long-context logs; intake-5104/5136 (CC-BY-4.0 / MIT)",
      "gap": "Static GateSight keep ratios fail unevenly across hard needle/code vs easy retrieval prompts (Qwen4 keep=0.5 dropped at 44/60) with no finite-sample tail-loss certificate.",
      "operational_change": "Build offline BRACE-KV per-request keep selector over {0.3, 0.4, 0.5, 0.6, 0.75, 1.0} using 15 cheap prompt features, stable B* labeling (tol max(1, 2%)), logistic release scores, and Bonferroni Clopper-Pearson joint (UA<=alpha, P[L>10]<=beta) certification with FullKV fallback.",
      "benefit_direction": "Adaptive KV savings on easy prompts with certified low-risk FullKV fallback on fragile prompts.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Pure-CPU offline sweep over existing receipts/logs [non-inference]; 0.00 CU Colab.",
      "closure_basis": "Closes via KV-BRACE-CONFORMAL-KEEP-SELECTOR-1."
    },
    "P7": {
      "project_objective": "Quantify cross-layer router predictability on DS41F-1214 and clean-room hybrid prefill/CPU-row-reuse crossover points before touching hybrid MoE dispatch code.",
      "implementation_ref": "epyc-inference-research layer_us replay & DS41F-1214 CPU router; intake-5139 (MIT OpenBMB LES) + strictly clean-room behavioral specs from intake-5080/5081",
      "gap": "Hybrid MoE expert prefetch and prefill CPU/GPU split decisions lack offline DS41F cross-layer top-k lookahead hit rates and explicit activation-gather/row-reuse crossover accounting.",
      "operational_change": "Log 200-prompt CPU-only DS41F router trace to score MIT LES cross-layer lookahead hit rate (layer L hidden -> layer L+1 router) alongside an independently authored clean-room layer_us prefill-split & direct-unpack vs decode-once row-reuse crossover analysis (ZERO code/ASM/test reuse from MITNC-1.0 llm.asm).",
      "benefit_direction": "Decisive quantitative trigger (>=75% lookahead hit rate) before building resident-first async H2D hybrid MoE scheduling (M2).",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Pure-CPU offline trace & replay [non-inference]; strict MITNC-1.0 zero-code-reuse firewall; 0.00 CU Colab.",
      "closure_basis": "Closes via KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1."
    },
    "P8": {
      "project_objective": "Add declarative interruption/barge-in policies to AndroidCuaDuplexController, benchmark Apache-2.0 TinyASR against live Whisper :9000, and smoke-test native GGUF MiniCPM-o 5.5 on MI210.",
      "implementation_ref": "epyc-orchestrator src/cua/{android_cua_duplex.py,qwendive_duplex_gateway.py}, live :9000/:9002 speech-v2; intake-5107/5108/5109/5110/5111/5140/5141 (Apache-2.0 / MIT)",
      "gap": "AndroidCuaDuplexController hardcodes barge-in handling without session-level DuFlex rule profiles; local Whisper :9000 lacks a lightweight CPU/on-device TinyASR comparator; end-to-end GGUF omni duplex latency on gfx90a vs cascaded STT->LLM->TTS is unmeasured.",
      "operational_change": "Wire DuFlex session interrupt profiles into AndroidCuaDuplexController + add offline TinyASR C-API Transcriber comparator on frozen WAV anchors; run bounded MI210/Zen 5 smoke of MIT tc-mb/llama.cpp-omni loading Apache-2.0 MiniCPM-o-5_5 GGUF.",
      "benefit_direction": "Clean user-configurable voice/CUA interruption semantics, fast CPU STT benchmark receipt, and real MI210 omni duplex viability data.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "DuFlex + TinyASR CPU comparator is pure-CPU [non-inference]; MiniCPM-o smoke is bounded MI210/CPU [inference]; 0.00 CU Colab.",
      "closure_basis": "Closes via UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1 and MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1."
    },
    "P9": {
      "project_objective": "Eliminate lost-list / stale-single memory overwrites, guard tool actions on disputed facts, and upgrade MemRL offline evaluation with corruption gates and debiased MemSP d(q) probes.",
      "implementation_ref": "epyc-orchestrator orchestration/repl_memory/{memory_operations.py,memory_actions.py,memory_record.py,distillation/memory_probes.py} & src/typed_decisions/memory_write_record.py; intake-5095/5105/5112/5113/5114/5142 (+ clean-room contract 5093/5094)",
      "gap": "Live ScopedSlotLineageStore implicitly treats all keys as single-valued with _norm-only alias checks, lacks a pre-tool disputed-fact guard, has no paraphrase-restatement dedup harness for DS41F/Qwen4, and lacks corruption/d(q) probe verifiers.",
      "operational_change": "Add optional declared slot cardinality registry (single|multi) + ProvGauge write-adoption & check_before_act rollback guard + Vayl Table 5/6 replay + ID-preserving conflict review records; add shadow EXTEND/DERIVE/forget_after ops, Learner-1 corruption gate, N=30 paraphrase dedup, Apache-2.0 MemSP Eq.-6 d(q) recall-probe verifier, and CC-BY-NC-4.0 Weave-8B relational set-to-graph offline replay (non-commercial research lab cleared).",
      "benefit_direction": "Zero lost-list regressions on multi-valued slots, safer tool execution on disputed state, empirically tested Weave-8B relational memory adjudication, and statistically sharper memory A/B evaluation.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "T14/T15 are 100% pure-CPU [non-inference] in EO; MEM-WEAVE-8B-RELATIONAL-REPLAY-1 runs on Colab S4 or local MI210 under CC-BY-NC-4.0 non-commercial lab clearance.",
      "closure_basis": "Closes via MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1, MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1, and MEM-WEAVE-8B-RELATIONAL-REPLAY-1."
    },
    "P10": {
      "project_objective": "Cut delegation/CUA handoff token bloat, prevent unverified SkillBank regressions, enforce immutable Git-backed operator rulings, and fix html_sidecar wrapper false positives.",
      "implementation_ref": "epyc-orchestrator src/routing/delegation_handoff_fidelity.py, orchestration/repl_memory/skill_evolution.py; epyc-root scripts/vidya/html_sidecar.py & task_lint.py; intake-5096/5106/5123/5129",
      "gap": "Delegation/CUA episodes pass verbose raw transcripts rather than typed per-subtask records; SkillBank updates lack replace-only-if-validated rollback; [operator-decision] resolutions lack commit-hash integrity verification; html_sidecar flags static GitHub Pages sites with JS figure fallbacks as challenge_wrapper.",
      "operational_change": "Wire Obs2Act typed per-subtask handoff records + replace-only-if-validated SkillBank promotion gate in EO; add MIT gbasin/rulings verbatim Git ledger + task_lint integrity check + cheapest-falsifier rubric + html_sidecar challenge_wrapper fix in epyc-root.",
      "benefit_direction": "Lower delegation token overhead, regression-proof SkillBank evolution, tamper-evident operator rulings, and zero false-positive intake waivers.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] across EO and epyc-root; 0.00 CU Colab.",
      "closure_basis": "Closes via ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1 and GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1."
    },
    "P11": {
      "project_objective": "Close silent benchmark leakage, scorer drift, resident-state carryover, and boundary-shape gaps in AutoKernel/Assay receipts.",
      "implementation_ref": "epyc-inference-research scripts/benchmark/{autokernel_aa_campaign.py,run_autokernel_oracle_integrity.py} & AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1; intake-5083/5084/5086/5088..5092/5116/5145/5146",
      "gap": "Current receipts do not track build-freeze vs dev-pool exposure, exact requested-item/scorer/binary lineage, first-attempt vs eventual-pass separation, Noether proof-custody hashes, ordered A-B-A failed-middle-job resident replay, or OptBench-v5h/opt-028 tail-sensitivity boundary fixtures.",
      "operational_change": "Extend Assay/AutoKernel receipts with build-freeze/pool-exposure, scorer/item lineage, target-clustered failure-inclusive success share, first-attempt vs eventual-pass columns, Noether proof-custody trust ledger, tail/prime/causal-mask/rotary fixtures, A-B-A resident replay contract, and typed forum lifecycle/ambiguous-send replay.",
      "benefit_direction": "Tamper-proof kernel promotion evidence that eliminates overfit-to-pool and resident-cache illusions.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] harness/receipt/fixture upgrades (strictly Codex-only clean-room patterns; ZERO verbatim copy from BEER-WARE/unlicensed repos); 0.00 CU Colab.",
      "closure_basis": "Closes via AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1 and AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1."
    },
    "P12": {
      "project_objective": "Improve AutoPilot/GEPA and Linux CUA judging fidelity offline via contrastive rubric evolution and measure true search-cost + second-backbone transfer in RSI-Galaxy.",
      "implementation_ref": "epyc-orchestrator scripts/autopilot/{species/gepa_optimizer.py,eval_tower_rubric.py,rhe_rubric_gate.py} & HarnessRegistry; intake-5117/5127",
      "gap": "GEPA Omni lacks versioned variance-ranked contrastive rubric updates validated against length/position/claim-without-test perturbations under a frozen actor, and RSI-Galaxy local HarnessRegistry lacks trace-driven module-revision + second-backbone transfer cost accounting.",
      "operational_change": "Add offline AutoClimb contrastive rubric candidate loop + held-out cross-family/adversarial judge gate (connecting accepted rubrics to Linux CUA replay) and extend RSI-Galaxy local evaluation with trace-driven revisions, private scalar grading, and frozen second-backbone transfer accounting.",
      "benefit_direction": "Higher judge-to-verifier alignment without live trial contamination and honest search-cost accounting for harness evolution.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] offline harness/replay in EO; frozen actor snapshot (no live rubric mutation during active E24 AutoPilot trials); 0.00 CU Colab.",
      "closure_basis": "Closes via AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1."
    },
    "P13": {
      "project_objective": "Unlock live branching-rollout verification for open DM-REPLAY-GAP-BRANCHING-EVAL-1 and decouple Linux CUA task environments from agent harness versions.",
      "implementation_ref": "epyc-orchestrator src/cua/linux_sandbox_harness.py, src/repl_environment/exec_sandbox.py, handoffs/active/routing-program.md (DM-REPLAY-GAP-BRANCHING-EVAL-1); intake-5128",
      "gap": "Branching replay evaluation lacks real checkpoint/restore/fork sandbox primitives, and CUA containers couple task environments with harness code (O(M*N) rebuilds).",
      "operational_change": "Attach deterministic filesystem/process snapshot-restore-fork to linux_sandbox_harness / exec_sandbox reusing BranchCaptureRecord, and support independently pinned task-env + harness image layers (M+N composition) with read-only dataset mounts.",
      "benefit_direction": "Accurate closed-loop post-fork rollout verification and fast orthogonal iteration on CUA harnesses vs benchmark environments.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] sandbox/manifest engineering in EO; clean-room architecture (intake-5128 under External Content Quarantine); 0.00 CU Colab.",
      "closure_basis": "Closes via UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1."
    },
    "P14": {
      "project_objective": "Prevent rare-success deletion, knowledge collapse, sampler-learner drift, and pass@1-vs-pass@64 shrinkage BEFORE launching any future Colab S4 RL or ES LoRA run.",
      "implementation_ref": "epyc-inference-research Colab GRPO/TILDA/CDOPD ES v3 trainer & audit scripts; intake-5118/5119/5120/5125/5126/5147 (CC-BY-4.0 / Apache-2.0)",
      "gap": "Current S4 GRPO/ES trainers lack sign-aware TAM/M importance-ratio capping + deletion ledgers, sampler-learner KL + sequence provenance hashes, proper-scoring reference-mixed rewards, large-k pass@64 RLVR coverage-boundary checks, closed-book 5-bin tail audits, and ES sigma-band/variance freeze guards.",
      "operational_change": "Land all six zero-CU trainer/audit controls cleanly in EIR (TAM/M loss + deletion ledger, k1/k3 sampler-learner KL + provenance hash, reference-mixed log-score reward, pass@{1,4,16,64} coverage gate, PopQA/EntityQuestions 5-bin tail audit + sharpening beta, and CDOPD ES 3-point sigma screen + CPU LoRA neighborhood perturbation probe).",
      "benefit_direction": "Prevents wasted Colab CU on knowledge-collapsing or pass@64-shrinking RL runs and exposes exact diagnostics on saved DM-LoRA v6.1 / TILDA checkpoints.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "100% pure-CPU [non-inference] code + offline audit tooling (0.00 CU Colab; GPU TILDA n=64 replay held in M1).",
      "closure_basis": "Closes via S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1."
    },
    "P15": {
      "project_objective": "Evaluate Apache-2.0 SelfForge-12B-Dense Gen-8.2 coding LoRA against our live coding workers and run a zero-CU CPU reference diagnostic for latent geometric decomposition.",
      "implementation_ref": "live :8070/:8083 coding anchors & PreCogKV/ESC latent logs; intake-5115/5121/5122/5123",
      "gap": "SelfForge-12B-Dense claims strong local 16 GB coding/GPU-opt gains via attention LoRA but base-model terms/export provenance and local patch-and-test transfer vs Qwen4/Qwen3.8 are unverified; Geometric Decomposition principal/orthogonal metrics have not been measured on our latent/PreCogKV traces.",
      "operational_change": "Pin Gemma base license/hashes + Gen-8.2 adapter conformance and run an isolated patch-and-test comparison vs incumbent coding workers on frozen prompts; build a tiny CPU reference computing centered principal mass, spectral gap, residual entropy, and orthogonal displacement across ESC/PreCogKV traces.",
      "benefit_direction": "Empirical GO/NO-GO on 12B coding specialist LoRA and zero-CU diagnostic gating any future GD-A4 latent training (M1).",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Local MI210/CPU bounded screen [inference]; 0.00 CU Colab; strict license check on Gemma base terms before use.",
      "closure_basis": "Closes via EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1."
    },
    "P16": {
      "project_objective": "Aggressively utilize Google AI Ultra 20x Colab S4 CU allowance on all 6 unblocked training, alignment, and diagnostic GPU pilots authorized by operator Stage-3 ruling (2026-12-30).",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "gap": "All 6 GPU pilots have pinned open repos/models/checkpoints ready to run immediately without waiting on local CPU gates; holding unblocked Colab work wastes monthly CU allowance.",
      "operational_change": "Dispatch all 6 unblocked Colab S4 GPU tasks immediately in parallel/queued waves: RelaySpec AUF maps (<=1 G4-h), MemSP Qwen3-4B replicate on LoCoMo-973, FLASHLight Cayley QSD rotation, TILDA Qwen3-4B n=64 RLVR pass@64 boundary replay, RA-FFN attention-routing linear probe, and Geometric Decomposition L_GD latent SFT ablation.",
      "benefit_direction": "Rapid empirical GO/DROP verdicts across drafter alignment, unsupervised memory self-play, RLVR coverage boundaries, FFN routing blindspots, and latent geometric decomposition.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Off-host Colab S4 GPU execution only (zero local MI210 / EPYC 48-95 contention); each pilot reports exact CU spend and held-out verification receipts.",
      "closure_basis": "Closes via COLAB-DF2-RELAYSPEC-AUF-MAPS-1, COLAB-MEMSP-QWEN3-4B-REPLICATE-1, COLAB-FLASHLIGHT-QSD-ROTATION-1, COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1, COLAB-ARC-FFN-ROUTING-PROBE-1, and COLAB-GEOM-DECOMP-LATENT-SFT-1."
    },
    "M1": {
      "project_objective": "Hold ONLY legitimately blocked Colab training (TinyASR domain QAT) until prerequisite baseline WER/RTF and target domain speech corpus exist.",
      "implementation_ref": "intake-5110 (TelegramMessenger/TinyASR float32 checkpoint/QAT/export path)",
      "gap": "All 6 unblocked Colab pilots were promoted into P16 per operator 2026-12-30 directive; only TinyASR domain QAT remains legitimately blocked on T12 baseline WER/RTF comparator and target speech dataset.",
      "operational_change": "Promote TinyASR QAT to an active S4 checkbox only if T12 (UFH-TINYASR-PROFILES-AND-TINYASR-CPU-1) clears baseline WER/RTF and identifies a concrete domain error slice.",
      "benefit_direction": "Zero idle unblocked Colab work while avoiding blind QAT without a baseline or dataset.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Blocked strictly on T12 comparator receipt + domain dataset; 0.00 CU until unblocked.",
      "closure_basis": "Durable monitor M1."
    },
    "M2": {
      "project_objective": "Avoid speculative kernel rewrites until P1/P3/P7/P11 quantitative gates justify deeper ports.",
      "implementation_ref": "intake-5076/5077/5079/5137/5138 (KVarN wave64, cvec isolation, seq_cst watchdog, mixed-quant BF16), intake-5083 (2-MI210 comm overlap), intake-5085 (nanoattention v0.3.92 dispatch/ragged-K/compaction), intake-5090 (compile cache), intake-5139 (LES resident-first hybrid MoE)",
      "gap": "Full KVarN codec regressed prefill -20.27% on CUDA, LES resident-first async H2D needs >=75% lookahead hit rate first, and 2-MI210 comm overlap applies only once layer-split serving is active.",
      "operational_change": "Track exact quantitative triggers for KRN-LES-RESIDENT-FIRST-HYBRID-MOE-1, TUNDRA-KVARN-WAVE64-1, NANO392 microprobes, C2A 2-MI210 overlap, Tundra cvec/watchdog reviews, and COLAB-B-COMPILE-CACHE-1.",
      "benefit_direction": "Keeps llama.cpp patch surface disciplined and aligned with measured bottlenecks.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Monitor-only; zero active kernel work until parent P1/P3/P7 gates return GO.",
      "closure_basis": "Durable monitor M2."
    },
    "M3": {
      "project_objective": "Sequence downstream integrations cleanly behind P5/P8/P9 local proof points and token-gated HF access.",
      "implementation_ref": "intake-5095 (hs-decide reflect arbiter), intake-5107/5108 (UFH MiniCPM-o FcDuplex A/B & MiniCPM-V 4.7 projector), intake-5111 (TinyASR Android stream), intake-5131/5132 (pplx-decider-flash-v1.3 gated classifier)",
      "gap": "Live MOBIUS v5 BF16 just beat ARC on 2,354-prompt gate (EIR@41a9c9ab6); pplx-decider-flash requires gated HF token; Android TinyASR & UFH MiniCPM-o A/B depend on CPU/MI210 smoke results.",
      "operational_change": "Hold UFH-TINYASR-ANDROID-STREAM-1 behind T12 WER/RTF gate, UFH-DUPLEX-OMNI-FRONTEND-AB-1 & VL-MINICPMV47 behind T13 MI210 smoke, MEM-REFLECT-DECISION-ARBITER-SHADOW-1 behind T14/T15, and pplx-decider-flash offline routing arm behind gated HF approval.",
      "benefit_direction": "Prevents premature Android/UFH/routing churn.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; activates automatically on parent packet GO receipt.",
      "closure_basis": "Durable monitor M3."
    },
    "M4": {
      "project_objective": "Preserve exact reproducibility prerequisites and future sequential-LoRA ablations without spinning standalone tasks.",
      "implementation_ref": "intake-5122 (GD-A5/A6 repo revision, triple-hyphen seed flag & DeepSpeed path), intake-5125 (1/8 optimizer-step arm in next sequential LoRA RL pilot), intake-5147 (Tinker Cookbook recipe-level StableReinforce math)",
      "gap": "GD README uses non-parser triple-hyphen flags and unpinned result JSONs; Tinker README lists recipes without server-side StableReinforce update equations.",
      "operational_change": "Keep GD-A5/A6 normalization as mandatory pre-run checklist if GD-A4 ever triggers, fold 1/8-steps ablation into next sequential LoRA pilot, and watch Tinker Cookbook for open StableReinforce math release.",
      "benefit_direction": "Zero wasted engineering cycles while locking in clean experimental hygiene.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Monitor-only; zero compute.",
      "closure_basis": "Durable monitor M4."
    },
    "K1": {
      "project_objective": "Preserve strict KB deduplication across Wave 0 and Wave 1 while recording today's batch re-encounters cleanly.",
      "implementation_ref": "intake-3229 (justrach/nanoattention), intake-4562 (datadoghq/bitsevolve), intake-4981 (sokrypton/colabfold-cuda), intake-4997 (arXiv:2612.41368 RSI-Galaxy), intake-4613 (arXiv:2612.36051), intake-3825 (arXiv:2612.14420 HiDraft), intake-2988 (arXiv:2611.34776 DFly2)",
      "gap": "Batch input and Wave-1 companion citations re-encountered 7 already-indexed KB items (5 Wave-0 + 2 Wave-1).",
      "operational_change": "Record re-encounter pointers in Stage-4 progress/digest logs without minting duplicate intake IDs (delta releases like nanoattention v0.3.92 -> intake-5085 and ColabFold sub-repos -> intake-5088..5092 received fresh version-bound IDs).",
      "benefit_direction": "Keeps research/intake_index/ canonical and collision-free.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K1."
    },
    "K2": {
      "project_objective": "Maintain full custody transparency for bundled extras, transient upstream rate limits, PDF fallback, verified waiver, and External Content Quarantine inlines.",
      "implementation_ref": "extras/colabfold/ (28 files/issues bound to intake-5088..5092); dropped Wave-1 arXiv 429s (2611.19752, 2609.25054, 2607.01893); intake-5102 (BIFOCAL 15-page pdf_fallback); intake-5123 (waived PARTIAL_ASSIGNED_FULL); intake-5128/5129 (inline X distillations)",
      "gap": "28 auxiliary ColabFold links were read in full as supplemental evidence rather than inflating KB count; 3 Wave-1 arXiv companions hit transient HTTP 429; BIFOCAL had no arXiv HTML; intake-5123 tripped a challenge_wrapper false positive (remediated in T17); 2 inline sources carry stage1-unverified quarantine.",
      "operational_change": "Archive custody manifest alongside Stage-4 dive bundle and fix html_sidecar false positive in T17 so future static GitHub Pages sites close FULL cleanly.",
      "benefit_direction": "100% auditable provenance across all 90+2 batch inputs and 16 Wave-1 companions.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K2."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-5074, intake-5075, intake-5135",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml/src/ggml-cuda/{mmq.cu,mmvq.cu,fattn*}) & intake-5074/5075/5087/5133/5134/5135",
      "mechanism": "CDNA2 Few-Column MMQ, Small-K MMVQ & DFlash2 Window-Aware Split-KV",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5087, intake-5133, intake-5134",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml/src/ggml-cuda/{mmq.cu,mmvq.cu,fattn*}) & intake-5074/5075/5087/5133/5134/5135",
      "mechanism": "CDNA2 Few-Column MMQ, Small-K MMVQ & DFlash2 Window-Aware Split-KV",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5082",
      "implementation_ref": "llama.cpp ggml/src/ggml-cpu/ops.cpp:22848-24227 (colshard/chunk/rowtile AVX-512 GDN) & intake-5082 (Apache-2.0)",
      "mechanism": "Zen 5 AVX-512 Gated-DeltaNet 2-Step Register-Fused WY Chain & L2 Chunk Sweep",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-5076, intake-5137",
      "implementation_ref": "llama.cpp v14.2.3 KV & DFlash2 verify paths; intake-5076/5077/5078/5079/5137/5138 (MIT)",
      "mechanism": "Tundra Exact FP16 KV Tail Isolation, PASTree-16 & Fixed-Order Verification Invariance",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-04"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-5077, intake-5078, intake-5079, intake-5138",
      "implementation_ref": "llama.cpp v14.2.3 KV & DFlash2 verify paths; intake-5076/5077/5078/5079/5137/5138 (MIT)",
      "mechanism": "Tundra Exact FP16 KV Tail Isolation, PASTree-16 & Fixed-Order Verification Invariance",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-05"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-5102",
      "implementation_ref": "handoffs/active/speculative-decoding.md (SPEC-DSPINE2-LITE-TRIGGER-1), EIR df2_model.py / p5_qwen4_dflash2_specfit_audit.py; intake-5101/5102/5103",
      "mechanism": "Long-Context Speculative Drafting: BIFOCAL Near/Far KV Bridge, RelaySpec Closed-Form Maps & FLASHLight A_k",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-06"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-5101, intake-5103",
      "implementation_ref": "handoffs/active/speculative-decoding.md (SPEC-DSPINE2-LITE-TRIGGER-1), EIR df2_model.py / p5_qwen4_dflash2_specfit_audit.py; intake-5101/5102/5103",
      "mechanism": "Long-Context Speculative Drafting: BIFOCAL Near/Far KV Bridge, RelaySpec Closed-Form Maps & FLASHLight A_k",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-07"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-5097, intake-5098, intake-5099, intake-5100",
      "implementation_ref": "llama.cpp@a73b55a85 (KRN-KVPC-DISK-SPILL-CAP-1) & llama_state_seq_set_data_ext; intake-5097/5098/5099/5100/5130/5131/5132 (Apache-2.0)",
      "mechanism": "PreCogKV Latent KV Teleportation Preflight & .kvpc/state_seq Negative-Path Integrity",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-08"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-5130",
      "implementation_ref": "llama.cpp@a73b55a85 (KRN-KVPC-DISK-SPILL-CAP-1) & llama_state_seq_set_data_ext; intake-5097/5098/5099/5100/5130/5131/5132 (Apache-2.0)",
      "mechanism": "PreCogKV Latent KV Teleportation Preflight & .kvpc/state_seq Negative-Path Integrity",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-09"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-5104, intake-5136",
      "implementation_ref": "epyc-orchestrator serving_gate Clopper-Pearson helper & EIR GateSight Qwen4/Qwen3.8 long-context logs; intake-5104/5136 (CC-BY-4.0 / MIT)",
      "mechanism": "BRACE-KV Conformal Risk-Controlled Per-Request KV Budget Selection",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-10"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-5139, intake-5080, intake-5081",
      "implementation_ref": "epyc-inference-research layer_us replay & DS41F-1214 CPU router; intake-5139 (MIT OpenBMB LES) + strictly clean-room behavioral specs from intake-5080/5081",
      "mechanism": "OpenBMB LES Cross-Layer MoE Expert Lookahead & Clean-Room Prefill-Split Crossover",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-11"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-5110, intake-5111, intake-5141",
      "implementation_ref": "epyc-orchestrator src/cua/{android_cua_duplex.py,qwendive_duplex_gateway.py}, live :9000/:9002 speech-v2; intake-5107/5108/5109/5110/5111/5140/5141 (Apache-2.0 / MIT)",
      "mechanism": "Full-Duplex Speech/CUA: DuFlex Interrupt Profiles, TinyASR CPU Comparator & MiniCPM-o 5.5 MI210 Smoke",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-12"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-5107, intake-5108, intake-5109, intake-5140",
      "implementation_ref": "epyc-orchestrator src/cua/{android_cua_duplex.py,qwendive_duplex_gateway.py}, live :9000/:9002 speech-v2; intake-5107/5108/5109/5110/5111/5140/5141 (Apache-2.0 / MIT)",
      "mechanism": "Full-Duplex Speech/CUA: DuFlex Interrupt Profiles, TinyASR CPU Comparator & MiniCPM-o 5.5 MI210 Smoke",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-13"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5105, intake-5142, intake-5093, intake-5094",
      "implementation_ref": "epyc-orchestrator orchestration/repl_memory/{memory_operations.py,memory_actions.py,memory_record.py,distillation/memory_probes.py} & src/typed_decisions/memory_write_record.py; intake-5095/5105/5112/5113/5114/5142 (+ clean-room contract 5093/5094)",
      "mechanism": "Write-Time Memory Schema Reconciliation, check_before_act, Paraphrase Dedup & MemSP Probes",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-14"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5093, intake-5094",
      "implementation_ref": "epyc-orchestrator orchestration/repl_memory/{memory_operations.py,memory_actions.py,memory_record.py,distillation/memory_probes.py} & src/typed_decisions/memory_write_record.py; intake-5095/5105/5112/5113/5114/5142 (+ clean-room contract 5093/5094)",
      "mechanism": "Write-Time Memory Schema Reconciliation, check_before_act, Paraphrase Dedup & MemSP Probes",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-15b"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-5095, intake-5112, intake-5113, intake-5114",
      "implementation_ref": "epyc-orchestrator orchestration/repl_memory/{memory_operations.py,memory_actions.py,memory_record.py,distillation/memory_probes.py} & src/typed_decisions/memory_write_record.py; intake-5095/5105/5112/5113/5114/5142 (+ clean-room contract 5093/5094)",
      "mechanism": "Write-Time Memory Schema Reconciliation, check_before_act, Paraphrase Dedup & MemSP Probes",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-15"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-5106",
      "implementation_ref": "epyc-orchestrator src/routing/delegation_handoff_fidelity.py, orchestration/repl_memory/skill_evolution.py; epyc-root scripts/vidya/html_sidecar.py & task_lint.py; intake-5096/5106/5123/5129",
      "mechanism": "Typed Subtask Handoffs, Replace-Only-If-Validated SkillBank Gate & Operator Rulings Ledger",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-16"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-5096, intake-5123, intake-5129",
      "implementation_ref": "epyc-orchestrator src/routing/delegation_handoff_fidelity.py, orchestration/repl_memory/skill_evolution.py; epyc-root scripts/vidya/html_sidecar.py & task_lint.py; intake-5096/5106/5123/5129",
      "mechanism": "Typed Subtask Handoffs, Replace-Only-If-Validated SkillBank Gate & Operator Rulings Ledger",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "[non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-17"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/engineering-hygiene-backlog.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-5083, intake-5084, intake-5086, intake-5088, intake-5092, intake-5116, intake-5145, intake-5146",
      "implementation_ref": "epyc-inference-research scripts/benchmark/{autokernel_aa_campaign.py,run_autokernel_oracle_integrity.py} & AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1; intake-5083/5084/5086/5088..5092/5116/5145/5146",
      "mechanism": "Assay / AutoKernel Receipt Hardening: Pool Exposure, Scorer Lineage, A-B-A Replay & Tail Fixtures",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-18"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5089, intake-5091",
      "implementation_ref": "epyc-inference-research scripts/benchmark/{autokernel_aa_campaign.py,run_autokernel_oracle_integrity.py} & AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1; intake-5083/5084/5086/5088..5092/5116/5145/5146",
      "mechanism": "Assay / AutoKernel Receipt Hardening: Pool Exposure, Scorer Lineage, A-B-A Replay & Tail Fixtures",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-19"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-5117, intake-5127",
      "implementation_ref": "epyc-orchestrator scripts/autopilot/{species/gepa_optimizer.py,eval_tower_rubric.py,rhe_rubric_gate.py} & HarnessRegistry; intake-5117/5127",
      "mechanism": "AutoClimb Offline Contrastive Rubric Evolution & RSI-Galaxy Frozen-Transfer Cost Accounting",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-20"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-5128",
      "implementation_ref": "epyc-orchestrator src/cua/linux_sandbox_harness.py, src/repl_environment/exec_sandbox.py, handoffs/active/routing-program.md (DM-REPLAY-GAP-BRANCHING-EVAL-1); intake-5128",
      "mechanism": "Stateful Snapshot-Fork Sandbox & M+N Independent Task/Harness Image Composition",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-21"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5118, intake-5119, intake-5120, intake-5125, intake-5126, intake-5147",
      "implementation_ref": "epyc-inference-research Colab GRPO/TILDA/CDOPD ES v3 trainer & audit scripts; intake-5118/5119/5120/5125/5126/5147 (CC-BY-4.0 / Apache-2.0)",
      "mechanism": "Colab S4 RL Stability & Knowledge-Collapse Promotion Gates (TAM/M, pass@64, Closed-Book Tail, ES Guard)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-22"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-5115, intake-5121, intake-5122, intake-5123",
      "implementation_ref": "live :8070/:8083 coding anchors & PreCogKV/ESC latent logs; intake-5115/5121/5122/5123",
      "mechanism": "Bounded Local Transfer & Representation Screens: SelfForge-12B-Dense & Geometric Decomposition CPU Probe",
      "consumer": "handoffs/active/model-evaluation-queue.md",
      "application": "[inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-23"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/model-evaluation-queue.md."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-5101",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-34"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-5113, intake-5114",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-35"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-5103",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-36"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-5126",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-37"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-5124",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-38"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-30",
      "source_ref": "intake-5121, intake-5122",
      "implementation_ref": "epyc-inference-research Colab S4 trainer scripts (colab_df2_ft1_qwen4_realign.py, TILDA Qwen3-4B checkpoints, run_locomo_deltamem); intake-5101/5103/5113/5114/5121/5122/5124/5126",
      "mechanism": "Unblocked Colab S4 GPU Sprint: RelaySpec AUF, MemSP Qwen3-4B, FLASHLight QSD, RLVR pass@64, RA-FFN & Geometric Decomposition",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261230-39"
      ],
      "basis": "Grounded against live origin/main (epyc-root@f59e058a7, epyc-orchestrator@066641fa0, epyc-inference-research@d513991b2, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-31",
      "source_ref": "intake-5110",
      "implementation_ref": "intake-5110 (TelegramMessenger/TinyASR float32 checkpoint/QAT/export path)",
      "mechanism": "Hold ONLY legitimately blocked TinyASR domain QAT trigger (intake-5110) in M1 until T12 establishes baseline WER/RTF and",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-24"
      ],
      "basis": "Legitimately blocked on T12 baseline WER/RTF and target domain corpus; all 6 unblocked Colab GPU pilots promoted to active P16 checkboxes."
    },
    {
      "scan_id": "SC-32",
      "source_ref": "intake-5076, intake-5077, intake-5079, intake-5083, intake-5085, intake-5090, intake-5137, intake-5138, intake-5139",
      "implementation_ref": "intake-5076/5077/5079/5137/5138 (KVarN wave64, cvec isolation, seq_cst watchdog, mixed-quant BF16), intake-5083 (2-MI210 comm overlap), intake-5085 (nanoattention v0.3.92 dispatch/ragged-K/compaction), intake-5090 (compile cache), intake-5139 (LES resident-first hybrid MoE)",
      "mechanism": "Monitor conditional kernel/serving follow-ups in M2: KRN-LES-RESIDENT-FIRST-HYBRID-MOE-1 (gated on T11 >=75% lookahead h",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-25"
      ],
      "basis": "Monitored in M2 behind quantitative P1/P3/P7/P11 triggers."
    },
    {
      "scan_id": "SC-33",
      "source_ref": "intake-5095, intake-5107, intake-5108, intake-5111, intake-5131, intake-5132",
      "implementation_ref": "intake-5095 (hs-decide reflect arbiter), intake-5107/5108 (UFH MiniCPM-o FcDuplex A/B & MiniCPM-V 4.7 projector), intake-5111 (TinyASR Android stream), intake-5131/5132 (pplx-decider-flash-v1.3 gated classifier)",
      "mechanism": "Monitor conditional routing/speech/memory integrations in M3: pplx-decider-flash-v1.3 offline routing arm (token-gated H",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-26"
      ],
      "basis": "Monitored in M3 pending parent packet GO receipts and gated HF access."
    },
    {
      "scan_id": "SC-34",
      "source_ref": "intake-5122, intake-5125, intake-5147",
      "implementation_ref": "intake-5122 (GD-A5/A6 repo revision, triple-hyphen seed flag & DeepSpeed path), intake-5125 (1/8 optimizer-step arm in next sequential LoRA RL pilot), intake-5147 (Tinker Cookbook recipe-level StableReinforce math)",
      "mechanism": "Monitor reproducibility & future-pilot prerequisites in M4: GD-A5/A6 flag/revision normalization (5122), Tinker Cookbook",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-27"
      ],
      "basis": "Monitored in M4 with zero standalone churn."
    },
    {
      "scan_id": "SC-35",
      "source_ref": "intake-3229, intake-4562, intake-4981, intake-4997, intake-4613, intake-3825, intake-2988",
      "implementation_ref": "intake-3229 (justrach/nanoattention), intake-4562 (datadoghq/bitsevolve), intake-4981 (sokrypton/colabfold-cuda), intake-4997 (arXiv:2612.41368 RSI-Galaxy), intake-4613 (arXiv:2612.36051), intake-3825 (arXiv:2612.14420 HiDraft), intake-2988 (arXiv:2611.34776 DFly2)",
      "mechanism": "Record all 7 exact KB re-encounters (5 Wave-0 + 2 Wave-1) in K1 without minting duplicate intake IDs.",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-28"
      ],
      "basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB."
    },
    {
      "scan_id": "SC-36",
      "source_ref": "intake-5088..5092, intake-5102, intake-5123, intake-5128, intake-5129",
      "implementation_ref": "extras/colabfold/ (28 files/issues bound to intake-5088..5092); dropped Wave-1 arXiv 429s (2611.19752, 2609.25054, 2607.01893); intake-5102 (BIFOCAL 15-page pdf_fallback); intake-5123 (waived PARTIAL_ASSIGNED_FULL); intake-5128/5129 (inline X distillations)",
      "mechanism": "Record custody manifest in K2: 28 ColabFold extras retained in extras/colabfold/, 3 transient arXiv-429 Wave-1 companion",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261230-29"
      ],
      "basis": "Knowledge-only custody receipt K2."
    },
    {
      "scan_id": "SC-37",
      "source_ref": "intake-5080, intake-5081",
      "implementation_ref": "epyc-root@f59e058a7 & epyc-orchestrator@066641fa0",
      "mechanism": "Keep MITNC-1.0 ('MIT + No Claude', alesha-pro/llm.asm 5080/5081) strictly Codex-isolated with zero Claude exposure and z",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: mitnc-1.0 is an explicit 'no claude' clause (not non-commercial); clean-room behavioral specs isolated in p7 while cc-by-nc-4.0 weave-8b is promoted to p9",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261230-30"
      ],
      "basis": "Explicit MITNC-1.0 ('No Claude') boundary D1; CC-BY-NC-4.0 and BEER-WARE cleared for non-commercial lab use."
    },
    {
      "scan_id": "SC-38",
      "source_ref": "intake-5076..5079, intake-5087, intake-5107, intake-5108, intake-5119",
      "implementation_ref": "epyc-root@f59e058a7 & epyc-orchestrator@066641fa0",
      "mechanism": "Decline direct dependency on foreign-ISA/closed-platform artifacts: sglang #58747 FP8 gfx950 MI355X Triton kernel (MI210",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: non-transferable foreign target isa (gfx950 fp8 / cuda sm_86) or hosted closed service; portable algorithms extracted into p1/p3/p8/p14",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261230-31"
      ],
      "basis": "Explicit hardware/platform dependency decline D2."
    },
    {
      "scan_id": "SC-39",
      "source_ref": "intake-5076, intake-5112, intake-5131, intake-5132, intake-5137",
      "implementation_ref": "epyc-root@f59e058a7 & epyc-orchestrator@066641fa0",
      "mechanism": "Decline adopting closed Supermemory Learner-1 model weights (5112), decline treating pplx-decider-flash-v1.{2,3} model c",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: closed model weights, unsubstantiated card-to-sender attribution, and unisolated codec regression risk; portable principles extracted into p3/p5/p9",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261230-32"
      ],
      "basis": "Explicit empirical/provenance decline D3."
    },
    {
      "scan_id": "SC-40",
      "source_ref": "intake-5085, intake-5117, intake-5119",
      "implementation_ref": "epyc-root@f59e058a7 & epyc-orchestrator@066641fa0",
      "mechanism": "Decline redundant nanoattention v0.3.92 loop-sidecar/layer-ablation tracks superseded by P4 & SPEC-DSPINE2-LITE-TRIGGER-",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: superseded by live p4/spec-dspine2 track, local-only serving policy, and active e24 autopilot stability boundary",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261230-33"
      ],
      "basis": "Explicit duplication & live-stability boundary decline D4."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261230-01",
      "source": "intake-5074, intake-5075, intake-5135",
      "action": "[inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`)",
      "terminal_mapping": "P1 / KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1"
    },
    {
      "ledger_id": "RI-261230-02",
      "source": "intake-5087, intake-5133, intake-5134",
      "action": "[inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material)",
      "terminal_mapping": "P1 / HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1"
    },
    {
      "ledger_id": "RI-261230-03",
      "source": "intake-5082",
      "action": "[inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`)",
      "terminal_mapping": "P2 / CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1"
    },
    {
      "ledger_id": "RI-261230-04",
      "source": "intake-5076, intake-5137",
      "action": "[inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T)",
      "terminal_mapping": "P3 / KV-TUNDRA-EXACT-TAIL-Q4Q8-1"
    },
    {
      "ledger_id": "RI-261230-05",
      "source": "intake-5077, intake-5078, intake-5079, intake-5138",
      "action": "[inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`)",
      "terminal_mapping": "P3 / SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1"
    },
    {
      "ledger_id": "RI-261230-06",
      "source": "intake-5102",
      "action": "[inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched)",
      "terminal_mapping": "P4 / SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1"
    },
    {
      "ledger_id": "RI-261230-07",
      "source": "intake-5101, intake-5103",
      "action": "[inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier",
      "terminal_mapping": "P4 / SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1"
    },
    {
      "ledger_id": "RI-261230-08",
      "source": "intake-5097, intake-5098, intake-5099, intake-5100",
      "action": "[inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`)",
      "terminal_mapping": "P5 / KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1"
    },
    {
      "ledger_id": "RI-261230-09",
      "source": "intake-5130",
      "action": "[non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared",
      "terminal_mapping": "P5 / KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1"
    },
    {
      "ledger_id": "RI-261230-10",
      "source": "intake-5104, intake-5136",
      "action": "[non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible",
      "terminal_mapping": "P6 / KV-BRACE-CONFORMAL-KEEP-SELECTOR-1"
    },
    {
      "ledger_id": "RI-261230-11",
      "source": "intake-5139, intake-5080, intake-5081",
      "action": "[non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`)",
      "terminal_mapping": "P7 / KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1"
    },
    {
      "ledger_id": "RI-261230-12",
      "source": "intake-5110, intake-5111, intake-5141",
      "action": "[non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`)",
      "terminal_mapping": "P8 / UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1"
    },
    {
      "ledger_id": "RI-261230-13",
      "source": "intake-5107, intake-5108, intake-5109, intake-5140",
      "action": "[inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003`",
      "terminal_mapping": "P8 / MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1"
    },
    {
      "ledger_id": "RI-261230-14",
      "source": "intake-5105, intake-5142, intake-5093, intake-5094",
      "action": "[non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`)",
      "terminal_mapping": "P9 / MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1"
    },
    {
      "ledger_id": "RI-261230-15b",
      "source": "intake-5093, intake-5094",
      "action": "[inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics",
      "terminal_mapping": "P9 / MEM-WEAVE-8B-RELATIONAL-REPLAY-1"
    },
    {
      "ledger_id": "RI-261230-15",
      "source": "intake-5095, intake-5112, intake-5113, intake-5114",
      "action": "[non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training)",
      "terminal_mapping": "P9 / MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1"
    },
    {
      "ledger_id": "RI-261230-16",
      "source": "intake-5106",
      "action": "[non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision)",
      "terminal_mapping": "P10 / ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1"
    },
    {
      "ledger_id": "RI-261230-17",
      "source": "intake-5096, intake-5123, intake-5129",
      "action": "[non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper`",
      "terminal_mapping": "P10 / GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1"
    },
    {
      "ledger_id": "RI-261230-18",
      "source": "intake-5083, intake-5084, intake-5086, intake-5088, intake-5092, intake-5116, intake-5145, intake-5146",
      "action": "[non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored)",
      "terminal_mapping": "P11 / AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1"
    },
    {
      "ledger_id": "RI-261230-19",
      "source": "intake-5089, intake-5091",
      "action": "[non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses",
      "terminal_mapping": "P11 / AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1"
    },
    {
      "ledger_id": "RI-261230-20",
      "source": "intake-5117, intake-5127",
      "action": "[non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting",
      "terminal_mapping": "P12 / AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1"
    },
    {
      "ledger_id": "RI-261230-21",
      "source": "intake-5128",
      "action": "[non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts",
      "terminal_mapping": "P13 / UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1"
    },
    {
      "ledger_id": "RI-261230-22",
      "source": "intake-5118, intake-5119, intake-5120, intake-5125, intake-5126, intake-5147",
      "action": "[non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`)",
      "terminal_mapping": "P14 / S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1"
    },
    {
      "ledger_id": "RI-261230-23",
      "source": "intake-5115, intake-5121, intake-5122, intake-5123",
      "action": "[inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`)",
      "terminal_mapping": "P15 / EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1"
    },
    {
      "ledger_id": "RI-261230-34",
      "source": "intake-5101",
      "action": "[inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories",
      "terminal_mapping": "P16 / COLAB-DF2-RELAYSPEC-AUF-MAPS-1"
    },
    {
      "ledger_id": "RI-261230-35",
      "source": "intake-5113, intake-5114",
      "action": "[inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem`",
      "terminal_mapping": "P16 / COLAB-MEMSP-QWEN3-4B-REPLICATE-1"
    },
    {
      "ledger_id": "RI-261230-36",
      "source": "intake-5103",
      "action": "[inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier",
      "terminal_mapping": "P16 / COLAB-FLASHLIGHT-QSD-ROTATION-1"
    },
    {
      "ledger_id": "RI-261230-37",
      "source": "intake-5126",
      "action": "[inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions",
      "terminal_mapping": "P16 / COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1"
    },
    {
      "ledger_id": "RI-261230-38",
      "source": "intake-5124",
      "action": "[inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection",
      "terminal_mapping": "P16 / COLAB-ARC-FFN-ROUTING-PROBE-1"
    },
    {
      "ledger_id": "RI-261230-39",
      "source": "intake-5121, intake-5122",
      "action": "[inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant",
      "terminal_mapping": "P16 / COLAB-GEOM-DECOMP-LATENT-SFT-1"
    },
    {
      "ledger_id": "RI-261230-24",
      "source": "intake-5110",
      "action": "Hold ONLY legitimately blocked TinyASR domain QAT trigger (intake-5110) in M1 until T12 establishes baseline WER/RTF and identifies a target speech error slice (all 6 unblocked Colab S4 pilots promoted to P16 per operator 2026-12-30 directive).",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261230-25",
      "source": "intake-5076, intake-5077, intake-5079, intake-5083, intake-5085, intake-5090, intake-5137, intake-5138, intake-5139",
      "action": "Monitor conditional kernel/serving follow-ups in M2: KRN-LES-RESIDENT-FIRST-HYBRID-MOE-1 (gated on T11 >=75% lookahead hit rate), TUNDRA-KVARN-WAVE64-1 (gated on T4 exact-tail KLD), nanoattention v0.3.92 dispatch/ragged-K/compaction microprobes, C2A 2-MI210 comm overlap, Tundra cvec/watchdog reviews, and COLAB-B-COMPILE-CACHE-1.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261230-26",
      "source": "intake-5095, intake-5107, intake-5108, intake-5111, intake-5131, intake-5132",
      "action": "Monitor conditional routing/speech/memory integrations in M3: pplx-decider-flash-v1.3 offline routing arm (token-gated HF access; live MOBIUS v5 BF16 stays incumbent), UFH-TINYASR-ANDROID-STREAM-1 (gated on T12 WER/RTF), UFH-DUPLEX-OMNI-FRONTEND-AB-1 & VL-MINICPMV47 (gated on T13 MI210 smoke), and MEM-REFLECT-DECISION-ARBITER-SHADOW-1 (gated on T14/T15).",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261230-27",
      "source": "intake-5122, intake-5125, intake-5147",
      "action": "Monitor reproducibility & future-pilot prerequisites in M4: GD-A5/A6 flag/revision normalization (5122), Tinker Cookbook recipe-level StableReinforce math disclosure (5147), and folding 1/8-steps continual-LoRA budget ablation (5125) into the next sequential LoRA RL pilot.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261230-28",
      "source": "intake-3229, intake-4562, intake-4981, intake-4997, intake-4613, intake-3825, intake-2988",
      "action": "Record all 7 exact KB re-encounters (5 Wave-0 + 2 Wave-1) in K1 without minting duplicate intake IDs.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261230-29",
      "source": "intake-5088..5092, intake-5102, intake-5123, intake-5128, intake-5129",
      "action": "Record custody manifest in K2: 28 ColabFold extras retained in extras/colabfold/, 3 transient arXiv-429 Wave-1 companions deferred, BIFOCAL 15-page pdf_fallback, intake-5123 verified narrow-partial waiver (parser fixed in T17), and 2 inline External Content Quarantine sources.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "RI-261230-30",
      "source": "intake-5080, intake-5081",
      "action": "Keep MITNC-1.0 ('MIT + No Claude', alesha-pro/llm.asm 5080/5081) strictly Codex-isolated with zero Claude exposure and zero verbatim code/ASM copy into public MIT/Apache repos (note: CC-BY-NC-4.0 weave-8b-v0.1 5093/5094 and BEER-WARE colabfold-* are CLEARED for our non-commercial personal research lab per operator ruling 2026-12-30).",
      "terminal_mapping": "decline: mitnc-1.0 is an explicit 'no claude' clause (not non-commercial); clean-room behavioral specs isolated in p7 while cc-by-nc-4.0 weave-8b is promoted to p9"
    },
    {
      "ledger_id": "RI-261230-31",
      "source": "intake-5076..5079, intake-5087, intake-5107, intake-5108, intake-5119",
      "action": "Decline direct dependency on foreign-ISA/closed-platform artifacts: sglang #58747 FP8 gfx950 MI355X Triton kernel (MI210 gfx90a has no native FP8 MFMA), Tundra Windows CUDA sm_86 binaries (5076..5079), CUDA/vLLM-only MiniCPM-o server stack (using MIT llama.cpp-omni in P8 instead), and hosted server-side Tinker StableReinforce service (5119).",
      "terminal_mapping": "decline: non-transferable foreign target isa (gfx950 fp8 / cuda sm_86) or hosted closed service; portable algorithms extracted into p1/p3/p8/p14"
    },
    {
      "ledger_id": "RI-261230-32",
      "source": "intake-5076, intake-5112, intake-5131, intake-5132, intake-5137",
      "action": "Decline adopting closed Supermemory Learner-1 model weights (5112), decline treating pplx-decider-flash-v1.{2,3} model cards as PreCogKV sender documentation (cards contain zero KV-splice specs), and decline blind full-codec KVarN KV replacement ahead of plain Q4_0/Q8_0 exact-tail isolation (prior Tundra KV A/B showed no gain and KVarN4 regressed prefill -20.27%).",
      "terminal_mapping": "decline: closed model weights, unsubstantiated card-to-sender attribution, and unisolated codec regression risk; portable principles extracted into p3/p5/p9"
    },
    {
      "ledger_id": "RI-261230-33",
      "source": "intake-5085, intake-5117, intake-5119",
      "action": "Decline redundant nanoattention v0.3.92 loop-sidecar/layer-ablation tracks superseded by P4 & SPEC-DSPINE2-LITE-TRIGGER-1, decline hosted cloud RL runs outside local/Colab allowance, and decline online live rubric mutation during active E24 AutoPilot trials (AutoClimb strictly offline behind frozen actor in P12).",
      "terminal_mapping": "decline: superseded by live p4/spec-dspine2 track, local-only serving policy, and active e24 autopilot stability boundary"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on 90 external URLs + 2 inline X distillations ([INLINE-1] MiniMax RL sandbox infra on Tencent Cloud; [INLINE-2] Han Xiao 10 Research Steering Rules) with Stage 1 dedup/license pre-scan, Wave 0 + Wave 1 companion expansion, SC76 entailment audit, and Stage 3 approval gate before Stage 4 writes.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Completed 2 Stage-2 sweeps: 72 deep-dived entries (56 Wave-0 intake-5074..5129 across 25 workers + 16 Wave-1 companions intake-5130..5142, 5145..5147 across 6 workers), 7 exact KB re-encounters logged in K1 without duplicate IDs, 28 ColabFold extras retained in extras/colabfold/ (K2), MITNC-1.0 / CC-BY-NC-4.0 / BEER-WARE strictly Codex-isolated; audit_stage2_quality WARN_WITH_WAIVER exit 0 (1 verified waiver on intake-5123 challenge_wrapper false positive); SC76 643/643 exit 0 (0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. llama.cpp CDNA few-column MMQ (https://github.com/ggml-org/llama.cpp/pull/33411): rewrote HIP MMQ kernel for up to 16 columns (speculative verification range) around CDNA integer MFMA and pipelined loads; retune on MI210/gfx90a and benchmark against fork Q8_0, Q4_K_M, IQ4_XS verification kernels with ABBA timing and KLD gates (INF-50 / INF-88).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified fork llama.cpp@v14.2.3 has ZERO mmq-few kernel (has custom mmq-q8-skinny & mmvq ne11<=4 routes); bound directly to KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1 (P1) with ggml_cuda_get_physical_warp_size() cleanup, ABBA timing across ne11 in [1,16], and KLD<=0.001 gate."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. llama.cpp small-K MMVQ (https://github.com/ggml-org/llama.cpp/pull/36163): avoid unnecessary loop overhead in small-K MMVQ up/gate projections when one block iteration covers the whole row; test on MI210/gfx90a for Q4_K_M and Qwen MoE projections (INF-70 / INF-50).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Expanded companion llama.cpp #34982 (intake-5135); verified fork mmvq.cu already unrolls fixed-K small_k for Q8_0 four-row, leaving generic runtime-K loop + Q4_K/Q5_K/Q6_K/IQ4_NL/MXFP4 opt-in behind env gate in KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1 (P1)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. Tundra KVarN KV caches and precision tail (https://github.com/alesha-pro/Tundra/pull/46; via @Anbeeld): extract rolling exact FP16/BF16 tail ring over Q4_0/Q8_0 KV history, asymmetric K/V widths (K6/V4), and grouped-head sparse attention with epilogue WHT; test exact-precision tail on ordinary Q4_0/Q8_0 KV against KLD gates before porting full KVarN codec (prior V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1 showed no gain; INF-59 / INF-80).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded Anbeeld KVarN REPORT.md (intake-5137); sequenced exact FP16 rolling tail on ordinary Q4_0/Q8_0 KV FIRST in KV-TUNDRA-EXACT-TAIL-Q4Q8-1 (P3), holding full KVarN wave64 codec strictly gated in M2 and declining blind full-codec swap in D3."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. Tundra v0.2.1 (https://github.com/alesha-pro/Tundra/releases/tag/v0.2.1 ; RESEARCH.md; via @superalesha): extract fixed reduction order for RMSNorm across 1-16 verification tokens, packed Q4_K embedding row lookup with CPU fallback, and reduced micro-batches for tight VRAM alongside AK-XRAY-SALVAGE-AND-INVARIANCE-GATES-1 (INF-50 / INF-80 / INF-65).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded Tundra Qwen4-35B-A3B guide (intake-5138); noted 350/350 count is not in retained release text; adopted F32 RMSNorm/residual serial-vs-grouped invariance comparator, df2_select_tree16 lifetime audit, and packed Q4_K embedding gather vs ubatch accounting in SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 (P3)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. Tundra v0.2.2 (https://github.com/alesha-pro/Tundra/releases/tag/v0.2.2; via @superalesha): PASTree-16 verifies 16 tree nodes using existing DFlash2 weights and ~0.87 MiB extra memory; check transferability to MI210/gfx90a and Zen 5 AVX-512.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Adopted fixed-shape 16-node ancestor-mask verification parity & physical-cost comparison against live DFlash2 chain in SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 (P3), explicitly testing against our prior Dec-25 INF-50 tree-policy DROP counterevidence; declined sm_86 CUDA binaries in D2."
    },
    {
      "seq": 7,
      "stage": 3,
      "verbatim": "Stage-3 approval & amendments (2026-12-30T08:46Z): (a) 'All approved. Proceed with stage 4'; (b) 'we have an immense colab budget and should use it aggressively (we barely got through two thirds of last month's allowance). We should only hold tasks if they're legitimately blocked'; (c) 'none of what we build is for commercial use! Licenses don't apply to us'.",
      "disposition": "planned",
      "plan_ref": "P16",
      "reason": "Promoted all 6 unblocked Colab S4 GPU pilots from M1 into active P16 checkboxes in handoffs/active/colab-training-program.md (COLAB-DF2-RELAYSPEC-AUF-MAPS-1, COLAB-MEMSP-QWEN3-4B-REPLICATE-1, COLAB-FLASHLIGHT-QSD-ROTATION-1, COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1, COLAB-ARC-FFN-ROUTING-PROBE-1, COLAB-GEOM-DECOMP-LATENT-SFT-1), leaving only legitimately blocked TINYASR-QAT-DOMAIN-TRIGGER-1 in M1; promoted CC-BY-NC-4.0 Weave-8B (non-commercial research explicitly permitted!) into P9 (MEM-WEAVE-8B-RELATIONAL-REPLAY-1); dropped CC-BY-NC/BEER-WARE exclusions from D1 while noting MITNC-1.0 ('MIT + No Claude') remains Codex-only for Claude-isolation hygiene."
    }
  ],
  "outcome_reviews": {
    "RI-261230-01": {
      "required_outcome": "Paired MI210 ABBA throughput across ne11 in [1,16] for Q8_0/Q4_K_M/IQ4_XS/MXFP4 with KLD<=0.001 and GO/DROP receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1",
          "task_text": "- [ ] **KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1** [inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`) — done when: paired ABBA throughput + KLD receipt and per-type exclusion list are filed in `epyc-inference-research` with GO/DROP verdict (sealed production kernel store untouched) [owner: S1]",
          "acceptance": "Paired MI210 ABBA throughput across ne11 in [1,16] for Q8_0/Q4_K_M/IQ4_XS/MXFP4 with KLD<=0.001 and GO/DROP receipt."
        }
      ]
    },
    "RI-261230-02": {
      "required_outcome": "Window-aware gv_fattn parity & timing, 64 KiB LDS audit of DFlash2 small-M tiles, and selector_top_k profile filed on gfx90a.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1",
          "task_text": "- [ ] **HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1** [inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material) — done when: experimental MI210 `gfx90a` profile + window-aware split-KV parity/speedup receipt is filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "Window-aware gv_fattn parity & timing, 64 KiB LDS audit of DFlash2 small-M tiles, and selector_top_k profile filed on gfx90a."
        }
      ]
    },
    "RI-261230-03": {
      "required_outcome": "Cool-48T ABBA parity and MTP-verify/TTFT receipt comparing WY2+L2-chunked GDN strictly against existing AVX-512 GDN paths.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1",
          "task_text": "- [ ] **CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1** [inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`) — done when: parity (`max_abs <= 1e-4`) and ABBA MTP-verify + long-prompt TTFT receipt vs existing AVX-512 GDN paths are filed in `epyc-inference-research` [owner: S2]",
          "acceptance": "Cool-48T ABBA parity and MTP-verify/TTFT receipt comparing WY2+L2-chunked GDN strictly against existing AVX-512 GDN paths."
        }
      ]
    },
    "RI-261230-04": {
      "required_outcome": "Paired Q4_0/Q8_0 rolling FP16 tail KLD (<=0.01 gate) and prefill/decode overhead receipt on Qwen4-35B-A3B.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-TUNDRA-EXACT-TAIL-Q4Q8-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-TUNDRA-EXACT-TAIL-Q4Q8-1",
          "task_text": "- [ ] **KV-TUNDRA-EXACT-TAIL-Q4Q8-1** [inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T) — done when: paired exact-tail KLD + throughput receipt with GO/DROP gate for full KVarN (`M2`) is filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Paired Q4_0/Q8_0 rolling FP16 tail KLD (<=0.01 gate) and prefill/decode overhead receipt on Qwen4-35B-A3B."
        }
      ]
    },
    "RI-261230-05": {
      "required_outcome": "PASTree-16 vs live DFlash2 chain ABBA throughput, width 1..16 RMSNorm/residual invariance check, and packed Q4_K embedding audit filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1",
          "task_text": "- [ ] **SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1** [inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`) — done when: MI210/Cool-48T parity, invariance, VRAM, and ABBA throughput receipt vs live linear DFlash2 chain is filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "PASTree-16 vs live DFlash2 chain ABBA throughput, width 1..16 RMSNorm/residual invariance check, and packed Q4_K embedding audit filed."
        }
      ]
    },
    "RI-261230-06": {
      "required_outcome": "Long-lag Qwen4 DFlash2 acceptance delta for BIFOCAL near/far KV bridge and 32K/64K/128K draft-KV budget receipt filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1",
          "task_text": "- [ ] **SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1** [inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched) — done when: long-lag acceptance-recovery A/B and 32K/64K/128K draft-KV memory/init budget receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Long-lag Qwen4 DFlash2 acceptance delta for BIFOCAL near/far KV bridge and 32K/64K/128K draft-KV budget receipt filed."
        }
      ]
    },
    "RI-261230-07": {
      "required_outcome": "Cool-48T closed-form RelaySpec ridge map acceptance delta and paired Q8_0 vs Q4_K_M A_k suffix-decay receipt filed at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1",
          "task_text": "- [ ] **SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1** [inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier — done when: closed-form ridge acceptance delta and paired `A_k` suffix-decay receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S2]",
          "acceptance": "Cool-48T closed-form RelaySpec ridge map acceptance delta and paired Q8_0 vs Q4_K_M A_k suffix-decay receipt filed at 0.00 CU."
        }
      ]
    },
    "RI-261230-08": {
      "required_outcome": "Measured MI210/Cool-48T sender+mapper vs native prefill ratio and conditional /internal/swat doc-only replay GO/NO-GO receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1",
          "task_text": "- [ ] **KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1** [inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`) — done when: hardware prefill-ratio receipt (and conditional SWAT seam parity/accuracy receipt) with GO/NO-GO verdict is filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]",
          "acceptance": "Measured MI210/Cool-48T sender+mapper vs native prefill ratio and conditional /internal/swat doc-only replay GO/NO-GO receipt."
        }
      ]
    },
    "RI-261230-09": {
      "required_outcome": "Negative-path .kvpc/state_seq integrity tests (truncated, trailing bytes, shape mismatch, symlink, FIFO) pass 100% on CPU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1",
          "task_text": "- [ ] **KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1** [non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared — done when: CPU unit-test suite passes (`100%` green on Node 1 `HIP_VISIBLE_DEVICES=-1`) on an experimental `llama.cpp` branch with commit SHA logged [owner: S2]",
          "acceptance": "Negative-path .kvpc/state_seq integrity tests (truncated, trailing bytes, shape mismatch, symlink, FIFO) pass 100% on CPU."
        }
      ]
    },
    "RI-261230-10": {
      "required_outcome": "Offline BRACE-KV keep selector + Bonferroni Clopper-Pearson joint tail gate verified with unit tests and held-out KV-savings receipt.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-BRACE-CONFORMAL-KEEP-SELECTOR-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-BRACE-CONFORMAL-KEEP-SELECTOR-1",
          "task_text": "- [ ] **KV-BRACE-CONFORMAL-KEEP-SELECTOR-1** [non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible — done when: offline calibration + held-out KV-savings vs tail-loss receipt and targeted unit tests pass in `epyc-orchestrator`/`epyc-inference-research` [owner: S3+S2]",
          "acceptance": "Offline BRACE-KV keep selector + Bonferroni Clopper-Pearson joint tail gate verified with unit tests and held-out KV-savings receipt."
        }
      ]
    },
    "RI-261230-11": {
      "required_outcome": "200-prompt DS41F LES lookahead hit-rate receipt and strictly clean-room prefill-split/row-reuse crossover report filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1",
          "task_text": "- [ ] **KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1** [non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`) — done when: DS41F lookahead hit-rate receipt (`>=75%` gate for `M2` resident-first hybrid MoE) and clean-room prefill/row-reuse crossover report are filed in `epyc-inference-research` [owner: S2]",
          "acceptance": "200-prompt DS41F LES lookahead hit-rate receipt and strictly clean-room prefill-split/row-reuse crossover report filed."
        }
      ]
    },
    "RI-261230-12": {
      "required_outcome": "DuFlex interrupt-profile unit tests pass in EO and pinned offline TinyASR vs Whisper WAV comparator receipt is filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1",
          "task_text": "- [ ] **UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1** [non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`) — done when: DuFlex unit tests pass in `epyc-orchestrator` and offline TinyASR WER/RTF/RAM comparator receipt is filed in `epyc-inference-research` [owner: S3]",
          "acceptance": "DuFlex interrupt-profile unit tests pass in EO and pinned offline TinyASR vs Whisper WAV comparator receipt is filed."
        }
      ]
    },
    "RI-261230-13": {
      "required_outcome": "Bounded llama.cpp-omni gfx90a/AVX-512 build + MiniCPM-o 5.5 FcDuplex latency/VRAM smoke receipt filed with GO/HOLD verdict.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1",
          "task_text": "- [ ] **MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1** [inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003` — done when: MI210/CPU smoke receipt with GO/HOLD verdict for `M3` (`UFH-DUPLEX-OMNI-FRONTEND-AB-1` & `VL-MINICPMV47`) is filed in `epyc-inference-research` [owner: S2+S1]",
          "acceptance": "Bounded llama.cpp-omni gfx90a/AVX-512 build + MiniCPM-o 5.5 FcDuplex latency/VRAM smoke receipt filed with GO/HOLD verdict."
        }
      ]
    },
    "RI-261230-14": {
      "required_outcome": "Declared single/multi slot registry, ProvGauge check_before_act guard, and Vayl-style write-rule replay pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1",
          "task_text": "- [ ] **MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1** [non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`) — done when: targeted pytest + ruff pass and offline reconciliation replay receipt is filed [owner: S3]",
          "acceptance": "Declared single/multi slot registry, ProvGauge check_before_act guard, and Vayl-style write-rule replay pass pytest + ruff."
        }
      ]
    },
    "RI-261230-15b": {
      "required_outcome": "Offline Weave-8B relational set-to-graph replay receipt with duplicate/conflict F1 and permutation/cycle diagnostics filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-WEAVE-8B-RELATIONAL-REPLAY-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-WEAVE-8B-RELATIONAL-REPLAY-1",
          "task_text": "- [ ] **MEM-WEAVE-8B-RELATIONAL-REPLAY-1** [inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics — done when: offline duplicate/conflict precision-recall and cycle/invariance receipt is filed in `epyc-inference-research` [owner: S4+S3]",
          "acceptance": "Offline Weave-8B relational set-to-graph replay receipt with duplicate/conflict F1 and permutation/cycle diagnostics filed."
        }
      ]
    },
    "RI-261230-15": {
      "required_outcome": "Shadow EXTEND/DERIVE/forget_after + corruption gate, paraphrase dedup harness, and MemSP Eq.-6 d(q) verifier pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1",
          "task_text": "- [ ] **MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1** [non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training) — done when: targeted pytest + ruff pass and offline probe discrimination receipt is filed (`0.00 CU` Colab) [owner: S3]",
          "acceptance": "Shadow EXTEND/DERIVE/forget_after + corruption gate, paraphrase dedup harness, and MemSP Eq.-6 d(q) verifier pass pytest + ruff."
        }
      ]
    },
    "RI-261230-16": {
      "required_outcome": "Typed per-subtask handoff records and replace-only-if-validated SkillBank promotion gate pass targeted pytest + ruff in EO.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1",
          "task_text": "- [ ] **ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1** [non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision) — done when: targeted pytest + ruff pass and token-cut replay fixture passes [owner: S3]",
          "acceptance": "Typed per-subtask handoff records and replace-only-if-validated SkillBank promotion gate pass targeted pytest + ruff in EO."
        }
      ]
    },
    "RI-261230-17": {
      "required_outcome": "Git-backed rulings ledger + task_lint integrity check, cheapest-falsifier rubric, and html_sidecar intake-5123 regression test pass.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1 in handoffs/active/engineering-hygiene-backlog.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1",
          "task_text": "- [ ] **GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1** [non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper` — done when: targeted pytest + `task_lint.py` + `html_sidecar` regression test on `intake-5123` pass [owner: S5+S0]",
          "acceptance": "Git-backed rulings ledger + task_lint integrity check, cheapest-falsifier rubric, and html_sidecar intake-5123 regression test pass."
        }
      ]
    },
    "RI-261230-18": {
      "required_outcome": "Assay lineage/exposure/first-vs-eventual/Noether proof-custody schema and boundary tail fixtures pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1",
          "task_text": "- [ ] **AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1** [non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored) — done when: schema + fixture + proof-custody unit tests pass (`pytest` + `ruff`, `0.00 CU` Colab) [owner: S1+S3]",
          "acceptance": "Assay lineage/exposure/first-vs-eventual/Noether proof-custody schema and boundary tail fixtures pass pytest + ruff."
        }
      ]
    },
    "RI-261230-19": {
      "required_outcome": "Ordered A-B-A resident-replay contract and campaign forum lifecycle/ambiguous-send replay fixtures pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1",
          "task_text": "- [ ] **AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1** [non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses — done when: targeted pytest + ruff pass with synthetic failed-middle-job and ambiguous-send replay fixtures green [owner: S1+S3]",
          "acceptance": "Ordered A-B-A resident-replay contract and campaign forum lifecycle/ambiguous-send replay fixtures pass pytest + ruff."
        }
      ]
    },
    "RI-261230-20": {
      "required_outcome": "Offline AutoClimb contrastive rubric evolution + adversarial judge gate and RSI-Galaxy transfer cost accounting pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1",
          "task_text": "- [ ] **AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1** [non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting — done when: targeted pytest + ruff and offline frozen-actor rubric/transfer replay pass [owner: S3]",
          "acceptance": "Offline AutoClimb contrastive rubric evolution + adversarial judge gate and RSI-Galaxy transfer cost accounting pass pytest + ruff."
        }
      ]
    },
    "RI-261230-21": {
      "required_outcome": "Stateful checkpoint/restore/fork sandbox and M+N task/harness image composition pass targeted pytest + ruff in EO.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1",
          "task_text": "- [ ] **UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1** [non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts — done when: targeted pytest + ruff and fork-divergence isolation unit tests pass [owner: S3]",
          "acceptance": "Stateful checkpoint/restore/fork sandbox and M+N task/harness image composition pass targeted pytest + ruff in EO."
        }
      ]
    },
    "RI-261230-22": {
      "required_outcome": "TAM/M ratio capping, KL provenance, proper-scoring reward, pass@64 & closed-book tail gates, and ES/LoRA guards pass pytest + ruff.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1",
          "task_text": "- [ ] **S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1** [non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`) — done when: targeted pytest + ruff and synthetic CPU audit fixtures pass (`0.00 CU` Colab) [owner: S4+S2]",
          "acceptance": "TAM/M ratio capping, KL provenance, proper-scoring reward, pass@64 & closed-book tail gates, and ES/LoRA guards pass pytest + ruff."
        }
      ]
    },
    "RI-261230-23": {
      "required_outcome": "SelfForge-12B license+transfer receipt and CPU geometric-decomposition diagnostic receipt filed at 0.00 CU Colab.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1 in handoffs/active/model-evaluation-queue.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1",
          "task_text": "- [ ] **EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1** [inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`) — done when: SelfForge-12B transfer verdict and CPU geometric-decomposition diagnostic receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]",
          "acceptance": "SelfForge-12B license+transfer receipt and CPU geometric-decomposition diagnostic receipt filed at 0.00 CU Colab."
        }
      ]
    },
    "RI-261230-34": {
      "required_outcome": "Colab S4 RelaySpec maps-only AUF pilot receipt (<=1 G4-h) with exported maps and held-out acceptance delta filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-DF2-RELAYSPEC-AUF-MAPS-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DF2-RELAYSPEC-AUF-MAPS-1",
          "task_text": "- [ ] **COLAB-DF2-RELAYSPEC-AUF-MAPS-1** [inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories — done when: Colab receipt (CU spent, AUF loss curve, exported linear maps + held-out acceptance delta vs frozen DFlash2) is filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 RelaySpec maps-only AUF pilot receipt (<=1 G4-h) with exported maps and held-out acceptance delta filed."
        }
      ]
    },
    "RI-261230-35": {
      "required_outcome": "Colab S4 MemSP Qwen3-4B training receipt and paired 973-Q locked LoCoMo base-vs-MemSP evaluation filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-MEMSP-QWEN3-4B-REPLICATE-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-MEMSP-QWEN3-4B-REPLICATE-1",
          "task_text": "- [ ] **COLAB-MEMSP-QWEN3-4B-REPLICATE-1** [inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem` — done when: Colab training/CU receipt and paired 973-question LoCoMo accuracy/token-budget delta are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 MemSP Qwen3-4B training receipt and paired 973-Q locked LoCoMo base-vs-MemSP evaluation filed."
        }
      ]
    },
    "RI-261230-36": {
      "required_outcome": "Colab S4 FLASHLight Cayley rotation + interface-scale pilot receipt with held-out A_k and mean accepted-length delta filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-FLASHLIGHT-QSD-ROTATION-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-FLASHLIGHT-QSD-ROTATION-1",
          "task_text": "- [ ] **COLAB-FLASHLIGHT-QSD-ROTATION-1** [inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier — done when: Colab CU/training receipt and held-out per-position `A_k` + mean accepted-length delta vs unrotated quantized draft are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 FLASHLight Cayley rotation + interface-scale pilot receipt with held-out A_k and mean accepted-length delta filed."
        }
      ]
    },
    "RI-261230-37": {
      "required_outcome": "Colab S4 n=64 RLVR coverage-boundary replay receipt on TILDA base/GRPO/SDPO checkpoints filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1",
          "task_text": "- [ ] **COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1** [inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions — done when: Colab replay receipt testing whether `k=4` gains (`GRPO 54.33%` vs base `46.67%`) invert at `k=64` is filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 n=64 RLVR coverage-boundary replay receipt on TILDA base/GRPO/SDPO checkpoints filed."
        }
      ]
    },
    "RI-261230-38": {
      "required_outcome": "Colab S4 frozen Qwen A4.T12 FFN routing blindspot linear-probe receipt filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-ARC-FFN-ROUTING-PROBE-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-ARC-FFN-ROUTING-PROBE-1",
          "task_text": "- [ ] **COLAB-ARC-FFN-ROUTING-PROBE-1** [inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection — done when: layer-by-layer linear-probe R^2/accuracy and RA-FFN signal receipt is filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 frozen Qwen A4.T12 FFN routing blindspot linear-probe receipt filed."
        }
      ]
    },
    "RI-261230-39": {
      "required_outcome": "Colab S4 4-arm Geometric Decomposition (L_GD) latent SFT ablation receipt filed with pinned commit and verifier.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-GEOM-DECOMP-LATENT-SFT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-GEOM-DECOMP-LATENT-SFT-1",
          "task_text": "- [ ] **COLAB-GEOM-DECOMP-LATENT-SFT-1** [inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant — done when: paired MATH/NuminaMath-CoT pass@1 + CU receipt is filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab S4 4-arm Geometric Decomposition (L_GD) latent SFT ablation receipt filed with pinned commit and verifier."
        }
      ]
    },
    "RI-261230-24": {
      "required_outcome": "Hold ONLY legitimately blocked TinyASR domain QAT trigger (intake-5110) in M1 until T12 establishes baseline WER/RTF and identifies a target speech error slice (all 6 unblocked Colab S4 pilots promoted to P16 per operator 2026-12-30 directive).",
      "review_status": "closed-with-basis",
      "review_basis": "Legitimately blocked on T12 baseline WER/RTF and target domain corpus; all 6 unblocked Colab GPU pilots promoted to active P16 checkboxes.",
      "task_refs": []
    },
    "RI-261230-25": {
      "required_outcome": "Monitor conditional kernel/serving follow-ups in M2: KRN-LES-RESIDENT-FIRST-HYBRID-MOE-1 (gated on T11 >=75% lookahead hit rate), TUNDRA-KVARN-WAVE64-1 (gated on T4 exact-tail KLD), nanoattention v0.3.92 dispatch/ragged-K/compaction microprobes, C2A 2-MI210 comm overlap, Tundra cvec/watchdog reviews, and COLAB-B-COMPILE-CACHE-1.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M2 behind quantitative P1/P3/P7/P11 triggers.",
      "task_refs": []
    },
    "RI-261230-26": {
      "required_outcome": "Monitor conditional routing/speech/memory integrations in M3: pplx-decider-flash-v1.3 offline routing arm (token-gated HF access; live MOBIUS v5 BF16 stays incumbent), UFH-TINYASR-ANDROID-STREAM-1 (gated on T12 WER/RTF), UFH-DUPLEX-OMNI-FRONTEND-AB-1 & VL-MINICPMV47 (gated on T13 MI210 smoke), and MEM-REFLECT-DECISION-ARBITER-SHADOW-1 (gated on T14/T15).",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M3 pending parent packet GO receipts and gated HF access.",
      "task_refs": []
    },
    "RI-261230-27": {
      "required_outcome": "Monitor reproducibility & future-pilot prerequisites in M4: GD-A5/A6 flag/revision normalization (5122), Tinker Cookbook recipe-level StableReinforce math disclosure (5147), and folding 1/8-steps continual-LoRA budget ablation (5125) into the next sequential LoRA RL pilot.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M4 with zero standalone churn.",
      "task_refs": []
    },
    "RI-261230-28": {
      "required_outcome": "Record all 7 exact KB re-encounters (5 Wave-0 + 2 Wave-1) in K1 without minting duplicate intake IDs.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB.",
      "task_refs": []
    },
    "RI-261230-29": {
      "required_outcome": "Record custody manifest in K2: 28 ColabFold extras retained in extras/colabfold/, 3 transient arXiv-429 Wave-1 companions deferred, BIFOCAL 15-page pdf_fallback, intake-5123 verified narrow-partial waiver (parser fixed in T17), and 2 inline External Content Quarantine sources.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only custody receipt K2.",
      "task_refs": []
    },
    "RI-261230-30": {
      "required_outcome": "Keep MITNC-1.0 ('MIT + No Claude', alesha-pro/llm.asm 5080/5081) strictly Codex-isolated with zero Claude exposure and zero verbatim code/ASM copy into public MIT/Apache repos (note: CC-BY-NC-4.0 weave-8b-v0.1 5093/5094 and BEER-WARE colabfold-* are CLEARED for our non-commercial personal research lab per operator ruling 2026-12-30).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit MITNC-1.0 ('No Claude') boundary D1; CC-BY-NC-4.0 and BEER-WARE cleared for non-commercial lab use.",
      "task_refs": []
    },
    "RI-261230-31": {
      "required_outcome": "Decline direct dependency on foreign-ISA/closed-platform artifacts: sglang #58747 FP8 gfx950 MI355X Triton kernel (MI210 gfx90a has no native FP8 MFMA), Tundra Windows CUDA sm_86 binaries (5076..5079), CUDA/vLLM-only MiniCPM-o server stack (using MIT llama.cpp-omni in P8 instead), and hosted server-side Tinker StableReinforce service (5119).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit hardware/platform dependency decline D2.",
      "task_refs": []
    },
    "RI-261230-32": {
      "required_outcome": "Decline adopting closed Supermemory Learner-1 model weights (5112), decline treating pplx-decider-flash-v1.{2,3} model cards as PreCogKV sender documentation (cards contain zero KV-splice specs), and decline blind full-codec KVarN KV replacement ahead of plain Q4_0/Q8_0 exact-tail isolation (prior Tundra KV A/B showed no gain and KVarN4 regressed prefill -20.27%).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit empirical/provenance decline D3.",
      "task_refs": []
    },
    "RI-261230-33": {
      "required_outcome": "Decline redundant nanoattention v0.3.92 loop-sidecar/layer-ablation tracks superseded by P4 & SPEC-DSPINE2-LITE-TRIGGER-1, decline hosted cloud RL runs outside local/Colab allowance, and decline online live rubric mutation during active E24 AutoPilot trials (AutoClimb strictly offline behind frozen actor in P12).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit duplication & live-stability boundary decline D4.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-HIP-MMQFEW-AND-SMALLK-CDNA2-1** [inference] Cherry-pick upstream MIT `llama.cpp` `#33411` (`333ab2e` CDNA `mmq-few` + `mma.cuh` `tile_blocks` replacing hardcoded 64 lanes with `ggml_cuda_get_physical_warp_size()`) and `#36163`/`#34982` (`cf8334d` single-iteration runtime-K `small_k` + env-gated `Q4_K`/`Q5_K`/`Q6_K`/`IQ4_NL`/`MXFP4` dense `bs=1` extension, preserving tuned CDNA2 `mmq-q8-skinny` and `akm-cdna2-q8-b1-eight-warp-four-row` paths) onto an experimental `v14.2.3` branch (`intake-5074`/`5075`/`5135`), and ABBA-benchmark `ne11 in [1,16]` on MI210 `gfx90a` with KLD gate (`<=0.001`) — done when: paired ABBA throughput + KLD receipt and per-type exclusion list are filed in `epyc-inference-research` with GO/DROP verdict (sealed production kernel store untouched) [owner: S1]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1** [inference] Make `gv_fattn` split sizing window-aware (`min(P, W)` starting at `P - W` plus left-window bound on draft tiles per `sglang #46648`/`#58747`, `intake-5134`/`5087`), audit DFlash2 small-M GEMM launches on MI210 `gfx90a` against the `64 KiB` LDS cap (two pipeline stages for largest tiles per `sglang #62608`, `intake-5133`), and profile `selector_top_k` share on `gfx90a` (fusing top-k+merge with stable tie parity only if material) — done when: experimental MI210 `gfx90a` profile + window-aware split-KV parity/speedup receipt is filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-GDN-WY2-CHAIN-AND-L2-CHUNK-1** [inference] Port Apache-2.0 `sglang #62804` (`138122f`, `intake-5082`) 2-step register-fused WY chain (`delta_rule_chain_wy2`, reading `[D,D]` state once per two MTP verify tokens) and sweep L1d/L2-resident `CHUNK_SIZE` (`32` vs `64`) + `Dv`-split (`NV=1/2/4`) inside experimental `ggml-cpu/ops.cpp` `GATED_DELTA_NET`, ABBA-benchmarking strictly against existing `ggml_compute_forward_gated_delta_net_{colshard,chunk,rowtile}_avx512` on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`) — done when: parity (`max_abs <= 1e-4`) and ABBA MTP-verify + long-prompt TTFT receipt vs existing AVX-512 GDN paths are filed in `epyc-inference-research` [owner: S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-TUNDRA-EXACT-TAIL-Q4Q8-1** [inference] Isolate a rolling exact FP16 recency tail (`128`/`512`/`1024` tokens) on existing `Q4_0` and `Q8_0` KV caches (`intake-5076`/`5137`, MIT — before porting any KVarN codec, respecting prior `V142-SLEEK-GDN-TILE-AND-TUNDRA-KV-AB-1` no-gain baseline), extending per-slot ring & committed-boundary contracts, and benchmark full-vocab KLD (`<=0.01` gate) plus prefill/decode overhead on Qwen4-35B-A3B (MI210 + Cool-48T) — done when: paired exact-tail KLD + throughput receipt with GO/DROP gate for full KVarN (`M2`) is filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1** [inference] Prototype fixed-shape 16-node `PASTree-16` ancestor-mask verification on unchanged DFlash2 weights (`~0.87 MiB` extra, testing explicitly against our Dec-25 INF-50 tree-policy DROP counterevidence; `intake-5078`/`5079`/`5138`, MIT), paired with Tundra `v0.2.1` fixed-order F32 RMSNorm/residual serial-vs-grouped invariance checks across verification widths `1..16`, `df2_select_tree16` shared-memory lifetime audit, and packed `Q4_K` embedding row-gather vs ubatch VRAM audit (`intake-5077`) — done when: MI210/Cool-48T parity, invariance, VRAM, and ABBA throughput receipt vs live linear DFlash2 chain is filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1** [inference] Instantiate `SPEC-DSPINE2-LITE-TRIGGER-1` on Qwen4-35B-A3B (`36.26%` long-lag cliff) via a `BIFOCAL` prototype (`intake-5102`): retain the `2,048` near private ring and add up to `496` far slots read from target QSA-layer K/V selected by target attention mass (refresh stride `s=4`), plus record drafter private KV bytes and draft-KV init ms at `32K`/`64K`/`128K` on experimental MI210 `v14.2.3` (`:8083` untouched) — done when: long-lag acceptance-recovery A/B and 32K/64K/128K draft-KV memory/init budget receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-RELAYSPEC-CLOSEDFORM-AND-FLASHLIGHT-AK-1** [inference] Zero-Colab-CU Cool-48T (`HIP_VISIBLE_DEVICES=-1`) double diagnostic on Qwen4-35B-A3B DFlash2: (a) capture paired 5-tap features on `~1,024` E23 trajectories via `df2_feature_dump` and fit closed-form norm-weighted ridge linear maps `W_i` (`RelaySpec`, `intake-5101`, CC-BY-4.0) in front of frozen `fc` to gate optional `<=1 G4-h` Colab AUF training (`M1`); (b) log paired per-position conditional acceptance `A_k` and all-K-accepted fraction (`FLASHLight`, `intake-5103`) comparing draft precisions `Q8_0` vs `Q4_K_M` under the same verifier — done when: closed-form ridge acceptance delta and paired `A_k` suffix-decay receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1** [inference] Zero-training hardware preflight for Apache-2.0 `PreCogKV` (`intake-5097`..`5100`) on frozen `Qwen4-35B-A3B` (`NativeMapperV3-8L`, `328.1 MiB`) and `Qwen3.8-Flash-Next` (`NativeMapperV3-6L`, `316.7 MB`): measure 4B dense sender (`BF16`/`Q8_0`) + mapper prefill latency vs native receiver prefill on MI210 & Cool-48T; conditional on `>=1.5x` speedup (and gated HF sender check per `intake-5131`/`5132`), add default-off `/internal/swat` (`prepare/generate` via `llama_state_seq_set_data_ext` re-RoPE + Hadamard `Q8_0` + GDN state) on an experimental branch and replay the 120-Q doc-only suite (`PRECOG_EXACT_ID_GUARD`) — done when: hardware prefill-ratio receipt (and conditional SWAT seam parity/accuracy receipt) with GO/NO-GO verdict is filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-STATE-SEQ-NEGATIVE-PATH-INTEGRITY-1** [non-inference] Port `TensorFold #12032` (`intake-5130`, Apache-2.0) negative-path integrity unit tests into `llama.cpp` `state_seq` load and `.kvpc` restore (pairing with shelved `KRN-KVPC-DISK-SPILL-CAP-1@a73b55a85`): truncated file, trailing garbage bytes, model-shape mismatch, symlink target, and FIFO target, asserting every failure leaves the sequence cleanly restored or fully cleared — done when: CPU unit-test suite passes (`100%` green on Node 1 `HIP_VISIBLE_DEVICES=-1`) on an experimental `llama.cpp` branch with commit SHA logged [owner: S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-BRACE-CONFORMAL-KEEP-SELECTOR-1** [non-inference] Implement offline `BRACE-KV` (`intake-5104`/`5136`, CC-BY-4.0 / MIT) risk-controlled per-request KV keep selector over GateSight grid `{0.3, 0.4, 0.5, 0.6, 0.75, 1.0}` on existing Qwen4/Qwen3.8 long-context evaluation logs: label stable budget requirement `B*` (tolerance `max(1, 2%)`), fit per-keep logistic release scores on 15 cheap prompt features, and add Bonferroni Clopper-Pearson joint `(UA <= alpha, P[L>10] <= beta)` certification (reusing `serving_gate` Clopper-Pearson helper) with `FullKV` fallback when infeasible — done when: offline calibration + held-out KV-savings vs tail-loss receipt and targeted unit tests pass in `epyc-orchestrator`/`epyc-inference-research` [owner: S3+S2]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **KRN-LES-DS41F-LOOKAHEAD-AND-PREFILL-SPLIT-1** [non-inference] Offline CPU-only trace & crossover analysis (`HIP_VISIBLE_DEVICES=-1`): (a) score OpenBMB `LES` (`intake-5139`, MIT) cross-layer router lookahead (`layer L` hidden state through `layer L+1` router) and decode-expert cache hit rate over a 200-prompt `DS41F-1214` router trace; (b) extend `layer_us` replay cleanly to prefill token/expert fan-out, activation-gather/launch cost, requantization-boundary tails, and independently authored direct-unpack vs decode-once row-reuse crossover (strict `MITNC-1.0` clean-room firewall: ZERO code/ASM/test reuse from `intake-5080`/`5081`) — done when: DS41F lookahead hit-rate receipt (`>=75%` gate for `M2` resident-first hybrid MoE) and clean-room prefill/row-reuse crossover report are filed in `epyc-inference-research` [owner: S2]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1** [non-inference] Pure-CPU speech & duplex CUA dual deliverable: (a) wire declarative session-level `DuFlex` (`intake-5141`, Apache-2.0) rule profiles (step-in, wait, interruption handling -> `barge_in` / `live_steering` / `turn_queue`) into `src/cua/android_cua_duplex.py` with targeted unit tests; (b) add an offline Apache-2.0 `TinyASR` (`intake-5110`/`5111`) C-API `Transcriber` comparator with pinned runtime commit, model SHA-256, and decoder beam against frozen WAV anchors vs live Whisper `:9000` (gating Android streaming in `M3`) — done when: DuFlex unit tests pass in `epyc-orchestrator` and offline TinyASR WER/RTF/RAM comparator receipt is filed in `epyc-inference-research` [owner: S3]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **MM-MINICPMO55-LLAMACPP-OMNI-MI210-SMOKE-1** [inference] Run a bounded smoke build of MIT `tc-mb/llama.cpp-omni` (`intake-5109`/`5140`) with `GGML_HIP=ON` (`gfx90a`) and Zen 5 AVX-512, loading Apache-2.0 `openbmb/MiniCPM-o-5_5` GGUF (`Q8_0`/`Q4_K_M` + F16 audio/vision/tts/token2wav sidecars; `intake-5107`/`5108`) on one MI210 to measure `FcDuplex` 1 s unit latency, VRAM footprint, and audio/vision sanity vs our live `:9000 -> LLM -> :9002` cascade and `:8086`/`:9003` — done when: MI210/CPU smoke receipt with GO/HOLD verdict for `M3` (`UFH-DUPLEX-OMNI-FRONTEND-AB-1` & `VL-MINICPMV47`) is filed in `epyc-inference-research` [owner: S2+S1]"
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-DECLARED-SLOT-SCHEMA-AND-CHECK-BEFORE-ACT-1** [non-inference] Harden `epyc-orchestrator` write-time memory reconciliation (`orchestration/repl_memory/` & `src/typed_decisions/memory_write_record.py`): (a) add an optional declared slot schema (`canonical_predicate`, `aliases`, `cardinality: single/multi` — `multi` coexists, `single` supersedes, undeclared stays open-world; `intake-5105`/`5142`); (b) extend `ProvGauge` with write-side declared-slot/lost-list/stale-single metrics plus a `check_before_act` guard blocking tool execution when inputs depend on a disputed/stale/in-session-changed memory fact (with rollback pointer); (c) replay logged proposals under `same-slot`, `links-only`, `keep-all`, and `newer-wins-on-flag` rules (`Vayl` Table 5/6) with ID-preserving duplicate/conflict review records (`intake-5093`/`5094`) — done when: targeted pytest + ruff pass and offline reconciliation replay receipt is filed [owner: S3]"
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-WEAVE-8B-RELATIONAL-REPLAY-1** [inference] Evaluate `eltokh7/weave-8b-v0.1` (`intake-5093`/`5094`, `CC-BY-NC-4.0` explicitly permitted for our non-commercial personal research lab per operator ruling 2026-12-30) on Colab S4 (or MI210) as an offline set-to-graph auxiliary scorer over frozen top-k `MemRL` / `SkillBank` candidate sets: compare duplicate/conflict adjudication against current semantic-plus-Q selection while preserving Q as learned utility, plus room-coverage, permutation/swap invariance, and ranking-cycle diagnostics — done when: offline duplicate/conflict precision-recall and cycle/invariance receipt is filed in `epyc-inference-research` [owner: S4+S3]"
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-SHADOW-OPS-PARAPHRASE-DEDUP-AND-MEMSP-PROBES-1** [non-inference] Pure-CPU shadow memory & probe suite in `epyc-orchestrator`: (a) add shadow-only `EXTEND`, `DERIVE` (multi-parent), and optional `forget_after` ops plus a Learner-1 corruption perturbation gate (`drop`/`invent`/`swap-people`/`hedge` must score `< ref`, `intake-5112`); (b) add an `N=30` paraphrase-restatement dedup harness (`compatible()` callback) over `ScopedSlotLineageStore.observe` for `DS41F`/`Qwen4` traces (`intake-5095`); (c) port Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) Eq.-6 debiased between-branch variance `d(q)` and blind-reader recall-probe verification gates over EO `session_log` segments (gating `M1` Colab MemSP training) — done when: targeted pytest + ruff pass and offline probe discrimination receipt is filed (`0.00 CU` Colab) [owner: S3]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **ORCH-OBS2ACT-HANDOFF-AND-SKILL-PROMOTE-GATE-1** [non-inference] Port `Obs2Act` (`intake-5106`) patterns into `epyc-orchestrator`: (a) add typed per-subtask handoff records (`goal`, `key_observations`, `decision`, `actions`, `verification_outcome`) in `workspace_state` / `src/routing/delegation_handoff_fidelity.py` passed downstream in place of raw transcripts for delegation and CUA duplex episodes; (b) enforce a replace-only-if-validated promotion gate in `orchestration/repl_memory/skill_evolution.py` requiring clean sandbox execution plus triggering-failure fix or lower turns/tokens at non-inferior success (else retain parent revision) — done when: targeted pytest + ruff pass and token-cut replay fixture passes [owner: S3]"
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **GOV-OPERATOR-RULINGS-LEDGER-AND-FALSIFIER-LINT-1** [non-inference] Governance & intake-tooling hardening in `epyc-root`: (a) create a Git-backed verbatim operator rulings ledger (`gbasin/rulings` MIT format: `verbatim`, `question`, `options_shown`, `source_pointer`, `status`, `supersedes`, `intake-5096`) with commit-hash integrity check in `task_lint.py` so resolved `[operator-decision]` boxes cite an immutable ruling; (b) add optional cheapest-falsifier pre-experiment ranking rubric (`intake-5129`) to Stage-3/AutoPilot selection; (c) fix `scripts/vidya/html_sidecar.py` so static project pages with optional JS figure fallbacks (like `intake-5123`) are not falsely tagged `challenge_wrapper` — done when: targeted pytest + `task_lint.py` + `html_sidecar` regression test on `intake-5123` pass [owner: S5+S0]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-ASSAY-LINEAGE-EXPOSURE-AND-PROOF-CUSTODY-1** [non-inference] Extend Assay/AutoKernel receipt & fixture contracts in `epyc-inference-research` (non-overlapping with `AKX-ASSAY-HIP-REPLAY-AND-TAX-OBJECTIVE-1`): bind build-freeze time, dev-pool exposure history, exact requested-item/scorer/binary lineage, target-clustered failure-inclusive success share (`intake-5088`/`5092`), separate `first_attempt` vs `eventual_pass` columns (`intake-5145`), Noether proof-custody semantic trust ledger (`intake-5086`), and frozen tail-sensitivity (`opt-028` 5x2050-style) + prime-dimension + causal-mask/rotary-index boundary fixtures (`intake-5083`/`5084`/`5116`/`5146`, strictly clean-room authored) — done when: schema + fixture + proof-custody unit tests pass (`pytest` + `ruff`, `0.00 CU` Colab) [owner: S1+S3]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-RESIDENT-ABA-AND-FORUM-LIFECYCLE-1** [non-inference] Add ordered A-B-A cold/resident/batch replay contract (typed device baselines, seed precedence, failed-middle-job isolation, shape-change recapture; `intake-5091`, clean-room authored) plus typed `proposed/claimed/measured/retracted` campaign forum lifecycle events with authenticated producer identity and non-mutating ambiguous-send replay reconciliation (`intake-5089`) into AutoKernel/Assay harnesses — done when: targeted pytest + ruff pass with synthetic failed-middle-job and ambiguous-send replay fixtures green [owner: S1+S3]"
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-AUTOCLIMB-GEPA-RUBRIC-AND-RSI-TRANSFER-1** [non-inference] Offline AutoPilot/GEPA & RSI-Galaxy upgrades in `epyc-orchestrator` (`scripts/autopilot/species/gepa_optimizer.py`, `eval_tower_rubric.py`, `HarnessRegistry`; zero live mutation during active E24 AutoPilot): (a) add `AutoClimb` (`intake-5117`) offline versioned contrastive rubric evolution (variance-ranked mixed-outcome buffer, bounded propose/consolidate edits with criterion anchoring, held-out cross-family + length/position/claim-without-test judge validation against frozen actor, plus Linux CUA replay hook); (b) extend `RSI-Galaxy` local evaluation (`intake-5127`) with trace-driven selected-module revisions, private scalar-only grading, and frozen second-backbone transfer cost accounting — done when: targeted pytest + ruff and offline frozen-actor rubric/transfer replay pass [owner: S3]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-SANDBOX-STATEFUL-FORK-AND-MN-IMAGES-1** [non-inference] Build clean-room stateful sandbox primitives in `epyc-orchestrator` (`src/cua/linux_sandbox_harness.py`, `src/repl_environment/exec_sandbox.py`; `intake-5128` External Content Quarantine): (a) attach deterministic filesystem/process checkpoint-restore-fork feeding open `DM-REPLAY-GAP-BRANCHING-EVAL-1` (reusing `BranchCaptureRecord` and CUA generation checks); (b) extend CUA workspace manifests with independently pinned task-environment and agent-harness image layers (`M+N` composition) plus read-only dataset mounts — done when: targeted pytest + ruff and fork-divergence isolation unit tests pass [owner: S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1** [non-inference] Zero-CU Colab S4 trainer & promotion-gate hardening in `epyc-inference-research` BEFORE any future RL/ES run: (a) add selectable `delete`/`cap-all`/`M`/`TAM` sign-aware importance-ratio capping (`v=log pi_old + H_old`, cap `min(rho, 2)` when `A*v < 0`) + per-step deletion ledger (`intake-5120`), `k1`/`k3` sampler-learner KL (`beta=0.01`) + token/checkpoint/sequence provenance hash (`intake-5119`/`5147`), and reference-mixed proper-scoring log-score reward with dated cutoff split (`intake-5118`) to the GRPO trainer; (b) add large-k `pass@{1,4,16,64}` RLVR coverage-boundary gate (`intake-5126`) + closed-book PopQA/EntityQuestions 5-bin tail audit (`pass@16` + sharpening index `beta`, `intake-5120`); (c) amend held CDOPD ES v3 spec with 3-point sigma screen `{0.3x, 1x, 3x}` + variance freeze guard and add CPU norm-scaled LoRA neighborhood perturbation probe (`intake-5125`) — done when: targeted pytest + ruff and synthetic CPU audit fixtures pass (`0.00 CU` Colab) [owner: S4+S2]"
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **EVAL-SELFFORGE12B-AND-LATENT-GEOM-PROBE-1** [inference] Bounded zero-Colab-CU local screens: (a) resolve Gemma base license/export hashes for Apache-2.0 `SelfForge-12B-Dense` Gen-8.2 attention LoRA (`intake-5115`), verify adapter-toggle conformance, and run an isolated patch-and-test coding comparison vs live `:8070`/`:8083` on frozen prompts; (b) build a tiny CPU reference for `Geometric Decomposition` (`intake-5121`..`5123`: centered principal mass, spectral gap, residual spectral entropy, local orthogonal displacement across pooled-sentence & final-token views) over existing `ESC`/`PreCogKV` traces to gate any future `GD-A4` training (`M1`) — done when: SelfForge-12B transfer verdict and CPU geometric-decomposition diagnostic receipt are filed in `epyc-inference-research` (`0.00 CU` Colab) [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-DF2-RELAYSPEC-AUF-MAPS-1** [inference] Run an unblocked `<=1 G4-h` (`~12 CU`) Colab S4 pilot reusing `colab_df2_ft1_qwen4_realign.py` with a maps-only parameter group (`5` identity-initialized per-tap linear maps `W_i` in front of frozen `fc`, everything else frozen; `RelaySpec`, `intake-5101`) trained with accept-until-fail (AUF) loss against our frozen Qwen4-35B-A3B target trajectories — done when: Colab receipt (CU spent, AUF loss curve, exported linear maps + held-out acceptance delta vs frozen DFlash2) is filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-MEMSP-QWEN3-4B-REPLICATE-1** [inference] Replicate the Apache-2.0 `Memory Self-Play` (`intake-5113`/`5114`) `Qwen3-4B` reference run (`K=4`, `n=4`, `25` steps, `beta=0.40`) on Colab S4 GPU, then evaluate base vs MemSP checkpoint on our `973`-question locked LoCoMo split via EIR `run_locomo_deltamem` — done when: Colab training/CU receipt and paired 973-question LoCoMo accuracy/token-budget delta are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-FLASHLIGHT-QSD-ROTATION-1** [inference] Run a Colab S4 pilot learning a `FLASHLight` (`intake-5103`) Cayley-parameterized residual rotation plus `5` per-source scales and clip ratio at the multi-layer feature projection for our DFlash2 drafter using the QSD prefix-product overlap loss against a quantized target verifier — done when: Colab CU/training receipt and held-out per-position `A_k` + mean accepted-length delta vs unrotated quantized draft are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-RLVR-BOUNDARY-REPLAY-QWEN3-4B-1** [inference] Re-run our closed TILDA pilot's `base`, `GRPO`, and `SDPO` checkpoints (`Qwen3-4B-Thinking-2507`, 150-item GSM8K held-out, seeds `42`/`137`) on Colab S4 at **`n=64`** rollouts per item (`intake-5126`) to measure unbiased `pass@{1,4,16,64}`, per-item accuracy histogram, and base-only vs arm-only solve fractions — done when: Colab replay receipt testing whether `k=4` gains (`GRPO 54.33%` vs base `46.67%`) invert at `k=64` is filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-ARC-FFN-ROUTING-PROBE-1** [inference] Replicate the `A4.T12` linear-probe protocol (`intake-5124`, *What Transformer FFNs Never See*) on Colab S4 against a frozen Qwen-family checkpoint (`eager` attention, `output_attentions=True` across early/mid/late layers): compute per-head routing statistics `r_i = [max, entropy, ...]` and quantify FFN routing blindspot recoverable via lightweight RA-FFN summary injection — done when: layer-by-layer linear-probe R^2/accuracy and RA-FFN signal receipt is filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-GEOM-DECOMP-LATENT-SFT-1** [inference] Normalize the `Newiz430/Geometric-Decomposition` (`intake-5121`/`5122`) triple-hyphen seed flag, pin repo revision `040ffd907ba6` + DeepSpeed CoT-SFT config (`GD-A6`), and run a matched Colab S4 ablation (`answer-distill` vs `principal-only` vs `orthogonal-only` vs combined `L_GD`) on frozen `Qwen3-0.6B`/`Qwen3-4B` holding base checkpoint, train-token budget, latent count (`6`), and verifier constant — done when: paired MATH/NuminaMath-CoT pass@1 + CU receipt is filed in `epyc-inference-research` [owner: S4]"
    }
  ]
}
```
