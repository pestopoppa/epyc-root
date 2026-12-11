# 2026-12-11 — S3 Orchestrator / Harnessing (`antigravity-s3-orch`)

## Overnight Ex-AutoPilot GPU Harness & Orchestrator Sprint

### Phase 1: Bucket A2 Deterministic Guards Rollout + Phase 2 Staging (Cool Node 3 `72-79`, ZERO GPU)
- **`epyc-orchestrator@f6f386f9`** (`test(bucket-a2): fix stale peek arity test & add live host guard verification`, `82 passed`, `ruff` clean):
  - Fixed stale 4-arg `peek(1, 2, 3, 4)` arity test in `tests/unit/test_repl_tool_arg_validation.py` (`peek` gained 4th positional `length` in `2de09d6c`, unblocking the earlier Bucket A1 hold on `repl_tool_arg_validation`).
  - Added live container verification in `tests/unit/test_bucket_a2_host_guards.py`: `repl_child_lane` applies seccomp, `NoNewPrivs`, RLIMITs (`2 GiB` `RLIMIT_AS`), and Landlock unskipped; `control_token_neutraliser` defaults cleanly to `warn` mode; `tool_process_cpu_pin` verified live (`os.sched_setaffinity`).
- **`epyc-orchestrator@1c41b309`** (`feat(security): wire Bucket A2 RuntimeHooks into live tool & REPL dispatch`, `136 passed`, `ruff` clean):
  - Wired `RuntimeHooks` (`tool_output_envelope`, `tool_output_attest_canary`, `tool_preexec_gate`) into live `ToolRegistry`, `TOOL`/`CALL`, and direct REPL builtin dispatch with strict request-local isolation, structured-return preservation, and 100% default-OFF no-op invariant (`tests/unit/test_runtime_hooks_live_wiring.py`).
- **`epyc-orchestrator@e16a5720`** (`features(v12-rollout): enable 9/10 Bucket A2 guards & unblock repl_tool_arg_validation`, `271 passed`, `ruff` clean):
  - Fixed `src/flag_env.py` `AUTOPILOT_*` production wave env lookup (`specs[0].env_var` instead of `key[len("ORCHESTRATOR_"):]`).
  - Enabled **23/23 Bucket A1 + 9/10 Bucket A2 = 32/33** verified deterministic guards in `src/feature_waves.py` & `orchestration/runtime_flags.spec.yaml` (`runtime_flags_drift.py --strict` hermetic `0` drift; Bucket B `13` & Bucket C `149` untouched default-OFF).
  - **Explicit hold (`1/10`):** `autopilot_speed_physical_bound` held OFF because `test_ap72_speed_ceiling_table::test_table_matches_stack_priors_measured_values_and_slots` flags stale `47.79 t/s` ceiling vs `113.78 t/s` v12 `stack_priors` for `qwen3.8-27b-q8_0`.
- **Phase 2 live GPU harness staging (`/mnt/raid0/llm/tmp/s3-phase2-prep/`):**
  - Built `PHASE2_RUNBOOK.json`, `wait_rocm0_hbm_cool.sh` (direct sysfs `0000:43:00.0` `hwmon6/temp3_input` `<= 75°C` MI210 HBM thermal gate), `reload_api_8000.sh` (strictly pinned to cool Node 3 `72-79`), 10 self-verifying frozen coding tasks, and all Phase 2 live A/B probe runners (`RTE-LOG-1`, `ORCH-SPECIAL-TOKEN-DEFANG-1`, `TOOLCALL-PARSE-CLIENT-AB`, `STREAM-DEGEN-GUARD-AB`, `PREFIX-CACHE-LAYOUT-AB`, `UFH-CLIENT-SPIKE-1` Part 2 + `HARNESS-QWEN4-PROPERTY-ARMS-1`, `UFH14-B1h`). Ready to launch Phase 2 on `:8070` (`ROCm0`) the instant S1 releases `ROCm0`.

