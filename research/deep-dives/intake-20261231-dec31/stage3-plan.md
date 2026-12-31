# Stage 3 Research-Intake Plan — 2026-12-31 (`intake-20261231-dec31`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`54` deeply dived entries** (`intake-5148`..`5201` across Waves `k=0..2`) + **`5` exact KB re-encounters** (`K1`, zero duplicate IDs) and **`25` surgical, non-overlapping tasks** (**`11` pure-CPU `[non-inference]`** immediately dispatchable by `S0` + **`8` local MI210/Cool-48T `[inference]`** + **`6` unblocked Colab S4 `[inference]` training pilots** totaling `~19–27 G4-h` / `~235–335 CU` out of **`3,349.78 CU` available**, per `RULING-20261230-001`) across **`15` immediate work packets (`P1`–`P15`)** plus `M1`–`M4`, `K1`–`K2`, and `D1`–`D4` — reconciling all **35/35** operator steering items.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Canonical Snapshots** | `intake-20261231-dec31` · `epyc-root@50815bb4d` · `epyc-orchestrator@7e4d504cd` · `epyc-inference-research@7fbfde47b` · `llama.cpp@v14.2.3` (`production/gpu`) · Colab S4 balance **`3,349.78 CU`** |
| **Corpus Scope (3 Sweeps -> Saturation)** | **`54` fresh deep-dived entries** (`intake-5148`..`5201` across `24` Stage-2 workers): **Wave `k=0`** (`27` entries), **Wave `k=1`** (`17` companions), **Wave `k=2`** (`10` companions + `4` re-anchored GitHub `/issues/` via `gh api`) -> clean saturation at `k=2`! Plus **`5` exact KB re-encounters** (`K1`: `5089`, `4898`, `5093`, `5094`, `5015` — zero duplicate IDs, while Daniele's requested standalone experiments for Items 9–11 ARE filed in `P7` & `P8`). |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — **`0` errors**, **`0` waivers**, `0` capability drift, `0` wrapper false positives (confirming our Dec-30 `html_sidecar.py` fix!). `report_sha256`: `29480f36f5bc3013d01fc3b801a0cb1aee2473af545275032378b0de753a469b` · file SHA-256: `c9261902058719430d1cf38bf8680725fafc1aa03c988c4d0e8554348449b4f3` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol medium`, `16` shards — 100% `MITNC-1.0` compliant!)** — **`593 / 593` anchored claim groups**: `453` entailed, `140` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `a3fcd07a2c4f5c4cc4973a8e9ab569813e07931ec085e2d58bf64de40f4e1f4d` · `inputs_sha256`: `14a1217e8826d751feca231df85f26085d1de9f31a5da1db030baf4a38929bb5` |
| **License Firewalls (`D1` & `RULING-20261230-001`)** | **`MITNC-1.0` ('MIT + No Claude') + `OptiQ-RG-1.0` (100% Codex-isolated across Stage 2 & SC76, ZERO Claude exposure, ZERO code/formula copy):** `srose69/optiq` (`5172`/`5184`) -> `P5` uses MIT `Tundra@ae38e0d2` (`5171`) only. **`license: other` (100% Codex-isolated, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution):** `kernovantresearch/pansophia` (`5197`). **`CC-BY-NC-4.0` / `BEER-WARE` (cleared for personal non-commercial lab per `RULING-20261230-001`):** `Weave-8B` (`5093`/`5094` -> `P8`), `ColabFold` (`5089` -> `P7`). Verified MIT/Apache-2.0: `llama.cpp`, `sglang`, `vllm`, `ROCm/aiter`, `GGUFlash`, `Tundra`, `tinyasr-server`, `SwarmChat`, `letta-code`, `harness-conjugacy`, `EviMap`, `MambaMolt_Code`, `low-rank-eval-catastrophic-forgetting`. |
| **Compute & Colab Budget Split (`25` Tasks)** | **`11` Pure-CPU `[non-inference]`** (`0.00 CU`, zero GPU / zero `48-95` — immediately fanout-eligible across `S3`/`S2`/`S1`/`S5`!) · **`8` Local MI210 / Cool-48T `[inference]`** (`0.00 CU` Colab, sealed `v14.2.3` untouched!) · **`6` Unblocked Colab S4 `[inference]` Training Pilots** (`P13`–`P15`: **`~19–27 G4-h` / `~235–335 CU`** `<10%` of **`3,349.78 CU`** available, plus `P12` `0-CU` prep enriching already-open `COLAB-SDPO-LORA-STACK-PILOT-1`; `M1` keeps items #31–#35 at `0.00 CU`). |
| **Compression Ratio** | `90` raw worker ledger items across `54` entries -> **`15` Immediate Work Packets (`P1`–`P15`, `25` paste-ready tasks)** + **`4` Durable Monitors (`M1`–`M4`)** + **`2` Knowledge-Only (`K1`–`K2`)** + **`4` Explicit Declines (`D1`–`D4`)**. |

### Top Grounded Findings from Live `origin/main` Inspection & 3 Stage-2 Sweeps
1. **Operator-Requested Standalone Experiments Explicitly Preserved (`P7` & `P8`, NOT Dropped as Duplicates!):** Although `CHAT.md` (`5089`), `nanoclimb` (`4898`), and `weave-8b-v0.1` (`5093`/`5094`) already exist in the KB (`K1`), two high-priority operator experiments remained absent at `epyc-root@50815bb4d`: (a) **`P7` (`SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1`)** builds Daniele's standalone operator-startable swarm benchmark reusing `BUS_PROTOCOL.md`, `swarm_relay_dov.py`, and `agentv_forum_lineage.py` + `SwarmChat` `PolicyGate`/`wait()`/`ProgramBench` TOML + `Letta` mention-only wake across BOTH **(A) disjoint-hardware goodput** (`MI210 + EPYC NPS4`) AND **(B) hard-task PLUMB-integrator swarm escalation vs NanoClimb clean-context vs restarted single vs best-of-k** at matched `WeightedTokenLedger` budgets; (b) **`P8` (`MEM-WEAVE-PREREASONING-GRAPH-PASS-1`)** runs the untested 50–200 snippet pre-reasoning relation-graph pass (inference-only, without reopening dropped memory-selection replacement).
2. **Three Upstream Kernel & DFlash2 Waves Grounded Against Live `v14.2.3` (`P1`–`P4`):** Wave-1/Wave-2 expansion of `llama.cpp #33537`, `ROCm/aiter #10113`, and `vLLM #72723` uncovered critical implementation caveats: our fork still calls `llama_encode(ctx_dft)` (so `#33537` keeps the encoder flag while porting `inp_out_ids` slicing + `#35740`/`#31156` child-scheduler arenas + `#35503`/`#35501` optional full-block geometry); `ROCm/aiter #10116`/`#9075` exposed an illegal memory access on odd-N router shapes (`N=513`) and an eager-vs-HIP-graph host-time inversion (`34-71 us` eager vs `4.4 us` graphed) that AutoKernel must time separately; and `vLLM #77160`/`#77712` proved host-KV batching must certify `p99.9` inter-token gaps under aligned block fills (with a `64 MiB` cap) rather than mean throughput alone.
3. **STITCH Upgrades to Zero-CU CPU & EviMap Maps Directly to Our Live Qwen3.8 Stack (`P10`–`P11`):** `intake-5166` established that STITCH's 740K-parameter pre-execution step-error causal transformer trains in **~22 minutes on a single CPU core** (moving Item 29 from `1–2 G4-h` Colab to immediate `0.00 CU` CPU in `P10`, while strictly banning zero-shot `AgentSlips` import which fails real-trace transfer). `intake-5165`/`5180`/`5181` (`EviMap`, MIT) was evaluated directly on **`Qwen3.8-27B` + `Qwen3.8-Flash-Next`** — its Eq.-8 leader rerun-before-accept and Eq.-9 strict fix credit drop cleanly behind a default-off AutoPilot/AutoKernel flag (`P11`) with zero `E24` disruption.
4. **Aggressive, Unblocked Colab S4 Program (`P12`–`P15`, `~19–27 G4-h` / `<10%` of `3,349.78 CU` Available):** Following `RULING-20261230-001` and Items 23–35, `P12` hardens **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** with uniform `r=16` default, 4-stage decontamination, and `A/B/N` retention scoring (`5169`/`5182`, zero duplicate GPU box), while `P13`–`P15` queue all **6 unblocked Colab S4 pilots** (`BIFOCAL` anchor residuals, `SelfForge` Qwen repair LoRA, `Learner-1` memory writer [gated on verifier mutation tests], `RSI-Galaxy` multi-trial-filtered distillation, `AutoClimb` SDPO rubric RL, and `StableReinforce + TAM vs SDPO` 4B ablation) — while preserving all holds (`PHOTON-27B`, `DS41F-1214 DFlash2`, blocked Qwen4 own-harness RL) and never repeating the 6 dropped Dec-30 pilots (`M1`).
5. **Strict `MITNC-1.0` License Firewall Verified Across All 3 Sweeps (`P5` & `D1`):** Pre-scan caught `srose69/optiq` (`MITNC-1.0` 'MIT + No Claude' + `OptiQ-RG-1.0`) and `kernovantresearch/pansophia` (`license: other`) before any Stage-2 worker launched; all Stage-2 analysis and SC76 entailment checks ran 100% on Codex with zero Claude exposure, and `P5` implements companion tail metrics (`TV`, `CVaR-1%/10%`, `LDD`, `>=1 nat` confident flips) strictly clean-room from MIT `Tundra@ae38e0d2` (`5171`).

## Work Packets (`P1`–`P15` Immediate · `M1`–`M4` Monitors · `K1`–`K2` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1 | `adopt_component` | `handoffs/active/kernel-champion-and-promotion.md` | MI210 MoE Counting Sort & AITER Small-M LM-Head / CU-Tree Kernel Tuning |
| P2 | S1+S2 | `adopt_patterns` | `handoffs/active/speculative-decoding.md` | DFlash2 Buffer Slicing, Graph Arenas, GGUFlash Tape-and-Fold Invariance & Adaptive Width Replay |
| P3 | S1+S2 | `adopt_patterns` | `handoffs/active/kv-cache-program.md` | Layer-Major Pinned Host KV Mirror, Parked-Chat Archive & WaveFit Proportional Split-KV |
| P4 | S2+S1 | `adopt_patterns` | `handoffs/active/cpu-decode-roofline-program.md` | Zen 5 NPS4 Fused Reductions, Tundra AVX-512 CPU Lane & MambaMolt/GhostCake GDN State Screen |
| P5 | S2+S3 | `adopt_patterns` | `handoffs/active/quantization-and-low-bit.md` | Clean-Room Companion Quantization Tail Metrics (TV/CVaR/LDD/Flips) & Pansophia Heldout Audit |
| P6 | S3+S2 | `adopt_patterns` | `handoffs/active/speech-and-multimodal.md` | TinyASR Engine-v2 Domain Hotword Boosting (<=2,000 Terms) & Frozen-WAV Comparator |
| P7 | S3+S1 | `adopt_patterns` | `handoffs/active/harness-program.md` | Standalone Operator-Run Swarm Architecture Benchmark (Letta vs ColabFold vs NanoClimb) |
| P8 | S3+S4 | `worth_investigating` | `handoffs/active/memory-program.md` | Weave-8B Pre-Reasoning Context-Graph Pass (50-200 Snippets Offline Paired Test) |
| P9 | S3 | `adopt_patterns` | `handoffs/active/harness-program.md` | Harness Conjugacy Design Checks: Policy-Outside-Snapshot, Portable Save/Restore & Plan IR Codec |
| P10 | S3 | `adopt_patterns` | `handoffs/active/routing-program.md` | Reversibility-Aware Tool Cascade (RASC), Token Arbitrage Mid-Turn Replay & CPU-Trained STITCH Error Detector |
| P11 | S3 | `adopt_patterns` | `handoffs/active/autopilot-program.md` | EviMap Measured Evidence Map, Leader Rerun-Before-Accept & Strict Fix Credit |
| P12 | S4+S3 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | COLAB-SDPO-LORA-STACK-PILOT-1 Uniform-Rank, Decontamination & Retention Prep (Enriching Open Box) |
| P13 | S4 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Wave A: BIFOCAL Long-Context Drafter & SelfForge Qwen Repair LoRA (~6-8 G4-h) |
| P14 | S4 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Wave B: Learner-1 Memory Writer (Mutation-Gated) & RSI-Galaxy Harness Distillation (~7-10 G4-h) |
| P15 | S4 | `adopt_patterns` | `handoffs/active/colab-training-program.md` | Unblocked Colab S4 Wave C: AutoClimb SDPO Rubric RL & Combined StableReinforce+TAM vs SDPO Ablation (~6-9 G4-h) |
| M1 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Conditional Colab S4 Monitors & Standing Holds (Steering #31-#35: 0.00 CU Until Triggered) |
| M2 | S1+S2 | `monitor` | `handoffs/active/kernel-champion-and-promotion.md` | Conditional Kernel & Serving Monitors (#35442 ISWA KV Types, GGUFlash INT8 Repack, MambaMolt/GhostCake C++ Ports, Tundra On-Demand Vision, #34126 5090 Breakdown) |
| M3 | S3 | `monitor` | `handoffs/active/harness-program.md` | Conditional Swarm, Harness & Evaluation Monitors (EviMap File-Growth Cap, ProgramBench Local Run, Pansophia Full-Blend Policy, Letta MemFS/Trust Gate) |
| M4 | S3+S4 | `monitor` | `handoffs/active/routing-program.md` | Methodological & Calibration Monitors (STITCH Optional GPU Scale-Up, RASC K-Sample Agreement, OptiQ Whole-Answer Overlap) |
| K1 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Knowledge-Only: 5 Exact KB Re-Encounters + 3 Wave-2 KB-Dup llama.cpp Issues Logged Without Duplicate IDs |
| K2 | S5 | `knowledge-only` | `handoffs/active/stack-lifecycle-program.md` | Knowledge-Only: Custody Notes (3 Unanchored Entries, 4 Re-Anchored GitHub Issues, Wave-2 Saturation Stop) |

## Detailed Immediate Work Packets (`P1`–`P15`, `25` Tasks)

### P1 — MI210 MoE Counting Sort & AITER Small-M LM-Head / CU-Tree Kernel Tuning
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1` · posture `adopt_component`)
- **Project decision:** Cut host-side MoE expert-gather overhead on large-expert models (Qwen4-35B-A3B, DS41F) and accelerate few-row BF16/F16 LM-head & odd-N MoE gate shapes on MI210 gfx90a.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 (ggml_cuda_mul_mat_id, mmf/mmvf) & AutoKernel tuning configs; intake-5148/5154/5185/5195 (MIT)` — Fork ggml_cuda_mul_mat_id still executes an O(E*T*k) host triple scan without GGML_ASSERT bounds, and AutoKernel lacks N-major LOAD_B_NK / exact-M smw+smbm probes, odd-N gate fixtures (N=513), and per-CU-count (104cu) tuning tables with eager-vs-graph dual timing.
- **Operational opportunity & benefit:** Backport upstream MIT #36189 two-pass counting sort + GGML_ASSERT into experimental v14.2.3; prototype LOAD_B_NK (num_stages=1) + exact-M scalar-FMA smw / 4x4x4 BF16 MFMA smbm probes on gfx90a and add arch/<N>cu tables + odd-N gate fixtures to AutoKernel. Faster MoE MUL_MAT_ID prefill/decode dispatch and lower MTP/DFlash2 few-row LM-head verification cost on MI210 gfx90a with full TBO parity.
- **Execution & rigor controls:** Experimental MI210 gfx90a branch + ROCm MUL_MAT_ID TBO + ABBA timing; sealed /mnt/raid0/llm/kernels/production untouched; 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-01`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **KRN-HIP-MOE-COUNTING-SORT-1** [inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA — done when: ROCm `MUL_MAT_ID` TBO passes `100%` and paired MI210 ABBA latency/tok/s receipt with GO/DROP verdict is filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1]
- **Immediate deliverable (`RI-261231-02`, owner `handoffs/active/autokernel-akx-program.md`):**
  - [ ] **AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1** [inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel — done when: `gfx90a` correctness/odd-N sweep, graph-vs-eager ABBA timing vs incumbent `mmf`/`mmvf`, and CU-tree unit tests are filed in `epyc-inference-research` [owner: S1]

### P2 — DFlash2 Buffer Slicing, Graph Arenas, GGUFlash Tape-and-Fold Invariance & Adaptive Width Replay
- **Primary owner:** `handoffs/active/speculative-decoding.md` (`S1+S2` · posture `adopt_patterns`)
- **Project decision:** Eliminate DFlash2 draft compute-buffer bloat & inject/draft graph rebuilds, achieve width-invariant lossless GDN speculative verification, and calibrate adaptive DFlash2/MTP width selection on live Qwen4 traces.
- **Pinned implementation gap:** `llama.cpp@v14.2.3 (src/models/dflash.cpp, llama-context.cpp, common/speculative.cpp) & 624 live MI210 Qwen4 traces; intake-5149/5151/5170/5188..5191/5198..5201 (MIT/Apache-2.0)` — DFlash2 draft graphs reserve full n_ubatch logits and overwrite cached graphs between inject and draft; HIP verification lacks fixed-order invariance & tape-and-fold GDN rollback comparators; and fixed n_max=7 ignores our 40.2% long-lag acceptance drop beyond 2,048 tokens.
- **Operational opportunity & benefit:** Port #33537 inp_out_ids slicing (preserving is_block & llama_encode), instrument inject/draft HIP-graph reuse (#35740/#31156) + optional --spec-draft-full-block (#35503/#35501); extend SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 with GGUFlash fixed-order reductions, tape-and-fold GDN rollback (__fmaf_rn), and (seed,pos) RNG; run zero-GPU replay of Tundra@d421e099 & #33429/#34109 ANS width control. Smaller DFlash2 VRAM footprint, higher HIP-graph reuse, bit-identical verification parity across widths 1..16, and empirical GO/DROP on adaptive DFlash2/MTP width before touching C++ runtime.
- **Execution & rigor controls:** Offline width replay is pure-CPU [non-inference]; C++/HIP ports run on experimental v14.2.3 branches with parity + ABBA gates; 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-03`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1** [inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B — done when: experimental MI210/Cool-48T draft-buffer MiB reduction, HIP-graph reuse counts, bit-exact greedy parity, and `d16K`/`d64K` ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`RI-261231-04`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1** [inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check — done when: MI210/Cool-48T width `1..16` invariance, tape-and-fold vs snapshot rollback latency/VRAM/parity, and stochastic sampling parity receipt are filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`RI-261231-05`, owner `handoffs/active/speculative-decoding.md`):**
  - [ ] **SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1** [non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty — done when: offline replay script, unit tests, and paired regret/expected-tok/s receipt with GO/DROP gate for any C++ runtime port are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2]

### P3 — Layer-Major Pinned Host KV Mirror, Parked-Chat Archive & WaveFit Proportional Split-KV
- **Primary owner:** `handoffs/active/kv-cache-program.md` (`S1+S2` · posture `adopt_patterns`)
- **Project decision:** Maximize PCIe Gen4 H2D/D2H bandwidth for MI210 host-RAM KV mirrors/archives without p99.9 tail stalls, and accelerate concurrent mixed-length quantized-KV decode on MI210.
- **Pinned implementation gap:** `llama.cpp fork HSF-5 host KV mirror (src/llama-kv-host-mirror.cpp) & ggml_cuda_fattn_parallel_blocks; intake-5152/5153/5156/5186/5187/5196 (Apache-2.0/MIT)` — Chunk-major host KV layouts fragment PCIe transfers across layers and can regress p99.9 inter-token gaps under aligned block fills; static split-KV schedules under-utilize MI210 CUs on mixed-length concurrent batches.
- **Operational opportunity & benefit:** Adopt vLLM #72723/#77195/#77160/#77712 + Tundra@cbae35ca rules in HSF-5 (gcd(page,row)-aligned layer-major slabs pinned on MI210-local NUMA node, pin-boundary-safe coalescing, whole-vs-chunked restore, planning microbench, aligned-vs-staggered p99.9 + 64 MiB byte cap); extend ggml_cuda_fattn_parallel_blocks with WaveFit proportional split counts, wave-rounded T_fix+T_run+T_red model, and atomic last-CTA merge. Higher PCIe Gen4 KV spill/restore throughput with bounded p99.9 ITL and higher MI210 effective KV bandwidth on concurrent long-context Qwen4/Qwen3.8 serving.
- **Execution & rigor controls:** Experimental MI210 + EPYC NPS4 branch with parity & ABBA p99/p99.9 certification; 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-06`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1** [inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band) — done when: PCIe Gen4 H2D/D2H GB/s, planning microbench, and aligned-vs-staggered `p99`/`p99.9` receipt are filed in `epyc-inference-research` [owner: S1+S2]
- **Immediate deliverable (`RI-261231-07`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KV-WAVEFIT-PROPORTIONAL-SPLITKV-1** [inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge — done when: MI210 `gfx90a` mixed-length batch parity (`FLASH_ATTN_EXT` TBO) and paired decode-latency/effective-BW ABBA receipt vs static split-KV on Qwen4/Qwen3.8 are filed in `epyc-inference-research` [owner: S1]

### P4 — Zen 5 NPS4 Fused Reductions, Tundra AVX-512 CPU Lane & MambaMolt/GhostCake GDN State Screen
- **Primary owner:** `handoffs/active/cpu-decode-roofline-program.md` (`S2+S1` · posture `adopt_patterns`)
- **Project decision:** Reduce Zen 5 NPS4 synchronization overhead, benchmark Tundra AVX-512 expert dispatch + KV-suffix borrowing, and screen low-rank vs host-pinned GDN state placement before any C++/HIP rewrite.
- **Pinned implementation gap:** `llama.cpp ggml-cpu/ops.cpp & Qwen3.6/Qwen4/DS41F CPU/hybrid decode paths; intake-5150/5155/5167/5168/5183 (Apache-2.0/MIT)` — Multi-group CPU reductions pay OpenMP barrier & local-copy overhead; DS41F/Qwen4 CPU lanes have not compared Tundra's AVX-512 VNNI/VBMI/BF16 dispatch or lazy compressed-KV borrowing; and GDN state memory pressure lacks an offline accuracy/bandwidth comparison of MambaMolt rank-8 factors vs GhostCake NPS4 host-pinned sparse rows.
- **Operational opportunity & benefit:** Port sglang #62929 single-region fused OpenMP + aligned cpu_pause peer sync + AVX512-BF16 convert + global-rank-ordered combine design and compare Tundra@735c6c37 CPU lane on Cool-48T; run pure-CPU offline MambaMolt (rank-8 HRC, FP32 Sigma, FP16 stochastic U/V, RWT instability gate) & GhostCake (minimum-byte cut, output-first deferred writes) roofline/accuracy screen. Lower Cool-48T reduction latency and decisive quantitative GO/DROP gates for compressed or host-placed GDN states at high concurrency.
- **Execution & rigor controls:** MambaMolt/GhostCake screen is pure-CPU [non-inference]; NPS4/Tundra lane runs on Cool-48T Nodes 2+3 (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-08`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1** [inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes — done when: bit-identical parity and Cool-48T ABBA latency/tok/s receipt with GO/DROP verdict are filed in `epyc-inference-research` [owner: S2]
- **Immediate deliverable (`RI-261231-09`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1** [non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4 — done when: offline accuracy/error + roofline crossover receipt with explicit GO/DROP verdict for C++/HIP ports (`M2`) and unit tests are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]

### P5 — Clean-Room Companion Quantization Tail Metrics (TV/CVaR/LDD/Flips) & Pansophia Heldout Audit
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md` (`S2+S3` · posture `adopt_patterns`)
- **Project decision:** Catch tail quantization failures (confident flips & worst-1% probability shifts) invisible to mean KLD/PPL without removing KLD or task-level reasoning checks.
- **Pinned implementation gap:** `INF-80 KLD verification harness & MIT Tundra@ae38e0d2 quality_metrics.py; intake-5171/5172/5174/5184/5197 (STRICTLY clean-room MIT Tundra + non-commercial personal research eval of Pansophia; ZERO MITNC-1.0/OptiQ-RG-1.0 code copy)` — Current INF-80 gates check mean KLD and top-p agreement, where 10 confident argmax flips across 1,000 tokens still leave mean KLD at 0.0044 and top-1 at 99% while CVaR-1% jumps to 0.40.
- **Operational opportunity & benefit:** Integrate MIT Tundra@ae38e0d2 stdlib companion metrics (TV, CVaR-1%, CVaR-10%, margin>=1 nat confident flips, reference-head LDD with explicit top-k lower-bound label) alongside existing KLD + long-reasoning loop checks for EXL3/Q4_K_M/IQ4_XS; build clean project-owned provenance audit & heldout multilingual prompt adapter for Pansophia (non-commercial research only, zero redistribution). Stronger quantization acceptance gates catching catastrophic single-token reasoning flips before local promotion.
- **Execution & rigor controls:** Pure-CPU [non-inference] on saved logits; strict D1 license firewall (MIT Tundra only, ZERO OptiQ code/formula copy, Codex-isolated provenance); 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-10`, owner `handoffs/active/quantization-and-low-bit.md`):**
  - [ ] **QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1** [non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration — done when: stdlib companion-metric CLI + synthetic 1,000-pos / 10-flip unit test + Pansophia heldout provenance audit pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]

### P6 — TinyASR Engine-v2 Domain Hotword Boosting (<=2,000 Terms) & Frozen-WAV Comparator
- **Primary owner:** `handoffs/active/speech-and-multimodal.md` (`S3+S2` · posture `adopt_patterns`)
- **Project decision:** Test whether explicit domain hotword boosting (model names, tool names, repo identifiers) improves local CPU TinyASR technical WER against live :9000 Whisper.
- **Pinned implementation gap:** `epyc-orchestrator/src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py; intake-5173 (Apache-2.0 alesha-pro/tinyasr-server)` — Existing TinyASR adapter landed in UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1 lacks the engine-v2 explicit phrase-list C API (raising hotword cap 64 -> 2,000) and a frozen-WAV hotword comparison arm.
- **Operational opportunity & benefit:** Bind Apache-2.0 alesha-pro/tinyasr-server's engine-v2 phrase-list C API (boost 1.3, beam 4, up to 2,000 domain terms) into tinyasr_adapter.py and run an offline frozen-WAV comparator arm vs live :9000 Whisper (plus note localhost single-flight + 2-deep 503 Retry-After pattern). Quantified CPU STT latency, RAM footprint, and technical-vocabulary WER gain on EPYC without touching live :9000 serving.
- **Execution & rigor controls:** Pure-CPU [non-inference] offline WAV comparison (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-11`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1** [non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving — done when: unit tests pass (`pytest` + `ruff`) and frozen-WAV hotword vs plain TinyASR vs Whisper comparator receipt is filed in `epyc-inference-research` (`0.00 CU`) [owner: S3+S2]

### P7 — Standalone Operator-Run Swarm Architecture Benchmark (Letta vs ColabFold vs NanoClimb)
- **Primary owner:** `handoffs/active/harness-program.md` (`S3+S1` · posture `adopt_patterns`)
- **Project decision:** Directly measure (A) disjoint-hardware orchestration goodput (MI210 + EPYC NPS4) and (B) hard-task mixed-model swarm escalation vs clean-context NanoClimb, restarted single-agent, and best-of-k controls at matched WeightedTokenLedger budgets.
- **Pinned implementation gap:** `epyc-root coordination/session-bus/BUS_PROTOCOL.md, epyc-orchestrator src/proactive_delegation/swarm_relay_dov.py, EIR scripts/kernel_rnd/autokernel/agentv_forum_lineage.py; intake-5157/5177..5179/5192..5194 + K1 re-encounters 5089/4898 (MIT/Apache-2.0)` — Operator requested a standalone measurement harness on Dec 29-31 comparing clean-context NanoClimb legs against structured-board sharing, Letta Metaharness vs Dynamic Workflows vs Message Board, and PLUMB-style single-integrator swarms; Dec-30 landed only assurance/forum contracts, leaving the operator-startable measurement harness unbuilt at origin/main 50815bb4d.
- **Operational opportunity & benefit:** Build a standalone operator-run CLI harness reusing BUS_PROTOCOL.md, swarm_relay_dov.py, and agentv_forum_lineage.py (RunScopedForum + SingleWriterBoard + PeerVerificationReceipt), adding SwarmChat threads/DMs, per-worker read cursors, zero-token blocking wait(), PolicyGate (contacts/posters/while_member), ProgramBench TOML arrangements (single/flat/lead/phased/owner), and Letta mention-only wake + separate delivery-vs-reply logging across both (A) disjoint-hardware goodput (A1 Metaharness vs A2 Dynamic Workflows vs A3 P2P board w/ chatter cap) and (B) hard-task escalation arms (B1 PLUMB mixed-model swarm vs B2 NanoClimb clean-context vs B3 restarted single vs B4 best-of-k + no-chat control + routing trigger). Reproducible operator-startable evidence deciding whether P2P boards or Dynamic Workflows beat our current orchestrator->isolated-worker pattern for both throughput and hard AutoKernel/coding tasks.
- **Execution & rigor controls:** Harness build + deterministic dry-run unit tests are pure-CPU [non-inference] (0.00 CU); operator runs live local MI210/EPYC trials at their chosen window.
- **Immediate deliverable (`RI-261231-12`, owner `handoffs/active/harness-program.md`):**
  - [ ] **SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1** [non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation) — done when: standalone operator CLI, TOML configs, `PolicyGate`/cursor/wait/ledger unit tests, and deterministic offline dry-run pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`; ready for Daniele to launch live local runs) [owner: S3+S1]

### P8 — Weave-8B Pre-Reasoning Context-Graph Pass (50-200 Snippets Offline Paired Test)
- **Primary owner:** `handoffs/active/memory-program.md` (`S3+S4` · posture `worth_investigating`)
- **Project decision:** Test Daniele's still-untested Weave-8B use case: pre-structuring 50-200 retrieved memories, handoffs, or tool snippets into a 1-pass relation graph before frontdoor or worker_fast reasons (explicitly NOT reopening dropped memory-selection replacement).
- **Pinned implementation gap:** `epyc-orchestrator frontdoor/worker_fast eval harness & eltokh7/weave-8b-v0.1 (CC-BY-NC-4.0, cleared for personal non-commercial lab per RULING-20261230-001); K1 re-encounters intake-5093/5094` — Dec-30 MEM-WEAVE-8B-RELATIONAL-REPLAY-1 tested only adjudicator memory selection (0.374 vs 0.630 TF-IDF+Q, rightly dropped) and never measured downstream answer accuracy, reasoning tokens, or E2E latency when Weave-8B pre-structures 50-200 retrieved snippets for smaller local models.
- **Operational opportunity & benefit:** Run a bounded offline paired test on held-out multi-snippet tasks comparing frontdoor and worker_fast across 3 arms: (1) raw retrieved snippets, (2) snippets + compact deterministic dedup/ordering annotation, and (3) snippets + Weave-8B 1-pass relation graph (duplication/linking/ordering/dependency/stance), reporting answer accuracy, reasoning tokens, and E2E latency including the Weave pass. Clean GO/DROP verdict on whether pre-reasoning relation structuring improves small-model accuracy or cuts reasoning tokens enough to pay for its ~1.5-2.2s forward pass.
- **Execution & rigor controls:** Inference-only (zero training; runnable on local MI210/CPU or <=0.5 CU Colab L4 offline pass); do NOT reopen dropped memory-selection replacement.
- **Immediate deliverable (`RI-261231-13`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-WEAVE-PREREASONING-GRAPH-PASS-1** [inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass) — done when: paired 3-arm accuracy, reasoning-token, and E2E latency receipt with GO/DROP verdict is filed in `epyc-inference-research` [owner: S3+S4]

### P9 — Harness Conjugacy Design Checks: Policy-Outside-Snapshot, Portable Save/Restore & Plan IR Codec
- **Primary owner:** `handoffs/active/harness-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Turn Harness Conjugacy's structural invariants into concrete security, replay, and Plan IR regression checks for epyc-orchestrator and UFH without spending effort re-verifying the Lean 4 proof.
- **Pinned implementation gap:** `epyc-orchestrator monty_repl Python AST sandbox, typed tool layer, checkpoint/replay & Dec-27 Plan IR (intake-4921/4922/4949); intake-5158..5162 (MIT)` — Completeness/coverage implies any variable protected host policy (budgets, sandbox rules, callback authority) placed inside a writable agent snapshot is overwritable; trace checkpoint/replay lacks a single canonical portable (snapshot+datum) envelope; and Plan IR lacks same-codec preservation tests across storage, return, and invocation.
- **Operational opportunity & benefit:** Audit monty_repl and typed-tool boundaries to verify host policy, budgets, and sandbox rules sit strictly outside writable agent snapshots; define a canonical single save/restore portable (snapshot+datum) envelope at recorded branch boundaries; and add same-codec preservation unit tests tied to the Dec-27 Plan IR comparison. Hardened sandbox isolation boundary and simpler deterministic trace checkpoint/replay across UFH and orchestrator.
- **Execution & rigor controls:** Pure-CPU [non-inference] code audit + unit tests (zero Lean proof re-verification, zero autonomous enumerator); 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-14`, owner `handoffs/active/harness-program.md`):**
  - [ ] **HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1** [non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`) — done when: boundary audit receipt, portable recovery-envelope contract, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]

### P10 — Reversibility-Aware Tool Cascade (RASC), Token Arbitrage Mid-Turn Replay & CPU-Trained STITCH Error Detector
- **Primary owner:** `handoffs/active/routing-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Add three concrete, zero-Colab-CU routing & safety levers: effect-class write deferral (RASC), entropy-triggered mid-turn small-model hand-off (Token Arbitrage), and a real-trace CPU-trained pre-execution error detector (STITCH) for the swarm escalation trigger.
- **Pinned implementation gap:** `epyc-orchestrator orchestration/tool_effect_contracts.yaml, src/typed_decisions/effect_contracts.py, streamed n_probs=20 backend, GenerationMonitor, & real orchestrator trace logs; intake-5163/5164/5166` — Confidence-only tool offloading can execute mutating/unknown-effect writes (~30% of offloads in RASC); escalation is currently whole-turn rather than entropy-triggered mid-turn; and the swarm escalation tier lacks a calibrated pre-execution step-error detector trained on real project traces.
- **Operational opportunity & benefit:** (1) Wire RASC default-off shadow gate 1[effect_class == read-only] after TD-29.M2 validate-first + HaltReason.DESTRUCTIVE_TOOL; (2) build offline Token Arbitrage replay (64-tok entropy < theta in {0.02,0.05,0.2}, k=3 parallel continuations across MI210/EPYC, first parser-valid commit); (3) train STITCH-style Feature GBM + from-scratch 740K causal transformer (~22 min on 1 CPU core!) on real orchestrator trace folds with success-only training-conditional conformal alarm (delta=0.1) — zero AgentSlips zero-shot import. Safer tool delegation (zero unverified write offloads), cheaper mid-turn continuation baseline, and a calibrated real-trace AUROC/false-alarm signal for swarm escalation at 0.00 CU.
- **Execution & rigor controls:** All 3 tasks are pure-CPU [non-inference] offline/shadow-flagged with zero live :8000 disruption; 0.00 CU Colab (optional GPU scale-up monitored in M4).
- **Immediate deliverable (`RI-261231-15`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-RASC-REVERSIBILITY-SHADOW-GATE-1** [non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change) — done when: shadow-gate implementation, offline trace replay logging write-offload deferral rate, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]
- **Immediate deliverable (`RI-261231-16`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-TOKENARB-MIDTURN-REPLAY-1** [non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline — done when: offline replay script, parser-validity/entropy-trigger unit tests, and simulated token/latency savings receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]
- **Immediate deliverable (`RI-261231-17`, owner `handoffs/active/routing-program.md`):**
  - [ ] **RTG-STITCH-REALTRACE-DETECTOR-CPU-1** [non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal — done when: real-trace cross-validated AUROC, realised false-alarm rate at `alpha in {0.05, 0.10}`, EPYC CPU inference latency, and unit tests pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]

### P11 — EviMap Measured Evidence Map, Leader Rerun-Before-Accept & Strict Fix Credit
- **Primary owner:** `handoffs/active/autopilot-program.md` (`S3` · posture `adopt_patterns`)
- **Project decision:** Eliminate stochastic false-fix promotions in AutoPilot and AutoKernel by retesting winning candidates before accept and tracking per-task stability groups and strict fix credit.
- **Pinned implementation gap:** `epyc-orchestrator AutoPilot BSV-2 accept path & EIR RunScopedForum; intake-5165/5180/5181 (MIT, validated on Qwen3.8-27B & Qwen3.8-Flash-Next)` — Retesting apparent single-pass fixes in EviMap showed 31.9% baseline pass rate even when all prior attempts failed, meaning single-pass gains over-credit lucky edits and pollute optimizer memory.
- **Operational opportunity & benefit:** Pin EviMap/EviMap commit, transcribe verse/evolution/{probes,gates,evimap}.py into pure-function unit-tested fixtures, and wire behind a default-off AutoPilot BSV-2 sub-flag + AutoKernel RunScopedForum: Jeffreys pass estimate p=(k+0.5)/(n+1), stability groups (stable pass/fail/unstable) + stratified screening slots, Eq.-8 leader-only rerun before accept (G2>0 and mean gain >= sigma_t/2), and Eq.-9 strict fix credit (>=2 consistent prior parent outcomes + 2 candidate reversals) with ledger.py control arm. Higher held-out AutoPilot/AutoKernel optimization reliability and lower false-promotion churn with zero disruption to live E24 AutoPilot.
- **Execution & rigor controls:** Pure-CPU [non-inference] offline + default-off flag with pure-function fixture tests; 0.00 CU Colab.
- **Immediate deliverable (`RI-261231-18`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-EVIMAP-RERUN-GATE-AND-CREDIT-1** [non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact) — done when: pure-function fixture tests, AutoPilot/AutoKernel shadow wiring, and targeted pytest + ruff pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]

### P12 — COLAB-SDPO-LORA-STACK-PILOT-1 Uniform-Rank, Decontamination & Retention Prep (Enriching Open Box)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4+S3` · posture `adopt_patterns`)
- **Project decision:** Harden already-open COLAB-SDPO-LORA-STACK-PILOT-1 with uniform r=16 default, 4-stage decontamination, loss-token budget accounting, and stage-decomposed A/B/N retention scoring before spending Colab CU.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md (open COLAB-SDPO-LORA-STACK-PILOT-1) & EIR scripts/colab_prep/; intake-5169/5182 (Apache-2.0)` — Single-seed QLoRA evidence (5169/5182) shows uniform ranks lose 2.5-4.2x less IFEval than concentrated allocations and first-stage scores can drop below S0, so unguarded SDPO LoRA runs risk silent prior-role regression.
- **Operational opportunity & benefit:** Land a 0-CU prep package amending already-open COLAB-SDPO-LORA-STACK-PILOT-1 (zero duplicate GPU box!): enforce uniform r=16 LoRA default, 4-stage decontamination (source -> normalized exact hash -> approx 5-gram -> internal dedup), assistant loss-token budget counting, stage-decomposed retention accounting (acquisition A, backward transfer B, net N + net item counts on prior-role instruction/tool guard set), seeds {42, 137}, and keeping S0 deployable whenever guard accuracy drops. Clean, decontaminated, retention-verified execution of the 3-4 G4-h SDPO LoRA pilot as soon as the T1-T4 soak concludes.
- **Execution & rigor controls:** Pure-CPU [non-inference] prep package (0.00 CU); live 3-4 G4-h GPU execution runs under already-open COLAB-SDPO-LORA-STACK-PILOT-1.
- **Immediate deliverable (`RI-261231-19`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1** [non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses — done when: updated `scripts/colab_prep/` package passes `validate_colab_package.py` + targeted decontamination/retention unit tests in `epyc-inference-research` (`0.00 CU`; feeds `3-4 G4-h` open `COLAB-SDPO-LORA-STACK-PILOT-1`) [owner: S4+S3]

### P13 — Unblocked Colab S4 Wave A: BIFOCAL Long-Context Drafter & SelfForge Qwen Repair LoRA (~6-8 G4-h)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `adopt_patterns`)
- **Project decision:** Execute two high-ROI unblocked Colab S4 training pilots under RULING-20261230-001 (3,349.78 CU available): BIFOCAL grouped-query anchor residuals for >2K DFlash2 acceptance and a verifier-filtered SelfForge Qwen repair LoRA.
- **Pinned implementation gap:** `EIR scripts/colab_prep/ (24h Drive checkpoint/resume + 20/10 smoke + G1-G6 gates); Steering #24 & #25` — Qwen4 DFlash2 acceptance drops 36.26%-40.2% beyond 2,048 tokens without distant target-KV anchor residuals, and local kernel/coding one-repair recovery lacks a verifier-filtered rank-16 attention LoRA.
- **Operational opportunity & benefit:** (1) Train BIFOCAL grouped-query anchor residuals (3-4 G4-h) returning GGUF drafter gated locally on <2048 vs >2048 tok acceptance, tok/s, and KLD; (2) train uniform rank-16 attention SelfForge-style Qwen repair LoRA (3-4 G4-h) on verifier-filtered local gfx90a/Zen 5 kernel & coding traces returning GGUF LoRA gated on first-pass + one-repair success, KLD, and tok/s. Direct recovery of long-context DFlash2 speedup and higher single-repair success on local MI210/Zen 5 engineering tasks.
- **Execution & rigor controls:** Single-GPU Colab S4 (6-8 G4-h / ~75-100 CU total), mandatory 20/10 Drive resume smoke + G1-G6 gates + local MI210/Zen 5 KLD/ABBA before adoption.
- **Immediate deliverable (`RI-261231-20`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation — done when: Colab CU/training receipt, GGUF drafter SHA-256, and local paired `<2048` vs `>2048` acceptance, tok/s, and full-vocab KLD receipt are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261231-21`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-SELFFORGE-QWEN-REPAIR-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out first-pass + one-repair success, prior-role retention, KLD, and tok/s ABBA receipt are filed in `epyc-inference-research` [owner: S4]

### P14 — Unblocked Colab S4 Wave B: Learner-1 Memory Writer (Mutation-Gated) & RSI-Galaxy Harness Distillation (~7-10 G4-h)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `adopt_patterns`)
- **Project decision:** Execute the remaining memory-writer training track (after MemSP dropped) and multi-trial-verified harness distillation on Colab S4 under RULING-20261230-001.
- **Pinned implementation gap:** `EIR scripts/colab_prep/ + local conversation & orchestrator trace corpora; Steering #26 & #27` — With Memory Self-Play closed DROP on Dec 30, Learner-1-style auxiliary Qwen training is the sole remaining memory-writer training track (must pass verifier mutation tests first), and smaller local Qwen4-class workers lack distillation from multi-trial-verified successful project traces.
- **Operational opportunity & benefit:** (1) Gate on passing verifier mutation tests first, then train a small auxiliary Qwen memory-writer LoRA (4-6 G4-h) returning GGUF LoRA measured on factual support, redundant-write rate, KLD, and tok/s; (2) filter diverse successful project traces via EviMap-style repeated trials and distill into a smaller Qwen4-class GGUF LoRA (3-4 G4-h) gated vs static-harness baseline, KLD, and tok/s. Higher local memory-write precision (fewer redundant/ungrounded writes) and stronger small-model execution on recurring project workflows.
- **Execution & rigor controls:** Single-GPU Colab S4 (7-10 G4-h / ~85-125 CU total); Learner-1 strictly gated on verifier mutation tests; mandatory 20/10 Drive resume smoke + G1-G6 + local MI210/Zen 5 validation.
- **Immediate deliverable (`RI-261231-22`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-LEARNER1-MEMORY-WRITER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA — done when: pre-spend verifier mutation-test pass receipt, Colab CU/training receipt, GGUF LoRA SHA-256, and held-out local factual-support, redundant-write rate, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261231-23`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`) — done when: multi-trial trace-filter manifest, Colab CU/training receipt, GGUF LoRA SHA-256, and local task-success vs static-harness baseline, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]

### P15 — Unblocked Colab S4 Wave C: AutoClimb SDPO Rubric RL & Combined StableReinforce+TAM vs SDPO Ablation (~6-9 G4-h)
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4` · posture `adopt_patterns`)
- **Project decision:** Run capped 4B compiler/verifier rubric RL using our promoted SDPO recipe and test whether StableReinforce + Tail-Aware Masking beats SDPO in one shared 4B ablation.
- **Pinned implementation gap:** `EIR scripts/colab_prep/ & EIR@9cee56a7f (S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1) + EIR@7fbfde47b (SDPO lam=1 GO); Steering #28 & #30` — SDPO (lam=1) beat GRPO (+9.67 pp @64) on Dec 30, but has not yet been tested under compiler/verifier rubric rewards (AutoClimb) or head-to-head against StableReinforce + Tail-Aware Masking in a single matched 4B run.
- **Operational opportunity & benefit:** (1) Run capped 4B AutoClimb rubric RL (4-6 G4-h) with compiler/verifier rewards under SDPO (lam=1) returning GGUF LoRA measured on held-out success, Pass@1, Pass@8, KLD, and tok/s; (2) run one shared 4B ablation (2-3 G4-h) comparing StableReinforce + TAM against promoted SDPO (lam=1) returning GGUF LoRAs measured on reward stability, held-out accuracy, Pass@k, KLD, and tok/s. Stronger 4B specialist RL recipe and empirical decision on whether StableReinforce+TAM replaces or supplements SDPO for future Colab waves.
- **Execution & rigor controls:** Single-GPU Colab S4 (6-9 G4-h / ~75-110 CU total; Qwen4 own-harness RL stays BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp); mandatory 20/10 Drive resume smoke + G1-G6 + local validation.
- **Immediate deliverable (`RI-261231-24`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out task success, `Pass@1`, `Pass@8`, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]
- **Immediate deliverable (`RI-261231-25`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-STABLEREINFORCE-TAM-VS-SDPO-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs — done when: paired Colab CU/stability receipt (`reward stability`, `held-out accuracy`, `Pass@1`/`Pass@8`/`Pass@64`), GGUF LoRA SHA-256s, and local MI210/EPYC KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]

## Durable Monitors (`M1`–`M4`), Knowledge-Only (`K1`–`K2`) & Explicit Declines (`D1`–`D4`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Conditional Colab S4 Monitors & Standing Holds (Steering #31-#35: 0.00 CU Until Triggered) — Durable monitor M1 in handoffs/active/colab-training-program.md. Trigger/condition: 0.00 CU monitor-only until explicit trigger receipts land.
- **`M2` (`handoffs/active/kernel-champion-and-promotion.md`, `monitor`):** Conditional Kernel & Serving Monitors (#35442 ISWA KV Types, GGUFlash INT8 Repack, MambaMolt/GhostCake C++ Ports, Tundra On-Demand Vision, #34126 5090 Breakdown) — Durable monitor M2 in handoffs/active/kernel-champion-and-promotion.md. Trigger/condition: Monitor-only; triggers bound to P2/P4 receipts or future ISWA serving.
- **`M3` (`handoffs/active/harness-program.md`, `monitor`):** Conditional Swarm, Harness & Evaluation Monitors (EviMap File-Growth Cap, ProgramBench Local Run, Pansophia Full-Blend Policy, Letta MemFS/Trust Gate) — Durable monitor M3 in handoffs/active/harness-program.md. Trigger/condition: Monitor-only; triggers bound to P7/P11 receipts.
- **`M4` (`handoffs/active/routing-program.md`, `monitor`):** Methodological & Calibration Monitors (STITCH Optional GPU Scale-Up, RASC K-Sample Agreement, OptiQ Whole-Answer Overlap) — Durable monitor M4 in handoffs/active/routing-program.md. Trigger/condition: Monitor-only; triggers bound to P5/P10 receipts.
- **`K1` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Knowledge-Only: 5 Exact KB Re-Encounters + 3 Wave-2 KB-Dup llama.cpp Issues Logged Without Duplicate IDs — Recorded as K1 in stage3-plan.md and stack-lifecycle-program.md. Trigger/condition: Knowledge-only ledger update in Stage 4.
- **`K2` (`handoffs/active/stack-lifecycle-program.md`, `knowledge-only`):** Knowledge-Only: Custody Notes (3 Unanchored Entries, 4 Re-Anchored GitHub Issues, Wave-2 Saturation Stop) — Recorded as K2 in stage3-plan.md and stack-lifecycle-program.md. Trigger/condition: Knowledge-only custody record in Stage 4.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`5172`/`5184` `srose69/optiq` `MITNC-1.0` + `OptiQ-RG-1.0`; `5197` `kernovantresearch/pansophia` `license: other`):** Strictly declined all Claude exposure and all code/formula copy from `srose69/optiq` (`P5` uses MIT `Tundra@ae38e0d2` `5171` only) and declined redistribution of `pansophia` (personal non-commercial research eval only per `RULING-20261230-001`; `CC-BY-NC-4.0` `Weave-8B` and `BEER-WARE` `ColabFold` ARE cleared for personal non-commercial lab use).
  - **`D2` (`5153` WaveFit Hopper TMA/CuTe; `5151`/`5155`/`5156`/`5170` H100/`sm_86` CUDA binaries; `5195` `gfx950` BF16 `dot2`; `5179`/`5194` Letta Cloud remote computers & external Telegram/Slack/Discord plugins):** Declined as direct runtime dependencies on **foreign-ISA (`sm_86`/`sm_90`/`gfx950`) & local-sovereignty grounds** (portable principles extracted into `P1`–`P4` and `P7`).
  - **`D3` (`5166` zero-shot `AgentSlips` STITCH checkpoint; `5169` concentrated layer-wise LoRA rank or NLL rank selection; `5198`/`5199` blind 1:1 textual backport of closed/divergent upstream diffs; Steering `#35` repeating the 6 dropped Dec-30 Colab pilots):** Declined on **empirical non-transfer, forgetting-regression, fork-safety, and already-settled DROP receipt grounds**.
  - **`D4` (`5178` always-on swarm chat agents on live `:8000`; `5170` Tundra 32K cross-chat corpus ring on multi-user endpoints; `5162` autonomous exhaustive self-modifying harness enumerators):** Declined on **live serving stability, cross-session privacy isolation, and unbounded enumeration safety grounds**.

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261231-01 | intake-5148 | [inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA | P1 / KRN-HIP-MOE-COUNTING-SORT-1 |
| RI-261231-02 | intake-5154, intake-5185, intake-5195 | [inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel | P1 / AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1 |
| RI-261231-03 | intake-5149, intake-5188, intake-5189, intake-5199, intake-5201 | [inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B | P2 / SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1 |
| RI-261231-04 | intake-5151 | [inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check | P2 / SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1 |
| RI-261231-05 | intake-5170, intake-5190, intake-5198 | [non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty | P2 / SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1 |
| RI-261231-06 | intake-5152, intake-5156, intake-5186, intake-5187, intake-5196 | [inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band) | P3 / KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1 |
| RI-261231-07 | intake-5153 | [inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge | P3 / KV-WAVEFIT-PROPORTIONAL-SPLITKV-1 |
| RI-261231-08 | intake-5150, intake-5155 | [inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes | P4 / CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1 |
| RI-261231-09 | intake-5167, intake-5168, intake-5183 | [non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4 | P4 / GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1 |
| RI-261231-10 | intake-5171, intake-5172, intake-5174, intake-5184, intake-5197 | [non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration | P5 / QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1 |
| RI-261231-11 | intake-5173 | [non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving | P6 / SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1 |
| RI-261231-12 | intake-5157, intake-5177, intake-5178, intake-5179, intake-5192, intake-5193, intake-5194, intake-5089, intake-4898 | [non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation) | P7 / SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 |
| RI-261231-13 | intake-5093, intake-5094 | [inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass) | P8 / MEM-WEAVE-PREREASONING-GRAPH-PASS-1 |
| RI-261231-14 | intake-5158, intake-5159, intake-5160, intake-5161, intake-5162 | [non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`) | P9 / HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1 |
| RI-261231-15 | intake-5164 | [non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change) | P10 / RTG-RASC-REVERSIBILITY-SHADOW-GATE-1 |
| RI-261231-16 | intake-5163 | [non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline | P10 / RTG-TOKENARB-MIDTURN-REPLAY-1 |
| RI-261231-17 | intake-5166 | [non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal | P10 / RTG-STITCH-REALTRACE-DETECTOR-CPU-1 |
| RI-261231-18 | intake-5165, intake-5180, intake-5181 | [non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact) | P11 / AP-EVIMAP-RERUN-GATE-AND-CREDIT-1 |
| RI-261231-19 | intake-5169, intake-5182 | [non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses | P12 / COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1 |
| RI-261231-20 | intake-5102, Steering#24 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation | P13 / COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1 |
| RI-261231-21 | intake-5115, intake-5116, Steering#25 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA | P13 / COLAB-SELFFORGE-QWEN-REPAIR-LORA-1 |
| RI-261231-22 | intake-5112, Steering#26 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA | P14 / COLAB-LEARNER1-MEMORY-WRITER-LORA-1 |
| RI-261231-23 | intake-5126, intake-5165, Steering#27 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`) | P14 / COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1 |
| RI-261231-24 | intake-5117, Steering#28 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA | P15 / COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1 |
| RI-261231-25 | intake-5118, intake-5119, Steering#30 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs | P15 / COLAB-STABLEREINFORCE-TAM-VS-SDPO-1 |
| RI-261231-26 | intake-5169, intake-5175, intake-5176, intake-5015, Steering#31-#35 | Hold conditional Colab items #31-#34 (2-seed LoRA forgetting repeat, new PreCogKV bridge, LoRA perturbation sensitivity, post-P7 swarm-native worker RL using Avalon-M1 RLCR + LOrE + s3) and standing holds #35 (PHOTON-27B, DS41F-1214 DFlash2, blocked Qwen4 own-harness RL, zero repeat of 6 dropped Dec-30 pilots) at 0.00 CU in M1. | M1 |
| RI-261231-27 | intake-5151, intake-5156, intake-5167, intake-5168, intake-5183, intake-5191, intake-5200 | Monitor secondary kernel paths in M2: #35442 (-ctks/-ctvs) for future ISWA targets, GGUFlash planar INT8 repack vs EXL3/MMQ, MambaMolt/GhostCake C++/HIP ports gated on P4 screen, Tundra@cbae35ca on-demand pinned vision projector, and #34126 5090 sub-optimizations. | M2 |
| RI-261231-28 | intake-5165, intake-5178, intake-5179, intake-5181, intake-5193, intake-5197 | Monitor secondary swarm/harness ergonomics in M3: EviMap file-growth cap g(R), local ProgramBench cleanroom execution, Pansophia non-redistribution boundary, and Letta MemFS / workspace-trust gate. | M3 |
| RI-261231-29 | intake-5164, intake-5166, intake-5172, intake-5184 | Monitor optional methodological scale-ups in M4: optional 1-2 G4-h Colab GPU sweep for STITCH only if real-trace scale exceeds P10 CPU budget, RASC K=3 canonical-signature voting if single-pass effect gate leaks, and whole-continuation overlap summaries. | M4 |
| RI-261231-30 | intake-5089, intake-4898, intake-5093, intake-5094, intake-5015, intake-3682, intake-3679, intake-3734 | Log 5 exact KB re-encounters (ColabFold CHAT.md, NanoClimb, Weave-8B model+repo, s3) + 3 Wave-2 KB-dup llama.cpp issues in K1 without duplicate intake IDs while executing Daniele's requested standalone experiments in P7 and P8. | K1 |
| RI-261231-31 | intake-5159, intake-5174, intake-5175, intake-5187, intake-5189, intake-5190, intake-5191 | Record custody ledger in K2: 3 stage1-unverified entries (2 PDFs + 1 inline), 4 gh-api re-anchored GitHub issues replacing README fallbacks, and clean Wave-2 saturation stop at 54 entries. | K2 |
| RI-261231-32 | intake-5172, intake-5184, intake-5197 | Enforce strict clean-room firewall on srose69/optiq (MITNC-1.0 'MIT + No Claude' + OptiQ-RG-1.0: 100% Codex-isolated, ZERO Claude exposure, ZERO OptiQ code/formula copy — P5 uses MIT Tundra@ae38e0d2 only) and kernovantresearch/pansophia (license: other, 100% Codex-isolated, non-commercial personal research eval only per RULING-20261230-001, zero redistribution). | decline: mitnc-1.0 ('no claude') and optiq-rg-1.0 prohibit claude access and code reuse; clean-room mit tundra@ae38e0d2 used in p5 while pansophia is non-commercial eval only |
| RI-261231-33 | intake-5151, intake-5153, intake-5155, intake-5156, intake-5170, intake-5179, intake-5194, intake-5195 | Decline direct runtime dependency on foreign-ISA/cloud-locked artifacts: Hopper TMA/CuTe kernels (WaveFit), H100/sm_86 CUDA binaries (GGUFlash, Tundra), gfx950 bf16 dot2 / FP8 paths (aiter #9075), Letta Cloud hosted remote computers, and external Slack/Telegram/Discord chat plugins. | decline: non-transferable foreign isa (sm_86/sm_90/gfx950) or cloud/external chat dependency; portable principles extracted into p1-p4 and p7 |
| RI-261231-34 | intake-5166, intake-5169, intake-5198, intake-5199, Steering#35 | Decline zero-shot AgentSlips simulated STITCH checkpoint import (fails real-trace transfer per 5166), concentrated layer-wise LoRA rank allocation or calibration-NLL rank selection (worse forgetting per 5169), textual 1:1 backport of closed/divergent upstream diffs (#33429/#35740) without fork reconciliation, and repeating the 6 dropped Dec-30 Colab pilots. | decline: empirical non-transfer (agentslips), forgetting regression (concentrated lora), closed/divergent upstream diffs, and already-settled dec-30 drop receipts |
| RI-261231-35 | intake-5162, intake-5170, intake-5178 | Decline running persistent always-on swarm chat agents directly on the live :8000 serving path, decline enabling Tundra's cross-chat 32K corpus ring on any multi-user endpoint (cross-session leakage), and decline autonomous exhaustive self-modifying harness enumerators (5162). | decline: live serving stability, cross-session privacy isolation, and unbounded enumeration safety boundary |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing Scope (`54` fresh deep-dived entries `intake-5148`..`5201` + `5` exact KB re-encounters `K1` + `25` tasks `P1`–`P15` + `M1`–`M4`/`K1`–`K2`/`D1`–`D4`):** Confirm filing all `54` entries into `research/intake_index/part-5001-5500.yaml`, archiving `24` Stage-2 dives + `stage3-plan.md`, generating wiki digests, compiling `25` fresh `epyc.brief.v1` sidecars (`--tier sol`, zero `--force-quality`), refreshing `:8100`, and coordinating immediate `S0` fanout dispatch of the **`11` pure-CPU `[non-inference]`** tasks.
2. **Unblocked Colab S4 Wave (`P13`–`P15`: `6` Pilots, `~19–27 G4-h` / `~235–335 CU` out of `3,349.78 CU` Available):** Confirm queuing all 6 unblocked pilots (`BIFOCAL` anchor residuals `3-4 G4-h`, `SelfForge` Qwen repair LoRA `3-4 G4-h`, `Learner-1` memory writer `4-6 G4-h` [gated on verifier mutation tests], `RSI-Galaxy` harness distillation `3-4 G4-h`, `AutoClimb` SDPO rubric RL `4-6 G4-h`, and `StableReinforce+TAM vs SDPO` ablation `2-3 G4-h`, while `P12` hardens already-open `COLAB-SDPO-LORA-STACK-PILOT-1`, `P10` runs `STITCH` on CPU at `0.00 CU`, and `M1` holds Items #31–#35 at `0.00 CU`).
3. **Standalone Operator Experiments (`P7` Swarm Benchmark & `P8` Weave-8B Pre-Reasoning Graph Pass) & Clean-Room `MITNC-1.0` Firewall (`D1`):** Confirm proceeding with `P7` (`SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1`), `P8` (`MEM-WEAVE-PREREASONING-GRAPH-PASS-1`, inference-only), and the strict Codex-only / zero-code-copy firewall on `srose69/optiq` (`MITNC-1.0` + `OptiQ-RG-1.0`).

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Cut host-side MoE expert-gather overhead on large-expert models (Qwen4-35B-A3B, DS41F) and accelerate few-row BF16/F16 LM-head & odd-N MoE gate shapes on MI210 gfx90a.",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml_cuda_mul_mat_id, mmf/mmvf) & AutoKernel tuning configs; intake-5148/5154/5185/5195 (MIT)",
      "gap": "Fork ggml_cuda_mul_mat_id still executes an O(E*T*k) host triple scan without GGML_ASSERT bounds, and AutoKernel lacks N-major LOAD_B_NK / exact-M smw+smbm probes, odd-N gate fixtures (N=513), and per-CU-count (104cu) tuning tables with eager-vs-graph dual timing.",
      "operational_change": "Backport upstream MIT #36189 two-pass counting sort + GGML_ASSERT into experimental v14.2.3; prototype LOAD_B_NK (num_stages=1) + exact-M scalar-FMA smw / 4x4x4 BF16 MFMA smbm probes on gfx90a and add arch/<N>cu tables + odd-N gate fixtures to AutoKernel.",
      "benefit_direction": "Faster MoE MUL_MAT_ID prefill/decode dispatch and lower MTP/DFlash2 few-row LM-head verification cost on MI210 gfx90a with full TBO parity.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Experimental MI210 gfx90a branch + ROCm MUL_MAT_ID TBO + ABBA timing; sealed /mnt/raid0/llm/kernels/production untouched; 0.00 CU Colab.",
      "closure_basis": "Closes via KRN-HIP-MOE-COUNTING-SORT-1 and AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1."
    },
    "P2": {
      "project_objective": "Eliminate DFlash2 draft compute-buffer bloat & inject/draft graph rebuilds, achieve width-invariant lossless GDN speculative verification, and calibrate adaptive DFlash2/MTP width selection on live Qwen4 traces.",
      "implementation_ref": "llama.cpp@v14.2.3 (src/models/dflash.cpp, llama-context.cpp, common/speculative.cpp) & 624 live MI210 Qwen4 traces; intake-5149/5151/5170/5188..5191/5198..5201 (MIT/Apache-2.0)",
      "gap": "DFlash2 draft graphs reserve full n_ubatch logits and overwrite cached graphs between inject and draft; HIP verification lacks fixed-order invariance & tape-and-fold GDN rollback comparators; and fixed n_max=7 ignores our 40.2% long-lag acceptance drop beyond 2,048 tokens.",
      "operational_change": "Port #33537 inp_out_ids slicing (preserving is_block & llama_encode), instrument inject/draft HIP-graph reuse (#35740/#31156) + optional --spec-draft-full-block (#35503/#35501); extend SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 with GGUFlash fixed-order reductions, tape-and-fold GDN rollback (__fmaf_rn), and (seed,pos) RNG; run zero-GPU replay of Tundra@d421e099 & #33429/#34109 ANS width control.",
      "benefit_direction": "Smaller DFlash2 VRAM footprint, higher HIP-graph reuse, bit-identical verification parity across widths 1..16, and empirical GO/DROP on adaptive DFlash2/MTP width before touching C++ runtime.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Offline width replay is pure-CPU [non-inference]; C++/HIP ports run on experimental v14.2.3 branches with parity + ABBA gates; 0.00 CU Colab.",
      "closure_basis": "Closes via SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1, SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1, and SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1."
    },
    "P3": {
      "project_objective": "Maximize PCIe Gen4 H2D/D2H bandwidth for MI210 host-RAM KV mirrors/archives without p99.9 tail stalls, and accelerate concurrent mixed-length quantized-KV decode on MI210.",
      "implementation_ref": "llama.cpp fork HSF-5 host KV mirror (src/llama-kv-host-mirror.cpp) & ggml_cuda_fattn_parallel_blocks; intake-5152/5153/5156/5186/5187/5196 (Apache-2.0/MIT)",
      "gap": "Chunk-major host KV layouts fragment PCIe transfers across layers and can regress p99.9 inter-token gaps under aligned block fills; static split-KV schedules under-utilize MI210 CUs on mixed-length concurrent batches.",
      "operational_change": "Adopt vLLM #72723/#77195/#77160/#77712 + Tundra@cbae35ca rules in HSF-5 (gcd(page,row)-aligned layer-major slabs pinned on MI210-local NUMA node, pin-boundary-safe coalescing, whole-vs-chunked restore, planning microbench, aligned-vs-staggered p99.9 + 64 MiB byte cap); extend ggml_cuda_fattn_parallel_blocks with WaveFit proportional split counts, wave-rounded T_fix+T_run+T_red model, and atomic last-CTA merge.",
      "benefit_direction": "Higher PCIe Gen4 KV spill/restore throughput with bounded p99.9 ITL and higher MI210 effective KV bandwidth on concurrent long-context Qwen4/Qwen3.8 serving.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Experimental MI210 + EPYC NPS4 branch with parity & ABBA p99/p99.9 certification; 0.00 CU Colab.",
      "closure_basis": "Closes via KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1 and KV-WAVEFIT-PROPORTIONAL-SPLITKV-1."
    },
    "P4": {
      "project_objective": "Reduce Zen 5 NPS4 synchronization overhead, benchmark Tundra AVX-512 expert dispatch + KV-suffix borrowing, and screen low-rank vs host-pinned GDN state placement before any C++/HIP rewrite.",
      "implementation_ref": "llama.cpp ggml-cpu/ops.cpp & Qwen3.6/Qwen4/DS41F CPU/hybrid decode paths; intake-5150/5155/5167/5168/5183 (Apache-2.0/MIT)",
      "gap": "Multi-group CPU reductions pay OpenMP barrier & local-copy overhead; DS41F/Qwen4 CPU lanes have not compared Tundra's AVX-512 VNNI/VBMI/BF16 dispatch or lazy compressed-KV borrowing; and GDN state memory pressure lacks an offline accuracy/bandwidth comparison of MambaMolt rank-8 factors vs GhostCake NPS4 host-pinned sparse rows.",
      "operational_change": "Port sglang #62929 single-region fused OpenMP + aligned cpu_pause peer sync + AVX512-BF16 convert + global-rank-ordered combine design and compare Tundra@735c6c37 CPU lane on Cool-48T; run pure-CPU offline MambaMolt (rank-8 HRC, FP32 Sigma, FP16 stochastic U/V, RWT instability gate) & GhostCake (minimum-byte cut, output-first deferred writes) roofline/accuracy screen.",
      "benefit_direction": "Lower Cool-48T reduction latency and decisive quantitative GO/DROP gates for compressed or host-placed GDN states at high concurrency.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "MambaMolt/GhostCake screen is pure-CPU [non-inference]; NPS4/Tundra lane runs on Cool-48T Nodes 2+3 (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.",
      "closure_basis": "Closes via CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1 and GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1."
    },
    "P5": {
      "project_objective": "Catch tail quantization failures (confident flips & worst-1% probability shifts) invisible to mean KLD/PPL without removing KLD or task-level reasoning checks.",
      "implementation_ref": "INF-80 KLD verification harness & MIT Tundra@ae38e0d2 quality_metrics.py; intake-5171/5172/5174/5184/5197 (STRICTLY clean-room MIT Tundra + non-commercial personal research eval of Pansophia; ZERO MITNC-1.0/OptiQ-RG-1.0 code copy)",
      "gap": "Current INF-80 gates check mean KLD and top-p agreement, where 10 confident argmax flips across 1,000 tokens still leave mean KLD at 0.0044 and top-1 at 99% while CVaR-1% jumps to 0.40.",
      "operational_change": "Integrate MIT Tundra@ae38e0d2 stdlib companion metrics (TV, CVaR-1%, CVaR-10%, margin>=1 nat confident flips, reference-head LDD with explicit top-k lower-bound label) alongside existing KLD + long-reasoning loop checks for EXL3/Q4_K_M/IQ4_XS; build clean project-owned provenance audit & heldout multilingual prompt adapter for Pansophia (non-commercial research only, zero redistribution).",
      "benefit_direction": "Stronger quantization acceptance gates catching catastrophic single-token reasoning flips before local promotion.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Pure-CPU [non-inference] on saved logits; strict D1 license firewall (MIT Tundra only, ZERO OptiQ code/formula copy, Codex-isolated provenance); 0.00 CU Colab.",
      "closure_basis": "Closes via QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1."
    },
    "P6": {
      "project_objective": "Test whether explicit domain hotword boosting (model names, tool names, repo identifiers) improves local CPU TinyASR technical WER against live :9000 Whisper.",
      "implementation_ref": "epyc-orchestrator/src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py; intake-5173 (Apache-2.0 alesha-pro/tinyasr-server)",
      "gap": "Existing TinyASR adapter landed in UFH-DUFLEX-PROFILES-AND-TINYASR-CPU-1 lacks the engine-v2 explicit phrase-list C API (raising hotword cap 64 -> 2,000) and a frozen-WAV hotword comparison arm.",
      "operational_change": "Bind Apache-2.0 alesha-pro/tinyasr-server's engine-v2 phrase-list C API (boost 1.3, beam 4, up to 2,000 domain terms) into tinyasr_adapter.py and run an offline frozen-WAV comparator arm vs live :9000 Whisper (plus note localhost single-flight + 2-deep 503 Retry-After pattern).",
      "benefit_direction": "Quantified CPU STT latency, RAM footprint, and technical-vocabulary WER gain on EPYC without touching live :9000 serving.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Pure-CPU [non-inference] offline WAV comparison (HIP_VISIBLE_DEVICES=-1); 0.00 CU Colab.",
      "closure_basis": "Closes via SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1."
    },
    "P7": {
      "project_objective": "Directly measure (A) disjoint-hardware orchestration goodput (MI210 + EPYC NPS4) and (B) hard-task mixed-model swarm escalation vs clean-context NanoClimb, restarted single-agent, and best-of-k controls at matched WeightedTokenLedger budgets.",
      "implementation_ref": "epyc-root coordination/session-bus/BUS_PROTOCOL.md, epyc-orchestrator src/proactive_delegation/swarm_relay_dov.py, EIR scripts/kernel_rnd/autokernel/agentv_forum_lineage.py; intake-5157/5177..5179/5192..5194 + K1 re-encounters 5089/4898 (MIT/Apache-2.0)",
      "gap": "Operator requested a standalone measurement harness on Dec 29-31 comparing clean-context NanoClimb legs against structured-board sharing, Letta Metaharness vs Dynamic Workflows vs Message Board, and PLUMB-style single-integrator swarms; Dec-30 landed only assurance/forum contracts, leaving the operator-startable measurement harness unbuilt at origin/main 50815bb4d.",
      "operational_change": "Build a standalone operator-run CLI harness reusing BUS_PROTOCOL.md, swarm_relay_dov.py, and agentv_forum_lineage.py (RunScopedForum + SingleWriterBoard + PeerVerificationReceipt), adding SwarmChat threads/DMs, per-worker read cursors, zero-token blocking wait(), PolicyGate (contacts/posters/while_member), ProgramBench TOML arrangements (single/flat/lead/phased/owner), and Letta mention-only wake + separate delivery-vs-reply logging across both (A) disjoint-hardware goodput (A1 Metaharness vs A2 Dynamic Workflows vs A3 P2P board w/ chatter cap) and (B) hard-task escalation arms (B1 PLUMB mixed-model swarm vs B2 NanoClimb clean-context vs B3 restarted single vs B4 best-of-k + no-chat control + routing trigger).",
      "benefit_direction": "Reproducible operator-startable evidence deciding whether P2P boards or Dynamic Workflows beat our current orchestrator->isolated-worker pattern for both throughput and hard AutoKernel/coding tasks.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Harness build + deterministic dry-run unit tests are pure-CPU [non-inference] (0.00 CU); operator runs live local MI210/EPYC trials at their chosen window.",
      "closure_basis": "Closes via SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1."
    },
    "P8": {
      "project_objective": "Test Daniele's still-untested Weave-8B use case: pre-structuring 50-200 retrieved memories, handoffs, or tool snippets into a 1-pass relation graph before frontdoor or worker_fast reasons (explicitly NOT reopening dropped memory-selection replacement).",
      "implementation_ref": "epyc-orchestrator frontdoor/worker_fast eval harness & eltokh7/weave-8b-v0.1 (CC-BY-NC-4.0, cleared for personal non-commercial lab per RULING-20261230-001); K1 re-encounters intake-5093/5094",
      "gap": "Dec-30 MEM-WEAVE-8B-RELATIONAL-REPLAY-1 tested only adjudicator memory selection (0.374 vs 0.630 TF-IDF+Q, rightly dropped) and never measured downstream answer accuracy, reasoning tokens, or E2E latency when Weave-8B pre-structures 50-200 retrieved snippets for smaller local models.",
      "operational_change": "Run a bounded offline paired test on held-out multi-snippet tasks comparing frontdoor and worker_fast across 3 arms: (1) raw retrieved snippets, (2) snippets + compact deterministic dedup/ordering annotation, and (3) snippets + Weave-8B 1-pass relation graph (duplication/linking/ordering/dependency/stance), reporting answer accuracy, reasoning tokens, and E2E latency including the Weave pass.",
      "benefit_direction": "Clean GO/DROP verdict on whether pre-reasoning relation structuring improves small-model accuracy or cuts reasoning tokens enough to pay for its ~1.5-2.2s forward pass.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Inference-only (zero training; runnable on local MI210/CPU or <=0.5 CU Colab L4 offline pass); do NOT reopen dropped memory-selection replacement.",
      "closure_basis": "Closes via MEM-WEAVE-PREREASONING-GRAPH-PASS-1."
    },
    "P9": {
      "project_objective": "Turn Harness Conjugacy's structural invariants into concrete security, replay, and Plan IR regression checks for epyc-orchestrator and UFH without spending effort re-verifying the Lean 4 proof.",
      "implementation_ref": "epyc-orchestrator monty_repl Python AST sandbox, typed tool layer, checkpoint/replay & Dec-27 Plan IR (intake-4921/4922/4949); intake-5158..5162 (MIT)",
      "gap": "Completeness/coverage implies any variable protected host policy (budgets, sandbox rules, callback authority) placed inside a writable agent snapshot is overwritable; trace checkpoint/replay lacks a single canonical portable (snapshot+datum) envelope; and Plan IR lacks same-codec preservation tests across storage, return, and invocation.",
      "operational_change": "Audit monty_repl and typed-tool boundaries to verify host policy, budgets, and sandbox rules sit strictly outside writable agent snapshots; define a canonical single save/restore portable (snapshot+datum) envelope at recorded branch boundaries; and add same-codec preservation unit tests tied to the Dec-27 Plan IR comparison.",
      "benefit_direction": "Hardened sandbox isolation boundary and simpler deterministic trace checkpoint/replay across UFH and orchestrator.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Pure-CPU [non-inference] code audit + unit tests (zero Lean proof re-verification, zero autonomous enumerator); 0.00 CU Colab.",
      "closure_basis": "Closes via HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1."
    },
    "P10": {
      "project_objective": "Add three concrete, zero-Colab-CU routing & safety levers: effect-class write deferral (RASC), entropy-triggered mid-turn small-model hand-off (Token Arbitrage), and a real-trace CPU-trained pre-execution error detector (STITCH) for the swarm escalation trigger.",
      "implementation_ref": "epyc-orchestrator orchestration/tool_effect_contracts.yaml, src/typed_decisions/effect_contracts.py, streamed n_probs=20 backend, GenerationMonitor, & real orchestrator trace logs; intake-5163/5164/5166",
      "gap": "Confidence-only tool offloading can execute mutating/unknown-effect writes (~30% of offloads in RASC); escalation is currently whole-turn rather than entropy-triggered mid-turn; and the swarm escalation tier lacks a calibrated pre-execution step-error detector trained on real project traces.",
      "operational_change": "(1) Wire RASC default-off shadow gate 1[effect_class == read-only] after TD-29.M2 validate-first + HaltReason.DESTRUCTIVE_TOOL; (2) build offline Token Arbitrage replay (64-tok entropy < theta in {0.02,0.05,0.2}, k=3 parallel continuations across MI210/EPYC, first parser-valid commit); (3) train STITCH-style Feature GBM + from-scratch 740K causal transformer (~22 min on 1 CPU core!) on real orchestrator trace folds with success-only training-conditional conformal alarm (delta=0.1) — zero AgentSlips zero-shot import.",
      "benefit_direction": "Safer tool delegation (zero unverified write offloads), cheaper mid-turn continuation baseline, and a calibrated real-trace AUROC/false-alarm signal for swarm escalation at 0.00 CU.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "All 3 tasks are pure-CPU [non-inference] offline/shadow-flagged with zero live :8000 disruption; 0.00 CU Colab (optional GPU scale-up monitored in M4).",
      "closure_basis": "Closes via RTG-RASC-REVERSIBILITY-SHADOW-GATE-1, RTG-TOKENARB-MIDTURN-REPLAY-1, and RTG-STITCH-REALTRACE-DETECTOR-CPU-1."
    },
    "P11": {
      "project_objective": "Eliminate stochastic false-fix promotions in AutoPilot and AutoKernel by retesting winning candidates before accept and tracking per-task stability groups and strict fix credit.",
      "implementation_ref": "epyc-orchestrator AutoPilot BSV-2 accept path & EIR RunScopedForum; intake-5165/5180/5181 (MIT, validated on Qwen3.8-27B & Qwen3.8-Flash-Next)",
      "gap": "Retesting apparent single-pass fixes in EviMap showed 31.9% baseline pass rate even when all prior attempts failed, meaning single-pass gains over-credit lucky edits and pollute optimizer memory.",
      "operational_change": "Pin EviMap/EviMap commit, transcribe verse/evolution/{probes,gates,evimap}.py into pure-function unit-tested fixtures, and wire behind a default-off AutoPilot BSV-2 sub-flag + AutoKernel RunScopedForum: Jeffreys pass estimate p=(k+0.5)/(n+1), stability groups (stable pass/fail/unstable) + stratified screening slots, Eq.-8 leader-only rerun before accept (G2>0 and mean gain >= sigma_t/2), and Eq.-9 strict fix credit (>=2 consistent prior parent outcomes + 2 candidate reversals) with ledger.py control arm.",
      "benefit_direction": "Higher held-out AutoPilot/AutoKernel optimization reliability and lower false-promotion churn with zero disruption to live E24 AutoPilot.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Pure-CPU [non-inference] offline + default-off flag with pure-function fixture tests; 0.00 CU Colab.",
      "closure_basis": "Closes via AP-EVIMAP-RERUN-GATE-AND-CREDIT-1."
    },
    "P12": {
      "project_objective": "Harden already-open COLAB-SDPO-LORA-STACK-PILOT-1 with uniform r=16 default, 4-stage decontamination, loss-token budget accounting, and stage-decomposed A/B/N retention scoring before spending Colab CU.",
      "implementation_ref": "handoffs/active/colab-training-program.md (open COLAB-SDPO-LORA-STACK-PILOT-1) & EIR scripts/colab_prep/; intake-5169/5182 (Apache-2.0)",
      "gap": "Single-seed QLoRA evidence (5169/5182) shows uniform ranks lose 2.5-4.2x less IFEval than concentrated allocations and first-stage scores can drop below S0, so unguarded SDPO LoRA runs risk silent prior-role regression.",
      "operational_change": "Land a 0-CU prep package amending already-open COLAB-SDPO-LORA-STACK-PILOT-1 (zero duplicate GPU box!): enforce uniform r=16 LoRA default, 4-stage decontamination (source -> normalized exact hash -> approx 5-gram -> internal dedup), assistant loss-token budget counting, stage-decomposed retention accounting (acquisition A, backward transfer B, net N + net item counts on prior-role instruction/tool guard set), seeds {42, 137}, and keeping S0 deployable whenever guard accuracy drops.",
      "benefit_direction": "Clean, decontaminated, retention-verified execution of the 3-4 G4-h SDPO LoRA pilot as soon as the T1-T4 soak concludes.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Pure-CPU [non-inference] prep package (0.00 CU); live 3-4 G4-h GPU execution runs under already-open COLAB-SDPO-LORA-STACK-PILOT-1.",
      "closure_basis": "Closes via COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1 (feeding open COLAB-SDPO-LORA-STACK-PILOT-1)."
    },
    "P13": {
      "project_objective": "Execute two high-ROI unblocked Colab S4 training pilots under RULING-20261230-001 (3,349.78 CU available): BIFOCAL grouped-query anchor residuals for >2K DFlash2 acceptance and a verifier-filtered SelfForge Qwen repair LoRA.",
      "implementation_ref": "EIR scripts/colab_prep/ (24h Drive checkpoint/resume + 20/10 smoke + G1-G6 gates); Steering #24 & #25",
      "gap": "Qwen4 DFlash2 acceptance drops 36.26%-40.2% beyond 2,048 tokens without distant target-KV anchor residuals, and local kernel/coding one-repair recovery lacks a verifier-filtered rank-16 attention LoRA.",
      "operational_change": "(1) Train BIFOCAL grouped-query anchor residuals (3-4 G4-h) returning GGUF drafter gated locally on <2048 vs >2048 tok acceptance, tok/s, and KLD; (2) train uniform rank-16 attention SelfForge-style Qwen repair LoRA (3-4 G4-h) on verifier-filtered local gfx90a/Zen 5 kernel & coding traces returning GGUF LoRA gated on first-pass + one-repair success, KLD, and tok/s.",
      "benefit_direction": "Direct recovery of long-context DFlash2 speedup and higher single-repair success on local MI210/Zen 5 engineering tasks.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Single-GPU Colab S4 (6-8 G4-h / ~75-100 CU total), mandatory 20/10 Drive resume smoke + G1-G6 gates + local MI210/Zen 5 KLD/ABBA before adoption.",
      "closure_basis": "Closes via COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1 and COLAB-SELFFORGE-QWEN-REPAIR-LORA-1."
    },
    "P14": {
      "project_objective": "Execute the remaining memory-writer training track (after MemSP dropped) and multi-trial-verified harness distillation on Colab S4 under RULING-20261230-001.",
      "implementation_ref": "EIR scripts/colab_prep/ + local conversation & orchestrator trace corpora; Steering #26 & #27",
      "gap": "With Memory Self-Play closed DROP on Dec 30, Learner-1-style auxiliary Qwen training is the sole remaining memory-writer training track (must pass verifier mutation tests first), and smaller local Qwen4-class workers lack distillation from multi-trial-verified successful project traces.",
      "operational_change": "(1) Gate on passing verifier mutation tests first, then train a small auxiliary Qwen memory-writer LoRA (4-6 G4-h) returning GGUF LoRA measured on factual support, redundant-write rate, KLD, and tok/s; (2) filter diverse successful project traces via EviMap-style repeated trials and distill into a smaller Qwen4-class GGUF LoRA (3-4 G4-h) gated vs static-harness baseline, KLD, and tok/s.",
      "benefit_direction": "Higher local memory-write precision (fewer redundant/ungrounded writes) and stronger small-model execution on recurring project workflows.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Single-GPU Colab S4 (7-10 G4-h / ~85-125 CU total); Learner-1 strictly gated on verifier mutation tests; mandatory 20/10 Drive resume smoke + G1-G6 + local MI210/Zen 5 validation.",
      "closure_basis": "Closes via COLAB-LEARNER1-MEMORY-WRITER-LORA-1 and COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1."
    },
    "P15": {
      "project_objective": "Run capped 4B compiler/verifier rubric RL using our promoted SDPO recipe and test whether StableReinforce + Tail-Aware Masking beats SDPO in one shared 4B ablation.",
      "implementation_ref": "EIR scripts/colab_prep/ & EIR@9cee56a7f (S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1) + EIR@7fbfde47b (SDPO lam=1 GO); Steering #28 & #30",
      "gap": "SDPO (lam=1) beat GRPO (+9.67 pp @64) on Dec 30, but has not yet been tested under compiler/verifier rubric rewards (AutoClimb) or head-to-head against StableReinforce + Tail-Aware Masking in a single matched 4B run.",
      "operational_change": "(1) Run capped 4B AutoClimb rubric RL (4-6 G4-h) with compiler/verifier rewards under SDPO (lam=1) returning GGUF LoRA measured on held-out success, Pass@1, Pass@8, KLD, and tok/s; (2) run one shared 4B ablation (2-3 G4-h) comparing StableReinforce + TAM against promoted SDPO (lam=1) returning GGUF LoRAs measured on reward stability, held-out accuracy, Pass@k, KLD, and tok/s.",
      "benefit_direction": "Stronger 4B specialist RL recipe and empirical decision on whether StableReinforce+TAM replaces or supplements SDPO for future Colab waves.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Single-GPU Colab S4 (6-9 G4-h / ~75-110 CU total; Qwen4 own-harness RL stays BLOCKED by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO -8.00 pp); mandatory 20/10 Drive resume smoke + G1-G6 + local validation.",
      "closure_basis": "Closes via COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1 and COLAB-STABLEREINFORCE-TAM-VS-SDPO-1."
    },
    "M1": {
      "project_objective": "Preserve trigger-gated lower-priority Colab items and standing operator holds without premature CU burn.",
      "implementation_ref": "handoffs/active/colab-training-program.md & intake-5169/5175/5176/5015; Steering #31-#35",
      "gap": "Items 31-34 depend on outcomes of open pilots or P7 swarm comparison; Item 35 preserves explicit holds and forbids repeating the 6 dropped Dec-30 pilots.",
      "operational_change": "Hold at 0.00 CU until concrete triggers fire: (31) 2-seed uniform vs concentrated LoRA repeat (3-6 G4-h) ONLY if COLAB-SDPO-LORA-STACK-PILOT-1 shows forgetting; (32) new PreCogKV bridge (3-6 G4-h) ONLY if released NativeMapperV3 weights underperform; (33) LoRA weight perturbation sensitivity (1-2 G4-h, low priority); (34) swarm-native open-weight worker RL via Avalon-M1 RLCR (5175) + LOrE (5176) + s3 (5015) (4-6 G4-h) ONLY AFTER P7 SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 completes; (35) keep PHOTON-27B & DS41F-1214 DFlash2 on operator holds, keep Qwen4 own-harness RL BLOCKED (-8.00 pp), and NEVER repeat the 6 dropped Dec-30 pilots.",
      "benefit_direction": "Zero wasted CU on conditional/blocked training while preserving exact specs (incl. Avalon-M1 flat collective advantage & LOrE early-only 0.05/0.25 bonus + depth<=2 buffer) for instant un-holding.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "0.00 CU monitor-only until explicit trigger receipts land.",
      "closure_basis": "Durable monitor M1 in handoffs/active/colab-training-program.md."
    },
    "M2": {
      "project_objective": "Track secondary kernel mechanisms whose adoption depends on P2/P4 empirical screens or future ISWA models.",
      "implementation_ref": "llama.cpp fork & intake-5151/5156/5167/5168/5183/5191/5200",
      "gap": "Live Qwen3.8/Qwen4 targets are GDN+Global hybrids (not ISWA SWA+Global, so #35442 -ctks/-ctvs mainly affects all-SWA DFlash2 or future ISWA models); GGUFlash planar INT8 repack must beat our zero-spill EXL3/MMQ; and MambaMolt/GhostCake C++/HIP kernels wait on P4 screen.",
      "operational_change": "Monitor at 0.00 CU: port #35442 (-ctks/-ctvs) if an ISWA target enters the active fleet or all-SWA DFlash2 KV becomes VRAM-bound; evaluate GGUFlash planar INT8 repack only if P2 invariance shows an HBM-BW gap vs EXL3/MMQ; open MambaMolt/GhostCake C++/HIP ports only if P4 clears GO; retain Tundra@cbae35ca on-demand pinned vision projector & #34126 im2col/mmq-few sub-items as reference.",
      "benefit_direction": "Prevents speculative C++/HIP code churn while keeping every verified performance principle indexed.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Monitor-only; triggers bound to P2/P4 receipts or future ISWA serving.",
      "closure_basis": "Durable monitor M2 in handoffs/active/kernel-champion-and-promotion.md."
    },
    "M3": {
      "project_objective": "Track secondary swarm/harness ergonomics that only matter after P7/P11 establish baseline value.",
      "implementation_ref": "epyc-orchestrator & intake-5165/5178/5179/5181/5193/5197",
      "gap": "Adding file-growth caps, full ProgramBench cleanroom images, or git-tracked MemFS before P7/P11 receipts would add premature complexity.",
      "operational_change": "Monitor at 0.00 CU: adopt EviMap per-edit file growth cap g(R)=floor(R/2) only if P11 harness edits bloat; evaluate running ProgramBench cleanroom tasks locally only if P7 needs harder external benchmarks; keep Pansophia redistribution permanently off (non-commercial research eval only); retain Letta workspace-trust gate & MemFS git-tracked memory as reference.",
      "benefit_direction": "Keeps P7 and P11 lean and falsifiable.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Monitor-only; triggers bound to P7/P11 receipts.",
      "closure_basis": "Durable monitor M3 in handoffs/active/harness-program.md."
    },
    "M4": {
      "project_objective": "Track optional scale-ups for STITCH, RASC, and quantization diagnostics gated on P5/P10 CPU results.",
      "implementation_ref": "epyc-orchestrator & intake-5164/5166/5172/5184",
      "gap": "STITCH 740K trains in ~22 min on 1 CPU core (P10), RASC's deterministic effect-class gate needs zero extra inference calls, and whole-answer overlap products are secondary to TV/CVaR-1%/confident flips.",
      "operational_change": "Monitor at 0.00 CU: trigger optional 1-2 G4-h Colab GPU STITCH sweep ONLY if P10 real-trace scale exceeds CPU budget; test RASC K=3 canonical-signature voting only if single-pass effect-class gating still leaks low-confidence reads; retain whole-continuation overlap product as a diagnostic note only.",
      "benefit_direction": "Avoids unnecessary GPU spend and inference latency tax until CPU baselines prove the need.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Monitor-only; triggers bound to P5/P10 receipts.",
      "closure_basis": "Durable monitor M4 in handoffs/active/routing-program.md."
    },
    "K1": {
      "project_objective": "Maintain deduplicated KB provenance across repeated URLs while ensuring operator-requested standalone experiments for Items 9-11 are NOT dropped.",
      "implementation_ref": "research/intake_index/ & intake-5089/4898/5093/5094/5015 + Wave-2 dups 3682/3679/3734",
      "gap": "Five input/expansion URLs (sokrypton/colabfold-agents/blob/main/CHAT.md = intake-5089, paradigmxyz/nanoclimb = intake-4898, eltokh7/weave-8b-v0.1 = intake-5093, keltokhy/weave = intake-5094, arXiv:2611.08615 s3 = intake-5015) and three Wave-2 llama.cpp issue refs (#33879 = 3682, #33791 = 3679, #33695 = 3734) already exist in the KB.",
      "operational_change": "Record all re-encounters cleanly in K1 with zero duplicate intake IDs while explicitly routing Daniele's unbuilt ColabFold/NanoClimb/Letta measurement harness to P7 and untested Weave-8B pre-reasoning context-graph pass to P8.",
      "benefit_direction": "Zero duplicate index rows and zero dropped operator experiments.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Knowledge-only ledger update in Stage 4.",
      "closure_basis": "Recorded as K1 in stage3-plan.md and stack-lifecycle-program.md."
    },
    "K2": {
      "project_objective": "Preserve full custody provenance for PDF fallbacks, inline text, GitHub API issue re-anchoring, and saturation stopping at Wave k=2.",
      "implementation_ref": "intake-5159/5174/5175 (stage1-unverified), intake-5187/5189/5190/5191 (gh api issue re-anchor), Wave-2 saturation stop",
      "gap": "Two PDFs (5159 harness-conjugacy paper/main.pdf 12 pp, 5175 avalonm1.pdf 81 pp) and 1 inline text (5174 [INLINE-1]) are stage1-unverified (zero unanchored claims promoted without companion verification); 4 GitHub /issues/ URLs initially hit fetch_sources.py README fallback and were re-anchored via gh api full issue+comments markdown under canonical verifier extractor identity; Wave-2's 9 remaining candidate links were exclusively KB dups (3682/3679/3734), upstream SFT datasets, raw CSVs, and a 5090 fork already analyzed in #34126.",
      "operational_change": "Record exact custody receipts in K2, confirming clean saturation at Wave k=2 (54 entries, 0 audit errors, 0 waivers, 0 SC76 not_entailed).",
      "benefit_direction": "100% auditable anchor custody across all 54 entries.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Knowledge-only custody record in Stage 4.",
      "closure_basis": "Recorded as K2 in stage3-plan.md and stack-lifecycle-program.md."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-5148",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml_cuda_mul_mat_id, mmf/mmvf) & AutoKernel tuning configs; intake-5148/5154/5185/5195 (MIT)",
      "mechanism": "MI210 MoE Counting Sort & AITER Small-M LM-Head / CU-Tree Kernel Tuning",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5154, intake-5185, intake-5195",
      "implementation_ref": "llama.cpp@v14.2.3 (ggml_cuda_mul_mat_id, mmf/mmvf) & AutoKernel tuning configs; intake-5148/5154/5185/5195 (MIT)",
      "mechanism": "MI210 MoE Counting Sort & AITER Small-M LM-Head / CU-Tree Kernel Tuning",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5149, intake-5188, intake-5189, intake-5199, intake-5201",
      "implementation_ref": "llama.cpp@v14.2.3 (src/models/dflash.cpp, llama-context.cpp, common/speculative.cpp) & 624 live MI210 Qwen4 traces; intake-5149/5151/5170/5188..5191/5198..5201 (MIT/Apache-2.0)",
      "mechanism": "DFlash2 Buffer Slicing, Graph Arenas, GGUFlash Tape-and-Fold Invariance & Adaptive Width Replay",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-5151",
      "implementation_ref": "llama.cpp@v14.2.3 (src/models/dflash.cpp, llama-context.cpp, common/speculative.cpp) & 624 live MI210 Qwen4 traces; intake-5149/5151/5170/5188..5191/5198..5201 (MIT/Apache-2.0)",
      "mechanism": "DFlash2 Buffer Slicing, Graph Arenas, GGUFlash Tape-and-Fold Invariance & Adaptive Width Replay",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-04"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-5170, intake-5190, intake-5198",
      "implementation_ref": "llama.cpp@v14.2.3 (src/models/dflash.cpp, llama-context.cpp, common/speculative.cpp) & 624 live MI210 Qwen4 traces; intake-5149/5151/5170/5188..5191/5198..5201 (MIT/Apache-2.0)",
      "mechanism": "DFlash2 Buffer Slicing, Graph Arenas, GGUFlash Tape-and-Fold Invariance & Adaptive Width Replay",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-05"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-5152, intake-5156, intake-5186, intake-5187, intake-5196",
      "implementation_ref": "llama.cpp fork HSF-5 host KV mirror (src/llama-kv-host-mirror.cpp) & ggml_cuda_fattn_parallel_blocks; intake-5152/5153/5156/5186/5187/5196 (Apache-2.0/MIT)",
      "mechanism": "Layer-Major Pinned Host KV Mirror, Parked-Chat Archive & WaveFit Proportional Split-KV",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-06"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-5153",
      "implementation_ref": "llama.cpp fork HSF-5 host KV mirror (src/llama-kv-host-mirror.cpp) & ggml_cuda_fattn_parallel_blocks; intake-5152/5153/5156/5186/5187/5196 (Apache-2.0/MIT)",
      "mechanism": "Layer-Major Pinned Host KV Mirror, Parked-Chat Archive & WaveFit Proportional Split-KV",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-07"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-5150, intake-5155",
      "implementation_ref": "llama.cpp ggml-cpu/ops.cpp & Qwen3.6/Qwen4/DS41F CPU/hybrid decode paths; intake-5150/5155/5167/5168/5183 (Apache-2.0/MIT)",
      "mechanism": "Zen 5 NPS4 Fused Reductions, Tundra AVX-512 CPU Lane & MambaMolt/GhostCake GDN State Screen",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-08"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-5167, intake-5168, intake-5183",
      "implementation_ref": "llama.cpp ggml-cpu/ops.cpp & Qwen3.6/Qwen4/DS41F CPU/hybrid decode paths; intake-5150/5155/5167/5168/5183 (Apache-2.0/MIT)",
      "mechanism": "Zen 5 NPS4 Fused Reductions, Tundra AVX-512 CPU Lane & MambaMolt/GhostCake GDN State Screen",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-09"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-5171, intake-5172, intake-5174, intake-5184, intake-5197",
      "implementation_ref": "INF-80 KLD verification harness & MIT Tundra@ae38e0d2 quality_metrics.py; intake-5171/5172/5174/5184/5197 (STRICTLY clean-room MIT Tundra + non-commercial personal research eval of Pansophia; ZERO MITNC-1.0/OptiQ-RG-1.0 code copy)",
      "mechanism": "Clean-Room Companion Quantization Tail Metrics (TV/CVaR/LDD/Flips) & Pansophia Heldout Audit",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-10"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-5173",
      "implementation_ref": "epyc-orchestrator/src/voice/tinyasr_adapter.py & scripts/benchmark/tinyasr_vs_whisper_offline_compare.py; intake-5173 (Apache-2.0 alesha-pro/tinyasr-server)",
      "mechanism": "TinyASR Engine-v2 Domain Hotword Boosting (<=2,000 Terms) & Frozen-WAV Comparator",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-11"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-5157, intake-5177, intake-5178, intake-5179, intake-5192, intake-5193, intake-5194, intake-5089, intake-4898",
      "implementation_ref": "epyc-root coordination/session-bus/BUS_PROTOCOL.md, epyc-orchestrator src/proactive_delegation/swarm_relay_dov.py, EIR scripts/kernel_rnd/autokernel/agentv_forum_lineage.py; intake-5157/5177..5179/5192..5194 + K1 re-encounters 5089/4898 (MIT/Apache-2.0)",
      "mechanism": "Standalone Operator-Run Swarm Architecture Benchmark (Letta vs ColabFold vs NanoClimb)",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-12"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-5093, intake-5094",
      "implementation_ref": "epyc-orchestrator frontdoor/worker_fast eval harness & eltokh7/weave-8b-v0.1 (CC-BY-NC-4.0, cleared for personal non-commercial lab per RULING-20261230-001); K1 re-encounters intake-5093/5094",
      "mechanism": "Weave-8B Pre-Reasoning Context-Graph Pass (50-200 Snippets Offline Paired Test)",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-13"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5158, intake-5159, intake-5160, intake-5161, intake-5162",
      "implementation_ref": "epyc-orchestrator monty_repl Python AST sandbox, typed tool layer, checkpoint/replay & Dec-27 Plan IR (intake-4921/4922/4949); intake-5158..5162 (MIT)",
      "mechanism": "Harness Conjugacy Design Checks: Policy-Outside-Snapshot, Portable Save/Restore & Plan IR Codec",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-14"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5164",
      "implementation_ref": "epyc-orchestrator orchestration/tool_effect_contracts.yaml, src/typed_decisions/effect_contracts.py, streamed n_probs=20 backend, GenerationMonitor, & real orchestrator trace logs; intake-5163/5164/5166",
      "mechanism": "Reversibility-Aware Tool Cascade (RASC), Token Arbitrage Mid-Turn Replay & CPU-Trained STITCH Error Detector",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-15"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-5163",
      "implementation_ref": "epyc-orchestrator orchestration/tool_effect_contracts.yaml, src/typed_decisions/effect_contracts.py, streamed n_probs=20 backend, GenerationMonitor, & real orchestrator trace logs; intake-5163/5164/5166",
      "mechanism": "Reversibility-Aware Tool Cascade (RASC), Token Arbitrage Mid-Turn Replay & CPU-Trained STITCH Error Detector",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-16"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-5166",
      "implementation_ref": "epyc-orchestrator orchestration/tool_effect_contracts.yaml, src/typed_decisions/effect_contracts.py, streamed n_probs=20 backend, GenerationMonitor, & real orchestrator trace logs; intake-5163/5164/5166",
      "mechanism": "Reversibility-Aware Tool Cascade (RASC), Token Arbitrage Mid-Turn Replay & CPU-Trained STITCH Error Detector",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-17"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-5165, intake-5180, intake-5181",
      "implementation_ref": "epyc-orchestrator AutoPilot BSV-2 accept path & EIR RunScopedForum; intake-5165/5180/5181 (MIT, validated on Qwen3.8-27B & Qwen3.8-Flash-Next)",
      "mechanism": "EviMap Measured Evidence Map, Leader Rerun-Before-Accept & Strict Fix Credit",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-18"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-5169, intake-5182",
      "implementation_ref": "handoffs/active/colab-training-program.md (open COLAB-SDPO-LORA-STACK-PILOT-1) & EIR scripts/colab_prep/; intake-5169/5182 (Apache-2.0)",
      "mechanism": "COLAB-SDPO-LORA-STACK-PILOT-1 Uniform-Rank, Decontamination & Retention Prep (Enriching Open Box)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-19"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5102, Steering#24",
      "implementation_ref": "EIR scripts/colab_prep/ (24h Drive checkpoint/resume + 20/10 smoke + G1-G6 gates); Steering #24 & #25",
      "mechanism": "Unblocked Colab S4 Wave A: BIFOCAL Long-Context Drafter & SelfForge Qwen Repair LoRA (~6-8 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-20"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-5115, intake-5116, Steering#25",
      "implementation_ref": "EIR scripts/colab_prep/ (24h Drive checkpoint/resume + 20/10 smoke + G1-G6 gates); Steering #24 & #25",
      "mechanism": "Unblocked Colab S4 Wave A: BIFOCAL Long-Context Drafter & SelfForge Qwen Repair LoRA (~6-8 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-21"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-5112, Steering#26",
      "implementation_ref": "EIR scripts/colab_prep/ + local conversation & orchestrator trace corpora; Steering #26 & #27",
      "mechanism": "Unblocked Colab S4 Wave B: Learner-1 Memory Writer (Mutation-Gated) & RSI-Galaxy Harness Distillation (~7-10 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-22"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5126, intake-5165, Steering#27",
      "implementation_ref": "EIR scripts/colab_prep/ + local conversation & orchestrator trace corpora; Steering #26 & #27",
      "mechanism": "Unblocked Colab S4 Wave B: Learner-1 Memory Writer (Mutation-Gated) & RSI-Galaxy Harness Distillation (~7-10 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-23"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-5117, Steering#28",
      "implementation_ref": "EIR scripts/colab_prep/ & EIR@9cee56a7f (S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1) + EIR@7fbfde47b (SDPO lam=1 GO); Steering #28 & #30",
      "mechanism": "Unblocked Colab S4 Wave C: AutoClimb SDPO Rubric RL & Combined StableReinforce+TAM vs SDPO Ablation (~6-9 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-24"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-5118, intake-5119, Steering#30",
      "implementation_ref": "EIR scripts/colab_prep/ & EIR@9cee56a7f (S4-RL-STABILITY-TAM-PASSK64-AND-TAIL-GATES-1) + EIR@7fbfde47b (SDPO lam=1 GO); Steering #28 & #30",
      "mechanism": "Unblocked Colab S4 Wave C: AutoClimb SDPO Rubric RL & Combined StableReinforce+TAM vs SDPO Ablation (~6-9 G4-h)",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261231-25"
      ],
      "basis": "Grounded against live origin/main (epyc-root@50815bb4d, epyc-orchestrator@7e4d504cd, epyc-inference-research@7fbfde47b, llama.cpp@v14.2.3) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-5169, intake-5175, intake-5176, intake-5015, Steering#31-#35",
      "implementation_ref": "handoffs/active/colab-training-program.md & intake-5169/5175/5176/5015; Steering #31-#35",
      "mechanism": "Hold conditional Colab items #31-#34 (2-seed LoRA forgetting repeat, new PreCogKV bridge, LoRA perturbation sensitivity,",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-26"
      ],
      "basis": "Preserved in durable monitor M1 with explicit empirical triggers and 0.00 CU speculative spend."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-5151, intake-5156, intake-5167, intake-5168, intake-5183, intake-5191, intake-5200",
      "implementation_ref": "llama.cpp fork & intake-5151/5156/5167/5168/5183/5191/5200",
      "mechanism": "Monitor secondary kernel paths in M2: #35442 (-ctks/-ctvs) for future ISWA targets, GGUFlash planar INT8 repack vs EXL3/",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-27"
      ],
      "basis": "Tracked in durable monitor M2 pending P2/P4 empirical gates."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-5165, intake-5178, intake-5179, intake-5181, intake-5193, intake-5197",
      "implementation_ref": "epyc-orchestrator & intake-5165/5178/5179/5181/5193/5197",
      "mechanism": "Monitor secondary swarm/harness ergonomics in M3: EviMap file-growth cap g(R), local ProgramBench cleanroom execution, P",
      "consumer": "handoffs/active/harness-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-28"
      ],
      "basis": "Tracked in durable monitor M3 pending P7/P11 baseline receipts."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-5164, intake-5166, intake-5172, intake-5184",
      "implementation_ref": "epyc-orchestrator & intake-5164/5166/5172/5184",
      "mechanism": "Monitor optional methodological scale-ups in M4: optional 1-2 G4-h Colab GPU sweep for STITCH only if real-trace scale e",
      "consumer": "handoffs/active/routing-program.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-29"
      ],
      "basis": "Tracked in durable monitor M4 pending P5/P10 CPU baselines."
    },
    {
      "scan_id": "SC-30",
      "source_ref": "intake-5089, intake-4898, intake-5093, intake-5094, intake-5015, intake-3682, intake-3679, intake-3734",
      "implementation_ref": "research/intake_index/ & intake-5089/4898/5093/5094/5015 + Wave-2 dups 3682/3679/3734",
      "mechanism": "Log 5 exact KB re-encounters (ColabFold CHAT.md, NanoClimb, Weave-8B model+repo, s3) + 3 Wave-2 KB-dup llama.cpp issues ",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-30"
      ],
      "basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB without dropping operator experiments."
    },
    {
      "scan_id": "SC-31",
      "source_ref": "intake-5159, intake-5174, intake-5175, intake-5187, intake-5189, intake-5190, intake-5191",
      "implementation_ref": "intake-5159/5174/5175 (stage1-unverified), intake-5187/5189/5190/5191 (gh api issue re-anchor), Wave-2 saturation stop",
      "mechanism": "Record custody ledger in K2: 3 stage1-unverified entries (2 PDFs + 1 inline), 4 gh-api re-anchored GitHub issues replaci",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "K2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261231-31"
      ],
      "basis": "Knowledge-only custody receipt K2."
    },
    {
      "scan_id": "SC-32",
      "source_ref": "intake-5172, intake-5184, intake-5197",
      "implementation_ref": "epyc-root@50815bb4d & epyc-orchestrator@7e4d504cd",
      "mechanism": "Enforce strict clean-room firewall on srose69/optiq (MITNC-1.0 'MIT + No Claude' + OptiQ-RG-1.0: 100% Codex-isolated, ZE",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: mitnc-1.0 ('no claude') and optiq-rg-1.0 prohibit claude access and code reuse; clean-room mit tundra@ae38e0d2 used in p5 while pansophia is non-commercial eval only",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261231-32"
      ],
      "basis": "Explicit license & clean-room firewall D1."
    },
    {
      "scan_id": "SC-33",
      "source_ref": "intake-5151, intake-5153, intake-5155, intake-5156, intake-5170, intake-5179, intake-5194, intake-5195",
      "implementation_ref": "epyc-root@50815bb4d & epyc-orchestrator@7e4d504cd",
      "mechanism": "Decline direct runtime dependency on foreign-ISA/cloud-locked artifacts: Hopper TMA/CuTe kernels (WaveFit), H100/sm_86 C",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: non-transferable foreign isa (sm_86/sm_90/gfx950) or cloud/external chat dependency; portable principles extracted into p1-p4 and p7",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261231-33"
      ],
      "basis": "Explicit hardware/platform dependency decline D2."
    },
    {
      "scan_id": "SC-34",
      "source_ref": "intake-5166, intake-5169, intake-5198, intake-5199, Steering#35",
      "implementation_ref": "epyc-root@50815bb4d & epyc-orchestrator@7e4d504cd",
      "mechanism": "Decline zero-shot AgentSlips simulated STITCH checkpoint import (fails real-trace transfer per 5166), concentrated layer",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: empirical non-transfer (agentslips), forgetting regression (concentrated lora), closed/divergent upstream diffs, and already-settled dec-30 drop receipts",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261231-34"
      ],
      "basis": "Explicit empirical/methodological decline D3."
    },
    {
      "scan_id": "SC-35",
      "source_ref": "intake-5162, intake-5170, intake-5178",
      "implementation_ref": "epyc-root@50815bb4d & epyc-orchestrator@7e4d504cd",
      "mechanism": "Decline running persistent always-on swarm chat agents directly on the live :8000 serving path, decline enabling Tundra'",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "decline: live serving stability, cross-session privacy isolation, and unbounded enumeration safety boundary",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261231-35"
      ],
      "basis": "Explicit operational safety decline D4."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261231-01",
      "source": "intake-5148",
      "action": "[inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA",
      "terminal_mapping": "P1 / KRN-HIP-MOE-COUNTING-SORT-1"
    },
    {
      "ledger_id": "RI-261231-02",
      "source": "intake-5154, intake-5185, intake-5195",
      "action": "[inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel",
      "terminal_mapping": "P1 / AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1"
    },
    {
      "ledger_id": "RI-261231-03",
      "source": "intake-5149, intake-5188, intake-5189, intake-5199, intake-5201",
      "action": "[inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B",
      "terminal_mapping": "P2 / SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1"
    },
    {
      "ledger_id": "RI-261231-04",
      "source": "intake-5151",
      "action": "[inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check",
      "terminal_mapping": "P2 / SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1"
    },
    {
      "ledger_id": "RI-261231-05",
      "source": "intake-5170, intake-5190, intake-5198",
      "action": "[non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty",
      "terminal_mapping": "P2 / SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1"
    },
    {
      "ledger_id": "RI-261231-06",
      "source": "intake-5152, intake-5156, intake-5186, intake-5187, intake-5196",
      "action": "[inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band)",
      "terminal_mapping": "P3 / KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1"
    },
    {
      "ledger_id": "RI-261231-07",
      "source": "intake-5153",
      "action": "[inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge",
      "terminal_mapping": "P3 / KV-WAVEFIT-PROPORTIONAL-SPLITKV-1"
    },
    {
      "ledger_id": "RI-261231-08",
      "source": "intake-5150, intake-5155",
      "action": "[inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes",
      "terminal_mapping": "P4 / CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1"
    },
    {
      "ledger_id": "RI-261231-09",
      "source": "intake-5167, intake-5168, intake-5183",
      "action": "[non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4",
      "terminal_mapping": "P4 / GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1"
    },
    {
      "ledger_id": "RI-261231-10",
      "source": "intake-5171, intake-5172, intake-5174, intake-5184, intake-5197",
      "action": "[non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration",
      "terminal_mapping": "P5 / QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1"
    },
    {
      "ledger_id": "RI-261231-11",
      "source": "intake-5173",
      "action": "[non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving",
      "terminal_mapping": "P6 / SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1"
    },
    {
      "ledger_id": "RI-261231-12",
      "source": "intake-5157, intake-5177, intake-5178, intake-5179, intake-5192, intake-5193, intake-5194, intake-5089, intake-4898",
      "action": "[non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation)",
      "terminal_mapping": "P7 / SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1"
    },
    {
      "ledger_id": "RI-261231-13",
      "source": "intake-5093, intake-5094",
      "action": "[inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass)",
      "terminal_mapping": "P8 / MEM-WEAVE-PREREASONING-GRAPH-PASS-1"
    },
    {
      "ledger_id": "RI-261231-14",
      "source": "intake-5158, intake-5159, intake-5160, intake-5161, intake-5162",
      "action": "[non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`)",
      "terminal_mapping": "P9 / HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1"
    },
    {
      "ledger_id": "RI-261231-15",
      "source": "intake-5164",
      "action": "[non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change)",
      "terminal_mapping": "P10 / RTG-RASC-REVERSIBILITY-SHADOW-GATE-1"
    },
    {
      "ledger_id": "RI-261231-16",
      "source": "intake-5163",
      "action": "[non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline",
      "terminal_mapping": "P10 / RTG-TOKENARB-MIDTURN-REPLAY-1"
    },
    {
      "ledger_id": "RI-261231-17",
      "source": "intake-5166",
      "action": "[non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal",
      "terminal_mapping": "P10 / RTG-STITCH-REALTRACE-DETECTOR-CPU-1"
    },
    {
      "ledger_id": "RI-261231-18",
      "source": "intake-5165, intake-5180, intake-5181",
      "action": "[non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact)",
      "terminal_mapping": "P11 / AP-EVIMAP-RERUN-GATE-AND-CREDIT-1"
    },
    {
      "ledger_id": "RI-261231-19",
      "source": "intake-5169, intake-5182",
      "action": "[non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses",
      "terminal_mapping": "P12 / COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1"
    },
    {
      "ledger_id": "RI-261231-20",
      "source": "intake-5102, Steering#24",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation",
      "terminal_mapping": "P13 / COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1"
    },
    {
      "ledger_id": "RI-261231-21",
      "source": "intake-5115, intake-5116, Steering#25",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA",
      "terminal_mapping": "P13 / COLAB-SELFFORGE-QWEN-REPAIR-LORA-1"
    },
    {
      "ledger_id": "RI-261231-22",
      "source": "intake-5112, Steering#26",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA",
      "terminal_mapping": "P14 / COLAB-LEARNER1-MEMORY-WRITER-LORA-1"
    },
    {
      "ledger_id": "RI-261231-23",
      "source": "intake-5126, intake-5165, Steering#27",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`)",
      "terminal_mapping": "P14 / COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1"
    },
    {
      "ledger_id": "RI-261231-24",
      "source": "intake-5117, Steering#28",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA",
      "terminal_mapping": "P15 / COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1"
    },
    {
      "ledger_id": "RI-261231-25",
      "source": "intake-5118, intake-5119, Steering#30",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs",
      "terminal_mapping": "P15 / COLAB-STABLEREINFORCE-TAM-VS-SDPO-1"
    },
    {
      "ledger_id": "RI-261231-26",
      "source": "intake-5169, intake-5175, intake-5176, intake-5015, Steering#31-#35",
      "action": "Hold conditional Colab items #31-#34 (2-seed LoRA forgetting repeat, new PreCogKV bridge, LoRA perturbation sensitivity, post-P7 swarm-native worker RL using Avalon-M1 RLCR + LOrE + s3) and standing holds #35 (PHOTON-27B, DS41F-1214 DFlash2, blocked Qwen4 own-harness RL, zero repeat of 6 dropped Dec-30 pilots) at 0.00 CU in M1.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261231-27",
      "source": "intake-5151, intake-5156, intake-5167, intake-5168, intake-5183, intake-5191, intake-5200",
      "action": "Monitor secondary kernel paths in M2: #35442 (-ctks/-ctvs) for future ISWA targets, GGUFlash planar INT8 repack vs EXL3/MMQ, MambaMolt/GhostCake C++/HIP ports gated on P4 screen, Tundra@cbae35ca on-demand pinned vision projector, and #34126 5090 sub-optimizations.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261231-28",
      "source": "intake-5165, intake-5178, intake-5179, intake-5181, intake-5193, intake-5197",
      "action": "Monitor secondary swarm/harness ergonomics in M3: EviMap file-growth cap g(R), local ProgramBench cleanroom execution, Pansophia non-redistribution boundary, and Letta MemFS / workspace-trust gate.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261231-29",
      "source": "intake-5164, intake-5166, intake-5172, intake-5184",
      "action": "Monitor optional methodological scale-ups in M4: optional 1-2 G4-h Colab GPU sweep for STITCH only if real-trace scale exceeds P10 CPU budget, RASC K=3 canonical-signature voting if single-pass effect gate leaks, and whole-continuation overlap summaries.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261231-30",
      "source": "intake-5089, intake-4898, intake-5093, intake-5094, intake-5015, intake-3682, intake-3679, intake-3734",
      "action": "Log 5 exact KB re-encounters (ColabFold CHAT.md, NanoClimb, Weave-8B model+repo, s3) + 3 Wave-2 KB-dup llama.cpp issues in K1 without duplicate intake IDs while executing Daniele's requested standalone experiments in P7 and P8.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261231-31",
      "source": "intake-5159, intake-5174, intake-5175, intake-5187, intake-5189, intake-5190, intake-5191",
      "action": "Record custody ledger in K2: 3 stage1-unverified entries (2 PDFs + 1 inline), 4 gh-api re-anchored GitHub issues replacing README fallbacks, and clean Wave-2 saturation stop at 54 entries.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "RI-261231-32",
      "source": "intake-5172, intake-5184, intake-5197",
      "action": "Enforce strict clean-room firewall on srose69/optiq (MITNC-1.0 'MIT + No Claude' + OptiQ-RG-1.0: 100% Codex-isolated, ZERO Claude exposure, ZERO OptiQ code/formula copy — P5 uses MIT Tundra@ae38e0d2 only) and kernovantresearch/pansophia (license: other, 100% Codex-isolated, non-commercial personal research eval only per RULING-20261230-001, zero redistribution).",
      "terminal_mapping": "decline: mitnc-1.0 ('no claude') and optiq-rg-1.0 prohibit claude access and code reuse; clean-room mit tundra@ae38e0d2 used in p5 while pansophia is non-commercial eval only"
    },
    {
      "ledger_id": "RI-261231-33",
      "source": "intake-5151, intake-5153, intake-5155, intake-5156, intake-5170, intake-5179, intake-5194, intake-5195",
      "action": "Decline direct runtime dependency on foreign-ISA/cloud-locked artifacts: Hopper TMA/CuTe kernels (WaveFit), H100/sm_86 CUDA binaries (GGUFlash, Tundra), gfx950 bf16 dot2 / FP8 paths (aiter #9075), Letta Cloud hosted remote computers, and external Slack/Telegram/Discord chat plugins.",
      "terminal_mapping": "decline: non-transferable foreign isa (sm_86/sm_90/gfx950) or cloud/external chat dependency; portable principles extracted into p1-p4 and p7"
    },
    {
      "ledger_id": "RI-261231-34",
      "source": "intake-5166, intake-5169, intake-5198, intake-5199, Steering#35",
      "action": "Decline zero-shot AgentSlips simulated STITCH checkpoint import (fails real-trace transfer per 5166), concentrated layer-wise LoRA rank allocation or calibration-NLL rank selection (worse forgetting per 5169), textual 1:1 backport of closed/divergent upstream diffs (#33429/#35740) without fork reconciliation, and repeating the 6 dropped Dec-30 Colab pilots.",
      "terminal_mapping": "decline: empirical non-transfer (agentslips), forgetting regression (concentrated lora), closed/divergent upstream diffs, and already-settled dec-30 drop receipts"
    },
    {
      "ledger_id": "RI-261231-35",
      "source": "intake-5162, intake-5170, intake-5178",
      "action": "Decline running persistent always-on swarm chat agents directly on the live :8000 serving path, decline enabling Tundra's cross-chat 32K corpus ring on any multi-user endpoint (cross-session leakage), and decline autonomous exhaustive self-modifying harness enumerators (5162).",
      "terminal_mapping": "decline: live serving stability, cross-session privacy isolation, and unbounded enumeration safety boundary"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on 30 external URLs + 1 inline source ([INLINE-1] superalesha on quantization metrics) + 2 literature expansion refs (Avalon-M1, arXiv:2612.13552) with 35 operator steering items and directive: 'Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.'",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Completed 3 Stage-2 sweeps to clean saturation (Waves 0+1+2): 54 deep-dived entries (intake-5148..5201 across 24 workers: 27 W0 + 17 W1 + 10 W2, incl. 4 re-anchored GitHub issues via gh api), 5 exact KB re-encounters logged in K1 without duplicate IDs (while filing operator-requested standalone experiments in P7 & P8), MITNC-1.0 srose69/optiq + pansophia 100% Codex-isolated; audit_stage2_quality PASS exit 0 (0 errors, 0 waivers); SC76 593/593 exit 0 (0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. llama.cpp MoE counting sort (https://github.com/ggml-org/llama.cpp/pull/36189): replaces host-side per-expert scan in ggml_cuda_mul_mat_id with a two-pass counting sort; direct backport for Qwen4-35B-A3B and large-expert MoEs (INF-65 / INF-06).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Bound directly to KRN-HIP-MOE-COUNTING-SORT-1 (P1) including the PR's GGML_ASSERT bounds check on expert_to_use, ROCm MUL_MAT_ID TBO parity, and MI210 gfx90a Qwen4-35B-A3B / DS41F prefill+decode ABBA."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. llama.cpp DFlash draft buffer reduction (https://github.com/ggml-org/llama.cpp/pull/33537): stops treating DFlash as an encoder and slices hidden states before output projection (-86.1% buffer on Orin Nano); backport into llama.cpp fork and run DFlash2 parity test (INF-50).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Expanded 7 upstream companion PRs/issues (#35503, #35501, #34109, #34126, #33429, #35740, #35442, #31156); verified fork still uses llama_encode(ctx_dft) so P2 (SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1) ports inp_out_ids slicing (preserving is_block full-block rows and encoder flag), instruments inject/draft HIP-graph reuse (#35740/#31156), and tests optional --spec-draft-full-block (#35503/#35501)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. SGLang AVX-512 shared-memory all-reduce (https://github.com/sgl-project/sglang/pull/62929): fused OpenMP regions, 64B AVX-512 + AVX512-BF16 conversion, direct local reads, aligned acquire/release flags with cpu_pause; reuse across NPS4 NUMA nodes (INF-70 / INF-45).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Bound to CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1 (P4): transfers single-region fused OpenMP, per-thread aligned peer flags, local-slice in-place read, AVX512-BF16 native convert, and global-rank-ordered combine rules to EPYC Zen 5 NPS4 multi-group reductions (noting live CPU decode is single-process llama.cpp, not multi-process IPC shm)."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. GGUFlash lossless speculative decoding (https://arxiv.org/abs/2612.48743): load-time INT8 weight repacking, fixed reduction order across verification rows, position-keyed sampling, and tape-and-fold GDN rollback; extend SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 parity work (INF-50 / INF-65).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Bound to SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1 (P2): ports fixed-K fixed-order cross-wave MMQ INT8 MFMA + serial split-K FA invariance comparator (widths 1..16), tape-and-fold GDN rollback with explicit __fmaf_rn rounding, and (seed, position)-keyed sampling parity; planar INT8 weight repack tracked conditionally in M2 vs existing EXL3/MMQ."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. vLLM layer-major CPU KV offload (https://github.com/vllm-project/vllm/pull/72723): layer-major host KV layout, contiguous-run coalescing never crossing pinned registration boundaries, NUMA node 0 pinning (INF-59 / INF-45 / kv-cache-program.md).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded companions #77195 (intake-5186), #77160 (intake-5187), and #77712 (intake-5196); bound to KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1 (P3) on llama-kv-host-mirror.cpp (HSF-5) with gcd(page, row)-aligned slabs, block-safe pin cuts, planning microbench, and aligned-vs-staggered p99.9 / 64 MiB byte-cap gating."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. WaveFit INT4 KV decode attention (https://arxiv.org/abs/2612.48034): smaller thread blocks for higher occupancy, length-aware proportional split selection via fitted T_fix+T_run+T_red wave model, and INT4 KV reads (INF-59 / kv-cache-program.md).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Bound to KV-WAVEFIT-PROPORTIONAL-SPLITKV-1 (P3) extending ggml_cuda_fattn_parallel_blocks on MI210 gfx90a with proportional per-sequence split selection over wave budgets K in {1,2,3,4,6,8}, wave rounding, and atomic last-CTA merge; Hopper TMA/CuTe kernels declined in D2."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. AITER few-row LM head tuning (https://github.com/ROCm/aiter/pull/10113): LOAD_B_NK N-major weight load, two thin entries over one body, per-CU-count tuning tables, and small-M row bucketing (INF-06 AutoKernel / INF-50).",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Expanded companions ROCm/aiter #10116 (intake-5185, odd-N N=513 gate crash & eager-vs-graph host caveat) and #9075 (intake-5195, exact-M smw scalar-FMA / smbm 4x4x4 BF16 MFMA); bound to AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1 (P1) for MI210 gfx90a (104 CUs)."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. Tundra CPU lane and host-RAM KV archive (Tundra@735c6c37 & @cbae35ca): runtime AVX2/AVX-512 CPU dispatch, borrowing unused compressed KV for hot experts, locked host-RAM KV slabs, and whole-vs-chunked restore (INF-70 / INF-45 / INF-77).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Split cleanly across P3 (KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1: locked host-RAM KV slabs + whole-vs-chunked restore) and P4 (CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1: AVX-512 VNNI/VBMI/BF16 CPU lane + unused compressed-KV hot-expert borrowing); on-demand pinned vision projector tracked in M2."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. Letta swarm architectures (https://www.letta.com/blog/studying-swarm-architectures/): evaluate (A) disjoint-hardware orchestration throughput (Dynamic Workflows vs P2P board vs current Metaharness) and (B) hard-task mixed-model swarm escalation tier (PLUMB integrator + fast explorers + shared board) at matched WeightedTokenLedger budgets; expand refs 13-15 (Avalon-M1, arXiv:2612.13552, s3).",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Expanded all 3 literature refs (intake-5175 avalonm1.pdf, intake-5176 arXiv:2612.13552, intake-5015 s3 re-encounter) plus SwarmChat/Letta-Code repos & internals (intake-5177..5179, 5192..5194); bound directly to standalone operator-run SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 (P7) covering BOTH (A) disjoint-hardware goodput and (B) hard-task escalation + routing trigger, with later swarm-native RL in M1."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. ColabFold versus NanoClimb sharing measurement (CHAT.md / nanoclimb; follow-up to intake-5088..5092 & 4898): DO NOT drop as duplicate; create standalone operator-run experiment reusing BUS_PROTOCOL.md, swarm_relay_dov.py, and agentv_forum_lineage.py comparing clean-context NanoClimb legs vs structured-board sharing + PLUMB integrator + no-chat control in WeightedTokenLedger.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Logged exact URL re-encounters in K1 without duplicate intake IDs AND filed the exact standalone operator-run measurement experiment in SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 (P7) reusing BUS_PROTOCOL.md, swarm_relay_dov.py, and agentv_forum_lineage.py with SwarmChat PolicyGate & ProgramBench TOML configs."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. Weave-8B pre-reasoning context pass (eltokh7/weave-8b-v0.1 / keltokhy/weave; follow-up to intake-5093/5094): do NOT reopen dropped memory-selection replacement; propose small offline paired test pre-structuring 50-200 retrieved snippets before frontdoor/worker_fast reasons vs raw and compact baseline annotation.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Logged re-encounters in K1 and filed MEM-WEAVE-PREREASONING-GRAPH-PASS-1 (P8) strictly scoped to the untested 50-200 snippet pre-reasoning relation-graph pass (raw vs compact baseline vs Weave-8B graph measuring accuracy, reasoning tokens, and E2E latency; inference-only, cleared under RULING-20261230-001 non-commercial research lab policy)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. Harness Conjugacy (LispMachineLab/harness-conjugacy + paper/CONJUGACY/RECOVERY/WIDTH): distill design consequences for epyc-orchestrator & UFH (host policy outside writable snapshot vs monty_repl, single save/restore portable envelope, plans-as-data tied to Dec-27 Plan IR); do not re-verify Lean proof.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Bound directly to HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1 (P9) auditing monty_repl policy/budget isolation, specifying a canonical portable (snapshot+datum) save/restore envelope, and adding same-codec Plan IR preservation tests without touching the Lean 4 proof."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. Token Arbitrage (https://arxiv.org/abs/2612.48596): training-free entropy-triggered mid-turn hand-off from frontier to k parallel small-model continuations with first-valid commit (no judge); mid-turn escalation alternative and baseline before swarm tier (routing-program.md).",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Bound to RTG-TOKENARB-MIDTURN-REPLAY-1 (P10) as an offline replay overlay using existing streamed n_probs=20 logprobs (64-tok rolling entropy < theta in {0.02, 0.05, 0.2}, k=3 continuations across disjoint MI210/EPYC servers, GenerationMonitor loop guard)."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. RASC reversibility-aware tool cascade (https://arxiv.org/abs/2612.47899): execute confident reversible reads directly while deferring every drafted write to target; extend validate-first formalizer (epyc-orchestrator / routing-program.md).",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Bound to RTG-RASC-REVERSIBILITY-SHADOW-GATE-1 (P10) implementing default-off shadow gate 1[effect_class == read-only] over orchestration/tool_effect_contracts.yaml after TD-29.M2 validate-first, wiring HaltReason.DESTRUCTIVE_TOOL behind flag."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. EviMap harness optimization memory (https://arxiv.org/abs/2612.48915): measured evidence map + rerun apparent fixes before accepting edits (autopilot-program.md / INF-06 AutoKernel).",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Expanded EviMap/EviMap (intake-5180) and EviMap-Harnesses (intake-5181, evaluated on Qwen3.8-27B / Qwen3.8-Flash-Next!); bound to AP-EVIMAP-RERUN-GATE-AND-CREDIT-1 (P11) adding Eq.-8 leader rerun-before-accept, Jeffreys stability groups, and Eq.-9 strict fix credit behind a default-off AutoPilot/AutoKernel flag (0 live E24 impact)."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. STITCH small error detector (https://arxiv.org/abs/2612.47830): sub-million-param pre-execution action error scorer with success-only conformal alarm; candidate decision-model signal for swarm escalation trigger trained on real project traces.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Stage-2 deep dive (intake-5166) revealed STITCH's 740K causal transformer trains in ~22 min on a single CPU core and simulated AgentSlips pretraining fails to transfer to real traces -> bound to zero-CU CPU RTG-STITCH-REALTRACE-DETECTOR-CPU-1 (P10) training Feature GBM + from-scratch 740K transformer on real orchestrator trace folds (optional 1-2 G4-h Colab GPU scale-up monitored in M4)."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. MambaMolt recurrent state truncation (https://arxiv.org/abs/2612.48579): low-rank (U, Sigma_fp32, V_fp16) incremental SVD state factors, HRC rank-8 for Qwen hybrids, readout-first fusion (INF-59 / kv-cache-program.md).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Expanded MambaMolt_Code (intake-5183); bound to offline zero-GPU roofline & accuracy screen GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1 (P4) on Qwen3.6/Qwen4 GDN states (noting RWT instability guard) gating any C++/HIP port in M2."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. GhostCake host-memory recurrent states (https://arxiv.org/abs/2612.47987): pinned CPU updater threads on nearest NUMA node, in-place sparse host-row updates, output-first deferred writes, compiler-derived bit-identical updates (INF-45 / INF-70).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Bound alongside MambaMolt in GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1 (P4) evaluating per-token touched bytes vs full GDN state capacity and NPS4 host-tier crossover before any HIP/CPU runtime implementation in M2."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. Layer-wise LoRA rank placement (https://arxiv.org/abs/2612.48685): uniform ranks lose less IFEval (-0.74 vs -1.85..-3.14 pp) than concentrated allocations; keep uniform LoRA ranks as default for COLAB-SDPO-LORA-STACK-PILOT-1 and measure retention.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Expanded costadev00/low-rank-eval-catastrophic-forgetting (intake-5182); bound to COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1 (P12) folding uniform r=16 default, 4-stage decontamination, loss-token budget accounting, stage-decomposed A/B/N retention scoring, and 2-seed checks directly into already-open COLAB-SDPO-LORA-STACK-PILOT-1."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "20. Tundra adaptive DFlash2 drafting (Tundra@d421e099): calibrated acceptance table by draft position, cost-based verify width 0..7, DFlash2-vs-MTP ms picker, 32K corpus ring with cooldown; recalibrate on 624 live MI210 Qwen4 traces (INF-50).",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Bound to SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1 (P2) offline replay on the 624 live MI210 Qwen4 traces (paired with llama.cpp #33429/#34109 ANS verify-cost pricing and CAFE-3 reconciliation); multi-user server corpus-ring sharing declined in D4."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "21. Tundra and optiq quantization quality metrics (Tundra@ae38e0d2 ; optiq-quality.md ; [INLINE-1]): TV, CVaR-1%/10%, LDD, confident flips >=1 nat as companion gates alongside KLD for EXL3, Q4_K_M, IQ4_XS (INF-80).",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Enforced strict MITNC-1.0 + OptiQ-RG-1.0 firewall (100% Codex-only across Stage 2 & SC76, ZERO OptiQ code/formula copy in D1); expanded kernovantresearch/pansophia (intake-5197); bound clean-room MIT Tundra@ae38e0d2 companion metrics + Pansophia heldout multilingual audit to QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1 (P5)."
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "22. TinyASR server (https://github.com/alesha-pro/tinyasr-server): Rust OpenAI-compatible local STT server with up to 2,000 hotwords per request; compare with TinyASR C API adapter on frozen WAVs (INF-79).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Verified Apache-2.0; bound to SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1 (P6) extending epyc-orchestrator/src/voice/tinyasr_adapter.py and scripts/benchmark/tinyasr_vs_whisper_offline_compare.py with engine-v2 <=2,000-term domain hotwords (boost 1.3, beam 4) vs live :9000 Whisper."
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "23. COLAB INF-89, SDPO LoRA for a production role: run COLAB-SDPO-LORA-STACK-PILOT-1 with SDPO (lambda=1) and uniform LoRA ranks (3-4 G4-h) on worker_fast LFM2.5-1.2B or coder_escalation verified bug fixes after T1-T4 soak.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "COLAB-SDPO-LORA-STACK-PILOT-1 is ALREADY OPEN in colab-training-program.md (no duplicate box!); P12 (COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1) immediately lands its 0-CU decontamination, uniform r=16 default, and A/B/N retention guard prep so S4 can execute cleanly once the T1-T4 soak closes."
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "24. COLAB INF-89, BIFOCAL long-context drafter (3-4 G4-h): train grouped-query anchor residuals so DFlash2 can read distant target KV; return GGUF drafter, measure acceptance/tok/s below & above 2,048 tokens + KLD.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Unblocked under RULING-20261230-001 (3,349.78 CU available); filed as COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1 (P13, 3-4 G4-h cap, 24h Drive checkpoint/resume, paired with SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1)."
    },
    {
      "seq": 26,
      "stage": 1,
      "verbatim": "25. COLAB INF-89, SelfForge-style Qwen repair LoRA (3-4 G4-h): train rank-16 attention LoRA on verifier-filtered kernel and coding traces; return GGUF LoRA, measure first-pass & one-repair success on held-out gfx90a/Zen 5 tasks, KLD, tok/s.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Unblocked under RULING-20261230-001; filed as COLAB-SELFFORGE-QWEN-REPAIR-LORA-1 (P13, 3-4 G4-h cap, uniform r=16 attention LoRA on verified local traces, G1-G6 OPSD gates + local MI210/Zen 5 ABBA & KLD)."
    },
    {
      "seq": 27,
      "stage": 1,
      "verbatim": "26. COLAB INF-89, Learner-1 memory writer (4-6 G4-h): train small auxiliary Qwen memory writer after passing verifier mutation tests (sole remaining memory-writer training option after MemSP dropped); return GGUF LoRA.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Unblocked under RULING-20261230-001 with explicit pre-spend verifier mutation-test gate; filed as COLAB-LEARNER1-MEMORY-WRITER-LORA-1 (P14, 4-6 G4-h cap, factual support + redundant-write rate + KLD + tok/s validation)."
    },
    {
      "seq": 28,
      "stage": 1,
      "verbatim": "27. COLAB INF-89, RSI-Galaxy harness distillation (3-4 G4-h): fine-tune smaller Qwen4-class model on diverse multi-trial-verified successful project traces; return GGUF LoRA vs static-harness baseline, KLD, tok/s.",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Unblocked under RULING-20261230-001; filed as COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1 (P14, 3-4 G4-h cap, EviMap-style repeated-trial trace filter + G1-G6 gates + static-harness baseline comparison)."
    },
    {
      "seq": 29,
      "stage": 1,
      "verbatim": "28. COLAB INF-89, AutoClimb rubric RL (4-6 G4-h): run capped 4B pilot with compiler and verifier rewards using promoted SDPO (lam=1) recipe; return GGUF LoRA, measure held-out success, Pass@1, Pass@8, KLD, tok/s.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Unblocked under RULING-20261230-001; filed as COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1 (P15, 4-6 G4-h cap, compiler+verifier rewards with SDPO lam=1, Pass@1/Pass@8 + local KLD/tok/s)."
    },
    {
      "seq": 30,
      "stage": 1,
      "verbatim": "29. COLAB INF-89, STITCH-style escalation detector (1-2 G4-h estimate): train small error detector on real project traces for swarm escalation trigger; measure AUROC, false alarms, EPYC latency, task success.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Upgraded to immediate 0.00 CU CPU execution in RTG-STITCH-REALTRACE-DETECTOR-CPU-1 (P10) because intake-5166 confirms the 740K causal transformer trains in ~22 min on 1 CPU core (retaining 1-2 G4-h Colab GPU scale-up in M4 if larger real-trace sweeps exceed CPU budget)."
    },
    {
      "seq": 31,
      "stage": 1,
      "verbatim": "30. COLAB INF-89, Combined RL ablation (2-3 G4-h): test StableReinforce with Tail-Aware Masking in one shared 4B RL comparison against promoted SDPO recipe; return GGUF LoRAs, measure reward stability, accuracy, Pass@k, KLD, tok/s.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Unblocked under RULING-20261230-001 (P14 TAM/pass@64 gates already landed at EIR@9cee56a7f!); filed as COLAB-STABLEREINFORCE-TAM-VS-SDPO-1 (P15, 2-3 G4-h cap, shared 4B comparison vs promoted SDPO lam=1)."
    },
    {
      "seq": 32,
      "stage": 1,
      "verbatim": "31. COLAB INF-89, lower priority, Uniform vs concentrated LoRA ranks (3-6 G4-h): repeat sequential LoRA comparison across two seeds ONLY if SDPO pilot shows forgetting.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Tracked as trigger-gated conditional monitor in M1 (0.00 CU until COLAB-SDPO-LORA-STACK-PILOT-1 shows measurable prior-role retention loss)."
    },
    {
      "seq": 33,
      "stage": 1,
      "verbatim": "32. COLAB INF-89, lower priority, PreCogKV bridge (3-6 G4-h): train a new bridge ONLY if released Apache-2.0 NativeMapperV3 weights underperform.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Tracked as trigger-gated conditional monitor in M1 (0.00 CU until KV-PRECOG-PREFILL-RATIO-AND-SWAT-SEAM-1 evaluates released NativeMapperV3 weights)."
    },
    {
      "seq": 34,
      "stage": 1,
      "verbatim": "33. COLAB INF-89, lower priority, LoRA weight perturbation sensitivity (1-2 G4-h): test sensitivity to weight perturbations.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Tracked as low-priority conditional monitor in M1 (0.00 CU until core SDPO/BIFOCAL/SelfForge/Learner-1/RSI-Galaxy/AutoClimb wave finishes)."
    },
    {
      "seq": 35,
      "stage": 1,
      "verbatim": "34. COLAB INF-89, later swarm-native training (sources 9 & 10; 4-6 G4-h): AFTER local swarm comparison, train small open-weight worker to coordinate through shared board (Avalon-M1 RLCR + LOrE + s3).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Tracked as sequence-gated monitor in M1 (0.00 CU until SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 P7 completes; incorporates Avalon-M1 intake-5175 RLCR collective advantage + LOrE intake-5176 early-only exploration bonus & depth<=2 buffer)."
    },
    {
      "seq": 36,
      "stage": 1,
      "verbatim": "35. COLAB INF-89, current state: do not repeat the 6 dropped Dec 30 pilots; keep COLAB-PHOTON-KV-COMPRESSOR-27B-1 and DS41F-1214 DFlash2 on operator holds; keep Qwen4 own-harness RL blocked by HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO (-8.00 pp); Weave paired test is inference only.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Enforced across M1/D3/P8: zero repeat of the 6 dropped Dec-30 pilots, PHOTON-27B & DS41F-1214 DFlash2 holds untouched, Qwen4 own-harness RL stays BLOCKED (-8.00 pp), and P8 Weave pre-reasoning graph pass is strictly inference-only."
    }
  ],
  "outcome_reviews": {
    "RI-261231-01": {
      "required_outcome": "ROCm MUL_MAT_ID TBO passes 100% with GGML_ASSERT bounds and paired MI210 Qwen4/DS41F prefill+decode ABBA receipt is filed.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KRN-HIP-MOE-COUNTING-SORT-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-HIP-MOE-COUNTING-SORT-1",
          "task_text": "- [ ] **KRN-HIP-MOE-COUNTING-SORT-1** [inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA — done when: ROCm `MUL_MAT_ID` TBO passes `100%` and paired MI210 ABBA latency/tok/s receipt with GO/DROP verdict is filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1]",
          "acceptance": "ROCm MUL_MAT_ID TBO passes 100% with GGML_ASSERT bounds and paired MI210 Qwen4/DS41F prefill+decode ABBA receipt is filed."
        }
      ]
    },
    "RI-261231-02": {
      "required_outcome": "gfx90a odd-N & exact-M correctness/timing receipt (both HIP-graph replay and eager host time) and CU-tree unit tests pass in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1 in handoffs/active/autokernel-akx-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1",
          "task_text": "- [ ] **AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1** [inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel — done when: `gfx90a` correctness/odd-N sweep, graph-vs-eager ABBA timing vs incumbent `mmf`/`mmvf`, and CU-tree unit tests are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "gfx90a odd-N & exact-M correctness/timing receipt (both HIP-graph replay and eager host time) and CU-tree unit tests pass in EIR."
        }
      ]
    },
    "RI-261231-03": {
      "required_outcome": "DFlash2 buffer MiB reduction, HIP-graph reuse counts, greedy parity, and deep-context full-block ABBA receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1",
          "task_text": "- [ ] **SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1** [inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B — done when: experimental MI210/Cool-48T draft-buffer MiB reduction, HIP-graph reuse counts, bit-exact greedy parity, and `d16K`/`d64K` ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "DFlash2 buffer MiB reduction, HIP-graph reuse counts, greedy parity, and deep-context full-block ABBA receipt filed in EIR."
        }
      ]
    },
    "RI-261231-04": {
      "required_outcome": "Width 1..16 invariance, tape-and-fold GDN rollback parity/cost, and (seed,pos) RNG parity receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1",
          "task_text": "- [ ] **SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1** [inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check — done when: MI210/Cool-48T width `1..16` invariance, tape-and-fold vs snapshot rollback latency/VRAM/parity, and stochastic sampling parity receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Width 1..16 invariance, tape-and-fold GDN rollback parity/cost, and (seed,pos) RNG parity receipt filed in EIR."
        }
      ]
    },
    "RI-261231-05": {
      "required_outcome": "Offline 624-trace replay + unit tests + GO/DROP gate for adaptive width/ANS/DFlash2-vs-MTP picker filed in EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1 in handoffs/active/speculative-decoding.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1",
          "task_text": "- [ ] **SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1** [non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty — done when: offline replay script, unit tests, and paired regret/expected-tok/s receipt with GO/DROP gate for any C++ runtime port are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2]",
          "acceptance": "Offline 624-trace replay + unit tests + GO/DROP gate for adaptive width/ANS/DFlash2-vs-MTP picker filed in EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-06": {
      "required_outcome": "Layer-major coalesced PCIe Gen4 GB/s, planning microbench, and aligned-vs-staggered p99/p99.9 ABBA receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1",
          "task_text": "- [ ] **KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1** [inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band) — done when: PCIe Gen4 H2D/D2H GB/s, planning microbench, and aligned-vs-staggered `p99`/`p99.9` receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "Layer-major coalesced PCIe Gen4 GB/s, planning microbench, and aligned-vs-staggered p99/p99.9 ABBA receipt filed in EIR."
        }
      ]
    },
    "RI-261231-07": {
      "required_outcome": "WaveFit gfx90a FLASH_ATTN_EXT parity + mixed-length batch ABBA speedup/BW receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KV-WAVEFIT-PROPORTIONAL-SPLITKV-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-WAVEFIT-PROPORTIONAL-SPLITKV-1",
          "task_text": "- [ ] **KV-WAVEFIT-PROPORTIONAL-SPLITKV-1** [inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge — done when: MI210 `gfx90a` mixed-length batch parity (`FLASH_ATTN_EXT` TBO) and paired decode-latency/effective-BW ABBA receipt vs static split-KV on Qwen4/Qwen3.8 are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "WaveFit gfx90a FLASH_ATTN_EXT parity + mixed-length batch ABBA speedup/BW receipt filed in EIR."
        }
      ]
    },
    "RI-261231-08": {
      "required_outcome": "Bit-identical parity and Cool-48T ABBA receipt comparing NPS4 fused reduce and Tundra AVX-512 expert/KV-borrow lane vs v14.2.3 filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1",
          "task_text": "- [ ] **CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1** [inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes — done when: bit-identical parity and Cool-48T ABBA latency/tok/s receipt with GO/DROP verdict are filed in `epyc-inference-research` [owner: S2]",
          "acceptance": "Bit-identical parity and Cool-48T ABBA receipt comparing NPS4 fused reduce and Tundra AVX-512 expert/KV-borrow lane vs v14.2.3 filed in EIR."
        }
      ]
    },
    "RI-261231-09": {
      "required_outcome": "Offline MambaMolt error/rank-8 & GhostCake NPS4 roofline receipt + unit tests + GO/DROP verdict for M2 ports filed in EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1",
          "task_text": "- [ ] **GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1** [non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4 — done when: offline accuracy/error + roofline crossover receipt with explicit GO/DROP verdict for C++/HIP ports (`M2`) and unit tests are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]",
          "acceptance": "Offline MambaMolt error/rank-8 & GhostCake NPS4 roofline receipt + unit tests + GO/DROP verdict for M2 ports filed in EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-10": {
      "required_outcome": "Clean-room MIT companion metrics CLI + unit tests + Pansophia non-commercial heldout provenance audit pass in EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1 in handoffs/active/quantization-and-low-bit.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1",
          "task_text": "- [ ] **QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1** [non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration — done when: stdlib companion-metric CLI + synthetic 1,000-pos / 10-flip unit test + Pansophia heldout provenance audit pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]",
          "acceptance": "Clean-room MIT companion metrics CLI + unit tests + Pansophia non-commercial heldout provenance audit pass in EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-11": {
      "required_outcome": "Hotword C-API binding unit tests + frozen-WAV TinyASR-hotword vs Whisper WER/latency/RAM receipt filed in EO/EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1",
          "task_text": "- [ ] **SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1** [non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving — done when: unit tests pass (`pytest` + `ruff`) and frozen-WAV hotword vs plain TinyASR vs Whisper comparator receipt is filed in `epyc-inference-research` (`0.00 CU`) [owner: S3+S2]",
          "acceptance": "Hotword C-API binding unit tests + frozen-WAV TinyASR-hotword vs Whisper WER/latency/RAM receipt filed in EO/EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-12": {
      "required_outcome": "Standalone operator-run CLI, TOML configs, PolicyGate/wait/WeightedTokenLedger unit tests, and offline dry-run pass in EO/EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1",
          "task_text": "- [ ] **SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1** [non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation) — done when: standalone operator CLI, TOML configs, `PolicyGate`/cursor/wait/ledger unit tests, and deterministic offline dry-run pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`; ready for Daniele to launch live local runs) [owner: S3+S1]",
          "acceptance": "Standalone operator-run CLI, TOML configs, PolicyGate/wait/WeightedTokenLedger unit tests, and offline dry-run pass in EO/EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-13": {
      "required_outcome": "Paired 3-arm (raw vs compact vs Weave-8B graph) accuracy, reasoning-token, and E2E latency receipt with GO/DROP verdict filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-WEAVE-PREREASONING-GRAPH-PASS-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-WEAVE-PREREASONING-GRAPH-PASS-1",
          "task_text": "- [ ] **MEM-WEAVE-PREREASONING-GRAPH-PASS-1** [inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass) — done when: paired 3-arm accuracy, reasoning-token, and E2E latency receipt with GO/DROP verdict is filed in `epyc-inference-research` [owner: S3+S4]",
          "acceptance": "Paired 3-arm (raw vs compact vs Weave-8B graph) accuracy, reasoning-token, and E2E latency receipt with GO/DROP verdict filed in EIR."
        }
      ]
    },
    "RI-261231-14": {
      "required_outcome": "monty_repl policy-isolation tests, canonical save/restore envelope contract, and Plan IR same-codec tests pass in EO at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1",
          "task_text": "- [ ] **HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1** [non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`) — done when: boundary audit receipt, portable recovery-envelope contract, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "monty_repl policy-isolation tests, canonical save/restore envelope contract, and Plan IR same-codec tests pass in EO at 0.00 CU."
        }
      ]
    },
    "RI-261231-15": {
      "required_outcome": "Default-off RASC shadow gate, offline write-deferral trace audit, and targeted unit tests pass in EO at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-RASC-REVERSIBILITY-SHADOW-GATE-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-RASC-REVERSIBILITY-SHADOW-GATE-1",
          "task_text": "- [ ] **RTG-RASC-REVERSIBILITY-SHADOW-GATE-1** [non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change) — done when: shadow-gate implementation, offline trace replay logging write-offload deferral rate, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]",
          "acceptance": "Default-off RASC shadow gate, offline write-deferral trace audit, and targeted unit tests pass in EO at 0.00 CU."
        }
      ]
    },
    "RI-261231-16": {
      "required_outcome": "Token Arbitrage offline replay overlay + entropy/parser unit tests + simulated savings receipt pass in EO/EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-TOKENARB-MIDTURN-REPLAY-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-TOKENARB-MIDTURN-REPLAY-1",
          "task_text": "- [ ] **RTG-TOKENARB-MIDTURN-REPLAY-1** [non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline — done when: offline replay script, parser-validity/entropy-trigger unit tests, and simulated token/latency savings receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]",
          "acceptance": "Token Arbitrage offline replay overlay + entropy/parser unit tests + simulated savings receipt pass in EO/EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-17": {
      "required_outcome": "Real-trace CPU-trained GBM + 740K transformer AUROC, conformal FAR, EPYC inference latency, and unit tests pass at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox RTG-STITCH-REALTRACE-DETECTOR-CPU-1 in handoffs/active/routing-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "RTG-STITCH-REALTRACE-DETECTOR-CPU-1",
          "task_text": "- [ ] **RTG-STITCH-REALTRACE-DETECTOR-CPU-1** [non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal — done when: real-trace cross-validated AUROC, realised false-alarm rate at `alpha in {0.05, 0.10}`, EPYC CPU inference latency, and unit tests pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]",
          "acceptance": "Real-trace CPU-trained GBM + 740K transformer AUROC, conformal FAR, EPYC inference latency, and unit tests pass at 0.00 CU."
        }
      ]
    },
    "RI-261231-18": {
      "required_outcome": "Pinned EviMap pure-function fixture tests + default-off AutoPilot/AutoKernel rerun-gate & credit wiring pass in EO/EIR at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-EVIMAP-RERUN-GATE-AND-CREDIT-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-EVIMAP-RERUN-GATE-AND-CREDIT-1",
          "task_text": "- [ ] **AP-EVIMAP-RERUN-GATE-AND-CREDIT-1** [non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact) — done when: pure-function fixture tests, AutoPilot/AutoKernel shadow wiring, and targeted pytest + ruff pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]",
          "acceptance": "Pinned EviMap pure-function fixture tests + default-off AutoPilot/AutoKernel rerun-gate & credit wiring pass in EO/EIR at 0.00 CU."
        }
      ]
    },
    "RI-261231-19": {
      "required_outcome": "Updated COLAB-SDPO-LORA-STACK-PILOT-1 prep package passes validate_colab_package.py and decontamination/retention unit tests at 0.00 CU.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1",
          "task_text": "- [ ] **COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1** [non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses — done when: updated `scripts/colab_prep/` package passes `validate_colab_package.py` + targeted decontamination/retention unit tests in `epyc-inference-research` (`0.00 CU`; feeds `3-4 G4-h` open `COLAB-SDPO-LORA-STACK-PILOT-1`) [owner: S4+S3]",
          "acceptance": "Updated COLAB-SDPO-LORA-STACK-PILOT-1 prep package passes validate_colab_package.py and decontamination/retention unit tests at 0.00 CU."
        }
      ]
    },
    "RI-261231-20": {
      "required_outcome": "Colab CU/resume receipt, GGUF drafter SHA-256, and local <2048 vs >2048 acceptance, tok/s, and KLD receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1",
          "task_text": "- [ ] **COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation — done when: Colab CU/training receipt, GGUF drafter SHA-256, and local paired `<2048` vs `>2048` acceptance, tok/s, and full-vocab KLD receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab CU/resume receipt, GGUF drafter SHA-256, and local <2048 vs >2048 acceptance, tok/s, and KLD receipt filed in EIR."
        }
      ]
    },
    "RI-261231-21": {
      "required_outcome": "Colab CU/resume receipt, GGUF LoRA SHA-256, and local first-pass + one-repair success, retention, KLD, and tok/s receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-SELFFORGE-QWEN-REPAIR-LORA-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-SELFFORGE-QWEN-REPAIR-LORA-1",
          "task_text": "- [ ] **COLAB-SELFFORGE-QWEN-REPAIR-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out first-pass + one-repair success, prior-role retention, KLD, and tok/s ABBA receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab CU/resume receipt, GGUF LoRA SHA-256, and local first-pass + one-repair success, retention, KLD, and tok/s receipt filed in EIR."
        }
      ]
    },
    "RI-261231-22": {
      "required_outcome": "Verifier mutation-test pass + Colab CU/resume receipt + GGUF LoRA SHA-256 + held-out factual-support/redundant-write/KLD/tok/s receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-LEARNER1-MEMORY-WRITER-LORA-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-LEARNER1-MEMORY-WRITER-LORA-1",
          "task_text": "- [ ] **COLAB-LEARNER1-MEMORY-WRITER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA — done when: pre-spend verifier mutation-test pass receipt, Colab CU/training receipt, GGUF LoRA SHA-256, and held-out local factual-support, redundant-write rate, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Verifier mutation-test pass + Colab CU/resume receipt + GGUF LoRA SHA-256 + held-out factual-support/redundant-write/KLD/tok/s receipt filed in EIR."
        }
      ]
    },
    "RI-261231-23": {
      "required_outcome": "Multi-trial filtered trace manifest + Colab CU/resume receipt + GGUF LoRA SHA-256 + static-harness baseline/KLD/tok/s receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1",
          "task_text": "- [ ] **COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`) — done when: multi-trial trace-filter manifest, Colab CU/training receipt, GGUF LoRA SHA-256, and local task-success vs static-harness baseline, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Multi-trial filtered trace manifest + Colab CU/resume receipt + GGUF LoRA SHA-256 + static-harness baseline/KLD/tok/s receipt filed in EIR."
        }
      ]
    },
    "RI-261231-24": {
      "required_outcome": "Colab CU/resume receipt, GGUF LoRA SHA-256, and held-out task success, Pass@1, Pass@8, KLD, and tok/s receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1",
          "task_text": "- [ ] **COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out task success, `Pass@1`, `Pass@8`, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Colab CU/resume receipt, GGUF LoRA SHA-256, and held-out task success, Pass@1, Pass@8, KLD, and tok/s receipt filed in EIR."
        }
      ]
    },
    "RI-261231-25": {
      "required_outcome": "Shared 4B StableReinforce+TAM vs SDPO stability/accuracy/Pass@k receipt, GGUF LoRA SHA-256s, and local KLD/tok/s receipt filed in EIR.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-STABLEREINFORCE-TAM-VS-SDPO-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-STABLEREINFORCE-TAM-VS-SDPO-1",
          "task_text": "- [ ] **COLAB-STABLEREINFORCE-TAM-VS-SDPO-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs — done when: paired Colab CU/stability receipt (`reward stability`, `held-out accuracy`, `Pass@1`/`Pass@8`/`Pass@64`), GGUF LoRA SHA-256s, and local MI210/EPYC KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]",
          "acceptance": "Shared 4B StableReinforce+TAM vs SDPO stability/accuracy/Pass@k receipt, GGUF LoRA SHA-256s, and local KLD/tok/s receipt filed in EIR."
        }
      ]
    },
    "RI-261231-26": {
      "required_outcome": "Hold conditional Colab items #31-#34 (2-seed LoRA forgetting repeat, new PreCogKV bridge, LoRA perturbation sensitivity, post-P7 swarm-native worker RL using Avalon-M1 RLCR + LOrE + s3) and standing holds #35 (PHOTON-27B, DS41F-1214 DFlash2, blocked Qwen4 own-harness RL, zero repeat of 6 dropped Dec-30 pilots) at 0.00 CU in M1.",
      "review_status": "closed-with-basis",
      "review_basis": "Preserved in durable monitor M1 with explicit empirical triggers and 0.00 CU speculative spend.",
      "task_refs": []
    },
    "RI-261231-27": {
      "required_outcome": "Monitor secondary kernel paths in M2: #35442 (-ctks/-ctvs) for future ISWA targets, GGUFlash planar INT8 repack vs EXL3/MMQ, MambaMolt/GhostCake C++/HIP ports gated on P4 screen, Tundra@cbae35ca on-demand pinned vision projector, and #34126 5090 sub-optimizations.",
      "review_status": "closed-with-basis",
      "review_basis": "Tracked in durable monitor M2 pending P2/P4 empirical gates.",
      "task_refs": []
    },
    "RI-261231-28": {
      "required_outcome": "Monitor secondary swarm/harness ergonomics in M3: EviMap file-growth cap g(R), local ProgramBench cleanroom execution, Pansophia non-redistribution boundary, and Letta MemFS / workspace-trust gate.",
      "review_status": "closed-with-basis",
      "review_basis": "Tracked in durable monitor M3 pending P7/P11 baseline receipts.",
      "task_refs": []
    },
    "RI-261231-29": {
      "required_outcome": "Monitor optional methodological scale-ups in M4: optional 1-2 G4-h Colab GPU sweep for STITCH only if real-trace scale exceeds P10 CPU budget, RASC K=3 canonical-signature voting if single-pass effect gate leaks, and whole-continuation overlap summaries.",
      "review_status": "closed-with-basis",
      "review_basis": "Tracked in durable monitor M4 pending P5/P10 CPU baselines.",
      "task_refs": []
    },
    "RI-261231-30": {
      "required_outcome": "Log 5 exact KB re-encounters (ColabFold CHAT.md, NanoClimb, Weave-8B model+repo, s3) + 3 Wave-2 KB-dup llama.cpp issues in K1 without duplicate intake IDs while executing Daniele's requested standalone experiments in P7 and P8.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only re-encounter ledger K1 preserving deduplicated KB without dropping operator experiments.",
      "task_refs": []
    },
    "RI-261231-31": {
      "required_outcome": "Record custody ledger in K2: 3 stage1-unverified entries (2 PDFs + 1 inline), 4 gh-api re-anchored GitHub issues replacing README fallbacks, and clean Wave-2 saturation stop at 54 entries.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only custody receipt K2.",
      "task_refs": []
    },
    "RI-261231-32": {
      "required_outcome": "Enforce strict clean-room firewall on srose69/optiq (MITNC-1.0 'MIT + No Claude' + OptiQ-RG-1.0: 100% Codex-isolated, ZERO Claude exposure, ZERO OptiQ code/formula copy — P5 uses MIT Tundra@ae38e0d2 only) and kernovantresearch/pansophia (license: other, 100% Codex-isolated, non-commercial personal research eval only per RULING-20261230-001, zero redistribution).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit license & clean-room firewall D1.",
      "task_refs": []
    },
    "RI-261231-33": {
      "required_outcome": "Decline direct runtime dependency on foreign-ISA/cloud-locked artifacts: Hopper TMA/CuTe kernels (WaveFit), H100/sm_86 CUDA binaries (GGUFlash, Tundra), gfx950 bf16 dot2 / FP8 paths (aiter #9075), Letta Cloud hosted remote computers, and external Slack/Telegram/Discord chat plugins.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit hardware/platform dependency decline D2.",
      "task_refs": []
    },
    "RI-261231-34": {
      "required_outcome": "Decline zero-shot AgentSlips simulated STITCH checkpoint import (fails real-trace transfer per 5166), concentrated layer-wise LoRA rank allocation or calibration-NLL rank selection (worse forgetting per 5169), textual 1:1 backport of closed/divergent upstream diffs (#33429/#35740) without fork reconciliation, and repeating the 6 dropped Dec-30 Colab pilots.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit empirical/methodological decline D3.",
      "task_refs": []
    },
    "RI-261231-35": {
      "required_outcome": "Decline running persistent always-on swarm chat agents directly on the live :8000 serving path, decline enabling Tundra's cross-chat 32K corpus ring on any multi-user endpoint (cross-session leakage), and decline autonomous exhaustive self-modifying harness enumerators (5162).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit operational safety decline D4.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-HIP-MOE-COUNTING-SORT-1** [inference] Backport upstream MIT `llama.cpp` PR `#36189` (`intake-5148`, `879dd6d`) replacing the `O(E*T*k)` host-side per-expert scan in `ggml_cuda_mul_mat_id` with the two-pass `O(T*k + E)` counting sort (preserving output order, duplicate expert IDs, `-1` skipped slots, and adding the reviewer-requested `GGML_ASSERT` index bound on `expert_to_use`) onto an experimental `v14.2.3` branch, and verify ROCm `MUL_MAT_ID` TBO parity + MI210 `gfx90a` Qwen4-35B-A3B / DS41F prefill & decode ABBA — done when: ROCm `MUL_MAT_ID` TBO passes `100%` and paired MI210 ABBA latency/tok/s receipt with GO/DROP verdict is filed in `epyc-inference-research` (sealed `production/gpu` untouched) [owner: S1]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-AITER-SMALLM-LMHEAD-AND-CU-TREE-1** [inference] Port MIT `ROCm/aiter` `#10113`/`#10116`/`#9075` (`intake-5154`/`5185`/`5195`) principles onto MI210 `gfx90a` (`104 CUs`, wave64, 64 KiB LDS): (a) prototype `LOAD_B_NK` N-major `[N,K]` weight-tile load with in-register transpose (`num_stages=1`, two thin entries over one body) plus exact-M scalar-FMA `smw` and `4x4x4 BF16 MFMA` `smbm` probes for few-row LM head (`M=2..16`, `N=248320`/`124160`, MTP/DFlash2 verify cost) and odd-N MoE gate (`N=513`) shapes; (b) add a CU-count-scoped tuning tree (`arch/<N>cu`, e.g. `gfx90a/104cu` with `DEFAULT` fallback + drift check) and dual HIP-graph-replay vs eager-host timing in AutoKernel — done when: `gfx90a` correctness/odd-N sweep, graph-vs-eager ABBA timing vs incumbent `mmf`/`mmvf`, and CU-tree unit tests are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-DFLASH2-BUFFER-SLICE-AND-ARENAS-1** [inference] Backport MIT `llama.cpp` PR `#33537` (`intake-5149`) `inp_out_ids` output-row slicing (`is_block ? nullptr : build_inp_out_ids()`) + single-block-per-seq `sched_reserve()` across DFlash/DFlash2/DSpark graphs (keeping `llama_model_has_encoder()` intact where the fork still calls `llama_encode(ctx_dft)`), instrument DFlash2 inject/draft HIP-graph reuse on MI210 to evaluate VRAM-neutral child-scheduler graph arenas (`#35740`/`#31156`, `intake-5199`/`5201`), and run a default-off `--spec-draft-full-block` (`#35503`/`#35501`, `intake-5188`/`5189`) deep-context (`d16K`/`d64K`) parity + ABBA test on Qwen4-35B-A3B — done when: experimental MI210/Cool-48T draft-buffer MiB reduction, HIP-graph reuse counts, bit-exact greedy parity, and `d16K`/`d64K` ABBA receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-GGUFLASH-TAPEFOLD-AND-INVARIANCE-1** [inference] Extend `SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1` on experimental `v14.2.3` with Apache-2.0 `GGUFlash` (`intake-5151`) verification primitives for Qwen4 GDN hybrids: (a) fixed-K fixed-order cross-wave MMQ INT8 MFMA + fixed serial split-K FA invariance comparator asserting bit-identical verification across widths `1..16` on MI210 `gfx90a`; (b) tape-and-fold GDN rollback prototype (scratch tape logging per-row conv inputs + recurrent deltas, fold kernel replaying anchor + accepted rows with explicit `__fmaf_rn`-equivalent rounding vs `rs_idx` rollback slots); and (c) `(seed, position)`-keyed RNG sampling parity check — done when: MI210/Cool-48T width `1..16` invariance, tape-and-fold vs snapshot rollback latency/VRAM/parity, and stochastic sampling parity receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-TUNDRA-ADAPTIVE-WIDTH-AND-ANS-1** [non-inference] Zero-GPU offline replay on our 624 live MI210 Qwen4 traces (where DFlash2 first-token acceptance dropped `40.2%` beyond `2,048` tokens) comparing fixed `n_max=7` and `CAFE-3`/`SPEC-CONF.1` against MIT `Tundra@d421e099` (`intake-5170`) calibrated position-acceptance expected-tokens/ms width selection (`0..7`) + complete-step `DFlash2 vs MTP` picker and `llama.cpp` `#33429`/`#34109` (`intake-5198`/`5190`) ANS online verify-time pricing including shape-transition / graph-rebuild cost penalty — done when: offline replay script, unit tests, and paired regret/expected-tok/s receipt with GO/DROP gate for any C++ runtime port are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-HOST-LAYERMAJOR-COALESCE-AND-ARCHIVE-1** [inference] Apply Apache-2.0 `vLLM #72723/#77195/#77160/#77712` (`intake-5152`/`5186`/`5187`/`5196`) and MIT `Tundra@cbae35ca` (`intake-5156`) host-KV rules to our experimental `HSF-5` host KV mirror (`src/llama-kv-host-mirror.cpp`): (a) layer-major per-layer K/V slabs aligned to `gcd(page_size, row_bytes)` pinned via `mbind` on the NUMA node nearest MI210 PCIe root with contiguous-run coalescing that never crosses pin-registration boundaries; (b) whole-vs-chunked restore for parked host-RAM chats; (c) CPU planning microbenchmark (`36-64 regions x 1-8192 runs` with A/A control); and (d) aligned-vs-staggered `-np 4` ABBA certification logging `p99` & `p99.9` inter-token gap (splitting async store tickets at a `64 MiB` cap if `p99.9` exceeds mirror-off A/A band) — done when: PCIe Gen4 H2D/D2H GB/s, planning microbench, and aligned-vs-staggered `p99`/`p99.9` receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-WAVEFIT-PROPORTIONAL-SPLITKV-1** [inference] Extend experimental `ggml_cuda_fattn_parallel_blocks` on MI210 `gfx90a` with `WaveFit` (`intake-5153`) wave-aware split-KV scheduling for mixed-length concurrent `Q8_0`/`Q4_0` KV decode: per-sequence proportional split counts (`P_max` binary search across wave budgets `K in {1,2,3,4,6,8}`), fitted `T_fix + T_run + T_red` model with wave rounding (selecting min-CTA schedule within `1.5%` of optimal), and in-place last-CTA atomic merge — done when: MI210 `gfx90a` mixed-length batch parity (`FLASH_ATTN_EXT` TBO) and paired decode-latency/effective-BW ABBA receipt vs static split-KV on Qwen4/Qwen3.8 are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-NPS4-FUSED-REDUCE-AND-TUNDRA-LANE-1** [inference] Benchmark two CPU-only optimizations on `Cool-48T Nodes 2+3` (`HIP_VISIBLE_DEVICES=-1`): (a) prototype Apache-2.0 `sglang #62929` (`intake-5150`) single-region fused OpenMP + cache-line-aligned per-thread acquire/release `cpu_pause` peer sync + direct local-slice read + `AVX512-BF16` native convert + global-rank-ordered combine for NPS4 multi-group partial-sum reductions; and (b) benchmark MIT `Tundra@735c6c37` (`intake-5155`) multi-ISA `AVX-512` (VNNI/VBMI/BF16) packed expert dispatch + unused compressed-KV suffix borrowing for hot experts against our `v14.2.3` CPU lane on DS41F/Qwen4 shapes — done when: bit-identical parity and Cool-48T ABBA latency/tok/s receipt with GO/DROP verdict are filed in `epyc-inference-research` [owner: S2]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **GDN-MAMBAMOLT-AND-GHOSTCAKE-SCREEN-1** [non-inference] Zero-GPU offline Python/CPU feasibility & roofline screen on `Qwen3.6`/`Qwen4` GDN recurrent states gating any future C++/HIP kernel work (`M2`): (a) evaluate MIT `MambaMolt` (`intake-5167`/`5183`) incremental low-rank `(U_fp16_sr, Sigma_fp32, V_fp16_sr)` mean-rank-8 HRC + readout-first update vs FP32 dense GDN state (enforcing the paper's RWT instability gate: disable RWT unless every seed lowers error and adds `<=1 pp` unstable heads); (b) model `GhostCake` (`intake-5168`) per-token touched bytes vs full GDN state capacity, minimum-byte cut, and pinned NPS4 host-row updater bandwidth/latency crossover on EPYC 9655 + MI210 PCIe Gen4 — done when: offline accuracy/error + roofline crossover receipt with explicit GO/DROP verdict for C++/HIP ports (`M2`) and unit tests are filed in `epyc-inference-research` (`0.00 CU`) [owner: S2+S1]"
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-COMPANION-TAIL-METRICS-AND-PANSOPHIA-1** [non-inference] **STRICT CLEAN-ROOM FIREWALL (`MIT Tundra@ae38e0d2` ONLY — ZERO `MITNC-1.0`/`OptiQ-RG-1.0` code or formula copy!):** (a) add MIT `Tundra@ae38e0d2` (`intake-5171`) stdlib companion tail-quality metrics (`TV`, `CVaR-1%`, `CVaR-10%`, margin `>=1 nat` confident argmax flips, and reference-head `LDD` with explicit top-k lower-bound labeling and `NaN` exit-1 guard) alongside existing `INF-80` full-vocab KLD and long-reasoning loop gates (`EXL3`, `Q4_K_M`, `IQ4_XS`); (b) audit `kernovantresearch/pansophia` (`intake-5197`, `license: other`, personal non-commercial lab eval only per `RULING-20261230-001`, zero redistribution) source-permission matrix and build a clean project-owned `heldout` multilingual prompt adapter comparing balanced vs multilingual quantization calibration — done when: stdlib companion-metric CLI + synthetic 1,000-pos / 10-flip unit test + Pansophia heldout provenance audit pass in `epyc-inference-research` (`0.00 CU`) [owner: S2+S3]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-TINYASR-HOTWORDS-AND-SERVER-CMP-1** [non-inference] Extend `epyc-orchestrator/src/voice/tinyasr_adapter.py` and `epyc-orchestrator/scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `alesha-pro/tinyasr-server` (`intake-5173`) engine-v2 explicit phrase-list hotwords (`<=2,000` domain terms: model/tool/repo identifiers, boost `1.3`, beam `4`), and benchmark CPU latency, RAM footprint, and technical-term WER on our frozen CS-4/domain WAVs vs live `:9000` Whisper without touching live serving — done when: unit tests pass (`pytest` + `ruff`) and frozen-WAV hotword vs plain TinyASR vs Whisper comparator receipt is filed in `epyc-inference-research` (`0.00 CU`) [owner: S3+S2]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SWARM-LETTA-COLABFOLD-NANOCLIMB-BENCH-1** [non-inference] Build the **standalone operator-startable swarm measurement harness** (`Items 9-10`) reusing `epyc-root/coordination/session-bus/BUS_PROTOCOL.md`, `epyc-orchestrator/src/proactive_delegation/swarm_relay_dov.py`, and `epyc-inference-research/scripts/kernel_rnd/autokernel/agentv_forum_lineage.py` (`RunScopedForum` + `SingleWriterBoard` + `PeerVerificationReceipt`): add MIT `SwarmChat` (`intake-5178`/`5192`/`5193`) threads (`reply_to`), DMs, per-worker read cursors, zero-token blocking `wait()`, `PolicyGate` (`contacts`/`posters`/`history=while_member`), `ProgramBench` TOML arrangement configs (`single`/`flat`/`lead`/`phased`/`owner`), and Apache-2.0 `Letta` (`intake-5194`) mention-only wake + separate delivery-vs-reply logging + pre-ingress `/pause`/`/cancel`. Instrument BOTH operator-requested comparisons at matched `WeightedTokenLedger` budgets: **(A) Disjoint-hardware orchestration goodput** across MI210 + EPYC NPS4 servers (`A1` current orchestrator->isolated-worker Metaharness vs `A2` Dynamic Workflows executable script vs `A3` P2P Message Board with hard chatter-token cap; logging `qph`, per-server slot utilization, idle time, E2E latency, prefix-cache hit rate, and chatter overhead) AND **(B) Hard-task swarm escalation tier** (`B1` strong local PLUMB-style integrator + fast exploratory workers + shared failed-hypothesis/profiling board incl. mixed-model-family arm vs `B2` NanoClimb clean-context best-code-only legs vs `B3` restarted single agent vs `B4` best-of-k solo + no-chat control, plus routing-trigger evaluation) — done when: standalone operator CLI, TOML configs, `PolicyGate`/cursor/wait/ledger unit tests, and deterministic offline dry-run pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`; ready for Daniele to launch live local runs) [owner: S3+S1]"
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-WEAVE-PREREASONING-GRAPH-PASS-1** [inference] Run Daniele's still-untested **Weave-8B pre-reasoning context-graph pass** (`Item 11`, `CC-BY-NC-4.0` cleared for personal non-commercial lab per `RULING-20261230-001`; explicitly **NOT** reopening dropped memory-selection replacement `MEM-WEAVE-8B-RELATIONAL-REPLAY-1`): on held-out multi-snippet tasks (`50-200` retrieved memories, handoffs, or tool snippets), run a paired offline evaluation of `frontdoor` and `worker_fast` across 3 arms: (1) raw original retrieved context, (2) context + compact deterministic dedup/dependency baseline annotation, and (3) context + Weave-8B 1-pass relation graph (duplication, linking, ordering, dependency, stance) — measuring answer accuracy, reasoning tokens, and end-to-end latency including the Weave forward pass (inference-only, zero training; runnable locally on MI210/CPU or `<=0.5 CU` Colab L4 offline pass) — done when: paired 3-arm accuracy, reasoning-token, and E2E latency receipt with GO/DROP verdict is filed in `epyc-inference-research` [owner: S3+S4]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-CONJUGACY-BOUNDARY-AND-RECOVERY-1** [non-inference] Distill MIT `LispMachineLab/harness-conjugacy` (`intake-5158`..`5162`, zero Lean 4 proof re-verification) into three concrete `epyc-orchestrator` & UFH design checks: (1) audit `monty_repl` Python AST sandbox and typed-tool execution boundaries to confirm variable host policy, budgets, and sandbox rules reside strictly outside any agent-writable snapshot (adding regression tests enforcing immutability across agent code); (2) define a canonical single `save/restore` portable `(snapshot + datum)` recovery envelope at recorded branch boundaries simplifying trace checkpoint/resume & replay; and (3) add same-codec preservation & effect-reuse enforcement tests tied to the Dec-27 Plan IR comparison (`intake-4921`/`4922`/`4949`) — done when: boundary audit receipt, portable recovery-envelope contract, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-RASC-REVERSIBILITY-SHADOW-GATE-1** [non-inference] Implement `RASC` (`intake-5164`) default-off reversibility-aware shadow gate `1[effect_class == read-only]` over `epyc-orchestrator/orchestration/tool_effect_contracts.yaml` (`src/typed_decisions/effect_contracts.py`) downstream of validate-first (`TD-29.M2`): allow confident reversible reads to execute directly while logging `would_defer` to the target model whenever a lower-tier worker proposes any mutating, external-side-effect, irreversible, or unknown-class tool call (wiring `HaltReason.DESTRUCTIVE_TOOL` behind the same flag; zero live serving change) — done when: shadow-gate implementation, offline trace replay logging write-offload deferral rate, and targeted pytest + ruff pass in `epyc-orchestrator` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-TOKENARB-MIDTURN-REPLAY-1** [non-inference] Implement an offline replay overlay for `Token Arbitrage` (`intake-5163`) over existing streamed `n_probs=20` log-probabilities in `epyc-orchestrator`: when rolling 64-token mean entropy (nats) drops below `theta in {0.02, 0.05, 0.2}`, cancel frontier generation and dispatch `k=3` parallel small-model continuations across disjoint MI210/EPYC servers, committing the first REPL-parser-valid completion without a judge (`GenerationMonitor` loop guard, fallback to frontier on non-termination) as both a mid-turn escalation alternative and cheap pre-swarm baseline — done when: offline replay script, parser-validity/entropy-trigger unit tests, and simulated token/latency savings receipt pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **RTG-STITCH-REALTRACE-DETECTOR-CPU-1** [non-inference] Build and CPU-train a `STITCH`-style (`intake-5166`, ~22 min on 1 CPU core — zero Colab GPU required!) pre-execution step-error detector on **real project orchestrator traces** (ZERO zero-shot `AgentSlips` import, which failed real-trace transfer in `5166`): train both a Feature GBM over trace provenance features (unseen argument tokens, observation-only tokens, repeat-of-previous-call, proceed-after-tool-error, submit-before-commit) plus position-only baseline and a from-scratch 2-layer 740K-param causal transformer, calibrating alarm thresholds via the training-conditional split-conformal rule (`delta=0.1`) on successful runs only as a candidate swarm-escalation signal — done when: real-trace cross-validated AUROC, realised false-alarm rate at `alpha in {0.05, 0.10}`, EPYC CPU inference latency, and unit tests pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-EVIMAP-RERUN-GATE-AND-CREDIT-1** [non-inference] Port MIT `EviMap` (`intake-5165`/`5180`/`5181`, evaluated on `Qwen3.8-27B`/`Qwen3.8-Flash-Next`) offline behind a default-off AutoPilot BSV-2 sub-flag and AutoKernel `RunScopedForum`: pin an `EviMap/EviMap` commit, transcribe `verse/evolution/{probes,gates,evimap}.py` into pure-function unit-tested fixtures, and add (a) per-task run histories with Jeffreys estimate `p=(k+0.5)/(n+1)`, stability groups (`stable pass`/`stable fail`/`unstable`), and stratified screening slots; (b) Eq.-8 leader-only rerun on the same accept tasks with fixed parent estimates (`G2 > 0` and mean gain `>= 0.5*sigma_t`); and (c) Eq.-9 strict fix credit (`>=2` consistent prior parent outcomes + `2` candidate reversals), keeping `ledger.py`-style records as control arm (zero live `E24` impact) — done when: pure-function fixture tests, AutoPilot/AutoKernel shadow wiring, and targeted pytest + ruff pass in `epyc-orchestrator`/`epyc-inference-research` (`0.00 CU`) [owner: S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-SDPO-STACK-DECONTAM-AND-RETENTION-1** [non-inference] Amend & package zero-CU prep for **already-open `COLAB-SDPO-LORA-STACK-PILOT-1`** (no duplicate GPU box!; `intake-5169`/`5182`, Apache-2.0): lock uniform `r=16` LoRA as default (avoiding concentrated-rank `-1.85..-3.14 pp` forgetting), add 4-stage decontamination (`source -> normalized exact hash -> approx 5-gram -> internal dedup` logging exclusive removal counts) against held-out `T4`/tool-use eval items, count budgets strictly on assistant loss tokens, add stage-decomposed retention scoring (`acquisition A`, `backward transfer B`, `net N`, plus net item counts on prior-role instruction/tool guard set across seeds `{42, 137}`), and keep `S0` deployable whenever guard accuracy regresses — done when: updated `scripts/colab_prep/` package passes `validate_colab_package.py` + targeted decontamination/retention unit tests in `epyc-inference-research` (`0.00 CU`; feeds `3-4 G4-h` open `COLAB-SDPO-LORA-STACK-PILOT-1`) [owner: S4+S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-BIFOCAL-ANCHOR-RESIDUAL-DF2-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + mandatory 20/10 smoke): train `BIFOCAL` grouped-query anchor residuals so Qwen4-35B-A3B DFlash2 reads distant target QSA KV (`>2,048` tok cliff recovery, pairing with `SPEC-BIFOCAL-FARSLOT-AND-KV-BUDGET-1`), exporting a SHA-256-verified GGUF drafter for local MI210/EPYC validation — done when: Colab CU/training receipt, GGUF drafter SHA-256, and local paired `<2048` vs `>2048` acceptance, tok/s, and full-vocab KLD receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-SELFFORGE-QWEN-REPAIR-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): train a uniform rank-16 attention `SelfForge`-style Qwen repair LoRA on verifier-filtered local kernel (`gfx90a`/Zen 5) and coding repair traces (4-stage decontaminated per `P12`), exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out first-pass + one-repair success, prior-role retention, KLD, and tok/s ABBA receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-LEARNER1-MEMORY-WRITER-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; **strictly gated on passing verifier mutation tests first** — now the sole remaining memory-writer training track after `MemSP` dropped): train a small auxiliary Qwen uniform-rank memory-writer LoRA on verified local conversation/memory write episodes, exporting a SHA-256-verified GGUF LoRA — done when: pre-spend verifier mutation-test pass receipt, Colab CU/training receipt, GGUF LoRA SHA-256, and held-out local factual-support, redundant-write rate, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-RSIGALAXY-HARNESS-DISTILL-LORA-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`3-4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke + G1-G6 OPSD gates): fine-tune a smaller Qwen4-class uniform-rank GGUF LoRA on diverse successful project traces filtered by EviMap-style repeated trials (rejecting single-pass flaky wins and decontaminated against held-out tasks per `P12`) — done when: multi-trial trace-filter manifest, Colab CU/training receipt, GGUF LoRA SHA-256, and local task-success vs static-harness baseline, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-AUTOCLIMB-SDPO-RUBRIC-RL-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`4-6 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke; distinct from blocked Qwen4 own-harness RL): run a capped 4B `AutoClimb` pilot with compiler and verifier rubric rewards using our promoted `SDPO (lam=1)` (`EIR@7fbfde47b`) uniform-rank LoRA recipe and `EIR@9cee56a7f` stability gates, exporting a SHA-256-verified GGUF LoRA — done when: Colab CU/training receipt, GGUF LoRA SHA-256, and local held-out task success, `Pass@1`, `Pass@8`, KLD, and tok/s receipt are filed in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-STABLEREINFORCE-TAM-VS-SDPO-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 & `RULING-20261230-001`, budget **`2-3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke): run one shared 4B RL comparison pitting `StableReinforce + Tail-Aware Masking` (using `EIR@9cee56a7f` TAM/pass@64 gates) head-to-head against our promoted `SDPO (lam=1)` recipe (`EIR@7fbfde47b`) on matched verifiable rollouts and uniform LoRA ranks, exporting SHA-256-verified GGUF LoRAs — done when: paired Colab CU/stability receipt (`reward stability`, `held-out accuracy`, `Pass@1`/`Pass@8`/`Pass@64`), GGUF LoRA SHA-256s, and local MI210/EPYC KLD + tok/s validation are filed in `epyc-inference-research` [owner: S4]"
    }
  ]
}
```
