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


---

# Part II — Post-v11 Pure-CPU Backlog Burn-Down Campaign (Waves 1–9, `08:00Z–15:00Z`)

**Branch / Lineage:** `fork/experimental/s2-postv11-cpu-20261203` (`7` atomic pure-CPU commits atop promoted unified `v11` `32a68f07a` / `b10944`, HEAD **`590492357`**, **0 GPU/HIP changes**, frozen `v11` store untouched)  
**Test Baseline at HEAD (`590492357`):** `test-c27r6-champion-defaults` **`178/178` PASS**, `test-snapslot-ckpt` (live 48T `Qwen3.6-35B-A3B-MTP-Q8_0`) **`PASS (0 failures)`**, `epyc-inference-research` Wave 7+8 pytest **`80/80` PASS** (`serving.py` `98/98`), `epyc-root` `tests/session/test_preflight_membw_numa.py` **`7/7` PASS**, `ruff` 0 errors.  
**EIR Receipts:** `891f5cef9`, `61b316dd3`, `0a637d31d`, `8eb782b63`, `815748d4b`, `1477df210`.  
**`epyc-root` Commits:** `8d94d86c5`, `9c3ddf63a`, `ada904ebd`, `a6d08c076`.

---

## 6. Post-v11 Commit Lineage (`fork/experimental/s2-postv11-cpu-20261203`)

| Commit | Wave | Scope & Key Verification |
|---|---|---|
| `4ac00fb90` | Wave 1 | `INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1` (temp-0 re-accept-on-checkpoint-replay + non-mutating rollback-streak watchdog) & `CPU-KV-WRR-NPS4-AB-1` (opt-in `MAP_NORESERVE` + skip-zero-fill + `MADV_DONTNEED`). |
| `bc4e2d0b9` | Wave 2 | `CAFE-5` opt-in GDN raw-gates fusion (`+3.07%` on `Q38FN` 48T) & `RT-10` DS41 hash-layer I32 cast + trunk-layer MTP tap filter (`test-rt10-ds41-tap` PASS). |
| `d62455a5d` | Wave 5 | `DS41-INDEXER-MASK-MEM-1` (`-512 MiB` compute buffer, bit-exact), `KPF-DASC-INT8-CKPT-SMOKE` (`LLAMA_RS_CKPT_COMP=off\|bf16\|int8`), `CAFE-5` P6 bit-exact replica, `K27` Part 1 (`Q8_0_4x8` VNNI repack `GGML_CPU_K27_Q8_REPACK=1`). |
| `e3c4ee5ef` | Wave 6 | `DS41-W-25` (`GGML_CPU_REPACK_NUMA_INTERLEAVE=1` `mmap` + `SYS_mbind`), `K27` Part 2 (`Q5_0_4x8` VNNI `GGML_CPU_K27_Q5_REPACK=1`, `1440/1440` PASS, `3.30×–6.08×`), `NEW-6(a)` (`GGML_IQK_IQ_FUNC16=1`) & `NEW-6(b)` (`GGML_IQK_IQ23_REPACK=1`). |
| `cd5d97915` | Wave 7 | `NEW-6(e)` `test-new6e-iq3xxs-nmse` (`1,008` cases, `0.000e+00` NMSE), `KPF-64-SNAPSLOT-COPY` forward-port (default-OFF `LLAMA_SNAPSLOT_CKPT=1`), `SPEC-PIT.1` (`LLAMA_SPEC_PIT_DIAG=1` + `test-spec-pit-diag` PASS), `METH-1` C occupancy producer. |
| `7862f4854` | Wave 8 | `KPF-32` (`--kv-affine-chunk N`, default `0`, `100% -> 0%` mixed 256-cell blocks, `test-kpf32-affine-chunk` PASS) & `RES-VMAB-1(b)` (`GGML_CPU_REPACK_MLOCK=1`, `1457/1457` PASS). |
| `590492357` | Wave 9 | `deepseek41.cpp:1298`: guard `use_zero_concat` with `(nt == 1 \|\| raw_k->ne[3] == nt)` eliminating pre-existing `q->ne[3] % mask->ne[3] == 0` crash on single-slot `nt in 2..32` batches while preserving `nt == 1` & `n_stream == nt` fast paths. |