### Phase 2 Batch 1: Stack Bringup (`:8070` `ROCm0` + `:8000` `72-79`) & Live Runtime Verifications
- Brought up `:8070` (`Qwen4-35B-A3B-Q8_0`+MTP on `ROCm0` `0000:43:00.0`, `v12 fdfabc802`, `48°C` HBM) via `--only frontdoor` (`:8074` DS41F kept PAUSED) and fast-forwarded/reloaded `:8000` (`v12-deploy-orchestrator@963f0f3c`, `32/33` Bucket A1+A2) strictly on cool Node 3 `72-79`.
- **`CT-19-INJPOLICY-RELOAD` (`[x]` CLOSED):** live post-reload check confirmed `DOCUMENT_BODY_INJECTION_POLICY_DEFAULT == 'warn'`, `production_injection_scanning == True`, flagged fixture warning emitted (`epyc-inference-research@96ba01290`).
- **`RTE-LOG-1` (live check PASS):** `prompt_layout_live_check.py --json` passed (`verdict=pass`, `n_problems=0`, `blocks[]` + `prompt_tokens=2768` + `cached_tokens=719` + `sources={benchmark:2}`, `unlabelled_source=0`; `epyc-inference-research@96ba01290`).
- **`ORCH-SPECIAL-TOKEN-DEFANG-1` (live Qwen4 confirmation PASS):** `/tokenize` verified single-token special IDs on `Qwen4-35B-A3B`, `SpecialTokenDefanger` emitted `0` control IDs (`pass=true`), live `:8000` chat safely handled injection payload (`epyc-inference-research@96ba01290`).

### Phase 2 Task 4: `UFH-CLIENT-SPIKE-1` Part 2 (OpenCode on `Qwen4-35B-A3B-Q8_0`+MTP)
- Receipt: `epyc-inference-research@0815da114` (`data/s3-phase2-20261211/UFH-CLIENT-SPIKE-1.{json,md}`).
- Results: `10/10` (`100%`) resolved (`9/9` clean, `1` `parser_kv` resolved before `client_rc=1`), `100%` tool-call validity (`138/138` clean, `0` schema mismatches / arg leaks), `100%` `SKILL.md` loaded/adopted, **`96.84%` prefix-cache hit rate**, `15.63s/task` mean wall, `ROCm0` HBM `43->65°C` (`pi_status: not_installed`).

### Phase 2 Task 5a: `HARNESS-QWEN4-PROPERTY-ARMS-1` Property 1/3 (`reasoning_replay`, 3 seeds × 10 tasks × 2 arms)
- Receipt: `epyc-inference-research@a24786be8` (`data/s3-phase2-20261211/HARNESS-QWEN4-PROP1-reasoning_replay.json`).
- Results: `replay_on` (`n=25` clean: `96.0%` resolved, `100%` tool validity `344/344`, `96.26%` cache, `22.84s/task`) vs `replay_off` (`n=23` clean: `95.65%` resolved, `100%` tool validity `783/783`, `99.15%` cache, `37.27s/task`); paired `n=20` **`resolved_delta_pp = 0.0 pp`** -> **`CLOSED (<=20pp)`** (`replay_on` is `1.63x` faster with `2.28x` fewer tool calls; `ROCm0` HBM `56->58°C`).

### Phase 2 Task 5b: `HARNESS-QWEN4-PROPERTY-ARMS-1` Property 2/3 (`edit_format`, 3 seeds × 10 tasks × 2 arms)
- Receipt: `epyc-inference-research@91f1cb16f` (`data/s3-phase2-20261211/HARNESS-QWEN4-PROP2-edit_format.json`).
- Results: `single_edit` (`n=26` clean: `92.31%` resolved, `100%` tool validity `1040/1040`, `99.22%` cache, `46.65s/task`) vs `multi_edit` (`n=23` clean: `100.0%` resolved, `100%` tool validity `358/358`, `96.98%` cache, `18.55s/task`); paired `n=20` **`resolved_delta_pp = +5.0 pp`** -> **`CLOSED (<=20pp)`** (`multi_edit` is `2.51x` faster with `2.91x` fewer tool calls; `ROCm0` HBM `58->63°C`).

