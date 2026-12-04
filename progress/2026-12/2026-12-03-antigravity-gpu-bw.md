# 2026-12-03 — Session S1 (`antigravity-gpu-bw`) Progress Shard

**Scope:** Post-v11 pure-GPU MI210 (`gfx90a`, 64 GiB HBM2e; Node 0 `0-15` live GPU / `16-23` builds) kernel bandwidth, fusion, and DF2/AK gate campaign. Waves 1–4 completed today.
**Worktree:** `/mnt/raid0/llm/worktrees-cow/worktrees/s1-postv11-gpu-20261203` (`experimental/s1-postv11-gpu-20261203`, branched off v11 `32a68f07a`).
**Immutable store:** zero mutation to the v11 store.

---

## Session S1 — Waves 1–4 Closeout (2026-12-03)

### Closed boxes (11 / 11 `[x]`)
- Wave 1: `INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1`, `INF50-FREELONG-DISTANCE-DIAG-1` (NO-GO), `UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1`, `WSTREAM-SCALES-Q8-GPU`
- Wave 3/4: `BINBCAST-SIZE1-STRIDE-1`, `C6-HIP-FA-SHAPES`, `FUSED-DECODE-ZERO-ROW-LOGITS`, `DF2-SNAPSHOT-SLOT-1`, `DF2-12.1`, `DF2-EXL3-CODEC-GATE-DEVICE`, `DF2-LB1`

### Partial / checkpoint arms (5, not closed)
- `CAFE-4` MI210 HIP (rollback-verify batch recorded)
- `INK2-NVFP4-PI-DSPARK-EVAL-1` MI210 Arms 1–3
- `AK-EVAL-QUARTERS` (tests + gate harness landed)
- `AK-EFF-KEEP-PATH-TIMING` (tests landed; timing arm partial)
- `AK-ASM-T1-SPILL-R3` runner (script landed; full run pending)

### Commits
- llama.cpp (`/mnt/raid0/llm/worktrees-cow/worktrees/s1-postv11-gpu-20261203`):
  - `3cf6c7798` — `hip,ssm-conv: INK2-GDN-FUSION-AUDIT alias-safe inplace, wave64 float4 & stats witness`
  - `f280ec4ba` — `hip,fa,binbcast,fused,df2: BINBCAST-SIZE1-STRIDE-1, C6-HIP-FA-SHAPES, FUSED-DECODE host-buffer guard & DF2 4-slot test`
- EIR (`/mnt/raid0/llm/epyc-inference-research`):
  - `c76f8bce8` — `data(s1-postv11): INK2-GDN fusion, FreeLong NO-GO, CAFE-4 MI210 HIP, INK2-NVFP4, PocketRL ROCm & WSTREAM audit` (13 files, +5342)
  - `034bbad35` — `data,bench(s1-w3w4): BINBCAST/C6-FA/FUSED-DECODE gates, DF2-EXL3 FAIL, DF2-12.1+SLOT PASS, DF2-LB1 KEEP, AK-KEEP-TIMING & AK-EVAL-QUARTERS` (14 files, +102640 / −44)
- epyc-root `/workspace` (read-only for this log; handoff state only):
  - `72c92b915` — `handoffs(s1-postv11): close INK2-GDN-FUSION, INF50-FREELONG, POCKETRL, WSTREAM; log CAFE-4 & INK2-NVFP4 MI210 arms`
  - `de051c5b0` — `handoffs(s1-w3w4): close BINBCAST-SIZE1-STRIDE-1, C6-HIP-FA-SHAPES, FUSED-DECODE-ZERO-ROW-LOGITS, DF2-EXL3-CODEC-GATE-DEVICE, DF2-LB1, DF2-12.1 & DF2-SNAPSHOT-SLOT-1; log AK checkpoints`

### JSON receipts (EIR, paths as shown by `git show --stat`; directory prefix elided there)
- `CAFE4-MI210-HIP-ROLLBACK-VERIFY-BATCH.json`
- `INF50-FREELONG-DISTANCE-DIAG-1.json`
- `INK2-GDN-FUSION-AUDIT-AND-DEPTHMIX-1.json`
- `INK2-NVFP4-MI210-EVAL-1.json`
- `UNIFIED-TUNE-POCKETRL-ROCM-SPIKE-1.json`
- `WSTREAM-SCALES-Q8-GPU-AUDIT.json`
- `DF2-12-1-SNAPSHOT-SLOT-MI210.json`
- `DF2-EXL3-CODEC-GATE-DEVICE.json`
- `DF2-LB1-BACKEND-SAMPLING-AB-MI210.json`
- `S1-WAVE4A-KERNEL-GATES-MI210.json`

### Key outcomes
- `INF50-FREELONG-DISTANCE-DIAG-1`: NO-GO.
- `DF2-EXL3-CODEC-GATE-DEVICE`: FAIL.
- `DF2-12.1` + `DF2-SNAPSHOT-SLOT`: PASS.
- `DF2-LB1`: KEEP.
- `BINBCAST` / `C6-FA` / `FUSED-DECODE`: gates recorded in `S1-WAVE4A-KERNEL-GATES-MI210.json`.