---

## 7. Post-v11 Backlog Items Closed `[x]` DONE (`15` Additional Items; `26` Total Across Dec 2–3)

| # | Box ID | Handoff | Verdict & Key Evidence |
|---|---|---|---|
| 1 | `INF50-SPEC-REPLAY-LIVELOCK-AUDIT-1` | `speculative-decoding.md` | `[x]` DONE (`4ac00fb90`) — Ported `#33373` temp-0 re-accept guard + non-mutating rollback-streak watchdog; rejected `#25819` silent drop. |
| 2 | `CPU-KV-WRR-NPS4-AB-1` | `numa-placement-and-contention.md` | `[x]` DONE (`4ac00fb90`, EIR `891f5cef9`) — Opt-in lazy KV + `MADV_DONTNEED` releases RSS cleanly on slot free; paired 48T NPS4 ABBA filed (`CPU-KV-WRR-NPS4-AB-48T-NODES23.json`). |
| 3 | `Q8PK-GEMM-AB` | `cpu-decode-roofline-program.md` | `[x]` DONE (`NO`, EIR `891f5cef9`, `Q8PK-GEMM-AB-NODE2-E22.json`) — PR `#32613` AVX-512 8×8 loses to `iqk Q8_0_R8` on Q38FN/frontdoor shapes on E22. |
| 4 | `DS41-INDEXER-MASK-MEM-1` | `deepseek-v41-flash-evaluation.md` | `[x]` DONE (`d62455a5d`, `epyc-root` `8d94d86c5`) — `-512 MiB` compute buffer, bit-exact. |
| 5 | `DS41-W-25` | `deepseek-v41-flash-evaluation.md` | `[x]` DONE (`e3c4ee5ef`, EIR `0a637d31d` + `8eb782b63`) — Opt-in `GGML_CPU_REPACK_NUMA_INTERLEAVE=1` (`SYS_mbind`, zero `libnuma` dep) verified via `/proc/pid/numa_maps` + `NRI-1` falsifier filed. |
| 6 | `CAFE-5` | `cpu-decode-roofline-program.md` | `[x]` DONE (`bc4e2d0b9` + `d62455a5d`, EIR `8eb782b63`, `CAFE5-RAW-GATES-Q38FN-48T-NODES23-R3-CLEAN.json`) — Raw-gates fusion + P6 bit-exact replica verified cleanly on 48T `Q38FN`. |
| 7 | `K27` | `cpu-decode-roofline-program.md` | `[x]` DONE (`d62455a5d` + `e3c4ee5ef`, EIR `8eb782b63`, `K27-X86-REPACK-48T-NODES23.json`) — `Q8_0_4x8` & `Q5_0_4x8` VNNI repack (`1440/1440` PASS, `3.30×–6.08×` microbench) + 48T E22 characterization. |
| 8 | `KPF-DASC-INT8-CKPT-SMOKE` | `kv-cache-program.md` | `[x]` DONE (`WEAVE_ESCALATION_STOP_RULE`, `d62455a5d`, EIR `8eb782b63`, `KPF-DASC-INT8-CKPT-SMOKE-CPU-Q38FN-48T.json`) — `3.88×` compression / `2.25×` faster restore (`58.75 -> 26.15 ms`), but `mean_kld=0.940 > 0.005` on 45-layer GDN `Q38FN` (even BF16 `0.870`). |
| 9 | `NEW-6` | `quantization-and-low-bit.md` | `[x]` DONE (`e3c4ee5ef` + `cd5d97915`, EIR `8eb782b63` + `815748d4b`) — `(a)` `IQ3_S +1.03%`, `(b)` IQ2/3/4_XS repack `1.32–1.51×` 1T & `Qwen3.5-2B-IQ2_M +1.06% pp512` (`mean_kld=0.0`), `(e)` `IQ3_XXS` `0.000e+00` NMSE across `1,008` cases. |
| 10 | `CLOSE-6` | `cpu-decode-roofline-program.md` | `[x]` DONE (EIR `815748d4b`, `CLOSE6-TOPK-SELECT-Q38FN-48T.json`) — Top-K selection verified on 48T `Q38FN`. |
| 11 | `METH-1` | `autokernel-loop.md` | `[x]` DONE (`cd5d97915`, EIR `815748d4b`, `METH1-OCCUPANCY-CENSUS-FIXTURE.json`) — Full C producer + `node_profile.py`/`profile_report.py`/`bnsig_planner.py` wiring & tests PASS. |
| 12 | `RES-VMAB-1` | `memory-program.md` | `[x]` DONE (`7862f4854`, EIR `815748d4b`, `RES-VMAB-1A/1B*.json` + `smaps_vmab_guard.py`) — `--no-repack` costs `-9.45%` (`41.00 -> 37.13 t/s`), whereas `--mlock` + `GGML_CPU_REPACK_MLOCK=1` locks `100.0%` (`89,332.16 MiB`, `0` swap) with zero decode loss. |
| 13 | `RT-10` | `cpu-decode-roofline-program.md` | `[x]` DONE (`bc4e2d0b9` + `590492357`, EIR `1477df210`, `RT10-DS41F-TRACE-MANIFEST.json`) — Live 468 GB `DS41F` prose+code traces captured (`40` trunk MoE layers, `384` experts, `top_k=6`, `1,088` rows/domain, zero MTP leak). |
| 14 | `RT-6` | `cpu-decode-roofline-program.md` | `[x]` DONE (`POSITIVE_3OF3_WORKLOADS`, EIR `815748d4b` + `1477df210`, `RT6-PLACEMENT-REPLAY-{35B,Q38FN,DS41F}.json`) — 4-NUMA `decode_1` passes `>= 1.10` on all 3 models (`35B 1.65`, `Q38FN 1.375`, `DS41F 1.2375`; `DS41F decode_3/4 1.498`, `prefill/4 1.65`). |
| 15 | `RT-7` | `cpu-decode-roofline-program.md` | `[x]` DONE (`OPEN_CAFE7_3OF3_WORKLOADS`, EIR `815748d4b` + `1477df210`, `RT7-RESIDENCY-CURVE-{35B,Q38FN,DS41F}.json`) — Cross-domain `prose->code` `h(53) >= 0.30` on all 3 models (`35B 0.3257`, `Q38FN 0.3181`, **`DS41F 0.4217`**; `DS41F h(39)=0.3624, h(63)=0.4496`). |

