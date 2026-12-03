# Progress Report — 2026-12-03 (`antigravity-cpu-bw`, Session S2)

**Agent / Track:** `antigravity-cpu-bw` (Session S2 — Zen 5 `E22` DDR5-5600 Pure-CPU Kernel-BW & Roofline Program)  
**Final Status:** **`CPU Kernel-BW Track: FROZEN FOR v11 MERGE`** (`C27-r7-cpu-final`, Wave 28B+28C **`0xd8e3ccea4` / `b10914`**)  
**Convergence Partner:** S1 (`C27-r20-GPU` `0x48b191b4c`, already sealed on `epyc-root` `0x78405fd47` & `epyc-inference-research` `0x64873dcdf` / `0x789bc5e49`)

---

## 1. Frozen CPU Champion Artifact & Merge Contract

| Field | Value |
|---|---|
| **Champion tag** | `C27-r7-cpu-final` (Wave 28B+28C) |
| **Fork branch** | `fork/experimental/c27r6-s2-cpu-bw-20261201` (`41` atomic pure-CPU commits atop `C27-r6` `0x339922d77`, **0 GPU/HIP changes**) |
| **Commit / Build** | `0xd8e3ccea4b25eb13e1de88e08bab229ab5a11a67` (`b10914`) |
| **Sealed permanent store** | `/mnt/raid0/llm/kernels/builds/cpu-20261203-d8e3ccea4-c27r7-final/` (`verify_ggml_linkage.sh` `4/4` PASS) |
| **`SHA256SUMS` digest** | `0x748c204f44de2bcb7170cff483d972bcff22c844fa081a6fda325781e9c013fe` |
| **Serving config** | [`docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json`](../../docs/reference/kernel-manifests/serving-configs/C27-r7-cpu.serving-config.json) |
| **Permanent EIR receipts** | `epyc-inference-research` `0x886b2e87c` (`S2-WAVE28-Q38FN-48T-NODES23.json`, `S2-C27R7-CPU-FINAL-96T-FULLBOX.json`), `0xb611b5878` (`T2-POST1129-TRELLIS`), `0xf5158996a` (`CAFE-4` pure-CPU diagnostic), `0x6eef48110` (Wave 25+26), `0x8131d231e` (`POST1129-CPU-REBASELINE`) |
| **Host preflight (`E22` DDR5-5600)** | `preflight_membw.sh` PASS: `socket_96t_read_sum=545.3 GB/s`, `gemv_2560=548.3 GB/s`, `triad=334.5 GB/s`, `q0_24t_read_sum=125.0 GB/s`, `Tctl=44.9C` |
| **Standing scope honored** | Zero GPU/HIP edits, zero Inkling/27B CPU work, zero edits to `v10` production, `epyc-web`, `epyc-orchestrator`, or `model_registry.yaml` |

---

## 2. Final Kernel Waves (Waves 25–28B+28C) & Stopping-Rule Convergence

1. **Wave 25+26 (`0x5bfb33a04` / `b10913`, `epyc-root` `0x1f50bd0a5`, EIR `0x6eef48110`):**
   - Gated `GGML_CPU_GDN_ROW_TILE=1` (`K==1 && (n_tokens>=8 || nth>H*n_seqs)`).
   - `GGML_IQK_Q6K_R1_MTP=1`: `lm_head` `[2560, 248320]` `+6.55%` (`ny=4`) / `+4.88%` (`ny=5`) at `392.8–394.7 GB/s`; live 48T `Q38FN MTP D4 d32k +2.62%` (`49.66 -> 50.96 t/s`, bit-exact).
   - `DS41` `LID_VNNI` min rows `64 -> 16` + `LID_F16_AVX512`: `DS41 d8192 +3.14% pp512 / +3.58% tg32`.
   - Profiler node-alias fix (`ggml_cpu_prof_node_match`) and `GGML_TOPK_TPR_MAX=16` default (confirmed `16` beats `48` by `+4.8%` on `d32k`).
2. **Wave 27 (DROP — Micro-Tuning Strike 1/2 under `< +2.0%` × 2 Stopping Rule):**
   - `27E IQ4XS_MTP_FAST`: `opus` FP64 test proved `~1e-6` kernel exactness across 72 cases, but acceptance-free `Q38FN p=4,5,6` ABBA falsified speed (`81.43 -> 79.66 t/s`).
   - `27A SOLO_V2` (`+0.59%`), `27B FA_SP_FULLPF/Q8_AVX512` (`-0.89%` on `Q38FN d64k`, `+0.64% / -1.04% pp512` on `DS41 d8192`).
   - Cleanly reverted; zero Wave 27 patches carried.