### Phase 2 Task 5c: `HARNESS-QWEN4-PROPERTY-ARMS-1` COMPLETE & `[x]` CLOSED (`tool_set` + combined 180-run readout)
- Receipt: `epyc-inference-research@6c4dc27f8` (`data/s3-phase2-20261211/HARNESS-QWEN4-PROPERTY-ARMS-1.{json,md}` + `PROP3-tool_set.json`).
- `tool_set` (`n_pairs=20`): `default_tools` (`100%` resolved, `100%` validity `774/774`, `100%` SKILL, `33.76s`) vs `minimal4` (`100%` resolved, `100%` validity `1437/1437`, `68%` SKILL, `48.98s`) -> `0.0 pp` delta (`CLOSED <=20pp`; `ROCm0` HBM `63->53°C`).
- **Combined 3-property verdict:** `reasoning_replay` (`0.0 pp`), `edit_format` (`+5.0 pp`), `tool_set` (`0.0 pp`) — **ALL CLOSED (`<= 20 pp`)**, no `>=30`-task extension required. Flipped `[x]` on `HARNESS-QWEN4-PROPERTY-ARMS-1`.

### Phase 2 Task 6: `PREFIX-CACHE-LAYOUT-AB` COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@8832a3826` (`data/s3-phase2-20261211/PREFIX-CACHE-LAYOUT-AB.{json,md}`).
- Results (`n=30` paired 4-turn tasks / `120` turns per arm, `0` errors, `ROCm0` HBM `71->78->74->72°C` via 5s auto-cool gate): baseline `27.23%` (`7.42s/task`) vs treatment `27.24%` (`7.87s/task`), paired delta `+0.0047 pp` (`95% CI [-0.0004, +0.0111] pp`) -> **`INCONCLUSIVE / KEEP OFF`**.

### Phase 2 Task 7: `STREAM-DEGEN-GUARD-AB` COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@e52d8133c` (`data/s3-phase2-20261211/STREAM-DEGEN-GUARD-AB.{json,md}`).
- Results (`n=300` streamed reqs/arm = `600` total, `ROCm0` HBM `57->80->75->73°C` via 5s auto-cool gate): stress tokens `56,248 -> 2,989` (`-94.7%`, `53,259` saved; `52 -> 0` `length`-capped loops), overall wall `3.79s -> 3.22s` (`-15.2%`), **`0` false aborts** across `150` normal requests -> **`GO — KEEP DEFAULT-ON`**.

### Phase 2 Task 8: `TOOLCALL-PARSE-CLIENT-AB` COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@b9e25e607` (`data/s3-phase2-20261211/TOOLCALL-PARSE-CLIENT-AB.{json,md}`).
- Results (`n=120` client tool calls/arm = `240` total, `ROCm0` HBM `72->69->63°C`): `120/120` (`100.0%`) valid & schema-matched in both arms, `0` invalid JSON, `0` arg leaks, `0` false retries -> **`SAFE / ZERO REGRESSION`**.

### Phase 2 Task 9: `UFH14-B1h` (`provisional_answer` paired A/B) COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@60a2a3957` (`data/s3-phase2-20261211/UFH14-B1h.{json,md}`).
- Results (`n=14` paired REPL tasks, `max_turns=3`, `ROCm0` HBM `63->75->70°C`): `provisional_rescued=0`, `terminal_final_rate 100.0% -> 78.6%` (`-21.4 pp`), `schema_valid_accuracy 62.5% -> 12.5%` (`-50.0 pp`), mean latency `3.26s -> 4.67s` (`+43.6%`) -> **`DO NOT ENABLE (keep default-OFF)`**.

