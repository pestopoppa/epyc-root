# 2026-12-10 — S3 Orchestration / SSOT Session (`antigravity-s3-orch`)

## Post-Reboot 2× MI210 `v12` Stack + Bucket A1 Rollout (Step 8 & Step 9 PASS)

Executed operator-authorized post-reboot rollout on top of sealed `production-consolidated-v12` (`fdfabc802` / `b11498`, `-DLLAMA_LLGUIDANCE=ON`, `epyc-root@dc9d8d2d7`):

### 1. Commits Pushed (`origin/main`)
- **`epyc-inference-research@49be12198`:** Master `orchestration/model_registry.yaml` updated for 2× MI210 `v12` (`frontdoor` `Qwen4-35B-A3B-Q8_0`+MTP on `ROCm0`/`NUMA 1`, dynamic `ROCm1`/`NUMA 2` tenants `architect_critic` & `worker_vision`, `architect_general` `DeepSeek-V4.1-Flash-1017-MXFP4` on EPYC 96T w/ `Qwen3.8-Flash-Next` preserved as fallback). Verified `validate_model_registry.py` (`0` errors) and `check_evidence_durability.py` (`583/583` OK, `0` errors).
- **`epyc-orchestrator@6f31a2df`:** Closed Qwen4 bundle §0 caller-wiring gaps (`docs/design/stack-change-post-v11-qwen4-bundle-20261207.md`): Item B (`ORCHESTRATOR_DECODE_RATE_TIMEOUT`, default-OFF), Item D (`Qwen4-35B-A3B` official sampler `T=1.0, top_p=0.95, top_k=20, min_p=0.0` + `DeepSeek-V4.1-Flash` cards in `orchestration/model_capability_cards.yaml`), and Item G (`ORCHESTRATOR_QWEN4_REASONING_BUDGET`, default-OFF role-scoped budgets). Verified `327/327` pytest PASS, `0` ruff errors.
- **`epyc-orchestrator@591c8fd3`:** Enabled **`22/23` Bucket A1** wired deterministic fixes in `src/feature_waves.py` + `orchestration/runtime_flags.spec.yaml` (`144` rollout/runtime + `394` caller tests PASS; Bucket B `13` & Bucket C `149` strictly untouched). **Held `repl_tool_arg_validation` OFF** with inline explanation (`test_repl_tool_arg_validation::test_missing_and_extra_arguments_keep_python_errors` fails arity check with validation enabled).
- **`epyc-orchestrator@c0c59d1a` + `b8f810c3`:** Staged dual-MI210 `v12` stack topology (`GPU_Q1_LANE` `40-47,136-143` `membind=1` for `ROCm0` `0000:43:00.0`; `GPU_Q2_LANE` `64-71,160-167` `membind=2` for `ROCm1` `0000:23:00.0`, aligned to live `hipDeviceGetPCIBusId`), dynamic `swap-gpu1` isolation, `LLAMA_PLE_PINNED=1` on `frontdoor` (from S1's `+33.3%` d32k decode / `+56.3%` pp32k live probe), and compiled artifacts stamped cleanly against committed `EIR@49be12198`.
- **Step 8 Promotion Gate:** `stack_change_pipeline.py check --run-promotion-gate` **100% GREEN** (`203/203` promotion tests PASS, `placement feasibility OK (topology_hash=e98d3fcf)`, `research_registry_fresh: ok`).

### 2. Step 9 Live Serving Verification (`v12` `b11498-fdfabc802`)
- **Deploy worktree:** `/mnt/raid0/llm/worktrees/v12-deploy-orchestrator` (`b8f810c3`, clean detached worktree leaving shared clones untouched).
- **Official `verify_serving.sh`:** `3 servers checked, 0 with a binary or ggml outside the store` -> **`SERVING VERIFIED`** (checked GPU `v12` `:8070`, CPU `v12` `:8074`, and S1 GPU `v12` `:18352`).
- **`:8070` (`frontdoor`, `Qwen4-35B-A3B-Q8_0` + `mtp-Qwen4-35B-A3B-Q8_0-20261207.gguf` on `ROCm0`/`NUMA 1`):** Loaded in `14.3s`, `98.3%` Node 1 host placement (`12183/12395 MB`), `HIP_VISIBLE_DEVICES=0` & `LLAMA_PLE_PINNED=1` attested in `/proc/897186/environ`, live `/v1/chat/completions` returned `"OK"` (`system_fingerprint: b11498-fdfabc802`). **Running & healthy.**
- **`:8000` (Orchestrator API, `PID 900747`, `8/8` `oom_score_adj=-1000`):** Attested `70` `ORCHESTRATOR_FEATURE_*=1` flags (`22` Bucket A1 ON, `repl_tool_arg_validation=0`) + `ORCHESTRATOR_DECODE_RATE_TIMEOUT=1` + `ORCHESTRATOR_QWEN4_REASONING_BUDGET=1`; live `/v1/chat/completions` (`model: "frontdoor"`) routed through `:8000 -> :8070` and returned `"OK"`. **Running & healthy.**
- **`:8074` (`architect_general`, `DeepSeek-V4.1-Flash-1017-MXFP4` on EPYC 96T CPU `v12`):** Loaded cleanly in `163s` without `--mlock`, passed `verify_serving.sh` + live `/v1/chat/completions` (`b11498-fdfabc802`) + `:8000/health` (`architect_general: ok`), then stopped cleanly so S2 has Nodes 0+3 free for remaining `v12` Pure-CPU showcase matrices (`ROCm1` untouched for S1).

### 3. Follow-Ups Observed During Live Bring-Up
- `architect_general` (`DeepSeek-V4.1-Flash` 501 GB MXFP4) hit `mlock(501 GB): ENOMEM` inside container (wasting `55s` and tripping the `180s` startup wait), and bare `LLAMA_DSV41_SPARSE=1 + GGML_IQK=1` decoded at `0.40 t/s` — follow up with `mlock: false` + `300s` startup wait + S2's verified `v12` pure-CPU MXFP4 env block (`GGML_IQK_MXFP4_ZMM=1`, `GGML_IQK_MXFP4_FUSE_UPGATE=1`, etc.).
- Live-smoke dynamic `ROCm1` slot (`swap-gpu1 architect_critic` / `worker_vision`) once S1 releases `ROCm1`.