---

## 8. Shared / Open Items Advanced & Infrastructure Landed

- **Host Preflight Guard (`epyc-root` `9c3ddf63a`):** Landed `scripts/session/preflight_membw_numa.py` + `preflight_membw.sh` + `tests/session/test_preflight_membw_numa.py` (`7/7` PASS) adding `PREFLIGHT_WARN_NUMA_NOMMAP_INTERLEAVE_SKEW` (`MemFree < 32 GiB` & `Inactive(file) >= 32 GiB`).
- **`KPF-64-SNAPSLOT-COPY` (`kv-cache-program.md`):** Forward-ported onto post-v11 (default-OFF `LLAMA_SNAPSLOT_CKPT=1`), `-19.8%` `prompt_ms` on 48T `35B-A3B`, and rebuilt standalone `test-snapslot-ckpt` **`PASS (0 failures)`** on live 48T `Qwen3.6-35B-A3B-MTP-Q8_0` (`KLD 0.0 / 7.93e-4 / 4.72e-4 < 1e-3`, `top1 18/18` across all 3 cases). Stays `[ ]` open solely for GPU 27B DF2 leg (`ak-kpf64-snapslot-27b-df2-gpu-20261121`).
- **`DS41-W-26` & `DS41-W-27` (`deepseek-v41-flash-evaluation.md`):** Built `check_gemm4xn_spills.py` (audited `184` symbols in live `libggml-cpu.so`) and `ds41_w27_hcnorm_probe.py` (true Node 1 cross-CCD `core 24 <-> core 32` adds `+0.36 µs`, remote N3 cold `+0.84 µs` — falsifying both cross-CCD coherency and remote-NUMA placement `< 1 µs << 20 µs` C57 gap).
- **Other Factual Progress Filed:** `POST1129-NUMA-TOPOLOGY` (`35B-A3B` 96T leg filed in EIR `61b316dd3`), `G2-CONC` (`v11` 48T leg filed), `SPEC-PIT.1` (`sum_smaller_probs` + `spec_pit_ks_gate.py`), `SPEC-GRAM-DSPARK` (CPU Ink2 48T baseline), `SL-2`/`SL-4` (`serving.py` hygiene `98/98` PASS), `KPF-32` (`--kv-affine-chunk`), `SPEC-STOP-EQ7-1`, `CAPACITY-CURVE`/`CAPACITY-FIT`.