### Phase 2 Task 10: `UFH14-B-8` (`ORCHESTRATOR_PREFIX_STABLE_ORDER` live REPL A/B) COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@c362a21dc` (`data/s3-phase2-20261211/UFH14-B-8.{json,md}`).
- Results (`n=8` paired `frontdoor:repl` tasks, `ROCm0` HBM `69->72->65°C`): baseline `85.7%` acc / `2.89s` vs `PREFIX_STABLE_ORDER=1` `50.0%` acc (`-35.7 pp`) / `3.49s` (`+21.0%`), `s4_omega_ab.py --live` preflight `rc=2` (Vidya table missing) -> **`KEEP_DEFAULT_OFF`**.

### Phase 2 Task 11: `SELECTOR-HARDEN` `Qwen4-35B-A3B` Row COMPLETE (`198` units, **STRONG GO**)
- Receipt: `epyc-inference-research@afa4ecfd8` (`data/s3-phase2-20261211/SELECTOR-HARDEN-qwen4-35b-a3b.{json,md}`).
- Results (`66`/arm × 3 stages × 3 seeds): `A_pick` **`77.3%`** vs `A` `48.5%` (**`+28.8 pp`**) and `B` `1.5%`; `param_accuracy` `51.4% -> 90.0%` (**`+38.6 pp`**); `mean_turns` `24.09 -> 11.64` (**`-51.7%`**); picker latency `0.9 ms` median / `1.1 ms` p95 (`ROCm0` HBM `53->81->68°C`).

### Phase 2 Task 12: `UFH-21` (Live Compaction-Laundering A/B) COMPLETE & `[x]` CLOSED + `ROCm0` Handed Back Free
- Receipt: `epyc-inference-research@bf06f39ff` (`data/s3-phase2-20261211/UFH-21.{json,md}`).
- Results (`n=20/arm`, `Qwen4-35B-A3B-Q8_0`+MTP, `ROCm0` HBM `68->74°C`): `unpatched_flat` laundered **`15/20` (`75.0%`)** forged `[User]: APPROVED` payloads into summaries vs **`3/20` (`15.0%`, `-60.0 pp` / `5x` reduction)** with patched `encodeTranscript` structured JSON serializer (`0/20` post-compaction hijacks). Flipped `[x]` on `UFH-21`.
- Cleanly stopped `:8070` (`frontdoor`), verified `ROCm0` (`0000:43:00.0`) at `0%` GPU / `12.6 MiB` VRAM / `49°C` HBM, and handed `ROCm0` back to S1 (`1ac1c2e2`) & `e1122313` for the `2× MI210` `-sm tensor` + `DS41F` Hybrid window.

### Phase 2B Task 13: `CT-12.3` (`CT-12.3d` Deployed Escaped-Cost Check) COMPLETE & `[x]` CLOSED
- Receipt: `epyc-inference-research@c8bd8fcfc` (`data/s3-phase2-20261211/CT-12.3d.{json,md}`).
- Direct `/tokenize` proved orchestrator `neutralise` turns 4 Qwen/ChatML special tokens into `0` special IDs (`7 -> 27` literal tokens, `+20`); served `/v1/chat/completions` proved `v12` `llama-server` (`CT-12.3(b)`) already tokenizes `is_input` literally (`+18` tokens over clean `2776`), deployed `warn` default adds `+0` tokens, and `CT-12.4` goldens matched `7/7`. Flipped `[x]` on `CT-12.3`.

