# AMD-UP-6: hybrid / speculation reconciliation and cross-generation experiment plan

**Date:** 2026-12-08 · **Row:** AMD-UP-6 (INF-88 §7) · **Class:** read-only reconciliation. No inference or benchmark was run for this report, and it authorizes no serving, registry, kernel or public change.

**Sources:** `handoffs/active/{amd-upstream-contribution, speculative-decoding (INF-50), cpu-decode-roofline-program (INF-70), kv-cache-program (RTG-58), colab-training-program (INF-89), numa-placement-and-contention (INF-45), deepseek-v41-flash-evaluation}.md`. The last is outside the requested list; the hybrid rows live there.

**Receipts:** paths are under `/mnt/raid0/llm/epyc-inference-research/`. **EIR** is the research commit and **K** the llama.cpp build. Cited paths were checked in EIR `origin/main@4e4643196`. K SHAs are as recorded and were not resolved against the llama.cpp tree.

## 0. Reading rules

- Everything here is an observation on its stated shape. None of it is a public decision claim: GPU receipts carry no protocol id (`article-claim-ledger.md`).
- CPU bandwidth era is `E22` (post 2026-11-29). Do not compare against earlier CPU or NUMA numbers.
- Rates from different builds, thread counts, prompts or drafters are not ratios of one another.
- Hardware tags: **CPU** = EPYC 9655; **GPU** = one MI210 (gfx90a) with the model resident; **HYB** = MI210 plus EPYC cooperating.

## 1. Demonstrated results ledger

C = `data/c26-campaign-20261130/`; D8 = `data/dec8-intake/`.

### 1.1 Hybrid placement

| # | HW, model, shape | Result | Receipt · EIR · K | Caveats |
|---|---|---|---|---|
| P1 | HYB, Q38FN UD-IQ4_XS + MTP n4, 16T node 0 | median decode t/s: `-ncmoe 6` mmap **55.73**; `-ncmoe 6 --no-mmap` 23.71; `-ncmoe 10 --no-mmap` 13.43; same plus 6 GiB moe-cache, cpu-share 0 **76.68**; cpu-share 0.5 10.31 | C`C24-MOE-CACHE-CPUSHARE-Q38FN-HYBRID-MI210.json` · `fd680ed5b` · `dc7f6eb49` | The handoff's "5.71x" is against the 13.43 arm. Against the fastest static arm in the same receipt it is 1.38x, and that arm differs in mmap and split. Output hashes are not shared across arms |
| P2 | HYB, Q38FN, 48T; DS41F, 48T (moe-cache) | Q38FN static `-ncmoe 6` d1k/d24k 44.85/28.43 vs 32 GiB cache 28.48/28.54. DS41F d1k static 12.78 vs 36 GiB cache 9.32 | INF handoff `deepseek-v41-flash-evaluation.md` Checkpoint #10; scratch `c26-campaign-20261130/` · K `b04c41f30` | Scratch-only evidence. Opposite sign to P1, so cache vs static is **unresolved** |
| P3 | HYB, Q38FN, 48T + `-ncmoe 6` + DFlash2 | 62.68 t/s d1k; 59.16 t/s d24k | INF-70 roofline table and INF-50 Checkpoint #12 (scratch JSON) · K `309a10f39`; table cites `dd7a383ab` | The two build citations differ. Scratch-only |
| P4 | HYB, Q38FN (receipt records no drafter or thread count) | 65.58 / 56.37 / 53.08 t/s at d1k/d16k/d32k, acceptance 0.64–0.69, 62.4 GiB | C`Q38FN-HYBRID-C27R4-MI210.json` · `c46da969a`,`70f5239ac` · `e46ef8f8a` | 160 output tokens per depth; no paired control in the file |
| P5 | HYB, Q38FN + moe-cache, np 2/4 | d1k aggregate 46.78 (np2), 55.01 (np4); sum-of-slots 78.25 / 109.34 | C`Q38FN-HYBRID-MI210-CONCURRENT-NP2-NP4.json` · `7a49e6c13` · `dc7f6eb49` | Quote aggregate, not sum-of-slots |
| P6 | HYB, cpu-share cost, Q38FN `-ncmoe 10`, 6 GiB cache | share 0.0 → 0.5: 61.60 → 46.26 t/s; HIP sync 360.97 → 583.58 µs per offload layer. CPU idle-gap effect < 1.05x | D8`C24-CPUSHARE-IDLE-GAP-AND-SYNC-PROBE-1-MI210-db4588bf2.json` · `45c99733b`; `data/w36-q4k-fix-20261208/C24-CPUSHARE-IDLE-GAP-S2-ZEN5.json` · `db9bdb583` · `db4588bf2` | Profiled run. The penalty here (-25%) is far smaller than in P1 (-87%) |

