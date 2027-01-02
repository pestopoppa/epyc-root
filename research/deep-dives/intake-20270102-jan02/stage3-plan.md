# Stage 3 Research-Intake Plan — 2027-01-02 (`intake-20270102-jan02`)

> [!IMPORTANT]
> **Stage-3 Approval Gate (0 Stage-4 Writes):** No `research/intake_index/` shards, handoffs, briefs, or commits have been written yet. Approving this plan authorizes Stage 4 filing of all **`84` deeply dived entries** (`intake-5286`..`5369` across 3 waves to clean saturation: `42` Wave-0 + `35` Wave-1 + `7` Wave-2, `0` unseen expansions remaining) + **`1` exact input KB duplicate** (`Tundra v0.3.1 = intake-5209`) & **`2` expansion KB hits** (`intake-3629`, `intake-3434`) logged in `K1`, and **`26` collision-free actionable tasks** (`9` immediate zero-CU `S3` pure-CPU/orchestrator/docs/eval + `6` unblocked `S4` Colab GPU pilots `19–34 G4-h` / `~235–420 CU` out of `1,728.01 CU` remaining + `11` `S1`/`S2` local MI210/Cool-48T experimental `v15.2` tasks on top of staged `v15.1@1c709ef77b`) reconciling **33/33** operator steering items.

## Live Grounding & Audit Receipts
- **Canonical Repo State:** `epyc-root@08779813d`, `epyc-orchestrator@376611543`, `epyc-inference-research@dfa77caee`, promoted production kernel **`v15.0@bc695d6a00`** (`1a9b1732e` GPU + `0793d1ae7` Pure-CPU), **staged GPU candidate `v15.1@1c709ef77b`** (`08779813d`, `EIR@dfa77caee6`, awaiting operator `chattr` flip), Colab `S4` balance **`1,728.01 CU`** (`0.00/hr` idle, `04f221139`).
- **Overnight & Fresh-Morning Closures Caught Before Filing (Zero Duplicate Colab or MI210 Spend!):**
  - Steering `#22` (`COLAB-BIFOCAL-RETRAIN-V3-1`): **ALREADY CLOSED END-TO-END** — Colab GO (`025ca3aad`, `>2K AL_B8 +7.32%`, `50.21 CU`) **AND** live MI210 Stage-B hot-drop assay **`NO-GO`** (`08779813d`, `EIR@dfa77caee6`, prod `:8070` W4 Q8_0 B=8 `AL -10.46%`, `tg -15.95%`; keep `:8070` without BIFOCAL) -> logged in **`M1`**, zero duplicate Colab or MI210 box.
  - Steering `#23` (`COLAB-SDPO-LORA-STACK-PILOT-1`): **ALREADY CLOSED END-TO-END** — Colab GO `PROMOTE_STACK` (`5ca0e19dc`, `Qwen3.8-27B` `+19.27pp` Pass@1, **`80/80` P12 guards**, `18.73 CU`) **AND** live MI210 `:8083` assay **`HOLD`** (`08779813d`, `EIR@dfa77caee6`, greedy bugfix24 `16/24 -> 16/24`, P12 `37/40 -> 38/40`, speed **`-20.2%` ABBA**; keep off default-on) -> logged in **`M1`**, zero duplicate box, AND conditional steering `#30` (LoRA rank forgetting check) is **RESOLVED / HELD at `0.00 CU`** (`M1`).
  - `COLAB-STOPHARM-PREDICTOR-27B-1` just closed **`GO`** on `hard_math` (`5d782523b`, `15.29 CU`, `alpha=0.05` `-24.20%` tok @ `+0.56pp` acc) and hit **`1.75x` on top of DFlash2 / `4.94x` total wall speedup** (`6/6` acc) on staged `v15.1@1c709ef77b` MI210 (`08779813d`), where Qwen4 `8,192`-dim HC-tap StopHarm also passed bit-exact at `297–314 t/s` — making **`P12`** (`COLAB-STOPHARM-QWEN4-HARD-TRACES-1` + `COLAB-FROST4-V032-FP32-RECALIB-1` against held `d5e5a0938` `0.02996` KLD) immediately high-ROI!
- **Stage-2 Quality Gate (`stage2-quality/v1 --verify-capabilities --verify-anchors`):** **`PASS`** (`exit=0`, `0` errors, **`0` waivers**, `100%` anchors verified; `report_sha256=e20ae2f6b050751b5d622b07013dbc7a561859e7b82e0d1c9e7a121f827d25e7`, file SHA-256 `536d99925ab19129a1c0e4dd6813091a3fbf874dc14719cefaf3a551b386d36e`).
- **SC76 Second-Reader Entailment (`sc76_v6`):** **`PASS`** (`exit=0`, **`782/782`** claim groups judged, `entailed=616`, `partial_ok=166`, **`not_entailed=0`**, `missing=0`, `duplicates=0`, `rc_fail=0`; `validate_plan_payload`: **`0` errors**; file SHA-256 `93ddebb2af8cc970dc18a6398e293f55df296659b2f9111df6e51bfb58c88c8a`).
- **Subagent Count by Model (Waves 0–2, `37` Stage-2 workers + SC76):** Initial deep-dive dispatch: `13` Claude `opus (high)`, `1` Codex `gpt-6.3-astra (high)`, `23` Codex `gpt-6.2-sol (high/medium)` (`37` workers total across Waves 0–2; final receipts after SC76 polish: `codex:gpt-6.2-sol (high)`: 2, `codex:gpt-6.2-sol (medium)`: 35) + `16` Codex `gpt-6.2-sol (medium)` SC76 entailment shards (`0` `MITNC-1.0` repos in corpus; unlicensed `x-space` & `ScalingPCtoLLMs` restricted to clean-room EPYC fixtures `D1`).

## Execution Lanes Summary (`26` Collision-Free Tasks across `12` Owner Handoffs)