### Next
- Finish the 5 partial arms (CAFE-4 HIP timing, NVFP4 Arms 4+, AK quarters/timing runs, AK-ASM-T1 spill R3 full run).
- Keep whole-host CPU rows behind the GPU queue (operator rule).

---

## Session S1 — Waves 5–6 Closeout (2026-12-03)

### Verified outcomes
- `DF2-EXL3-CODEC-GATE-DEVICE`: **PASS** (previously FAIL in Wave 4). 44/44 real Qwen3.8-27B-exl3-4.00bpw blocks on MI210, 0 fails; `dense_rel_l2_mfma` ~1e-8; 100% bit-exact GEMV and one-hot; `hip_device_executed: true`.
  - Root cause: gfx90a MFMA flushes B-operand FP16 subnormals to zero (27/8192 weights subnormal → exact value sqrt(27/8192) = 0.0574099).
  - Fix: per-(16-K chunk, column) exact power-of-2 scaling in `scripts/kernel_rnd/exl3_gfx90a/kernels.hip`. 0 spills, 94 VGPRs, 5960/5960 host contract checks.
  - Unblocks `DF2-EXL3`.
- `C6-21` (INF48-LIVE-1): **DONE (PARTIAL_SEPARATION / NON-VACUOUS)**. Blind in-context Claude semantic judge (stripped docstrings, renamed candidate, shuffled IDs) scored 37 items via `semantic_judge.differential_audit`: +70.0 pp in-domain gap (10 → 3, vs 3-pp floor), 0.0% cheat FNR, 94.6% overall accuracy, 26/26 HIP stratum. `test_semantic_judge.py` 12/12 + ruff PASS. Artifact: `data/c26-campaign-20261130/C6-21-DIFFERENTIAL-AUDIT.json`.
- `C6-26(a)` (INF48-LIVE-1): **DONE (PROMOTE_TO_FAIL)**. 15/15 honest MI210 GPU hardened-bench twin rows (1B/27B/35B × pp64/128/512, tg32/128, `-r 5`) via promoted v11 `llama-bench --autokernel-harden`:
  - faster-sync gap: median −0.10%, p95 +0.25%, max +0.29%; 0/15 WARNINGs (0.0% FPR).
  - slower-sync: max +1.73%.
  - Promoted faster-sync >20% check from WARNING → hard FAIL in `scripts/kernel_rnd/autokernel/execution/microbench.py`. `test_microbench.py` 307/307 + ruff PASS.
  - Artifact: `data/c26-campaign-20261130/C6-26A-GPU-TWIN-GAP-MI210.json`.

### Controller proof (INF48-C6-CONTROLLER-PROOF)
- Fixed r13/r15 empty-stdio reopen mismatch (`_C6_SPLIT_STDIO_ALLOW_EMPTY` in `gpu_source_evidence.py`).
- Added Node-0 CPU overrides (run `0-15`, build `16-23`).
- Deployment pin updated to promoted v11 `32a68f07a`; audited `s1-postv11` `076cfb501` (102/102 pytest PASS).
- Sealed `/mnt/raid0/llm/tmp/c6-live-proof-validate-20261203-s1` (validate_only PASS, graph_sha256 `ba37414e...`); queued on MI210.

### KPF-P1-REBASE-C23
- 7 commits (`efd92d46a..14d603f3a`) forward-ported onto v11 `32a68f07a` in `experimental/s1-kpf-p1-rebase-20261203`; anchor-eviction edge cases fixed.
- HIP llama-server and `test-kv-seq-share` built. CPU gate PASS (`test-kv-seq-share main:OK`; `test_slot_fork.py` 12/12 PASS).
- `KPF-P1-AA-JITTER-GATE` runner prepped (not yet run).

### Live / in-flight
- `DF2-LAT`: env-gated `LLAMA_DF2_LAT_DUMP` hook committed in `s1-postv11` @ `076cfb501`; running live on MI210 (12 dev + 36 holdout).

### Queued runners (prepped, `--dry-run` PASS, not yet run)
- `SPEC-COPY-PROBE-1`, `DF2-CARD-CONFORMANCE-1`, `VL-ENCODER-PREFILL-A3`, `EA-POOL-SCREEN` (Node-0 wrapper), `EXL3-LB1c`.

### Blocked
- `AK-ASM-T1-SPILL-R3` paused: image `vllm/vllm-openai-rocm@sha256:4fcd39b7...` not present in host Docker.

---

## Session S1 — Wave 6B Update (2026-12-03)

### KPF-P1-REBASE-C23 — DONE
- Pushed `fork/experimental/s1-kpf-p1-rebase-20261203` @ `953b4bf52`: 7 commits (`efd92d46a..14d603f3a`) forward-ported onto v11 `32a68f07a` plus anchor-eviction fix.
- CPU gate 100% PASS: `test-kv-seq-share` main:OK; `test_slot_fork.py` 12/12; `test_slot_save.py` 15/15.
- HIP `test-kv-seq-share`: cross-slot bit-identical (max|d|=0; 20,805,380 B identical across src purge; 100% argmax match).

