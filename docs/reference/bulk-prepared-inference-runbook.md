# Bulk Prepared-Inference Runbook (Lane D)

> **Generated:** `2026-12-01T20:20:19Z` | **Machine-readable inventory:** [bulk_inference_runbook.json](../../data/bulk_inference_runbook.json) | **Era:** `E22-cpu-membw-ddr5-5600-20261129`
> **Operational Posture:** Zero inference / zero GPU / zero edits to `llama.cpp` or `handoffs/active/*.md` were executed in building this runbook. Frozen production `v10` (`ffc1bac82`), `whisper.cpp`, and `qwentts.cpp` remain untouched.

## 1. Executive Summary & Universe Reconciliation

### Universe Reconciliation
- **`.box-index.json` `open` + `inference`:** `430`
- **Already ticked `[x]` in live `handoffs/active/*.md` (excluded):** `8` (`C25-CPU-P0-STACK-CONFIRM, KPF-18-G3-PRELOAD-ENTRY-QUAL, KVQ-KMEAN-SIM-1, MMVF-I64-OFFSET, PFXC-ID-REPLICA-1, SPEC-GRAM-TV-1, TB-6-exec-followups, TB-SEM-1`)
- **Live open `inference` inventory (this runbook):** **`422`** (`417` `holds.yaml`-unheld + `5` `holds.yaml`-held; overall `382` active + `40` `BLOCKED/HELD`)
- **Additional non-`open` `inference` boxes in `.box-index.json` (tracked separately):** `51` `needs-owner`, `8` `frozen`, `9` `rollup`
- **Live `rowflow` queue snapshot (`2026-12-01T20:09Z`):** `RUNNING=0`, `GRANTABLE=0`, `SMOKE-QUEUED=0`, `NEEDS-REPUBLISH=3`, `FAILED=4`, `NOT-A-ROW=1`, `PARKED/BLOCKED=21`, `UNFILED-ENDED=18` (`KEEPER-STALE deployed=a1e8f9edc head=e5a6595f1 (528 lines differ)`)

### Matrix: Compute Bucket x Readiness (`422` Live Open Inference Boxes)

| Compute Bucket | `READY-TO-RUN` | `NEEDS-REPUBLISH/REPAIR` | `NEEDS-PREP` | `BLOCKED/HELD` | Total |
|---|---:|---:|---:|---:|---:|
| MI210-solo | 28 | 1 | 107 | 0 | 136 |
| CPU-24T-Node | 7 | 3 | 122 | 0 | 132 |
| CPU-48T-Half | 2 | 0 | 2 | 0 | 4 |
| CPU-96T-Full | 2 | 0 | 9 | 0 | 11 |
| Live-Stack-Required | 13 | 1 | 85 | 0 | 99 |
| Held/Blocked | 0 | 0 | 0 | 40 | 40 |
| **TOTAL** | **52** | **5** | **325** | **40** | **422** |

---

## 2. Batch 1: Immediate MI210 Drain Queue (`28` `READY-TO-RUN`)

### Pre-Drain Gate Checklist (MI210)
1. Verify GPU is free (`rocm-smi --showuse --showmemuse` shows `0%` GPU busy and zero competing KFD clients) and no active `gpu`/`gpu-q1`/`half-gpu` grant holds `mi210_0`.
2. Pin MI210 host threads strictly to PCIe-local NUMA-1 `136-143` (SMT siblings of `q1` `40-47`) and leave `q0, q2, q3` clean for concurrent Batch 2 CPU drains.
3. Run [verify_ggml_linkage.sh](../../repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh) and `check_hip_kernel_resources.py` (`0` violations) before running any newly compiled candidate.
4. Keep frozen `v10` (`ffc1bac82`), `whisper.cpp`, and `qwentts.cpp` stores untouched.