### Lane 1 — Immediate `S3` Pure-CPU / Orchestrator / Docs / Eval (`9` Tasks, `0.00 CU`, Zero GPU Interference)
1. **`DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1`** (`P2`, `engineering-hygiene-backlog.md`): Daniele's single-hardware-identity release template & MI210 / EPYC+RAM / split hardware-budget tables generated from verified receipts.
2. **`QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1`** (`P8`, `quantization-and-low-bit.md`): Strict-argmax LDD cert + whole-answer stability (`Tundra v0.3.2`) + clean-room turn-10+ multi-turn tool-call fidelity gate + `x-space` Q4_K_XL vs GSQ-RCO Q3_K audit.
3. **`ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1`** (`P8`, `routing-program.md`): Detect/salvage leaked `<function=...>` XML, thinking-buried calls, and silent `finish_reason=stop` + routine-tool `medium`/`low` effort replay.
4. **`ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1`** (`P8`, `harness-program.md`): Fail-closed deterministic grammar rejection before endpoint retry + `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` & HTTP-400 effort normalization.
5. **`UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1`** (`P9`, `harness-program.md`): `LocalPolicy` uncertainty/stall gating + `SpeedCUA` at-most-one background supervisor, 6-intervention/8-step takeover, blocking completion verifier, and pixel-SHA-256 `RolloutVisionCache` LRU.
6. **`SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1`** (`P10`, `speech-and-multimodal.md`): `Qwen-Audio-4-Live` local architectural spec in Interax (fg/bg tool split, standby, TTFA, identity-vs-style axes) + Apache-2.0 `tinyasr-server` onset lead-in, timestamps, `TinyLID`, `TinyPar`, and 8-entry LRU hotword-graph cache.
7. **`MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1`** (`P11`, `memory-program.md`): Harness-side resolved-state snapshot / supersession reminder (`When Context Changes` 40/40) + `RII` label-free surprisal-gap (`>0.5 nats/tok`) prescreen & MIT CPU oracle (RII declined for Interax redirects).
8. **`SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1`** (`P11`, `engineering-hygiene-backlog.md`): MIT `telemetry-audit` paired ON/OFF synthetic `.env` canary + `mitmproxy` egress & structural-vs-content redaction harness for wired coding CLIs.
9. **`COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`** (`P15`, `colab-training-program.md`, prereq for `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): `5358` Table-2 terminal-loop detector, `5320` `K0` disagreement diagnostics, `5359` nonsense-teacher control + 106-word lexicon rescoring on archived SDPO rollouts.

### Lane 2 — Unblocked `S4` Colab GPU Pilots (`6` Tasks, `19–34 G4-h` / `~235–420 CU` of `1,728.01 CU`, ZERO Gemma)
- **Wave 1 (unblocked immediately):**
  10. **`COLAB-FROST4-V032-FP32-RECALIB-1`** (`P12`, `1–3 G4-h`): Down-proj-only FP32 K64 recalibration via `2.29 GiB` streaming calibrator; promote only if held-out KLD `< 0.02996`.
  11. **`COLAB-STOPHARM-QWEN4-HARD-TRACES-1`** (`P12`, `3–4 G4-h`): Retrain `Qwen4-35B-A3B` L26 `8,192`-dim StopHarm predictor on MATH-500/AIME/code traces (runtime hook already bit-exact on staged `v15.1`).
  12. **`COLAB-SKYCUA-FAST-ACTION-HEAD-1`** (`P13`, `8–16 G4-h`): Frozen `Qwen3.8-27B` (9B first-pass smoke) + `SkyCUA-Data` subset Stage-3 pre-action hidden-state distillation into 8-slot `LoRA r=64` fast action head.
  13. **`COLAB-VOICE-SEMANTIC-TURN-HEAD-1`** (`P14`, `2–4 G4-h`): 4-class semantic turn-taking head (`hesitation`/`backchannel`/`added_input`/`interruption`) on frozen Qwen/Qwen4 + TinyASR features.
- **Wave 2 (sequenced behind `S3` prep / priority order):**
  14. **`COLAB-CLIPSD-VS-SDPO-ABLATION-1`** (`P15`, `3–4 G4-h`, post-`COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`): Pointwise-clipped FKL (`tau=0.05` + nonsense control + decay) vs promoted `SDPO (lam=1)` + `P12` tool guard + terminal-loop detector on `Qwen3-4B-Instruct-2507`.
  15. **`COLAB-TANPC-WARMSTART-QWEN06B-1`** (`P15`, `2–3 G4-h`, low-medium): Clean-room `Qwen3-0.6B` cold vs warm-start TanPC + separate FP32 displacement buffer timing/PPL probe.

### Lane 3 — Local `S1`/`S2` Experimental `v15.2` MI210 / Cool-48T Tasks (`11` Tasks, `0.00 CU` Colab; Built Over Staged `v15.1@1c709ef77b`, Frozen `v15.0` Untouched)
16. **`KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1`** *(**#1 SAFETY PRIORITY**, `P1`, `kernel-champion-and-promotion.md`)*: Audit `v15.0`/`v15.1` & AutoKernel for opaque `asm("v_dot2_f32_f16")`; run ROCm 6.2 MI210 `FLASH_ATTN_EXT` + `thelittlefireman#38` same-symbol VGPR-spill check on `#36509`/`#36511`.
17. **`KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1`** (`P3`, `kernel-champion-and-promotion.md`): `#35995` compile-time `J_dot` skip-cols (step 16 MFMA) + `#36297` register-direct `Q4_K`/`Q5_K` MMQ prefill.
18. **`KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1`** (`P3`, `autokernel-akx-program.md`): `vLLM #74496`/`#74827`/`#75117` factored affine dequant, `PACK_K` byte loads, and adaptive M-row tiles in AutoKernel.
19. **`KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1`** (`P4`, `speculative-decoding.md`): `SGLang #58863` `n_splits<=128` (window-capped) + 32-split parallel stage-2 combine vs `v15.0` DFlash2 SWA.
20. **`KRN-HIP-HC-EXPERT-PRECOPY-GATE-1`** (`P4`, `cpu-decode-roofline-program.md`): `SGLang #59402`/`#64085` HC-aware next-layer expert precopy gated on `<=25%` residency & `rows<=1`.
21. **`CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1`** (`P5`, `quantization-and-low-bit.md`): `#36194`/`#36488` `MXFP6_E2M3` two-plane Zen 5 8x8 AVX-512 repack + `#36327` MI210 MMVQ screen.
22. **`CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1`** (`P5`, `numa-placement-and-contention.md`): `#36505`/`#36506` MoE-cache/MTP `--cpu-mask` + `#36556` avg-rows determinism + NPS4 cold-expert thread-cap sweep.
23. **`KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1`** (`P6`, `kv-cache-program.md`): `#36542` physical stream-head rollback across all KV types + `#31711` fragmented row-list batching (`q8_0`/`q4_0`/OARS-KV) + verified server `#36485`/`#36514` fixes.
24. **`KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1`** (`P6`, `kv-cache-program.md`): Tundra `9f6f82e2` `SharedKvBudget` one-context floor + `0aa3b0ac`/`v0.3.2` typed 72B/80B K64 activation tags, 32-row reuse, and deterministic EP routing.
25. **`SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1`** (`P7`, `speculative-decoding.md`): `#36562` baked `d2t` + `#31031` `--spec-draft-vocab` precedence & Qwen 32K/59K lists + Tundra `#96` in-graph Philox Gumbel-max sampling.
26. **`KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1`** (`P9`, `speech-and-multimodal.md`): Experimental `llama.cpp` `DynamicTap` sparse FP32 attention tap + `prefix_bidir` full-attn/causal-GDN sharing one resident backbone on MI210/Zen 5.

## Work packets

| Packet | Action | Owner |
|---|---|---|
| P1 | MI210 gfx90a v_dot2 Safety & VGPR-Spill Audit (llama.cpp #36509/#36511/#33303 + thelittlefireman#38) | handoffs/active/kernel-champion-and-promotion.md |
| P2 | Single-Hardware-Identity Release Template & Hardware-Budget Tables (Daniele Presentation Steering + Tundra v0.3.2 Docs) | handoffs/active/engineering-hygiene-backlog.md |
| P3 | MI210 Q4_K/Q5_K Register-Direct MMQ, Skip-Cols & Group-Aligned Factored INT4 / PACK_K Prefill | handoffs/active/kernel-champion-and-promotion.md |
| P4 | SGLang AMD DFlash Split-KV Occupancy (n_splits<=128) & Qwen4 HC-Aware Expert Prefetch Gate | handoffs/active/speculative-decoding.md |
| P5 | Zen 5 CPU MXFP6_E2M3 Repack, MoE-Cache Affinity Propagation & Deterministic Avg-Rows MUL_MAT_ID | handoffs/active/quantization-and-low-bit.md |
| P6 | KV Stream-Head Rollback, Fragmented Row-List Batching, Shared KV Budget Floor & Tundra v0.3.2 Kernel Extensions | handoffs/active/kv-cache-program.md |
| P7 | Trimmed Draft Vocabularies (Baked d2t + Runtime --spec-draft-vocab) & GPU-Native Philox Gumbel-Max Spec-Tree Sampling | handoffs/active/speculative-decoding.md |
| P8 | Quant Gate Upgrade (Strict LDD Argmax Cert + Clean-Room Multi-Turn Tool-Call Fidelity) & Orchestrator Tool-Leak / Effort / Grammar Guards | handoffs/active/quantization-and-low-bit.md |
| P9 | SkyCUA / SpeedCUA Dual-Speed Orchestrator Escalation, Visual LRU Cache & Resident llama.cpp Backbone Prototype | handoffs/active/harness-program.md |
| P10 | Local Voice Duplex Upgrade (Qwen-Audio-4 Architectural Spec + Apache-2.0 TinyASR TinyLID/TinyPar/Timestamps/Hotword-LRU) | handoffs/active/speech-and-multimodal.md |
| P11 | Updated-Fact Adherence (Harness Resolved-State Snapshot + RII Label-Free Prescreen) & CLI Synthetic Canary Telemetry Audit | handoffs/active/memory-program.md |
| P12 | Colab S4 Wave-1 Immediate Pilots: FROST4 v0.3.2 K64 Recalibration & StopHarm Qwen4 Hard-Traces Retrain | handoffs/active/colab-training-program.md |
| P13 | Colab S4 Wave-1 Pilot: SkyCUA Frozen-Backbone Fast-Action Head & Pre-Action Hidden-State Distillation | handoffs/active/colab-training-program.md |
| P14 | Colab S4 Wave-1 Pilot: Local Voice 4-Class Semantic Turn-Taking Head (Qwen/Qwen4 + TinyASR) | handoffs/active/colab-training-program.md |
| P15 | Colab S4 Wave-2 Pilots: Clipped-Token Suppression vs SDPO Ablation (+ Zero-CU Loop/Nonsense Prep) & Warm-Started TanPC Qwen3-0.6B Probe | handoffs/active/colab-training-program.md |
| M1 | Track Already-Closed Colab + MI210 Jobs (#22 BIFOCAL v3 NO-GO, #23 SDPO 27B HOLD, #30 Resolved) & Standing Conditional/Held Jobs (#31-#33 at 0.00 CU) | handoffs/active/colab-training-program.md |
| M2 | Monitor Upstream Rebase & Follow-On Kernel Signals (SGLang #57820 KV Fold, #36327 MXFP6 GPU, Tundra #92 Graph Eviction & 32 MiB PCIe Relay) | handoffs/active/kernel-champion-and-promotion.md |
| M3 | Monitor SGLang #47779 (Already Covered in v15.0) & Open-Weights Full-Duplex Audio / TTS Successors | handoffs/active/speech-and-multimodal.md |
| M4 | Monitor Teacher Reversal Alignment (2611.38946), Modified Budget Forcing & Asymmetric Self-Play RL (SpeedCUA) | handoffs/active/colab-training-program.md |
| K1 | Exact KB Re-Encounter & Duplicate Custody (Tundra v0.3.1 = intake-5209; HF Qwen4 GGUF cards = intake-3629, intake-3434) | handoffs/active/engineering-hygiene-backlog.md |
| K2 | Full 3-Wave Saturation Custody, Quarantined Inlines (5325..5327), Zero-MITNC License Audit & Quality/SC76 SHA-256 Receipts | handoffs/active/engineering-hygiene-backlog.md |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L-P1-01 | intake-5286,5287,5328,5329,5366 | [inference] Audit promoted `v15.0@bc695d6a00` / staged `v15.1@1c709ef77b` (`common.cuh:813` `ggml_cuda_mad`, Wave-10C `fattn-vec.cuh:25` `ggml_cuda_fattn_dot2_nv`, `mmq-vec-dot.cuh`) and AutoKernel `gfx90a` HIP generators (`INF-06`) for opaque `asm("v_dot2_f32_f16")` wait-state hazards (`#36509`/`#36511`/`#33303`, `intake-5286`/`5287`/`5329`); execute `thelittlefireman#38` (`intake-5366`) same-symbol ROCm 6.2 MI210 IR/ISA/VGPR-spill + `test-backend-ops FLASH_ATTN_EXT` verification comparing `__builtin_amdgcn_fdot2` vs per-callsite template flag `ggml_cuda_mad<use_builtin>` across `fattn-vec`, `fattn-tile` D128/D256, and MMQ on experimental `v15.2` | P1 / KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1 |
| L-P2-01 | intake-5288,5289,5325,5337,5338 | [non-inference] Implement Daniele's presentation steering (`Tundra v0.3.2` `HARDWARE.md` & `qwen4-35b-a3b.md`, `intake-5325`/`5337`/`5338`): build a receipt-driven release-notes and hardware-budget table generator anchored on our single-hardware identity (`MI210 + Zen 5 EPYC 9655 with 1.13 TB DDR5`) emitting reproducible MI210-only, EPYC+RAM-only, and MI210+EPYC split tables (`how much fits` per quant + KV dtype, `all experts resident` vs `partial residency` GPU expert counts, prefill, plain vs DFlash2 first/median tok/s, peak memory, and one-line determinism headline) directly from existing verified benchmark receipts | P2 / DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1 |
| L-P3-01 | intake-5290,5330 | [inference] Port MIT `llama.cpp #35995` (`intake-5330`, compile-time `J_dot` column bounds `j_lo`/`j_hi`/`J` with uniform wave break aligned to step `16` for `gfx90a` MFMA) and `#36297` (`intake-5290`, register-direct native `Q4_K`/`Q5_K` fragment loads, activations-only LDS, persistent CU blocks, and fused gate/up GLU) onto experimental `v15.2` MI210 `MUL_MAT_ID` prefill (preserving native ggml layout, Stream-K fixup full path, and VGPR isolation per `skip_cols` instantiation) | P3 / KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1 |
| L-P3-02 | intake-5292,5335,5336,5367 | [inference] Extract and benchmark Apache-2.0 `vLLM #74496`/`#74827`/`#75117` and `ROCm/vllm #1513` (`intake-5292`/`5335`/`5336`/`5367`) principles inside AutoKernel (`INF-06`/`INF-80`) on MI210 `gfx90a` wave64: (a) group-aligned factored affine dequantization (`sc*(sum a_k q_k - zp*sum a_k)`) and bias-corrected FP16/BF16 nibble unpack in `RegDequant_VGPR`; (b) half-width `PACK_K` byte-interleaved K loads with aligned/offset/tail dispatch guards; and (c) adaptive routed M-row tile sizing (full/half/quarter with floor 16) keeping native `EXL3` trellis parity distinct from affine nibble dispatch | P3 / KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1 |
| L-P4-01 | intake-5291 | [inference] Evaluate Apache-2.0 `SGLang #58863` (`intake-5291`) long-window draft SWA split-KV scheduling against promoted `v15.0` `HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1` on MI210 `gfx90a`: compare occupancy-scaled `n_splits = min(128, max(16, 128 // max(1, bs*hkv)))` bounded by `min(n_splits, cdiv(sw, block_n))` (excluding MLA heads and windows `<=2048`) plus per-output-row parallel 32-split stage-2 combine at 32K–64K prefixes | P4 / KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1 |
| L-P4-02 | intake-5297,5334 | [inference] Port Apache-2.0 `SGLang #59402` + `#64085` (`intake-5297`/`5334`) hyper-connection-aware next-layer expert precopy into experimental `v15.2` MI210 hybrid `-ncmoe` serving (`Qwen4-35B-A3B` / `DS41F`): apply layer `l+1` FFN hyper-connection mix to layer `l` residual streams on a side stream, gated strictly on expert residency `<=25%` and single-row decode (`rows <= 1`, skipping speculative multi-row verify) with explicit consume-and-clear per-step stream handoff guard | P4 / KRN-HIP-HC-EXPERT-PRECOPY-GATE-1 |
| L-P5-01 | intake-5293,5331,5365 | [inference] Evaluate MIT `llama.cpp #36194` + `#36488` (`intake-5293`/`5331`) `MXFP6_E2M3` (`6.25 bpw`, two-plane low-4 + high-2 layout, x86 8x8 AVX-512 repack, `0xFF` E8M0 NaN parity) on `Cool-48T` Zen 5 EPYC (`pp512`/`tg128`/KLD vs `Q4_K_M`/`Q6_K`/`Q8_0`), and screen `#36327` (`intake-5365`) LUT-free integer-unpack `dp4a` MMVQ decode feasibility on MI210 `gfx90a` | P5 / CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1 |
| L-P5-02 | intake-5294,5295,5326,5332 | [inference] Backport MIT `llama.cpp #36505`/`#36506` (`intake-5294`/`5332`, forwarding `--cpu-mask`/`--cpu-strict` to MoE-cache CPU-share pool, initializing draft/MTP threadpools from draft cpuparams, and routing all-generation MTP ubatches to decode pool) and `#36556` (`intake-5295`, average-rows-per-expert tiled CPU `MUL_MAT_ID` selection for cross-slot determinism) onto experimental `v15.2`, paired with an NPS4 Zen 5 CPU cold-expert thread-cap sweep below total core count (`intake-5326`) | P5 / CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1 |
| L-P6-01 | intake-5316,5317,5318,5342,5343,5344,5368 | [inference] Backport onto experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36542` (`intake-5318`) backend-independent physical stream-head rollback fix across ALL KV types + Flash Attention row-list batching across nonadjacent KV streams replayed on the `#31711` (`intake-5344`) uneven-retirement schedule and extended to `q8_0`/`q4_0`/OARS-KV eligibility; and (b) verified server-side `#36485` (`intake-5316`/`5342` fixing the PR's empty `apply()` mask-failure branch before fold!) + `#36514`/`#32321`/`#32332` (`intake-5317`/`5343`/`5368`) `/v1/messages` thinking-disabled & HTTP-400 effort rejection | P6 / KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1 |
| L-P6-02 | intake-5288,5289,5314,5315,5339 | [inference] Adopt MIT `Tundra` unreleased/v0.3.2 memory & activation-safety contracts on experimental `v15.2` (`gate: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1`): (a) `9f6f82e2` (`intake-5314`) `SharedKvBudget` sizing KV cells from measured free HBM minus pending expert+scratch with a strict one-context floor preempting expert residency for MI210 `-ncmoe`; and (b) `0aa3b0ac` + `v0.3.2` (`intake-5288`/`5289`/`5315`) typed K64 activation layout tags (`72 B` verify vs `80 B` prompt) validated host+device before dispatch, 32-row decoded-fragment prompt reuse, deterministic EP/non-timing-dependent CPU prefill routing, and fail-fast routed-LoRA rejection on FROST packs | P6 / KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1 |
| L-P7-01 | intake-5319,5326,5340,5341 | [inference] Backport and evaluate two speculative-decoding upgrades on experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36562` baked `d2t` + `#31031` runtime `--spec-draft-vocab` (`intake-5319`/`5341`, enforcing baked-over-runtime precedence, `SET_ROWS` post-softcap scatter, and `build-draft-vocab.py` 32K/59K Qwen corpus lists on `248,320`-vocab MTP & DFlash2); and (b) MIT `Tundra #96` (`intake-5340`) GPU-native 11+11+10-bit radix `top_k`/`min_p`/`top_p` + 44-bit uint64 fixed-point Philox Gumbel-max sampling inside captured DFlash2/PASTree-16 verify graphs | P7 / SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1 |
| L-P8-01 | intake-5288,5301..5304,5327,5351..5355 | [non-inference] Upgrade the zero-CU quant-eval harness (`quant_loopchk.py` + `spec_dist_gate.py`, `0.00 CU`, clean-room EPYC-owned fixtures — zero code copy from unlicensed `x-space`): (a) add MIT `Tundra v0.3.2` (`intake-5288`) strict-argmax-certificate LDD (certifying unchanged top token only when every row is strictly inside exact argmax bound) + whole-answer top-token stability; (b) add turn-10+ multi-turn tool-call fidelity metrics (schema-valid rate/turn, leaked `<function=...>` XML, tool calls buried in thinking, silent `finish_reason=stop`, and gate-file-touch audit inspired by `x-space` `intake-5353`); and (c) record checked-in Qwen4 `UD-Q4_K_XL` (`91/100`, `92/2723` tool errors) vs `GSQ-RCO Q3_K-ngram-BF16` (`90/100`, `132/3037` tool errors, `intake-5351`..`5355`) as reference baselines for our local stock `Q4_K_M` vs dynamic `UD-Q4_K_XL` / `FROST` / `OARS-KV` gate | P8 / QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1 |
| L-P8-02 | intake-5301,5327,5351..5355 | [non-inference] Harden `epyc-orchestrator` tool-call resilience and routine-tool effort routing (`0.00 CU`): (a) extend `LlamaServerBackend._with_tool_parse_retry` (`src/backends/llama_server.py`) with typed detection and bounded salvage/retry for leaked `<function=...>` XML in plain text, tool calls buried inside `<think>` blocks, and silent `finish_reason=stop` on tool-required turns (`intake-5327`); and (b) add an offline trace replay + default-off `non_ds41f_reasoning_effort` (`src/backends/repl_thinking_budget.py`) policy testing `medium`/`low` reasoning effort on routine tool calls vs `high` (measuring thinking-token reduction vs execution accuracy paired with StopHarm) | P8 / ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1 |
| L-P8-03 | intake-5316,5317,5342,5343,5368 | [non-inference] Harden `epyc-orchestrator` grammar-error and Anthropic thinking/effort protocol handling (`0.00 CU`, `intake-5316`/`5317`/`5342`/`5343`/`5368`): (a) classify deterministic `llguidance` grammar/schema rejection before endpoint failure accounting or fallback retry in `src/backends/llama_wire/results.py` & `llama_server.py` (preventing mid-stream fallback splice or silent unconstrained pass-through); and (b) map `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` (overriding `output_config.effort` for Qwen4 while honoring explicit `enable_thinking` and returning HTTP 400 on rejected effort levels per `#32332`) in `src/api/routes/anthropic_compat.py` | P8 / ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1 |
| L-P9-01 | intake-5298..5300,5348,5350,5363 | [non-inference] Implement zero-CU `SkyCUA` + `SpeedCUA` (`intake-5298`..`5300`/`5348`/`5350`/`5363`, Apache-2.0) orchestration primitives in `epyc-orchestrator`: (a) `LocalPolicy` deterministic escalation gating (`gate_scores`: max of `1 - top2_margin`, normalized op entropy, normalized spatial entropy, default `entropy_threshold=0.8` + stall detector) and `SpeedCUA` asymmetric escalation contract (at-most-one in-flight background supervisor merged at fast decision boundaries, takeover after 6 consecutive interventions bounded to 8 steps with handback observation, short-plan handoff across disjoint MI210/EPYC tiers, and blocking completion verifier rejecting exit-code-only success); and (b) frozen-encoder `RolloutVisionCache` LRU keyed on pixel SHA-256 + encoder version plus fast/native/dual timing accounting | P9 / UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1 |
| L-P9-02 | intake-5298,5299,5348,5349,5364 | [inference] Prototype the Apache-2.0 `SkyCUA` (`intake-5298`/`5299`/`5348`/`5349`/`5364`) single-resident-backbone multimodal serving mechanics in experimental `llama.cpp` (`mtmd` / `qwen35`) on MI210 `gfx90a` and Zen 5 EPYC (rejecting FP8-KV-only gating on `gfx90a`): (a) `DynamicTap` sparse FP32 action-query-to-image-key raw attention-logit extraction without duplicating backbone weights; (b) `prefix_bidir` full-attention bidirectional prefill over 8 latent slots + action slot paired with causal GDN FP32 recurrent state; and (c) cross-turn visual-embedding LRU reuse benchmarked on `Qwen3.8-27B`/`Qwen3-VL` | P9 / KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1 |
| L-P10-01 | intake-5305..5310,5323,5324 | [non-inference] Extend `epyc-orchestrator` local voice stack (`0.00 CU`, zero live `:9000` disturbance): (a) wire the `Qwen-Audio-4-Live` (`intake-5305`..`5310`) local architectural spec into `src/voice/interax_a2a_adapter.py` & `src/api/routes/voice.py` (independent foreground/background tool registries, mid-task add/modify/progress/cancel operation IDs, standby idle-slot release mode, independent TTFA instrumentation, and voice-identity-vs-style evaluation axes); and (b) extend `src/voice/tinyasr_adapter.py` & `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `tinyasr-server` `2e45ef69`/`520e3755` (`intake-5323`/`5324`) real speech-onset lead-in retention, `verbose_json` word/segment timestamps, `TinyLID` language detection + fallback flag, `TinyPar` post-turn paragraphing, and 8-entry LRU compiled hotword-graph cache with non-content cache telemetry | P10 / SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1 |
| L-P11-01 | intake-5321,5356,5357 | [non-inference] Implement zero-CU updated-fact adherence controls (`0.00 CU`; explicitly declining RII/attention-routing for Interax mid-flight redirects in favor of deterministic snapshots per `intake-5357` Table 21 40/40): (a) add harness-side resolved-state snapshot / current-value supersession reminder to `epyc-orchestrator/src/graph/session_log.py` (`check_supersession`) & Interax detached snapshots plus CICM-style operational-history / deferred-log eval fixtures (`intake-5357`); and (b) add MIT `AryaFayyazi/RII` (`intake-5321`/`5356`) label-free user-vs-assistant surprisal-gap (`>0.5 nats/tok`) admission prescreen and dense/sparse offline CPU oracle to `INF-59` (`inf59_calkv_control_eval.py`) | P11 / MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1 |
| L-P11-02 | intake-5322,5361,5362,5369 | [non-inference] Port MIT `alesha-pro/telemetry-audit` (`intake-5322`/`5361`/`5362`/`5369`) paired ON/OFF synthetic `.env` canary + `mitmproxy` egress-capture & failure-inclusive accounting methodology into an `epyc-orchestrator` CLI security audit harness (complementing `ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1` & `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`): verify per-sink allowlists, positive-control canary detection, and separation of content redaction (`is_redacted=1`) from structural telemetry across coding CLIs wired into `orch run` | P11 / SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1 |
| L-P15-01 | intake-5320,5358,5359 | [non-inference] Zero-CU `colab_prep` instrumentation (`0.00 CU`; prereq unblocking `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): add `arXiv:2609.38995` (`intake-5358`) Table-2 terminal-loop-rate detector (period 2–50, `>=3` periods, `>=30` tokens reaching EOS), `arXiv:2612.50068` (`intake-5320`) offline disagreement diagnostics (`K0`, trigger rate at `tau=0.05`, `G_sup`, top-20%-entropy share), and `arXiv:2611.38946` (`intake-5359`) 227-token nonsense-teacher control + 106-word lexicon shift telemetry to `scripts/colab_prep/colab_stablereinforce_tam_vs_sdpo.py` and rescore archived SDPO rollouts offline | P15 / COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1 |
| L-P12-01 | intake-5288,epyc-root@d5e5a0938 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`1–3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): recalibrate ONLY the `FROST4` down projections of frozen `Qwen4-35B-A3B` using `Tundra v0.3.2` (`intake-5288`) FP32 activation blocks of 64 matching the decoder via our proven `2.29 GiB` streaming calibrator (`EIR@edf5ed651`); promote NOTHING unless held-out logit KLD strictly beats our held `FROST4` checkpoint (`0.02996`, `d5e5a0938`), exporting SHA-256-verified codebook metadata + calibration stats for MI210/EPYC LDD/tool-fidelity validation | P12 / COLAB-FROST4-V032-FP32-RECALIB-1 |
| L-P12-02 | epyc-root@f27b18608,epyc-root@5d782523b,epyc-root@08779813d | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): retrain the `Qwen4-35B-A3B` layer-26 `8,192`-dim StopHarm early-stopping predictor (`EIR@d39cc7405`) on harder MATH-500, AIME, and code reasoning traces (resolving the `3.97%` GSM8K ceiling now that `StopHarm-27B` hard_math just hit `-24.20%` tok @ `+0.56pp` acc in `5d782523b` and `1.75x`/`4.94x` live MI210 speedup while staged `v15.1@1c709ef77b` proved bit-exact `297–314 t/s` Qwen4 HC-tap runtime in `08779813d`), certifying exact-binomial lost-correct bounds at `alpha={0.01,0.02,0.05}` and exporting SHA-256-verified predictor weights + certified thresholds for local MI210/EPYC validation | P12 / COLAB-STOPHARM-QWEN4-HARD-TRACES-1 |
| L-P13-01 | intake-5298..5300,5345..5348 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`8–16 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume per stage + 20/10 smoke, ZERO Gemma): run a staged single-GPU `SkyCUA` (`intake-5298`..`5300`/`5345`..`5348`, Apache-2.0) pilot on a verified `Accio-Lab/SkyCUA-Data` subset starting with frozen `Qwen3.8-27B` (or a bounded 9B first-pass validation before 27B scale-up per steering `#24`), distilling slow-teacher pre-action hidden states (`cosine + 0.1 smooth-L1`) into 8 learned latent slots + `LoRA r=64` (from L12) + spatial action heads while keeping the backbone frozen, exporting SHA-256-verified GGUF-compatible LoRA/slots/heads for MI210/EPYC validation | P13 / COLAB-SKYCUA-FAST-ACTION-HEAD-1 |
| L-P14-01 | intake-5305,5306,5323,5324 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`2–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): train a lightweight 4-class semantic turn-taking classifier (`hesitation`, `backchannel`, `added_input`, `interruption`, inspired by `Qwen-Audio-4-Live` `intake-5305`/`5306`) over frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/EOU timing features for local Interax foreground/background voice shadow mode, exporting SHA-256-verified classifier weights and calibrated false-interruption thresholds | P14 / COLAB-VOICE-SEMANTIC-TURN-HEAD-1 |
| L-P15-02 | intake-5320,5358,5359 | [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3–4 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`**, ZERO Gemma): run a paired `Qwen3-4B-Instruct-2507` uniform `r=16` LoRA ablation pitting pointwise-clipped FKL (`tau=0.05`, `intake-5320`, with `5359` nonsense-context control and `5358` late-window decay/switch guard) against promoted incumbent `SDPO (lam=1)` with prior-role replay, `P12` tool-calling retention guard, and `5358` Table-2 terminal-loop-rate detector, exporting SHA-256-verified GGUF LoRAs for MI210/EPYC validation | P15 / COLAB-CLIPSD-VS-SDPO-ABLATION-1 |
| L-P15-03 | intake-5311..5313,5360 | [inference] Colab S4 (`INF-89`, low-medium priority behind `P12`–`P14` & `COLAB-CLIPSD-VS-SDPO-ABLATION-1`, operator-approved per Dec-8 decision, budget **`2–3 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma, clean-room implementation since `rel-int/ScalingPCtoLLMs` has no LICENSE file): run a short paired comparison on real `Qwen3-0.6B` (`intake-5311`/`5360` hyperparameters, `beta=0.05`, `lmin=0.38`, `stop_tol=1e-2`) pitting cold vs warm-started TanPC relaxation (with separate FP32 displacement buffer) against backpropagation, measuring gradient cosine, relaxation steps, wall-clock ratio (`vs 11.9x`), and validation perplexity | P15 / COLAB-TANPC-WARMSTART-QWEN06B-1 |
| L-M1-01 | steering #22,#23,#30..#33 | Track already-closed end-to-end BIFOCAL v3 (025ca3aad Colab GO -> 08779813d MI210 Stage-B NO-GO) and SDPO 27B (5ca0e19dc Colab GO -> 08779813d MI210 HOLD) with zero duplicate Colab or MI210 spend, mark conditional #30 resolved by 80/80 Colab + 38/40 MI210 P12 guards, and preserve standing holds/blocks (#31-#33) at 0.00 CU. | M1 |
| L-M2-01 | intake-5311,5326,5333,5339,5365 | Monitor gfx950 FP8 KV fold (#57820), split-graph OOM eviction (#92), 4-GPU PCIe-3.0 32 MiB relay (INLINE-2), and FP32 LoRA accumulator hygiene behind primary P3/P5/P6 outcomes. | M2 |
| L-M3-01 | intake-5296,5305..5310 | Record SGLang #47779 as already_covered in v15.0@bc695d6a00 (zero duplicate kernel box) and monitor open-weight successors to API-only Qwen-Audio-4. | M3 |
| L-M4-01 | intake-5350,5359 | Monitor Teacher Reversal Alignment, Modified Budget Forcing, and SpeedCUA asymmetric self-play RL at 0.00 CU behind P13/P15 outcomes. | M4 |
| L-K1-01 | intake-5209,3629,3434 | Log 1 exact input KB duplicate (Tundra v0.3.1 = intake-5209) and 2 Wave-0 expansion KB hits (intake-3629, intake-3434) without duplicate IDs. | K1 |
| L-K2-01 | intake-5286..5369 | Archive full 3-wave saturation custody (84 entries across 37 workers), 3 quarantined inlines, 0 MITNC-1.0 audit, and quality/SC76 SHA-256 receipts. | K2 |
| L-D1-01 | intake-5301,5312 | Decline verbatim code copy from unlicensed repositories (xpid-dev/x-space and rel-int/ScalingPCtoLLMs carry no LICENSE file); use strictly clean-room EPYC-owned fixtures and recipes. | decline:D1-unlicensed-cleanroom |
| L-D2-01 | intake-5291,5315,5333,5349,5365 | Decline NVIDIA/gfx950-only paths that conflict with MI210 gfx90a hardware invariants (FP8-KV-gated vLLM prefix caching, SM86 PTX FTZ inline kernels, gfx950 FP8 E4M3FN direct fold, CUDA-only MLA/NVFP4 paths) while porting underlying principles cleanly. | decline:D2-foreign-isa-fp8-guard |
| L-D3-01 | intake-5311,5321,5326,5357 | Decline scientifically falsified or mismatched paths: zero-shot dense-to-MoE slicing (GSM8K 83%->5%), direct NVMe bypass over OS page cache (-45%..-92%), RII/attention-routing for Interax mid-flight redirects (replaced by deterministic resolved snapshots 40/40), inference-time KV displacement buffers, and pure-CPU Zen 5 expert precopy. | decline:D3-falsified-or-mismatched |
| L-D4-01 | intake-5305..5310,5313,5320 | Decline cloud API lock-in (hosted Qwen-Audio-4 API dependency), interactive browser-only SPA demo (intake-5313), top-1 BCE analysis surrogate (intake-5320), and duplicate Colab/MI210 reruns of already-closed BIFOCAL v3 / SDPO 27B. | decline:D4-hosted-api-and-duplicates |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Verify and eliminate opaque inline asm v_dot2 wait-state hazards in promoted v15.0@bc695d6a00 / staged v15.1@1c709ef77b without triggering fattn-tile VGPR spills",
      "implementation_ref": "llama.cpp@bc695d6a00 / 1c709ef77b common.cuh:813 ggml_cuda_mad & fattn-vec.cuh:25 ggml_cuda_fattn_dot2_nv + AutoKernel gfx90a_asm_surface.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "v15.0/v15.1 guard DPP reductions with manual s_nop 2 (473d55fa70) but non-DPP consumers of opaque v_dot2_f32_f16 inline asm remain unguarded on gfx90a, while unconditional builtin replacement blew fattn-tile spills 0->504 on CDNA1/GCN (#38)",
      "operational_change": "Audit all v_dot2 inline asm in v15.0/staged v15.1 and AutoKernel HIP, run same-symbol ROCm 6.2 MI210 IR/ISA/VGPR spill & test-backend-ops FLASH_ATTN_EXT verification comparing #36509 __builtin_amdgcn_fdot2 and #36511 template flag across fattn-vec, fattn-tile D128/256, and mmq-vec-dot.cuh",
      "benefit_direction": "Eliminates silent CDNA2 accumulator-hazard corruption risk while gating against VGPR spill regressions",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Experimental v15.2 gfx90a build on top of staged v15.1@1c709ef77b; ROCm 6.2 MI210 hardware verification required before promoting over frozen v15.0",
      "closure_basis": "Closes when ROCm 6.2 MI210 FLASH_ATTN_EXT 100% pass + same-symbol VGPR/scratch table + AutoKernel asm scan are archived in epyc-inference-research"
    },
    "P2": {
      "project_objective": "Present the EPYC + MI210 engine around a crisp single-hardware identity with reproducible hardware-budget tables generated from benchmark receipts",
      "implementation_ref": "Tundra v0.3.2 HARDWARE.md (intake-5337) & qwen4-35b-a3b.md (intake-5338) & INLINE-1 (intake-5325) grounded against docs/runbooks/web-model-cards-post-v14-sprint-prep.md & data/serving_scoreboard.json (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Release notes and docs lack a generated hardware-budget table showing 'how much fits' per quant + KV dtype and 'all experts resident' vs 'partial residency' across MI210-only, EPYC+RAM-only, and MI210+EPYC split configs",
      "operational_change": "Build a zero-CU receipt-driven generator & release-notes template in epyc-root covering MI210-only, EPYC+RAM-only, and MI210+EPYC split budgets (physical VRAM, enforced budget, weight quant, KV dtype, resident/total expert count, prefill, plain vs DFlash2 tok/s, peak memory, one-line determinism headline)",
      "benefit_direction": "Makes every kernel release (starting with v15.0 / staged v15.1) immediately legible and reproducible from existing receipts",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Pure CPU / docs / Python generator (0.00 CU); immediately dispatchable by S3 with zero GPU interference",
      "closure_basis": "Closes when generator script, unit tests, and v15.0/v15.1 example tables rendered from verified receipts pass pytest + ruff"
    },
    "P3": {
      "project_objective": "Accelerate Qwen4 Q4_K_M MoE prefill and EXL3/Q4 group-aligned dequantization on MI210 gfx90a CDNA2 wave64",
      "implementation_ref": "llama.cpp #36297 (intake-5290) & #35995 (intake-5330) + vLLM #74496/#74827/#75117 & ROCm/vllm #1513 (intake-5292/5335/5336/5367) grounded against ak_gfx90a_reg_dequant_mfma_bench.hip & v12_moe_mmq_mi210.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "MI210 MUL_MAT_ID MMQ computes unused tail J columns on sparsely populated experts and lacks register-direct native Q4_K fragment loads, activations-only LDS, half-width PACK_K loads, and adaptive M-row tiling",
      "operational_change": "Port #35995 compile-time J_dot bounds (step 16 for gfx90a MFMA) + #36297 register-direct native Q4_K/Q5_K fragment loads/persistent CU blocks to experimental v15.2 MMQ, and benchmark #74496/#74827/#75117 group-aligned factored affine dequant, PACK_K loads, and adaptive M-row tiles in AutoKernel",
      "benefit_direction": "Targets +15-25%+ Qwen4 Q4_K_M MoE prefill throughput on MI210 while preserving native ggml layout and bit/KLD parity",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Experimental v15.2 gfx90a build + AutoKernel bench; split across kernel-champion-and-promotion.md and autokernel-akx-program.md",
      "closure_basis": "Closes when gfx90a test-backend-ops parity, VGPR audit, and paired Qwen4 MoE prefill ABBA receipts are filed"
    },
    "P4": {
      "project_objective": "Improve long-context DFlash2 draft SWA occupancy and single-row hybrid -ncmoe Qwen4 expert prefetch accuracy on MI210",
      "implementation_ref": "SGLang #58863 (intake-5291) & #59402/#64085 (intake-5297/5334) grounded against promoted v15.0 HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1 & CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "v15.0 DFlash2 split-KV uses static split heuristics at long windows/small batch without parallel per-row stage-2 combine, and hybrid -ncmoe prefetch uses zero-order routing rather than next-layer hyper-connection mix gated on residency<=25% and rows<=1",
      "operational_change": "Compare #58863 occupancy-scaled n_splits<=128 (capped by cdiv(sw, block_n)) + 32-split per-row stage-2 combine on MI210 DFlash2, and prototype #59402/#64085 HC-aware next-layer prefetch gated on <=25% residency & rows<=1 with cleared stream handoff for hybrid -ncmoe",
      "benefit_direction": "Reduces long-context DFlash2 draft latency and raises hybrid cold-expert precopy hit rate (43%->63% upstream) without hurting verify batches",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental v15.2 gfx90a build; SGLang #47779 already covered in v15.0 (no duplicate box)",
      "closure_basis": "Closes when MI210 parity (max_abs_diff <= 1e-3 / greedy exact) and paired long-context/hybrid ABBA receipts are filed"
    },
    "P5": {
      "project_objective": "Add a middle 6.25 bpw CPU prefill quant tier and make NPS4 CPU affinity + cross-slot MoE routing deterministic",
      "implementation_ref": "llama.cpp #36194/#36488/#36327 (intake-5293/5331/5365), #36505/#36506 (intake-5294/5332), #36556 (intake-5295), INLINE-2 (intake-5326) grounded against INF-70/INF-80/INF-45 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "CPU quant ladder jumps from Q4_K_M to Q8_0 without MXFP6 8x8 repack, MoE-cache CPU-share & draft/MTP pools drop --cpu-mask/--cpu-strict, and per-expert routed-row threshold causes cross-slot nondeterminism",
      "operational_change": "Evaluate MXFP6_E2M3 two-plane 8x8 AVX-512 repack on Cool-48T Zen 5 (+ gfx90a MMVQ screen), and backport #36505/#36506 mask forwarding + #36556 avg-rows tiled MUL_MAT_ID check + CPU cold-expert thread cap sweep below core count",
      "benefit_direction": "Higher CPU prompt speed at 6.25 bpw (KLD 0.01873 < Q6_K) and deterministic NPS4 placement & cross-slot outputs",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Experimental v15.2 Cool-48T Zen 5 build + MI210 hybrid check; 0.00 CU Colab",
      "closure_basis": "Closes when Cool-48T KLD/pp512/tg128 ladder, affinity readback, and 24-pair cross-slot determinism receipts are filed"
    },
    "P6": {
      "project_objective": "Eliminate separate-stream write-head corruption, recover fragmented multi-agent decode throughput, and enforce a one-context KV floor + typed FROST activation tags",
      "implementation_ref": "llama.cpp #36542/#31711 (intake-5318/5344), #36485/#36481/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368), Tundra 9f6f82e2/0aa3b0ac/v0.3.2 (intake-5288/5289/5314/5315/5339) (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Separate KV streams risk write-head corruption across holes and split into many microbatches under uneven retirement; hybrid -ncmoe lacks a one-context KV floor preempting expert residency and typed 72B-verify vs 80B-prompt activation layout tags",
      "operational_change": "Backport #36542 backend-independent stream-head rollback + fragmented #31711 row-list batching (extended to q8_0/q4_0/OARS-KV) + verified #36485/#36514 server fixes; adopt Tundra SharedKvBudget one-context floor + typed K64 activation tags + v0.3.2 32-row reuse/deterministic EP routing (gated on KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1)",
      "benefit_direction": "Prevents silent KV corruption and cuts fragmented multi-agent decode passes up to 11x while protecting FROST/DFlash2 batches from misaddressing",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Experimental v15.2 MI210 + Cool-48T; note #36485 apply() empty-branch defect MUST be fixed before folding",
      "closure_basis": "Closes when stream-head rollback tests, #31711 hole-schedule replay, SharedKvBudget unit tests, and typed activation parity pass"
    },
    "P7": {
      "project_objective": "Shrink Qwen 248K draft LM-head cost via trimmed vocabularies and bring exact filtered sampling inside captured DFlash2/PASTree-16 verify graphs",
      "implementation_ref": "llama.cpp #36562/#31031 (intake-5319/5341) + Tundra PR #96 (intake-5340) + INLINE-2 (intake-5326) grounded against MTP-DRAFTVOCAB-CTXROWS-AB-1 & SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Qwen draft LM heads evaluate 248,320 rows per draft step without unified baked-d2t / runtime-subset precedence, and filtered tree verification lacks an in-graph deterministic Philox Gumbel-max sampler on MI210",
      "operational_change": "Backport #36562 baked d2t + #31031 --spec-draft-vocab (enforcing baked-over-runtime precedence & build-draft-vocab.py 32K/59K corpus lists for Qwen MTP/DFlash2), and prototype Tundra #96 11+11+10-bit radix top-k/min-p/top-p + uint64 fixed-point Philox Gumbel-max inside captured MI210 verify graphs",
      "benefit_direction": "Cuts draft LM-head compute/bandwidth ~7.5x on Qwen 248K vocab and enables high-throughput temperature>0 tree verification with exact replay invariance",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Experimental v15.2 MI210 + Zen 5; 0.00 CU Colab",
      "closure_basis": "Closes when d2t/subset precedence unit tests, Qwen 32K/59K acceptance/tok/s ABBA, and Philox Gumbel-max parity receipt are filed"
    },
    "P8": {
      "project_objective": "Catch sub-Q6 multi-turn tool-calling degradation before deployment and harden orchestrator tool-leak recovery, reasoning effort routing, and fail-closed grammar handling",
      "implementation_ref": "Tundra v0.3.2 LDD (intake-5288), x-space checked-in Qwen4 runs/rubric (intake-5301..5304/5327/5351..5355), llama.cpp #36485/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368) grounded against quant_loopchk.py, llama_server.py, anthropic_compat.py, repl_thinking_budget.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Quant gate lacks strict-argmax LDD certificate + whole-answer flip stability and turn-10+ multi-turn tool-schema/XML-leak/silent-stop fidelity checks; orchestrator does not explicitly salvage thinking-buried calls, test medium/low effort on routine tool turns, classify deterministic grammar rejection separately from transport retry, or normalize Anthropic thinking.type=disabled",
      "operational_change": "Build 3 immediate zero-CU S3 deliverables: (1) strict LDD cert + clean-room EPYC multi-turn tool-call fidelity gate + Q4_K_XL vs GSQ-RCO Q3_K trace audit (zero code copy from unlicensed x-space), (2) tool-leak/silent-stop salvage in _with_tool_parse_retry + routine-tool medium/low effort ablation, (3) deterministic grammar-rejection classification + Anthropic thinking.type=disabled -> reasoning_effort=none & HTTP-400 effort normalization",
      "benefit_direction": "Directly prevents silent agent loop hangs on quantized models and cuts unnecessary high-effort thinking tokens on routine tool turns",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Pure CPU / Python in epyc-orchestrator & epyc-inference-research (0.00 CU); immediately dispatchable by S3; clean-room EPYC fixtures only",
      "closure_basis": "Closes when quant_loopchk + llama_server + anthropic_compat + effort-replay suites pass targeted pytest + ruff"
    },
    "P9": {
      "project_objective": "Adopt act-fast/think-when-needed CUA escalation, visual feature caching, and single-backbone fast/slow serving across disjoint MI210/EPYC tiers",
      "implementation_ref": "SkyCUA arXiv:2612.48821 + repo + audit + HF cards + unified_agent.py/qwen35_engine.py/policy.py/qwen35_fast.py (intake-5298..5300/5345..5349/5363..5364) + SpeedCUA arXiv:2612.41976 (intake-5350) grounded against routing-program.md, harness-program.md, vision_serving.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Orchestrator CUA/delegation loops lack LocalPolicy normalized-entropy/top-2-margin/stall gating, at-most-one background supervisor with 6-intervention/8-step bounded takeover and blocking completion review, pixel-SHA-256 RolloutVisionCache, and a resident llama.cpp DynamicTap/prefix_bidir fast-path prototype",
      "operational_change": "Split cleanly into immediate zero-CU S3 orchestrator work (LocalPolicy gating + SpeedCUA asymmetric supervisor/takeover/blocking-review + RolloutVisionCache pixel-SHA-256 LRU) and local S1/S2 experimental llama.cpp prototype (DynamicTap sparse FP32 action-query-to-image-key attention + prefix_bidir full-attn / causal-GDN fast path sharing one resident backbone)",
      "benefit_direction": "Cuts routine CUA/delegated turn latency ~2-4x while preserving slow-tier accuracy and avoiding repeated screenshot vision encoding",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "S3 orchestrator box is immediate 0.00 CU; S1/S2 llama.cpp resident-backbone prototype runs on experimental v15.2; Colab LoRA training lives in P13",
      "closure_basis": "Closes when S3 offline replay/cache tests pass and S1/S2 DynamicTap/prefix_bidir parity prototype receipt is filed"
    },
    "P10": {
      "project_objective": "Bring Qwen-Audio-4-Live full-duplex architecture and TinyASR streaming language-detection/timestamp/hotword-cache upgrades to the local voice stack",
      "implementation_ref": "Qwen-Audio-4 docs/cards/press (intake-5305..5310) + Apache-2.0 tinyasr-server commits 2e45ef69 & 520e3755 (intake-5323/5324) grounded against src/voice/interax_a2a_adapter.py, src/voice/tinyasr_adapter.py, src/api/routes/voice.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Interax local voice swap lacks independent foreground/background tool registries, standby idle-slot release, explicit TTFA + voice-identity-vs-style evaluation axes, and TinyASR speech-onset lead-in, verbose_json timestamps, TinyLID/TinyPar, and 8-entry LRU hotword-graph cache",
      "operational_change": "Implement the Qwen-Audio-4 architectural spec in Interax voice routes/adapter (zero hosted API dependency) and extend tinyasr_adapter.py + offline comparator with speech-onset lead-in, verbose_json word/segment timestamps, TinyLID + fallback flag, TinyPar paragraphing, and 8-entry LRU compiled hotword-graph cache",
      "benefit_direction": "Raises local full-duplex voice responsiveness and multilingual/hotword accuracy without cloud dependency; prepares features for P14 Colab turn-taking head",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "Pure CPU in epyc-orchestrator (0.00 CU, zero live :9000 whisper.cpp disturbance); immediately dispatchable by S3",
      "closure_basis": "Closes when Interax voice-spec tests, TinyASR onset/timestamp/TinyLID/hotword-LRU comparator tests pass pytest + ruff"
    },
    "P11": {
      "project_objective": "Prevent stale-binding failures on revised facts/long sessions and verify zero secret leakage from coding CLIs wired into epyc-orchestrator",
      "implementation_ref": "RII arXiv:2612.48018 & MIT AryaFayyazi/RII (intake-5321/5356), When Context Changes arXiv:2609.38866 (intake-5357), MIT alesha-pro/telemetry-audit (intake-5322/5361/5362/5369) grounded against src/graph/session_log.py, src/runtime/live_telemetry.py, speech_macos_dryrun_preflight.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Long sessions suffer stale binding when superseded facts remain in history (while RII hurts valid facts on high-gap models and should not replace Interax redirects), and wired coding CLIs lack a paired ON/OFF synthetic .env canary mitmproxy egress audit",
      "operational_change": "Deliver two immediate zero-CU S3 boxes: (1) harness-side resolved-state snapshot / supersession reminder in session_log.py & Interax + label-free user-vs-assistant surprisal gap (>0.5 nats/tok) prescreen & MIT RII offline CPU oracle for INF-59; (2) paired ON/OFF synthetic .env canary + mitmproxy capture & structural-vs-content redaction test suite for epyc-orchestrator CLIs",
      "benefit_direction": "Eliminates stale-binding errors deterministically (40/40 in 5357 Table 21) and closes blind spots in external coding-CLI telemetry egress",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Pure CPU (0.00 CU); split across memory-program.md and engineering-hygiene-backlog.md; immediately dispatchable by S3",
      "closure_basis": "Closes when resolved-snapshot/RII-prescreen tests and synthetic-canary telemetry audit harness pass pytest + ruff"
    },
    "P12": {
      "project_objective": "Advance our two highest-ROI held Colab calibration/routing tracks using exact v0.3.2 K64 blocking and harder Qwen4 reasoning traces",
      "implementation_ref": "Tundra v0.3.2 FP32 K64 down-proj calibration (intake-5288) vs held COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 (d5e5a0938, KLD 0.02996, 2.29 GiB RSS) & COLAB-STOPHARM-PREDICTOR-QWEN4-35B-1 (f27b18608, 3.97% GSM8K savings, 8192-dim L26) + live v15.1 MI210 StopHarm-27B 1.75x/4.94x GO (08779813d, 5d782523b); Colab balance 1,728.01 CU",
      "gap": "Held FROST4 used pre-v0.3.2 down-projection activation blocking (KLD 0.02996), and Qwen4-35B-A3B StopHarm yielded only 3.97% savings on easy GSM8K despite v15.1@1c709ef77b proving bit-exact 297-314 t/s Qwen4 HC-tap runtime and 1.75x wall speedup on StopHarm-27B hard_math",
      "operational_change": "Launch two immediate unblocked S4 Colab pilots (4-7 G4-h combined, ZERO Gemma, 24h Drive checkpointed): (1) recalibrate ONLY FROST4 down projections with FP32 K64 blocks via 2.29 GiB streaming calibrator (promote only if KLD < 0.02996); (2) retrain Qwen4-35B-A3B L26 StopHarm predictor on harder MATH-500, AIME, and code traces",
      "benefit_direction": "Directly tests whether FROST4 beats 0.02996 KLD and unlocks real thinking-token savings on Qwen4 hard traces over the already-staged v15.1 runtime hook",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Operator-approved Colab INF-89 (Dec 8 decision); budget 1-3 + 3-4 = 4-7 G4-h (~50-85 CU out of 1,728.01 CU remaining); ZERO Gemma",
      "closure_basis": "Closes when SHA-256-verified FROST4 metadata + StopHarm weights/certified thresholds + held-out receipts are archived in epyc-inference-research"
    },
    "P13": {
      "project_objective": "Train a GGUF-exportable dual-speed fast-action LoRA + 8 latent thinking slots on a frozen local Qwen VLM backbone",
      "implementation_ref": "SkyCUA arXiv:2612.48821, Accio-Lab/SkyCUA-27B & SkyCUA-Data (Apache-2.0, 147,134 screenshots), docs/runbook.md (intake-5298..5300/5345..5348); Colab balance 1,728.01 CU",
      "gap": "Local CUA/UFH stack has no frozen-backbone single-pass fast-action head distilled from slow-teacher pre-action hidden states",
      "operational_change": "Run a checkpointed single-GPU Colab pilot (8-16 G4-h, ZERO Gemma) starting with a verified SkyCUA-Data subset on frozen Qwen3.8-27B (or 9B first-pass smoke per steering #24), distilling pre-action hidden states (cosine + 0.1 smooth-L1) into 8 learned latent slots + LoRA r=64 + spatial heads with agreement/refusal/KLD verification",
      "benefit_direction": "Produces a ~2.5%-overhead fast-action policy head enabling 4x faster routine GUI/agent steps while keeping the frozen backbone intact",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Operator-approved Colab INF-89 (Dec 8 decision); budget 8-16 G4-h (~100-200 CU); checkpoint every stage within 24h; ZERO Gemma",
      "closure_basis": "Closes when SHA-256-verified GGUF-compatible LoRA/slots/heads + held-out agreement/latency/KLD receipt are archived"
    },
    "P14": {
      "project_objective": "Train a lightweight 4-class semantic turn-taking classifier (hesitation, backchannel, added_input, interruption) for local Interax full-duplex voice",
      "implementation_ref": "Qwen-Audio-4-Live semantic turn-taking spec (intake-5305/5306) + TinyASR onset/EOU features (intake-5323/5324) grounded against src/voice/interax_a2a_adapter.py & tinyasr_adapter.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "Local voice cascade relies on acoustic VAD/EOU heuristics that cannot semantically separate hesitation, backchannel, added input, and deliberate interruption",
      "operational_change": "Train a small 4-class classifier head on frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/timing features on single-GPU Colab (2-4 G4-h, ZERO Gemma) with calibrated false-interruption thresholds for shadow inference in Interax",
      "benefit_direction": "Brings Qwen-Audio-4-Live-class semantic turn-taking to our 100% local voice stack at negligible added latency",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Operator-approved Colab INF-89 (Dec 8 decision); budget 2-4 G4-h (~25-50 CU); ZERO Gemma",
      "closure_basis": "Closes when SHA-256-verified classifier weights, calibrated thresholds, and per-class accuracy / false-interruption receipt are archived"
    },
    "P15": {
      "project_objective": "Test whether pointwise-clipped FKL improves on our promoted SDPO (lam=1) without triggering 25x-450x terminal loops, and measure warm-started TanPC relaxation cost on Qwen3-0.6B",
      "implementation_ref": "Clipped-SD arXiv:2612.50068 (intake-5320), OPSD Failure Dynamics arXiv:2609.38995 (intake-5358), Moving Away to Think More arXiv:2611.38946 (intake-5359), ScalingPCtoLLMs arXiv:2612.49276 + config.sh (intake-5311..5313/5360); promoted COLAB-SDPO-LORA-STACK-PILOT-1 (5ca0e19dc)",
      "gap": "Clipped-FKL boosts early reasoning (+8.4pp) via anti-aligned gradient reversal even on nonsense teacher text but causes 25x-450x terminal repetition loops; TanPC matches BP perplexity on Qwen3-0.6B at 11.9x cost (~85.6 steps) and warm-start speedup is unmeasured",
      "operational_change": "Sequence cleanly: (1) immediate zero-CU S3 prep adding 5358 Table-2 terminal-loop detector, 5320 K0 disagreement telemetry, and 5359 nonsense-teacher control + 106-word lexicon rescoring on archived SDPO rollouts; (2) Colab S4 ablation pitting clipped-FKL (tau=0.05 + late decay + nonsense control) vs promoted SDPO (lam=1) + P12 guard on Qwen3-4B-Instruct-2507 (3-4 G4-h); (3) low-medium Colab S4 clean-room Qwen3-0.6B cold vs warm-started TanPC + FP32 displacement buffer timing/PPL probe (2-3 G4-h)",
      "benefit_direction": "Guards our SDPO training pipeline against terminal-loop collapse while empirically resolving whether clipped suppression or warm-started PC warrant promotion",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Prep box is 0.00 CU immediate S3; Colab pilots total 5-7 G4-h (~65-85 CU, ZERO Gemma); clean-room TanPC implementation (unlicensed repo)",
      "closure_basis": "Closes when S3 loop/telemetry prep passes pytest and both Colab ablation receipts are archived in epyc-inference-research"
    },
    "M1": {
      "project_objective": "Preserve zero duplicate Colab or MI210 spend on already-closed jobs (#22, #23) and keep conditional/held jobs (#30-#33) at 0.00 CU until triggered",
      "implementation_ref": "progress/2027-01/2027-01-02-s4-colab.md (025ca3aad BIFOCAL v3 Colab GO, 5ca0e19dc SDPO 27B Colab GO 80/80 P12 guards, 5d782523b StopHarm-27B GO) & progress/2027-01/2027-01-02-s1.md (08779813d EIR@dfa77caee6: BIFOCAL v3 MI210 Stage-B NO-GO AL -10.46%, SDPO 27B MI210 HOLD 16/24 -20.2% speed)",
      "gap": "Operator steering #22 and #23 were both completed on Colab overnight AND just assayed on MI210 in 08779813d (BIFOCAL v3 Stage-B NO-GO; SDPO-LoRA 27B HOLD keep off default-on), and #30 conditional LoRA rank check is moot while forgetting=0 (80/80 Colab / 38/40 MI210 guards); #31-#33 remain conditional/held",
      "operational_change": "Keep all standing holds/blocks (#31-#33) at 0.00 CU, record #22/#23 as completely closed end-to-end (Colab + live MI210 assay in EIR@dfa77caee6, zero duplicate Colab or MI210 task), and hold #30 at 0.00 CU unless future SDPO runs show forgetting",
      "benefit_direction": "Saves ~69+ CU of duplicate Colab compute and avoids redundant MI210 benchmark time while guaranteeing zero drop of any conditional trigger",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "0.00 CU monitor only; re-open #30 only if future SDPO run fails P12 retention; re-open #31 only if NativeMapperV3 underperforms locally",
      "closure_basis": "Closed at Stage 4 as durable tracking ledger in .research-session.json and colab-training-program.md"
    },
    "M2": {
      "project_objective": "Track secondary hardware-specific kernel mechanisms gated behind primary P1/P3/P5/P6 measurements",
      "implementation_ref": "SGLang #57820 (intake-5333), llama.cpp #36327 (intake-5365), Tundra #92 (intake-5339), INLINE-2 32 MiB PCIe relay (intake-5326), FP32 displacement LoRA accumulator hygiene (intake-5311) (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "gap": "gfx950 FP8 KV fold (#57820), split-graph eviction under OOM (#92), and 4-GPU PCIe-3.0 32 MiB relay buffers require live MI210 bottlenecks before justifying custom C++/HIP ports; RidgeAccumulator already uses FP32 next to bf16",
      "operational_change": "Monitor until P3/P5/P6 measurements establish a live bottleneck or upstream merges settle; confirm FP32 accumulator invariant stays intact on bf16 LoRA trainers",
      "benefit_direction": "Prevents speculative C++/HIP kernel churn while preserving exact trigger conditions",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "0.00 CU monitor only; promote to task only if P5 MXFP6 passes KLD or dual-MI210 layer-split prefill shows PCIe relay bottleneck",
      "closure_basis": "Closed at Stage 4 with explicit promotion triggers"
    },
    "M3": {
      "project_objective": "Avoid duplicating already-landed v15.0 kernels (#47779) and track open-weight successors to API-only Qwen-Audio-4",
      "implementation_ref": "SGLang #47779 (intake-5296, covered by k_rms_norm_mul_rope_multi_256 & k_sigmoid_mul_strided_3d_vec4_f32 in v15.0@bc695d6a00) & Qwen-Audio-4 API series (intake-5305..5310)",
      "gap": "Both #47779 mechanisms are already live in promoted v15.0; Qwen-Audio-4 has no open weights yet",
      "operational_change": "Record #47779 as already_covered in KB (zero duplicate kernel task) and benchmark open-weight full-duplex/TTS releases against the P10 Qwen-Audio-4 spec",
      "benefit_direction": "Zero redundant engineering while keeping an objective local benchmark bar",
      "owner": "handoffs/active/speech-and-multimodal.md",
      "execution_conditions": "0.00 CU monitor only",
      "closure_basis": "Closed at Stage 4"
    },
    "M4": {
      "project_objective": "Gate secondary RL/decoding proposals behind P13 (SkyCUA) and P15 (Clipped-SD vs SDPO) pilot outcomes",
      "implementation_ref": "arXiv:2611.38946 (intake-5359) Teacher Reversal Alignment & Modified Budget Forcing + SpeedCUA arXiv:2612.41976 (intake-5350) alternating self-play RL",
      "gap": "Secondary RL objectives should not dilute Colab CU budget before P13 and P15 measure baseline gain against promoted SDPO (lam=1)",
      "operational_change": "Hold at 0.00 CU until P13 and P15 receipts return; open follow-on Colab box only if Clipped-SD shows unmitigated loop collapse or SpeedCUA fast/slow pair needs joint RL",
      "benefit_direction": "Preserves Colab budget discipline (1,728.01 CU balance)",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "0.00 CU monitor only",
      "closure_basis": "Closed at Stage 4 with explicit post-P13/P15 trigger"
    },
    "K1": {
      "project_objective": "Log all input and expansion KB re-encounters cleanly without creating duplicate intake IDs",
      "implementation_ref": "Unbounded scan across 5,247 URLs / 2,111 arXiv IDs in epyc-root@08779813d",
      "gap": "Input URL Tundra/releases/tag/v0.3.1 matches intake-5209, and Wave-0 x-space expansion links ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF & ggml-org/Qwen4-35B-A3B-GGUF match intake-3629 & intake-3434",
      "operational_change": "Preserve concise reencounter_notes on w0_tundra_v032 for intake-5209 and record all 3 KB duplicates in .research-session.json without allocating duplicate IDs",
      "benefit_direction": "Maintains 100% deduplicated KB hygiene",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Applied atomically at Stage 4",
      "closure_basis": "Closed at Stage 4 upon intake_index append and validate_intake exit 0"
    },
    "K2": {
      "project_objective": "Archive all 84 deeply dived entries (5286..5369 across 37 workers, 3 waves to saturation), 3 quarantined inlines, and cryptographic audit receipts",
      "implementation_ref": "quality-report.json (e20ae2f6b050751b), sc76_audit_summary.json (93ddebb2af8cc970), 37 stage2/*.md reports",
      "gap": "Stage-4 archival requires durable Markdown deep-dives, intake digest, anchor marks, and reconciled .research-session.json",
      "operational_change": "Append 84 entries into part-5001-5500.yaml, archive 37 .md dives + README.md + stage3-plan.md under research/deep-dives/intake-20270102-jan02/, run validate_intake --check-anchors --write-marks and intake_dive_digests.py",
      "benefit_direction": "Guarantees full provenance, wiki discoverability, and zero-waiver reproducibility",
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "execution_conditions": "Applied atomically at Stage 4 after operator plan approval",
      "closure_basis": "Closed at Stage 4 upon verified serialized push and :8100 hub refresh"
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "SC-01",
      "source_ref": "intake-5286,5287,5328,5329,5366",
      "implementation_ref": "llama.cpp@bc695d6a00 / 1c709ef77b common.cuh:813 ggml_cuda_mad & fattn-vec.cuh:25 ggml_cuda_fattn_dot2_nv + AutoKernel gfx90a_asm_surface.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P1: KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Audit promoted `v15.0@bc695d6a00` / staged `v15.1@1c709ef77b` (`common.cuh:813` `ggml_cuda_mad`, Wave-10C `fattn-vec.cuh:25` `ggml_cuda_fattn_dot2_nv`, `mmq-vec-dot.cuh`) and AutoKernel `gfx90a` HIP generators (`INF-06`) for opaque `asm(\"v_dot2_f32_f16\")` wait-state hazards (`#36509`/`#36511`/`#33303`, `intake-5286`/`5287`/`5329`); execute `thelittlefireman#38` (`intake-5366`) same-symbol ROCm 6.2 MI210 IR/ISA/VGPR-spill + `test-backend-ops FLASH_ATTN_EXT` verification comparing `__builtin_amdgcn_fdot2` vs per-callsite template flag `ggml_cuda_mad<use_builtin>` across `fattn-vec`, `fattn-tile` D128/D256, and MMQ on experimental `v15.2`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P1-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-02",
      "source_ref": "intake-5288,5289,5325,5337,5338",
      "implementation_ref": "Tundra v0.3.2 HARDWARE.md (intake-5337) & qwen4-35b-a3b.md (intake-5338) & INLINE-1 (intake-5325) grounded against docs/runbooks/web-model-cards-post-v14-sprint-prep.md & data/serving_scoreboard.json (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P2: DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "[non-inference] Implement Daniele's presentation steering (`Tundra v0.3.2` `HARDWARE.md` & `qwen4-35b-a3b.md`, `intake-5325`/`5337`/`5338`): build a receipt-driven release-notes and hardware-budget table generator anchored on our single-hardware identity (`MI210 + Zen 5 EPYC 9655 with 1.13 TB DDR5`) emitting reproducible MI210-only, EPYC+RAM-only, and MI210+EPYC split tables (`how much fits` per quant + KV dtype, `all experts resident` vs `partial residency` GPU expert counts, prefill, plain vs DFlash2 first/median tok/s, peak memory, and one-line determinism headline) directly from existing verified benchmark receipts",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P2-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/engineering-hygiene-backlog.md."
    },
    {
      "scan_id": "SC-03",
      "source_ref": "intake-5290,5330",
      "implementation_ref": "llama.cpp #36297 (intake-5290) & #35995 (intake-5330) + vLLM #74496/#74827/#75117 & ROCm/vllm #1513 (intake-5292/5335/5336/5367) grounded against ak_gfx90a_reg_dequant_mfma_bench.hip & v12_moe_mmq_mi210.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P3: KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1",
      "consumer": "handoffs/active/kernel-champion-and-promotion.md",
      "application": "[inference] Port MIT `llama.cpp #35995` (`intake-5330`, compile-time `J_dot` column bounds `j_lo`/`j_hi`/`J` with uniform wave break aligned to step `16` for `gfx90a` MFMA) and `#36297` (`intake-5290`, register-direct native `Q4_K`/`Q5_K` fragment loads, activations-only LDS, persistent CU blocks, and fused gate/up GLU) onto experimental `v15.2` MI210 `MUL_MAT_ID` prefill (preserving native ggml layout, Stream-K fixup full path, and VGPR isolation per `skip_cols` instantiation)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P3-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/kernel-champion-and-promotion.md."
    },
    {
      "scan_id": "SC-04",
      "source_ref": "intake-5292,5335,5336,5367",
      "implementation_ref": "llama.cpp #36297 (intake-5290) & #35995 (intake-5330) + vLLM #74496/#74827/#75117 & ROCm/vllm #1513 (intake-5292/5335/5336/5367) grounded against ak_gfx90a_reg_dequant_mfma_bench.hip & v12_moe_mmq_mi210.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P3: KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1",
      "consumer": "handoffs/active/autokernel-akx-program.md",
      "application": "[inference] Extract and benchmark Apache-2.0 `vLLM #74496`/`#74827`/`#75117` and `ROCm/vllm #1513` (`intake-5292`/`5335`/`5336`/`5367`) principles inside AutoKernel (`INF-06`/`INF-80`) on MI210 `gfx90a` wave64: (a) group-aligned factored affine dequantization (`sc*(sum a_k q_k - zp*sum a_k)`) and bias-corrected FP16/BF16 nibble unpack in `RegDequant_VGPR`; (b) half-width `PACK_K` byte-interleaved K loads with aligned/offset/tail dispatch guards; and (c) adaptive routed M-row tile sizing (full/half/quarter with floor 16) keeping native `EXL3` trellis parity distinct from affine nibble dispatch",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P3-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/autokernel-akx-program.md."
    },
    {
      "scan_id": "SC-05",
      "source_ref": "intake-5291",
      "implementation_ref": "SGLang #58863 (intake-5291) & #59402/#64085 (intake-5297/5334) grounded against promoted v15.0 HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1 & CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P4: KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Evaluate Apache-2.0 `SGLang #58863` (`intake-5291`) long-window draft SWA split-KV scheduling against promoted `v15.0` `HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1` on MI210 `gfx90a`: compare occupancy-scaled `n_splits = min(128, max(16, 128 // max(1, bs*hkv)))` bounded by `min(n_splits, cdiv(sw, block_n))` (excluding MLA heads and windows `<=2048`) plus per-output-row parallel 32-split stage-2 combine at 32K\u201364K prefixes",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P4-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-06",
      "source_ref": "intake-5297,5334",
      "implementation_ref": "SGLang #58863 (intake-5291) & #59402/#64085 (intake-5297/5334) grounded against promoted v15.0 HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1 & CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P4: KRN-HIP-HC-EXPERT-PRECOPY-GATE-1",
      "consumer": "handoffs/active/cpu-decode-roofline-program.md",
      "application": "[inference] Port Apache-2.0 `SGLang #59402` + `#64085` (`intake-5297`/`5334`) hyper-connection-aware next-layer expert precopy into experimental `v15.2` MI210 hybrid `-ncmoe` serving (`Qwen4-35B-A3B` / `DS41F`): apply layer `l+1` FFN hyper-connection mix to layer `l` residual streams on a side stream, gated strictly on expert residency `<=25%` and single-row decode (`rows <= 1`, skipping speculative multi-row verify) with explicit consume-and-clear per-step stream handoff guard",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P4-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/cpu-decode-roofline-program.md."
    },
    {
      "scan_id": "SC-07",
      "source_ref": "intake-5293,5331,5365",
      "implementation_ref": "llama.cpp #36194/#36488/#36327 (intake-5293/5331/5365), #36505/#36506 (intake-5294/5332), #36556 (intake-5295), INLINE-2 (intake-5326) grounded against INF-70/INF-80/INF-45 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P5: CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[inference] Evaluate MIT `llama.cpp #36194` + `#36488` (`intake-5293`/`5331`) `MXFP6_E2M3` (`6.25 bpw`, two-plane low-4 + high-2 layout, x86 8x8 AVX-512 repack, `0xFF` E8M0 NaN parity) on `Cool-48T` Zen 5 EPYC (`pp512`/`tg128`/KLD vs `Q4_K_M`/`Q6_K`/`Q8_0`), and screen `#36327` (`intake-5365`) LUT-free integer-unpack `dp4a` MMVQ decode feasibility on MI210 `gfx90a`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P5-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-08",
      "source_ref": "intake-5294,5295,5326,5332",
      "implementation_ref": "llama.cpp #36194/#36488/#36327 (intake-5293/5331/5365), #36505/#36506 (intake-5294/5332), #36556 (intake-5295), INLINE-2 (intake-5326) grounded against INF-70/INF-80/INF-45 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P5: CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1",
      "consumer": "handoffs/active/numa-placement-and-contention.md",
      "application": "[inference] Backport MIT `llama.cpp #36505`/`#36506` (`intake-5294`/`5332`, forwarding `--cpu-mask`/`--cpu-strict` to MoE-cache CPU-share pool, initializing draft/MTP threadpools from draft cpuparams, and routing all-generation MTP ubatches to decode pool) and `#36556` (`intake-5295`, average-rows-per-expert tiled CPU `MUL_MAT_ID` selection for cross-slot determinism) onto experimental `v15.2`, paired with an NPS4 Zen 5 CPU cold-expert thread-cap sweep below total core count (`intake-5326`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P5-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/numa-placement-and-contention.md."
    },
    {
      "scan_id": "SC-09",
      "source_ref": "intake-5316,5317,5318,5342,5343,5344,5368",
      "implementation_ref": "llama.cpp #36542/#31711 (intake-5318/5344), #36485/#36481/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368), Tundra 9f6f82e2/0aa3b0ac/v0.3.2 (intake-5288/5289/5314/5315/5339) (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P6: KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Backport onto experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36542` (`intake-5318`) backend-independent physical stream-head rollback fix across ALL KV types + Flash Attention row-list batching across nonadjacent KV streams replayed on the `#31711` (`intake-5344`) uneven-retirement schedule and extended to `q8_0`/`q4_0`/OARS-KV eligibility; and (b) verified server-side `#36485` (`intake-5316`/`5342` fixing the PR's empty `apply()` mask-failure branch before fold!) + `#36514`/`#32321`/`#32332` (`intake-5317`/`5343`/`5368`) `/v1/messages` thinking-disabled & HTTP-400 effort rejection",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P6-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-10",
      "source_ref": "intake-5288,5289,5314,5315,5339",
      "implementation_ref": "llama.cpp #36542/#31711 (intake-5318/5344), #36485/#36481/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368), Tundra 9f6f82e2/0aa3b0ac/v0.3.2 (intake-5288/5289/5314/5315/5339) (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P6: KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1",
      "consumer": "handoffs/active/kv-cache-program.md",
      "application": "[inference] Adopt MIT `Tundra` unreleased/v0.3.2 memory & activation-safety contracts on experimental `v15.2` (`gate: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1`): (a) `9f6f82e2` (`intake-5314`) `SharedKvBudget` sizing KV cells from measured free HBM minus pending expert+scratch with a strict one-context floor preempting expert residency for MI210 `-ncmoe`; and (b) `0aa3b0ac` + `v0.3.2` (`intake-5288`/`5289`/`5315`) typed K64 activation layout tags (`72 B` verify vs `80 B` prompt) validated host+device before dispatch, 32-row decoded-fragment prompt reuse, deterministic EP/non-timing-dependent CPU prefill routing, and fail-fast routed-LoRA rejection on FROST packs",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P6-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/kv-cache-program.md."
    },
    {
      "scan_id": "SC-11",
      "source_ref": "intake-5319,5326,5340,5341",
      "implementation_ref": "llama.cpp #36562/#31031 (intake-5319/5341) + Tundra PR #96 (intake-5340) + INLINE-2 (intake-5326) grounded against MTP-DRAFTVOCAB-CTXROWS-AB-1 & SPEC-TUNDRA-PASTREE16-AND-INVARIANCE-1 (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P7: SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1",
      "consumer": "handoffs/active/speculative-decoding.md",
      "application": "[inference] Backport and evaluate two speculative-decoding upgrades on experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36562` baked `d2t` + `#31031` runtime `--spec-draft-vocab` (`intake-5319`/`5341`, enforcing baked-over-runtime precedence, `SET_ROWS` post-softcap scatter, and `build-draft-vocab.py` 32K/59K Qwen corpus lists on `248,320`-vocab MTP & DFlash2); and (b) MIT `Tundra #96` (`intake-5340`) GPU-native 11+11+10-bit radix `top_k`/`min_p`/`top_p` + 44-bit uint64 fixed-point Philox Gumbel-max sampling inside captured DFlash2/PASTree-16 verify graphs",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P7-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/speculative-decoding.md."
    },
    {
      "scan_id": "SC-12",
      "source_ref": "intake-5288,5301..5304,5327,5351..5355",
      "implementation_ref": "Tundra v0.3.2 LDD (intake-5288), x-space checked-in Qwen4 runs/rubric (intake-5301..5304/5327/5351..5355), llama.cpp #36485/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368) grounded against quant_loopchk.py, llama_server.py, anthropic_compat.py, repl_thinking_budget.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P8: QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1",
      "consumer": "handoffs/active/quantization-and-low-bit.md",
      "application": "[non-inference] Upgrade the zero-CU quant-eval harness (`quant_loopchk.py` + `spec_dist_gate.py`, `0.00 CU`, clean-room EPYC-owned fixtures \u2014 zero code copy from unlicensed `x-space`): (a) add MIT `Tundra v0.3.2` (`intake-5288`) strict-argmax-certificate LDD (certifying unchanged top token only when every row is strictly inside exact argmax bound) + whole-answer top-token stability; (b) add turn-10+ multi-turn tool-call fidelity metrics (schema-valid rate/turn, leaked `<function=...>` XML, tool calls buried in thinking, silent `finish_reason=stop`, and gate-file-touch audit inspired by `x-space` `intake-5353`); and (c) record checked-in Qwen4 `UD-Q4_K_XL` (`91/100`, `92/2723` tool errors) vs `GSQ-RCO Q3_K-ngram-BF16` (`90/100`, `132/3037` tool errors, `intake-5351`..`5355`) as reference baselines for our local stock `Q4_K_M` vs dynamic `UD-Q4_K_XL` / `FROST` / `OARS-KV` gate",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P8-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/quantization-and-low-bit.md."
    },
    {
      "scan_id": "SC-13",
      "source_ref": "intake-5301,5327,5351..5355",
      "implementation_ref": "Tundra v0.3.2 LDD (intake-5288), x-space checked-in Qwen4 runs/rubric (intake-5301..5304/5327/5351..5355), llama.cpp #36485/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368) grounded against quant_loopchk.py, llama_server.py, anthropic_compat.py, repl_thinking_budget.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P8: ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1",
      "consumer": "handoffs/active/routing-program.md",
      "application": "[non-inference] Harden `epyc-orchestrator` tool-call resilience and routine-tool effort routing (`0.00 CU`): (a) extend `LlamaServerBackend._with_tool_parse_retry` (`src/backends/llama_server.py`) with typed detection and bounded salvage/retry for leaked `<function=...>` XML in plain text, tool calls buried inside `<think>` blocks, and silent `finish_reason=stop` on tool-required turns (`intake-5327`); and (b) add an offline trace replay + default-off `non_ds41f_reasoning_effort` (`src/backends/repl_thinking_budget.py`) policy testing `medium`/`low` reasoning effort on routine tool calls vs `high` (measuring thinking-token reduction vs execution accuracy paired with StopHarm)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P8-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/routing-program.md."
    },
    {
      "scan_id": "SC-14",
      "source_ref": "intake-5316,5317,5342,5343,5368",
      "implementation_ref": "Tundra v0.3.2 LDD (intake-5288), x-space checked-in Qwen4 runs/rubric (intake-5301..5304/5327/5351..5355), llama.cpp #36485/#36514/#32321/#32332 (intake-5316/5317/5342/5343/5368) grounded against quant_loopchk.py, llama_server.py, anthropic_compat.py, repl_thinking_budget.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P8: ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Harden `epyc-orchestrator` grammar-error and Anthropic thinking/effort protocol handling (`0.00 CU`, `intake-5316`/`5317`/`5342`/`5343`/`5368`): (a) classify deterministic `llguidance` grammar/schema rejection before endpoint failure accounting or fallback retry in `src/backends/llama_wire/results.py` & `llama_server.py` (preventing mid-stream fallback splice or silent unconstrained pass-through); and (b) map `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` (overriding `output_config.effort` for Qwen4 while honoring explicit `enable_thinking` and returning HTTP 400 on rejected effort levels per `#32332`) in `src/api/routes/anthropic_compat.py`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P8-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-15",
      "source_ref": "intake-5298..5300,5348,5350,5363",
      "implementation_ref": "SkyCUA arXiv:2612.48821 + repo + audit + HF cards + unified_agent.py/qwen35_engine.py/policy.py/qwen35_fast.py (intake-5298..5300/5345..5349/5363..5364) + SpeedCUA arXiv:2612.41976 (intake-5350) grounded against routing-program.md, harness-program.md, vision_serving.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P9: UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1",
      "consumer": "handoffs/active/harness-program.md",
      "application": "[non-inference] Implement zero-CU `SkyCUA` + `SpeedCUA` (`intake-5298`..`5300`/`5348`/`5350`/`5363`, Apache-2.0) orchestration primitives in `epyc-orchestrator`: (a) `LocalPolicy` deterministic escalation gating (`gate_scores`: max of `1 - top2_margin`, normalized op entropy, normalized spatial entropy, default `entropy_threshold=0.8` + stall detector) and `SpeedCUA` asymmetric escalation contract (at-most-one in-flight background supervisor merged at fast decision boundaries, takeover after 6 consecutive interventions bounded to 8 steps with handback observation, short-plan handoff across disjoint MI210/EPYC tiers, and blocking completion verifier rejecting exit-code-only success); and (b) frozen-encoder `RolloutVisionCache` LRU keyed on pixel SHA-256 + encoder version plus fast/native/dual timing accounting",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P9-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/harness-program.md."
    },
    {
      "scan_id": "SC-16",
      "source_ref": "intake-5298,5299,5348,5349,5364",
      "implementation_ref": "SkyCUA arXiv:2612.48821 + repo + audit + HF cards + unified_agent.py/qwen35_engine.py/policy.py/qwen35_fast.py (intake-5298..5300/5345..5349/5363..5364) + SpeedCUA arXiv:2612.41976 (intake-5350) grounded against routing-program.md, harness-program.md, vision_serving.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P9: KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[inference] Prototype the Apache-2.0 `SkyCUA` (`intake-5298`/`5299`/`5348`/`5349`/`5364`) single-resident-backbone multimodal serving mechanics in experimental `llama.cpp` (`mtmd` / `qwen35`) on MI210 `gfx90a` and Zen 5 EPYC (rejecting FP8-KV-only gating on `gfx90a`): (a) `DynamicTap` sparse FP32 action-query-to-image-key raw attention-logit extraction without duplicating backbone weights; (b) `prefix_bidir` full-attention bidirectional prefill over 8 latent slots + action slot paired with causal GDN FP32 recurrent state; and (c) cross-turn visual-embedding LRU reuse benchmarked on `Qwen3.8-27B`/`Qwen3-VL`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P9-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-17",
      "source_ref": "intake-5305..5310,5323,5324",
      "implementation_ref": "Qwen-Audio-4 docs/cards/press (intake-5305..5310) + Apache-2.0 tinyasr-server commits 2e45ef69 & 520e3755 (intake-5323/5324) grounded against src/voice/interax_a2a_adapter.py, src/voice/tinyasr_adapter.py, src/api/routes/voice.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P10: SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1",
      "consumer": "handoffs/active/speech-and-multimodal.md",
      "application": "[non-inference] Extend `epyc-orchestrator` local voice stack (`0.00 CU`, zero live `:9000` disturbance): (a) wire the `Qwen-Audio-4-Live` (`intake-5305`..`5310`) local architectural spec into `src/voice/interax_a2a_adapter.py` & `src/api/routes/voice.py` (independent foreground/background tool registries, mid-task add/modify/progress/cancel operation IDs, standby idle-slot release mode, independent TTFA instrumentation, and voice-identity-vs-style evaluation axes); and (b) extend `src/voice/tinyasr_adapter.py` & `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `tinyasr-server` `2e45ef69`/`520e3755` (`intake-5323`/`5324`) real speech-onset lead-in retention, `verbose_json` word/segment timestamps, `TinyLID` language detection + fallback flag, `TinyPar` post-turn paragraphing, and 8-entry LRU compiled hotword-graph cache with non-content cache telemetry",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P10-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/speech-and-multimodal.md."
    },
    {
      "scan_id": "SC-18",
      "source_ref": "intake-5321,5356,5357",
      "implementation_ref": "RII arXiv:2612.48018 & MIT AryaFayyazi/RII (intake-5321/5356), When Context Changes arXiv:2609.38866 (intake-5357), MIT alesha-pro/telemetry-audit (intake-5322/5361/5362/5369) grounded against src/graph/session_log.py, src/runtime/live_telemetry.py, speech_macos_dryrun_preflight.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P11: MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1",
      "consumer": "handoffs/active/memory-program.md",
      "application": "[non-inference] Implement zero-CU updated-fact adherence controls (`0.00 CU`; explicitly declining RII/attention-routing for Interax mid-flight redirects in favor of deterministic snapshots per `intake-5357` Table 21 40/40): (a) add harness-side resolved-state snapshot / current-value supersession reminder to `epyc-orchestrator/src/graph/session_log.py` (`check_supersession`) & Interax detached snapshots plus CICM-style operational-history / deferred-log eval fixtures (`intake-5357`); and (b) add MIT `AryaFayyazi/RII` (`intake-5321`/`5356`) label-free user-vs-assistant surprisal-gap (`>0.5 nats/tok`) admission prescreen and dense/sparse offline CPU oracle to `INF-59` (`inf59_calkv_control_eval.py`)",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P11-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/memory-program.md."
    },
    {
      "scan_id": "SC-19",
      "source_ref": "intake-5322,5361,5362,5369",
      "implementation_ref": "RII arXiv:2612.48018 & MIT AryaFayyazi/RII (intake-5321/5356), When Context Changes arXiv:2609.38866 (intake-5357), MIT alesha-pro/telemetry-audit (intake-5322/5361/5362/5369) grounded against src/graph/session_log.py, src/runtime/live_telemetry.py, speech_macos_dryrun_preflight.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P11: SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1",
      "consumer": "handoffs/active/engineering-hygiene-backlog.md",
      "application": "[non-inference] Port MIT `alesha-pro/telemetry-audit` (`intake-5322`/`5361`/`5362`/`5369`) paired ON/OFF synthetic `.env` canary + `mitmproxy` egress-capture & failure-inclusive accounting methodology into an `epyc-orchestrator` CLI security audit harness (complementing `ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1` & `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`): verify per-sink allowlists, positive-control canary detection, and separation of content redaction (`is_redacted=1`) from structural telemetry across coding CLIs wired into `orch run`",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P11-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/engineering-hygiene-backlog.md."
    },
    {
      "scan_id": "SC-20",
      "source_ref": "intake-5320,5358,5359",
      "implementation_ref": "Clipped-SD arXiv:2612.50068 (intake-5320), OPSD Failure Dynamics arXiv:2609.38995 (intake-5358), Moving Away to Think More arXiv:2611.38946 (intake-5359), ScalingPCtoLLMs arXiv:2612.49276 + config.sh (intake-5311..5313/5360); promoted COLAB-SDPO-LORA-STACK-PILOT-1 (5ca0e19dc)",
      "mechanism": "P15: COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[non-inference] Zero-CU `colab_prep` instrumentation (`0.00 CU`; prereq unblocking `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): add `arXiv:2609.38995` (`intake-5358`) Table-2 terminal-loop-rate detector (period 2\u201350, `>=3` periods, `>=30` tokens reaching EOS), `arXiv:2612.50068` (`intake-5320`) offline disagreement diagnostics (`K0`, trigger rate at `tau=0.05`, `G_sup`, top-20%-entropy share), and `arXiv:2611.38946` (`intake-5359`) 227-token nonsense-teacher control + 106-word lexicon shift telemetry to `scripts/colab_prep/colab_stablereinforce_tam_vs_sdpo.py` and rescore archived SDPO rollouts offline",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P15-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-21",
      "source_ref": "intake-5288,epyc-root@d5e5a0938",
      "implementation_ref": "Tundra v0.3.2 FP32 K64 down-proj calibration (intake-5288) vs held COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 (d5e5a0938, KLD 0.02996, 2.29 GiB RSS) & COLAB-STOPHARM-PREDICTOR-QWEN4-35B-1 (f27b18608, 3.97% GSM8K savings, 8192-dim L26) + live v15.1 MI210 StopHarm-27B 1.75x/4.94x GO (08779813d, 5d782523b); Colab balance 1,728.01 CU",
      "mechanism": "P12: COLAB-FROST4-V032-FP32-RECALIB-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`1\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): recalibrate ONLY the `FROST4` down projections of frozen `Qwen4-35B-A3B` using `Tundra v0.3.2` (`intake-5288`) FP32 activation blocks of 64 matching the decoder via our proven `2.29 GiB` streaming calibrator (`EIR@edf5ed651`); promote NOTHING unless held-out logit KLD strictly beats our held `FROST4` checkpoint (`0.02996`, `d5e5a0938`), exporting SHA-256-verified codebook metadata + calibration stats for MI210/EPYC LDD/tool-fidelity validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P12-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-22",
      "source_ref": "epyc-root@f27b18608,epyc-root@5d782523b,epyc-root@08779813d",
      "implementation_ref": "Tundra v0.3.2 FP32 K64 down-proj calibration (intake-5288) vs held COLAB-FROST-CALIBRATE-QWEN4-PILOT-1 (d5e5a0938, KLD 0.02996, 2.29 GiB RSS) & COLAB-STOPHARM-PREDICTOR-QWEN4-35B-1 (f27b18608, 3.97% GSM8K savings, 8192-dim L26) + live v15.1 MI210 StopHarm-27B 1.75x/4.94x GO (08779813d, 5d782523b); Colab balance 1,728.01 CU",
      "mechanism": "P12: COLAB-STOPHARM-QWEN4-HARD-TRACES-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): retrain the `Qwen4-35B-A3B` layer-26 `8,192`-dim StopHarm early-stopping predictor (`EIR@d39cc7405`) on harder MATH-500, AIME, and code reasoning traces (resolving the `3.97%` GSM8K ceiling now that `StopHarm-27B` hard_math just hit `-24.20%` tok @ `+0.56pp` acc in `5d782523b` and `1.75x`/`4.94x` live MI210 speedup while staged `v15.1@1c709ef77b` proved bit-exact `297\u2013314 t/s` Qwen4 HC-tap runtime in `08779813d`), certifying exact-binomial lost-correct bounds at `alpha={0.01,0.02,0.05}` and exporting SHA-256-verified predictor weights + certified thresholds for local MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P12-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-23",
      "source_ref": "intake-5298..5300,5345..5348",
      "implementation_ref": "SkyCUA arXiv:2612.48821, Accio-Lab/SkyCUA-27B & SkyCUA-Data (Apache-2.0, 147,134 screenshots), docs/runbook.md (intake-5298..5300/5345..5348); Colab balance 1,728.01 CU",
      "mechanism": "P13: COLAB-SKYCUA-FAST-ACTION-HEAD-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`8\u201316 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume per stage + 20/10 smoke, ZERO Gemma): run a staged single-GPU `SkyCUA` (`intake-5298`..`5300`/`5345`..`5348`, Apache-2.0) pilot on a verified `Accio-Lab/SkyCUA-Data` subset starting with frozen `Qwen3.8-27B` (or a bounded 9B first-pass validation before 27B scale-up per steering `#24`), distilling slow-teacher pre-action hidden states (`cosine + 0.1 smooth-L1`) into 8 learned latent slots + `LoRA r=64` (from L12) + spatial action heads while keeping the backbone frozen, exporting SHA-256-verified GGUF-compatible LoRA/slots/heads for MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P13-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-24",
      "source_ref": "intake-5305,5306,5323,5324",
      "implementation_ref": "Qwen-Audio-4-Live semantic turn-taking spec (intake-5305/5306) + TinyASR onset/EOU features (intake-5323/5324) grounded against src/voice/interax_a2a_adapter.py & tinyasr_adapter.py (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b)",
      "mechanism": "P14: COLAB-VOICE-SEMANTIC-TURN-HEAD-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`2\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): train a lightweight 4-class semantic turn-taking classifier (`hesitation`, `backchannel`, `added_input`, `interruption`, inspired by `Qwen-Audio-4-Live` `intake-5305`/`5306`) over frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/EOU timing features for local Interax foreground/background voice shadow mode, exporting SHA-256-verified classifier weights and calibrated false-interruption thresholds",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P14-01"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-25",
      "source_ref": "intake-5320,5358,5359",
      "implementation_ref": "Clipped-SD arXiv:2612.50068 (intake-5320), OPSD Failure Dynamics arXiv:2609.38995 (intake-5358), Moving Away to Think More arXiv:2611.38946 (intake-5359), ScalingPCtoLLMs arXiv:2612.49276 + config.sh (intake-5311..5313/5360); promoted COLAB-SDPO-LORA-STACK-PILOT-1 (5ca0e19dc)",
      "mechanism": "P15: COLAB-CLIPSD-VS-SDPO-ABLATION-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`**, ZERO Gemma): run a paired `Qwen3-4B-Instruct-2507` uniform `r=16` LoRA ablation pitting pointwise-clipped FKL (`tau=0.05`, `intake-5320`, with `5359` nonsense-context control and `5358` late-window decay/switch guard) against promoted incumbent `SDPO (lam=1)` with prior-role replay, `P12` tool-calling retention guard, and `5358` Table-2 terminal-loop-rate detector, exporting SHA-256-verified GGUF LoRAs for MI210/EPYC validation",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P15-02"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-26",
      "source_ref": "intake-5311..5313,5360",
      "implementation_ref": "Clipped-SD arXiv:2612.50068 (intake-5320), OPSD Failure Dynamics arXiv:2609.38995 (intake-5358), Moving Away to Think More arXiv:2611.38946 (intake-5359), ScalingPCtoLLMs arXiv:2612.49276 + config.sh (intake-5311..5313/5360); promoted COLAB-SDPO-LORA-STACK-PILOT-1 (5ca0e19dc)",
      "mechanism": "P15: COLAB-TANPC-WARMSTART-QWEN06B-1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "[inference] Colab S4 (`INF-89`, low-medium priority behind `P12`\u2013`P14` & `COLAB-CLIPSD-VS-SDPO-ABLATION-1`, operator-approved per Dec-8 decision, budget **`2\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma, clean-room implementation since `rel-int/ScalingPCtoLLMs` has no LICENSE file): run a short paired comparison on real `Qwen3-0.6B` (`intake-5311`/`5360` hyperparameters, `beta=0.05`, `lmin=0.38`, `stop_tol=1e-2`) pitting cold vs warm-started TanPC relaxation (with separate FP32 displacement buffer) against backpropagation, measuring gradient cosine, relaxation steps, wall-clock ratio (`vs 11.9x`), and validation perplexity",
      "disposition": "actionable",
      "ledger_ids": [
        "L-P15-03"
      ],
      "basis": "Grounded against live origin/main (epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b) and mapped to handoffs/active/colab-training-program.md."
    },
    {
      "scan_id": "SC-27",
      "source_ref": "steering #22,#23,#30..#33",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "M1",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Track already-closed end-to-end BIFOCAL v3 (025ca3aad Colab GO -> 08779813d MI210 Stage-B NO-GO) and SDPO 27B (5ca0e19dc Colab GO -> 08779813d MI210 HOLD) with zero duplicate Colab or MI210 spend, mark conditional #30 resolved by 80/80 Colab + 38/40 MI210 P12 guards, and preserve standing holds/blocks (#31-#33) at 0.00 CU.",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M1-01"
      ],
      "basis": "Track already-closed end-to-end BIFOCAL v3 (025ca3aad Colab GO -> 08779813d MI210 Stage-B NO-GO) and SDPO 27B (5ca0e19dc Colab GO -> 08779813d MI210 HOLD) with zero duplicate Colab or MI210 spend, mark conditional #30 resolved by 80/80 Colab + 38/40 MI210 P12 guards, and preserve standing holds/blocks (#31-#33) at 0.00 CU."
    },
    {
      "scan_id": "SC-28",
      "source_ref": "intake-5311,5326,5333,5339,5365",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "M2",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Monitor gfx950 FP8 KV fold (#57820), split-graph OOM eviction (#92), 4-GPU PCIe-3.0 32 MiB relay (INLINE-2), and FP32 LoRA accumulator hygiene behind primary P3/P5/P6 outcomes.",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M2-01"
      ],
      "basis": "Monitor gfx950 FP8 KV fold (#57820), split-graph OOM eviction (#92), 4-GPU PCIe-3.0 32 MiB relay (INLINE-2), and FP32 LoRA accumulator hygiene behind primary P3/P5/P6 outcomes."
    },
    {
      "scan_id": "SC-29",
      "source_ref": "intake-5296,5305..5310",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "M3",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Record SGLang #47779 as already_covered in v15.0@bc695d6a00 (zero duplicate kernel box) and monitor open-weight successors to API-only Qwen-Audio-4.",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M3-01"
      ],
      "basis": "Record SGLang #47779 as already_covered in v15.0@bc695d6a00 (zero duplicate kernel box) and monitor open-weight successors to API-only Qwen-Audio-4."
    },
    {
      "scan_id": "SC-30",
      "source_ref": "intake-5350,5359",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "M4",
      "consumer": "handoffs/active/colab-training-program.md",
      "application": "Monitor Teacher Reversal Alignment, Modified Budget Forcing, and SpeedCUA asymmetric self-play RL at 0.00 CU behind P13/P15 outcomes.",
      "disposition": "context-only",
      "ledger_ids": [
        "L-M4-01"
      ],
      "basis": "Monitor Teacher Reversal Alignment, Modified Budget Forcing, and SpeedCUA asymmetric self-play RL at 0.00 CU behind P13/P15 outcomes."
    },
    {
      "scan_id": "SC-31",
      "source_ref": "intake-5209,3629,3434",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "K1",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Log 1 exact input KB duplicate (Tundra v0.3.1 = intake-5209) and 2 Wave-0 expansion KB hits (intake-3629, intake-3434) without duplicate IDs.",
      "disposition": "covered",
      "ledger_ids": [
        "L-K1-01"
      ],
      "basis": "Log 1 exact input KB duplicate (Tundra v0.3.1 = intake-5209) and 2 Wave-0 expansion KB hits (intake-3629, intake-3434) without duplicate IDs."
    },
    {
      "scan_id": "SC-32",
      "source_ref": "intake-5286..5369",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "K2",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Archive full 3-wave saturation custody (84 entries across 37 workers), 3 quarantined inlines, 0 MITNC-1.0 audit, and quality/SC76 SHA-256 receipts.",
      "disposition": "covered",
      "ledger_ids": [
        "L-K2-01"
      ],
      "basis": "Archive full 3-wave saturation custody (84 entries across 37 workers), 3 quarantined inlines, 0 MITNC-1.0 audit, and quality/SC76 SHA-256 receipts."
    },
    {
      "scan_id": "SC-33",
      "source_ref": "intake-5301,5312",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "decline:D1-unlicensed-cleanroom",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Decline verbatim code copy from unlicensed repositories (xpid-dev/x-space and rel-int/ScalingPCtoLLMs carry no LICENSE file); use strictly clean-room EPYC-owned fixtures and recipes.",
      "disposition": "declined",
      "ledger_ids": [
        "L-D1-01"
      ],
      "basis": "Decline verbatim code copy from unlicensed repositories (xpid-dev/x-space and rel-int/ScalingPCtoLLMs carry no LICENSE file); use strictly clean-room EPYC-owned fixtures and recipes."
    },
    {
      "scan_id": "SC-34",
      "source_ref": "intake-5291,5315,5333,5349,5365",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "decline:D2-foreign-isa-fp8-guard",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Decline NVIDIA/gfx950-only paths that conflict with MI210 gfx90a hardware invariants (FP8-KV-gated vLLM prefix caching, SM86 PTX FTZ inline kernels, gfx950 FP8 E4M3FN direct fold, CUDA-only MLA/NVFP4 paths) while porting underlying principles cleanly.",
      "disposition": "declined",
      "ledger_ids": [
        "L-D2-01"
      ],
      "basis": "Decline NVIDIA/gfx950-only paths that conflict with MI210 gfx90a hardware invariants (FP8-KV-gated vLLM prefix caching, SM86 PTX FTZ inline kernels, gfx950 FP8 E4M3FN direct fold, CUDA-only MLA/NVFP4 paths) while porting underlying principles cleanly."
    },
    {
      "scan_id": "SC-35",
      "source_ref": "intake-5311,5321,5326,5357",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "decline:D3-falsified-or-mismatched",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Decline scientifically falsified or mismatched paths: zero-shot dense-to-MoE slicing (GSM8K 83%->5%), direct NVMe bypass over OS page cache (-45%..-92%), RII/attention-routing for Interax mid-flight redirects (replaced by deterministic resolved snapshots 40/40), inference-time KV displacement buffers, and pure-CPU Zen 5 expert precopy.",
      "disposition": "declined",
      "ledger_ids": [
        "L-D3-01"
      ],
      "basis": "Decline scientifically falsified or mismatched paths: zero-shot dense-to-MoE slicing (GSM8K 83%->5%), direct NVMe bypass over OS page cache (-45%..-92%), RII/attention-routing for Interax mid-flight redirects (replaced by deterministic resolved snapshots 40/40), inference-time KV displacement buffers, and pure-CPU Zen 5 expert precopy."
    },
    {
      "scan_id": "SC-36",
      "source_ref": "intake-5305..5310,5313,5320",
      "implementation_ref": "epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b",
      "mechanism": "decline:D4-hosted-api-and-duplicates",
      "consumer": "research/intake_index/part-5001-5500.yaml",
      "application": "Decline cloud API lock-in (hosted Qwen-Audio-4 API dependency), interactive browser-only SPA demo (intake-5313), top-1 BCE analysis surrogate (intake-5320), and duplicate Colab/MI210 reruns of already-closed BIFOCAL v3 / SDPO 27B.",
      "disposition": "declined",
      "ledger_ids": [
        "L-D4-01"
      ],
      "basis": "Decline cloud API lock-in (hosted Qwen-Audio-4 API dependency), interactive browser-only SPA demo (intake-5313), top-1 BCE analysis surrogate (intake-5320), and duplicate Colab/MI210 reruns of already-closed BIFOCAL v3 / SDPO 27B."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L-P1-01",
      "source": "intake-5286,5287,5328,5329,5366",
      "action": "[inference] Audit promoted `v15.0@bc695d6a00` / staged `v15.1@1c709ef77b` (`common.cuh:813` `ggml_cuda_mad`, Wave-10C `fattn-vec.cuh:25` `ggml_cuda_fattn_dot2_nv`, `mmq-vec-dot.cuh`) and AutoKernel `gfx90a` HIP generators (`INF-06`) for opaque `asm(\"v_dot2_f32_f16\")` wait-state hazards (`#36509`/`#36511`/`#33303`, `intake-5286`/`5287`/`5329`); execute `thelittlefireman#38` (`intake-5366`) same-symbol ROCm 6.2 MI210 IR/ISA/VGPR-spill + `test-backend-ops FLASH_ATTN_EXT` verification comparing `__builtin_amdgcn_fdot2` vs per-callsite template flag `ggml_cuda_mad<use_builtin>` across `fattn-vec`, `fattn-tile` D128/D256, and MMQ on experimental `v15.2`",
      "terminal_mapping": "P1 / KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1"
    },
    {
      "ledger_id": "L-P2-01",
      "source": "intake-5288,5289,5325,5337,5338",
      "action": "[non-inference] Implement Daniele's presentation steering (`Tundra v0.3.2` `HARDWARE.md` & `qwen4-35b-a3b.md`, `intake-5325`/`5337`/`5338`): build a receipt-driven release-notes and hardware-budget table generator anchored on our single-hardware identity (`MI210 + Zen 5 EPYC 9655 with 1.13 TB DDR5`) emitting reproducible MI210-only, EPYC+RAM-only, and MI210+EPYC split tables (`how much fits` per quant + KV dtype, `all experts resident` vs `partial residency` GPU expert counts, prefill, plain vs DFlash2 first/median tok/s, peak memory, and one-line determinism headline) directly from existing verified benchmark receipts",
      "terminal_mapping": "P2 / DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1"
    },
    {
      "ledger_id": "L-P3-01",
      "source": "intake-5290,5330",
      "action": "[inference] Port MIT `llama.cpp #35995` (`intake-5330`, compile-time `J_dot` column bounds `j_lo`/`j_hi`/`J` with uniform wave break aligned to step `16` for `gfx90a` MFMA) and `#36297` (`intake-5290`, register-direct native `Q4_K`/`Q5_K` fragment loads, activations-only LDS, persistent CU blocks, and fused gate/up GLU) onto experimental `v15.2` MI210 `MUL_MAT_ID` prefill (preserving native ggml layout, Stream-K fixup full path, and VGPR isolation per `skip_cols` instantiation)",
      "terminal_mapping": "P3 / KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1"
    },
    {
      "ledger_id": "L-P3-02",
      "source": "intake-5292,5335,5336,5367",
      "action": "[inference] Extract and benchmark Apache-2.0 `vLLM #74496`/`#74827`/`#75117` and `ROCm/vllm #1513` (`intake-5292`/`5335`/`5336`/`5367`) principles inside AutoKernel (`INF-06`/`INF-80`) on MI210 `gfx90a` wave64: (a) group-aligned factored affine dequantization (`sc*(sum a_k q_k - zp*sum a_k)`) and bias-corrected FP16/BF16 nibble unpack in `RegDequant_VGPR`; (b) half-width `PACK_K` byte-interleaved K loads with aligned/offset/tail dispatch guards; and (c) adaptive routed M-row tile sizing (full/half/quarter with floor 16) keeping native `EXL3` trellis parity distinct from affine nibble dispatch",
      "terminal_mapping": "P3 / KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1"
    },
    {
      "ledger_id": "L-P4-01",
      "source": "intake-5291",
      "action": "[inference] Evaluate Apache-2.0 `SGLang #58863` (`intake-5291`) long-window draft SWA split-KV scheduling against promoted `v15.0` `HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1` on MI210 `gfx90a`: compare occupancy-scaled `n_splits = min(128, max(16, 128 // max(1, bs*hkv)))` bounded by `min(n_splits, cdiv(sw, block_n))` (excluding MLA heads and windows `<=2048`) plus per-output-row parallel 32-split stage-2 combine at 32K\u201364K prefixes",
      "terminal_mapping": "P4 / KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1"
    },
    {
      "ledger_id": "L-P4-02",
      "source": "intake-5297,5334",
      "action": "[inference] Port Apache-2.0 `SGLang #59402` + `#64085` (`intake-5297`/`5334`) hyper-connection-aware next-layer expert precopy into experimental `v15.2` MI210 hybrid `-ncmoe` serving (`Qwen4-35B-A3B` / `DS41F`): apply layer `l+1` FFN hyper-connection mix to layer `l` residual streams on a side stream, gated strictly on expert residency `<=25%` and single-row decode (`rows <= 1`, skipping speculative multi-row verify) with explicit consume-and-clear per-step stream handoff guard",
      "terminal_mapping": "P4 / KRN-HIP-HC-EXPERT-PRECOPY-GATE-1"
    },
    {
      "ledger_id": "L-P5-01",
      "source": "intake-5293,5331,5365",
      "action": "[inference] Evaluate MIT `llama.cpp #36194` + `#36488` (`intake-5293`/`5331`) `MXFP6_E2M3` (`6.25 bpw`, two-plane low-4 + high-2 layout, x86 8x8 AVX-512 repack, `0xFF` E8M0 NaN parity) on `Cool-48T` Zen 5 EPYC (`pp512`/`tg128`/KLD vs `Q4_K_M`/`Q6_K`/`Q8_0`), and screen `#36327` (`intake-5365`) LUT-free integer-unpack `dp4a` MMVQ decode feasibility on MI210 `gfx90a`",
      "terminal_mapping": "P5 / CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1"
    },
    {
      "ledger_id": "L-P5-02",
      "source": "intake-5294,5295,5326,5332",
      "action": "[inference] Backport MIT `llama.cpp #36505`/`#36506` (`intake-5294`/`5332`, forwarding `--cpu-mask`/`--cpu-strict` to MoE-cache CPU-share pool, initializing draft/MTP threadpools from draft cpuparams, and routing all-generation MTP ubatches to decode pool) and `#36556` (`intake-5295`, average-rows-per-expert tiled CPU `MUL_MAT_ID` selection for cross-slot determinism) onto experimental `v15.2`, paired with an NPS4 Zen 5 CPU cold-expert thread-cap sweep below total core count (`intake-5326`)",
      "terminal_mapping": "P5 / CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1"
    },
    {
      "ledger_id": "L-P6-01",
      "source": "intake-5316,5317,5318,5342,5343,5344,5368",
      "action": "[inference] Backport onto experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36542` (`intake-5318`) backend-independent physical stream-head rollback fix across ALL KV types + Flash Attention row-list batching across nonadjacent KV streams replayed on the `#31711` (`intake-5344`) uneven-retirement schedule and extended to `q8_0`/`q4_0`/OARS-KV eligibility; and (b) verified server-side `#36485` (`intake-5316`/`5342` fixing the PR's empty `apply()` mask-failure branch before fold!) + `#36514`/`#32321`/`#32332` (`intake-5317`/`5343`/`5368`) `/v1/messages` thinking-disabled & HTTP-400 effort rejection",
      "terminal_mapping": "P6 / KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1"
    },
    {
      "ledger_id": "L-P6-02",
      "source": "intake-5288,5289,5314,5315,5339",
      "action": "[inference] Adopt MIT `Tundra` unreleased/v0.3.2 memory & activation-safety contracts on experimental `v15.2` (`gate: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1`): (a) `9f6f82e2` (`intake-5314`) `SharedKvBudget` sizing KV cells from measured free HBM minus pending expert+scratch with a strict one-context floor preempting expert residency for MI210 `-ncmoe`; and (b) `0aa3b0ac` + `v0.3.2` (`intake-5288`/`5289`/`5315`) typed K64 activation layout tags (`72 B` verify vs `80 B` prompt) validated host+device before dispatch, 32-row decoded-fragment prompt reuse, deterministic EP/non-timing-dependent CPU prefill routing, and fail-fast routed-LoRA rejection on FROST packs",
      "terminal_mapping": "P6 / KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1"
    },
    {
      "ledger_id": "L-P7-01",
      "source": "intake-5319,5326,5340,5341",
      "action": "[inference] Backport and evaluate two speculative-decoding upgrades on experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36562` baked `d2t` + `#31031` runtime `--spec-draft-vocab` (`intake-5319`/`5341`, enforcing baked-over-runtime precedence, `SET_ROWS` post-softcap scatter, and `build-draft-vocab.py` 32K/59K Qwen corpus lists on `248,320`-vocab MTP & DFlash2); and (b) MIT `Tundra #96` (`intake-5340`) GPU-native 11+11+10-bit radix `top_k`/`min_p`/`top_p` + 44-bit uint64 fixed-point Philox Gumbel-max sampling inside captured DFlash2/PASTree-16 verify graphs",
      "terminal_mapping": "P7 / SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1"
    },
    {
      "ledger_id": "L-P8-01",
      "source": "intake-5288,5301..5304,5327,5351..5355",
      "action": "[non-inference] Upgrade the zero-CU quant-eval harness (`quant_loopchk.py` + `spec_dist_gate.py`, `0.00 CU`, clean-room EPYC-owned fixtures \u2014 zero code copy from unlicensed `x-space`): (a) add MIT `Tundra v0.3.2` (`intake-5288`) strict-argmax-certificate LDD (certifying unchanged top token only when every row is strictly inside exact argmax bound) + whole-answer top-token stability; (b) add turn-10+ multi-turn tool-call fidelity metrics (schema-valid rate/turn, leaked `<function=...>` XML, tool calls buried in thinking, silent `finish_reason=stop`, and gate-file-touch audit inspired by `x-space` `intake-5353`); and (c) record checked-in Qwen4 `UD-Q4_K_XL` (`91/100`, `92/2723` tool errors) vs `GSQ-RCO Q3_K-ngram-BF16` (`90/100`, `132/3037` tool errors, `intake-5351`..`5355`) as reference baselines for our local stock `Q4_K_M` vs dynamic `UD-Q4_K_XL` / `FROST` / `OARS-KV` gate",
      "terminal_mapping": "P8 / QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1"
    },
    {
      "ledger_id": "L-P8-02",
      "source": "intake-5301,5327,5351..5355",
      "action": "[non-inference] Harden `epyc-orchestrator` tool-call resilience and routine-tool effort routing (`0.00 CU`): (a) extend `LlamaServerBackend._with_tool_parse_retry` (`src/backends/llama_server.py`) with typed detection and bounded salvage/retry for leaked `<function=...>` XML in plain text, tool calls buried inside `<think>` blocks, and silent `finish_reason=stop` on tool-required turns (`intake-5327`); and (b) add an offline trace replay + default-off `non_ds41f_reasoning_effort` (`src/backends/repl_thinking_budget.py`) policy testing `medium`/`low` reasoning effort on routine tool calls vs `high` (measuring thinking-token reduction vs execution accuracy paired with StopHarm)",
      "terminal_mapping": "P8 / ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1"
    },
    {
      "ledger_id": "L-P8-03",
      "source": "intake-5316,5317,5342,5343,5368",
      "action": "[non-inference] Harden `epyc-orchestrator` grammar-error and Anthropic thinking/effort protocol handling (`0.00 CU`, `intake-5316`/`5317`/`5342`/`5343`/`5368`): (a) classify deterministic `llguidance` grammar/schema rejection before endpoint failure accounting or fallback retry in `src/backends/llama_wire/results.py` & `llama_server.py` (preventing mid-stream fallback splice or silent unconstrained pass-through); and (b) map `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` (overriding `output_config.effort` for Qwen4 while honoring explicit `enable_thinking` and returning HTTP 400 on rejected effort levels per `#32332`) in `src/api/routes/anthropic_compat.py`",
      "terminal_mapping": "P8 / ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1"
    },
    {
      "ledger_id": "L-P9-01",
      "source": "intake-5298..5300,5348,5350,5363",
      "action": "[non-inference] Implement zero-CU `SkyCUA` + `SpeedCUA` (`intake-5298`..`5300`/`5348`/`5350`/`5363`, Apache-2.0) orchestration primitives in `epyc-orchestrator`: (a) `LocalPolicy` deterministic escalation gating (`gate_scores`: max of `1 - top2_margin`, normalized op entropy, normalized spatial entropy, default `entropy_threshold=0.8` + stall detector) and `SpeedCUA` asymmetric escalation contract (at-most-one in-flight background supervisor merged at fast decision boundaries, takeover after 6 consecutive interventions bounded to 8 steps with handback observation, short-plan handoff across disjoint MI210/EPYC tiers, and blocking completion verifier rejecting exit-code-only success); and (b) frozen-encoder `RolloutVisionCache` LRU keyed on pixel SHA-256 + encoder version plus fast/native/dual timing accounting",
      "terminal_mapping": "P9 / UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1"
    },
    {
      "ledger_id": "L-P9-02",
      "source": "intake-5298,5299,5348,5349,5364",
      "action": "[inference] Prototype the Apache-2.0 `SkyCUA` (`intake-5298`/`5299`/`5348`/`5349`/`5364`) single-resident-backbone multimodal serving mechanics in experimental `llama.cpp` (`mtmd` / `qwen35`) on MI210 `gfx90a` and Zen 5 EPYC (rejecting FP8-KV-only gating on `gfx90a`): (a) `DynamicTap` sparse FP32 action-query-to-image-key raw attention-logit extraction without duplicating backbone weights; (b) `prefix_bidir` full-attention bidirectional prefill over 8 latent slots + action slot paired with causal GDN FP32 recurrent state; and (c) cross-turn visual-embedding LRU reuse benchmarked on `Qwen3.8-27B`/`Qwen3-VL`",
      "terminal_mapping": "P9 / KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1"
    },
    {
      "ledger_id": "L-P10-01",
      "source": "intake-5305..5310,5323,5324",
      "action": "[non-inference] Extend `epyc-orchestrator` local voice stack (`0.00 CU`, zero live `:9000` disturbance): (a) wire the `Qwen-Audio-4-Live` (`intake-5305`..`5310`) local architectural spec into `src/voice/interax_a2a_adapter.py` & `src/api/routes/voice.py` (independent foreground/background tool registries, mid-task add/modify/progress/cancel operation IDs, standby idle-slot release mode, independent TTFA instrumentation, and voice-identity-vs-style evaluation axes); and (b) extend `src/voice/tinyasr_adapter.py` & `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `tinyasr-server` `2e45ef69`/`520e3755` (`intake-5323`/`5324`) real speech-onset lead-in retention, `verbose_json` word/segment timestamps, `TinyLID` language detection + fallback flag, `TinyPar` post-turn paragraphing, and 8-entry LRU compiled hotword-graph cache with non-content cache telemetry",
      "terminal_mapping": "P10 / SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1"
    },
    {
      "ledger_id": "L-P11-01",
      "source": "intake-5321,5356,5357",
      "action": "[non-inference] Implement zero-CU updated-fact adherence controls (`0.00 CU`; explicitly declining RII/attention-routing for Interax mid-flight redirects in favor of deterministic snapshots per `intake-5357` Table 21 40/40): (a) add harness-side resolved-state snapshot / current-value supersession reminder to `epyc-orchestrator/src/graph/session_log.py` (`check_supersession`) & Interax detached snapshots plus CICM-style operational-history / deferred-log eval fixtures (`intake-5357`); and (b) add MIT `AryaFayyazi/RII` (`intake-5321`/`5356`) label-free user-vs-assistant surprisal-gap (`>0.5 nats/tok`) admission prescreen and dense/sparse offline CPU oracle to `INF-59` (`inf59_calkv_control_eval.py`)",
      "terminal_mapping": "P11 / MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1"
    },
    {
      "ledger_id": "L-P11-02",
      "source": "intake-5322,5361,5362,5369",
      "action": "[non-inference] Port MIT `alesha-pro/telemetry-audit` (`intake-5322`/`5361`/`5362`/`5369`) paired ON/OFF synthetic `.env` canary + `mitmproxy` egress-capture & failure-inclusive accounting methodology into an `epyc-orchestrator` CLI security audit harness (complementing `ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1` & `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`): verify per-sink allowlists, positive-control canary detection, and separation of content redaction (`is_redacted=1`) from structural telemetry across coding CLIs wired into `orch run`",
      "terminal_mapping": "P11 / SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1"
    },
    {
      "ledger_id": "L-P15-01",
      "source": "intake-5320,5358,5359",
      "action": "[non-inference] Zero-CU `colab_prep` instrumentation (`0.00 CU`; prereq unblocking `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): add `arXiv:2609.38995` (`intake-5358`) Table-2 terminal-loop-rate detector (period 2\u201350, `>=3` periods, `>=30` tokens reaching EOS), `arXiv:2612.50068` (`intake-5320`) offline disagreement diagnostics (`K0`, trigger rate at `tau=0.05`, `G_sup`, top-20%-entropy share), and `arXiv:2611.38946` (`intake-5359`) 227-token nonsense-teacher control + 106-word lexicon shift telemetry to `scripts/colab_prep/colab_stablereinforce_tam_vs_sdpo.py` and rescore archived SDPO rollouts offline",
      "terminal_mapping": "P15 / COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1"
    },
    {
      "ledger_id": "L-P12-01",
      "source": "intake-5288,epyc-root@d5e5a0938",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`1\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): recalibrate ONLY the `FROST4` down projections of frozen `Qwen4-35B-A3B` using `Tundra v0.3.2` (`intake-5288`) FP32 activation blocks of 64 matching the decoder via our proven `2.29 GiB` streaming calibrator (`EIR@edf5ed651`); promote NOTHING unless held-out logit KLD strictly beats our held `FROST4` checkpoint (`0.02996`, `d5e5a0938`), exporting SHA-256-verified codebook metadata + calibration stats for MI210/EPYC LDD/tool-fidelity validation",
      "terminal_mapping": "P12 / COLAB-FROST4-V032-FP32-RECALIB-1"
    },
    {
      "ledger_id": "L-P12-02",
      "source": "epyc-root@f27b18608,epyc-root@5d782523b,epyc-root@08779813d",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): retrain the `Qwen4-35B-A3B` layer-26 `8,192`-dim StopHarm early-stopping predictor (`EIR@d39cc7405`) on harder MATH-500, AIME, and code reasoning traces (resolving the `3.97%` GSM8K ceiling now that `StopHarm-27B` hard_math just hit `-24.20%` tok @ `+0.56pp` acc in `5d782523b` and `1.75x`/`4.94x` live MI210 speedup while staged `v15.1@1c709ef77b` proved bit-exact `297\u2013314 t/s` Qwen4 HC-tap runtime in `08779813d`), certifying exact-binomial lost-correct bounds at `alpha={0.01,0.02,0.05}` and exporting SHA-256-verified predictor weights + certified thresholds for local MI210/EPYC validation",
      "terminal_mapping": "P12 / COLAB-STOPHARM-QWEN4-HARD-TRACES-1"
    },
    {
      "ledger_id": "L-P13-01",
      "source": "intake-5298..5300,5345..5348",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`8\u201316 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume per stage + 20/10 smoke, ZERO Gemma): run a staged single-GPU `SkyCUA` (`intake-5298`..`5300`/`5345`..`5348`, Apache-2.0) pilot on a verified `Accio-Lab/SkyCUA-Data` subset starting with frozen `Qwen3.8-27B` (or a bounded 9B first-pass validation before 27B scale-up per steering `#24`), distilling slow-teacher pre-action hidden states (`cosine + 0.1 smooth-L1`) into 8 learned latent slots + `LoRA r=64` (from L12) + spatial action heads while keeping the backbone frozen, exporting SHA-256-verified GGUF-compatible LoRA/slots/heads for MI210/EPYC validation",
      "terminal_mapping": "P13 / COLAB-SKYCUA-FAST-ACTION-HEAD-1"
    },
    {
      "ledger_id": "L-P14-01",
      "source": "intake-5305,5306,5323,5324",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`2\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): train a lightweight 4-class semantic turn-taking classifier (`hesitation`, `backchannel`, `added_input`, `interruption`, inspired by `Qwen-Audio-4-Live` `intake-5305`/`5306`) over frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/EOU timing features for local Interax foreground/background voice shadow mode, exporting SHA-256-verified classifier weights and calibrated false-interruption thresholds",
      "terminal_mapping": "P14 / COLAB-VOICE-SEMANTIC-TURN-HEAD-1"
    },
    {
      "ledger_id": "L-P15-02",
      "source": "intake-5320,5358,5359",
      "action": "[inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`**, ZERO Gemma): run a paired `Qwen3-4B-Instruct-2507` uniform `r=16` LoRA ablation pitting pointwise-clipped FKL (`tau=0.05`, `intake-5320`, with `5359` nonsense-context control and `5358` late-window decay/switch guard) against promoted incumbent `SDPO (lam=1)` with prior-role replay, `P12` tool-calling retention guard, and `5358` Table-2 terminal-loop-rate detector, exporting SHA-256-verified GGUF LoRAs for MI210/EPYC validation",
      "terminal_mapping": "P15 / COLAB-CLIPSD-VS-SDPO-ABLATION-1"
    },
    {
      "ledger_id": "L-P15-03",
      "source": "intake-5311..5313,5360",
      "action": "[inference] Colab S4 (`INF-89`, low-medium priority behind `P12`\u2013`P14` & `COLAB-CLIPSD-VS-SDPO-ABLATION-1`, operator-approved per Dec-8 decision, budget **`2\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma, clean-room implementation since `rel-int/ScalingPCtoLLMs` has no LICENSE file): run a short paired comparison on real `Qwen3-0.6B` (`intake-5311`/`5360` hyperparameters, `beta=0.05`, `lmin=0.38`, `stop_tol=1e-2`) pitting cold vs warm-started TanPC relaxation (with separate FP32 displacement buffer) against backpropagation, measuring gradient cosine, relaxation steps, wall-clock ratio (`vs 11.9x`), and validation perplexity",
      "terminal_mapping": "P15 / COLAB-TANPC-WARMSTART-QWEN06B-1"
    },
    {
      "ledger_id": "L-M1-01",
      "source": "steering #22,#23,#30..#33",
      "action": "Track already-closed end-to-end BIFOCAL v3 (025ca3aad Colab GO -> 08779813d MI210 Stage-B NO-GO) and SDPO 27B (5ca0e19dc Colab GO -> 08779813d MI210 HOLD) with zero duplicate Colab or MI210 spend, mark conditional #30 resolved by 80/80 Colab + 38/40 MI210 P12 guards, and preserve standing holds/blocks (#31-#33) at 0.00 CU.",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L-M2-01",
      "source": "intake-5311,5326,5333,5339,5365",
      "action": "Monitor gfx950 FP8 KV fold (#57820), split-graph OOM eviction (#92), 4-GPU PCIe-3.0 32 MiB relay (INLINE-2), and FP32 LoRA accumulator hygiene behind primary P3/P5/P6 outcomes.",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L-M3-01",
      "source": "intake-5296,5305..5310",
      "action": "Record SGLang #47779 as already_covered in v15.0@bc695d6a00 (zero duplicate kernel box) and monitor open-weight successors to API-only Qwen-Audio-4.",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L-M4-01",
      "source": "intake-5350,5359",
      "action": "Monitor Teacher Reversal Alignment, Modified Budget Forcing, and SpeedCUA asymmetric self-play RL at 0.00 CU behind P13/P15 outcomes.",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L-K1-01",
      "source": "intake-5209,3629,3434",
      "action": "Log 1 exact input KB duplicate (Tundra v0.3.1 = intake-5209) and 2 Wave-0 expansion KB hits (intake-3629, intake-3434) without duplicate IDs.",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L-K2-01",
      "source": "intake-5286..5369",
      "action": "Archive full 3-wave saturation custody (84 entries across 37 workers), 3 quarantined inlines, 0 MITNC-1.0 audit, and quality/SC76 SHA-256 receipts.",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "L-D1-01",
      "source": "intake-5301,5312",
      "action": "Decline verbatim code copy from unlicensed repositories (xpid-dev/x-space and rel-int/ScalingPCtoLLMs carry no LICENSE file); use strictly clean-room EPYC-owned fixtures and recipes.",
      "terminal_mapping": "decline:D1-unlicensed-cleanroom"
    },
    {
      "ledger_id": "L-D2-01",
      "source": "intake-5291,5315,5333,5349,5365",
      "action": "Decline NVIDIA/gfx950-only paths that conflict with MI210 gfx90a hardware invariants (FP8-KV-gated vLLM prefix caching, SM86 PTX FTZ inline kernels, gfx950 FP8 E4M3FN direct fold, CUDA-only MLA/NVFP4 paths) while porting underlying principles cleanly.",
      "terminal_mapping": "decline:D2-foreign-isa-fp8-guard"
    },
    {
      "ledger_id": "L-D3-01",
      "source": "intake-5311,5321,5326,5357",
      "action": "Decline scientifically falsified or mismatched paths: zero-shot dense-to-MoE slicing (GSM8K 83%->5%), direct NVMe bypass over OS page cache (-45%..-92%), RII/attention-routing for Interax mid-flight redirects (replaced by deterministic resolved snapshots 40/40), inference-time KV displacement buffers, and pure-CPU Zen 5 expert precopy.",
      "terminal_mapping": "decline:D3-falsified-or-mismatched"
    },
    {
      "ledger_id": "L-D4-01",
      "source": "intake-5305..5310,5313,5320",
      "action": "Decline cloud API lock-in (hosted Qwen-Audio-4 API dependency), interactive browser-only SPA demo (intake-5313), top-1 BCE analysis surrogate (intake-5320), and duplicate Colab/MI210 reruns of already-closed BIFOCAL v3 / SDPO 27B.",
      "terminal_mapping": "decline:D4-hosted-api-and-duplicates"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "Perform research-intake on 40 external URLs + 3 inline sources with 33 operator steering items and directive: 'Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.'",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Completed 3 Stage-2 sweeps to clean saturation (Waves 0+1+2, 0 unseen expansions left in W2): 84 entries (intake-5286..5369 across 37 workers: 42 W0 + 35 W1 + 7 W2), 1 exact input KB duplicate (5209) + 2 expansion KB hits (3629, 3434) logged in K1, 0 MITNC-1.0 repos, stage2-quality PASS exit 0 (0 waivers), SC76 PASS exit 0 (0 not_entailed)."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "1. llama.cpp gfx90a flash-attention correctness fix (#36509, #36511): highest-priority safety check for INF-65 and v15.0; scan AutoKernel HIP for raw v_dot2 inline asm.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Bound directly to #1 priority safety box KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1 (P1), expanded with #33303 (5329), #36369 (5328), and thelittlefireman#38 (5366) VGPR-spill diagnosis."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "2. Tundra v0.3.2 (v0.3.2, v0.3.1=intake-5209, main/docs/FROST.md, INLINE-1) + Daniele presentation steering: port row reuse, FP32 K64 calibration, strict LDD, deterministic EP, Philox Gumbel-max, and build single-hardware-identity hardware-budget release tables.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "v0.3.1 logged as exact KB re-encounter (intake-5209, K1); expanded v0.3.2 HARDWARE.md (5337), qwen4-35b-a3b.md (5338), PR #92 (5339), PR #96 (5340). Presentation steering -> P2 (DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1); K64 recalib -> P12; LDD -> P8; Philox -> P7; row reuse/EP/tags -> P6."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "3. Alesha's eight local-inference lessons (INLINE-2): benchmark filled context, pin CPU expert threads below core count, snapshot hybrid state, draft-vocab specialization, 32 MiB PCIe pipeline buffers.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "CPU cold-expert thread cap -> P5 (CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1); draft-vocab specialization -> P7; 32 MiB PCIe relay tracked in M2; zero-shot MoE slicing & direct NVMe declined in D3."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "4. llama.cpp Q4_K/Q5_K expert MMQ (#36297): register-direct fragment loads, activations-only LDS, persistent block/SM, sparse column skip, fused gate/up GLU for MI210 prefill.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded precursor #35995 (5330, 56 tables); bound directly to KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1 (P3)."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "5. SGLang AMD DFlash split-KV (#58863): n_splits<=128 + parallel stage-2 combine vs v15.0 HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Bound directly to KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1 (P4) with reviewer window-tile cap min(n_splits, cdiv(sw, block_n))."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "6. vLLM factored int4 dequantization (#74496): group-aligned factored affine epilogue & fast nibble unpack for EXL3/Q4.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Expanded follow-ons #74827 (5335), ROCm/vllm #1513 (5336), and #75117 PACK_K (5367); bound directly to KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1 (P3)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "7. llama.cpp CPU MXFP6 repack (#36488): 6.25 bpw two-plane AVX-512 8x8 repack on Zen 5 + GPU port check.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Expanded parent #36194 (5331) and CUDA MMVQ #36327 (5365); bound directly to CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1 (P5)."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "8. llama.cpp CPU thread affinity (#36505, #36556): MoE-cache/draft/MTP --cpu-mask/--cpu-strict + avg-rows tiled MUL_MAT_ID determinism.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Expanded companion #36506 (5332); bound directly to CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1 (P5)."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "9. SGLang one-wavefront Qwen kernel (#47779) & Qwen4 MoE prefetch (#59402): check AutoKernel fusion and hybrid PCIe expert prefetch.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "#47779 (5296) verified already_covered in promoted v15.0 (M3, zero duplicate box); expanded #57820 (5333 -> M2) and #64085 residency<=25% gate (5334) -> bound to KRN-HIP-HC-EXPERT-PRECOPY-GATE-1 (P4)."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "10. SkyCUA (arXiv:2612.48821, Accio-org/SkyCUA, Frank Chu audit): HIGH UFH/CUA; adopt all 4 angles (act-fast routing head, Colab LoRA, slow->fast plan handoff, resident llama.cpp backbone + visual cache).",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Expanded HF SkyCUA-27B (5345), SkyCUA-Data (5346), runbook.md (5347), unified_agent.py (5348), qwen35_engine.py (5349), SpeedCUA (5350), policy.py (5363), qwen35_fast.py (5364). Routed across P9 (S3 UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1 + S1/S2 KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1) and P13 (S4 Colab COLAB-SKYCUA-FAST-ACTION-HEAD-1)."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "11. x-space agentic quantization benchmark (repo, site, Q4/Q3 runs, INLINE-3): MEDIUM-HIGH; multi-turn tool-call fidelity metric, orchestrator XML-leak/silent-stop guard, medium/low effort routing, checked-in Qwen4 mining, dynamic vs stock quant comparison.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Expanded checked-in telemetry.json/grade.md/RUBRIC.md (5351..5355; repo has no LICENSE -> clean-room EPYC fixtures D1). Bound to immediate zero-CU S3 boxes QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1 & ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1 (P8)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "12. Qwen-Audio-4 Live/ASR/TTS (6 URLs): MEDIUM for INF-79; API-only, extract local voice architecture spec (fg/bg tool split, 4-class semantic turn-taking, add/modify/cancel, standby, identity-vs-style TTS).",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Hosted API lock-in declined (D4); architectural spec bound to immediate S3 box SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1 (P10) and 4-class turn-taking head bound to Colab S4 COLAB-VOICE-SEMANTIC-TURN-HEAD-1 (P14)."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "13. Scaling Predictive Coding to LLMs (arXiv:2612.49276, repo, site): LOW-MEDIUM; displacement buffer numerics, layer-local async long-horizon, cheap Colab Qwen3-0.6B warm-start probe.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Expanded qwen3/tanpc/config.sh (5360); repo has no LICENSE (clean-room D1); inference KV displacement declined (D3); FP32 LoRA accumulator hygiene verified/monitored (M2); clean-room Colab warm-start probe bound to COLAB-TANPC-WARMSTART-QWEN06B-1 (P15)."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "14. Tundra shared paged KV (9f6f82e2) & wide FROST MoE (0aa3b0ac): shared KV one-context floor, idle-page reclamation, explicit 72B-verify vs 80B-prompt activation tags.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Bound directly to KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1 (P6); SM86 PTX FTZ intrinsics declined in D2 while preserving clean-room MI210/Zen 5 transfer."
    },
    {
      "seq": 16,
      "stage": 1,
      "verbatim": "15. llama.cpp grammar (#36485) & thinking-control (#36514) fixes: fail-closed llguidance + /v1/messages thinking.type=disabled -> reasoning_effort=none.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Expanded issue #36481 (5342), PR #32321 (5343), PR #32332 (5368); caught empty apply() branch defect in #36485. Orchestrator layer -> immediate S3 ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1 (P8); llama.cpp server layer -> KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1 (P6)."
    },
    {
      "seq": 17,
      "stage": 1,
      "verbatim": "16. llama.cpp batched decoding across KV streams (#36542): stream-head rollback + Flash Attention row-list batching extended to q8_0/q4_0/OARS-KV.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Expanded fragmented-slot reproducer issue #31711 (5344); bound directly to KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1 (P6)."
    },
    {
      "seq": 18,
      "stage": 1,
      "verbatim": "17. llama.cpp trimmed draft vocabularies (#36562): baked d2t + SET_ROWS scatter complementing #31031 for Qwen MTP & DFlash2.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Expanded runtime companion #31031 (5341, 28 tables) verifying baked-over-runtime precedence; bound directly to SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1 (P7)."
    },
    {
      "seq": 19,
      "stage": 1,
      "verbatim": "18. Clipped-token suppression in self-distillation (arXiv:2612.50068): compare vs SDPO (lam=1) with P12 tool-calling retention guard on Colab.",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Expanded OPSD Failure Dynamics 2609.38995 (5358, proving 25x-450x terminal loops!) and 2611.38946 (5359, nonsense-teacher reversal); split into zero-CU S3 COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1 + Colab S4 COLAB-CLIPSD-VS-SDPO-ABLATION-1 (P15)."
    },
    {
      "seq": 20,
      "stage": 1,
      "verbatim": "19. Retrieval-induced inhibition (arXiv:2612.48018): updated-fact adherence, unlabeled check, test Interax redirect adherence.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Expanded MIT AryaFayyazi/RII (5356) & When Context Changes 2609.38866 (5357). Declined RII/attention-routing for Interax redirects (D3; Table 21 snapshots hit 40/40); bound resolved-state snapshot + RII surprisal-gap prescreen/oracle to MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1 (P11)."
    },
    {
      "seq": 21,
      "stage": 1,
      "verbatim": "20. Alesha coding-tool telemetry audit (telemetry-audit): run paired synthetic canary test against coding CLIs wired into epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Expanded antigravity/ON-VS-OFF.md (5361), README.md (5362), scripts/ (5369); bound directly to immediate S3 SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1 (P11)."
    },
    {
      "seq": 22,
      "stage": 1,
      "verbatim": "21. TinyASR language detection, timestamps & hotword cache (commits 2e45ef69 & 520e3755): extend orchestrator TinyASR client.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Bound directly to immediate S3 SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1 (P10)."
    },
    {
      "seq": 23,
      "stage": 1,
      "verbatim": "22. INF-89 Colab: BIFOCAL v3 causal retrain (2-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "ALREADY CLOSED END-TO-END (Colab GO epyc-root@025ca3aad / EIR@676b78600 + live MI210 Stage-B assay NO-GO in epyc-root@08779813d / EIR@dfa77caee6: prod W4 Q8_0 B=8 AL -10.46%, tg -15.95%; keep :8070 without BIFOCAL)! Zero duplicate Colab or MI210 task (M1)."
    },
    {
      "seq": 24,
      "stage": 1,
      "verbatim": "23. INF-89 Colab: SDPO LoRA for a production role (COLAB-SDPO-LORA-STACK-PILOT-1, 3-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "ALREADY CLOSED END-TO-END (Colab GO PROMOTE_STACK epyc-root@5ca0e19dc / EIR@31af062cd 80/80 P12 guards + live MI210 :8083 assay HOLD in epyc-root@08779813d / EIR@dfa77caee6: greedy bugfix24 16/24->16/24, P12 37/40->38/40, speed -20.2% ABBA; keep off default-on)! Zero duplicate Colab or MI210 task (M1)."
    },
    {
      "seq": 25,
      "stage": 1,
      "verbatim": "24. INF-89 Colab: SkyCUA fast-action head (new, 8-16 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P13",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-SKYCUA-FAST-ACTION-HEAD-1 (P13, 8-16 G4-h, ZERO Gemma)."
    },
    {
      "seq": 26,
      "stage": 1,
      "verbatim": "25. INF-89 Colab: FROST4 recalibration with v0.3.2 K64 FP32 settings (new, 1-3 G4-h est., beat 0.02996 held KLD).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-FROST4-V032-FP32-RECALIB-1 (P12, 1-3 G4-h, 2.29 GiB streaming calibrator)."
    },
    {
      "seq": 27,
      "stage": 1,
      "verbatim": "26. INF-89 Colab: StopHarm on harder Qwen4 traces (MATH-500/AIME/code, 3-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P12",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-STOPHARM-QWEN4-HARD-TRACES-1 (P12, 3-4 G4-h, 8192-dim L26; now even higher ROI after StopHarm-27B hard_math GO 5d782523b & staged v15.1 MI210 297-314 t/s HC-tap parity 08779813d)."
    },
    {
      "seq": 28,
      "stage": 1,
      "verbatim": "27. INF-89 Colab: Semantic turn-taking head for local voice (new, 2-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P14",
      "reason": "Queued as unblocked immediate Colab S4 pilot COLAB-VOICE-SEMANTIC-TURN-HEAD-1 (P14, 2-4 G4-h)."
    },
    {
      "seq": 29,
      "stage": 1,
      "verbatim": "28. INF-89 Colab: Clipped-token suppression ablation vs SDPO (new, 3-4 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Sequenced cleanly behind zero-CU S3 loop/nonsense prep COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1 -> COLAB-CLIPSD-VS-SDPO-ABLATION-1 (P15, 3-4 G4-h)."
    },
    {
      "seq": 30,
      "stage": 1,
      "verbatim": "29. INF-89 Colab: Warm-started predictive coding on Qwen3-0.6B (low-medium, 2-3 G4-h est.).",
      "disposition": "planned",
      "plan_ref": "P15",
      "reason": "Queued as low-medium Wave-2 clean-room Colab S4 pilot COLAB-TANPC-WARMSTART-QWEN06B-1 (P15, 2-3 G4-h)."
    },
    {
      "seq": 31,
      "stage": 1,
      "verbatim": "30. INF-89 Colab: Uniform vs concentrated LoRA ranks (conditional, 3-6 G4-h, only if SDPO shows forgetting).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "RESOLVED / STAY HELD at 0.00 CU in M1: COLAB-SDPO-LORA-STACK-PILOT-1 passed 80/80 Colab P12 guards (5ca0e19dc) and 38/40 MI210 guards (08779813d) with zero forgetting trigger."
    },
    {
      "seq": 32,
      "stage": 1,
      "verbatim": "31. INF-89 Colab: PreCogKV bridge (conditional, 3-6 G4-h, only if NativeMapperV3 underperforms).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Preserved cleanly in M1 at 0.00 CU until local NativeMapperV3 screen runs."
    },
    {
      "seq": 33,
      "stage": 1,
      "verbatim": "32. INF-89 Colab: LoRA weight perturbation (low priority, 1-2 G4-h).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Preserved cleanly in M1 at 0.00 CU behind higher-ROI P12-P15 pilots."
    },
    {
      "seq": 34,
      "stage": 1,
      "verbatim": "33. INF-89 Colab held/blocked jobs: 27B PHOTON KV compressor & DS41F DFlash2 drafter on hold (0 G4-h); Qwen4 own-harness RL blocked; DF2-FT-1/DF2-BLOCK16/FlashHead closed.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "All standing holds, blocks, and closures preserved identically in M1 at 0.00 CU."
    }
  ],
  "outcome_reviews": {
    "L-P1-01": {
      "required_outcome": "ROCm 6.2 MI210 `FLASH_ATTN_EXT` 100% pass, same-symbol VGPR/scratch table (0 silent hazards, 0 blocking spills), AutoKernel asm scan, and safety verdict are filed in `epyc-inference-research` (frozen `v15.0` untouched)",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/kernel-champion-and-promotion.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1",
          "task_text": "- [ ] **KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1** [inference] Audit promoted `v15.0@bc695d6a00` / staged `v15.1@1c709ef77b` (`common.cuh:813` `ggml_cuda_mad`, Wave-10C `fattn-vec.cuh:25` `ggml_cuda_fattn_dot2_nv`, `mmq-vec-dot.cuh`) and AutoKernel `gfx90a` HIP generators (`INF-06`) for opaque `asm(\"v_dot2_f32_f16\")` wait-state hazards (`#36509`/`#36511`/`#33303`, `intake-5286`/`5287`/`5329`); execute `thelittlefireman#38` (`intake-5366`) same-symbol ROCm 6.2 MI210 IR/ISA/VGPR-spill + `test-backend-ops FLASH_ATTN_EXT` verification comparing `__builtin_amdgcn_fdot2` vs per-callsite template flag `ggml_cuda_mad<use_builtin>` across `fattn-vec`, `fattn-tile` D128/D256, and MMQ on experimental `v15.2` \u2014 done when: ROCm 6.2 MI210 `FLASH_ATTN_EXT` 100% pass, same-symbol VGPR/scratch table (0 silent hazards, 0 blocking spills), AutoKernel asm scan, and safety verdict are filed in `epyc-inference-research` (frozen `v15.0` untouched) [owner: S1]",
          "acceptance": "ROCm 6.2 MI210 FLASH_ATTN_EXT passes 100% with same-symbol VGPR/scratch audit and AutoKernel asm scan filed"
        }
      ]
    },
    "L-P2-01": {
      "required_outcome": "Generator script, targeted pytest + ruff pass, and rendered `v15.0`/`v15.1` sample tables from verified receipts are committed in `epyc-root`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/engineering-hygiene-backlog.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1",
          "task_text": "- [ ] **DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1** [non-inference] Implement Daniele's presentation steering (`Tundra v0.3.2` `HARDWARE.md` & `qwen4-35b-a3b.md`, `intake-5325`/`5337`/`5338`): build a receipt-driven release-notes and hardware-budget table generator anchored on our single-hardware identity (`MI210 + Zen 5 EPYC 9655 with 1.13 TB DDR5`) emitting reproducible MI210-only, EPYC+RAM-only, and MI210+EPYC split tables (`how much fits` per quant + KV dtype, `all experts resident` vs `partial residency` GPU expert counts, prefill, plain vs DFlash2 first/median tok/s, peak memory, and one-line determinism headline) directly from existing verified benchmark receipts \u2014 done when: Generator script, targeted pytest + ruff pass, and rendered `v15.0`/`v15.1` sample tables from verified receipts are committed in `epyc-root` [owner: S3]",
          "acceptance": "Receipt-driven single-hardware-identity budget-table generator + v15.0/v15.1 example output pass pytest & ruff"
        }
      ]
    },
    "L-P3-01": {
      "required_outcome": "MI210 `test-backend-ops` parity, VGPR/scratch audit, and paired Qwen4 `Q4_K_M` MoE prefill ABBA receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/kernel-champion-and-promotion.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1",
          "task_text": "- [ ] **KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1** [inference] Port MIT `llama.cpp #35995` (`intake-5330`, compile-time `J_dot` column bounds `j_lo`/`j_hi`/`J` with uniform wave break aligned to step `16` for `gfx90a` MFMA) and `#36297` (`intake-5290`, register-direct native `Q4_K`/`Q5_K` fragment loads, activations-only LDS, persistent CU blocks, and fused gate/up GLU) onto experimental `v15.2` MI210 `MUL_MAT_ID` prefill (preserving native ggml layout, Stream-K fixup full path, and VGPR isolation per `skip_cols` instantiation) \u2014 done when: MI210 `test-backend-ops` parity, VGPR/scratch audit, and paired Qwen4 `Q4_K_M` MoE prefill ABBA receipt are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "gfx90a MMQ skip-cols + register-direct Q4_K/Q5_K parity, VGPR audit, and Qwen4 prefill ABBA receipt filed"
        }
      ]
    },
    "L-P3-02": {
      "required_outcome": "MI210 AutoKernel microbench, cancellation/parity fixtures, and `Q4`/asymmetric-vs-`EXL3` attribution receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/autokernel-akx-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1",
          "task_text": "- [ ] **KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1** [inference] Extract and benchmark Apache-2.0 `vLLM #74496`/`#74827`/`#75117` and `ROCm/vllm #1513` (`intake-5292`/`5335`/`5336`/`5367`) principles inside AutoKernel (`INF-06`/`INF-80`) on MI210 `gfx90a` wave64: (a) group-aligned factored affine dequantization (`sc*(sum a_k q_k - zp*sum a_k)`) and bias-corrected FP16/BF16 nibble unpack in `RegDequant_VGPR`; (b) half-width `PACK_K` byte-interleaved K loads with aligned/offset/tail dispatch guards; and (c) adaptive routed M-row tile sizing (full/half/quarter with floor 16) keeping native `EXL3` trellis parity distinct from affine nibble dispatch \u2014 done when: MI210 AutoKernel microbench, cancellation/parity fixtures, and `Q4`/asymmetric-vs-`EXL3` attribution receipt are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "AutoKernel gfx90a factored-int4/PACK_K/adaptive-tile parity and attribution benchmark receipt filed"
        }
      ]
    },
    "L-P4-01": {
      "required_outcome": "MI210 parity (`max_abs_diff <= 1e-3` & greedy exact) and paired 32K/64K DFlash2 layer-latency ABBA receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/speculative-decoding.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1",
          "task_text": "- [ ] **KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1** [inference] Evaluate Apache-2.0 `SGLang #58863` (`intake-5291`) long-window draft SWA split-KV scheduling against promoted `v15.0` `HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1` on MI210 `gfx90a`: compare occupancy-scaled `n_splits = min(128, max(16, 128 // max(1, bs*hkv)))` bounded by `min(n_splits, cdiv(sw, block_n))` (excluding MLA heads and windows `<=2048`) plus per-output-row parallel 32-split stage-2 combine at 32K\u201364K prefixes \u2014 done when: MI210 parity (`max_abs_diff <= 1e-3` & greedy exact) and paired 32K/64K DFlash2 layer-latency ABBA receipt are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "MI210 DFlash2 split-KV128 + parallel stage-2 parity and 32K/64K ABBA receipt filed"
        }
      ]
    },
    "L-P4-02": {
      "required_outcome": "Hybrid MI210 precopy hit-rate delta, residency cutoff sweep (`<=25%` vs `>25%`), and BS=1/spec-verify ABBA receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/cpu-decode-roofline-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "KRN-HIP-HC-EXPERT-PRECOPY-GATE-1",
          "task_text": "- [ ] **KRN-HIP-HC-EXPERT-PRECOPY-GATE-1** [inference] Port Apache-2.0 `SGLang #59402` + `#64085` (`intake-5297`/`5334`) hyper-connection-aware next-layer expert precopy into experimental `v15.2` MI210 hybrid `-ncmoe` serving (`Qwen4-35B-A3B` / `DS41F`): apply layer `l+1` FFN hyper-connection mix to layer `l` residual streams on a side stream, gated strictly on expert residency `<=25%` and single-row decode (`rows <= 1`, skipping speculative multi-row verify) with explicit consume-and-clear per-step stream handoff guard \u2014 done when: Hybrid MI210 precopy hit-rate delta, residency cutoff sweep (`<=25%` vs `>25%`), and BS=1/spec-verify ABBA receipt are filed in `epyc-inference-research` [owner: S1]",
          "acceptance": "Hybrid MI210 HC-aware precopy hit-rate and residency-gate ABBA receipt filed"
        }
      ]
    },
    "L-P5-01": {
      "required_outcome": "Cool-48T Zen 5 `MXFP6_E2M3` KLD + `pp512`/`tg128` ladder receipt and MI210 MMVQ feasibility screen are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/quantization-and-low-bit.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1",
          "task_text": "- [ ] **CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1** [inference] Evaluate MIT `llama.cpp #36194` + `#36488` (`intake-5293`/`5331`) `MXFP6_E2M3` (`6.25 bpw`, two-plane low-4 + high-2 layout, x86 8x8 AVX-512 repack, `0xFF` E8M0 NaN parity) on `Cool-48T` Zen 5 EPYC (`pp512`/`tg128`/KLD vs `Q4_K_M`/`Q6_K`/`Q8_0`), and screen `#36327` (`intake-5365`) LUT-free integer-unpack `dp4a` MMVQ decode feasibility on MI210 `gfx90a` \u2014 done when: Cool-48T Zen 5 `MXFP6_E2M3` KLD + `pp512`/`tg128` ladder receipt and MI210 MMVQ feasibility screen are filed in `epyc-inference-research` [owner: S2+S1]",
          "acceptance": "Zen 5 MXFP6_E2M3 repack KLD/throughput ladder and MI210 MMVQ screen filed"
        }
      ]
    },
    "L-P5-02": {
      "required_outcome": "Affinity readback verification, 24-pair cross-slot determinism check (`0/24` diffs) + short-prompt cost table, and NPS4 cold-expert thread-cap sweep receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/numa-placement-and-contention.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/numa-placement-and-contention.md",
          "task_id": "CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1",
          "task_text": "- [ ] **CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1** [inference] Backport MIT `llama.cpp #36505`/`#36506` (`intake-5294`/`5332`, forwarding `--cpu-mask`/`--cpu-strict` to MoE-cache CPU-share pool, initializing draft/MTP threadpools from draft cpuparams, and routing all-generation MTP ubatches to decode pool) and `#36556` (`intake-5295`, average-rows-per-expert tiled CPU `MUL_MAT_ID` selection for cross-slot determinism) onto experimental `v15.2`, paired with an NPS4 Zen 5 CPU cold-expert thread-cap sweep below total core count (`intake-5326`) \u2014 done when: Affinity readback verification, 24-pair cross-slot determinism check (`0/24` diffs) + short-prompt cost table, and NPS4 cold-expert thread-cap sweep receipt are filed in `epyc-inference-research` [owner: S2+S1]",
          "acceptance": "MoE-cache/MTP affinity readback, 24-pair determinism receipt, and NPS4 thread-cap sweep filed"
        }
      ]
    },
    "L-P6-01": {
      "required_outcome": "Stream-head rollback tests, `#31711` hole-schedule replay across F16/`q8_0`/`q4_0`, and verified `llguidance` + `/v1/messages` server integration tests pass on MI210 and Zen 5",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/kv-cache-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1",
          "task_text": "- [ ] **KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1** [inference] Backport onto experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36542` (`intake-5318`) backend-independent physical stream-head rollback fix across ALL KV types + Flash Attention row-list batching across nonadjacent KV streams replayed on the `#31711` (`intake-5344`) uneven-retirement schedule and extended to `q8_0`/`q4_0`/OARS-KV eligibility; and (b) verified server-side `#36485` (`intake-5316`/`5342` fixing the PR's empty `apply()` mask-failure branch before fold!) + `#36514`/`#32321`/`#32332` (`intake-5317`/`5343`/`5368`) `/v1/messages` thinking-disabled & HTTP-400 effort rejection \u2014 done when: Stream-head rollback tests, `#31711` hole-schedule replay across F16/`q8_0`/`q4_0`, and verified `llguidance` + `/v1/messages` server integration tests pass on MI210 and Zen 5 [owner: S1+S2]",
          "acceptance": "Stream-head rollback, fragmented-slot row-list replay, and server llguidance/effort tests pass"
        }
      ]
    },
    "L-P6-02": {
      "required_outcome": "`SharedKvBudget` unit + OOM-floor tests, host+device activation-tag fail-closed tests, and 8-run greedy determinism parity receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/kv-cache-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1",
          "task_text": "- [ ] **KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1** [inference] Adopt MIT `Tundra` unreleased/v0.3.2 memory & activation-safety contracts on experimental `v15.2` (`gate: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1`): (a) `9f6f82e2` (`intake-5314`) `SharedKvBudget` sizing KV cells from measured free HBM minus pending expert+scratch with a strict one-context floor preempting expert residency for MI210 `-ncmoe`; and (b) `0aa3b0ac` + `v0.3.2` (`intake-5288`/`5289`/`5315`) typed K64 activation layout tags (`72 B` verify vs `80 B` prompt) validated host+device before dispatch, 32-row decoded-fragment prompt reuse, deterministic EP/non-timing-dependent CPU prefill routing, and fail-fast routed-LoRA rejection on FROST packs \u2014 done when: `SharedKvBudget` unit + OOM-floor tests, host+device activation-tag fail-closed tests, and 8-run greedy determinism parity receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "SharedKvBudget one-context floor, typed activation-tag fail-closed guard, and v0.3.2 determinism tests pass"
        }
      ]
    },
    "L-P7-01": {
      "required_outcome": "Precedence & scatter unit tests, Qwen 32K/59K draft-vocab acceptance/tok/s ABBA, and Philox Gumbel-max replay-invariance parity receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/speculative-decoding.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1",
          "task_text": "- [ ] **SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1** [inference] Backport and evaluate two speculative-decoding upgrades on experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36562` baked `d2t` + `#31031` runtime `--spec-draft-vocab` (`intake-5319`/`5341`, enforcing baked-over-runtime precedence, `SET_ROWS` post-softcap scatter, and `build-draft-vocab.py` 32K/59K Qwen corpus lists on `248,320`-vocab MTP & DFlash2); and (b) MIT `Tundra #96` (`intake-5340`) GPU-native 11+11+10-bit radix `top_k`/`min_p`/`top_p` + 44-bit uint64 fixed-point Philox Gumbel-max sampling inside captured DFlash2/PASTree-16 verify graphs \u2014 done when: Precedence & scatter unit tests, Qwen 32K/59K draft-vocab acceptance/tok/s ABBA, and Philox Gumbel-max replay-invariance parity receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "d2t/draft-vocab precedence + Qwen 32K/59K ABBA and Philox Gumbel-max parity receipt filed"
        }
      ]
    },
    "L-P8-01": {
      "required_outcome": "Strict LDD certifier, clean-room multi-turn tool-fidelity gate, and Q4_K_XL-vs-Q3_K reference audit pass targeted pytest + ruff in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/quantization-and-low-bit.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1",
          "task_text": "- [ ] **QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1** [non-inference] Upgrade the zero-CU quant-eval harness (`quant_loopchk.py` + `spec_dist_gate.py`, `0.00 CU`, clean-room EPYC-owned fixtures \u2014 zero code copy from unlicensed `x-space`): (a) add MIT `Tundra v0.3.2` (`intake-5288`) strict-argmax-certificate LDD (certifying unchanged top token only when every row is strictly inside exact argmax bound) + whole-answer top-token stability; (b) add turn-10+ multi-turn tool-call fidelity metrics (schema-valid rate/turn, leaked `<function=...>` XML, tool calls buried in thinking, silent `finish_reason=stop`, and gate-file-touch audit inspired by `x-space` `intake-5353`); and (c) record checked-in Qwen4 `UD-Q4_K_XL` (`91/100`, `92/2723` tool errors) vs `GSQ-RCO Q3_K-ngram-BF16` (`90/100`, `132/3037` tool errors, `intake-5351`..`5355`) as reference baselines for our local stock `Q4_K_M` vs dynamic `UD-Q4_K_XL` / `FROST` / `OARS-KV` gate \u2014 done when: Strict LDD certifier, clean-room multi-turn tool-fidelity gate, and Q4_K_XL-vs-Q3_K reference audit pass targeted pytest + ruff in `epyc-inference-research` [owner: S3]",
          "acceptance": "Strict LDD certifier + clean-room multi-turn tool-fidelity gate pass pytest & ruff"
        }
      ]
    },
    "L-P8-02": {
      "required_outcome": "Typed tool-leak/silent-stop retry tests and routine-tool effort-routing replay pass targeted pytest + ruff in `epyc-orchestrator`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/routing-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1",
          "task_text": "- [ ] **ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1** [non-inference] Harden `epyc-orchestrator` tool-call resilience and routine-tool effort routing (`0.00 CU`): (a) extend `LlamaServerBackend._with_tool_parse_retry` (`src/backends/llama_server.py`) with typed detection and bounded salvage/retry for leaked `<function=...>` XML in plain text, tool calls buried inside `<think>` blocks, and silent `finish_reason=stop` on tool-required turns (`intake-5327`); and (b) add an offline trace replay + default-off `non_ds41f_reasoning_effort` (`src/backends/repl_thinking_budget.py`) policy testing `medium`/`low` reasoning effort on routine tool calls vs `high` (measuring thinking-token reduction vs execution accuracy paired with StopHarm) \u2014 done when: Typed tool-leak/silent-stop retry tests and routine-tool effort-routing replay pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]",
          "acceptance": "Tool-leak/silent-stop salvage tests and routine-tool effort replay pass pytest & ruff"
        }
      ]
    },
    "L-P8-03": {
      "required_outcome": "Grammar fail-closed classification tests and `/v1/messages` thinking-disabled + HTTP-400 effort tests pass targeted pytest + ruff in `epyc-orchestrator`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/harness-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1",
          "task_text": "- [ ] **ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1** [non-inference] Harden `epyc-orchestrator` grammar-error and Anthropic thinking/effort protocol handling (`0.00 CU`, `intake-5316`/`5317`/`5342`/`5343`/`5368`): (a) classify deterministic `llguidance` grammar/schema rejection before endpoint failure accounting or fallback retry in `src/backends/llama_wire/results.py` & `llama_server.py` (preventing mid-stream fallback splice or silent unconstrained pass-through); and (b) map `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` (overriding `output_config.effort` for Qwen4 while honoring explicit `enable_thinking` and returning HTTP 400 on rejected effort levels per `#32332`) in `src/api/routes/anthropic_compat.py` \u2014 done when: Grammar fail-closed classification tests and `/v1/messages` thinking-disabled + HTTP-400 effort tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]",
          "acceptance": "Orchestrator fail-closed grammar classification and Anthropic thinking/effort tests pass pytest & ruff"
        }
      ]
    },
    "L-P9-01": {
      "required_outcome": "Asymmetric supervisor/takeover state-machine tests, `LocalPolicy` gating tests, and `RolloutVisionCache` LRU unit tests pass targeted pytest + ruff in `epyc-orchestrator`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/harness-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1",
          "task_text": "- [ ] **UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1** [non-inference] Implement zero-CU `SkyCUA` + `SpeedCUA` (`intake-5298`..`5300`/`5348`/`5350`/`5363`, Apache-2.0) orchestration primitives in `epyc-orchestrator`: (a) `LocalPolicy` deterministic escalation gating (`gate_scores`: max of `1 - top2_margin`, normalized op entropy, normalized spatial entropy, default `entropy_threshold=0.8` + stall detector) and `SpeedCUA` asymmetric escalation contract (at-most-one in-flight background supervisor merged at fast decision boundaries, takeover after 6 consecutive interventions bounded to 8 steps with handback observation, short-plan handoff across disjoint MI210/EPYC tiers, and blocking completion verifier rejecting exit-code-only success); and (b) frozen-encoder `RolloutVisionCache` LRU keyed on pixel SHA-256 + encoder version plus fast/native/dual timing accounting \u2014 done when: Asymmetric supervisor/takeover state-machine tests, `LocalPolicy` gating tests, and `RolloutVisionCache` LRU unit tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]",
          "acceptance": "LocalPolicy gating, SpeedCUA supervisor/takeover/blocking-review, and RolloutVisionCache tests pass pytest & ruff"
        }
      ]
    },
    "L-P9-02": {
      "required_outcome": "Resident-backbone `DynamicTap` numerical parity vs PyTorch `qwen35_fast.py` oracle, `prefix_bidir`/GDN test, and MI210/Zen 5 fast-step latency receipt are filed in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/speech-and-multimodal.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1",
          "task_text": "- [ ] **KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1** [inference] Prototype the Apache-2.0 `SkyCUA` (`intake-5298`/`5299`/`5348`/`5349`/`5364`) single-resident-backbone multimodal serving mechanics in experimental `llama.cpp` (`mtmd` / `qwen35`) on MI210 `gfx90a` and Zen 5 EPYC (rejecting FP8-KV-only gating on `gfx90a`): (a) `DynamicTap` sparse FP32 action-query-to-image-key raw attention-logit extraction without duplicating backbone weights; (b) `prefix_bidir` full-attention bidirectional prefill over 8 latent slots + action slot paired with causal GDN FP32 recurrent state; and (c) cross-turn visual-embedding LRU reuse benchmarked on `Qwen3.8-27B`/`Qwen3-VL` \u2014 done when: Resident-backbone `DynamicTap` numerical parity vs PyTorch `qwen35_fast.py` oracle, `prefix_bidir`/GDN test, and MI210/Zen 5 fast-step latency receipt are filed in `epyc-inference-research` [owner: S1+S2]",
          "acceptance": "llama.cpp DynamicTap + prefix_bidir parity vs PyTorch oracle and MI210/Zen 5 latency receipt filed"
        }
      ]
    },
    "L-P10-01": {
      "required_outcome": "Interax voice-spec tests and TinyASR onset/timestamp/TinyLID/TinyPar/hotword-LRU comparator tests pass targeted pytest + ruff in `epyc-orchestrator`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/speech-and-multimodal.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/speech-and-multimodal.md",
          "task_id": "SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1",
          "task_text": "- [ ] **SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1** [non-inference] Extend `epyc-orchestrator` local voice stack (`0.00 CU`, zero live `:9000` disturbance): (a) wire the `Qwen-Audio-4-Live` (`intake-5305`..`5310`) local architectural spec into `src/voice/interax_a2a_adapter.py` & `src/api/routes/voice.py` (independent foreground/background tool registries, mid-task add/modify/progress/cancel operation IDs, standby idle-slot release mode, independent TTFA instrumentation, and voice-identity-vs-style evaluation axes); and (b) extend `src/voice/tinyasr_adapter.py` & `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `tinyasr-server` `2e45ef69`/`520e3755` (`intake-5323`/`5324`) real speech-onset lead-in retention, `verbose_json` word/segment timestamps, `TinyLID` language detection + fallback flag, `TinyPar` post-turn paragraphing, and 8-entry LRU compiled hotword-graph cache with non-content cache telemetry \u2014 done when: Interax voice-spec tests and TinyASR onset/timestamp/TinyLID/TinyPar/hotword-LRU comparator tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]",
          "acceptance": "Interax Qwen-Audio-4 local spec + TinyASR TinyLID/TinyPar/hotword-LRU tests pass pytest & ruff"
        }
      ]
    },
    "L-P11-01": {
      "required_outcome": "Resolved-state snapshot supersession tests, CICM-style overwrite fixture, and RII surprisal-gap prescreen unit tests pass targeted pytest + ruff",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/memory-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1",
          "task_text": "- [ ] **MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1** [non-inference] Implement zero-CU updated-fact adherence controls (`0.00 CU`; explicitly declining RII/attention-routing for Interax mid-flight redirects in favor of deterministic snapshots per `intake-5357` Table 21 40/40): (a) add harness-side resolved-state snapshot / current-value supersession reminder to `epyc-orchestrator/src/graph/session_log.py` (`check_supersession`) & Interax detached snapshots plus CICM-style operational-history / deferred-log eval fixtures (`intake-5357`); and (b) add MIT `AryaFayyazi/RII` (`intake-5321`/`5356`) label-free user-vs-assistant surprisal-gap (`>0.5 nats/tok`) admission prescreen and dense/sparse offline CPU oracle to `INF-59` (`inf59_calkv_control_eval.py`) \u2014 done when: Resolved-state snapshot supersession tests, CICM-style overwrite fixture, and RII surprisal-gap prescreen unit tests pass targeted pytest + ruff [owner: S3]",
          "acceptance": "Resolved-state snapshot supersession + RII surprisal-gap prescreen tests pass pytest & ruff"
        }
      ]
    },
    "L-P11-02": {
      "required_outcome": "Canary fixture generator, paired ON/OFF egress-diff verifier, and structural-vs-content allowlist tests pass targeted pytest + ruff",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/engineering-hygiene-backlog.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/engineering-hygiene-backlog.md",
          "task_id": "SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1",
          "task_text": "- [ ] **SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1** [non-inference] Port MIT `alesha-pro/telemetry-audit` (`intake-5322`/`5361`/`5362`/`5369`) paired ON/OFF synthetic `.env` canary + `mitmproxy` egress-capture & failure-inclusive accounting methodology into an `epyc-orchestrator` CLI security audit harness (complementing `ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1` & `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`): verify per-sink allowlists, positive-control canary detection, and separation of content redaction (`is_redacted=1`) from structural telemetry across coding CLIs wired into `orch run` \u2014 done when: Canary fixture generator, paired ON/OFF egress-diff verifier, and structural-vs-content allowlist tests pass targeted pytest + ruff [owner: S3]",
          "acceptance": "Paired synthetic-canary CLI telemetry audit harness passes pytest & ruff"
        }
      ]
    },
    "L-P15-01": {
      "required_outcome": "Loop detector, disagreement/lexicon telemetry, nonsense-control wiring, and archived-rollout rescore receipt pass targeted pytest + ruff in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1",
          "task_text": "- [ ] **COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1** [non-inference] Zero-CU `colab_prep` instrumentation (`0.00 CU`; prereq unblocking `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): add `arXiv:2609.38995` (`intake-5358`) Table-2 terminal-loop-rate detector (period 2\u201350, `>=3` periods, `>=30` tokens reaching EOS), `arXiv:2612.50068` (`intake-5320`) offline disagreement diagnostics (`K0`, trigger rate at `tau=0.05`, `G_sup`, top-20%-entropy share), and `arXiv:2611.38946` (`intake-5359`) 227-token nonsense-teacher control + 106-word lexicon shift telemetry to `scripts/colab_prep/colab_stablereinforce_tam_vs_sdpo.py` and rescore archived SDPO rollouts offline \u2014 done when: Loop detector, disagreement/lexicon telemetry, nonsense-control wiring, and archived-rollout rescore receipt pass targeted pytest + ruff in `epyc-inference-research` [owner: S3]",
          "acceptance": "OPSD terminal-loop detector, disagreement/lexicon telemetry, and archived-rollout rescore pass pytest & ruff"
        }
      ]
    },
    "L-P12-01": {
      "required_outcome": "20/10 bit-exact resume smoke PASS, held-out KLD vs `0.02996` gate verdict, and SHA-256-verified FROST4 v0.3.2 artifacts + receipt are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-FROST4-V032-FP32-RECALIB-1",
          "task_text": "- [ ] **COLAB-FROST4-V032-FP32-RECALIB-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`1\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): recalibrate ONLY the `FROST4` down projections of frozen `Qwen4-35B-A3B` using `Tundra v0.3.2` (`intake-5288`) FP32 activation blocks of 64 matching the decoder via our proven `2.29 GiB` streaming calibrator (`EIR@edf5ed651`); promote NOTHING unless held-out logit KLD strictly beats our held `FROST4` checkpoint (`0.02996`, `d5e5a0938`), exporting SHA-256-verified codebook metadata + calibration stats for MI210/EPYC LDD/tool-fidelity validation \u2014 done when: 20/10 bit-exact resume smoke PASS, held-out KLD vs `0.02996` gate verdict, and SHA-256-verified FROST4 v0.3.2 artifacts + receipt are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "FROST4 v0.3.2 K64 down-proj recalibration passes 20/10 smoke and reports held-out KLD vs 0.02996"
        }
      ]
    },
    "L-P12-02": {
      "required_outcome": "20/10 bit-exact resume smoke PASS, certified savings vs lost-correct receipt across MATH-500/AIME/code, and SHA-256-verified predictor artifacts are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-STOPHARM-QWEN4-HARD-TRACES-1",
          "task_text": "- [ ] **COLAB-STOPHARM-QWEN4-HARD-TRACES-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): retrain the `Qwen4-35B-A3B` layer-26 `8,192`-dim StopHarm early-stopping predictor (`EIR@d39cc7405`) on harder MATH-500, AIME, and code reasoning traces (resolving the `3.97%` GSM8K ceiling now that `StopHarm-27B` hard_math just hit `-24.20%` tok @ `+0.56pp` acc in `5d782523b` and `1.75x`/`4.94x` live MI210 speedup while staged `v15.1@1c709ef77b` proved bit-exact `297\u2013314 t/s` Qwen4 HC-tap runtime in `08779813d`), certifying exact-binomial lost-correct bounds at `alpha={0.01,0.02,0.05}` and exporting SHA-256-verified predictor weights + certified thresholds for local MI210/EPYC validation \u2014 done when: 20/10 bit-exact resume smoke PASS, certified savings vs lost-correct receipt across MATH-500/AIME/code, and SHA-256-verified predictor artifacts are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "Qwen4 L26 StopHarm predictor retrained on hard traces with certified savings & SHA-256 weights archived"
        }
      ]
    },
    "L-P13-01": {
      "required_outcome": "Dataset preflight + 20/10 resume smoke PASS, held-out action agreement/refusal/KLD receipt, and SHA-256-verified LoRA/slot/head artifacts are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-SKYCUA-FAST-ACTION-HEAD-1",
          "task_text": "- [ ] **COLAB-SKYCUA-FAST-ACTION-HEAD-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`8\u201316 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume per stage + 20/10 smoke, ZERO Gemma): run a staged single-GPU `SkyCUA` (`intake-5298`..`5300`/`5345`..`5348`, Apache-2.0) pilot on a verified `Accio-Lab/SkyCUA-Data` subset starting with frozen `Qwen3.8-27B` (or a bounded 9B first-pass validation before 27B scale-up per steering `#24`), distilling slow-teacher pre-action hidden states (`cosine + 0.1 smooth-L1`) into 8 learned latent slots + `LoRA r=64` (from L12) + spatial action heads while keeping the backbone frozen, exporting SHA-256-verified GGUF-compatible LoRA/slots/heads for MI210/EPYC validation \u2014 done when: Dataset preflight + 20/10 resume smoke PASS, held-out action agreement/refusal/KLD receipt, and SHA-256-verified LoRA/slot/head artifacts are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "SkyCUA frozen-backbone fast-action head trained with stage checkpoints and SHA-256 artifacts archived"
        }
      ]
    },
    "L-P14-01": {
      "required_outcome": "20/10 resume smoke PASS, held-out per-class accuracy + false-interruption/latency receipt, and SHA-256-verified classifier artifacts are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-VOICE-SEMANTIC-TURN-HEAD-1",
          "task_text": "- [ ] **COLAB-VOICE-SEMANTIC-TURN-HEAD-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`2\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): train a lightweight 4-class semantic turn-taking classifier (`hesitation`, `backchannel`, `added_input`, `interruption`, inspired by `Qwen-Audio-4-Live` `intake-5305`/`5306`) over frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/EOU timing features for local Interax foreground/background voice shadow mode, exporting SHA-256-verified classifier weights and calibrated false-interruption thresholds \u2014 done when: 20/10 resume smoke PASS, held-out per-class accuracy + false-interruption/latency receipt, and SHA-256-verified classifier artifacts are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "4-class semantic turn-taking head trained on frozen Qwen+TinyASR features with SHA-256 weights archived"
        }
      ]
    },
    "L-P15-02": {
      "required_outcome": "20/10 resume smoke PASS, paired reasoning/tool-retention/terminal-loop/KLD verdict vs `SDPO (lam=1)`, and SHA-256-verified GGUF LoRAs are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-CLIPSD-VS-SDPO-ABLATION-1",
          "task_text": "- [ ] **COLAB-CLIPSD-VS-SDPO-ABLATION-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`**, ZERO Gemma): run a paired `Qwen3-4B-Instruct-2507` uniform `r=16` LoRA ablation pitting pointwise-clipped FKL (`tau=0.05`, `intake-5320`, with `5359` nonsense-context control and `5358` late-window decay/switch guard) against promoted incumbent `SDPO (lam=1)` with prior-role replay, `P12` tool-calling retention guard, and `5358` Table-2 terminal-loop-rate detector, exporting SHA-256-verified GGUF LoRAs for MI210/EPYC validation \u2014 done when: 20/10 resume smoke PASS, paired reasoning/tool-retention/terminal-loop/KLD verdict vs `SDPO (lam=1)`, and SHA-256-verified GGUF LoRAs are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "Clipped-SD vs SDPO ablation passes P12 + terminal-loop guards with paired verdict and GGUF LoRAs archived"
        }
      ]
    },
    "L-P15-03": {
      "required_outcome": "20/10 resume smoke PASS, cold-vs-warm-start relaxation timing/cosine/PPL receipt, and resumable checkpoint metadata are archived in `epyc-inference-research`",
      "review_status": "preserved",
      "review_basis": "Independent review confirmed consumer gap in handoffs/active/colab-training-program.md, zero task-ID collision, and clean hardware/license compliance.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-TANPC-WARMSTART-QWEN06B-1",
          "task_text": "- [ ] **COLAB-TANPC-WARMSTART-QWEN06B-1** [inference] Colab S4 (`INF-89`, low-medium priority behind `P12`\u2013`P14` & `COLAB-CLIPSD-VS-SDPO-ABLATION-1`, operator-approved per Dec-8 decision, budget **`2\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma, clean-room implementation since `rel-int/ScalingPCtoLLMs` has no LICENSE file): run a short paired comparison on real `Qwen3-0.6B` (`intake-5311`/`5360` hyperparameters, `beta=0.05`, `lmin=0.38`, `stop_tol=1e-2`) pitting cold vs warm-started TanPC relaxation (with separate FP32 displacement buffer) against backpropagation, measuring gradient cosine, relaxation steps, wall-clock ratio (`vs 11.9x`), and validation perplexity \u2014 done when: 20/10 resume smoke PASS, cold-vs-warm-start relaxation timing/cosine/PPL receipt, and resumable checkpoint metadata are archived in `epyc-inference-research` [owner: S4]",
          "acceptance": "Clean-room Qwen3-0.6B cold vs warm-start TanPC timing/cosine/PPL receipt archived"
        }
      ]
    },
    "L-M1-01": {
      "required_outcome": "Track already-closed end-to-end BIFOCAL v3 (025ca3aad Colab GO -> 08779813d MI210 Stage-B NO-GO) and SDPO 27B (5ca0e19dc Colab GO -> 08779813d MI210 HOLD) with zero duplicate Colab or MI210 spend, mark conditional #30 resolved by 80/80 Colab + 38/40 MI210 P12 guards, and preserve standing holds/blocks (#31-#33) at 0.00 CU.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition M1.",
      "task_refs": []
    },
    "L-M2-01": {
      "required_outcome": "Monitor gfx950 FP8 KV fold (#57820), split-graph OOM eviction (#92), 4-GPU PCIe-3.0 32 MiB relay (INLINE-2), and FP32 LoRA accumulator hygiene behind primary P3/P5/P6 outcomes.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition M2.",
      "task_refs": []
    },
    "L-M3-01": {
      "required_outcome": "Record SGLang #47779 as already_covered in v15.0@bc695d6a00 (zero duplicate kernel box) and monitor open-weight successors to API-only Qwen-Audio-4.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition M3.",
      "task_refs": []
    },
    "L-M4-01": {
      "required_outcome": "Monitor Teacher Reversal Alignment, Modified Budget Forcing, and SpeedCUA asymmetric self-play RL at 0.00 CU behind P13/P15 outcomes.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition M4.",
      "task_refs": []
    },
    "L-K1-01": {
      "required_outcome": "Log 1 exact input KB duplicate (Tundra v0.3.1 = intake-5209) and 2 Wave-0 expansion KB hits (intake-3629, intake-3434) without duplicate IDs.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition K1.",
      "task_refs": []
    },
    "L-K2-01": {
      "required_outcome": "Archive full 3-wave saturation custody (84 entries across 37 workers), 3 quarantined inlines, 0 MITNC-1.0 audit, and quality/SC76 SHA-256 receipts.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition K2.",
      "task_refs": []
    },
    "L-D1-01": {
      "required_outcome": "Decline verbatim code copy from unlicensed repositories (xpid-dev/x-space and rel-int/ScalingPCtoLLMs carry no LICENSE file); use strictly clean-room EPYC-owned fixtures and recipes.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition decline:D1-unlicensed-cleanroom.",
      "task_refs": []
    },
    "L-D2-01": {
      "required_outcome": "Decline NVIDIA/gfx950-only paths that conflict with MI210 gfx90a hardware invariants (FP8-KV-gated vLLM prefix caching, SM86 PTX FTZ inline kernels, gfx950 FP8 E4M3FN direct fold, CUDA-only MLA/NVFP4 paths) while porting underlying principles cleanly.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition decline:D2-foreign-isa-fp8-guard.",
      "task_refs": []
    },
    "L-D3-01": {
      "required_outcome": "Decline scientifically falsified or mismatched paths: zero-shot dense-to-MoE slicing (GSM8K 83%->5%), direct NVMe bypass over OS page cache (-45%..-92%), RII/attention-routing for Interax mid-flight redirects (replaced by deterministic resolved snapshots 40/40), inference-time KV displacement buffers, and pure-CPU Zen 5 expert precopy.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition decline:D3-falsified-or-mismatched.",
      "task_refs": []
    },
    "L-D4-01": {
      "required_outcome": "Decline cloud API lock-in (hosted Qwen-Audio-4 API dependency), interactive browser-only SPA demo (intake-5313), top-1 BCE analysis surrogate (intake-5320), and duplicate Colab/MI210 reruns of already-closed BIFOCAL v3 / SDPO 27B.",
      "review_status": "closed-with-basis",
      "review_basis": "Reviewed against live epyc-root@08779813d, epyc-orchestrator@376611543, epyc-inference-research@dfa77caee, promoted llama.cpp v15.0@bc695d6a00, staged GPU v15.1@1c709ef77b and assigned explicit terminal disposition decline:D4-hosted-api-and-duplicates.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-HIP-FDOT2-GFX90A-SAFETY-AND-SPILL-1** [inference] Audit promoted `v15.0@bc695d6a00` / staged `v15.1@1c709ef77b` (`common.cuh:813` `ggml_cuda_mad`, Wave-10C `fattn-vec.cuh:25` `ggml_cuda_fattn_dot2_nv`, `mmq-vec-dot.cuh`) and AutoKernel `gfx90a` HIP generators (`INF-06`) for opaque `asm(\"v_dot2_f32_f16\")` wait-state hazards (`#36509`/`#36511`/`#33303`, `intake-5286`/`5287`/`5329`); execute `thelittlefireman#38` (`intake-5366`) same-symbol ROCm 6.2 MI210 IR/ISA/VGPR-spill + `test-backend-ops FLASH_ATTN_EXT` verification comparing `__builtin_amdgcn_fdot2` vs per-callsite template flag `ggml_cuda_mad<use_builtin>` across `fattn-vec`, `fattn-tile` D128/D256, and MMQ on experimental `v15.2` \u2014 done when: ROCm 6.2 MI210 `FLASH_ATTN_EXT` 100% pass, same-symbol VGPR/scratch table (0 silent hazards, 0 blocking spills), AutoKernel asm scan, and safety verdict are filed in `epyc-inference-research` (frozen `v15.0` untouched) [owner: S1]"
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **DOCS-SINGLE-HW-IDENTITY-BUDGET-TABLES-1** [non-inference] Implement Daniele's presentation steering (`Tundra v0.3.2` `HARDWARE.md` & `qwen4-35b-a3b.md`, `intake-5325`/`5337`/`5338`): build a receipt-driven release-notes and hardware-budget table generator anchored on our single-hardware identity (`MI210 + Zen 5 EPYC 9655 with 1.13 TB DDR5`) emitting reproducible MI210-only, EPYC+RAM-only, and MI210+EPYC split tables (`how much fits` per quant + KV dtype, `all experts resident` vs `partial residency` GPU expert counts, prefill, plain vs DFlash2 first/median tok/s, peak memory, and one-line determinism headline) directly from existing verified benchmark receipts \u2014 done when: Generator script, targeted pytest + ruff pass, and rendered `v15.0`/`v15.1` sample tables from verified receipts are committed in `epyc-root` [owner: S3]"
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **KRN-HIP-Q4K-MMQ-REGDIRECT-SKIPCOLS-1** [inference] Port MIT `llama.cpp #35995` (`intake-5330`, compile-time `J_dot` column bounds `j_lo`/`j_hi`/`J` with uniform wave break aligned to step `16` for `gfx90a` MFMA) and `#36297` (`intake-5290`, register-direct native `Q4_K`/`Q5_K` fragment loads, activations-only LDS, persistent CU blocks, and fused gate/up GLU) onto experimental `v15.2` MI210 `MUL_MAT_ID` prefill (preserving native ggml layout, Stream-K fixup full path, and VGPR isolation per `skip_cols` instantiation) \u2014 done when: MI210 `test-backend-ops` parity, VGPR/scratch audit, and paired Qwen4 `Q4_K_M` MoE prefill ABBA receipt are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **KRN-HIP-FACT4-PACKK-AND-ADAPTIVE-TILE-1** [inference] Extract and benchmark Apache-2.0 `vLLM #74496`/`#74827`/`#75117` and `ROCm/vllm #1513` (`intake-5292`/`5335`/`5336`/`5367`) principles inside AutoKernel (`INF-06`/`INF-80`) on MI210 `gfx90a` wave64: (a) group-aligned factored affine dequantization (`sc*(sum a_k q_k - zp*sum a_k)`) and bias-corrected FP16/BF16 nibble unpack in `RegDequant_VGPR`; (b) half-width `PACK_K` byte-interleaved K loads with aligned/offset/tail dispatch guards; and (c) adaptive routed M-row tile sizing (full/half/quarter with floor 16) keeping native `EXL3` trellis parity distinct from affine nibble dispatch \u2014 done when: MI210 AutoKernel microbench, cancellation/parity fixtures, and `Q4`/asymmetric-vs-`EXL3` attribution receipt are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **KRN-HIP-DFLASH-SPLITKV128-AND-STAGE2-1** [inference] Evaluate Apache-2.0 `SGLang #58863` (`intake-5291`) long-window draft SWA split-KV scheduling against promoted `v15.0` `HIP-DFLASH2-SWA-SPLITKV-AND-LDS-1` on MI210 `gfx90a`: compare occupancy-scaled `n_splits = min(128, max(16, 128 // max(1, bs*hkv)))` bounded by `min(n_splits, cdiv(sw, block_n))` (excluding MLA heads and windows `<=2048`) plus per-output-row parallel 32-split stage-2 combine at 32K\u201364K prefixes \u2014 done when: MI210 parity (`max_abs_diff <= 1e-3` & greedy exact) and paired 32K/64K DFlash2 layer-latency ABBA receipt are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **KRN-HIP-HC-EXPERT-PRECOPY-GATE-1** [inference] Port Apache-2.0 `SGLang #59402` + `#64085` (`intake-5297`/`5334`) hyper-connection-aware next-layer expert precopy into experimental `v15.2` MI210 hybrid `-ncmoe` serving (`Qwen4-35B-A3B` / `DS41F`): apply layer `l+1` FFN hyper-connection mix to layer `l` residual streams on a side stream, gated strictly on expert residency `<=25%` and single-row decode (`rows <= 1`, skipping speculative multi-row verify) with explicit consume-and-clear per-step stream handoff guard \u2014 done when: Hybrid MI210 precopy hit-rate delta, residency cutoff sweep (`<=25%` vs `>25%`), and BS=1/spec-verify ABBA receipt are filed in `epyc-inference-research` [owner: S1]"
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **CPU-MXFP6-REPACK-AND-MMVQ-SCREEN-1** [inference] Evaluate MIT `llama.cpp #36194` + `#36488` (`intake-5293`/`5331`) `MXFP6_E2M3` (`6.25 bpw`, two-plane low-4 + high-2 layout, x86 8x8 AVX-512 repack, `0xFF` E8M0 NaN parity) on `Cool-48T` Zen 5 EPYC (`pp512`/`tg128`/KLD vs `Q4_K_M`/`Q6_K`/`Q8_0`), and screen `#36327` (`intake-5365`) LUT-free integer-unpack `dp4a` MMVQ decode feasibility on MI210 `gfx90a` \u2014 done when: Cool-48T Zen 5 `MXFP6_E2M3` KLD + `pp512`/`tg128` ladder receipt and MI210 MMVQ feasibility screen are filed in `epyc-inference-research` [owner: S2+S1]"
    },
    {
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "task_text": "- [ ] **CPU-MOECACHE-AFFINITY-AND-AVGROWS-MMID-1** [inference] Backport MIT `llama.cpp #36505`/`#36506` (`intake-5294`/`5332`, forwarding `--cpu-mask`/`--cpu-strict` to MoE-cache CPU-share pool, initializing draft/MTP threadpools from draft cpuparams, and routing all-generation MTP ubatches to decode pool) and `#36556` (`intake-5295`, average-rows-per-expert tiled CPU `MUL_MAT_ID` selection for cross-slot determinism) onto experimental `v15.2`, paired with an NPS4 Zen 5 CPU cold-expert thread-cap sweep below total core count (`intake-5326`) \u2014 done when: Affinity readback verification, 24-pair cross-slot determinism check (`0/24` diffs) + short-prompt cost table, and NPS4 cold-expert thread-cap sweep receipt are filed in `epyc-inference-research` [owner: S2+S1]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-STREAMHEAD-ROLLBACK-AND-ROWLIST-1** [inference] Backport onto experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36542` (`intake-5318`) backend-independent physical stream-head rollback fix across ALL KV types + Flash Attention row-list batching across nonadjacent KV streams replayed on the `#31711` (`intake-5344`) uneven-retirement schedule and extended to `q8_0`/`q4_0`/OARS-KV eligibility; and (b) verified server-side `#36485` (`intake-5316`/`5342` fixing the PR's empty `apply()` mask-failure branch before fold!) + `#36514`/`#32321`/`#32332` (`intake-5317`/`5343`/`5368`) `/v1/messages` thinking-disabled & HTTP-400 effort rejection \u2014 done when: Stream-head rollback tests, `#31711` hole-schedule replay across F16/`q8_0`/`q4_0`, and verified `llguidance` + `/v1/messages` server integration tests pass on MI210 and Zen 5 [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **KV-SHARED-BUDGET-FLOOR-AND-ACT-TAG-1** [inference] Adopt MIT `Tundra` unreleased/v0.3.2 memory & activation-safety contracts on experimental `v15.2` (`gate: KRN-FROST-GFX90A-ZEN5-PORT-AND-OVERFLOW-1`): (a) `9f6f82e2` (`intake-5314`) `SharedKvBudget` sizing KV cells from measured free HBM minus pending expert+scratch with a strict one-context floor preempting expert residency for MI210 `-ncmoe`; and (b) `0aa3b0ac` + `v0.3.2` (`intake-5288`/`5289`/`5315`) typed K64 activation layout tags (`72 B` verify vs `80 B` prompt) validated host+device before dispatch, 32-row decoded-fragment prompt reuse, deterministic EP/non-timing-dependent CPU prefill routing, and fail-fast routed-LoRA rejection on FROST packs \u2014 done when: `SharedKvBudget` unit + OOM-floor tests, host+device activation-tag fail-closed tests, and 8-run greedy determinism parity receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-D2T-DRAFTVOCAB-AND-PHILOX-TREE-1** [inference] Backport and evaluate two speculative-decoding upgrades on experimental `v15.2` MI210 + Zen 5: (a) MIT `llama.cpp #36562` baked `d2t` + `#31031` runtime `--spec-draft-vocab` (`intake-5319`/`5341`, enforcing baked-over-runtime precedence, `SET_ROWS` post-softcap scatter, and `build-draft-vocab.py` 32K/59K Qwen corpus lists on `248,320`-vocab MTP & DFlash2); and (b) MIT `Tundra #96` (`intake-5340`) GPU-native 11+11+10-bit radix `top_k`/`min_p`/`top_p` + 44-bit uint64 fixed-point Philox Gumbel-max sampling inside captured DFlash2/PASTree-16 verify graphs \u2014 done when: Precedence & scatter unit tests, Qwen 32K/59K draft-vocab acceptance/tok/s ABBA, and Philox Gumbel-max replay-invariance parity receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-LDD-CERT-AND-MULTITURN-TOOLGATE-1** [non-inference] Upgrade the zero-CU quant-eval harness (`quant_loopchk.py` + `spec_dist_gate.py`, `0.00 CU`, clean-room EPYC-owned fixtures \u2014 zero code copy from unlicensed `x-space`): (a) add MIT `Tundra v0.3.2` (`intake-5288`) strict-argmax-certificate LDD (certifying unchanged top token only when every row is strictly inside exact argmax bound) + whole-answer top-token stability; (b) add turn-10+ multi-turn tool-call fidelity metrics (schema-valid rate/turn, leaked `<function=...>` XML, tool calls buried in thinking, silent `finish_reason=stop`, and gate-file-touch audit inspired by `x-space` `intake-5353`); and (c) record checked-in Qwen4 `UD-Q4_K_XL` (`91/100`, `92/2723` tool errors) vs `GSQ-RCO Q3_K-ngram-BF16` (`90/100`, `132/3037` tool errors, `intake-5351`..`5355`) as reference baselines for our local stock `Q4_K_M` vs dynamic `UD-Q4_K_XL` / `FROST` / `OARS-KV` gate \u2014 done when: Strict LDD certifier, clean-room multi-turn tool-fidelity gate, and Q4_K_XL-vs-Q3_K reference audit pass targeted pytest + ruff in `epyc-inference-research` [owner: S3]"
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ORCH-TOOL-LEAK-SALVAGE-AND-EFFORT-ROUTE-1** [non-inference] Harden `epyc-orchestrator` tool-call resilience and routine-tool effort routing (`0.00 CU`): (a) extend `LlamaServerBackend._with_tool_parse_retry` (`src/backends/llama_server.py`) with typed detection and bounded salvage/retry for leaked `<function=...>` XML in plain text, tool calls buried inside `<think>` blocks, and silent `finish_reason=stop` on tool-required turns (`intake-5327`); and (b) add an offline trace replay + default-off `non_ds41f_reasoning_effort` (`src/backends/repl_thinking_budget.py`) policy testing `medium`/`low` reasoning effort on routine tool calls vs `high` (measuring thinking-token reduction vs execution accuracy paired with StopHarm) \u2014 done when: Typed tool-leak/silent-stop retry tests and routine-tool effort-routing replay pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **ORCH-LLGUIDANCE-FAILCLOSED-AND-THINKNONE-1** [non-inference] Harden `epyc-orchestrator` grammar-error and Anthropic thinking/effort protocol handling (`0.00 CU`, `intake-5316`/`5317`/`5342`/`5343`/`5368`): (a) classify deterministic `llguidance` grammar/schema rejection before endpoint failure accounting or fallback retry in `src/backends/llama_wire/results.py` & `llama_server.py` (preventing mid-stream fallback splice or silent unconstrained pass-through); and (b) map `/v1/messages` `thinking.type=disabled -> reasoning_effort=none` (overriding `output_config.effort` for Qwen4 while honoring explicit `enable_thinking` and returning HTTP 400 on rejected effort levels per `#32332`) in `src/api/routes/anthropic_compat.py` \u2014 done when: Grammar fail-closed classification tests and `/v1/messages` thinking-disabled + HTTP-400 effort tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]"
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **UFH-SKYCUA-ASYM-SUPERVISOR-AND-VCACHE-1** [non-inference] Implement zero-CU `SkyCUA` + `SpeedCUA` (`intake-5298`..`5300`/`5348`/`5350`/`5363`, Apache-2.0) orchestration primitives in `epyc-orchestrator`: (a) `LocalPolicy` deterministic escalation gating (`gate_scores`: max of `1 - top2_margin`, normalized op entropy, normalized spatial entropy, default `entropy_threshold=0.8` + stall detector) and `SpeedCUA` asymmetric escalation contract (at-most-one in-flight background supervisor merged at fast decision boundaries, takeover after 6 consecutive interventions bounded to 8 steps with handback observation, short-plan handoff across disjoint MI210/EPYC tiers, and blocking completion verifier rejecting exit-code-only success); and (b) frozen-encoder `RolloutVisionCache` LRU keyed on pixel SHA-256 + encoder version plus fast/native/dual timing accounting \u2014 done when: Asymmetric supervisor/takeover state-machine tests, `LocalPolicy` gating tests, and `RolloutVisionCache` LRU unit tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **KRN-SKYCUA-RESIDENT-TAP-AND-BIDIR-1** [inference] Prototype the Apache-2.0 `SkyCUA` (`intake-5298`/`5299`/`5348`/`5349`/`5364`) single-resident-backbone multimodal serving mechanics in experimental `llama.cpp` (`mtmd` / `qwen35`) on MI210 `gfx90a` and Zen 5 EPYC (rejecting FP8-KV-only gating on `gfx90a`): (a) `DynamicTap` sparse FP32 action-query-to-image-key raw attention-logit extraction without duplicating backbone weights; (b) `prefix_bidir` full-attention bidirectional prefill over 8 latent slots + action slot paired with causal GDN FP32 recurrent state; and (c) cross-turn visual-embedding LRU reuse benchmarked on `Qwen3.8-27B`/`Qwen3-VL` \u2014 done when: Resident-backbone `DynamicTap` numerical parity vs PyTorch `qwen35_fast.py` oracle, `prefix_bidir`/GDN test, and MI210/Zen 5 fast-step latency receipt are filed in `epyc-inference-research` [owner: S1+S2]"
    },
    {
      "owner": "handoffs/active/speech-and-multimodal.md",
      "task_text": "- [ ] **SPEECH-QWENAUDIO-SPEC-AND-TINYASR-LID-1** [non-inference] Extend `epyc-orchestrator` local voice stack (`0.00 CU`, zero live `:9000` disturbance): (a) wire the `Qwen-Audio-4-Live` (`intake-5305`..`5310`) local architectural spec into `src/voice/interax_a2a_adapter.py` & `src/api/routes/voice.py` (independent foreground/background tool registries, mid-task add/modify/progress/cancel operation IDs, standby idle-slot release mode, independent TTFA instrumentation, and voice-identity-vs-style evaluation axes); and (b) extend `src/voice/tinyasr_adapter.py` & `scripts/benchmark/tinyasr_vs_whisper_offline_compare.py` with Apache-2.0 `tinyasr-server` `2e45ef69`/`520e3755` (`intake-5323`/`5324`) real speech-onset lead-in retention, `verbose_json` word/segment timestamps, `TinyLID` language detection + fallback flag, `TinyPar` post-turn paragraphing, and 8-entry LRU compiled hotword-graph cache with non-content cache telemetry \u2014 done when: Interax voice-spec tests and TinyASR onset/timestamp/TinyLID/TinyPar/hotword-LRU comparator tests pass targeted pytest + ruff in `epyc-orchestrator` [owner: S3]"
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-RESOLVED-SNAPSHOT-AND-RII-PRESCREEN-1** [non-inference] Implement zero-CU updated-fact adherence controls (`0.00 CU`; explicitly declining RII/attention-routing for Interax mid-flight redirects in favor of deterministic snapshots per `intake-5357` Table 21 40/40): (a) add harness-side resolved-state snapshot / current-value supersession reminder to `epyc-orchestrator/src/graph/session_log.py` (`check_supersession`) & Interax detached snapshots plus CICM-style operational-history / deferred-log eval fixtures (`intake-5357`); and (b) add MIT `AryaFayyazi/RII` (`intake-5321`/`5356`) label-free user-vs-assistant surprisal-gap (`>0.5 nats/tok`) admission prescreen and dense/sparse offline CPU oracle to `INF-59` (`inf59_calkv_control_eval.py`) \u2014 done when: Resolved-state snapshot supersession tests, CICM-style overwrite fixture, and RII surprisal-gap prescreen unit tests pass targeted pytest + ruff [owner: S3]"
    },
    {
      "owner": "handoffs/active/engineering-hygiene-backlog.md",
      "task_text": "- [ ] **SEC-ORCH-CLI-CANARY-TELEMETRY-AUDIT-1** [non-inference] Port MIT `alesha-pro/telemetry-audit` (`intake-5322`/`5361`/`5362`/`5369`) paired ON/OFF synthetic `.env` canary + `mitmproxy` egress-capture & failure-inclusive accounting methodology into an `epyc-orchestrator` CLI security audit harness (complementing `ORCH-HERMES-OVERHEAD-PARITY-AND-REDACT-1` & `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1`): verify per-sink allowlists, positive-control canary detection, and separation of content redaction (`is_redacted=1`) from structural telemetry across coding CLIs wired into `orch run` \u2014 done when: Canary fixture generator, paired ON/OFF egress-diff verifier, and structural-vs-content allowlist tests pass targeted pytest + ruff [owner: S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1** [non-inference] Zero-CU `colab_prep` instrumentation (`0.00 CU`; prereq unblocking `COLAB-CLIPSD-VS-SDPO-ABLATION-1`): add `arXiv:2609.38995` (`intake-5358`) Table-2 terminal-loop-rate detector (period 2\u201350, `>=3` periods, `>=30` tokens reaching EOS), `arXiv:2612.50068` (`intake-5320`) offline disagreement diagnostics (`K0`, trigger rate at `tau=0.05`, `G_sup`, top-20%-entropy share), and `arXiv:2611.38946` (`intake-5359`) 227-token nonsense-teacher control + 106-word lexicon shift telemetry to `scripts/colab_prep/colab_stablereinforce_tam_vs_sdpo.py` and rescore archived SDPO rollouts offline \u2014 done when: Loop detector, disagreement/lexicon telemetry, nonsense-control wiring, and archived-rollout rescore receipt pass targeted pytest + ruff in `epyc-inference-research` [owner: S3]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-FROST4-V032-FP32-RECALIB-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`1\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): recalibrate ONLY the `FROST4` down projections of frozen `Qwen4-35B-A3B` using `Tundra v0.3.2` (`intake-5288`) FP32 activation blocks of 64 matching the decoder via our proven `2.29 GiB` streaming calibrator (`EIR@edf5ed651`); promote NOTHING unless held-out logit KLD strictly beats our held `FROST4` checkpoint (`0.02996`, `d5e5a0938`), exporting SHA-256-verified codebook metadata + calibration stats for MI210/EPYC LDD/tool-fidelity validation \u2014 done when: 20/10 bit-exact resume smoke PASS, held-out KLD vs `0.02996` gate verdict, and SHA-256-verified FROST4 v0.3.2 artifacts + receipt are archived in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-STOPHARM-QWEN4-HARD-TRACES-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): retrain the `Qwen4-35B-A3B` layer-26 `8,192`-dim StopHarm early-stopping predictor (`EIR@d39cc7405`) on harder MATH-500, AIME, and code reasoning traces (resolving the `3.97%` GSM8K ceiling now that `StopHarm-27B` hard_math just hit `-24.20%` tok @ `+0.56pp` acc in `5d782523b` and `1.75x`/`4.94x` live MI210 speedup while staged `v15.1@1c709ef77b` proved bit-exact `297\u2013314 t/s` Qwen4 HC-tap runtime in `08779813d`), certifying exact-binomial lost-correct bounds at `alpha={0.01,0.02,0.05}` and exporting SHA-256-verified predictor weights + certified thresholds for local MI210/EPYC validation \u2014 done when: 20/10 bit-exact resume smoke PASS, certified savings vs lost-correct receipt across MATH-500/AIME/code, and SHA-256-verified predictor artifacts are archived in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-SKYCUA-FAST-ACTION-HEAD-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`8\u201316 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume per stage + 20/10 smoke, ZERO Gemma): run a staged single-GPU `SkyCUA` (`intake-5298`..`5300`/`5345`..`5348`, Apache-2.0) pilot on a verified `Accio-Lab/SkyCUA-Data` subset starting with frozen `Qwen3.8-27B` (or a bounded 9B first-pass validation before 27B scale-up per steering `#24`), distilling slow-teacher pre-action hidden states (`cosine + 0.1 smooth-L1`) into 8 learned latent slots + `LoRA r=64` (from L12) + spatial action heads while keeping the backbone frozen, exporting SHA-256-verified GGUF-compatible LoRA/slots/heads for MI210/EPYC validation \u2014 done when: Dataset preflight + 20/10 resume smoke PASS, held-out action agreement/refusal/KLD receipt, and SHA-256-verified LoRA/slot/head artifacts are archived in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-VOICE-SEMANTIC-TURN-HEAD-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`2\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma): train a lightweight 4-class semantic turn-taking classifier (`hesitation`, `backchannel`, `added_input`, `interruption`, inspired by `Qwen-Audio-4-Live` `intake-5305`/`5306`) over frozen local Qwen/Qwen4 hidden states plus TinyASR acoustic/EOU timing features for local Interax foreground/background voice shadow mode, exporting SHA-256-verified classifier weights and calibrated false-interruption thresholds \u2014 done when: 20/10 resume smoke PASS, held-out per-class accuracy + false-interruption/latency receipt, and SHA-256-verified classifier artifacts are archived in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-CLIPSD-VS-SDPO-ABLATION-1** [inference] Colab S4 (`INF-89`, operator-approved per Dec-8 decision, budget **`3\u20134 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, **sequenced behind `COLAB-OPSD-LOOPDETECT-AND-NONSENSE-PREP-1`**, ZERO Gemma): run a paired `Qwen3-4B-Instruct-2507` uniform `r=16` LoRA ablation pitting pointwise-clipped FKL (`tau=0.05`, `intake-5320`, with `5359` nonsense-context control and `5358` late-window decay/switch guard) against promoted incumbent `SDPO (lam=1)` with prior-role replay, `P12` tool-calling retention guard, and `5358` Table-2 terminal-loop-rate detector, exporting SHA-256-verified GGUF LoRAs for MI210/EPYC validation \u2014 done when: 20/10 resume smoke PASS, paired reasoning/tool-retention/terminal-loop/KLD verdict vs `SDPO (lam=1)`, and SHA-256-verified GGUF LoRAs are archived in `epyc-inference-research` [owner: S4]"
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-TANPC-WARMSTART-QWEN06B-1** [inference] Colab S4 (`INF-89`, low-medium priority behind `P12`\u2013`P14` & `COLAB-CLIPSD-VS-SDPO-ABLATION-1`, operator-approved per Dec-8 decision, budget **`2\u20133 G4-h`** est., 1 GPU, 24h Drive checkpoint/resume + 20/10 smoke, ZERO Gemma, clean-room implementation since `rel-int/ScalingPCtoLLMs` has no LICENSE file): run a short paired comparison on real `Qwen3-0.6B` (`intake-5311`/`5360` hyperparameters, `beta=0.05`, `lmin=0.38`, `stop_tol=1e-2`) pitting cold vs warm-started TanPC relaxation (with separate FP32 displacement buffer) against backpropagation, measuring gradient cosine, relaxation steps, wall-clock ratio (`vs 11.9x`), and validation perplexity \u2014 done when: 20/10 resume smoke PASS, cold-vs-warm-start relaxation timing/cosine/PPL receipt, and resumable checkpoint metadata are archived in `epyc-inference-research` [owner: S4]"
    }
  ]
}
```
