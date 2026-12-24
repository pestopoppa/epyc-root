# Stage-3 Synthesis & Action Plan — Dec 24, 2026 (`intake-20261224-dec24`)

**format_version:** `2`
**Run ID:** `intake-20261224-dec24` | **Entries:** `55` new (`intake-4500`..`intake-4554`) + `1` FULL re-encounter upgrade (`intake-3046` `GSQ-RCO-eval`) = **`56` FULL-depth entries** (`17` Wave-0 incl. mid-run `GLM-5.4-Uncensored-GSQ-RCO-GGUF`, `34` Wave-1, `5` Wave-2 -> natural closure at Wave 2 with `0` expands, `0` waivers)
**Canonical Views Grounded Against:** `epyc-root-main@c84f3f5b7` (lane HEAD), `epyc-orchestrator-main@c7e062aff`, `epyc-inference-research-main@478a77892`, `llama.cpp@b50185a54`
**Verification Receipts:** `audit_stage2_quality.py --verify-capabilities` `PASS exit=0` (`report_sha256=8d50b5a53b5b5b22da9c47fa5ac747363b260cc246f0a95a274f37b1d391c5af`, file SHA-256 `cc0383c14fab536f...`), `run_sc76_audit.py` (`24` shards `sonnet --effort medium`) `PASS exit=0` (`1,018/1,018`: `838 entailed`, `180 partial_ok`, `0 not_entailed`, `missing=0`, `duplicates=0`, file SHA-256 `d9f471bacdef4981...`), `validate_intake.py --check-anchors --write-marks` `0` errors across all `56` entries (`1,078/1,078` script-written `anchor_mark`s verified, `intake-4531` properly held `stage1-unverified`).

## Proposed Action Packets (`P1`–`P11`, `20` bounded boxes: `10` `[non-inference]` + `10` `[inference]`)

| Packet | Owner Handoff | Proposed Box ID(s) | Objective & Execution |
|---|---|---|---|
| P1 | `handoffs/active/deepseek-v41-flash-evaluation.md` | DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1, QUANT-RCO-PRIOR-AND-Q38FN-CODER-1, HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 | Evaluate GSQ-RCO low-bit GGUFs for DeepSeek-V4.1-Flash-1214 and 50%-pruned Qwen3.8-Flash-Next-Coder on MI210+EPYC with matched render/grammar hygiene. |
| P2 | `handoffs/active/autokernel-akx-program.md` | AK-GFX90A-REG-DEQUANT-MFMA-1, AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1 | Close MI210 gfx90a register-resident FP16 MFMA dequantization and GSQ-RCO IQ1_M/Q1_0 kernel bottlenecks. |
| P3 | `handoffs/active/cpu-decode-roofline-program.md` | DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1, DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 | Accelerate DeepSeek-V4.1-Flash 552B MoE batch-1 decode and long-context prefill indexing on EPYC 9655 + MI210. |
| P4 | `handoffs/active/long-context-program.md` | QSA-GVR-SELF-SAMPLE-TOPK-1 | Upgrade exact long-context Top-K selection on MI210 wave64 and Zen 5 AVX-512 using self-sampling and fused score gating. |
| P5 | `handoffs/active/speculative-decoding.md` | SPEC-PASTREE-CADDTREE-POLICY-AB-1, SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1 | Upgrade DFlash2 tree speculative decoding and validate inverse-free GDN tree verification on MI210. |
| P6 | `handoffs/active/colab-training-program.md` | COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1, COLAB-DRAFTPORT-QWEN4-PILOT-1 | Test cross-model DraftPort affine DFlash2 reuse on Qwen4-35B-A3B under a tiny Colab budget while reconciling Dec-8 transferability policy. |
| P7 | `handoffs/active/quantization-and-low-bit.md` | KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1 | Eliminate layer-0 and heterogeneous per-layer KV-cache quantization collapse via functional calibration and launch guards. |
| P8 | `handoffs/active/long-context-program.md` | QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1, QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 | Diagnose sparse-attention phase-residue blind spots and retrieval-head failures while gating FlashAdapter-KV and MLI via 0-CU offline screens. |
| P9 | `handoffs/active/long-context-program.md` | KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 | Evaluate training-free Adaptive Top-p (ATP), Value-Norm, and Ada-KV eviction under rigorous question-agnostic and matched-retention controls. |
| P10 | `handoffs/active/routing-program.md` | ORCH-RAMPMETER-SALT-SESSION-GATE-1, ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 | Prevent KV-capacity-driven metastability during agentic bursts and coordinate compaction planning with fail-closed serving calibration. |
| P11 | `handoffs/active/memory-program.md` | MEM-MEMAP-NSI-EXEC-SELECTOR-1, NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 | Upgrade executable procedural memory with MemAP/NSI typed control and characterize 2x MI210 PCIe Gen4 sDMA/chiplet interference. |

### P1 — Evaluate GSQ-RCO low-bit GGUFs for DeepSeek-V4.1-Flash-1214 and 50%-pruned Qwen3.8-Flash-Next-Coder on MI210+EPYC with matched render/grammar hygiene.

- **Owner:** `handoffs/active/deepseek-v41-flash-evaluation.md` | **Execution:** Authorized upon Stage-3 plan approval; non-inference grammar/render work runs immediately on spare cores 24-31 while inference runs schedule on S1/S2.
- **Gap & Change:** DS41F-1214 GSQ-RCO IQ1_M lacks local KLD/T4 holdout and BF16-vs-IQ4_NL Engram measurement; Q38FN-Coder 29.6 GB single-MI210 build is untested; DS41F-1214 parallel tool rendering and PR #32381 Inkling lazy grammar are unverified. -> Run offline KLD/T4 + 2x MI210/-ncmoe placement on DS41F IQ1_M, fold RCO priors into GGUF-RECIPE-REFTRACES + test Q38FN-Coder, and add 20-conversation render diff + PR #32381 grammar + Pier allowlist docs.

#### `DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1` -> `handoffs/active/deepseek-v41-flash-evaluation.md` (`## Tasks`)
- [ ] **DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1** [inference] Download ISTA-DASLab/DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF IQ1_M (121.04 GB) plus Engram-IQ4_NL.gguf (110.60 GB), score offline full-vocab top-k KLD and T4 holdout against native DeepSeek-V4.1-Flash-1214 MXFP4 with an A/A floor plus a BF16/Q8_0 Engram delta arm (explicitly measuring the BF16-vs-IQ4_NL Engram caveat from intake-4500/3046), and benchmark 2x MI210 + -ncmoe placement (blk.25,38,39 on Zen 5, Engram host mmap) vs C26 hybrid at matched np/ctx.
      · done when: KLD/T4 holdout receipt with A/A floor, BF16-vs-IQ4_NL Engram delta, and paired 2x MI210+Zen 5 tg128/pp512 measurements recorded against native 1214 MXFP4.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0a.md research/deep-dives/intake-20261224-dec24/w1a.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

#### `QUANT-RCO-PRIOR-AND-Q38FN-CODER-1` -> `handoffs/active/quantization-and-low-bit.md` (`## Track: iqk-iquant-enablement`)
- [ ] **QUANT-RCO-PRIOR-AND-Q38FN-CODER-1** [inference] Record the cross-model RCO tensor-allocation priors from DS41F (intake-4500) and GLM-5.4 (intake-4515/4546) (gate=up tied per layer, down_exps prioritized above gate/up, last layer highest precision, attn_kv/q_a Q8_0, indexer/compressor/router BF16) into GGUF-RECIPE-REFTRACES, and run load-check plus coder-suite, general-task, and KLD A/B evaluation on the 50% expert-pruned Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF (29.6 GB single-MI210 resident shard + host n-gram shard, intake-4550) versus unpruned GSQ-RCO Q38FN.
      · done when: RCO allocation prior artifact landed, Q38FN-Coder 256-expert load/parity check passes on MI210+Zen 5, and paired coder/general/KLD receipts recorded.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0a.md research/deep-dives/intake-20261224-dec24/w0m.md research/deep-dives/intake-20261224-dec24/w2a.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

