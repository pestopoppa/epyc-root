# Stage 3 Research-Intake Plan — 2026-12-28 (`intake-20261228-dec28`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Reviewing and approving this plan authorizes Stage 4 filing of all **`74` entries** (`intake-4887`..`intake-4960`: `72` Stage-2 deep-dived sources across Waves `k=0..2` + `2` transparent unfetched companions `4906` JS-SPA & `4915` OpenReview challenge-blocked) and the **`19` surgical, non-overlapping tasks** across **`13` immediate work packets (`P1`–`P13`)** plus `M1`–`M5`, `K1`, and `D1`–`D4`.

## Executive Summary & Audit Receipts

| Metric | Value |
|---|---|
| **Run ID / Canonical Snapshots** | `intake-20261228-dec28` · `epyc-root@0cca1f7dd` · `epyc-orchestrator@4c572018b` · `epyc-inference-research@b21779911` |
| **Corpus Scope (3 Sweeps -> Saturation)** | **`74` total fresh sources** (`intake-4887`..`intake-4960`, `0` KB collisions): **Wave `k=0`** (`42` Stage-2 units across `16` workers + `2` unfetched companions `4906` JS-SPA & `4915` OpenReview challenge-blocked) + **Wave `k=1`** (`24` expansion units across `8` workers; `3` legacy repos confirmed HTTP 404) + **Wave `k=2`** (`6` saturation units across `2` workers -> `0` Wave-3 expands). |
| **Stage-2 Quality Gate (`stage2-quality/v1`)** | **`PASS` (`exit 0`)** — **`0` findings**, `0` capability drift, **`0` waivers**. `report_sha256`: `2d2ac2018ddc8343463d4b041ffc9aec8895a65598e897eddd0234337b52125e` · file SHA-256: `e1eaecca22fe0d314e81ce873f178f00548b5edd7a06feac38827a79b7ab2eaf` |
| **SC76 Second-Reader Entailment Audit** | **`PASS` (`exit 0`, Codex `gpt-6.2-sol`, `16` shards — 100% MITNC-1.0 compliant!)** — **`497 / 497` anchored claim groups**: `398` entailed, `99` partial_ok, **`0` not_entailed**, `0` missing, `0` duplicates. `sc76_audit_sha256`: `583c52d52606f016638f87d171854d1d8e58d3d98a0715ea33d0bcddc2967f3c` · `inputs_sha256`: `c8474c65a1f99b69159e13eb30fb32e255515a40982520e95a8efc388a60c1d3` |
| **Subagent Dispatch Count by Model** | **Initial Stage-2/2b dives (`26` workers, 100% first-pass quality clean):** `12` `claude opus` (`high`, `--max-turns 70`, clean MIT/Apache-2.0/arXiv only) · `14` `codex gpt-6.1-sol` (`high`/`medium`, covering 100% of `MITNC-1.0`, `AGPL-3.0`, Tundra, FTLC, LastKV, PixRenderer, Tailscale). **SC76 sanctioned polish passes:** `14` `claude opus` (`high`) · `13` `codex gpt-6.1-sol` (`high`/`medium`). **SC76 second-reader shards:** `16` Codex `gpt-6.2-sol` (`low`) shards per round (zero Claude contact with any `MITNC-1.0` source!). **Main thread (`Gemini`):** coordination, live-code grounding, Stage-3 synthesis. |
| **License & Anti-Bot Firewalls** | **`MITNC-1.0` (`alesha-pro/llm.asm` `4892`/`4893`):** 100% Codex-isolated, zero code/kernel reuse (`D1`), clean-room invariants only (`P3`). **`AGPL-3.0` (`LispMachineLab/lispm*` `4921`..`4923`, `4949`):** verified `run_plan`/`:staged` exist in `lispm-agent@91962c56`, zero AGPL code import (`D1`), clean-room trace tests only (`P8`). **`alesha-pro/Tundra` (`4890`/`4891`/`4932`..`4936`/`4938`):** verified standard `MIT`. **`OpenReview HkC21QUD8D` (`4915`):** anti-bot challenge-blocked, NOT bypassed (`K1`), covered via open MIT/HF companions. |
| **Colab / GPU Spend Proposed** | **Total Colab budget proposed: `<=65 CU` (`<=5 G4-h`, Dec-8 approved):** **`P11`** (`<=1 G4-h` / `<=15 CU` OCD + Attention-Patching pilot) + **`P13`** (`<=4 G4-h` / `<=50 CU` LastKV 3-arm CPT pilot). **`P12` Skill2Env** is **`0.00 CU`** first (local Harbor replay gates `M1`'s `<=8 G4-h` RL smoke). **`12 / 19` tasks are pure-CPU `[non-inference]`** (`S3`/`S2`/`S1` offline — immediately executable with zero GPU contention!). |
| **Compression Ratio** | `117` raw worker candidates -> **`13` Immediate Work Packets (`P1`–`P13`, `19` paste-ready tasks: `12` `[non-inference]` + `5` local GPU `[inference]` + `2` Colab S4 `[inference]`)** + **`5` Monitors (`M1`–`M5`)** + **`1` Knowledge-Only (`K1`)** + **`4` Explicit Declines (`D1`–`D4`)**. |

### Top Grounded Findings from 3 Stage-2 Sweeps & Live `origin/main` Inspection
1. **ESPA `docs/tiered-moe.md` (`4931`) + Tundra `vram_hot_cache.cu`/`tiered_expert_store.cpp`/`ep_dispatch.cu` (`4932`–`4936`) converge on one clean DS41F-1214 path (`P1`):** Because all `765.6 GiB` of DS41F experts fit inside our `1.13 TB` DDR5 RAM (zero SSD tier needed, `D2`), the genuine MI210/Zen-5 leverage is (a) offline causal replay combining ESPA inclusive fixed slots + Tundra permanent-hot/second-chance live-ring + disjoint dual-MI210 helper ownership against our `18.53 t/s` static-hot baseline, and (b) boundary-split `hipGraph` regions + reader-release/upload-ready HIP event fencing + Zen 5 H2D copy-contention measurement.
2. **`llama.cpp` commit `fa786e7e9` (`4894`) offers a zero-risk native `gfx90a` BF16 prefill screen (`P2`):** Keeping GDN gates/state, QSA selection, PLE, and logits in F32 while lowering eligible GEMMs to BF16 matches MI210 CDNA2 native BF16 MFMA directly — gated cleanly on `resolve_act_type` zero-fallback check and FP64 full-vocab `D_KL <= 0.005`.
3. **Wave 1 caught three critical upstream realities BEFORE any blind spend (`P8`/`P12`/`P13`):** (a) `Zefan-Cai/lastkv_inference`, `Zefan-Cai/llm`, and `billxbf/Linex` all returned **HTTP 404**, so `P13` recovers LastKV directly from vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` (`4939`), (b) `LispMachineLab/lispm-agent@91962c56` (`4949`, AGPL-3.0) **confirmed** typed `run_plan` + static effect rows + `:staged` mode exist (clean-room trace checks folded into `P8`, zero AGPL import `D1`), and (c) `PixRenderer@573aeb68` (`4950`) uses PyTorch SDPA `head_dim=128`, BF16 weights, FP32 readout, FP64 complex rotary, and a doubling `RotaryEmbedding.time` table — pinned cleanly into `P13`'s ROCm 6.2 preflight.
4. **AutoPilot & Swarm Discipline (`P5`/`P6`/`P7`) address verified live gaps on `epyc-orchestrator@4c572018b`:** Paradigm/DAIR empirically measured `0` breakthroughs past `~$20`, `27.8%` handoff poisoning, `<9%` peer verification, and up to `77%` competing versions — directly motivating offline lock-in audits, DAIR DOV/blind-verifier rules, `best@k`-solo/restarted-single-agent controls (`P5`), pre-dispatch durable sessions + typed stall classification (`P6`), RHE behavioral rubrics + benchmark-leak generalization gate + unfired-flag inert audit (`P6`, `4911`/`4948`/`4956`), and prefix-preserving lockfiles + `rho=0.6` LSC compaction + immutable archive `70/30` rule ledger (`P7`).
5. **Immediate High-Leverage Ops & UX Wins (`P8`/`P9`/`P10` — all pure-CPU `[non-inference]`):** `:8100` (`dashboard/server.py`) ALREADY serves `/api/bus`, `/api/queue`, `/api/handoff_board`, and `/api/handoff_timeline`, making the OpenBot-inspired Software-Factory Crew Kanban view (`DASH-SOFTWARE-FACTORY-CREW-KANBAN-1`) a zero-risk read-only UI add; `src/services/pdf_router.py:234` cleanly accepts an env-gated MIT `@context-dot-dev/tablextract` CPU adapter while protecting LightOnOCR scanned-page routing; and Tailscale hardening (`P10`) directly audits our live Dec-27 UFH Android Funnel boundary (`passthrough.py:209`, `dashboard_cors.py:80`) against additive Grants+ACL hazards.

## Work Packets (`P1`–`P13` Immediate · `M1`–`M5` Monitors · `K1` Knowledge-Only)

| Packet | Lane | Posture | Owner | Summary |
|---|---|---|---|---|
| P1 | S1/S2 | `primitive-now` | `handoffs/active/deepseek-v41-flash-evaluation.md` | ESPA/LUMI + Tundra Tiered HBM Replay, HIP Graph Boundary Splits & Event-Fenced KV Overlap |
| P2 | S1 | `cheap-screen-now` | `handoffs/active/kernel-champion-and-promotion.md` | llama.cpp --act-type bf16 Native gfx90a MFMA Eligibility & KLD-Gated Qwen4 Prefill A/B |
| P3 | S1/S2/S3 | `primitive-now` | `handoffs/active/kernel-champion-and-promotion.md` | Clean-Room Multi-Slot MoE Expert Grouping & Paged KV Tail-CoW Freshness (MITNC-1.0 Firewall) |
| P4 | S2/S1 | `cheap-screen-now` | `handoffs/active/cpu-decode-roofline-program.md` | FTLC C23/C++23 AVX-512 Compatibility, JSON Diagnostics & Cool-48T Edit-Loop Probe |
| P5 | S3 | `primitive-now` | `handoffs/active/harness-program.md` | Swarm Lock-In Audit, DAIR DOV Delegation Rules & Restarted-Single-Agent Controls |
| P6 | S3 | `primitive-now` | `handoffs/active/autopilot-program.md` | AutoPilot Durable Session Identity, Typed Retries & RHE Behavioral Rubric/Trigger Hardening |
| P7 | S3 | `primitive-now` | `handoffs/active/context-and-token-economy.md` | Prefix-Preserving Context Lockfile, ESPA LSC Hysteretic Compaction & Archive-Backed 70/30 Ledger |
| P8 | S3 | `primitive-now` | `handoffs/active/harness-program.md` | UFH CUA Bounded Events / Reactive Guards (Clean-Room Plan Traces) & :8100 Crew Kanban Board |
| P9 | S3 | `primitive-now` | `handoffs/active/memory-program.md` | Memory As-Of Validity Intervals, Offline Consolidation A/B & LongMemEval/HaluMem Adapters |
| P10 | S3 | `primitive-now` | `handoffs/active/stack-lifecycle-program.md` | Tablextract CPU PDF Table Adapter & Tailscale Grants/Funnel Hardening + GitOps Policy Tests |
| P11 | S4/S3 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | Colab <=1 G4-h Online Context Distillation + Attention-Patching LoRA Pilot & Local GGUF A/B |
| P12 | S3/S4 | `primitive-now` | `handoffs/active/colab-training-program.md` | Skill2Env-Lite Zero-CU Local Harbor Oracle/NOP Replay & Model-Free Eval Acceptance Gate |
| P13 | S4/S1 | `cheap-screen-now` | `handoffs/active/colab-training-program.md` | LastKV <=4 G4-h Colab CPT + GGUF Contract & PixRenderer ROCm 6.2 MI210 Preflight Screen |
| M1 | S4 | `monitor` | `handoffs/active/colab-training-program.md` | Monitor: Skill2Env 4B LoRA FlashREINFORCE Colab RL Smoke (<=8 G4-h / ~99 CU) |
| M2 | S1 | `monitor` | `handoffs/active/autopilot-program.md` | Monitor: LayerFS CoW Agent Sandbox Workspace Probe |
| M3 | S1 | `monitor` | `handoffs/active/kv-cache-program.md` | Monitor: Online FA Masked-Head OCD Recording Hook in llama.cpp |
| M4 | S4/S2 | `monitor` | `handoffs/active/speech-and-multimodal.md` | Monitor: PixRenderer Readout Tuning / 4K FlashVSR Refiner & LastKV NVS Follow-On |
| M5 | S3/S1 | `monitor` | `handoffs/active/deepseek-v41-flash-evaluation.md` | Monitor: Tundra v0.1.0 Release Checksum / DFlash-2 Tap Transfer & ESPA Bucket Provenance |
| K1 | S3 | `knowledge-only` | `handoffs/active/harness-program.md` | Knowledge-Only: Empirical Swarm Failure Baselines & Unfetched/404 Custody Receipts |

## Detailed Immediate Work Packets (`P1`–`P13`, `19` Tasks)

### P1 — ESPA/LUMI + Tundra Tiered HBM Replay, HIP Graph Boundary Splits & Event-Fenced KV Overlap
- **Primary owner:** `handoffs/active/deepseek-v41-flash-evaluation.md` (`S1/S2` · posture `primitive-now`)
- **Project decision:** Determine whether dynamic host-RAM -> MI210 HBM expert slot caching, boundary-split HIP graphs, and reader/ready event-fenced KV overlap beat our static-hot/CPU-cold DS41F-1214 recipe (18.53 t/s) on 2x MI210 + 1.13 TB DDR5.
- **Pinned implementation gap:** `epyc-inference-research@b21779911 scripts/benchmark/{moe_cache_keep_eldr.py,ds41f_prefetch_bypass_replay.py,ds41_cafe7_hybrid_parity_contract.py,ds41f_pinned_expert_ab.py}, scripts/analysis/moe_cache_strata_heat_replay.py` — Existing DS41F replay lacks ESPA inclusive fixed-slot/anchor planning, Tundra permanent-hot + second-chance ring victim loop, and dual-GPU disjoint helper ownership; experimental HIP lacks boundary-split graphs, event-fenced KV overlap, and Zen 5 H2D copy-contention measurements.
- **Operational opportunity & benefit:** Combine ESPA/Tundra causal replay (zero SSD tier since 765.6 GiB fits in DDR5) with experimental HIP graph splits, reader/ready event fences, and Cool-48T H2D contention tests. Eliminates blind HIP kernel churn by proving >=10% transfer / >=5% critical-path gain offline before GPU work, while unlocking low-overhead graph replay and overlapped KV prefetch.
- **Execution & rigor controls:** Implementation: S1/S2 offline replay + experimental v14.1 HIP; Probe: causal held-out replay then <=2 ABBA blocks; Activation: operator-gated v14.1 promotion.
- **Immediate deliverable (`RI-261228-01`, owner `handoffs/active/deepseek-v41-flash-evaluation.md`):**
  - [ ] **DS41F-LUMI-TUNDRA-HBM-REPLAY-1** [non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth — done when: frozen train/held-out trace replay reports demand misses, promotion bytes, owner duplication, and modeled critical path against static-hot/CPU-cold and `18.53 t/s` live baseline, advancing a dynamic policy only if held-out transfer bytes fall `>=10%` and modeled critical path improves `>=5%` with zero lifetime/duplication faults.
- **Immediate deliverable (`RI-261228-02`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1** [inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`) — done when: route-pinned outputs are bit-exact across cancel/replay/relayout, H2D contention is quantified, and `<=2` ABBA blocks clear `>=5%` decode gain (or `>=3%` 32K/64K prefill gain for KV overlap) with paired 95% CI > 0 and A/A error `<=2%`, or stop cleanly.