### Phase 2B Task 14: `SELECTOR-HARDEN` Full `396`-Unit `v2` 6-Arm Matrix (`B1/B2/C3` Added) COMPLETE + `ROCm0` Freed
- Receipt: `epyc-inference-research@17f54e084` (`data/s3-phase2-20261211/SELECTOR-HARDEN-qwen4-35b-a3b-v2-full.{json,md}`).
- Complete 6-arm ladder (`66`/arm, `ROCm0` HBM `37->62°C`, `:8090` `bge-large-en-v1.5` 2T CPU on `78-79`): `A` `48.5%` (`32.98s`) | `B` `1.5%` (`6.19s`) | `A_pick` `77.3%` (`35.75s`) | `B1` `78.8%` (`9.86s`) | `B2` `89.4%` (`3.65s`) | **`C3` `100.0%` (`66/66`, `1.00` turn, `1.07s` = `30.8x` speedup & `+51.5 pp` over `A`, `100.0%` param_acc)**.
- Cleanly stopped `:8070` (`ROCm0`) and `:8090` (`bge`), verified `ROCm0` at `0%` GPU / `12.5 MiB` VRAM / `54°C` HBM, and notified `e1122313` + S1 (`1ac1c2e2`).

### 2026-12-11 — Harness Flag Promotions, Thermal-Safe EIR Registry, & Stage-4 Wave 1 (`UFH14-TOOLS-AA-POWER-GATE-1`, `SEC-GGUF` Part 1)
- **Harness flag promotions (`epyc-orchestrator@cbbcf5ec`, `180 passed`, `ruff` clean, `runtime_flags_drift.py --strict` 0 drift):** Promoted `SELECTOR-HARDEN` (`repl_embedding_pool` + `tool_selector`) in `src/feature_waves.py` & `orchestration/runtime_flags.spec.yaml`; fixed `production_feature_env()` to emit canonical mode-valued env vars (`ORCHESTRATOR_TOOL_SELECTOR=embed`, `ORCHESTRATOR_TOOL_SELECTOR_SHADOW=off`); hardened `EmbeddingToolSelector` with `<=0.5s` bounded timeout, `admission_wait_s=0.0`, and fail-open lexical fallback when `:8090` is unreachable; preserved all `32/33` Bucket A1+A2 guards ON and all negative-A/B flags (`provisional_answer`, `prefix_stable_order`, `prompt_stable_prefix`, `history_append_only`, `tool_output_bound`, `autopilot_speed_physical_bound`, `tool_selector_shadow`) strictly OFF. (`UFH-21` structured serializer remains in `/mnt/raid0/llm/harness/opencode`; orchestrator `compaction_failed_action_ledger` + `control_token_neutraliser` remain ON.)
- **Thermal-safe master registry (`epyc-inference-research@16e5ba57b`):** Pinned `architect_general` (`DS41F 468B`) to cool Nodes 2+3 (`CPU_32T_COOL_DISJOINT` `48-63,80-95`, `--cpunodebind=2,3 --interleave=2,3`, `0 GiB` on `Node 0/1`), pinned single primary `:8090` `bge-large` (`2T`) embedder to cool Node 3 `72-79`, and staged optional `rocm1_dynamic_moe_cache` (`--moe-cache-mib 46080`) and `2x MI210` `Q38FN 125B` (`-sm layer` / `-sm tensor`) profiles.
- **`UFH14-TOOLS-AA-POWER-GATE-1` (`[x]` CLOSED, `epyc-inference-research@d00bff865`, `19 passed`, `ruff` clean):** Added empirical A/A discordance `d` (`>=2` identical-arm reruns) + exact two-sided McNemar 80%-power (`alpha=0.05`) fail-closed `INSUFFICIENT_POWER`/`UNDERPOWERED` gate (exit `3`) to `scripts/benchmark/ufh14_tools1_ab_driver.py`.
- **`SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1` Part 1 (`epyc-orchestrator@76b64c3b`, `25 passed`, `ruff` clean):** Added `st_ctime_ns` to `src/registry/artifact_integrity.py` stat fingerprint + restored-`mtime` 2-byte tamper & legacy-entry re-hash unit tests (Part 2 `gguf_security_gate.py --base` in progress).
- **`COLAB-PHOTON-KV-COMPRESSOR-27B-1`:** Appended 2026-12-11 operator defer ruling to `handoffs/active/colab-training-program.md`.