#### `HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1` -> `handoffs/active/harness-program.md` (`## Track: qwen-chat-template-evaluation`)
- [ ] **HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1** [non-inference] Add a 20-conversation golden prompt-render diff comparing DeepSeek-V4.1-Flash-1214 encoding/encoding.py (intake-4516, including parallel tool calls and thinking controls) against our llama.cpp chat template, scope/port upstream llama.cpp PR #32381 (intake-4517) lazy Inkling tool-call grammar + llama_grammar_trigger_pattern::find early return, and document Pier's config-derived air-gapped network allowlist pattern (intake-4551/4518) beside bwrap_isolation.py.
      · done when: 20-conversation render-diff test suite, Inkling lazy grammar/early-return unit tests, and air-gapped endpoint allowlist design/test pass targeted pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w1a.md research/deep-dives/intake-20261224-dec24/w2b.md`
      · brief where: `epyc-orchestrator:src/runtime/`

### P2 — Close MI210 gfx90a register-resident FP16 MFMA dequantization and GSQ-RCO IQ1_M/Q1_0 kernel bottlenecks.

- **Owner:** `handoffs/active/autokernel-akx-program.md` | **Execution:** Runs in isolated experimental llama.cpp worktree with TBO parity and rocprofv3 counters; production v13.1 remains frozen.
- **Gap & Change:** exl3.cu routes unpacked weights through LDS rather than direct VGPR-to-FP16-MFMA with issue-first overlap; mmq.cu lacks IQ1_M on gfx90a (hurting both DS41F and GLM-5.4); AVX-512 iqk lacks tiled Q1_0. -> Prototype VGPR-resident + issue-first + preinterleaved FP16 MFMA on gfx90a and add IQ1_M gfx90a MMQ + Q1_0 AVX-512 iqk tiled GEMM.

#### `AK-GFX90A-REG-DEQUANT-MFMA-1` -> `handoffs/active/autokernel-akx-program.md` (`## Track: autokernel-all-devices-all-dimensions`)
- [ ] **AK-GFX90A-REG-DEQUANT-MFMA-1** [inference] Prototype a register-resident FP16 MFMA dequantization variant for EXL3/MXFP4 on MI210 gfx90a combining TensorBridge (intake-4504/4505) and FP6-LLM/TC-FPx (intake-4537) principles: direct VGPR dequant removing decode_lds -> LDS -> ds_read weight expansion, issue-first __builtin_amdgcn_sched_group_barrier VALU/MFMA slice pipelining, and load-time preinterleave for single ds_read_b128 operand feeds (retaining exact default rounding and using AxCore's PyTorch emulator intake-4536 as CPU error oracle for any FP16 encoding-domain scale study).
      · done when: MI210 gfx90a microbenchmark and TBO exactness receipt compare VGPR-resident + issue-first + preinterleaved MFMA against baseline exl3.cu/mmq with rocprofv3 LDS/VALU/MFMA counters.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0i.md research/deep-dives/intake-20261224-dec24/w1n.md`
      · brief where: `epyc-inference-research:scripts/autokernel/`

#### `AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1` -> `handoffs/active/autokernel-akx-program.md` (`## Track: autokernel-all-devices-all-dimensions`)
- [ ] **AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1** [inference] Close the two shared GSQ-RCO kernel gaps affecting both DeepSeek-V4.1-Flash-1214 (intake-4500) and GLM-5.4 (intake-4515/4546): add a gfx90a HIP MMQ (or fused MMID dequant) kernel for GGML_TYPE_IQ1_M (currently mmvq-only in mmq.cu, impacting 63 DS41F IQ2_XXS and 150 GLM-5.4 IQ1_M routed tensors at batch) and add an AVX-512 iqk Q8_K_R8-repacked tiled GEMM path for GGML_TYPE_Q1_0 (currently row-wise ggml_vec_dot_q1_0_q8_0 on 52 DS41F IQ1_S expert tensors).
      · done when: TBO parity passes on both kernels, and paired MI210 batched-MMID + Zen 5 prefill microbenchmarks record speedup and VGPR/occupancy diffs.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0a.md research/deep-dives/intake-20261224-dec24/w0m.md`
      · brief where: `epyc-inference-research:scripts/autokernel/`

### P3 — Accelerate DeepSeek-V4.1-Flash 552B MoE batch-1 decode and long-context prefill indexing on EPYC 9655 + MI210.

- **Owner:** `handoffs/active/cpu-decode-roofline-program.md` | **Execution:** Requires operation-identity check for O(1) epoch-membership and Amdahl >=10% + recall pass before Linear Indexer kernel work.
- **Gap & Change:** CPU/hybrid DS41F lacks O(1) epoch-membership indexer parallelization, NPS4 oracle W1-W8 verification ceilings, and a prefill Amdahl + Linear Indexer/MISA/PIVOT recall screen. -> Port 0-bit-diff O(1) epoch-membership indexer + NPS4 decodebench/oracle ceilings, and run prefill Amdahl profile + 0-GPU Linear Indexer/MISA/PIVOT replay gating an AVX-512/gfx90a port.

#### `DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1` -> `handoffs/active/cpu-decode-roofline-program.md` (`## Track: moe-routing-tap-and-locality-measurement`)
- [ ] **DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1** [inference] Port O(1) epoch-membership indexer parallelization (intake-4501/4520, 0 bit-diff) after operation-identity verification, run an NPS4 routed-byte and expert-union oracle W1/W2/W4/W8 verification ceiling plus 1-second decodebench p05 slow-tail measurement on DeepSeek-V4.1-Flash, keep BF16 gate fusion independently ablated with CPU/GPU cross-device wait profiling, and enforce matched-read/swapped-state negative controls on any MoE surrogate screen.
      · done when: 0 bit-diff ABBA receipt confirms O(1) epoch-membership speedup and publishes NPS4 routed-byte/oracle W1-W8/p05 slow-tail ceiling + BF16 wait breakdown.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0b.md research/deep-dives/intake-20261224-dec24/w1c.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

#### `DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1` -> `handoffs/active/deepseek-v41-flash-evaluation.md` (`## Tasks`)
- [ ] **DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1** [inference] Profile LIGHTNING_INDEXER + TOP_K (+ candidate get_rows) share of DeepSeek-V4.1-Flash prefill wall time at 16K/32K/64K/128K (Amdahl gate), run a 0-GPU offline CPU replay comparing Linear Indexer 64/32-to-1 query-head folding (direct vs refined B in {1024,2048,4096}, intake-4502) alongside MISA head-axis routing (intake-4541) and PIVOT query-group proxy scan (intake-4542), and conditionally prototype LIGHTNING_INDEXER_LINEAR on AVX-512 VNNI and MI210 gfx90a wave64 MFMA with a measured S_min(B) crossover.
      · done when: Prefill Amdahl profile + offline recall/attention-mass replay receipts land; if Amdahl >=10% and recall passes gate, CPU+HIP prototype passes KLD and TTFT ABBA.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0k.md research/deep-dives/intake-20261224-dec24/w1q.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### P4 — Upgrade exact long-context Top-K selection on MI210 wave64 and Zen 5 AVX-512 using self-sampling and fused score gating.

- **Owner:** `handoffs/active/long-context-program.md` | **Execution:** Zero stale-counter/duplicate/missing-index errors and >=5% operator speedup required before serving activation.
- **Gap & Change:** Current exact Top-K performs full-row first passes without dual-rank adaptive self-sampling, nested rescue, or AVX-512 fused score gating / 16-query KV-union gather. -> Extend QSA-GVR-TOPK-1 with dual-rank 256-bin wave64 LDS histogram + stride-s nested rescue on gfx90a and AVX-512 private-histogram score gate + LiteDSA KV-union gather on CPU.

#### `QSA-GVR-SELF-SAMPLE-TOPK-1` -> `handoffs/active/long-context-program.md` (`## Track: yarn-context-extension-research`)
- [ ] **QSA-GVR-SELF-SAMPLE-TOPK-1** [inference] Extend QSA-GVR-TOPK-1 (top-k.cu and ops.cpp) with adaptive dual-rank self-sampling + 256-bin wave64 LDS histogram (intake-4503) and stride-s nested-rescue exact radix front-end (intake-4522) preserving count-before-truncation certification, legacy tie contracts, and graph-replay workspace lifetimes, plus evaluate a CPU AVX-512 private-histogram fused score gate and LiteDSA 16-query KV-union gather (intake-4521) on long DSA/QSA rows.
      · done when: Zero stale-counter/duplicate/missing-index errors on exact Top-K verification; paired MI210 and Zen 5 microbenchmarks confirm >=5% operator latency reduction before end-to-end serving integration.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0c.md research/deep-dives/intake-20261224-dec24/w1d.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### P5 — Upgrade DFlash2 tree speculative decoding and validate inverse-free GDN tree verification on MI210.

- **Owner:** `handoffs/active/speculative-decoding.md` | **Execution:** Non-inference Neumann simulator & converter tests run immediately on CPU; MI210 ABBA schedules on S1.
- **Gap & Change:** LLAMA_DTREE_POLICY=1 pair-scored greedy builder is still opt-in without MI210 C_v(n, ctx) convex CaDDTree stopping, FA mask-byte profiling, GDN Neumann FP32 validation, or speculators-format config import. -> Run paired MI210 ABBA for LLAMA_DTREE_POLICY=1 + CaDDTree stop rule + FA mask profiling + MoE tree tax, verify FP32 Neumann GDN tree walk, and add speculators config remap tests.

#### `SPEC-PASTREE-CADDTREE-POLICY-AB-1` -> `handoffs/active/speculative-decoding.md` (`## Track: dflash2-block-drafter-experimental-build`)
- [ ] **SPEC-PASTREE-CADDTREE-POLICY-AB-1** [inference] Run paired MI210 ABBA on 27B/Qwen4 DFlash2 evaluating our already-implemented LLAMA_DTREE_POLICY=1 pair-scored greedy builder (intake-4507) plus CaDDTree's per-round throughput-optimal stop rule over a measured convex MI210 verification-cost surface C_v(n, ctx) (intake-4528/4554), rocprofv3 the FA verify mask-byte share at 8K/32K/64K for tail-only [N_tree, N_tree] mask eligibility, and fold MoE tree expert-union tax into DS41-VERIFY before enabling trees on MoE targets.
      · done when: MI210 C_v(n, ctx) convex profile, paired greedy/sampled ABBA receipt (clearing W2 CI floor before default promotion), and rocprofv3 FA mask-byte breakdown recorded.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0e.md research/deep-dives/intake-20261224-dec24/w1h.md research/deep-dives/intake-20261224-dec24/w2a.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

#### `SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1` -> `handoffs/active/speculative-decoding.md` (`## Track: dflash2-block-drafter-experimental-build`)
- [ ] **SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1** [non-inference] Implement an FP32 CPU reference simulator comparing PASTree's inverse-free depth-bounded Neumann series U = prod_s(I + N^(2^s))V with gating and S0 term (intake-4507) against our AK-DTREE-2 recurrent GDN tree walk (bit-tolerance verification prior to any HIP wave64 kernel work), and add a read-only design + converter unit test for RedHatAI speculators-format DFlash2 config ingestion (top-level conv/selector keys, aux_hidden_state_layer_ids, nested transformer_layer_config, 2048 non-causal sliding window, intake-4544) in conversion/qwen.py.
      · done when: FP32 Neumann-vs-AK-DTREE-2 equivalence test and speculators-format DFlash2 config-remap unit tests pass targeted pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0e.md research/deep-dives/intake-20261224-dec24/w1r.md`
      · brief where: `epyc-inference-research:scripts/speculative/`

### P6 — Test cross-model DraftPort affine DFlash2 reuse on Qwen4-35B-A3B under a tiny Colab budget while reconciling Dec-8 transferability policy.

- **Owner:** `handoffs/active/colab-training-program.md` | **Execution:** 0-CU packaging/bridge unit tests and explicit operator approval gate the <=2 G4-h Colab G4 run.
- **Gap & Change:** Current DFlash2 exporter forces bias=False and matched widths, lacks a character-end token bridge, and Dec-8 policy assumes 0% cross-checkpoint drafter transferability. -> Land 0-CU affine export contract + reference token bridge + SpecForge calibration hygiene + Dec-8 policy addendum, gating a 0.5-2 G4-h (~7-30 CU) Colab G4 affine pilot on Qwen4-35B-A3B.

#### `COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1** [non-inference] Complete 0-CU offline DraftPort packaging (intake-4508) plus SpecForge target-regenerated calibration hygiene (intake-4545): add an experimental affine-encoder export contract preserving nonzero bias and donor-width output before donor RMSNorm in df2_colab_trainer.py/df2_model.py, implement and unit-test a reference character-end token bridge + deterministic one-hot residual verifier, and record the operator policy addendum distinguishing cheap reusable affine donor bridges from the Dec-8 no-throwaway full-drafter training rule.
      · done when: Affine export contract, character-end token bridge + residual verifier unit tests, and Colab training packaging smoke pass targeted pytest/ruff with 0.0 CU spent.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0l.md research/deep-dives/intake-20261224-dec24/w1h.md`
      · brief where: `epyc-inference-research:scripts/colab_prep/`

#### `COLAB-DRAFTPORT-QWEN4-PILOT-1` -> `handoffs/active/colab-training-program.md` (`## Track: colab-immediate-month1`)
- [ ] **COLAB-DRAFTPORT-QWEN4-PILOT-1** [non-inference] Execute a bounded 0.5-2 G4-h (~7-30 CU, <1.5% of 2,032.77 CU balance) Colab Blackwell G4 affine-only DraftPort pilot (intake-4508) transferring a frozen Qwen3/DFlash2 donor drafter onto released Qwen4-35B-A3B (frozen source & target weights, Drive-checkpointed ridge fit), then validate exported GGUF locally on MI210/EPYC with full-vocab KLD and paired ABBA throughput versus AR and native Qwen4 drafter.
      · done when: Colab G4 affine ridge fit completes within <=2 G4-h (<=30 CU), exports verified GGUF, and local MI210/EPYC KLD + paired ABBA receipt decides GO/NO_GO for cross-checkpoint Qwen4 reuse.
      · gate: COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1        · inputs: `research/deep-dives/intake-20261224-dec24/w0l.md`
      · brief where: `epyc-inference-research:scripts/colab_prep/`

### P7 — Eliminate layer-0 and heterogeneous per-layer KV-cache quantization collapse via functional calibration and launch guards.

- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Execution:** Runs entirely offline on spare CPU cores 24-31 using existing post-RoPE dumps.
- **Gap & Change:** llama-kv-cache.cpp applies one uniform type_k across all layers, kvq_kmean_sim.py lacks KeepL0 parallel-to-mean/random-direction arms and KVTuner Pareto clustering, and Qwen2-family blk.0.attn_k.bias launches lack a KLD guard. -> Run offline CPU functional-calibration + error-direction + KVTuner Pareto sweeps on dumped post-RoPE K, add blk.0.attn_k.bias launch guard, and scope per-layer f16 override.

#### `KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1` -> `handoffs/active/quantization-and-low-bit.md` (`## Track: iqk-iquant-enablement`)
- [ ] **KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1** [non-inference] Run an offline CPU functional-calibration sweep on LLAMA_DUMP_POST_ROPE_KQ_DIR captures (27B full-attention layers and Qwen4-35B-A3B: single-layer f16 K restore in q4_0/q8_0 KV, KeepL0 parallel-to-mean removal and matched-magnitude random-direction control arms in kvq_kmean_sim.py per intake-4510, plus KVTuner Pareto layer-clustering per intake-4529), add a stack-load KLD guard when blk.0.attn_k.bias models launch with -ctk q4_0/q4_1/q5_x, and scope per-layer f16 KV override (whole layer 0 vs K-only) in llama-kv-cache.cpp.
      · done when: Offline functional-calibration + direction-control receipts, KVTuner Pareto layer table, and blk.0.attn_k.bias guard unit test pass targeted pytest/ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0f.md research/deep-dives/intake-20261224-dec24/w1i.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### P8 — Diagnose sparse-attention phase-residue blind spots and retrieval-head failures while gating FlashAdapter-KV and MLI via 0-CU offline screens.

- **Owner:** `handoffs/active/long-context-program.md` | **Execution:** 0-CU screens run immediately on spare CPU cores; phase-residue/head probes schedule on S1/S2 captures.
- **Gap & Change:** INF-59/INF-77 quality gates lack mod-4/mod-8 residue probes, retrieval-head calibration, and R_head compaction recall; neither FlashAdapter-KV cross-layer alignment nor MLI Jaccard overlap has been screened on local captures. -> Add phase-residue + retrieval-head + R_head probes and run 0-CU FAKV-XLAYER-ALIGN and QSA-MLI-XLAYER-OVERLAP screens before authorizing M2 Colab or M3 HIP work.

#### `QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1` -> `handoffs/active/long-context-program.md` (`## Track: yarn-context-extension-research`)
- [ ] **QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1** [inference] Add per-residue needle-offset probes (t mod 4 with In-sequence Padding + r vs r+S recurrence check on Qwen4 QSA at 32K/64K per intake-4511/4531; t mod 8 on DeepSeek-V4.1-Flash per intake-4531), run an exact-mass oracle and selector-specific retrieval-head calibration screen (intake-4532), and compute per-layer head-wise attention-mass recall R_head on INF-77 captures comparing LLAMA_DSV41_CAND_COMPACT=1 vs 0 (intake-4530).
      · done when: Per-residue Delta_4/Delta_8 gap receipts, retrieval-head calibration vs random/echo controls, and R_head compaction recall tables recorded on frozen captures.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0g.md research/deep-dives/intake-20261224-dec24/w1j.md research/deep-dives/intake-20261224-dec24/w1k.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

#### `QSA-FAKV-XLAYER-AND-MLI-SCREEN-1` -> `handoffs/active/long-context-program.md` (`## Track: attention-matching-kv-compaction`)
- [ ] **QSA-FAKV-XLAYER-AND-MLI-SCREEN-1** [non-inference] Run two 0-CU offline screens on already-retained captures before any Colab training or HIP stream work: (a) FAKV-XLAYER-ALIGN (intake-4511: Complex RRR rank-1 per-plane singular-value retention across M in {1,2,4} on CAP-B Qwen3.8-27B 2x32K global FA layers to gate M2 dense-27B Colab pilot), and (b) QSA-MLI-XLAYER-OVERLAP-SCREEN-1 (intake-4533: per-step Jaccard and recall@k of QSA layer j vs j-1 on retained /mnt/raid0/llm/tmp/qsa_topk_traces_20261212 traces to gate M3 side-stream overlap).
      · done when: Both 0-CU offline alignment/overlap scripts and JSON decision receipts pass targeted pytest/ruff and emit explicit GO/NO_GO gates for M2 and M3.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0g.md research/deep-dives/intake-20261224-dec24/w1l.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### P9 — Evaluate training-free Adaptive Top-p (ATP), Value-Norm, and Ada-KV eviction under rigorous question-agnostic and matched-retention controls.

- **Owner:** `handoffs/active/long-context-program.md` | **Execution:** Offline CPU reference + unit tests run immediately; HIP physical reclamation stays gated in M3.
- **Gap & Change:** Current offline compaction benchmarks lack ATP's two-signal adaptive per-layer budgeting, Value-Norm/Ada-KV global Top-B comparators, and question-agnostic + matched-retention separation. -> Implement CPU reference ATP, Value-Norm, and Ada-KV eviction arms with question-agnostic context-before-question evaluation and separate iso-cap vs matched-retention accounting.

#### `KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1` -> `handoffs/active/long-context-program.md` (`## Track: attention-matching-kv-compaction`)
- [ ] **KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1** [non-inference] Implement a faithful CPU reference Adaptive Top-p (ATP) KV eviction controller (intake-4512: summed probe distribution, log-normalized entropy, adjacent-layer cosine stability, preserved floor + 2 bypass layers) alongside Value-Norm scoring (intake-4538) and Ada-KV layer-wide global Top-B allocation (intake-4539) in the offline compaction harness, enforcing Ada-KV's question-agnostic evaluation protocol (compress context before question) and separate iso-cap vs matched-retention memory accounting prior to any HIP physical-reclamation port.
      · done when: Reference ATP/Value-Norm/Ada-KV offline controllers and question-agnostic iso-cap + matched-retention evaluation tests pass targeted pytest and ruff on CPU.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0j.md research/deep-dives/intake-20261224-dec24/w1o.md research/deep-dives/intake-20261224-dec24/w1p.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

### P10 — Prevent KV-capacity-driven metastability during agentic bursts and coordinate compaction planning with fail-closed serving calibration.

- **Owner:** `handoffs/active/routing-program.md` | **Execution:** Strictly default-OFF shadow/replay implementations on spare CPU cores; zero live routing mutation.
- **Gap & Change:** Current orchestrator admission uses per-request reservations without session-boundary RampMeter/SALT/Tandem metering, CARTA pending-span compaction coordination, or AISim-style fail-closed support matrices. -> Add default-OFF session-boundary RampMeter/SALT/Tandem replay comparator above SharedKVPoolAdmission, prototype CARTA pending-span compaction + re-fetch pricing, and add AISim fail-closed support-matrix calibration.

#### `ORCH-RAMPMETER-SALT-SESSION-GATE-1` -> `handoffs/active/routing-program.md` (`## Track: routing-program`)
- [ ] **ORCH-RAMPMETER-SALT-SESSION-GATE-1** [non-inference] Build a default-OFF session-boundary admission controller and offline burst-replay comparator in epyc-orchestrator layering above SharedKVPoolAdmission and reusing ToolWaitHistogram (barter_slot_valuation.py): compare RampMeter expected-session-KV metering (intake-4509), SALT fail-fast first-turn 429/Retry-After session window with turn-indexed life-table Gaussian margin (intake-4525), and Tandem WSPT uncached-prompt ordering + paused-program full-context accounting (intake-4527) on recorded Wave CX / S3 burst traces (including first-call admission delay and starvation bounds).
      · done when: Default-OFF session-boundary controller + 3-policy offline burst-replay simulator pass targeted pytest/ruff with zero mutation of live production admission.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0d.md research/deep-dives/intake-20261224-dec24/w1f.md`
      · brief where: `epyc-orchestrator:src/scheduling/`

#### `ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1` -> `handoffs/active/routing-program.md` (`## Track: routing-program`)
- [ ] **ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1** [non-inference] Prototype CARTA's pending token-span compaction plan (token ranges, first edited cache unit, source-history version, compacted length/hash ack) and task-disjoint two-stage recoverable tool-result re-fetch pricing (intake-4526) on src/graph/compaction.py + compaction_telemetry.py, and build an AISim-style fail-closed model x backend x hardware support-vs-accuracy calibration matrix (PASS / data-missing / SDK_UNREPRESENTABLE taxonomy per intake-4524/4552) seeded with measured EPYC/MI210 phase probes.
      · done when: CARTA pending-plan + re-fetch pricing unit/replay tests and AISim fail-closed support-matrix validator pass targeted pytest and ruff.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w1g.md research/deep-dives/intake-20261224-dec24/w1e.md research/deep-dives/intake-20261224-dec24/w2b.md`
      · brief where: `epyc-orchestrator:src/graph/`

### P11 — Upgrade executable procedural memory with MemAP/NSI typed control and characterize 2x MI210 PCIe Gen4 sDMA/chiplet interference.

- **Owner:** `handoffs/active/memory-program.md` | **Execution:** MemAP/NSI runs offline on spare CPU cores; AMD-DMA-Latte microbenchmark runs on S1 MI210 idle window.
- **Gap & Change:** swm_lite.py lacks candidate-level admissibility, structural transfer retrieval, rejected-action provenance, and NSI workflow-graph merge checks; 2x MI210 lacks AMD-DMA-Latte phase-breakdown and Push/Pull SDMA interference data. -> Implement default-OFF MemAP/NSI selector + crowding/5-arm frozen-trace comparator on CPU, and extend HIP-AR-SDMA-AND-LAYOUT-PROXY-1 with AMD-DMA-Latte p2p phase breakdown and PCIe/NPS4 checks.

#### `MEM-MEMAP-NSI-EXEC-SELECTOR-1` -> `handoffs/active/memory-program.md` (`## Track: memory-program`)
- [ ] **MEM-MEMAP-NSI-EXEC-SELECTOR-1** [non-inference] Extend swm_lite.py, SkillBank, and muse_engram_cmd_recall.py with a default-OFF MemAP propose-score-ground-verify-record host selector (intake-4513/4514/4534: candidate-level context-scoped admissibility, structural transfer retrieval, rejected-action provenance) plus NSI typed workflow-graph interpretation and action-synchronized trace-consistency merge checks (intake-4535), evaluated via CPU-only planted-gold crowding probes and a 5-arm frozen-trace comparison (no-memory, exact last-success, SkillBank, Muse-Engram, MemAP-lite).
      · done when: Default-OFF MemAP/NSI selector, crowding probe, and 5-arm frozen-trace comparator pass targeted pytest and ruff with zero live production routing mutation.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0h.md research/deep-dives/intake-20261224-dec24/w1m.md`
      · brief where: `epyc-orchestrator:orchestration/repl_memory/`

#### `NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1` -> `handoffs/active/numa-placement-and-contention.md` (`## Track: numa-placement-and-contention`)
- [ ] **NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1** [inference] Extend HIP-AR-SDMA-AND-LAYOUT-PROXY-1 using AMDResearch/AMD-DMA-Latte (intake-4553/4523) and chiplet-serving isolation checks (intake-4506): build and run the p2p sDMA latency phase breakdown (control/schedule/copy/sync) across our 2x MI210 PCIe Gen4 pair and host-pinned buffers, compare Push/Pull and back-to-back SDMA copy batching vs ggml_backend_cuda_cpy_tensor_async / CU gather, and record PCIe/root-complex/NPS4 locality and physical queue serialization limits.
      · done when: gfx90a AMD-DMA-Latte p2p phase-breakdown JSON receipt, Push/Pull + SDMA/CU interference matrix, and PCIe/NPS4 locality map recorded.
      · gate: none        · inputs: `research/deep-dives/intake-20261224-dec24/w0d.md research/deep-dives/intake-20261224-dec24/w1e.md research/deep-dives/intake-20261224-dec24/w2a.md`
      · brief where: `epyc-inference-research:scripts/benchmark/`

## Monitors (`M1`–`M6`) and Knowledge-Only Closures (`K1`–`K4`, zero checkboxes)

| ID | Owner Handoff | Objective & Trigger / Closure Basis |
|---|---|---|
| M1 | `handoffs/active/model-evaluation-queue.md` | Track GLM-5.4 Loop Transformer (744B-A40B) and GSQ-RCO GGUFs as a prospective hybrid architect candidate behind DS41F-1214. (Monitor only (with explicit operator promotion option presented in Stage 3).) |
| M2 | `handoffs/active/colab-training-program.md` | Gate conditional dense-27B FlashAdapter-KV Colab spend and secondary training/reproduction follow-ons behind 0-CU alignment screens. (Monitor only; 0-CU gating screen lives in P8.) |
| M3 | `handoffs/active/long-context-program.md` | Gate conditional HIP sparse-attention overlap, Q38FN 4-head folding, MISA/PIVOT composition, and ragged KV physical reclamation behind Stage-3 screens. (Monitor only; gating probes live in P3, P8, and P9.) |
| M4 | `handoffs/active/eval-tower-program.md` | Track DeepSWE 1.1 / Pier long-horizon agentic suite and DSpark probabilistic sampling for DS41F-1214 evaluation. (Monitor only; Pier air-gapped allowlist pattern already fed into P1.) |
| M5 | `handoffs/active/quantization-and-low-bit.md` | Gate new FP6 E3M2 ggml weight types, mixed-type K/V FA kernels, and Muse-Glimmer-1.5 GSQ-RCO behind offline quality deltas. (Monitor only.) |
| M6 | `handoffs/active/numa-placement-and-contention.md` | Maintain architectural readiness for future multi-XCD CDNA3+ GPUs, sDMA collectives, and shared /dev/shm CPU KV write-back pools. (Monitor only; 2x MI210 PCIe Gen4 work lives in P11.) |
| K1 | `handoffs/active/colab-training-program.md` | Correct the steering premise on FlashAdapter-KV vs COLAB-PHOTON-V3-LONGCTX-QWEN4-1 and record LatentIndex DSA-native boundary. (Knowledge-only closure accompanying P8 and M2.) |
| K2 | `handoffs/active/long-context-program.md` | Enforce strict anchor custody on pdf_fallback intake-4531 and record Wave-1 bibliographic verification repairs. (Knowledge-only custody closure.) |
| K3 | `handoffs/active/speculative-decoding.md` | Close already-integrated DFlash drafter, non-applicable custom-RTL/Hopper-FP8 components, and untrusted HF GGUF numParameters metadata. (Knowledge-only closure.) |
| K4 | `handoffs/active/quantization-and-low-bit.md` | Codify cross-cutting evaluation guardrails and MemAP-code skeleton boundaries distilled from the 56-source sweep. (Knowledge-only closure.) |

### M1 — Track GLM-5.4 Loop Transformer (744B-A40B) and GSQ-RCO GGUFs as a prospective hybrid architect candidate behind DS41F-1214.

- **Owner:** `handoffs/active/model-evaluation-queue.md` | **Trigger:** Trigger fires when PR #35707 merges into upstream llama.cpp OR operator explicitly authorizes an experimental fork port.
- **Summary:** Watch PR #35707 merge + prerequisites and retain ~17 GB MI210 non-expert + DDR5 expert placement plan (preferring unedited intake-4546 over abliterated intake-4515 with KLD gate); 150 IQ1_M tensors already feed P2.

### M2 — Gate conditional dense-27B FlashAdapter-KV Colab spend and secondary training/reproduction follow-ons behind 0-CU alignment screens.

- **Owner:** `handoffs/active/colab-training-program.md` | **Trigger:** Trigger fires only upon P8 FAKV-XLAYER-ALIGN GO receipt + explicit operator CU spend authorization.
- **Summary:** Hold 4-10 G4-h FAKV-MASSKL-PILOT on dense 27B behind P8 QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 GO + spend approval; keep SpecForge FlexAttention TTT, TransArch conversion, and CARTA 9B CUDA reproduction dormant.

### M3 — Gate conditional HIP sparse-attention overlap, Q38FN 4-head folding, MISA/PIVOT composition, and ragged KV physical reclamation behind Stage-3 screens.

- **Owner:** `handoffs/active/long-context-program.md` | **Trigger:** Triggers fire on concrete GO receipts from P3, P8, and P9 respectively.
- **Summary:** Keep QSA-MLI-STREAM-1 gated on P8 Jaccard screen, Q38FN linear fold gated on >=10% indexer share, MISA/PIVOT composition gated on P3 screens, and ATP/Ada-KV HIP physical reclamation gated on P9 CPU reference.

### M4 — Track DeepSWE 1.1 / Pier long-horizon agentic suite and DSpark probabilistic sampling for DS41F-1214 evaluation.

- **Owner:** `handoffs/active/eval-tower-program.md` | **Trigger:** Trigger fires when P1 DS41F-1214 KLD/placement clears and a Dockerized long-horizon agentic benchmark window is scheduled.
- **Summary:** Monitor DeepSWE 1.1 (fixed 113 denominator, ATIF v1.7 trajectory fields) and --spec-draft-sampling probabilistic parity when DS41F-1214 long-horizon agent benchmarks open.

### M5 — Gate new FP6 E3M2 ggml weight types, mixed-type K/V FA kernels, and Muse-Glimmer-1.5 GSQ-RCO behind offline quality deltas.

- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Trigger:** Triggers fire on P7 functional-calibration delta or explicit FP6/vision queue scheduling.
- **Summary:** Gate any new FP6 E3M2 ggml type on offline KLD vs Q6_K/Q8_0, gate mixed K/V FA kernels on P7 layer-0 K-only vs whole-layer-0 f16 delta, and track Muse-Glimmer-1.5 GSQ-RCO in vision monitor.

### M6 — Maintain architectural readiness for future multi-XCD CDNA3+ GPUs, sDMA collectives, and shared /dev/shm CPU KV write-back pools.

- **Owner:** `handoffs/active/numa-placement-and-contention.md` | **Trigger:** Trigger fires if multi-GPU TP/EP serving or CDNA3+/MI300X hardware enters the fleet.
- **Summary:** Retain MI300X CPX/xGMI placement, sDMA broadcast/swap collectives, and Tandem /dev/shm write-back hints as future-hardware monitor pointers while P11 tests 2x MI210 PCIe Gen4 p2p.

### K1 — Correct the steering premise on FlashAdapter-KV vs COLAB-PHOTON-V3-LONGCTX-QWEN4-1 and record LatentIndex DSA-native boundary.

- **Owner:** `handoffs/active/colab-training-program.md` | **Basis:** Knowledge-only closure accompanying P8 and M2.
- **Summary:** Record factual scope correction so FlashAdapter-KV is evaluated strictly for dense non-QSA 27B-class GQA (P8/M2) and LatentIndex RRR is not ported to DS41F (which already has native index reuse + dsv41_cand_compact_enabled).

### K2 — Enforce strict anchor custody on pdf_fallback intake-4531 and record Wave-1 bibliographic verification repairs.

- **Owner:** `handoffs/active/long-context-program.md` | **Basis:** Knowledge-only custody closure.
- **Summary:** Keep intake-4531 at stage1-unverified with zero unanchored numeric claims promoted, record arXiv:2406.12335 (intake-4538) as the verified Value-Norm source, and log the two paywalled/JS bib URLs as unavailable.

### K3 — Close already-integrated DFlash drafter, non-applicable custom-RTL/Hopper-FP8 components, and untrusted HF GGUF numParameters metadata.

- **Owner:** `handoffs/active/speculative-decoding.md` | **Basis:** Knowledge-only closure.
- **Summary:** Record already_integrated status for intake-4543, hardware-boundary declines for AxCore RTL and Hopper FP8 WGMMA (extracting FP16 MFMA principles into P2), and an intake sizing rule ignoring HF numParameters on GGUF repos.

### K4 — Codify cross-cutting evaluation guardrails and MemAP-code skeleton boundaries distilled from the 56-source sweep.

- **Owner:** `handoffs/active/quantization-and-low-bit.md` | **Basis:** Knowledge-only closure.
- **Summary:** Codify five mandatory review checks: (1) matched-read + swapped-state negative controls (4501), (2) question-agnostic context-before-question eviction (4539/4512), (3) separate iso-cap vs matched-retention accounting (4512), (4) KeepL0 diagnostic vs deployable policy split (4510), and (5) MemAP-code NotImplementedError skeleton status (4514).

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| L1 | intake-4500, intake-3046 | Download DS41F-1214 GSQ-RCO IQ1_M + Engram-IQ4_NL, run offline KLD/T4 holdout with A/A floor and BF16-vs-IQ4_NL Engram delta arm, and benchmark 2x MI210 + -ncmoe vs C26 hybrid | P1 / DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1 |
| L2 | intake-4500, intake-4515, intake-4546, intake-4550 | Fold DS41F/GLM-5.4 RCO allocation priors into GGUF-RECIPE-REFTRACES and run load-check + coder/general/KLD A/B on 50%-pruned Q38FN-GSQ-RCO-Coder (29.6 GB single-MI210 resident) | P1 / QUANT-RCO-PRIOR-AND-Q38FN-CODER-1 |
| L3 | intake-4516, intake-4517, intake-4518, intake-4551 | Add 20-conversation DS41F-1214 golden prompt-render diff, port PR #32381 Inkling lazy tool-call grammar + early return, and document Pier air-gapped allowlist beside bwrap_isolation.py | P1 / HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 |
| L4 | intake-4504, intake-4505, intake-4537, intake-4536 | Prototype register-resident FP16 MFMA dequant + issue-first VALU/MFMA pipelining + ds_read_b128 preinterleave on MI210 gfx90a EXL3/MXFP4 with exact default rounding and AxCore CPU oracle | P2 / AK-GFX90A-REG-DEQUANT-MFMA-1 |
| L5 | intake-4500, intake-4515, intake-4546 | Add gfx90a HIP MMQ / fused MMID for IQ1_M (serving DS41F + GLM-5.4) and AVX-512 iqk Q8_K_R8 tiled GEMM for Q1_0 (DS41F IQ1_S) | P2 / AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1 |
| L6 | intake-4501, intake-4520 | Port O(1) epoch-membership indexer parallelization (0 bit-diff), run NPS4 routed-byte/oracle W1-W8/decodebench p05 ceiling, isolate BF16 gate fusion waits, and enforce negative controls | P3 / DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1 |
| L7 | intake-4502, intake-4540, intake-4541, intake-4542 | Profile DS41F prefill indexer Amdahl share, run 0-GPU Linear Indexer / MISA / PIVOT replay, and conditionally prototype AVX-512 VNNI + gfx90a wave64 Linear Indexer with S_min(B) crossover | P3 / DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 |
| L8 | intake-4503, intake-4521, intake-4522 | Extend QSA-GVR-TOPK-1 with dual-rank self-sampling + 256-bin wave64 LDS histogram + stride-s nested-rescue radix front-end, plus CPU AVX-512 score gate & LiteDSA 16-query KV-union gather | P4 / QSA-GVR-SELF-SAMPLE-TOPK-1 |
| L9 | intake-4507, intake-4528, intake-4554 | Run MI210 ABBA on LLAMA_DTREE_POLICY=1 pair-scored greedy builder + CaDDTree throughput-optimal stop over measured C_v(n, ctx), rocprofv3 FA mask share, and fold MoE tree expert-union tax | P5 / SPEC-PASTREE-CADDTREE-POLICY-AB-1 |
| L10 | intake-4507, intake-4544 | Verify FP32 CPU reference of inverse-free GDN Neumann series vs AK-DTREE-2 recurrent tree walk and add RedHatAI speculators-format DFlash2 config remap tests in conversion/qwen.py | P5 / SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1 |
| L11 | intake-4508, intake-4545 | Complete 0-CU DraftPort affine-encoder export contract, reference character-end token bridge + residual verifier, SpecForge target-regenerated calibration hygiene, and Dec-8 policy addendum | P6 / COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 |
| L12 | intake-4508 | Execute gated 0.5-2 G4-h (~7-30 CU) Colab Blackwell G4 affine-only DraftPort pilot on released Qwen4-35B-A3B and validate exported GGUF locally via full-vocab KLD + paired ABBA | P6 / COLAB-DRAFTPORT-QWEN4-PILOT-1 |
| L13 | intake-4510, intake-4529 | Run offline CPU KeepL0 functional-calibration + error-direction control arms + KVTuner Pareto layer-clustering, add blk.0.attn_k.bias KLD launch guard, and scope per-layer f16 KV override | P7 / KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1 |
| L14 | intake-4511, intake-4530, intake-4531, intake-4532 | Add t mod 4 / t mod 8 phase-residue needle probes with In-sequence Padding, exact-mass oracle & retrieval-head calibration, and LatentIndex R_head compaction recall diagnostics | P8 / QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 |
| L15 | intake-4511, intake-4533 | Run 0-CU offline FAKV-XLAYER-ALIGN screen on CAP-B 27B captures and QSA-MLI-XLAYER-OVERLAP-SCREEN-1 on retained qsa_topk_traces_20261212 traces before any Colab or HIP stream spend | P8 / QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 |
| L16 | intake-4512, intake-4538, intake-4539 | Implement CPU reference ATP + Value-Norm + Ada-KV global Top-B eviction controllers enforcing question-agnostic protocol and iso-cap vs matched-retention accounting | P9 / KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 |
| L17 | intake-4509, intake-4525, intake-4527 | Build default-OFF session-boundary admission controller and 3-policy burst-replay comparator (RampMeter, SALT fail-fast 429, Tandem WSPT + full paused context) above SharedKVPoolAdmission | P10 / ORCH-RAMPMETER-SALT-SESSION-GATE-1 |
| L18 | intake-4526, intake-4524, intake-4552 | Prototype CARTA pending token-span compaction plan & recoverable tool-result re-fetch pricing and build AISim-style fail-closed model x backend x hardware support-vs-accuracy matrix | P10 / ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 |
| L19 | intake-4513, intake-4514, intake-4534, intake-4535 | Extend swm_lite.py/SkillBank/muse_engram_cmd_recall with default-OFF MemAP executable selector + NSI typed workflow-graph & trace-consistency checks and run crowding + 5-arm comparator | P11 / MEM-MEMAP-NSI-EXEC-SELECTOR-1 |
| L20 | intake-4506, intake-4523, intake-4553 | Build and run AMDResearch/AMD-DMA-Latte p2p sDMA phase-breakdown + Push/Pull & SDMA/CU interference matrix + PCIe/NPS4 locality checks across 2x MI210 | P11 / NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 |
| L21 | intake-4515, intake-4546, intake-4547, intake-4548, intake-4549 | Watch upstream llama.cpp PR #35707 (GLM-5.4 Loop Transformer) + build_attn_inp_k_dsa_iswa prerequisite and hold ~17 GB MI210 non-expert + DDR5 expert hybrid placement model (preferring unedited intake-4546) for operator decision | M1 |
| L22 | intake-4511, intake-4545, intake-4540, intake-4526 | Gate conditional 4-10 G4-h dense-27B FlashAdapter-KV Colab pilot on P8 0-CU FAKV-XLAYER-ALIGN GO + spend approval; keep SpecForge TTT / TransArch conversion / CARTA 9B CUDA reproduction dormant | M2 |
| L23 | intake-4533, intake-4502, intake-4512, intake-4538, intake-4539, intake-4541, intake-4542 | Gate QSA-MLI-STREAM-1 side-stream overlap on P8 Jaccard screen, Q38FN 4-head Linear Indexer on >=10% share, MISA/PIVOT composition on P3 screens, and ATP/Ada-KV HIP physical reclamation on P9 CPU reference | M3 |
| L24 | intake-3046, intake-4518, intake-4551 | Monitor DeepSWE 1.1 (fixed 113 denominator, ATIF v1.7 fields) and DSpark --spec-draft-sampling probabilistic parity for matched DS41F-1214 long-horizon agent evaluation | M4 |
| L25 | intake-4537, intake-4510, intake-4519 | Gate any new FP6 E3M2 ggml weight type on full-vocab KLD vs Q6_K/Q8_0, mixed f16-K/q8_0-V FA kernels on P7 functional-calibration delta, and monitor Muse-Glimmer-1.5 GSQ-RCO for vision lane | M5 |
| L26 | intake-4506, intake-4523, intake-4553, intake-4527 | Monitor MI300X CPX/xGMI multi-XCD placement, sDMA broadcast/swap collectives, and Tandem /dev/shm write-back CPU KV pool for future multi-GPU/TP hardware | M6 |
| L27 | intake-4511, intake-4530 | Record steering-premise correction that FlashAdapter-KV does not target COLAB-PHOTON-V3-LONGCTX-QWEN4-1's 16K-32K KV-compression KLD failure (nor is NVMe tier needed while 2M fits 1x MI210), and LatentIndex RRR is DSA-native only | K1 |
| L28 | intake-4531, intake-4538 | Keep pdf_fallback intake-4531 at stage1-unverified custody (qualitative probe prior only), record broken upstream ATP citation replacement (emnlp-main.824 -> arXiv:2406.12335 intake-4538), and record 2 unfetchable bib links as unavailable | K2 |
| L29 | intake-4543, intake-4536, intake-4504, intake-4519, intake-4501, intake-4510, intake-4512, intake-4514, intake-4539 | Record already_integrated DFlash (intake-4543), non-applicable AxCore RTL/Hopper FP8 WGMMA, untrusted HF numParameters, MemAP-code skeleton stubs, and cross-cutting negative-control/question-agnostic/iso-cap evaluation guardrails | K3 / K4 |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-3046",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1 (matched GSQ-RCO eval protocol & BF16-vs-IQ4_NL Engram caveat); M4 monitors DeepSWE 1.1 & DSpark probabilistic sampling."
      ]
    },
    {
      "id": "intake-4500",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md",
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1 + QUANT-RCO-PRIOR-AND-Q38FN-CODER-1; P2 AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1."
      ]
    },
    {
      "id": "intake-4501",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1 (O(1) epoch-membership indexer, NPS4 oracle ceiling, BF16 wait profiling, negative controls); K4 codifies negative controls."
      ]
    },
    {
      "id": "intake-4502",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 (prefill Amdahl profile, 0-GPU linear-fold replay, conditional AVX-512/gfx90a port); M3 monitors 4-head Q38FN QSA fold."
      ]
    },
    {
      "id": "intake-4503",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 QSA-GVR-SELF-SAMPLE-TOPK-1 (dual-rank self-sampling + 256-bin wave64 LDS histogram + CPU private histogram)."
      ]
    },
    {
      "id": "intake-4504",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 AK-GFX90A-REG-DEQUANT-MFMA-1 (register-resident VGPR dequant, issue-first VALU/MFMA overlap, preinterleave); Hopper FP8 WGMMA declined in K3."
      ]
    },
    {
      "id": "intake-4505",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 AK-GFX90A-REG-DEQUANT-MFMA-1 (exact-vs-FPMA prepare-time bridge discipline & conservative shape selection); Hopper NVRTC library declined in K3."
      ]
    },
    {
      "id": "intake-4506",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 (Push/Pull & SDMA/CU transport interference, PCIe/NPS4 locality, queue serialization); MI300X CPX/xGMI in M6."
      ]
    },
    {
      "id": "intake-4507",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 SPEC-PASTREE-CADDTREE-POLICY-AB-1 (LLAMA_DTREE_POLICY=1 ABBA, FA tail-only mask profile, MoE tree tax) + SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1."
      ]
    },
    {
      "id": "intake-4508",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 (0-CU affine contract, text bridge, Dec-8 addendum) + gated COLAB-DRAFTPORT-QWEN4-PILOT-1 (0.5-2 G4-h)."
      ]
    },
    {
      "id": "intake-4509",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-RAMPMETER-SALT-SESSION-GATE-1 (session-boundary KV pressure metering reusing ToolWaitHistogram above SharedKVPoolAdmission)."
      ]
    },
    {
      "id": "intake-4510",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1 (offline functional-calibration & direction arms, blk.0.attn_k.bias guard, layer-0 override scope); mixed FA kernels in M5; diagnostic caveat in K4."
      ]
    },
    {
      "id": "intake-4511",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 (t mod 4 probe) + QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 (0-CU CAP-B 27B screen gating M2 dense-27B Colab pilot); steering correction in K1."
      ]
    },
    {
      "id": "intake-4512",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 (faithful CPU ATP reference + iso-cap/matched-retention protocol); HIP physical reclamation gated in M3; guardrails in K4."
      ]
    },
    {
      "id": "intake-4513",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 MEM-MEMAP-NSI-EXEC-SELECTOR-1 (default-OFF MemAP propose-score-ground-verify-record host selector, crowding probe, 5-arm comparator)."
      ]
    },
    {
      "id": "intake-4514",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 MEM-MEMAP-NSI-EXEC-SELECTOR-1 (interface decomposition reference); skeleton-only NotImplementedError status recorded in K4."
      ]
    },
    {
      "id": "intake-4515",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 QUANT-RCO-PRIOR-AND-Q38FN-CODER-1 (RCO priors) + P2 AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1 (150 IQ1_M routed tensors); GLM-5.4 Loop runtime & unedited build tracked in M1."
      ]
    },
    {
      "id": "intake-4516",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 (20-conversation encoding.py golden prompt-render diff incl. 1214 parallel tool calling)."
      ]
    },
    {
      "id": "intake-4517",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 (PR #32381 Inkling lazy tool-call grammar + llama_grammar_trigger_pattern::find early return)."
      ]
    },
    {
      "id": "intake-4518",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 (verifier/replay hygiene beside Pier allowlist); DeepSWE 1.1 long-horizon suite monitored in M4."
      ]
    },
    {
      "id": "intake-4519",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M5 monitors Muse-Glimmer-1.5 GSQ-RCO; Q38FN-Coder expanded to intake-4550 (P1); untrusted HF numParameters rule recorded in K3."
      ]
    },
    {
      "id": "intake-4520",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1 (decodebench 1s p05 slow-tail endpoint metric & shelf decomposition)."
      ]
    },
    {
      "id": "intake-4521",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 QSA-GVR-SELF-SAMPLE-TOPK-1 (CPU AVX-512 fused sample-calibrated score gate & LiteDSA 16-query KV-union gather)."
      ]
    },
    {
      "id": "intake-4522",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 QSA-GVR-SELF-SAMPLE-TOPK-1 (stride-s proposal + nested-rescue exact radix front-end for CPU and gfx90a lid_top_k)."
      ]
    },
    {
      "id": "intake-4523",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 (back-to-back SDMA copy batching & message-size/engine-count dispatch on gfx90a); broadcast/swap collectives in M6."
      ]
    },
    {
      "id": "intake-4524",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 (AISim-style offline support-vs-accuracy matrix & data-custody contracts for EPYC/MI210)."
      ]
    },
    {
      "id": "intake-4525",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-RAMPMETER-SALT-SESSION-GATE-1 (SALT fail-fast first-turn 429/Retry-After session window + life-table Gaussian margin comparator)."
      ]
    },
    {
      "id": "intake-4526",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 (CARTA pending token-span compaction plan + recoverable tool-result re-fetch pricing); 9B CUDA reproduction in M2."
      ]
    },
    {
      "id": "intake-4527",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-RAMPMETER-SALT-SESSION-GATE-1 (Tandem WSPT uncached-prompt ordering + paused-program full-context accounting); /dev/shm write-back pool in M6."
      ]
    },
    {
      "id": "intake-4528",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 SPEC-PASTREE-CADDTREE-POLICY-AB-1 (CaDDTree per-round throughput-optimal stop rule + convex C_v(n, ctx) verification profile)."
      ]
    },
    {
      "id": "intake-4529",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1 (KVTuner mode-aware Pareto layer-clustering & attention-sensitive calibration controls)."
      ]
    },
    {
      "id": "intake-4530",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 (head-wise attention-mass recall R_head follower-loss diagnostic); DSA-only non-port closure in K1."
      ]
    },
    {
      "id": "intake-4531",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 keeps pdf_fallback intake-4531 at stage1-unverified custody (zero unanchored numbers promoted); qualitative stride-residue concept informs P8 QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1."
      ]
    },
    {
      "id": "intake-4532",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 (exact-mass oracle and selector-specific retrieval-head calibration screen)."
      ]
    },
    {
      "id": "intake-4533",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 (0-CU Jaccard/recall@k screen on retained QSA traces gating M3 QSA-MLI-STREAM-1)."
      ]
    },
    {
      "id": "intake-4534",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 MEM-MEMAP-NSI-EXEC-SELECTOR-1 (MemAP companion structural transfer & admissibility reference)."
      ]
    },
    {
      "id": "intake-4535",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/memory-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 MEM-MEMAP-NSI-EXEC-SELECTOR-1 (NSI typed workflow-graph interpretation & empirical trace-consistency merge checks)."
      ]
    },
    {
      "id": "intake-4536",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 AK-GFX90A-REG-DEQUANT-MFMA-1 (PyTorch approximation emulator as CPU error oracle); hardware RTL declined in K3."
      ]
    },
    {
      "id": "intake-4537",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 AK-GFX90A-REG-DEQUANT-MFMA-1 (FP6-LLM/TC-FPx byte-slot bit-parallel FP16 register dequant & slice pipelining); new FP6 E3M2 type gated in M5."
      ]
    },
    {
      "id": "intake-4538",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 (Value-Norm eviction arm replacing broken emnlp-main.824 citation per K2)."
      ]
    },
    {
      "id": "intake-4539",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P9 KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 (Ada-KV global Top-B arm & question-agnostic evaluation protocol); ragged HIP cache gated in M3."
      ]
    },
    {
      "id": "intake-4540",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 (upstream HISA/MISA reference boundaries); TransMLA/CLOVER conversion held in M2."
      ]
    },
    {
      "id": "intake-4541",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 (MISA head-axis routing comparator in offline replay); cross-axis composition in M3."
      ]
    },
    {
      "id": "intake-4542",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/deepseek-v41-flash-evaluation.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 (PIVOT query-group proxy scan comparator in offline replay); cross-axis composition in M3."
      ]
    },
    {
      "id": "intake-4543",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 records z-lab/Qwen3-4B-DFlash-b16 as already_integrated (DFlashModel + common_speculative_impl_draft_dflash @b50185a54)."
      ]
    },
    {
      "id": "intake-4544",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1 (RedHatAI speculators-format DFlash2 config remap & 2048 sliding-window review)."
      ]
    },
    {
      "id": "intake-4545",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/colab-training-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 (SpecForge target-regenerated calibration & TTT-length scan hygiene); FlexAttention TTT infra in M2."
      ]
    },
    {
      "id": "intake-4546",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 tracks unedited AtomicChat/GLM-5.4-GSQ-RCO-GGUF (~17 GB MI210 non-expert + DDR5 experts) pending PR #35707; RCO priors & 150 IQ1_M tensors already fed into P1/P2."
      ]
    },
    {
      "id": "intake-4547",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 watches upstream llama.cpp PR #35707 (GLM-5.4 Loop arch, open 1/2 approvals, requires build_attn_inp_k_dsa_iswa prerequisite)."
      ]
    },
    {
      "id": "intake-4548",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 records zai-org/GLM-5.4-BF16 Loop Transformer specs (78 physical / 106 logical layers, 128-tok SWA + DSA top-k reuse) for hybrid architect placement."
      ]
    },
    {
      "id": "intake-4549",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 records AtomicBot-ai/llama.cpp@2f8813f physical layer offload & single-token packed selected-key gather as reference once PR #35707 merges."
      ]
    },
    {
      "id": "intake-4550",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 QUANT-RCO-PRIOR-AND-Q38FN-CODER-1 (50% expert-pruned 29.6 GB single-MI210 Q38FN-GSQ-RCO-Coder load/coder/KLD A/B)."
      ]
    },
    {
      "id": "intake-4551",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 (Pier config-derived air-gapped allowlist beside bwrap_isolation.py); ATIF v1.7 / DeepSWE runner in M4."
      ]
    },
    {
      "id": "intake-4552",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/routing-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P10 ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 (AISim PR #41 fail-closed strict-native FPE support-matrix taxonomy & phase probes)."
      ]
    },
    {
      "id": "intake-4553",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/numa-placement-and-contention.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P11 NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 (AMDResearch/AMD-DMA-Latte gfx90a p2p phase-breakdown microbenchmark); broadcast/swap collectives in M6."
      ]
    },
    {
      "id": "intake-4554",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 SPEC-PASTREE-CADDTREE-POLICY-AB-1 (CaDDTree official repo profiling steps & diff against common_dtree_build_greedy @b50185a54)."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Evaluate GSQ-RCO low-bit GGUFs for DeepSeek-V4.1-Flash-1214 and 50%-pruned Qwen3.8-Flash-Next-Coder on MI210+EPYC with matched render/grammar hygiene.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/{deepseek-v41-flash-evaluation.md,quantization-and-low-bit.md,harness-program.md}; llama.cpp@b50185a54; intake-4500,3046,4516,4517,4518,4550,4551.",
      "gap": "DS41F-1214 GSQ-RCO IQ1_M lacks local KLD/T4 holdout and BF16-vs-IQ4_NL Engram measurement; Q38FN-Coder 29.6 GB single-MI210 build is untested; DS41F-1214 parallel tool rendering and PR #32381 Inkling lazy grammar are unverified.",
      "operational_change": "Run offline KLD/T4 + 2x MI210/-ncmoe placement on DS41F IQ1_M, fold RCO priors into GGUF-RECIPE-REFTRACES + test Q38FN-Coder, and add 20-conversation render diff + PR #32381 grammar + Pier allowlist docs.",
      "benefit_direction": "Tests whether 1.75-bpw DS41F-1214 fits across 2x MI210+Zen 5 at near-native quality and whether 50%-pruned Q38FN-Coder fits 1x MI210 cleanly.",
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "execution_conditions": "Authorized upon Stage-3 plan approval; non-inference grammar/render work runs immediately on spare cores 24-31 while inference runs schedule on S1/S2.",
      "closure_basis": "Routed into DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1, QUANT-RCO-PRIOR-AND-Q38FN-CODER-1, and HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1."
    },
    "P2": {
      "project_objective": "Close MI210 gfx90a register-resident FP16 MFMA dequantization and GSQ-RCO IQ1_M/Q1_0 kernel bottlenecks.",
      "implementation_ref": "llama.cpp@b50185a54 ggml-cuda/{exl3.cu,mmq.cu,mmvq.cu,vecdotq.cuh} & ggml-cpu/arch/x86/quants.c; intake-4504,4505,4537,4536,4500,4515,4546.",
      "gap": "exl3.cu routes unpacked weights through LDS rather than direct VGPR-to-FP16-MFMA with issue-first overlap; mmq.cu lacks IQ1_M on gfx90a (hurting both DS41F and GLM-5.4); AVX-512 iqk lacks tiled Q1_0.",
      "operational_change": "Prototype VGPR-resident + issue-first + preinterleaved FP16 MFMA on gfx90a and add IQ1_M gfx90a MMQ + Q1_0 AVX-512 iqk tiled GEMM.",
      "benefit_direction": "Eliminates LDS weight-expansion overhead on MI210 EXL3/MXFP4 and removes batched-matmul fallbacks on IQ1_M/Q1_0 GSQ-RCO builds.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Runs in isolated experimental llama.cpp worktree with TBO parity and rocprofv3 counters; production v13.1 remains frozen.",
      "closure_basis": "Routed into AK-GFX90A-REG-DEQUANT-MFMA-1 and AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1."
    },
    "P3": {
      "project_objective": "Accelerate DeepSeek-V4.1-Flash 552B MoE batch-1 decode and long-context prefill indexing on EPYC 9655 + MI210.",
      "implementation_ref": "llama.cpp@b50185a54 {ggml-cpu/ops.cpp,ggml-cuda/lightning-indexer.cu,src/models/deepseek41.cpp}; intake-4501,4520,4502,4540,4541,4542.",
      "gap": "CPU/hybrid DS41F lacks O(1) epoch-membership indexer parallelization, NPS4 oracle W1-W8 verification ceilings, and a prefill Amdahl + Linear Indexer/MISA/PIVOT recall screen.",
      "operational_change": "Port 0-bit-diff O(1) epoch-membership indexer + NPS4 decodebench/oracle ceilings, and run prefill Amdahl profile + 0-GPU Linear Indexer/MISA/PIVOT replay gating an AVX-512/gfx90a port.",
      "benefit_direction": "Directly attacks DS41F batch-1 indexing/tail latency at 0 bit-diff and gates a potential 64->1 head-fold prefill speedup on measured EPYC/MI210 recall.",
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "execution_conditions": "Requires operation-identity check for O(1) epoch-membership and Amdahl >=10% + recall pass before Linear Indexer kernel work.",
      "closure_basis": "Routed into DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1 and DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1."
    },
    "P4": {
      "project_objective": "Upgrade exact long-context Top-K selection on MI210 wave64 and Zen 5 AVX-512 using self-sampling and fused score gating.",
      "implementation_ref": "llama.cpp@b50185a54 {ggml-cuda/top-k.cu,ggml-cpu/ops.cpp,src/llama-dsa-sparse-attn.h}; EIR@478a77892 QSA-GVR-TOPK-1; intake-4503,4521,4522.",
      "gap": "Current exact Top-K performs full-row first passes without dual-rank adaptive self-sampling, nested rescue, or AVX-512 fused score gating / 16-query KV-union gather.",
      "operational_change": "Extend QSA-GVR-TOPK-1 with dual-rank 256-bin wave64 LDS histogram + stride-s nested rescue on gfx90a and AVX-512 private-histogram score gate + LiteDSA KV-union gather on CPU.",
      "benefit_direction": "Cuts exact Top-K latency on long sparse-attention rows while guaranteeing count-before-truncation exactness and graph-replay stability.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Zero stale-counter/duplicate/missing-index errors and >=5% operator speedup required before serving activation.",
      "closure_basis": "Routed into QSA-GVR-SELF-SAMPLE-TOPK-1."
    },
    "P5": {
      "project_objective": "Upgrade DFlash2 tree speculative decoding and validate inverse-free GDN tree verification on MI210.",
      "implementation_ref": "llama.cpp@b50185a54 {common/speculative-tree.cpp,src/llama-kv-cache.cpp,ggml-cuda/gated_delta_net.cu,conversion/qwen.py}; intake-4507,4528,4554,4544.",
      "gap": "LLAMA_DTREE_POLICY=1 pair-scored greedy builder is still opt-in without MI210 C_v(n, ctx) convex CaDDTree stopping, FA mask-byte profiling, GDN Neumann FP32 validation, or speculators-format config import.",
      "operational_change": "Run paired MI210 ABBA for LLAMA_DTREE_POLICY=1 + CaDDTree stop rule + FA mask profiling + MoE tree tax, verify FP32 Neumann GDN tree walk, and add speculators config remap tests.",
      "benefit_direction": "Unlocks measured DFlash2 tree throughput on 27B/Qwen4 and de-risks GDN tree verification before writing HIP kernels.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Non-inference Neumann simulator & converter tests run immediately on CPU; MI210 ABBA schedules on S1.",
      "closure_basis": "Routed into SPEC-PASTREE-CADDTREE-POLICY-AB-1 and SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1."
    },
    "P6": {
      "project_objective": "Test cross-model DraftPort affine DFlash2 reuse on Qwen4-35B-A3B under a tiny Colab budget while reconciling Dec-8 transferability policy.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/colab-training-program.md (2,032.77 CU remaining); EIR@478a77892 df2_colab_trainer.py/df2_model.py; intake-4508,4545.",
      "gap": "Current DFlash2 exporter forces bias=False and matched widths, lacks a character-end token bridge, and Dec-8 policy assumes 0% cross-checkpoint drafter transferability.",
      "operational_change": "Land 0-CU affine export contract + reference token bridge + SpecForge calibration hygiene + Dec-8 policy addendum, gating a 0.5-2 G4-h (~7-30 CU) Colab G4 affine pilot on Qwen4-35B-A3B.",
      "benefit_direction": "Could cut cross-checkpoint Qwen4 DFlash2 adaptation compute by ~1-2 orders of magnitude for <1.5% of remaining Colab CU.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "0-CU packaging/bridge unit tests and explicit operator approval gate the <=2 G4-h Colab G4 run.",
      "closure_basis": "Routed into COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 and COLAB-DRAFTPORT-QWEN4-PILOT-1."
    },
    "P7": {
      "project_objective": "Eliminate layer-0 and heterogeneous per-layer KV-cache quantization collapse via functional calibration and launch guards.",
      "implementation_ref": "llama.cpp@b50185a54 {src/llama-kv-cache.cpp,src/llama-kvq-dump.cpp}; EIR@478a77892 kvq_kmean_sim.py/kvq_local_affine_sim.py; intake-4510,4529.",
      "gap": "llama-kv-cache.cpp applies one uniform type_k across all layers, kvq_kmean_sim.py lacks KeepL0 parallel-to-mean/random-direction arms and KVTuner Pareto clustering, and Qwen2-family blk.0.attn_k.bias launches lack a KLD guard.",
      "operational_change": "Run offline CPU functional-calibration + error-direction + KVTuner Pareto sweeps on dumped post-RoPE K, add blk.0.attn_k.bias launch guard, and scope per-layer f16 override.",
      "benefit_direction": "Low-cost, zero-GPU quality screen protecting Q4_0/Q8_0 KV serving from catastrophic layer-0 shared-offset collapse.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Runs entirely offline on spare CPU cores 24-31 using existing post-RoPE dumps.",
      "closure_basis": "Routed into KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1."
    },
    "P8": {
      "project_objective": "Diagnose sparse-attention phase-residue blind spots and retrieval-head failures while gating FlashAdapter-KV and MLI via 0-CU offline screens.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/long-context-program.md; retained CAP-B 27B & qsa_topk_traces_20261212 captures; intake-4511,4530,4531,4532,4533.",
      "gap": "INF-59/INF-77 quality gates lack mod-4/mod-8 residue probes, retrieval-head calibration, and R_head compaction recall; neither FlashAdapter-KV cross-layer alignment nor MLI Jaccard overlap has been screened on local captures.",
      "operational_change": "Add phase-residue + retrieval-head + R_head probes and run 0-CU FAKV-XLAYER-ALIGN and QSA-MLI-XLAYER-OVERLAP screens before authorizing M2 Colab or M3 HIP work.",
      "benefit_direction": "Catches silent periodic NIAH blind spots and avoids spending 4-10 G4-h on FlashAdapter-KV or HIP stream complexity unless local captures confirm alignment/overlap.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "0-CU screens run immediately on spare CPU cores; phase-residue/head probes schedule on S1/S2 captures.",
      "closure_basis": "Routed into QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 and QSA-FAKV-XLAYER-AND-MLI-SCREEN-1; steering correction recorded in K1."
    },
    "P9": {
      "project_objective": "Evaluate training-free Adaptive Top-p (ATP), Value-Norm, and Ada-KV eviction under rigorous question-agnostic and matched-retention controls.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-kv-compress.cpp; EIR@478a77892 {eval_expected_attention.py,attention_matching.py}; intake-4512,4538,4539.",
      "gap": "Current offline compaction benchmarks lack ATP's two-signal adaptive per-layer budgeting, Value-Norm/Ada-KV global Top-B comparators, and question-agnostic + matched-retention separation.",
      "operational_change": "Implement CPU reference ATP, Value-Norm, and Ada-KV eviction arms with question-agnostic context-before-question evaluation and separate iso-cap vs matched-retention accounting.",
      "benefit_direction": "Establishes whether training-free adaptive KV eviction improves 64 GB MI210 long-context headroom without overstating quality via question-visible compression.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Offline CPU reference + unit tests run immediately; HIP physical reclamation stays gated in M3.",
      "closure_basis": "Routed into KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1."
    },
    "P10": {
      "project_objective": "Prevent KV-capacity-driven metastability during agentic bursts and coordinate compaction planning with fail-closed serving calibration.",
      "implementation_ref": "epyc-orchestrator@c7e062aff src/{scheduling/kv_pool_admission.py,inference/barter_slot_valuation.py,routing/gpu_concurrency_admission.py,graph/compaction.py}; intake-4509,4525,4527,4526,4524,4552.",
      "gap": "Current orchestrator admission uses per-request reservations without session-boundary RampMeter/SALT/Tandem metering, CARTA pending-span compaction coordination, or AISim-style fail-closed support matrices.",
      "operational_change": "Add default-OFF session-boundary RampMeter/SALT/Tandem replay comparator above SharedKVPoolAdmission, prototype CARTA pending-span compaction + re-fetch pricing, and add AISim fail-closed support-matrix calibration.",
      "benefit_direction": "Protects live Wave CX / S3 bursts from KV-eviction collapse while keeping live serving untouched until offline trace replays prove recovery gains.",
      "owner": "handoffs/active/routing-program.md",
      "execution_conditions": "Strictly default-OFF shadow/replay implementations on spare CPU cores; zero live routing mutation.",
      "closure_basis": "Routed into ORCH-RAMPMETER-SALT-SESSION-GATE-1 and ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1."
    },
    "P11": {
      "project_objective": "Upgrade executable procedural memory with MemAP/NSI typed control and characterize 2x MI210 PCIe Gen4 sDMA/chiplet interference.",
      "implementation_ref": "epyc-orchestrator@c7e062aff orchestration/repl_memory/{swm_lite.py,skill_bank.py,muse_engram_cmd_recall.py}; epyc-root@c84f3f5b7 numa-placement-and-contention.md & HIP-AR-SDMA-AND-LAYOUT-PROXY-1; intake-4513,4514,4534,4535,4506,4523,4553.",
      "gap": "swm_lite.py lacks candidate-level admissibility, structural transfer retrieval, rejected-action provenance, and NSI workflow-graph merge checks; 2x MI210 lacks AMD-DMA-Latte phase-breakdown and Push/Pull SDMA interference data.",
      "operational_change": "Implement default-OFF MemAP/NSI selector + crowding/5-arm frozen-trace comparator on CPU, and extend HIP-AR-SDMA-AND-LAYOUT-PROXY-1 with AMD-DMA-Latte p2p phase breakdown and PCIe/NPS4 checks.",
      "benefit_direction": "Separates executable control from advisory memory on frozen traces and measures true 2x MI210 PCIe Gen4 transfer overhead before hybrid/split decisions.",
      "owner": "handoffs/active/memory-program.md",
      "execution_conditions": "MemAP/NSI runs offline on spare CPU cores; AMD-DMA-Latte microbenchmark runs on S1 MI210 idle window.",
      "closure_basis": "Routed into MEM-MEMAP-NSI-EXEC-SELECTOR-1 and NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1."
    },
    "M1": {
      "project_objective": "Track GLM-5.4 Loop Transformer (744B-A40B) and GSQ-RCO GGUFs as a prospective hybrid architect candidate behind DS41F-1214.",
      "implementation_ref": "llama.cpp@b50185a54 src/llama-arch.h (LLM_ARCH_GLM_LOOP absent; build_attn_inp_k_dsa_iswa absent); intake-4515,4546,4547,4548,4549.",
      "gap": "Upstream llama.cpp PR #35707 is still open (1/2 approvals) and depends on unported DSA-iSWA helpers; IQ1_M (185 GB) / IQ2_XXS (211 GB) exceed 128 GB 2x MI210 VRAM (~17 GB non-expert fits 1x MI210 + DDR5 experts).",
      "operational_change": "Watch PR #35707 merge + prerequisites and retain ~17 GB MI210 non-expert + DDR5 expert placement plan (preferring unedited intake-4546 over abliterated intake-4515 with KLD gate); 150 IQ1_M tensors already feed P2.",
      "benefit_direction": "Avoids porting an unstable open PR while positioning GLM-5.4 cleanly if the operator elects to benchmark it as an architect comparator.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Trigger fires when PR #35707 merges into upstream llama.cpp OR operator explicitly authorizes an experimental fork port.",
      "closure_basis": "Monitor only (with explicit operator promotion option presented in Stage 3)."
    },
    "M2": {
      "project_objective": "Gate conditional dense-27B FlashAdapter-KV Colab spend and secondary training/reproduction follow-ons behind 0-CU alignment screens.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/colab-training-program.md (2,032.77 CU remaining); intake-4511,4545,4540,4526.",
      "gap": "FlashAdapter-KV targets dense non-QSA GQA backbones (not Qwen4-35B-A3B); spending 4-10 G4-h (~50-150 CU) before verifying CAP-B 27B cross-layer RRR alignment risks wasted CU.",
      "operational_change": "Hold 4-10 G4-h FAKV-MASSKL-PILOT on dense 27B behind P8 QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 GO + spend approval; keep SpecForge FlexAttention TTT, TransArch conversion, and CARTA 9B CUDA reproduction dormant.",
      "benefit_direction": "Preserves Colab CU for high-certainty pilots while keeping dense-27B latent indexing ready if 0-CU alignment succeeds.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Trigger fires only upon P8 FAKV-XLAYER-ALIGN GO receipt + explicit operator CU spend authorization.",
      "closure_basis": "Monitor only; 0-CU gating screen lives in P8."
    },
    "M3": {
      "project_objective": "Gate conditional HIP sparse-attention overlap, Q38FN 4-head folding, MISA/PIVOT composition, and ragged KV physical reclamation behind Stage-3 screens.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/long-context-program.md; intake-4533,4502,4512,4538,4539,4541,4542.",
      "gap": "MLI helps only at low concurrency/long context (-2.2% at 64 reqs); Q38FN 4-head folding caps at <=4x on 1/4 layers; ragged per-head Ada-KV/ATP lacks llama.cpp storage layout.",
      "operational_change": "Keep QSA-MLI-STREAM-1 gated on P8 Jaccard screen, Q38FN linear fold gated on >=10% indexer share, MISA/PIVOT composition gated on P3 screens, and ATP/Ada-KV HIP physical reclamation gated on P9 CPU reference.",
      "benefit_direction": "Prevents premature llama.cpp graph/cache churn where concurrency or storage overhead could erase kernel gains.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Triggers fire on concrete GO receipts from P3, P8, and P9 respectively.",
      "closure_basis": "Monitor only; gating probes live in P3, P8, and P9."
    },
    "M4": {
      "project_objective": "Track DeepSWE 1.1 / Pier long-horizon agentic suite and DSpark probabilistic sampling for DS41F-1214 evaluation.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/{eval-tower-program.md,deepseek-v41-flash-evaluation.md}; intake-3046,4518,4551.",
      "gap": "DeepSWE 1.1 requires Docker + external 113-task images; DSpark probabilistic vs greedy draft sampling parity is unmeasured on our fork.",
      "operational_change": "Monitor DeepSWE 1.1 (fixed 113 denominator, ATIF v1.7 trajectory fields) and --spec-draft-sampling probabilistic parity when DS41F-1214 long-horizon agent benchmarks open.",
      "benefit_direction": "Provides a clean long-horizon coding denominator without adding premature Docker maintenance overhead.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Trigger fires when P1 DS41F-1214 KLD/placement clears and a Dockerized long-horizon agentic benchmark window is scheduled.",
      "closure_basis": "Monitor only; Pier air-gapped allowlist pattern already fed into P1."
    },
    "M5": {
      "project_objective": "Gate new FP6 E3M2 ggml weight types, mixed-type K/V FA kernels, and Muse-Glimmer-1.5 GSQ-RCO behind offline quality deltas.",
      "implementation_ref": "llama.cpp@b50185a54 {ggml.h,ggml-cuda/fattn.cu}; intake-4537,4510,4519.",
      "gap": "FP6 E3M2 lacks KLD proof over existing Q6_K/Q8_0; mixed f16-K/q8_0-V FA requires GGML_CUDA_FA_ALL_QUANTS compile-time expansion; Muse-Glimmer-1.5 GSQ-RCO is secondary to vision queue priorities.",
      "operational_change": "Gate any new FP6 E3M2 ggml type on offline KLD vs Q6_K/Q8_0, gate mixed K/V FA kernels on P7 layer-0 K-only vs whole-layer-0 f16 delta, and track Muse-Glimmer-1.5 GSQ-RCO in vision monitor.",
      "benefit_direction": "Avoids ggml type proliferation and HIP compile-time bloat unless offline quality screens prove material upside.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Triggers fire on P7 functional-calibration delta or explicit FP6/vision queue scheduling.",
      "closure_basis": "Monitor only."
    },
    "M6": {
      "project_objective": "Maintain architectural readiness for future multi-XCD CDNA3+ GPUs, sDMA collectives, and shared /dev/shm CPU KV write-back pools.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/numa-placement-and-contention.md; epyc-orchestrator@c7e062aff prefix_history.py; intake-4506,4523,4553,4527.",
      "gap": "Single-GCD MI210 lacks multi-XCD CPX/xGMI domains and current serving runs single-GPU/hybrid rather than multi-GPU TP/EP collectives or cross-process /dev/shm KV write-back.",
      "operational_change": "Retain MI300X CPX/xGMI placement, sDMA broadcast/swap collectives, and Tandem /dev/shm write-back hints as future-hardware monitor pointers while P11 tests 2x MI210 PCIe Gen4 p2p.",
      "benefit_direction": "Preserves hardware-evolution design patterns without distracting from single-GCD MI210 + EPYC 9655 bottlenecks.",
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "execution_conditions": "Trigger fires if multi-GPU TP/EP serving or CDNA3+/MI300X hardware enters the fleet.",
      "closure_basis": "Monitor only; 2x MI210 PCIe Gen4 work lives in P11."
    },
    "K1": {
      "project_objective": "Correct the steering premise on FlashAdapter-KV vs COLAB-PHOTON-V3-LONGCTX-QWEN4-1 and record LatentIndex DSA-native boundary.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/{colab-training-program.md,long-context-program.md}; llama.cpp@b50185a54 src/models/deepseek41.cpp; intake-4511,4530.",
      "gap": "Steering #13 assumed FlashAdapter-KV fixes Wave-5 COLAB-PHOTON-V3-LONGCTX-QWEN4-1 16K-32K failure and needs NVMe io_uring; FULL read proves Qwen4 already has native QSA, 2M fits 1x MI210, and Photon-V3 failed KV-compression KLD.",
      "operational_change": "Record factual scope correction so FlashAdapter-KV is evaluated strictly for dense non-QSA 27B-class GQA (P8/M2) and LatentIndex RRR is not ported to DS41F (which already has native index reuse + dsv41_cand_compact_enabled).",
      "benefit_direction": "Prevents misdirected 4-10 G4-h Colab spend and redundant DS41F indexer work.",
      "owner": "handoffs/active/colab-training-program.md",
      "execution_conditions": "Permanent architectural knowledge record; no execution required.",
      "closure_basis": "Knowledge-only closure accompanying P8 and M2."
    },
    "K2": {
      "project_objective": "Enforce strict anchor custody on pdf_fallback intake-4531 and record Wave-1 bibliographic verification repairs.",
      "implementation_ref": "epyc-root@c84f3f5b7 research/intake_index.yaml; intake-4531,4538.",
      "gap": "arXiv:2609.36322 (intake-4531) lacked HTML and fell back to unanchored PDF; ATP's bibliography mis-cited Guo et al. 2024 as 2024.emnlp-main.824 (an Emakhuwa MT paper); two bibliography links (OpenReview 9xteuRjHr7, ACM DOI 10.1145/3770855.3817981) were unfetchable.",
      "operational_change": "Keep intake-4531 at stage1-unverified with zero unanchored numeric claims promoted, record arXiv:2406.12335 (intake-4538) as the verified Value-Norm source, and log the two paywalled/JS bib URLs as unavailable.",
      "benefit_direction": "Maintains 100% anchor provenance integrity across all 56 entries and prevents citation poisoning in the KB.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Ongoing custody rule; no separate task required.",
      "closure_basis": "Knowledge-only custody closure."
    },
    "K3": {
      "project_objective": "Close already-integrated DFlash drafter, non-applicable custom-RTL/Hopper-FP8 components, and untrusted HF GGUF numParameters metadata.",
      "implementation_ref": "llama.cpp@b50185a54 {common/speculative.cpp,conversion/qwen.py,ggml-cuda/mma.cuh}; intake-4543,4536,4504,4519.",
      "gap": "z-lab/Qwen3-4B-DFlash-b16 is already supported in llama.cpp; AxCore Verilog RTL and Hopper sm_90a FP8 WGMMA cannot execute on MI210; HF numParameters on multi-shard GGUF repos misreports single-shard size.",
      "operational_change": "Record already_integrated status for intake-4543, hardware-boundary declines for AxCore RTL and Hopper FP8 WGMMA (extracting FP16 MFMA principles into P2), and an intake sizing rule ignoring HF numParameters on GGUF repos.",
      "benefit_direction": "Prevents duplicate DFlash integration, non-transferable hardware ports, and sizing errors during future GGUF intakes.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Permanent technical reference; no execution required.",
      "closure_basis": "Knowledge-only closure."
    },
    "K4": {
      "project_objective": "Codify cross-cutting evaluation guardrails and MemAP-code skeleton boundaries distilled from the 56-source sweep.",
      "implementation_ref": "epyc-root@c84f3f5b7 handoffs/active/{quantization-and-low-bit.md,long-context-program.md,memory-program.md}; intake-4501,4510,4512,4514,4539.",
      "gap": "Benchmark claims across MoE surrogates, KV quantization, and KV eviction frequently conflate diagnostic surgery with deployable policies, leak questions during eviction, or compare nominal caps rather than matched retained memory.",
      "operational_change": "Codify five mandatory review checks: (1) matched-read + swapped-state negative controls (4501), (2) question-agnostic context-before-question eviction (4539/4512), (3) separate iso-cap vs matched-retention accounting (4512), (4) KeepL0 diagnostic vs deployable policy split (4510), and (5) MemAP-code NotImplementedError skeleton status (4514).",
      "benefit_direction": "Prevents false-positive promotion gates across INF-59, INF-77, INF-80, and memory programs.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Permanent evaluation-hygiene standard; applied across P1-P11.",
      "closure_basis": "Knowledge-only closure."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-4500, intake-3046, intake-4516, intake-4517, intake-4519, intake-4550, intake-4518, intake-4551",
      "implementation_ref": "llama.cpp@b50185a54 LLM_ARCH_DEEPSEEK41/iqk/mmq; epyc-root@c84f3f5b7 INF-77/INF-80",
      "mechanism": "GSQ-RCO non-uniform GGUFs (DS41F-1214 IQ1_M/IQ1_S & 50%-pruned Q38FN-Coder 29.6 GB) + matched render/grammar/allowlist hygiene",
      "consumer": "cpu-gpu-hybrid & text-serving (2x MI210 + EPYC 9655)",
      "application": "Offline KLD/T4 + BF16-vs-IQ4_NL Engram arm + 2x MI210/-ncmoe placement + RCO priors + Q38FN-Coder A/B + render/PR#32381 grammar",
      "disposition": "actionable",
      "ledger_ids": [
        "L1",
        "L2",
        "L3",
        "L5",
        "L24"
      ],
      "basis": "Operator-requested Steering #1; FULL reread of intake-3046 + 3 rco-allocation.txt dumps + Wave-2 Q38FN-Coder discovery."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-4515, intake-4546, intake-4547, intake-4548, intake-4549",
      "implementation_ref": "llama.cpp@b50185a54 LLM_ARCH_GLM_DSA (LLM_ARCH_GLM_LOOP absent; mmq.cu lacks IQ1_M)",
      "mechanism": "GLM-5.4 Loop Transformer (78 phys / 106 logical layers) + GSQ-RCO IQ1_M/IQ2_XXS (~17 GB non-expert + DDR5 experts)",
      "consumer": "cpu-gpu-hybrid & model-evaluation-queue",
      "application": "Feed 150 IQ1_M routed tensors into P2 gfx90a MMQ & RCO priors into P1; track PR #35707 + unedited 4546 hybrid placement in M1",
      "disposition": "actionable",
      "ledger_ids": [
        "L2",
        "L5",
        "L21"
      ],
      "basis": "Mid-run operator Stage-1 addition (Steering #15); PR #35707 is still open (1/2 approvals) and needs build_attn_inp_k_dsa_iswa."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-4501, intake-4520",
      "implementation_ref": "llama.cpp@b50185a54 ggml_compute_forward_mul_mat_id & deepseek41.cpp; model_registry.yaml@c7e062aff",
      "mechanism": "O(1) epoch-membership indexer parallelization, NPS4 expert-union oracle verification ceiling, 1s decodebench p05 tail, negative controls",
      "consumer": "epyc-cpu & cpu-gpu-hybrid (INF-70/INF-77)",
      "application": "0 bit-diff indexer port + NPS4 routed-byte/oracle W1-W8 ceiling + BF16 cross-device wait ablation",
      "disposition": "actionable",
      "ledger_ids": [
        "L6",
        "L29"
      ],
      "basis": "Steering #2; directly transfers to EPYC 9655 + MI210 hybrid DS41F serving."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-4502, intake-4540, intake-4541, intake-4542",
      "implementation_ref": "llama.cpp@b50185a54 lightning-indexer.cu & ops.cpp GGML_CPU_LID_VNNI",
      "mechanism": "64/32-to-1 ReLU-free Linear Indexer head folding + MISA head-axis routing + PIVOT query-group proxy scan",
      "consumer": "cpu-gpu-hybrid & epyc-cpu (INF-77)",
      "application": "Prefill Amdahl profile + 0-GPU recall replay across Linear/MISA/PIVOT + conditional AVX-512/gfx90a port",
      "disposition": "actionable",
      "ledger_ids": [
        "L7",
        "L23"
      ],
      "basis": "Steering #3; FP8 MMA non-transferable on gfx90a, mapped cleanly to AVX-512 VNNI & FP16/INT8 MFMA."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-4503, intake-4521, intake-4522",
      "implementation_ref": "llama.cpp@b50185a54 top-k.cu & ops.cpp; EIR@478a77892 QSA-GVR-TOPK-1",
      "mechanism": "Adaptive dual-rank self-sampling + 256-bin wave64 LDS histogram + stride-s nested-rescue radix + AVX-512 score gate / LiteDSA KV-union",
      "consumer": "cpu-gpu-hybrid & epyc-cpu (INF-59/INF-65/INF-77)",
      "application": "Extend QSA-GVR-TOPK-1 on gfx90a wave64 and Zen 5 AVX-512 preserving exactness & graph-replay workspace",
      "disposition": "actionable",
      "ledger_ids": [
        "L8"
      ],
      "basis": "Steering #4; wave64 ballot/LDS 64 KB layout and AVX-512 private histogram verified viable without cluster DSMEM."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-4504, intake-4505, intake-4537, intake-4536",
      "implementation_ref": "llama.cpp@b50185a54 exl3.cu stage2_mfma & mma.cuh",
      "mechanism": "Register-resident VGPR dequant to FP16 MFMA (TC-FPx + TensorBridge), issue-first VALU/MFMA pipelining, ds_read_b128 preinterleave",
      "consumer": "cpu-gpu-hybrid (INF-65 AutoKernel & INF-80 EXL3/MXFP4)",
      "application": "Prototype VGPR-resident FP16 MFMA path on MI210 gfx90a with exact default rounding & AxCore CPU error oracle",
      "disposition": "actionable",
      "ledger_ids": [
        "L4",
        "L25",
        "L29"
      ],
      "basis": "Steering #5; Hopper FP8 WGMMA replaced by FP6-LLM/TC-FPx FP16 MFMA path directly executable on gfx90a."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-4506, intake-4523, intake-4553",
      "implementation_ref": "epyc-root@c84f3f5b7 HIP-AR-SDMA-AND-LAYOUT-PROXY-1 & numa-placement-and-contention.md; llama.cpp ggml-cuda.cu",
      "mechanism": "AMD-DMA-Latte p2p sDMA phase breakdown, Push/Pull & SDMA/CU back-to-back copy batching, PCIe/NPS4 locality & queue serialization",
      "consumer": "cpu-gpu-hybrid & epyc-cpu (INF-45 / 2x MI210)",
      "application": "Run AMD-DMA-Latte phase breakdown and transport-interference matrix across 2x MI210 PCIe Gen4",
      "disposition": "actionable",
      "ledger_ids": [
        "L20",
        "L26"
      ],
      "basis": "Steering #6; single-GCD MI210 extracts PCIe/SDMA/queue isolation while deferring MI300X CPX/xGMI to M6."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-4507, intake-4528, intake-4554, intake-4544, intake-4543",
      "implementation_ref": "llama.cpp@b50185a54 speculative-tree.cpp (LLAMA_DTREE_POLICY=1), gated_delta_net.cu (AK-DTREE-2), conversion/qwen.py",
      "mechanism": "Pair-scored DFlash2 greedy tree + CaDDTree convex C_v(n,ctx) stop + FA tail-only mask + inverse-free GDN Neumann tree verify + speculators config",
      "consumer": "text-serving (INF-50 DFlash2 & Qwen4 GDN)",
      "application": "Paired MI210 ABBA on LLAMA_DTREE_POLICY=1 + CaDDTree + FA mask profile + FP32 GDN Neumann simulator + converter remap",
      "disposition": "actionable",
      "ledger_ids": [
        "L9",
        "L10",
        "L29"
      ],
      "basis": "Steering #7; code audit revealed LLAMA_DTREE_POLICY=1 already exists as opt-in and z-lab DFlash (4543) is already integrated."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-4509, intake-4525, intake-4527, intake-4526, intake-4524, intake-4552",
      "implementation_ref": "epyc-orchestrator@c7e062aff SharedKVPoolAdmission, ToolWaitHistogram, compaction.py",
      "mechanism": "RampMeter/SALT/Tandem session-boundary anti-metastability admission + CARTA pending-span compaction + AISim fail-closed support matrix",
      "consumer": "text-serving & routing-program (Wave CX / S3 bursts)",
      "application": "Default-OFF 3-policy session admission comparator + CARTA pending-plan prototype + AISim fail-closed support matrix",
      "disposition": "actionable",
      "ledger_ids": [
        "L17",
        "L18",
        "L26"
      ],
      "basis": "Steering #8; directly reuses existing Barter ToolWaitHistogram and SharedKVPoolAdmission."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-4510, intake-4529",
      "implementation_ref": "llama.cpp@b50185a54 llama-kv-cache.cpp & llama-kvq-dump.cpp; EIR kvq_kmean_sim.py",
      "mechanism": "KeepL0 layer-0 key protection + functional calibration + error-direction controls + KVTuner Pareto layer clustering",
      "consumer": "text-serving & epyc-cpu (INF-80 KV quant)",
      "application": "Offline CPU functional-calibration/KVTuner sweep + blk.0.attn_k.bias guard + per-layer f16 override scope",
      "disposition": "actionable",
      "ledger_ids": [
        "L13",
        "L25",
        "L29"
      ],
      "basis": "Steering #9; separates KeepL0 diagnostic (6%->89%) from deployable BF16/F16 layer-0 policy and leverages existing K/Q dump infrastructure."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-4512, intake-4538, intake-4539",
      "implementation_ref": "llama.cpp@b50185a54 llama-kv-compress.cpp; EIR eval_expected_attention.py & attention_matching.py",
      "mechanism": "Adaptive Top-p (ATP) runtime per-layer KV sizing + Value-Norm scoring + Ada-KV global Top-B + question-agnostic protocol",
      "consumer": "text-serving & cpu-gpu-hybrid (INF-59)",
      "application": "CPU reference ATP/Value-Norm/Ada-KV controllers under question-agnostic & matched-retention accounting before HIP port",
      "disposition": "actionable",
      "ledger_ids": [
        "L16",
        "L23",
        "L28",
        "L29"
      ],
      "basis": "Steering #10; caught broken upstream emnlp-main.824 citation and replaced with arXiv:2406.12335 (intake-4538)."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-4513, intake-4514, intake-4534, intake-4535",
      "implementation_ref": "epyc-orchestrator@c7e062aff orchestration/repl_memory/{swm_lite.py,skill_bank.py,muse_engram_cmd_recall.py}",
      "mechanism": "MemAP executable symbolic control selector + NSI typed workflow graphs & trace-consistency merge checks",
      "consumer": "memory-memrl-skillbank (MEM-SWM-LITE-AND-RETRO-FLAG-1)",
      "application": "Default-OFF MemAP/NSI host selector + crowding probe + 5-arm frozen-trace comparator",
      "disposition": "actionable",
      "ledger_ids": [
        "L19",
        "L29"
      ],
      "basis": "Steering #11; MemAP-code confirmed skeleton-only (NotImplementedError), so patterns are cleanly implemented over existing swm_lite/SkillBank."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-4508, intake-4545",
      "implementation_ref": "epyc-root@c84f3f5b7 colab-training-program.md; EIR df2_colab_trainer.py/df2_model.py",
      "mechanism": "DraftPort affine hidden-state donor bridge + character-end token bridge + SpecForge target-regenerated calibration",
      "consumer": "colab-inf89 & text-serving (INF-50/INF-89)",
      "application": "0-CU affine export contract + token bridge + Dec-8 addendum gating 0.5-2 G4-h (~7-30 CU) Colab G4 pilot on Qwen4-35B-A3B",
      "disposition": "actionable",
      "ledger_ids": [
        "L11",
        "L12",
        "L22"
      ],
      "basis": "Steering #12; bounded <1.5% CU pilot directly tests cross-checkpoint DFlash2 transferability."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-4511, intake-4530, intake-4531, intake-4532, intake-4533",
      "implementation_ref": "epyc-root@c84f3f5b7 long-context-program.md & colab-training-program.md; retained CAP-B & qsa_topk_traces captures",
      "mechanism": "Per-residue mod-4/mod-8 phase probes, retrieval-head calibration, R_head recall, 0-CU FAKV-XLAYER-ALIGN & MLI Jaccard overlap screens",
      "consumer": "text-serving & colab-inf89 (INF-59/INF-89)",
      "application": "Run 0-CU offline alignment/overlap screens and residue/head probes; correct Steering #13 premise in K1 and hold dense-27B Colab pilot in M2",
      "disposition": "actionable",
      "ledger_ids": [
        "L14",
        "L15",
        "L22",
        "L23",
        "L27",
        "L28"
      ],
      "basis": "Steering #13; FULL read proved FlashAdapter-KV targets dense non-QSA GQA, not Qwen4 Photon-V3 KLD failure, saving 4-10 G4-h unless 0-CU CAP-B 27B alignment passes."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "L1",
      "source": "intake-4500, intake-3046",
      "action": "Download DS41F-1214 GSQ-RCO IQ1_M + Engram-IQ4_NL, run offline KLD/T4 holdout with A/A floor and BF16-vs-IQ4_NL Engram delta arm, and benchmark 2x MI210 + -ncmoe vs C26 hybrid",
      "terminal_mapping": "P1 / DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1"
    },
    {
      "ledger_id": "L2",
      "source": "intake-4500, intake-4515, intake-4546, intake-4550",
      "action": "Fold DS41F/GLM-5.4 RCO allocation priors into GGUF-RECIPE-REFTRACES and run load-check + coder/general/KLD A/B on 50%-pruned Q38FN-GSQ-RCO-Coder (29.6 GB single-MI210 resident)",
      "terminal_mapping": "P1 / QUANT-RCO-PRIOR-AND-Q38FN-CODER-1"
    },
    {
      "ledger_id": "L3",
      "source": "intake-4516, intake-4517, intake-4518, intake-4551",
      "action": "Add 20-conversation DS41F-1214 golden prompt-render diff, port PR #32381 Inkling lazy tool-call grammar + early return, and document Pier air-gapped allowlist beside bwrap_isolation.py",
      "terminal_mapping": "P1 / HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1"
    },
    {
      "ledger_id": "L4",
      "source": "intake-4504, intake-4505, intake-4537, intake-4536",
      "action": "Prototype register-resident FP16 MFMA dequant + issue-first VALU/MFMA pipelining + ds_read_b128 preinterleave on MI210 gfx90a EXL3/MXFP4 with exact default rounding and AxCore CPU oracle",
      "terminal_mapping": "P2 / AK-GFX90A-REG-DEQUANT-MFMA-1"
    },
    {
      "ledger_id": "L5",
      "source": "intake-4500, intake-4515, intake-4546",
      "action": "Add gfx90a HIP MMQ / fused MMID for IQ1_M (serving DS41F + GLM-5.4) and AVX-512 iqk Q8_K_R8 tiled GEMM for Q1_0 (DS41F IQ1_S)",
      "terminal_mapping": "P2 / AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1"
    },
    {
      "ledger_id": "L6",
      "source": "intake-4501, intake-4520",
      "action": "Port O(1) epoch-membership indexer parallelization (0 bit-diff), run NPS4 routed-byte/oracle W1-W8/decodebench p05 ceiling, isolate BF16 gate fusion waits, and enforce negative controls",
      "terminal_mapping": "P3 / DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1"
    },
    {
      "ledger_id": "L7",
      "source": "intake-4502, intake-4540, intake-4541, intake-4542",
      "action": "Profile DS41F prefill indexer Amdahl share, run 0-GPU Linear Indexer / MISA / PIVOT replay, and conditionally prototype AVX-512 VNNI + gfx90a wave64 Linear Indexer with S_min(B) crossover",
      "terminal_mapping": "P3 / DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1"
    },
    {
      "ledger_id": "L8",
      "source": "intake-4503, intake-4521, intake-4522",
      "action": "Extend QSA-GVR-TOPK-1 with dual-rank self-sampling + 256-bin wave64 LDS histogram + stride-s nested-rescue radix front-end, plus CPU AVX-512 score gate & LiteDSA 16-query KV-union gather",
      "terminal_mapping": "P4 / QSA-GVR-SELF-SAMPLE-TOPK-1"
    },
    {
      "ledger_id": "L9",
      "source": "intake-4507, intake-4528, intake-4554",
      "action": "Run MI210 ABBA on LLAMA_DTREE_POLICY=1 pair-scored greedy builder + CaDDTree throughput-optimal stop over measured C_v(n, ctx), rocprofv3 FA mask share, and fold MoE tree expert-union tax",
      "terminal_mapping": "P5 / SPEC-PASTREE-CADDTREE-POLICY-AB-1"
    },
    {
      "ledger_id": "L10",
      "source": "intake-4507, intake-4544",
      "action": "Verify FP32 CPU reference of inverse-free GDN Neumann series vs AK-DTREE-2 recurrent tree walk and add RedHatAI speculators-format DFlash2 config remap tests in conversion/qwen.py",
      "terminal_mapping": "P5 / SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1"
    },
    {
      "ledger_id": "L11",
      "source": "intake-4508, intake-4545",
      "action": "Complete 0-CU DraftPort affine-encoder export contract, reference character-end token bridge + residual verifier, SpecForge target-regenerated calibration hygiene, and Dec-8 policy addendum",
      "terminal_mapping": "P6 / COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1"
    },
    {
      "ledger_id": "L12",
      "source": "intake-4508",
      "action": "Execute gated 0.5-2 G4-h (~7-30 CU) Colab Blackwell G4 affine-only DraftPort pilot on released Qwen4-35B-A3B and validate exported GGUF locally via full-vocab KLD + paired ABBA",
      "terminal_mapping": "P6 / COLAB-DRAFTPORT-QWEN4-PILOT-1"
    },
    {
      "ledger_id": "L13",
      "source": "intake-4510, intake-4529",
      "action": "Run offline CPU KeepL0 functional-calibration + error-direction control arms + KVTuner Pareto layer-clustering, add blk.0.attn_k.bias KLD launch guard, and scope per-layer f16 KV override",
      "terminal_mapping": "P7 / KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1"
    },
    {
      "ledger_id": "L14",
      "source": "intake-4511, intake-4530, intake-4531, intake-4532",
      "action": "Add t mod 4 / t mod 8 phase-residue needle probes with In-sequence Padding, exact-mass oracle & retrieval-head calibration, and LatentIndex R_head compaction recall diagnostics",
      "terminal_mapping": "P8 / QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1"
    },
    {
      "ledger_id": "L15",
      "source": "intake-4511, intake-4533",
      "action": "Run 0-CU offline FAKV-XLAYER-ALIGN screen on CAP-B 27B captures and QSA-MLI-XLAYER-OVERLAP-SCREEN-1 on retained qsa_topk_traces_20261212 traces before any Colab or HIP stream spend",
      "terminal_mapping": "P8 / QSA-FAKV-XLAYER-AND-MLI-SCREEN-1"
    },
    {
      "ledger_id": "L16",
      "source": "intake-4512, intake-4538, intake-4539",
      "action": "Implement CPU reference ATP + Value-Norm + Ada-KV global Top-B eviction controllers enforcing question-agnostic protocol and iso-cap vs matched-retention accounting",
      "terminal_mapping": "P9 / KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1"
    },
    {
      "ledger_id": "L17",
      "source": "intake-4509, intake-4525, intake-4527",
      "action": "Build default-OFF session-boundary admission controller and 3-policy burst-replay comparator (RampMeter, SALT fail-fast 429, Tandem WSPT + full paused context) above SharedKVPoolAdmission",
      "terminal_mapping": "P10 / ORCH-RAMPMETER-SALT-SESSION-GATE-1"
    },
    {
      "ledger_id": "L18",
      "source": "intake-4526, intake-4524, intake-4552",
      "action": "Prototype CARTA pending token-span compaction plan & recoverable tool-result re-fetch pricing and build AISim-style fail-closed model x backend x hardware support-vs-accuracy matrix",
      "terminal_mapping": "P10 / ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1"
    },
    {
      "ledger_id": "L19",
      "source": "intake-4513, intake-4514, intake-4534, intake-4535",
      "action": "Extend swm_lite.py/SkillBank/muse_engram_cmd_recall with default-OFF MemAP executable selector + NSI typed workflow-graph & trace-consistency checks and run crowding + 5-arm comparator",
      "terminal_mapping": "P11 / MEM-MEMAP-NSI-EXEC-SELECTOR-1"
    },
    {
      "ledger_id": "L20",
      "source": "intake-4506, intake-4523, intake-4553",
      "action": "Build and run AMDResearch/AMD-DMA-Latte p2p sDMA phase-breakdown + Push/Pull & SDMA/CU interference matrix + PCIe/NPS4 locality checks across 2x MI210",
      "terminal_mapping": "P11 / NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1"
    },
    {
      "ledger_id": "L21",
      "source": "intake-4515, intake-4546, intake-4547, intake-4548, intake-4549",
      "action": "Watch upstream llama.cpp PR #35707 (GLM-5.4 Loop Transformer) + build_attn_inp_k_dsa_iswa prerequisite and hold ~17 GB MI210 non-expert + DDR5 expert hybrid placement model (preferring unedited intake-4546) for operator decision",
      "terminal_mapping": "M1"
    },
    {
      "ledger_id": "L22",
      "source": "intake-4511, intake-4545, intake-4540, intake-4526",
      "action": "Gate conditional 4-10 G4-h dense-27B FlashAdapter-KV Colab pilot on P8 0-CU FAKV-XLAYER-ALIGN GO + spend approval; keep SpecForge TTT / TransArch conversion / CARTA 9B CUDA reproduction dormant",
      "terminal_mapping": "M2"
    },
    {
      "ledger_id": "L23",
      "source": "intake-4533, intake-4502, intake-4512, intake-4538, intake-4539, intake-4541, intake-4542",
      "action": "Gate QSA-MLI-STREAM-1 side-stream overlap on P8 Jaccard screen, Q38FN 4-head Linear Indexer on >=10% share, MISA/PIVOT composition on P3 screens, and ATP/Ada-KV HIP physical reclamation on P9 CPU reference",
      "terminal_mapping": "M3"
    },
    {
      "ledger_id": "L24",
      "source": "intake-3046, intake-4518, intake-4551",
      "action": "Monitor DeepSWE 1.1 (fixed 113 denominator, ATIF v1.7 fields) and DSpark --spec-draft-sampling probabilistic parity for matched DS41F-1214 long-horizon agent evaluation",
      "terminal_mapping": "M4"
    },
    {
      "ledger_id": "L25",
      "source": "intake-4537, intake-4510, intake-4519",
      "action": "Gate any new FP6 E3M2 ggml weight type on full-vocab KLD vs Q6_K/Q8_0, mixed f16-K/q8_0-V FA kernels on P7 functional-calibration delta, and monitor Muse-Glimmer-1.5 GSQ-RCO for vision lane",
      "terminal_mapping": "M5"
    },
    {
      "ledger_id": "L26",
      "source": "intake-4506, intake-4523, intake-4553, intake-4527",
      "action": "Monitor MI300X CPX/xGMI multi-XCD placement, sDMA broadcast/swap collectives, and Tandem /dev/shm write-back CPU KV pool for future multi-GPU/TP hardware",
      "terminal_mapping": "M6"
    },
    {
      "ledger_id": "L27",
      "source": "intake-4511, intake-4530",
      "action": "Record steering-premise correction that FlashAdapter-KV does not target COLAB-PHOTON-V3-LONGCTX-QWEN4-1's 16K-32K KV-compression KLD failure (nor is NVMe tier needed while 2M fits 1x MI210), and LatentIndex RRR is DSA-native only",
      "terminal_mapping": "K1"
    },
    {
      "ledger_id": "L28",
      "source": "intake-4531, intake-4538",
      "action": "Keep pdf_fallback intake-4531 at stage1-unverified custody (qualitative probe prior only), record broken upstream ATP citation replacement (emnlp-main.824 -> arXiv:2406.12335 intake-4538), and record 2 unfetchable bib links as unavailable",
      "terminal_mapping": "K2"
    },
    {
      "ledger_id": "L29",
      "source": "intake-4543, intake-4536, intake-4504, intake-4519, intake-4501, intake-4510, intake-4512, intake-4514, intake-4539",
      "action": "Record already_integrated DFlash (intake-4543), non-applicable AxCore RTL/Hopper FP8 WGMMA, untrusted HF numParameters, MemAP-code skeleton stubs, and cross-cutting negative-control/question-agnostic/iso-cap evaluation guardrails",
      "terminal_mapping": "K3 / K4"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "verbatim": "https://huggingface.co/ISTA-DASLab/DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF and https://github.com/IST-DASLab/GSQ-RCO-eval (REQUESTED BY DANIELE, via @mhelcig thread, 2026-12-22): Non-uniform GSQ-RCO GGUFs of DeepSeek-V4.1-Flash-1214 (763.2B total, 551.9B backbone + 196.6B Engram) at IQ1_S (1.50 bpw, 103.84 GB), IQ1_M (1.75 bpw, 121.04 GB), and IQ2_XXS (2.00 bpw, 138.81 GB) plus shared Engram-IQ4_NL.gguf (110.60 GB) and dspark-DeepSeek-V4.1-Flash-1214-MXFP4.gguf (8.51 GB). Reported numbers (effort 50, AIME25/GPQA-D/LCB v6 avg vs 93.83 base): IQ1_M 94.00 (100.2%), IQ2_XXS 93.52 (99.7%), IQ1_S 92.81 (98.9%) — caveat: evaluated with BF16 Engram, not IQ4_NL Engram. DSpark draft on 1-2x H200: 1.17-1.26x at temp 1.0 (44-52% accept), 1.47-1.51x greedy. Target hardware: llama.cpp CPU/GPU (runs on EPYC 9655 DDR5; IQ1_S/IQ1_M approach 2x MI210 128 GB VRAM fit). Value: Directly evaluate vs native DeepSeek-V4.1-Flash-1214 MXFP4 for INF-77 and INF-80 — audit rco-allocation.txt, iqk AVX-512 vs gfx90a HIP vec_dot kernels for Q1_0/IQ1_S/IQ1_M/IQ2_XXS, DSpark acceptance, BF16-vs-IQ4_NL Engram eval gap, and KLD/T4 holdout.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Routed into P1 (DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1 + QUANT-RCO-PRIOR-AND-Q38FN-CODER-1 + HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1), P2 (AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1), and M4 (DeepSWE/DSpark); FULL reread of intake-3046 + 3 rco-allocation.txt dumps + Wave-2 Q38FN-Coder 29.6 GB discovery completed."
    },
    {
      "seq": 2,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38926 (Profiling Batch-1 Serving for a Frozen 552B Sparse MoE): Pre-registered 0 bit-diff ABBA falsification study on a frozen 552B sparse MoE at batch-1 with strict p05 tail guarantees on dual-socket DDR4 (107.6 GB/s) + 2x P40 + 1 GbE external-table server. Reported numbers: batched TCP cuts external-table latency 129.7->0.685 ms/tok (p05 decode 3.95->11.49 tok/s), oracle 8-tok spec saturates at 16.0-16.5 tok/s (13.275 GB/step), O(1) epoch-membership indexer parallelization yields 14.5-16.3x at 0 bit-diff (BF16 gate fusion regresses GPU wait +53%), LogSumExp surface cuts layer-20 time 15.1-28.5%. Target hardware: CPU+GPU hybrid (directly transferable to EPYC 9655 + MI210). Value: Direct INF-77 and INF-70 reference for 552B MoE bandwidth walls, negative results on zero-read linear surrogates, and O(1) epoch-membership indexer parallelization.",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Routed into P3 (DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1) and K4 (matched-read/swapped-state negative controls); Wave-1 companion repo i-Qbu/singul (intake-4520) also deep-dived."
    },
    {
      "seq": 3,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38694 (Linear Indexer: Understanding and Accelerating DeepSeek Sparse Attention): Training-free removal of head-wise ReLUs in DeepSeek Lightning Indexer folds 64 weighted query heads into 1 dot product before global scan (optional exact rerank of shortlist). Reported numbers: Lightning Indexer is 33.3% of 256K prefill GPU busy time on V4-Flash; Linear Indexer hits 10.4x indexer speedup and 1.39x end-to-end TTFT at 256K on NVIDIA H20 (1.73x TTFT on DeepSeek-V3.2 at 128K) with comparable LongBench-v2/RULER quality. Target hardware: CUDA/H20 (not ROCm). Value: Direct INF-77 long-context prefill win if ported to llama.cpp HIP/AVX-512.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\nCheck: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n(Specifically: 64-to-1 query-head folding prior to global key scan, shortlist size vs exact-rerank crossover, and fused dot-product + top-k dispatch on wave64/AVX-512.)",
      "disposition": "planned",
      "plan_ref": "P3",
      "reason": "Routed into P3 (DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1) with AVX-512 VNNI & gfx90a wave64 FP16/INT8 MFMA mapping (no FP8 on MI210) plus Wave-1 MISA/PIVOT comparators and M3 Q38FN 4-head monitor."
    },
    {
      "seq": 4,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38217 (Self-Sampling Guess-Verify-Refine Top-K Selection): Stateless single-pass exact top-K selection for long-context sparse attention via sector-aligned row sampling + 256-bin histogram around rank K. Reported numbers: 98.74% first-pass success on B200; 4.98-6.10x geomean over radix on H100/H200/H20-3e/B200/Rubin; 1.49x over fastest of SGLang/FlashInfer/DeepSelect; single-request TPOT -9.2 to -18.7% (no spec) and -5.7 to -14.2% (3-tok spec). Target hardware: NVIDIA Hopper/Blackwell/Rubin (not ROCm). Value: Fast exact top-K primitive for INF-77 sparse attention and AutoKernel/INF-65 MoE top-k kernels.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\nCheck: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n(Specifically: sector-aligned stride sampling for dual-rank admission anchors, 256-bin histogram layout inside 64 KB LDS with wave64 atomics, and single-pass verify/fallback staging.)",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "Routed into P4 (QSA-GVR-SELF-SAMPLE-TOPK-1) combining dual-rank 256-bin wave64 LDS histogram with Wave-1 LiteTopK (intake-4521) and HPC-Ops nested rescue (intake-4522) without Hopper DSMEM."
    },
    {
      "seq": 5,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.39491 and https://github.com/CLab-HKUST-GZ/atc26-tensorbridge (TensorBridge): Software-defined NVFP4-to-FP8 register-level operand construction on Hopper using integer shift-and-add FPMA on CUDA cores so Tensor Cores stay on WGMMA. Reported numbers: 71.98% zero-shot avg (-0.28 pts vs BF16), 1.15x over vLLM CUTLASS W4A8, 2.62x over NVFP4A16 Marlin. Target hardware: NVIDIA Hopper FP8 Tensor Cores (MI210/gfx90a has no FP8 MFMA). Value: Register-level dequant design pattern for INF-80 EXL3/MXFP4 and INF-65 AutoKernel MFMA kernels.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\nCheck: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n(Specifically: ALU shift-and-add FPMA dequantization directly in VGPRs into FP16/BF16 MFMA operands without LDS weight expansion, and dual-issue VALU/MFMA hiding.)",
      "disposition": "planned",
      "plan_ref": "P2",
      "reason": "Routed into P2 (AK-GFX90A-REG-DEQUANT-MFMA-1) pairing TensorBridge principles with Wave-1 FP6-LLM/TC-FPx (intake-4537) for gfx90a FP16 MFMA + AxCore CPU error oracle (intake-4536); Hopper FP8 WGMMA declined in K3."
    },
    {
      "seq": 6,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.39729 (Characterizing and Optimizing LLM Serving on Chiplet GPUs): Chiplet-aware disaggregated serving atop vLLM on 8x MI300X addressing cross-die sync, shared I/O contention, link asymmetry, and die-level isolation. Reported numbers: up to 5.08x throughput and 16.3x lower tail latency vs colocated serving on 30B-671B LLMs, eliminating TP crashes. Target hardware: 8x MI300X (CDNA3 multi-XCD; does not run as-is on single-GCD MI210/gfx90a). Value: Architectural prep for future 2x MI210 PCIe Gen4 placement and INF-45 contention isolation.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\nCheck: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n(Specifically: transport selection by physical PCIe/NUMA datapath, hardware-aware stream/queue placement, and concurrent compute-vs-transfer isolation.)",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Routed into P11 (NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1) incorporating Wave-1/2 DMA-Latte + AMDResearch/AMD-DMA-Latte (intake-4523/4553) for 2x MI210 PCIe Gen4; MI300X CPX/xGMI deferred to M6."
    },
    {
      "seq": 7,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38485 (PASTree: Pairwise-Scored Tree-Based Speculative Decoding for Block-Parallel Drafters): Training-free tree speculative decoding for block diffusion drafters (DFlash/DFlash2) using adjacent-token pairwise scores plus tree-aware verification kernels for both attention and Gated Delta Net (GDN) in SGLang. Reported numbers: 1.17x average speedup over chain baselines and 1.14x over tree baselines. Target hardware: CUDA/SGLang (kernels need HIP/CPU port for llama.cpp). Value: Direct INF-50 DFlash2 + Qwen3.8/Qwen4 GDN upgrade — evaluate pairwise tree scoring and GDN tree-verify kernel for llama.cpp.\nExtract: the performance principles themselves — data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules.\nCheck: whether each principle works on the MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or the Zen 5 EPYC CPU (AVX-512, NPS4).\n(Specifically: tree-topology GDN recurrent-state branching/verification and fused tree-mask attention verification in wave64 HIP and AVX-512.)",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "Routed into P5 (SPEC-PASTREE-CADDTREE-POLICY-AB-1 + SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1), discovering LLAMA_DTREE_POLICY=1 already exists as opt-in and integrating Wave-1/2 CaDDTree (intake-4528/4554) and RedHatAI speculators DFlash2 (intake-4544)."
    },
    {
      "seq": 8,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38927 (RampMeter: Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM Serving): Analytical model + admission controller preventing positive-feedback KV-eviction collapse during agentic arrival bursts. Reported numbers: restores ~90% of calls within SLOs on two production agentic traces. Target hardware: hardware-agnostic serving control (runs directly on epyc-orchestrator / MI210). Value: Direct input to epyc-orchestrator concurrency/admission control under Wave CX / S3 bursts.",
      "disposition": "planned",
      "plan_ref": "P10",
      "reason": "Routed into P10 (ORCH-RAMPMETER-SALT-SESSION-GATE-1 + ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1) grounded in SharedKVPoolAdmission + Barter ToolWaitHistogram and expanded with Wave-1/2 SALT, Tandem, CARTA, and AISim PR #41."
    },
    {
      "seq": 9,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38796 (KeepL0: Locating the Errors That Matter in a Quantized KV Cache): Shows layer-0 key shared-offset rounding drives quantized KV collapse (5.44% error energy removal lifts math 6%->89%); keeping only layer-0 keys in FP16/FP32 (+512 B/tok) recovers 169/200 unseen math problems while retaining 98.25% FP8 capacity within 1% median decode throughput. Target hardware: vLLM/CUDA benchmarked, fully portable to llama.cpp gfx90a HIP and EPYC AVX-512. Value: Trivial, high-leverage KV-quant KLD/quality win for llama.cpp Q8_0/Q4_0 KV caches.",
      "disposition": "planned",
      "plan_ref": "P7",
      "reason": "Routed into P7 (KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1) + M5/K4, separating KeepL0's 6%->89% diagnostic from deployable BF16/F16 layer-0 protection and pairing with Wave-1 KVTuner (intake-4529)."
    },
    {
      "seq": 10,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38937 (Adaptive Top-p KV Cache Eviction, ATP): Training-free runtime KV eviction sizing each layer from prefill attention concentration and adjacent-layer stability under a hard cap. Reported numbers: keeps ~25% of full KV cache under a 50% cap at -0.25 pts on RULER-128K (Qwen3-30B-A3B) and within 1 pt on LongBench across 4 models. Target hardware: hardware-agnostic (directly usable in llama.cpp on MI210/EPYC). Value: Training-free complement to learned KV compression for 64 GB MI210 long-context serving.",
      "disposition": "planned",
      "plan_ref": "P9",
      "reason": "Routed into P9 (KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1) + M3/K2/K4, pairing ATP with Wave-1 Ada-KV question-agnostic protocol (intake-4539) and verified Value-Norm arXiv:2406.12335 (intake-4538 replacing broken emnlp-main.824)."
    },
    {
      "seq": 11,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.38570 and https://github.com/MemoryAsProgram/MemAP-code (Memory as Program, MemAP): Executable symbolic control programs configured by experience replacing advisory text memory. Reported numbers: 61.9% WebArena with GPT-4o, 68.7% with GPT-5, 2x A-MEM Hit@5 at scale. Target hardware: CPU/harness-side (epyc-orchestrator). Value: Direct design reference for MEM-SWM-LITE-AND-RETRO-FLAG-1 executable skills and MemRL.",
      "disposition": "planned",
      "plan_ref": "P11",
      "reason": "Routed into P11 (MEM-MEMAP-NSI-EXEC-SELECTOR-1) + K4, grounding default-OFF MemAP/NSI (intake-4535) executable control directly over swm_lite.py/SkillBank/muse_engram_cmd_recall.py and flagging MemAP-code as skeleton-only."
    },
    {
      "seq": 12,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.39087 (DraftPort: Reusing Parallel Drafters Across Models and Tokenizers): Fits an affine hidden-state map + character-aligned token bridge on a small calibration set to reuse trained DFlash drafters across target models/families. Reported numbers: Qwen3-4B DFlash drafter accelerates Ministral-3-14B by 2.3-2.6x at ~87x less compute than training from scratch. Target hardware: CUDA training on Colab (single GPU, fits easily in 24h chunk). Training is approved on Colab per the Dec 8 decision; GPU-hour budget: est. 0.5-2 G4-h for an initial affine adapter pilot on Qwen4-35B-A3B / upcoming Qwen4-27B. Value: Directly challenges the 0%-transferability constraint in colab-training-program.md and could unlock cheap DFlash2 reuse across Qwen4 checkpoints (INF-50, INF-89).",
      "disposition": "planned",
      "plan_ref": "P6",
      "reason": "Routed into P6 (COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 0-CU prep -> gated COLAB-DRAFTPORT-QWEN4-PILOT-1 0.5-2 G4-h / ~7-30 CU of 2,032.77 CU balance) + Dec-8 policy addendum + SpecForge calibration hygiene (intake-4545)."
    },
    {
      "seq": 13,
      "stage": 1,
      "verbatim": "https://arxiv.org/abs/2612.39343 (FlashAdapter-KV: Post-Training Cross-Layer Latent Indexing for SSD-Based Sparse Attention): Distills head-preserving cross-M-layer INT4 anchor latent keys onto a 100% frozen GQA backbone (50M tokens, single-layer-graph Mass-KL) + io_uring/O_DIRECT NVMe engine. Reported numbers: on frozen Qwen3-8B, restores 32K MK3 to 90-92% (vs 46.0% for cross-head-collapsed keys), leads RULER-128K (68.77%) and 32K Long-CoT AIME (75.00%), reaches 81.38 tok/s at 128K B=32 (4.58x over SparDA-dagger). Target hardware: CUDA training on Colab (single GPU, 24h-checkpointed); inference uses NVMe io_uring on EPYC+MI210. Training is approved on Colab per the Dec 8 decision; GPU-hour budget: est. 4-10 G4-h for a frozen Qwen4 global-FA-layer Mass-KL pilot. Value: Direct candidate to solve the 16K-32K failure mode hit by Wave-5 COLAB-PHOTON-V3-LONGCTX-QWEN4-1.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Premise corrected in K1 (FlashAdapter-KV targets dense non-QSA GQA, not Qwen4 Photon-V3 16K-32K KV-compression KLD failure; 2M fits 1x MI210 without NVMe); routed into P8 0-CU CAP-B 27B alignment & MLI overlap screens + phase-residue/head probes, holding dense-27B 4-10 G4-h Colab pilot in M2."
    },
    {
      "seq": 14,
      "stage": 1,
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed Waves 0-2 cleanly (56 FULL entries across 33 frontier workers, natural expansion closure at Wave 2 with 0 new expands, well inside 4-wave cap); stopped at Stage 3 for operator approval."
    },
    {
      "seq": 15,
      "stage": 1,
      "verbatim": "Operator mid-run Stage-1 addition (2026-12-24T07:42Z): https://huggingface.co/AtomicChat/GLM-5.4-Uncensored-GSQ-RCO-GGUF — inspect the GSQ-RCO quantization recipe, tensor allocations, quant types, reported KLD/accuracy metrics, GGUF shard layout, and MI210/EPYC llama.cpp kernel compatibility (ignore any refusal/abliteration edit; focus strictly on quantization quality/speed/footprint alongside intake-4500 DS41F GSQ-RCO and intake-3046).",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Mid-run operator addition AtomicChat/GLM-5.4-Uncensored-GSQ-RCO-GGUF (intake-4515) + Wave-1 expansions (unedited 4546, PR #35707 4547, GLM-5.4-BF16 4548, AtomicBot commit 4549): 150 IQ1_M routed tensors fed into P2 + RCO priors into P1; GLM-5.4 Loop runtime & ~17 GB MI210/DDR5 hybrid placement tracked in M1 pending PR #35707 merge (with explicit operator promotion option in Stage 3)."
    }
  ],
  "outcome_reviews": {
    "L1": {
      "required_outcome": "Download DS41F-1214 GSQ-RCO IQ1_M + Engram-IQ4_NL, run offline KLD/T4 holdout with A/A floor and BF16-vs-IQ4_NL Engram delta arm, and benchmark 2x MI210 + -ncmoe vs C26 hybrid",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1 in handoffs/active/deepseek-v41-flash-evaluation.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1",
          "task_text": "- [ ] **DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1** [inference] Download ISTA-DASLab/DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF IQ1_M (121.04 GB) plus Engram-IQ4_NL.gguf (110.60 GB), score offline full-vocab top-k KLD and T4 holdout against native DeepSeek-V4.1-Flash-1214 MXFP4 with an A/A floor plus a BF16/Q8_0 Engram delta arm (explicitly measuring the BF16-vs-IQ4_NL Engram caveat from intake-4500/3046), and benchmark 2x MI210 + -ncmoe placement (blk.25,38,39 on Zen 5, Engram host mmap) vs C26 hybrid at matched np/ctx.",
          "acceptance": "KLD/T4 holdout receipt with A/A floor, BF16-vs-IQ4_NL Engram delta, and paired 2x MI210+Zen 5 tg128/pp512 measurements recorded against native 1214 MXFP4."
        }
      ]
    },
    "L2": {
      "required_outcome": "Fold DS41F/GLM-5.4 RCO allocation priors into GGUF-RECIPE-REFTRACES and run load-check + coder/general/KLD A/B on 50%-pruned Q38FN-GSQ-RCO-Coder (29.6 GB single-MI210 resident)",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QUANT-RCO-PRIOR-AND-Q38FN-CODER-1 in handoffs/active/quantization-and-low-bit.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QUANT-RCO-PRIOR-AND-Q38FN-CODER-1",
          "task_text": "- [ ] **QUANT-RCO-PRIOR-AND-Q38FN-CODER-1** [inference] Record the cross-model RCO tensor-allocation priors from DS41F (intake-4500) and GLM-5.4 (intake-4515/4546) (gate=up tied per layer, down_exps prioritized above gate/up, last layer highest precision, attn_kv/q_a Q8_0, indexer/compressor/router BF16) into GGUF-RECIPE-REFTRACES, and run load-check plus coder-suite, general-task, and KLD A/B evaluation on the 50% expert-pruned Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF (29.6 GB single-MI210 resident shard + host n-gram shard, intake-4550) versus unpruned GSQ-RCO Q38FN.",
          "acceptance": "RCO allocation prior artifact landed, Q38FN-Coder 256-expert load/parity check passes on MI210+Zen 5, and paired coder/general/KLD receipts recorded."
        }
      ]
    },
    "L3": {
      "required_outcome": "Add 20-conversation DS41F-1214 golden prompt-render diff, port PR #32381 Inkling lazy tool-call grammar + early return, and document Pier air-gapped allowlist beside bwrap_isolation.py",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1 in handoffs/active/harness-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1",
          "task_text": "- [ ] **HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1** [non-inference] Add a 20-conversation golden prompt-render diff comparing DeepSeek-V4.1-Flash-1214 encoding/encoding.py (intake-4516, including parallel tool calls and thinking controls) against our llama.cpp chat template, scope/port upstream llama.cpp PR #32381 (intake-4517) lazy Inkling tool-call grammar + llama_grammar_trigger_pattern::find early return, and document Pier's config-derived air-gapped network allowlist pattern (intake-4551/4518) beside bwrap_isolation.py.",
          "acceptance": "20-conversation render-diff test suite, Inkling lazy grammar/early-return unit tests, and air-gapped endpoint allowlist design/test pass targeted pytest and ruff."
        }
      ]
    },
    "L4": {
      "required_outcome": "Prototype register-resident FP16 MFMA dequant + issue-first VALU/MFMA pipelining + ds_read_b128 preinterleave on MI210 gfx90a EXL3/MXFP4 with exact default rounding and AxCore CPU oracle",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task AK-GFX90A-REG-DEQUANT-MFMA-1 in handoffs/active/autokernel-akx-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-GFX90A-REG-DEQUANT-MFMA-1",
          "task_text": "- [ ] **AK-GFX90A-REG-DEQUANT-MFMA-1** [inference] Prototype a register-resident FP16 MFMA dequantization variant for EXL3/MXFP4 on MI210 gfx90a combining TensorBridge (intake-4504/4505) and FP6-LLM/TC-FPx (intake-4537) principles: direct VGPR dequant removing decode_lds -> LDS -> ds_read weight expansion, issue-first __builtin_amdgcn_sched_group_barrier VALU/MFMA slice pipelining, and load-time preinterleave for single ds_read_b128 operand feeds (retaining exact default rounding and using AxCore's PyTorch emulator intake-4536 as CPU error oracle for any FP16 encoding-domain scale study).",
          "acceptance": "MI210 gfx90a microbenchmark and TBO exactness receipt compare VGPR-resident + issue-first + preinterleaved MFMA against baseline exl3.cu/mmq with rocprofv3 LDS/VALU/MFMA counters."
        }
      ]
    },
    "L5": {
      "required_outcome": "Add gfx90a HIP MMQ / fused MMID for IQ1_M (serving DS41F + GLM-5.4) and AVX-512 iqk Q8_K_R8 tiled GEMM for Q1_0 (DS41F IQ1_S)",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1 in handoffs/active/autokernel-akx-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1",
          "task_text": "- [ ] **AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1** [inference] Close the two shared GSQ-RCO kernel gaps affecting both DeepSeek-V4.1-Flash-1214 (intake-4500) and GLM-5.4 (intake-4515/4546): add a gfx90a HIP MMQ (or fused MMID dequant) kernel for GGML_TYPE_IQ1_M (currently mmvq-only in mmq.cu, impacting 63 DS41F IQ2_XXS and 150 GLM-5.4 IQ1_M routed tensors at batch) and add an AVX-512 iqk Q8_K_R8-repacked tiled GEMM path for GGML_TYPE_Q1_0 (currently row-wise ggml_vec_dot_q1_0_q8_0 on 52 DS41F IQ1_S expert tensors).",
          "acceptance": "TBO parity passes on both kernels, and paired MI210 batched-MMID + Zen 5 prefill microbenchmarks record speedup and VGPR/occupancy diffs."
        }
      ]
    },
    "L6": {
      "required_outcome": "Port O(1) epoch-membership indexer parallelization (0 bit-diff), run NPS4 routed-byte/oracle W1-W8/decodebench p05 ceiling, isolate BF16 gate fusion waits, and enforce negative controls",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1 in handoffs/active/cpu-decode-roofline-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1",
          "task_text": "- [ ] **DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1** [inference] Port O(1) epoch-membership indexer parallelization (intake-4501/4520, 0 bit-diff) after operation-identity verification, run an NPS4 routed-byte and expert-union oracle W1/W2/W4/W8 verification ceiling plus 1-second decodebench p05 slow-tail measurement on DeepSeek-V4.1-Flash, keep BF16 gate fusion independently ablated with CPU/GPU cross-device wait profiling, and enforce matched-read/swapped-state negative controls on any MoE surrogate screen.",
          "acceptance": "0 bit-diff ABBA receipt confirms O(1) epoch-membership speedup and publishes NPS4 routed-byte/oracle W1-W8/p05 slow-tail ceiling + BF16 wait breakdown."
        }
      ]
    },
    "L7": {
      "required_outcome": "Profile DS41F prefill indexer Amdahl share, run 0-GPU Linear Indexer / MISA / PIVOT replay, and conditionally prototype AVX-512 VNNI + gfx90a wave64 Linear Indexer with S_min(B) crossover",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1 in handoffs/active/deepseek-v41-flash-evaluation.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
          "task_id": "DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1",
          "task_text": "- [ ] **DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1** [inference] Profile LIGHTNING_INDEXER + TOP_K (+ candidate get_rows) share of DeepSeek-V4.1-Flash prefill wall time at 16K/32K/64K/128K (Amdahl gate), run a 0-GPU offline CPU replay comparing Linear Indexer 64/32-to-1 query-head folding (direct vs refined B in {1024,2048,4096}, intake-4502) alongside MISA head-axis routing (intake-4541) and PIVOT query-group proxy scan (intake-4542), and conditionally prototype LIGHTNING_INDEXER_LINEAR on AVX-512 VNNI and MI210 gfx90a wave64 MFMA with a measured S_min(B) crossover.",
          "acceptance": "Prefill Amdahl profile + offline recall/attention-mass replay receipts land; if Amdahl >=10% and recall passes gate, CPU+HIP prototype passes KLD and TTFT ABBA."
        }
      ]
    },
    "L8": {
      "required_outcome": "Extend QSA-GVR-TOPK-1 with dual-rank self-sampling + 256-bin wave64 LDS histogram + stride-s nested-rescue radix front-end, plus CPU AVX-512 score gate & LiteDSA 16-query KV-union gather",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QSA-GVR-SELF-SAMPLE-TOPK-1 in handoffs/active/long-context-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-GVR-SELF-SAMPLE-TOPK-1",
          "task_text": "- [ ] **QSA-GVR-SELF-SAMPLE-TOPK-1** [inference] Extend QSA-GVR-TOPK-1 (top-k.cu and ops.cpp) with adaptive dual-rank self-sampling + 256-bin wave64 LDS histogram (intake-4503) and stride-s nested-rescue exact radix front-end (intake-4522) preserving count-before-truncation certification, legacy tie contracts, and graph-replay workspace lifetimes, plus evaluate a CPU AVX-512 private-histogram fused score gate and LiteDSA 16-query KV-union gather (intake-4521) on long DSA/QSA rows.",
          "acceptance": "Zero stale-counter/duplicate/missing-index errors on exact Top-K verification; paired MI210 and Zen 5 microbenchmarks confirm >=5% operator latency reduction before end-to-end serving integration."
        }
      ]
    },
    "L9": {
      "required_outcome": "Run MI210 ABBA on LLAMA_DTREE_POLICY=1 pair-scored greedy builder + CaDDTree throughput-optimal stop over measured C_v(n, ctx), rocprofv3 FA mask share, and fold MoE tree expert-union tax",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEC-PASTREE-CADDTREE-POLICY-AB-1 in handoffs/active/speculative-decoding.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-PASTREE-CADDTREE-POLICY-AB-1",
          "task_text": "- [ ] **SPEC-PASTREE-CADDTREE-POLICY-AB-1** [inference] Run paired MI210 ABBA on 27B/Qwen4 DFlash2 evaluating our already-implemented LLAMA_DTREE_POLICY=1 pair-scored greedy builder (intake-4507) plus CaDDTree's per-round throughput-optimal stop rule over a measured convex MI210 verification-cost surface C_v(n, ctx) (intake-4528/4554), rocprofv3 the FA verify mask-byte share at 8K/32K/64K for tail-only [N_tree, N_tree] mask eligibility, and fold MoE tree expert-union tax into DS41-VERIFY before enabling trees on MoE targets.",
          "acceptance": "MI210 C_v(n, ctx) convex profile, paired greedy/sampled ABBA receipt (clearing W2 CI floor before default promotion), and rocprofv3 FA mask-byte breakdown recorded."
        }
      ]
    },
    "L10": {
      "required_outcome": "Verify FP32 CPU reference of inverse-free GDN Neumann series vs AK-DTREE-2 recurrent tree walk and add RedHatAI speculators-format DFlash2 config remap tests in conversion/qwen.py",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1 in handoffs/active/speculative-decoding.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1",
          "task_text": "- [ ] **SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1** [non-inference] Implement an FP32 CPU reference simulator comparing PASTree's inverse-free depth-bounded Neumann series U = prod_s(I + N^(2^s))V with gating and S0 term (intake-4507) against our AK-DTREE-2 recurrent GDN tree walk (bit-tolerance verification prior to any HIP wave64 kernel work), and add a read-only design + converter unit test for RedHatAI speculators-format DFlash2 config ingestion (top-level conv/selector keys, aux_hidden_state_layer_ids, nested transformer_layer_config, 2048 non-causal sliding window, intake-4544) in conversion/qwen.py.",
          "acceptance": "FP32 Neumann-vs-AK-DTREE-2 equivalence test and speculators-format DFlash2 config-remap unit tests pass targeted pytest and ruff on CPU."
        }
      ]
    },
    "L11": {
      "required_outcome": "Complete 0-CU DraftPort affine-encoder export contract, reference character-end token bridge + residual verifier, SpecForge target-regenerated calibration hygiene, and Dec-8 policy addendum",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1",
          "task_text": "- [ ] **COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1** [non-inference] Complete 0-CU offline DraftPort packaging (intake-4508) plus SpecForge target-regenerated calibration hygiene (intake-4545): add an experimental affine-encoder export contract preserving nonzero bias and donor-width output before donor RMSNorm in df2_colab_trainer.py/df2_model.py, implement and unit-test a reference character-end token bridge + deterministic one-hot residual verifier, and record the operator policy addendum distinguishing cheap reusable affine donor bridges from the Dec-8 no-throwaway full-drafter training rule.",
          "acceptance": "Affine export contract, character-end token bridge + residual verifier unit tests, and Colab training packaging smoke pass targeted pytest/ruff with 0.0 CU spent."
        }
      ]
    },
    "L12": {
      "required_outcome": "Execute gated 0.5-2 G4-h (~7-30 CU) Colab Blackwell G4 affine-only DraftPort pilot on released Qwen4-35B-A3B and validate exported GGUF locally via full-vocab KLD + paired ABBA",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task COLAB-DRAFTPORT-QWEN4-PILOT-1 in handoffs/active/colab-training-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/colab-training-program.md",
          "task_id": "COLAB-DRAFTPORT-QWEN4-PILOT-1",
          "task_text": "- [ ] **COLAB-DRAFTPORT-QWEN4-PILOT-1** [non-inference] Execute a bounded 0.5-2 G4-h (~7-30 CU, <1.5% of 2,032.77 CU balance) Colab Blackwell G4 affine-only DraftPort pilot (intake-4508) transferring a frozen Qwen3/DFlash2 donor drafter onto released Qwen4-35B-A3B (frozen source & target weights, Drive-checkpointed ridge fit), then validate exported GGUF locally on MI210/EPYC with full-vocab KLD and paired ABBA throughput versus AR and native Qwen4 drafter.",
          "acceptance": "Colab G4 affine ridge fit completes within <=2 G4-h (<=30 CU), exports verified GGUF, and local MI210/EPYC KLD + paired ABBA receipt decides GO/NO_GO for cross-checkpoint Qwen4 reuse."
        }
      ]
    },
    "L13": {
      "required_outcome": "Run offline CPU KeepL0 functional-calibration + error-direction control arms + KVTuner Pareto layer-clustering, add blk.0.attn_k.bias KLD launch guard, and scope per-layer f16 KV override",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1 in handoffs/active/quantization-and-low-bit.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1",
          "task_text": "- [ ] **KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1** [non-inference] Run an offline CPU functional-calibration sweep on LLAMA_DUMP_POST_ROPE_KQ_DIR captures (27B full-attention layers and Qwen4-35B-A3B: single-layer f16 K restore in q4_0/q8_0 KV, KeepL0 parallel-to-mean removal and matched-magnitude random-direction control arms in kvq_kmean_sim.py per intake-4510, plus KVTuner Pareto layer-clustering per intake-4529), add a stack-load KLD guard when blk.0.attn_k.bias models launch with -ctk q4_0/q4_1/q5_x, and scope per-layer f16 KV override (whole layer 0 vs K-only) in llama-kv-cache.cpp.",
          "acceptance": "Offline functional-calibration + direction-control receipts, KVTuner Pareto layer table, and blk.0.attn_k.bias guard unit test pass targeted pytest/ruff on CPU."
        }
      ]
    },
    "L14": {
      "required_outcome": "Add t mod 4 / t mod 8 phase-residue needle probes with In-sequence Padding, exact-mass oracle & retrieval-head calibration, and LatentIndex R_head compaction recall diagnostics",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1 in handoffs/active/long-context-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1",
          "task_text": "- [ ] **QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1** [inference] Add per-residue needle-offset probes (t mod 4 with In-sequence Padding + r vs r+S recurrence check on Qwen4 QSA at 32K/64K per intake-4511/4531; t mod 8 on DeepSeek-V4.1-Flash per intake-4531), run an exact-mass oracle and selector-specific retrieval-head calibration screen (intake-4532), and compute per-layer head-wise attention-mass recall R_head on INF-77 captures comparing LLAMA_DSV41_CAND_COMPACT=1 vs 0 (intake-4530).",
          "acceptance": "Per-residue Delta_4/Delta_8 gap receipts, retrieval-head calibration vs random/echo controls, and R_head compaction recall tables recorded on frozen captures."
        }
      ]
    },
    "L15": {
      "required_outcome": "Run 0-CU offline FAKV-XLAYER-ALIGN screen on CAP-B 27B captures and QSA-MLI-XLAYER-OVERLAP-SCREEN-1 on retained qsa_topk_traces_20261212 traces before any Colab or HIP stream spend",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task QSA-FAKV-XLAYER-AND-MLI-SCREEN-1 in handoffs/active/long-context-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "QSA-FAKV-XLAYER-AND-MLI-SCREEN-1",
          "task_text": "- [ ] **QSA-FAKV-XLAYER-AND-MLI-SCREEN-1** [non-inference] Run two 0-CU offline screens on already-retained captures before any Colab training or HIP stream work: (a) FAKV-XLAYER-ALIGN (intake-4511: Complex RRR rank-1 per-plane singular-value retention across M in {1,2,4} on CAP-B Qwen3.8-27B 2x32K global FA layers to gate M2 dense-27B Colab pilot), and (b) QSA-MLI-XLAYER-OVERLAP-SCREEN-1 (intake-4533: per-step Jaccard and recall@k of QSA layer j vs j-1 on retained /mnt/raid0/llm/tmp/qsa_topk_traces_20261212 traces to gate M3 side-stream overlap).",
          "acceptance": "Both 0-CU offline alignment/overlap scripts and JSON decision receipts pass targeted pytest/ruff and emit explicit GO/NO_GO gates for M2 and M3."
        }
      ]
    },
    "L16": {
      "required_outcome": "Implement CPU reference ATP + Value-Norm + Ada-KV global Top-B eviction controllers enforcing question-agnostic protocol and iso-cap vs matched-retention accounting",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1 in handoffs/active/long-context-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1",
          "task_text": "- [ ] **KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1** [non-inference] Implement a faithful CPU reference Adaptive Top-p (ATP) KV eviction controller (intake-4512: summed probe distribution, log-normalized entropy, adjacent-layer cosine stability, preserved floor + 2 bypass layers) alongside Value-Norm scoring (intake-4538) and Ada-KV layer-wide global Top-B allocation (intake-4539) in the offline compaction harness, enforcing Ada-KV's question-agnostic evaluation protocol (compress context before question) and separate iso-cap vs matched-retention memory accounting prior to any HIP physical-reclamation port.",
          "acceptance": "Reference ATP/Value-Norm/Ada-KV offline controllers and question-agnostic iso-cap + matched-retention evaluation tests pass targeted pytest and ruff on CPU."
        }
      ]
    },
    "L17": {
      "required_outcome": "Build default-OFF session-boundary admission controller and 3-policy burst-replay comparator (RampMeter, SALT fail-fast 429, Tandem WSPT + full paused context) above SharedKVPoolAdmission",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task ORCH-RAMPMETER-SALT-SESSION-GATE-1 in handoffs/active/routing-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ORCH-RAMPMETER-SALT-SESSION-GATE-1",
          "task_text": "- [ ] **ORCH-RAMPMETER-SALT-SESSION-GATE-1** [non-inference] Build a default-OFF session-boundary admission controller and offline burst-replay comparator in epyc-orchestrator layering above SharedKVPoolAdmission and reusing ToolWaitHistogram (barter_slot_valuation.py): compare RampMeter expected-session-KV metering (intake-4509), SALT fail-fast first-turn 429/Retry-After session window with turn-indexed life-table Gaussian margin (intake-4525), and Tandem WSPT uncached-prompt ordering + paused-program full-context accounting (intake-4527) on recorded Wave CX / S3 burst traces (including first-call admission delay and starvation bounds).",
          "acceptance": "Default-OFF session-boundary controller + 3-policy offline burst-replay simulator pass targeted pytest/ruff with zero mutation of live production admission."
        }
      ]
    },
    "L18": {
      "required_outcome": "Prototype CARTA pending token-span compaction plan & recoverable tool-result re-fetch pricing and build AISim-style fail-closed model x backend x hardware support-vs-accuracy matrix",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1 in handoffs/active/routing-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/routing-program.md",
          "task_id": "ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1",
          "task_text": "- [ ] **ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1** [non-inference] Prototype CARTA's pending token-span compaction plan (token ranges, first edited cache unit, source-history version, compacted length/hash ack) and task-disjoint two-stage recoverable tool-result re-fetch pricing (intake-4526) on src/graph/compaction.py + compaction_telemetry.py, and build an AISim-style fail-closed model x backend x hardware support-vs-accuracy calibration matrix (PASS / data-missing / SDK_UNREPRESENTABLE taxonomy per intake-4524/4552) seeded with measured EPYC/MI210 phase probes.",
          "acceptance": "CARTA pending-plan + re-fetch pricing unit/replay tests and AISim fail-closed support-matrix validator pass targeted pytest and ruff."
        }
      ]
    },
    "L19": {
      "required_outcome": "Extend swm_lite.py/SkillBank/muse_engram_cmd_recall with default-OFF MemAP executable selector + NSI typed workflow-graph & trace-consistency checks and run crowding + 5-arm comparator",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task MEM-MEMAP-NSI-EXEC-SELECTOR-1 in handoffs/active/memory-program.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/memory-program.md",
          "task_id": "MEM-MEMAP-NSI-EXEC-SELECTOR-1",
          "task_text": "- [ ] **MEM-MEMAP-NSI-EXEC-SELECTOR-1** [non-inference] Extend swm_lite.py, SkillBank, and muse_engram_cmd_recall.py with a default-OFF MemAP propose-score-ground-verify-record host selector (intake-4513/4514/4534: candidate-level context-scoped admissibility, structural transfer retrieval, rejected-action provenance) plus NSI typed workflow-graph interpretation and action-synchronized trace-consistency merge checks (intake-4535), evaluated via CPU-only planted-gold crowding probes and a 5-arm frozen-trace comparison (no-memory, exact last-success, SkillBank, Muse-Engram, MemAP-lite).",
          "acceptance": "Default-OFF MemAP/NSI selector, crowding probe, and 5-arm frozen-trace comparator pass targeted pytest and ruff with zero live production routing mutation."
        }
      ]
    },
    "L20": {
      "required_outcome": "Build and run AMDResearch/AMD-DMA-Latte p2p sDMA phase-breakdown + Push/Pull & SDMA/CU interference matrix + PCIe/NPS4 locality checks across 2x MI210",
      "review_status": "preserved",
      "review_basis": "Bound directly to paste-ready owner task NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1 in handoffs/active/numa-placement-and-contention.md with mechanically checkable done-when criteria.",
      "task_refs": [
        {
          "owner": "handoffs/active/numa-placement-and-contention.md",
          "task_id": "NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1",
          "task_text": "- [ ] **NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1** [inference] Extend HIP-AR-SDMA-AND-LAYOUT-PROXY-1 using AMDResearch/AMD-DMA-Latte (intake-4553/4523) and chiplet-serving isolation checks (intake-4506): build and run the p2p sDMA latency phase breakdown (control/schedule/copy/sync) across our 2x MI210 PCIe Gen4 pair and host-pinned buffers, compare Push/Pull and back-to-back SDMA copy batching vs ggml_backend_cuda_cpy_tensor_async / CU gather, and record PCIe/root-complex/NPS4 locality and physical queue serialization limits.",
          "acceptance": "gfx90a AMD-DMA-Latte p2p phase-breakdown JSON receipt, Push/Pull + SDMA/CU interference matrix, and PCIe/NPS4 locality map recorded."
        }
      ]
    },
    "L21": {
      "required_outcome": "Watch upstream llama.cpp PR #35707 (GLM-5.4 Loop Transformer) + build_attn_inp_k_dsa_iswa prerequisite and hold ~17 GB MI210 non-expert + DDR5 expert hybrid placement model (preferring unedited intake-4546) for operator decision",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L22": {
      "required_outcome": "Gate conditional 4-10 G4-h dense-27B FlashAdapter-KV Colab pilot on P8 0-CU FAKV-XLAYER-ALIGN GO + spend approval; keep SpecForge TTT / TransArch conversion / CARTA 9B CUDA reproduction dormant",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L23": {
      "required_outcome": "Gate QSA-MLI-STREAM-1 side-stream overlap on P8 Jaccard screen, Q38FN 4-head Linear Indexer on >=10% share, MISA/PIVOT composition on P3 screens, and ATP/Ada-KV HIP physical reclamation on P9 CPU reference",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L24": {
      "required_outcome": "Monitor DeepSWE 1.1 (fixed 113 denominator, ATIF v1.7 fields) and DSpark --spec-draft-sampling probabilistic parity for matched DS41F-1214 long-horizon agent evaluation",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L25": {
      "required_outcome": "Gate any new FP6 E3M2 ggml weight type on full-vocab KLD vs Q6_K/Q8_0, mixed f16-K/q8_0-V FA kernels on P7 functional-calibration delta, and monitor Muse-Glimmer-1.5 GSQ-RCO for vision lane",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M5 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L26": {
      "required_outcome": "Monitor MI300X CPX/xGMI multi-XCD placement, sDMA broadcast/swap collectives, and Tandem /dev/shm write-back CPU KV pool for future multi-GPU/TP hardware",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L27": {
      "required_outcome": "Record steering-premise correction that FlashAdapter-KV does not target COLAB-PHOTON-V3-LONGCTX-QWEN4-1's 16K-32K KV-compression KLD failure (nor is NVMe tier needed while 2M fits 1x MI210), and LatentIndex RRR is DSA-native only",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L28": {
      "required_outcome": "Keep pdf_fallback intake-4531 at stage1-unverified custody (qualitative probe prior only), record broken upstream ATP citation replacement (emnlp-main.824 -> arXiv:2406.12335 intake-4538), and record 2 unfetchable bib links as unavailable",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K2 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    },
    "L29": {
      "required_outcome": "Record already_integrated DFlash (intake-4543), non-applicable AxCore RTL/Hopper FP8 WGMMA, untrusted HF numParameters, MemAP-code skeleton stubs, and cross-cutting negative-control/question-agnostic/iso-cap evaluation guardrails",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 / K4 with explicit trigger/closure basis in opportunity_reviews.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-GSQ-RCO-IQ1M-KLD-PLACE-1** [inference] Download ISTA-DASLab/DeepSeek-V4.1-Flash-1214-GSQ-RCO-GGUF IQ1_M (121.04 GB) plus Engram-IQ4_NL.gguf (110.60 GB), score offline full-vocab top-k KLD and T4 holdout against native DeepSeek-V4.1-Flash-1214 MXFP4 with an A/A floor plus a BF16/Q8_0 Engram delta arm (explicitly measuring the BF16-vs-IQ4_NL Engram caveat from intake-4500/3046), and benchmark 2x MI210 + -ncmoe placement (blk.25,38,39 on Zen 5, Engram host mmap) vs C26 hybrid at matched np/ctx."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QUANT-RCO-PRIOR-AND-Q38FN-CODER-1** [inference] Record the cross-model RCO tensor-allocation priors from DS41F (intake-4500) and GLM-5.4 (intake-4515/4546) (gate=up tied per layer, down_exps prioritized above gate/up, last layer highest precision, attn_kv/q_a Q8_0, indexer/compressor/router BF16) into GGUF-RECIPE-REFTRACES, and run load-check plus coder-suite, general-task, and KLD A/B evaluation on the 50% expert-pruned Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF (29.6 GB single-MI210 resident shard + host n-gram shard, intake-4550) versus unpruned GSQ-RCO Q38FN."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARN-DS41F-1214-RENDER-AND-INKLING-GRAMMAR-1** [non-inference] Add a 20-conversation golden prompt-render diff comparing DeepSeek-V4.1-Flash-1214 encoding/encoding.py (intake-4516, including parallel tool calls and thinking controls) against our llama.cpp chat template, scope/port upstream llama.cpp PR #32381 (intake-4517) lazy Inkling tool-call grammar + llama_grammar_trigger_pattern::find early return, and document Pier's config-derived air-gapped network allowlist pattern (intake-4551/4518) beside bwrap_isolation.py."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-GFX90A-REG-DEQUANT-MFMA-1** [inference] Prototype a register-resident FP16 MFMA dequantization variant for EXL3/MXFP4 on MI210 gfx90a combining TensorBridge (intake-4504/4505) and FP6-LLM/TC-FPx (intake-4537) principles: direct VGPR dequant removing decode_lds -> LDS -> ds_read weight expansion, issue-first __builtin_amdgcn_sched_group_barrier VALU/MFMA slice pipelining, and load-time preinterleave for single ds_read_b128 operand feeds (retaining exact default rounding and using AxCore's PyTorch emulator intake-4536 as CPU error oracle for any FP16 encoding-domain scale study)."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AK-IQ1M-GFX90A-MMQ-AND-Q10-IQK-1** [inference] Close the two shared GSQ-RCO kernel gaps affecting both DeepSeek-V4.1-Flash-1214 (intake-4500) and GLM-5.4 (intake-4515/4546): add a gfx90a HIP MMQ (or fused MMID dequant) kernel for GGML_TYPE_IQ1_M (currently mmvq-only in mmq.cu, impacting 63 DS41F IQ2_XXS and 150 GLM-5.4 IQ1_M routed tensors at batch) and add an AVX-512 iqk Q8_K_R8-repacked tiled GEMM path for GGML_TYPE_Q1_0 (currently row-wise ggml_vec_dot_q1_0_q8_0 on 52 DS41F IQ1_S expert tensors)."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **DS41F-EPOCH-INDEXER-AND-ABBA-WALL-1** [inference] Port O(1) epoch-membership indexer parallelization (intake-4501/4520, 0 bit-diff) after operation-identity verification, run an NPS4 routed-byte and expert-union oracle W1/W2/W4/W8 verification ceiling plus 1-second decodebench p05 slow-tail measurement on DeepSeek-V4.1-Flash, keep BF16 gate fusion independently ablated with CPU/GPU cross-device wait profiling, and enforce matched-read/swapped-state negative controls on any MoE surrogate screen."
    },
    {
      "owner": "handoffs/active/deepseek-v41-flash-evaluation.md",
      "task_text": "- [ ] **DS41F-LINEAR-INDEXER-REPLAY-AND-PORT-1** [inference] Profile LIGHTNING_INDEXER + TOP_K (+ candidate get_rows) share of DeepSeek-V4.1-Flash prefill wall time at 16K/32K/64K/128K (Amdahl gate), run a 0-GPU offline CPU replay comparing Linear Indexer 64/32-to-1 query-head folding (direct vs refined B in {1024,2048,4096}, intake-4502) alongside MISA head-axis routing (intake-4541) and PIVOT query-group proxy scan (intake-4542), and conditionally prototype LIGHTNING_INDEXER_LINEAR on AVX-512 VNNI and MI210 gfx90a wave64 MFMA with a measured S_min(B) crossover."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-GVR-SELF-SAMPLE-TOPK-1** [inference] Extend QSA-GVR-TOPK-1 (top-k.cu and ops.cpp) with adaptive dual-rank self-sampling + 256-bin wave64 LDS histogram (intake-4503) and stride-s nested-rescue exact radix front-end (intake-4522) preserving count-before-truncation certification, legacy tie contracts, and graph-replay workspace lifetimes, plus evaluate a CPU AVX-512 private-histogram fused score gate and LiteDSA 16-query KV-union gather (intake-4521) on long DSA/QSA rows."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-PASTREE-CADDTREE-POLICY-AB-1** [inference] Run paired MI210 ABBA on 27B/Qwen4 DFlash2 evaluating our already-implemented LLAMA_DTREE_POLICY=1 pair-scored greedy builder (intake-4507) plus CaDDTree's per-round throughput-optimal stop rule over a measured convex MI210 verification-cost surface C_v(n, ctx) (intake-4528/4554), rocprofv3 the FA verify mask-byte share at 8K/32K/64K for tail-only [N_tree, N_tree] mask eligibility, and fold MoE tree expert-union tax into DS41-VERIFY before enabling trees on MoE targets."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-GDN-NEUMANN-SIM-AND-SPECULATORS-1** [non-inference] Implement an FP32 CPU reference simulator comparing PASTree's inverse-free depth-bounded Neumann series U = prod_s(I + N^(2^s))V with gating and S0 term (intake-4507) against our AK-DTREE-2 recurrent GDN tree walk (bit-tolerance verification prior to any HIP wave64 kernel work), and add a read-only design + converter unit test for RedHatAI speculators-format DFlash2 config ingestion (top-level conv/selector keys, aux_hidden_state_layer_ids, nested transformer_layer_config, 2048 non-causal sliding window, intake-4544) in conversion/qwen.py."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-DRAFTPORT-CONTRACT-AND-BRIDGE-1** [non-inference] Complete 0-CU offline DraftPort packaging (intake-4508) plus SpecForge target-regenerated calibration hygiene (intake-4545): add an experimental affine-encoder export contract preserving nonzero bias and donor-width output before donor RMSNorm in df2_colab_trainer.py/df2_model.py, implement and unit-test a reference character-end token bridge + deterministic one-hot residual verifier, and record the operator policy addendum distinguishing cheap reusable affine donor bridges from the Dec-8 no-throwaway full-drafter training rule."
    },
    {
      "owner": "handoffs/active/colab-training-program.md",
      "task_text": "- [ ] **COLAB-DRAFTPORT-QWEN4-PILOT-1** [non-inference] Execute a bounded 0.5-2 G4-h (~7-30 CU, <1.5% of 2,032.77 CU balance) Colab Blackwell G4 affine-only DraftPort pilot (intake-4508) transferring a frozen Qwen3/DFlash2 donor drafter onto released Qwen4-35B-A3B (frozen source & target weights, Drive-checkpointed ridge fit), then validate exported GGUF locally on MI210/EPYC with full-vocab KLD and paired ABBA throughput versus AR and native Qwen4 drafter."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **KVQ-KEEPL0-FUNCAL-AND-KVTUNER-1** [non-inference] Run an offline CPU functional-calibration sweep on LLAMA_DUMP_POST_ROPE_KQ_DIR captures (27B full-attention layers and Qwen4-35B-A3B: single-layer f16 K restore in q4_0/q8_0 KV, KeepL0 parallel-to-mean removal and matched-magnitude random-direction control arms in kvq_kmean_sim.py per intake-4510, plus KVTuner Pareto layer-clustering per intake-4529), add a stack-load KLD guard when blk.0.attn_k.bias models launch with -ctk q4_0/q4_1/q5_x, and scope per-layer f16 KV override (whole layer 0 vs K-only) in llama-kv-cache.cpp."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-PHASE-RESIDUE-AND-HEAD-PROBE-1** [inference] Add per-residue needle-offset probes (t mod 4 with In-sequence Padding + r vs r+S recurrence check on Qwen4 QSA at 32K/64K per intake-4511/4531; t mod 8 on DeepSeek-V4.1-Flash per intake-4531), run an exact-mass oracle and selector-specific retrieval-head calibration screen (intake-4532), and compute per-layer head-wise attention-mass recall R_head on INF-77 captures comparing LLAMA_DSV41_CAND_COMPACT=1 vs 0 (intake-4530)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **QSA-FAKV-XLAYER-AND-MLI-SCREEN-1** [non-inference] Run two 0-CU offline screens on already-retained captures before any Colab training or HIP stream work: (a) FAKV-XLAYER-ALIGN (intake-4511: Complex RRR rank-1 per-plane singular-value retention across M in {1,2,4} on CAP-B Qwen3.8-27B 2x32K global FA layers to gate M2 dense-27B Colab pilot), and (b) QSA-MLI-XLAYER-OVERLAP-SCREEN-1 (intake-4533: per-step Jaccard and recall@k of QSA layer j vs j-1 on retained /mnt/raid0/llm/tmp/qsa_topk_traces_20261212 traces to gate M3 side-stream overlap)."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **KV-ATP-REF-CONTROLLER-AND-PROTOCOL-1** [non-inference] Implement a faithful CPU reference Adaptive Top-p (ATP) KV eviction controller (intake-4512: summed probe distribution, log-normalized entropy, adjacent-layer cosine stability, preserved floor + 2 bypass layers) alongside Value-Norm scoring (intake-4538) and Ada-KV layer-wide global Top-B allocation (intake-4539) in the offline compaction harness, enforcing Ada-KV's question-agnostic evaluation protocol (compress context before question) and separate iso-cap vs matched-retention memory accounting prior to any HIP physical-reclamation port."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ORCH-RAMPMETER-SALT-SESSION-GATE-1** [non-inference] Build a default-OFF session-boundary admission controller and offline burst-replay comparator in epyc-orchestrator layering above SharedKVPoolAdmission and reusing ToolWaitHistogram (barter_slot_valuation.py): compare RampMeter expected-session-KV metering (intake-4509), SALT fail-fast first-turn 429/Retry-After session window with turn-indexed life-table Gaussian margin (intake-4525), and Tandem WSPT uncached-prompt ordering + paused-program full-context accounting (intake-4527) on recorded Wave CX / S3 burst traces (including first-call admission delay and starvation bounds)."
    },
    {
      "owner": "handoffs/active/routing-program.md",
      "task_text": "- [ ] **ORCH-CARTA-PLAN-AND-AISIM-MATRIX-1** [non-inference] Prototype CARTA's pending token-span compaction plan (token ranges, first edited cache unit, source-history version, compacted length/hash ack) and task-disjoint two-stage recoverable tool-result re-fetch pricing (intake-4526) on src/graph/compaction.py + compaction_telemetry.py, and build an AISim-style fail-closed model x backend x hardware support-vs-accuracy calibration matrix (PASS / data-missing / SDK_UNREPRESENTABLE taxonomy per intake-4524/4552) seeded with measured EPYC/MI210 phase probes."
    },
    {
      "owner": "handoffs/active/memory-program.md",
      "task_text": "- [ ] **MEM-MEMAP-NSI-EXEC-SELECTOR-1** [non-inference] Extend swm_lite.py, SkillBank, and muse_engram_cmd_recall.py with a default-OFF MemAP propose-score-ground-verify-record host selector (intake-4513/4514/4534: candidate-level context-scoped admissibility, structural transfer retrieval, rejected-action provenance) plus NSI typed workflow-graph interpretation and action-synchronized trace-consistency merge checks (intake-4535), evaluated via CPU-only planted-gold crowding probes and a 5-arm frozen-trace comparison (no-memory, exact last-success, SkillBank, Muse-Engram, MemAP-lite)."
    },
    {
      "owner": "handoffs/active/numa-placement-and-contention.md",
      "task_text": "- [ ] **NUMA-MI210-SDMA-LATTE-AND-CHIPLETS-1** [inference] Extend HIP-AR-SDMA-AND-LAYOUT-PROXY-1 using AMDResearch/AMD-DMA-Latte (intake-4553/4523) and chiplet-serving isolation checks (intake-4506): build and run the p2p sDMA latency phase breakdown (control/schedule/copy/sync) across our 2x MI210 PCIe Gen4 pair and host-pinned buffers, compare Push/Pull and back-to-back SDMA copy batching vs ggml_backend_cuda_cpy_tensor_async / CU gather, and record PCIe/root-complex/NPS4 locality and physical queue serialization limits."
    }
  ]
}
```
