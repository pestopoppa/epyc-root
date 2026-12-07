# Stack-change package: post-v11 + Qwen4 bundle (2026-12-07)

**Executes at the single post-v11 promotion relaunch. NOT an ad-hoc v10 relaunch.** [no-belief: operator-decision]
Status: filed, not applied. Components: kernel baseline (A) plus six changes (B-G).

## 0. Not ready to enable (checked against `epyc-orchestrator` `origin/main`, 2026-12-07)

| item | gap | needed before the relaunch |
|---|---|---|
| B (decode half) | `resolve_timeout(decode_estimate=...)` has no caller and no toggle | wire `(max_tokens, slot_tps)` at the call site, default off |
| B (prefill half) | UFH14-B1d box holds for one window of corrected `serving_params.doomed` counts | record the window, or operator waives it |
| C | not default OFF: the research registry already declares it, and `docs/reference/calendar-plan-2026-10-25.md` records :8083 on `-b 512 -ub 512` since 10-07 | check live argv and signature; carry forward if present |
| D | `resolve_numa_config_from_cards` has no caller; no official sampler values in the card YAML | migrate callers; add t=1.0, top_p=0.95, top_k=20, min_p=0.0 |
| F | the flag OCRs every page of OCR-required PDFs; no caller passes `table_regions` | wire table-region routing, or operator accepts whole-document fallback |
| G | `apply_reasoning_budget_payload` has no caller and no toggle | wire role-scoped budgets, default off |

## 1. Components