### 1.2 Offline residency analysis (trace replay or model, **not** execution)

| # | Result | Receipt · EIR | Caveats |
|---|---|---|---|
| R1 | RT-7 cross-domain h(53): DS41F **0.4217**, 35B-A3B 0.3257, Q38FN 0.3181. Gate ≥ 0.30 passed 3/3. DS41F h(39)/h(63) = 0.362/0.450 | C`RT7-RESIDENCY-CURVE-{DS41F,35B,Q38FN}.json` · `815748d4b`,`1477df210` | Hit rate is not speedup |
| R2 | Q38FN, 52.36 GB utility-greedy pool: held-out hit 87.50% → 97.81% vs `-ncmoe 6`; cold decode bytes 22.93 vs 159.49 MB/token. CPU cold streaming 8.2–17.4x faster per byte than PCIe upload (28.9 GB/s) | C`MOE-STATIC-POOL-REPLAY.json` · `44d74ff91` | Join time is a lower bound. Cold rows span more layers (6.60 vs 6.00). Part of the raw trace set is pruned |
| R3 | DS41 scorer: static hot set ranks above whole-layer and on-demand PCIe at 4–24 GiB; 21-use transfer break-even | C`DS41-VERIFY-3-HYBRID-STATIC-SCORER.json` · `29d6831f7` | **Synthetic calibrated traces**; the receipt says no raw DS41 traces were on disk |
| R4 | DS41 census/oracle: trained routing predictor is **NO-GO** (+2.17% at α 0.75, ≤ 4.10% over α 0.3–1.0, gate 5%) | `data/ds41-verify-20261204/DS41-VERIFY-ORACLE.json` · `10ea5a4c3` | DDR5 inputs are configured, not measured |
| R5 | CAFE-7 direct-packed MXFP4: correctness only (MUL_MAT 1699/1699 with witness; verdict `KEEP_V12`) | C`V12-CAFE7-MXFP4-MI210.json` · `c755d3fc7` · `6f5f52c3e` | **No speed measurement**; the 501.6 GB model does not fit the card |

### 1.3 Speculation

