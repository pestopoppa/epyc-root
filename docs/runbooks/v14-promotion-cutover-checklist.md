# v14 Promotion & Cutover Checklist (`v14@3be46ad2a`)

Status: LIVE ON v14@3be46ad2a (A1 COMPLETE; AutoPilot PAUSED for A2 solo baselines). Date: 2026-12-26.

**`v13.1` (`b50185a54`) remains LIVE/FROZEN (currently stopped/held) until the operator approves cutover.** All `v14` flags are wired behind default-OFF gates in `epyc-orchestrator/scripts/server/v14_cutover_flags.py` (`8eb21039c`, `86607f9c0`), plus the final Batch A levers below.

## 1. Final Batch A levers
- Batch A `epyc-orchestrator@e197336b4` defines `--prefill-budget-target-ms 150` on `:8070`, `:8083`, `:8074`.
- `LLAMA_SNAPSLOT_CKPT=1` (`e197336b4`) on `:8074`, `:8102`.
- `LLAMA_DFLASH_NP4_NMAX` (guard per `e197336b4`) explicitly held OFF on dense `:8083`.

## 2. Per-port promoted artifact and flag delta
| Port | Role | Promoted `v14` artifact / delta |
|---|---|---|
| `:8070` | frontdoor | Permanent `/mnt/raid0/llm/models/cdopd-qwen4-w5-pure-e23-r32-seed44-f16.gguf` + `/mnt/raid0/llm/models/df2-ft1-w4-scaleup-H-Q8_0.gguf` (`epyc-orchestrator@86607f9c0`, `EIR@f7918d1d2`); `--prefill-budget-target-ms 150`; `LLAMA_GDN_KVBUFFER` documented inert on MI210 |
| `:8083` | architect/coder specialist | `Qwen3.8-27B-Q8_0 + DFlash2-Q8_0` (`EIR@7f1aba0ca`); `--prefill-budget-target-ms 150`; `LLAMA_DFLASH_NP4_NMAX` held OFF |
| `:8074` | DS41F-1214 50G+48T | `--cache-ram 16384`; `2` slots (`slots_by_shape.half=2`); Stage-3 DF2/GPU MoE params; `--prefill-budget-target-ms 150`; `LLAMA_SNAPSLOT_CKPT=1` |
| `:8102` | fast worker | `LFM2.5-1.2B-Instruct-Q8_0.gguf`; `16` slots; `131072` ctx; `LLAMA_SNAPSLOT_CKPT=1` |
| `:8198` | DM-LoRA v3 | `ORCHESTRATOR_DM_LORA_PROFILE=v3`; 5 calibrated per-transition temperatures `1.84 / 3.1112 / 9.78 / 4.3523 / 5.4099`; `fast_worker_gate=enforce@0.80` (`epyc-orchestrator@5993957fe`) |

## 3. Runtime feature defaults & daemon (`epyc-orchestrator@416556e7b`)
- `decision_model_routing_v2: True`.
- 5 Wave CL/CM `worker_fast_*` prod overrides.
- `AP-63`: `AUTOPILOT_EXPLICIT_PARENT_ID=1`.

## 4. Round-1 cutover-bundled operator tasks
- [x] `PROD-3` (2026-12-26 live verified)
- [ ] `ROWFLOW2-SHADOW`
- [ ] `ROWFLOW2-CUTOVER`
- [ ] `UFH14-B4a`
- [x] `UFH14-B1d` (2026-12-26 live verified)
- [x] `UFH14-B4j` (2026-12-26 live verified)
- [ ] `PIP02-PADDLE-STACK-ENTRY`
- [x] `HSF-2` (2026-12-26 live verified)
- [x] `SEC-ART-POST-f` (2026-12-26 live verified)

## 5. Cutover
1. Operator approval recorded. 2. Flip `v14_cutover_flags.py` gates ON per port above. 3. Restart ports with the deltas in section 2. 4. Run section 7 verification.

## 6. Rollback to `v13.1`
1. Flip all `v14_cutover_flags.py` gates back to default-OFF. 2. Restore `v13.1` (`b50185a54`) launch config and models. 3. Restart ports, re-run section 7 against `v13.1` expectations.

## 7. Post-cutover verification
- `python3 scripts/server/stack_drift_check.py`
- `python3 scripts/ci/check_runtime_wiring.py (`epyc-orchestrator@e3a7571e2`)`
(Pin: `HIP_VISIBLE_DEVICES=-1 nice -n 19 taskset -c <cores>`.)
