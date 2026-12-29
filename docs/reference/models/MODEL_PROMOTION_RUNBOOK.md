# Stack Maintenance & Model-Promotion Runbook

**Status:** Canonical Living Policy | **Last Verified:** 2026-12-29 | **Owner:** model-promotion owner (per event; see §4)

**Baseline snapshots** (local Git refs and process metadata, 2026-12-29):

| Repo | Ref | SHA |
|---|---|---|
| epyc-root | `HEAD` (= `origin/main`) | `7c94658a374078bd179a985206798815abbe55b2` |
| epyc-orchestrator-v14 (EO), live `:8000` checkout `/mnt/raid0/llm/tmp/autopilot-e23-runtime` (synced w/ `/mnt/raid0/llm/deploy/epyc-orchestrator-v14`) | `HEAD` | `3b3bb0b9361651dce91985e9abcca79fea35cc87` |
| epyc-orchestrator-v14 (EO), upstream | `origin/main` | `5c628d17cf18ab0fac7a57430bbf9c2c5ecf2390` |
| epyc-inference-research (EIR) | `origin/main` (local HEAD `ed80dce67` is stale) | `c973d4f251d6290bf8ecbf94fa7274c55b27e947` |
| llama.cpp-experimental v14.1 | `experimental/v14.1-rc2` tip | `3c53936fc3271a5a8c2bba4d548da6792a18b2d7` |
| llama.cpp-experimental v14.2.1 | feature branch `experimental/v14.2.1-kvc-gatesight-hipgraph-safe` tip (NOT a tagged release) | `afb3717a1003bd5fcb2a95a78b09ff38c1703ab2` |

> **Deploy-lag warning (2026-12-29):** EO `f197328cd` (worker_fast chat-completions fix) and `45c04e442` (DeterministicToolRegistry) are on EO `origin/main` but are **not ancestors of the deployed checkout HEAD `3b3bb0b93`**. Deployed code still permits raw `/completion` for `:8102`. Verify effective routing after reload (§1.4).