---

## 9. Scratch, Worktree & Host Hygiene Inventory (Wrap-Up Gate)

- **Retained reusable lane worktree:** `/mnt/raid0/llm/worktrees-cow/worktrees/s2-postv11-cpu-20261203` (`experimental/s2-postv11-cpu-20261203` @ `590492357`, clean working tree, pushed to `fork`, kept for future post-v11 CPU promotion/cherry-pick).
- **Cleaned temporary paths:** Removed `/tmp/rt_trace_*`, `/tmp/rt_corpus_*`, `/tmp/s2_tok_*`, `/tmp/wave9_*`; reclaimed 468 GB DS41F pagecache via `preflight_membw_numa.py --reclaim-dir`.
- **Host & lock state (`15:00Z`):** `region-lock` all free (`q0..q3`, `gpu-quiet`), zero S2 processes running, disk headroom `301 GiB` free (`> 100 GiB` floor). S1 is actively running `v11_ds41f_hybrid_complete.json` on MI210 + Node 0 `0-15` (`port 18318`) — untouched.
- **Deferred operator-cadence steps (not skipped):** Hub index regeneration (`EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` — S3 owns hub regen; S2 verified `index_state.py --check` zero errors on all touched handoffs), index pruning, and wiki compilation sweep (operator `/wrap-up` cadence).

**Next:** S1 (`antigravity-gpu-bw`) to pick up newly unlocked `CAFE-7` (MI210 HIP resident MXFP4 MoE kernel check) and `KPF-64-SNAPSLOT-COPY` 27B DF2 GPU leg; S2 (`antigravity-cpu-bw`) to run the final `POST1129-NUMA-TOPOLOGY` `Q38FN` 96T leg + `CPU96-MASTER-WALL-COST` once S1 frees Node 0 for a quiet full-box window; S3 (`antigravity-orch-ssot`) to regenerate hub indices on its next batched wrap-up.


---

# Part III — Post-Promotion Pure-CPU `np × ctx` Showcase Matrices & `epyc-web` Standardization (`15:15Z–23:10Z`)

