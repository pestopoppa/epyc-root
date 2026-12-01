# Current Campaign State (2026-11-29 Post-Reboot & Reset)

> **Live operational posture.** Historical campaign banners from `2026-07-22` through `2026-10-22`
> are preserved verbatim in [`../archived/2026-11-pre-reset/CURRENT-CAMPAIGN.md`](../archived/2026-11-pre-reset/CURRENT-CAMPAIGN.md).
> Router: [`master-handoff-index.md`](master-handoff-index.md).

## Hardware & Memory-Bandwidth Era (2026-11-29 POST-REBOOT VERIFIED)

- **Host:** AMD EPYC 9655 (96C/192T, NPS4, 12×96 GB Samsung DDR5-5600) + AMD Instinct MI210 (gfx90a, 64 GB HBM2e, ROCm 6.2). BIOS `4.0` (`2026-03-23`).
- **Memory subsystem FIXED (`2026-11-29`):** DDR5-5600 MT/s + DF channel interleaving **ON**.
  - Verified live via [`scripts/session/preflight_membw.sh`](../../scripts/session/preflight_membw.sh) (`/mnt/raid0/llm/tmp/preflight-membw-20261129.json`):
    - **1 NUMA node (24T):** `q0=124.8`, `q1=123.2`, `q2=117.8`, `q3=123.9 GB/s` (was `36.3 GB/s` — **3.16–3.4×**).
    - **Half socket (48T, `0-47`):** `248.8 GB/s` local first-touch / `247.2 GB/s` `--interleave=0,1`.
    - **Whole socket (96T):** **`539.3 GB/s`** local first-touch (`552.1` gemv-2560) vs **`485.9 GB/s`** `--interleave=all` (was `155.4 GB/s` — **3.02–3.47×**).
- **Mandatory rules for this era:**
  - **All pre-2026-11-29 CPU bandwidth/decode/NUMA benchmarks are INVALID for cross-era comparison** — re-baseline first.
  - **Re-test `numactl --interleave=all` vs local/quarter/half placement** (96T `--interleave=all` incurs `-11%` to `-14.5%` STREAM tax vs local first-touch!).
  - **Do NOT reopen DF-interleave / APBDIS / FCLK BIOS investigation.**
  - **`hsmp.py` is retired** (`/dev/hsmp` absent); run `scripts/session/preflight_membw.sh` (fail-closed `>=105 GB/s` 24T, `>=420 GB/s` 96T) before any CPU benchmark.
  - **Thermal guard:** monitor host `DIMMA~F` under sustained DDR5-5600 load (`44–45°C` idle; `85°C` alarm).

## Production Stack & Kernel Posture

- **Production kernel (FROZEN):** `production-consolidated-v10` (`ffc1bac82`, binary `10303`, frozen `2026-09-22`), served from `/mnt/raid0/llm/kernels/production/{cpu,gpu}`. Speech kernels: `whisper.cpp` (`b30737922`), `qwentts.cpp` (`2c1b5182e`).
- **Champion-first kernel push (operator strategy):** Production remains intentionally frozen at `v10` (`ffc1bac82`, `10303`) while compute is dedicated to pushing champion-candidate kernels (`C23` `5b1b1b733` -> `C27-r3` `dc7f6eb49`) toward **70–85% of hardware roofline** across GPU and CPU ops and recovering all stranded/harness-killed high-ROI levers. Promote to `v11` once kernel improvements become marginal (or if consolidation/wiring requires a cutover).
- **Campaign progress (2026-12-01 Checkpoint #38):** **`150` cumulative verified closures (`#142–#150` newly closed)** — Phase 4 Voice (`CS-21..CS-26`) is **`6/6` COMPLETE** (`CS-22` `0.0%` false-cut streaming VAD/EOT); `C27-r3` (`dc7f6eb49`) archived `C24-I8PC-DIRECT-F16-PREFILL` (`KEEP`), `C24-A3B-QUANT-Q81-MULTIROW`, `B5`, `KPF-17.4`, `ASYMSPEC-LOSSLESS-SMOKE` (`STOP_ON_FUTILITY_PILOT_10`), `Inkling-2-Mini` `6182cf594` `INK2_FUSE=1` (`+59.8%`), and `#32346` Wave64 DPP (`31870ac89`), alongside `EV-24`, `EV-14f`, and `NIB2-98`. See [`progress/2026-12/2026-12-01.md`](../../progress/2026-12/2026-12-01.md).
- **Active immediate sequence (2026-11-29 operator-aligned):**
  1. **P0 (DONE):** Fail-closed `scripts/membw/stream` + `scripts/session/preflight_membw.sh` installed and verified (`117.8–124.8 GB/s` 24T, `485.9–539.3 GB/s` 96T).
  2. **P1 (LIVE):** Post-reboot GPU + CPU/NUMA baseline (`v10` vs `C23` + `kernel_env`, `96T` local vs `--interleave=all` vs `48T` half vs `24T` quarter, `NOHUGEPAGE` A/B).
  3. **P2 (NEXT):** Rehabilitate & fold stranded/harness-killed kernel levers (`C15-GV-BW`, `C15-EPI-Q8`, `C16-TOPK-STAGE`, `EXL3-LB1b`, `DRAFT-HEAD-SVD-CPU` + `DRAFTVOCAB`, `LLAMA_KV_PREV_FAST`, `GGML_IQK_FLASH_ATTENTION=ON`, `KPF` prefix-fork, `LSA-CPU-SPARSE`) into `C24+` and attack remaining <70%-roofline ops.
  4. **P3 (PARALLEL):** Rehabilitate declined/purgatory research leads into smoke-testable handoff rows, overhaul the backlog-churn keeper/dispatcher loop for fast token-efficient execution, and fix GitHub CI spam.
  5. **P4 (POST-2ND-GPU / STACK RESHUFFLE):** Lift AutoPilot hold, run `UFH-13`, and systematically sweep the flag-off orchestrator levers once the 2-GPU lineup is finalized.

## Active Holds & Governance Reset (2026-11-29)

- **Held / Quarantined (see [`holds.yaml`](holds.yaml)):** Autonomous `autokernel/loop/` daemon (`op-ak-hold`), unbudgeted legacy Codex/Claude dispatchers (`op-token-dispatcher-restart`, pending lean loop overhaul), `Vidya` belief substrate (`vidya-belief-quarantine`), and `AutoPilot` loop (`autopilot-loop-hold`, until 2nd GPU + model reshuffle + kernel promotion).
- **Hooks:** Consolidated in [`.claude/settings.json`](../../.claude/settings.json) from 30 wired scripts → 9 load-bearing safety guards (zero duplicates, zero PostToolUse log spam).
- **Research intake & non-inference orchestrator work:** High-volume research ingestion continues — converted directly into bounded keeper-schedulable smoke tasks; non-inference orchestrator features may continue landing flag-off for future AutoPilot exploration.