3. **Wave 28A (`NO_PATCH` — Micro-Tuning Exhaustion Confirmed):**
   - `opus` source audit proved zero-cost views already do not split solo chains (`ggml_cpu_next_exec_node`), `~1,300/2,219` barriers sit on heavy parallel ops, and safe widening (`<= 16 KB`) yields only `+0.3–0.9%` (`< 1.5%` bar).
4. **Wave 28B+28C (`0xd8e3ccea4` / `b10914`, Architectural Carve-Out Breakthrough):**
   - `GGML_CPU_FA_SP_PREFILL=1` (`ops.cpp`): 64-row query-tiled sparse prefill FlashAttention with zero extra workspace.
   - `GGML_CPU_QSA_MASK_ELIDE_PREFILL=1` (`ggml-cpu.c` + safe multi-threaded `ops.cpp` fallback mask materializer): elides `~0.94 GB/QSA-layer` (`~11.3 GB`/ubatch at `d64k`).
   - **Correctness & parity:** `t24_nt` op-level parity on `Q38FN [256,1024,24,1] x [256,3072,2,1]` (`n_top_k=2051`) = **`max_abs_err = 5.66244e-06`** across `6.29M` floats at **8T, 48T, and 96T** (`0` NaN, `0 > 1e-3`); `FLASH_ATTN_EXT nb=512|128` `4/4 PASS`; `test-c27r6-champion-defaults` `174/174 PASS`; `n_ctx=8192` KLD (`16,384` tok) `w28bc == w28b` bit-for-bit identical (`PPL 2.358216`, `KLD 0.035747`, `Same top p 95.873%`).
   - **48T ABBA vs sealed Wave 25+26 (`0x5bfb33a04`):** `Q38FN d32k pp512 257.97 -> 403.94 (+56.6%)`, `pp2048 260.60 -> 416.03 (+59.6%)`; `d64k pp512 171.87 -> 339.71 (+97.7%)`, `pp2048 166.23 -> 326.22 (+96.3%)`; `MTP D4 served` `d32k pp 338.33 -> 425.81 (+25.9%) / tg 50.98 -> 54.64` (`0xe977a0ec5e79`), `d64k pp 249.05 -> 376.48 (+51.2%, -84s TTFT) / tg 48.00 -> 51.16` (`0x099f49aaf4b2`).

---

## 3. Final 96T Full-Box Validation Summary (`C27-r7-cpu-final`, `0xd8e3ccea4`)

| Model / Regime | Metric | Final 96T Result | Delta / Note |
|---|---|---:|---|
| **Q38FN 125B** (`d0`) | `pp512 / pp2048 / tg64` | **`574.63 / 602.19 / 36.26 t/s`** | `+47.4%` `pp2048` / `+31.1%` `tg64` vs `C27-r6` |
| **Q38FN 125B** (`d32k`) | `pp512 / pp2048 / tg32` | **`459.33 / 464.28 / 34.20 t/s`** | `94.3%` of `d0` decode speed retained |
| **Q38FN 125B** (`d64k`) | `pp512 / pp2048 / tg32` | **`401.12 / 389.83 / 33.88 t/s`** | **`2.43x`** vs `C27-r6` (`13.97 t/s`) |
| **Q38FN 125B `MTP D4`** | `d1k / d32k / d64k` (`pp` / `tg`) | `472.08/62.06` · `450.81/58.79` · `413.92/65.96 t/s` | Hashes `0x33a890e1d281` / `0xb3d5051cdc59` / `0x099f49aaf4b2` |
| **Q38FN 125B `MTP D5`** | `d1k / d32k / d64k` (`pp` / `tg`) | **`456.88/70.81`** · `457.97/60.36` · **`417.15/66.15 t/s`** | Peak pure-CPU served decode **`70.81 t/s`** (`0xa545173eb50c`) |
| **DS41 256B** (`d8192 q8_0` KV) | `pp512 / tg32` | `120.26 ± 2.18 / 16.25 ± 0.35 t/s` | `9` shards evicted before run |
| **Qwen3.6-35B-A3B `Q8_0`** | `pp512 / tg128` | **`1,368.38 ± 21.81 / 74.28 ± 2.02 t/s`** | `+6.0%` vs Wave 24 (`70.06 t/s`) |

---