**Production Binary Measured:** `/mnt/raid0/llm/kernels/production/cpu/llama-server` (`production-consolidated-v11`, `32a68f07a` / `b10944`, verified via `verify_kernel_store.sh`, `verify_llama_cpp.sh`, and `verify_speech_kernels.sh` — all PASS)  
**Reusable Collector & Tests:** `epyc-inference-research/scripts/benchmark/collect_cpu_showcase_matrix.py` + `tests/test_collect_cpu_showcase_matrix.py` (**`56/56` pytest PASS**, `ruff` 0 errors; documented in `docs/reference/kernel-freeze-runbook.md` §6 @ `d30330ea6` + `921e1f0a5`)  
**Published Commits:** `epyc-web` (`72a5b85` → `0916dea` → `c968be6` → `3cf5f0a` → `2a16adc` → `8a13924` → `b9c7be2` → **`9f8761f`**) · `epyc-root` (`d30330ea6` → `921e1f0a5` → `cf6279aca` → `2617447d3` → `6b320d4af` → `d5ef6f063` → `3516bd514` → `606457a4f` → `9e5bff215` → **`cf0ffc860`**) · `epyc-inference-research` (`abafa088a` → `52d54fc95` → `7fe12f447` → `8f67c0035` → `5326ad05d` → `cc9ed1c89` → `9ec2fd241` → `542d600b4` → **`3ea0a66e5`**).

---

## 10. Major Pure-CPU Systems Discoveries Made During Showcase Collection

1. **Single-server `np > 1` CPU FlashAttention `6.5×–15×` long-context collapse (Opus root-cause audit):**
   - On `v11` (`32a68f07a`), every fast AVX-512 CPU FlashAttention path (`iqk_flash_attn.cpp:242`, `:395`, mask-trim `:187`) requires `neq1 == 1 && neq3 == 1`. Under Split KV (`--no-kv-unified`), `ops.cpp:12592` rejects `mask->ne[3] != 1` and drops to generic scalar `one_chunk` (`ops.cpp:14137`); under Unified KV (`--kv-unified`), `neq1 = np > 1` drops to `iqk_flash_attn.cpp:478` (no mask trim, no split-KV threading, no 8× GQA K/V reuse).
   - **Live verification on `Qwen3-VL-30B-A3B` at `d32k` (`np=2`, same 48 cores Nodes 2+3):** single-server Split KV `3.66 sum` / Unified KV `4.80 sum` vs **NUMA-local `2×24T` multi-instance (`-np 1` per process) `31.23 sum` (`6.5×–8.5×` faster!)**.
   - **Post-v11 (`v12`) kernel opportunity identified:** relax `iqk_flash_attn.cpp:242` to loop per stream/row `(iq3, iq1)` and allow `mask->ne[3] > 1` at `ops.cpp:12592` via `iq3 * nb3` offset.
2. **Mandatory `--no-mmap` for NUMA-local multi-instance (caught in `/proc/pid/numa_maps`):**
   - Without `--no-mmap`, Linux shares a single `mmap` pagecache copy across all `numactl --membind=<node>` instances (`mapmax=4`, `N0=25% N1=25% N2=25% N3=25%` even under `bind:2`), causing 75% remote UPI reads.
   - Adding `--no-mmap` jumped `Q38FN` `4×24T · quad-local` by **`+53%` at `Short`** (`44.8 → 68.6 sum`), **`+60%` at `d32k`** (`45.8 → 73.5 sum`), and `2×48T d128k` by **`+36%`** (`33.3 → 45.3 sum`).
3. **Mandatory `--no-cache-idle-slots --cache-ram 0` + GDN `--ctx-checkpoints 40 --checkpoint-min-step 4096 --checkpoint-after-gen`:**
   - Default `--cache-idle-slots` evicted pre-warmed slots under `--kv-unified` causing `cache_n = 0` prefill collisions; disabling idle-slot eviction + setting `--ctx-checkpoints 40 --checkpoint-min-step 4096` achieved **`99.97%–99.99%` monotonic prefix reuse** across `Short → d32k → d64k → d128k` even on 45-layer GDN (`Q38FN`) and 30-layer GDN (`35B-A3B`) models.

---

## 11. Live Pure-CPU Showcase Matrices Published to `epyc-web` & `:8100/amd-ai-lab/`

