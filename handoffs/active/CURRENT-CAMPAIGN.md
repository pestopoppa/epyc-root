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
- **Champion-first kernel push (operator strategy):** Production remains intentionally frozen at `v10` (`ffc1bac82`, `10303`) while compute is dedicated to pushing champion-candidate kernels (currently `C27-r6` Wave 9b `339922d77` / `b10873`, permanent CPU+GPU stores assembled at `/mnt/raid0/llm/kernels/builds/{cpu,gpu}-20261201-339922d77-c27r6/`, `35/35` & `18/18` `SHA256SUMS` + `verify_ggml_linkage.sh` + `verify_kernel_store.sh` 4/4 PASS) toward **70–85% of hardware roofline** across pure GPU (`27B`/`35B-A3B`/`Inkling-2-Mini`) and pure CPU (`Q38FN`/`DS41`; hybrid MI210 deprioritized per operator directive). Promote to `v11` once kernel improvements become marginal (or if consolidation/wiring requires a cutover).
- **Campaign progress (2026-12-01 Closing Wrap-Up #62):** Stage-4 Wave 8 (`66962c18f`, `b10868`) bare zero-env champion defaults verified (`27B + DF2_fcQ8` **`99.98 t/s` `np=1` / `126.26 sum` `np=4`**; `35B-A3B` MTP `153.56 sum` `np=1` / `306.75 sum` `np=4` / **`334.77 sum / 194.46 agg` `np=16`** / `151.59 t/s` `d32k` / `121.31 t/s` `d64k`; `48T` CPU `VL-30B-A3B` `47.51 tg` & `Q38FN 125B` `19.41 tg`); Wave 9 & Wave 9b (`8301d39c9` -> `339922d77`, `b10873`) verified `18/18` CPU travelling tests, `0` HIP violations / `0` new spills across `6,834` kernels, `Ink2 32K pp32768 +9.36%` (`471.03->515.10`), `KVQ-KMEAN` true PPL ablation **NO-GO for default-ON (opt-in only)** (`q4_0_vonly_no_kmean 6.5186` best vs `6.5262` `q8_0_ref`), and permanent `C27-r6` stores sealed (`dc64ea73a`); engaged `LSA-CPU` `48T` ABBA (`74c0776ce`) delivered **`+29.09%` (`15.65->20.20 t/s`) bit-exact** on `35B-A3B Q8_0` `d32k`; Registry SSOT Part 2 (`epyc-orchestrator` `5d27f3a7`) and `epyc-web` sync (`48f3543`) landed & pushed. See [`progress/2026-12/2026-12-01.md`](../../progress/2026-12/2026-12-01.md).
- **Active immediate sequence (2026-12-01 operator-aligned 3-track split):**
  1. **P0 (DONE):** Fail-closed `scripts/membw/stream` + `scripts/session/preflight_membw.sh` installed and verified (`117.8–124.8 GB/s` 24T, `485.9–539.3 GB/s` 96T).
  2. **P1 (DONE):** Post-reboot GPU + CPU/NUMA baseline and Wave 8 bare zero-env champion defaults sealed on `C27-r6` (`66962c18f` -> `339922d77`).
  3. **P2 (LIVE — 3-Track Next-Session Focus):**
     - **Track 1 (MI210 Pure-GPU Kernel-BW):** `A3B`/`Ink2` small-`n` (`n <= 16`) persistent wave64 `MUL_MAT_ID` (`750–814 -> 1,100+ GB/s`) + `27B` Dense `Q8_0` GEMV (`1,037–1,104 -> 1,280 GB/s`).
     - **Track 2 (Pure E22 CPU Kernel-BW):** `Q38FN 125B` & `DS41` DDR5-5600 quantized GEMV/attention + `LSA-CPU` native `iqk-fa` integration.
     - **Track 3 (`epyc-orchestrator` / Registry Harnessing):** `compile_lean` `DrafterSelectionError` resolution + wiring `serving_profile.py` & `C27-r6` kernel store paths.
  4. **P3 (PARALLEL):** Rehabilitate declined/purgatory research leads into smoke-testable handoff rows, overhaul the backlog-churn keeper/dispatcher loop for fast token-efficient execution, and fix GitHub CI spam.
  5. **P4 (POST-2ND-GPU / STACK RESHUFFLE):** Lift AutoPilot hold, run `UFH-13`, and systematically sweep the flag-off orchestrator levers once the 2-GPU lineup is finalized.

## Active Holds & Governance Reset (2026-11-29)

- **Held / Quarantined (see [`holds.yaml`](holds.yaml)):** Autonomous `autokernel/loop/` daemon (`op-ak-hold`), unbudgeted legacy Codex/Claude dispatchers (`op-token-dispatcher-restart`, pending lean loop overhaul), `Vidya` belief substrate (`vidya-belief-quarantine`), and `AutoPilot` loop (`autopilot-loop-hold`, until 2nd GPU + model reshuffle + kernel promotion).
- **Hooks:** Consolidated in [`.claude/settings.json`](../../.claude/settings.json) from 30 wired scripts → 9 load-bearing safety guards (zero duplicates, zero PostToolUse log spam).
- **Research intake & non-inference orchestrator work:** High-volume research ingestion continues — converted directly into bounded keeper-schedulable smoke tasks; non-inference orchestrator features may continue landing flag-off for future AutoPilot exploration.
