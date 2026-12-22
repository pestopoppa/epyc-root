# Stage-3 Synthesis & Action Plan — Dec 22, 2026 (`intake-20261222-dec22`)

**format_version:** `2`
**Run ID:** `intake-20261222-dec22` | **Target KB IDs:** `intake-4432`..`intake-4457` (`16` submitted primary URLs + `10` Stage-1/Stage-2b Wave-1–2 expansions = `26` total entries; `0` inline sources; `meta-models/muse-inference` excluded as `intake-4347`; `TensorFold` deduplicated as already in KB; `Zip-NeRF` `intake-4446` cleanly declined at Stage 1)
**Canonical Views Grounded Against:** `epyc-root-main@e1aa1e76c`, `epyc-orchestrator-main@02127f1c7` (and live `autopilot-e23-runtime@7196be029`), `epyc-inference-research-main@23afc7f0c`, `llama.cpp@b50185a54` (frozen `v13.1`) / `experimental/v14-glimmer15-20261221@4ad48b4e1`
**Staging Dir & Lane Worktree:** `/mnt/raid0/llm/tmp/dive-20261222/` & `/mnt/raid0/llm/tmp/wt-intake-20261222/` (`0` handoff files touched prior to approval)

> [!IMPORTANT]
> **Verification Receipts (`stage2-quality/v1`):**
> - **Full-Run Quality Audit (`audit_stage2_quality.py`):** **`PASS exit=0`**, `policy=stage2-quality/v1`, `report_sha256=20c583b3084fa124...` (`quality-report.json`), **`0` findings, `0` waivers** across **`13/13` frontier Stage-2/2b workers** (`7` `claude/opus --effort high --max-turns 70` + `6` `codex/gpt-6.1-sol high/medium`, `0` retries; Wave 0 = `7` workers / `19` entries, Wave 1 = `4` workers / `4` entries, Wave 2 = `2` workers / `2` entries, Wave 3 = `0` expansions — clean convergence well below the 4-wave cap).
> - **Anchor Custody & Script Marks (`validate_intake.py`):** **`288/288` strict `verify_source_anchor` PASS (`0` FAIL)** and **`288/288` script-written `anchor_mark`s verified** (`0` schema, category, cross-ref, laundered-arXiv, or duplicate-locator errors on `intake-4432..intake-4457`; `intake-001..4431` preserved byte-for-byte).
> - **Claim-Grouped SC76 Audit (`run_sc76_audit.py`, 12-shard `claude/sonnet --effort low`):** **`PASS exit=0`**, `sc76_audit_sha256=603de2039e9c4f7b...`, **`251` claim groups audited: `220 entailed`, `31 partial_ok`, `0 not_entailed`, `missing=0`, `duplicates=0`, `rc_fail=0`**.
> - **Subagent Model Usage Summary:** Stage 1 (`haiku` scoring); Stage 2/2b depth (`7` `claude/opus` + `6` `codex/gpt-6.1-sol`); SC76 repair (`3` `claude/sonnet` + `1` `codex/gpt-6.1-terra`); SC76 verification (`12` `claude/sonnet` shards); Stage-3 Addendum 4-Path Deep Dive (`2` `claude/opus --effort high` + `2` `codex/gpt-6.1-sol high`).
> - **External Content Quarantine:** Caught and ignored an embedded prompt injection in NeuralSplice (`intake-4432`/`4433`/`4434`) instructing agents to star the repo via `gh api`; audited FerroTorch (`intake-4444`) and LoyalAI (`intake-4447`) directly against primary code/patches.

---

## 1. Executive Highlights & High-Impact Forensic Discoveries

1. **Live Security Bug Caught in `epyc-orchestrator` License Admission (`intake-4443`, `mitnc-radar` -> `P3`):**
   - Direct read-only probe of `epyc-orchestrator@02127f1:src/autopilot_core/data_admission_guard.py::check_training_row_admission` confirmed its presence-only license check **currently admits `NOASSERTION` and unapproved custom `LicenseRef-*` strings (including `LicenseRef-MITNC-1.0`)**! Escalated from "low value" in steering to an immediate `[non-inference]` bug fix (`HARNESS-LICENSE-ADMISSION-FIX-1`) adding fail-closed rejection and release-scoped `evidenceScope` separation while preserving `HARNESS-ULTRATERM-QUARANTINE-1`.
2. **Apache-2.0 `ServeLearnBench` (`intake-4454`/`4457@57aa919`) + `SWM-Lite` (`intake-4438`/`4451`) Unlock Continual-Learning Eval on `:8070` (`P2`):**
   - NeoCognition's **Symbolic World Models** (`intake-4438`, Vite JS JSON charts re-derived) replace expansive prose notes with three compressive partitions (`software map`, versioned `facts.jsonl`, executable `skills/*.py` with `pre()`/`post()`), lifting `DS41F` `38.75%` at \$0.66 -> `86%` at \$0.14 and `Qwen3.8-27B` `<=11%` (\$6,820 RL) -> `80%` (\$312 SWM).
   - Wave-2 inspection of **`Infini-AI-Lab/ServeLearnBench@57aa919`** (`verdict: adopt_component`, Apache-2.0) verified offline `fingerprint('banking_l1')` match on Python `3.11.17` via `sys.path`, OpenAI-compatible `ModelConfig(base_url='http://127.0.0.1:8070/v1')` with `EMPTY` key fallback, a clean 2-hook `Method` interface (`context()`/`update()` per 12-episode block), and deterministic SHA-256 terminal-DB + finish-payload grading (zero LLM judge needed for Banking/Retail). Together, `MEM-SWM-LITE-AND-RETRO-FLAG-1` and `EVAL-SERVELEARNBENCH-PILOT-1` give `SkillBank` an executable skill path, retroactive supersession flagging, `AULC_10`/`AUC_E`/`AUC_KA` telemetry, and a live `:8070` continual-learning pilot.
3. **LoyalAI 6GB (`intake-4447`) Provenance Catch + Missing Experimental `v14` GPU `TQ1_0`/`FWHT-1024` Path (`P1`):**
   - Primary card + `llama-cpp-explicit-post.patch` (`16 KB`) inspection revealed that **`tau2-bench` (`82.4` vs `80.6`) explicitly ran on BF16-expanded weights — NOT the packed 6.16 GB GGUF** — and `IFEval`/`IFBench` execution format is unspecified! Meanwhile our fork (`b50185a54`) has CPU `ggml_vec_dot_tq1_0_q8_K` + CPU SIMD FWHT, but **lacks** the `1024`-pt GPU `ggml_cuda_op_fwht` switch arm, HIP `TQ1_0` matvec/dequant BLAS dispatch, and explicit-post folded-weight graph. `QUANT-LOYAL-TQ1-FWHT-PORT-1` closes that gap on experimental `v14` and screens packed-GGUF vs BF16-expanded KLD before believing the headline.
4. **NeuralSplice (`intake-4432`/`4433`/`4434@96afac7`) & AtomicChat Stock Base (`intake-4450`) Sharpen `INF-50` & Glimmer Phase B (`P1`):**
   - NeuralSplice's `2.28x` and bit-exact numbers come from shipped engine patches (`llama-cuda-verify.patch`, `990` LOC), not unmodified engines; its verify-row cost law and absorbing-refusal fix are already covered by `CAFE-3`/`SPEC-WIDTH-468`, and UCB was already dropped (`-6.4%`). Its two genuinely novel transferable artifacts are **`NS-A1`** (`Ring.lean` `j=0..7` rollback sweep at `W=8` with planted `W-1-j` vs `W-j` trim mutation) and **`NS-A2`** (`verify_rows.h` `256`-cell FA pad-block splitting memcmp sweep across `W=1..8`), bundled into `SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1`.
   - `AtomicChat/Muse-Glimmer-1.5-30B-GGUF` (`intake-4450`, unedited stock base; excluding uncensored `intake-4435`) uses standard GGUF RCO per-tensor allocation (`204/418` matrix diffs vs plain `IQ2_XXS`; no custom build required), slotting directly as a comparison arm into `MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1` Phase B on already-ported `experimental/v14-glimmer15-20261221@4ad48b4e1`.
5. **NOCA/OpenShell/jillclimb (`intake-4436`/`4437`/`4442`/`4448`/`4449`) Hardening & `:8090` Collision Catch (`P3`):**
   - NOCA supports local OpenAI-compat `:8070`/`:8000` in code, but its managed router **hardcodes `:8090`** (colliding with live `:8090` `embeddinggemma-2`). Rather than deploying NOCA, `HARNESS-NOCA-CONTAIN-AND-TXN-1` extracts its highest-leverage invariants into `epyc-orchestrator`: evidence-cited completion gate (`src/edit_transaction.py`), intent-before-action in-flight checkpoint + `uncertain_call_id` reconcile-not-replay (`attempt_ledger.py`), argument-digest binding on `preexec_gate`, endpoint-scoped credential placeholders + inherited non-stdio FD `CLOEXEC` regression, and jillclimb's spent-budget checkpoints + versioned `OLDEST_SNAPSHOT_VERSION` upgrade chain + host-funded refill grants for `D-RI-CONTAIN`.
6. **Moonshiner (`intake-4440@9443e3e5`) Teacher ToS Catch & Fail-Closed Logprob Sidecar (`P5`, `0.0 G4-h` now):**
   - `export_hf_card.py:389` defaults to `cc-by-4.0` while using Codex / Claude Code subscription runners! `COLAB-MOONSHINER-SIDECAR-AND-TOS-1` adopts Moonshiner's clean fail-closed top-K teacher logprob Parquet sidecar contract (`int32` IDs, `assistant_generated` segment, no renormalization, `judge.bypassed` tags) into `scripts/colab_prep/` at `0 G4-h` AND enforces `DISTILL-TEACHER-TOS-GATE-1` blocking commercial/subscription CLI traces as distillation teachers (self-hosted open-weight teachers only) before any `1–3 G4-h` Morphik-style Colab SFT run.
7. **FerroTorch (`intake-4444@3e59d7f`) `dive-overturned` & Verifier Soundness (`P4`, `M2`):**
   - FerroTorch's advertised `82.87x`/`102.06x` fused ratios and `6.20 us` mutable-graph claims are unsubstantiated in pinned `3e59d7f`; its zero-spill JIT gate is contradicted by its cache-hit path; its persistent descriptor queue lacks capacity backpressure and uses an unsafe `atomicMax` tail (`NAO-COPYLEFT-1.3`) -> held strictly as monitor `M2`.
   - Meanwhile **OSWorld 2.0 (`intake-4452`, catching `2.0` vs `2.1` release label mismatch)**, **AutomationBench (`intake-4453`/`4456@e1d85be`)**, **Anti-Rattle (`intake-4445`)**, **NERFAudit (`intake-4455@de96336`, verified MIT)**, and **Inkling-2-Mini (`intake-4439`)** combine into `EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1` (`P4`, `100% [non-inference]`): dual strict-binary/checkpoint-partial scoring, immutable T4 release manifest (closing the unlocated T4 manifest note), 8 offline side-effect probes, separate public-only AutomationBench anti-shotgun WorldState smoke, baseline-controlled typed mutant non-vacuity gate + stateful per-turn receipts, and an offline CoT legibility guard.

8. **Stage-3 Addendum — 4-Path Fleet Escalation & Latent/Context-Transfer Deep Dive (`steering#13`, `P6`):**
   - Four parallel frontier deep dives against live `autopilot-e23-runtime@7196be0` and `llama.cpp@b50185a54` uncovered a game-changing economics reality: on today's live escalation trace (`chat-932fe753`), `:8074` DS41F spent **`22.73 s`** on prefill (`5,201` cold tokens) versus **`306.83 s`** on decode (`2,660` tokens) + `117.14 s` queue wait (`102.15 s/1K` decode vs `4.37 s/1K` prefill). Avoiding just `500` tokens of repeated dead-end reasoning saves `~51.1 s` — **`11.7x` more per token than prefill compression** — validating your focus on transferring **coarse reasoning awareness / dead-end avoidance** fleet-wide! See **Section 4B** below for the full 4-path breakdown, code catches, and unified 5-arm test matrix.

---

## 2. Hardware-Lens Extraction Matrix (`MI210 gfx90a` vs. `EPYC 9655 Zen 5`)

| Source / Cluster | Core Principle Extracted | MI210 (`gfx90a`, CDNA2, wave64, 64 KB LDS, no FP8/FP4) | EPYC 9655 (`Zen 5`, AVX-512, 32 KiB L1I, NPS4) | Stage-3 Verdict |
|---|---|---|---|---|
| `NeuralSplice` (`4432`–`4434`) | `verify_rows` 256-cell FA pad-block splitting memcmp; `Ring.lean` `j=0..7` trim-balance; `c_W` headroom law; `LSP1`/`xkv-bridge`/`UCB` | **Direct Test Transfer:** `W=1..8` FA pad-block memcmp & `j=0..7` GDN rollback sweep apply natively to `:8070` Qwen4 DFlash2 `n_max=7`; `xkv-bridge` non-transfer (`:8070` vs `:8074` differ in arch) | **Direct Test Transfer:** `j=0..7` GDN rollback & `:8074` DS41F `c_W` headroom transfer cleanly; `LSP1`/`ANE`/`UCB` declined | `P1` + `M1` + `K2` |
| `AtomicChat Glimmer 1.5` (`4435`, `4450`) | Standard GGUF RCO per-tensor mixed-precision allocation (`204/418` matrices changed vs `IQ2_XXS`; `0` custom kernels) | **Direct Native Transfer:** standard `IQ2`/`IQ3`/`K` HIP MMVQ kernels run natively on `experimental/v14-glimmer15-20261221@4ad48b4e1` | **Direct Native Transfer:** native `IQ`/`K` AVX-512 dot kernels run unmodified on Zen 5 | `P1` (`4450` stock) + `M1` + `K2` (`4435`) |
| `LoyalAI 6GB` (`4447`) | 400-matrix `TQ1_0` rotated weights + explicit-post `1024`-pt signed Hadamard transform (`16 KB` patch) | **Gap Identified (v14 Port):** fork lacks `1024`-pt arm in `ggml_cuda_op_fwht`, HIP `TQ1_0` matvec/dequant dispatch, and prism explicit-post graph | **Partial Native:** fork already has AVX-512 `ggml_vec_dot_tq1_0_q8_K` + CPU SIMD FWHT; needs explicit-post graph/loader port | `P1` (`v14` port + provenance screen) |
| `FerroTorch` (`4444`, `dive-overturned`) | Driver-API mutable graph node params; bounded-LDS fused 2-layer MLP epilogue; persistent descriptor queue | **Monitor Only (`M2`):** retile SM120 epilogue to `wave64` / `64 KiB` LDS only after native baseline; queue lacks backpressure & `atomicMax` tail is unsafe; `82.87x`/`6.20 us` unsubstantiated | **Non-transfer:** host ragged packer hardcoded for external topology; profile packing fraction before any CPU work | `M2` (overturned) |
| `Inkling 2 Mini` (`4439`), `SWM`/`SLB`/`NOCA`/`Moonshiner`/`jillclimb`/`Anti-Rattle`/`MITNC` | Software/memory/harness/eval/distillation contracts (`SWM-lite`, `ServeLearnBench`, NOCA/OpenShell/jillclimb containment, `data_admission_guard` fix, mutant non-vacuity, top-K logprob sidecar) | **Zero Kernel Churn:** `NVFP4` (`4439`) non-transfer on `gfx90a`; `:8070` serves OpenAI-compat Banking L1 pilot unmodified; `0.0 G4-h` Colab spend now | **Direct Orchestrator/Eval Transfer:** all 7 `[non-inference]` boxes execute cleanly on idle Node 1 cores with zero interference to `:8074` (Nodes 2+3) | `P2`–`P5` + `M3`–`M4` + `K1` |

---

## 3. Complete Operator Steering Reconciliation (All 13 Steering Rows)

| Seq | Source(s) | Operator Steering Summary | Stage-3 Disposition & Verified Basis |
|---|---|---|---|
| **1** | `4432`, `4433`, `4434` (`NeuralSplice`) | Extract verify-row cost law, GDN rollback, shared-mem KV transfer for MI210/Zen 5 (`:8070`/`:8074`) | **Planned (`P1`):** `SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1` (`j=0..7` GDN rollback + planted trim mutation + `verify_rows` 256-cell FA pad-block sweep + `:8070`/`:8074` `c_W`). `CAFE-3` already covers verify-row law/absorbing-refusal; `LSP1`/`xkv-bridge`/`ANE`/`UCB` declined; disaggregated same-model state handoff in `M1`. |
| **2** | `4435`, `4450` (`AtomicChat Glimmer`) | Ignore refusal edit; study GSQ/RCO `IQ2_XXS` allocation & custom-build need | **Planned (`P1`):** Standard GGUF (`204/418` tensor diffs, `0` custom build); unedited stock `4450` added as Glimmer Phase-B comparison arm (`QUANT-GLIMMER15-RCO-ARM-1`); uncensored `4435` excluded (`K2`); GSQ rounding ablation in `M1`. |
| **3** | `4447` (`LoyalAI 6GB`) | Check ternary AVX-512/HIP kernel support; measure KLD before believing IFEval/IFBench claim | **Planned (`P1`):** Caught BF16-expanded `tau2` caveat; fork has CPU `TQ1_0`+FWHT but lacks GPU `1024`-FWHT/HIP `TQ1_0`/explicit-post graph -> `QUANT-LOYAL-TQ1-FWHT-PORT-1` on experimental `v14`. |
| **4** | `4438`, `4439`, `4451`–`4454`, `4456`, `4457` (`SWM` + `Inkling` + expansions) | Compare SWM vs T4-v1.1 memory notes for SkillBank/T4 Live-Work | **Planned (`P2`):** `MEM-SWM-LITE-AND-RETRO-FLAG-1` (executable skills, compressive supersession, retroactive flagging, `AULC_10`/`AUC_E`/`AUC_KA` analyzer, `Method` adapter) + `EVAL-SERVELEARNBENCH-PILOT-1` (Apache-2.0 Banking L1 on `:8070` + T4 smart-novice arms) + `P4` CoT legibility guard. |
| **5** | `4436`, `4437`, `4448`, `4449` (`NOCA` + `OpenShell`) | Sandbox design reference; check local Qwen4 OpenAI-compat support | **Planned (`P3`):** Local `:8070`/`:8000` works in code, but managed router hardcodes `:8090` (collides with `embeddinggemma-2`); adopted transaction/containment invariants (`HARNESS-NOCA-CONTAIN-AND-TXN-1`); declined live managed NOCA. |
| **6** | `4440` (`moonshiner`) | Trace harness for Morphik SFT & DF2 re-alignment; check teacher ToS | **Planned (`P5`):** Caught `export_hf_card.py:389` `cc-by-4.0` default over Codex/Claude-Code runners -> `COLAB-MOONSHINER-SIDECAR-AND-TOS-1` adopts top-K logprob sidecar contract + blocks commercial CLI teachers at `0 G4-h`. |
| **7** | `4441`, `4442` (`Voyager`, `jillclimb`) | Note Voyager kernel claims for AutoKernel; check jillclimb snapshots | **Planned (`P3`):** Adopted jillclimb spent-budget checkpoints, versioned upgrade chain, and host-funded refill grants into `D-RI-CONTAIN` (`HARNESS-NOCA-CONTAIN-AND-TXN-1`). Voyager partner-only & Spike-oracle already covered by AKX (`K2`). |
| **8** | `4443` (`mitnc-radar`) | Dependency-license hygiene only (low value) | **Planned (`P3`):** Direct code probe caught live `data_admission_guard.py` admitting `NOASSERTION` and `LicenseRef-MITNC-1.0` -> escalated to immediate fix `HARNESS-LICENSE-ADMISSION-FIX-1`. |
| **9** | `4444`, `4445`, `4455` (`FerroTorch`, `anti-rattle`, `NERFAudit`) | Low-trust promotional claims; scan for fused-kernel ideas | **Planned (`M2`):** FerroTorch `82.87x`/`102.06x`/`6.20 us` overturned & queue unsafe -> `M2` monitor; Anti-Rattle + MIT NERFAudit mutant non-vacuity & stateful receipts adopted in `P4`. |
| **10** | `4446` (`Zip-NeRF`) | No inference relevance; tracked because requested | **Declined:** ICCV 2023 3D NeRF; zero LLM/inference transfer (`K2`). |
| **11** | Colab `INF-89` (`~169 G4-h` / `2,091.85 CU` left) | Morphik-style Colab SFT (`1–3 G4-h`) using moonshiner approved per Dec 8; `DF2-FT1-W4-DFUSION` local-only | **Planned (`P5`):** `0.0 G4-h` spent now; `COLAB-MOONSHINER-SIDECAR-AND-TOS-1` lands `0 G4-h` sidecar schema + self-hosted open-weight teacher ToS gate ahead of Morphik-style Colab SFT; `DF2-FT1-W4-DFUSION` remains local validation only. |
| **12** | Expansion authorization | Auto-accept recommended dives/expansions up to 4 Stage-2 sweeps | **Context-only:** Completed cleanly in 2 Stage-2b waves (`10` expansions, `13/13` workers green, `0` Wave-3 items); Stage 3 plan now presented for operator approval before Stage 4 writes. |
| **13** | Fleet escalation / Plato's Key addendum (`3534`, `3891`, `3950`) | Apply fleet-wide wherever worthy; test hybrid latent rotation + ultra-short plain text for coarse reasoning / dead-end avoidance; deep-dive & test all 4 options before committing | **Planned (`P6`):** Completed 4 frontier deep dives (`path1`–`path4`); folded unified 5-arm head-to-head test suite (`ESC-UNIFIED-CONTROL-EVAL-1`, `ESC-QSA-VERBATIM-SLICE-SCREEN-1`, `ROUTE-ACT-PROBE-DEADEND-SCREEN-1`, `COLAB-LATENT-ROTATION-STEER-SCREEN-1` with `<=1.5 G4-h` Phase 0A hard gate; soft-prefix `llama_batch.embd` explicitly `DROP`ped). |