- **A. Kernel:** `champion/llama-cpp@184b8c93f` (Wave 33+34 Super-Champion, PFXC-SAVE-2 #32758/#30137, HARNESS-PHASE-SAMPLER-SEAM-1 `7338cbfc0`). Receipts: MI210 gpu-gate 15/15, ROCm0 56/56 + 55/55, CPU 22/22 + 5,683/5,683 FA, `EIR@9a2a5a0e1`.
- **B. UFH14-B1d** (`1fae1dd0`, `ad09e17c`): derived prefill allowance (Option A) and decode-rate timeout, so slow slots (`-np 8`, ~35 t/s/slot) do not truncate >20k-token reasoning responses.
- **C. UFH14-B4j + KVU-16f** (`epyc-root@ee1dada0a`, STACKCHG-8083BATCH-20261004): `--no-cache-idle-slots`, `-b 512 -ub 512` on :8083. Pool-full contract: [prefix-cache design §3.9](ufh14-b4-prefix-cache-policy-20261003.md); a purged idle slot is not saved to RAM, so its next turn prefills cold.
- **D. KVU-24** (`90c08e04`, `ad09e17c`): move live `NUMA_CONFIG` / launch callers to `orchestration/model_capability_cards.yaml`. Sampler source: HARNESS-QWEN4-SAMPLER-AB-1, `EIR@f431f4287`. MI210: np4 ~60 t/s/slot, np8 ~35 t/s/slot.
- **E. KVU-11c** (`4a5db554`; `qwentts@aca703283` HIP `tts-server`, sha256 `86ae12cbc5aeb9eb3044b077bb662cff4876cf7bb4d18af703fe80cbbfac0925`): native `--threads` on speech v2, retiring `nprocs_shim.so` / `SHIM_NPROCS`.
- **F. EV-26 + PIP02-PADDLE-STACK-ENTRY** (`567446d9`): PaddleOCR-VL for PDF table regions, ODL elsewhere (intent; see §0).
- **G. Qwen4 reasoning budget** (`ad09e17c`): soft `reasoning_budget_tokens`, 4096-8192 interactive/worker, 16384 architect, so `</think>` closes instead of returning empty content.

## 2. Toggles

| item | toggle | default | on |
|---|---|---|---|
| B prefill | `ORCHESTRATOR_DERIVED_PREFILL_TIMEOUT` | off | `1` |
| B decode | none yet (code argument `decode_estimate`) | unused | see §0 |
| C | registry `cache_idle_slots`, `batch`, `ubatch` | declared `false`, 512, 512 | keep |
| D | none (code migration) | legacy wiring | see §0 |
| E | `ORCHESTRATOR_TTS_NATIVE_THREADS`, or manifest `tts_thread_flag: {threads: 16, binary_sha256: <E sha>}` (digest-pinned, preferred) | off / absent | set |
| F | `ORCHESTRATOR_PADDLEOCR_VL_BACKEND` | off | `1` |
| F | `ORCHESTRATOR_PADDLEOCR_VL_URL` (required; a server for the model must be running) | unset | server base URL |
| G | none yet (payload field `reasoning_budget_tokens`) | not sent | see §0 |

F model files, in `/mnt/raid0/llm/models/PaddleOCR-VL-1.6-GGUF/`: `PaddleOCR-VL-1.6-GGUF.gguf`, `PaddleOCR-VL-1.6-GGUF-mmproj.gguf`.

## 3. Pre-flight (from the deploy checkout of `epyc-orchestrator`)

```bash
P="nice -n 19 taskset -c 20-23"
# The local main checkout lacked these commits on 2026-12-07: update it first.
for c in 1fae1dd0 ad09e17c 90c08e04 4a5db554 567446d9; do $P git merge-base --is-ancestor $c HEAD && echo "ok $c" || echo "MISSING $c"; done
$P sha256sum /mnt/raid0/llm/tmp/kvu11c-hip-build-20261207/build/tts-server   # path is under tmp: move to a durable location and re-hash
$P ls -l /mnt/raid0/llm/models/PaddleOCR-VL-1.6-GGUF/
$P grep -n -A4 STACKCHG-8083BATCH /mnt/raid0/llm/epyc-inference-research/orchestration/model_registry.yaml
ps -eo args | grep '[l]lama-server' | grep 8083
$P uv run pytest -q tests/unit/test_resolve_timeout_derived_prefill.py tests/unit/test_qwen4_timeout_and_budget_guards.py tests/unit/test_model_capability_cards.py tests/unit/test_kvu11c_tts_threads_flag.py tests/unit/test_pdf_router_paddleocr_vl.py
```

## 4. Post-relaunch acceptance gates

| item | pass condition |
|---|---|
| A | live binaries report `184b8c93f`; `scripts/registry/stack_change_pipeline.py` check with `--run-promotion-gate` is green |
| B | a long-prompt call shows the derived allowance; a >20k-token response on a ~35 t/s slot ends without timeout truncation |
| C | :8083 argv has `--no-cache-idle-slots -b 512 -ub 512`; first `missed_prefill_share` window recorded under B4a |
| D | launch argv matches the cards for every migrated role |
| E | TTS argv has `--threads 16`; no `LD_PRELOAD` / `SHIM_NPROCS` in its env; GPU smoke produces audio |
| F | a table PDF reports `method=paddleocr-vl` per the §0 decision; a born-digital PDF still uses ODL |
| G | open-ended prompt returns non-empty content with `</think>` closed, per role budget |

## 5. Rollback (one command per item, from the deploy checkout)

`S="uv run python scripts/server/orchestrator_stack.py"`. Env rollbacks assume the variable was exported by the launching shell; remove it from any env file too.

| item | command |
|---|---|
| A | restore the pre-promotion kernel pin, then relaunch (record the pin and command at promotion time) |
| B | `env -u ORCHESTRATOR_DERIVED_PREFILL_TIMEOUT $S reload orchestrator` |
| C | set `cache_idle_slots: true` (batch revert also needs `ubatch` and `vram_non_kv_gib` / `vram_non_kv_ubatch` restored), then relaunch :8083 |
| D | `git revert <caller-migration commit>`, then relaunch |
| E | `env -u ORCHESTRATOR_TTS_NATIVE_THREADS $S reload tts` (if the manifest entry was used, remove it first) |
| F | `env -u ORCHESTRATOR_PADDLEOCR_VL_BACKEND $S reload orchestrator` |
| G | `git revert <wiring commit>`, then `$S reload orchestrator` |

The reload commands have not been exercised for this package.