| # | Box ID | Owning Handoff | Rank | Runner / Script / Patch | Brief / Receipt | Prerequisites / Scope |
|---:|---|---|---:|---|---|---|
| 1 | `KPF-17.4d` | [kv-cache-program.md:349](../../handoffs/active/kv-cache-program.md#L349) | 1 | [kpf174d_build_r7.py](../../scripts/benchmark/kpf174d_build_r7.py), [kpf174d_publish_r7.py](../../scripts/benchmark/kpf174d_publish_r7.py) | — | ROCm0 + `136-143` pin |
| 2 | `KPF-18` | [kv-cache-program.md:112](../../handoffs/active/kv-cache-program.md#L112) | 1 | [kpf18_gate.py](../../repos/epyc-inference-research/scripts/benchmark/kpf18/kpf18_gate.py), [run_kpf18.sh](../../repos/epyc-inference-research/scripts/benchmark/kpf18/run_kpf18.sh) | [KPF18-G3-ENTRY-QUALIFICATIONS.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/KPF18-G3-ENTRY-QUALIFICATIONS.json) | ROCm0 + `136-143` pin |
| 3 | `KVU-19a-2` | [kv-cache-program.md:861](../../handoffs/active/kv-cache-program.md#L861) | 1 | [kvu19a2_repeat_rootbuild.py](../../repos/epyc-inference-research/scripts/benchmark/kvu19a2_repeat_rootbuild.py), [kvu19a2_harness_immutable_compile.py](../../repos/epyc-inference-research/scripts/benchmark/kvu19a2_harness_immutable_compile.py), (+5 more) | — | ROCm0 + `136-143` pin |
| 4 | `V11-FA-4` | [kv-cache-program.md:624](../../handoffs/active/kv-cache-program.md#L624) | 1 | [v11_fa4b_quality.py](../../repos/epyc-inference-research/scripts/benchmark/v11_fa4b_quality.py), [v11_fa4b_quality_m2.py](../../repos/epyc-inference-research/scripts/benchmark/v11_fa4b_quality_m2.py), (+1 more) | — | ROCm0 + `136-143` pin |
| 5 | `V11-FA-4a` | [kv-cache-program.md:628](../../handoffs/active/kv-cache-program.md#L628) | 1 | [v11_fa4a_exactset_control.py](../../repos/epyc-inference-research/scripts/benchmark/v11_fa4a_exactset_control.py) | — | ROCm0 + `136-143` pin |
| 6 | `V11-FA-4b` | [kv-cache-program.md:634](../../handoffs/active/kv-cache-program.md#L634) | 1 | [v11_fa4b_quality.py](../../repos/epyc-inference-research/scripts/benchmark/v11_fa4b_quality.py), [v11_fa4b_quality_m2.py](../../repos/epyc-inference-research/scripts/benchmark/v11_fa4b_quality_m2.py) | — | ROCm0 + `136-143` pin |
| 7 | `DF2-SINGLE-SYNC-RING-1` | [speculative-decoding.md:219](../../handoffs/active/speculative-decoding.md#L219) | 5 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_c27r4_champion_gate.py` | [DF2-SINGLE-SYNC-RING-1.md](../../handoffs/active/briefs/DF2-SINGLE-SYNC-RING-1.md) | ROCm0 + `136-143` pin |
| 8 | `SPEC-ID-NOISE-2` | [speculative-decoding.md:115](../../handoffs/active/speculative-decoding.md#L115) | 5 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_step35g_breakthrough.py` | [SPEC-ID-NOISE-2.md](../../handoffs/active/briefs/SPEC-ID-NOISE-2.md) | ROCm0 + `136-143` pin |
| 9 | `CS-8.STT4` | [speech-and-multimodal.md:225](../../handoffs/active/speech-and-multimodal.md#L225) | 10 | `/mnt/raid0/llm/tmp/codex3-cs8-stt4-crisp-r2-20261102/launch.v15.sh` | — | ROCm0 + `136-143` pin |
| 10 | `HARNESS-ADAPTER-MERGE-EVAL-1` | [harness-program.md:399](../../handoffs/active/harness-program.md#L399) | 12 | [harness_adapter_merge_eval.py](../../repos/epyc-inference-research/scripts/benchmark/harness_adapter_merge_eval.py) | [HARNESS-ADAPTER-MERGE-EVAL-1.md](../../handoffs/active/briefs/HARNESS-ADAPTER-MERGE-EVAL-1.md), [HARNESS-ADAPTER-MERGE-EVAL-1-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/HARNESS-ADAPTER-MERGE-EVAL-1-PREP.json) | ROCm0 + `136-143` pin |
| 11 | `MMID-UB-CEIL-2` | [kernel-champion-and-promotion.md:168](../../handoffs/active/kernel-champion-and-promotion.md#L168) | 17 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_c27r5_champion_gate.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_c27r5_stage4_and_extended.py`, (+2 more) | [MMID-UB-CEIL-2-C21-VS-C27R5-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/MMID-UB-CEIL-2-C21-VS-C27R5-MI210.json), [MMID-UB-CEIL-2-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/MMID-UB-CEIL-2-MI210.json) | ROCm0 + `136-143` pin |
| 12 | `AK-RF-27B-TAIL-FUSE-2` | [autokernel-loop.md:388](../../handoffs/active/autokernel-loop.md#L388) | 19 | `/mnt/raid0/llm/tmp/ak-27b-tail-fuse2-build-20261124/build.sh` | — | ROCm0 + `136-143` pin; est `provisional 6200 s (tbo 3 x 400 s + KLD 4 x 300 s + 36 served visits x ~105 s), re-booked from the smoke` |
| 13 | `SHORTROW-HIP-WAVE64-1` | [autokernel-loop.md:524](../../handoffs/active/autokernel-loop.md#L524) | 19 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_stage4_p3_p1_and_q38fn_longctx.py` | [SHORTROW-HIP-WAVE64-1.md](../../handoffs/active/briefs/SHORTROW-HIP-WAVE64-1.md) | ROCm0 + `136-143` pin |
| 14 | `LSA-MOE-1` | [long-context-program.md:253](../../handoffs/active/long-context-program.md#L253) | 22 | [lsa_pca_capture.py](../../scripts/lsa/lsa_pca_capture.py) | — | ROCm0 + `136-143` pin |
| 15 | `LSA-QUALITY-32K-REHAB` | [long-context-program.md:35](../../handoffs/active/long-context-program.md#L35) | 22 | [lsa_quality_32k_harness.py](../../repos/epyc-inference-research/scripts/benchmark/lsa_quality_32k_harness.py) | [LSA-QUALITY-32K-HARNESS-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/LSA-QUALITY-32K-HARNESS-PREP.json) | ROCm0 + `136-143` pin; est `45 min` |
| 16 | `ROPE-EXTRAP-SMOKE-1` | [long-context-program.md:25](../../handoffs/active/long-context-program.md#L25) | 22 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_mmid_mmvf_rope_campaign.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_mmvf_routes_and_rope_exact.py`, (+2 more) | [ROPE-EXTRAP-SMOKE-1-BASELINE-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/ROPE-EXTRAP-SMOKE-1-BASELINE-MI210.json), [ROPE-EXTRAP-SMOKE-1-FREQ-ANALYSIS.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/ROPE-EXTRAP-SMOKE-1-FREQ-ANALYSIS.json) | ROCm0 + `136-143` pin; est `60 min` |
| 17 | `FA-MMA-DEQ-D512-1` | [rocm-kernel-authoring.md:274](../../handoffs/active/rocm-kernel-authoring.md#L274) | 23 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_stage4_p3_p1_and_q38fn_longctx.py` | [FA-MMA-DEQ-D512-1.md](../../handoffs/active/briefs/FA-MMA-DEQ-D512-1.md) | ROCm0 + `136-143` pin |
| 18 | `INK2-INLINE-BIAS-COMPACT-1` | [rocm-kernel-authoring.md:297](../../handoffs/active/rocm-kernel-authoring.md#L297) | 23 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_c27r5_ppl_routes_ink2_32k_and_np_sweep.py` | [INK2-INLINE-BIAS-COMPACT-1.md](../../handoffs/active/briefs/INK2-INLINE-BIAS-COMPACT-1.md) | ROCm0 + `136-143` pin |
| 19 | `Q8-SERVED-IDLE-1` | [rocm-kernel-authoring.md:243](../../handoffs/active/rocm-kernel-authoring.md#L243) | 23 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_h12_rocm0_and_q8_prof_and_q38fn_df2.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_q8_w8_pmc_and_q38fn_df2_moecache.py`, (+1 more) | [Q8-SERVED-IDLE-1-C27R4-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/Q8-SERVED-IDLE-1-C27R4-MI210.json), [Q8-SERVED-IDLE-1-C27R5-HIP-API-TRACE-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/Q8-SERVED-IDLE-1-C27R5-HIP-API-TRACE-MI210.json), (+1 more) | ROCm0 + `136-143` pin |
| 20 | `Q8-W8-LIMITER-1` | [rocm-kernel-authoring.md:254](../../handoffs/active/rocm-kernel-authoring.md#L254) | 23 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_h12_rocm0_and_q8_prof_and_q38fn_df2.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_q8_w8_pmc_and_q38fn_df2_moecache.py` | [Q8-W8-LIMITER-1-C27R4-MI210.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/Q8-W8-LIMITER-1-C27R4-MI210.json) | ROCm0 + `136-143` pin |
| 21 | `EXL3-LB1c` | [quantization-and-low-bit.md:106](../../handoffs/active/quantization-and-low-bit.md#L106) | 29 | [v11_driver.py](../../scripts/fillers/v11/v11_driver.py), [lb1c_direct.py](../../scripts/fillers/v11/lb1c_direct.py) | — | ROCm0 + `136-143` pin |
| 22 | `WG-LFMI-2` | [model-evaluation-queue.md:125](../../handoffs/active/model-evaluation-queue.md#L125) | 32 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_cpu_track_b12_worker_compute_and_wglfmi2_node1.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_mmid_compact_and_wglfmi2_gpu.py` | — | ROCm0 + `136-143` pin |
| 23 | `handoffs/active/model-evaluation-queue.md#534dc8feadc4ef62` | [model-evaluation-queue.md:23](../../handoffs/active/model-evaluation-queue.md#L23) | 32 | [gpqa_current_arm.py](../../scripts/benchmark/gpqa_current_arm.py) | — | ROCm0 + `136-143` pin |
| 24 | `C24-MOE-CACHE-CPUSHARE-SMOKE` | [deepseek-v41-flash-evaluation.md:51](../../handoffs/active/deepseek-v41-flash-evaluation.md#L51) | 69 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_ds41f_hybrid_and_q38fn_peak.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_mi210_kvq_margin_and_q38fn_hybrid_moecache.py` | — | ROCm0 + `136-143` pin; est `50 min` |
| 25 | `EV-13b` | [eval-tower-program.md:45](../../handoffs/active/eval-tower-program.md#L45) | 81 | [ev13b_run.py](../../repos/epyc-inference-research/scripts/benchmark/review_f1/ev13b_run.py) | — | ROCm0 + `136-143` pin |
| 26 | `E-6b` | [context-and-token-economy.md:313](../../handoffs/active/context-and-token-economy.md#L313) | 86 | [architect_bench_gpu_budget.sh](../../repos/epyc-inference-research/scripts/benchmark/architect_bench_gpu_budget.sh) | — | ROCm0 + `136-143` pin |
| 27 | `PRB-T4` | [context-and-token-economy.md:172](../../handoffs/active/context-and-token-economy.md#L172) | 86 | [prb_t4_tale_gpu.py](../../repos/epyc-inference-research/scripts/benchmark/prb_t4_tale_gpu.py) | — | ROCm0 + `136-143` pin |
| 28 | `AKX-ALL-13` | [autokernel-akx-program.md:228](../../handoffs/active/autokernel-akx-program.md#L228) | — | [akx_all_13a_threads_batch_arm.py](../../repos/epyc-inference-research/scripts/benchmark/akx_all_13a_threads_batch_arm.py) | — | ROCm0 + `136-143` pin |

---

## 3. Batch 2: Immediate CPU (`24T` / `48T` / `96T`) Drain Queue (`11` `READY-TO-RUN`)

### Pre-Drain Gate Checklist (CPU `E22` DDR5-5600)
1. Run [preflight_membw.sh](../../scripts/session/preflight_membw.sh) fail-closed (`>= 105 GB/s` per 24T quarter, `>= 420 GB/s` 96T socket) and [verify_ggml_linkage.sh](../../repos/epyc-inference-research/scripts/utils/verify_ggml_linkage.sh).
2. Place `CPU-24T-Node` and `CPU-48T-Half` drains on clean quarters `q0, q2, q3` (`Nodes 2+3` = `48-95`) so `q1` (`40-47,136-143`) stays conflict-free for MI210 drains; reserve `0-95` exclusively for `CPU-96T-Full` rows.
3. Monitor host `DIMMA~F` temperatures (`< 80C` abort, `< 85C` hardware alarm); follow `E22` NUMA policy (`GGML_NOHUGEPAGE=1` on interleaved 48T/96T MoE; `--no-mmap + GGML_NOHUGEPAGE=0` on 24T local dense).

| # | Bucket | Box ID | Owning Handoff | Rank | Runner / Script / Patch | Brief / Receipt | Prerequisites / Scope |
|---:|---|---|---|---:|---|---|---|
| 1 | `CPU-96T-Full` | `POST1129-NUMA-TOPOLOGY` | [numa-placement-and-contention.md:13](../../handoffs/active/numa-placement-and-contention.md#L13) | 161 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_cpu_track_b2_node1.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_cpu_track_b_node1.py`, (+1 more) | [POST1129-NUMA-TOPOLOGY-NODES23.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/POST1129-NUMA-TOPOLOGY-NODES23.json) | `preflight_membw.sh`; est `50 min` |
| 2 | `CPU-96T-Full` | `AKX-ALL-13a` | [autokernel-akx-program.md:233](../../handoffs/active/autokernel-akx-program.md#L233) | — | [akx_all_13a_threads_batch_arm.py](../../repos/epyc-inference-research/scripts/benchmark/akx_all_13a_threads_batch_arm.py) | — | `preflight_membw.sh` |
| 3 | `CPU-48T-Half` | `POST1129-CPU-SPECDEC-RECAL` | [speculative-decoding.md:39](../../handoffs/active/speculative-decoding.md#L39) | 5 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_cpu_track_a2_nodes23.py`, `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_cpu_track_b4_node1.py`, (+6 more) | [POST1129-CPU-SPECDEC-RECAL-48T-NODES23.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/POST1129-CPU-SPECDEC-RECAL-48T-NODES23.json), [POST1129-CPU-SPECDEC-RECAL-A3B-24T-D32K-NODE1.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/POST1129-CPU-SPECDEC-RECAL-A3B-24T-D32K-NODE1.json), (+1 more) | `preflight_membw.sh`; est `50 min` |
| 4 | `CPU-48T-Half` | `POST1129-CPU-NONWEIGHT-LEVERS` | [cpu-decode-roofline-program.md:89](../../handoffs/active/cpu-decode-roofline-program.md#L89) | 15 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_nodes23_c27r3_cpu_roofline_sweep.py` | [POST1129-CPU-NONWEIGHT-LEVERS-NODES23.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/POST1129-CPU-NONWEIGHT-LEVERS-NODES23.json) | `preflight_membw.sh`; est `50 min` |
| 5 | `CPU-24T-Node` | `CAFE-4` | [speculative-decoding.md:87](../../handoffs/active/speculative-decoding.md#L87) | 5 | [cafe4_port.py](../../scripts/diagnostics/cafe4_port.py) | — | `preflight_membw.sh` |
| 6 | `CPU-24T-Node` | `SPEC-PIT.1` | [speculative-decoding.md:94](../../handoffs/active/speculative-decoding.md#L94) | 5 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_node1_tbsem1_kvq64_and_specpit.py`, [run_spec_pit1_gate.py](../../repos/epyc-inference-research/scripts/kernel_rnd/dist_gate/run_spec_pit1_gate.py), (+1 more) | [SPECPIT1-HARNESS-PRECISION-FIX.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/SPECPIT1-HARNESS-PRECISION-FIX.json) | `preflight_membw.sh` |
| 7 | `CPU-24T-Node` | `CS-4` | [speech-and-multimodal.md:43](../../handoffs/active/speech-and-multimodal.md#L43) | 10 | [cs4_voice_corpus_harness.py](../../repos/epyc-inference-research/scripts/benchmark/cs4_voice_corpus_harness.py) | — | `preflight_membw.sh` |
| 8 | `CPU-24T-Node` | `CS-47` | [speech-and-multimodal.md:193](../../handoffs/active/speech-and-multimodal.md#L193) | 10 | [latency.sh](../../repos/epyc-inference-research/artifacts/cs47_turn_end_bakeoff_20261020/scripts/latency.sh) | — | `preflight_membw.sh` |
| 9 | `CPU-24T-Node` | `AM-DECISIVE-1` | [long-context-program.md:213](../../handoffs/active/long-context-program.md#L213) | 22 | [attention_matching.py](../../repos/epyc-inference-research/scripts/benchmark/attention_matching.py) | — | `preflight_membw.sh` |
| 10 | `CPU-24T-Node` | `POST1129-CPU-QUANT-LADDER` | [quantization-and-low-bit.md:41](../../handoffs/active/quantization-and-low-bit.md#L41) | 29 | `/mnt/raid0/llm/tmp/c26-campaign-20261130/run_node1_post1129_cpu_quant_ladder_24t.py` | [POST1129-CPU-QUANT-LADDER-24T-NODE1.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/POST1129-CPU-QUANT-LADDER-24T-NODE1.json) | `preflight_membw.sh`; est `45 min` |
| 11 | `CPU-24T-Node` | `handoffs/active/model-evaluation-queue.md#aab489cfc8643be1` | [model-evaluation-queue.md:31](../../handoffs/active/model-evaluation-queue.md#L31) | 32 | [episode.py](../../scripts/experiments/planning_depth/episode.py), [native.py](../../scripts/experiments/planning_depth/native.py) | — | `preflight_membw.sh` |

---

## 4. Batch 3: Post-`v11` Live-Stack Drain Queue (`13` Open Inference `READY-TO-RUN` + `12` Staged Riders)

### Pre-Drain Gate Checklist (Post-`v11` Live Stack)
1. Operator ratifies `v11` promotion (`rowprefix-v11-` hold lifted), `orchestrator_stack.py` is up on `:8070/:8074/:8080/:8083`, and `stack_change_pipeline.py check` passes.
2. Flip `ORCHESTRATOR_GRAMMAR_LLGUIDANCE=1` at promotion (keep `ORCHESTRATOR_TURN1_GRAMMAR=0` per D2); verify `llama_log_retention.py` (`W-32`) is active.
3. Run `TE-pilot` (`20` items) before full `TE-5` (`UFH-13`, frozen `thesis_ufh13_manifest/` SHA `1532906b...`), and run `EV-14a` calibration (`core_v2_calibrate.py`) + `EV-JUDGE-FPR-1` (`judge_fpr_audit.py`).

### 3A. Open Inference `READY-TO-RUN` (`13` items)

| # | Box ID | Owning Handoff | Rank | Runner / Script / Patch | Brief / Receipt | Notes |
|---:|---|---|---:|---|---|---|
| 1 | `CM-COMPACT` | [harness-program.md:269](../../handoffs/active/harness-program.md#L269) | 12 | [measure_cm_compact_tokens.py](../../repos/epyc-orchestrator/scripts/benchmark/codemode_ab/measure_cm_compact_tokens.py), [run_probe.py](../../repos/epyc-orchestrator/scripts/benchmark/codemode_ab/run_probe.py), (+2 more) | [CM-COMPACT.md](../../handoffs/active/briefs/CM-COMPACT.md), [CM3-AND-CMCOMPACT-STEP1.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CM3-AND-CMCOMPACT-STEP1.json) | - [ ] **CM-COMPACT — compact code-mode prompt A/B (intake-2789).** Step 1 (no inference): prompt tok |
| 2 | `CT-21` | [harness-program.md:328](../../handoffs/active/harness-program.md#L328) | 12 | [ct21_architect_arms.py](../../repos/epyc-orchestrator/scripts/security/ct21_architect_arms.py), [orch_dec01_ct12_ct21.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_ct12_ct21.patch) | [CT-21.md](../../handoffs/active/briefs/CT-21.md), [CT12-NEUTRALISER-AND-CT21.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CT12-NEUTRALISER-AND-CT21.json) | - [ ] **CT-21 - Architect-only boundary sentence trial (DP-G ruling 2026-10-22).** Architect-only bo |
| 3 | `REPL-EMB-2.12` | [harness-program.md:453](../../handoffs/active/harness-program.md#L453) | 12 | [repl_emb_eval.py](../../repos/epyc-orchestrator/scripts/benchmark/repl_emb_eval.py) | [REPL-EMB-2.12.md](../../handoffs/active/briefs/REPL-EMB-2.12.md) | - [ ] **REPL-EMB-2.12 - EG2 throughput, decode interference and memory in the v11 full-stack window. |
| 4 | `REPL-EMB-2.8` | [harness-program.md:441](../../handoffs/active/harness-program.md#L441) | 12 | [repl_emb_eval.py](../../repos/epyc-orchestrator/scripts/benchmark/repl_emb_eval.py) | [REPL-EMB-2.8.md](../../handoffs/active/briefs/REPL-EMB-2.8.md) | - [ ] **REPL-EMB-2.8 — re-check the 2.2 verdict on real REPL traces (opened 2026-10-20 with the oper |
| 5 | `REPL-EMB-R5` | [harness-program.md:469](../../handoffs/active/harness-program.md#L469) | 12 | [repl_emb_eval.py](../../repos/epyc-orchestrator/scripts/benchmark/repl_emb_eval.py) | [REPL-EMB-R5.md](../../handoffs/active/briefs/REPL-EMB-R5.md) | - [ ] **REPL-EMB-R5 - re-calibrate every similarity threshold tuned on BGE cosines.** First measure  |
| 6 | `UFH14-B-8` | [harness-program.md:198](../../handoffs/active/harness-program.md#L198) | 12 | [s4_omega_ab.py](../../repos/epyc-orchestrator/scripts/benchmark/s4_omega_ab.py) | [UFH14-B-8.md](../../handoffs/active/briefs/UFH14-B-8.md) | - [ ] **UFH14-B-8** **Run the repaired RTE-Prefix live A/B and semantic gate** under a granted infer |
| 7 | `UFH14-B1g` | [harness-program.md:664](../../handoffs/active/harness-program.md#L664) | 12 | [feature_validation.py](../../repos/epyc-orchestrator/scripts/benchmark/feature_validation.py) | [UFH14-B1g.md](../../handoffs/active/briefs/UFH14-B1g.md) | - [ ] **UFH14-B1g — enable decision for `repl_answer_force` (F2).** (filed 2026-10-04, workspace-ec; |
| 8 | `EV-14a` | [eval-tower-program.md:121](../../handoffs/active/eval-tower-program.md#L121) | 81 | [core_v2_calibrate.py](../../repos/epyc-orchestrator/scripts/autopilot/core_v2_calibrate.py) | [EV-14A-14B-RESOLUTION-BAND.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/EV-14A-14B-RESOLUTION-BAND.json) | - [ ] **EV-14a — Measure a per-suite resolution band using the instrument we already have.** Run |
| 9 | `EV-JUDGE-FPR-1` | [eval-tower-program.md:289](../../handoffs/active/eval-tower-program.md#L289) | 81 | [judge_fpr_audit.py](../../repos/epyc-orchestrator/scripts/benchmark/judge_fpr_audit.py) | [EV-JUDGE-FPR-1.md](../../handoffs/active/briefs/EV-JUDGE-FPR-1.md) | - [ ] **EV-JUDGE-FPR-1** [inference] Audit the LLM judges for exploitable false positives before any |
| 10 | `DCP-9a` | [context-and-token-economy.md:98](../../handoffs/active/context-and-token-economy.md#L98) | 86 | [dcp9a_cache_trajectory.py](../../scripts/dev_harness/dcp9a_cache_trajectory.py) | — | - [ ] **DCP-9a — Compute the Eq.-4 quantities over the existing Claude Code journals** (do now, zero |
| 11 | `TD-29.M4` | [routing-program.md:416](../../handoffs/active/routing-program.md#L416) | 149 | [td29_m4_paired_cache.py](../../repos/epyc-orchestrator/scripts/bench/td29_m4_paired_cache.py) | — | - [ ] **TD-29.M4 — Confirm prompt-prefix cache reuse between the tool call and the typed call.** Che |
| 12 | `TE-5` | [thesis-experiment-orchestrator-vs-strongest-model.md:131](../../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md#L131) | 152 | [run_thesis.py](../../repos/epyc-inference-research/scripts/benchmark/thesis_ufh13/run_thesis.py) | — | - [ ] **TE-5 — run (inference; coordinated window; the main session runs it).** |
| 13 | `TE-pilot` | [thesis-experiment-orchestrator-vs-strongest-model.md:82](../../handoffs/active/thesis-experiment-orchestrator-vs-strongest-model.md#L82) | 152 | [run_thesis.py](../../repos/epyc-inference-research/scripts/benchmark/thesis_ufh13/run_thesis.py) | — | - [ ] **TE-pilot — measure the A2 escalation rate before the full window.** Run `pilot 20` on non-su |

### 3B. Staged Non-Inference / `needs-owner` Live-Stack Riders (`12` items from `c26-campaign-20261130`)

These items have offline code/tests verified in `c26-campaign-20261130/` and await live-stack execution once `v11` / AutoPilot relaunches (kept outside the `422` open `inference` matrix):

| # | Box ID | Class / State | Handoff | Runner / Patch | Staged Receipt | Status |
|---:|---|---|---|---|---|---|
| 1 | `AP-ALFWORLD-SUITE` | `non-inference` / `open` | [autopilot-program.md:36](../../handoffs/active/autopilot-program.md#L36) | [ap_alfworld_suite.py](../../repos/epyc-inference-research/scripts/benchmark/ap_alfworld_suite.py), [alfworld_suite.py](../../repos/epyc-orchestrator/scripts/autopilot/alfworld_suite.py), (+3 more) | [AP-ALFWORLD-SUITE-NONINF.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/AP-ALFWORLD-SUITE-NONINF.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 2 | `AP-DGM-PROV` | `non-inference` / `open` | [autopilot-program.md:317](../../handoffs/active/autopilot-program.md#L317) | [experiment_journal.py](../../repos/epyc-orchestrator/scripts/autopilot/experiment_journal.py), [orch_dec01_ap_dgm_prov.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_ap_dgm_prov.patch) | [AP-DGM-PROV-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/AP-DGM-PROV-PREP.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 3 | `AP-DGM-SEL` | `operator-decision` / `open` | [autopilot-program.md:323](../../handoffs/active/autopilot-program.md#L323) | [ap_dgm_sel_replay.py](../../repos/epyc-inference-research/scripts/benchmark/ap_dgm_sel_replay.py), [selector_replay.py](../../scripts/research/selector_replay.py), (+1 more) | [AP-DGM-SEL-REPLAY.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/AP-DGM-SEL-REPLAY.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 4 | `CJ-16` | `inference` / `needs-owner` | [benchmark-suites.md:542](../../handoffs/active/benchmark-suites.md#L542) | [cj16_local_cascade_shadow.py](../../repos/epyc-inference-research/scripts/benchmark/cj16_local_cascade_shadow.py), [res_dec01_cj16_local_cascade_shadow.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/res_dec01_cj16_local_cascade_shadow.patch) | [CJ16-LOCAL-CASCADE-SHADOW-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CJ16-LOCAL-CASCADE-SHADOW-PREP.json) | `READY_NON_INFERENCE_CODE_COMPLETE` |
| 5 | `CM-4` | `non-inference` / `open` | [harness-program.md:286](../../handoffs/active/harness-program.md#L286) | [cm4_eval.py](../../repos/epyc-orchestrator/scripts/benchmark/codemode_ab/cm4_eval.py) | [CM4-CLASSIFIER-HELPERS-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CM4-CLASSIFIER-HELPERS-PREP.json) | `prepared_disjoint_code_and_tests` |
| 6 | `DATAFILTER-8B-PREP` | `non-inference` / `open` | [harness-program.md:22](../../handoffs/active/harness-program.md#L22) | [datafilter_8b_prep.py](../../repos/epyc-inference-research/scripts/analysis/datafilter_8b_prep.py), [res_dec01_datafilter_8b_prep.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/res_dec01_datafilter_8b_prep.patch) | [DATAFILTER-8B-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/DATAFILTER-8B-PREP.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 7 | `D-c1` | `inference` / `needs-owner` | [memory-program.md:214](../../handoffs/active/memory-program.md#L214) | — | [DC1-CODELOG-RESUME-TELEMETRY.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/DC1-CODELOG-RESUME-TELEMETRY.json) | `IMPLEMENTED_AND_VERIFIED_ON_ISOLATED_BRANC` |
| 8 | `EV-31` | `non-inference` / `open` | [eval-tower-program.md:98](../../handoffs/active/eval-tower-program.md#L98) | [res_dec01_ev31_cross_fleet.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/res_dec01_ev31_cross_fleet.patch) | [EV31-CROSS-FLEET-SCHEDULER.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/EV31-CROSS-FLEET-SCHEDULER.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 9 | `HIL-15b` | `non-inference` / `open` | [harness-program.md:354](../../handoffs/active/harness-program.md#L354) | [hil15b_hard_tool_tasks.py](../../repos/epyc-inference-research/scripts/benchmark/hil15b_hard_tool_tasks.py), [hil15b_v2_make_tasks.py](../../repos/epyc-orchestrator/scripts/trace/hil15b_v2_make_tasks.py), (+2 more) | [HIL15B-HARD-TOOL-TASKS-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/HIL15B-HARD-TOOL-TASKS-PREP.json) | `READY_NON_INFERENCE_CODE_COMPLETE` |
| 10 | `MEM-DSWAP-BIAS-AUDIT-1` | `non-inference` / `open` | [memory-program.md:199](../../handoffs/active/memory-program.md#L199) | — | [MEM-DSWAP-BIAS-AUDIT-1.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/MEM-DSWAP-BIAS-AUDIT-1.json) | `PARTIAL_MEMRL_DSWAP_LANDED_MEMT_GGUF_NOT_C` |
| 11 | `SEQ-SHINKA-1` | `operator-decision` / `open` | [autopilot-program.md:779](../../handoffs/active/autopilot-program.md#L779) | [orch_dec01_seq_shinka1.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_seq_shinka1.patch) | [SEQ-SHINKA-1-NONINF.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/SEQ-SHINKA-1-NONINF.json) | `COMMITTED_IN_WORKTREE_AND_VERIFIED` |
| 12 | `UTM-P1a.3` | `non-inference` / `needs-owner` | [memory-program.md:311](../../handoffs/active/memory-program.md#L311) | [orch_dec01_utm_p1a3.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_utm_p1a3.patch) | [UTM-P1A3-PAIRED-RUNS.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/UTM-P1A3-PAIRED-RUNS.json) | `PASS_CODE_READY_INFERENCE_GATED` |

---

## 5. Batch 4: `NEEDS-REPUBLISH` / `FAILED` / `UNFILED-ENDED` Queue Triage

### 4A. Open Inference Boxes Requiring Republish / Repair (`5`)

| Box ID | Bucket | Handoff | Reason | Runner / Receipt |
|---|---|---|---|---|
| `AK-ASM-T1-SPILL-R3` | `MI210-solo` | [autokernel-loop.md:213](../../handoffs/active/autokernel-loop.md#L213) | `text:republish` | — |
| `CS-8.STT5` | `CPU-24T-Node` | [speech-and-multimodal.md:230](../../handoffs/active/speech-and-multimodal.md#L230) | `queue_status:NEEDS-REPUBLISH` | [stt5_crisp_runtime_probe.py](../../scripts/speech/stt5_crisp_runtime_probe.py), [STT5-OFFLINE-WER-QUALIFICATION.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/STT5-OFFLINE-WER-QUALIFICATION.json) |
| `EVL-EVALPERF` | `CPU-24T-Node` | [model-evaluation-queue.md:35](../../handoffs/active/model-evaluation-queue.md#L35) | `queue_status:NEEDS-REPUBLISH` | [evalperf_endpoint.py](../../scripts/experiments/evalperf_endpoint.py) |
| `HIL-LB1a` | `Live-Stack-Required` | [harness-program.md:376](../../handoffs/active/harness-program.md#L376) | `brief:stale` | — |
| `HPR-REPUBLISH-RUN15` | `CPU-24T-Node` | [kv-cache-program.md:750](../../handoffs/active/kv-cache-program.md#L750) | `text:republish` | — |

### 4B. Live `rowflow` Queue Triage (`queue_status.py` as of `2026-12-01T20:09Z`)

- **`KEEPER-STALE`:** `KEEPER-STALE deployed=a1e8f9edc head=e5a6595f1 (528 lines differ)` (needs D9-ack deploy sync when convenient).
- **`NEEDS-REPUBLISH` (`3`):**
  - `evalperf-twoarm-cpu-20261119` (owner `handoff-ernie-image-turbo-evaluation`, shape `quarter`, rank `65.0`, task `handoffs/active/model-evaluation-queue.md:EVL-EVALPERF`) — needs-dryrun, no smoke queued: the keeper never smokes it; owner re-runs publish_row.py <spec.json>
  - `inf22-m4-q38-recipe-r5-20261104` (owner `codex-inf22-m4`, shape `host`, rank `100.0`, task `handoffs/active/mi210-serving-program.md:M4-Q38-RECIPE-COMPARISON`) — needs-dryrun, no smoke queued: the keeper never smokes it; owner re-runs publish_row.py <spec.json>
  - `stt5-voxtral-public-parity-r1-20261119` (owner `handoff-stt5`, shape `sub-quarter`, rank `100.0`, task `speech-and-multimodal.md:CS-8.STT5`) — needs-dryrun, no smoke queued: the keeper never smokes it; owner re-runs publish_row.py <spec.json>
- **`FAILED` (`4`):**
  - `kpf50-child-evidence-main-impact-20261104-r2` (owner `h-kvfork`, shape `host`, task `handoffs/active/kv-cache-program.md:KPF-50.CHILD-EVIDENCE-OUTPUT`) — `launcher /mnt/raid0/llm/tmp/heterogeneous-slot-fabric-residency/impact6/r2/launch.sh missing`
  - `lsa-native-27b-screen-final-20261104` (owner `lsa-screen`, shape `gpu`, task `long-context-program.md:LSA-SCREEN-1`) — `launcher /mnt/raid0/llm/tmp/rope-ctx-assessment/lsa-screen-20261103/critical-compute-20261104/native-27b-screen-final/launch.sh missing`
  - `lsa-native-reason-probe-20261104` (owner `lsa-screen`, shape `gpu`, task `long-context-program.md:LSA-SCREEN-1`) — `launcher /mnt/raid0/llm/tmp/rope-ctx-assessment/lsa-screen-20261103/critical-compute-20261104/reason-probe-20261104/launch.sh missing`
  - `yarn-e1-dca-pair-gpu-20261102-v1` (owner `yarn`, shape `gpu`, task `long-context-program.md:YARN-DCA-E1`) — `launcher /mnt/raid0/llm/tmp/yarn/dca-entry/launcher.entry.DRAFT.sh missing`
- **`NOT-A-ROW` (`1`):**
  - `refactor-c6-cpu-build-729599d69-20261030` (owner `refactor`, task `engineering-hygiene-backlog.md`) — not an epyc.row.v3 row (schema='c6.store-build-calendar-row.proposal.v1'); the keeper ignores it - owner publishes it via rowflow/publish_row.py
- **`PARKED/BLOCKED` (`21` legacy `STOP`-flagged rows):** `1` `autokernel` (`ak-ea-pool-screen-gpu-20261122-r6`), `1` `lsa-screen` (`lsa-native-c5-gitnexus-targeted-v2-20261104`), and `19` Nov 4-5 `kv-cache-program` (`kpf*`/`hsf3*`/`kvu*`) rows — triage for `WITHDRAWN`/`SUPERSEDED` cleanup.

### 4C. `UNFILED-ENDED` Reconciliation (`18` rows awaiting `file_result.py`)

| Row ID | Owner | Shape | rc / Reason | Handoff Task |
|---|---|---|---:|---|
| `ak-asm-t1-spill-iso-gpu-20261122` | `autokernel` | `gpu` | `rc=0` (`complete`) | `autokernel-loop.md:AK-ASM-T1-SPILL-R3` |
| `ak-cpu-aa-calibration-q-c18-20261123-r3` | `autokernel` | `quarter` | `rc=75` (`stopped`) | `autokernel-loop.md:AK-CPU-AA-CALIB-Q-C18` |
| `ak-opperf-cal-27b-gpu-20261125-r3` | `autokernel` | `gpu-q3` | `rc=75` (`partial-native-stopped`) | `autokernel-loop.md:RSL-R6-OPPERF-CAL-27B-GPU` |
| `ak-q38fn-cpu-hostdepth-gate-20261125-r3` | `codex-v11-campaign-checks` | `quarter` | `rc=0` (`direct-run`) | `autokernel-loop.md:Q38FN-CPU-HOST-DEPTH-1` |
| `c23-qsa-score-serving-readiness-20261129` | `codex-ni-main` | `host` | `rc=0` (`complete`) | `kernel-champion-and-promotion.md:C23-QSA-SCORE-SERVING-READINESS` |
| `c6-admission-live-proof-r15` | `autokernel` | `gpu` | `rc=0` (`complete`) | `rocm-kernel-authoring.md:INF48-C6-CONTROLLER-PROOF` |
| `ch24-c13-cpu-debug-watch-20261118` | `v11-promotion-checklist` | `quarter` | `rc=1` (`job-rc-1:exited`) | `v11-promotion-checklist.md:CH-24` |
| `codexni-ap-w66-preserve-pfxc-summary-1-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `autopilot-program.md:AP-W66-PRESERVE-QUALITY` |
| `codexni-ap-w66-preserve-pfxc-summary-2-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `autopilot-program.md:AP-W66-PRESERVE-QUALITY` |
| `codexni-ap-w66-preserve-w66-repair-1-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `autopilot-program.md:AP-W66-PRESERVE-QUALITY` |
| `codexni-ap-w66-preserve-w66-repair-2-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `autopilot-program.md:AP-W66-PRESERVE-QUALITY` |
| `codexni-mmid-n10-calibration-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `kernel-champion-and-promotion.md:MMID-HELPER-N10-GATE` |
| `codexni-mmid-n10-heldout-a3b-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `kernel-champion-and-promotion.md:MMID-HELPER-N10-GATE` |
| `codexni-mmid-n10-heldout-q38fn-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `kernel-champion-and-promotion.md:MMID-HELPER-N10-GATE` |
| `codexni-mmid-n10-prefill-20261128-r2` | `codexni` | `gpu-q3` | `rc=0` (`direct-run`) | `kernel-champion-and-promotion.md:MMID-HELPER-N10-GATE` |
| `dripreview15-resume-20261119` | `handoff-episodic-memory-integrity` | `quarter` | `rc=0` (`complete`) | `memory-program.md:D-RI-PREVIEW-1.2` |
| `rka-a3b-router-wide-gpu-20261121-r3` | `autokernel` | `gpu-q3` | `rc=0` (`complete`) | `handoffs/active/autokernel-loop.md:RKA-A3B-ROUTER-WIDE` |
| `vidya-r18d-aa-27b-20261124-r2` | `autokernel` | `gpu-q3` | `rc=75` (`stopped`) | `handoffs/active/vidya-belief-substrate-program.md:VB-AK-R18D-AA-WIRE` |

---

## 6. Batch 5: Top 20 High-ROI `NEEDS-PREP` Non-Inference Targets (Wave 2+ Feed)

Ranked by campaign alignment (`P1`–`P3`), existing partial `c26-campaign-20261130/` receipts/patches, existing `briefs/*.md`, immediate compute unblocking, and `backlog-priority.json` rank. Building launchers/harnesses/manifests for these targets requires **zero inference / zero GPU**.

| Rank | Box ID | Bucket | ROI | Handoff | Existing Assets (`brief` / `c26` / `.patch`) | What Prep Is Needed |
|---:|---|---|---:|---|---|---|
| 1 | `RUS-3` | `Live-Stack-Required` | `148` | [harness-program.md:208](../../handoffs/active/harness-program.md#L208) | [RUS-3.md](../../handoffs/active/briefs/RUS-3.md), [HEAD-2TEST-FIX-AND-RUS3-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/HEAD-2TEST-FIX-AND-RUS3-PREP.json), (+1 more) | - [ ] **RUS-3 — Repeated-sample run to measure within-question trace-length agreement (needs an inference window).** Run K>=4 |
| 2 | `UFH14-TOOLS-1` | `Live-Stack-Required` | `148` | [harness-program.md:616](../../handoffs/active/harness-program.md#L616) | [UFH14-TOOLS-1.md](../../handoffs/active/briefs/UFH14-TOOLS-1.md), [UFH14-TOOLS-1-AUDIT-AND-CAP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/UFH14-TOOLS-1-AUDIT-AND-CAP.json), (+1 more) | - [ ] **UFH14-TOOLS-1 — Count and cap the model-visible tool surface per role (intake-2565#record).** Enumerate what each rol |
| 3 | `HSF-2` | `CPU-24T-Node` | `120` | [kv-cache-program.md:476](../../handoffs/active/kv-cache-program.md#L476) | [HSF-2.md](../../handoffs/active/briefs/HSF-2.md) | - [ ] **HSF-2 — Add `--metrics` to CPU llama-server launch argv in the next stack-change package.** Today it is set |
| 4 | `KPF-DASC-INT8-CKPT-SMOKE` | `MI210-solo` | `120` | [kv-cache-program.md:88](../../handoffs/active/kv-cache-program.md#L88) | [KPF-DASC-INT8-CKPT-SMOKE.md](../../handoffs/active/briefs/KPF-DASC-INT8-CKPT-SMOKE.md) | - [ ] **KPF-DASC-INT8-CKPT-SMOKE** [inference] Implement ~150-LOC `DASC` (`W_max=64`) + BF16/INT8 GDN checkpoint compression  |
| 5 | `KPF-PRESSURE-RESTORE-27B-PEER-GATE` | `MI210-solo` | `120` | [kv-cache-program.md:756](../../handoffs/active/kv-cache-program.md#L756) | [KPF-PRESSURE-RESTORE-27B-PEER-GATE.md](../../handoffs/active/briefs/KPF-PRESSURE-RESTORE-27B-PEER-GATE.md) | - [ ] **KPF-PRESSURE-RESTORE-27B-PEER-GATE** [inference] Compare isolated C22 idle-cache recovery with the incumbent on the 2 |
| 6 | `AKX-ALL-32` | `MI210-solo` | `115` | [autokernel-akx-program.md:113](../../handoffs/active/autokernel-akx-program.md#L113) | [AKX-ALL-32-CROSS-LANE-EMITTER.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/AKX-ALL-32-CROSS-LANE-EMITTER.json) | - [ ] **AKX-ALL-32** cross-lane quality gate so low-bit (ppl_contract) keeps can reach the global champion |
| 7 | `C22-SIGNED-SERVING-MATRIX` | `CPU-24T-Node` | `113` | [kernel-champion-and-promotion.md:206](../../handoffs/active/kernel-champion-and-promotion.md#L206) | [C22-SIGNED-SERVING-MATRIX.md](../../handoffs/active/briefs/C22-SIGNED-SERVING-MATRIX.md) | - [ ] **C22-SIGNED-SERVING-MATRIX** [inference] Complete the signed M1–M5 experimental serving-shape comparisons on the bound |
| 8 | `AK-CPU-KSHIFT-1` | `CPU-24T-Node` | `113` | [autokernel-loop.md:468](../../handoffs/active/autokernel-loop.md#L468) | [AK-CPU-KSHIFT-1.md](../../handoffs/active/briefs/AK-CPU-KSHIFT-1.md) | - [ ] **AK-CPU-KSHIFT-1** [inference] Pilot a KernelShift-format benchmark task for the AutoKernel CPU lane on Zen 5 (intake- |
| 9 | `AK-GATE-HELD-DECLS-1` | `CPU-24T-Node` | `113` | [autokernel-loop.md:506](../../handoffs/active/autokernel-loop.md#L506) | [AK-GATE-HELD-DECLS-1.md](../../handoffs/active/briefs/AK-GATE-HELD-DECLS-1.md) | - [ ] **AK-GATE-HELD-DECLS-1** [inference] Generate the held gate rows from their declarations with ak_gate / mk_ak_row gate  |
| 10 | `CT-12` | `Live-Stack-Required` | `108` | [harness-program.md:316](../../handoffs/active/harness-program.md#L316) | [CT12-NEUTRALISER-AND-CT21.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CT12-NEUTRALISER-AND-CT21.json), [orch_dec01_ct12_ct21.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_ct12_ct21.patch) | - [ ] **CT-12 — Special-token injection through llama-server, probe then fix path (intake-2118#record).** At dd3d9721c chat t |
| 11 | `INK2-MEAS-2` | `CPU-24T-Node` | `105` | [model-evaluation-queue.md:118](../../handoffs/active/model-evaluation-queue.md#L118) | [INK2-MEAS-2.md](../../handoffs/active/briefs/INK2-MEAS-2.md) | - [ ] **INK2-MEAS-2** [inference] CPU quarter (q0-q2): AtomicChat Inkling-2-Mini AD-IQ4_XS and AD-IQ3_S vs ggml-org IQ4_NL, t |
| 12 | `AP-72` | `Live-Stack-Required` | `90` | [autopilot-program.md:309](../../handoffs/active/autopilot-program.md#L309) | [AP72-SPEED-CEILINGS-C27R5-SYNC.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/AP72-SPEED-CEILINGS-C27R5-SYNC.json), [orch_dec01_ap72_speed_ceilings_sync.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_ap72_speed_ceilings_sync.patch) | - [ ] **AP-72 (S3-AP-10) — metric-event physicality bound in SafetyGate.** A trial whose reported |
| 13 | `EV-16` | `Live-Stack-Required` | `90` | [eval-tower-program.md:212](../../handoffs/active/eval-tower-program.md#L212) | [EV16-JUDGE-VALIDITY-GATE.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/EV16-JUDGE-VALIDITY-GATE.json), [P41-AND-EV16-JUDGE-VALIDITY.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/P41-AND-EV16-JUDGE-VALIDITY.json), (+2 more) | - [ ] **EV-16 (S3-EV-02) — judge-validity gate before AUTOPILOT_RUBRIC_JUDGE_ROLES is enabled for any run |
| 14 | `CF-3c` | `Live-Stack-Required` | `90` | [context-and-token-economy.md:32](../../handoffs/active/context-and-token-economy.md#L32) | [CF3C-COMPACTION-TELEMETRY-SINK.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CF3C-COMPACTION-TELEMETRY-SINK.json), [orch_dec01_cf3c_telemetry.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_cf3c_telemetry.patch) | - [ ] **CF-3c live quality-monitor validation**: validate `CompactionQualityMonitor` on real traffic/telemetry. The class sca |
| 15 | `DCP-6` | `Live-Stack-Required` | `90` | [context-and-token-economy.md:95](../../handoffs/active/context-and-token-economy.md#L95) | [BEP2-DCP6-GATES-NONINF.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/BEP2-DCP6-GATES-NONINF.json), [DCP6-SEED-TELEMETRY-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/DCP6-SEED-TELEMETRY-PREP.json), (+2 more) | - [ ] **DCP-6 — Eval.** Measure on a delegation-heavy workload: prefill tokens, end-to-end latency, top-up count, bundle-buil |
| 16 | `TD-33` | `Live-Stack-Required` | `90` | [routing-program.md:86](../../handoffs/active/routing-program.md#L86) | [CM5-HANDLES-AND-TD33-AFFINITY.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/CM5-HANDLES-AND-TD33-AFFINITY.json), [orch_dec01_cm5_td33.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_cm5_td33.patch) | - [ ] **TD-33** **Prompt-cache-aware routing reward term** — add a `cache_affinity_bonus` (+ cold re-prefill penalty) favorin |
| 17 | `CM-2` | `Live-Stack-Required` | `88` | [harness-program.md:277](../../handoffs/active/harness-program.md#L277) | [CM-2.md](../../handoffs/active/briefs/CM-2.md) | - [ ] **CM-2 — Progressive tool discovery in the REPL (search over tool names plus on-demand schemas).** After the CODEMODE-A |
| 18 | `POST1129-CPU-REBASELINE` | `CPU-96T-Full` | `88` | [cpu-decode-roofline-program.md:62](../../handoffs/active/cpu-decode-roofline-program.md#L62) | — | - [ ] **POST1129-CPU-REBASELINE** [inference] [decision-grade] Re-baseline production CPU models (`Q38FN` UD-IQ4_XS, `Qwen3.6 |
| 19 | `BEP-2` | `CPU-24T-Node` | `85` | [autopilot-program.md:544](../../handoffs/active/autopilot-program.md#L544) | [BEP2-DCP6-GATES-NONINF.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/BEP2-DCP6-GATES-NONINF.json), [orch_dec01_bep2_dcp6.patch](../../repos/epyc-inference-research/data/c26-campaign-20261130/orch_dec01_bep2_dcp6.patch) | - [ ] **BEP-2 / J8 — CPU latency A/B for the legacy structured patchset path.** Head-to-head bench: batch-edit mode vs interl |
| 20 | `GPU-27B-SKINNY-SPLITK-DETERMINISM-1` | `MI210-solo` | `80` | [kv-cache-program.md:434](../../handoffs/active/kv-cache-program.md#L434) | — | - [ ] **GPU-27B-SKINNY-SPLITK-DETERMINISM-1** [inference] Make the 27B MI210 skinny Q8 split-K flush (mmq-q8-skinny.cu f32 un |

### 6b. Newly Readied Wave-2/3 Drivers (`READY-TO-RUN`)

19/20 Top-20 `NEEDS-PREP` items now have launchers (rank 20 `GPU-27B-SKINNY-SPLITK-DETERMINISM-1` intentionally skipped: touches `mmq-q8-skinny.cu`). Staged-lever commands: [TOP20-STAGED-LEVERS-READY-PREP.json](../../repos/epyc-inference-research/data/c26-campaign-20261130/TOP20-STAGED-LEVERS-READY-PREP.json). Live runs need `WINDOW_CONFIRMED=1`.

| Driver | Box(es) |
|---|---|
| [rus3_driver.py](../../repos/epyc-inference-research/scripts/analysis/rus3_driver.py) | RUS-3 |
| [ufh14_tools1_ab_driver.py](../../repos/epyc-inference-research/scripts/benchmark/ufh14_tools1_ab_driver.py) | UFH14-TOOLS-1 |
| [ct12_escaped_cost_probe.py](../../repos/epyc-inference-research/scripts/benchmark/ct12_escaped_cost_probe.py) | CT-12 |
| [hsf2_cpu_metrics_launcher.py](../../repos/epyc-inference-research/scripts/benchmark/hsf2_cpu_metrics_launcher.py) | HSF-2 |
| [akx_all32_cross_lane_runner.py](../../repos/epyc-inference-research/scripts/benchmark/akx_all32_cross_lane_runner.py) | AKX-ALL-32 |
| [ak_cpu_kshift1_bench.py](../../repos/epyc-inference-research/scripts/benchmark/ak_cpu_kshift1_bench.py) | AK-CPU-KSHIFT-1 |
| [kpf_pressure_restore_27b_peer_gate.py](../../repos/epyc-inference-research/scripts/benchmark/kpf_pressure_restore_27b_peer_gate.py) | KPF-PRESSURE-RESTORE-27B-PEER-GATE |
| [c22_signed_serving_matrix.py](../../repos/epyc-inference-research/scripts/benchmark/c22_signed_serving_matrix.py) | C22-SIGNED-SERVING-MATRIX |
| [ink2_inkblot_art_audit.py](../../repos/epyc-inference-research/scripts/benchmark/ink2_inkblot_art_audit.py) | INK2 inkblot art audit |
| [kpf_dasc_int8_ckpt_sim.py](../../repos/epyc-inference-research/scripts/benchmark/kpf_dasc_int8_ckpt_sim.py) | KPF-DASC-INT8-CKPT-SMOKE |
| [post1129_cpu_rebaseline_driver.py](../../repos/epyc-inference-research/scripts/benchmark/post1129_cpu_rebaseline_driver.py) | POST1129-CPU-REBASELINE |
| [ink2_meas2_cpu_quarter_driver.py](../../repos/epyc-inference-research/scripts/benchmark/ink2_meas2_cpu_quarter_driver.py) | INK2-MEAS-2 |
| [cm2_progressive_tool_discovery_ab.py](../../repos/epyc-inference-research/scripts/benchmark/cm2_progressive_tool_discovery_ab.py) | CM-2 |
| [top20_staged_levers_runner.py](../../repos/epyc-inference-research/scripts/benchmark/top20_staged_levers_runner.py) | AP-72, EV-16, CF-3c, DCP-6, TD-33, BEP-2 |

---

## 7. Held / Blocked Inventory Summary (`40` Open Inference Boxes)

- **`v11-promotion-checklist.md` (`7`):** `CH-18`, `CH-24`, `FD-OFF-PROD`, `V11-122-GATE`, `V11-122-PROMOTE-FLAG`, `V11-MI210-PREFILL-RUNBOOK`, `V6R-4a` (operator gate `rowprefix-v11-`).
- **`holds.yaml` `dispatch-stack-lifecycle-program` (`5`):** `SCG-SPEECH-OMP-PASSIVE`, `SEC-ART-POST-f`, `SEC-EXEC-POST-e3`, `SSU-F16`, `stack-lifecycle-program.md#ecebdf85d71eaaf9`.
- **Hardware / Asset / Gate Blocked (`28`):** Includes `2nd MI210` (`CS-7`, `AK-ASM-H22-Q38FN-2xMI210-S2`, etc.), `WEIGHTS_NOT_STAGED` (`DATAFILTER-8B-SMOKE`), missing trace (`DFLASH2-DRAFT-FLOOR-FUSE`), and unresolved prerequisite gates (`Q38P-1-POST1129` -> `POST1129-CPU-REBASELINE`, `LSA-CPU-SPARSE-REHAB` / `LSA-QUALITY-128K` -> `LSA-QUALITY-32K-REHAB`, `TD29-NATIVE-CANARY-ACTIVATE` -> `V11-122-PROMOTE`). Full per-box blocker details are recorded in [bulk_inference_runbook.json](../../data/bulk_inference_runbook.json).