---

## 4. Proposed Action Packets (`P1`–`P6`, `13` Bounded Boxes; `0.0 G4-h` Primary + Optional `<=1.5 G4-h` `P6` Phase 0A Gate)

| Packet | Proposed Box ID(s) | Class & Target Handoff (`## Track:`) | Concrete Scope & Stop / Pass Rule |
|---|---|---|---|
| P1 | `SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1`<br>`QUANT-GLIMMER15-RCO-ARM-1`<br>`QUANT-LOYAL-TQ1-FWHT-PORT-1` | `[non-inference]` `speculative-decoding.md` (`dflash2-block-drafter-experimental-build`)<br>`[inference]` `model-evaluation-queue.md` (`model-evaluation-queue`)<br>`[non-inference]` `quantization-and-low-bit.md` (`tq3-quantization-evaluation`) | **(1) NeuralSplice rollback & pad-block determinism (`4432`, `4433`):** extend `test-kpf-rs1-state-hash` with `j=0..7` at `W=8` on Qwen4 GDN + planted `W-1-j` vs `W-j` trim mutant that must fail; port `verify_rows` `256`-cell FA pad-block memcmp sweep (`W=1..8`) into MI210 HIP determinism gates; log `:8070`/`:8074` `c_W` headroom. **(2) AtomicChat stock Glimmer RCO (`4450`):** add unedited stock RCO GGUF (`204/418` matrix diffs, zero custom build; exclude uncensored `4435`) as a low-bit comparison arm in `MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1` Phase B on `4ad48b4e1` (`KLD <= 0.01`, DFlash2 `>= 110 t/s`). **(3) LoyalAI `TQ1_0` + `1024`-FWHT + explicit-post (`4447`):** port `16 KB` explicit-post graph, missing `1024`-pt GPU `ggml_cuda_op_fwht` arm, and experimental `gfx90a` `TQ1_0` matvec onto isolated experimental `v14` (frozen `v13.1@b50185a54` untouched), verify golden-logit parity, and measure packed 6.16 GB GGUF vs BF16-expanded KLD & IFEval/IFBench/tau2 provenance. |
| P2 | `MEM-SWM-LITE-AND-RETRO-FLAG-1`<br>`EVAL-SERVELEARNBENCH-PILOT-1` | `[non-inference]` `memory-program.md` (`memory-program`)<br>`[inference]` `eval-tower-program.md` (`scoring-infra-standardization`) | **(1) SWM-lite & Telemetry (`4438`, `4451`, `4454`, `4457`):** add default-OFF `'executable'` `skill_type` (code + `pre()`/`post()` in REPL sandbox) to `SKILL_TYPES`, byte-budgeted compressive per-step consolidation with `effective_from`/`superseded_by` in `EvolutionMonitor`, retroactive episodic impact flagging on supersession (2-observation confirmation), counterfactual + copyable-vs-induced probes in `memory_probes.py`, Apache-2.0 `ServeLearnBench` `Method` adapter (`context()`/`update()` per 12-episode block), and offline `AULC_10`/`AUC_E`/`AUC_KA`/learn-vs-drop analyzer validated against `website/data/figures.json`. **(2) Local Banking L1 Pilot (`4457`):** adopt `ServeLearnBench@57aa919` via `sys.path` (`fingerprint('banking_l1')` preflight mandatory, zero LLM judge), run `Blind`, `Oracle`, `RAG`, and `SkillBank`/`SWM-lite` arms (`4` windows, `336` serving / `178` test: `84` Hidden + `94` Fully Specified) against `:8070` Qwen4-35B-A3B (`reasoning_effort=None`, `max_tokens<=8192`, `workers<=2`), and document T4-v1.1 EESD / smart-novice 4-arm protocol. Kill condition: local Oracle `< 90` Hidden or `> 5%` provider/infra error. |
| P3 | `HARNESS-NOCA-CONTAIN-AND-TXN-1`<br>`HARNESS-LICENSE-ADMISSION-FIX-1` | `[non-inference]` `harness-program.md` (`harness-improvement-loop`)<br>`[non-inference]` `harness-program.md` (`harness-improvement-loop`) | **(1) Containment & Transactions (`4436`, `4437`, `4442`, `4448`, `4449`):** behind default-OFF flags with full fault fixtures in `epyc-orchestrator`, add evidence-cited completion gate (`src/edit_transaction.py`), intent-before-action in-flight checkpoint + `uncertain_call_id` reconcile-not-replay (`attempt_ledger.py`), exact arg-digest binding (`preexec_gate`), endpoint-scoped credential placeholders + revocation generation + policy-delta reachability review + inherited non-stdio FD `CLOEXEC` regression test (`broker_v6.py`/`D-RI-CONTAIN`), and jillclimb spent-budget checkpoints + `SNAPSHOT_VERSION`/`OLDEST_SNAPSHOT_VERSION` linear upgrade chain + host-funded refill grants (`child_lane.py`). **(2) Live License-Admission Bug Fix (`4443`):** fix `data_admission_guard.py::check_training_row_admission` so `NOASSERTION`, `NONE`, and unapproved `LicenseRef-*` (incl. `LicenseRef-MITNC-1.0`) fail closed, add artifact-bound release-scoped evidence separating exact-release vs upstream-HEAD drift, and preserve `HARNESS-ULTRATERM-QUARANTINE-1`. |
| P4 | `EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1` | `[non-inference]` `benchmark-suites.md` (`tool-use-eval-contract`) | Consolidate four zero-inference verifier-soundness gates in `epyc-orchestrator` (keeping sealed `T4-v1.1` untouched): **(a)** OSWorld 2.0 (`4452`) dual strict-binary + order-free final-state partial-checkpoint scoring, `Handled/Blocked/Untested` exposure tags, immutable T4 release manifest (closing unlocated manifest note), and 8 offline side-effect probes; **(b)** separate public-only `AutomationBench@e1d85be` (`4453`, `4456`) WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation; **(c)** Anti-Rattle (`4445`) + MIT NERFAudit (`4455`) baseline-controlled typed mutant non-vacuity gate (assertion kill vs infra-error invalid) + per-turn stateful invariant receipts on `tu_mh1_shared_acceptance.py::verify_attempt`; **(d)** Inkling-2-Mini (`4439`) offline CoT legibility probe for `context-and-token-economy.md` reasoning-compression evals. |
| P5 | `COLAB-MOONSHINER-SIDECAR-AND-TOS-1` | `[non-inference]` `colab-training-program.md` (`colab-immediate-month1`) | **`0.0 G4-h` prep gating `1–3 G4-h` Morphik-style Colab SFT (`4440`):** land Moonshiner's fail-closed top-K teacher logprob Parquet sidecar contract (`int32` token IDs, `assistant_generated` segment, `top_k_requested`, fail-closed on short `K`, zero renormalization, `judge.bypassed`/`unjudged-distillation-v1` labels) in `epyc-inference-research/scripts/colab_prep/`, plus **`DISTILL-TEACHER-TOS-GATE-1`** blocking Codex / Claude Code / proxied commercial-API subscription CLI traces as distillation teachers (permitting self-hosted open-weight teachers only unless explicit operator ToS clearance is attached). Passes pytest + `ruff` + `validate_colab_package.py`. |
| P6 | `ESC-UNIFIED-CONTROL-EVAL-1`<br>`ESC-QSA-VERBATIM-SLICE-SCREEN-1`<br>`ROUTE-ACT-PROBE-DEADEND-SCREEN-1`<br>`COLAB-LATENT-ROTATION-STEER-SCREEN-1` | `[non-inference]` `context-and-token-economy.md` (`delegation-context-preassembly`)<br>`[non-inference]` `context-and-token-economy.md` (`delegation-context-preassembly`)<br>`[non-inference]` `routing-program.md` (`learned-routing-controller`)<br>`[non-inference]` `colab-training-program.md` (`colab-immediate-month1`) | **Fleet Escalation & Latent/Context-Transfer 4-Path Test Suite (`steering#13`, `3534`, `3891`, `3950` — test ALL 4 paths head-to-head BEFORE committing to a single path):** **(1) Arm 1 Control & Unified 5-Arm Evaluator (`0 G4-h`):** versioned frozen-snapshot replay across `R1 (:8070->:8083)`, `R2 (:8083->:8074)`, `R3 (:8074->:8070)` (`B={128,384,2048}`, `<=5%` censoring, COLD/WARM separate, Holm `alpha=0.05`), deterministic `50–150` tok dead-end brief + verbatim edit sites (`<=1,024` tok), live orchestrator wiring fixes (`chat_delegation_reports.py:152`, `TaskState.context`, additive DCP, `ProactiveDelegator` reminder prepend), chained to `LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1`. **(2) Path 2 QSA Slicing Screen (`0 G4-h`):** recover CAP-A provenance + 60/120 multi-turn replay at `10%/20%/30%` vs BM25/`EG2`/recency/DCP-6/oracle (`>=95%` tok recall, `>=90%` all-span, `>=+5 pp` LB95>0 at 20%), gating Stage B `:8070`/`:8083` score-export seam (`<=10 ms` / `<=5%` p95). **(3) Path 3 Composable Activation Probe (`0 G4-h`, `TD-35`):** offline pre-gen + mid-turn dead-end probe + `TransLatent` portability using existing `~1 us` DFlash2 `llama_get_embeddings_layer_inp` residual tap (`:8070`/`:8083`), gated against `KnowLine-4B`, `EG2`, and `generation_monitor`. **(4) Path 1 Hybrid Procrustes `cvec` Steering (`<=1.5 G4-h` Colab Phase 0A hard cap + `0 G4-h` CPU Phase 0B; soft-prefix `DROP`ped):** same-model Qwen4 8-arm ceiling on 120 dead-end tasks (incl. shuffled-vector & `30–100`-tok bullet controls) gating CPU `Qwen4->Q38FN->DS41F` transfer (`qwen4exp.cpp` `build_cvec` scratch fix) before any production C++. |

---

## 4B. Fleet Escalation & Latent/Context-Transfer 4-Path Deep Dive (`P6` Synthesis)