All 5 Pure-CPU LLM cards standardized on S1's `amd-ai-lab.catalog.v2` schema (`Short / d32k / d64k / d128k`, `Concurrency (np · NUMA)` axis preserving `parseNpFromRowLabel`, 3-way `Aggregate / Per-request / Prefill` toggle via `prefill_by_col`, standardized `d32k` 3-number previews, `node --check app.js` PASS, HTTP `200` on `:8100/` & `:8100/amd-ai-lab/`):

| Card ID | Config & Tier | Coverage | `d32k` Preview (`pp / np=1 / np=4`) | Key Verified Matrix Numbers (`Short / d32k / d64k / d128k`) |
|---|---|---|---|---|
| **`cpu-qwen38-flash-next`** | `96T --no-mmap MTP D5` *(D4 dropped)* | **`12/12`** | `462 / 41.9 / 73.5 t/s` | `1×96T`: `54.5 / 41.9 / 36.5 / 43.7` · `2×48T`: `71.1 / 64.5 / 48.4 / 45.3` · **`4×24T`**: `68.6 / 73.5 / 61.0 / 59.9 sum` (`512k` KV) |
| **`cpu-deepseek-v41-flash`** | `48T` Nodes 2+3 `--interleave=1,2,3` *(MLA single-server)* | **`12/12`** | `114.5 / 13.5 / 31.0 t/s` | `1×48T`: `14.2 / 13.5 / 13.6 / 13.6` · `np=2`: `20.7 / 21.3 / 21.1 / 19.4` · **`np=4`**: `30.0 / 31.0 / 30.0 / 28.8 sum` (`512k` KV; `pp 135/115/102/93`) |
| **`cpu-qwen3-vl-30b`** | `48T` Nodes 2+3 NUMA-local | **`12/12`** | `467 / 26.9 / —` *(Vision)* | `1×48T`: `47.2 / 26.9 / 18.4 / 11.2` (`pp 1,094/467/197/102`) · `2×24T`: `59.7 / 31.0 / 20.7 / 12.4` · `4×12T`: `59.4 / 28.9 / 16.3 / 11.3 sum` |
| **`cpu-qwen36-35b-a3b`** | `96T --no-mmap MTP D4` | **`11/12`** | `991 / 40.0 / 78.6 t/s` | `1×96T`: `86.4 / 40.0 / 21.0 / 14.4` (`pp 1,013/991/665/449`) · `2×48T`: `114.1 / 61.7 / 51.0 / 34.1` · **`4×24T`**: `143.9 / 78.6 / 57.3 sum` (`np4@d128k` stopped on user directive to unblock `q0`) |
| **`cpu-inkling2-mini`** *(NEW)* | `96T --no-mmap IQ3_S + DSpark` | `3/12` | `100.0 / 17.4 / —` | `1×96T`: `39.6 (pp 216)` · `17.4 (pp 100.0)` · `10.7 t/s (pp 35.7)` (`d128k` & `np={2,4}` checkpointed/queued) |

---

## 12. Final Session S2 Hygiene & Close-Out Inventory (`23:10Z`)

- **All verification scripts PASS:** `verify_kernel_store.sh` PASS, `verify_llama_cpp.sh` PASS (`cpu` + `gpu` `32a68f07a-v11` in-tree linkage), `verify_speech_kernels.sh` PASS (`2/2`), `node --check /mnt/raid0/llm/epyc-web/app.js` PASS, `:8100/` & `:8100/amd-ai-lab/` HTTP `200`, `index_state.py --check` zero errors on all S2-touched files.
- **Zero unpushed S2 commits** across `llama.cpp` (`fork/experimental/s2-postv11-cpu-20261203` @ `e299f22cb` & unified `fork/experimental/v12-unified-20261204` @ `96dc34adc`), `epyc-inference-research` (`3ea0a66e5`), `epyc-web` (`9f8761f`), and `epyc-root`.
- **Retained reusable lane worktree:** `/mnt/raid0/llm/worktrees-cow/worktrees/s2-postv11-cpu-20261203` (`e299f22cb`) + `/mnt/raid0/llm/worktrees-cow/worktrees/v12-unified-20261204` (`96dc34adc`).
- **Cleaned temporary paths & pagecache:** Removed `/tmp/rt_*`, `/tmp/s2_tok_*`, `/tmp/test_splitkv_*`, `/tmp/test_2x24t_*`, `/tmp/wave9_*`; reclaimed 468 GiB DS41F pagecache (`N0 121.9 / N1 130.1 / N2 132.1 / N3 211.0 GiB` free); `270 GiB` free disk (`> 100 GiB` floor); zero S2 `llama-server` processes running; zero active S2 locks.
- **Deferred operator/S3 cadence steps (not skipped):** Hub index regeneration (`EPYC_INDEX_WRITER=hub python3 scripts/handoffs/index_state.py` — owned by S3), index pruning, and wiki compilation sweep (operator `/wrap-up` cadence).