| # | HW, shape | Result | Receipt · EIR · K | Caveats |
|---|---|---|---|---|
| S1 | HYB DS41F MXFP4 + DSpark, `-ncmoe 37`, 16T, 5 reps | 12-04: d1k no-spec 11.28, d4 11.90 (+5.6%); d32k no-spec 11.85, d0 12.49, d4 11.25 | C`DS41-VERIFY-0-LIVE-COST-CALIB-1-MI210-HYBRID.json` · `c14b4beef` · `429aab7b1` | `INCONCLUSIVE_CV_GATE` (3/12 arms) |
| S2 | Same, repeat on 12-08 | no-spec **5.96** (d1k) and **6.70** (d32k); d32k d2 11.59 (1.73x) | `data/ds41-verify-20261204/DS41-VERIFY-0-LIVE-COST-CALIB-1-MI210-HYBRID-20261208-db4588bf2.json` · `4bd8c2287` · `db4588bf2` | **Not yet reflected in the handoff.** No-spec is about half of S1, unexplained. d0 d1k CV 30%. `INCONCLUSIVE`; do not use the 1.73x |
| S3 | HYB DS41F single-sync DSpark | 4.385 → 10.819 t/s (2.47x); with SpecFit 11.873 | C`DF2-SINGLE-SYNC-RING-1-MI210.json` · `8c416e6e6` · `66c620f8e` | Against a legacy multi-sync path, not upstream |
| S4 | CPU DS41F + DSpark, 48T | **Futile**: all 10 arms below no-spec (best 0.961x on 12-08) | `data/ds41-verify-20261204/p6_cpu_calib_receipt_20261208_dspark_iso23.json` · `f95a8aa5b` · `4db1a4c14` | One d32k arm has an outlier rep |
| S5 | CPU Q38FN, 24T node 1, d1k | plain 13.73; MTP 19.23 (acc 0.81); DFlash2 21.12 (acc 0.68) | C`POST1129-CPU-SPECDEC-RECAL-Q38FN-24T-NODE1.json` · `70f5239ac` | CPU only |
| S6 | CPU 35B-A3B Q8_0, 24T, d32k | MTP d2 13.90 vs plain 20.22 (-31%) at 78% acceptance | C`POST1129-CPU-SPECDEC-RECAL-A3B-24T-D32K-NODE1.json` · `fd680ed5b` | Acceptance alone does not predict gain |
| S7 | GPU np crossover | 27B + DFlash2 k7: on/off 2.49x, 1.31x, 0.833x, 0.684x at np 1/4/6/8. Qwen4 + MTP k2 (Wave 32): on at np ≤ 2, off at np ≥ 4 | `data/gpu-mi210/s1_box6_spec_np_onoff_curve_complete_20261206.json` · `cb499e50e` · `7c367be77` | Build-dependent: on `97163a1a5` Qwen4 lost at 2k |
| S8 | GPU 27B + DFlash2 width, d2048 | plain 37.74; w4 78.41; w6 **85.88**; w8 85.84 | D8`SPEC-WIDTH-468-MI210-db4588bf2.json` · `560ce0bb5` · `db4588bf2` | 3 pairs, one depth |
| S9 | GPU sampled-speculation correctness (27B + DFlash2, np4) | KS tests pass in 3/3 cells | C`SPEC-PIT-1-MI210.json` · `927efdbce` · v11 `32a68f07a` | T=4 cell lost 24/34 trajectories to parser errors |
| S10 | GPU Qwen4-35B-A3B + DFlash2 layer tap | `attn_mix` vs `mean`: acceptance 18.78 → 30.56%, 106.89 → 146.32 t/s | D8`QWEN4-DFLASH-TAP-SOURCE-1-MI210-27094716a.json` · `f2dbb26aa` · `27094716a` | The file's plain champion arm reads 142.17 t/s, so no large gain over no-spec is shown |
| S11 | GPU Qwen4 MTP, 1207 vs prior head | k3: +7.3% (np1), +12.6% (np4), +5.6% (np8); k2 np1 -8.3% | D8`QWEN4-MTP-1207-BENCH-1-MI210-db4588bf2.json` · `8ee746c39` · `db4588bf2` | CPU 48T leg open |

**Not demonstrated anywhere:** MI300X, MI350X, MI350P or two-card results; unmodified-upstream MI210 baseline; static hot-expert HBM residency running end to end; any hybrid energy or quality-equivalence claim.

## 2. Open hypotheses register (all **HYPOTHESIS / UNMEASURED**)