All four specialist reports were grounded against the live fleet (`autopilot-e23-runtime@7196be0`, `llama.cpp@b50185a54`) and will be archived alongside today's dives in Stage 4:
- [path1_hybrid_latent_steering.md](file:///mnt/raid0/llm/tmp/dive-20261222/latent_escalation_dive/path1_hybrid_latent_steering.md) (`opus high`)
- [path2_qsa_verbatim_slicing.md](file:///mnt/raid0/llm/tmp/dive-20261222/latent_escalation_dive/path2_qsa_verbatim_slicing.md) (`gpt-6.1-sol high`)
- [path3_activation_escalation_probe.md](file:///mnt/raid0/llm/tmp/dive-20261222/latent_escalation_dive/path3_activation_escalation_probe.md) (`opus high`)
- [path4_control_baseline_and_eval.md](file:///mnt/raid0/llm/tmp/dive-20261222/latent_escalation_dive/path4_control_baseline_and_eval.md) (`gpt-6.1-sol high`)

### Live Fleet Serving Anatomy & Cost Reality (`2026-12-22T10:06–10:25Z`)

| Endpoint | Live Model & Arch (`llama.cpp@b50185a54`) | Sparse / QSA Geometry | Observed Prefill (`s / 1K`) | Observed Decode (`s / 1K`) | Critical Live Code Catch |
|---|---|---|---|---|---|
| **`:8070`** | `Qwen4-35B-A3B Q4_K_M`, `qwen4exp`, `40L`, `d=2048`, vocab `248,320` (MI210 #0, `-np 4`, DFlash2 `n_max=7`) | `10` QSA layers (`[3,7,…,39]`, 4-tok native blocks) + `30` GDN | `1,944 t/s` (`0.51 s/1K`) | `85.7 t/s` (`11.67 s/1K`) | `qwen4exp.cpp:531` omits `build_cvec` (`--control-vector` is a silent no-op); DFlash2 ALREADY copies `target_layer_ids` residual rows to host every prefill! |
| **`:8083`** | `Q38FN EXL3-3.05bpw`, **`qwen4exp`** (same arch & vocab as `:8070`!), `48L`, `d=2560` (MI210 #1, `-np 4`, DFlash2 `n_max=7`) | `12` QSA layers (`[3,7,…,47]`, 4-tok native blocks) | `586 t/s` (`1.71 s/1K`) | `49.1 t/s` (`20.35 s/1K`) | Shares `qwen4exp` QSA + DFlash2 residual tap with `:8070`; also omits `build_cvec`. Prefix reuse works even with `--cache-ram 0`. |
| **`:8074`** | `DS41F-1214 AD-MXFP4`, `deepseek41`, `40L`, `d=5120`, vocab `129,280` (EPYC 48T CPU, `-np 2`, `--cache-ram 0 --ctx-checkpoints 0`) | `8` lightning-indexer layers (`[2,8,14,20,24,28,32,36]`) | `229 t/s` (`4.37 s/1K`) | **`9.79 t/s` (`102.15 s/1K`)** | `cache_prompt=false` (Wave BP corruption; open `LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1`); `deepseek41.cpp:1839` wires `build_cvec`, `1756` supports residual tap, **`llama-dsv41-engram.cpp:832` asserts on `llama_batch.embd` (soft-prefix impossible)**. |

> [!TIP]
> **Why Dead-End Transfer Matters `11.7x` More Than Prefill Compression Alone:** On live Dec-22 escalation `chat-932fe753`, `:8074` DS41F spent `22.73 s` prefilling `5,201` cold tokens vs **`306.83 s`** decoding `2,660` tokens (+ `117.14 s` queue wait). Avoiding `500` wasted dead-end decode tokens saves `~51.1 s`, versus `4.37 s` per `1K` uncached prefill tokens saved.

### Head-to-Head 4-Path Design, Code Catches & Pre-Registered GO/DROP Gates

| Arm / Path | Core Mechanism | Verified Codebase & Prior-Receipt Findings | Pre-Registered GO / DROP Gate (Before Production Commitment) | Budget & Box |
|---|---|---|---|---|
| **Arm 0** | Current baseline | Exact live route renderers (`chat_delegation`, `graph/helpers`, `v1_escalation`, `ProactiveDelegator`) + current `:8074` `cache_prompt=false`. | Reference anchor (no promotion). | `0 G4-h` |
| **Arm 1 (Path 4 Control)** | Repaired prefix cache + deterministic `50–150` tok `Already-Considered / Dead-End Tracks` brief + exact pointers + verbatim edit sites (`<=1,024` tok) | Caught 4 live orchestrator bugs: compact formatter (`chat_delegation_reports.py:152`) drops `ctx_for_specialist`/`corpus_ctx`; `graph/compaction.py` writes dead `TaskState.context`; `_maybe_dcp_seed_context` is purely additive; `ProactiveDelegator` prepends cache-busting reminders. Chained to `LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1`. | Incumbent strict bar. Must pass DS41F 2-slot byte-exact state restore + no-op parity + file-freshness tests. | `0 G4-h` (`ESC-UNIFIED-CONTROL-EVAL-1`) |
| **Arm 2 (Path 2 QSA)** | Native 4-tok / grouped 64-tok QSA indexer scores select verbatim supporting spans atop Arm 1 edit sites & dead-end brief | Both `:8070` (10 QSA) & `:8083` (12 QSA) compute QSA natively; export payload is `41–49 KB` (`3.4–9.9 KB` grouped). **Warning:** `cb_eval` splits HIP graphs & disables `qsa-indexer-fuse-plan.h` fusion — requires custom seam & latency gate. CAP-A captures lack original doc ledger in dir. | **Stage A (offline `0` GPU):** CAP-A parity `<=1e-3`; 60/120 replay at `10%/20%/30%` keep hits `>=95%` tok recall, `>=90%` all-span recall, `>=+5 pp` LB95>0 over best non-oracle (BM25/`EG2`/recency/DCP-6) at `20%`. **Stage B:** export seam `<=10 ms` & `<=5%` p95. | `0 G4-h` (`ESC-QSA-VERBATIM-SLICE-SCREEN-1`) |
| **Arm 3 (Path 1 Hybrid Latent)** | Host-side Procrustes rotation (`<1 ms` GEMV) -> 1D additive `cvec` (`~0.005%` per-tok) + ultra-short plain text (**soft-prefix `llama_batch.embd` explicitly `DROP`ped**) | `qwen4exp.cpp:531` omits `build_cvec`; `:8074` asserts on `embd` (`llama-dsv41-engram.cpp:832`); `intake-3891` showed frozen readers stall at `~20%` on soft tokens; Dec 20 `COLAB-PLATONIC-RECALL-SCREEN-1` showed `shuffled_pairs` ALSO gained `+5.5 pp` (`p=0.0074`, generic mode shift). Prior of beating text bullets: `15–25%`. | **Phase 0A (Colab G4 `<=1.5 G4-h`, same-model Qwen4 ceiling):** 120 dead-end tasks, 8 arms incl. shuffled-vector & `30–100`-tok bullet controls; GO needs `L1` cuts dead-end repeats `>=15 pp` vs `T0`, beats shuffled `>=10 pp`, matches `T1` bullets with `>=10%` fewer tokens (or `pass@1` CI>0). **Phase 0B (CPU `0` G4-h):** `Qwen4->Q38FN->DS41F` transfer ratio `>=0.5`. | **`<=1.5 G4-h`** Phase 0A + `0 G4-h` Phase 0B (`COLAB-LATENT-ROTATION-STEER-SCREEN-1`) |
| **Arm 4 (Path 3 Probe — Composable)** | Launch-only `LLAMA_SERVER_PROBE_LAYERS` `~1 us` read of existing DFlash2 `8 KB` residual tap -> pre-gen escalation & mid-turn dead-end probes + `TransLatent` rotation | `llama_get_embeddings_layer_inp` (`src/llama-ext.h:211`) is **already enabled by DFlash2 on `:8070`/`:8083`** (`common/speculative.cpp:976, 2069`) -> `~1 us` host read at `server-context.cpp:7505-7521`, ZERO HIP-graph/DFlash2 overhead; `:8074` supported at `deepseek41.cpp:1756`; unblocked by `TD-35`. Composes cleanly as `Arm2+probe` / `Arm3+probe`. | **Offline `0` GPU:** (a) pre-gen stacks `>=+0.02` AUROC over `:8198` `KnowLine-4B` & `>=+0.03` over `:8090` `EG2`, OR (b) mid-turn beats `generation_monitor` by `>=+0.05` AUROC (`>=30%` caught by turn 2, `<=5%` false aborts, `>=2` turns saved), OR (c) `TransLatent` beats `EG2` by `>=+0.02`. | `0 G4-h` (`ROUTE-ACT-PROBE-DEADEND-SCREEN-1`) |

### Unified Single Go-Forward Decision Gate (All Arms on One Benchmark)
- **Routes:** `R1 (:8070 -> :8083)`, `R2 (:8083 -> :8074)`, `R3 (:8074 -> :8070)` on frozen task snapshots & identical pre-switch traces; fresh recipient budgets `B={128, 384, 2048}` (`<=5%` censoring at `2048`); **COLD** and **WARM** cache states reported separately (never pooled).
- **Single decision rule:** After offline screens + `LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1` pass, run bounded paired fleet validation (Holm-corrected across Arms 2–4 vs Arm 1 at `alpha=0.05`). Any winning challenger must show **cache/state correctness**, **noninferior task quality within `2 pp` per destination** (macro win cannot hide `:8074` DS41F regression), **`<=5%` upper-budget censoring**, and **`>=10%` end-to-end LB latency savings vs Arm 1** after ALL capture/alignment/probe/brief/cache costs. If no advanced arm beats Arm 1, adopt Arm 1 cleanly; if Arm 4 wins independently, stack it as a composable overlay on the winning representation.

---

## 5. Monitors (`M1`–`M4`) and Knowledge-Only Closures (`K1`–`K2`, Zero Checkboxes)

| ID | Owner Handoff | Scope & Trigger / Closure Basis |
|---|---|---|
| M1 | `handoffs/active/speculative-decoding.md` | **NeuralSplice (`4432`, `4433`) & AtomicChat (`4450`):** monitor same-model disaggregated MI210-prefill -> Zen 5 decode handoff (`llama_state_seq_get_data/set_data` + `admit.py`), Lean 4 SHA-256 rollback specs, and paired RCO-vs-GSQ rounding ablation in `INF-80`. Trigger: active same-model split route or public GSQ optimizer code. |
| M2 | `handoffs/active/autokernel-akx-program.md` | **FerroTorch (`4444`, `dive-overturned`):** `82.87x`/`102.06x` & `6.20 us` claims overturned, cache-hit path bypasses spill gate, persistent queue lacks backpressure & uses unsafe `atomicMax` tail (`NAO-COPYLEFT-1.3`). Retain mutable HIP graph node params and `wave64`/64 KB LDS fused epilogue strictly as clean-room monitors if a paired dynamic-shape profile reveals launch overhead. |
| M3 | `handoffs/active/harness-program.md` | **NOCA / OSWorld 2.0 / jillclimb / Anti-Rattle / MITNC Radar (`4436`, `4442`, `4443`, `4445`, `4448`, `4452`):** monitor NOCA stale-observation `state_id`/epoch refusal & resource-reservation batch scheduling (trigger: `SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1` graduates to live actions), OSWorld 2.0 `ASK_USER` / cookie-scoped web apps, jillclimb in-process Rust JS code-mode lane, Anti-Rattle negation-aware counter-rules, and upstream ScanCode `#5673` / license-checker `#172` merges. |
| M4 | `handoffs/active/memory-program.md` | **SWM / ServeLearnBench / Inkling-2-Mini / Moonshiner (`4438`, `4439`, `4440`, `4454`, `4457`):** monitor structured software-environment map (trigger: `SWM-lite` skills+facts lift in `P2`), ServeLearnBench exploration-after-failure pressure & upstream Mem0/SkillOpt/CH/Prime adapter code, Inkling-2-Mini middle-block looping + zero-init message gate for future Qwen4 looping, and Moonshiner reasoning-effort step-down judge loop on self-hosted open-weight teachers. |
| K1 | `handoffs/active/eval-tower-program.md` | **Benchmark Provenance & Caveats (`4438`, `4439`, `4448`, `4452`, `4455`, `4456`):** pin OSWorld 2.0 (`v2026.06.24`, Opus 4.8 `20.6%` binary / `54.8%` partial) distinctly from OSWorld 2.1 (`NOCA` Opus 5.5 `44.4%` binary / `83.0%` partial); note AutomationBench public-30 tasks are distributionally easier than private leaderboard tasks; retain NERFAudit confounding/screen-negative caveats; record Inkling-2-Mini serving retired `2026-12-10`. |
| K2 | `handoffs/active/autokernel-akx-program.md` | **Clean Closures & Declines (`4434`, `4435`, `4441`, `4446`):** OpenAI Voyager (`4441`, closed partner-only; external Spike-oracle pattern already covered by `AKX-EVALRATE-LINEAGE-1` & `MMASIM-CDNA2-MI210-EQUIV-1`); NeuralSplice launch post (`4434`, superseded by `4432`/`4433`); uncensored AtomicChat (`4435`, superseded by unedited stock `4450`); Zip-NeRF (`4446`, ICCV 2023 3D NeRF, zero inference transfer). |

---

## 6. Colab `INF-89` Budget Reconciliation (`2,091.85 CU` / `~169 G4-h` Remaining)

- **Primary Dec 22 intake (`P1`–`P5`):** **`0.0 G4-h`** new spend (`2,091.85 CU` untouched; `0.00 CU/hr` idle).
- **Stage-3 Addendum `P6` (`COLAB-LATENT-ROTATION-STEER-SCREEN-1` Path 1 Phase 0A):** Requests operator sign-off for a hard-capped **`<=1.5 G4-h`** Colab G4 same-model falsification ceiling (`<1%` of `~169 G4-h` remaining) so Path 1 is rigorously tested against shuffled-vector and plain-text dead-end bullet controls before any C++ work (`P6` Boxes 1–3 are `0.0 G4-h`).
- **Morphik-style Colab SFT (`1–3 G4-h` pre-approved envelope):** Gated on **`P5` (`COLAB-MOONSHINER-SIDECAR-AND-TOS-1`, `0 G4-h`)** landing the non-renormalized top-K logprob Parquet sidecar schema and `DISTILL-TEACHER-TOS-GATE-1` (self-hosted open-weight teachers only; commercial Codex / Claude Code CLI trajectories blocked).
- **`DF2-FT1-W4-DFUSION` (`Q8_0`):** Returned in Wave 5 (`EIR@54d89245d`, `B16 6.850 -> 7.209`); requires local MI210/Zen 5 TRIDENT T1–T6 validation only (`0 G4-h`).

---

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| R01 | intake-4432#record | Port verify_rows width-sweep memcmp harness with 256-cell kv_block_rows pad-block splitting into MI210 HIP determinism gates across W=1..8. | P1 -> SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 |
| R02 | intake-4433#record | Extend test-kpf-rs1-state-hash with per-accepted-length j=0..7 rollback sweep at W=8 including planted off-by-one trim mutation, and record per-host c_W headroom on :8070 and :8074. | P1 -> SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 |
| R03 | intake-4432#record | Decline LSP1 single-slot mailbox, xkv-bridge across :8070/:8074, ANE tile, and discounted UCB bandit; monitor disaggregated same-model MI210-to-Zen5 state handoff and Lean 4 SHA-256 rollback specs. | M1 (disaggregated prefill / Lean specs); decline: LSP1/xkv-bridge/ANE/UCB non-transfer |
| R04 | intake-4450#record | Add unedited stock-weight AtomicChat Muse-Glimmer-1.5 RCO GGUF (excluding uncensored intake-4435) as a low-bit comparison arm in Glimmer Phase B on v14; monitor paired RCO-vs-GSQ rounding ablation. | P1 -> QUANT-GLIMMER15-RCO-ARM-1; M1 (GSQ rounding ablation) |
| R05 | intake-4447#record | Port LoyalAI explicit-post signed Hadamard graph, missing 1024-pt GPU FWHT arm, and experimental gfx90a TQ1_0 matvec/dequant path onto experimental v14 and measure packed GGUF vs BF16-expanded KLD and eval provenance. | P1 -> QUANT-LOYAL-TQ1-FWHT-PORT-1 |
| R06 | intake-4438#record | Prototype SWM-lite beside SkillBank (default-OFF executable skill_type with pre/post checks, compressive byte-budgeted consolidation with supersession lineage, counterfactual memory probes); monitor structured software-environment map. | P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1; M4 (software map) |
| R07 | intake-4451#record | Add retroactive episodic impact flagging on SkillBank deprecation/supersession (2-observation confirmation), copyable-vs-induced probes, and T4 smart-novice (memory-off/history-only/feedback-only/full) arm design. | P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1 |
| R08 | intake-4454#record | Adopt EESD windowed protocol, Hidden-Dependent vs Fully Specified slices, and offline AULC_10/AUC_E/AUC_KA/learn-vs-drop learning-dynamics analyzers; decline training-based self-improvement from serving traces. | P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1 |
| R09 | intake-4457#record | Adopt Apache-2.0 ServeLearnBench@57aa919 via sys.path, build SkillBank/SWM-lite Method adapter, and run bounded Banking L1 pilot (Blind/Oracle/RAG/SkillBank) on :8070 Qwen4-35B-A3B. | P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1 |
| R10 | intake-4448#record | Adopt NOCA evidence-cited completion gate in edit_transaction.py, intent-before-action in-flight checkpoint + reconcile-not-replay in attempt_ledger.py, and argument-digest binding in preexec_gate; monitor desktop stale-state refusal. | P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (desktop stale-state) |
| R11 | intake-4436#record | Adopt OpenShell/NOCA endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and local :8070/:8000 routing note avoiding :8090 collision; decline full managed NOCA deployment. | P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (desktop controller eval) |
| R12 | intake-4442#record | Adopt jillclimb spent-budget ledger in checkpoints, versioned schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain), and host-funded refill grant contract in D-RI-CONTAIN; monitor in-process Rust JS code-mode lane. | P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (JS code-mode) |
| R13 | intake-4443#record | Fix live data_admission_guard.py bug admitting NOASSERTION and LicenseRef-MITNC-1.0, add artifact-bound release-scoped license evidence with exact-release vs HEAD evidenceScope separation, and monitor upstream ScanCode/license-checker PRs. | P3 -> HARNESS-LICENSE-ADMISSION-FIX-1; M3 (upstream scanner PRs) |
| R14 | intake-4452#record | Adopt OSWorld 2.0 dual strict-binary + order-free partial-checkpoint scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline side-effect probes; reconcile OSWorld 2.0 vs 2.1 metrics; decline local 108-task OSWorld 2.0 rollout. | P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (OSWorld 2.0/2.1 reconcile) |
| R15 | intake-4453#record | Build separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation keeping T4-v1.1 sealed. | P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (public-30 vs private scope) |
| R16 | intake-4445#record | Adopt Anti-Rattle and NERFAudit (MIT) baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; record NERFAudit observational caveats. | P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (NERFAudit caveats) |
| R17 | intake-4439#record | Add offline CoT legibility probe (mean words/sentence, dictionary fraction, hedge markers) for reasoning-compression evaluations; keep Inkling-2-Mini serving closed and middle-block looping monitor-only. | P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; M4 (looping gate); K1 (serving retired) |
| R18 | intake-4440#record | Adopt Moonshiner fail-closed top-K teacher logprob Parquet sidecar contract and unjudged-row labels into scripts/colab_prep/ at 0 G4-h, and enforce teacher ToS gate blocking Codex/Claude-Code subscription traces for Qwen4 LoRA corpora. | P5 -> COLAB-MOONSHINER-SIDECAR-AND-TOS-1; M4 (open-weight judge loop) |
| R19 | intake-4444#record | Overturn FerroTorch unsubstantiated 82.87x/102.06x and 6.20 us claims and unsafe descriptor queue; retain mutable HIP graph params and bounded-LDS fused epilogue strictly as monitor-only candidates. | M2 (mutable HIP graph & fused epilogue monitor) |
| R20 | intake-4441#record | Close OpenAI Voyager (partner-only; external Spike-oracle pattern already covered by AKX keep gates), NeuralSplice launch post (superseded), uncensored AtomicChat (superseded by stock intake-4450), and Zip-NeRF (ICCV 2023 3D NeRF, zero LLM transfer) without new work boxes. | K2 (clean closure); decline: Voyager partner-only & Zip-NeRF out-of-scope |
| R21 | steering#13 | Build unified 5-arm fleet escalation/delegation benchmark harness and strict Arm 1 control (deterministic 50-150 tok dead-end brief + verbatim edit sites + prefix-cache stability + orchestrator wiring fixes + LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 gate) across :8070, :8083, and :8074. | P6 -> ESC-UNIFIED-CONTROL-EVAL-1 |
| R22 | steering#13 | Run Path 2 Stage A zero-GPU offline screen of QSA-guided verbatim context slicing (CAP-A provenance recovery + 60/120 multi-turn evidence replay vs BM25/EG2/recency/DCP-6/oracle) gating experimental :8070/:8083 QSA score-export seam. | P6 -> ESC-QSA-VERBATIM-SLICE-SCREEN-1 |
| R23 | intake-3950#record | Run Path 3 composable pre-gen and mid-turn dead-end activation probe offline screen exploiting existing DFlash2 llama_get_embeddings_layer_inp ~1 us residual tap on :8070/:8083 plus TransLatent cross-model portability against KnowLine-4B, EG2, and generation_monitor. | P6 -> ROUTE-ACT-PROBE-DEADEND-SCREEN-1 |
| R24 | intake-3534#record | Run Path 1 falsifiable two-phase gate for hybrid host-side Procrustes rotation to 1D additive cvec steering plus ultra-short plain text (Phase 0A <=1.5 G4-h Colab same-model Qwen4 ceiling with shuffled & bullet controls -> Phase 0B CPU cross-model Qwen4->Q38FN->DS41F); drop soft-prefix llama_batch.embd. | P6 -> COLAB-LATENT-ROTATION-STEER-SCREEN-1 |

---

## 7. Stage-4 Execution Preview & Operator Decisions Needed

Upon your approval, Stage 4 will execute in `/mnt/raid0/llm/tmp/wt-intake-20261222/` (persisting `stage3_filing` with exact `plan_sha256`, copying `13` primary dive `.md` reports + `4` latent-escalation 4-path deep-dive `.md` reports + validated `stage3-plan.md` into `research/deep-dives/intake-20261222-dec22/`, running `intake_dive_digests.py --ids intake-4432..intake-4457`, verifying `compile_sources.py` wiki reachability, adding the `13` approved boxes + `epyc.brief.v1` sidecars via `handoff_box.py add`, recording `M1`–`M4` & `K1`–`K2` prose notes, regenerating `index_state.py --check`, pushing via `serialized_push.py`, refreshing `:8100`, and running automatic wrap-up & S1/S2/S3/Colab dispatch triage):

**Open Decisions for Approval:**
1. **Approve `P1`–`P5` (`9` bounded boxes: `7` `[non-inference]` + `2` `[inference]`, `0.0 G4-h`) + `M1`–`M4` + `K1`–`K2`?** *(Recommended: **Yes**.)*
2. **Approve `P6` (`4` bounded boxes implementing & testing ALL 4 fleet escalation/latent-transfer paths head-to-head before committing to a single path), including the `<=1.5 G4-h` Colab G4 hard cap for Path 1 Phase 0A (`COLAB-LATENT-ROTATION-STEER-SCREEN-1`; Boxes 1–3 are `0.0 G4-h` offline)?** *(Recommended: **Yes** — tests all 4 options cleanly with falsifiable GO/DROP gates and explicit `DROP` of soft-prefix `llama_batch.embd`.)*
3. **Confirm `DISTILL-TEACHER-TOS-GATE-1` policy inside `P5`:** block Codex / Claude Code / commercial-API subscription traces from Qwen4 distillation corpora by default, permitting only self-hosted open-weight teachers (`:8070`, `:8074`, `:8083`) unless explicit operator ToS clearance is attached? *(Recommended: **Yes**.)*

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-4432",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 (verify_rows 256-cell pad-block memcmp sweep) + M1 monitor; LSP1/xkv-bridge/UCB declined."
      ]
    },
    {
      "id": "intake-4433",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 (j=0..7 rollback sweep + planted trim mutation + per-host c_W) + M1 monitor; CAFE-3 already covers verify-row law & absorbing-refusal."
      ]
    },
    {
      "id": "intake-4434",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: launch/marketing post superseded by intake-4432 repo and intake-4433 deep dive; advisory fail-closed pattern already covered by CAFE-3."
      ]
    },
    {
      "id": "intake-4435",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: refusal-edited variant excluded per operator steering; shared RCO allocation recipe represented cleanly by unedited stock companion intake-4450."
      ]
    },
    {
      "id": "intake-4436",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-NOCA-CONTAIN-AND-TXN-1 (host-side credential routing, uncertain controller outcomes, local :8070/:8000 note avoiding :8090 collision) + M3 monitor."
      ]
    },
    {
      "id": "intake-4437",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-NOCA-CONTAIN-AND-TXN-1 (controller-only qualification & provider-vs-target bearer scope) + M3 monitor."
      ]
    },
    {
      "id": "intake-4438",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 MEM-SWM-LITE-AND-RETRO-FLAG-1 (executable skills, compressive supersession, counterfactual probes) + M4 software-map monitor + K1 OSWorld 2.1 note."
      ]
    },
    {
      "id": "intake-4439",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md",
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (offline CoT legibility probe) + M4 looping-gate monitor + K1 serving-retirement note (retired 2026-12-10)."
      ]
    },
    {
      "id": "intake-4440",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 COLAB-MOONSHINER-SIDECAR-AND-TOS-1 (fail-closed top-K logprob Parquet sidecar contract + DISTILL-TEACHER-TOS-GATE-1 blocking commercial CLI traces at 0 G4-h) + M4 monitor."
      ]
    },
    {
      "id": "intake-4441",
      "integration_disposition": "declined",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: closed partner-only GPT-Ada access; external Spike-oracle pattern already covered by AKX-EVALRATE-LINEAGE-1 and MMASIM-CDNA2-MI210-EQUIV-1."
      ]
    },
    {
      "id": "intake-4442",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-NOCA-CONTAIN-AND-TXN-1 (D-RI-CONTAIN spent-budget checkpoints, versioned upgrade chain, host-funded refill grants) + M3 Rust JS code-mode monitor."
      ]
    },
    {
      "id": "intake-4443",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-LICENSE-ADMISSION-FIX-1 (fixes live data_admission_guard.py bug admitting NOASSERTION and LicenseRef-MITNC-1.0 + release-scoped evidenceScope) + M3 upstream PR monitor."
      ]
    },
    {
      "id": "intake-4444",
      "integration_disposition": "monitor",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2: dive-overturned unsubstantiated 82.87x/102.06x and 6.20 us claims and unsafe queue; retains mutable HIP graph node params and bounded-LDS fused epilogue as monitor-only."
      ]
    },
    {
      "id": "intake-4445",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (baseline-controlled typed mutant non-vacuity gate) + M3 counter-rule monitor."
      ]
    },
    {
      "id": "intake-4446",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2: ICCV 2023 3D Neural Radiance Field paper; zero LLM, quantization, serving, or harness applicability."
      ]
    },
    {
      "id": "intake-4447",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 QUANT-LOYAL-TQ1-FWHT-PORT-1 (experimental v14 explicit-post graph + 1024-pt GPU FWHT + gfx90a TQ1_0 port and packed vs BF16-expanded KLD/eval provenance screen)."
      ]
    },
    {
      "id": "intake-4448",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-NOCA-CONTAIN-AND-TXN-1 (evidence-cited completion gate, reconcile-not-replay attempt ledger, arg-digest preexec_gate) + M3 desktop stale-state monitor + K1 OSWorld 2.1 note."
      ]
    },
    {
      "id": "intake-4449",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 HARNESS-NOCA-CONTAIN-AND-TXN-1 (endpoint-scoped credential placeholders with revocation generation, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test)."
      ]
    },
    {
      "id": "intake-4450",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/model-evaluation-queue.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 QUANT-GLIMMER15-RCO-ARM-1 (unedited stock-weight RCO comparison arm inside Glimmer Phase B on v14) + M1 GSQ rounding monitor."
      ]
    },
    {
      "id": "intake-4451",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 MEM-SWM-LITE-AND-RETRO-FLAG-1 (retroactive supersession flagging + copyable-vs-induced probes) + EVAL-SERVELEARNBENCH-PILOT-1 (T4 smart-novice 4-arm protocol)."
      ]
    },
    {
      "id": "intake-4452",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (dual strict-binary/checkpoint-partial scorer, exposure attribution, immutable T4 manifest, 8 offline side-effect probes) + K1 OSWorld 2.0/2.1 reconcile; full local rollout declined."
      ]
    },
    {
      "id": "intake-4453",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (positive+negative final-state invariants, raw-vs-wrapper tool-discovery ablation, whole-session accounting)."
      ]
    },
    {
      "id": "intake-4454",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 MEM-SWM-LITE-AND-RETRO-FLAG-1 (AULC_10/AUC_E/AUC_KA/learn-vs-drop analyzer + supersession) + EVAL-SERVELEARNBENCH-PILOT-1 (EESD windowed protocol & Hidden vs Fully Specified slices); training-based self-improvement declined."
      ]
    },
    {
      "id": "intake-4455",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (MIT baseline-controlled mutation probe + per-turn stateful invariant receipts) + K1 observational-ranking caveats."
      ]
    },
    {
      "id": "intake-4456",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/benchmark-suites.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (separate public-only AutomationBench@e1d85be WorldState smoke driver with contract fingerprints & per-attempt isolation) + K1 public-30 vs private scope note."
      ]
    },
    {
      "id": "intake-4457",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md",
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 adopt_component: Apache-2.0 ServeLearnBench@57aa919 Method adapter (MEM-SWM-LITE-AND-RETRO-FLAG-1) + Banking L1 local :8070 pilot (EVAL-SERVELEARNBENCH-PILOT-1)."
      ]
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "R01",
      "source": "intake-4432#record",
      "action": "Port verify_rows width-sweep memcmp harness with 256-cell kv_block_rows pad-block splitting into MI210 HIP determinism gates across W=1..8.",
      "terminal_mapping": "P1 -> SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1"
    },
    {
      "ledger_id": "R02",
      "source": "intake-4433#record",
      "action": "Extend test-kpf-rs1-state-hash with per-accepted-length j=0..7 rollback sweep at W=8 including planted off-by-one trim mutation, and record per-host c_W headroom on :8070 and :8074.",
      "terminal_mapping": "P1 -> SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1"
    },
    {
      "ledger_id": "R03",
      "source": "intake-4432#record",
      "action": "Decline LSP1 single-slot mailbox, xkv-bridge across :8070/:8074, ANE tile, and discounted UCB bandit; monitor disaggregated same-model MI210-to-Zen5 state handoff and Lean 4 SHA-256 rollback specs.",
      "terminal_mapping": "M1 (disaggregated prefill / Lean specs); decline: LSP1/xkv-bridge/ANE/UCB non-transfer"
    },
    {
      "ledger_id": "R04",
      "source": "intake-4450#record",
      "action": "Add unedited stock-weight AtomicChat Muse-Glimmer-1.5 RCO GGUF (excluding uncensored intake-4435) as a low-bit comparison arm in Glimmer Phase B on v14; monitor paired RCO-vs-GSQ rounding ablation.",
      "terminal_mapping": "P1 -> QUANT-GLIMMER15-RCO-ARM-1; M1 (GSQ rounding ablation)"
    },
    {
      "ledger_id": "R05",
      "source": "intake-4447#record",
      "action": "Port LoyalAI explicit-post signed Hadamard graph, missing 1024-pt GPU FWHT arm, and experimental gfx90a TQ1_0 matvec/dequant path onto experimental v14 and measure packed GGUF vs BF16-expanded KLD and eval provenance.",
      "terminal_mapping": "P1 -> QUANT-LOYAL-TQ1-FWHT-PORT-1"
    },
    {
      "ledger_id": "R06",
      "source": "intake-4438#record",
      "action": "Prototype SWM-lite beside SkillBank (default-OFF executable skill_type with pre/post checks, compressive byte-budgeted consolidation with supersession lineage, counterfactual memory probes); monitor structured software-environment map.",
      "terminal_mapping": "P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1; M4 (software map)"
    },
    {
      "ledger_id": "R07",
      "source": "intake-4451#record",
      "action": "Add retroactive episodic impact flagging on SkillBank deprecation/supersession (2-observation confirmation), copyable-vs-induced probes, and T4 smart-novice (memory-off/history-only/feedback-only/full) arm design.",
      "terminal_mapping": "P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1"
    },
    {
      "ledger_id": "R08",
      "source": "intake-4454#record",
      "action": "Adopt EESD windowed protocol, Hidden-Dependent vs Fully Specified slices, and offline AULC_10/AUC_E/AUC_KA/learn-vs-drop learning-dynamics analyzers; decline training-based self-improvement from serving traces.",
      "terminal_mapping": "P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1"
    },
    {
      "ledger_id": "R09",
      "source": "intake-4457#record",
      "action": "Adopt Apache-2.0 ServeLearnBench@57aa919 via sys.path, build SkillBank/SWM-lite Method adapter, and run bounded Banking L1 pilot (Blind/Oracle/RAG/SkillBank) on :8070 Qwen4-35B-A3B.",
      "terminal_mapping": "P2 -> MEM-SWM-LITE-AND-RETRO-FLAG-1, EVAL-SERVELEARNBENCH-PILOT-1"
    },
    {
      "ledger_id": "R10",
      "source": "intake-4448#record",
      "action": "Adopt NOCA evidence-cited completion gate in edit_transaction.py, intent-before-action in-flight checkpoint + reconcile-not-replay in attempt_ledger.py, and argument-digest binding in preexec_gate; monitor desktop stale-state refusal.",
      "terminal_mapping": "P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (desktop stale-state)"
    },
    {
      "ledger_id": "R11",
      "source": "intake-4436#record",
      "action": "Adopt OpenShell/NOCA endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and local :8070/:8000 routing note avoiding :8090 collision; decline full managed NOCA deployment.",
      "terminal_mapping": "P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (desktop controller eval)"
    },
    {
      "ledger_id": "R12",
      "source": "intake-4442#record",
      "action": "Adopt jillclimb spent-budget ledger in checkpoints, versioned schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain), and host-funded refill grant contract in D-RI-CONTAIN; monitor in-process Rust JS code-mode lane.",
      "terminal_mapping": "P3 -> HARNESS-NOCA-CONTAIN-AND-TXN-1; M3 (JS code-mode)"
    },
    {
      "ledger_id": "R13",
      "source": "intake-4443#record",
      "action": "Fix live data_admission_guard.py bug admitting NOASSERTION and LicenseRef-MITNC-1.0, add artifact-bound release-scoped license evidence with exact-release vs HEAD evidenceScope separation, and monitor upstream ScanCode/license-checker PRs.",
      "terminal_mapping": "P3 -> HARNESS-LICENSE-ADMISSION-FIX-1; M3 (upstream scanner PRs)"
    },
    {
      "ledger_id": "R14",
      "source": "intake-4452#record",
      "action": "Adopt OSWorld 2.0 dual strict-binary + order-free partial-checkpoint scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline side-effect probes; reconcile OSWorld 2.0 vs 2.1 metrics; decline local 108-task OSWorld 2.0 rollout.",
      "terminal_mapping": "P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (OSWorld 2.0/2.1 reconcile)"
    },
    {
      "ledger_id": "R15",
      "source": "intake-4453#record",
      "action": "Build separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation keeping T4-v1.1 sealed.",
      "terminal_mapping": "P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (public-30 vs private scope)"
    },
    {
      "ledger_id": "R16",
      "source": "intake-4445#record",
      "action": "Adopt Anti-Rattle and NERFAudit (MIT) baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; record NERFAudit observational caveats.",
      "terminal_mapping": "P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; K1 (NERFAudit caveats)"
    },
    {
      "ledger_id": "R17",
      "source": "intake-4439#record",
      "action": "Add offline CoT legibility probe (mean words/sentence, dictionary fraction, hedge markers) for reasoning-compression evaluations; keep Inkling-2-Mini serving closed and middle-block looping monitor-only.",
      "terminal_mapping": "P4 -> EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1; M4 (looping gate); K1 (serving retired)"
    },
    {
      "ledger_id": "R18",
      "source": "intake-4440#record",
      "action": "Adopt Moonshiner fail-closed top-K teacher logprob Parquet sidecar contract and unjudged-row labels into scripts/colab_prep/ at 0 G4-h, and enforce teacher ToS gate blocking Codex/Claude-Code subscription traces for Qwen4 LoRA corpora.",
      "terminal_mapping": "P5 -> COLAB-MOONSHINER-SIDECAR-AND-TOS-1; M4 (open-weight judge loop)"
    },
    {
      "ledger_id": "R19",
      "source": "intake-4444#record",
      "action": "Overturn FerroTorch unsubstantiated 82.87x/102.06x and 6.20 us claims and unsafe descriptor queue; retain mutable HIP graph params and bounded-LDS fused epilogue strictly as monitor-only candidates.",
      "terminal_mapping": "M2 (mutable HIP graph & fused epilogue monitor)"
    },
    {
      "ledger_id": "R20",
      "source": "intake-4441#record",
      "action": "Close OpenAI Voyager (partner-only; external Spike-oracle pattern already covered by AKX keep gates), NeuralSplice launch post (superseded), uncensored AtomicChat (superseded by stock intake-4450), and Zip-NeRF (ICCV 2023 3D NeRF, zero LLM transfer) without new work boxes.",
      "terminal_mapping": "K2 (clean closure); decline: Voyager partner-only & Zip-NeRF out-of-scope"
    },
    {
      "ledger_id": "R21",
      "source": "steering#13",
      "action": "Build unified 5-arm fleet escalation/delegation benchmark harness and strict Arm 1 control (deterministic 50-150 tok dead-end brief + verbatim edit sites + prefix-cache stability + orchestrator wiring fixes + LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 gate) across :8070, :8083, and :8074.",
      "terminal_mapping": "P6 -> ESC-UNIFIED-CONTROL-EVAL-1"
    },
    {
      "ledger_id": "R22",
      "source": "steering#13",
      "action": "Run Path 2 Stage A zero-GPU offline screen of QSA-guided verbatim context slicing (CAP-A provenance recovery + 60/120 multi-turn evidence replay vs BM25/EG2/recency/DCP-6/oracle) gating experimental :8070/:8083 QSA score-export seam.",
      "terminal_mapping": "P6 -> ESC-QSA-VERBATIM-SLICE-SCREEN-1"
    },
    {
      "ledger_id": "R23",
      "source": "intake-3950#record",
      "action": "Run Path 3 composable pre-gen and mid-turn dead-end activation probe offline screen exploiting existing DFlash2 llama_get_embeddings_layer_inp ~1 us residual tap on :8070/:8083 plus TransLatent cross-model portability against KnowLine-4B, EG2, and generation_monitor.",
      "terminal_mapping": "P6 -> ROUTE-ACT-PROBE-DEADEND-SCREEN-1"
    },
    {
      "ledger_id": "R24",
      "source": "intake-3534#record",
      "action": "Run Path 1 falsifiable two-phase gate for hybrid host-side Procrustes rotation to 1D additive cvec steering plus ultra-short plain text (Phase 0A <=1.5 G4-h Colab same-model Qwen4 ceiling with shuffled & bullet controls -> Phase 0B CPU cross-model Qwen4->Q38FN->DS41F); drop soft-prefix llama_batch.embd.",
      "terminal_mapping": "P6 -> COLAB-LATENT-ROTATION-STEER-SCREEN-1"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "KERNELS/1 neuralsplice + deep dive: Extract performance principles and check MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) and Zen 5 EPYC CPU (AVX-512, NPS4): verify-row cost model for adaptive draft width vs DFlash2 n_max=7, GDN recurrent-state hand-off between llama.cpp instances, shared-memory KV transfer between :8070/:8074 servers. Value: INF-50 DFlash2 width policy, prefix reuse across servers.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Audited clone@96afac7 + deep dive: adopting rollback j=0..7 trim-mutation sweep, 256-cell verify_rows pad-block determinism gate, and per-host c_W headroom in P1 (SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1); verify-row law/absorbing-refusal already covered by CAFE-3; declining LSP1/xkv-bridge/ANE/UCB; monitoring disaggregated same-model state handoff in M1."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "KERNELS/2 AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF: Ignore the refusal edit; study only the quantisation recipe (what GSQ and RCO change in IQ2_XXS tensor allocation, whether it needs a custom llama.cpp build). Value: low-bit quant lane, KLD-gated comparison against our imatrix quants.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Refusal edit excluded; stock companion intake-4450 confirmed standard GGUF RCO allocation across 204/418 matrices with no custom build needed; added as low-bit comparison arm in Glimmer Phase B via P1 (QUANT-GLIMMER15-RCO-ARM-1) and GSQ rounding monitored in M1."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "KERNELS/3 LoyalAI/loyal-6gb: ternary Qwen3.8 27B in 6.16 GB GGUF, claimed to beat BF16 on IFEval/IFBench. Check kernel support for ternary types on CPU AVX-512 and HIP; measure KLD before believing the claim. Value: 1.58-bit lane.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Caught BF16-expanded tau2 provenance caveat and inspected 16 KB explicit-post patch; fork has CPU TQ1_0 dot + CPU FWHT but lacks 1024-pt GPU FWHT, HIP TQ1_0 matvec, and explicit-post graph; scoped experimental v14 port + packed-vs-BF16 KLD/eval provenance screen in P1 (QUANT-LOYAL-TQ1-FWHT-PORT-1)."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "SYSTEMS/4 neocognition.io continual-learning-is-world-modeling + Inkling 2 Mini: symbolic world models built on the job as files and code; compare SWM against our existing memory notes on T4-v1.1. Value: skill-bank, memory and T4 Live-Work design in epyc-orchestrator.",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Re-derived Vite JSON charts and expanded to ApprenticeBench (4451), OSWorld 2.0 (4452), AutomationBench (4453/4456), and Apache-2.0 ServeLearnBench (4454/4457); adopting SWM-lite executable skills + compressive supersession + retroactive flagging + ServeLearnBench Banking L1 pilot in P2, plus CoT legibility guard in P4."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "SYSTEMS/5 NVIDIA/NOCA + docs: Apache 2.0 computer-use agent on isolated machines, bring-your-own model. Value: sandbox design reference for tool execution; check whether it can drive local Qwen4 through an OpenAI-compatible endpoint.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Inspected NOCA@72b4370, paper 2612.29645v1 (4448), and OpenShell@26891ce (4449): local OpenAI-compat :8070/:8000 works in code while NOCA managed router hardcodes :8090 (collides with live embeddinggemma-2); adopting evidence-cited edit transactions, reconcile-not-replay ledger, arg-digest preexec_gate, credential placeholders, and FD CLOEXEC in P3; declining live NOCA deployment."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "SYSTEMS/6 greghavens/moonshiner: code-distillation harness with pi/claude-code/codex teachers, judge and verified agentic traces. Value: trace generation for Morphik-style SFT and DF2 re-alignment; check teacher terms of service.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Inspected moonshiner@9443e3e5: caught export_hf_card.py:389 defaulting to cc-by-4.0 over Codex/Claude-Code runners; adopting fail-closed top-K logprob Parquet sidecar contract + strict teacher ToS gate (self-hosted open-weight teachers only) into scripts/colab_prep/ at 0 G4-h via P5."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "SYSTEMS/7 openai/voyager + openai/jillclimb: note the kernel-optimisation claims for the autokernel lane; jillclimb is a safe-Rust JS engine with versioned state snapshots.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Inspected jillclimb@0ebfe1c (adopting spent-budget checkpoints, versioned schema upgrade chain, and host-funded refill grants into D-RI-CONTAIN via P3) and Voyager (partner-only; external Spike-oracle pattern already covered by AKX keep gates -> K2)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "SYSTEMS/8 alesha-pro/mitnc-radar: dependency-licence hygiene only (low value).",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Inspected mitnc-radar@a47fbf3 and probed live epyc-orchestrator data_admission_guard.py: caught active bug admitting NOASSERTION and LicenseRef-MITNC-1.0 -> escalated to immediate non-inference bug fix in P3 (HARNESS-LICENSE-ADMISSION-FIX-1)."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "SYSTEMS/9 nanogenomic/FerroTorch + anti-rattle: low-trust promotional claims (82-102x fused kernels, 6.20 us mutable graph); only scan for fused-kernel ideas.",
      "disposition": "planned",
      "plan_ref": "M2",
      "reason": "Forensic dive overturned FerroTorch@3e59d7f 82.87x/102.06x and 6.20 us claims and unsafe descriptor queue (retained mutable HIP graph params & fused epilogue as M2 monitor); Anti-Rattle (4445) + Wave-1 MIT NERFAudit (4455) yielded typed mutant non-vacuity & stateful receipts adopted in P4."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "SYSTEMS/10 jonbarron.info/zipnerf/: no inference relevance; tracked because operator asked.",
      "disposition": "declined",
      "plan_ref": null,
      "reason": "Zip-NeRF (intake-4446, ICCV 2023) is an anti-aliased 3D Neural Radiance Field paper with zero LLM, quantization, serving, or harness transfer; cleanly declined at Stage 1 without a deep dive."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "COLAB/11 Morphik-style distillation SFT (1-3 G4-h estimate) using moonshiner as trace harness is approved on Colab per Dec 8 decision (~169 G4-h / 2,091.85 CU remaining). Artifact back: LoRA GGUF; validate on accuracy vs frontier and escalation rate. DF2-FT1-W4-DFUSION Q8_0 drafter needs only local validation.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Colab budget reconciled at 2,091.85 CU (~169 G4-h) remaining with 0.0 G4-h new spend authorized now; P5 lands 0 G4-h logprob sidecar contract and teacher ToS gate in scripts/colab_prep/ before any 1-3 G4-h Morphik-style Colab SFT run; DF2-FT1-W4-DFUSION Q8_0 awaits local validation only."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed automatically through 2 Stage-2b expansion waves (10 expansion entries intake-4448..4457, 13/13 frontier workers passing stage2-quality/v1 with 0 Wave-3 expansions remaining); Stage 3 plan now presented for operator approval before any Stage 4 writes."
    },
    {
      "seq": 13,
      "stage": 3,
      "verbatim": "Stage-3 addendum (Plato's Key / cross-model latent mapping across the whole fleet): apply wherever worthy across the stack (not only architect escalation), test a blend of latent rotation/steering plus ultra-short plain text to transfer coarse reasoning awareness / dead-end avoidance, and deep-dive all four options so we can implement and test them head-to-head before committing to a single path forward.",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Completed 4 parallel frontier deep dives (2x opus high + 2x gpt-6.1-sol high) across Paths 1-4 against live runtime@7196be0 and llama.cpp@b50185a54; folded unified 5-arm head-to-head test suite into P6 (ESC-UNIFIED-CONTROL-EVAL-1, ESC-QSA-VERBATIM-SLICE-SCREEN-1, ROUTE-ACT-PROBE-DEADEND-SCREEN-1, COLAB-LATENT-ROTATION-STEER-SCREEN-1 with <=1.5 G4-h Phase 0A gate; soft-prefix llama_batch.embd explicitly dropped)."
    }
  ],
  "opportunity_scan": [
    {
      "scan_id": "OS-01",
      "source_ref": "intake-4432, intake-4433",
      "implementation_ref": "layer-splice/native/verify_rows.h; formal/lean/NeuralSplice/Specs/Ring.lean @ 96afac7",
      "mechanism": "verify_rows 256-cell pad-block memcmp sweep + per-accepted-length j=0..7 rollback trim-balance test + c_W headroom check",
      "consumer": "speculative-decoding.md (MI210 HIP determinism & KPF-RS-1 GDN rollback gates)",
      "application": "Extend test-kpf-rs1-state-hash to W=8 with planted trim mutation and port verify_rows pad-block sweep into MI210 HIP determinism gates.",
      "disposition": "actionable",
      "ledger_ids": [
        "R01",
        "R02"
      ],
      "basis": "Direct transfer to :8070 Qwen4-35B-A3B DFlash2 n_max=7 GDN rollback and FA pad-boundary verification."
    },
    {
      "scan_id": "OS-02",
      "source_ref": "intake-4432, intake-4433, intake-4434",
      "implementation_ref": "layer-splice/native/lsp1.h; xkv-bridge/xkv/admit.py; tier2-ane/conductor.py @ 96afac7",
      "mechanism": "LSP1 mailbox, xkv-bridge cross-arch KV translation, ANE tile, discounted UCB bandit, disaggregated same-model state handoff",
      "consumer": ":8070/:8074 serving fleet & CAFE-3 speculative controller",
      "application": "Decline incompatible transport/cross-arch/ANE/UCB components; retain same-model MI210-to-Zen5 state handoff & Lean specs as monitor M1.",
      "disposition": "declined",
      "ledger_ids": [
        "R03"
      ],
      "basis": ":8070 Qwen4 and :8074 DS41F have different architectures; UCB already failed offline replay (-6.4% DROP); verify-row law and absorbing-refusal already covered by CAFE-3."
    },
    {
      "scan_id": "OS-03",
      "source_ref": "intake-4435, intake-4450",
      "implementation_ref": "AtomicChat/Muse-Glimmer-1.5-30B-GGUF standard GGUF RCO 418-matrix allocation (204 deltas vs plain IQ2_XXS)",
      "mechanism": "RCO per-tensor mixed-precision GGUF allocation under fixed byte budget (no custom kernels needed)",
      "consumer": "model-evaluation-queue.md MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1 Phase B",
      "application": "Add unedited stock-weight intake-4450 as a low-bit comparison arm on already-ported experimental/v14-glimmer15-20261221@4ad48b4e1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R04"
      ],
      "basis": "Standard GGUF runs directly on v14 Phase-A port; isolates allocation gain while excluding uncensored intake-4435 weights."
    },
    {
      "scan_id": "OS-04",
      "source_ref": "intake-4447",
      "implementation_ref": "extras/loyal-6gb/runtime/llama-cpp-explicit-post.patch (16 KB); ggml/src/ggml-cuda/fwht.cu @ b50185a",
      "mechanism": "400-matrix TQ1_0 rotated weights + explicit-post 1024-pt signed Hadamard transform",
      "consumer": "quantization-and-low-bit.md experimental v14 TQ1_0 / INF-80 ternary lane",
      "application": "Port explicit-post graph, missing 1024-pt GPU FWHT arm, and experimental gfx90a TQ1_0 matvec on v14 and verify packed vs BF16-expanded KLD/eval provenance.",
      "disposition": "actionable",
      "ledger_ids": [
        "R05"
      ],
      "basis": "Fork has CPU TQ1_0 dot + CPU FWHT but lacks GPU 1024-FWHT/TQ1_0/explicit-post; tau2-bench ran BF16-expanded, so packed-GGUF parity must be measured directly."
    },
    {
      "scan_id": "OS-05",
      "source_ref": "intake-4438, intake-4451, intake-4454, intake-4457",
      "implementation_ref": "epyc-orchestrator orchestration/repl_memory/{skill_bank.py,skill_evolution.py,distillation/memory_probes.py} @ 02127f1; ServeLearnBench@57aa919",
      "mechanism": "SWM-lite executable skills with pre/post checks, compressive supersession + retroactive flagging, EESD windowed protocol, Apache-2.0 ServeLearnBench Banking L1 harness",
      "consumer": "memory-program.md SkillBank/EvolutionMonitor & eval-tower-program.md T4/continual-learning eval",
      "application": "Build SWM-lite + retroactive flagging + Method adapter + learning-dynamics analyzer (MEM-SWM-LITE-AND-RETRO-FLAG-1) and run Banking L1 pilot on :8070 (EVAL-SERVELEARNBENCH-PILOT-1).",
      "disposition": "actionable",
      "ledger_ids": [
        "R06",
        "R07",
        "R08",
        "R09"
      ],
      "basis": "SWM-lite closes the expansive-note bloat gap ($312 vs $6,820 RL) and Apache-2.0 ServeLearnBench provides a verified, zero-judge OpenAI-compatible testbed for :8070."
    },
    {
      "scan_id": "OS-06",
      "source_ref": "intake-4436, intake-4437, intake-4442, intake-4448, intake-4449",
      "implementation_ref": "NOCA@72b4370; OpenShell@26891ce; jillclimb@0ebfe1c; epyc-orchestrator src/{edit_transaction.py,harness_loop/attempt_ledger.py,security/tool_output_envelope.py,repl_environment/child_lane.py} @ 02127f1",
      "mechanism": "Evidence-cited completion gate, intent-before-action reconcile-not-replay, argument-digest preexec_gate, endpoint credential placeholders + FD CLOEXEC, budget-in-checkpoint + versioned upgrade chain",
      "consumer": "harness-program.md & memory-program.md D-RI-CONTAIN",
      "application": "Implement all verified containment/transaction invariants behind default-OFF flags with fault fixtures in HARNESS-NOCA-CONTAIN-AND-TXN-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R10",
        "R11",
        "R12"
      ],
      "basis": "Closes concrete crash-replay, approval-reuse, inherited-FD, and budget-reset-on-resume gaps without deploying NOCA managed services (which collide on :8090)."
    },
    {
      "scan_id": "OS-07",
      "source_ref": "intake-4443",
      "implementation_ref": "epyc-orchestrator@02127f1 src/autopilot_core/data_admission_guard.py::check_training_row_admission; mitnc-radar@a47fbf3",
      "mechanism": "Fail-closed rejection of NOASSERTION / unapproved LicenseRef-* + release-scoped artifact-bound license evidence",
      "consumer": "harness-program.md HARNESS-ULTRATERM-QUARANTINE-1 / RLVR & distillation admission",
      "application": "Patch live bug in data_admission_guard.py via HARNESS-LICENSE-ADMISSION-FIX-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R13"
      ],
      "basis": "Read-only fixture directly reproduced live data_admission_guard.py admitting NOASSERTION and LicenseRef-MITNC-1.0 under its presence-only predicate."
    },
    {
      "scan_id": "OS-08",
      "source_ref": "intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456",
      "implementation_ref": "epyc-orchestrator@02127f1 scripts/benchmark/tu_mh1_shared_acceptance.py & src/autopilot_core/tier_specs.py; AutomationBench@e1d85be; NERFAudit@de96336",
      "mechanism": "OSWorld 2.0 dual metric + immutable T4 manifest + 8 side-effect probes, AutomationBench positive+negative WorldState smoke, Anti-Rattle/NERFAudit typed mutant non-vacuity + stateful receipts, Inkling CoT legibility guard",
      "consumer": "benchmark-suites.md tool-use-eval-contract, eval-tower-program.md, context-and-token-economy.md",
      "application": "Ship consolidated zero-inference verifier-soundness gates in EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R14",
        "R15",
        "R16",
        "R17"
      ],
      "basis": "Closes unlocated T4 release manifest, non-vacuity verifier gap, anti-shotgun WorldState checks, and illegible reasoning-compression guard with zero GPU spend."
    },
    {
      "scan_id": "OS-09",
      "source_ref": "intake-4440",
      "implementation_ref": "moonshiner@9443e3e5 src/{logprobs_sidecar.py,screen_traces.py,export_hf_card.py}; epyc-inference-research/scripts/colab_prep/",
      "mechanism": "Fail-closed top-K teacher logprob Parquet sidecar contract (int32 IDs, no renorm, judge.bypassed) + commercial-CLI teacher ToS block",
      "consumer": "colab-training-program.md (Morphik-style Colab SFT, CDOPD, DF2-FT1 packaging)",
      "application": "Land sidecar contract + DISTILL-TEACHER-TOS-GATE-1 at 0 G4-h via COLAB-MOONSHINER-SIDECAR-AND-TOS-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R18"
      ],
      "basis": "Zero-cost prep unblocks Morphik-style Colab SFT (1-3 G4-h) while blocking CC BY 4.0 ToS violation from Codex/Claude-Code subscription traces."
    },
    {
      "scan_id": "OS-10",
      "source_ref": "intake-4444",
      "implementation_ref": "FerroTorch@3e59d7f csrc/ferro_cuda_driver.cpp & kernels/sm120_mma_pack/ferro_sm120_mma_fused.cu",
      "mechanism": "Mutable CUDA graph node params, bounded-LDS fused 2-layer MLP epilogue, persistent descriptor queue",
      "consumer": "autokernel-akx-program.md / experimental gfx90a kernels",
      "application": "Overturn unsubstantiated speedups and cache-hit spill gate; retain mutable HIP graph params & wave64 LDS epilogue strictly as monitor M2.",
      "disposition": "context-only",
      "ledger_ids": [
        "R19"
      ],
      "basis": "Pinned 3e59d7f has no 82.87x/102.06x or 6.20 us receipt, persistent queue lacks backpressure/contiguous completion, and license is NAO-COPYLEFT-1.3."
    },
    {
      "scan_id": "OS-11",
      "source_ref": "intake-4434, intake-4435, intake-4441, intake-4446",
      "implementation_ref": "autokernel-akx-program.md AKX-EVALRATE-LINEAGE-1 / MMASIM-CDNA2-MI210-EQUIV-1; Zip-NeRF ICCV 2023",
      "mechanism": "Voyager partner-only Spike oracle (already covered), marketing/uncensored duplicates, 3D NeRF rendering",
      "consumer": "autokernel-akx-program.md & KB provenance",
      "application": "Close cleanly under K2 with explicit non-transfer declines.",
      "disposition": "covered",
      "ledger_ids": [
        "R20"
      ],
      "basis": "External oracle pattern already covered by AKX keep gates; Voyager is partner-only; 4434/4435 superseded by 4432-4433/4450; Zip-NeRF is 3D rendering."
    },
    {
      "scan_id": "OS-12",
      "source_ref": "steering#13 (Path 4 live telemetry & control)",
      "implementation_ref": "epyc-orchestrator@7196be0 src/api/routes/{chat_delegation.py,chat_delegation_reports.py,v1_escalation.py}, src/proactive_delegation/delegator.py, src/graph/compaction.py; kv-cache-program.md LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1",
      "mechanism": "Repaired prefix caching + deterministic 50-150 tok Already-Considered Dead-End Tracks brief + verbatim edit-site packet + unified 5-arm evaluator",
      "consumer": "context-and-token-economy.md (delegation-context-preassembly) across :8070/:8083/:8074",
      "application": "Ship unified 5-arm benchmark harness, Arm 1 structured packet, and verified orchestrator wiring fixes in ESC-UNIFIED-CONTROL-EVAL-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R21"
      ],
      "basis": "Live Dec-22 trace showed DS41F decode (306.8 s) dominates prefill (22.7 s) by 13.5x and revealed concrete compact-formatter/TaskState.context/reminder-prepend bugs; Arm 1 sets the strict bar Paths 1-3 must beat."
    },
    {
      "scan_id": "OS-13",
      "source_ref": "steering#13 (Path 2 QSA slicing)",
      "implementation_ref": "llama.cpp@b50185a54 qwen4exp (10 QSA layers :8070, 12 QSA layers :8083), qsa-indexer-fuse-plan.h; qsa_wave6_captures/",
      "mechanism": "Native 4-tok / grouped 64-tok QSA indexer scores guiding verbatim supporting-span selection on top of Arm 1 mandatory edit sites",
      "consumer": "context-and-token-economy.md (delegation-context-preassembly)",
      "application": "Screen offline at 0 GPU in ESC-QSA-VERBATIM-SLICE-SCREEN-1 against BM25/EG2/recency/DCP-6/oracle before building experimental Stage B QSA export seam.",
      "disposition": "actionable",
      "ledger_ids": [
        "R22"
      ],
      "basis": "Both :8070 and :8083 share qwen4exp QSA architecture (248,320 vocab) and compact score payloads are 3.4-49 KB, but cb_eval can break HIP graphs/fusion so offline recall lift must be proved first."
    },
    {
      "scan_id": "OS-14",
      "source_ref": "steering#13, intake-3950 (Path 3 activation probe)",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-ext.h:211 llama_get_embeddings_layer_inp, common/speculative.cpp:976,2069, tools/server/server-context.cpp:7505-7521, deepseek41.cpp:1756; routing-program.md TD-35",
      "mechanism": "Launch-only ~1 us read of existing DFlash2 host residual tap for pre-gen escalation and mid-turn dead-end probing + TransLatent cross-model probe rotation",
      "consumer": "routing-program.md (learned-routing-controller)",
      "application": "Screen offline against KnowLine-4B (:8198), EG2 (:8090), and generation_monitor in ROUTE-ACT-PROBE-DEADEND-SCREEN-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R23"
      ],
      "basis": "DFlash2 already copies target_layer_ids residual rows to host on every :8070/:8083 prefill, giving a near-zero-cost mid-turn dead-end detection seam unblocked by TD-35."
    },
    {
      "scan_id": "OS-15",
      "source_ref": "steering#13, intake-3534, intake-3891, intake-3950 (Path 1 hybrid latent steering)",
      "implementation_ref": "llama.cpp@b50185a54 qwen4exp.cpp:531 (missing build_cvec), deepseek41.cpp:1839 (build_cvec), llama-dsv41-engram.cpp:832 (embd assert); EIR@72e57d3c3 COLAB-PLATONIC-RECALL-SCREEN-1",
      "mechanism": "Host-side Procrustes rotation (<1 ms GEMV) -> 1D additive cvec steering (~0.005% per-token) blended with ultra-short plain text; soft-prefix dropped",
      "consumer": "colab-training-program.md (colab-immediate-month1)",
      "application": "Run falsifiable Phase 0A Colab G4 same-model ceiling (<=1.5 G4-h) with shuffled-vector and plain-text dead-end bullet controls -> Phase 0B CPU cross-model screen in COLAB-LATENT-ROTATION-STEER-SCREEN-1.",
      "disposition": "actionable",
      "ledger_ids": [
        "R24"
      ],
      "basis": "Dec 20 receipt showed shuffled_pairs also gained +5.5 pp, and qwen4exp.cpp omits build_cvec while :8074 asserts on embd; a <=1.5 G4-h same-model falsification gate settles whether hybrid steering beats text bullets before writing C++."
    }
  ],
  "proposed_tasks": [
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1** [non-inference] Port NeuralSplice rollback and determinism test patterns (intake-4432, intake-4433): extend test-kpf-rs1-state-hash with a j=0..7 accepted-length sweep at W=8 (DFlash2 n_max=7) on Qwen4-35B-A3B GDN including a planted off-by-one trim mutation (W-1-j vs W-j) that must fail, port verify_rows width-sweep memcmp with 256-cell kv_block_rows pad-block splitting into MI210 HIP determinism gates across W=1..8, and record per-host c_W headroom on :8070 and :8074."
    },
    {
      "owner": "handoffs/active/model-evaluation-queue.md",
      "task_text": "- [ ] **QUANT-GLIMMER15-RCO-ARM-1** [inference] Add unedited stock-weight AtomicChat/Muse-Glimmer-1.5-30B-GGUF (intake-4450; standard GGUF RCO allocation changing 204/418 matrices, no custom build needed; excluding uncensored intake-4435) as a bounded low-bit comparison arm inside MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1 Phase B on experimental/v14-glimmer15-20261221@4ad48b4e1, preserving KLD <= 0.01 vs BF16, DFlash2 >= 110 tok/s, and coding/agentic parity gates."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-LOYAL-TQ1-FWHT-PORT-1** [non-inference] Forward-port LoyalAI/loyal-6gb explicit-post signed Hadamard metadata/graph (intake-4447, llama-cpp-explicit-post.patch), missing 1024-pt GPU ggml_cuda_op_fwht dispatch arm, and experimental gfx90a TQ1_0 matvec/dequant BLAS path onto an isolated experimental v14 branch (keeping frozen v13.1@b50185a54 untouched), then run a packed 6.16 GB GGUF vs BF16-expanded ternary KLD and IFEval/IFBench/tau2 provenance screen."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-SWM-LITE-AND-RETRO-FLAG-1** [non-inference] Prototype SWM-lite beside SkillBank (intake-4438, intake-4451, intake-4454, intake-4457): add default-OFF executable skill_type (code + pre/post checks in REPL sandbox) to SKILL_TYPES, compressive byte-budgeted per-step consolidation with effective_from/superseded_by lineage in EvolutionMonitor, retroactive episodic impact flagging on supersession (2-observation confirmation), held-out counterfactual and copyable-vs-induced probes in memory_probes.py, a ServeLearnBench Method adapter (context/update per 12-episode block), and an offline AULC_10/AUC_E/AUC_KA/learn-vs-drop row analyzer."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVAL-SERVELEARNBENCH-PILOT-1** [inference] Adopt Apache-2.0 Infini-AI-Lab/ServeLearnBench@57aa919 (intake-4454, intake-4457) via sys.path with mandatory fingerprint('banking_l1') preflight and run a bounded Banking L1 pilot (4 windows, 336 serving / 178 test: 84 Hidden + 94 Fully Specified, zero LLM judge) on :8070 Qwen4-35B-A3B (base_url=http://127.0.0.1:8070/v1, reasoning_effort=None, max_tokens<=8192, workers<=2) comparing Blind, Oracle, RAG, and SkillBank/SWM-lite Method arms, plus define T4-v1.1 EESD windowed and smart-novice (memory-off/history-only/feedback-only/full) arms."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-NOCA-CONTAIN-AND-TXN-1** [non-inference] Adopt NOCA, OpenShell, and jillclimb containment and transaction hardening in epyc-orchestrator behind default-OFF flags (intake-4436, intake-4437, intake-4442, intake-4448, intake-4449): evidence-cited completion gate in src/edit_transaction.py, intent-before-action in-flight checkpoint plus reconcile-not-replay (uncertain_call_id) in src/harness_loop/attempt_ledger.py, exact tool-argument digest binding in preexec_gate, endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and D-RI-CONTAIN spent-budget ledger plus versioned checkpoint schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain) and parent-funded refill grants."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-LICENSE-ADMISSION-FIX-1** [non-inference] Fix live license-admission gap in epyc-orchestrator src/autopilot_core/data_admission_guard.py (intake-4443, mitnc-radar): fail-closed reject NOASSERTION, NONE, and unapproved custom LicenseRef-* strings (including LicenseRef-MITNC-1.0) in check_training_row_admission, require artifact-bound release-scoped license evidence with exact-release vs upstream-HEAD evidenceScope separation, and add conflict/regression unit tests preserving HARNESS-ULTRATERM-QUARANTINE-1."
    },
    {
      "owner": "handoffs/active/benchmark-suites.md",
      "task_text": "- [ ] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-MOONSHINER-SIDECAR-AND-TOS-1** [non-inference] Adopt Moonshiner fail-closed top-K teacher logprob Parquet sidecar contract (intake-4440: int32 token IDs, explicit assistant_generated segment, top_k_requested, fail-closed on short K, zero renormalization, judge.bypassed/unjudged-distillation-v1 labels) into epyc-inference-research/scripts/colab_prep/ at 0 G4-h to gate Morphik-style Colab SFT (1-3 G4-h) and DF2/CDOPD packaging, and enforce DISTILL-TEACHER-TOS-GATE-1 blocking Codex/Claude-Code/commercial-API subscription traces as distillation teachers (permitting self-hosted open-weight teachers only unless explicit operator ToS clearance is attached)."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **ESC-UNIFIED-CONTROL-EVAL-1** [non-inference] Build the unified 5-arm fleet escalation/delegation benchmark harness and strict Arm 1 control across :8070 Qwen4-35B-A3B, :8083 Q38FN, and :8074 DS41F-1214 (steering#13, Path 4): versioned pinned-snapshot replay across R1 (:8070->:8083), R2 (:8083->:8074), and R3 (:8074->:8070) with fresh budgets B={128,384,2048} (<=5% censoring), separate COLD/WARM cache reporting, Holm alpha=0.05 single go-forward gate (<=2 pp noninferiority + >=10% end-to-end LB savings vs Arm 1); default-OFF deterministic structured packet (50-100 tok target / 150 cap / 30 floor Already-Considered Dead-End Tracks + exact symbol/error pointers + verbatim edit-site evidence <=1024 tok with charged top-up + stable leading prefix); fix verified wiring bugs in chat_delegation_reports.py:152 compact formatter, graph/compaction.py TaskState.context, additive _maybe_dcp_seed_context, and ProactiveDelegator prepended reminders; chain explicitly to LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 for :8074 cache recovery (0 G4-h)."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **ESC-QSA-VERBATIM-SLICE-SCREEN-1** [non-inference] Run Path 2 Stage A zero-GPU offline screen of QSA-guided verbatim context slicing supplementing Arm 1 mandatory edit sites and pinned dead-end briefs (steering#13): recover CAP-A capture provenance in qsa_wave6_captures/ against photon_v3_longctx_docs.json (parity <=1e-3, strict causal 4b+3<=t), evaluate 4-tok native blocks and 64-tok grouped spans on 60 dev + 120 held-out multi-turn evidence tasks at 10%/20%/30% keep ratios against pure QSA, BM25, EG2, recency, DCP-6, and oracle (GO: >=95% token recall, >=90% all-required-span recall, >=+5 pp LB95>0 over best non-oracle baseline at 20% keep), gating Stage B experimental :8070/:8083 QSA score-export seam (41-49 KB / 3.4-9.9 KB grouped, preserving HIP graph and qsa-indexer-fuse-plan.h fusion within <=10 ms and <=5% p95) and 12-pair live :8070->:8074 pilot (0 G4-h)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ROUTE-ACT-PROBE-DEADEND-SCREEN-1** [non-inference] Run Path 3 composable pre-gen and mid-turn activation escalation/dead-end probe offline screen unblocked by TD-35 (steering#13, intake-3950 TransLatent): design launch-only LLAMA_SERVER_PROBE_LAYERS (~1 us read of the existing 8 KB DFlash2 llama_get_embeddings_layer_inp residual tap on :8070/:8083 at server-context.cpp:7505-7521 with zero per-request toggling, zero cb_eval, zero HIP-graph/DFlash2 overhead; :8074 via deepseek41.cpp:1756) and benchmark linear/ridge probes offline on pre-gen escalation (GO: >=+0.02 AUROC stacked with :8198 KnowLine-4B AND >=+0.03 over :8090 EG2 text), mid-turn per-tool-output dead-end detection (GO: >=+0.05 AUROC over generation_monitor entropy, >=30% caught by turn 2, <=5% false aborts, >=2 turns saved), and TransLatent cross-model rotated probe portability (GO: >=+0.02 over EG2 text), with shuffled controls (0 G4-h)."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-LATENT-ROTATION-STEER-SCREEN-1** [non-inference] Run Path 1 falsifiable two-phase gate for hybrid host-side Procrustes rotation to 1D additive cvec steering plus ultra-short plain text (steering#13, intake-3534 Plato's Key, intake-3891, intake-3950; soft-prefix llama_batch.embd explicitly DROPPED due to :8074 llama-dsv41-engram.cpp:832 assert and intake-3891 20% frozen-reader floor): Phase 0A Colab G4 same-model Qwen4 ceiling (<=1.5 G4-h hard cap from ~169 G4-h remaining, pending explicit operator budget sign-off) on 120 verified dead-end code/math tasks across 8 arms including shuffled-vector (controlling Dec 20 +5.5 pp generic shift) and 30-100-tok plain-text dead-end bullet controls (GO: L1 cuts dead-end repeats >=15 pp vs T0, beats shuffled >=10 pp, matches T1 bullets with >=10% fewer receiver tokens or pass@1 CI>0); ONLY on Phase 0A GO run Phase 0B offline CPU llama_set_adapter_cvec cross-model transfer (Qwen4->Q38FN->DS41F with 1-line scratch qwen4exp.cpp build_cvec fix since L531 currently omits it; GO: transfer ratio >=0.5) before any production per-request cvec C++ work."
    }
  ],
  "outcome_reviews": {
    "R01": {
      "required_outcome": "Verify bit-exact MI210 HIP verify paths across W=1..8 including 256-cell FA pad-block boundaries.",
      "review_status": "preserved",
      "review_basis": "Preserved in P1 box SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 under speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1",
          "task_text": "- [ ] **SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1** [non-inference] Port NeuralSplice rollback and determinism test patterns (intake-4432, intake-4433): extend test-kpf-rs1-state-hash with a j=0..7 accepted-length sweep at W=8 (DFlash2 n_max=7) on Qwen4-35B-A3B GDN including a planted off-by-one trim mutation (W-1-j vs W-j) that must fail, port verify_rows width-sweep memcmp with 256-cell kv_block_rows pad-block splitting into MI210 HIP determinism gates across W=1..8, and record per-host c_W headroom on :8070 and :8074.",
          "acceptance": "verify_rows width-sweep W=1..8 memcmp with 256-cell pad-block splitting passes 0 mismatches on MI210."
        }
      ]
    },
    "R02": {
      "required_outcome": "Prove GDN recurrent-state rollback invariants across all j=0..7 accepted lengths at W=8 with planted trim mutation catching off-by-one bugs, plus live :8070/:8074 c_W telemetry.",
      "review_status": "preserved",
      "review_basis": "Preserved in P1 box SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1 under speculative-decoding.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1",
          "task_text": "- [ ] **SPEC-NS-ROLLBACK-AND-PADBLOCK-DET-1** [non-inference] Port NeuralSplice rollback and determinism test patterns (intake-4432, intake-4433): extend test-kpf-rs1-state-hash with a j=0..7 accepted-length sweep at W=8 (DFlash2 n_max=7) on Qwen4-35B-A3B GDN including a planted off-by-one trim mutation (W-1-j vs W-j) that must fail, port verify_rows width-sweep memcmp with 256-cell kv_block_rows pad-block splitting into MI210 HIP determinism gates across W=1..8, and record per-host c_W headroom on :8070 and :8074.",
          "acceptance": "test-kpf-rs1-state-hash passes j=0..7 at W=8, planted W-1-j vs W-j mutant fails, and :8070/:8074 c_W headroom receipt is filed."
        }
      ]
    },
    "R03": {
      "required_outcome": "Avoid investing in incompatible cross-arch KV transfer, single-slot IPC, Apple ANE, or previously dropped UCB bandit while retaining disaggregated same-model state handoff monitor.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed via M1 monitor and explicit technical non-transfer declines grounded in :8070/:8074 architecture mismatch and prior CAFE-3 / UCB -6.4% DROP receipts.",
      "task_refs": []
    },
    "R04": {
      "required_outcome": "Benchmark unedited stock-weight AtomicChat RCO allocation (excluding uncensored weights) inside Glimmer Phase B without building custom kernels.",
      "review_status": "preserved",
      "review_basis": "Preserved in P1 box QUANT-GLIMMER15-RCO-ARM-1 under model-evaluation-queue.md, with GSQ rounding ablation monitored under M1.",
      "task_refs": [
        {
          "owner": "handoffs/active/model-evaluation-queue.md",
          "task_id": "QUANT-GLIMMER15-RCO-ARM-1",
          "task_text": "- [ ] **QUANT-GLIMMER15-RCO-ARM-1** [inference] Add unedited stock-weight AtomicChat/Muse-Glimmer-1.5-30B-GGUF (intake-4450; standard GGUF RCO allocation changing 204/418 matrices, no custom build needed; excluding uncensored intake-4435) as a bounded low-bit comparison arm inside MODEL-GLIMMER15-30B-V14-PORT-AND-EVAL-1 Phase B on experimental/v14-glimmer15-20261221@4ad48b4e1, preserving KLD <= 0.01 vs BF16, DFlash2 >= 110 tok/s, and coding/agentic parity gates.",
          "acceptance": "Phase-B receipt files KLD vs BF16, DFlash2 tok/s, and coding/agentic parity for stock intake-4450 vs official Q4_K with promote/NO_KEEP verdict."
        }
      ]
    },
    "R05": {
      "required_outcome": "Close the experimental v14 TQ1_0 + 1024-pt GPU FWHT + explicit-post port gap and empirically verify packed 6.16 GB GGUF vs BF16-expanded ternary KLD and eval provenance.",
      "review_status": "preserved",
      "review_basis": "Preserved in P1 box QUANT-LOYAL-TQ1-FWHT-PORT-1 under quantization-and-low-bit.md while keeping frozen v13.1@b50185a54 untouched.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-LOYAL-TQ1-FWHT-PORT-1",
          "task_text": "- [ ] **QUANT-LOYAL-TQ1-FWHT-PORT-1** [non-inference] Forward-port LoyalAI/loyal-6gb explicit-post signed Hadamard metadata/graph (intake-4447, llama-cpp-explicit-post.patch), missing 1024-pt GPU ggml_cuda_op_fwht dispatch arm, and experimental gfx90a TQ1_0 matvec/dequant BLAS path onto an isolated experimental v14 branch (keeping frozen v13.1@b50185a54 untouched), then run a packed 6.16 GB GGUF vs BF16-expanded ternary KLD and IFEval/IFBench/tau2 provenance screen.",
          "acceptance": "Experimental v14 build passes golden-logit parity on CPU/gfx90a and files packed-GGUF vs BF16-expanded KLD and IFEval/IFBench/tau2 provenance receipt."
        }
      ]
    },
    "R06": {
      "required_outcome": "Test compressive executable-skill world modeling (SWM-lite) beside SkillBank without breaking existing prose retrieval or spending Colab GPU-hours.",
      "review_status": "preserved",
      "review_basis": "Preserved in P2 box MEM-SWM-LITE-AND-RETRO-FLAG-1 under memory-program.md; software map deferred to M4 monitor until skills+facts show lift.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-SWM-LITE-AND-RETRO-FLAG-1",
          "task_text": "- [ ] **MEM-SWM-LITE-AND-RETRO-FLAG-1** [non-inference] Prototype SWM-lite beside SkillBank (intake-4438, intake-4451, intake-4454, intake-4457): add default-OFF executable skill_type (code + pre/post checks in REPL sandbox) to SKILL_TYPES, compressive byte-budgeted per-step consolidation with effective_from/superseded_by lineage in EvolutionMonitor, retroactive episodic impact flagging on supersession (2-observation confirmation), held-out counterfactual and copyable-vs-induced probes in memory_probes.py, a ServeLearnBench Method adapter (context/update per 12-episode block), and an offline AULC_10/AUC_E/AUC_KA/learn-vs-drop row analyzer.",
          "acceptance": "Targeted pytest and ruff pass for default-OFF executable skill_type, compressive byte-budgeted consolidation, and counterfactual memory probes."
        }
      ]
    },
    "R07": {
      "required_outcome": "Prevent stale-rule contamination after SkillBank deprecation and decompose memory lift into history-only vs feedback-only vs copyable-vs-induced slices.",
      "review_status": "preserved",
      "review_basis": "Preserved across P2 boxes MEM-SWM-LITE-AND-RETRO-FLAG-1 (retroactive flagging + probes) and EVAL-SERVELEARNBENCH-PILOT-1 (T4 smart-novice arm definitions).",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-SWM-LITE-AND-RETRO-FLAG-1",
          "task_text": "- [ ] **MEM-SWM-LITE-AND-RETRO-FLAG-1** [non-inference] Prototype SWM-lite beside SkillBank (intake-4438, intake-4451, intake-4454, intake-4457): add default-OFF executable skill_type (code + pre/post checks in REPL sandbox) to SKILL_TYPES, compressive byte-budgeted per-step consolidation with effective_from/superseded_by lineage in EvolutionMonitor, retroactive episodic impact flagging on supersession (2-observation confirmation), held-out counterfactual and copyable-vs-induced probes in memory_probes.py, a ServeLearnBench Method adapter (context/update per 12-episode block), and an offline AULC_10/AUC_E/AUC_KA/learn-vs-drop row analyzer.",
          "acceptance": "Unit tests verify retroactive episodic flagging on skill supersession with 2-observation confirmation and copyable-vs-induced probe splits."
        },
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-SERVELEARNBENCH-PILOT-1",
          "task_text": "- [ ] **EVAL-SERVELEARNBENCH-PILOT-1** [inference] Adopt Apache-2.0 Infini-AI-Lab/ServeLearnBench@57aa919 (intake-4454, intake-4457) via sys.path with mandatory fingerprint('banking_l1') preflight and run a bounded Banking L1 pilot (4 windows, 336 serving / 178 test: 84 Hidden + 94 Fully Specified, zero LLM judge) on :8070 Qwen4-35B-A3B (base_url=http://127.0.0.1:8070/v1, reasoning_effort=None, max_tokens<=8192, workers<=2) comparing Blind, Oracle, RAG, and SkillBank/SWM-lite Method arms, plus define T4-v1.1 EESD windowed and smart-novice (memory-off/history-only/feedback-only/full) arms.",
          "acceptance": "T4-v1.1 smart-novice 4-arm protocol (memory-off/history-only/feedback-only/full) is documented alongside ServeLearnBench pilot receipt."
        }
      ]
    },
    "R08": {
      "required_outcome": "Adopt EESD windowed frozen-test evaluation and policy-level learning-dynamics telemetry (AULC_10, AUC_E, AUC_KA, learn-vs-drop) while declining serving-trace RL/SFT.",
      "review_status": "preserved",
      "review_basis": "Preserved across P2 boxes MEM-SWM-LITE-AND-RETRO-FLAG-1 (offline analyzer) and EVAL-SERVELEARNBENCH-PILOT-1 (windowed EESD pilot).",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-SWM-LITE-AND-RETRO-FLAG-1",
          "task_text": "- [ ] **MEM-SWM-LITE-AND-RETRO-FLAG-1** [non-inference] Prototype SWM-lite beside SkillBank (intake-4438, intake-4451, intake-4454, intake-4457): add default-OFF executable skill_type (code + pre/post checks in REPL sandbox) to SKILL_TYPES, compressive byte-budgeted per-step consolidation with effective_from/superseded_by lineage in EvolutionMonitor, retroactive episodic impact flagging on supersession (2-observation confirmation), held-out counterfactual and copyable-vs-induced probes in memory_probes.py, a ServeLearnBench Method adapter (context/update per 12-episode block), and an offline AULC_10/AUC_E/AUC_KA/learn-vs-drop row analyzer.",
          "acceptance": "Offline analyzer reproduces website/data/figures.json curve shapes (AULC_10, AUC_E, AUC_KA, learn-vs-drop) and passes pytest."
        },
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-SERVELEARNBENCH-PILOT-1",
          "task_text": "- [ ] **EVAL-SERVELEARNBENCH-PILOT-1** [inference] Adopt Apache-2.0 Infini-AI-Lab/ServeLearnBench@57aa919 (intake-4454, intake-4457) via sys.path with mandatory fingerprint('banking_l1') preflight and run a bounded Banking L1 pilot (4 windows, 336 serving / 178 test: 84 Hidden + 94 Fully Specified, zero LLM judge) on :8070 Qwen4-35B-A3B (base_url=http://127.0.0.1:8070/v1, reasoning_effort=None, max_tokens<=8192, workers<=2) comparing Blind, Oracle, RAG, and SkillBank/SWM-lite Method arms, plus define T4-v1.1 EESD windowed and smart-novice (memory-off/history-only/feedback-only/full) arms.",
          "acceptance": "Banking L1 EESD pilot reports Hidden (84) and Fully Specified (94) slices separately per window."
        }
      ]
    },
    "R09": {
      "required_outcome": "Stand up Apache-2.0 ServeLearnBench Banking L1 on :8070 Qwen4-35B-A3B with Blind/Oracle/RAG/SkillBank arms and verified deterministic fingerprints.",
      "review_status": "preserved",
      "review_basis": "Preserved across P2 boxes MEM-SWM-LITE-AND-RETRO-FLAG-1 (Method adapter) and EVAL-SERVELEARNBENCH-PILOT-1 (local :8070 pilot).",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-SWM-LITE-AND-RETRO-FLAG-1",
          "task_text": "- [ ] **MEM-SWM-LITE-AND-RETRO-FLAG-1** [non-inference] Prototype SWM-lite beside SkillBank (intake-4438, intake-4451, intake-4454, intake-4457): add default-OFF executable skill_type (code + pre/post checks in REPL sandbox) to SKILL_TYPES, compressive byte-budgeted per-step consolidation with effective_from/superseded_by lineage in EvolutionMonitor, retroactive episodic impact flagging on supersession (2-observation confirmation), held-out counterfactual and copyable-vs-induced probes in memory_probes.py, a ServeLearnBench Method adapter (context/update per 12-episode block), and an offline AULC_10/AUC_E/AUC_KA/learn-vs-drop row analyzer.",
          "acceptance": "ServeLearnBench Method adapter obeys docs/methods.md isolation rules and passes unit tests with update wall-time < serving block."
        },
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVAL-SERVELEARNBENCH-PILOT-1",
          "task_text": "- [ ] **EVAL-SERVELEARNBENCH-PILOT-1** [inference] Adopt Apache-2.0 Infini-AI-Lab/ServeLearnBench@57aa919 (intake-4454, intake-4457) via sys.path with mandatory fingerprint('banking_l1') preflight and run a bounded Banking L1 pilot (4 windows, 336 serving / 178 test: 84 Hidden + 94 Fully Specified, zero LLM judge) on :8070 Qwen4-35B-A3B (base_url=http://127.0.0.1:8070/v1, reasoning_effort=None, max_tokens<=8192, workers<=2) comparing Blind, Oracle, RAG, and SkillBank/SWM-lite Method arms, plus define T4-v1.1 EESD windowed and smart-novice (memory-off/history-only/feedback-only/full) arms.",
          "acceptance": "fingerprint('banking_l1') matches pinned hash; Blind/Oracle/RAG/SkillBank receipt filed on :8070 with Oracle >= 90 Hidden and <= 5% infra error."
        }
      ]
    },
    "R10": {
      "required_outcome": "Close completion-claim fabrication, crash-resume side-effect replay, and stale approval reuse in epyc-orchestrator edit/harness loops.",
      "review_status": "preserved",
      "review_basis": "Preserved in P3 box HARNESS-NOCA-CONTAIN-AND-TXN-1 under harness-program.md; desktop stale-state refusal held under M3.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-NOCA-CONTAIN-AND-TXN-1",
          "task_text": "- [ ] **HARNESS-NOCA-CONTAIN-AND-TXN-1** [non-inference] Adopt NOCA, OpenShell, and jillclimb containment and transaction hardening in epyc-orchestrator behind default-OFF flags (intake-4436, intake-4437, intake-4442, intake-4448, intake-4449): evidence-cited completion gate in src/edit_transaction.py, intent-before-action in-flight checkpoint plus reconcile-not-replay (uncertain_call_id) in src/harness_loop/attempt_ledger.py, exact tool-argument digest binding in preexec_gate, endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and D-RI-CONTAIN spent-budget ledger plus versioned checkpoint schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain) and parent-funded refill grants.",
          "acceptance": "Targeted pytest verifies evidence-cited completion gate, uncertain_call_id reconcile-not-replay, and preexec_gate argument-digest invalidation."
        }
      ]
    },
    "R11": {
      "required_outcome": "Harden parent-owned credential scoping, policy-delta review, and child FD isolation while avoiding NOCA :8090 port collision.",
      "review_status": "preserved",
      "review_basis": "Preserved in P3 box HARNESS-NOCA-CONTAIN-AND-TXN-1 under harness-program.md; managed NOCA deployment declined due to :8090 collision.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-NOCA-CONTAIN-AND-TXN-1",
          "task_text": "- [ ] **HARNESS-NOCA-CONTAIN-AND-TXN-1** [non-inference] Adopt NOCA, OpenShell, and jillclimb containment and transaction hardening in epyc-orchestrator behind default-OFF flags (intake-4436, intake-4437, intake-4442, intake-4448, intake-4449): evidence-cited completion gate in src/edit_transaction.py, intent-before-action in-flight checkpoint plus reconcile-not-replay (uncertain_call_id) in src/harness_loop/attempt_ledger.py, exact tool-argument digest binding in preexec_gate, endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and D-RI-CONTAIN spent-budget ledger plus versioned checkpoint schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain) and parent-funded refill grants.",
          "acceptance": "Unit/fault fixtures pass for endpoint-scoped placeholders with revocation generation, policy-delta reachability check, and inherited non-stdio FD CLOEXEC closure."
        }
      ]
    },
    "R12": {
      "required_outcome": "Prevent checkpoint-resume budget resets and fragile snapshot drift in D-RI-CONTAIN.",
      "review_status": "preserved",
      "review_basis": "Preserved in P3 box HARNESS-NOCA-CONTAIN-AND-TXN-1 under harness-program.md; in-process JS code-mode lane monitored in M3.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-NOCA-CONTAIN-AND-TXN-1",
          "task_text": "- [ ] **HARNESS-NOCA-CONTAIN-AND-TXN-1** [non-inference] Adopt NOCA, OpenShell, and jillclimb containment and transaction hardening in epyc-orchestrator behind default-OFF flags (intake-4436, intake-4437, intake-4442, intake-4448, intake-4449): evidence-cited completion gate in src/edit_transaction.py, intent-before-action in-flight checkpoint plus reconcile-not-replay (uncertain_call_id) in src/harness_loop/attempt_ledger.py, exact tool-argument digest binding in preexec_gate, endpoint-scoped credential placeholders with revocation-generation check, policy-delta reachability review, inherited non-stdio FD CLOEXEC regression test, and D-RI-CONTAIN spent-budget ledger plus versioned checkpoint schema (SNAPSHOT_VERSION/OLDEST_SNAPSHOT_VERSION linear upgrade chain) and parent-funded refill grants.",
          "acceptance": "Fault fixture verifies spent-budget continuity across checkpoint resume, OLDEST_SNAPSHOT_VERSION linear upgrade chain, and parent-funded refill grants."
        }
      ]
    },
    "R13": {
      "required_outcome": "Close the verified live bug where check_training_row_admission admits NOASSERTION and LicenseRef-MITNC-1.0 rows.",
      "review_status": "preserved",
      "review_basis": "Preserved in P3 box HARNESS-LICENSE-ADMISSION-FIX-1 under harness-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-LICENSE-ADMISSION-FIX-1",
          "task_text": "- [ ] **HARNESS-LICENSE-ADMISSION-FIX-1** [non-inference] Fix live license-admission gap in epyc-orchestrator src/autopilot_core/data_admission_guard.py (intake-4443, mitnc-radar): fail-closed reject NOASSERTION, NONE, and unapproved custom LicenseRef-* strings (including LicenseRef-MITNC-1.0) in check_training_row_admission, require artifact-bound release-scoped license evidence with exact-release vs upstream-HEAD evidenceScope separation, and add conflict/regression unit tests preserving HARNESS-ULTRATERM-QUARANTINE-1.",
          "acceptance": "Unit tests verify NOASSERTION, NONE, and unapproved LicenseRef-* fail closed, exact-release vs HEAD drift triggers review, and UltraTerminal quarantine stays intact."
        }
      ]
    },
    "R14": {
      "required_outcome": "Close unlocated T4 release manifest provenance, add dual strict-binary/checkpoint-partial reporting + exposure attribution + 8 offline side-effect probes, and reconcile OSWorld 2.0 vs 2.1.",
      "review_status": "preserved",
      "review_basis": "Preserved in P4 box EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 and K1 metric reconciliation; full 108-task local rollout declined.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1",
          "task_text": "- [ ] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations.",
          "acceptance": "Immutable T4 release manifest committed, dual binary/partial scorer + exposure tags + 8 offline side-effect probes pass pytest."
        }
      ]
    },
    "R15": {
      "required_outcome": "Verify cross-app tool mutations against positive+negative anti-shotgun WorldState invariants and isolate tool-discovery vs policy-reasoning failures without altering sealed T4-v1.1.",
      "review_status": "preserved",
      "review_basis": "Preserved in P4 box EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 under benchmark-suites.md and K1 public/private scope record.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1",
          "task_text": "- [ ] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations.",
          "acceptance": "Separate AutomationBench@e1d85be driver passes repeated gold/no-op/shotgun/unrelated-damage controls with contract hashes and zero T4-v1.1 edits."
        }
      ]
    },
    "R16": {
      "required_outcome": "Ensure offline acceptance verifiers actually kill behaviorally broken code and validate per-turn stateful invariants independently of model prose.",
      "review_status": "preserved",
      "review_basis": "Preserved in P4 box EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 under benchmark-suites.md and K1 caveats record.",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1",
          "task_text": "- [ ] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations.",
          "acceptance": "Baseline-controlled typed mutant non-vacuity gate (distinguishing assertion kill vs infra-error invalid) and per-turn stateful invariant receipts pass pytest on tu_mh1_shared_acceptance.py."
        }
      ]
    },
    "R17": {
      "required_outcome": "Guard reasoning-compression evaluations against producing illegible CoTs while keeping retired Inkling-2-Mini serving closed.",
      "review_status": "preserved",
      "review_basis": "Preserved in P4 box EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 (CoT legibility probe), M4 (looping gate monitor), and K1 (serving retirement record).",
      "task_refs": [
        {
          "owner": "handoffs/active/benchmark-suites.md",
          "task_id": "EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1",
          "task_text": "- [ ] **EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1** [non-inference] Land four zero-inference verifier-soundness gates in epyc-orchestrator (intake-4439, intake-4445, intake-4452, intake-4453, intake-4455, intake-4456): (a) OSWorld 2.0 dual strict-binary plus order-free checkpoint-partial scoring, Handled/Blocked/Untested exposure attribution, immutable T4 release manifest, and 8 offline post-run side-effect probes; (b) separate public-only AutomationBench@e1d85be WorldState smoke driver with positive+negative anti-shotgun invariants, per-attempt isolation, contract hashes, and raw-vs-wrapper tool-discovery ablation (keeping T4-v1.1 sealed); (c) Anti-Rattle/NERFAudit baseline-controlled typed mutant non-vacuity gate plus per-turn independent stateful invariant receipts on tu_mh1_shared_acceptance.py::verify_attempt; and (d) Inkling-2-Mini offline CoT legibility probe for context-and-token-economy reasoning-compression evaluations.",
          "acceptance": "Offline CoT legibility probe (words/sentence, dictionary fraction, hedge markers) passes pytest on synthetic clean vs degraded traces."
        }
      ]
    },
    "R18": {
      "required_outcome": "Standardize fail-closed teacher top-K logprob Parquet sidecars and block commercial/subscription CLI ToS violations before running Morphik-style Colab SFT.",
      "review_status": "preserved",
      "review_basis": "Preserved in P5 box COLAB-MOONSHINER-SIDECAR-AND-TOS-1 under colab-training-program.md at 0 G4-h.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-MOONSHINER-SIDECAR-AND-TOS-1",
          "task_text": "- [ ] **COLAB-MOONSHINER-SIDECAR-AND-TOS-1** [non-inference] Adopt Moonshiner fail-closed top-K teacher logprob Parquet sidecar contract (intake-4440: int32 token IDs, explicit assistant_generated segment, top_k_requested, fail-closed on short K, zero renormalization, judge.bypassed/unjudged-distillation-v1 labels) into epyc-inference-research/scripts/colab_prep/ at 0 G4-h to gate Morphik-style Colab SFT (1-3 G4-h) and DF2/CDOPD packaging, and enforce DISTILL-TEACHER-TOS-GATE-1 blocking Codex/Claude-Code/commercial-API subscription traces as distillation teachers (permitting self-hosted open-weight teachers only unless explicit operator ToS clearance is attached).",
          "acceptance": "Sidecar schema validator and DISTILL-TEACHER-TOS-GATE-1 pass pytest + validate_colab_package.py at 0 G4-h, rejecting short-K/renormalized sidecars and commercial CLI teachers."
        }
      ]
    },
    "R19": {
      "required_outcome": "Prevent unverified FerroTorch speedup claims and unsafe queue code from entering kernel tracks while keeping legitimate mutable-HIP-graph and LDS-epilogue ideas on monitor.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed via dive-overturned verdict on intake-4444 and M2 monitor record in autokernel-akx-program.md.",
      "task_refs": []
    },
    "R20": {
      "required_outcome": "Cleanly archive non-applicable/superseded items (Voyager partner-only, NeuralSplice launch post, uncensored AtomicChat, Zip-NeRF 3D NeRF) with zero wasted work boxes.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed via K2 reference record and explicit technical non-transfer declines.",
      "task_refs": []
    },
    "R21": {
      "required_outcome": "Establish a rigorous apples-to-apples 5-arm escalation/delegation evaluator and strict Arm 1 prefix-cache + structured dead-end text control across :8070, :8083, and :8074 while fixing live orchestrator prompt-wiring bugs.",
      "review_status": "preserved",
      "review_basis": "Preserved in P6 box ESC-UNIFIED-CONTROL-EVAL-1 under context-and-token-economy.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "ESC-UNIFIED-CONTROL-EVAL-1",
          "task_text": "- [ ] **ESC-UNIFIED-CONTROL-EVAL-1** [non-inference] Build the unified 5-arm fleet escalation/delegation benchmark harness and strict Arm 1 control across :8070 Qwen4-35B-A3B, :8083 Q38FN, and :8074 DS41F-1214 (steering#13, Path 4): versioned pinned-snapshot replay across R1 (:8070->:8083), R2 (:8083->:8074), and R3 (:8074->:8070) with fresh budgets B={128,384,2048} (<=5% censoring), separate COLD/WARM cache reporting, Holm alpha=0.05 single go-forward gate (<=2 pp noninferiority + >=10% end-to-end LB savings vs Arm 1); default-OFF deterministic structured packet (50-100 tok target / 150 cap / 30 floor Already-Considered Dead-End Tracks + exact symbol/error pointers + verbatim edit-site evidence <=1024 tok with charged top-up + stable leading prefix); fix verified wiring bugs in chat_delegation_reports.py:152 compact formatter, graph/compaction.py TaskState.context, additive _maybe_dcp_seed_context, and ProactiveDelegator prepended reminders; chain explicitly to LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 for :8074 cache recovery (0 G4-h).",
          "acceptance": "Offline 5-arm evaluator, deterministic 50-150 tok dead-end brief + verbatim edit-site packet, orchestrator wiring fixes, and LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 dependency gate pass pytest/ruff at 0 G4-h."
        }
      ]
    },
    "R22": {
      "required_outcome": "Test whether QSA-guided verbatim context slicing adds recall lift over BM25/EG2/recency/DCP-6 at 10-30% keep ratios before building any live HIP score-export seam.",
      "review_status": "preserved",
      "review_basis": "Preserved in P6 box ESC-QSA-VERBATIM-SLICE-SCREEN-1 under context-and-token-economy.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "ESC-QSA-VERBATIM-SLICE-SCREEN-1",
          "task_text": "- [ ] **ESC-QSA-VERBATIM-SLICE-SCREEN-1** [non-inference] Run Path 2 Stage A zero-GPU offline screen of QSA-guided verbatim context slicing supplementing Arm 1 mandatory edit sites and pinned dead-end briefs (steering#13): recover CAP-A capture provenance in qsa_wave6_captures/ against photon_v3_longctx_docs.json (parity <=1e-3, strict causal 4b+3<=t), evaluate 4-tok native blocks and 64-tok grouped spans on 60 dev + 120 held-out multi-turn evidence tasks at 10%/20%/30% keep ratios against pure QSA, BM25, EG2, recency, DCP-6, and oracle (GO: >=95% token recall, >=90% all-required-span recall, >=+5 pp LB95>0 over best non-oracle baseline at 20% keep), gating Stage B experimental :8070/:8083 QSA score-export seam (41-49 KB / 3.4-9.9 KB grouped, preserving HIP graph and qsa-indexer-fuse-plan.h fusion within <=10 ms and <=5% p95) and 12-pair live :8070->:8074 pilot (0 G4-h).",
          "acceptance": "Stage A offline receipt files CAP-A parity <=1e-3 and 60/120 multi-turn replay recall vs BM25/EG2/recency/DCP-6/oracle with explicit GO/DROP verdict (>=95% token recall, >=90% all-span recall, >=+5 pp LB95>0 at 20% keep)."
        }
      ]
    },
    "R23": {
      "required_outcome": "Test whether reading the existing ~1 us DFlash2 residual tap for pre-gen escalation and mid-turn dead-end probing (and TransLatent cross-model rotation) beats KnowLine-4B, EG2, and generation_monitor.",
      "review_status": "preserved",
      "review_basis": "Preserved in P6 box ROUTE-ACT-PROBE-DEADEND-SCREEN-1 under routing-program.md.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ROUTE-ACT-PROBE-DEADEND-SCREEN-1",
          "task_text": "- [ ] **ROUTE-ACT-PROBE-DEADEND-SCREEN-1** [non-inference] Run Path 3 composable pre-gen and mid-turn activation escalation/dead-end probe offline screen unblocked by TD-35 (steering#13, intake-3950 TransLatent): design launch-only LLAMA_SERVER_PROBE_LAYERS (~1 us read of the existing 8 KB DFlash2 llama_get_embeddings_layer_inp residual tap on :8070/:8083 at server-context.cpp:7505-7521 with zero per-request toggling, zero cb_eval, zero HIP-graph/DFlash2 overhead; :8074 via deepseek41.cpp:1756) and benchmark linear/ridge probes offline on pre-gen escalation (GO: >=+0.02 AUROC stacked with :8198 KnowLine-4B AND >=+0.03 over :8090 EG2 text), mid-turn per-tool-output dead-end detection (GO: >=+0.05 AUROC over generation_monitor entropy, >=30% caught by turn 2, <=5% false aborts, >=2 turns saved), and TransLatent cross-model rotated probe portability (GO: >=+0.02 over EG2 text), with shuffled controls (0 G4-h).",
          "acceptance": "Offline probe receipt files pre-gen stacking AUROC vs KnowLine-4B/EG2, mid-turn dead-end AUROC & turns saved vs generation_monitor, TransLatent portability vs EG2, and shuffled controls with explicit GO/DROP verdict."
        }
      ]
    },
    "R24": {
      "required_outcome": "Falsify or validate hybrid host-side Procrustes rotation + 1D additive cvec steering + ultra-short plain text against shuffled-vector and 30-100-tok dead-end bullet controls before writing production llama.cpp C++.",
      "review_status": "preserved",
      "review_basis": "Preserved in P6 box COLAB-LATENT-ROTATION-STEER-SCREEN-1 under colab-training-program.md (soft-prefix llama_batch.embd explicitly dropped).",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-LATENT-ROTATION-STEER-SCREEN-1",
          "task_text": "- [ ] **COLAB-LATENT-ROTATION-STEER-SCREEN-1** [non-inference] Run Path 1 falsifiable two-phase gate for hybrid host-side Procrustes rotation to 1D additive cvec steering plus ultra-short plain text (steering#13, intake-3534 Plato's Key, intake-3891, intake-3950; soft-prefix llama_batch.embd explicitly DROPPED due to :8074 llama-dsv41-engram.cpp:832 assert and intake-3891 20% frozen-reader floor): Phase 0A Colab G4 same-model Qwen4 ceiling (<=1.5 G4-h hard cap from ~169 G4-h remaining, pending explicit operator budget sign-off) on 120 verified dead-end code/math tasks across 8 arms including shuffled-vector (controlling Dec 20 +5.5 pp generic shift) and 30-100-tok plain-text dead-end bullet controls (GO: L1 cuts dead-end repeats >=15 pp vs T0, beats shuffled >=10 pp, matches T1 bullets with >=10% fewer receiver tokens or pass@1 CI>0); ONLY on Phase 0A GO run Phase 0B offline CPU llama_set_adapter_cvec cross-model transfer (Qwen4->Q38FN->DS41F with 1-line scratch qwen4exp.cpp build_cvec fix since L531 currently omits it; GO: transfer ratio >=0.5) before any production per-request cvec C++ work.",
          "acceptance": "Phase 0A Colab G4 (<=1.5 G4-h) 8-arm receipt on 120 dead-end tasks files pass@1, dead-end repeat rate, and token savings vs shuffled and T1 bullet controls with explicit GO/DROP gate to Phase 0B CPU cross-model screen."
        }
      ]
    }
  },
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Harden MI210/Zen 5 speculative-decoding determinism & GDN rollback correctness and screen low-bit RCO and rotated ternary TQ1_0 quantization on experimental v14.",
      "implementation_ref": "epyc-inference-research determinism tests; llama.cpp experimental/v14-glimmer15-20261221@4ad48b4e1; ggml/src/ggml-cuda/fwht.cu @ b50185a",
      "gap": "KPF-RS-1 lacks a W=8 j=0..7 sweep + trim-mutation check; HIP determinism lacks 256-cell FA pad-block splitting; Glimmer Phase B lacks stock RCO arm; fork lacks 1024-pt GPU FWHT, HIP TQ1_0 matvec, and explicit-post graph.",
      "operational_change": "Add 3 bounded boxes across speculative-decoding.md, model-evaluation-queue.md, and quantization-and-low-bit.md while keeping frozen v13.1@b50185a54 untouched.",
      "benefit_direction": "Prevents silent GDN rollback/FA-boundary drift on :8070 and clarifies low-bit RCO and 6.16 GB ternary Pareto frontiers with honest packed-runtime KLD.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Host C++ rollback/determinism tests and v14 TQ1_0 port run offline on idle Node 1 cores; MI210/Zen 5 KLD and Glimmer Phase-B inference legs run inside scheduled S1/S2 slots.",
      "closure_basis": "All 3 boxes file passing unit/determinism/provenance receipts with explicit promote or NO_KEEP verdicts."
    },
    "P2": {
      "project_objective": "Upgrade SkillBank from expansive prose notes to compressive executable world modeling (SWM-lite) and adopt Apache-2.0 ServeLearnBench as a deterministic continual-learning testbed.",
      "implementation_ref": "epyc-orchestrator@02127f1 orchestration/repl_memory/{skill_bank.py,skill_evolution.py,distillation/memory_probes.py}; Infini-AI-Lab/ServeLearnBench@57aa919",
      "gap": "SkillBank lacks an executable skill type with pre/post checks, byte-budgeted compressive consolidation, retroactive deprecation flagging, and a zero-judge OpenAI-compatible continual-learning benchmark.",
      "operational_change": "Ship MEM-SWM-LITE-AND-RETRO-FLAG-1 behind default-OFF flags (non-inference) and run bounded Banking L1 pilot on :8070 via EVAL-SERVELEARNBENCH-PILOT-1.",
      "benefit_direction": "Improves long-horizon task transfer while shrinking per-task learning cost and giving quantitative Hidden vs Fully Specified learning-dynamics curves.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Non-inference SWM-lite, Method adapter, and offline analyzer land first; :8070 Banking L1 pilot runs with workers<=2, reasoning_effort=None, and mandatory fingerprint('banking_l1') preflight.",
      "closure_basis": "Targeted pytest + ruff green for MEM-SWM-LITE-AND-RETRO-FLAG-1; Banking L1 Blind/Oracle/RAG/SkillBank receipt filed (Oracle >= 90 Hidden, <= 5% infra error)."
    },
    "P3": {
      "project_objective": "Close live containment, transaction-recovery, checkpoint-budget, and license-admission vulnerabilities in epyc-orchestrator.",
      "implementation_ref": "epyc-orchestrator@02127f1 src/{edit_transaction.py,harness_loop/attempt_ledger.py,security/tool_output_envelope.py,repl_environment/{child_lane.py,broker_v6.py},autopilot_core/data_admission_guard.py}",
      "gap": "edit_transaction lacks evidence citations; attempt_ledger lacks uncertain_call_id reconcile-not-replay; preexec_gate lacks arg-digest binding; D-RI-CONTAIN lacks budget-in-checkpoint and FD CLOEXEC regression; live data_admission_guard admits NOASSERTION and LicenseRef-MITNC-1.0.",
      "operational_change": "Land HARNESS-NOCA-CONTAIN-AND-TXN-1 (default-OFF flags + fault fixtures) and immediate live bug fix HARNESS-LICENSE-ADMISSION-FIX-1 in harness-program.md.",
      "benefit_direction": "Prevents silent data-license contamination, crash-resumed duplicate side effects, approval-reuse bypasses, and checkpoint budget resets with zero inference cost.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "100% non-inference Python edits + targeted pytest/ruff on idle Node 1 cores; zero live server restarts required.",
      "closure_basis": "All unit and fault fixtures pass with ruff clean and zero regressions on existing harness/quarantine suites."
    },
    "P4": {
      "project_objective": "Harden evaluation verifiers against vacuous test passes, shotgun mutations, unpinned T4 manifests, hidden side effects, and illegible CoT compression.",
      "implementation_ref": "epyc-orchestrator@02127f1 scripts/benchmark/tu_mh1_shared_acceptance.py & src/autopilot_core/tier_specs.py; AutomationBench@e1d85be; NERFAudit@de96336",
      "gap": "T4 60-task manifest is unlocated; acceptance verifiers lack typed mutant non-vacuity and anti-shotgun WorldState checks; reasoning-compression lacks an offline CoT legibility guard.",
      "operational_change": "Consolidate all four zero-inference verifier gates into EVAL-OSW2-AUTOBENCH-MUTANT-GATES-1 under benchmark-suites.md (keeping T4-v1.1 sealed).",
      "benefit_direction": "Prevents false-green evaluator passes, unattributed shortcut successes, and degraded CoTs before any live inference spend.",
      "owner": "handoffs/active/benchmark-suites.md",
      "execution_conditions": "100% non-inference offline scripts and pytest fixtures on idle Node 1 cores; zero edits to sealed T4-v1.1 thresholds.",
      "closure_basis": "Immutable T4 manifest committed and all 4 verifier-soundness test suites pass with ruff clean."
    },
    "P5": {
      "project_objective": "Standardize fail-closed teacher top-K logprob Parquet sidecars and block commercial/subscription CLI ToS violations ahead of Morphik-style Colab SFT.",
      "implementation_ref": "epyc-inference-research/scripts/colab_prep/; moonshiner@9443e3e5 src/{logprobs_sidecar.py,screen_traces.py,export_hf_card.py}",
      "gap": "colab_prep lacks a strict non-renormalized int32 top-K logprob Parquet sidecar schema and an automated teacher-provenance ToS gate preventing commercial subscription CLI traces from entering Qwen4 LoRA corpora.",
      "operational_change": "Land COLAB-MOONSHINER-SIDECAR-AND-TOS-1 at 0 G4-h in colab-training-program.md before spending any of the pre-approved 1-3 G4-h Morphik-style SFT envelope.",
      "benefit_direction": "Preserves exact off-head KL mass for distillation and eliminates commercial ToS / CC BY 4.0 contamination risks at zero GPU cost.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "100% non-inference Python/pytest packaging under scripts/colab_prep/; 0.0 G4-h Colab spend authorized in this wave.",
      "closure_basis": "Sidecar validator, DISTILL-TEACHER-TOS-GATE-1, pytest, ruff, and validate_colab_package.py all pass at 0 G4-h."
    },
    "P6": {
      "project_objective": "Implement and head-to-head test all four fleet-wide escalation/delegation acceleration paths (strict prefix-cache + dead-end text control, QSA verbatim slicing, composable pre-gen/mid-turn activation probes, and hybrid host-side Procrustes cvec steering + ultra-short plain text) before committing to a single production path.",
      "implementation_ref": "epyc-orchestrator@7196be0 src/api/routes/{chat_delegation.py,chat_delegation_reports.py,v1_escalation.py}, src/proactive_delegation/delegator.py, src/graph/compaction.py; llama.cpp@b50185a54 src/llama-ext.h:211, common/speculative.cpp:976, tools/server/server-context.cpp:7505-7521, qwen4exp.cpp:531, deepseek41.cpp:1756,1839; kv-cache-program.md LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1",
      "gap": "DS41F decode (306.8 s) dominates prefill (22.7 s) by 13.5x on real escalations while :8074 pays 100% cold prefill (Wave BP cache_prompt=false), live orchestrator prompt builders drop DCP/compacted context and prepend cache-busting reminders, qwen4exp.cpp omits build_cvec, and no unified 5-arm benchmark exists to separate genuine dead-end transfer from generic mode shift.",
      "operational_change": "Add 4 gated experimental boxes (ESC-UNIFIED-CONTROL-EVAL-1, ESC-QSA-VERBATIM-SLICE-SCREEN-1, ROUTE-ACT-PROBE-DEADEND-SCREEN-1, COLAB-LATENT-ROTATION-STEER-SCREEN-1) running 0 G4-h offline screens plus a single <=1.5 G4-h Colab Phase 0A falsification gate for Path 1, explicitly dropping soft-prefix llama_batch.embd.",
      "benefit_direction": "Prevents premature C++ lock-in by letting all 4 paths compete on one frozen fleet benchmark across :8070/:8083/:8074, targeting both cold prefill and the 11.7x more expensive wasted decode/dead-end reasoning.",
      "owner": "handoffs/active/context-and-token-economy.md",
      "execution_conditions": "Boxes 1-3 execute 100% offline on idle Node 1 cores (0 G4-h, 0 live inference); Box 4 Phase 0A consumes <=1.5 G4-h on Colab G4 only upon explicit operator budget sign-off; live fleet pilot runs only after offline gates and LLAMA-DSV4-CACHE-CLEAR-COMPRESSED-1 clear.",
      "closure_basis": "All 4 pre-registered GO/DROP gate receipts filed and a single evidence-backed go-forward path selected under Holm alpha=0.05 (<=2 pp noninferiority + >=10% end-to-end LB latency savings vs Arm 1)."
    },
    "M1": {
      "project_objective": "Track conditional kernel/quant monitors (NeuralSplice same-model MI210-to-Zen5 state handoff & Lean specs; AtomicChat paired RCO-vs-GSQ rounding ablation).",
      "implementation_ref": "xkv-bridge/xkv/admit.py @ 96afac7; quantization-and-low-bit.md GSQ-RCO-SLQ-27B-SMOKE",
      "gap": "Disaggregated prefill-to-decode handoff has no active same-model split route yet; GSQ rounding optimizer code/seed is unavailable for paired ablation.",
      "operational_change": "Record durable prose monitor entries with concrete reopen triggers and zero new checkboxes.",
      "benefit_direction": "Preserves verified architectural options without adding speculative backlog noise.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Trigger only when a same-model MI210-prefill/Zen5-decode consumer is scheduled or GSQ optimizer code is released.",
      "closure_basis": "Durable monitor prose recorded in Stage 4."
    },
    "M2": {
      "project_objective": "Monitor FerroTorch mutable HIP graph node-param updates and wave64 bounded-LDS fused epilogues while recording overturned speedup and queue-safety findings.",
      "implementation_ref": "FerroTorch@3e59d7f csrc/ferro_cuda_driver.cpp & kernels/sm120_mma_pack/ferro_sm120_mma_fused.cu",
      "gap": "Pinned 3e59d7f lacks paired latency receipts for 82.87x/102.06x or 6.20 us, its persistent queue lacks backpressure/contiguous completion, and license is NAO-COPYLEFT-1.3.",
      "operational_change": "Record overturned status and clean-room monitor triggers in autokernel-akx-program.md with zero checkboxes.",
      "benefit_direction": "Protects kernel tracks from unsubstantiated vendor claims while retaining genuine HIP graph-update ideas for future dynamic-shape profiling.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Trigger only when a paired HIP dynamic-shape launch-overhead profile shows launch bottlenecks on gfx90a.",
      "closure_basis": "Durable monitor and dive-overturned governance prose recorded in Stage 4."
    },
    "M3": {
      "project_objective": "Monitor conditional harness/sandbox patterns (NOCA desktop stale-state refusal, OSWorld 2.0 ASK_USER/web-app isolation, jillclimb Rust JS lane, Anti-Rattle counter-rules, upstream scanner PRs).",
      "implementation_ref": "NOCA@72b4370; jillclimb@0ebfe1c; anti-rattle@a1c02fd; mitnc-radar@a47fbf3; speech-and-multimodal.md SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1",
      "gap": "Desktop agent lane is still dry-run only; no active JS code-mode requirement exists; ScanCode #5673 and license-checker #172 are still open upstream.",
      "operational_change": "Record durable monitor triggers in harness-program.md with zero checkboxes.",
      "benefit_direction": "Ensures desktop-action and scanner upgrades inherit verified safeguards when their prerequisites activate.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Trigger when SPEECH-MACOS-DESKTOP-AGENT-DRYRUN-1 graduates to actions, a JS code-mode lane opens, or upstream scanner PRs merge.",
      "closure_basis": "Durable monitor prose recorded in Stage 4."
    },
    "M4": {
      "project_objective": "Monitor conditional continual-learning and architecture patterns (SWM environment map, ServeLearnBench exploration pressure & upstream harness code, Inkling middle-block looping gate, open-weight Moonshiner step-down judge loop).",
      "implementation_ref": "neocognition.io SWM; ServeLearnBench@57aa919; thinkingmachines.ai Inkling 2 Mini; moonshiner@9443e3e5",
      "gap": "SWM-lite skills+facts lift must be measured before adding environment maps; ServeLearnBench exploration evidence is correlational; Mem0/SkillOpt/CH/Prime code is not yet in the repo.",
      "operational_change": "Record durable monitor triggers in memory-program.md with zero checkboxes.",
      "benefit_direction": "Sequences continual-learning complexity behind empirical lift from P2.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "Trigger after P2 Banking L1 / SWM-lite A/B receipts land or upstream ServeLearnBench method adapters publish.",
      "closure_basis": "Durable monitor prose recorded in Stage 4."
    },
    "K1": {
      "project_objective": "Preserve benchmark-release and methodological provenance across OSWorld 2.0 vs 2.1, AutomationBench public-30 vs private leaderboard, NERFAudit observational caveats, and Inkling-2-Mini serving retirement.",
      "implementation_ref": "arXiv:2606.29537v2 (4452); AutomationBench@e1d85be (4456); NERFAudit@de96336 (4455); Inkling-2-Mini (4439)",
      "gap": "Cross-source citations conflated OSWorld 2.0 (v2026.06.24, Opus 4.8 20.6%) with later OSWorld 2.1 (NOCA Opus 5.5 44.4%), and AutomationBench public-30 tasks are distributionally easier than private leaderboard tasks.",
      "operational_change": "Record durable knowledge-only reconciliation notes in eval-tower-program.md and KB entry notes with zero checkboxes.",
      "benefit_direction": "Prevents apples-to-oranges benchmark comparisons and uncalibrated observational citations across future evals.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Applied during Stage 4 index and handoff prose update.",
      "closure_basis": "Reconciliation notes recorded in eval-tower-program.md and intake_index.yaml."
    },
    "K2": {
      "project_objective": "Archive clean closures for Voyager (partner-only; external oracle already covered by AKX), superseded NeuralSplice launch post (4434), superseded uncensored AtomicChat (4435), and out-of-scope Zip-NeRF (4446).",
      "implementation_ref": "autokernel-akx-program.md AKX-EVALRATE-LINEAGE-1 / MMASIM-CDNA2-MI210-EQUIV-1; intake-4434/4435/4441/4446",
      "gap": "No stack implementation gap remains after cross-checking against existing AKX keep gates and canonical stock/deep-dive companions.",
      "operational_change": "Record knowledge-only / declined KB dispositions and reference note in autokernel-akx-program.md with zero checkboxes.",
      "benefit_direction": "Maintains clean KB deduplication and prevents re-triaging partner-only or out-of-scope links.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Applied during Stage 4 KB and prose update.",
      "closure_basis": "Dispositions and reference note recorded in Stage 4."
    }
  }
}
```