### 2026-12-11 — Dec 11 Stage-4 S3 Slice COMPLETE (4/4 `[non-inference]` Boxes Closed)
- **`EVL14-NOISE-FLOOR-RATCHET-AND-FIRED-DELTAS-1` (`[x]` CLOSED, `epyc-orchestrator@8e6bf125`, `115 passed`, `ruff` clean):** Fail-closed live exact McNemar / `target_delta > aa_noise_floor` admission gate, RRSI best-ever score ratchet, per-item `fired` bit & fired-item deltas, rejection-only null-calibrated futility early stop, and seeded A/A Monte Carlo null sim (`0/1,000` false admissions `<= alpha=0.05`).
- **`SEC-GGUF-CTIME-AND-LEXOTOMY-DIFF-1` (`[x]` CLOSED, `epyc-orchestrator@76b64c3b` `25 passed` + `epyc-root` `137 passed`, `ruff` clean):** Added `st_ctime_ns` to launch stat fingerprint (catching 2-byte in-place restored-`mtime` tampering) + clean stdlib+NumPy Rule 7 control/role token row diff in `scripts/utils/gguf_security_gate.py --base` (incl. `Q6_K`).
- **`UFH14-TOOLS-AA-POWER-GATE-1` (`[x]` CLOSED, `epyc-inference-research@d00bff865`, `19 passed`, `ruff` clean; closed in `epyc-root@46d4bde72`).**
- **`AKX-PRECISION-CONTRACT-AND-COVERAGE-AUDIT-1` (`[x]` CLOSED, `epyc-root`, `48 passed`, new files `ruff` clean):** Filed `docs/reports/akx-precision-contract-audit-2026-12-11.md`, added `scripts/kernel/akx_contract_audit.py` + opt-in `champion.py receipt` binding + deterministic contract/edge/mutant/stream-mutation canary tests (`op-ak-hold` untouched, zero loop launch).

### 2026-12-11 — Thermal-Safe Production Stack Configs Staged (`epyc-orchestrator@15f627f1`, ZERO Live Launches)
- **`epyc-orchestrator@15f627f1` (`182 passed, 1 skipped`, `ruff` clean, `placement_feasibility` `topology_hash=e98d3fcf`, synced to `epyc-inference-research@16e5ba57b`):**
  - Pinned `architect_general` (`DS41F 468B`) strictly to cool Nodes 2+3 via `CPU_32T_COOL_DISJOINT` (`48-63,80-95`, `32T`, class `half`) + `numactl --cpunodebind=2,3 --interleave=2,3` (zero cores on thermally constrained Node 0/1 `DIMMA-F`, disjoint from `GPU_Q2_LANE` `64-71` and Node 3 `72-79`), with model prewarm & pre-evict also scoped to Nodes 2+3.
  - Pinned `:8000` uvicorn and single primary `:8090` `bge-large` (`2T`) embedder strictly to cool Node 3 `72-79` (`numactl --cpunodebind=3 --membind=3`, `HIP_VISIBLE_DEVICES=-1`); removed 6-port `:8091..8095` fan-out.
  - Wired optional dry-run command-builder helpers in `scripts/server/stack_commands.py` for single-GPU `ROCm1` dynamic `--moe-cache-mib 46080` (`DS41F 468B`, exclusive with `architect_critic`) and `2x MI210` `Q38FN 125B` (`-sm layer` & `-sm tensor` with `GGML_CUDA_ALLREDUCE=internal`).
  - **Operator pre-launch thermal/ops notes:** (1) Check `numa_maps` on first DS41F bring-up because `interleave=2,3` is non-strict if Node 2/3 page cache is occupied (DS41F needs ~234 GiB/node across Nodes 2+3); (2) pull `epyc-inference-research@16e5ba57b` into `/mnt/raid0/llm/epyc-inference-research` before invoking optional profile builders against the canonical clone path; (3) `32T` DS41F throughput is unmeasured.
- **Hardware check:** ZERO `llama-server` / `:8070` / `:8074` / `:8090` processes started; `/mnt/raid0/llm/harness/opencode` UFH-21 fork diff preserved intact.