| ID | Hypothesis | What would falsify it |
|---|---|---|
| HY-1 | Static hot-expert residency with exact CPU cold execution beats the best `-ncmoe` split at equal HBM | No end-to-end wall gain in E1 |
| HY-2 | Dynamic moe-cache beats well-configured static split (P1 and P2 disagree) | E0 |
| HY-3 | Reducing host-device sync recovers most of the cpu-share loss | Sync cut with no t/s recovery |
| HY-4 | Context-conditioned depth (d vs context) beats best fixed depth on HYB DS41F | E2 |
| HY-5 | Confidence-aware width (CAFE-3) beats best static width by ≥ 1% | CAFE-3 P9 (open) |
| HY-6 | MI350P 144 GB moves the residency optimum: Q38FN (87.24 GiB) may fit resident, removing the CPU path | Device test. KV, drafter and scratch must be budgeted |
| HY-7 | PCIe 5.0 narrows but does not remove the transfer penalty: even a doubled 28.9 GB/s stays well below the CPU DDR5 rates in R2 | Measured MI350P host-device bandwidth |
| HY-8 | gfx90a kernels (CAFE-7, single-sync, width plateau) carry to gfx942/gfx950. The w4→w6 crossover is MI210-specific until shown otherwise | Build or parity failure; different crossover |
| HY-9 | Qwen4-35B-A3B draft/target pairing: which of 1207 MTP, DFlash2 `attn_mix`, or no-spec wins per np and context | E3 |
| HY-10 | Colab BLOCK16 / selector-fit drafters help locally (INF-89; 0 G4-h burned) | Local acceptance, KLD and ABBA gates |
| HY-11 | CDNA4 low-precision formats change the draft/verify cost curve | Needs matched semantics; not comparable to GGUF by assumption |

## 3. Retired, negative and do-not-reopen

Reopen only with a new measured premise, recorded on the owning row.

| Path | Why closed |
|---|---|
| Per-step dynamic expert prefetch / on-demand PCIe decode transfer | RT-7 and DS41-VERIFY-3: fetch costs far exceed a CPU read. P1 tests a cache, not a licence to reopen per-step prefetch |
| Trained routing predictors | R4 NO-GO; stays a dormant monitor |
| Lossy or routing-altering shortcuts (steered routing, surrogates, expert dropping, INT2 fallback) | Declined (DS41-VERIFY K1): break exact target semantics |
| CPU-only DS41F DSpark | S4 `STOP_ON_FUTILITY` |
| `--spec-conf-budget` (cross-request verify budget) | `SPEC-CONF-2` FUTILITY (0.968–0.982x); default off, despite a good offline predictor |
| ngram copy + DFlash2 | `SPEC-COPY-PROBE-1` -3.61% |
| HIP graph bucket pool / H2D coalescing for verify | `DF2-HIPGRAPH-VERIFY-1` `CLOSE_FUTILITY`; regressions and output drift |
| AsymSpec context-asymmetric draft; `DRAFT_WINDOW=4096` | Futility at pilot; acceptance 0.943 → 0.781 |
| PARD drafters; FreeLong proximity prototype | NO-GO |
| Resident drafter partitioning in CPU L3 | Analytically impossible (`DRAFTER-CCD-RESIDENCY`) |
| Contiguous top-65536 draft vocabulary as "no acceptance loss" | Reconciled: it was a real -3.67 pp loss |
| FlashHead cluster fit | Parked: +1.05 pp over SVD, multilingual regression |
| Looped-Qwen3.8 | Gate K0 failed; deferred/parked |
| `feature/tree-draft-v6` fold | On the NO-FOLD list |
| Continuous autonomous MI210 AutoKernel search | Retired by operator 2026-12-03; `op-ak-hold` stands |
| Full training spend on Qwen3.8-27B drafters/compressors | Operator no-throwaway ruling (INF-89) |
| Qwen4 own-harness RL | Blocked (INF-89) |
| Two-MI210 hybrid work | Dormant until a second card is installed and attested |
| Pre-E22 CPU/NUMA rules and numbers | Superseded; `POST1129-NUMA-TOPOLOGY` (INF-45) is open |

## 4. Bounded cross-generation experiment plan

These are proposals folded into existing rows; no new queue. GPU hours are **planning caps, not estimates from timed pilots**.

**Common rules:** one build per comparison (record SHA); same weights, quant, prompts, seed, ctx, np, threads, affinity and mmap mode in both arms; interleaved ABBA, one independent launch pair per unit; memory preflight and exclusive region locks, with no concurrent host load; report decode, prefill, TTFT, p95 inter-token, aggregate wall t/s, acceptance, peak VRAM and output hashes. Looks at N/2. Stop on answer when the 95% CI clears the threshold. Stop on futility when the mean ratio is < 1.0 at 3 or more pairs, on residency or witness failure, or after two harness crashes. Maximum 8 pairs; ≥ 5 pairs for any claim of about 5%, ≥ 10 for ≤ 2%. Scratch servers only. **Zero production, registry or default changes.**

