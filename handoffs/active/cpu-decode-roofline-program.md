# CPU Decode Roofline Program — Qwen3.8-Flash-Next (qwen4exp) at the machine ceiling
**Status**: ACTIVE (post-2026-11-29 DDR5-5600 `E22` era; unified C25 `#12a`–`#25` `e2248eb21` + final unified `C26` **`ce91b69d2`** [`llama_version 10817`] persisted in `/mnt/raid0/llm/kernels/builds/cpu-20261130-ce91b69d2-c26/` & wired opt-in via `EPYC_KERNEL_PROFILE=c26_20261130` [`C26.serving-config.json`, `model_registry.yaml`, durable receipts `repos/epyc-inference-research/data/c26-campaign-20261130/`]; `WIN_10` Grand Finale vs C24 `a9c9562ed`: Q38FN 48T `d1k +7.45% / d26k +29.41%` [pp `+36.03%`] & 96T `d1k +9.11%` [peak `50.13 t/s`] / `d26k +21.48%` [pp `+48.33%`], 2-chunk KLD parity `+0.0031 ± 0.0060` [`0.52σ` null]; `C26 #31` `65d328e83` CLOSED default-ON `GGML_IQK_Q8_0_ZMM=1`; `TOK-BPE-TIME-1` & `C24-CPU-BPE-TOK-BUNDLE` CLOSED [`1.64×` BPE speedup, `0/20` diffs]; `C26 #34` `17ddd0d54` `GGML_CPU_FA_SPLIT_KV_MAX_N` `8->32`; `C26 #35e` `9e7369323` + `#35g-cpu` `dd7a383ab` + `309a10f39` + `#35h-cpu` `59536262b` AVX-512 MXFP4 balanced slabs [`ffn_moe_down` `515.0 GB/s` = `96%` DDR5-5600 peak], default-ON `GGML_FA_MQA512=1` [`7.52->3.97 ms`], Q8_0 k-paired tail [`287.6/346.8 GB/s`], AVX-512 F16/F32/FP64-RMS/CONCAT/ARGMAX, `7,825/7,825` CPU TBO PASS, lifting live dual-half `Q38FN` hybrid to **`d1k 62.68` / `d24k 59.16 t/s`** [`3.19×` pure-CPU] & pure-CPU `DS41F` to **`90.66 t/s`** batched-bench / **`84.30 t/s`** HTTP `mmap` steady; `C26-IQK-VBMI-IQ23-SMOKE` CLOSED `#38`/`#38b` `e120912cc`/`ce91b69d2` with `GGML_IQK_IQ3S_VBMI` default ON [`2.118x` 48T / `1.436x` 96T op, `219/219 + 28/28` TBO PASS]; `P5a` KEEP `GGML_NOHUGEPAGE=1` default-ON for interleaved 48T/96T)
**Row**: INF-70
**Domain**: inference-research

**Model**: gpt-6.1-terra
**Effort**: high
**Scratch**: `/mnt/raid0/llm/tmp/cpu-roofline/` · `/mnt/raid0/llm/tmp/c25-campaign-20261130/` · `/mnt/raid0/llm/tmp/c26-campaign-20261130/`

> **Fold destination** (BRF-T7-F9, BRF-T7-1, route 1b, 2026-11-03): every former handoff of this plan target is a `## Track:` with its own gate marker: `cpu-decode-roofline-program`, `sarathi-serve-cpu-evaluation`, `moe-routing-tap-and-locality-measurement` (rows INF-49, INF-72 retired into INF-70). The former `cpu-decode-roofline-program.md` body is `## Track: cpu-decode-roofline-program`; tracks those handoffs already had are lifted verbatim after their owner.