### P2 — llama.cpp --act-type bf16 Native gfx90a MFMA Eligibility & KLD-Gated Qwen4 Prefill A/B
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1` · posture `cheap-screen-now`)
- **Project decision:** Test whether upstream llama.cpp commit fa786e7e9 BF16 activations deliver lossless cold-prefill speedup on MI210 CDNA2 native BF16 MFMA for Qwen4-35B-A3B.
- **Pinned implementation gap:** `llama.cpp commit fa786e7e9 (#33975, MIT); experimental v14.1 ggml-cuda/HIP backend` — Sealed v14 uses F32 activations everywhere on Qwen4; commit fa786e7e9 keeps GDN/QSA/PLE/logits in F32 while lowering eligible GEMMs to BF16, but actual gfx90a HIP graph coverage and KLD are unmeasured.
- **Operational opportunity & benefit:** Port fa786e7e9 cleanly onto experimental v14.1, verify zero silent F32 fallback in resolve_act_type, and run FP64 full-vocab KLD + paired ABBA. Potentially free >=5% cold-prefill speedup on our primary :8070 frontdoor Qwen4-35B-A3B using MI210 native BF16 MFMA, gated strictly on mean KLD <= 0.005.
- **Execution & rigor controls:** Implementation: S1 experimental v14.1 port; Probe: eligibility + KLD + <=2 ABBA blocks; Activation: only if KLD & >=5% prefill gates clear.
- **Immediate deliverable (`RI-261228-03`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-BF16-ACT-QWEN4-GFX90A-AB-1** [inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`) — done when: resolver logs confirm native `gfx90a` BF16 graph execution, full-vocab FP64 `D_KL(p_F32||p_BF16)` stays `mean <= 0.005` / `p95 <= 0.02` / `max <= 0.10` nats with zero nonfinite outputs, and cold prefill improves `>=5%` (paired 95% CI > 0, decode regression `<=2%`) or stops cleanly on fallback/KLD breach.

### P3 — Clean-Room Multi-Slot MoE Expert Grouping & Paged KV Tail-CoW Freshness (MITNC-1.0 Firewall)
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md` (`S1/S2/S3` · posture `primitive-now`)
- **Project decision:** Transfer the clean-room architectural invariants from llm.asm #651/#652 into our HIP/Zen-5 MoE multi-slot decode and KVU-20 prefix-fork paths with zero MITNC-1.0 code reuse.
- **Pinned implementation gap:** `handoffs/active/{kernel-champion-and-promotion.md,kv-cache-program.md}; epyc-orchestrator@4c572018b src/proactive_delegation/prefix_grouping.py:122` — Multi-slot decode (B=3..16) lacks expert-keyed route grouping across slots in HIP/AVX-512 MoE kernels, and PrefixGroupedStepExecutor/CachingBackend sibling fan-out lacks page-table generation freshness and tail-CoW isolation tests.
- **Operational opportunity & benefit:** Independently specify/screen clean-room expert-keyed grouping (preserving MOE-TOPR & TPOOL) plus page-table generation freshness / tail-CoW / GDN-restore replay tests. Improves batched MoE decode locality across concurrent slots and hardens KVU-20 shared-prefix fan-out against cross-slot mutation while maintaining 100% MITNC-1.0 license hygiene.
- **Execution & rigor controls:** Implementation: clean-room S1/S2 kernel screen + S3 replay tests; Probe: <=3 ABBA blocks & shuffled-page boundary replay; Activation: opt-in default-OFF.
- **Immediate deliverable (`RI-261228-04`, owner `handoffs/active/kernel-champion-and-promotion.md`):**
  - [ ] **V141-MOE-EXPERT-GROUPING-CLEANROOM-1** [inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback — done when: route-identity/inverse-map/numerical checks pass across `B=1,2,3,4,8,16` with greedy parity, and `<=3` ABBA blocks at context `0/4096` clear `>=3%` aggregate decode gain (95% CI > 0, per-slot p99 regression `<=1%`) or retain default-OFF cleanly.
- **Immediate deliverable (`RI-261228-05`, owner `handoffs/active/kv-cache-program.md`):**
  - [ ] **KVU20-PAGED-TAIL-COW-FRESHNESS-1** [non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore — done when: deterministic unit/replay suite proves zero cross-slot mutation, zero stale table generation use, zero GDN partial-restore leak, and `ruff` is clean.

### P4 — FTLC C23/C++23 AVX-512 Compatibility, JSON Diagnostics & Cool-48T Edit-Loop Probe
- **Primary owner:** `handoffs/active/cpu-decode-roofline-program.md` (`S2/S1` · posture `cheap-screen-now`)
- **Project decision:** Evaluate whether MIT+runtime-exception FTLC can accelerate CPU kernel compile-test iteration and provide structured JSON compiler diagnostics/optimizer facts on Zen 5.
- **Pinned implementation gap:** `handoffs/active/cpu-decode-roofline-program.md; standalone GGML CPU kernel harness (zero hipcc touch)` — GCC/Clang single-edit rebuild latency slows inner-loop CPU kernel iteration, and existing stderr text parsing lacks structured JSON fix-its/vectorization facts; FTLC's AVX-512 codegen and Cool-48T speed vs -j48 GCC/Clang are unverified.
- **Operational opportunity & benefit:** Run an isolated 8-kernel AVX2/AVX-512/VNNI/BF16 correctness + disassembly screen, verify the docs/diagnostics.md JSON parser contract, and benchmark <=20 paired single-edit loops at Cool-48T. Either unlocks >=20% faster CPU compile-test loops with structured JSON diagnostics or falsifies FTLC AVX-512 readiness cheaply with zero risk to production/HIP.
- **Execution & rigor controls:** Implementation: S2/S1 standalone CPU harness (zero 96T, zero hipcc); Probe: 8 kernels + 6 diag cases + <=20 edits; Activation: opt-in dev/CI probe only.
- **Immediate deliverable (`RI-261228-06`, owner `handoffs/active/cpu-decode-roofline-program.md`):**
  - [ ] **FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1** [non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T) — done when: compatibility, disassembly, and JSON diagnostic matrices are recorded, and FTLC either passes exact correctness with `>=20%` faster edit-test loop (`<=5%` runtime regression) or stops cleanly on first semantic/ISA failure.

### P5 — Swarm Lock-In Audit, DAIR DOV Delegation Rules & Restarted-Single-Agent Controls
- **Primary owner:** `handoffs/active/harness-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Prevent handoff poisoning, duplicated competing work, and unverified team inflation across epyc-orchestrator multi-worker delegation and future AutoKernel/AutoPilot campaigns.
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b src/proactive_delegation/, scripts/autopilot/, eval-tower specs` — Delegation currently lacks an empirical lineage lock-in audit, single-owner Board claim + commit-bound completion vote resets, builder-excluded blind verification receipts, and restarted-single-agent / best@k-solo weighted-token controls.
- **Operational opportunity & benefit:** Add offline campaign lock-in audit, default-OFF DAIR DOV + blind PeerVerificationReceipt gate, and mandatory restarted-single-agent + best@k-solo + weighted-token (1.0/0.25/0.02) eval controls. Cuts wasted swarm compute and eliminates 27.8%-style handoff poisoning and <9%-peer-verification blind spots before scaling multi-worker runs.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PR; Probe: offline receipt replay + unit tests; Activation: default-OFF flag + required eval control row.
- **Immediate deliverable (`RI-261228-07`, owner `handoffs/active/harness-program.md`):**
  - [ ] **SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1** [non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals — done when: offline lock-in report is filed, unit tests verify DOV vote resets/blind-verifier refusal/weighted-token ledger with flag-OFF byte-identical, and `ruff` is clean.

### P6 — AutoPilot Durable Session Identity, Typed Retries & RHE Behavioral Rubric/Trigger Hardening
- **Primary owner:** `handoffs/active/autopilot-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Make AutoPilot crash-safe across restarts, eliminate non-generalizing prompt/flag overfitting, and stop inert structural mutations from consuming eval budget or acceptance credit.
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b scripts/autopilot/{state_store.py:152,harness_layers.py:307,rejected_mutation_ledger.py:256}, src/features.py:463` — AutoPilot lacks pre-dispatch session/dedup persistence and progress-based typed failure/stall taxonomy (agentic_factory), and its mutation proposer lacks linked behavioral rubrics, benchmark-leak generalization bans, unfired-flag inert checks, and R3 winner-base redundant-rule pruning.
- **Operational opportunity & benefit:** Land pre-dispatch session/dedup persistence + typed stall taxonomy (AP-DURABLE-SESSION-AND-TYPED-RETRY-1) and default-OFF RHE rubrics + generalization gate + trigger audit + R3 merge manifest (AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1). Eliminates duplicate work/stale resumes and directly improves AutoPilot's accepted-mutation yield and out-of-distribution generalization on SEAGym test views.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PRs; Probe: crash-injection unit tests + offline journal replay; Activation: immediate durability + default-OFF RHE gates.
- **Immediate deliverable (`RI-261228-08`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-DURABLE-SESSION-AND-TYPED-RETRY-1** [non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery — done when: deterministic crash-injection and frozen event-stream unit tests verify same-session reuse, exact-once committed side effects, zero auto-retry of `human_block`, no premature kill of healthy long tools, pause/halt-latch preservation, and `ruff` is clean.
- **Immediate deliverable (`RI-261228-09`, owner `handoffs/active/autopilot-program.md`):**
  - [ ] **AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1** [non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules — done when: unit tests verify every gate/schema/inert-flag rule + offline journal replay reports veto & sign-agreement counts (`n` reported, flag-OFF byte-identical), and `ruff` is clean.

### P7 — Prefix-Preserving Context Lockfile, ESPA LSC Hysteretic Compaction & Archive-Backed 70/30 Ledger
- **Primary owner:** `handoffs/active/context-and-token-economy.md` (`S3` · posture `primitive-now`)
- **Project decision:** Eliminate stale-context replay bugs and KV prefix-cache thrashing during long multi-turn agent sessions without losing hard user rules (CONPACT 17% baseline vs Bunny/LSC).
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}, src/backends/llama_server.py:231 (_cache_prompt)` — Current compaction and Corvus file rendering do not pair revision-bound read cursors / lockfile overlays with committed round-boundary rho=0.6 hysteretic trimming, raw-transcript archive search + 70/30 rule ledger, or complete _cache_prompt tool/image/LoRA invalidation tests.
- **Operational opportunity & benefit:** Add default-OFF revision read cursors + lockfile overlays reconciled at rho=0.6 round-boundary compaction, immutable raw-transcript archive search + deterministic 70/30 rules/open-questions ledger, and _cache_prompt invalidation tests. Cuts prefix-cache invalidations >=50%, preserves 100% of authorized user corrections, and cuts main-request prompt cost without sacrificing long-horizon recall.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PR; Probe: frozen multi-turn correction/compaction/invalidation replay; Activation: default-OFF flag.
- **Immediate deliverable (`RI-261228-10`, owner `handoffs/active/context-and-token-economy.md`):**
  - [ ] **CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1** [non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes — done when: frozen multi-turn correction/compaction/invalidation replay tests verify `100%` authorized correction delivery, `0` unauthorized escalation, `<=0.5x` prefix-cache invalidations per 100 turns, flag-OFF byte-identity, and `ruff` is clean.

### P8 — UFH CUA Bounded Events / Reactive Guards (Clean-Room Plan Traces) & :8100 Crew Kanban Board
- **Primary owner:** `handoffs/active/harness-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Harden UFH Linux CUA execution with typed bounded events, pure sub-ms AT-SPI guards, and clean-room staged-proposal traces while upgrading :8100 with an OpenBot-style Crew/Kanban view.
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b src/cua/linux_sandbox_harness.py:21,39,126; epyc-root@0cca1f7dd dashboard/server.py` — linux_sandbox_harness.py lacks typed BoundedExecution CuaEvent exits, reactive AT-SPI guards (screen_unchanged/dialog_appeared), and staged-proposal/effect-scope trace verification; :8100 lacks a live worker-centric Crew/Working/Ready/Shipped Kanban board.
- **Operational opportunity & benefit:** Land typed CuaEvent + pure <=20 ms guards + clean-room staged-proposal trace tests (ZERO AGPL code import) AND add a read-only Software-Factory Crew Kanban page on :8100 using existing /api/bus, /api/queue, /api/handoff_board, and /api/handoff_timeline. Detects stuck/dialog CUA ticks deterministically without extra VLM calls, verifies dry-run staging safety, and gives Daniele immediate at-a-glance Crew/Ready/Shipped backlog visibility on :8100.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PRs (0 mutating dashboard routes); Probe: unit + dashboard tests; Activation: immediate read-only UI + opt-in CUA guards.
- **Immediate deliverable (`RI-261228-11`, owner `handoffs/active/harness-program.md`):**
  - [ ] **UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1** [non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation — done when: `tests/unit/test_ufh_linux_cua_sandbox.py` (existing `12/12` green) plus new event/guard/staged-trace unit tests pass with `ruff` clean.
- **Immediate deliverable (`RI-261228-12`, owner `handoffs/active/user-facing-harness-index.md`):**
  - [ ] **DASH-SOFTWARE-FACTORY-CREW-KANBAN-1** [non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart — done when: view renders cleanly with freshness envelopes from existing artifacts, zero mutating endpoints are added, and `dashboard/tests/` passes.

### P9 — Memory As-Of Validity Intervals, Offline Consolidation A/B & LongMemEval/HaluMem Adapters
- **Primary owner:** `handoffs/active/memory-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Close stale-memory retrieval drift and standardize external long-horizon memory benchmarking (LongMemEval/V2, HaluMem, Pack 2 v3 MemoryAgentBench parity) on CPU.
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b src/trace/{store.py:416,review_ledger.py:985}; epyc-inference-research@b21779911 data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` — Retriever lacks query-time [valid_from, valid_to] filtering derived from existing supersedes lineage, EvolutionMonitor.consolidate lacks an idle-window A/B harness with outlier retention, Pack 2 v3 MemoryAgentBench lacks official 7-source metric parity, and no LongMemEval/HaluMem adapters exist.
- **Operational opportunity & benefit:** Add default-OFF as-of validity filter, offline consolidation A/B harness, Pack 2 v3 metric parity audit, and local CPU LongMemEval/V2 + HaluMem adapters (CC-BY-NC-ND local custody). Prevents superseded facts from polluting retrieval while giving the memory lane reproducible external benchmarks on CPU.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PR; Probe: unit + frozen fixture benchmarks; Activation: default-OFF validity filter + CI benchmark scripts.
- **Immediate deliverable (`RI-261228-13`, owner `handoffs/active/memory-program.md`):**
  - [ ] **MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1** [non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local) — done when: pytest/ruff pass, validity filter excludes superseded records without recall@k loss, Pack 2 v3 parity receipt is filed, and benchmark adapters run cleanly on frozen fixtures.

### P10 — Tablextract CPU PDF Table Adapter & Tailscale Grants/Funnel Hardening + GitOps Policy Tests
- **Primary owner:** `handoffs/active/stack-lifecycle-program.md` (`S3` · posture `primitive-now`)
- **Project decision:** Cut born-digital PDF table extraction cost/latency on CPU without touching scanned-page LightOnOCR quality, and harden the EPYC/MI210 host & Dec 27 UFH Android Tailscale Funnel boundary.
- **Pinned implementation gap:** `epyc-orchestrator@4c572018b src/services/pdf_router.py:234, src/api/routes/passthrough.py:209, src/api/dashboard_cors.py:80` — PDFRouter lacks a fast CPU-only born-digital table parser comparator (0.04 s/page MIT Tablextract), and the EPYC tailnet/UFH Android Funnel lacks an audited Grants+ACL union matrix, subnet CIDR isolation check, and committed HuJSON policy tests + drift hash.
- **Operational opportunity & benefit:** Add env-gated MIT Tablextract Node adapter in PDFRouter (scanned pages strictly on LightOnOCR) AND execute the Tailscale Grants+ACL union/Funnel/subnet hardening audit with committed HuJSON tests + read-only drift hash. Delivers fast CPU first-pass PDF tables and closes default allow-all / additive Grants+ACL security hazards on our live Tailscale/Funnel gateway.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] PRs (zero write tokens on host); Probe: frozen PDF manifest + fail-closed Tailscale policy tests; Activation: env-gated adapter + operator-reviewed tailnet policy.
- **Immediate deliverable (`RI-261228-14`, owner `handoffs/active/knowledge-pipelines.md`):**
  - [ ] **PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1** [non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores — done when: unit tests verify zero scanned-page OCR bypass and intact bbox/record parsing, and held-out benchmark either meets record F1 noninferiority (`<=1 pp`) with lower p50/p95 page wall (including Node startup) or closes cleanly as non-winning.
- **Immediate deliverable (`RI-261228-15`, owner `handoffs/active/stack-lifecycle-program.md`):**
  - [ ] **TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1** [non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host) — done when: effective-union matrix, Funnel boundary matrix, and subnet isolation report show zero unauthorized host/model/speech port exposure and CI policy tests fail closed on broken/overbroad rules.

### P11 — Colab <=1 G4-h Online Context Distillation + Attention-Patching LoRA Pilot & Local GGUF A/B
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4/S3` · posture `cheap-screen-now`)
- **Project decision:** Test whether single-forward-pass ridge-regression LoRA (OCD + Attention-Patching) can replace repeated 3-4K-token static orchestrator system prompts at lower serving cost/KV footprint than prefix caching.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md; MidbrainAI/online-context-distillation (MIT) + llama-server GGUF LoRA` — Static 3-4K-token system/tool prompts consume KV slots across concurrent sessions; OCD + Wave-1 Attention-Patching (4946) + Wave-2 cross-section/uncovered probes (4955) have not been tested on Qwen3-4B-Instruct GGUF LoRA vs prefix caching on MI210/Zen 5.
- **Operational opportunity & benefit:** Run a <=1 G4-h (<=15 CU) Colab pilot producing rank-{64,128,256} GGUF LoRAs with AP & failure probes, then run local MI210/Cool-48T llama-server A/B vs cached prefix with calibration break-even accounting. Tiny <15 CU test that could reclaim >=80% static-prompt KV memory or >=10% serving time at c>=4 if quality holds within 2 pts on uncovered queries.
- **Execution & rigor controls:** Implementation: S4 Colab (<=1 G4-h, Dec 8 approved) + S3/S1 local A/B; Probe: >=300 held-out queries + break-even curve; Activation: opt-in LoRA only if gates pass.
- **Immediate deliverable (`RI-261228-16`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-OCD-AND-AP-LORA-PILOT-1** [inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting — done when: held-out `>=300` logged queries (incl. uncovered split) stay within `2 pts` of in-context (`KL <= 0.1`), and local GGUF LoRA beats cached prefix by `>=10%` wall time at `c>=4` or `>=80%` KV memory (`TTFT <= 1.05x` zero-shot), or stops cleanly at `1 G4-h`.

### P12 — Skill2Env-Lite Zero-CU Local Harbor Oracle/NOP Replay & Model-Free Eval Acceptance Gate
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S3/S4` · posture `primitive-now`)
- **Project decision:** Verify Apache-2.0 skill2env-lite offline reproducibility on EPYC Docker and port its model-free Oracle=1/NOP=0 + leakage check before authorizing any RL Colab spend.
- **Pinned implementation gap:** `handoffs/active/colab-training-program.md; NVlabs/Skill2Env (Apache-2.0); orchestrator synthesized eval suite` — Skill2Env did not report GPU-hours and Colab cannot run nested privileged Docker; we need a 0-CU local Harbor Oracle/NOP replay, baseline Qwen4 pass@1, and single-GPU 4B budget sheet first.
- **Operational opportunity & benefit:** Replay 50 stratified skill2env-lite tasks offline on EPYC CPU Docker, port the Oracle=1/NOP=0 + static-leakage check into CI, and hold Colab RL spend in M1 until replay & HARNESS-ADAPTER-LOCAL-PILOT-1 clear. Immediately improves synthesized-eval hygiene at 0 CU and prevents burning Colab CU on broken/unreproducible containers or too-weak 4B base trajectories.
- **Execution & rigor controls:** Implementation: S3 pure-CPU [non-inference] (0.00 CU Colab); Probe: >=47/50 offline Oracle/NOP parity; Activation: CI gate immediate, RL smoke gated in M1.
- **Immediate deliverable (`RI-261228-17`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1** [non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts) — done when: `>=47/50` Harbor tasks pass offline Oracle/NOP parity, CI gate catches synthetic NOP>0/Oracle<1/leakage fixtures (`<=1/30` false rejects), and baseline pass@1 + single-GPU fit estimate are filed.

### P13 — LastKV <=4 G4-h Colab CPT + GGUF Contract & PixRenderer ROCm 6.2 MI210 Preflight Screen
- **Primary owner:** `handoffs/active/colab-training-program.md` (`S4/S1` · posture `cheap-screen-now`)
- **Project decision:** Test LastKV 1/L persistent KV compression feasibility on Colab/GGUF vs KVU-20 (despite 404 legacy submodules) and check PixRenderer Apache-2.0 ROCm 6.2 streaming video feasibility on MI210.
- **Pinned implementation gap:** `handoffs/active/{colab-training-program.md,kv-cache-program.md,speech-and-multimodal.md}; Zefan-Cai/LastKV@cbc0bf67; Enderfga/PixRenderer@573aeb68` — LastKV's lastkv_inference/llm submodules are 404 (requiring vendored parent + HF LastKV-LLM-8B-Base recovery) and no GGUF/KVU-20 export contract exists; PixRenderer's torch>=2.6 / SDPA / FP64 rotary / growing RotaryEmbedding.time table are untested on ROCm 6.2 MI210.
- **Operational opportunity & benefit:** Execute a <=4 G4-h (<=50 CU) 3-arm LastKV CPT pilot + 419-tensor GGUF contract AND an isolated ROCm 6.2 preflight + <=30 GPU-min MI210 screen of PixRenderer on 12 held-out clips. Directly benchmarks learned 1/L KV compression against KVU-20 and settles whether PixRenderer is a viable local 720p streaming media tool for UFH on MI210.
- **Execution & rigor controls:** Implementation: S4 Colab (<=4 G4-h, Dec 8 approved) + S1 MI210 (<=30 min); Probe: 3-arm CPT + 12-clip screen; Activation: separate operator-reviewed promotion.
- **Immediate deliverable (`RI-261228-18`, owner `handoffs/active/colab-training-program.md`):**
  - [ ] **COLAB-LASTKV-CPT-AND-GGUF-PILOT-1** [inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20` — done when: pilot stays `<=4 G4-h`, held-out tail loss worsens `<=1%`, retrieval drops `<=1 pp`, audited KV bytes fall `>=50%` (`<=20%` step overhead), and GGUF export contract passes 24-prompt logit parity, or stops cleanly as inconclusive/NO-GO.
- **Immediate deliverable (`RI-261228-19`, owner `handoffs/active/speech-and-multimodal.md`):**
  - [ ] **PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1** [inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration — done when: all 12 held-out clips render finite `9/12`-frame boundary counts with bounded HBM over 60 s, `>=10/12` preserve motion/identity, and median steady-state stays `<=3 s`/12-frame block, or stops cleanly on first unsupported ROCm op/OOM.

## Durable Monitors (`M1`–`M5`), Knowledge-Only (`K1`) & Explicit Declines (`D1`–`D4`)

- **`M1` (`handoffs/active/colab-training-program.md`, `monitor`):** Monitor: Skill2Env 4B LoRA FlashREINFORCE Colab RL Smoke (<=8 G4-h / ~99 CU) — Closed as durable monitor M1. Trigger/condition: Monitor-only; trigger: P12 >=47/50 offline parity + HARNESS-ADAPTER-LOCAL-PILOT-1 lift + operator CU un-hold.
- **`M2` (`handoffs/active/autopilot-program.md`, `monitor`):** Monitor: LayerFS CoW Agent Sandbox Workspace Probe — Closed as durable monitor M2. Trigger/condition: Monitor-only; trigger: measured BEP-5 SandboxPatch copy p50 > 2 s.
- **`M3` (`handoffs/active/kv-cache-program.md`, `monitor`):** Monitor: Online FA Masked-Head OCD Recording Hook in llama.cpp — Closed as durable monitor M3. Trigger/condition: Monitor-only; trigger: P11 passes local A/B AND prompt churn requires serving-time ridge updates.
- **`M4` (`handoffs/active/speech-and-multimodal.md`, `monitor`):** Monitor: PixRenderer Readout Tuning / 4K FlashVSR Refiner & LastKV NVS Follow-On — Closed as durable monitor M4. Trigger/condition: Monitor-only; trigger: P13 base feasibility pass + measured temporal seams or explicit 4K/NVS demand.
- **`M5` (`handoffs/active/deepseek-v41-flash-evaluation.md`, `monitor`):** Monitor: Tundra v0.1.0 Release Checksum / DFlash-2 Tap Transfer & ESPA Bucket Provenance — Closed as durable monitor M5. Trigger/condition: Monitor-only; trigger: before executing any prebuilt Tundra/ESPA asset or when revising DS41F DFlash-2 drafter taps.
- **`K1` (`handoffs/active/harness-program.md`, `knowledge-only`):** Knowledge-Only: Empirical Swarm Failure Baselines & Unfetched/404 Custody Receipts — Closed as knowledge-only K1. Trigger/condition: Knowledge-only; no active checkbox.
- **Explicit Declines (Zero Build-Cost-Only Declines):**
  - **`D1` (`intake-4892`, `4893`, `4921`..`4923`, `4949` — `alesha-pro/llm.asm` `MITNC-1.0` & `LispMachineLab/lispm*` `AGPL-3.0`):** Code, kernel, assembly, and Lisp library reuse strictly declined on **license firewall / copyleft incompatibility** (clean-room principles isolated in `P3` and `P8`).
  - **`D2` (`intake-4887`, `4888`, `4890`, `4891` — SSD L3 expert paging, CUDA SM120/Metal/iPhone binaries, refusal-direction mirrors):** Declined on **hardware & scope grounds** — all `765.6 GiB` DS41F experts fit in our `1.13 TB` DDR5 host RAM (zero SSD tier needed), `gfx90a` lacks SM120/Metal/FP8, and abliterated/refusal weight mirrors are out of scope.
  - **`D3` (`intake-4895`, `4896` — FTLC as `hipcc` replacement or 96-thread CPU bench):** Declined on **toolchain capability & thermal policy** (`ftlc` compiles CPU C23/C++23 only, cannot lower HIP/ROCm device kernels, and our host strictly enforces Cool-48T Nodes 2+3).
  - **`D4` (`intake-4897`, `4905`, `4910` — Unbounded communicating agent swarms without blind verification or CUA `run_shell` bypasses):** Declined on **empirical regression & security-boundary grounds** (`27.8%` handoff poisoning, `<9%` peer verification, `16×` cost inflation; `FORBIDDEN_TOOL_NAMES` fail-closed invariant).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| RI-261228-01 | intake-4887 | [non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth | P1 / DS41F-LUMI-TUNDRA-HBM-REPLAY-1 |
| RI-261228-02 | intake-4931 | [inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`) | P1 / V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1 |
| RI-261228-03 | intake-4894 | [inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`) | P2 / V141-BF16-ACT-QWEN4-GFX90A-AB-1 |
| RI-261228-04 | intake-4892 | [inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback | P3 / V141-MOE-EXPERT-GROUPING-CLEANROOM-1 |
| RI-261228-05 | intake-4893 | [non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore | P3 / KVU20-PAGED-TAIL-COW-FRESHNESS-1 |
| RI-261228-06 | intake-4895 | [non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T) | P4 / FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1 |
| RI-261228-07 | intake-4897 | [non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals | P5 / SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1 |
| RI-261228-08 | intake-4902 | [non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery | P6 / AP-DURABLE-SESSION-AND-TYPED-RETRY-1 |
| RI-261228-09 | intake-4911 | [non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules | P6 / AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1 |
| RI-261228-10 | intake-4900 | [non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes | P7 / CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1 |
| RI-261228-11 | intake-4905 | [non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation | P8 / UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1 |
| RI-261228-12 | intake-4930 | [non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart | P8 / DASH-SOFTWARE-FACTORY-CREW-KANBAN-1 |
| RI-261228-13 | intake-4928 | [non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local) | P9 / MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1 |
| RI-261228-14 | intake-4920 | [non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores | P10 / PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1 |
| RI-261228-15 | intake-4924 | [non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host) | P10 / TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1 |
| RI-261228-16 | intake-4907 | [inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting | P11 / COLAB-OCD-AND-AP-LORA-PILOT-1 |
| RI-261228-17 | intake-4903 | [non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts) | P12 / S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1 |
| RI-261228-18 | intake-4912 | [inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20` | P13 / COLAB-LASTKV-CPT-AND-GGUF-PILOT-1 |
| RI-261228-19 | intake-4916 | [inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration | P13 / PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1 |
| RI-261228-20 | intake-4903 | Monitor Skill2Env 4B LoRA FlashREINFORCE Colab RL smoke (<=8 G4-h) pending P12 local replay & HARNESS-ADAPTER-LOCAL-PILOT-1. | M1 |
| RI-261228-21 | intake-4945 | Monitor MIT LayerFS CoW agent workspace mount/commit probe pending measured BEP-5 SandboxPatch copy p50 > 2 s. | M2 |
| RI-261228-22 | intake-4907 | Monitor online FlashAttention masked-head OCD activation recording hook in llama.cpp pending P11 offline pilot & prompt churn. | M3 |
| RI-261228-23 | intake-4916 | Monitor PixRenderer readout fine-tuning, 4K FlashVSR refiner, and LastKV NVS checkpoints pending P13 base feasibility. | M4 |
| RI-261228-24 | intake-4891 | Monitor Tundra v0.1.0 release SHA256SUMS reconciliation, DFlash-2 tap cross-feed, and ESPA bucket provenance. | M5 |
| RI-261228-25 | intake-4915 | Record empirical swarm failure baselines, OpenReview HkC21QUD8D challenge block (4915), harness.lmms-lab.com SPA shell (4906), and 404 submodule receipts. | K1 |
| RI-261228-26 | intake-4892 | Decline direct code, kernel, assembly, or Lisp library reuse from MITNC-1.0 alesha-pro/llm.asm (4892/4893) and AGPL-3.0 LispMachineLab/lispm* (4921-4923, 4949). | decline: incompatible non-claude license firewall and viral copyleft terms; clean-room principles isolated in p3 and p8 |
| RI-261228-27 | intake-4887 | Decline SSD L3 expert paging (ESPA/Tundra), CUDA SM120/Metal/iPhone binaries, and abliterated/refusal-direction HF weight mirrors. | decline: all 765.6 GiB DS41F experts fit in host 1.13 TB DDR5 RAM (zero SSD tier needed), gfx90a lacks SM120/Metal/FP8, and refusal weights are out of scope |
| RI-261228-28 | intake-4895 | Decline FTLC as a hipcc/ROCm GPU compiler replacement and decline 96-thread CPU FTLC benchmark runs. | decline: FTLC targets CPU C23/C++23 only (no HIP/ROCm device lowering) and host policy strictly enforces Cool-48T Nodes 2+3 (zero 96T) |
| RI-261228-29 | intake-4897 | Decline unbounded communicating agent swarms without blind independent verification and decline CUA run_shell/shortcut sandbox bypasses. | decline: Paradigm/DAIR measured 27.8% handoff poisoning, <9% peer verification, and 16x cost inflation vs relays/restarts; linux_sandbox_harness enforces fail-closed FORBIDDEN_TOOL_NAMES |

## Operator Decisions to Confirm Before Stage 4

1. **Stage-4 Filing Scope (`74` entries `intake-4887`..`intake-4960` + `19` tasks `P1`–`P13` + `M1`–`M5`/`K1`/`D1`–`D4`):** Confirm filing all `74` entries into sharded `research/intake_index/part-4501-5000.yaml` + `manifest.yaml`, archiving all `26` Stage-2 dives + `stage3-plan.md`, generating wiki digests, writing `19` fresh `epyc.brief.v1` sidecars, refreshing `:8100`, and coordinating immediate `S0` dispatch of the `12` pure-CPU `[non-inference]` boxes + Colab `S4` pilots.
2. **Modest Colab Budget (`<=65 CU` total, Dec-8 approved):** Confirm **`P11` `COLAB-OCD-AND-AP-LORA-PILOT-1`** (`<=1 G4-h` / `<=15 CU`) and **`P13` `COLAB-LASTKV-CPT-AND-GGUF-PILOT-1`** (`<=4 G4-h` / `<=50 CU`), while holding **`M1` `COLAB-S2E-LITE-4B-LORA-RL-SMOKE-1`** (`~99 CU`) strictly at `0 CU` until `P12`'s local Harbor replay clears `>=47/50`.
3. **Strict Clean-Room License Firewalls (`D1`):** Confirm zero code reuse from `MITNC-1.0` (`llm.asm` `4892`/`4893`) and `AGPL-3.0` (`lispm*` `4921`..`4923`, `4949`), retaining only the clean-room algorithmic/behavioral tasks in `P3` and `P8`.

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Determine whether dynamic host-RAM -> MI210 HBM expert slot caching, boundary-split HIP graphs, and reader/ready event-fenced KV overlap beat our static-hot/CPU-cold DS41F-1214 recipe (18.53 t/s) on 2x MI210 + 1.13 TB DDR5.",
      "implementation_ref": "epyc-inference-research@b21779911 scripts/benchmark/{moe_cache_keep_eldr.py,ds41f_prefetch_bypass_replay.py,ds41_cafe7_hybrid_parity_contract.py,ds41f_pinned_expert_ab.py}, scripts/analysis/moe_cache_strata_heat_replay.py",
      "gap": "Existing DS41F replay lacks ESPA inclusive fixed-slot/anchor planning, Tundra permanent-hot + second-chance ring victim loop, and dual-GPU disjoint helper ownership; experimental HIP lacks boundary-split graphs, event-fenced KV overlap, and Zen 5 H2D copy-contention measurements.",
      "operational_change": "Combine ESPA/Tundra causal replay (zero SSD tier since 765.6 GiB fits in DDR5) with experimental HIP graph splits, reader/ready event fences, and Cool-48T H2D contention tests.",
      "benefit_direction": "Eliminates blind HIP kernel churn by proving >=10% transfer / >=5% critical-path gain offline before GPU work, while unlocking low-overhead graph replay and overlapped KV prefetch.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Implementation: S1/S2 offline replay + experimental v14.1 HIP; Probe: causal held-out replay then <=2 ABBA blocks; Activation: operator-gated v14.1 promotion.",
      "closure_basis": "2 compressed tasks covering Steering #1 (ESPA/LUMI) + #2 (Tundra MIT docs & .cu/.cpp sources)."
    },
    "P2": {
      "project_objective": "Test whether upstream llama.cpp commit fa786e7e9 BF16 activations deliver lossless cold-prefill speedup on MI210 CDNA2 native BF16 MFMA for Qwen4-35B-A3B.",
      "implementation_ref": "llama.cpp commit fa786e7e9 (#33975, MIT); experimental v14.1 ggml-cuda/HIP backend",
      "gap": "Sealed v14 uses F32 activations everywhere on Qwen4; commit fa786e7e9 keeps GDN/QSA/PLE/logits in F32 while lowering eligible GEMMs to BF16, but actual gfx90a HIP graph coverage and KLD are unmeasured.",
      "operational_change": "Port fa786e7e9 cleanly onto experimental v14.1, verify zero silent F32 fallback in resolve_act_type, and run FP64 full-vocab KLD + paired ABBA.",
      "benefit_direction": "Potentially free >=5% cold-prefill speedup on our primary :8070 frontdoor Qwen4-35B-A3B using MI210 native BF16 MFMA, gated strictly on mean KLD <= 0.005.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: S1 experimental v14.1 port; Probe: eligibility + KLD + <=2 ABBA blocks; Activation: only if KLD & >=5% prefill gates clear.",
      "closure_basis": "1 surgical task covering Steering #4 (fa786e7e9)."
    },
    "P3": {
      "project_objective": "Transfer the clean-room architectural invariants from llm.asm #651/#652 into our HIP/Zen-5 MoE multi-slot decode and KVU-20 prefix-fork paths with zero MITNC-1.0 code reuse.",
      "implementation_ref": "handoffs/active/{kernel-champion-and-promotion.md,kv-cache-program.md}; epyc-orchestrator@4c572018b src/proactive_delegation/prefix_grouping.py:122",
      "gap": "Multi-slot decode (B=3..16) lacks expert-keyed route grouping across slots in HIP/AVX-512 MoE kernels, and PrefixGroupedStepExecutor/CachingBackend sibling fan-out lacks page-table generation freshness and tail-CoW isolation tests.",
      "operational_change": "Independently specify/screen clean-room expert-keyed grouping (preserving MOE-TOPR & TPOOL) plus page-table generation freshness / tail-CoW / GDN-restore replay tests.",
      "benefit_direction": "Improves batched MoE decode locality across concurrent slots and hardens KVU-20 shared-prefix fan-out against cross-slot mutation while maintaining 100% MITNC-1.0 license hygiene.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: clean-room S1/S2 kernel screen + S3 replay tests; Probe: <=3 ABBA blocks & shuffled-page boundary replay; Activation: opt-in default-OFF.",
      "closure_basis": "2 clean-room tasks covering Steering #3 under strict MITNC-1.0 firewall (D1)."
    },
    "P4": {
      "project_objective": "Evaluate whether MIT+runtime-exception FTLC can accelerate CPU kernel compile-test iteration and provide structured JSON compiler diagnostics/optimizer facts on Zen 5.",
      "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md; standalone GGML CPU kernel harness (zero hipcc touch)",
      "gap": "GCC/Clang single-edit rebuild latency slows inner-loop CPU kernel iteration, and existing stderr text parsing lacks structured JSON fix-its/vectorization facts; FTLC's AVX-512 codegen and Cool-48T speed vs -j48 GCC/Clang are unverified.",
      "operational_change": "Run an isolated 8-kernel AVX2/AVX-512/VNNI/BF16 correctness + disassembly screen, verify the docs/diagnostics.md JSON parser contract, and benchmark <=20 paired single-edit loops at Cool-48T.",
      "benefit_direction": "Either unlocks >=20% faster CPU compile-test loops with structured JSON diagnostics or falsifies FTLC AVX-512 readiness cheaply with zero risk to production/HIP.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Implementation: S2/S1 standalone CPU harness (zero 96T, zero hipcc); Probe: 8 kernels + 6 diag cases + <=20 edits; Activation: opt-in dev/CI probe only.",
      "closure_basis": "1 bounded probe covering Steering #5 (4895, 4896, 4942, 4957)."
    },
    "P5": {
      "project_objective": "Prevent handoff poisoning, duplicated competing work, and unverified team inflation across epyc-orchestrator multi-worker delegation and future AutoKernel/AutoPilot campaigns.",
      "implementation_ref": "epyc-orchestrator@4c572018b src/proactive_delegation/, scripts/autopilot/, eval-tower specs",
      "gap": "Delegation currently lacks an empirical lineage lock-in audit, single-owner Board claim + commit-bound completion vote resets, builder-excluded blind verification receipts, and restarted-single-agent / best@k-solo weighted-token controls.",
      "operational_change": "Add offline campaign lock-in audit, default-OFF DAIR DOV + blind PeerVerificationReceipt gate, and mandatory restarted-single-agent + best@k-solo + weighted-token (1.0/0.25/0.02) eval controls.",
      "benefit_direction": "Cuts wasted swarm compute and eliminates 27.8%-style handoff poisoning and <9%-peer-verification blind spots before scaling multi-worker runs.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PR; Probe: offline receipt replay + unit tests; Activation: default-OFF flag + required eval control row.",
      "closure_basis": "1 unified task covering Steering #6 (Paradigm/NanoClimb/Paradigm 3) + #10 DAIR Swarms + 4943/4952."
    },
    "P6": {
      "project_objective": "Make AutoPilot crash-safe across restarts, eliminate non-generalizing prompt/flag overfitting, and stop inert structural mutations from consuming eval budget or acceptance credit.",
      "implementation_ref": "epyc-orchestrator@4c572018b scripts/autopilot/{state_store.py:152,harness_layers.py:307,rejected_mutation_ledger.py:256}, src/features.py:463",
      "gap": "AutoPilot lacks pre-dispatch session/dedup persistence and progress-based typed failure/stall taxonomy (agentic_factory), and its mutation proposer lacks linked behavioral rubrics, benchmark-leak generalization bans, unfired-flag inert checks, and R3 winner-base redundant-rule pruning.",
      "operational_change": "Land pre-dispatch session/dedup persistence + typed stall taxonomy (AP-DURABLE-SESSION-AND-TYPED-RETRY-1) and default-OFF RHE rubrics + generalization gate + trigger audit + R3 merge manifest (AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1).",
      "benefit_direction": "Eliminates duplicate work/stale resumes and directly improves AutoPilot's accepted-mutation yield and out-of-distribution generalization on SEAGym test views.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PRs; Probe: crash-injection unit tests + offline journal replay; Activation: immediate durability + default-OFF RHE gates.",
      "closure_basis": "2 surgical tasks covering Steering #8 (agentic_factory) + #10 RHE (4911, 4948, 4956)."
    },
    "P7": {
      "project_objective": "Eliminate stale-context replay bugs and KV prefix-cache thrashing during long multi-turn agent sessions without losing hard user rules (CONPACT 17% baseline vs Bunny/LSC).",
      "implementation_ref": "epyc-orchestrator@4c572018b src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}, src/backends/llama_server.py:231 (_cache_prompt)",
      "gap": "Current compaction and Corvus file rendering do not pair revision-bound read cursors / lockfile overlays with committed round-boundary rho=0.6 hysteretic trimming, raw-transcript archive search + 70/30 rule ledger, or complete _cache_prompt tool/image/LoRA invalidation tests.",
      "operational_change": "Add default-OFF revision read cursors + lockfile overlays reconciled at rho=0.6 round-boundary compaction, immutable raw-transcript archive search + deterministic 70/30 rules/open-questions ledger, and _cache_prompt invalidation tests.",
      "benefit_direction": "Cuts prefix-cache invalidations >=50%, preserves 100% of authorized user corrections, and cuts main-request prompt cost without sacrificing long-horizon recall.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PR; Probe: frozen multi-turn correction/compaction/invalidation replay; Activation: default-OFF flag.",
      "closure_basis": "1 unified task combining Steering #7 (Proactive Context/Concord), #9 (Bunny), #1 (ESPA LSC), #2 (Tundra prefix check), and 4944."
    },
    "P8": {
      "project_objective": "Harden UFH Linux CUA execution with typed bounded events, pure sub-ms AT-SPI guards, and clean-room staged-proposal traces while upgrading :8100 with an OpenBot-style Crew/Kanban view.",
      "implementation_ref": "epyc-orchestrator@4c572018b src/cua/linux_sandbox_harness.py:21,39,126; epyc-root@0cca1f7dd dashboard/server.py",
      "gap": "linux_sandbox_harness.py lacks typed BoundedExecution CuaEvent exits, reactive AT-SPI guards (screen_unchanged/dialog_appeared), and staged-proposal/effect-scope trace verification; :8100 lacks a live worker-centric Crew/Working/Ready/Shipped Kanban board.",
      "operational_change": "Land typed CuaEvent + pure <=20 ms guards + clean-room staged-proposal trace tests (ZERO AGPL code import) AND add a read-only Software-Factory Crew Kanban page on :8100 using existing /api/bus, /api/queue, /api/handoff_board, and /api/handoff_timeline.",
      "benefit_direction": "Detects stuck/dialog CUA ticks deterministically without extra VLM calls, verifies dry-run staging safety, and gives Daniele immediate at-a-glance Crew/Ready/Shipped backlog visibility on :8100.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PRs (0 mutating dashboard routes); Probe: unit + dashboard tests; Activation: immediate read-only UI + opt-in CUA guards.",
      "closure_basis": "2 surgical tasks covering Steering #10 (The Harness 4905/4940), #14 (lispm clean-room 4921/4922/4949), and #17 ([INLINE-2] Kanban 4930)."
    },
    "P9": {
      "project_objective": "Close stale-memory retrieval drift and standardize external long-horizon memory benchmarking (LongMemEval/V2, HaluMem, Pack 2 v3 MemoryAgentBench parity) on CPU.",
      "implementation_ref": "epyc-orchestrator@4c572018b src/trace/{store.py:416,review_ledger.py:985}; epyc-inference-research@b21779911 data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json",
      "gap": "Retriever lacks query-time [valid_from, valid_to] filtering derived from existing supersedes lineage, EvolutionMonitor.consolidate lacks an idle-window A/B harness with outlier retention, Pack 2 v3 MemoryAgentBench lacks official 7-source metric parity, and no LongMemEval/HaluMem adapters exist.",
      "operational_change": "Add default-OFF as-of validity filter, offline consolidation A/B harness, Pack 2 v3 metric parity audit, and local CPU LongMemEval/V2 + HaluMem adapters (CC-BY-NC-ND local custody).",
      "benefit_direction": "Prevents superseded facts from polluting retrieval while giving the memory lane reproducible external benchmarks on CPU.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PR; Probe: unit + frozen fixture benchmarks; Activation: default-OFF validity filter + CI benchmark scripts.",
      "closure_basis": "1 consolidated task covering Steering #16 (2512.13564) + Wave 1/2 memory repos/datasets (4951, 4953, 4954, 4958-4960)."
    },
    "P10": {
      "project_objective": "Cut born-digital PDF table extraction cost/latency on CPU without touching scanned-page LightOnOCR quality, and harden the EPYC/MI210 host & Dec 27 UFH Android Tailscale Funnel boundary.",
      "implementation_ref": "epyc-orchestrator@4c572018b src/services/pdf_router.py:234, src/api/routes/passthrough.py:209, src/api/dashboard_cors.py:80",
      "gap": "PDFRouter lacks a fast CPU-only born-digital table parser comparator (0.04 s/page MIT Tablextract), and the EPYC tailnet/UFH Android Funnel lacks an audited Grants+ACL union matrix, subnet CIDR isolation check, and committed HuJSON policy tests + drift hash.",
      "operational_change": "Add env-gated MIT Tablextract Node adapter in PDFRouter (scanned pages strictly on LightOnOCR) AND execute the Tailscale Grants+ACL union/Funnel/subnet hardening audit with committed HuJSON tests + read-only drift hash.",
      "benefit_direction": "Delivers fast CPU first-pass PDF tables and closes default allow-all / additive Grants+ACL security hazards on our live Tailscale/Funnel gateway.",
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] PRs (zero write tokens on host); Probe: frozen PDF manifest + fail-closed Tailscale policy tests; Activation: env-gated adapter + operator-reviewed tailnet policy.",
      "closure_basis": "2 surgical tasks covering Steering #13 (Tablextract 4920/4941) and #15 (Tailscale hardening 4924-4927)."
    },
    "P11": {
      "project_objective": "Test whether single-forward-pass ridge-regression LoRA (OCD + Attention-Patching) can replace repeated 3-4K-token static orchestrator system prompts at lower serving cost/KV footprint than prefix caching.",
      "implementation_ref": "handoffs/active/colab-training-program.md; MidbrainAI/online-context-distillation (MIT) + llama-server GGUF LoRA",
      "gap": "Static 3-4K-token system/tool prompts consume KV slots across concurrent sessions; OCD + Wave-1 Attention-Patching (4946) + Wave-2 cross-section/uncovered probes (4955) have not been tested on Qwen3-4B-Instruct GGUF LoRA vs prefix caching on MI210/Zen 5.",
      "operational_change": "Run a <=1 G4-h (<=15 CU) Colab pilot producing rank-{64,128,256} GGUF LoRAs with AP & failure probes, then run local MI210/Cool-48T llama-server A/B vs cached prefix with calibration break-even accounting.",
      "benefit_direction": "Tiny <15 CU test that could reclaim >=80% static-prompt KV memory or >=10% serving time at c>=4 if quality holds within 2 pts on uncovered queries.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: S4 Colab (<=1 G4-h, Dec 8 approved) + S3/S1 local A/B; Probe: >=300 held-out queries + break-even curve; Activation: opt-in LoRA only if gates pass.",
      "closure_basis": "1 compressed pilot covering Steering #10/#20 OCD + Wave 1/2 companions (4907-4909, 4946, 4947, 4955)."
    },
    "P12": {
      "project_objective": "Verify Apache-2.0 skill2env-lite offline reproducibility on EPYC Docker and port its model-free Oracle=1/NOP=0 + leakage check before authorizing any RL Colab spend.",
      "implementation_ref": "handoffs/active/colab-training-program.md; NVlabs/Skill2Env (Apache-2.0); orchestrator synthesized eval suite",
      "gap": "Skill2Env did not report GPU-hours and Colab cannot run nested privileged Docker; we need a 0-CU local Harbor Oracle/NOP replay, baseline Qwen4 pass@1, and single-GPU 4B budget sheet first.",
      "operational_change": "Replay 50 stratified skill2env-lite tasks offline on EPYC CPU Docker, port the Oracle=1/NOP=0 + static-leakage check into CI, and hold Colab RL spend in M1 until replay & HARNESS-ADAPTER-LOCAL-PILOT-1 clear.",
      "benefit_direction": "Immediately improves synthesized-eval hygiene at 0 CU and prevents burning Colab CU on broken/unreproducible containers or too-weak 4B base trajectories.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: S3 pure-CPU [non-inference] (0.00 CU Colab); Probe: >=47/50 offline Oracle/NOP parity; Activation: CI gate immediate, RL smoke gated in M1.",
      "closure_basis": "1 zero-CU task covering Steering #18 (4903, 4904) with RL spend safely gated in M1."
    },
    "P13": {
      "project_objective": "Test LastKV 1/L persistent KV compression feasibility on Colab/GGUF vs KVU-20 (despite 404 legacy submodules) and check PixRenderer Apache-2.0 ROCm 6.2 streaming video feasibility on MI210.",
      "implementation_ref": "handoffs/active/{colab-training-program.md,kv-cache-program.md,speech-and-multimodal.md}; Zefan-Cai/LastKV@cbc0bf67; Enderfga/PixRenderer@573aeb68",
      "gap": "LastKV's lastkv_inference/llm submodules are 404 (requiring vendored parent + HF LastKV-LLM-8B-Base recovery) and no GGUF/KVU-20 export contract exists; PixRenderer's torch>=2.6 / SDPA / FP64 rotary / growing RotaryEmbedding.time table are untested on ROCm 6.2 MI210.",
      "operational_change": "Execute a <=4 G4-h (<=50 CU) 3-arm LastKV CPT pilot + 419-tensor GGUF contract AND an isolated ROCm 6.2 preflight + <=30 GPU-min MI210 screen of PixRenderer on 12 held-out clips.",
      "benefit_direction": "Directly benchmarks learned 1/L KV compression against KVU-20 and settles whether PixRenderer is a viable local 720p streaming media tool for UFH on MI210.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Implementation: S4 Colab (<=4 G4-h, Dec 8 approved) + S1 MI210 (<=30 min); Probe: 3-arm CPT + 12-clip screen; Activation: separate operator-reviewed promotion.",
      "closure_basis": "2 bounded screens covering Steering #11/#19 (LastKV 4912-4914, 4939) and #12 (PixRenderer 4916-4919, 4950)."
    },
    "M1": {
      "project_objective": "Hold Colab RL spend at 0 CU until local skill2env-lite Harbor Oracle/NOP replay passes and HARNESS-ADAPTER-LOCAL-PILOT-1 lifts.",
      "implementation_ref": "handoffs/active/colab-training-program.md; NVlabs/Skill2Env (4903, 4904)",
      "gap": "Paper omits GPU-hours and 4B base risks >70% zero-variance groups without prior local baseline verification.",
      "operational_change": "Monitor only; un-hold COLAB-S2E-LITE-4B-LORA-RL-SMOKE-1 only after P12 reproduces >=47/50 tasks and HARNESS-ADAPTER-LOCAL-PILOT-1 clears.",
      "benefit_direction": "Avoids ~99 CU spend until container reproducibility and base-model variance are verified.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Monitor-only; trigger: P12 >=47/50 offline parity + HARNESS-ADAPTER-LOCAL-PILOT-1 lift + operator CU un-hold.",
      "closure_basis": "Closed as durable monitor M1."
    },
    "M2": {
      "project_objective": "Avoid adding filesystem complexity unless AutoPilot repo-copy latency is actually a measured bottleneck.",
      "implementation_ref": "epyc-orchestrator@4c572018b BEP-5 SandboxPatch; ephemeral-ai-lab/layerfs (4945, MIT)",
      "gap": "BEP-5 temporary repo-copy latency on our NVMe RAID0 has not yet been shown to exceed 2 s p50.",
      "operational_change": "Monitor only; benchmark LayerFS host-mode mount/commit/unmount only if BEP-5 SandboxPatch copy p50 exceeds 2 s.",
      "benefit_direction": "Keeps AutoPilot sandbox simple while retaining MIT LayerFS as an instant drop-in if copy cost grows.",
      "owner": "handoffs/active/autopilot-program.md",
      "execution_conditions": "Monitor-only; trigger: measured BEP-5 SandboxPatch copy p50 > 2 s.",
      "closure_basis": "Closed as durable monitor M2."
    },
    "M3": {
      "project_objective": "Defer intrusive FlashAttention recording kernel changes until offline OCD LoRA proves value and documents mutate too fast for offline fit.",
      "implementation_ref": "llama.cpp FA path; MidbrainAI/online-context-distillation (4907, 4946)",
      "gap": "Static orchestrator system prompts mutate rarely enough that offline Colab/CPU ridge fit may suffice.",
      "operational_change": "Monitor only; design/prototype Eq. 1 masked-head recording hook only if P11 passes and document churn outpaces offline fit.",
      "benefit_direction": "Prevents unnecessary FA kernel complexity before offline OCD viability is proven.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Monitor-only; trigger: P11 passes local A/B AND prompt churn requires serving-time ridge updates.",
      "closure_basis": "Closed as durable monitor M3."
    },
    "M4": {
      "project_objective": "Gate downstream video readout fine-tuning, 4K refinement, and 3D NVS checkpoints strictly on passing base screens.",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md; Enderfga/PixRenderer (4916, 4918); ZefanCai/lastkv (4939)",
      "gap": "Downstream readout tuning / 4K refiner / NVS checks have zero value unless base MI210 PixRenderer and LastKV language screens pass.",
      "operational_change": "Monitor only; trigger PixRenderer readout/4K or LastKV NVS follow-ons only after P13 passes base feasibility with explicit user demand.",
      "benefit_direction": "Preserves Colab CU and MI210 hours until base feasibility gates clear.",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Monitor-only; trigger: P13 base feasibility pass + measured temporal seams or explicit 4K/NVS demand.",
      "closure_basis": "Closed as durable monitor M4."
    },
    "M5": {
      "project_objective": "Track Tundra v0.1.0 release SHA256SUMS discrepancies, Tundra Q4_0 sel4 DFlash-2 tap insights, and ESPA installer bucket provenance without duplicating COLAB-DS41F-1214-DFLASH2-DRAFTER-1.",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; Tundra v0.1.0 (4890, 4891, 4938); DAGroup-PKU/espa (4888, 4937)",
      "gap": "Tundra rendered release body vs API asset digests need reconciliation before any binary execution, and dense DFLASH drafter work is already tracked in COLAB-DS41F-1214-DFLASH2-DRAFTER-1.",
      "operational_change": "Monitor only; reconcile SHA256SUMS/bucket manifests before any prebuilt binary run and cross-feed Q4_0 sel4 selector notes into existing DS41F drafter lane.",
      "benefit_direction": "Avoids duplicate drafter boxes and guarantees binary custody integrity.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Monitor-only; trigger: before executing any prebuilt Tundra/ESPA asset or when revising DS41F DFlash-2 drafter taps.",
      "closure_basis": "Closed as durable monitor M5."
    },
    "K1": {
      "project_objective": "Preserve verifiable empirical swarm failure rates and transparent custody notes for challenge-blocked/JS-SPA/404 companion URLs.",
      "implementation_ref": "intake-4897, 4899, 4906, 4910, 4915; Zefan-Cai/{lastkv_inference,llm} 404; billxbf/Linex 404",
      "gap": "No active checkbox needed; records Paradigm 0-breakthrough/$20-cliff, DAIR <9% peer-verification/77%-competing-versions baselines, OpenReview HkC21QUD8D anti-bot block (4915, not bypassed), harness.lmms-lab.com 1,128B JS-SPA shell (4906), and HTTP 404 submodule verification.",
      "operational_change": "Knowledge-only archival note preventing silent gaps or repeated fetches of 404/challenge-blocked companions.",
      "benefit_direction": "Maintains airtight provenance and informs future swarm & KV evaluations.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Knowledge-only; no active checkbox.",
      "closure_basis": "Closed as knowledge-only K1."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-4887",
      "implementation_ref": "epyc-inference-research@b21779911 scripts/benchmark/{moe_cache_keep_eldr.py,ds41f_prefetch_bypass_replay.py,ds41_cafe7_hybrid_parity_contract.py,ds41f_pinned_expert_ab.py}, scripts/analysis/moe_cache_strata_heat_replay.py",
      "mechanism": "ESPA/LUMI + Tundra Tiered HBM Replay, HIP Graph Boundary Splits & Event-Fenced KV Overlap",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "[non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/deepseek-v41-flash-evaluation.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-4931",
      "implementation_ref": "epyc-inference-research@b21779911 scripts/benchmark/{moe_cache_keep_eldr.py,ds41f_prefetch_bypass_replay.py,ds41_cafe7_hybrid_parity_contract.py,ds41f_pinned_expert_ab.py}, scripts/analysis/moe_cache_strata_heat_replay.py",
      "mechanism": "ESPA/LUMI + Tundra Tiered HBM Replay, HIP Graph Boundary Splits & Event-Fenced KV Overlap",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-4894",
      "implementation_ref": "llama.cpp commit fa786e7e9 (#33975, MIT); experimental v14.1 ggml-cuda/HIP backend",
      "mechanism": "llama.cpp --act-type bf16 Native gfx90a MFMA Eligibility & KLD-Gated Qwen4 Prefill A/B",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-4892",
      "implementation_ref": "handoffs/active/{kernel-champion-and-promotion.md,kv-cache-program.md}; epyc-orchestrator@4c572018b src/proactive_delegation/prefix_grouping.py:122",
      "mechanism": "Clean-Room Multi-Slot MoE Expert Grouping & Paged KV Tail-CoW Freshness (MITNC-1.0 Firewall)",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-04"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-4893",
      "implementation_ref": "handoffs/active/{kernel-champion-and-promotion.md,kv-cache-program.md}; epyc-orchestrator@4c572018b src/proactive_delegation/prefix_grouping.py:122",
      "mechanism": "Clean-Room Multi-Slot MoE Expert Grouping & Paged KV Tail-CoW Freshness (MITNC-1.0 Firewall)",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-05"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-4895",
      "implementation_ref": "handoffs/active/cpu-decode-roofline-program.md; standalone GGML CPU kernel harness (zero hipcc touch)",
      "mechanism": "FTLC C23/C++23 AVX-512 Compatibility, JSON Diagnostics & Cool-48T Edit-Loop Probe",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-06"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-4897",
      "implementation_ref": "epyc-orchestrator@4c572018b src/proactive_delegation/, scripts/autopilot/, eval-tower specs",
      "mechanism": "Swarm Lock-In Audit, DAIR DOV Delegation Rules & Restarted-Single-Agent Controls",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-07"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-4902",
      "implementation_ref": "epyc-orchestrator@4c572018b scripts/autopilot/{state_store.py:152,harness_layers.py:307,rejected_mutation_ledger.py:256}, src/features.py:463",
      "mechanism": "AutoPilot Durable Session Identity, Typed Retries & RHE Behavioral Rubric/Trigger Hardening",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-08"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-4911",
      "implementation_ref": "epyc-orchestrator@4c572018b scripts/autopilot/{state_store.py:152,harness_layers.py:307,rejected_mutation_ledger.py:256}, src/features.py:463",
      "mechanism": "AutoPilot Durable Session Identity, Typed Retries & RHE Behavioral Rubric/Trigger Hardening",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "[non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-09"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/autopilot-program.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-4900",
      "implementation_ref": "epyc-orchestrator@4c572018b src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}, src/backends/llama_server.py:231 (_cache_prompt)",
      "mechanism": "Prefix-Preserving Context Lockfile, ESPA LSC Hysteretic Compaction & Archive-Backed 70/30 Ledger",
      "consumer": "handoffs/active/context-and-token-economy.md",
      "application": "[non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-10"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/context-and-token-economy.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-4905",
      "implementation_ref": "epyc-orchestrator@4c572018b src/cua/linux_sandbox_harness.py:21,39,126; epyc-root@0cca1f7dd dashboard/server.py",
      "mechanism": "UFH CUA Bounded Events / Reactive Guards (Clean-Room Plan Traces) & :8100 Crew Kanban Board",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-11"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-4930",
      "implementation_ref": "epyc-orchestrator@4c572018b src/cua/linux_sandbox_harness.py:21,39,126; epyc-root@0cca1f7dd dashboard/server.py",
      "mechanism": "UFH CUA Bounded Events / Reactive Guards (Clean-Room Plan Traces) & :8100 Crew Kanban Board",
      "consumer": "handoffs/active/user-facing-harness-index.md",
      "application": "[non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-12"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/user-facing-harness-index.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-4928",
      "implementation_ref": "epyc-orchestrator@4c572018b src/trace/{store.py:416,review_ledger.py:985}; epyc-inference-research@b21779911 data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json",
      "mechanism": "Memory As-Of Validity Intervals, Offline Consolidation A/B & LongMemEval/HaluMem Adapters",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-13"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-4920",
      "implementation_ref": "epyc-orchestrator@4c572018b src/services/pdf_router.py:234, src/api/routes/passthrough.py:209, src/api/dashboard_cors.py:80",
      "mechanism": "Tablextract CPU PDF Table Adapter & Tailscale Grants/Funnel Hardening + GitOps Policy Tests",
      "consumer": "handoffs/active/knowledge-pipelines.md",
      "application": "[non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-14"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/knowledge-pipelines.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-4924",
      "implementation_ref": "epyc-orchestrator@4c572018b src/services/pdf_router.py:234, src/api/routes/passthrough.py:209, src/api/dashboard_cors.py:80",
      "mechanism": "Tablextract CPU PDF Table Adapter & Tailscale Grants/Funnel Hardening + GitOps Policy Tests",
      "consumer": "handoffs/active/stack-lifecycle-program.md",
      "application": "[non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-15"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/stack-lifecycle-program.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-4907",
      "implementation_ref": "handoffs/active/colab-training-program.md; MidbrainAI/online-context-distillation (MIT) + llama-server GGUF LoRA",
      "mechanism": "Colab <=1 G4-h Online Context Distillation + Attention-Patching LoRA Pilot & Local GGUF A/B",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-16"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-4903",
      "implementation_ref": "handoffs/active/colab-training-program.md; NVlabs/Skill2Env (Apache-2.0); orchestrator synthesized eval suite",
      "mechanism": "Skill2Env-Lite Zero-CU Local Harbor Oracle/NOP Replay & Model-Free Eval Acceptance Gate",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts)",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-17"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-4912",
      "implementation_ref": "handoffs/active/{colab-training-program.md,kv-cache-program.md,speech-and-multimodal.md}; Zefan-Cai/LastKV@cbc0bf67; Enderfga/PixRenderer@573aeb68",
      "mechanism": "LastKV <=4 G4-h Colab CPT + GGUF Contract & PixRenderer ROCm 6.2 MI210 Preflight Screen",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20`",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-18"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-4916",
      "implementation_ref": "handoffs/active/{colab-training-program.md,kv-cache-program.md,speech-and-multimodal.md}; Zefan-Cai/LastKV@cbc0bf67; Enderfga/PixRenderer@573aeb68",
      "mechanism": "LastKV <=4 G4-h Colab CPT + GGUF Contract & PixRenderer ROCm 6.2 MI210 Preflight Screen",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration",
      "disposition": "actionable",
      "ledger_ids": [
        "RI-261228-19"
      ],
      "basis": "Grounded against live origin/main (epyc-root@0cca1f7dd, epyc-orchestrator@4c572018b, epyc-inference-research@b21779911) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-4903",
      "implementation_ref": "handoffs/active/colab-training-program.md; NVlabs/Skill2Env (4903, 4904)",
      "mechanism": "Monitor Skill2Env 4B LoRA FlashREINFORCE Colab RL smoke (<=8 G4-h) pending P12 local replay & HARNESS-ADAPTER-LOCAL-PILO",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "M1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-20"
      ],
      "basis": "Held at 0 CU in M1 until local Harbor Oracle/NOP replay passes >=47/50 and local adapter pilot clears."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-4945",
      "implementation_ref": "epyc-orchestrator@4c572018b BEP-5 SandboxPatch; ephemeral-ai-lab/layerfs (4945, MIT)",
      "mechanism": "Monitor MIT LayerFS CoW agent workspace mount/commit probe pending measured BEP-5 SandboxPatch copy p50 > 2 s.",
      "consumer": "handoffs/active/autopilot-program.md",
      "application": "M2",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-21"
      ],
      "basis": "Monitored in M2; avoid filesystem complexity unless local NVMe copy cost exceeds 2 s p50."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "intake-4907",
      "implementation_ref": "llama.cpp FA path; MidbrainAI/online-context-distillation (4907, 4946)",
      "mechanism": "Monitor online FlashAttention masked-head OCD activation recording hook in llama.cpp pending P11 offline pilot & prompt ",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "M3",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-22"
      ],
      "basis": "Monitored in M3; defer intrusive FA kernel changes unless offline LoRA fit cannot keep up with prompt churn."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-4916",
      "implementation_ref": "handoffs/active/speech-and-multimodal.md; Enderfga/PixRenderer (4916, 4918); ZefanCai/lastkv (4939)",
      "mechanism": "Monitor PixRenderer readout fine-tuning, 4K FlashVSR refiner, and LastKV NVS checkpoints pending P13 base feasibility.",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "M4",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-23"
      ],
      "basis": "Monitored in M4; preserve GPU/Colab budget until base 720p MI210 & language screens pass."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-4891",
      "implementation_ref": "handoffs/active/deepseek-v41-flash-evaluation.md; Tundra v0.1.0 (4890, 4891, 4938); DAGroup-PKU/espa (4888, 4937)",
      "mechanism": "Monitor Tundra v0.1.0 release SHA256SUMS reconciliation, DFlash-2 tap cross-feed, and ESPA bucket provenance.",
      "consumer": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "application": "M5",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-24"
      ],
      "basis": "Monitored in M5; avoids duplicating COLAB-DS41F-1214-DFLASH2-DRAFTER-1 while protecting binary custody."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-4915",
      "implementation_ref": "intake-4897, 4899, 4906, 4910, 4915; Zefan-Cai/{lastkv_inference,llm} 404; billxbf/Linex 404",
      "mechanism": "Record empirical swarm failure baselines, OpenReview HkC21QUD8D challenge block (4915), harness.lmms-lab.com SPA shell (",
      "consumer": "handoffs/active/harness-program.md",
      "application": "K1",
      "disposition": "context-only",
      "ledger_ids": [
        "RI-261228-25"
      ],
      "basis": "Knowledge-only custody receipt K1 preserving anti-bot compliance and 404 verification."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-4892",
      "implementation_ref": "epyc-root@0cca1f7dd & epyc-orchestrator@4c572018b",
      "mechanism": "Decline direct code, kernel, assembly, or Lisp library reuse from MITNC-1.0 alesha-pro/llm.asm (4892/4893) and AGPL-3.0 ",
      "consumer": "handoffs/active/harness-program.md",
      "application": "decline: incompatible non-claude license firewall and viral copyleft terms; clean-room principles isolated in p3 and p8",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261228-26"
      ],
      "basis": "Explicit license-firewall decline D1; zero code import or derivative reuse."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "intake-4887",
      "implementation_ref": "epyc-root@0cca1f7dd & epyc-orchestrator@4c572018b",
      "mechanism": "Decline SSD L3 expert paging (ESPA/Tundra), CUDA SM120/Metal/iPhone binaries, and abliterated/refusal-direction HF weigh",
      "consumer": "handoffs/active/harness-program.md",
      "application": "decline: all 765.6 GiB DS41F experts fit in host 1.13 TB DDR5 RAM (zero SSD tier needed), gfx90a lacks SM120/Metal/FP8, and refusal weights are out of scope",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261228-27"
      ],
      "basis": "Explicit hardware/architecture & scope decline D2."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-4895",
      "implementation_ref": "epyc-root@0cca1f7dd & epyc-orchestrator@4c572018b",
      "mechanism": "Decline FTLC as a hipcc/ROCm GPU compiler replacement and decline 96-thread CPU FTLC benchmark runs.",
      "consumer": "handoffs/active/harness-program.md",
      "application": "decline: FTLC targets CPU C23/C++23 only (no HIP/ROCm device lowering) and host policy strictly enforces Cool-48T Nodes 2+3 (zero 96T)",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261228-28"
      ],
      "basis": "Explicit toolchain capability & thermal policy decline D3."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-4897",
      "implementation_ref": "epyc-root@0cca1f7dd & epyc-orchestrator@4c572018b",
      "mechanism": "Decline unbounded communicating agent swarms without blind independent verification and decline CUA run_shell/shortcut s",
      "consumer": "handoffs/active/harness-program.md",
      "application": "decline: Paradigm/DAIR measured 27.8% handoff poisoning, <9% peer verification, and 16x cost inflation vs relays/restarts; linux_sandbox_harness enforces fail-closed FORBIDDEN_TOOL_NAMES",
      "disposition": "declined",
      "ledger_ids": [
        "RI-261228-29"
      ],
      "basis": "Explicit empirical regression & security-boundary decline D4."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "RI-261228-01",
      "source": "intake-4887",
      "action": "[non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth",
      "terminal_mapping": "P1 / DS41F-LUMI-TUNDRA-HBM-REPLAY-1"
    },
    {
      "ledger_id": "RI-261228-02",
      "source": "intake-4931",
      "action": "[inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`)",
      "terminal_mapping": "P1 / V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1"
    },
    {
      "ledger_id": "RI-261228-03",
      "source": "intake-4894",
      "action": "[inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`)",
      "terminal_mapping": "P2 / V141-BF16-ACT-QWEN4-GFX90A-AB-1"
    },
    {
      "ledger_id": "RI-261228-04",
      "source": "intake-4892",
      "action": "[inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback",
      "terminal_mapping": "P3 / V141-MOE-EXPERT-GROUPING-CLEANROOM-1"
    },
    {
      "ledger_id": "RI-261228-05",
      "source": "intake-4893",
      "action": "[non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore",
      "terminal_mapping": "P3 / KVU20-PAGED-TAIL-COW-FRESHNESS-1"
    },
    {
      "ledger_id": "RI-261228-06",
      "source": "intake-4895",
      "action": "[non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T)",
      "terminal_mapping": "P4 / FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1"
    },
    {
      "ledger_id": "RI-261228-07",
      "source": "intake-4897",
      "action": "[non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals",
      "terminal_mapping": "P5 / SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1"
    },
    {
      "ledger_id": "RI-261228-08",
      "source": "intake-4902",
      "action": "[non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery",
      "terminal_mapping": "P6 / AP-DURABLE-SESSION-AND-TYPED-RETRY-1"
    },
    {
      "ledger_id": "RI-261228-09",
      "source": "intake-4911",
      "action": "[non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules",
      "terminal_mapping": "P6 / AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1"
    },
    {
      "ledger_id": "RI-261228-10",
      "source": "intake-4900",
      "action": "[non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes",
      "terminal_mapping": "P7 / CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1"
    },
    {
      "ledger_id": "RI-261228-11",
      "source": "intake-4905",
      "action": "[non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation",
      "terminal_mapping": "P8 / UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1"
    },
    {
      "ledger_id": "RI-261228-12",
      "source": "intake-4930",
      "action": "[non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart",
      "terminal_mapping": "P8 / DASH-SOFTWARE-FACTORY-CREW-KANBAN-1"
    },
    {
      "ledger_id": "RI-261228-13",
      "source": "intake-4928",
      "action": "[non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local)",
      "terminal_mapping": "P9 / MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1"
    },
    {
      "ledger_id": "RI-261228-14",
      "source": "intake-4920",
      "action": "[non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores",
      "terminal_mapping": "P10 / PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1"
    },
    {
      "ledger_id": "RI-261228-15",
      "source": "intake-4924",
      "action": "[non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host)",
      "terminal_mapping": "P10 / TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1"
    },
    {
      "ledger_id": "RI-261228-16",
      "source": "intake-4907",
      "action": "[inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting",
      "terminal_mapping": "P11 / COLAB-OCD-AND-AP-LORA-PILOT-1"
    },
    {
      "ledger_id": "RI-261228-17",
      "source": "intake-4903",
      "action": "[non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts)",
      "terminal_mapping": "P12 / S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1"
    },
    {
      "ledger_id": "RI-261228-18",
      "source": "intake-4912",
      "action": "[inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20`",
      "terminal_mapping": "P13 / COLAB-LASTKV-CPT-AND-GGUF-PILOT-1"
    },
    {
      "ledger_id": "RI-261228-19",
      "source": "intake-4916",
      "action": "[inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration",
      "terminal_mapping": "P13 / PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1"
    },
    {
      "ledger_id": "RI-261228-20",
      "source": "intake-4903",
      "action": "Monitor Skill2Env 4B LoRA FlashREINFORCE Colab RL smoke (<=8 G4-h) pending P12 local replay & HARNESS-ADAPTER-LOCAL-PILOT-1.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "RI-261228-21",
      "source": "intake-4945",
      "action": "Monitor MIT LayerFS CoW agent workspace mount/commit probe pending measured BEP-5 SandboxPatch copy p50 > 2 s.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "RI-261228-22",
      "source": "intake-4907",
      "action": "Monitor online FlashAttention masked-head OCD activation recording hook in llama.cpp pending P11 offline pilot & prompt churn.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "RI-261228-23",
      "source": "intake-4916",
      "action": "Monitor PixRenderer readout fine-tuning, 4K FlashVSR refiner, and LastKV NVS checkpoints pending P13 base feasibility.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "RI-261228-24",
      "source": "intake-4891",
      "action": "Monitor Tundra v0.1.0 release SHA256SUMS reconciliation, DFlash-2 tap cross-feed, and ESPA bucket provenance.",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "RI-261228-25",
      "source": "intake-4915",
      "action": "Record empirical swarm failure baselines, OpenReview HkC21QUD8D challenge block (4915), harness.lmms-lab.com SPA shell (4906), and 404 submodule receipts.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "RI-261228-26",
      "source": "intake-4892",
      "action": "Decline direct code, kernel, assembly, or Lisp library reuse from MITNC-1.0 alesha-pro/llm.asm (4892/4893) and AGPL-3.0 LispMachineLab/lispm* (4921-4923, 4949).",
      "terminal_mapping": "decline: incompatible non-claude license firewall and viral copyleft terms; clean-room principles isolated in p3 and p8"
    },
    {
      "ledger_id": "RI-261228-27",
      "source": "intake-4887",
      "action": "Decline SSD L3 expert paging (ESPA/Tundra), CUDA SM120/Metal/iPhone binaries, and abliterated/refusal-direction HF weight mirrors.",
      "terminal_mapping": "decline: all 765.6 GiB DS41F experts fit in host 1.13 TB DDR5 RAM (zero SSD tier needed), gfx90a lacks SM120/Metal/FP8, and refusal weights are out of scope"
    },
    {
      "ledger_id": "RI-261228-28",
      "source": "intake-4895",
      "action": "Decline FTLC as a hipcc/ROCm GPU compiler replacement and decline 96-thread CPU FTLC benchmark runs.",
      "terminal_mapping": "decline: FTLC targets CPU C23/C++23 only (no HIP/ROCm device lowering) and host policy strictly enforces Cool-48T Nodes 2+3 (zero 96T)"
    },
    {
      "ledger_id": "RI-261228-29",
      "source": "intake-4897",
      "action": "Decline unbounded communicating agent swarms without blind independent verification and decline CUA run_shell/shortcut sandbox bypasses.",
      "terminal_mapping": "decline: Paradigm/DAIR measured 27.8% handoff poisoning, <9% peer verification, and 16x cost inflation vs relays/restarts; linux_sandbox_harness enforces fail-closed FORBIDDEN_TOOL_NAMES"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed 3 Stage-2 sweeps to clean saturation (Wave 0: 42 sources across 16 workers, Wave 1: 24 sources across 8 workers, Wave 2: 6 sources across 2 workers -> 0 Wave-3 expands = 72 deep-dived sources + 2 unfetched companions 4906/4915 = 74 total; audit_stage2_quality PASS exit 0, 0 findings, 0 waivers; SC76 497/497 exit 0, 0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. ESPA / LUMI (arXiv:2612.29160 + DAGroup-PKU/ESPA + project page): host-RAM L2 -> GPU L1 expert overlap, pipelined expert-wave prefill, splitting HIP graphs at data-movement boundaries with fixed ID/slot buffers, dense-weight residency, and ESPA Log-Structured Context (LSC); DS41F experts fit in 1.13 TB DDR5 so no SSD tier needed.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Expanded docs/tiered-moe.md (4931) & HF ESPA collection (4937) in Wave 1. MoE cache/graph principles adopted in P1 (DS41F-LUMI-TUNDRA-HBM-REPLAY-1 + V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1), LSC hysteretic compaction adopted in P7, SSD L3 paging & SM120/Metal binaries declined in D2, and bucket provenance monitored in M5."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. alesha-pro/Tundra v0.1.0 (MIT): 3-tier MoE offload, expert hot-cache admission & async prefetch scheduling, TP/EP over PCIe, prefix-caching defaults, DFlash-2 draft settings, and AVX2 CPU expert lane vs Zen 5 AVX-512.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Verified standard MIT license; expanded DISJOINT_EXPERT_CACHE.md, KV_PREFETCH.md, BENCHMARKS.md, vram_hot_cache.cu, tiered_expert_store.cpp, ep_dispatch.cu (4932-4936, 4938). Second-chance ring + dual-GPU disjoint ownership + reader/ready HIP event fencing adopted in P1, prefix invalidation tests in P7, release checksum reconciliation & DFlash-2 transfer monitored in M5, refusal-direction mirrors declined in D2."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. llm.asm #651 IQ4_XS expert grouping across 3-16 live decode rows and #652 per-request paged KV tables + tail CoW (MITNC-1.0).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "100% Codex-isolated during intake; MITNC-1.0 code/kernel reuse strictly declined in D1. Clean-room principles adopted in P3 (V141-MOE-EXPERT-GROUPING-CLEANROOM-1 + KVU20-PAGED-TAIL-COW-FRESHNESS-1)."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. llama.cpp --act-type bf16 #33975 (commit fa786e7e9): experimental BF16 activations for llama/qwen35/qwen35moe/qwen4exp with F32 GDN/QSA/PLE safety islands — Qwen4 prefill A/B on MI210 gated by KLD.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Anchored full 66KB commit diff (4894); adopted in P2 (V141-BF16-ACT-QWEN4-GFX90A-AB-1) with explicit HIP graph eligibility check (zero silent F32 fallback) and FP64 full-vocab KLD gate."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. FTLC (rysana-os/ftlc + rysana.com/ftlc): C23/C++23 whole-program compiler for AutoKernel / coding-agent compile-test latency on EPYC vs GCC/Clang and AVX-512 codegen on llama.cpp CPU kernels (not hipcc).",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Verified MIT+runtime exception; expanded ftlc/agents (4942) & docs/diagnostics.md (4957). Adopted in P4 (FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1) with Cool-48T compliance; hipcc replacement & 96T execution declined in D3."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. Paradigm Swarm Scaling Laws + NanoClimb + Paradigm 3 counterpoint: artifact-only relays with clean-context resets, handoff poisoning 27.8%->0.0%, restarted single agent beating teams.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Expanded raising-the-roof (4943) & test-time-communication (4952). Adopted in P5 (SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1) + baseline receipt K1; unbounded communicating swarms without verification declined in D4."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. Proactive Context Engineering + Concord: context lockfile preserving KV prefix reuse (9/9 replay, 54/54 corrections, lookups 51->21, -12% to -58% cost).",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Expanded dsh-reference-anything (4944) & layerfs (4945). Lockfile/revision cursor & compaction-boundary reconciliation adopted in P7 (CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1); LayerFS CoW workspace monitored in M2."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. agentic_factory (Unlicense): Temporal durable jobs, session created once before first try, compact_at_tokens 150k, typed failures with retry rules -> AutoPilot durability & stall detection.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Adopted in P6 (AP-DURABLE-SESSION-AND-TYPED-RETRY-1) targeting epyc-orchestrator@4c572018b scripts/autopilot/state_store.py with crash-injection & stall discrimination tests."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. [INLINE-1] MiniMax Bunny compaction: 60% async compaction + permanent raw archive search (0.65 vs 0.47 without search) + 70/30 rules/open-questions ledger; compare with ESPA LSC.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Adopted alongside ESPA LSC & Proactive Context Engineering in P7 (CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1) under External Content Quarantine."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. DAIR.AI weekly cluster: The Harness (OSWorld 59.4%), Online Context Distillation (vLLM/CUDA + serving adapter), Decentralized Agent Swarms (<9% peer verification, 77% competing versions), RHE (behavioral rubric harness evolution).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Expanded the-harness (4940), OCD companions (4946/4947/4955), and RHE foundations (4948/4956). Routed cleanly across P5 (DAIR DOV + blind verifier), P6 (AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1), P8 (UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1), and P11 (COLAB-OCD-AND-AP-LORA-PILOT-1). Note harness.lmms-lab.com (4906) is a 1,128B JS SPA shell logged in K1."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. LastKV (MIT): persistent KV -> 1/L, shared last-layer KV layout, per-head boundary gates, vLLM -> llama.cpp KV storage mapping vs KVU-20 (OpenReview returned challenge).",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "OpenReview HkC21QUD8D (4915) NOT bypassed per anti-bot policy (logged in K1); Wave-1 confirmed legacy GitHub submodules lastkv_inference & llm are HTTP 404 while vendored parent Zefan-Cai/LastKV@cbc0bf67 + HF ZefanCai/lastkv (4939) carry full code/checkpoints. Adopted in P13 (COLAB-LASTKV-CPT-AND-GGUF-PILOT-1); NVS follow-on monitored in M4."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. PixRenderer (arXiv:2612.41443, Apache-2.0): peak VRAM 39.27->21.34 GiB, 5.83 FPS, check PyTorch ROCm 6.2 compatibility of attention & 2D-conv streaming decoder on MI210 for UFH media arsenal.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Expanded docs/streaming.md (4950), confirming PyTorch SDPA head_dim=128, BF16 weights, FP32 readout, FP64 complex rotary, and growing RotaryEmbedding.time table. Adopted in P13 (PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1, <=30 GPU min); readout training & 4K refiner monitored in M4."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. Tablextract (MIT): 0.709 F1 on 195 PDF tables vs Haiku 5.5 0.689, 0.04 s/page -> CPU-only first-pass table extraction for document ingestion.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Expanded context-dot-dev/tablextract (4941, MIT), verifying @context-dot-dev/tablextract json CLI & pdfjs-dist@5.4.296. Adopted in P10 (PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1) in src/services/pdf_router.py keeping scanned pages on LightOnOCR."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. Algebraic Agent / lispm-kernel (AGPL-3.0): typed Plan IR, effect rows, :staged patch mode — verify the feature exists in public repos before relying on it.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Wave-1 audit of lispm-agent@91962c56 (4949) & lispm-kernel@6ea1c3cc (4921) VERIFIED run_plan, static effect rows, and :staged mode exist! AGPL-3.0 code import strictly declined in D1; clean-room staged-proposal/effect-scope trace checks folded into P8."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. Tailscale hardening docs: default allow-all tailnet policy, additive Grants+ACLs hazard, subnet routers -> EPYC/MI210 host & Dec 27 UFH Android Tailscale Funnel gateway.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Adopted in P10 (TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1) auditing Grants+ACL union, subnet CIDR/SNAT isolation, Android Funnel loopback boundary (passthrough.py:209, dashboard_cors.py:80), and committed HuJSON policy tests + read-only drift hash."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. Memory in the Age of AI Agents (arXiv:2512.13564): forms/functions/dynamics taxonomy -> orchestrator memory lane reference.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Expanded MemoryAgentBench (4951), HaluMem (4953/4959), and LongMemEval/V2 (4954/4958/4960). Adopted in P9 (MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1) adding supersedes [valid_from, valid_to] filtering, offline consolidation A/B, Pack 2 v3 parity, and LongMemEval/HaluMem adapters."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. [INLINE-2] Software-factory Kanban (OpenBot): Todo/Working/Ready/Shipped board with 16-agent crew grid and bulk approve -> handoff-backlog dashboard format.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Adopted in P8 (DASH-SOFTWARE-FACTORY-CREW-KANBAN-1) adding a read-only Crew/Working/Ready/Shipped Kanban view to :8100 (epyc-root/dashboard/server.py) wired to existing /api/bus, /api/queue, /api/handoff_board, and /api/handoff_timeline with zero mutating routes."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. Skill2Env (arXiv:2612.31936 + NVlabs/Skill2Env, Apache-2.0): 7,496 tasks / 1,508 lite, 150 RL steps Qwen3.8-27B — candidate Colab post-training dataset; check single-GPU fit & budget before spending CU.",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Zero-CU local Harbor replay & Oracle=1/NOP=0 gate adopted in P12 (S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1); 4B LoRA FlashREINFORCE Colab smoke (<=8 G4-h / ~99 CU) held in M1 at 0 CU until local replay & HARNESS-ADAPTER-LOCAL-PILOT-1 clear."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. LastKV Colab adaptation pilot (~2-4 G4-h estimate): approved on Colab per Dec 8 decision; validate KV size and KLD locally.",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Adopted in P13 (COLAB-LASTKV-CPT-AND-GGUF-PILOT-1, <=4 G4-h / <=50 CU cap) using vendored Zefan-Cai/LastKV@cbc0bf67 + HF LastKV-LLM-8B-Base."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "20. Online Context Distillation Colab pilot (<1 G4-h estimate): ridge-regression LoRA fit during serving; approved on Colab per Dec 8 decision; check llama.cpp LoRA locally.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Adopted in P11 (COLAB-OCD-AND-AP-LORA-PILOT-1, <=1 G4-h / <=15 CU cap) combining MIT rerun.py + Wave-1 Attention-Patching paired arm (4946) + Wave-2 failure probes (4955) + local MI210/Zen 5 GGUF LoRA vs prefix cache A/B; online FA record hook monitored in M3."
    }
  ],
  "outcome_reviews": {
    "RI-261228-01": {
      "required_outcome": "Frozen DS41F-1214 causal replay sweeping ESPA/Tundra HBM slot + disjoint dual-MI210 policies against equal-budget static-hot/CPU-cold baseline.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox DS41F-LUMI-TUNDRA-HBM-REPLAY-1 in handoffs/active/deepseek-v41-flash-evaluation.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-LUMI-TUNDRA-HBM-REPLAY-1",
          "task_text": "- [ ] **DS41F-LUMI-TUNDRA-HBM-REPLAY-1** [non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth — done when: frozen train/held-out trace replay reports demand misses, promotion bytes, owner duplication, and modeled critical path against static-hot/CPU-cold and `18.53 t/s` live baseline, advancing a dynamic policy only if held-out transfer bytes fall `>=10%` and modeled critical path improves `>=5%` with zero lifetime/duplication faults.",
          "acceptance": "Frozen DS41F-1214 causal replay sweeping ESPA/Tundra HBM slot + disjoint dual-MI210 policies against equal-budget static-hot/CPU-cold baseline."
        }
      ]
    },
    "RI-261228-02": {
      "required_outcome": "Bit-exact experimental HIP graph boundary split + event-fenced KV/expert overlap + Zen 5 H2D contention receipt on 2x MI210 + Cool-48T.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1",
          "task_text": "- [ ] **V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1** [inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`) — done when: route-pinned outputs are bit-exact across cancel/replay/relayout, H2D contention is quantified, and `<=2` ABBA blocks clear `>=5%` decode gain (or `>=3%` 32K/64K prefill gain for KV overlap) with paired 95% CI > 0 and A/A error `<=2%`, or stop cleanly.",
          "acceptance": "Bit-exact experimental HIP graph boundary split + event-fenced KV/expert overlap + Zen 5 H2D contention receipt on 2x MI210 + Cool-48T."
        }
      ]
    },
    "RI-261228-03": {
      "required_outcome": "Native gfx90a BF16 activation eligibility audit plus KLD-gated (`mean<=0.005`) Qwen4 prefill/decode ABBA on MI210.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-BF16-ACT-QWEN4-GFX90A-AB-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-BF16-ACT-QWEN4-GFX90A-AB-1",
          "task_text": "- [ ] **V141-BF16-ACT-QWEN4-GFX90A-AB-1** [inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`) — done when: resolver logs confirm native `gfx90a` BF16 graph execution, full-vocab FP64 `D_KL(p_F32||p_BF16)` stays `mean <= 0.005` / `p95 <= 0.02` / `max <= 0.10` nats with zero nonfinite outputs, and cold prefill improves `>=5%` (paired 95% CI > 0, decode regression `<=2%`) or stops cleanly on fallback/KLD breach.",
          "acceptance": "Native gfx90a BF16 activation eligibility audit plus KLD-gated (`mean<=0.005`) Qwen4 prefill/decode ABBA on MI210."
        }
      ]
    },
    "RI-261228-04": {
      "required_outcome": "Clean-room multi-slot expert-route grouping across HIP `gfx90a` and Cool-48T Zen 5 preserving `MOE-TOPR`/`TPOOL` semantics.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox V141-MOE-EXPERT-GROUPING-CLEANROOM-1 in handoffs/active/kernel-champion-and-promotion.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "V141-MOE-EXPERT-GROUPING-CLEANROOM-1",
          "task_text": "- [ ] **V141-MOE-EXPERT-GROUPING-CLEANROOM-1** [inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback — done when: route-identity/inverse-map/numerical checks pass across `B=1,2,3,4,8,16` with greedy parity, and `<=3` ABBA blocks at context `0/4096` clear `>=3%` aggregate decode gain (95% CI > 0, per-slot p99 regression `<=1%`) or retain default-OFF cleanly.",
          "acceptance": "Clean-room multi-slot expert-route grouping across HIP `gfx90a` and Cool-48T Zen 5 preserving `MOE-TOPR`/`TPOOL` semantics."
        }
      ]
    },
    "RI-261228-05": {
      "required_outcome": "Clean-room page-table generation freshness, tail-CoW isolation, and `PrefixGroupedStepExecutor` sibling fan-out replay tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox KVU20-PAGED-TAIL-COW-FRESHNESS-1 in handoffs/active/kv-cache-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KVU20-PAGED-TAIL-COW-FRESHNESS-1",
          "task_text": "- [ ] **KVU20-PAGED-TAIL-COW-FRESHNESS-1** [non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore — done when: deterministic unit/replay suite proves zero cross-slot mutation, zero stale table generation use, zero GDN partial-restore leak, and `ruff` is clean.",
          "acceptance": "Clean-room page-table generation freshness, tail-CoW isolation, and `PrefixGroupedStepExecutor` sibling fan-out replay tests."
        }
      ]
    },
    "RI-261228-06": {
      "required_outcome": "Isolated FTLC AVX-512 correctness, JSON diagnostic parser contract, and Cool-48T edit-test loop benchmark vs GCC/Clang.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1 in handoffs/active/cpu-decode-roofline-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1",
          "task_text": "- [ ] **FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1** [non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T) — done when: compatibility, disassembly, and JSON diagnostic matrices are recorded, and FTLC either passes exact correctness with `>=20%` faster edit-test loop (`<=5%` runtime regression) or stops cleanly on first semantic/ISA failure.",
          "acceptance": "Isolated FTLC AVX-512 correctness, JSON diagnostic parser contract, and Cool-48T edit-test loop benchmark vs GCC/Clang."
        }
      ]
    },
    "RI-261228-07": {
      "required_outcome": "Offline swarm lock-in audit + default-OFF DAIR DOV/blind-verifier rules + restarted-single-agent & `best@k`-solo weighted-token eval controls.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1",
          "task_text": "- [ ] **SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1** [non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals — done when: offline lock-in report is filed, unit tests verify DOV vote resets/blind-verifier refusal/weighted-token ledger with flag-OFF byte-identical, and `ruff` is clean.",
          "acceptance": "Offline swarm lock-in audit + default-OFF DAIR DOV/blind-verifier rules + restarted-single-agent & `best@k`-solo weighted-token eval controls."
        }
      ]
    },
    "RI-261228-08": {
      "required_outcome": "Pre-dispatch durable job/session identity and typed failure/stall retry classification in AutoPilot with crash-injection unit tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-DURABLE-SESSION-AND-TYPED-RETRY-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-DURABLE-SESSION-AND-TYPED-RETRY-1",
          "task_text": "- [ ] **AP-DURABLE-SESSION-AND-TYPED-RETRY-1** [non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery — done when: deterministic crash-injection and frozen event-stream unit tests verify same-session reuse, exact-once committed side effects, zero auto-retry of `human_block`, no premature kill of healthy long tools, pause/halt-latch preservation, and `ruff` is clean.",
          "acceptance": "Pre-dispatch durable job/session identity and typed failure/stall retry classification in AutoPilot with crash-injection unit tests."
        }
      ]
    },
    "RI-261228-09": {
      "required_outcome": "Default-OFF RHE behavioral rubrics, generalization content gate, structural trigger audit, and R3 winner-base merge manifest in AutoPilot.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1 in handoffs/active/autopilot-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/autopilot-program.md",
          "task_id": "AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1",
          "task_text": "- [ ] **AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1** [non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules — done when: unit tests verify every gate/schema/inert-flag rule + offline journal replay reports veto & sign-agreement counts (`n` reported, flag-OFF byte-identical), and `ruff` is clean.",
          "acceptance": "Default-OFF RHE behavioral rubrics, generalization content gate, structural trigger audit, and R3 winner-base merge manifest in AutoPilot."
        }
      ]
    },
    "RI-261228-10": {
      "required_outcome": "Prefix-preserving revision lockfile, `rho=0.6` LSC hysteretic compaction, immutable archive search + `70/30` rule ledger, and `_cache_prompt` invalidation tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1 in handoffs/active/context-and-token-economy.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1",
          "task_text": "- [ ] **CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1** [non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes — done when: frozen multi-turn correction/compaction/invalidation replay tests verify `100%` authorized correction delivery, `0` unauthorized escalation, `<=0.5x` prefix-cache invalidations per 100 turns, flag-OFF byte-identity, and `ruff` is clean.",
          "acceptance": "Prefix-preserving revision lockfile, `rho=0.6` LSC hysteretic compaction, immutable archive search + `70/30` rule ledger, and `_cache_prompt` invalidation tests."
        }
      ]
    },
    "RI-261228-11": {
      "required_outcome": "Typed `BoundedExecution` CUA events, pure AT-SPI reactive guards, escalation handlers, and clean-room staged-proposal effect-scope trace tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1 in handoffs/active/harness-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1",
          "task_text": "- [ ] **UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1** [non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation — done when: `tests/unit/test_ufh_linux_cua_sandbox.py` (existing `12/12` green) plus new event/guard/staged-trace unit tests pass with `ruff` clean.",
          "acceptance": "Typed `BoundedExecution` CUA events, pure AT-SPI reactive guards, escalation handlers, and clean-room staged-proposal effect-scope trace tests."
        }
      ]
    },
    "RI-261228-12": {
      "required_outcome": "Read-only `:8100` Software-Factory Crew/Working/Ready/Shipped Kanban dashboard wired to existing bus/queue/board/timeline APIs.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox DASH-SOFTWARE-FACTORY-CREW-KANBAN-1 in handoffs/active/user-facing-harness-index.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/user-facing-harness-index.md",
          "task_id": "DASH-SOFTWARE-FACTORY-CREW-KANBAN-1",
          "task_text": "- [ ] **DASH-SOFTWARE-FACTORY-CREW-KANBAN-1** [non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart — done when: view renders cleanly with freshness envelopes from existing artifacts, zero mutating endpoints are added, and `dashboard/tests/` passes.",
          "acceptance": "Read-only `:8100` Software-Factory Crew/Working/Ready/Shipped Kanban dashboard wired to existing bus/queue/board/timeline APIs."
        }
      ]
    },
    "RI-261228-13": {
      "required_outcome": "As-of `[valid_from, valid_to]` supersession filter, offline consolidation A/B harness, Pack 2 v3 parity audit, and local LongMemEval/HaluMem adapters.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1 in handoffs/active/memory-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1",
          "task_text": "- [ ] **MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1** [non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local) — done when: pytest/ruff pass, validity filter excludes superseded records without recall@k loss, Pack 2 v3 parity receipt is filed, and benchmark adapters run cleanly on frozen fixtures.",
          "acceptance": "As-of `[valid_from, valid_to]` supersession filter, offline consolidation A/B harness, Pack 2 v3 parity audit, and local LongMemEval/HaluMem adapters."
        }
      ]
    },
    "RI-261228-14": {
      "required_outcome": "Env-gated MIT Tablextract CPU adapter in `PDFRouter` preserving LightOnOCR scanned-page routing, gated by held-out F1 + wall time.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1 in handoffs/active/knowledge-pipelines.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/knowledge-pipelines.md",
          "task_id": "PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1",
          "task_text": "- [ ] **PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1** [non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores — done when: unit tests verify zero scanned-page OCR bypass and intact bbox/record parsing, and held-out benchmark either meets record F1 noninferiority (`<=1 pp`) with lower p50/p95 page wall (including Node startup) or closes cleanly as non-winning.",
          "acceptance": "Env-gated MIT Tablextract CPU adapter in `PDFRouter` preserving LightOnOCR scanned-page routing, gated by held-out F1 + wall time."
        }
      ]
    },
    "RI-261228-15": {
      "required_outcome": "Tailscale Grants+ACL union audit, UFH Android Funnel loopback-boundary verification, subnet isolation check, and HuJSON GitOps policy tests.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1 in handoffs/active/stack-lifecycle-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/stack-lifecycle-program.md",
          "task_id": "TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1",
          "task_text": "- [ ] **TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1** [non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host) — done when: effective-union matrix, Funnel boundary matrix, and subnet isolation report show zero unauthorized host/model/speech port exposure and CI policy tests fail closed on broken/overbroad rules.",
          "acceptance": "Tailscale Grants+ACL union audit, UFH Android Funnel loopback-boundary verification, subnet isolation check, and HuJSON GitOps policy tests."
        }
      ]
    },
    "RI-261228-16": {
      "required_outcome": "<=1 G4-h Colab OCD + Attention-Patching LoRA pilot on Qwen3-4B + local MI210/Cool-48T GGUF LoRA vs prefix-cache break-even A/B.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-OCD-AND-AP-LORA-PILOT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-OCD-AND-AP-LORA-PILOT-1",
          "task_text": "- [ ] **COLAB-OCD-AND-AP-LORA-PILOT-1** [inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting — done when: held-out `>=300` logged queries (incl. uncovered split) stay within `2 pts` of in-context (`KL <= 0.1`), and local GGUF LoRA beats cached prefix by `>=10%` wall time at `c>=4` or `>=80%` KV memory (`TTFT <= 1.05x` zero-shot), or stops cleanly at `1 G4-h`.",
          "acceptance": "<=1 G4-h Colab OCD + Attention-Patching LoRA pilot on Qwen3-4B + local MI210/Cool-48T GGUF LoRA vs prefix-cache break-even A/B."
        }
      ]
    },
    "RI-261228-17": {
      "required_outcome": "Zero-CU `skill2env-lite` 50-task offline Harbor Oracle/NOP verification + model-free eval gate port + single-GPU Colab sizing.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1",
          "task_text": "- [ ] **S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1** [non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts) — done when: `>=47/50` Harbor tasks pass offline Oracle/NOP parity, CI gate catches synthetic NOP>0/Oracle<1/leakage fixtures (`<=1/30` false rejects), and baseline pass@1 + single-GPU fit estimate are filed.",
          "acceptance": "Zero-CU `skill2env-lite` 50-task offline Harbor Oracle/NOP verification + model-free eval gate port + single-GPU Colab sizing."
        }
      ]
    },
    "RI-261228-18": {
      "required_outcome": "<=4 G4-h Colab 3-arm LastKV CPT pilot using vendored parent + HF checkpoints + strict 419-tensor GGUF/KVU-20 export contract.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox COLAB-LASTKV-CPT-AND-GGUF-PILOT-1 in handoffs/active/colab-training-program.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-LASTKV-CPT-AND-GGUF-PILOT-1",
          "task_text": "- [ ] **COLAB-LASTKV-CPT-AND-GGUF-PILOT-1** [inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20` — done when: pilot stays `<=4 G4-h`, held-out tail loss worsens `<=1%`, retrieval drops `<=1 pp`, audited KV bytes fall `>=50%` (`<=20%` step overhead), and GGUF export contract passes 24-prompt logit parity, or stops cleanly as inconclusive/NO-GO.",
          "acceptance": "<=4 G4-h Colab 3-arm LastKV CPT pilot using vendored parent + HF checkpoints + strict 419-tensor GGUF/KVU-20 export contract."
        }
      ]
    },
    "RI-261228-19": {
      "required_outcome": "Isolated ROCm 6.2 preflight + `<=30 GPU-min` MI210 `gfx90a` screen of Apache-2.0 PixRenderer streaming video decoder.",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready checkbox PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1 in handoffs/active/speech-and-multimodal.md with predeclared stop/promotion rule and verified live consumer grounding.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1",
          "task_text": "- [ ] **PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1** [inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration — done when: all 12 held-out clips render finite `9/12`-frame boundary counts with bounded HBM over 60 s, `>=10/12` preserve motion/identity, and median steady-state stays `<=3 s`/12-frame block, or stops cleanly on first unsupported ROCm op/OOM.",
          "acceptance": "Isolated ROCm 6.2 preflight + `<=30 GPU-min` MI210 `gfx90a` screen of Apache-2.0 PixRenderer streaming video decoder."
        }
      ]
    },
    "RI-261228-20": {
      "required_outcome": "Monitor Skill2Env 4B LoRA FlashREINFORCE Colab RL smoke (<=8 G4-h) pending P12 local replay & HARNESS-ADAPTER-LOCAL-PILOT-1.",
      "review_status": "closed-with-basis",
      "review_basis": "Held at 0 CU in M1 until local Harbor Oracle/NOP replay passes >=47/50 and local adapter pilot clears.",
      "task_refs": []
    },
    "RI-261228-21": {
      "required_outcome": "Monitor MIT LayerFS CoW agent workspace mount/commit probe pending measured BEP-5 SandboxPatch copy p50 > 2 s.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M2; avoid filesystem complexity unless local NVMe copy cost exceeds 2 s p50.",
      "task_refs": []
    },
    "RI-261228-22": {
      "required_outcome": "Monitor online FlashAttention masked-head OCD activation recording hook in llama.cpp pending P11 offline pilot & prompt churn.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M3; defer intrusive FA kernel changes unless offline LoRA fit cannot keep up with prompt churn.",
      "task_refs": []
    },
    "RI-261228-23": {
      "required_outcome": "Monitor PixRenderer readout fine-tuning, 4K FlashVSR refiner, and LastKV NVS checkpoints pending P13 base feasibility.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M4; preserve GPU/Colab budget until base 720p MI210 & language screens pass.",
      "task_refs": []
    },
    "RI-261228-24": {
      "required_outcome": "Monitor Tundra v0.1.0 release SHA256SUMS reconciliation, DFlash-2 tap cross-feed, and ESPA bucket provenance.",
      "review_status": "closed-with-basis",
      "review_basis": "Monitored in M5; avoids duplicating COLAB-DS41F-1214-DFLASH2-DRAFTER-1 while protecting binary custody.",
      "task_refs": []
    },
    "RI-261228-25": {
      "required_outcome": "Record empirical swarm failure baselines, OpenReview HkC21QUD8D challenge block (4915), harness.lmms-lab.com SPA shell (4906), and 404 submodule receipts.",
      "review_status": "closed-with-basis",
      "review_basis": "Knowledge-only custody receipt K1 preserving anti-bot compliance and 404 verification.",
      "task_refs": []
    },
    "RI-261228-26": {
      "required_outcome": "Decline direct code, kernel, assembly, or Lisp library reuse from MITNC-1.0 alesha-pro/llm.asm (4892/4893) and AGPL-3.0 LispMachineLab/lispm* (4921-4923, 4949).",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit license-firewall decline D1; zero code import or derivative reuse.",
      "task_refs": []
    },
    "RI-261228-27": {
      "required_outcome": "Decline SSD L3 expert paging (ESPA/Tundra), CUDA SM120/Metal/iPhone binaries, and abliterated/refusal-direction HF weight mirrors.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit hardware/architecture & scope decline D2.",
      "task_refs": []
    },
    "RI-261228-28": {
      "required_outcome": "Decline FTLC as a hipcc/ROCm GPU compiler replacement and decline 96-thread CPU FTLC benchmark runs.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit toolchain capability & thermal policy decline D3.",
      "task_refs": []
    },
    "RI-261228-29": {
      "required_outcome": "Decline unbounded communicating agent swarms without blind independent verification and decline CUA run_shell/shortcut sandbox bypasses.",
      "review_status": "closed-with-basis",
      "review_basis": "Explicit empirical regression & security-boundary decline D4.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-LUMI-TUNDRA-HBM-REPLAY-1** [non-inference] Extend `epyc-inference-research@b21779911` `scripts/benchmark/moe_cache_keep_eldr.py` and `ds41f_prefetch_bypass_replay.py` (comparing against `scripts/analysis/moe_cache_strata_heat_replay.py`) with exact DS41F-1214 tensor geometry (zero SSD tier since 765.6 GiB fits in 1.13 TB DDR5), ESPA inclusive fixed-slot/anchor planning (`intake-4887`, `4931`), Tundra permanent-hot + second-chance live-ring victim loop (`intake-4890`, `4934`), and dual-MI210 disjoint helper ownership with generation leases (`intake-4932`), priced at measured Cool-48T Nodes 2+3 CPU/DMA bandwidth — done when: frozen train/held-out trace replay reports demand misses, promotion bytes, owner duplication, and modeled critical path against static-hot/CPU-cold and `18.53 t/s` live baseline, advancing a dynamic policy only if held-out transfer bytes fall `>=10%` and modeled critical path improves `>=5%` with zero lifetime/duplication faults."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-HIPGRAPH-BOUNDARY-AND-KV-OVERLAP-1** [inference] On the experimental v14.1 HIP branch (never mutating sealed v14), port ESPA/LUMI attention+router vs expert `hipGraph` boundary splits using fixed route/slot/output buffers (`intake-4887`, `4931`, reusing `FixedHBMSlotPool` parity contract), Tundra slot-level last-reader-release -> upload-ready HIP event fencing (`intake-4933`, `4935`, `4936`, bounded pinned staging pool with zero extra KV buffer), and measure Zen 5 Cool-48T Nodes 2+3 CPU expert bandwidth under `0/1/2` concurrent MI210 H2D copy streams (`intake-4887`) — done when: route-pinned outputs are bit-exact across cancel/replay/relayout, H2D contention is quantified, and `<=2` ABBA blocks clear `>=5%` decode gain (or `>=3%` 32K/64K prefill gain for KV overlap) with paired 95% CI > 0 and A/A error `<=2%`, or stop cleanly."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-BF16-ACT-QWEN4-GFX90A-AB-1** [inference] Port `llama.cpp` commit `fa786e7e9` (`#33975`, MIT, `intake-4894`) `--act-type bf16` onto the experimental v14.1 branch (keeping GDN gates/state, QSA selection, PLE, and output logits in F32), audit `llama_context::resolve_act_type` on MI210 `gfx90a` (verifying native BF16 MFMA execution without silent F32 fallback plus explicit fallback checks for tensor-split/LoRA/MoE-cache), and execute paired F32-vs-BF16 ABBA on Qwen4-35B-A3B (`2048`/`8192` prompts, `256` decode, `np=1/4`, `-ub 128/512`) — done when: resolver logs confirm native `gfx90a` BF16 graph execution, full-vocab FP64 `D_KL(p_F32||p_BF16)` stays `mean <= 0.005` / `p95 <= 0.02` / `max <= 0.10` nats with zero nonfinite outputs, and cold prefill improves `>=5%` (paired 95% CI > 0, decode regression `<=2%`) or stops cleanly on fallback/KLD breach."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **V141-MOE-EXPERT-GROUPING-CLEANROOM-1** [inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code/kernel reuse; `MITNC-1.0` firewall `D1`, `intake-4892`): independently specify and prototype expert-keyed route grouping across `B=3..16` concurrent decode rows for HIP MoE `MUL_MAT_ID`/MMQ on `gfx90a` wave64 and Zen 5 AVX-512 (Cool-48T Nodes 2+3), preserving `MOE-TOPR` precision classes, `TPOOL` `needs_batch_threads` semantics, inverse row/rank mapping, and per-layer fallback — done when: route-identity/inverse-map/numerical checks pass across `B=1,2,3,4,8,16` with greedy parity, and `<=3` ABBA blocks at context `0/4096` clear `>=3%` aggregate decode gain (95% CI > 0, per-slot p99 regression `<=1%`) or retain default-OFF cleanly."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KVU20-PAGED-TAIL-COW-FRESHNESS-1** [non-inference] Clean-room implementation ONLY (ZERO `alesha-pro/llm.asm` code reuse; `MITNC-1.0` firewall `D1`, `intake-4893`): add per-request page-table generation freshness, tail copy-on-write ownership isolation (`P-1/P/P+1` boundaries), and sibling fan-out replay tests around `epyc-orchestrator@4c572018b` `src/proactive_delegation/prefix_grouping.py:122` (`PrefixGroupedStepExecutor`) and `CachingBackend` covering reorder, cancel, replacement, allocation failure, and whole-GDN checkpoint restore — done when: deterministic unit/replay suite proves zero cross-slot mutation, zero stale table generation use, zero GDN partial-restore leak, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **FTLC-ZEN5-AVX512-AND-JSON-DIAG-PROBE-1** [non-inference] On an isolated standalone source-complete GGML CPU kernel harness (zero hipcc/production touch, MIT+runtime exception `intake-4895`, `4896`, `4942`, `4957`), screen `rysana-os/ftlc` on Zen 5 EPYC for (a) 8 representative AVX2/AVX-512/VNNI/BF16 kernel correctness & disassembly vs GCC/Clang, (b) `--diagnostics-format=json` parser contract (exits `0/1` JSON lines vs `2/4` plain-text compiler faults, 6 diagnostic + 3 `--diff-opt` cases), and (c) `<=20` paired single-edit compile-plus-test latency loops vs Cool-48T `-j48` GCC/Clang (never running 96T) — done when: compatibility, disassembly, and JSON diagnostic matrices are recorded, and FTLC either passes exact correctness with `>=20%` faster edit-test loop (`<=5%` runtime regression) or stops cleanly on first semantic/ISA failure."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **SWARM-RELAY-DOV-AND-RESTART-CONTROLS-1** [non-inference] Implement three empirical swarm-discipline controls in `epyc-orchestrator@4c572018b` (`intake-4897`..`4899`, `4910`, `4943`, `4952`): (a) offline lineage lock-in audit replaying `>=3` historical AutoPilot/AutoKernel campaign receipts for breakthrough-vs-iteration decay (`$20` cliff check), (b) default-OFF DAIR DOV rules in proactive multi-worker delegation (single deliverable claim, commit-bound completion vote reset on new integration, independent blind `PeerVerificationReceipt` refusing builder self-verification), and (c) mandatory restarted-single-agent + `best@k`-solo + weighted-token (`1.0 / 0.25 / 0.02`) control schema in multi-worker delegation evals — done when: offline lock-in report is filed, unit tests verify DOV vote resets/blind-verifier refusal/weighted-token ledger with flag-OFF byte-identical, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-DURABLE-SESSION-AND-TYPED-RETRY-1** [non-inference] Harden `epyc-orchestrator@4c572018b` `scripts/autopilot/state_store.py:152` and supervisor retry paths (`intake-4902`, Unlicense) by persisting `job_id`, `session_id`, `attempt`, completed-step markers, and output dedup keys BEFORE first dispatch, plus a typed failure taxonomy (`rate_limit`, `context_pressure`, `provider_network`, `output_stall`, `terminal_setup`, `human_block`) with progress-based stall discrimination separate from daemon API-health recovery — done when: deterministic crash-injection and frozen event-stream unit tests verify same-session reuse, exact-once committed side effects, zero auto-retry of `human_block`, no premature kill of healthy long tools, pause/halt-latch preservation, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/autopilot-program.md",
      "task_text": "- [ ] **AP-RHE-RUBRIC-GATE-AND-TRIGGER-AUDIT-1** [non-inference] Behind default-OFF feature flags in `epyc-orchestrator@4c572018b` `scripts/autopilot/{harness_layers.py:307,rejected_mutation_ledger.py:256}` (`intake-4911`, `4948`, `4956`), add (a) outcome-free behavioral rubrics `{behavior_requirement, applicability, boundary, evidence_refs}` with many-to-many links to accepted/rejected realizations and top-3 CPU `all-MiniLM-L6-v2` retrieval, (b) a pre-eval generalization gate banning benchmark IDs/suite filenames/trial-N recitations and enforcing structural-not-advisory placement, (c) a structural-mutation trigger audit marking unfired flag paths inert alongside held-out SEAGym `test`-view & repeat-band gating, and (d) R3 winner-base merge manifest pruning redundant advisory rules — done when: unit tests verify every gate/schema/inert-flag rule + offline journal replay reports veto & sign-agreement counts (`n` reported, flag-OFF byte-identical), and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **CTX-LOCKFILE-LSC-AND-ARCHIVE-COMPACTION-1** [non-inference] Behind default-OFF flags on `epyc-orchestrator@4c572018b` `src/prompt_builders/{builder.py:326,451,corvus_file_registry.py:21}` and `src/backends/llama_server.py:231` (`_cache_prompt`) (`intake-4887`, `4890`, `4900`, `4901`, `4929`, `4944`), add (a) revision-bound source read cursors (`REVISION_CHANGED` on hash drift) + append-only correction lockfile reconciled ONLY at committed round-boundary compaction (`rho=0.6` ESPA LSC hysteretic trim with byte-exact replay), (b) immutable raw-transcript archive search + deterministic `70/30` hard-rules/open-questions ledger (untrusted archive text quarantined from authority), and (c) served `_cache_prompt` invalidation regression tests for tool/image/model/LoRA changes — done when: frozen multi-turn correction/compaction/invalidation replay tests verify `100%` authorized correction delivery, `0` unauthorized escalation, `<=0.5x` prefix-cache invalidations per 100 turns, flag-OFF byte-identity, and `ruff` is clean."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-CUA-BOUNDED-EVENTS-AND-GUARDS-1** [non-inference] Extend `epyc-orchestrator@4c572018b` `src/cua/linux_sandbox_harness.py:21,39,126` (`intake-4905`, `4940` MIT) with `BoundedExecution` returning typed `CuaEvent` (`COMPLETED`, `PREDICATE_MET`, `TIMEOUT`, `SCOPE_EXIT`, `GUARD_TRIGGERED`, `STALLED`, `REJECTED`), pure `<=20 ms` (`p50 <= 1 ms` on 2K-node AT-SPI tree) `when`/`watch` reactive guards (`dialog_appeared`, `screen_unchanged(N)`), and `on(event)` escalation handler preserving fail-closed `FORBIDDEN_TOOL_NAMES` / `StaleScreenGenerationError` raises, plus clean-room staged-proposal/effect-scope trace checks (`intake-4921`, `4922`, `4949` — ZERO AGPL code import, `D1`) verifying unchanged apply/drift/conflict/discard without pre-approval live mutation — done when: `tests/unit/test_ufh_linux_cua_sandbox.py` (existing `12/12` green) plus new event/guard/staged-trace unit tests pass with `ruff` clean."
    },
    {
      "owner": "handoffs/active/user-facing-harness-index.md",
      "task_text": "- [ ] **DASH-SOFTWARE-FACTORY-CREW-KANBAN-1** [non-inference] Add an OpenBot Software-Factory inspired read-only Kanban & Crew view to `epyc-root@0cca1f7dd` `dashboard/server.py` (`:8100`, `intake-4930`, External Content Quarantine) composed strictly from existing read-only APIs (`/api/bus`, `/api/queue`, `/api/handoff_board`, `/api/handoff_timeline`, `/api/pipeline`): `Todo`/`Working`/`Ready`/`Shipped` columns, 16-slot Crew grid with live card-ID badges, Working phase/progress bars, Ready `Tests pass` + diff stats + read-only operator token-queue link, Shipped timestamps, and agent-vs-user Cards Moved chart — done when: view renders cleanly with freshness envelopes from existing artifacts, zero mutating endpoints are added, and `dashboard/tests/` passes."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-VALIDITY-INTERVAL-AND-EXT-BENCH-1** [non-inference] Grounded in `epyc-orchestrator@4c572018b` `supersedes` lineage (`src/trace/{store.py:416,review_ledger.py:985}`) and `epyc-inference-research@b21779911` `data/s4-colab-wave6-pack2-v3/GATE2-MEMORYAGENTBENCH-V3.json` (`intake-4928`, `4951`, `4953`, `4954`, `4958`..`4960`): (a) add default-OFF query-time `[valid_from, valid_to]` as-of validity filter derived from `supersedes` chains preserving audit lineage, (b) add an offline `EvolutionMonitor.consolidate` idle-window A/B harness with outlier-retention probe, (c) publish Pack 2 v3 `MemoryAgentBench` official 7-source/4-split metric parity, and (d) add CPU-only `LongMemEval`/`LongMemEval-V2` + `HaluMem` operation-level adapters (CC-BY-NC-ND kept strictly local) — done when: pytest/ruff pass, validity filter excludes superseded records without recall@k loss, Pack 2 v3 parity receipt is filed, and benchmark adapters run cleanly on frozen fixtures."
    },
    {
      "owner": "handoffs/active/knowledge-pipelines.md",
      "task_text": "- [ ] **PDFROUTER-TABLEXTRACT-CPU-ADAPTER-1** [non-inference] Wire an env-gated CPU-only Node subprocess adapter for MIT `@context-dot-dev/tablextract json --max-pages N` (`pdfjs-dist@5.4.296` + model SHA-256 pinned, `intake-4920`, `4941`) into `epyc-orchestrator@4c572018b` `src/services/pdf_router.py:234` (`PDFRouter`) for born-digital text-layer PDFs while routing scanned pages strictly to LightOnOCR, benchmarked on a frozen born-digital/scanned/clinical/timetable manifest against incumbent `opendataloader_structured` + `pdftotext` on pinned CPU cores — done when: unit tests verify zero scanned-page OCR bypass and intact bbox/record parsing, and held-out benchmark either meets record F1 noninferiority (`<=1 pp`) with lower p50/p95 page wall (including Node startup) or closes cleanly as non-winning."
    },
    {
      "owner": "handoffs/active/stack-lifecycle-program.md",
      "task_text": "- [ ] **TS-HARDENING-FUNNEL-AND-GITOPS-AUDIT-1** [non-inference] Execute a Tailscale tailnet security audit for the EPYC/MI210 host and UFH Android Tailscale Funnel gateway (`intake-4924`..`4927`; grounding `src/api/routes/passthrough.py:209` `tailscale-` headers and `src/api/dashboard_cors.py:80`): enumerate the additive union of Grants + legacy ACLs (removing default allow-all), verify Funnel targets strictly the loopback gateway with unauthenticated protected routes rejected, inventory subnet-router CIDR/SNAT/exit-node isolation & Android network modes, and commit sanitized HuJSON policy + `tests` blocks + read-only drift-hash health check (zero write-scoped tokens stored on host) — done when: effective-union matrix, Funnel boundary matrix, and subnet isolation report show zero unauthorized host/model/speech port exposure and CI policy tests fail closed on broken/overbroad rules."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-OCD-AND-AP-LORA-PILOT-1** [inference] Budget-capped **`<=1 G4-h` (`<=15 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4907`..`4909`, `4946`, `4947`, `4955`): reproduce MIT `MidbrainAI/online-context-distillation` (`rerun.py`) accumulated-ridge masking-only + 10% doc-free passes PLUS Wave-1 Attention-Patching paired arm (`rho in {1e-3, 1e-2}`, weight-only vs affine ablation) and Wave-2 cross-section/uncovered query failure probes on `Qwen3-4B-Instruct-2507` distilling a ~3–4K-token orchestrator system/tool prompt into rank-`{64,128,256}` GGUF LoRAs, then A/B locally on MI210 & Cool-48T Zen 5 `llama-server` vs prefix caching (`c=1/4/16`) with calibration break-even accounting — done when: held-out `>=300` logged queries (incl. uncovered split) stay within `2 pts` of in-context (`KL <= 0.1`), and local GGUF LoRA beats cached prefix by `>=10%` wall time at `c>=4` or `>=80%` KV memory (`TTFT <= 1.05x` zero-shot), or stops cleanly at `1 G4-h`."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **S2E-LITE-HARBOR-REPLAY-AND-ORACLE-GATE-1** [non-inference] Zero-CU (`0.00 CU` Colab) local verification & harness port from Apache-2.0 `NVlabs/Skill2Env` (`intake-4903`, `4904`): pull `skill2env-lite` (`1,508` tasks) from Harbor Hub, verify offline Oracle=1.0 / NOP=0.0 reproduction on a stratified 50-task CPU Docker sample (Cool-48T Nodes 2+3) and record baseline Qwen4-35B-A3B pass@1 (`k=3`), port the model-free Oracle=1/NOP=0 + static test-leakage gate into orchestrator synthesized eval CI, and produce a verified single-GPU 4B LoRA FlashREINFORCE budget sheet (`M1` holds Colab spend at `0 CU` until this clears and `HARNESS-ADAPTER-LOCAL-PILOT-1` lifts) — done when: `>=47/50` Harbor tasks pass offline Oracle/NOP parity, CI gate catches synthetic NOP>0/Oracle<1/leakage fixtures (`<=1/30` false rejects), and baseline pass@1 + single-GPU fit estimate are filed."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-LASTKV-CPT-AND-GGUF-PILOT-1** [inference] Budget-capped **`~2–4 G4-h` (`<=50 CU`)** Colab pilot (approved per Dec 8 decision; `intake-4912`..`4914`, `4939`; recovering vendored parent `Zefan-Cai/LastKV@cbc0bf67` + HF `LastKV-LLM-8B-Base` rather than HTTP-404 legacy submodules `lastkv_inference`/`llm`): verify strict 419-tensor load + boundary logits (`C-1,C,C+1,2C,2C+1`), execute a 20-step interrupt-at-10 Drive resume smoke, run a 3-arm matched small-model CPT pilot (Transformer vs LastKV full-recurrence vs detached-feedback) measuring `8K/32K` retrieval, tail loss, and step overhead, and specify the exact `llama.cpp` depth-shared KV + private ring GGUF export contract for MI210/Zen 5 vs `KVU-20` — done when: pilot stays `<=4 G4-h`, held-out tail loss worsens `<=1%`, retrieval drops `<=1 pp`, audited KV bytes fall `>=50%` (`<=20%` step overhead), and GGUF export contract passes 24-prompt logit parity, or stops cleanly as inconclusive/NO-GO."
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **PIX-MI210-ROCM62-PREFLIGHT-AND-SCREEN-1** [inference] Isolated ROCm 6.2 compatibility preflight (`torch 2.5.1+rocm6.2` vs `2.6.0+rocm6.2.4` wheel/ABI inventory, verifying PyTorch SDPA `head_dim=128`, Conv2d, `grid_sample`, BF16 weights, FP32 readout, FP64 complex rotary, and growing `RotaryEmbedding.time` table from `intake-4916`..`4919`, `4950`, Apache-2.0) followed by a `<=30 GPU-min` bounded MI210 `gfx90a` screen on 6 calibration + 12 held-out `1280x704` clips before any UFH media-worker integration — done when: all 12 held-out clips render finite `9/12`-frame boundary counts with bounded HBM over 60 s, `>=10/12` preserve motion/identity, and median steady-state stays `<=3 s`/12-frame block, or stops cleanly on first unsupported ROCm op/OOM."
    }
  ]
}
```