**Critical path:** E0 → E1 → E4. E2 and E3 are independent. E4 and E5 wait on access.

| ID | Question (track, owner row) | Arms and paired control | Pre-declared metric and keep rule | Extra kill rule | Cap |
|---|---|---|---|---|---|
| **E0** | H1: which simple baseline is strongest? (`C24-MOE-CACHE` KEEP/DROP) | Q38FN: best static `-ncmoe` (mmap and no-mmap both screened) vs 6 GiB cache share 0, at 16T and 48T. A/A on static | Wall decode ratio and prefill ratio. Cache is kept as comparator only if lower CI > 1.05 and prefill ≥ 0.98x, with free-route KLD within A/A | A/A spread > 4%: fix the instrument first | 4 MI210-h |
| **E1** | H1: does static hot residency pay? (`CAFE-7`) | CPU-only; E0 winner; static hot set at equal HBM bytes, ranking learned on held-out domains. GPU-only only if the model fits. Adaptive policy is **not** in scope | End-to-end ratio vs E0 winner ≥ 1.10; KLD within A/A; report cold bytes/token, join count, sync µs/layer, copy µs | First check kernel speed and fit offline plus one pilot. Predicted gain < 1.05x: stop before integration | 8 MI210-h |
| **E2** | H2: depth policy on HYB DS41F (`DS41-VERIFY-0-LIVE-COST-CALIB-1`) | Step 1: A/A reproduce S1 vs S2 no-spec gap on one build. Step 2: true no-spec, d0, best fixed d, context switch at d1k and d32k | All arms CV ≤ 4%; policy beats best fixed by ≥ 3%; temp-0 identity or accounted near-ties | Gap not explained after step 1: stop and file the instrument defect. No further depth sweeps | 4 MI210-h |
| **E3** | H2: Qwen4 pairing (`QWEN4-MTP-1207-BENCH-1`, INF-50) | One frozen prompt set: no-spec, 1207 MTP k2/k3, DFlash2 `attn_mix`; np 1 and 4; np 8 only if the sign changes | Aggregate on/off ratio outside 1.00 ± 2x ABBA spread; T>0 distribution check for any winner | Within spread at np 1 and 4: close. Do not start Colab training on this arm | 4 MI210-h |
| **E4** | H3: portability, equal working set | MI210 vs CDNA4 with the same model, split and kernels first; then each device's best feasible config, reported separately as capacity-enabled | Parity gate first; then wall ratio, measured per-device bandwidth ceiling and host-device bandwidth | No parity: report the failure class and stop. No speed claim from MI350X for MI350P | Pilot 8 device-h; expand only on signal |
| **E5** | H3: MI350P PCIe hypotheses HY-6/7 | Resident vs HYB on one EPYC host with CPU-only reference; one and multi request | Latency, throughput and CPU contention; publish losses as well as wins | Resident wins by CI at all tested np: stop hybrid work for that model | 8 device-h, access required |

### Upstream boundary (H3)

- **llama.cpp:** the default home, one feature per PR, only after E1 or E2 shows gain over the strongest simple baseline. Single-sync speculation and CAFE-7 are candidates **to check** for upstream equivalence and fork dependencies, not selected PRs. They do not displace the operator-selected first PR (Q8_0 `SET_ROWS`).
- **vLLM:** only if scheduler and sampling semantics map. **AITER:** only for a reusable operator, issue first. **ROCm runtime:** only with a minimal reproduction of the sync or copy cost outside llama.cpp (P6 alone is not one).
- **No public claim** from §1 until it has a durable receipt, protocol id and independent review. P2 and P3 are scratch-only and unusable as they stand.

### Needs the operator

Hardware requests (E4/E5), any external contact or publication, and any serving change. E0–E3 still need normal GPU-slot allocation by their owning sessions.