>
> **The commit alone UNDER-SPECIFIES it.** The artifact is **commit + launch recipe**; quoting the
> commit without the recipe names a different, slower, ~8× noisier thing. Consolidated 2026-09-08:
> all four lineages by **ancestry** — GPU tip `bff30cebe`, champion-of-record `445e93a8`, our
> `inf70/champion3` `9c4f73e29`, frozen production `0db32c06e` — **zero deletions, one `--no-ff`
> merge, no cherry-picks**, pre-fold rollback tag on the fork. **FOLD-2 passed in full**: G1 SSM_SCAN
> 7/7 (incl. the K=4/K=3 rollback), G2 MUL_MAT 1140/1140, G3 GDN 39/39, G4 dispatch observed
> (27,516 nodes, SSM_SCAN=0, recurrent ops on ROCm0), G5 tg128 +0.052% **not decisive**.
**FINAL MEASURED NUMBERS — 18 launches, none dropped. Unit = LAUNCH; every precision figure is
between-launch.** Conditions travel with every number: hot harness · 24-prompt production mix ·
token-weighted decode · both screens live and `screened()` applied · GPU loop down · shim ON verified
per launch · no hot absolute compared against a cold one.
| configuration | n | central t/s | between-launch sd | 95% CI |
|---|---:|---:|---:|---|
| champion plain, shim ON | 6 | **27.893** | 0.609% | ±0.487% |
| champion MTP, shim ON | 6 | **43.281** | 0.356% | ±0.285% |
| pristine plain | 3 | 12.762 | 0.360% | ±0.408% |
**★ HEADLINE FORM IS SIGN CLAIMS WITH BOUNDED MAGNITUDES (operator-ruled):** the champion beats
> **⚠ SUPERSEDED — mark, do not silently replace.** `1.5149×`, `+4.50%` and **`1.7151×`** (and the
> `1.4993×` / `+4.27%` / 117-of-120 / 120-of-120 figures this header used to carry) were all measured
> on **`champion3`, shim OFF, the old harness** — a configuration that has now been **retired**. They
> are not wrong for what they measured. Any document still quoting them must be **annotated
> SUPERSEDED**, so the supersession itself stays visible. Same for the in-window `33.370 t/s /
> 29.967 ms` absolute and the `≈36.9 t/s` projection (WRAP-7 is closed by supersession, not by being
> done — champion-3 is no longer the champion).
**Evidence, rescued out of scratch and now in git**:
**⚠ TWO CAVEATS THAT MUST TRAVEL WITH EVERY RATIO** — see the two CLOSE-OUT items CLOSE-4/CLOSE-5:
**Status**: AUDITED 2026-09-02 — implementation-ready. Directed by the operator 2026-09-02: the **hard,
**Created**: 2026-09-02 · **Audited**: 2026-09-02 (every number re-derived from its primary record — see
**Priority**: MEDIUM — campaign closed out 2026-09-08; what survives is a handful of decisive CPU levers (SYNC-6, CLOSE-6, D6, XFER-4b, CAFE-5), the G2-CONC promotion gate, the Q38P physics measurement and the INF-72 routing tap; everything else was labelling and process residue. Original rationale: the served artifact streams ~4.2 GB of weights per token; at this machine's DRAM
**Categories**: hardware_optimization, local_inference, moe_optimization, kernel_architecture
**Workstream**: Inference Acceleration
**Parent index**: [`inference-research-index.md`](inference-research-index.md) (row INF-70)
**Related**:

> **2026-11-29 MEMORY-BANDWIDTH ERA FENCE (POST-REBOOT VERIFIED):** Host memory subsystem restored to **12×96 GB DDR5-5600 MT/s + DF channel interleaving ON** (live `scripts/session/preflight_membw.sh`: **1-NUMA 24T = 117.8–124.8 GB/s** [was 36.3], **48T half = 248.8 GB/s**, **96T local = 539.3 GB/s / `--interleave=all` = 485.9 GB/s** [was 155.4]). All pre-2026-11-29 CPU bandwidth, decode-roofline, and NUMA/`--interleave=all` timings are **INVALID for cross-era comparison** — re-baseline under `scripts/session/preflight_membw.sh` (`hsmp.py` retired; do NOT reopen DF-interleave/APBDIS/FCLK; monitor host DIMMA~F vs 85°C alarm).

> **2026-11-29 Compaction Note:** Closed checkboxes (`160`) and historical prose/tracks were archived verbatim to [`../archived/2026-11-pre-reset/cpu-decode-roofline-program.md`](../archived/2026-11-pre-reset/cpu-decode-roofline-program.md). All active open boxes below are preserved intact (including multi-line wrapped text).

### Post-2026-11-29 DDR5-5600 / DF-ON & C24 CPU Queue

- [ ] **POST1129-CPU-REBASELINE** [inference] [decision-grade] Re-baseline production CPU models (`Q38FN` UD-IQ4_XS, `Qwen3.6-35B-A3B` Q8_0, `Qwen3-VL-30B`) on `C23` (`5b1b1b733`) under post-2026-11-29 DDR5-5600 / DF-interleave-ON physics (`preflight_membw.sh` >= 420 GB/s 96T), including paired `GGML_NOHUGEPAGE_PROCESS=0|1` A/B and host `DIMMA~F` thermal telemetry.
      · done when: post-2026-11-29 baseline table (`tg128`/`pp512` and served MTP decode at d1k/d8k/d32k, `NOHUGEPAGE` ON vs OFF delta, peak DIMM temp < 85C) is filed as the new CPU era anchor
      · gate: none
      · stop rule: stop-on-answer when all 3 models complete 3 ABBA pairs for `NOHUGEPAGE` with repeat spread < 2%; stop-on-futility if `preflight_membw.sh` fails (< 420 GB/s) or any DIMM exceeds 80C; gate-class = futility-only
      · model: Q38FN UD-IQ4_XS, Qwen3.6-35B-A3B Q8_0, Qwen3-VL-30B · build: C23 `5b1b1b733` CPU build · metric: decode and prefill tok/s (higher is better) · rule: anchor new era baseline and keep NOHUGEPAGE setting with >= +1.5% gain · region: CPU whole-host 96T and 48T half · est: 45 min
      · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/CURRENT-CAMPAIGN.md` `repos/epyc-orchestrator/orchestration/model_registry.yaml`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; new post-2026-11-29 anchor)

- [ ] **KV-PREV-FAST-C23-PORT** [inference] Forward-port `LLAMA_KV_PREV_FAST` (`9884e9445` / `7816502dc`, previously KEEP +4.58% CI95 [+3.33,+5.85] at d32k on C21, zero functional overlap with `5b1b1b733` cold-pos-0 MTP reset) onto `C23` (`5b1b1b733`) with `test-kv-prev-tokens`, and run paired ON/OFF A/B on `Q38FN` UD-IQ4_XS CPU at d1k and d32k under post-2026-11-29 485-539 GB/s.
      · done when: `test-kv-prev-tokens` passes 3000/3000 cases, d1k/d32k token IDs match 100%, paired ON/OFF speedup CI95 is filed, and KEEP arms are folded into C24
      · gate: none
      · stop rule: stop-on-answer when d32k ON/OFF >= 1.04x with 0 token diffs and d1k >= 0.995x over 4 ABBA blocks; stop-on-futility if d32k < 1.015x after 2 blocks or any token diff on block 1; gate-class = futility-only
      · model: Qwen3.8-Flash-Next (Q38FN) UD-IQ4_XS + MTP · build: experimental `9884e9445` forward-ported onto `5b1b1b733` · metric: d32k decode tok/s (higher is better) · rule: keep if d32k >= 1.04x and 0 token diffs · region: CPU quarter Q0-Q3 and 48T half · est: 35 min
      · inputs: `scripts/session/preflight_membw.sh` `repos/epyc-orchestrator/orchestration/model_registry.yaml`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; Tier-1 C24 fold)

- [ ] **POST1129-IQK-FA-BUILD** [inference] Build `C24` off `5b1b1b733` with `-DGGML_IQK_FLASH_ATTENTION=ON` (all code already in `5b1b1b733`, `--cpu-iqk-fa off` default), run `test-fa-rowexact`, `test-iqk-fa-sinks`, and `test-iqk-fa-worksize`, and execute paired `--cpu-iqk-fa on` vs `GGML_CPU_FA_SPLIT_KV=1` A/B on `Q38FN` (`15.1 ms/step` FA @32k = 13.5% BW!) and `Qwen3.6-35B-A3B` at 4k/32k/64k under 485-539 GB/s.
      · done when: all 3 IQK-FA unit tests pass, linkage check exits 0, and paired `--cpu-iqk-fa` ON vs OFF decode/prefill tok/s + KLD verdict is filed
      · gate: none
      · stop rule: stop-on-answer when `--cpu-iqk-fa on` achieves >= 1.03x at 32k decode or prefill with KLD <= 0.003 and 0 unit-test failures over 3 ABBA pairs; stop-on-futility if any unit test fails or 32k gain < 1.01x after 2 pairs; gate-class = futility-only
      · model: Q38FN UD-IQ4_XS and Qwen3.6-35B-A3B Q8_0 · build: C24 off `5b1b1b733` with `-DGGML_IQK_FLASH_ATTENTION=ON` · metric: 4k/32k/64k decode and prefill tok/s (higher is better) · rule: keep if >= 1.03x at 32k and KLD <= 0.003 · region: CPU 48T half and 96T whole-host · est: 40 min
      · inputs: `scripts/session/preflight_membw.sh` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; Tier-1 C24 build flag)

- [ ] **POST1129-CPU-NONWEIGHT-LEVERS** [inference] Run a paired leave-one-in ablation on `C24` (`5b1b1b733` + `LLAMA_KV_PREV_FAST`) of CPU non-weight barrier, sync, fusion, and dequant levers amplified 2-3x at 485-539 GB/s (`LLAMA_KV_PREV_FAST`, `GGML_Q38FN_GDNPROJ_FUSE`, `GGML_CONV_STATE_FWD`, `GGML_IQK_IQ4_NL`, `GGML_IQK_IQ3S_REUSE`, `GGML_CPU_TOPK_SELECT`) on `Q38FN` UD-IQ4_XS at d1k and d32k.
      · done when: per-lever and stacked ON vs OFF tok/s deltas, CI95, and 0-diff greedy checks are filed and every KEEP lever >= +1.0% is wired into `model_registry.yaml` `kernel_env`
      · gate: POST1129-CPU-REBASELINE, KV-PREV-FAST-C23-PORT
      · stop rule: stop-on-answer when each lever completes 3 ABBA pairs (and stacked composite 4 pairs) with 0 token diffs; stop-on-futility per lever if delta < +0.5% after 2 pairs; gate-class = futility-only
      · model: Qwen3.8-Flash-Next (Q38FN) UD-IQ4_XS + MTP · build: C24 CPU build · metric: decode tok/s at d1k and d32k (higher is better) · rule: keep each lever if >= +1.0% and 0 token diffs · region: CPU 48T half and 96T whole-host · est: 50 min
      · inputs: `scripts/session/preflight_membw.sh` `repos/epyc-orchestrator/orchestration/model_registry.yaml`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; harvests 2-3x amplified non-weight CPU levers)
  - 2026-11-30 (Ckpt #4, `#17`–`#24` `1a2a679a1`, `cpu_wave_final_v2_48t.json`, `cpu_wave_final_v2_96t.json`): `WIN_10` (incl. `GDNPROJ_FUSE`/`CONV_STATE_FWD`/`CPU_HC_FUSE`/`MOE_WSUM_FOLD`/`SKINNY_BALANCE`) 2p B-A-B-A 48T `d1k +7.45%` / `d26k +29.41%`, 96T `d1k +9.11%` (`50.13` peak) / `d26k +21.48%`; `ROUTER_BF16` (`+2.58 ms/step`) & `SLAB_WEIGHTED_ALL` (`+2.76 ms/step`) kept OFF (`2026-11-30-c25-overnight.md` §13–§14). Open: 3p/4p CI95 at `d1k`/`d32k` + `model_registry.yaml`.
  - 2026-11-30 (Ckpt #5, unified `#25` `e2248eb21`, `epyc-inference-research` `f7171531a`, `epyc-orchestrator` `5cdf65bf`): Persisted CPU store `/mnt/raid0/llm/kernels/builds/cpu-20261130-e2248eb21-c25/` and wired `17`-var `WIN_10` `architect_general` env (with `ROUTER_BF16`/`SLAB_WEIGHTED_ALL` excluded default-OFF) into opt-in `champion_kernel_profiles.profiles.c25_overnight_20261130` (`80/80` pytest PASS; frozen `v10` default unchanged). Open: 3p per-lever / 4p composite CI95 at `d1k`/`d32k` + default activation.
  - 2026-11-30 (Checkpoint #10 partial — `#35e` `9e7369323` + `#35f` `2339fb9ac`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/{tbo_cpu_post35ef.log,roofline_perf_cpu96_pre35ef.txt,roofline_perf_cpu96_post35ef.txt,q38fn_post35ef_48t_nodes01.json}`): Landed 512-bit AVX-512BW+VNNI ZMM Sign-Bit Mask `MXFP4` 4-row (`ny=1..4`)/2-row (`ny=5..8`) (`GGML_IQK_MXFP4_ZMM=1`), fixed `IQ4_NL n>1` silent fallback (`ggml-cpu.c:3936`, `9,666->145.38 us` at `n=8`), and flipped `GGML_IQK_SLAB_WEIGHTED_ALL=1` & `GGML_IQK_IQ3S_REUSE=1` default-ON (`189/189` CPU `MUL_MAT,MUL_MAT_ID` TBO PASS; 96T E22 roofline `MXFP4 n=1/4/8` `1.36x/6.07x/1.37x` [`3.59/6.00/7.04 TFLOPS`], `IQ3_S n=4/8` `53x/21x`). Combined with `#35f` on live dual-half `Q38FN` (`48T q0+q1 + MI210`, co-resident with `TD19 KnowLine-35B` on `q2+q3`): `d24k (p=24,948)` **`28.43 -> 43.51 t/s` (`+53.0%`, `pp=578.0`)**. Box stays OPEN pending 3p/4p CI95 matrix + default `model_registry.yaml` promotion.
  - 2026-11-30 (Checkpoint #11 partial — `#35g-cpu` `dd7a383ab` in `C26+` `858ab4376`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/c26_step35g_breakthrough_q38fn.json` SHA256 `86e49751...`): Landed fused MXFP4 up+gate+SwiGLU slab (`GGML_IQK_MXFP4_FUSE_UPGATE=1`), default-ON `GGML_MOE_WSUM_FOLD=1`, lazy per-slab down quant, `_mm_prefetch`, and `IQ4_NL n=4` recovery (`6993 -> 117.03 us`). Combined with `#35g-gpu` (`7382f7276`) on `Q38FN` `half-gpu 0-47` + MI210 `-ncmoe 6` + `DFlash2 n_max=7`: `d1k` = **`59.23 t/s`** (`pp=513.2`), `d24k` = **`55.93 t/s`** (`pp=611.5`, exact SHA `d35818cb`, `+96.7%` vs pre-`#35ef` `48T`, `3.01x` pure-CPU `AK-DTREE-2`). Box stays `[ ]` OPEN pending 3p/4p CI95 matrix.

- [ ] **C24-Q38FN-INDEXER-CACHE** [inference] Attack the #1 Q38FN CPU d32k bottleneck (`INDEXER = 20.11 ms/step = 17.2%`, growing to ~30+ ms @128k): cache completed 4-token block pooled+normed+roped indexer keys across decode steps and test AVX-512 VNNI `IQ3_S` dequant CPI + NUMA weight striping to lift 72-96T multi-quarter effective BW from 14-26% toward >= 50%.
      · done when: cached indexer block keys match reference bitwise (0 token diffs) and paired Q38FN d32k/d64k CPU decode KEEP/DROP verdict is filed
      · gate: POST1129-CPU-REBASELINE
      · stop rule: stop-on-answer when d32k decode gains >= 5.0% with 0 token diffs over 3 ABBA pairs; stop-on-futility if d32k gain < 1.5% on pair 1; gate-class = futility-only
      · model: Qwen3.8-Flash-Next (Q38FN) UD-IQ4_XS + MTP · build: experimental C24 indexer cache on `5b1b1b733` · metric: d32k/d64k decode tok/s (higher is better) · rule: keep if >= 1.05x d32k and 0 diffs · region: CPU 48T half and 96T whole-host · est: 50 min
      · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/cpu-decode-roofline-program.md`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; Tier-2 Q38FN roofline target)
  - 2026-11-30 (Ckpt #3, `5c73eb80e` `QSA_IDXK_CACHE` + `fccdd1f10`, `step16b_sparse_v2_48t.json`): `test-qsa-idxk-cache` PASS (3.67M/18x bitwise); KLD 100% identical (`0.045122`); stacked d26k `+28.79%`. Open: isolated d32k/64k 3p ABBA + IQ3_S/96T striping.
  - 2026-11-30 (Ckpt #4, `1a2a679a1`, `cpu_wave_final_v2_48t.json`, `cpu_wave_final_v2_96t.json`): `WIN_10` 48T `d26k +29.41%` & 96T `d26k +21.48%` (both bit-identical); `#24` reverted 2-row `IQ3_S` ZMM spill (`+8.9 ms/step`). Open: isolated `d32k`/`d64k` 3p ABBA + `IQ3_S` VNNI / 96T striping.

- [ ] **Q38P-1-POST1129** [inference] Measure `Q38FN` UD-IQ4_XS MTP step bytes, expert union, tokens/step, and effective streaming GB/s on `C23` (`5b1b1b733`) at post-2026-11-29 485-539 GB/s (replacing pre-reboot `Q38P-1` r4 killed by 2.05% vs 2.00% reconciliation; widen reconciliation gate to <= 3.0% for profiled-eval overhead) to unblock `Q38P-2`.
      · done when: profiled plain vs MTP d4 per-op bytes, expert union size, and achieved GB/s (reconciliation <= 3.0%) are filed and `Q38P-2` is decided
      · gate: POST1129-CPU-REBASELINE
      · stop rule: stop-on-answer when plain and MTP d4 profiles complete with node-to-eval reconciliation <= 3.0% over 3 visits each; stop-on-futility if profiler fails linkage or reconciliation > 5.0% on visit 1; gate-class = futility-only
      · model: Qwen3.8-Flash-Next (Q38FN) UD-IQ4_XS + MTP · build: C23 `5b1b1b733` profiled CPU build · metric: streaming GB/s and bytes/step (higher GB/s is better) · rule: PASS if node-to-eval reconciliation <= 3.0% · region: CPU 48T half and 96T whole-host · est: 30 min
      · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/cpu-decode-roofline-program.md`
      · pointer: `handoffs/active/cpu-decode-roofline-program.md` (INF-70; supersedes pre-reboot `Q38P-1` and unblocks `Q38P-2`)

## Track: cpu-decode-roofline-program

### Backlog

- [ ] **C26-CPU-FA-SPLITKV-MAXN-SMOKE** [inference] Lift the `GGML_CPU_FA_SPLIT_KV_MAX_N = 8` cliff (`common.h:12`, `ops.cpp:11302`) with active-block split balancing so `neq1 >= 9` (`np4`/`np8` or block-16) keeps KV splitting across 48T/96T, then run a paired Zen 5 `E22` smoke (`intake-3141`, `intake-3140`).
      · done when: `FLASH_ATTN_EXT` TBO passes across `neq1 in {1,4,8,16,32}` and paired `Q38FN` + `A3B` `np4` `d32k` KEEP/DROP verdict is filed under `preflight_membw.sh`
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md` `scripts/session/preflight_membw.sh` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
      · model: Q38FN UD-IQ4_XS and Qwen3.6-35B-A3B Q8_0 · build: experimental C25 `e2248eb21` + lifted split-KV cap · metric: np4 d32k decode tok/s (higher is better) · rule: keep if np4 d32k >= 1.04x and np1 >= 0.995x · region: CPU 48T half and 96T whole-host · est: 30 min
      · stop rule: stop-on-answer at 3 ABBA pairs >= 1.04x with DIMM < 80C; stop-on-futility if `neq1=16` op FA < 1.15x on pair 1 or preflight fails; gate-class = futility-only
  - 2026-11-30 (Checkpoint #9, `c26-cpu-34` `17ddd0d54` on `llama.cpp-experimental-c24-tier1-20261129`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/c26_step34_splitkv_smoke.json`): Raised `GGML_CPU_FA_SPLIT_KV_MAX_N` `8 -> 32` (`common.h`), added active non-`-inf` KV window balancing + zero-alloc `ssm_conv_tree` (`ops.cpp`). Verified `5,683/5,683` CPU `FLASH_ATTN_EXT` TBO, `66/66` `SSM_CONV` TBO, and `test-fa-rowexact` PASS. Paired smoke: `Qwen3.6-35B-A3B-MTP-Q8_0` `np4` (`4 x 9,215 = 36.9k` KV) `+3.6%` slot_tg `iqk_fa=on` (`5.31 -> 5.50 t/s`) & `+0.5%` wall `iqk_fa=off` (`60.73 -> 60.40 s`); `Q38FN` `AK-DTREE-2` `d1k/d28.8k` `40.31 / 18.57 t/s` (`+0.33%` tg / `+3.96%` pp at `d28.8k`, 100% exact SHA `e058ff9067886018`/`e8a71bad75bd391c`). Box stays OPEN pending 3-pair ABBA + `Q38FN np4 d32k` + DIMM `< 80C` confirmation for final `>= 1.04x` verdict.
  - 2026-12-01 (Checkpoint #14 partial — `ce91b69d2` / `epyc-inference-research` `88a65178a`; `repos/epyc-inference-research/data/c26-campaign-20261130/c26_cpu_splitkv_maxn_abba_node1_local.json`): Isolated 24T Node 1 single-stream A3B 3-rep ABBA (`maxn=32` vs `maxn=8`): `100%` bit-exact (`sha=8584a576571824fe` at `d6k`, `4d2ed23d4bd9ceca` at `d24k`), `d6k +1.16%` (`25.22 vs 24.93 t/s`), `d24k -3.13%` (`22.58 vs 23.31 t/s`). Box stays `[ ]` OPEN pending `48T`/`96T` `Q38FN` + `A3B` `np4` `d32k` paired verdict under `preflight_membw.sh`.

- [x] **C26-IQK-VBMI-IQ23-SMOKE** [inference] Port `#33331` zero-gather AVX-512 VBMI/VNNI (`vpermi2b` + `vpmultishiftqb` + `vpdpwssd`) into `iqk_gemm_iquants.cpp` for `IQ3_XXS`/`IQ2_*` ZMM + `IQ3_S` `vpermi2b`-vs-`vpgatherdd` A/B and `512-1024 B` SW prefetch on Zen 5 `E22` (`intake-3091`, `intake-3093`). ✅ 2026-11-30 KEEP (`llama.cpp-experimental-c24-tier1-20261129` `e120912cc`, `59536262b`, `ce91b69d2` / `10817`; `repos/epyc-inference-research/data/c26-campaign-20261130/c26_iqk_vbmi_iq23_smoke_59536262b.json` SHA-256 `5eaafe1abee4`): `preflight_membw.sh` PASS (`q0=124.7`, `socket96=527.4 GB/s`), `219/219 + 28/28` TBO PASS; `IQ3_S` VBMI STRONG KEEP (`2.118x` 48T / `1.436x` 96T op GFLOP/s, `4B-IQ3_S` `+4.1%` tg128 / `+5.7%` pp512 48T → `GGML_IQK_IQ3S_VBMI` flipped DEFAULT ON in `ce91b69d2`, `=0` opts out); `IQ3_XXS` KEEP (`1.85–1.90x` 48T / `1.38–1.54x` 96T, `Q38FN-GSQ-IQ3_XXS` `+1.5%` tg / `+3.3%` pp 48T); `IQ2_XXS/XS/S` KEEP (`1.18–1.39x` op up to `5.04 TFLOP/s`, `2B-UD-IQ2_M` `+8.8–9.7%` pp)
      · done when: `MUL_MAT`/`MUL_MAT_ID` TBO passes bit-identically across IQ2/IQ3 types and paired Zen 5 `48T`/`96T` KEEP/DROP verdicts are filed under `preflight_membw.sh`
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md` `scripts/session/preflight_membw.sh` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
      · model: Q38FN UD-IQ4_XS (IQ3_S) and IQ3_XXS/IQ2 fixtures · build: experimental C25 `e2248eb21` + VBMI IQK · metric: op GFLOP/s and decode tok/s (higher is better) · rule: keep if IQ3_XXS/IQ2 op >= 1.25x or IQ3_S >= 1.05x with 0 diffs · region: CPU 48T half and 96T whole-host · est: 40 min
      · stop rule: stop-on-answer at 3 ABBA pairs with bit-exact TBO and DIMM < 80C; stop-on-futility if `IQ3_XXS` ZMM op < 1.10x or preflight fails; gate-class = futility-only
  - 2026-11-30 (Checkpoint #11 partial — `#38` `e120912cc` in `C26+` `858ab4376`, `/mnt/raid0/llm/kernels/builds/cpu-20261130-858ab4376-c26/`): Landed AVX-512 VBMI ZMM kernels for `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, and `IQ3_XXS` (`SHA256SUMS` OK, `verify_ggml_linkage.sh` PASS). Box stays `[ ]` OPEN pending full `IQ2`/`IQ3` `MUL_MAT`/`MUL_MAT_ID` TBO + paired Zen 5 `48T`/`96T` KEEP/DROP verdicts under `preflight_membw.sh`.
  - 2026-11-30 (Checkpoint #13 CLOSED — `#38` `e120912cc` + `#38b` `ce91b69d2` / `10817`; durable receipt `repos/epyc-inference-research/data/c26-campaign-20261130/c26_iqk_vbmi_iq23_smoke_59536262b.json`, SHA-256 `5eaafe1abee4baffa1f782dc78cbe4b6f0d29dfc2c247b8f9925d88d60cf6e17`): `preflight_membw.sh` PASS (`q0=124.7`, `socket96=527.4 GB/s`); CPU `test-backend-ops` `219/219` (`IQ2_*`/`IQ3_XXS` `VBMI_IQ23=1`) + `28/28` (`IQ3_S` `IQ3S_VBMI=1` default ON in `ce91b69d2`) PASS. Paired Zen 5 `48T`/`96T` ABBA verdicts: (1) **`IQ3_S` VBMI → STRONG KEEP** (`2.118x` 48T `519.7 -> 1100.5 GFLOP/s` / `1.436x` 96T `1120.8 -> 1609.0 GFLOP/s`; `4B-IQ3_S` 48T `+4.1%` tg128 `38.77 -> 40.36 t/s`, `+5.7%` pp512 `516.22 -> 545.88 t/s`; `GGML_IQK_IQ3S_VBMI` flipped **DEFAULT ON** in `ce91b69d2`, `=0` opts out); (2) **`IQ3_XXS` VBMI → KEEP** (`1.85–1.90x` 48T `n=1/4` / `1.38–1.54x` 96T `n=1/4`; `71 GB` `Q38FN-GSQ-IQ3_XXS` 48T `+1.5%` tg128 `25.09 -> 25.46 t/s`, `+3.3%` pp512 `189.65 -> 196.00 t/s`); (3) **`IQ2_XXS`/`IQ2_XS`/`IQ2_S` VBMI → KEEP** (`1.18–1.39x` op up to `5.04 TFLOP/s` `iq2_xs_n8` 96T; `Qwen3.5-2B-UD-IQ2_M` `+8.8%` 48T / `+9.7%` 96T pp512). Synced to `C26.serving-config.json` & `model_registry.yaml`.

- [ ] **POST1129-CPU-HUGEPAGE-TLB-PROBE** [inference] Measure paired `GGML_NOHUGEPAGE=0|1` plus size-thresholded `MADV_NOHUGEPAGE` (`< 32 MiB` only, `MADV_HUGEPAGE` `>= 32 MiB`) with `perf stat -e dTLB-load-misses,dTLB-loads,iTLB-load-misses` under local, 48T half, and 24T quarter placement on `C23` (`5b1b1b733`) to resolve the 4 KiB file-backed `mmap()` dTLB ceiling (`12 MiB` vs `6 GiB` L2 dTLB reach on Zen 5) left unmeasured by `GGML_NOHUGEPAGE_PROCESS` (`intake-3076`).
      · done when: paired `GGML_NOHUGEPAGE=0|1` and thresholded-THP tok/s, `dTLB-load-misses`, `/proc/<pid>/smaps_rollup` `FilePmdMapped`/`AnonHugePages`, and peak DIMM temp < 85C are filed with a KEEP/DROP setting for `model_registry.yaml`
      · gate: POST1129-CPU-REBASELINE        · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/cpu-decode-roofline-program.md` `repos/epyc-orchestrator/orchestration/model_registry.yaml`
      · model: Q38FN UD-IQ4_XS and Qwen3.6-35B-A3B Q8_0 · build: C23 `5b1b1b733` CPU build (plus optional threshold patch) · metric: decode tok/s and dTLB miss rate (higher tok/s is better) · rule: keep policy achieving >= +1.5% tok/s with 0 NUMA stranding regression · region: CPU 48T half and 96T whole-host · est: 25 min
      · stop rule: stop-on-answer when 3 ABBA pairs complete with `preflight_membw.sh` >= 420 GB/s and DIMM temp < 80C; stop-on-futility if `FilePmdMapped == 0` under all arms or delta < +0.5% on pair 1; gate-class = futility-only
  - 2026-11-30 (Ckpt #3 Step F2 `P5a`, `preflight_membw_cpu_wave.json` PASS 545 GB/s): Q38FN 48T `--no-mmap --interleave=0,1` `perf stat` — `NOHUGEPAGE=1` `tg64 +4.00%` (`22.94 vs 22.06`), `pp512 +1.26%` (`307.02 vs 303.20`) despite `28.16%` vs `2.63%` dTLB misses (`~1.5 MiB` experts strand on 1 node under 2 MiB THP) → **KEEP `GGML_NOHUGEPAGE=1` default-ON** for interleaved 48T/96T (`2026-11-30-c25-overnight.md` §8.3). Open: `<32 MiB` threshold THP, 24T/local + `mmap` `FilePmdMapped`, A3B, host DIMM.

- [x] **C24-ZEN5-Q80-IQ4XS-SIMD-SCALES** [inference] Eliminate the `iqk_gemm_kquants.cpp:1422` (`mul_mat_iq4_xs_r8_q8_k`) stack-union store-forwarding stall via ZMM permute/alignr (`#33255` principle) and port `#30036`'s `^0x80` + `comp`-seeded `6x32` ZMM `vpdpbusd` micro-kernel into `iqk_gemm_legacy_quants.cpp` for `Q8_0` verify `ne11 = 2..31`, then run a bounded Zen 5 smoke (`intake-3054`, `intake-3075`, `intake-3085`). ✅ 2026-11-30 KEEP (`llama.cpp-experimental-c24-tier1-20261129` `65d328e83` `c26-cpu-31` + `72c0ae893` + `1a2a679a1`; `/mnt/raid0/llm/tmp/c26-campaign-20261130/{q8_0_zmm_tbo_perf_48t.json,c26_step31_q8_0_zmm_48t_abba.json,c26_step31_q8_0_zmm_96t_abba.json}`): default-ON `GGML_IQK_Q8_0_ZMM=1`, `532/532` `MUL_MAT` + `80/80` `MUL_MAT_ID` + `513/513` forced-R16U/fused + `54/54` witnesses PASS; `4,000x` lower NMSE (`8.231e-14` vs `3.285e-10`), A3B KLD `0.13σ` null; 48T A3B pp `+11.61%`/dec `+1.76%`, 96T A3B pp `+24.03%`/dec `+5.60%`, 96T Q38FN pp `+18.93%`
      · done when: `test-backend-ops` passes 100% for `IQ4_XS` and `Q8_0` across `ne11=1..64` and paired Zen 5 `Q38FN` + `Q8_0` `ne11=5,8,16` KEEP/DROP verdict is filed
      · gate: POST1129-CPU-REBASELINE        · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/cpu-decode-roofline-program.md` `repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh`
      · model: Q38FN UD-IQ4_XS and Qwen3.6-35B-A3B Q8_0 · build: experimental IQK Zen 5 off `5b1b1b733` · metric: op GFLOP/s and MTP verify tok/s (higher is better) · rule: keep if op >= +5% or e2e >= +1.5%, 0 TBO fails · region: CPU 48T half and 96T whole-host · est: 40 min
      · stop rule: stop-on-answer at 3 ABBA pairs >= +5% op or >= +1.5% e2e with DIMM < 80C; stop-on-futility if op speedup < +2% on `test-backend-ops perf`; gate-class = futility-only
  - 2026-11-30 (Ckpt #4 `P5b`, `#21` `72c0ae893` + `#24` `1a2a679a1`, `cpu_wave_final_v2_48t.json`): `IQ4_XS`/`Q4_K`/`Q5_K`/`IQ3_S` store-fwd fixes 1,462/1,462 TBO PASS; 2-row `IQ3_S` spill reverted; `SLAB_WEIGHTED_ALL` opt-in OFF (`+2.76 ms/step`). Open: `#30036` `Q8_0` `6x32` ZMM + `Q8_0` `ne11=5,8,16` smoke.
  - 2026-11-30 (Checkpoint #7, `c26-cpu-31` `65d328e83` on `llama.cpp-experimental-c24-tier1-20261129`, default-ON `GGML_IQK_Q8_0_ZMM=1`; `/mnt/raid0/llm/tmp/c26-campaign-20261130/{q8_0_zmm_tbo_perf_48t.json,c26_step31_q8_0_zmm_48t_abba.json,c26_step31_q8_0_zmm_96t_abba.json}`): `532/532` `MUL_MAT`, `80/80` `MUL_MAT_ID`, `513/513` forced-R16U, `513/513` forced-fused, and `54/54` `iqk_q8_0_prefill` witnesses PASS (`ZMM=1` and `ZMM=0`); `4,000x` lower NMSE vs native on skewed activations (`8.231e-14` vs `3.285e-10`), `A3B` KLD `PPL(Q)/PPL(base)=0.9995 ± 0.0039` (`0.13σ` null); E22 `preflight_membw.sh --all-quarters` PASS (`532.0 GB/s` 96T read-sum, `545.8 GB/s` gemv-2560): 48T `a3b_bench` `pp5 +7.08%` / `pp16 +6.76%` / `pp31 +19.57%`, 48T served `A3B Q8_0 + MTP` `d1k` pp `709.75 -> 792.16 t/s (+11.61%)`, decode `57.87 -> 58.89 (+1.76%)`, `d8k` pp `+10.14%` (`ebd90fb8b7724580` greedy SHA match), 48T served `Q38FN` `d1k` pp `+4.33%` / decode `+1.25%`; 96T served `A3B` `d1k` pp `667.68 -> 828.11 t/s (+24.03%)`, decode `72.72 -> 76.80 t/s (+5.60%)`; 96T served `Q38FN` pp `296.81 -> 353.00 t/s (+18.93%)` (`350be820ba105085` greedy SHA match).

- [x] **C24-CPU-BPE-TOK-BUNDLE** [non-inference] Re-anchor `TOK-BPE-TIME-1` onto `C23` (`5b1b1b733`) noting upstream `#32859` (`intake-2829`) merged `2026-11-24` (`2a487782f`) and all five served Qwen3.6/3.8 GGUFs use `tokenizer.ggml.pre = qwen35` (`byte_encode = true`, identical hot path to `qwen2`), and if 100k-token prompt tokenization is >= 2% of cached-turn TTFT (or as clean C24 hygiene) port `#32859` + `#33164` (`a43d06e`) with `test-tokenizer-0` (`qwen2`, `qwen35`) and a 20-prompt token-ID identity check (`intake-3059`, `intake-2829`). ✅ 2026-11-30 DONE (`llama.cpp-experimental-c24-tier1-20261129` `#22` `8d4c42230`, carried in `e2248eb21`/`3c984e428`; `/mnt/raid0/llm/tmp/c26-campaign-20261130/tok_bpe_time1_closure.json`): `1.64x` BPE speedup on 27B (`114.10->69.77 ms`, `15.96%` TTFT) & A3B (`113.30->68.94 ms`, `5.67%` TTFT), both `>> 2%` gate, `4/4` `test-tokenizer-0` PASS, `0/20` prompt diffs
      · done when: 100k-token timing on `C23` is recorded and either the `#32859`+`#33164` port passes `test-tokenizer-0-qwen2`/`qwen35` + 20-prompt 0-diff identity check or is closed with measured share < 2%
      · gate: TOK-BPE-TIME-1        · inputs: `handoffs/active/cpu-decode-roofline-program.md` `repos/epyc-orchestrator/orchestration/model_registry.yaml`
  - 2026-11-30 (Ckpt #4 `P5c`, `#22` `8d4c42230`, `bpe_100k_prompt.txt`): `#32859`+`#33164` ported, `4/4` `test-tokenizer-0` PASS, 105k Q38FN `qwen35` `113.5->66.5 ms` (`1.71×`, SHA `4a5ad0193f3ef2a8`). Open: 20-prompt diff + `TOK-BPE-TIME-1`.
  - 2026-11-30 (Checkpoint #7, `/mnt/raid0/llm/tmp/c26-campaign-20261130/tok_bpe_time1_closure.json`): Closed remaining 20-prompt diff (`twenty_prompt_diffs: 0` across `bpe_p0.txt..bpe_p19.txt`) and `TOK-BPE-TIME-1` per-vocab timing (`27B`: `114.10 -> 69.77 ms`, `1.64x`, `15.96%` of `715 ms` median cached-turn TTFT; `A3B`: `113.30 -> 68.94 ms`, `1.64x`, `5.67%` of `2.0 s` median TTFT; both `>> 2%` gate, bit-identical SHA `4a5ad0193f3ef2a8`).
- [x] **TOK-BPE-TIME-1** [non-inference] Time tokenization of one real 100k-token orchestrator prompt with the vocab only (no weights, one core, seconds) on the Qwen3.8-27B and Qwen3.6-35B-A3B vocabularies at C19 a6a32c1 (intake-2829#00, intake-2829#04, intake-2829#05). Compare with the cached-turn TTFT of the same roles from existing rows. If tokenization is under 2% of cached-turn TTFT, close the upstream #32859 port; if 2% or more, port it as one commit on an experimental branch after upstream human review, with test-tokenizer-0 for qwen2 and qwen35 and a token-id diff on 20 real prompts. ✅ 2026-11-30 DONE (`llama.cpp-experimental-c24-tier1-20261129` `#22` `8d4c42230`; `/mnt/raid0/llm/tmp/c26-campaign-20261130/tok_bpe_time1_closure.json`): 27B `114.10->69.77 ms` (`1.64x`, `15.96%` of `715 ms` TTFT) & A3B `113.30->68.94 ms` (`1.64x`, `5.67%` of `2.0 s` TTFT), both `>> 2%` gate; `#32859`+`#33164` port landed, `4/4` `test-tokenizer-0` PASS, `0/20` prompt diffs
      · done when: per-vocab tokenize ms and share of cached-turn TTFT recorded under this box with the port closed or filed
      · gate: none
  - 2026-11-30 (Ckpt #4 `P5c`, `#22` `8d4c42230`, `/mnt/raid0/llm/tmp/c25-campaign-20261130/bpe_100k_prompt.txt`): Q38FN `qwen35` 105,349 tok `113.5->66.5 ms` (`1.71×`, SHA `4a5ad0193f3ef2a8`), `#32859`+`#33164` landed (`4/4` `test-tokenizer-0` PASS). Open: 27B/A3B per-vocab ms, cached-turn TTFT share, 20-prompt diff.
  - 2026-11-30 (Checkpoint #7, `/mnt/raid0/llm/tmp/c26-campaign-20261130/tok_bpe_time1_closure.json`): `Qwen3.8-27B-Q8_0` (`105,349` tok): `114.10 -> 69.77 ms` (`1.64x`, `15.96%` of `715 ms` median cached-turn TTFT, SHA `4a5ad0193f3ef2a8`); `Qwen3.6-35B-A3B-MTP-Q8_0` (`105,349` tok): `113.30 -> 68.94 ms` (`1.64x`, `5.67%` of `2.0 s` median TTFT, SHA `4a5ad0193f3ef2a8`); both `>> 2%` threshold, `0/20` prompt token-ID diffs (`bpe_p0.txt..bpe_p19.txt`).
- [ ] **DEPTH-ENV-1 — Publish one measured context-depth throughput envelope for the models under launch-flag exploration: prefill and decode at 16K, 32K, 48K and 128K, assembled from existing runs (Q38FN depth record, KVU-12.6 and the 16k/64k exact-comparison row) with the source commit and binary per cell, adding at most one new cell where a compaction-relevant budget is missing; hand the table, not flag changes, to the OpenCode launch-flag session.**
      · class: non-inference
      · section: Context-depth throughput envelope — intake 2026-11-06 (2611.05306)
- [ ] **D6 — the 796 small dense gemvs run at 40% of read bandwidth while the one big gemv runs at 94%.**
      B1 measured dense `mul_mat` 61.1 GB/s and `mul_mat_id` 61.8 GB/s against `lm_head` 143.9 GB/s — same
      op, same kernel, only the size differs, so per-call ramp/imbalance is the cost; the worst single node
      is the F32 router `ffn_moe_logits` (48 × f32 2560×512: 4.20 ms wall for 2.10 ms compute; one at
      1,118 µs wall for 32 µs compute) — B4's router requant now has 4.2 ms/token at stake. Bucket them by weight bytes from the D0-b node dump (the
      4-stream hyper-connection loras at 2560×320, the F32 router, indexer projections, shared expert).
      Levers in order: cap `nchunk0` so a thread never gets fewer than ~64 rows (idle threads still hit
      the graph barrier, so this only helps once D2 elides it); concatenate the per-stream lora weights
      at load into one `mul_mat` per hc site (fewer nodes, same math, bit-exact if accumulation order is
      preserved); quantize the F32 router (B4). Measure the dense-path in-function median before and after.
      **Next (2026-11-17, hygiene): STILL LIVE, narrowed.** The sub-2 MB placement half is DONE (D6-PLACE + the adopted THP shim: residual 0.243 ms/token, 'nothing measurable remains'). What survives is the node-size bucketing and the three levers, which need a fresh C12 (`457d5fc523ba5cc687a333a588c1dc15db9346f4`) node profile; that profile is Q38P-1(c)'s window — bucket by weight bytes from it, do not take a separate window.
      · section: Axis D — the dispatch floor (the largest term, and the least measured)
  - 2026-11-30 (Ckpt #4, `#17`–`#24` `1a2a679a1`, `cpu_wave_final_v2_48t.json`, `ablate_p1_+ROUTER.log`): `MOE_WSUM_FOLD` (`cf7b36d56`+`3e89fa3d2`), `GDNPROJ_FUSE` (`e78dac95e` `ne11=1..8`), `CPU_HC_FUSE` (`0bf8e654a`+`1a2a679a1`, `284` anchors/`928` ops) KEEP in `WIN_10`; `GGML_ROUTER_BF16` (`c28af4410`) opt-in OFF (`+2.58 ms/step`). Open: weight-bytes node bucketing (`Q38P-1-POST1129`).
- [ ] **PROD-3 — promote a CHAMPION artifact and retire the anchor** (this is what remains of OP-37).
      `-gateup-r16` is the best measured (12.73 vs 12.61).
      **⚠ RECONCILE BEFORE ANSWERING OP-37 (flagged 2026-09-07):** B4 measured **`IQ4_XS-uniform-r16` with
      the F16 router** at +1.69% MTP / +0.63% plain, PPL null with a stated MDE of 1.041%, α up 0.8209 →
      0.8227 — an **artifact-axis** GO that is deliberately *not* folded into the champion kernel (it is the
      only non-bit-identical lever, and folding it would silently retire the property that makes the champion
      promotable on a digest match). **So "the champion artifact" and "the champion kernel" are now two
      different objects, and this row names only the older of the two candidates.** Decide which artifact
      OP-37 is about before the 92 GB deletion is authorised. Once a champion exists the comparison basis is
      transitive — future deltas bench against the champion, exactly as autokernel already operates — and
      `IQ4_XS-uniform` (92 GB) becomes deletable. Precondition: confirm unsloth still publishes it (~2.8 h
      re-download, recoverable, not a one-way door).
      **★ G2-CONC gates this too.** A champion *artifact* promotion ships the same serving path as a kernel
      promotion; the coherence evidence must be on the candidate pair (kernel + artifact) actually being
      promoted. Do not close it by citing champion-3's own G2-CONC run if the artifact changes.
      Run it with the `coherence_gate` procedure (tier 0 paired byte-identity vs the anchor first), not
      `classify.py` (CLS-RECT, 2026-10-04).
      **2026-10-20 — operator ruling resolves the anchor half:** *"focus on UD-IQ4 XS instead. This will allow
      us to reclaim more space."* The anchor is now the served UD-IQ4_XS 3-shard set (RECLAIM-2's keeper). The
      recipe `scripts/lib/qwen38_flash_next_recipe.py` (research, rev 2026-10-20) pins `TRUNK_SHARDS` = UD and
      keeps the uniform file as `MEASURED_TRUNK`, the identity of every past headline. `IQ4_XS-uniform` is
      **retired**, and its deletion is the operator's own action. Two corrections to the precondition above:
      the file is **not on HF**, and it is a quant-from-quant that `llama-quantize --allow-requantize <UD
      shard 1> … IQ4_XS` (build 10151, `requant.log`) regenerates; bit-identity of a regeneration is unproven.
      **Consequence: the CPU-decode measurement epoch resets.** Every INF-70 headline (23.16, 33.370, 43.281 /
      27.893) is a uniform-file number. UD streams 5.839 GB/token against 4.166 (+40%), and OP-32 measured
      it −13% decode, so a re-bench on the served artifact is expected to read lower. That gap is an artifact
      fact, not a regression. Remaining under this row: the champion-kernel promotion half, plus a G2-CONC and
      speed re-baseline on the UD pair.
      · section: ★ OPERATOR DECISION 2026-09-05 — OP-35 RESOLVED: MTP GOES TO PRODUCTION, AND THE RECIPE OWNS IT
- [ ] **STAT-1-SWEEP — relabel every per-prompt-paired significance claim in this campaign (now LABEL-SWEEP, below).** **LABEL-SWEEP — one pass over this handoff's header and the wiki pages that quote campaign numbers (absorbs STAT-1-SWEEP, SCALE-1, CLOSE-4, WRAP-1, WRAP-9(b), WRAP-12, WRAP-13, CLS-RECT-1).** In one commit: (1) every per-prompt-paired significance claim -> INVALID METHOD, original number kept beside the label; (2) every pre-2026-09-07 cold absolute -> hot/cold scale offset +4.36% marked per row; (3) every champion-vs-pristine ratio -> "recipe-to-recipe, not knob-controlled"; (4) the two retracted framings ("2 MB THP boundary", universal /3 haircut) -> purged or marked RETRACTED; (5) 1.4993x / 1.5149x / 23.16 t/s / 1.876x / build-10221 figures -> SUPERSEDED, never swapped for another retired number; (6) PROD-1 prose recipe corrected to what /proc/PID/environ showed; (7) the headline champion arm relabelled with its two-commit instrumentation delta (bin-r1 10303 vs ef81196d5); (8) chat-path COHERENT/SALAD labels re-cited as synthetic-id labels per CLS-RECT-1. Scratch reports under /mnt/raid0/llm/tmp are out of scope (not in git). Done when `grep` for each retired figure in handoffs/ and wiki/ returns only annotated hits.
      · section: Tasks filed from the 2026-09-08 findings
- [ ] **★★ NOFOLD-1 — `feature/tree-draft-v6` MUST NOT FOLD. Record the no-fold list where the fold checklist reads it.** Add to `docs/reference/kernel-manifests/README.md` (presence gates) a NO-FOLD section: (a) `feature/tree-draft-v6` must not fold — the champion carries a later contradicting decision; (b) `inf70/sync17-fix2` @ 2516c9807 and `inf70/retest1-fix1` must not fold as-is — `GGML_SCALE_SPLIT` and `GGML_SOLO_YIELD_ROWCOL` default ON are the -2.136% regression and must be flipped OFF first; retest1-fix1 is a measurement instrument, not a lever. Done when the kernel-promotion skill's fold step cites that section.
      · section: Tasks filed from the 2026-09-08 findings
- [ ] **REGIONLOCK-1 — BUILDS THAT SKIP `region-lock` RUN STRAIGHT THROUGH A HELD BENCH LOCK. This
      affects EVERY agent on this host, not just this campaign.** Evidence:
      `harness1/CONTENTION-FINDING.md` — `A_OLD1` held all four regions, and a bench role blocks
      until every region is free, so a lock-respecting build *cannot* overlap; yet `cc1plus` ran at
      **1200% across `0-191`** for the arm's duration. CHAMPION-3's own `build3.sh` is an instance of
      the shape (`cmake --build -j 40`, no `region-lock` wrapper). Either wrap the build path or
      detect the bypass. **⚠ This is measurement infrastructure, not CPU-decode research — it should
      NOT stay on the INF-70 row. Placement is the index owner's call (`pipeline-integration-index.md`
      is the closest fit) and it needs its own id and handoff.** Operator decision 2026-11-02 (MEAS-1-DECIDE option A): serialize — every champion/candidate BUILD takes the region-lock `bench` role around compile and bench (compiles alone suffice, per the peak discriminator), and CLOSE-8's point stands: region-lock constrains only callers, so detect the bypass too. Done when `build3.sh`-class scripts and the AK build path run under `region-lock run` and a held bench lock makes an unwrapped `cc1plus` burst visible in the contention log.
      · inputs-missing: `harness1/CONTENTION-FINDING.md`
      · section: Tasks filed from the 2026-09-08 findings
- [ ] **★★ CLOSE-2 — FILE THE VACUOUS-INSTRUMENT PATTERN AS ONE PATTERN, NOT FOUR INCIDENTS, AND LAND
      THE THREE STRUCTURAL GUARDS OUT OF SCRATCH.** Four in one day across two campaigns:
      (a) our contention screen **passed both contaminated arms** — it watched CPU while the confound
      went through **DRAM bandwidth**; (b) our kill check reported **four live processes dead**
      (`ps -p` false negative); (c) their FOLD-2 parser **counted zero OKs and would have reported
      PASS**; (d) our `tools/gate.py aa` **computed over an arm its own screen had DROPPED**
      (`pair_p95 = 4.8% / STOP` against the pre-registered `1.051% / PASS` over the 5 kept arms).
      **★ Common form: a check that produces a verdict without verifying it had anything valid to
      verify.** Guards adopted and **mutation-tested** in scratch: a gate **cannot PASS on zero cases**
      (<2 usable arms ⇒ `AA_GATE=INVALID`; an empty permutation side ⇒ `PERM=INVALID`); a gate
      **cannot compute over arms its own screen rejected** (all statistics through one `screened()`);
      **death is verified by `/proc` existence, not `ps`.** They live in
      `/mnt/raid0/llm/tmp/inf70/agents/retest1/tools/` and **are lost with scratch**. Land them beside
      MEAS-5's `build_locked.sh` and PROD-1's module (WRAP-10). **The wrong `4.8%` line is KEPT in the
      record deliberately** — a bug's output is evidence about the instrument. Narrowed to the three guards, each with a test: (a) the contention screen samples DRAM bandwidth or is labelled CPU-occupancy-only; (b) the kill check reads /proc/<pid> existence, never ps -p; (c) every FOLD/gate parser asserts an expected OK count > 0 and refuses an arm its own screen dropped. The pattern write-up is a wiki lesson, not a box.
      · class: non-inference
      · section: CLOSE-1..CLOSE-11 — derived actionables filed at the 2026-09-08 CLOSE-OUT wrap-up
- [ ] **★ CLOSE-3 — `ps -p` IS NOT A DEATH TEST; `CLAUDE.md` CURRENTLY SAYS IT IS.** Root `CLAUDE.md`
      → *Process Management* instructs "after killing a process, **verify it is dead (`ps -p <pid>`)**".
      Measured 2026-09-08: `ps -p` reported **four live processes dead**. **`/proc/<pid>` existence is
      authoritative.** This is a governance-file correction, not a campaign note — route it, do not
      leave it here. Pairs with CLOSE-2.
      · section: CLOSE-1..CLOSE-11 — derived actionables filed at the 2026-09-08 CLOSE-OUT wrap-up
- [ ] **CLOSE-6 — SYNC-16 WAS NOT REACHED BY RETEST-1.** Its partial-selection top-k is a real
      **10.36× kernel speedup** that read **≤ +0.04% served**, measured on the **cold** harness with the
      **pre-fix sampler** — i.e. unresolved by INSTRUMENT, which is exactly RETEST-1's admissible scope.
      Re-filed here rather than left inside a closed row. **Gated by the operator's stop on lever
      research**, and by RETEST-1's own four preconditions (post-fold baseline, hot-vs-hot only, the
      floor re-measured if the GPU loop relaunches, and the two-ping start protocol). Run it as an AK-loop CPU candidate on the current champion tip (hot-vs-hot, post-v10 baseline, the loop's own floor), not as a manual campaign; decision: >= +1.0% served above the floor over >= 5 interleaved pairs keeps it, else the lever is closed for good.
      · section: CLOSE-1..CLOSE-11 — derived actionables filed at the 2026-09-08 CLOSE-OUT wrap-up
- [ ] **★ CLOSE-9 — A HALT DOES NOT DRAIN AN ALREADY-QUEUED CHAIN. Structural, not careless.**
      A `chain2.sh` queued **before** a gate proceeded on its own after the halt and ran an
      **unannounced `-j48` build** — **the same shape as the GPU loop's unannounced build three hours
      earlier**, in a different campaign. Two instances of one mechanism in one day is a design defect,
      not two lapses. Task: any campaign driver that queues work must expose a **drain** that a halt
      actually reaches, and an announced build must be announceable *at execution time*, not only at
      queue time. Pairs with CLOSE-8 (both are "the lock cannot see this") and REGIONLOCK-1. [check: does the compute-calendar launcher / gpu_window_executor expose a drain that a halt reaches (queued rows do not start after a halt)? If yes, retire as satisfied by the calendar; if no, refile against that script]
      · section: CLOSE-1..CLOSE-11 — derived actionables filed at the 2026-09-08 CLOSE-OUT wrap-up
- [ ] **WRAP-6 — give two cross-campaign rules a durable home outside this handoff.** (a) *"digest the
      OBJECTS, never the linked `.so`"* — the compiler is byte-reproducible on this host (0 of 379 objects
      differed) and **the linker is not** (one commit, four `libggml-hip.so` digests). The session calls this
      **binding** and it lives only in this handoff and a progress log. (b) *"queue, never poll"* for the
      bench region — `region-lock run` already blocks in a fair queue; a poller can starve **forever** behind
      a holder that releases and immediately re-takes under a new tag (observed, not hypothetical). Candidate
      homes: `agents/shared/MEASUREMENT_POLICY.md` (a), the region-lock/bus protocol docs (b). Third rule (absorbs BACKUP-1): ref coverage — a backup of a clone is `git bundle --all` plus a ref count check against `git for-each-ref | wc -l`; `--branches` missed all 31 unique refs on 2026-09-08. Home: docs/guides/agent-workflows (measurement or ops section). Done when the three rules are in that doc and this handoff links them.
      · section: WRAP-1..WRAP-8 — derived actionables filed at the 2026-09-07 wrap-up sweep
- [ ] **WRAP-8 — `GGML_STATIC_CHUNKS`: the one separable arm SYNC-13 left on the table.** Two lines at
      `ops.cpp:9501` (FA_EXT prefill) and `:11256` (GATED_DELTA_NET), no affinity change, no loader change —
      the chunker subset of `ggml_is_numa()` without the affinity family that disqualifies `--numa`. Named in
      SYNC-13's result as *"the single arm worth running if anyone wants it"* and never filed. LOW priority.
      **Next (2026-11-17, hygiene): STILL LIVE, LOW.** `GGML_STATIC_CHUNKS` does not exist on any current tree (grep of `ggml/src` on v10 is empty) — it is an unwritten two-line patch, so the work is: write it on a `llama.cpp-experimental` branch from C12 (`457d5fc523ba5cc687a333a588c1dc15db9346f4`), then queue one prefill (pp512, FA_EXT + GATED_DELTA_NET) A/B in the autokernel loop; decode is untouched by it. **DONE 2026-11-17:** patch `8c4bcfba05f49ff53b6b75dee599f54488c0f3a0` on `llama.cpp-experimental-wrap8-static-chunks-20261117` (off C12 457d5fc52, pushed to `fork`; the old `ops.cpp:9501/:11256` anchors had drifted to 10546/12400, helper declared above both). PUBLISHED as row `wrap8-static-chunks-ab-20261117` (Q38FN UD-IQ4_XS, llama-bench pp512,2048, same binary, env-only toggle, 5 blocks of ABBA; model/build identity above). stop-on-answer when all 20 visits are valid and RESULT.json is complete (KEEP iff identity holds, geomean >= 1.010, each cell >= 1.005, >= 4/5 blocks > 1.0, A-arm CV <= 1.0%); stop-on-futility on build/identity failure or running geomean < 1.002 after block 3; gate-class = futility-only. The box stays open until the row files its verdict.
  - 2026-11-17 `wrap8-static-chunks-ab-20261117`: **INCONCLUSIVE_NOISE**, rc=0; box stays OPEN pending the quieter rerun prescribed by the rule. Printed PPL and both chunk lines matched (final 2.7199); this is not a token/logit identity proof. Across five ABBA blocks, on/off prefill ratios were 0.9903 at 512 and 1.0417 at 2048 tokens, aggregate 1.0157, with 4/5 block geomeans above 1. The 512-token A-arm CV was 5.7245%, exceeding the 1% ceiling, so neither a keep nor a drop follows. Raw `results.jsonl` SHA-256 `ce5d81ee1a8d303b18b148b636f5904bab595c8acd236421e5182919a94a7dbe`; summary `RESULT.json` SHA-256 `d3847988539d135520e5f8671aca7e6d0a2715c2634e189fe791e78da397af7c`, both under `/mnt/raid0/llm/tmp/wrap8-static-chunks-ab-20261117/out/`. [belief: cc]
    Archived source evidence: `/mnt/raid0/llm/archive/scratch-vault/2026-11/wrap8-static-chunks-ab-20261117.v1.tar.gz`, SHA-256 `21544af57159cec082484782fe91bb5b232c6a0f6aad6c6dcb320b820c131bf0`.
  - 2026-11-30 (Checkpoint #3, commit `#12a` `247beaf7e` on `llama.cpp-experimental-c24-tier1-20261129`, `/mnt/raid0/llm/tmp/c25-campaign-20261130/step16b_sparse_v2_48t.json`, `q38fn_f32ref_c2.logits`): Ported `GGML_STATIC_CHUNKS=1` (`8c4bcfba0`) onto C25; `329/329` CPU `GATED_DELTA_NET` TBO PASS; 5-way Q38FN 2-chunk KLD 100.000% identical to `ALL_OFF` (`Mean KLD 0.045122`, `EAR 95.175%`); stacked into `fccdd1f10` (`d1000` pp `+5.57%`, `d26000` pp `+27.72%`). Box stays OPEN pending isolated 5-block ABBA `pp512`/`pp2048` rerun (A-arm CV <= 1.0%) under post-2026-11-29 DDR5-5600 physics.
      · section: WRAP-1..WRAP-8 — derived actionables filed at the 2026-09-07 wrap-up sweep
- [ ] **WRAP-9 — re-derive phase R WITHIN-ARM. ⚠ PART (b) IS ITSELF SUPERSEDED — do NOT restate the
      multiplier as `1.5149×`.**
      **★ CORRECTED 2026-09-08.** `1.5149×` was a `champion3` / shim-OFF / old-harness figure and is
      **SUPERSEDED** by the 18-launch characterisation (plain **2.1857×**, MTP **1.8255×**). Part (b)
      now reads: **annotate `1.4993×` AND `1.5149×` as SUPERSEDED wherever they were propagated** —
      do not swap one retired number for another. Part (a) (the eviction-imbalance re-derivation) is
      unaffected and still open.
      *Original task:*
      Filed 2026-09-07 from HARNESS-1's backward assessment. Two separate jobs: (a) `R_C3`'s `+8.60%` is
      inflated by ~1–3 points by an eviction imbalance (`R_C1` 125 s vs `R_C3` 74 s) and must be recomputed
      from comparable rounds; (b) the pristine multiplier computed on 0 s rounds only is **1.5149×**, not
      1.4993× — the champion table has been annotated but every downstream quotation still carries the old
      figure. **Do NOT pool arms when regressing eviction cost against throughput — the pooled sign inverts.** Scope is part (a) only (the eviction-imbalance re-derivation within-arm); part (b) is LABEL-SWEEP item (5).
      · section: WRAP-1..WRAP-8 — derived actionables filed at the 2026-09-07 wrap-up sweep
- [ ] **WRAP-11 — decide the fate of the 21 branches carrying unique work.** `inf70/champion3` is pushed to
      the `fork` remote as **`experimental-inf70-champion3`**. Of 44 branches, **22 are fully contained in
      champion-3** and need no push; **21 carry unique work** and a push command for them is **pending with
      the operator**. Until it runs, that work exists only in local clones on this host.
      · section: WRAP-1..WRAP-8 — derived actionables filed at the 2026-09-07 wrap-up sweep
- [ ] **METH-1 — put the per-(node,thread) OCCUPANCY census into the AK loop's CPU profile stage.** The campaign's instrument recorded per-node wall/compute from thread 0 and ranked by dead%, which hid the winning defect (453 single-task nodes read as honest compute). Build: emit the occupancy census (per node: threads with work / threads in team, from the existing per-(node,thread) dump) in the AK CPU screen's profile step and rank candidates by occupancy loss, not dead%. Done when one AK CPU screen report carries the census column and the planner reads it.
      · class: non-inference
      · section: ★★★★★ THE CHAMPION KERNEL — `35.407 t/s` SERVED, `1.4834×`, BIT-IDENTICAL. 2026-09-06.
- [ ] **RES-VMAB-1 — Make all champion weights lockable.** Options, cheapest first: Acceptance also includes (absorbs RES-VMAB-2): every AK serving arm against :8074 records VMA B Locked/Rss/Swap from /proc/<pid>/smaps at arm start and end, so no arm can carry the swapped-baseline hazard unobserved.
  - (a) `--no-repack` (`common/arg.cpp:2247`) puts every weight in the locked host buffer. Measure tg/pp first: repack feeds the iqk GEMM, so this may cost decode speed.
  - (b) In `llama.cpp-experimental`, lock CPU extra-buffer types (repack and friends) under `--mlock`. This is a v11 candidate, never a v10 patch.
  - (c) An operator swap-policy change (swappiness 60 today, 8 GiB `/swap.img` 5.7 GiB used, mostly the 35B servers' non-weight memory).
  Acceptance: VMA B shows the `lo` flag and 0 swap after load, with speed within noise of today's recipe.
      · section: Tasks filed 2026-09-23 — champion residency (VMA B)
- [ ] **XFER-4b — iqk IQ4_NL/MXFP4 allowlist `8c4b282ae`: re-decide with a prefill A/B and a paired task-quality eval.**
  (filed 2026-10-04, ak-ds41-main) Held out of the 2026-10-04 all-keeps fold by operator decision (ledger:
  [`autokernel-champion-aggregate.md`](kernel-champion-and-promotion.md#track-autokernel-champion-aggregate) → *all-keeps fold*, "Held out").
  - For: c5 (`/mnt/raid0/llm/tmp/cpu-backlog-20261004/c5/runs/20261004T103459Z/report.md`, 6 interleaved rounds)
    measured **−40.6%** time [−41.7, −40.4] on the Q38FN IQ4_NL expert-down proxy at **N=256** (a microbench, not
    serving); N=1 and gate/up are flat.
  - Against: serving X (with it) vs Y (without), Q38FN 5 pairs: **−1.26%**, no decode gain; greedy output diverges at
    token 17 on 1 of 3 prompts (Y ≡ champion 3/3) — `/mnt/raid0/llm/tmp/fold-allkeeps-20261004/runs/20261004T125648Z/`.
    XFER-4's 10-03 serving A/B was also slower.
  - Next: a Q38FN prefill A/B at the shapes where the microbench gain lives (pp256 and larger ubatches, interleaved
    rounds), then a paired per-item task-quality eval for the output change. Fold only if prefill gains and quality is
    within tolerance. Done when that verdict is ledgered.
  - 2026-11-02 operator decision: Run the prefill A/B plus a paired task-quality eval, then re-decide (decisions-batch2-4-20261102.json)
      · class: inference
      · section: Tasks filed 2026-10-04 — DS41 keep transfer, iqk IQ4_NL/MXFP4 allowlist (CPU window 2026-10-03 17:20–17:57Z)
  - *Trigger (intake-kspec-1125 M1, no checkbox):* if a CPU-served role takes prompts of 32K tokens or more, first measure the flash-attention share of prefill there; if it is material, run the flash-attention chunks longest-first (our chunking is dynamic but cheapest-first) and then consider TACPU's L2 query-group inversion sized for Zen 5's 1 MB L2 and 32 MB per-CCD L3 (intake-2959). Its AMX GEMM and AVX-512 softmax overlap has no Zen 5 counterpart.
- [ ] **CAFE-5 — REBUILD R2: GDN raw gates + state-rows mode for qwen35moe, CPU, np=1.** Port fork `ggml_gated_delta_net_rows` / `_set_raw_gates`, the CPU kernel branches and `build_rs_cache_view` / `build_rs_write_rows` and wire `qwen35moe.cpp` (the fork wires only qwen35). Rows mode only for np=1 (self-documented reorder hazard, fork llama-graph.cpp:3724+). Gates: P1 unit equivalence, P4/P5 rollback harness, P6 identity 100%, P7 >= +1.0% above floor on `serving:q38fn-...-cpu-t48-mtp-d4`. Do not touch the HIP kernel here. (intake-1925 claim 4) — Owner: workspace-ec (2026-10-06). On a P6/P7 pass, seed AK-A (raw gates) and AK-B (rows mode) in the AK planner with the measured magnitude (absorbs CAFE-6).
      · section: Tasks filed 2026-10-06 — GDN raw gates and rows mode (cafe-llama intake-1925)
- [ ] **G2-CONC — BLOCKING PROMOTION GATE. Must run on the PROMOTION CANDIDATE BINARY, not on an ancestor.**
      **This gate is NOT satisfiable by inheritance: citing `10acba0ab`'s COHERENT 4/4 does not close it**,
      and neither does the ancestry check above — the ancestry proves the fix is present, not that the
      stacked champion still clears the trigger.
      **INSTRUMENT (CLS-RECT, rectified 2026-10-04, operator-approved): the shared deterministic
      `coherence_gate` library (`epyc-inference-research`, branch `feat/coherence-gate-ec`), NOT INF-70
      `classify.py`.** classify.py's chat clients passed synthetic token ids, so its uniq/top/run rules never
      ran, and its fixed `uniq < 0.35` false-flags coherent text above ~300–500 tokens. Its labels may be
      quoted as history, never as this gate's verdict. The earlier repro client
      (`/mnt/raid0/llm/tmp/inf70/agents/mtp-conc/client.py`) scores a distinct-WORD ratio ≥ 0.35 and is not
      reusable as the instrument; `agents/batch-envelope/conc.py` (real ids, byte-identity) is the repro shape.
      **Arms** (on the promotion candidate binary, greedy, `cache_prompt` false):
      (a) **`-np 4` simultaneous admission** on the production prompt mix.
      (b) **A direct probe of the `>= 32`-row trigger**: the 48-row ubatch shape that originally broke it
      (4 simultaneous ~12-token prompts) **and** a long-prompt arm — both cross the same threshold by
      different routes, and the champion's row-count-changing levers could move either one independently.
      Record the ubatch row counts actually observed, not the ones predicted from prompt length.
      **Anchor**: every prompt is also served ALONE (one request in flight, same binary, same launch
      recipe). That solo output is the per-prompt anchor. Also record solo-anchor identity against the
      incumbent production binary (informational: candidate-vs-production drift).
      **Prompt set**: at least half the items gradable (MC / exact-match / numeric with an `expected`
      answer from `question_pool.jsonl`), and `max_tokens` large enough that gradable items reach their
      answer; the rest open-ended at production length (≥ 40, ~90 and ≥ 200 prompt tokens).
      **Procedure, per concurrent stream, in order:**
      0. **Tier 0 — paired byte-identity vs the anchor** (sha256 of full text and of token ids). On a
         **row-exact route** (OP-39 policy C) identity is REQUIRED: any mismatch FAILS the gate, because that
         route promises reproducibility. On a full-throughput route an identical stream is CLEARED and a
         divergent one goes to tier 1; divergence alone is expected there (G2-CONC-POLICY) and is not a failure.
      1. **Tier 1 — ground truth, then `degeneracy.v2`.** A divergent gradable stream FAILS if its answer is
         wrong where the anchor's is right. Every divergent stream, and every stream of the long-prompt arm,
         runs `degeneracy.v2` on its REAL token ids (`return_tokens`; the library refuses synthetic ids) and
         FAILS if its severity exceeds the anchor's on the same prompt. Non-OK outputs shared by stream and
         anchor are listed as model behaviour, not failed.
      2. **Tier 2 — judge for residual divergences.** A divergent stream with no ground truth and v2 OK goes
         to the orchestrator-hosted judge, PAIRED (stream vs anchor, same prompt, "is either degraded,
         off-task or corrupted relative to the other"), on a server that is not under test. FAIL if the
         stream is judged worse. With no judge available these rows are eyeballed and listed with full
         texts, and the gate reads INCOMPLETE, never PASS.
      **Report by REASON, never a pass/fail count**: IDENTICAL / DIVERGENT-CLEARED(ground-truth) /
      DIVERGENT-CLEARED(judge) / WRONG / DEGENERATE / SHORT / EMPTY / HTTP-ERROR per arm, because the
      degenerate rounds ran *faster* per slot while producing garbage and a t/s number without an output
      check is inflated; throughput is reported only beside this verdict. **Store** full text, token ids,
      native `stop_type`, the anchor pairing and the classifier ids per stream, written before the verdict.
      **PASS** = zero FAIL in every arm, 100% identity on row-exact routes, and every residual divergence
      adjudicated.
      Prove the binary with `strings` before believing any pass (HYG-1b). Prior evidence:
      `/mnt/raid0/llm/tmp/inf70/agents/mtp-conc/`, `/mnt/raid0/llm/tmp/inf70/agents/batch-envelope/`.
      **Cross-links: PROD-1 (the canonical recipe must carry this gate) and PROD-3 / any champion-artifact
      promotion. Both cross-references are drafted and handed to the coordinator — do not add them here
      while the PROD-1 agent is running.** Absorbs G2-CONC.MP: the gate also runs a simultaneous multi-prefill arm — c in {2, 3, 5} equal-length salted prompts issued at the same instant, temp 0, speculation on and off, each output compared token for token with a solo np-1 run (the vLLM GDN-state defect only fires when >= 2 prompts prefill in one scheduler step).
      · inputs-missing: `agents/batch-envelope/conc.py`
      · section: Concurrency (measured on our CPU, 2026-09-03) — MTP stays a win; a prefill-corruption defect
- [x] **Q38P-1 — MEASURE our Q38FN MTP step: bytes, expert union, tokens/step and streaming GB/s (replaces the derived 9.1-11.6 GB and the 80-100 tok/s estimate).** For the served recipe (UD-IQ4_XS, `-t 48`, MTP d4; plain and MTP arms): (a) static bytes/step from the GGUF tensor table incl. the K+1 GDN state writes (no timing window); (b) distinct experts per layer vs verify rows R=1..6 and drafter rows from the router-id tap on a diagnostic/ID-tap build, plus tokens/step per prompt class on the held-out manifest (count measurement: CPU region lock, never overlaps a timed arm); (c) step ms and per-op-class achieved GB/s against a read-sum re-measured IN THE SAME WINDOW (`bench_readbw`; the C0 446.8 GB/s is an old epoch and is NOT inherited) from the node/PATHROW profiler in an AK CPU window, node-profile as a non-measured sibling build, knob proven compiled in (`strings`), residency proven (C1/C2/C4 apply). Controls: AK prompt manifests and GGUF/binary digests frozen; baseline = champion C12 `457d5fc523ba5cc687a333a588c1dc15db9346f4` (branch `llama.cpp-experimental-up-bundle1-20261115`) recipe, plain arm run in the same window; per-call raw ids and per-step timings retained; held-out manifest; every call counted incl. logits=0 catch-up evals; accept only if the instrument reproduces the 4.16 GB plain table (static, kernel-independent) and the same-window C12 plain-arm tok/s within between-launch noise (the old ~53 tok/s is a pre-C12 figure, kept for reference only) and node timings reconcile to step wall within 2%. Stop: if weight-path streaming is already >= 60% of the re-measured read-sum (was >=268 GB/s on C0), close the streaming lever as no-headroom. stop-on-answer when every unit is done and RESULT.json is complete (verdict CLOSE_NO_HEADROOM or LEVER_OPEN); stop-on-futility on build/proof failure, instrument rejection (profiler bytes vs static table > 5%, node-vs-step reconcile > 2%, N-vs-P greedy mismatch) or read-sum < 100 GB/s; gate-class = futility-only. PUBLISHED 2026-11-17 as row `q38p1-c12-20261117` (q2+q3); it died FUTILITY_BUILD_OR_PROOF_FAIL (offline UI dist was in the build dir, not src/tools/ui/dist, so ui-assets.cmake downloaded), republished as `q38p1-c13-20261117-r2` on C13 `bda43aa17c11b671e0e203e7eb7bf4f1303bc273` (shipped code identical to C12: its only delta, LB4.9 sinks, is under `GGML_IQK_FLASH_ATTENTION`, OFF in this config), both builds in-row, no network. `-r2` then ended FUTILITY_INSTRUMENT_REJECTED; diagnosed offline: moe-trace needs `-b` >= 8, S prompt EOSes at 165 tokens, and the profiler had accumulated the 127-token prefill eval (inflating MUL_MAT_ID bytes and wall: the 14.4% bytes and 8.8% reconcile gaps); republished as `q38p1-c13-20261117-r3` (prime + SKIP=6 + cache_prompt, host gap measured via GGML_CPU_PROF_EVAL_FILE and reconcile amended to node + inter-graph time, MTP streaming union-based). Measured already by r2 (valid regardless of the gates): read-sum 265 GB/s on the half, plain dense path 4.14 GB/eval at 186-207 GB/s, lm_head 0.52 GB at 250 GB/s. Static-table finding: the served UD-IQ4_XS recipe streams 5.84 GB/token (dense 4.15 + routed 1.16 + lm_head 0.52), not the old 4.16 GB table (a different recipe), so the 4.16 GB acceptance is replaced by profiler-bytes vs static-table agreement within 5%. (d) in the same window: a non-profiled build step-wall A/B against the profiled sibling (the profiler-overhead test; absorbs SYNC-21) and a compute- vs memory-bound classification of every node (absorbs WRAP-3), so no imbalance figure is read as recoverable capacity before it exists. (intake-1951#record) — Owner: workspace-ec (2026-10-07). ✓ 2026-11-29 [superseded by Q38P-1-POST1129 under 485-539 GB/s with 3.0% reconciliation]
      *Re-baselined 2026-11-17 (hygiene): the C0 and v10 baselines are replaced by C12 above; the only thing the measurement still needs is one AK CPU window (profiled and non-profiled builds, `buildverify.py symbol` to prove the knob), no other prerequisite.*
  - 2026-11-17 q38p1-c12-20261117: inconclusive, box stays OPEN — the build tried to download the web-UI files and failed; no profile was taken. r2 queued with the UI download turned off. [no-belief: row verdict filed by agent]
  - 2026-11-18 q38p1-c13-20261117-r3: **INCONCLUSIVE**, box stays OPEN — the instrument was rejected because the job's Landlock write fence (out/servers) denied the profiler's eval file at out/prof; the bandwidth and expert-union data were valid. r4 `q38p1-c13-20261117-r4` is queued with the file moved inside the fence and a fail-fast check. [no-belief: row verdict filed by agent]
  - 2026-11-18 `q38p1-c13-20261117-r4`: **INCONCLUSIVE**, box stays OPEN. The eval-file fix worked, but one plain profiled visit missed the pre-registered node-to-eval reconciliation gate: 2.05% versus the 2% limit. Observed weight streaming was 160–163 GB/s (62–63% of the 259.8 GB/s same-window read-sum); those figures do not establish a lever verdict because the instrument was rejected. The filed verdict is `/mnt/raid0/llm/tmp/compute-flags/filing-done/q38p1-c13-20261117-r4.verdict.json` (SHA-256 `1b2bfa9b4101cb732c0c5619c4a4d9b4e36212c39f27b77f75e33d51e17e1c15`); raw results SHA-256 `66bfff3f3a952cf6d6b6628b0c8370df3d4ed5b330fef7d695eee80fdb866985`. The r2–r4 lineage has three failed qualifications and is parked; do not retry it. [belief: cc]
      · section: Research Intake Update — 2026-10-07 (Q38FN on 2x DGX Spark: physics comparison; entries intake-1937#record through intake-1962#record)
- [ ] **Q38P-2 — After Q38P-1 lands, schedule or decline B10's no-code IQ4_XS draft-head requant probe.** Requantise the MTP head to IQ4_XS into `blk.48.nextn.shared_head_head` (521 -> 338 MB; B10 expected +1.4-1.8%). Schedule only if Q38P-1 measures the draft head at >= 5% of step time, otherwise decline and record it; gates if scheduled: greedy identity 100%, alpha change <= 0.01 absolute on the held-out manifest, aggregate >= +1.0% above the window floor over >= 5 interleaved pairs, complete denominator. The reduced-vocabulary slice stays declined (B10 NO-GO). (intake-1956#record) — Owner: workspace-ec (2026-10-07).
      · class: inference
      · section: Research Intake Update — 2026-10-07 (Q38FN on 2x DGX Spark: physics comparison; entries intake-1937#record through intake-1962#record)
- [ ] **INF70-TWOLINE** [non-inference first] Fit decode ms/token = a + b·weight_bytes (model sweep at fixed ctx) and = a' + c·KV_bytes (ctx sweep) on CPU from existing C13 llama-bench/served rows; report intercept a (fixed per-step charge: barriers, sync, threadpool) and slopes vs the measured STREAM ceiling. Source: intake-2669 §2.4–2.6 method (slope matches bytes/bandwidth; intercept = per-step charge). Decision: if a > 15% of token time on the serving models, prioritize barrier/threadpool candidates over byte-reduction candidates in AK seeds; else confirm bytes-first. Reuse existing rows first; new runs only for missing points (≥3 models, ≥3 ctx). Stop-on-answer when the fit residual is ≤5% on all points; stop-on-futility if residual >15% (model not linear, record and close). [no-belief: new box]
      · class: inference
      · section: Research Intake Update — 2026-11-17 (Exstill 2611.18859 + NVIDIA/Gimlet blogs, intake-2669..2673; operator-approved 2026-11-17)
- [ ] **IQ4NL-GEMV-ZMM** [non-inference] Widen ggml_gemv_iq4_nl_8x8_q8_0 from the 256-bit AVX2 LUT path to a 512-bit vpshufb plus vpdpbusd path for the Q38FN IQ4_NL expert-down tensors, if XFER-4b keeps IQ4_NL on the repack path (intake-2718).
      · done when: a patch on an experimental branch from fresh C14 with a bit-exact unit test against the AVX2 GEMV on the expert-down shapes, strings proof of the new symbol, and a filed decode micro A/B
      · gate: XFER-4b
      · seeded as AK hypothesis AK-H-IQ4NLZMM-1 (research seeds/hypotheses/16-kspec-sub3pct-levers-20261120.md) (operator 2026-11-20: <3% → AK loop, not hand-prepped)
- [ ] **CDR-A3B-Q4KV-32K** [inference] Measure 35B-A3B MTP CPU decode at 32k context with q4_0 vs q8_0 KV on one quarter (C21 CPU store), with the attention share of the step from the existing per-op profile (intake-2870). Model 35B-A3B Q8_0 MTP; build C21 98ff8a4 CPU store; region one CPU quarter; estimate ~1.5 h. Stop-on-answer on KEEP or FUTILITY; stop-on-futility when attention is under 10% of the step.
      · done when: tok/s per arm with A/A floor and the attention share filed under this box with verdict KEEP (>= 5% tok/s and the KVQ-ROT-KLD-1 CPU-arm KLD gate passing) or FUTILITY (attention < 10% of the step)
      · gate: KVQ-ROT-KLD-1        · inputs: `handoffs/active/cpu-decode-roofline-program.md`
  - 2026-11-24 (autokernel) row cdr-a3b-q4kv-32k-cpu-20261124 published (quiet quarter, priority_rank 45, C21 CPU store; llama-bench Q8/Q4 KV at -d 32768 plus a -d 0 arm for the attention share, 3 interleaved launches each). [no-belief: row published]
  - 2026-11-24 (autokernel) NOT TICKED (neither KEEP nor FUTILITY), row `cdr-a3b-q4kv-32k-cpu-20261124` filed inconclusive NO_GAIN (`/mnt/raid0/llm/tmp/cdr-a3b-q4kv-32k-cpu-20261124/out/RESULT.json`, C21 98ff8a42a CPU store, 3 launches per arm): q4_0 KV vs q8_0 KV at d32768 mean 13.457 vs 13.572 tok/s = -0.85% (q8 12.01/15.15/13.55, q4 13.72/13.59/13.06, q8 A/A spread 0.2315); d0 25.54 tok/s; step 73.68 ms at 32k vs 39.16 ms at d0, attention share of the 32k step 0.4685 (>= 10%, so not FUTILITY_ATTN_LT_10). Q4 KV gives no CPU decode gain at 32k (needs >= +5%); KLD gate not measured. The 23% q8 launch spread is wide, so the -0.85% is bounded by noise, not a tight negative. [belief: cc]
- [x] **CPU-KDA-EXP-CENSUS** [non-inference] Identify whether either KDA exponential loop executes in Q38FN CPU traces and bound its contribution to decode and prefill. ✅ 2026-12-01 DONE (`CLOSE_KDA_EXP_PORT_FOR_Q38FN`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/CPU-KDA-EXP-CENSUS.json`): `gate->ne[0]=1 != 128`, structural `kda_count=0` in both decode and prefill (`upper_bound=0.0`), PR `#33077` vector `exp` never executes on `Q38FN`.
      · done when: CPU-KDA-EXP-CENSUS.json contains model, graph, cpu_isa, kda_count, self_time, upper_bound. Both decode and prefill have a confirmed upper bound or an identified missing witness.
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md`
  - 2026-12-01 (Checkpoint #17 CLOSED — `CLOSE_KDA_EXP_PORT_FOR_Q38FN`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/CPU-KDA-EXP-CENSUS.json`): Verified all 6 required keys (`model`, `graph`, `cpu_isa`, `kda_count`, `self_time`, `upper_bound`). In `qwen4exp.cpp` (`v10:1022`, `C26:1171-1174`), `gate->ne[0]=1 != S_v=128` (`ssm_a=[48]`) identically in decode and prefill -> structural `kda_count=0`, `upper_bound=0.0` (entire `GDN_SSM` family `<= 5.68%` step / `0.35–1.49%` perf cpu-clock; runtime branch counter & prefill-only per-op `GDN_SSM` self-time documented in `missing_witnesses`). PR `#33077` vector `exp` never executes on `Q38FN`.
- [x] **DRAFTER-CCD-RESIDENCY** [non-inference] Compare resident and streaming layer subsets for a draft head after accounting for per-CCD weight duplication, KV and scratch. Isolate four-row blocking, worker pinning, barriers and THP; include a 27B bandwidth-bound negative control. ✅ 2026-12-01 DONE (`ANALYTICAL_NEGATIVE_FOR_RESIDENT_DRAFT_PARTITIONING`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/DRAFTER-CCD-RESIDENCY.json`): exact byte/L3 bounds prove DFlash2 (`337.54 MiB/layer`) & full-head MTP (`581–641 MiB`) cannot fit `32 MiB/CCD` (`384 MiB` socket) L3 and target verify (`3.3–26.0 GiB`) evicts 100% each round.
      · done when: Size working sets per CCD after KV and scratch. Baselines include current champion, NTA-only and unmodified OS page policy. Record realized page size and NUMA placement plus per-thread work; separate prefill, single-stream and drafts at a later prompt/width. Stop if LLC misses or matched-throughput intervals fail to improve, or if a negative control regresses.
      · gate: none        · inputs: `research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3012.md`
  - 2026-12-01 (Checkpoint #17 CLOSED — `ANALYTICAL_NEGATIVE_FOR_RESIDENT_DRAFT_PARTITIONING`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/DRAFTER-CCD-RESIDENCY.json`): Exact EPYC 9655 byte/L3 sizing (`32 MiB/CCD`, `384 MiB` socket L3 after KV + `~9.5 MiB/CCD` scratch) proves DFlash2 (`337.54 MiB/layer`, `1,950.67 MiB` 5L+fc+sel, `3,238.95 MiB` w/ shared 27B head) and full-head MTP (`Q38FN-MTP 641.03 MiB/step`, `A3B-MTP 581.17 MiB/step`) cannot reside in L3 at any CCD count (`1/3/6/12`), and target verify (`3.3–26.0 GiB`, incl. 27B BW-bound negative control) flushes L3 every round. Retain `C26` (`ce91b69d2`) defaults; route head-size levers to `DRAFT-HEAD-SVD-WIRE`.
- [ ] **C25-CPU-P0-STACK-CONFIRM** [inference] Confirm C25 CPU P0 stack (`#12a`–`#16b` `fccdd1f10` + `P4` `c79afcb77`: `STATIC_CHUNKS`, `DRAFT_FA_SPLIT_KV`, `QSA_IDXK_CACHE`, `RMS_NORM` flatten, `TOPK_EXACT` V2, `FA_SPARSE_TOPK` v2, `KV_ONLY_CATCHUP`) via 3-pair ABBA at 48T/96T (`d1k`/`d26k`/`d64k`) + 16-chunk KLD, then promote KEEP levers to default-ON or `model_registry.yaml`.
      · done when: 3-pair ABBA at 48T and 96T (d1k/d26k/d64k) under preflight_membw.sh >= 420 GB/s, 16-chunk KLD Pinsker PASS, and default-ON / model_registry.yaml wiring verdict are filed
      · gate: none        · inputs: `scripts/session/preflight_membw.sh` `handoffs/active/cpu-decode-roofline-program.md` `progress/2026-11/2026-11-30-c25-overnight.md`
      · model: Q38FN UD-IQ4_XS + MTP · build: C25 `bins/step16b_cpu_p0_final/bin` (`fccdd1f10`) vs C24 `a9c9562ed` · metric: d1k/d26k/d64k decode & pp tok/s (higher is better), 16-chunk KLD (lower is better) · rule: default-ON if d26k/d64k >= 1.10x, d1k >= 0.995x, KLD Pinsker PASS · region: CPU 48T half and 96T whole-host · est: 45 min
      · stop rule: stop-on-answer at 3 ABBA pairs (48T+96T) >= 1.10x d26k/d64k, d1k >= 0.995x, 16-chunk KLD PASS; stop-on-futility if preflight < 420 GB/s, KLD fails, or 96T d26k < 1.03x pair 1; gate-class = futility-only
  - 2026-11-30 (Ckpt #4, `1a2a679a1` `WIN_10`, `cpu_wave_final_v2_48t.json`, `cpu_wave_final_v2_96t.json`, `step24_cpu_p1_final_win10_kld2c.log`): Unified P0+P1 2p B-A-B-A 48T `d1k +7.45%` / `d26k +29.41%`, 96T `d1k +9.11%` (`50.13` peak) / `d26k +21.48%`; 2c KLD parity `0.52σ` null (`2026-11-30-c25-overnight.md` §14–§15). Open: 3rd pair, `d64k`, 16c KLD, default-ON/`model_registry.yaml`.
  - 2026-11-30 (Ckpt #5, unified `#25` `e2248eb21`, `f7171531a`, `5cdf65bf`): Re-verified `test-fa-sparse-topk` 12/12 & `test-cpu-hc-fuse` 9/9 PASS at `e2248eb21`, persisted `/mnt/raid0/llm/kernels/builds/cpu-20261130-e2248eb21-c25/` (`SHA256SUMS` + linkage PASS), and wired opt-in `EPYC_KERNEL_PROFILE=c25_overnight_20261130` (`80/80` pytest PASS; default `v10` unchanged). Open: 3rd ABBA pair, `d64k`, 16c KLD, and default-ON verdict.
  - 2026-12-01 (Checkpoint #17 partial — `C26` `ce91b69d2` vs frozen `v10` `ffc1bac82` 24T Node 1 gate; `epyc-inference-research` `b8d89a718`, `repos/epyc-inference-research/data/c26-campaign-20261130/c26_vs_v10_cpu_24t_gate_node1.json`): 16-chunk `A3B-Q8_0` (`4,080` tok) `KLD_all = 0.004911 ± 0.000496` (`KLD_H80 = 0.008491`), `same_top1 = 96.91%` (`H80 91.91%`), PPL `7.3295` vs `7.3239`, **`+24.6%`** faster perplexity (`41.62 s` vs `51.85 s`). Companion 24T Node 1 (`membind1`) 3-rep `llama-bench` ABBA: `27B_Q4_K_M` tg128 `+28.8%` (`3.83 vs 2.97`), while `A3B_Q8_0` (`0.863x`, rep 3 `12.38` dip) & `27B_IQ4_XS` (`0.799x`) flag quiet-host `48T`/`96T` follow-up. Box stays `[ ]` OPEN pending `48T`/`96T` `Q38FN` 3rd ABBA pair, `d64k`, `Q38FN` 16c KLD, and default-ON verdict.

## Track: cpu-prefill-compute-large-models

### Backlog
- [ ] **Q8PK-GEMM-AB** [inference] Microbench PR #32613's AVX-512 Q8_0 8x8 GEMM with a persistent interleaved layout against C14's per-call iqk Q8_0_R8 route at the Q38FN and frontdoor dense-Q8_0 and expert shapes (intake-2718).
      · done when: a per-shape table (ns/tile, Gops, paired with an A/A floor) over N 32/64/256/512/2048 and shapes [2560x10240], [2560x12288], [10240x2560], [2560x640] is filed with the verdict 'PR kernel faster than R8 by >= 10% on >= 3 of 5 shapes: YES/NO'
      · gate: none        · inputs: `/mnt/raid0/llm/tmp/dive-kspec-20261120/src/pr32613.diff`
      · code: PR kernels from `/mnt/raid0/llm/tmp/dive-kspec-20261120/src/pr32613.diff` (arch/x86/repack.cpp GEMM AVX512 body under __AVX512BW__ && __AVX512DQ__, block_q8_0x8 layout, ggml_quantize_mat_q8_0_4x8); comparator @ C14 eee3da838 (/mnt/raid0/llm/worktrees/llama-c14-pin-20261119): Option R route `ggml/src/ggml-cpu/iqk/iqk_dispatch.cpp` L87-118, L361 (Q8_0 -> Q8_0_R8, Q8_2_X4_H activations, threshold GGML_IQK_Q8_0_PREFILL_MIN_ROWS); harness lives in a scratch dir on the experimental branch, never in production trees
      · expected gain: frontdoor (all-Q8_0 Qwen3.6-35B-A3B) prefill up to ~6% if the PR GEMM beats iqk R8 by 10% (inferred, matmul ~60% of prefill); Q38FN ~0.8%; embedding pools similar fraction to frontdoor; confidence low-medium
      · model: none (synthetic weights at real shapes) · build: experimental standalone harness from fresh C14 plus the PR's two kernels; content proof via strings for the 8x8 symbols · harness: standalone MUL_MAT microbench, 6 interleaved rounds, 1 thread then 24 threads
      · metric(dir): ns per tile lower, Gops higher · rule: verdict only if the effect exceeds 2x the same-window A/A band · region: CPU quarter q0-q2 (never threads 88-95) · est: ~25 min (5 shapes x 5 N x 6 rounds x ~5 s) + 25%
      · stop rule: question = does a persistent-layout AVX-512 8x8 Q8_0 GEMM beat per-call-repack iqk R8 on Zen 5? expected 0 to +10% vs a 2-3% A/A band; checkpoints after rounds 3 and 6; stop-on-answer at >= 10% beyond 2x A/A on 3 of 5 shapes or all within the band after round 6; stop-on-futility if slower on 4 of the first 5 shapes after round 3

## Track: moe-routing-tap-and-locality-measurement

### Backlog
- [ ] **RT-6 — Offline expert-placement replay on RT-1 traces, DS41 + frontdoor (intake-2116#record, intake-2134#record, intake-2138#record, intake-2141#record, intake-2142#record).** Numpy, no inference (capture is RT-1). Bins = 4 NUMA nodes and 12 CCDs; T in {1, 3} decode plus one prefill-chunk row. Arms: DeepInfer windowed per-step-peak policy (policy.py port), EPLB-global (eplb.py @ d52c72d), a zero-lag exact-load oracle (UltraEP planner logic), MoonEP rank-level greedy, and the LPLB fractional LP floor as a bound only; score every arm by per-step max/mean with the null model beside it and replication priced in copied bytes. Rule: if even the oracle/LP bound fails 1.65 / (best max/mean) >= 1.10 on >= 2 workloads, close as a negative recorded in large-moe-expert-parallelism.md.
      · section: Research intake 2026-10-20 — DeepInfer (research intake entries 2116–2142, see research/intake_index.yaml)
- [ ] **RT-7 — Residency hit-rate curve h(k) and stationarity for DS41 hot experts on the MI210 (intake-2116#record, intake-2139#record).** Offline from RT-1 traces: for k in {39, 53, 63} experts/layer with greedy cross-layer allocation, the share of top-6 selections covered by a static ranking learned on domain A and scored on domain B, plus top-set overlap between consecutive 1k-step windows. Rule: open the HIP MXFP4 expert-cache work (CAFE-7) only if h(53) >= 0.30 on >= 2 workloads and the HIP resident MXFP4 MoE kernel check passes; h < 0.23 closes it. Per-step dynamic prefetch is excluded (fetch costs ~5.7 CPU reads).
      · class: non-inference
      · section: Research intake 2026-10-20 — DeepInfer (research intake entries 2116–2142, see research/intake_index.yaml)
- [ ] **RT-10 — DS41 tap hook and DS41 trace, then RT-6/RT-7 on DS41.** The Q38FN tap records `ffn_moe_topk`; in `src/models/deepseek4.cpp` the first `dsv4_hash_layer_count` layers take `selected_experts = ggml_get_rows(ffn_gate_tid2eid, tokens)` (~line 1332) with no such callback, and the 128-expert DSpark/MTP layers need a decision (RT-2.1 spec). Build task on the experimental branch (not a decline reason), then a DS41 MXFP4 trace via the same job (draft row `inf72-rt1-ds41`, BACKLOG blocker=build in `NEXT_ROWS.md`), then `placement_replay.py` / `residency_curve.py` with `--ref-experts` as shipped. RT-6 and RT-7 stay open until this lands.
      · class: non-inference
      · section: Research intake 2026-10-20 — DeepInfer (research intake entries 2116–2142, see research/intake_index.yaml)
- [x] **MOE-STATIC-POOL-REPLAY** [non-inference] Replay existing per-layer expert routes against a capacity-bounded static GPU pool and price NUMA-local cold routes and deduplicated long-prefill uploads. ✅ 2026-12-01 DONE (`RECONCILED_AND_PRICED`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/MOE-STATIC-POOL-REPLAY.json`): `38.14M` Q38FN + `31.82M` Q36 rows reconciled; `52.36 GB` utility-greedy MI210 pool hits `97.81%` (`6.95×` less decode cold traffic vs `-ncmoe 6`), `99.93%` at tight `58.75 GB` solo fit, `9.40×` long-prefill upload dedup.
      · done when: MOE-STATIC-POOL-REPLAY.json contains reservations_bytes, pool_bytes, unique_upload_bytes, cold_rows, join_bound_ms. The pool fits after reservations and all route rows reconcile to resident, cold or unresolved.
      · gate: none        · inputs: `handoffs/active/cpu-decode-roofline-program.md`
  - 2026-12-01 (Checkpoint #17 CLOSED — `RECONCILED_AND_PRICED`; `epyc-inference-research` `44d74ff91`, `repos/epyc-inference-research/data/c26-campaign-20261130/MOE-STATIC-POOL-REPLAY.json`): Verified all 5 required keys (`reservations_bytes`, `pool_bytes`, `unique_upload_bytes`, `cold_rows`, `join_bound_ms`). Exact corpus reconciliation across `38,141,904` Q38FN rows (`3,659,161` resident + `469,559` cold + `34,013,184` pruned archived unresolved, `0` invalid IDs) + `31,819,400` Q36 A3B rows (`4,294,280` resident + `0` cold + `27,525,120` pruned archived unresolved). Pool fits after `16.34 GB` reservations (`52.36 GB` allocated on 64 GiB MI210, `99.997%`); at `-ncmoe 6`-equivalent `52.36 GB`, cross-layer utility-greedy placement hits `97.81%` selection hit rate (`22.93` vs `159.49 MB/tok`, `6.95×` less decode cold traffic vs `-ncmoe 6`), rising to `99.93%` (`0.76 MB/tok`) at tight `58.75 GB` solo maxfit, with `9.40×` long-prefill upload dedup (`162.02 GB` vs `1,523.09 GB` undedup, `3.87×` less than `-ncmoe 6`); E22 NUMA-local CPU cold GEMV is `8.2×–17.4×` faster per byte than PCIe Gen4 H2D upload (`0.101 ms` 48T vs `0.794 ms` PCIe at `52.36 GB`).
- [ ] **MOE-PHYSICAL-BANK-REPLAY** [non-inference] Extend the existing static-pool replay with physical tensor identity, capacity-matched LRU and measured NUMA-local CPU-miss versus PCIe upload costs. Compare static pool, LRU, CPU-share and unpatched cache under identical route order.
      · done when: Bind each expert tensor to a physical bank, backend and epoch. Reserve model, KV and scratch before pricing the pool; hold back later routes. Output every hit/miss, unique bytes, PCIe overlap, CPU affinity, and uncovered bank. Stop if experts fit, identities are all distinct for dedup, or cold-route/transfer costs erase the margin; report these cases separately.
      · gate: none        · inputs: `research/deep-dives/intake-nov27-kernel-systems/stage3-plan.md` `research/deep-dives/intake-nov27-kernel-systems/intake-3011.md`
