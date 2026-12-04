# 2026-12-04 — Session S1 (`antigravity-gpu-bw`) Wave 9 Overnight Start Progress Shard

**Scope:** Post-v11 pure-GPU MI210 (`gfx90a`, 64 GiB HBM2e; Node 0 `0-15` live GPU / `16-23` builds) kernel bandwidth, fusion, and DF2/AK gate campaign. Wave 9 overnight run started 2026-12-04 UTC.
**Worktree:** `/mnt/raid0/llm/worktrees-cow/worktrees/s1-postv11-gpu-20261203` (`experimental/s1-postv11-gpu-20261203`, branched off v11 `32a68f07a`).
**Immutable store:** zero mutation to the v11 store.

---

## Session S1 — Wave 9 Overnight Start (2026-12-04 UTC)

### Lineage
- Unified S1 post-v11 (v12-candidate) GPU lineage: `fork/experimental/s1-postv11-gpu-20261203` @ `e4a1f5c72`.
- Folded KPF-11..16 (`953b4bf52`, 20.44x TTFT PASS_KEEP) with 0 conflicts.
- Implementing & compiling in this lineage:
  - SPEC-CONF.1 Step 2 (`--spec-conf-budget`).
  - Upstream CDNA2 chunked GDN-MMA (#29353 + #31327; `GGML_CUDA_DISABLE_GDN_MMA` toggle).
  - PAD_REFLECT_1D HIP fix (#32179).

### MI210 queue
- LIVE at 100% GPU: SPEC-PIT.1 (27B + DFlash2 T>0, 128x1024 x 3 cells).
- Queued behind it:
  - SPEC-ID-NOISE-2 Arm C
  - CS-43.1 (debug.h header bug fixed)
  - SPEC-CONF.1 Step 2
  - v12 GDN-MMA ABBA + parity gate
  - DF2-CARD-CONFORMANCE-1
  - EA-POOL-SCREEN tail

### Audits
- CS-8.STT4 audited and confirmed blocked: no STT2-passing runners on disk, and the 25-clip manifest is missing.

### Handoff state
- INF-06 header metadata (`handoffs/active/autokernel-loop.md`) refreshed to match the 2026-12-03 autonomous-loop retirement: status, priority LOW, rocm-kernel-authoring links moved to `../completed/`, production baseline v11 with v10 authoring baseline retained.

## Checkpoint 01:05 UTC — Wave 9A (2026-12-04)

### Lineage
- Experimental post-v11 GPU candidate `fork/experimental/s1-postv11-gpu-20261203` advanced cleanly to `dac329868` (version 10962, dirty: false, 0 merge conflicts vs S2 `fork/experimental/s2-postv11-cpu-20261203`). Production stays strictly frozen at `production-consolidated-v11` `32a68f07a`.
- Commits landed since the start-of-wave section:
  - `e4a1f5c72`: folded KPF-11..16 (20.44x TTFT, PASS_KEEP).
  - `724b575d1`: HIP PAD_REFLECT_1D grid-limit fix (#32179).
  - `cf351b1f5`: CDNA2 gfx90a chunked GDN-MMA kernel (#29353 + #31327; `GGML_CUDA_DISABLE_GDN_MMA` toggle).
  - `1137d174a`: SPEC-CONF.1 Step 2 (`--spec-conf-budget` / `LLAMA_SPEC_CONF_BUDGET`, cross-slot cumulative-confidence draft cut; standalone unit test PASS).
  - `04db937fe`: CDNA2 gfx90a MFMA lightning indexer (#29050; `GGML_CUDA_DISABLE_LI_MFMA` toggle; v11 wave64/bf16 fallback preserved).
  - `dac329868`: DFLASH2-DRAFT-FLOOR-FUSE conv kernel (`GGML_CUDA_AK_DF2_CONV_FUSE=1`, aliasing-guarded, bit-exact `__fadd_rn`/`__fmul_rn`; 140 -> 20 HIP launches/round).
- `epyc-inference-research` pushed through `4043cf417` (adds `v12_gdn_mma_mi210.py`, `v12_df2_conv_fuse_mi210.py`, `spec_conf_2_mi210.py` with `--spec-draft-n-max` fix; all `--dry-run` verified).

### MI210 live status
- LIVE: SPEC-PIT.1 at 105/128 trajectories in `plain-c0.jsonl` (PID 1584092).
- Queued directly behind it, zero-gap Wave 9B (5 gates, in order): v12_gdn_mma -> v12_df2_conv_fuse -> spec_conf_2 -> spec_id_noise_2_arm_c -> cs43_1.

## Checkpoint 02:40 UTC — Per-task results (2026-12-04)

- **V12-GDN-MMA-MI210 (`dac329868`, ABBA n=6/arm, EIR `4815d10f7`) -> `REGRESS` (REJECT default-on; keep v11 HIP GDN default):** upstream CDNA2 GDN-MMA (#29353+#31327, `cf351b1f5`) passed 8/8 greedy parity (`1.0` match, `0.0` max_abs_logprob_diff) but lost to our v11 custom HIP GDN kernel on every cell:
  - Qwen3.8-27B Q8_0: `pp512 1261.80->1238.35 (-1.86%)`, `pp2048 1254.73->1234.61 (-1.60%)`, `pp8192 1218.52->1196.13 (-1.84%)`, `tg128 36.39->36.19 (-0.56%)`.
  - Qwen3.6-35B-A3B Q8_0: `pp512 2667.42->2517.56 (-5.62%)`, `pp2048 2645.03->2479.64 (-6.25%)`, `tg128 158.81->156.98 (-1.15%)`.
  - Decision: revert `cf351b1f5` once Wave 9B finishes executing from `s1-postv11-gpu-20261203`. Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/V12-GDN-MMA-MI210.json`.
- **V12-DF2-CONV-FUSE-MI210 (`dac329868`) -> `NO_FIRE` (fail-fast in 80s):** `ggml_cuda_ak_df2_conv_try` (`GGML_CUDA_AK_DF2_CONV_FUSE=1`) did not emit its `ak_log_once` firing witness on `np1-rep0-1-ON`. Diagnosing graph node order offline while `SPEC-CONF.2` runs live on MI210 (`0.0s` gap). Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/V12-DF2-CONV-FUSE-MI210.json`.
- **SPEC-PIT.1 checkpoint (`8498dd55b`):** `plain-c0` (`128/128`) and `plain-c1` (`128/128`) saved cleanly. Caught `v11` `server-task.h` unconditional `common_chat_parse` throwing HTTP 500 (`Content-only format`) at `T=4.0` (`plain-c2`). Fixed `spec_pit_1_mi210.py` (`as_completed` + 500 logging) and re-chained behind `DF2-CARD-CONFORMANCE-1`.

## Checkpoint 02:46 UTC — Per-task results (2026-12-04)

- **SPEC-CONF.1 Step 2 (`SPEC-CONF-2-MI210`, `dac329868`, `np=4` `Qwen3.8-27B+DFlash2`):** Phase 1 verify-cost flatness gate **PASSED** (`T_ratio = 1.355 >= 1.25`: `n_max=1` `42.43 t/s` `120.0 ms/step` -> `n_max=7` `89.94 t/s` `162.6 ms/step`). Pair 0 showed positive throughput lift: `conf_budget16` **`110.62 t/s` (+1.50% vs `n_max=7` `108.99 t/s`, +13.46% vs `n_max=4` `97.50 t/s`, accept `64.6%` vs `63.8%`)** and `conf_budget12` **`110.54 t/s` (+1.43% vs `n_max=7`)**, but stopped on strict `np=4` bit-identity fail-fast (`5/16` prompts differed vs `baseline_nmax7` due to MI210 batched GEMM reduction-order variance; verify `np=1` bit-identity + A/A `n_max=4 vs 7` mismatch floor in follow-up). Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/SPEC-CONF-2-MI210.json`.
- **V12-DF2-CONV-FUSE-MI210 `NO_FIRE` root cause:** `llama-server` default `-lv 3` filters `GGML_LOG_INFO`, so `ak_log_once` never printed (`np1-rep0-1-ON` actually ran faster on task 0: `115.96 -> 119.53 t/s`, `+3.08%`). Pushed `-lv 4` fix to `v12_df2_conv_fuse_mi210.py` (`6db559358`).
- **MI210 live now (`0.0s` wait):** `task-1163` (`spec_id_noise_2_arm_c_mi210.py`).

## Checkpoint 03:11 UTC — Per-task results (2026-12-04)

- **SPEC-ID-NOISE-2 Arm C (MI210, `dac329868`, `LLAMA_CB_EVAL_NODE_HASH`) -> `EQUAL_HASHES` (0/3 divergence):** `bcb_BigCodeBench/439`, `math500_Intermediate Algebra_00036`, `olympiadbench_algebra_2818`, `n_predict=128`. Box stays OPEN for CPU Arm D (`Qwen3-4B`). Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/SPEC-ID-NOISE-2-ARM-C-MI210.json`.
- **CS-43.1 (`task-1165`) live on MI210 (`0.0s` wait).**

## Checkpoint 03:20 UTC — Per-task results (2026-12-04)

- **CS-43.1 MI210 verification (qwentts.cpp `5916bf7` + ggml `cc5df49`, unpatched, HIP gfx90a ROCm 6.2 + CPU control; `linkage_hip=true`, `vram_peak_used=19.27 GB`):**
  - Check (1): `ARGSORT` `98/98 PASS` (cols `1025/2047/2048`), `TOP_K` `533/533 PASS`, full `test-backend-ops` `18,469/18,522 PASS` (`53` `FLASH_ATTN_EXT` bf16 edge failures).
  - Check (2): `COL2IM_1D` `33/33 PASS`; `SNAKE` absent from `test-backend-ops` (`missing_op_followup: ['SNAKE']`).
  - Check (3): HIP graphs on/off `bit_identical=true`; op fusion on/off `bit_identical=false` (FP rounding delta).
  - Check (4): CPU (`89.86s`, RTF `4.39`) vs HIP (`4.68s`, RTF `0.228`, `19.2x`): `codes-step0` bit-exact (`max_rel=0.0`); `talker-hidden-prefill-l0..l21` `max_rel=3.3e-4..6.8e-4` (`cossim=0.999999`); `codes-full` `cossim=0.99853`; `output-audio` `cossim=0.98007`.
  - Check (5): HIP vs frozen `production-speech-v1` (`2c1b5182e`): `codes-step0` bit-exact; `talker-logits-prefill` `cossim=0.999956`; `codes-full` `cossim=0.999969`; `output-audio` `cossim=0.999690` (`max_rel=0.0258`).
  - Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/CS-43-1-QWENTTS-MI210.json`. CS-43.1 stays `[ ]` open (remaining: fixed-tensor `SNAKE` check, `fusion_off` delta check, SP2-004 tick at speech-v2 packaging).
- **Branch advance:** `fork/experimental/s1-postv11-gpu-20261203` advanced to `c1f2d3daa` (`version 10965`, `0` conflicts vs S2):
  - `fc9477fb8`: GDN-MMA opt-in `GGML_CUDA_ENABLE_GDN_MMA=1`.
  - `f60a2c6ed`: `ak_log_once` stderr witness.
  - `c1f2d3daa`: skip `common_chat_parse` on raw `/completion` `TASK_RESPONSE_TYPE_NONE` (fixes `T=4.0` HTTP 500).
- **MI210 queue:** `DF2-CARD-CONFORMANCE-1` (`task-1169`) live on MI210 (`0.0s` wait); `SPEC-PIT.1` (`task-1225`) and `v12_df2_conv_fuse_mi210.py` (`task-1310`) PID-chained behind it.

## Checkpoint 05:05 UTC — Per-task results (2026-12-04)

- **DF2-CARD-CONFORMANCE-1 (`task-1169`, `568/600` completed at 7800s budget cap; final 32 `B1` items ~10 min re-chained at tail):**
  - `R0` (reasoning OFF, `200/200` DONE): mean acceptance length **`5.614`** (`1.170x` of z-lab card `4.8` — BEATS card on all 5/5 benchmarks): gsm8k `5.88` (`153.0 t/s`), math500 `6.06` (`152.9 t/s`), humaneval `6.36` (`175.8 t/s`, `1.448x` card), mbpp `5.63` (`152.9 t/s`), mt-bench `4.15` (`117.7 t/s`).
  - `R1` (reasoning ON, Q8_0 drafter, `200/200` DONE): mean **`4.311`** (`0.898x` card; `reasoning` factor = **`-1.303`** tokens/step).
  - `B1` (reasoning ON, BF16 drafter, `168/200` DONE): mean **`4.244`** (`0.884x` card; `drafter_precision` factor = **`-0.067`**). Q8_0 quant is NOT the gap; reasoning ON accounts for ~95% of the drop.
  - Receipt: `repos/epyc-inference-research/data/c26-campaign-20261130/DF2-CARD-CONFORMANCE-1.json` (not present in this worktree; `repos/` submodule not checked out here). Box stays `[ ]` OPEN until the final 32 `B1` items finish (`600/600`).
- **MI210 live now (`0.0s` wait, 7th consecutive zero-gap handoff):** `task-1225` (`SPEC-PIT.1` resume from `plain-c2` traj #8).

## Checkpoint — SPEC-PIT.1 PASS (2026-12-04 S1)

- **`SPEC-PIT.1` [x] PASS (MI210, 3/3 cells):** `epyc-inference-research@927efdbce` (`data/c26-campaign-20261130/SPEC-PIT-1-MI210.json`; `v11` `32a68f07a`; `Qwen3.8-27B-Q8_0` + `DFlash2-Q8_0`; `-np 4`). Cell0 `(T=1.0, top_p=1.0)` 128/128 traj, 131,072 tok each, `ks_2samp p=0.610`, accept 22.32% → PASS. Cell1 `(T=1.0, top_p=0.95)` 128/128, `ks_2samp p=0.832`, accept 22.93% → PASS. Cell2 `(T=4.0, top_p=0.95)` 104/94 valid (24/34 `v11` raw-`/completion` chat-parser HTTP 500s on high-temp trajectories; bug fixed post-`v11` at `c1f2d3daa`), `ks_2samp p=0.279`, accept 2.75% → PASS. Support violations 0/0 in all cells.
- **P6 MI210 hybrid runner hardened & pushed:** `epyc-inference-research@bbb3eb372` (`13/13` pytest PASS, DSpark flags verified against `arg.cpp`, built-in 512-round `DS41-CONF.1` live capture).
- **MI210 scheduling:** `task-1310` (`v12_df2_conv_fuse_mi210.py`) took MI210 with `0.0s` wait, exited `NO_FIRE` (investigating `dflash.cpp` conv graph matcher); `task-1339` (`spec_conf_2_mi210.py`) immediately took MI210 with `0.0s` wait.

## Checkpoint — SPEC-CONF.1 closed + P4 scorer receipt (2026-12-04)

- **`SPEC-CONF.1` [x]: DONE — Step 1 PASS + Step 2 FUTILITY (MI210, default-off retained):** `epyc-inference-research@72cb79f13` (`data/c26-campaign-20261130/SPEC-CONF-2-MI210.json`; `Qwen3.8-27B-Q8_0` + `DFlash2-Q8_0`; `-np 4`). Phase 0 `np=1` bit-identity PASS; Phase 1 verify-cost flatness PASS (`T_ratio=1.824`); Phase 2 5-pair ABBA: `conf_budget16` `0.982x` (`-1.80%`), `conf_budget12` `0.968x` (`-3.18%`). Terminal closure; flag not promoted.
- **P4 hybrid static scorer receipt:** `epyc-inference-research@29d6831f7` (`DS41-VERIFY-3-HYBRID-STATIC-SCORER.json`): `783.36 us` PCIe vs `37.60 us` DDR5, break-even `21` uses. `static_hot_moepic` / `static_hot_greedy` rank #1-#2 over `whole_layer_ncmoe`; `on_demand_pcie_lru` closed across 4-24 GiB.
- **MI210 scheduling:** `task-1350` (`v12_li_mfma_mi210.py`) took MI210 with `0.0s` wait.

## Checkpoint — P4 DS41-VERIFY-3-HYBRID-STATIC-PARITY-1 closed (2026-12-04 S1)



- **`DS41-VERIFY-3-HYBRID-STATIC-PARITY-1` [x]: DONE (Part 1 + Part 2).** Scorer: `epyc-inference-research@f19a9f66c` (receipt `29d6831f7`, `DS41-VERIFY-3-HYBRID-STATIC-SCORER.json`, `20/20` pytest PASS). Kernel: `llama.cpp` `s1-p4-cafe7-20261204@6f5f52c3e` (8 files `+1020/-3`; `libggml-hip.so`, `llama-bench`, `test-cafe7-seqmoe` built cleanly); MXFP4 exact parity `384/384` rows, top-6 merge `46,080/46,080` bit-identical, free-route KLD `0.091516`, `SeqMoE` slot pool `200` epoch swaps address-invariant, `200/200` in-flight commits refused. `[belief: cc]`

- **Build log:** `s1-moe-mmq-20261204@db6e603d6` (`#31047 + #32067`, 6 files `+235/-172`; `libggml-hip.so` + `llama-bench` + `test-backend-ops` built cleanly).

- **Checkpoint `s1-df2-fuse-20261204@724a4168d` built & matcher-verified (5 files `+911/-161`):** Fixed `DFLASH2-DRAFT-FLOOR-FUSE` conv `NO_FIRE` (pinned `hidden`/`dynamic` DFS order in `dflash.cpp` before conv nodes) AND implemented opt-in 1-launch DFlash2 selector lattice fusion (`GGML_CUDA_AK_DF2_SELECTOR_FUSE=1`, default OFF, collapsing ~95-100 selector HIP launches/round -> 1 launch). `tests/test-df2-fuse-match.cpp` CPU graph matcher passed `100%` (`0` rejections across conv `side=0/1`, `n_blocks=1,4`, `block_size=1,8` and selector `F32/F16/Q8_0`). Built `build-hip-df2fuse/bin/llama-server` cleanly.
- **Queued MI210 gates (`epyc-inference-research@e20b70cda` + `f6d3aa23a`):** Chained `CHAIN_N` (`v12_moe_mmq_mi210.py`), `CHAIN_O` (`v12_cafe7_mxfp4_mi210.py`), and `CHAIN_P` (`v12_df2_conv_and_selector_mi210.py`) behind `CHAIN_M` (`0.0s` gap); building `s1-p6-specfit-20261204` (`fa6678f4a` cherry-pick) on cores `16-23` to chain P6 Hybrid MI210 next.

## Checkpoint — DFLASH2-DRAFT-FLOOR-FUSE KEEP_V12 (2026-12-04 S1)

- **`DFLASH2-DRAFT-FLOOR-FUSE` closed `[x]` `KEEP_V12`** (`+2.81%` np=1 / `+3.88%` np=4 end-to-end served speedup, `100%` np=1 bit-identical; `epyc-inference-research@5a4b9a296`, `data/c26-campaign-20261130/V12-DF2-CONV-SEL-FUSE-MI210.json`, `s1-df2-fuse-20261204@724a4168d`). Details in `handoffs/active/autokernel-loop.md`.
- **`V12-DF2-EXL3-HIP-PARITY-MI210` note:** `M=32/64` MFMA parity `PASS` (`rel_l2=0.000207`); `M=1/4` GEMV `rel_l2=0.0056-0.0071` under fix.
- **P6 Hybrid MI210 live launch:** chained behind the DF2 gate (`CHAIN_P`) on cores `16-23`; result not yet verified in this checkpoint.

## Checkpoint — V12-LI-MFMA-MI210 KEEP_V12 (2026-12-04 S1)

- **`V12-LI-MFMA-MI210` (`#29050` CDNA2 MFMA Lightning Indexer + `#32179` `PAD_REFLECT_1D`): `KEEP_V12` (`+95.84%` geomean / `1.958x` speedup)** (`epyc-inference-research@5f7e3bff4`, `data/c26-campaign-20261130/V12-LI-MFMA-MI210.json`, `s1-postv11-gpu-20261203@c1f2d3daa`):
  - Correctness: `LIGHTNING_INDEXER` MFMA ON `96/96 PASS`, OFF `96/96 PASS`; `PAD_REFLECT_1D` `2/2 PASS`.
  - Perf (288 shapes x 2 ABBA reps): **geomean `1.958x` (`+95.84%`)**, **median `2.126x` (`+112.58%`)**, **`267/288` shapes faster** (`9/288 < 0.99x`, worst `0.921x` `-7.92%` on `f32 kv=256 nb=512`), peak **`5.854x` (`+485.42%`)** (`hsk=128, nh=64, kv=256, nb=1, f16`: `58.22 -> 9.95 us`). Kept default ON in `s1-postv11-gpu-20261203`.
- **MI210 handoff (`0.0s` wait):** `task-1375` (`DF2-CARD-CONFORMANCE-1`, final 32 `B1` items -> `600/600`) immediately acquired MI210.

## Checkpoint — MI210 gate closures (2026-12-04 S1)

- **Closed `[x]`:** `DF2-CARD-CONFORMANCE-1` (`BELOW_CARD`, KEEP Q8_0 drafter; `epyc-inference-research@293006a22`) and `CS-43.1` (`PASS`, KEEP default HIP fusion ON; `epyc-inference-research@9d8901b74` + `293006a22`).
- **MI210 handoff:** `task-1442` (`MI210-BATCH-INVARIANCE-PROBE-1` + `C8-1-H17`) took MI210 with `0.0s` wait.

## Checkpoint — MI210 batch-invariance + H17 closure (2026-12-04 S1)

- **Closed `[x]`:** `C8-1-H17` (`AT_OR_ABOVE_40PCT`, NO-KEEP / no fix needed: `v11` at `70.1%-72.9%` HBM peak through `128k`; `epyc-inference-research@abc4a87fb`, `MI210-BATCH-INVARIANCE-AND-H17.json`).
- **Kept `[ ]` OPEN:** `MI210-BATCH-INVARIANCE-PROBE-1` (no ROCm vLLM container on host). Det knobs: `0/16` np=1 self-flips at `1.78%` tax, still `DET_NOT_INVARIANT` at np>=4.
- **MI210 handoff:** `task-1584` (`v12_moe_mmq_mi210.py`) took MI210 with `0.0s` wait.

## Checkpoint — V12-MOE-MMQ-MI210 NO-KEEP (2026-12-04 S1)

- **`V12-MOE-MMQ-MI210` (`#31047` MoE MMQ/MMF linearization + `#32067` empty-tile skip): `NEUTRAL` (`-0.95%` geomean) — NO-KEEP** (`epyc-inference-research@6c6f8dda4`, `data/c26-campaign-20261130/V12-MOE-MMQ-MI210.json`, `s1-moe-mmq-20261204@db6e603d6` vs `s1-postv11-gpu-20261203@c1f2d3daa` on `Qwen3.6-35B-A3B-MTP-Q8_0`):
  - Correctness: `MUL_MAT_ID` **`854/854 PASS`**.
  - 3-pair ABBA: `pp512` `2690.3 -> 2647.7 t/s` (`-1.58%`), `pp2048` `2645.5 -> 2578.1 t/s` (`-2.55%`), `tg128` `153.09 -> 155.09 t/s` (`+1.31%`), geomean `-0.95%`. Not merged into `s1-postv11-gpu-20261203` (`#32067` empty-tile skip was already present in `v11`).
- **MI210 handoff (`0.0s` wait):** `task-1587` (`v12_cafe7_mxfp4_mi210.py`) took MI210 cleanly.

## Checkpoint — V12-CAFE7-MXFP4-MI210 KEEP (2026-12-04 S1)

- **`V12-CAFE7-MXFP4-MI210` (P4 `CAFE-7` live MI210 `ROCm0` direct-packed exact MXFP4 gate): `KEEP_V12` (`5,106/5,106` live ops PASS)** (`epyc-inference-research@c755d3fc7`, `data/c26-campaign-20261130/V12-CAFE7-MXFP4-MI210.json`, `s1-p4-cafe7-20261204@6f5f52c3e`):
  - `test-cafe7-seqmoe` host suite `PASS`; `ROCm0` `MUL_MAT` `EXACT=1`: `1,699/1,699 PASS` (`[CAFE7-MXFP4]` witness `true`); `MUL_MAT` `EXACT=0`: `1,699/1,699 PASS` (witness `false`); `MUL_MAT_ID` `EXACT=1`: `854/854 PASS` (witness `true`); `MUL_MAT_ID` `EXACT=0`: `854/854 PASS` (witness `false`). Ready to merge onto `s1-postv11-gpu-20261203` (default-off opt-in).
- **MI210 handoff (`0.0s` wait):** `task-1615` (`v12_df2_conv_and_selector_mi210.py`, 4-arm DF2 conv + 1-launch selector lattice fusion) took MI210 cleanly.

## Checkpoint — V12-DF2-EXL3-HIP-PARITY-MI210 KEEP (2026-12-04 S1)

- **`V12-DF2-EXL3-HIP-PARITY-MI210`: `KEEP_V12` (`16/16 PASS`)** — `s1-df2-exl3-20261204@b27cffec2` merged into `fork/experimental/s1-postv11-gpu-20261203`; receipt `V12-DF2-EXL3-HIP-PARITY-MI210.json`. Matrix: `EXL3_4`/`EXL3M_4` x `MUL_MAT`/`MUL_MAT_ID` x `M={1,4,32,64}`; `rel_l2=0.000185-0.000222` vs CPU F32 ref (13-16x below the `0.003` gate). Parent `DF2-EXL3` stays `[ ]` open for end-to-end checkpoint serving.
- **P6 Hybrid MI210 relaunch:** `--interleave=all`, `LLAMA_DSPARK_SPECFIT=0`.

## Checkpoint — P6 DS41-VERIFY-0-LIVE-COST-CALIB-1 S1 Hybrid MI210 arm COMPLETE (2026-12-04 S1) — box stays OPEN

- **Receipt:** `epyc-inference-research@c14b4beef` (`data/c26-campaign-20261130/DS41-VERIFY-0-LIVE-COST-CALIB-1-MI210-HYBRID.json` + `data/ds41-verify-20261204/p6_mi210_conf1_rounds.jsonl`); run `s1-p6-specfit-20261204@429aab7b1`, `-ncmoe 37 -t 16`, `LLAMA_DSPARK_SPECFIT=0` relaunch with `--interleave=all`.
- **Verdict:** `futile: false` (CPU-only arm was `futile: true`). `d1k`: best `d4` `11.90 t/s` (`+5.56%` vs nospec `11.28`, CV 0.65%) → KEEP `d=4` at short ctx. `d32k`: `d0` `12.49` (`+5.42%` vs nospec `11.85`, CV 6.3%); `d1..d4` all below `d0` → `d=0` at long ctx. Context-dependent SpecFit switching confirmed.
- **DS41-CONF.1 (512 rounds, 0 censored / 0 bad):** brier `0.1516->0.1502` (T=0.951), log_loss `0.5217->0.5215`, entropy `0.5329`, regret `0.0938`.
- **Gate:** box stays `[ ]` — `CV<=4%` not met on `d1k d2` (10.8%) and `d32k` nospec/`d2` (6.3%/5.2%) under shared host DDR5 traffic; script verdict `INCONCLUSIVE_CV_GATE`. Re-run needed for a clean CV pass.