**Next:** S2 (`antigravity-cpu-bw`) can optionally finish `cpu-inkling2-mini` (`48T` Nodes 2+3, zero `q0` lock), re-bench `cpu-ernie-image` (`E22`), (v12 multi-stream CPU FA fix landed as `e299f22cb` and unified into `v12-unified-20261204` @ `96dc34adc`, see Parts IV–V); S1 (`antigravity-gpu-bw`) continues MI210/Node 0 work (`CAFE-7`, `KPF-64` 27B DF2) uncontested; S3 (`antigravity-orch-ssot`) owns hub index regeneration on its next batched wrap-up.

---

## Part IV — `v12` Multi-Stream & Unified-KV CPU FlashAttention Fix (`GGML_IQK_FA_MULTI_STREAM`, `23:14Z–00:10Z`)

- **Branch / Commit**: `fork/experimental/s2-postv11-cpu-20261203` @ `e299f22cb` (`5 files changed, 456 insertions(+), 8 deletions(-)`: `ggml/src/ggml-cpu/ops.cpp`, `ggml/src/ggml-cpu/iqk/iqk_flash_attn.{h,cpp}`, `tests/test-iqk-fa-multistream.cpp`, `tests/CMakeLists.txt`).
- **Root Cause & Fix**:
  - **Split KV (`--no-kv-unified`, `neq3 = np > 1`, `mask->ne[3] == q->ne[3]`)**: `ops.cpp:12592` previously rejected `mask->ne[3] != 1`, falling back to scalar `one_chunk` (`10×–15×` collapse). Now passes per-stream `mask_nb3` via `iqk_flash_attn_noalibi_ms` (source-compatible `iqk_flash_attn_noalibi` wrapper passes `0`) under default-ON kill-switch `GGML_IQK_FA_MULTI_STREAM=1` (`=0` reverts both paths for exact A/B).
  - **Unified KV (`--kv-unified`, `neq1 = np > 1`) & MTP verify (`neq1 <= 16`)**: small multi-row / multi-stream GQA decode batches (`neq1 <= 16 && neq1*neq3 <= 32`, `rk2 > 1`) now run per-`(iq1, iq3)` single-row slices with `barrier(barrier_data)` between slices, giving every slice per-row `-inf` mask trimming, GQA K/V reuse, and full `nth` split-KV threading at zero extra workspace beyond the proven single-row `iqk_fa_work_buffer_size` extent.
- **Unit & Regression Tests (Node 1 `24-31`)**:
  - `test-iqk-fa-multistream`: **288/288 PASS**, `0` NaN/Inf (`nk=16384` GQA 32:4 F16 8T: unified `2.55 → 0.40 ms` `6.4×`, split `13.74 → 2.26 ms` `6.1×`).
  - `test-c27r6-champion-defaults`: **178/178 PASS**.
  - `test-backend-ops test -o FLASH_ATTN_EXT`: **PASS**.
  - `test-iqk-fa-worksize`: **PASS** (`24,544,392` checks/shape).