## 4. Dashboard Boxes Closed `[x]` & Diagnostic Receipts (2026-12-02 .. 2026-12-03)

All `11` pure-CPU boxes below were closed `[x]` with durable git receipts; `1` shared box (`CAFE-4`) received a complete pure-CPU diagnostic while staying `[ ]` open for S1's MI210 HIP arm:

| Box ID | Handoff | Verdict | Durable Receipts |
|---|---|---|---|
| `SPEC-PARD-ALPHA-CPU-CHECK-1` | `speculative-decoding.md` | `[x]` CLOSED | `epyc-root` `0x0158808f3` (2026-12-02) |
| `POST1129-CPU-NONWEIGHT-LEVERS` | `cpu-decode-roofline-program.md` | `[x]` CLOSED | `epyc-root` `0x0158808f3` |
| `AKX-ALL-13a` | `autokernel-akx-program.md` | `[x]` CLOSED | `epyc-root` `0x0158808f3` |
| `POST1129-CPU-QUANT-LADDER` | `quantization-and-low-bit.md` | `[x]` CLOSED | `epyc-root` `0x0158808f3` |
| `POST1129-CPU-SPECDEC-RECAL` | `speculative-decoding.md` | `[x]` CLOSED | `epyc-root` `0x0158808f3` |
| `Q38P-1-POST1129` | `cpu-decode-roofline-program.md` | `[x]` CLOSED (`UNBLOCK_Q38P2`) | `epyc-root` `0xa5a952d41` |
| `WRAP-8` | `cpu-decode-roofline-program.md` | `[x]` CLOSED (`DROP_FUTILITY`) | `epyc-root` `0x6cc9416da` |
| `Q38P-2` | `cpu-decode-roofline-program.md` | `[x]` CLOSED (`DROP` on Wave 23) | `epyc-root` `0x719be5791` |
| `XFER-4b` | `cpu-decode-roofline-program.md` | `[x]` CLOSED (`DROP` on Wave 23) | `epyc-root` `0x06ecea690`, EIR `0x4e7090f6e` |
| `POST1129-CPU-REBASELINE` | `cpu-decode-roofline-program.md` | `[x]` CLOSED (`KEEP_NOHUGEPAGE_1`, `+6.8–12.4%`) | `epyc-root` `0x2a2f99d42`, EIR `0x8131d231e` |
| `T2-POST1129-TRELLIS` | `quantization-and-low-bit.md` | `[x]` CLOSED (`NO_PROMOTE_T3`: speed `0.954–0.989x` PASS, no-imatrix Mean KLD `0.0845` vs `0.0436` = `1.94x` FAIL) | `epyc-root` `0xbc703ac4e`, EIR `0xb611b5878` |
| `CAFE-4` *(partial — stays `[ ]`)* | `speculative-decoding.md` | Pure-CPU diagnostic logged (`off_observe=0.0`, `off_error==floor=0.9079`, `fault_error 18.57–22.29`; `rc=2 UNKNOWN` caused by R8 hardcoded HIP tol `0.743863867 < 0.9079`) | `epyc-root` `0x63d09b93e`, EIR `0xf5158996a` |

---

## 5. Derived-Actionables Audit (Explicit Declines — Zero Silent Drops)

- **Wave 27 (`27A SOLO_V2`, `27B FA_SP_FULLPF/Q8_AVX512`, `27E IQ4XS_MTP_FAST`):** Declined & reverted — failed `>= +2.0%` gate on controlled 48T ABBA.
- **Wave 28A barrier widening (`<= 16 KB`):** Declined (`NO_PATCH`) — estimated `+0.3–0.9%` (`< 1.5%` bar); zero-cost views already skip barriers.
- **`T2-POST1129-TRELLIS` (`IQ4_KT`):** Declined promotion (`NO_PROMOTE_T3`) — passes `>= 0.95x` speed (`0.954–0.989x`) but fails KLD gate (`1.94x` vs `Q4_K_M` without imatrix); imatrix re-quant not warranted while `C27-r7-cpu-final` freezes for `v11`.
- **`CAFE-4` MI210 HIP arm:** Deferred to S1 / GPU owner — blocked by S2 pure-CPU scope fence (S2 does not touch MI210/HIP).
- **`v11` unified merge & promotion gates (`v11-promotion-checklist.md`):** Blocked on operator ratification lifting the `2026-11-18` `HOLD` gate; carry-in log entry for `C27-r7-cpu-final` appended in `handoffs/active/v11-promotion-checklist.md`.