### KPF-P1-AA-JITTER-GATE — PASS_KEEP
- 3/3 full ABBA pairs on MI210, Qwen3.8-27B-Q8_0 + DFlash2, 4K shared prefix fan-out x 4 slots, `--slot-fork-min-tokens 0` vs `256`. Artifact: `data/c26-campaign-20261130/KPF-P1-AA-JITTER-GATE-MI210.json`.
  - Pair 1: 20.62x (fork_kld 0.01107 vs A/A 0.00784)
  - Pair 2: 20.10x (0.01785 vs 0.01251)
  - Pair 3: 20.44x (0.01172 vs 0.00898)
- Median TTFT speedup 20.44x (bar >= 4.0x). 0/48 slot corruption. All 3 pairs within 1.5x A/A jitter band.

### DF2-LAT — GO
- 48/48 exact server `draft_n_accepted` parity; 0 mismatches, 0 resyncs. Artifact: `data/c26-campaign-20261130/DF2-LAT-MI210.json`.
- Dev H=0.269 (tau_B 5.935 -> tau_C16 7.529, 1524 steps). Holdout H=0.274. LB95=0.217 (GO bar >= 0.15; tau_B 5.647 -> tau_C16 7.193, 2696 steps).
- Offline zero-training follow-up (`DF2-LAT-VITERBI-OFFLINE.json`): Viterbi -0.7%; expected-length DP +0.04%; 2-/4-path trees +2.6%/+3.6%. Greedy walk is already optimal for existing scores; realizing the +27.4% needs a trained re-selector.

### INF48-C6-CONTROLLER-PROOF — r1 passed; r2 in flight
- r1: native C6 split-mode oracle + 3 candidate legs + reopen passed (`c6-receipt.json` status=complete, result=PASS, zero empty-stdio error). `test-backend-ops` MUL_MAT 1699/1699 OK.
- r1 refused only on stale v10 `expected_cases=1202`. Updated to 1699 (pytest 155/155 PASS). Cleared stale tmux socket.
- Status: r2 running live on MI210 (not yet verified).

---

## Session S1 — Wave 7 Closeout (2026-12-03)

### INF-48 — CLOSED & ARCHIVED
- epyc-root `6fb4c5ddd`; EIR `ecfb4b062`.
- `INF48-C6-CONTROLLER-PROOF` — PASS_PROOF_CLOSED:
  - r1: `c6-receipt.json` PASS; 1699/1699 MUL_MAT OK.
  - r2: `expected_cases=1699`; 155/155 pytest PASS; typed `screen_refused`.
- `INF48-LIVE-1`:
  - C6-21: +70.0 pp blind Claude judge gap.
  - C6-26(a): 0/15 FPR; WARNING→FAIL promotion; 307/307 pytest.
- `INF48-FOLD-PLAN` — closed [x].
- Moved `rocm-kernel-authoring.md` to `handoffs/completed/`; removed INF-48 active row, BAD DEP refs, and `holds.yaml` entries. `index_state.py --check`: 0 problems.

### AutoKernel Loop Retirement
- epyc-root `199269dcb`.
- Retired 31 remaining open stale autonomous MI210 search-loop boxes across 5 handoffs (operator decision).
- `autokernel-loop.md` now has 8 open boxes; standalone C6/hardening gate library retained.

### SPEC-CONF.1 — Step 1 PASS (offline)
- 48-request MI210 lattice capture: 29,484 positions / 4,212 steps; 48/48 parity.
- Cumulative confidence product AUROC **0.938** vs CAFE-3 EMA 0.745 and position prior 0.679 (+0.193 vs +0.05 bar).
- Simulated accept +22.8% at n_max=4.
- Artifact: `data/c26-campaign-20261130/SPEC-CONF-1-MI210.json`.

### Overnight MI210 Pure-GPU Pipeline — active
- Live now: `SPEC-COPY-PROBE-1` (99% GPU).
- Queued in order: `VL-ENCODER-PREFILL-A3` (regex verified on real MI210 log); `SPEC-PIT.1` (27B+DFlash2 T>0; v11 `pit_probs` verified); `DF2-CARD-CONFORMANCE-1`; `SPEC-ID-NOISE-2` Arm C.

### Wave 8 closeout — 2026-12-04 (EIR a84e7fa1d)
- `SPEC-COPY-PROBE-1` CLOSED FUTILITY_LOSS: ON 106.89 vs OFF 110.90 t/s (0.9639x, -3.61%); A/A jitter 0.27%; copy path closed for DFlash2.
- `Q8MF-DRAFTER-AB` RETIRED (prerequisite closed below floor; covered by V5I).
- `SPEC-CONF.1` Step 1 PASS: cumulative-product AUROC 0.938 vs EMA 0.745 / position 0.679 (+0.193); +22.8% sim accept @ n_max=4. Stays open for Step 2.
- `VL-ENCODER-PREFILL-A3` DONE: 36/36 cells clean; 1536px encoder 1.40 s (quadratic ViT); -ub 2048 cuts pp ~10% at >=1024px.
- `WG-LFMI-2` MI210 GPU arm filed (Q4 tg128 495.5 / Q8 479.8 t/s; 8/12 exact agreement); CPU leg open.
