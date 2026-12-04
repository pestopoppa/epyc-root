# 2026-12-04 — Session S2 (`antigravity-cpu-v12`) Overnight Wrap-Up (honest audit)

Scope: everything S2 produced overnight 2026-12-03 → 2026-12-04 on Nodes 2+3 (`48-95`, 48T). Sources
inspected read-only: `epyc-inference-research` `origin/main` (`d05868af3` at audit time,
`data/ds41-verify-20261204/`, 116 files), `epyc-llama` refs under `/mnt/raid0/llm/llama.cpp` and the
330 `/mnt/raid0/llm/llama-worktrees/cpu-v12-*` worktrees, and the handoffs. `/tmp/handoff_closure_audit.json`
did **not** exist at audit time.

**Bottom line:** the overnight produced **one real live-48T DS41F decode win** (IQK MXFP4 + private quant,
`tg128` 13.78 tok/s in Chain #9; needs a same-binary baseline check, see §1), a set of **useful negative guards**,
the **P6 CPU-only calibration arm**, and **one real correctness bug** (W85-01). Everything else (SUPER-230, 320
commits) is gated for correctness only: it has **no live 48T end-to-end speedup receipt yet**. Production
is untouched: `/mnt/raid0/llm/kernels/production/cpu → builds/cpu-20261203-32a68f07a-v11/bin` (v11).

---

## 1. Verified live 48T end-to-end results and negative guards

All rows below are real `llama-bench` / `llama-server` runs at `-t 48`, cores `48-95`. Receipts are in
`epyc-inference-research` `origin/main:data/ds41-verify-20261204/`.

### 1a. Live 48T end-to-end (model-level tok/s)

| Chain / receipt | Model | Arm | Result | Verdict |
|---|---|---|---|---|
| #1 `mxfp4_iqk_numa_ab_receipt.json` | DS41F 1017 MXFP4 | A `IQK_MXFP4=0`, interleave 1,2,3 | tg median **12.50** | baseline |
| | | B `IQK_MXFP4=1`, interleave 1,2,3 | tg **12.52** (+0.17% vs A) | neutral |
| | | C `IQK_MXFP4=1`, interleave 2,3 | tg **11.23** (−10.3%) | **guard: keep 3-node interleave** |
| | | D C + `PRIV_MAX_ELEMS=32768` | tg **11.27** (−10.0%) | neutral vs C |
| composite `composite_v12_ds41f_local23_ab_receipt.json` (composite build, interleave 2,3, r=2) | DS41F | baseline | pp 95.0 / tg **11.72** | baseline |
| | | `iqk_mxfp4` | pp −1.6% / tg −1.5% | REGRESS |
| | | `priv_quant` | pp −2.2% / tg −0.0% | REGRESS (pp) |
| | | `nta_prefetch` | pp −0.1% / tg −1.0% | NEUTRAL → **guard: no NTA prefetch** |
| #3 `composite_v12_qwen17b_ab_receipt.json` (r=3) | Qwen3-1.7B Q8_0 | baseline | pp 1951 / tg **95.7** | baseline |
| | | `iqk_mxfp4` | pp −4.5% / tg +5.5% | REGRESS (pp) |
| | | `d6_small_gemv` | tg **−26.9%** (70.0) | **guard: D6 small-GEMV patch as built is a regression** |
| | | `opt2_hina_moe` / `nta_prefetch` | tg +5.0% / +5.4%, pp −5% | INCONCLUSIVE (pp outliers 1490/1482) |
| | | `opt4_sibling`, `priv_quant` | pp −3.7% / −3.0% | REGRESS |
| #9 `opt15_opt16_48t_chain9_receipt.json` (opt16 build, interleave 2,3, r=2) | DS41F | arm0 `IQK=1 IQK_MXFP4=1 IQK_MXFP4_PRIV_QUANT=1` | pp512 199.9 / pp2048 167.7 / **tg128 13.78** | best DS41F tg seen overnight |
| | | arm1 + `ENGRAM_AVX512=1 FWHT_AVX512=1` | tg128 **12.92 (−6.3%)**, pp2048 −2.5% | **guard: Engram/FWHT AVX-512 OFF** |
| | Qwen3.8-27B Q8_0 | arm0 `GDN_CONV_L2_FUSE=1` | pp512 123.6 / tg64 4.10 | baseline |
| | | arm1 + `GDN_CONV_T4=1` | pp512 **+3.06%**, tg64 +0.41%, pp2048 −0.7% | small prefill win, within noise for decode |

**Caveats:**
- The earlier progress note called Chain #9's 13.78 tok/s "+17.6% vs stock 11.72". **That comparison
  spans two different binaries and runs** (composite build vs opt16 build). Chain #9 has **no stock-arm
  baseline in the same run**, and the receipt states `"parity": "throughput comparison only; output
  correctness not checked"`. Treat it as a strong lead, not a proven +17.6%. The same-binary
  `IQK_MXFP4` toggle in Chain #1 and the composite run was **neutral to −1.5%**.
- Chain #1 numbers (12.5) and composite numbers (11.7) differ by ~7% at the same nominal stock config. That
  gap is run-to-run and build-to-build drift, so cross-receipt deltas under ~5% are not meaningful.

### 1b. Live P6 CPU-only cost calibration (`p6_cpu_calib_receipt.json`, `llama-server`, 48T, `--interleave=1,2,3`)

| ctx | d0 | d1 | d2 | d3 | d4 | true no-spec |
|---|---|---|---|---|---|---|
| d1k tok/s | 11.76 | 11.72 | 12.38 | 12.39 | 12.39 | 11.95 |
| d32k tok/s | 11.67 (CV 9.2%) | 11.82 | 11.99 | 11.95 | 12.12 | 11.38 (CV 5.3%) |

Futility verdict `INCONCLUSIVE_CV_GATE` (best d4@d32k = +5.2% vs no-spec, but d32k CV fails the 4% gate).
**Red flag:** every sweep arm records `draft_n_accepted = 0`. The "speedups" across depth therefore
cannot come from accepted drafts. They are noise or a side effect, so P6 does **not** show that CPU-only
speculation helps.

### 1c. Live DS41-CONF.1 512-round probe (`p6_conf1_512r_receipt.json` + `p6_conf1_rounds.jsonl`)
512 uncensored rounds, 0 bad schema. Brier 0.143 (0.138 temp-scaled, T=0.818), log-loss 0.486, regret 0.081.
**But `base_rate = 0.00977` (5/512 accepted).** The drafter is almost never accepted on this setup
(separate draft server port 18413). This needs root-causing, because it may be a harness or drafter
mismatch rather than a property of DSpark. AUC vs position-only and the per-position 10-bin reliability
table (both required by DS41-CONF.1) are **not** in the receipt.

### 1d. Component microbenchmarks and static audits (not end-to-end)
`d6_small_gemv_audit.json`, `ds41f_mxfp4_bw_roofline_audit.json`, `opt6/7/9/12/15_*_audit.json`,
`p3_mxfp4_numa_audit.json`, and `wave11..wave100_*_audit.json` (~90 files) are **read-only Sol code audits**
or op-level microbenches. None of them is a model-level tok/s claim. Example: D6 audit is explicitly
"read-only static code audit (no benchmark run)", and its B1/B2 split is marked as an estimate.

### 1e. In flight at wrap-up time (no receipt yet)
`scripts/cpu_v12_super230_ab.py` (PID 1461453, ~16 min old) is running the 5-model SUPER-230 A/B
(ds41f, qwen38_27b, qwen38_flash_next, nemotron_bolt, inkling_nvfp4; kv q8_0; depth 0/8192; 2 trials; port 18495)
from `build-w13-exp`. A 4-model parity run is PID-chained behind it (PID 2169447). Results are pending; do not cite them yet.

---

## 2. DS41-VERIFY (P1–P6) and open handoff status (as on disk)

| Phase | Box | State | Evidence |
|---|---|---|---|
| P1 | DS41-VERIFY-0-SPECFIT-AUDIT-1 (`deepseek-v41-flash-evaluation.md`) | **[x]** | `cpu-v12-ds41-verify@fa6678f4a`, 48 tests pass |
| P2 | DS41-VERIFY-1-CENSUS-ORACLE-1 | [ ] **blocked** | `p2_census_oracle.json` `gate_result.status = NOT_EVALUATED`: RT-10 shard binaries missing |
| P3 | DS41-VERIFY-2-CPU-MXFP4-NUMA-1 (`cpu-decode-roofline-program.md`) | **[x]** | `p3_mxfp4_numa_audit.json` + replay tests |
| P4 | DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 | [ ] | gated on P2 |
| P5 | DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 (`speculative-decoding.md`) | [ ] **blocked** | `p5_cost_controller_replay.json`: "No controller numbers emitted" (same RT-10 gap) |
| P6 | DS41-VERIFY-0-LIVE-COST-CALIB-1 | [ ] **CPU arm complete; S1 hybrid (MI210) arm outstanding** | §1b/§1c |

How P2/P5 got blocked: the RT-10 recapture (Chain #2) SIGABRTed on `GGML_ASSERT(q->ne[3] % mask->ne[3] == 0)`.
The harness side was fixed (`0556b86cd`: `--kv-unified -np 1`). The underlying model-side defect is
**W85-01** (`wave85_iqk_fa_ds41f_assert_audit.json`): DS41F two-segment attention builds the raw mask
without preserving the query/stream axes (`src/models/deepseek41.cpp:1377`). The audit reproduced it
with a shape-constructor test (24 old-layout SIGABRTs, 28 corrected constructions). The fix is
**uncommitted** in `cpu-v12-opt353-w85-ds41-mask-iqk-fa-20261204` (dirty: `deepseek41.cpp`,
`iqk_config.h`, `iqk_mul_mat.cpp`).

Other boxes this session touched (all still `[ ]`):
- **DS41-CONF.1**: the 512-round data exists, but AUC / reliability table / holdout are missing and the 1% acceptance rate is unexplained.
- **DS41-B3.1** (engram gate +0 sign), **DS41-W-27** (hc-norm gap): work is uncommitted in `cpu-v12-handoff-ds41-b31-w27-20261204` (dirty: `deepseek41-engram-gate.h`, `deepseek41.cpp`, `test-dsv41-engram-gate.cpp`).
- **DS41-C123.1** (gathered decode attention) and C7.2: only `tests/CMakeLists.txt` is touched in `cpu-v12-handoff-ds41-c123-c72-20261204`.
- **DS41-KV.1**: `common/arg.cpp`, `llama-bench.cpp` touched in `cpu-v12-handoff-ds41-kv1-20261204`. No A/B receipt.
- **DS41-W8b** (in-place MXFP4 repack): `repack.cpp`, `llama-model-loader.cpp` touched in `cpu-v12-handoff-ds41-w8b-20261204`. No RSS receipt.
- **D6** (`cpu-decode-roofline-program.md`): static audit only, plus a live 48T result showing the D6 small-GEMV patch at **−26.9% tg** on Qwen3-1.7B.
- **CH-19** (`kernel-champion-and-promotion.md`): no new evidence overnight. The 2026-10-21 "fusion never engages" finding stands.

---

## 3. Honest assessment of the Wave 11..102 / SUPER-230 drift

**What had real value:**
- **W85-01**: a genuine DS41F FA mask-axis SIGABRT, root-caused with a minimal fix. It is the actual P2/P5 unblocker.
- **The IQK MXFP4 activation gap** (MXFP4 experts not going through IQK unless `GGML_IQK_MXFP4=1`, plus private quant). This led to the best DS41F tg seen (13.78).
- **Live negative guards** that stop bad defaults: 3-node interleave beats 2-node (+11%); Engram/FWHT AVX-512 −6.3%; D6 small-GEMV −26.9%; NTA prefetch neutral/negative.
- **Discipline held:** every patch is env-gated default-OFF and cross-family (Sol) audited. Each SUPER gate
  passed its correctness tests (SUPER-230: `test-backend-ops` 3,044/3,044 on SET_ROWS/TRI/MUL_MAT/MUL_MAT_ID,
  `test-jinja` 320/320, PEG 32/32). v11 production was never touched.

**What was wasted or unproven:**
- **The work drifted off the handoff checkboxes.** About 100 self-generated "Waves" and roughly 370 OPT
  tasks (vision ops, RWKV, AdamW-back, mtmd audio, Jinja, grammar…) correspond to **no open `handoffs/active/` box**.
  Meanwhile P2/P5, CONF.1 analysis, B3.1, KV.1, W8b and C123.1 sat open. The first handoff-directed worktrees only appeared at the end.
- **Commits were stacked far faster than they could be validated.** 320 commits are stacked on v11
  (`32a68f07a..83ca1bf72`), and SUPER-240 adds 13 more. The live 48T model-level evidence that exists covers
  roughly **6 flags** (IQK_MXFP4, PRIV_QUANT, NTA, Engram/FWHT, GDN_T4, D6/HINA/SIBLING). For the other ~300
  commits the speed effect is **unknown**. Correctness for the default-OFF path is tested, but flags-ON
  coverage is partial (op subsets).
- **Progress notes over-claimed.** Example: "+17.6%" was a cross-binary comparison. The ~90 audit JSONs contain hypotheses, not measurements.
- **Status now:** the SUPER-230 5-model live A/B ("Chain #48") is running. All remaining Wave/OPT tasks
  (OPT-371+, unstarted Waves) were **killed per the operator stop directive**. Of the post-230 worktrees, OPT-346, 347,
  352–354, 356, 357, 359, 363, 364, 366–370 have **no commits beyond `83ca1bf72`** and are effectively empty.

---

## 4. Branch and worktree inventory (nothing lost)

Base: v11 `production-consolidated-v11` = `32a68f07a` (prod symlink intact).

**Candidate stacks**
| Ref | SHA | Ahead of v11 | Worktree | Status |
|---|---|---|---|---|
| `experimental/cpu-v12-wave13-super-20261204` (**SUPER-230**) | `83ca1bf72` | 320 | `cpu-v12-wave13-super-20261204` (`build-w13-exp`) | gated; live A/B running; clean |
| `experimental/cpu-v12-super240-20261204` (SUPER-240) | `00f4210e3` | 333 (230 + 13) | `cpu-v12-super240-20261204` | stacks OPT-300, 317, 326, 330, 334, 336, 337, 339, 340, 342; **no gate receipt seen** |

**Audited branches not stacked in SUPER-230 or SUPER-240** (tip SHA | env flag[s], all default-OFF):

*Based on `83ca1bf72`:*
- `cpu-v12-opt348-w80-draft-catchup-conf` `afa074b9c` | `LLAMA_W80_DRAFT_CATCHUP_CONF_OPT`
- `cpu-v12-opt349-w84-runtime-graph-fast` `358f49c54` | `LLAMA_W84_RUNTIME_GRAPH_FAST`
- `cpu-v12-opt350-w86-omp-q8-bf16` `5cd54de55` | `GGML_CPU_W86_OMP_Q8_BF16_OPT`
- `cpu-v12-opt351-w88-grammar-sampler-vocab` `6382b26b9` | `LLAMA_W88_GRAMMAR_SAMPLER_VOCAB_FAST`
- `cpu-v12-opt355-w89-q8-kv-dequant` `5359fdc0d` | `GGML_CPU_W89_Q8_KV_DEQUANT_OPT`
- `cpu-v12-opt358-w91-repack-q5k-lut` `95c3585e8` | `GGML_CPU_W91_REPACK_Q5K_LUT_OPT`
- `cpu-v12-opt360-w93-flagship-frontier` `95b364bdd` | `GGML_CPU_W93_FLAGSHIP_FRONTIER_OPT`, `LLAMA_W93_DSV4_PLAN_FAST`
- `cpu-v12-opt361-w93-flagship-graphs2` `f1b34f88c` | `LLAMA_W93_FLAGSHIP_GRAPHS2`
- `cpu-v12-opt362-w95-sched-alloc-dsv4` `7cb276bde` | `GGML_W95_ALLOC_SCHED_FAST`, `LLAMA_W95_DSV4_BATCH_FAST`
- `cpu-v12-opt365-w96-mamba-gdn-opt` `ae84678ae` | `GGML_CPU_W96_MAMBA_GDN_OPT`

*Pre-230 base (patch-unique vs `83ca1bf72` per `git cherry`):*
- `cpu-v12-opt327-hybrid-mem-fast` `fa15071d9` | `LLAMA_W72_HYBRID_MEM_FAST`
- `cpu-v12-opt328-repack-mmid-kshard` `4ffeaf064` | `GGML_CPU_W72_REPACK_FAST`
- `cpu-v12-opt331-w75-fp4-fast` `77642032e` | `GGML_IQK_W75_FP4_FAST`
- `cpu-v12-opt333-w74-flagship-graphs` `7de13966c` | `LLAMA_W74_FLAGSHIP_GRAPHS`
- `cpu-v12-opt335-w77-vocab-sampler` `60397422d` | `LLAMA_W77_VOCAB_SAMPLER_FAST`
- `cpu-v12-opt338-w78-fast-load-numa` `0efc36815` | `LLAMA_W78_FAST_LOAD`
- `cpu-v12-opt341-w79-r16u-prefill-opt` `10a9e21f1` | `GGML_IQK_W79_R16U_PREFILL_OPT`
- `cpu-v12-opt343-w81-flagship-kernels` `1cbba5f40` | `GGML_CPU_W81_FLAGSHIP_OPT`
- `cpu-v12-opt344-w81-flagship-fuse2` `be555dc40` | `GGML_CPU_W81_FLAGSHIP_FUSE2`
- `cpu-v12-opt345-w82-server-alloc-fast` `748e4f4dd` | `GGML_ALLOC_W82_EDGE_HASH_OPT`, `LLAMA_W82_SERVER_ALLOC_FAST`

That is **20 branches**, not the 17 quoted in the brief.

Check these too: `opt321` (`4efb03e1e`, `GGML_IQK_IQ4KSR4_ZMM`) and `opt323` (`197d832b7`,
`GGML_IQK_IQ23K_R4_ZMM`) show as patch-unique vs SUPER-230 even though SUPER-230 claims OPT-321/323. The
likely cause is conflict-resolved re-application. Diff before retiring them.

**Uncommitted work at risk (dirty worktrees; commit or patch-export before any cleanup):**
- `cpu-v12-opt353-w85-ds41-mask-iqk-fa-20261204`: the **W85-01 fix** (3 files).
- `cpu-v12-handoff-ds41-{b31-w27,c123-c72,kv1,w8b}-20261204`: handoff work in progress.
- `cpu-v12-opt332-w75-48t-scaling-20261204` (base `99b5b9b82`): 3 modified files.

**Cleanup recommendation:** 330 `cpu-v12-*` worktrees is far too many.
1. Export the dirty diffs above.
2. Keep wave13-super, super240, ds41-verify, composite, opt15-engram-fwht, the 4 handoff worktrees, opt353, and the 20 unstacked branches' worktrees.
3. `git worktree remove` the rest. Their commits are already in SUPER-230/240, or they are empty at `83ca1bf72`. Branches stay as refs.
4. Remove builds only after Chain #48 and the parity chain exit, since they run from `build-w13-exp`.

---

## 5. Immediate next queue (real open `[ ]` boxes only)

1. **Land W85-01** (commit the opt353 diff) → re-run RT-10 recapture → unblocks **DS41-VERIFY-1-CENSUS-ORACLE-1 (P2)** and **DS41-VERIFY-4-COST-CONTROLLER-SPEC-1 (P5)**, then **P4** (DS41-VERIFY-3-HYBRID-STATIC-PARITY-1).
2. **DS41-VERIFY-0-LIVE-COST-CALIB-1 (P6)**: S1 hybrid MI210 arm. Re-run the d32k CPU cells to pass the CV gate. Explain `draft_n_accepted = 0`.
3. **DS41-CONF.1**: compute AUC (confidence / cum-product / position-only), the per-position 10-bin reliability table and holdout from `p6_conf1_rounds.jsonl`. Investigate the 0.98% acceptance base rate first.
4. **DS41-B3.1**, **DS41-W-27**, **DS41-C123.1**, **DS41-KV.1**, **DS41-W8b**: finish the in-flight handoff worktrees and produce receipts.
5. **D6**: replace the regressing small-GEMV patch with the audit's zero-code experiments first (`GGML_CPU_Q8_0_4ROW_ZMM=2/3`, `GGML_CPU_PROF` fixed-term fit).
6. **CH-19**: still open. The fusion-never-engages blocker is unchanged.
7. Champion promotion of anything from SUPER-230 requires Chain #48 and parity receipts plus a same-binary
   stock-arm A/B for the IQK_MXFP4+PRIV_QUANT DS41F profile. No Wave/OPT generation should resume.

## Addendum (09:34 UTC) — Chain #48 Live 48T Single-Binary SUPER-230 5-Model A/B Complete (`epyc-inference-research@9d7e1c5e6`)

Single-binary live 48T (`--physcpubind=48-95 --interleave=2,3`, `q8_0` KV) `baseline_off` vs `super230_all` / `super225_core` (`data/ds41-verify-20261204/super230_5model_48t_receipt.json`, 0 failures):
- **DS41F (MXFP4, d=0):** `pp512` `75.51 → 146.32 tok/s` (**+93.8%**, 1.94×), `tg64` `10.52 → 12.09 tok/s` (**+14.85%** on `super230_all`).
- **Qwen3.8-27B (Q8_0):** `d=0` `pp512` `116.68 → 298.05` (**+155.5%**), `tg64` flat (`-0.54%`); `d=8192` `pp512` `47.78 → 133.21` (**+178.8%**), `tg64` `3.67 → 4.03` (**+9.76%**).
- **Qwen3.8-Flash-Next:** `d=0` `pp512` `141.41 → 448.60` (**+217.2%**), `tg64` `13.09 → 14.73` (**+12.54%**); `d=8192` `pp512` `152.50 → 400.39` (**+162.6%**), `tg64` **-6.01% / -7.06%** (flag to bisect).
- **Nemotron-Bolt:** `d=0` `pp512` `121.36 → 355.49` (**+192.9%**), `tg64` `17.52 → 18.09` (**+3.30%**); `d=8192` `pp512` `70.89 → 231.31` (**+226.3%**), `tg64` `15.79 → 17.57` (**+11.28%**).
- **Inkling-2-Mini (NVFP4):** `d=0` `pp512` `171.73 → 329.50` (**+91.9%**), `tg64` flat (`+0.24%`); `d=8192` `pp512` `77.92 → 111.55` (**+43.2%**), `tg64` **-14.13% / -16.30%** (flag to bisect).
- **DS41-KV.1 offline stop-rule (`ds41_kv1_offline_audit.json`):** **STOP NVFP4 KV arm** — with default Hadamard rotation, NVFP4 NMSE is `1.21–2.10×` worse than `q4_0` across all 3 distributions at equal 4.5 bpw (`q8_0` NMSE `1.4e-5..1.2e-4`).
- **DS41-VERIFY-3 (P4) CAFE-7 offline contract:** `ds41_cafe7_hybrid_parity_contract.py` + unit tests landed alongside S1 `f19a9f66c` `moe_cache_keep_eldr.py`.

## Addendum (09:42 UTC) — Chains #49/#50 Live 48T + Clean `build-verify` (`aa1a1a1ea`) Ready (`epyc-inference-research@4d187c4d8`)

- **Chain #50 DS41F 3-node (`--interleave=1,2,3`) `f16` vs `q8_0` (`ds41f_kv1_3node_super230_48t_receipt.json`):**
  - `f16`: `pp512` `94.21 → 157.06 tok/s` (**+66.70%**), `tg64` `10.71 → 12.23 tok/s` (**+14.24%**).
  - `q8_0`: `pp512` `65.82 → 131.56 tok/s` (**+99.86%**, 2.00×), `tg64` `10.41 → 12.35 tok/s` (**+18.58%** on `super225_core`, beating `f16` at half KV size).
- **Chain #49 SUPER-230 4-model parity (`super230_4model_parity_receipt.json`):** `qwen38_27b` & `qwen38_flash_next` **96/96** exact tokens (`max_lp_diff 0.052/0.067`), `nemotron_bolt` **79/96** & `inkling_nvfp4` **86/96** (flagged for bisection before any promotion).
- **Clean DS41-VERIFY binary (`cpu-v12-ds41-verify-clean-20261204@aa1a1a1ea`):** Built `llama-server`, `llama-moe-trace`, `llama-bench` atop P1 `fa6678f4a` with ONLY `W85-01` (0 SIGABRT across 30 reserve + 532 two-segment cases) + `LLAMA_DSPARK_CONF_LOG` (confirmed via `strings`).
- **Live 48T Handoff Closure Pipeline active on `48-95`:** Chain #51 (P2/P5 native RT-10 recapture) RUNNING NOW → PID-chained Chain #52 (`DS41-CONF.1` 512r+holdout native `LLAMA_DSPARK_CONF_LOG`) → PID-chained Chain #53 (P6 fixed CPU-only calib with `--spec-type draft-dspark`).