Evidence notation: **EO@sha** = epyc-orchestrator-v14 commit, **EIR@sha** = epyc-inference-research commit, **H/** = `handoffs/active/` in this repo. `C/file` = EIR `data/c26-campaign-20261130/file`, `D/file` = EIR `data/2026-12-29/file`. Line numbers are hints; match on IDs. Items marked **OPEN GAP** are known, unresolved action items, not facts about a working state.

Related: [master handoff index](../../../handoffs/active/master-handoff-index.md) · [kernel manifests](../kernel-manifests/README.md) · [MEASUREMENT.md](../../../MEASUREMENT.md) · [reference index](../README.md)

---

## Section 0 — 1-Page Executive Gate Table

### (A) Mandatory Day-0 promotion gates (all roles; details §1)

| # | Gate | Pass condition | Tool / anchor |
|---|---|---|---|
| A1 | Pinned download | Ref resolved to 40-hex SHA, LFS sha256 logged, registry drift check passes (exit 2 = refuse) | `scripts/utils/safe_download.py`, `scripts/utils/model_pin_guard.py` (SEC-ART-1/7) |
| A2 | GGUF/template security scan | Scan CLEAN with `--require-base`. Template-only compare requires IDENTICAL and cannot replace a GGUF scan | `scripts/utils/gguf_security_gate.py scan` |
| A3 | Registry pin strictness | `artifact_integrity.pins_strict=true`, `template_pins_strict=true`, `served_template_sha256` pinned and matched for chat roles | EO@bcc42a2fb, EO@de44ed29b |
| A4 | Chat-template / thinking contract | Role served via the right endpoint (chat-completions vs raw `/completion`), thinking on/off matches role class, voice paths stay no-think | EO@69ca1fc30, EO@3b3bb0b93, EO@f197328cd |
| A5 | Live lineup is fresh | `live_lineup.json` PIDs/n_ctx/LoRA match `/proc`; no production template under `/mnt/raid0/llm/tmp/` | §1.1 drift alerts |
| A6 | Memory / NUMA / VRAM | Per-MI210 peak including KV and scratch ≤ 64 GiB; CPU llama-server roles `--no-mmap` + correct NUMA policy; KV types per role | §1.5 |
| A7 | Thermal | `k10temp ≤ 75 °C` for thermally gated paired ABBA | H/`autokernel-akx-program.md` (Cool-48T precedent) |
| A8 | Zero-Gemma | No Gemma model on generative/review roles (embedder exempt) | EO `orchestration/review_plane_knobs.yaml:52` |
| A9 | Paired quality & goodput | P-AB-1: paired arms, N ≥ 100/arm, ≥ 2 runs, flag-state attested; always report `task_rate_qph` (`q/hr`) & `goodput_qph` alongside quality (never `median_request_tps` alone). Same-trunk trusted uncensored variants with verified public parity may use the 3–5 min local-accelerator fast-path (§1.7) | `MEASUREMENT.md` P-AB-1 |
| A10 | Numerical integrity (quant/kernel change) | P-KLD-1 KLD vs reference + QUANT-LOOPCHK-1 (≤ 2× reference loop/cut-off) | `MEASUREMENT.md` P-KLD-1, EIR@631073311 |
| A11 | Kernel store custody | `verify_kernel_store.sh` PASS (SHA256SUMS exact, companions, linkage) | `scripts/session/verify_kernel_store.sh` |

### (B) Per-model retraining / calibration / kernel levers (details §2)

| Lever | Retrain/recalibrate when… | Gate to pass |
|---|---|---|
| DFlash2 / MTP drafter | target trunk, quant, tokenizer or taps change | INF-89: acceptance gain ≥ 0.02, decode ≥ 1.05×, prefill ≥ 0.98×, verifier KLD ≤ 0.005 within A/A band |
| CD-OPD LoRA (frontdoor) | lineup change (teacher traces rebuilt) | G1–G6 GO across 3 seeds |
| GateSight KV scorer | base model / GDN layout change | head-tiling permutation re-derived; keep-ratio EA-60 joint gate; HIP-graph-safe build only |
| DM-LoRA / typed-decision heads | worker, specialist, frontdoor, effort policy or cost changes | per-head temperature refit on validation; TD-DM-M4 flip/invariance gates |
| Thinking budgets | role model or template change | ≥ 3 fresh budgets; E-2/E-4 all-attempt and common-success denominators |
| Kernel store | any llama.cpp cutover | canonical `build_store.sh` + `.so` size / `nm` iqk symbols / `readelf -d` RUNPATH check |

### (C) Dormant-trick activation triggers (details §3)

| Trick | Trigger state | Fires when… |
|---|---|---|
| ELDR/Belady/H-OPT/Maya/Basalt (M5) | **ALREADY FIRED** (W=3/4/5: 23.9/29.9/33.7% union reduction ≥ 20%) | reconcile with existing prefetch work; W=2 stays excluded |
| PHOTON learned KV | dormant | dense/non-QSA Qwen4-27B released + operator unhold |
| HAPC/HLA (M2) | dormant | real EA-60 Qwen4 keep=0.5 ≥ 57/60 (vs 44/60 dropped) |
| KV-PromptCache #35898+#34873 | branch-built, awaiting replay | post-AutoPilot CPU + MI210 replay |
| Blood shared-prefix KV | branch scaffold | full CPU timing with engine/HTTP attribution; **D1 MITNC-1.0 firewall** |
| SWA #34469 | blocked | #36076 closes **and** a promoted role uses `--swa-full` |
| OCC-4B / Qwen4-dsh | queued | after AutoPilot + model fetches |
| Own-harness RL | **BLOCKED** | — (HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO −8.00 pp) |

---

## Section 1 — Role-by-Role Day-0 Promotion Checklist & Production Failure Guards

### 1.1 Drift alerts (resolve before any Day-0)

- **Stale `live_lineup.json`** — EO `orchestration/derived/live_lineup.json` (generated 2026-12-27T20:52Z) lists PIDs that no longer exist; `n_ctx` is stale (`:8070` says 65536, runs `-c 262144`; `:8074` says 131072, runs 262144); `:8198` LoRA listed as `-v4-` but live runs `dm-counterfactual-v5-r16-f16.gguf`. **CLOSED (2026-12-29, `EO@a61128866`):** regenerated `orchestration/derived/live_lineup.json` from live `/proc` + `/props` (`status=ok ports=8 drift=0`; note `:8070` reports per-slot `n_ctx=65536` for `-c 262144 -np 4`); will re-run post-`#1956/#1957` `:8000` reload. Ground truth remains `/proc/<pid>/{cmdline,environ,numa_maps}`.
- **Production template path under tmp/** — live `:8074` runs `--chat-template-file /mnt/raid0/llm/tmp/autopilot-e23-runtime/orchestration/templates/ds41f_1214_candidate_v2.jinja`. **CLOSED (2026-12-29, `EO@a61128866`, `EIR@f6bbdf26c`):** reviewed diff (`preserve_thinking` + tool-result rank reordering over `epyc-v2`), installed approved immutable bytes (`0444`) at `/mnt/raid0/llm/models/chat-templates/sha256/60aced6fb4e8fe488eb1f2ba2454e6c815e3a58208611d541586f9adc6477e13.jinja`, reconciled `v14_cutover_flags.py` / EO & EIR `model_registry.yaml` / `stack_priors.yaml` (`served_template_sha256`), and emptied `allowed_tmp_paths: {}` in `offline_only_modules.yaml`. Live `:8074` picks up the permanent path on its next clean restart (untouched during `Trial #1956`).
- **Registry drift** — v4/v5 `fast_worker_gate.tau` is 0.75 in EIR master, 0.95 in EO HEAD and 0.78 in EO upstream. **CLOSED (2026-12-29, `EO@a61128866`, `EIR@f6bbdf26c`):** reconciled `fast_worker_gate.tau: 0.78` across EIR master (`v3`/`v4`/`v5`) and EO lean `model_registry.yaml` (`check_runtime_wiring.py --eir-repo` `registry_parity` PASS).
- **`launch_manifest.yaml` comment drift** — comments still say `:8070` = Qwen3.6, `:8102` = 1.5B, "4 slots"; `role_launch_meta.worker_fast` says `mode: worker_pool` ("DEPRECATED") while the server runs. Live is Qwen4-35B-A3B, LFM2.5-1.2B, `-np 16`. **CLOSED (2026-12-29, `EO@a61128866`):** updated `orchestration/launch_manifest.yaml` comments/metadata (`:8070` Qwen4-35B-A3B, `:8102` LFM2.5-1.2B active 16 slots / `-np 16`).
- **`:8102` device mapping** — env `HIP_VISIBLE_DEVICES=1` + argv `--device ROCm0` = physical GPU1; manifest says `device: ROCm0`. Always read device from env + argv together.

### 1.2 Live production lineup (verified from `/proc` argv+env, 2026-12-29; no ports were hit)

| Role | Port | Model / quant | Backend | Key flags / env |
|---|---|---|---|---|
| **frontdoor** (+ingest_long_context, toolrunner, worker, worker_explore/general/math/summarize) | 8070 | Qwen4-35B-A3B Q4_K_M (3 shards) | MI210 GPU0 | `-np 4 -c 262144 -ub 2048 --flash-attn on --jinja -ctk q8_0 -ctv q8_0 --no-kv-unified --no-mmap --cache-ram 32768 --ctx-checkpoints 32`; draft `df2-ft1-w4-scaleup-H-Q8_0 --spec-type draft-dflash --spec-draft-n-max 7`; `--lora cdopd-qwen4-w5-pure-e23-r32-seed44-f16 --lora-init-without-apply`; `-ot per_layer_token_embd=CPU`; env `LLAMA_PLE_PINNED=1 LLAMA_GDN_KVBUFFER=1 GGML_IQK=1`. **No `--reasoning off`** |
| **coder_escalation** (+architect_critic) | 8083 | Qwen3.8-27B Q8_0 + Qwen3.8-27B-DFlash2-Q8_0 | MI210 GPU1 | `-np 4 -c 268288 -b 512 -ub 512 -ctk q8_0 -ctv q4_0 --kv-unified --no-mmap --cache-ram 65536 --chat-template-file …/sha256/1443ea9a….jinja`; env `LLAMA_KV_HEAD_MAJOR=1 GGML_HIP_I8PC=1 LLAMA_ARG_CHAT_TEMPLATE_KWARGS={"preserve_thinking": true} LLAMA_GATESIGHT_MODEL=…gatesight_qwen38_27b.bin` (EO@ecc70ee5e) |
| **architect_general** | 8074 | DeepSeek-V4.1-Flash-1214 AD-MXFP4 (10 shards) | CPU, cores 48-95, `numa_maps interleave:2-3`, `HIP_VISIBLE_DEVICES=-1 --device none -ngl 0` | `-np 2 -c 262144 -t 48 -tb 48 -b 36864 -ub 512 -ctk q8_0 -ctv q8_0 --no-kv-unified --cache-ram 16384 --ctx-checkpoints 8 --no-mmap --metrics`; env `GGML_IQK_MXFP4=1` (+`_NY1_ROWS/_ZMM/_FUSE_UPGATE`), `LLAMA_DSV41_SPARSE=1 LLAMA_DSV41_FUSED_INDEXER=1 LLAMA_DSV41_CED_TAIL=2688 GGML_NOHUGEPAGE_PROCESS=1 OMP_NUM_THREADS=48` |
| **worker_fast** (+worker_coder) | 8102 | LFM2.5-1.2B-Instruct Q8_0 | MI210 GPU1 | `-np 16 -c 131072 -t 4 -ngl 99 -fa on --no-mmap -ctk q8_0 -ctv q8_0`; env `LLAMA_SNAPSLOT_CKPT=1` |
| **decision_model** (routing_decider_priority) | 8198 | KnowLine-4B-Gen5.5 Q8_0 + LoRA `dm-counterfactual-v5-r16` | MI210 GPU0 | `-np 4 -c 16384 --no-mmap --ctx-checkpoints 8 --fit off`; env `LLAMA_QWEN35_EULER_LOOP=12:16:2:block:0.0:overwrite` |
| routing_decider_domain | 8197 | elephant-1-decision Q8_0 | MI210 GPU0 | `-np 4 -c 16384` |
| **embedder** | 8090 | embeddinggemma-2 BF16 | CPU (`production/cpu` build, `--device none`, cpus 32-35) | `-np 4 -c 8192 --kv-unified --pooling mean --embd-normalize 2 --no-mmap`. GPU twin `embedder_gpu :8099` running on GPU1 with the same pooling and normalization, without `--no-mmap` |
| **vision** (worker_vision + vision_escalation) | 8086 | Qwen3-VL-30B-A3B Q4_K_M + mmproj F16 | **not running** (tier warm) | required `--image-min-tokens 1024 --cache-ram 0`; do NOT override `expert_used_count`; escalation `reasoning: "off"` |
| **stt** | 9000 | Parakeet TDT 0.6B v3 f16 (`parakeet_server.py`) | GPU1 (`HIP_VISIBLE_DEVICES=1`), nice 10, taskset 16-23, `--n-threads 8` | launcher persisted EO@1504e78ff; whisper-server CPU rollback |
| **tts** | 9002 | qwen-talker-0.6b-base Q8_0 + tokenizer-12hz Q8_0 | CPU (`GGML_BACKEND=CPU`, `HIP_VISIBLE_DEVICES=-1`) | `--threads 8`; CS-38 streaming TTFA p50 185.61 ms (n=12, −43.0%), EIR@f184f7f73 |

### 1.3 Artifact security gates (every role, every new artifact)

```bash
# A1 — set REPO (ORG/REPO), REF, DEST and BASE (trusted template) first.
# Default ledger output: /mnt/raid0/llm/epyc-root/data/provenance/model_downloads.jsonl
python3 scripts/utils/safe_download.py --hf-repo "$REPO" --revision "$REF" --dest "$DEST" \
    --security-scan --base-template "$BASE" --require-registry -- \
    hf download "$REPO" --local-dir "$DEST"
# SEC-ART-7 drift exits 2 unless --review-record FILE approves the resolved revision.
# SAFE_DOWNLOAD_REQUIRE_REGISTRY=1 enforces registry presence. A security override
# requires a separate --allow-suspicious-receipt FILE after manual audit.

# A2 — full scan, then standalone template and config checks where applicable
python3 scripts/utils/gguf_security_gate.py scan "$DEST" --base "$BASE" \
    --require-base --json "$RECEIPT" --workers 2
python3 scripts/utils/gguf_security_gate.py compare "$TEMPLATE" --base "$BASE"
python3 scripts/utils/gguf_security_gate.py config "$CONFIG"
#   Never pass --no-dead-blocks for Day-0.
```

- A3 registry pins (EO): `runtime_defaults.artifact_integrity.pins_strict=true` (EO@bcc42a2fb); `template_pins_strict=true` + worker_fast `served_template_sha256` enforced at launch (EO@de44ed29b). Check that `REGISTRY_ARTIFACT_PINS_STRICT` and `REGISTRY_TEMPLATE_PINS_STRICT` do not override these to lax. Pin location: `server_mode.<role>.chat_template.served_template_sha256` (64 lowercase hex) with optional matching `served_template_sha256_12` prefix. Validator `src/registry/registry_validator.py:691-713`; launch enforcement `src/registry/artifact_integrity.py:479`; effective-template hash `scripts/validate/template_provenance.py`.
- Admission plumbing: EO `scripts/security/supplychain_preflight.py`, EO `scripts/registry/stack_change_pipeline.py` (L1/L2), root `scripts/utils/model_admission_l1l2.py`. There is no EO-side `gguf_security_gate`; run the root one.
- Voice weights: CS-22 `src/voice/vad.py` `verify_silero_vad_weights` is fail-closed (EO@75ce0076b, EIR@700b320b1).

### 1.4 Chat-template & thinking-contract guards

| Guard | Failure it prevents | Evidence |
|---|---|---|
| **Frontdoor thinking ON** | Qwen4-35B-A3B with `enable_thinking=False` collapses to 2-token guesses: T#1954 **83.6% → 60.0%** | EO@69ca1fc30 removes `--reasoning off` for port 8070 (`scripts/server/orchestrator_stack.py` `(port != 8070 or reasoning != "off")`; `scripts/server/v14_cutover_flags.py`). EO@3b3bb0b93 moves frontdoor `FAST_NO_THINK_ROLES` → `SPECIALIST_THINK_ROLES={frontdoor, coder_escalation, architect_critic, architect_general}`, `ORCHESTRATOR_FRONTDOOR_THINKING_CAP_TOKENS` default 3072, `SPECIALIST_ROLE_BUDGET=16384`. Tests `tests/unit/test_t2_recovery_fixes.py` |
| **worker_fast via `/v1/chat/completions`** | Raw `/completion` leaves LFM2.5 un-templated (no ChatML) | EO@f197328cd: `ALWAYS_CHAT_COMPLETIONS_ROLES = frozenset({"worker_fast"})` in `src/chat_completions_roles.py`, post-draft verifier fallback (`src/api/routes/worker_fast_tier0.py`), code/multidoc filter, `fast_worker_gate.tau` 0.95→0.78 (92/92 pytest). **Not yet in deploy checkout** (see header) |
| **Backend router ↔ template-skip agree** | double or missing templating | `chat_completions_roles()` (`src/chat_completions_roles.py`; env `ORCHESTRATOR_USE_CHAT_COMPLETIONS_ROLES`) is read by both backend routing and `chat.py` template-skip |
| **Budget-field clamp** | wrong wire field / no answer headroom | TOC-CMP-11 names it `thinking_budget_tokens`, but `src/backends/repl_thinking_budget.py` (≈ lines 201-279) emits **`reasoning_budget_tokens`** and clamps to leave answer headroom. Default caps: generic 1536, architect 2048, frontdoor 3072, specialist 16384. Check `src/backends/llama_wire/payloads.py` (clamp before role defaults). Explicit budgets can override default caps |
| **DS41F empty-EOS guard** (`:8074`) | thinking-off with budget 0 on long calls returns empty EOS | `DS41F_MIN_THINKING_BUDGET=160` subject to available room when headroom is enabled and `max_tokens ≥ 512` (`DS41F_GUARD_MIN_MAX_TOKENS`) |
| **Voice no-think preserved** | voice latency regressions | explicit `enable_thinking=False` in `src/api/routes/voice.py`, `ufh_voice_async.py` (role frontdoor), `ufh_ui.py`; strict grammar/json_schema/response_format bodies default thinking-off (`apply_role_thinking_defaults`) |
| **Raw `/completion` fence-cut** | `<think>` fence cut on raw path | feature `repl_think_fence_continue` (`src/features.py`, default off) |

### 1.5 NUMA / KV / VRAM / thermal rules

- **KV types:** frontdoor q8_0/q8_0 `--no-kv-unified` (`--kv-unified -ctv q4_0` triggers the `set_input_qsa` dense fallback); `:8083` q8_0/q4_0 `--kv-unified` + `LLAMA_KV_HEAD_MAJOR=1` (`:8083` only); `:8074`, `:8102` q8_0/q8_0.
- **`:8074` CPU recovery:** EO@2dd981124 restored `--no-mmap` (15.286 tok/s with 50.03%/49.97% N2/N3 interleave vs 14.769 mmap / 5.94 default = **2.57×**), undoing EO@4af628276. Live check: cpus 48-95, `numa_maps interleave:2-3`, `--no-mmap`.
- **MI210 VRAM:** `:8070` registry `vram_non_kv_gib: 48.0`; GPU0 also holds `:8197` (10.27 GiB) + `:8198` (5.06 GiB). These estimates already total 63.33 GiB before frontdoor KV. Require measured concurrent peaks including KV, scratch and co-residents on each device.
- **Thermal:** `k10temp ≤ 75 °C` for thermally gated paired ABBA; the Cool-48T benchmark precedent uses cores 48-95 with `numactl --membind=2,3`. Binding differs from the live interleave policy. Run `scripts/session/preflight_membw.sh` before CPU benchmarks.

### 1.6 Zero-Gemma scope

`zero_gemma: true` at EO `orchestration/review_plane_knobs.yaml:52` (promoted profile `k25_A1`, EO@c30786912). Scope: **generative and review roles only**. **Exception:** the production embedder `:8090`/`:8099` is embeddinggemma-2. **CLOSED (2026-12-29, `EO@a61128866`):** fail-closed runtime `ZeroGemmaViolationError` guard wired into `src/registry/registry_validator.py`, `scripts/server/orchestrator_stack.py` (pre-launch), and `scripts/autopilot/config_applicator.py` (review-plane loader), explicitly preserving the `embedder` / `embedder_*` `embeddinggemma` exemption (`tests/unit/test_zero_gemma_guard.py` PASS).

### 1.7 Paired quality / goodput / AutoPilot promotion criteria

- **P-AB-1** (`MEASUREMENT.md`): same decisions, prompts, grammar, stop rules, verifier budget; N ≥ 100/arm; ≥ 2 runs (pass^k); flag-state attested. A single run is an observation.
- **Canonical throughput metrics (`task_rate_qph` & `goodput_qph`):** Every AutoPilot and promotion report must publish **`task_rate_qph` (`q/hr`)**, **`goodput_qph` (`correct q/hr = task_rate_qph × quality/3`)**, and exact evaluation tier (`T1`/`T2`/`T3`/`T4`) — never judge serving throughput solely on raw `median_request_tps` (`s=`).
- **Same-trunk uncensored/abliterated drop-in fast-path:** When swapping a trusted quantizer's abliterated/uncensored variant of an already-deployed trunk (e.g., `bartowski/orcarouter_Qwen3.8-27B-Uncensored-Q8_0`) where independent public benchmarks already verify general capability parity, run A1–A3 security/pin checks plus the compact **3–5 min local-accelerator parity gate** (`DFlash2` draft acceptance + decode `t/s`, `GateSight` `keep=0.5` `60/60` EA pool parity, and 10-prompt sanity/refusal check) rather than a redundant 45-min quality grind.
- **EV-GREEDY-NOISE-RECEIPT-1** (H/`eval-tower-program.md`): every receipt records device, np, request_order_seed, cache_state, same-device A/A flip-rate floor.
- **Physical plausibility:** H/`autopilot-program.md` AP-72 + EO `orchestration/autopilot_speed_ceilings.yaml`.
- **OPEN GAP:** AutoPilot Shadow→Canary→Promote numeric GO/STOP thresholds are not sourced. EO `src/graph/decision_gates.py` sets a KnowLine logger breaker (3). Neither this nor EO `orchestration/autopilot_baseline.yaml` or the speed ceilings defines that progression. Verify the applicable `scripts/autopilot/safety_gate.py` criteria and paired goodput before promotion. Promotion-by-attestation precedent: EO@9096ebad2 (CJ-26 A2).

### 1.8 Per-role Day-0 checklist (copy into the promotion PR)

- [ ] **frontdoor :8070** — A1–A3; thinking ON (no `--reasoning off`), cap 3072; voice no-think test; DFlash2 drafter matches trunk (§2.1); CD-OPD LoRA revalidated (§2.2); GPU0 VRAM sum.
- [ ] **coder_escalation :8083** — template sha `1443ea9a…` == registry; `LLAMA_KV_HEAD_MAJOR=1`; GateSight only on HIP-graph-safe build (§2.3); `preserve_thinking`.
- [ ] **architect_general :8074** — template path NOT under tmp/; `--no-mmap` + interleave 2,3; DS41F min budget 160; P-KLD-1 vs F32 reference on kernel change (§2.6).
- [ ] **worker_fast :8102** — on `ALWAYS_CHAT_COMPLETIONS_ROLES`; `served_template_sha256` enforced; fast_worker_gate tau and multi-hop guard reviewed (§2.4).
- [ ] **decision_model :8198/:8197** — LoRA version == lineup; temperature refit; Euler-loop parity (§2.4–2.5).
- [ ] **embedder :8090/:8099** — pooling mean + normalize 2; zero-Gemma exception recorded.
- [ ] **vision :8086** — `--image-min-tokens 1024 --cache-ram 0`; no `expert_used_count` override.
- [ ] **stt/tts :9000/:9002** — whisper-server rollback present; Silero weights verified; TTFA vs CS-38 baseline.

---

## Section 2 — Per-Model Optimization, Training, Calibration & Kernel Playbook

**Universal rule:** for each changed model, quant, adapter, template or role, pin target + baseline, tokenizer, kernel, sampler, context depth, slots and device; regenerate target-dependent labels/features; refit decision probabilities on validation only; repeat paired held-out quality, truncation, cost and latency tests on the serving shape. **A training GO alone never authorizes serving.**

### 2.1 Speculative drafters (DFlash2, MTP, TorchSpec v2)

- Owners: H/`speculative-decoding.md` DF2-FT-1, POST1129-CPU-SPECDEC-RECAL; H/`colab-training-program.md` INF-89. Pipeline: EIR `scripts/speculative/dflash2_ft/` (`model_profile.yaml`, `df2_feature_dump.cpp`, `train_df2.py`, `export_gguf.sh`, `verify_drafter_gguf.py`).
- Test plain, matching native MTP and stock DF2 first. Unmatched trunk/quant ⇒ rebuild model profile, tap map, vocab/mask, embedding/output bindings. DF2-FT-1 extension: one more ≤ 1M-resample shard for +0.02 to +0.05 acceptance; kill below +0.02.
- **TorchSpec v2 capture-once strided replay** (EIR@c56fcd18b, `data/s4-colab-torchspec-v2-df2-replay/SUMMARY.md`): CRC32C shards captured once, target unloaded, 3 epochs replayed with per-epoch strided anchor seed `(seed*1000003+epoch)%2**32`; **3.21×** (capture + epoch 1) / epoch 2 replay, 0.0 resume diff, strided MAL 1.1946 vs fixed 1.1903 vs dense 1.1487. Qwen3-4B pilot, training-harness GO only. DS41F-1214 drafter held at 0.00 CU.
- **Sweep:** `--spec-draft-n-max` `{2, 4}` (CPU MTP) or **`{7, 8}` (GPU DFlash2, live `:8070`/`:8083` use `7`)** × `--spec-draft-p-min` `{0.75, 0.50, 0.0}` (`0.0` for GPU DFlash2) × exact/trimmed vocab × window off/on at 4k/16k/32k, paired vs OFF. Precedent: Q38FN D4/0.50 exact 0.7105 acceptance, 1.181× plain decode @32k (48T, three blocks) (EIR@26ae26def). Re-estimate each crossover.
- **INF-89 gate:** held-out acceptance gain ≥ 0.02, decode ≥ 1.05×, prefill ≥ 0.98×, verifier KLD ≤ 0.005 and within A/A band. STOP on parity loss.

### 2.2 Distillation & alignment LoRAs

- **CD-OPD** (frontdoor live LoRA): EIR@e20ac562c `data/cdopd-qwen4-w5-pure-e23-r32-20261221/` — pure E23 525-row r32, 3 seeds, all six gates GO. Rebuild independent teacher traces after any lineup change.
- **Gates G1–G6** (H/`colab-training-program.md`): G1 ban privileged own-rollout teachers, kill median rollout NLL < 0.5 bits/token; G2 ≥3 difficulty tiers, stop on top accuracy loss beyond paired CI, >25% top thinking shrink with flat bottom or slope ratio <0.8; G3 force top-tier budget to detect collapse; G4 stop on malicious ASR increase >3 pp and probe benign-wrong context; G5 Tsuki only; G6 full-vocab KLD ≤ A/A floor plus D3 decision rule.
- **Frozen-core non-interference:** shared decision backbone must reproduce adapter-disabled logits exactly, **`max_abs_logit_diff=0.0`**.
- **TILDA vs SDPO/GRPO:** open Qwen3-4B-Thinking-2507 two-seed pilot (≤ 62 CU); requires ≥ +3 pp over SDPO, paired 95% lower bound > 0, pass@4 loss ≤ 1 pp. No completed receipt.
- **Qwen4 own-harness RL: BLOCKED.** HARNESS-ADAPTER-LOCAL-PILOT-1 NO_GO **−8.00 pp**, 95% CI [−14.67, −1.33] (EIR@77d393b54). No spend under this hold.

### 2.3 KV-cache compression

- **Head-tiling check first:** compare HF vs GGUF GDN features before fitting. 48 value heads: `np.arange(48).reshape(3,16).T.ravel()` (corr +0.9894…+0.9997); Qwen4 uses [2,16]→[16,2]. Recompute from layout.
- **GateSight GDN scorer training** (EIR@dec5afa90, `colab_gatesight_qwen4_estimator.py`): per-KV-head MLPs, BCEWithLogitsLoss. Joint gate `min(strict_08,strict_05) ≥ max(57, full_strict−3)`. Qwen4 0.8 block4_max 59/60; **Qwen4 keep=0.5 DROP 44/60** — no joint promotion.
- **cb_eval HIP-graph hazard:** v14.2 GS-ON dropped DFlash2 tg64 105.79 → 27.09 t/s (**−74.4%**) and greedy parity 418/512; GS-OFF 512/512 bit-exact (EIR@83ce4e54b `data/2026-12-28/V14.2-GPU-PROMOTION-GATE-RECEIPT.json`). EO@b2ca2f9c9 made `:8083` GateSight default-OFF.
- **v14.2.1 HIP-graph-safe fix** (llama.cpp@afb3717a1): ask returns `we_want || prev_wants`; `cparams.cb_eval` untouched; per-ubatch GateSight callback only when `max_per_seq > LLAMA_GATESIGHT_MIN_CAPTURE_TOKENS` (16); decode and DFlash2 verify (≤ 16 tok) restore the previous callback; draft ctx skipped; fail closed below 50% capture or if uncaptured middle exceeds keep budget. Gate receipt EIR@520484fcb `D/kvc-gatesight-hipgraph-safe-1/V14.2.1-GPU-PROMOTION-GATE-RECEIPT.json`: **106.91 vs 106.17 t/s GS-ON/OFF, 512/512 parity, keep=0.5 60/60** on Qwen3.8-27B. EO@ecc70ee5e re-enabled default-ON, `:8083` only. EO `src/backends/gatesight_compact.py`: default keep 0.5, trigger `min(32768, ceil(0.75×context))`. **Never set `LLAMA_GATESIGHT_MODEL` on a pre-afb3717a1 build.**
- **Fallback:** on low-keep failure keep full KV or a validated higher keep; HAPC/HLA (M2, §3) only after its gate.

### 2.4 Typed-decision & routing calibration

- **DM-LoRA v5** (live `:8198`): EIR@64a67c4f9, 4.57/5 CU; v4→v5 T4-60 live A/B macro accuracy 0.7988→0.8274, AUROC 0.8413→0.8868 (EIR@90c836be1). Fit temperature T per head on validation, then sweep thresholds:

| Head | KnowLine v5 T | MOBIUS C T | Threshold |
|---|---:|---:|---:|
| fast_worker_gate | 2.2670 | 1.436 | enforce (see below) |
| post_frontdoor | 3.1743 | 1.570 | 0.62 |
| post_specialist | 4.3088 | 1.817 | 0.68 |
| route_tier | 3.6400 | 1.122 | multiclass |
| thinking_tier | 8.3049 | 1.157 | multiclass |

- **fast_worker_gate:** EO@69ca1fc30 raised 0.75→**0.95** + multi-hop/long-ctx skip (`src/typed_decisions/transition_gates.py`; complex inputs or ≥ 1500 chars blocked) — deployed. EO@f197328cd (origin/main) lowers registry and classifier defaults to **0.78**, replaces the blanket length guard with code/multidoc filters and adds post-draft verification. Revalidate whichever is deployed.
- **TD-DM-M4:** directional flip ≥ 0.90 (Wilson lower ≥ 0.85), inert invariance ≥ 0.95, non-inferior T4 AUROC/NLL.
- **MOBIUS 2-to-1 decider:** training GO EIR@1e144bc02 (9.59 CU, AUROC 0.6062→0.7859, frozen-core diff 0.0); paired harness EIR@c973d4f25. Must clear non-inferiority against **both** incumbents (paired accuracy lower bound ≥ −1 pp, p95 latency increase upper bound ≤ 5 ms, zero errors, no added unsafe accepts, flip/inert losses ≤1 pp, complete latency/VRAM data). INT4 consolidation also requires exact non-interference and measured positive VRAM recovery (~8.93 GiB). **Native `llama.cpp` parity rule (operator ruling 2026-12-29):** if `MOBIUS-FLASH-ROCM62-AND-V5-PAIRED-1` clears quality + INT4 parity, implement native `llama.cpp` loop support (`MOBIUS-FLASH-LLAMACPP-LOOP-CONTRACT-1`, EIR@4dfcbcbff) before production promotion so MOBIUS runs on equivalent C++/HIP `llama-server` software as `:8197`/`:8198` (not a permanent PyTorch sidecar).
- **Unified `DeterministicToolRegistry` & DM-LoRA v6 trigger** (EO@45c04e442 + EO@85c5a3464, origin/main): Pack 1 (`sympy`/`mpmath`/`fractions`/`numpy`/`scipy` + AST/subprocess `python_math`) + Pack 2 (`text_stats_regex`/`datetime_calc`/`json_query`), extensible 5-line plugin spec (`DeterministicToolSpec`, `network=False`, `≤250 ms` sandbox, fail-open fallback), wired across all 14 roles via `register_all_tools()` + `select_packs_for_prompt()` selective highlighting + opt-in `worker_fast_deterministic_tools` & `direct_deterministic_tools` flags (default **off**, 175/175 + 147/147 pytest). **Standing multi-role policy (2026-12-29):** expose the unified deterministic registry across **all stack roles** (`worker_fast`, `frontdoor`, `coder_escalation`, and read-only `architect`) with **DM (`QuestionFamily.TOOL_SELECTION`) / trigger-driven prompt highlighting** (zero context bloat). Once deterministic tools are enabled on `worker_fast`, retrain **DM-LoRA v6** on tool-augmented counterfactual outcomes + hard negatives so the router actively shifts deterministic workload to our fastest `436 t/s` tier.
- **MemRL toggles:** CFI-1 cache-friendly injection (18/30→15/30, EIR@9597b44bd) and MF-RR-1 runaway retry (0/16 rescued, EIR@b8bf17dbe): **KEEP_DEFAULT_OFF**.

### 2.5 Thinking-budget & recurrence Pareto curves

- ≥ 3 fresh budgets (tight/median/uncensored). TB-1 ladder 4k/8k/16k/24k/32k. Track rescues **and harms**, truncation (< ~5% target), parse failures, empty output.
- **Denominators (E-2/E-4):** all-attempt cost/success = total tokens incl. failures / successes; common-success = mean tokens on the identical correct-ID intersection (report n). Common-only savings cannot clear a gate (EIR@4052322f4).
- Pareto reference (EIR@5670425d8, v14.1, GPQA OFF@512 then ON@1024/2048/4096/8192): Qwen4 n=60 34/30/39/45/48; Qwen3.8 n=40 0/8/22/27/33; DS41F n=30 10/9/12/18/—. Avoid 1024 for think_harder. Frontdoor routine-OFF is superseded by §1.4.
- **Per-role caps** (TOC-CMP-11 / TB-1) go on the wire as `reasoning_budget_tokens` (§1.4). Role caps ≠ measured `max_tokens` knees.
- **Euler-loop** (elephant-1 `14:18:2:block:0.0:overwrite`, KnowLine `12:16:2:block:0.0:overwrite`) — recheck parity/accuracy/latency vs no-loop on any decider change. **Looped-Qwen3.8 K0: DEFER** (T=3 13/24 vs stock 14/24; neither ≥ +2 pp nor ≥ 1.20×; EIR@4d1724a11).

### 2.6 Kernel, build-store & hardware levers

- **Canonical build:** `scripts/build/build_store.sh [--dry-run] --src DIR --prev-ui-dist DIR [--out DIR] [--cpuset LIST] [--jobs N] [--llguidance-dir DIR] gpu|cpu`. Requires an explicit clean `--src DIR` (or `FOLD_SRC`) and pinned `--prev-ui-dist DIR` (or `PREV_CHAMPION_UI_DIST`, fail-closed so npm never runs and store builds stay byte-stable); outputs `/mnt/raid0/llm/kernels/builds/<target>-<YYYYMMDD>-<sha9>`, `SOURCE_DATE_EPOCH` + prefix maps, and `SHA256SUMS` of `bin/`. Both `gpu` and `cpu` pass `-DGGML_CCACHE=OFF` (provenance stays cache-off even with container `ccache`), `-DLLAMA_BUILD_EXAMPLES=ON` (emitting all 5 companions `llama-completion llama-speculative llama-lookup llama-mtmd-cli llama-cli` required by `scripts/session/verify_kernel_store.sh`), and fail-closed `-DLLAMA_LLGUIDANCE=ON -DLLAMA_LLGUIDANCE_SOURCE_DIR=<vendored v1.0.1>` (auto-detected at `/mnt/raid0/llm/kernels/inputs/llguidance-v1.0.1-d795912/src` with `--llguidance-dir` override + sibling vendored Rust toolchain + offline cargo env, matching `scripts/session/verify_llama_cpp.sh`). CPU uses `-G Ninja` (requiring `ninja` on `PATH`, cutting clean builds `99.6s -> 44.38s` byte-identical with GNU `bfd`) and adds `-DGGML_IQK_FLASH_ATTENTION=ON` (cmake default OFF). For local incremental CPU edit-compile-test loops ONLY (never store/promotion builds), use `scripts/build/build_cpu_dev.sh` (Ninja + shared `/mnt/raid0/llm/cache/ccache/llama-cpp`, optional dev-only `--lld`).
- **−2.971% catch:** missing `-DGGML_IQK_FLASH_ATTENTION=ON` cost −2.971% pp512 (`libggml-cpu.so` 7.0 MB vs 23 MB, missing `iqk_flash_attn_noalibi`/`iqk_fused_delta_net`, stale RUNPATH); fixed epyc-root@1d6004074. **Rule:** check `.so` size, `nm` for iqk symbols, `readelf -d` RUNPATH before cutover.
- **CLOSED GAP (EXAMPLES + llguidance, 2026-12-29):** Resolved in `scripts/build/build_store.sh` + `tests/test_ch28d_build_store_recipe.py` (all 5 companions via `-DLLAMA_BUILD_EXAMPLES=ON`, fail-closed vendored `-DLLAMA_LLGUIDANCE=ON`, explicit clean `--src` enforcement; verified `bash -n`, `--dry-run gpu`/`cpu`, and full recipe pytest suite).
- **GPU v14.2.1 (MI210 gfx90a), branch provenance:** levers below are at llama.cpp@afb3717a1 unless noted.

| Env | Semantics | Default |
|---|---|---|
| `GGML_HIP_I8PC` (+`_ANYSHAPE`, `_F16_DIRECT`) | int8 per-channel matmul | OFF |
| `GGML_HIP_GV_Q4V` | q8_0 K / q4_0 V verify path | ON (`=0` disables) |
| `GGML_HIP_FA_CK_HD256_Q4V` (+`_HD256`, `_HD256_CO`, `_HD256_Q8`) | gfx90a asm FA | ON |
| `LLAMA_GDN_KVBUFFER` (=1 exactly), `_M`, `_SCALAR` | GDN KV buffer | off |
| `LLAMA_PLE_PINNED` (="1"), `LLAMA_PLE_GPU` | PLE pinned host memory | off |
| `LLAMA_KV_HEAD_MAJOR` | head-major KV layout | off |
| `LLAMA_GATESIGHT_MODEL`, `_MIN_CAPTURE_TOKENS` (16), `_GPU`, `_DEBUG` | GateSight (absent at 3c53936fc) | unset |
| `GGML_HIP_GDN_ROWS=1` + `GGML_HIP_GDN_ROWS_CPB=16` | Rows available on v14.2.1 | **CPB override branch-only** `5148dadfd` |
| `GGML_HIP_BLOOD_SHARED_KV=1` | Blood shared-prefix KV | **branch-only scaffold** `23c952c43` |

- **CPU v14.1 (Zen 5 EPYC 9655) @3c53936fc:** `GGML_IQK_MXFP4` (kill-switch; unset = ON), `GGML_IQK_MXFP4_ZMM`, `GGML_IQK_MXFP4_FUSE_UPGATE` (plus `GGML_IQK_FUSE_UPGATE_ALL_MT`, `_IQ34_MT`). `GGML_CPU_MMID_SKIP_INACTIVE` and AIMD prefetch (`ggml-moe-aimd-prefetch.hpp`) exist **only** in an offline patched build `/mnt/raid0/llm/tmp/llama_build_mmid_aimd/bin` (EIR@d7a0a52b0); CPU-MMID-INACTIVE-SKIP-AND-AIMD-PREFETCH-1 is OPEN, live bench deferred post-AutoPilot.
- **Numerical gates:** P-KLD-1 (mean KL(R‖Q) nats, source-cluster bootstrap CI, declare estimand, pin MoE routes for codec attribution, no universal cutoff; ≥ 10% improvement at ≤ 2% size tax applies to the shexp/nextn quant comparison); QUANT-LOOPCHK-1 (EIR `scripts/benchmark/quant_loopchk.py score`, redeclare the cap if reference cut-off exceeds 20%, otherwise FLAG if either cut-off or loop count exceeds 2× reference; ≤ 3.5-bit arms also need QUANT-LOOPCHK-QWER-ACC-1); V4 quality gate via native `/completion` `n_probs=5 seed=1 temp=0 top_k=1`, 20/20 token-1 match (EIR@b30874303); **DS41-W-52** matched F32-cache reference parity cos 0.9999999999999095, KL 4.22e-14 nats, 100% top-1/top-5 (EIR@2f7b9a1d0).

---

## Section 3 — Dormant & Transferable Research Tricks Catalog

**P/M/D IDs refer to the Dec 29 batch unless noted** (S2E-LITE P12 is Dec 28). **Rules for every row:** check code, weight, tokenizer, data and derivative rights separately. A paper, patent or layout does not license a runtime. All M1 training stays at **0.00 CU** until evidence and operator release. **D1 is absolute:** zero `alesha-pro/llm.asm` (4973/4974/5035) and zero `inclusionAI/cyber-jev-bench` (5005), both MITNC-1.0, in any source, snippet, test, fixture or prompt (Codex-only isolation, zero Claude exposure). No AGPL-3.0 `Aero-by-AI/live-weights` (5007) import. Source plan: `research/deep-dives/intake-20261229-dec29/stage3-plan.md`.

| Trick | Activation trigger | Blocked by | License / firewall | Code · receipt · owner |
|---|---|---|---|---|
| **PHOTON** learned KV | dense/non-QSA Qwen4-27B release; ≤ 0.020 nats long held-out + LongBench/RULER parity | V3 **DROP_KLD_GATE** (16K/32K 0.0223/0.0781 vs QSA 0.0142/0.0279) | Lux@797e992c2 personal non-commercial | EIR@232770fe7, EIR@d76079e13 · H/`colab-training-program.md` COLAB-PHOTON-KV-COMPRESSOR-27B-1 |
| **Spatial-PHOTON** P8 | post-AutoPilot; ≥ 1.2× encoder speed, ≤ 1 pp loss | AutoPilot window | blog 4964 design-only | EIR@03e45f704 · H/`speech-and-multimodal.md` |
| **S2E-LITE** | HARNESS-ADAPTER hold lifts **and** CU release | own-harness RL block | Apache-2.0 NVlabs 4903/4904 | EO@d6abf3b80, EIR@deb073808 (50/50 Oracle/NOP) |
| **DSpine2-lite** 5014 | ≥ 25% acceptance drop beyond 2K retrieval distance | no measured cliff; ≥ 64 real ≥ 8K prompts audit open | paper only; no SGLang FP8 runtime | EIR@c2a1d5fbe, EIR@3d4fb1ebe · H/`speculative-decoding.md` P9 |
| **H-Spec-lite** 5046 | drafter/target KV bytes per token ≥ 1.10× and drafter write share ≥ 5% at np=8 | measurement | no code grant | same as above |
| **2DSD** 4988/4989/5038 (M4) | early argmax ≥ 90% loop 1 or ≥ 96% loop 2 | real readout agreement | Apache-2.0 (weights separately) | H/`speculative-decoding.md` |
| **TALA** (M4) | 8/8 greedy, abs diff ≤ 1e−3 vs generate_reference | real CPU reference | Apache-2.0; native architectures only (D3) | same |
| **Polyphase** (M4) | K-state vs K=1 Zen 5 latency ≤ 1.15× | timing | MIT | same |
| **s^3** 5015/5016 + RSI-Galaxy 4997 | permissive s^3 release for RL, local trace holdout pass for RSI SFT | no RL authorization | s^3 unlicensed | EO@a94eba8c6 · H/`autopilot-program.md` |
| **MIRAGE** / Hessian potentials M6 | explicit operator request for geometry or chemistry | no consumer | literature only | `research/deep-dives/intake-20261229-dec29/k0_mirage_torchspec.md` |
| **EXL3-INT8 Shelf** P7 | native repack parity + measured cost | INT8 MFMA FEASIBLE_WITH_REPACK only | MIT Shelf 4968/5029/5030; check weight rights | EIR@a0fa64954 · H/`quantization-and-low-bit.md` |
| **OneCompression QEP** 5047 | post-AutoPilot CPU window; P-KLD-1 ratio ≤ 0.90×, zero LOOPCHK flags | AutoPilot window | MIT | same |
| **KV-PromptCache** #35898 + #34873 (P3) | 2 conversations ≥20K sharing ≥10K prefix: ≥80% switch re-eval cut; 3 conv/2 slots ≤64 eval tokens, zero cap breaches, greedy parity | post-AutoPilot replay | MIT llama.cpp | branch `experimental/v14.2.1-kv-promptcache-save-keep-restore@aa7615721` (58/58), EIR@0a5cf9243 · H/`kv-cache-program.md` |
| **Blood** shared-prefix KV + hybrid ckpt (P6) | time engine (25.2% of HTTP wall) separately; atomically bind model/tokenizer, token stream, cache ABI and shared head to GDN convolution + recurrent state, QSA indexer, PLE rings and KV. Reject partial/corrupt/mismatched units, recompute and check restart vs cold replay | timing | MIT llama.blood 4965/5036; **STRICT D1 MITNC-1.0 clean-room firewall** — zero llm.asm material, even as oracles | EIR@d9e3b2940; branch `23c952c43` |
| **ELDR / Belady / H-OPT / Maya / Basalt** (P4→M5) | **ALREADY FIRED** at tested W ≥ 3 (3/4/5: 23.9/29.9/33.7% union reduction, remeasure wider windows) | reconcile with prefetch work; compare ELDR vs Belady oracle, require real rejected-draft overlap gain ≥5 pp before H-OPT prediction; Maya needs ≥10% H2D improvement and ≥3% lower TPOT over three greedy-exact pairs; Basalt needs real KLD and lossy-tier approval; W=2 excluded | MIT 4975/4977/5031/5032/5050/5051; patent 4978 needs rights review | EIR@0ac58d9a5, EIR@d7a0a52b0 · H/`deepseek-v41-flash-evaluation.md` |
| **HAPC/HLA** (P2→M2) | real EA-60 Qwen4 keep=0.5 ≥ 57/60, or Qwen3.8 keep=0.3 gain ≥3 items or ≥30% KL cut, probe overhead ≤10% of 32K prefill; HLA W=128 vs 32 at equal budget ≥20% KLD cut + 16/16 NIAH | raw traces | **no code grant** for `lili1501/hapc-reserach`; paper methods only | EIR@f0a95d8ee · H/`long-context-program.md` |
| **VPTernLogD** | new small routing/voice label set; ≤ 32 KiB, p95 < 5 μs, ≥ incumbent | GO_SHADOW only | verify 03-lop3-net grant | EIR@f1cbdf69a · H/`routing-program.md` |
| **SLA-UCB** P10 | new role mix; ≤ 1 ms p99, paired on-time miss reduction | default OFF `ORCHESTRATOR_SLA_UCB_SHADOW` | MIT | EO@6bfe99a51 |
| **SkillSpector** P13 | fail-closed pre-install admission on new/changed skills (EO upstream) | defense replay stays alert-only pending FPR/TPR review | Apache-2.0 5006; D1 applies | EO@e638f5b10 · H/`stack-lifecycle-program.md` |
| **OCC-4B & Qwen4-dsh** P14 | after AutoPilot + model fetches: OCC 24 dev + 24 held-out, strict tool JSON/IDs; dsh vs base Q8_0 across three efforts × three fresh caps (§2.5) | fetches | Apache-2.0 GGUFs; zero Gemma, zero CU | EIR@4052322f4 · H/`context-and-token-economy.md` |
| **SWA** #34469 swa_keep_all | #36076 closes **and** a promoted role uses `--swa-full` | upstream | MIT | H/`kv-cache-program.md` |
| **Single-device read-ahead** #35007 (M2) | measured single-device disk stall | no measured trigger | MIT llama.cpp | H/`kv-cache-program.md` |
| **Nested-MoE** | fast lossy tier demand; zero-diff mapped/standard, single 64 GB fit | demand | preserve base licenses | H/`model-evaluation-queue.md` MODEL-NESTED-MOE-QWEN4-DS41F-PREFIX-1 |
| **PLE-ngram** 4/6/8 | host traffic dominates after all-HBM ablation | ablation | Shelf MIT methods only | same |
| **MOBIUS** M3 | 30B selective verification and OCR/VL/CUA probes only after P1 GO (ROCm 6.2 parity + competitive routing vs :8198) | P1 parity | Apache-2.0 | EIR@c973d4f25, EIR@4dfcbcbff · H/`routing-program.md` |

### 3.1 Permanent NO-GO / Do-Not-Retry Graveyard

Reopen only with a **changed premise**. At closure the owner records the task, date, SHA, artifact, baseline, shape, threshold, delta/uncertainty, failure mechanism and retained default. Preserve the negative receipt and block unchanged retries.

| Technique | Verdict & mechanism | Receipt |
|---|---|---|
| Own-harness RL (Qwen4) | NO_GO −8.00 pp (79→67/150), CI [−14.67, −1.33] | EIR@77d393b54 |
| GateSight Qwen4 keep=0.5 | DROP 44/60; uniform eviction loses UUID lookup | EIR@dec5afa90 |
| GateSight on pre-v14.2.1 build | −74.4% DFlash2 tg64, 418/512 parity | EIR@83ce4e54b |
| PHOTON V3 long-ctx | DROP_KLD_GATE | EIR@232770fe7 |
| Looped-Qwen3.8 K0 native port | DEFER (no +2 pp, no 1.20×) | EIR@4d1724a11 |
| CFI-1 cache-friendly injection / MF-RR-1 runaway retry | KEEP_DEFAULT_OFF | EIR@9597b44bd / EIR@b8bf17dbe |
| CoPrune k=7 optimistic per-token proxy | mean KLD 0.094121 vs 0.005, 6/6 changed | H/`speculative-decoding.md`, EIR@1702879eb |
| ZE-tree | 4/18 exact tape rows, 551 mismatches | EIR@f084abf94 |
| AquaKV / LoD / ChunkKV c=10 / FAKV cross-layer | R² .6175/.4265 < .80; 6/16 layers; loses to SnapKV; NO_GO | EIR@e87217f0e, EIR@30d5a1620, EIR@724be7234 |
| ESPA/Tundra dynamic expert cache | proxy replay transfer 135.68→152.44 GB, modeled path 46.75→61.50 ms/token | EIR@b6c2e5d2c |
| Domain grouping at W=2 | 15.4% < 20% | EIR@0ac58d9a5 |
| `:8074` mmap | 14.769 vs 15.286 tok/s no-mmap | EO@2dd981124 |
| Frontdoor thinking-off | 83.6% → 60.0% | EO@69ca1fc30 |

---

## Section 4 — Enforceable Stack Maintenance, Anti-Staleness & Model-Retirement Policy

Every event below needs one **review record** appended to §4.5: UTC `reviewed_at`, reviewer, event type, stable event ID, scoped role/model revision + artifact digest, kernel commit/store manifest, architecture/quant/cache ABI, hardware and measurement era, changed predicates, decision, owner task and immutable evidence links. A date bump alone proves nothing.

### (a) Research Intake Stage 4 update contract

- [ ] Intake owner, in the filing change: reconcile approved P/M/K/D mapping against `research/intake_index/part-*.yaml` IDs and existing owners; dedupe re-encounters.
- [ ] Every new dormant trick or monitor adds/updates a §3 row (trigger metric + denominator, blocker, rights/firewall, next cheap test, artifact).
- [ ] Every NO_GO/DROP adds a §3.1 row keyed by technique + target + configuration + failure mechanism.
- [ ] Bump **Last Verified** and add a §4.5 record. When a predicate fires, link an existing task or create one bounded owner task. Never infer budget release. Stage 3 proposals alone do not count.

### (b) Model-swap, kernel-cutover & rollback PR gate checklist

- [ ] §0(A) A1–A11 pass with receipts attached or a scoped reason for each inapplicable check.
- [ ] Diff old/new: base, tokenizer/template, quant + tensor layout, context/slots, recurrent/SWA/QSA/MoE/vision geometry, draft taps, placement, ISA, flags.
- [ ] §1.8 checklist ticked for every affected role.
- [ ] §2 levers re-evaluated: drafter (2.1), adapters (2.2), KV scorer (2.3), decision heads (2.4), budgets (2.5), kernel store (2.6). Mark incompatible adapters, cache snapshots and measurements **stale**.
- [ ] §3 triggers and §3.1 graveyard rows re-checked for the new geometry.
- [ ] Reconcile EIR master and EO lean `orchestration/model_registry.yaml`, EO `orchestration/launch_manifest.yaml`, `docs/reference/kernel-manifests/`, store identities and rollback anchor. Update affected manifest rows and serving configs in the same commit, check exclusions and every champion presence gate, resolve pending folds and validate the whole candidate on CPU and GPU. Regenerate `live_lineup.json`.
- [ ] Operator approval + EO `scripts/ci/check_runtime_wiring.py` and `scripts/server/stack_drift_check.py` evidence against clean `origin/main` (live argv and configuration). A source build or symlink name never proves cutover.

### (c) Periodic model-retirement & disk-reclaim sweep

Run at each major fold/cutover or monthly, whichever is first. **Delete only after custody archive** (sha256 + provenance row recorded, rollback anchor confirmed not to reference it).

- [ ] Retired GGUFs (no registry role, not a rollback anchor, e.g. pre-Qwen4 frontdoor quants).
- [ ] LoRAs beyond the registered rollback chain (DM-LoRA keeps v5 live + v4/v3 rollback per registry).
- [ ] imatrix / calibration dumps whose base model is retired.
- [ ] Templates under `/mnt/raid0/llm/tmp/` referenced by no live argv (after the `:8074` migration OPEN GAP closes).
- [ ] Stale `orchestration/derived/live_lineup.json` (regenerate, don't hand-edit).
- [ ] Superseded kernel builds in `/mnt/raid0/llm/kernels/builds/` not referenced by `kernels/production/**`, the kernel manifests, or the rollback anchor; offline builds such as `/mnt/raid0/llm/tmp/llama_build_mmid_aimd/` once their row closes.
- [ ] Record reclaimed bytes and archived digests in the §4.5 review record.

### (d) Advisory lint hook specification (proposed; **not installed**)

- **Name:** `scripts/handoffs/model_runbook_review.py` (proposed, does not exist yet). Pre-commit + CI.
- **Plumbing:** reuse only the diff-reading pattern of `scripts/handoffs/belief_capture_check.py` (lines ~418-494): preserve the active Git index env, compare staged blobs against HEAD/empty tree and merge parents, support `--commit` and `--range A..B`, parse NUL-delimited name-status incl. both rename sides. No network, no writes, no serving probes, no belief machinery.
- **Triggers:** changes to EIR master or EO lean `model_registry.yaml`/`launch_manifest.yaml`, tracked `kernels/production/**` (incl. symlinks), kernel-manifest promotion records, Stage 4 shard/filing additions or updates, and newly added NO_GO/NO-GO/NO GO/DROP verdicts in `handoffs/` (case/separator-normalized, incl. decorated forms like `DROP_KLD_GATE`; exclude unchanged moves by stable task ID + normalized content).
- **Check:** the staged or target runbook blob must add a matching §4.5 record (valid UTC timestamp, reviewer, scoped disposition or justified no-impact). Every trigger matched, not one per commit.
- **Exit codes:** advisory default exit 0 with explicit messages (incl. "cannot verify"); optional CI strict mode exit 1 = missing review, 2 = unverifiable input.
- **Cross-repo:** EO/EIR hooks emit a pending event keyed by repo + blob digest; release CI reconciles it against a root review. Deployment emits the same event for resolved store digest changes without a Git diff, including rollbacks.
- **Must not break vidya-belief-quarantine:** independent of `index_state.py`; never invoke the index writer, cite-check or any probe; leave the `vidya-belief-quarantine` entry in `handoffs/active/holds.yaml` untouched.

### 4.5 Review log

| reviewed_at (UTC) | reviewer | event | scope | disposition | evidence |
|---|---|---|---|---|---|
| 2026-12-29T12:52Z | S2 cross-family synthesis | RUNBOOK-INIT | all roles, baseline SHAs in header | initial canonical policy synthesized from 4-pillar cross-repo audits (`epyc-root@7c94658a3`, `EO@3b3bb0b93`/`5c628d17c`, `EIR@c973d4f25`, `llama.cpp@3c53936fc`/`afb3717a1`) | `epyc-root@7c94658a3`, `EO@5c628d17c`, `EIR@c973d4f25` |
| 2026-12-29T12:55Z | S0 personal audit (Gemini/Neon) | RUNBOOK-AUDIT-1 | full 340-line verification vs `/proc`, `llama.cpp-experimental`, `EO`, `EIR` | verified zero localAI sandbagging & 12/12 kernel env vars in source; corrected `:8000` live cwd & `:8197` GPU0 label; added GPU DFlash2 `n-max {7,8}` sweep, `task_rate_qph`/`goodput_qph` mandate, same-trunk uncensored 3–5 min fast-path, unified multi-role `DeterministicToolRegistry` + DM-LoRA v6 policy, MOBIUS native `llama.cpp` parity rule, and immutable evidence refs | `/proc` live argv/env, `llama.cpp-experimental@{3c53936fc,afb3717a1}`, `EO@5c628d17c`, `EIR@c973d4f25` |
| 2026-12-29T12:58Z | S2 (antigravity-cpu-v12) | GAP1-BUILD-STORE-CONTRACT | `scripts/build/build_store.sh`, `tests/test_ch28d_build_store_recipe.py`, §2.6 | CLOSED `EXAMPLES` + `llguidance` + stale `--src` build-store OPEN GAPs: wired `-DLLAMA_BUILD_EXAMPLES=ON`, auto-detected fail-closed `-DLLAMA_LLGUIDANCE=ON -DLLAMA_LLGUIDANCE_SOURCE_DIR=/mnt/raid0/llm/kernels/inputs/llguidance-v1.0.1-d795912/src` (`--llguidance-dir` override + vendored rust-1.99.1 PATH + offline cargo), and explicit clean `--src` requirement; preserved CPU `-DGGML_IQK_FLASH_ATTENTION=ON` | `bash -n`, `--dry-run gpu/cpu`, `tests/test_ch28d_build_store_recipe.py` (19/19 PASS, `ruff` clean), `index_state.py --check --strict-go-fold` (0 problems) |
| 2026-12-29T13:04Z | S3 (antigravity-s3-orch) | GAPS-2-3-4-CLOSURE | `zero_gemma` runtime guard, `:8074` DS41F `sha256` template pin, `launch_manifest.yaml`, `fast_worker_gate.tau=0.78`, `live_lineup.json` | CLOSED Gaps #2/#3/#4: wired fail-closed `ZeroGemmaViolationError` across validator/launcher/review-plane loader (preserving `embeddinggemma` embedder exemption); installed immutable `/mnt/raid0/llm/models/chat-templates/sha256/60aced6fb4e8...jinja` (`0444`) and removed `/mnt/raid0/llm/tmp/` from `allowed_tmp_paths`; reconciled `tau=0.78` + `served_template_sha256` across EO & EIR; cleaned `launch_manifest.yaml` and regenerated `live_lineup.json` (`status=ok ports=8 drift=0`) | `EO@a61128866`, `EIR@f6bbdf26c`, `171/171` pytest + `ruff` + `check_runtime_wiring.py --eir-repo` 4/4 PASS |
| 2026-12-29T13:05Z | S2 (antigravity-cpu-v12) | BUILD-TOOLCHAIN-NINJA-CCACHE | `scripts/build/{build_store,build_cpu_dev}.sh`, `tests/test_{ch28d_build_store,build_cpu_dev}_recipe.py`, §2.6 | Integrated `2e60479ef5` onto `d38286c6e`: added `-DGGML_CCACHE=OFF` to store builds, `-G Ninja` + `ninja` guard on CPU store builds (`99.6s -> 44.38s` byte-identical), fail-closed `--prev-ui-dist` / `PREV_CHAMPION_UI_DIST`, and dev-only `build_cpu_dev.sh` (Ninja + ccache); preserved all `d38286c6e` `EXAMPLES=ON` + vendored `llguidance` + `--src` guards | `bash -n`, `--dry-run gpu/cpu`, recipe pytest (`test_ch28d_build_store_recipe.py` + `test_build_cpu_dev_recipe.py` 26/26 PASS), `ruff`, `index_state.py --check --strict-go-fold` (0 problems) |
| 2026-12-29T13:51Z | S3 (antigravity-s3-orch) | ORCAROUTER-27B-PROMO-AND-DET-TOOLS-AB | `:8083` (`coder_escalation`/`architect_critic`), `_DIRECT_DET_ROLES`, `json_query`, `live_lineup.json` | Promoted `bartowski/orcarouter_Qwen3.8-27B-Uncensored-Q8_0.gguf` (`sha256:99bdffce...`, rev `87d37daf...`, rollback anchor `Qwen3.8-27B-Q8_0.gguf` preserved, `PID 3575110`, `187.60 t/s`, DFlash2 `0.689` acc / `5.82` mean len) into EO & EIR registries + `launch_manifest.yaml` + `stack_priors.yaml` + `live_lineup.json`; excluded `:8083` from `_DIRECT_DET_ROLES` per live 35-item A/B NO-GO (2.15x checkpoint tax) and tightened `json_query` schema/coercion/hints (`:8070` `-52.2%` think tokens) | `EO@df8eb5543`, `EIR@77f378257`, `238/238` pytest + `ruff` + `check_runtime_wiring.py --eir-repo` 4/4 PASS, `/mnt/raid0/llm/tmp/ab_8070_8083_det_tools_20261229.json` |