- **Live `48T` Nodes 2+3 A/B + Greedy Parity Receipt** (`epyc-inference-research/data/c26-campaign-20261130/V12-IQK-FA-MULTISTREAM-CPU-48T-NODES23.json`, `HIP_VISIBLE_DEVICES=-1`, `taskset -c 48-95 numactl --cpunodebind=2,3 --interleave=2,3`, `q8_0` KV):
  - **`Qwen3-VL-30B-A3B` (`Q4_K_M`, `d32k` = `30,968` cached tok)**:
    - Split KV (`--no-kv-unified`): `np=1` `33.75 → 34.02 t/s` (`1.01×`), **`np=2` `4.08 → 38.68 t/s` (`9.48×`)**, **`np=4` `4.40 → 45.27 t/s` (`10.29×`)** — beats `v11` NUMA-local `2×24T` (`31.0 t/s`) by `+25%` and `4×12T` (`28.9 t/s`) by `+57%` with a single model copy.
    - Unified KV (`--kv-unified`): `np=1` `22.47 → 23.05 t/s` (`1.03×`), **`np=2` `2.68 → 24.36 t/s` (`9.09×`)**, **`np=4` `7.71 → 31.55 t/s` (`4.09×`)**.
    - Short `d4k` (`3,936` cached tok): Split KV `np=2` `28.17 → 109.12 t/s` (`3.87×`, 3/3 exact byte-for-byte greedy match); Unified KV `np=2` `33.79 → 105.89 t/s` (`3.13×`, 2/3 exact + 160+ char prefix match).
  - **`Qwen3.6-35B-A3B-MTP` (`Q8_0`, MTP D4, `--kv-unified`, `d32k` = `30,966` cached tok)**:
    - **`np=1` (`neq1 = 5` verify batch)**: **`39.26 → 53.73 t/s` (`1.37×` / `+36.9%`)**.
    - **`np=2` (`neq1 = 10` verify batch)**: **`51.44 → 63.41 t/s` (`1.23×` / `+23.3%`)** — validates keeping the `neq1 <= 16` threshold over `iqk_repack_k`.

---

## Part V — Unified `v12` Champion Candidate Cut & Full CPU Gate (`00:10Z–00:35Z`)

- **Unified Candidate Branch**: `fork/experimental/v12-unified-20261204` @ `96dc34adc` (clean 0-conflict merge of **20 commits** off `v11` `32a68f07a`: S1 GPU `78503640d` [4] + S1 KPF-P1 `953b4bf52` [8] + S2 CPU `e299f22cb` [8]).
- **Full Unified CPU Gate (Node 1 `24-31`, `HIP_VISIBLE_DEVICES=-1`) — 100% PASS**:
  - `test-c27r6-champion-defaults`: `178/178` PASS
  - `test-iqk-fa-multistream`: `288/288` PASS (`0` NaN/Inf; `26.33×` unified / `6.20×` split at `nk=16384`)
  - `test-iqk-fa-worksize`: PASS (`24,544,392` checks/shape, `6/6` mutants detected)
  - `test-snapslot-ckpt` (`Qwen3.5-2B-Q4_K_M`): PASS (`0` failures, top-1 `18/18`)
  - `test-kv-seq-share` (`qwen3-0.6b` pure-attn + `Qwen3.5-2B` hybrid): OK (`max|d| = 0`, bit-identical)
  - `test-backend-ops test -b CPU -o FLASH_ATTN_EXT`: `5683/5683` PASS (`Backend CPU: OK`)
  - `tools/server/tests/unit/test_slot_fork.py` (`Qwen3.5-2B` hybrid): `12/12` PASS (+ `8/8` pure-attention PASS)
  - `tools/server/tests/unit/test_slot_save.py`: `15/15` PASS
- **Handoff to S1**: `fork/experimental/v12-unified-20261204` (`96dc34adc`) is pushed and CPU-gated; S1 can now check it out for the MI210 GPU build/gate (`SKILL.md` Steps 0–5) and `production-consolidated-v12` promotion.
