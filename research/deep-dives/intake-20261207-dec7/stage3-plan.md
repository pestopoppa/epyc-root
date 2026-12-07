# Research Intake Stage-3 Plan — Dec 7 2026 (Monday) Morning Brief

**Session:** `dec07-2026-morning-brief` · **Lane head:** `5f735f71884b8264fe1e19ae07d430ff69336808` · **Status:** Proposed (awaiting operator approval; ZERO handoff/index writes).

## Totals

- **Entries ingested:** 54 new (`intake-3628`..`intake-3681`: 19 inputs + 10 Stage-1 expansions + 25 Stage-2b entries across Waves 2–4) + 3 re-encounters re-dived (`intake-2962`, `intake-3436`, `intake-3453`).
- **Verification:** 52/54 new entries `dive-verified`/`dive-overturned` (198 `claim_anchors` retained in `/mnt/raid0/llm/state/vidya/raw-anchors` and stamped `found: true` by `validate_intake.py --check-anchors --write-marks`, 0 errors). Inline operator distillations `intake-3641` and `intake-3642` remain `stage1-unverified` (no numbers quoted as verified evidence).
- **Per-claim second-reader audit:** 4 Haiku shards + 1 fill-in shard across all claim-anchor pairs (`yes: 87`, `partial: 101`, `no: 22`). Every substantive `no` flag corresponds to an intentionally overturned claim where the anchor quotes the refuting primary passage (`intake-3628 c2`, `intake-3653 c2`, `intake-3654 c0/c2`, `intake-3655 c2`, `intake-3656 c1/c2`, `intake-3678 c1`, `intake-3681 c2`) or an empty-claim fill-in reconciled below.
- **Subagents by model:** Stage 1: 3 `haiku` + 2 `gpt-6.1-terra` + 2 `sonnet`; Stage 2 Waves 1–4: 3 `gpt-6.1-sol` + 9 `sonnet` + 7 `gpt-6.1-terra` (+ 2 `opus` attempts that hit HTTP 529 and were re-routed to `gpt-6.1-sol`/`sonnet`, + 1 `haiku` retry re-routed to `gpt-6.1-terra`); Second-reader: 5 `haiku`. Stage 3 grounding and plan authored directly by main thread.
- **Action architecture:** **8 immediate work packets (`P1`–`P8`, 17 paste-ready boxes with briefs)**, **6 observable-trigger monitors (`M1`–`M6`, 0 checkboxes)**, and **5 knowledge closures / explicit declines (`K1`–`K5`)**, accounting for all **81 derived actionables (`D7-01`..`D7-81`)** and all **10 verbatim steering rows**.

## Findings that materially change the brief's framing

1. **Apprentice-19B-A3B (`intake-3635`) `2.50 core bpw` OVERTURNED to `4.73 bpw`** from the actual GGUF header (D05): the author divided pruned 128-expert bytes by unpruned 256-expert parameters; TB 2.1 `73.33` is pass@3 (neither `k/89` nor `k/267`); Chantless `feat/qwen4-35b` lacks `main`'s eval guards and `59b71652` does not need porting → **M1 monitor**, do not queue yet.
2. **GDN running-state quantization reconciled (`D07`, `W2D`, `W3A`):** StateTier (`3643`), LeapQuant (`3647`), STEPQuant (`3666`), DAMP (`3667`), and `Quantizing Recurrent LMs` (`3672`) converge: uniform RTN INT8 collapses Qwen3.5-9B AIME `82.3 -> 54.0` and BF16 degrades long reasoning, while on MI210 running GDN state is `<2%` of 64 GB HBM at `np=8` and checkpoints already live in host RAM. **Rule (`K5`):** keep running GDN state FP32; **P5** audits our local resting-checkpoint KLD (fixing top-3-prob, 4x state-byte discrepancy, and CPU speculative-rollback hazard) and profiles Zen 5 rollback wall-time share for DeltaLog (`3670`).
3. **WeaveProfiler (`3632`) & IKP (`3660`) hardware reality:** WeaveProfiler's single register is a trace-buffer write cursor (not a register-only timestamp store), and IKP's 1D warp index collides in `llama.cpp`'s 2D blocks → **P3** builds a clean 2D-safe `gfx90a` `s_memrealtime` zero-LDS header.
4. **Repo2Reproduce (`3633`/`3659`) & KernelOPT (`3663`/`3675`) defects:** Repo2Reproduce ran on MI355X/MI325X (no `gfx90a`) and its Bash hook lets chained host commands past `docker `; KernelOPT has broken ablation flags (`memory[-0:]` retains everything) and a 30-vs-60-char silent assembly fallback → **P3** extracts only verified static-check and emitted-assembly witness patterns on a labeled corpus.
5. **NoteBank (`3638`–`3642`) & ReContext (`3665`/`3676`):** D06 corrected three `@ahatamiz1` thread figures against the paper (`75.0->75.7`, single-needle scope, Mamba-2 `+14/+19`), noted BM25 beats NoteBank's native router on RULER, and W3C confirmed ReContext requires `output_attentions=True` (eager fallback). Hold model-side NoteBank on **M2** per steering, but screen pure-harness BM25 evidence replay immediately in **P7**.
6. **CoRe-Draft (`3644`) solver & aggregation catch (D08):** Affine latency floor creates a degenerate-step counterexample and Table 7 mixes ratio-of-means (Llama `36.9%`) with mean-relative gains (Coder `12.2%`) → **P6** tests a floor-guarded solver offline on our retained MI210/Zen 5 traces first.
7. **On-policy distillation (`3645`/`3648`/`3651`/`3668`/`3669`):** D09+W2E confirmed DWC's actor still computes full logits (152k vocab, not 248K), STOPD is faster (`3.06 h` vs `3.32 h`), MI210 64GB fits only ~1.7B students, and EPYC has zero active weight-distillation consumers → **M3 monitor**.
8. **TensorLean (`3453`/`3518`) 66-vs-72 reconciled (`K2`):** 66 bugs across the paper's 3 libraries + 6 in Triton/TileLang/TileOPs; PTX-only cannot gate HIP directly.

## Work packets

| Packet | Action | Owner | Posture | Boxes |
|---|---|---|---|---|
| P1 | llama.cpp Qwen4/HIP 3-op HC-post fusion (#33707+#33710), CDNA2 DPP scan (#32867), -ub/A/A determinism & BF16 MMVF/GDN diff (#33751/#33941/#33953/#33868) | `handoffs/active/kernel-champion-and-promotion.md` | `cheap-screen-now` | 3 |
| P2 | Qwen4 control-tensor Q8_0 floor (#33685) & unedited ISTA GSQ-RCO IQ3_XXS KLD/VRAM/speed screen (excluding uncensored pack) | `handoffs/active/quantization-and-low-bit.md` | `cheap-screen-now` | 2 |
| P3 | AutoKernel/AKX gfx90a 2D-safe s_memrealtime probe, labeled-corpus wave64/dispatch gate audit & offline backup/promotion journal census | `handoffs/active/autokernel-akx-program.md, handoffs/active/autokernel-loop.md` | `primitive-now` | 3 |
| P4 | Qwen4 reasoning-state phase-aware temperature sampler seam & paired arm extending HARNESS-QWEN4-SAMPLER-AB-1 | `handoffs/active/harness-program.md` | `primitive-now + cheap-screen-now` | 2 |
| P5 | Hybrid GDN resting-state INT8 KLD/8k-drift audit (keeping running state FP32) & Zen 5 GDN rollback profile for DeltaLog | `handoffs/active/kv-cache-program.md, handoffs/active/cpu-decode-roofline-program.md` | `cheap-screen-now` | 2 |
| P6 | Batched speculative decoding: floor-guarded CoRe-Draft offline trace replay & clean-room portable SuffixDrafter v5 screen | `handoffs/active/speculative-decoding.md` | `cheap-screen-now` | 2 |
| P7 | Pure-harness BM25 evidence-before-question replay screen on Qwen3.8/Qwen4 (separate from code-blocked NoteBank M2) | `handoffs/active/long-context-program.md` | `cheap-screen-now` | 1 |
| P8 | Eval-tower judge-elision boundary tests + <=Q3 behavioral-drift checklist & read-only CLAUDE.md/skills static inventory/ablation spec | `handoffs/active/eval-tower-program.md, handoffs/active/context-and-token-economy.md` | `primitive-now` | 2 |

### Safe concurrency & ordering

- **Non-inference parallel wave (S3 cores `20-23`, zero GPU/benchmark contention):** `AKX-INTRAKERNEL-WAVE64-PROBE-1`, `AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1`, `AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1`, `HARNESS-PHASE-SAMPLER-SEAM-1`, `SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1`, `EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1`, `CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1`.
- **MI210 S1 serialized inference queue:** `QWEN4-HC-POST-3OP-FUSION-1` -> `HIP-DPP-PREFIX-SUM-GFX90A-1` -> `QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1` -> `QWEN4-CTRL-TENSOR-Q8-FLOOR-1` -> `ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1` -> `GDN-RESTING-STATE-INT8-KLD-AUDIT-1` -> `SPEC-SUFFIX-V5-PORTABLE-ARM-1` -> `LC-BM25-REPLAY-HARNESS-SCREEN-1` -> `HARNESS-QWEN4-PHASE-SAMPLER-ARM-1` (gated on `HARNESS-PHASE-SAMPLER-SEAM-1`).
- **Zen 5 S2 parallel CPU queue (disjoint NUMA Nodes 2+3 `48-95`):** `CPU-GDN-STATE-ROLLBACK-PROFILE-1`, plus CPU arms of `QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1`, `QWEN4-CTRL-TENSOR-Q8-FLOOR-1`, `ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1`, `SPEC-SUFFIX-V5-PORTABLE-ARM-1`.

## Work packets in detail (P1 to P8)

### P1 — Port #33707+#33710 tests and #32867 DPP scan onto experimental HIP branch, measure on MI210, run -ub + A/A determinism matrix, and diff #33953/#33868.

- **Project decision:** Close missed Qwen4/HIP decode fusion and scan gaps on MI210 (gfx90a) and isolate Qwen4 -ub determinism before v12 promotion.
- **Pinned implementation gap:** llama.cpp @ local HEAD checked in D01/W4A (v11 32a68f07a); handoffs/active/kernel-champion-and-promotion.md (INF-65). — D01 confirmed 3-op SIGMOID->SCALE->DSV4_HC_POST fusion (#33707), CDNA2 DPP warp_prefix_inclusive_sum (#32867), and Qwen4 -ub/A/A determinism receipts (#33751/#33941) are absent locally; BF16 uint4 mmvf (#33953) is only partially present.
- **Expected benefit direction:** Lower MI210 decode dispatch count (-160 dispatches/tok candidate), faster wave64 CUMSUM + INF-88 confirmation receipt, and reproducible Qwen4 A/B baselines; greedy/KLD <= 0.005 must remain intact.
- **Execution conditions (impl / isolated probe / activation):** Implementation: experimental HIP worktree only. Isolated probe: MI210 S1 slot + Zen 5 S2 slot after preflight. Production activation: full 12/12 MI210 gpu-gate + KLD <= 0.005.
- **Primary owner:** `handoffs/active/kernel-champion-and-promotion.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/kernel-champion-and-promotion.md` → `## Track: c22-signed-experimental-checks` → `### Backlog`

```markdown
- [ ] **QWEN4-HC-POST-3OP-FUSION-1** [inference] Port upstream llama.cpp PR #33707 3-op SIGMOID->SCALE->DSV4_HC_POST (<false,true>) fusion plus PR #33710's 4 gate_prescaled=0 test-backend-ops cases onto the experimental HIP branch, verify Wave 33E HC tail-combine and HIP-graph compatibility, and measure MI210 rocprofv3 dispatches/tok, tg128, and Qwen4 20k KLD vs champion.
      · done when: test-backend-ops passes all 4 gate_prescaled=0 cases, rocprofv3 confirms dispatch delta on MI210 Qwen4-35B-A3B, greedy output matches champion, Q4 20k KLD <= 0.005, and paired tg128 receipt (3 rounds x 5 reps) is filed with GO/DROP decision.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d01-llamacpp-qwen4-hip-prs.md` `research/deep-dives/intake-20261207-dec7/w4a-llamacpp-qwen4-companions.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:ggml/src/ggml-cuda/dsv4-hc.cu llama.cpp:ggml/src/ggml-cuda/fusion.cu llama.cpp:tests/test-backend-ops.cpp` · `approach`: Add the 3-op SIGMOID->SCALE->DSV4_HC_POST match allowing gate_scale_in == nullptr, guard against Wave 33E tail-combine overlap, run test-backend-ops + rocprofv3 + MI210 tg128 + 20k KLD. · `acceptance`: 4/4 gate_prescaled=0 backend-ops PASS, MI210 dispatch delta + paired tg128 + 20k KLD <= 0.005 receipt filed.

**Target:** `handoffs/active/kernel-champion-and-promotion.md` → `## Track: c22-signed-experimental-checks` → `### Backlog`

```markdown
- [ ] **HIP-DPP-PREFIX-SUM-GFX90A-1** [inference] Port merged llama.cpp PR #32867 GCN/CDNA DPP warp_prefix_inclusive_sum (row_shr 1/2/4/8 plus row_bcast:15/31) to experimental common.cuh, run test-backend-ops -o CUMSUM correctness and perf A/B on MI210 (gfx90a), and emit an upstream-ready CDNA2 confirmation table for INF-88.
      · done when: test-backend-ops -o CUMSUM passes float/int wave64 boundary tests on MI210, paired perf receipt across small/large CUMSUM shapes plus Qwen4/Qwen3.8 caller audit is filed, and INF-88 upstream comment draft is saved.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d01-llamacpp-qwen4-hip-prs.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:ggml/src/ggml-cuda/common.cuh llama.cpp:ggml/src/ggml-cuda/cumsum.cu` · `approach`: Port PR #32867 DPP row_shr/row_bcast wave64 scan guarded by CDNA2 macro, verify CUMSUM correctness and perf A/B on gfx90a, and confirm actual Qwen4/Qwen3.8 call-site frequency. · `acceptance`: test-backend-ops -o CUMSUM PASS + MI210 A/B table + INF-88 confirmation receipt filed.

**Target:** `handoffs/active/kernel-champion-and-promotion.md` → `## Track: c22-signed-experimental-checks` → `### Backlog`

```markdown
- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.
      · done when: JSON receipt logs per-(-ub, repeat) greedy token SHA, per-layer conv/GDN divergence, multi-stream qsa-sparse parity, and a line-by-line gap diff of PR #33953/#33868 vs local HIP and AVX-512 kernels.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d01-llamacpp-qwen4-hip-prs.md` `research/deep-dives/intake-20261207-dec7/w4a-llamacpp-qwen4-companions.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:ggml/src/ggml-cuda/mmvf.cu llama.cpp:ggml/src/ggml-cuda/gated_delta_net.cu llama.cpp:src/models/qwen4.cpp` · `approach`: Freeze prompt + seed + -ub in {64,256,512,1024} x 2 A/A repeats on MI210 and CPU; verify multi-stream qsa-sparse; diff PR #33953/#33868 against local kernels to decide whether a follow-on port is warranted. · `acceptance`: Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed.

### P2 — Port PR #33685 quantizer policy with override tests and run a bounded ISTA-only IQ3_XXS/IQ3_S KLD + MI210/Zen 5 throughput/VRAM screen.

- **Project decision:** Improve Qwen4 low-bit (Q2_K/IQ3_XXS) quality-per-byte and np=8 MI210 VRAM headroom without admitting refusal-ablated packs.
- **Pinned implementation gap:** llama.cpp:src/llama-quant.cpp (PR #33685 absent locally per D01); handoffs/active/quantization-and-low-bit.md (INF-80). — Local quantizer lacks PR #33685 hc_* Q8_0 floor + ~7.9 MB control-tensor BF16 protection, and unedited ISTA GSQ-RCO IQ3_XXS has no MI210/Zen 5 KLD or np=1/4/8 speed receipt vs Q4_K_M.
- **Expected benefit direction:** Sharply lower low-bit KLD (upstream Q2_K 0.945 -> 0.458) and ~14 GB GPU core footprint at np=8; Q4_K_M speed and KLD baseline must not regress.
- **Execution conditions (impl / isolated probe / activation):** Implementation: experimental quantizer branch. Isolated probe: ISTA files only (alesha uncensored pack excluded per policy) on MI210 S1 and Zen 5 S2. Production activation: passes KLD <= 0.005 or explicit low-bit tier sign-off.
- **Primary owner:** `handoffs/active/quantization-and-low-bit.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/quantization-and-low-bit.md` → `## Track: iqk-iquant-enablement` → `### Backlog`

```markdown
- [ ] **QWEN4-CTRL-TENSOR-Q8-FLOOR-1** [inference] Port PR #33685 qwen4exp control-tensor policy (floor hc_* to Q8_0 and keep ssm_beta/ssm_alpha/ple_conv1d BF16 while preserving --pure and --tensor-type overrides) to experimental llama-quantize, and run paired Qwen4 20k WikiText-2 KLD and MI210/Zen 5 tg128 A/B at Q4_K_M and Q2_K.
      · done when: Synthetic override/type-map unit tests PASS, and paired 20k KLD + size + MI210/Zen 5 tg128 receipt decides whether to adopt the Q8_0 hc_* floor for future Qwen4 GGUFs.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d01-llamacpp-qwen4-hip-prs.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:src/llama-quant.cpp` · `approach`: Implement hc_* Q8_0 floor and ~7.9 MB control-tensor BF16 protection respecting --pure/--tensor-type, verify type map, then measure paired 20k KLD and tg128 on MI210 and Zen 5. · `acceptance`: Type-map unit tests PASS + paired 20k KLD/size/tg128 receipt filed.

**Target:** `handoffs/active/quantization-and-low-bit.md` → `## Track: iqk-iquant-enablement` → `### Backlog`

```markdown
- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5.
      · done when: Pinned SHA-256 manifest of ISTA GGUF tensor types plus paired 20k KLD, MI210 np=1/4/8 VRAM/tok/s, and Zen 5 48T tok/s receipt vs Q4_K_M is filed with GO/DROP decision on dense IQ3_XXS MMVQ kernel work.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d02-gsq-rco-and-strata.md` `research/deep-dives/intake-20261207-dec7/w2a-kernel-and-profiler-repos.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:ggml/src/ggml-cuda/mmvq.cu llama.cpp:ggml/src/ggml-cuda/mmq.cu` · `approach`: Fetch ISTA IQ3_XXS and IQ3_S only (verify provenance, no refusal-ablation vector), dump per-tensor RCO map, run paired 20k KLD and MI210 np=1/4/8 + Zen 5 48T speed vs Q4_K_M. · `acceptance`: Pinned RCO manifest + paired 20k KLD + MI210/Zen 5 throughput/VRAM receipt filed.

### P3 — Build a 2D-safe gfx90a s_memrealtime stage-stamp header, score curated wave64/dispatch checks on >= 20 labeled fixtures, and replay retained AutoKernel journals offline.

- **Project decision:** Strengthen AutoKernel/AKX intra-kernel diagnosis, wave64 static/dispatch verification, and search-loop slot efficiency on MI210 and Zen 5.
- **Pinned implementation gap:** handoffs/active/autokernel-akx-program.md (INF-82), handoffs/active/autokernel-loop.md (INF-06), docs/guides/kernel-performance-runbook.md. — rocprofv3 lacks intra-kernel wave timelines on gfx90a; AKX lacks a labeled-corpus evaluation of wave64/LDS static hazards and emitted-assembly dispatch witnesses; live search loop lacks an offline census of backup-rescue and coarse-to-fine promotion value.
- **Expected benefit direction:** Faster Stage-3 stall diagnosis, fewer silent fallback/wave64 bugs reaching GPU runs, and quantified slot savings before altering live search; zero false-negative escapes on keep gate.
- **Execution conditions (impl / isolated probe / activation):** Implementation: non-inference header/tests and offline replay scripts on S3 cores. Isolated probe: hipcc compile check + labeled corpus + offline journal replay. Production activation: blocking gate or search-loop change requires separate approval after offline precision/recall and rescue thresholds pass.
- **Primary owner:** `handoffs/active/autokernel-akx-program.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/autokernel-akx-program.md` → `## Track: autokernel-cross-workload-keep-gate` → `### Backlog`

```markdown
- [ ] **AKX-INTRAKERNEL-WAVE64-PROBE-1** [non-inference] Author and hipcc-compile a minimal gfx90a intra-kernel s_memtime/s_memrealtime wave64 stage-stamp header (zero LDS, 2D-block-safe warp indexing fixing IKP's 1D collision, explicit bounded global trace buffer per WeaveProfiler) for Kernel Performance Runbook Stage 3 stall diagnosis.
      · done when: Header compiles cleanly with hipcc --offload-arch=gfx90a, unit test verifies 2D-block wave IDs have zero collisions and bounded buffer writes, and runbook Stage 3 cites the header path.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d03-sks-weaveprofiler-repo2reproduce-tensorlean.md` `research/deep-dives/intake-20261207-dec7/w2a-kernel-and-profiler-repos.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `docs/guides/kernel-performance-runbook.md` · `approach`: Write a small standalone HIP header using s_memrealtime and linearized 2D wave IDs into a caller-supplied global ring buffer (0 LDS), compile-test for gfx90a, and wire into Stage 3 diagnosis notes. · `acceptance`: hipcc gfx90a compile PASS + 2D wave-ID unit test PASS + runbook Stage 3 reference added.

**Target:** `handoffs/active/autokernel-akx-program.md` → `## Track: autokernel-cross-workload-keep-gate` → `### Backlog`

```markdown
- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.
      · done when: Labeled corpus receipt reports precision, recall, false-alarm rate, and missed hazards across >= 20 real HIP/CPU fixtures plus emitted-source hash/dispatch witness check, with GO/HOLD decision on promoting any rule to blocking.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/w2b-kernelbrain-specgen-kernelopt.md` `research/deep-dives/intake-20261207-dec7/w3b-stepquant-rocmport-kernelopt-repos.md` `research/deep-dives/intake-20261207-dec7/w2a-kernel-and-profiler-repos.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/autokernel-akx-program.md` · `approach`: Assemble >= 20 labeled positive/negative HIP/CPU kernel fixtures (warp-size 32 assumptions, LDS bank/barrier hazards, silent assembly fallback), score advisory rules, and record full confusion matrix before any gate promotion. · `acceptance`: Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS.

**Target:** `handoffs/active/autokernel-loop.md` → `## Track: autokernel-research-loop` → `### Backlog`

```markdown
- [ ] **AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1** [non-inference] Replay retained AutoKernel chain histories offline to measure how often SKS-style core/extra backup preservation or KernelBrain-style coarse-to-fine promotion would rescue a failed composite candidate or save evaluation slots versus current AK-CHAIN-ABT-FUTILITY, without modifying the live search loop.
      · done when: Offline census JSON over frozen retained chain logs reports failure breakdown, false-prune rate, counterfactual backup rescue upper bound (keeping unseen candidates explicitly missing), and GO/DROP verdict on search-loop changes.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d03-sks-weaveprofiler-repo2reproduce-tensorlean.md` `research/deep-dives/intake-20261207-dec7/w2a-kernel-and-profiler-repos.md` `research/deep-dives/intake-20261207-dec7/w2b-kernelbrain-specgen-kernelopt.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/autokernel-loop.md` · `approach`: Parse existing AutoKernel chain journals (frozen manifest, held-out split, full failure/invalid denominator) to quantify composite-failure rate and coarse-to-fine false-prune rate before touching live search code. · `acceptance`: Offline replay JSON receipt with full denominators and predeclared GO/DROP verdict filed.

### P4 — Implement and unit-test the opt-in phase-sampler seam, then run a paired phase-aware arm (0.90/0.93 -> 0.60) alongside flat 0.6 and 1.0 controls inside HARNESS-QWEN4-SAMPLER-AB-1.

- **Project decision:** Reduce Qwen4 reasoning loops/stalls without sacrificing answer accuracy by testing phase-aware temperature switching on our own harness.
- **Pinned implementation gap:** handoffs/active/harness-program.md:L358 (open HARNESS-QWEN4-SAMPLER-AB-1 tests flat temperatures only). — llama-server/orchestrator slot lacks an opt-in reasoning-state phase temperature switch (T_think vs T_answer) with speculative-boundary handling, and HARNESS-QWEN4-SAMPLER-AB-1 has no phase-aware arm.
- **Expected benefit direction:** Lower hang/loop rate and cleaner final answers while keeping default OFF until paired MI210/CPU receipts pass predeclared thresholds.
- **Execution conditions (impl / isolated probe / activation):** Implementation: opt-in seam with unit tests (byte-identical when off). Isolated probe: gated on HARNESS-PHASE-SAMPLER-SEAM-1 and QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1. Production activation: default sampler flip only if hang <= 10% and resolved rate improves.
- **Primary owner:** `handoffs/active/harness-program.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/harness-program.md` → `## Track: harness-selection-and-integration` → `### Backlog`

```markdown
- [ ] **HARNESS-PHASE-SAMPLER-SEAM-1** [non-inference] Implement and unit-test a reasoning-state phase-aware temperature sampler seam for llama-server or the orchestrator slot client (switching T_think vs T_answer on think start/end token IDs, handling no-think prompts, client override precedence, and multi-token speculative accept boundaries on both MI210 and CPU).
      · done when: Unit and integration tests verify exact T_think/T_answer transitions across think-on, think-off, client-override, and speculative multi-token accept fixtures with byte-identical behavior when disabled.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d04-smalltide-phase-sampling.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:tools/server/server-task.cpp epyc-orchestrator:src/llm_primitives/llm_primitives.py` · `approach`: Add opt-in reasoning-phase temperature switching keyed on think start/end token IDs, test speculative boundary crossing and client override behavior, keep default OFF until P4 A/B settles. · `acceptance`: Unit tests for all 4 transition cases + disabled byte-identity check PASS.

**Target:** `handoffs/active/harness-program.md` → `## Track: harness-selection-and-integration` → `### Backlog`

```markdown
- [ ] **HARNESS-QWEN4-PHASE-SAMPLER-ARM-1** [inference] Extend HARNESS-QWEN4-SAMPLER-AB-1 with a paired phase-aware arm (T_think=0.90 or 0.93, T_answer=0.60) against matched flat 0.6 and 1.0 controls at top_p 0.95, top_k 20, min_p 0 on the 48-long-task screen and held-out suite, recording per-item traces, loop/stall rates, phase transitions, tokens, and full error/cap denominators.
      · done when: Paired JSON receipt on MI210 and CPU (separately reported) compares phase-aware vs flat 0.6 and 1.0 with paired intervals, complete failure/cap/loop denominators, and predeclared GO/DROP verdict (drop if hang > 10% at 48-task screen or < 3 pp gain without loop reduction).
      · gate: HARNESS-PHASE-SAMPLER-SEAM-1 QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1        · inputs: `research/deep-dives/intake-20261207-dec7/d04-smalltide-phase-sampling.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/harness-program.md` · `approach`: Reuse HARNESS-QWEN4-SAMPLER-AB-1 runner once HARNESS-PHASE-SAMPLER-SEAM-1 lands; run 48-long-task screen first, advance surviving arms to held-out suite with 3 seeds. · `acceptance`: Paired MI210 + CPU JSON receipts with raw per-item traces, loop/hang rates, and GO/DROP verdict filed.

### P5 — Re-audit resting INT8 GDN checkpoints with full-vocab KLD + 8k post-restore per-head drift (keeping running state FP32 and excluding rollback slots) and profile Zen 5 state/snapshot decode share.

- **Project decision:** Validate resting GDN prefix checkpoint compression safely while protecting FP32 running state and sizing Zen 5 rollback overhead.
- **Pinned implementation gap:** handoffs/active/kv-cache-program.md (RTG-58), handoffs/active/cpu-decode-roofline-program.md, llama.cpp:src/llama-memory-recurrent.cpp. — D07 found our prior INT8 state smoke used top-3-prob KLD, showed a 4x state-byte discrepancy, lacked an A/A arm, and would compress CPU speculative-rollback snapshots; Zen 5 GDN snapshot wall-time share is unmeasured.
- **Expected benefit direction:** Accurate prefix-checkpoint KLD decision and measured go/no-go for DeltaLog-style rollback on Zen 5; zero risk to FP32 running state accuracy.
- **Execution conditions (impl / isolated probe / activation):** Implementation: instrumentation/audit only. Isolated probe: MI210 S1 + Zen 5 48T S2 with preflight. Production activation: resting INT8 checkpoint enablement requires full-vocab KLD <= 0.005 and 8k post-restore parity.
- **Primary owner:** `handoffs/active/kv-cache-program.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/kv-cache-program.md` → `## Track: kv-unified-stack-rollout` → `### Backlog`

```markdown
- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control.
      · done when: JSON receipt reconciles exact GDN state byte accounting, verifies speculative-rollback exclusion, and reports A/A + value-axis INT8 vs FP32 full-vocab KLD (<= 0.005 gate) and 8k post-restore per-head drift with GO/DROP verdict.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d07-statetier-leapquant-histate.md` `research/deep-dives/intake-20261207-dec7/w2d-stepquant-damp.md` `research/deep-dives/intake-20261207-dec7/w3a-deltalog-sparsegdn-quant-recurrent.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:src/llama-memory-recurrent.cpp handoffs/active/kv-cache-program.md` · `approach`: Audit exact recurrent state byte allocation, separate resting prefix checkpoints from rollback slots, run full-vocab KLD + 8k post-restore decode split by decay half-life with A/A control; keep running state FP32. · `acceptance`: Byte-reconciliation + A/A + full-vocab KLD + 8k per-head drift receipt with GO/DROP verdict filed.

**Target:** `handoffs/active/cpu-decode-roofline-program.md` → `## Track: cpu-decode-roofline-program` → `### Backlog`

```markdown
- [ ] **CPU-GDN-STATE-ROLLBACK-PROFILE-1** [inference] Profile one served hybrid model (Qwen3.8-Flash-Next or Qwen4-35B-A3B, MTP on vs off, pinned shape) on Zen 5 EPYC (48T) to measure the share of decode wall-time spent in GDN state writes and speculative-rollback snapshots before deciding whether DeltaLog-style deferred factor logs warrant a prototype.
      · done when: Per-op Zen 5 profile receipt reports exact GDN state-write and rollback-snapshot wall-time share (MTP on vs off) with predeclared gate (prototype DeltaLog rollback only if state-snapshot overhead >= 3% of decode wall-time).
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/w3a-deltalog-sparsegdn-quant-recurrent.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:src/llama-memory-recurrent.cpp handoffs/active/cpu-decode-roofline-program.md` · `approach`: Run a pinned 48T Zen 5 profile on Nodes 2+3 with E22 preflight, instrumenting GDN state copy/snapshot calls under MTP on vs off; stop if overhead < 3%. · `acceptance`: Zen 5 per-op profile JSON with state/snapshot wall-time share and GO/DROP decision filed.

### P6 — Replay a floor-guarded fractional draft-length solver offline on retained MI210/CPU traces and run a clean-room portable SuffixDrafter-v5 cursor benchmark on agentic edits.

- **Project decision:** Improve batched speculative decoding throughput at np=4/8 and agentic edit workloads on MI210 and Zen 5.
- **Pinned implementation gap:** handoffs/active/speculative-decoding.md (INF-50; SPEC-NP-ONOFF-CURVE-1 done). — Fixed draft depth leaves per-request acceptance variance unexploited at np=4/8 (CoRe-Draft's affine solver needs a floor guard per D08), and no clean-room longest-suffix cursor arm has been benchmarked against prompt-lookup/MTP.
- **Expected benefit direction:** Higher net tok/s on heterogeneous np=4/8 batches and agentic code edits with exact lossless verification; no live server hook until offline gain >= 5%.
- **Execution conditions (impl / isolated probe / activation):** Implementation: standalone offline solver + clean-room portable suffix matcher. Isolated probe: offline replay on frozen traces + MI210/Zen 5 agentic edit screen. Production activation: >= 5% net tok/s gain with lossless greedy parity.
- **Primary owner:** `handoffs/active/speculative-decoding.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/speculative-decoding.md` → `## Track: speculative-decoding-mtp-refresh` → `### Backlog`

```markdown
- [ ] **SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1** [non-inference] Implement a standalone floor-guarded fractional draft-length router (fixing D08's latency-floor counterexample in CoRe-Draft's affine cost solver) and replay it offline on retained SPEC-NP-ONOFF-CURVE-1 and Chains #110-#123 MI210 (np=4/8) and Zen 5 traces against fixed-depth and p_min baselines.
      · done when: Unit tests verify floor-guarded solver optimality and < 50 us per-step runtime, and offline replay JSON on held-out trace splits reports predicted throughput delta vs incumbent with predeclared GO/DROP rule (prototype live server hook only if >= 5% net gain after solver overhead).
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d08-core-draft-speculative-routing.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/speculative-decoding.md` · `approach`: Code standalone Python/C++ fractional solver with explicit latency-floor guard, unit-test on D08 counterexample, and replay on frozen MI210 np=4/8 and CPU trace receipts. · `acceptance`: Solver unit tests (< 50 us/step) PASS + held-out offline replay JSON with GO/DROP decision filed.

**Target:** `handoffs/active/speculative-decoding.md` → `## Track: speculative-decoding-mtp-refresh` → `### Backlog`

```markdown
- [ ] **SPEC-SUFFIX-V5-PORTABLE-ARM-1** [inference] Benchmark a clean-room portable SuffixDrafter-v5-style longest-suffix cursor arm (strictly separated from learned DFlash2/MTP) on a frozen multi-turn agentic code-edit prompt set on MI210 and Zen 5 CPU against our incumbent prompt-lookup and MTP baselines.
      · done when: Paired JSON receipt on MI210 and Zen 5 reports acceptance rate, net tok/s, greedy exact-match rate, and wall-time vs incumbent prompt-lookup and MTP on held-out agentic edits with GO/DROP decision (>= 5% net tok/s win to integrate).
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d02-gsq-rco-and-strata.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `llama.cpp:common/speculative.cpp handoffs/active/speculative-decoding.md` · `approach`: Implement clean-room portable longest-suffix cursor matching (no Strata CUDA coupling), verify lossless greedy match, and benchmark paired on MI210 and Zen 5 agentic code-edit traces. · `acceptance`: Paired MI210 + Zen 5 acceptance/tok/s/exact-match JSON receipt with GO/DROP verdict filed.

### P7 — Run a bounded pure-harness BM25 chunk-selection + evidence-before-question replay screen against full-context, matched-token, and thinking-on controls.

- **Project decision:** Test whether pure-harness evidence replay improves long-context retrieval on Qwen3.8/Qwen4 without model surgery or waiting for NoteBank code.
- **Pinned implementation gap:** handoffs/active/long-context-program.md (INF-59). — NoteBank code is unreleased (M2) and ReContext's attention selector requires eager attention weights (W3C), yet D06 found BM25 beats NoteBank's native router on RULER.
- **Expected benefit direction:** Potential training-free long-context accuracy gain on GDN hybrids with zero kernel changes; stop cleanly if gain < 3 pp or latency overhead > 15%.
- **Execution conditions (impl / isolated probe / activation):** Implementation: pure-harness script only. Isolated probe: frozen held-out long-context tasks on MI210/CPU. Production activation: >= 3 pp gain at <= 15% latency overhead.
- **Primary owner:** `handoffs/active/long-context-program.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/long-context-program.md` → `## Track: attention-matching-kv-compaction` → `### Backlog`

```markdown
- [ ] **LC-BM25-REPLAY-HARNESS-SCREEN-1** [inference] Screen a pure-harness BM25 chunk-selection plus evidence-before-question replay baseline (requiring zero model surgery or unreleased NoteBank code) against full-context no-replay and matched-added-token controls on held-out long-context tasks for Qwen3.8-27B / Qwen4-35B-A3B.
      · done when: Paired JSON receipt over frozen held-out long-context tasks (thinking-on control included) reports accuracy, end-to-end latency, added tokens, and complete error/abstention denominators with GO/DROP threshold (>= 3 pp accuracy gain at <= 15% latency overhead).
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d06-notebank-and-ahatamiz1.md` `research/deep-dives/intake-20261207-dec7/w2c-march-recontext.md` `research/deep-dives/intake-20261207-dec7/w3c-recontext-repo.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/long-context-program.md` · `approach`: Chunk long inputs (~512 tok), retrieve top-k via BM25, replay selected evidence before the question without touching model kernels, and compare against full-context + matched-token + thinking-on controls. · `acceptance`: Paired accuracy/latency/token JSON receipt with full denominators and GO/DROP verdict filed.

### P8 — Add start/middle/end judge-elision boundary tests + <=Q3 behavioral-drift checklist, and produce a read-only static instruction inventory + blind ablation spec.

- **Project decision:** Eliminate silent judge-truncation artifacts and refusal-only blind spots in eval harnesses, and prepare a grounded static audit of agent instruction files.
- **Pinned implementation gap:** handoffs/active/eval-tower-program.md (EVL-14), handoffs/active/context-and-token-economy.md (RTG-08), handoffs/active/engineering-hygiene-backlog.md:L355 (open AGENTFILE-INJECT-DEPLOY). — Head/tail 4,000-char elision can still silently drop middle assertions without marking judgments inconclusive; <=Q3 evals lack harmful-answer/over-refusal drift controls next to KLD; CLAUDE.md/skills lack a static bucket inventory paired with a pre-registered blind ablation spec.
- **Expected benefit direction:** Higher eval validity (no grader-cap false negatives or undetected <=Q3 behavioral drift) and evidence-based token economy without risking permanent guardrails.
- **Execution conditions (impl / isolated probe / activation):** Implementation: unit tests, checklist docs, and read-only inventory/spec only (no edits to ratified CLAUDE.md/skills). Isolated probe: pytest on judge assembly. Production activation: any instruction pruning requires separate operator approval after blind ablation.
- **Primary owner:** `handoffs/active/eval-tower-program.md`
- **Six minimum-rigor controls:** Frozen input manifest + SHA-256 (prompts/GGUF/fixtures); incumbent baseline (local champion v11/v12 or flat sampler/full-context); per-item raw outputs retained; held-out split/later window (or deterministic conformance fixtures for non-inference tasks); complete denominator including fails/timeouts/abstentions/invalid runs; predeclared stop/promotion rule stated in each box `done when`.

**Target:** `handoffs/active/eval-tower-program.md` → `## Track: scoring-infra-standardization` → `### Backlog`

```markdown
- [ ] **EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1** [non-inference] Audit active LLM-as-judge prompt assembly sites for truncation/elision caps (adding boundary unit tests for assertions at start, middle, and end so elided evidence fails-closed as inconclusive) and add a paired behavioral-drift protocol (harmful-answer share + benign over-refusal alongside KLD, with same-build A/A and Q8_0 null controls) for low-bit (<=Q3) model evaluations.
      · done when: Judge boundary unit tests PASS across all audited assembly sites with explicit elision metadata, and scoring-infra docs/checklists codify the <=Q3 behavioral-drift controls and exclusion of refusal-ablated packs.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d10-abliteration-quant-and-context-ablation.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/eval-tower-program.md epyc-orchestrator:src/` · `approach`: Inspect every judge prompt formatter in epyc-orchestrator/eval scripts for char/item caps, add start/middle/end assertion tests that mark elided summaries inconclusive, and document the <=Q3 behavioral-drift checklist. · `acceptance`: Judge elision boundary tests PASS + <=Q3 behavioral-drift protocol documented.

**Target:** `handoffs/active/context-and-token-economy.md` → `## Track: delegation-context-preassembly` → `### Backlog`

```markdown
- [ ] **CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1** [non-inference] Perform a read-only static inventory of CLAUDE.md, AGENTS.md, and .claude/skills/*/SKILL.md (classifying bytes into restates-code, lint-enforceable, on-demand manual, and permanent guardrail without modifying ratified files, coordinated with AGENTFILE-INJECT-DEPLOY) and draft a pre-registered blind paired ablation protocol with opened-file traces and cache-aware token accounting.
      · done when: Static byte-classification inventory JSON and pre-registered blind ablation protocol spec (with guardrail preservation criteria, opened-file trace check, and cache-aware token formula) are filed without altering ratified agent files.
      · gate: none        · inputs: `research/deep-dives/intake-20261207-dec7/d10-abliteration-quant-and-context-ablation.md`
```
- **Brief (`handoff_box.py --brief --brief-author intake`):** `where`: `handoffs/active/context-and-token-economy.md handoffs/active/engineering-hygiene-backlog.md` · `approach`: Inventory actual byte sizes and rule buckets across CLAUDE.md/AGENTS.md/.claude/skills, reconcile ratification status with AGENTFILE-INJECT-DEPLOY, and draft the blind ablation protocol for operator review before any pruning. · `acceptance`: Read-only static inventory JSON + pre-registered blind ablation protocol spec filed.

## Monitors and knowledge closures

| ID | Posture | Owner | Trigger / closure rationale |
|---|---|---|---|
| M1 | `monitor` | `handoffs/active/model-evaluation-queue.md` | Reopen only when publisher releases averaged pass@1 parent-matched evals or a reproducible mask recipe on main@510b62e+. (Considered immediate Apprentice KLD/eval run; declined now because pass@3/bpw/recipe gaps leave no credible baseline and 7/9 patch files do not apply locally.) |
| M2 | `monitor` | `handoffs/active/long-context-program.md` | Reopen model-side prototype only after public code release (with note-write latency timed separately and BM25/thinking-on controls). (Considered immediate NoteBank C++/HIP prototype; closed to monitor per operator steering and absent upstream code, while pure-harness BM25 replay runs in P7.) |
| M3 | `monitor` | `handoffs/active/model-evaluation-queue.md` | Reopen only when an active local weight-distillation consumer opens with a defined target student and MI210 memory budget. (Considered MI210 1.7B DWC feasibility smoke; closed to monitor because no active weight-distillation consumer exists in EPYC.) |
| M4 | `monitor` | `handoffs/active/quantization-and-low-bit.md` | Reopen STEPQuant/DAMP/HiState if served batch reaches >= 32 or GDN state exceeds 10% of MI210 HBM; reopen SparseGDN if chunked GDN scan becomes a dominant share of long prefill. (Considered immediate STEPQuant/SparseGDN HIP ports; closed to monitor because running state is < 2% HBM at np=8 and SparseGDN is lossy + n_ubatch-sensitive.) |
| M5 | `monitor` | `handoffs/active/harness-program.md` | Reopen only if P4 (HARNESS-QWEN4-PHASE-SAMPLER-ARM-1) reproduces a persistent loop rate > 2% with verified phase switching. (Considered adding thermal-kick arm to P4 immediately; closed to monitor until base phase arm establishes a residual loop signal.) |
| M6 | `monitor` | `handoffs/active/speculative-decoding.md` | Reopen DFlash2 port after built-in Qwen4 MTP baseline shows a gap; reopen SpecGen only if streamed prefix cancellation and spare validation slots exist. (Considered immediate DFlash2 Strata port and SpecGen fork loop; closed to monitor due to unmet prerequisite baselines and SpecGen's own ablation.) |
| K1 | `decline` | `handoffs/active/quantization-and-low-bit.md` | Durable policy record; no implementation task. (Considered including alesha-pro pack in P2; explicitly declined per operator steering and 2612.06673v1 behavioral-drift evidence.) |
| K2 | `knowledge-only` | `handoffs/active/autokernel-akx-program.md` | Durable KB reconciliation note; no active checkbox. (Considered HIP PTX-style formal verifier port; closed as knowledge-only per operator steering ('no re-ingest needed beyond reconciling the bug count') and existing AKX mutation gate.) |
| K3 | `knowledge-only` | `handoffs/active/kernel-champion-and-promotion.md` | Durable KB/handoff record; no active checkbox. (Considered porting each PR; closed after W2A/W4A local code audits confirmed equivalence or inapplicability.) |
| K4 | `knowledge-only` | `handoffs/active/amd-upstream-contribution.md` | Durable context note; MI210 DPP confirmation number produced by P1. (Considered creating a separate INF-88 checkbox; closed as knowledge-only because AMD-UP-0 and P1 already cover the overlap refresh and MI210 receipt.) |
| K5 | `knowledge-only` | `handoffs/active/quantization-and-low-bit.md` | Durable architectural rule; no active checkbox. (Considered testing BF16/RTN-INT8 running GDN state; closed as knowledge-only because three independent papers (StateTier, STEPQuant, 2611.01864v1) establish severe long-reasoning loss.) |

## Complete recommendation mapping

| Ledger row | Source or review | Retained recommendation | Terminal plan mapping |
|---|---|---|---|
| D7-01 | d01.json (D01-A1) — ['intake-3628', 'intake-3656'] | Prepare experimental HIP three-node HC-post consumer fusion plus prescaled/unprescaled graph fixtures; require memory guards, numerical outputs and fusion hit/launch counters before bounded ABBA. | P1 / QWEN4-HC-POST-3OP-FUSION-1 |
| D7-02 | d01.json (D01-A2) — ['intake-2962'] | Port float DPP scan to experimental common.cuh after confirming #32215 prerequisites; screen float wave64 boundary/long-row correctness and real Qwen chunking CUMSUM frequency; do not count uint32 MMID as a beneficiary. | P1 / HIP-DPP-PREFIX-SUM-GFX90A-1 |
| D7-03 | d01.json (D01-A3) — ['intake-3652'] | Diff generic BF16 MMVF/ID/gate/bias coverage against local M=1 and pair kernels; add only missing aligned vector path and multi-token fusion with strongest local baseline; retain local threshold8 until measured shape sweep justifies changing it. | P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 |
| D7-04 | d01.json (D01-A4) — ['intake-3653'] | Prepare Qwen4 quantizer policy and synthetic override/type-map checks, then bounded fixed-corpus KLD plus held-out reasoning and CPU/MI210 throughput comparison of stock, Q8 HC+protected control, and BF16 HC artifacts. | P2 / QWEN4-CTRL-TENSOR-Q8-FLOOR-1 |
| D7-05 | d01.json (D01-A5) — ['intake-3654'] | Freeze token stream/checkpoint/-ub matrix and record full per-layer conv/GDN arrays, logits and dispatch, including A/A controls, across CPU and HIP before and after each fusion; locate earliest differing element and predeclare tolerance/greedy divergence stop rule. | P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 |
| D7-06 | d01.json (D01-A6) — ['intake-3655'] | Compare current GDN sublayer/cache fusion to channel-major conv fusion; port conv with safe alias/lifetime tests at tokens1,32,33, then implement a distinct wave64 prologue mapping with replay/sequence boundary tests and resource audit. | P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 |
| D7-07 | d01.json (D01-A7) — ['intake-3628', 'intake-3653', 'intake-3655'] | Inspect existing CPU HC/GDN SIMD fusion overlap, then prepare AVX-512 gate/conv producer-consumer fusion deltas with fixed NPS4 placement comparisons; no extrapolated GPU percentages. | P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 |
| D7-08 | d01.json (D01-A8) — ['intake-3652', 'intake-2962', 'intake-3628'] | Update AMD-UP contribution overlap analysis with merged upstream fixes and open BF16 MMVF PR before selecting local M=1 wave64 GEMV; distinguish shared vectorization principle from multi-token/gated scope. | K4 (knowledge-only: upstream contribution overlap refresh) |
| D7-09 | d02.json (D02-A1) | Pinned ISTA mixed-type manifest plus matched Qwen4 quality/throughput control | P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1 |
| D7-10 | d02.json (D02-A2) | Separate kernel and end-to-end crossover for IQ3_XXS vs Q4_K_M at np=1/4/8 on MI210 and Zen 5 | P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1 |
| D7-11 | d02.json (D02-A3) | gfx90a-specific codebook and interleaved activation prototype | P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1 |
| D7-12 | d02.json (D02-A4) | Portable suffix/cursor draft arm separated from learned DFlash2 | P6 / SPEC-SUFFIX-V5-PORTABLE-ARM-1 |
| D7-13 | d02.json (D02-A5) | DFlash2 HIP/CPU port after measured built-in MTP baseline | M6 (monitor: Strata DFlash2 HIP/CPU port after MTP baseline) |
| D7-14 | d02.json (D02-A6) | Preserve control-vector provenance and operator exclusion | K1 (declined for quality A/Bs: exclude refusal-ablated uncensored pack) |
| D7-15 | d03.json (D03-A1) | {'id': 'D03-A1', 'owner': 'handoffs/active/autokernel-akx-program.md (kernel-performance-runbook Stage 3)', 'tag': 'inference', 'title': 'MI210 intra-kernel timeline: try rocprofv3 thread trace on one MMQ or FA kernel first; prototype s_memtime stage stamps only if it is unusable', 'done_when': 'Receipt states whether thread trace yields a per-wave stage ... | P3 / AKX-INTRAKERNEL-WAVE64-PROBE-1 |
| D7-16 | d03.json (D03-A2) | {'id': 'D03-A2', 'owner': 'handoffs/active/autokernel-loop.md', 'tag': 'non-inference', 'title': 'Offline census of rejected or failed multi-edit AK proposals: how many have a separable core, and what the extra measurement slots would cost', 'done_when': 'Counts filed with journal digest; backup retention is trialled only if separable cores are common eno... | P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 |
| D7-17 | d03.json (D03-A3) | {'id': 'D03-A3', 'owner': 'research/intake_index.yaml (integrator)', 'tag': 'non-inference', 'title': 'Mark intake-3453 claim 2 confirmed; correct the intake-3518 note calling TileOPs #1584/#1727 an LDS missing-barrier class', 'done_when': 'Index updated: #1584 is a wrong-stride shared-memory write-write race; #1727 is a global-memory race from a missing ... | K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected) |
| D7-18 | d03.json (D03-A4) | {'id': 'D03-A4', 'owner': 'AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (existing box, S2)', 'tag': 'non-inference', 'title': 'State in the gate report that a repeat-determinism PASS is not race-freedom', 'done_when': 'Report text carries the limitation; no new box.'} | K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected) |
| D7-19 | d04.json (D04-A1) | Extend existing paired A/B with phase-aware 0.9/0.6 and flat 0.6 control at matched top_p 0.95, top_k 20, min_p 0, plus existing official 1.0; implement and validate per-token phase switching in llama-server before claiming the arm exists. Screen separately on MI210 and EPYC CPU, then held-out tasks; freeze model/build/prompts/seeds and capture raw output... | P4 / HARNESS-PHASE-SAMPLER-SEAM-1 HARNESS-QWEN4-PHASE-SAMPLER-ARM-1 |
| D7-20 | d04.json (D04-A2) | Thermal kick and 0.94–0.97 sweep only after a reproduced loop signal and phase-switch control; no assumed benefit or production default. | M5 (monitor: thermal kick and 0.94-0.97 sweep only after reproduced loop signal) |
| D7-21 | d05.json (D05-A1) | Do not queue Apprentice-19B-A3B yet. Reopen on a published mask/recipe or a like-for-like parent eval, or if the operator wants a non-key-role Qwen4 worker. Then: one-token load on the champion build (CPU and HIP, no Chantless patch), paired tasks vs Qwen4 Q8_0 and a byte-matched uniform quant, MI210 np=8 residency and CPU 4x24T speed. | M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe) |
| D7-22 | d05.json (D05-A2) | Do not port the 59b71652 patch to the EPYC fork. If a per-layer expert-width qwen4exp GGUF ever appears, add the array KV read and use existing n_ff_exp_il. | M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe) |
| D7-23 | d05.json (D05-A3) | If Chantless is tried, pin main@510b62e, not feat/qwen4-35b. Its flipped/shuffled-label control arms are a reusable design for feedback-adaptation gates. | M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe) |
| D7-24 | d06.json (D06-A1) | Watch NanboLi/NoteBank for code or a peer-review decision; no prototype before release (operator steering). | M2 (monitor: NoteBank model-side prototype gated on code release) |
| D7-25 | d06.json (D06-A2) | Record as published evidence on GDN retention past training length: pure 1.3B GDN falls to 1.7% RULER at 1M; this does not transfer directly to hybrids with full attention KV. | M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately) |
| D7-26 | d06.json (D06-A3) | Prototype gates: paired plain vs NoteBank vs BM25 on the same archive on Qwen3.8/Qwen4 at matched context; time write, state snapshot/restore and replay separately on MI210 and EPYC CPU; keep K/Q scoring in-graph; test an evicted/windowed-attention arm. | M2 (monitor: NoteBank model-side prototype gated on code release) |
| D7-27 | d06.json (D06-A4) | Apply d06 entry notes: oracle 75.7, single-needle and Mamba-2 multi-fact errors, 16M image-only, shallow-clone commit count. | M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately) |
| D7-28 | d07.json (D07-A1) | Re-adjudicate the DASC INT8 result before any WEAVE work: full-vocabulary teacher-forced KLD, FP32-restore A/A arm, state-level check that each row error is at most row_max/254, zero-state positive control. Pass: INT8 <= max(1.5x A/A, 0.005). Stop and debug if BF16 error exceeds INT8. CPU first. | P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1 |
| D7-29 | d07.json (D07-A2) | Exclude speculative rollback checkpoints from `LLAMA_RS_CKPT_COMP` and add a test. | P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1 |
| D7-30 | d07.json (D07-A3) | The WEAVE trigger rests on a top-3 KLD; hold it until A1. | P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1 |
| D7-31 | d07.json (D07-A4) | Do not enable BF16 GDN running state without a long-generation accuracy gate; the PPL pass is insufficient. | K5 (knowledge-only: keep running GDN state FP32 on MI210 and Zen 5) |
| D7-32 | d07.json (D07-A5) | Offline trace replay of HiState's interval and eviction rules against current checkpoint policy. No kernel work. | M4 (monitor: batch >= 32 state-pool and HiState placement) |
| D7-33 | d07.json (D07-A6) | LeapQuant code release; revisit if GDN serving reaches large batches. | M4 (monitor: batch >= 32 state-pool and HiState placement) |
| D7-34 | d08.json (D08-A1) | Extend the existing SpecFit controller simulation with calibrated batch cost plus survival reward, x=0, full step cost, and an additive-positivity guard; compare Dinkelbach against exhaustive search on small ragged batches including floor-binding cases. Prepare in experimental code only; reuse the existing controller contract rather than invent a new sche... | P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1 |
| D7-35 | d08.json (D08-A2) | On MI210 gfx90a scratch experimental server, compare joint router at np=4/8 against no draft, tuned fixed depth and existing p_min/SpecFit control, separately for 27B+DFlash2 and A3B+MTP at short and 32k context. Use DF2 depths 0/1/3/5/7 and legal MTP depths 0/1/2/4, after capability checks; never assume Draft-16 exists locally. Include homogeneous and mi... | P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1 |
| D7-36 | d08.json (D08-A3) | Fit a separate post-reset Zen 5 EPYC latency/reward model with full draft/verify cost, fixed threads and NUMA placement, np=4/8, matched mixed contexts; compare x=0 and tuned MTP D=4,p_min=.50 against router and p_min .0/.50/.75 depth controls. Treat CPU DFlash2 as a separate optional model arm, never reuse MTP coefficients. | P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1 |
| D7-37 | d08.json (D08-A4) | Continuous batching, SLO/fairness objective and online estimator refresh are follow-ons triggered by a successful net-throughput A2/A3 screen plus observed arrival/churn or calibration drift on a frozen later window. | M6 (monitor: live server draft-length router gated on >= 5% offline replay gain) |
| D7-38 | d09.json (D09-A1) | Amend 3645/3648: STOPD contradiction is confounded; narrow 3648 gradient claim to the unnormalized sum. | M3 (monitor: on-policy distillation cluster gated on active local student consumer) |
| D7-39 | d09.json (D09-A2) | If a distillation consumer appears, compare dense reverse, sampled-token reverse and K-way forward KL on full rollouts, >=3 seeds. | M3 (monitor: on-policy distillation cluster gated on active local student consumer) |
| D7-40 | d09.json (D09-A3) | Prefer STOPD-style truncation over the full DWC stack for a first local trainer. | M3 (monitor: on-policy distillation cluster gated on active local student consumer) |
| D7-41 | d09.json (D09-A4) | ROCm gfx90a spike for dwe-lab/DWC only if D09-A2 favors K-way. | M3 (monitor: on-policy distillation cluster gated on active local student consumer) |
| D7-42 | d10.json (D10-A1) | Pair each eligible original and exact quant build on frozen harmful and benign prompts; record per-item outputs, refusal, harmfulness, capability, judge uncertainty and failures, matched same-build A/A and Q8 null, paired intervals and held-out replication; predeclare smallest effect, sample size and stop rule. KLD remains a separate quality gate. | P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1 |
| D7-43 | d10.json (D10-A2) | Retain operator exclusion of refusal-ablated uncensored packs from quality A/B; record model hashes, edits and provenance; compare the eligible unedited ISTA files. | K1 (declined for quality A/Bs: preserve exclusion of refusal-ablated uncensored pack) |
| D7-44 | d10.json (D10-A3) | Audit actual judge prompt assembly and cap sites with late-position passing/failing assertions; require completeness or explicit inconclusive and retained truncation metadata before judge-based decisions. | P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1 |
| D7-45 | d10.json (D10-A4) | After verifying governance and ratification, inventory instruction loading and mechanically enforceable duplication; preregister isolated paired ablation with transcript-open evidence, blind complete-artifact judging, automated hidden probes and cost including cache; retain safety guardrails. | P8 / CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1 |
| D7-46 | w2a.json (W2A-A1) | Decide whether dense mul_mat_vec_q needs LDS grid staging for IQ3_XXS/IQ2* on gfx90a | P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1 |
| D7-47 | w2a.json (W2A-A2) | Composite kernel proposals carry a mechanically derived core-only backup | P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 |
| D7-48 | w2a.json (W2A-A3) | Declared run settings are checked against the rendered launch command | P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 |
| D7-49 | w2a.json (W2A-A4) | Opt-in gfx90a region-trace header for one stalled kernel | P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 |
| D7-50 | w2b.json (W2B-1) — ['intake-3661', 'intake-3631'] | Offline replay a 4/16/60 promotion ladder against existing futility gates (and provisional SKS scoring) on retained candidates with per-sample timings; report false prunes and cost. | P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 |
| D7-51 | w2b.json (W2B-2) — ['intake-3662'] | Before any speculative-fork trial, check prefix streaming, cancellation and spare validation capacity; evaluate no-termination and historical-best, not only the mean cutoff. No autonomous search restart. | M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction) |
| D7-52 | w2b.json (W2B-3) — ['intake-3663'] | Audit retained actual dispatch and assembled-workload receipts for candidate attribution and matched-precision end-to-end effects on both devices. | P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 |
| D7-53 | w2b.json (W2B-4) — ['intake-3661', 'intake-3662', 'intake-3663'] | Full reproductions only after a bounded replay shows material decision value and an authorized compute window exists. | M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction) |
| D7-54 | w2c.json (W2C-A1) | Operator decision: text-only replay screen on Qwen3.8-27B (then Qwen4): prompt [context; BM25 spans; question] vs plain vs random spans vs repeated question, paired items at a length where plain leaves headroom. No kernel change. Stop at half the items if BM25 does not beat both controls. Separate from the NoteBank prototype hold (D06-A1). | P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1 |
| D7-55 | w2c.json (W2C-A2) | Only if replay helps: add an attention-signal selector arm (ReContext-style, global layers only). Needs score export in our fork; compare against BM25 on accuracy and added time on MI210 and EPYC CPU. | P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1 |
| D7-56 | w2c.json (W2C-A3) | Note that ReContext is not harness-only (needs attention weights) and does not reduce context tokens. | M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons) |
| D7-57 | w2c.json (W2C-A4) | Add BM25 and thinking-on controls to the D06-A3 NoteBank prototype gates. | M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons) |
| D7-58 | w2c.json (W2C-A5) | MARCH: reopen only on released weights/code or a frozen-backbone anchor variant. | M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons) |
| D7-59 | w2d.json (W2D-A1) | Keep the GDN running state FP32 on MI210 and Zen 5. If 16-bit is trialled, use FP16 rather than BF16 and gate on long-generation accuracy (extends D07-A4). | K5 (knowledge-only: keep running GDN state FP32; never use BF16 on short PPL) |
| D7-60 | w2d.json (W2D-A2) | Amend D07-A1: report restore error by head gate half-life; teacher-force a long decode after restore (8K tokens, a proposed value); if value-axis INT8 fails the gate, add key-row and dual-axis arms before WEAVE. | P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1 |
| D7-61 | w2d.json (W2D-A3) | Narrow D07 section 1: uniform per-token rounding is shown harmful; structured per-token formats are claimed near-FP32 by their authors and disputed by StateTier on Qwen3.5-9B. | K5 (knowledge-only: uniform per-token rounding harmful; structured formats unresolved) |
| D7-62 | w2d.json (W2D-A4) | STEPQuant code: revisit only if GDN serving reaches batch >= 32 or state memory becomes binding. | M4 (monitor: STEPQuant code gated on batch >= 32 or binding state memory) |
| D7-63 | w2e.json (W2E-A1) | When an active weight-distillation consumer exists, compare dense full-vocabulary forward KL, DWE with matched full forward KL, and DWC restricted forward KL at matched rollouts and seeds; test gradient expectation and variance first and measure complete wall time and memory. | M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer) |
| D7-64 | w2e.json (W2E-A2) | For a future OPD consumer, test KAT against full, length-matched random/fixed and DWC/STOPD stopping with matched objective; audit early stops, correctness and per-item outcomes, include online teacher scoring cost. | M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer) |
| D7-65 | w2e.json (W2E-A3) | Do not infer correctness or DWC failure from low KL alone; preserve trajectory and task-outcome evidence. | M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer) |
| D7-66 | w3a.json (W3A-A1) | Zen 5: from a per-op profile of one served hybrid (Qwen3.8-Flash-Next, MTP on and off, shape stated) report GDN state write-back plus snapshot time as a share of the decode step. Stop if under 3% (proposed value). Otherwise prototype a factor-log K=1/verify path (read-only base, append (k, delta), rollback by truncation), gated on KLD vs the A/A floor. | P5 / CPU-GDN-STATE-ROLLBACK-PROFILE-1 |
| D7-67 | w3a.json (W3A-A2) | DeltaLog-style factor logs are a candidate for tree verify, where LLAMA_RS_REPLAY is refused and snapshot slots are required: keep per-node (k, delta, cumulative decay) and commit the accepted path. Not evaluated by the paper; only with an active tree lane. | M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead) |
| D7-68 | w3a.json (W3A-A3) | Factor logs do not replace prefix checkpoints: one GDN entry (772-1028 B per head) reaches the 64 KiB FP32 head state after about 64-85 tokens, and the dense base must still be saved. | M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead) |
| D7-69 | w3a.json (W3A-A4) | Extends D07-A2: 2611.01864 shows round-to-nearest INT8 on a repeatedly requantized state drops Qwen-3.5 9B AIME 82.3->54.0; supports excluding speculative rollback checkpoints from LLAMA_RS_CKPT_COMP. Value-axis scaling (the current compressor) is the preferred axis. | K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32) |
| D7-70 | w3a.json (W3A-A5) | Narrows W2D-A3: uniform per-token INT8+SR with value-axis scales loses 1.0-2.8 AIME points on three hybrids in 2611.01864; DAMP's collapsed baseline used key-row scales. No head-to-head. Running state stays FP32. | K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32) |
| D7-71 | w3a.json (W3A-A6) | SparseGDN: revisit if the MI210 chunked GDN scan is a measured material share of long prefill; any trial needs n_ubatch-invariance and KLD checks. | M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead) |
| D7-72 | w3b.json (W3B-1) — ['intake-3673'] | If state memory becomes binding, compare packed state and FP32 control under long-decode accuracy on MI210 and Zen 5; evaluate CPU implementation and ROCm port costs. | M4 (monitor: STEPQuant packed state gated on binding recurrent-state memory) |
| D7-73 | w3b.json (W3B-2) — ['intake-3674'] | Offline evaluate advisory wave64 scanner against labeled real HIP/CUDA examples and existing AKX gates, including false positives, missed patterns and LDS layout; do not make a hard gate without validation. | P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 |
| D7-74 | w3b.json (W3B-3) — ['intake-3675'] | Extend W2B-3 dispatch and assembly audit with exact emitted-source hashes and precision, and validate ablation flags before interpreting component effects. | P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 |
| D7-75 | w3c.json (W3C-A1) | Screen a harness-only external-selector replay baseline against full-context no replay and matched added-token controls; freeze inputs, record per-item outputs, accuracy, latency and token cost, include failures and abstentions, reserve held-out examples, and predeclare stopping and promotion criteria. | P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1 |
| D7-76 | w3c.json (W3C-A2) | Only if the external-selector replay screen helps, assess a separate selected-head attention readout with matched controls and measure its latency and memory cost. | M2 (monitor: attention-head readout gated on external-selector replay screen win) |
| D7-77 | w4a.json (W4A-A1) — ['intake-3677'] | Amend D01-A6: for any in-place conv-state fusion (H15 revival or #33868 port), require scheduler-path alias tests at tokens 1/8/9/32/33 and 2 sequences; snapshot history only if threads split a sequence. | K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable) |
| D7-78 | w4a.json (W4A-A2) — ['intake-3678'] | Amend D01-A5: run every -ub arm twice and require A/A identity or a declared floor before attributing divergence to split geometry. | P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 |
| D7-79 | w4a.json (W4A-A3) — ['intake-3680'] | Verify or add a qsa-sparse fixture with 2+ KV streams, q8_0, distinct content per stream. | K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable) |
| D7-80 | w4a.json (W4A-A4) — ['intake-3680'] | Profile 1 vs 2 deep unified-KV sequences on qwen4exp to size indexer block scoring before any scoping change. | K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable) |
| D7-81 | w4a.json (W4A-A5) — ['intake-3681', 'intake-3656'] | Amend D01-A1: gate HC-post fusion with a dispatch counter, and gate new fusions for consistency between ubatch 1 and verify-sized ubatches. | K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable) |

## Stage-3 filing payload

```json
{
  "format_version": 2,
  "entry_updates": [
    {
      "id": "intake-2962",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / HIP-DPP-PREFIX-SUM-GFX90A-1 ports merged PR #32867 CDNA2 DPP scan to experimental HIP and emits INF-88 MI210 confirmation."
      ]
    },
    {
      "id": "intake-3436",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md",
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 screens ISTA IQ3_XXS MMVQ crossover and P6 benchmarks clean-room portable SuffixDrafter v5; Strata CUDA DFlash2 monitored under M6."
      ]
    },
    {
      "id": "intake-3453",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K2 reconciles 66 paper bugs vs 72 repo rows in intake-3518; PTX-only verifier cannot gate HIP directly."
      ]
    },
    {
      "id": "intake-3628",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-HC-POST-3OP-FUSION-1 ports 3-op SIGMOID->SCALE->DSV4_HC_POST fusion onto experimental HIP."
      ]
    },
    {
      "id": "intake-3629",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1 evaluates unedited ISTA IQ3_XXS/IQ3_S KLD and MI210/Zen 5 throughput."
      ]
    },
    {
      "id": "intake-3630",
      "integration_disposition": "declined",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K1 declines refusal-ablated alesha-pro uncensored pack from quality A/Bs per operator steering and 2612.06673v1 evidence; superseded by intake-3629."
      ]
    },
    {
      "id": "intake-3631",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 evaluates SKS backup preservation offline on retained AutoKernel histories."
      ]
    },
    {
      "id": "intake-3632",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-INTRAKERNEL-WAVE64-PROBE-1 adapts bounded intra-kernel wave timing to gfx90a s_memrealtime."
      ]
    },
    {
      "id": "intake-3633",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 adopts stage-gating/settings provenance; K4 records AMD ROCm context."
      ]
    },
    {
      "id": "intake-3634",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/harness-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P4 / HARNESS-PHASE-SAMPLER-SEAM-1 + HARNESS-QWEN4-PHASE-SAMPLER-ARM-1 extend HARNESS-QWEN4-SAMPLER-AB-1; thermal kick monitored under M5."
      ]
    },
    {
      "id": "intake-3635",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors Apprentice-19B-A3B pending averaged pass@1 parent comparison or published mask recipe (D05 overturned 2.50 bpw to 4.73 bpw)."
      ]
    },
    {
      "id": "intake-3636",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors Deus Experiments extraction/neuron-switch method pending reproducible pass@1 receipts without retention drop."
      ]
    },
    {
      "id": "intake-3637",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M1 monitors Chantless main@510b62e (not feat/qwen4-35b) pending published Robinhood mask recipe; 59b71652 patch not ported."
      ]
    },
    {
      "id": "intake-3638",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 holds NoteBank model-side prototype pending NanboLi/NoteBank code release; pure-harness BM25 replay runs under P7."
      ]
    },
    {
      "id": "intake-3639",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 companion project page to intake-3638; no separate task."
      ]
    },
    {
      "id": "intake-3640",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 watches NanboLi/NoteBank (README-only @ c402f96) for code release."
      ]
    },
    {
      "id": "intake-3641",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Inline operator distillation (stage1-unverified; no external URL) motivates P8 read-only instruction inventory and judge-elision audit without citing unverified metrics."
      ]
    },
    {
      "id": "intake-3642",
      "integration_disposition": "awaiting_dive",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "Inline @ahatamiz1 commentary (stage1-unverified); numerical errata cross-checked against intake-3638 in D06; model-side NoteBank held on M2."
      ]
    },
    {
      "id": "intake-3643",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kv-cache-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1 audits resting INT8 GDN checkpoints while K5 retains FP32 running state."
      ]
    },
    {
      "id": "intake-3644",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/speculative-decoding.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1 tests floor-guarded CoRe-Draft offline on retained MI210/Zen 5 traces."
      ]
    },
    {
      "id": "intake-3645",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors DWC until an active local weight-distillation consumer opens (D09+W2E confirmed zero active consumers)."
      ]
    },
    {
      "id": "intake-3646",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1 adds <=Q3 behavioral-drift controls and K1 policy basis excluding refusal-ablated packs."
      ]
    },
    {
      "id": "intake-3647",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 + P5 context: LeapQuant chunked rounding reconciles StateTier per-token loss; running GDN state stays FP32."
      ]
    },
    {
      "id": "intake-3648",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors STOPD alongside DWC/DWE/KAT pending an active local weight-distillation consumer."
      ]
    },
    {
      "id": "intake-3649",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/eval-tower-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1 incorporates 4-bit build-to-build behavioral variance into low-bit eval controls."
      ]
    },
    {
      "id": "intake-3650",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors HiState hierarchical state placement until hybrid serving reaches batch >= 32 or state memory binds."
      ]
    },
    {
      "id": "intake-3651",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors dwe-lab/DWC repo pending an active local weight-distillation consumer and ROCm port need."
      ]
    },
    {
      "id": "intake-3652",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 diffs PR #33953 BF16 uint4 mmvf against local v12 kernels before porting."
      ]
    },
    {
      "id": "intake-3653",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/quantization-and-low-bit.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P2 / QWEN4-CTRL-TENSOR-Q8-FLOOR-1 ports PR #33685 hc_* Q8_0 floor and control-tensor BF16 policy."
      ]
    },
    {
      "id": "intake-3654",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 runs frozen -ub sensitivity + A/A repeat determinism matrix on MI210 and Zen 5."
      ]
    },
    {
      "id": "intake-3655",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 diffs PR #33868 GDN conv/prologue fusion against local v12 HIP/AVX-512 kernels."
      ]
    },
    {
      "id": "intake-3656",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-HC-POST-3OP-FUSION-1 reuses PR #33710's 4 gate_prescaled=0 test-backend-ops cases for CUDA/HIP."
      ]
    },
    {
      "id": "intake-3657",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 confirms local v11 already includes superior HIP sign path and MoE grid staging vs p100-patches; dense IQ3_XXS MMVQ gap checked in P2."
      ]
    },
    {
      "id": "intake-3658",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 draws core/extra backup tagging pattern from SKS repo."
      ]
    },
    {
      "id": "intake-3659",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 adopts stage-gating/provenance while explicitly rejecting Repo2Reproduce's permissive Bash hook."
      ]
    },
    {
      "id": "intake-3660",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-INTRAKERNEL-WAVE64-PROBE-1 adapts IKP clock recorder while fixing its 1D-warp collision on 2D llama.cpp blocks."
      ]
    },
    {
      "id": "intake-3661",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-loop.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1 evaluates coarse-to-fine promotion offline on retained AutoKernel journals."
      ]
    },
    {
      "id": "intake-3662",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M6 monitors SpecGen speculative-fork search pending streamed prefix cancellation and spare validation capacity (early cutoff hurt speedup)."
      ]
    },
    {
      "id": "intake-3663",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 adds emitted-artifact dispatch and precision witnesses from KernelOPT audit."
      ]
    },
    {
      "id": "intake-3664",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M2 monitors MARCH (requires training from scratch, 793M max, no code; unusable on frozen Qwen4/Qwen3.8)."
      ]
    },
    {
      "id": "intake-3665",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1 tests evidence-before-question replay with pure-harness BM25 selection instead of eager attention weights."
      ]
    },
    {
      "id": "intake-3666",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors STEPQuant delta-rule state quant pending batch >= 32; P5 adopts per-head half-life drift reporting and K5 retains FP32 running state."
      ]
    },
    {
      "id": "intake-3667",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors DAMP decay-aware state quant pending batch >= 32; W3A showed DAMP's collapsed INT8 baseline scaled the wrong axis."
      ]
    },
    {
      "id": "intake-3668",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Distillation with Errors (unbiased sparse backward-gradient KL) pending an active weight-distillation consumer."
      ]
    },
    {
      "id": "intake-3669",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M3 monitors Escaping the KL Agreement Trap pending an active OPD consumer; retains trajectory/outcome logging rule."
      ]
    },
    {
      "id": "intake-3670",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/cpu-decode-roofline-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P5 / CPU-GDN-STATE-ROLLBACK-PROFILE-1 measures Zen 5 GDN state-write/rollback share before deciding on DeltaLog-style deferred factor logs."
      ]
    },
    {
      "id": "intake-3671",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors SparseGDN (lossy, prefill GDN core only, n_ubatch-sensitive) until chunked GDN scan dominates long prefill."
      ]
    },
    {
      "id": "intake-3672",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K5 codifies 2611.01864v1 finding: RTN INT8 drops Qwen3.5-9B AIME 82.3->54.0 and even value-axis SR loses 1.0-2.8 pts; keep running GDN state FP32."
      ]
    },
    {
      "id": "intake-3673",
      "integration_disposition": "monitor",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "M4 monitors Dreamer-Toby/STEPQuant code pending batch >= 32 or binding recurrent-state HBM."
      ]
    },
    {
      "id": "intake-3674",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 evaluates ROCmPort-AI advisory wave64/LDS hazard rules on a labeled corpus."
      ]
    },
    {
      "id": "intake-3675",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/autokernel-akx-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1 enforces emitted-source hash and ablation-control checks after W3B confirmed memory[-0:] and 30-vs-60-char bugs."
      ]
    },
    {
      "id": "intake-3676",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/long-context-program.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1 reuses ReContext's sentence-dedup/replay pattern with external BM25 (confirming repo selector needs output_attentions=True)."
      ]
    },
    {
      "id": "intake-3677",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 records PR #33595 covers Inkling-2 short conv only (not GDN); local H15 already rejects overlaps safely."
      ]
    },
    {
      "id": "intake-3678",
      "integration_disposition": "integrated",
      "handoffs_updated": [
        "handoffs/active/kernel-champion-and-promotion.md"
      ],
      "handoffs_created": [],
      "disposition_evidence": [
        "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1 adds A/A repeat runs per -ub arm to separate Issue #33941 run-to-run drift from #33751 split dependence."
      ]
    },
    {
      "id": "intake-3679",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 confirms PR #33791 yields zero benefit locally because Qwen4 PLE conv never calls im2col."
      ]
    },
    {
      "id": "intake-3680",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 confirms local qsa-sparse already handles F16 and Q8_0 K/V; #33682 multi-stream check folded into P1."
      ]
    },
    {
      "id": "intake-3681",
      "integration_disposition": "knowledge_only",
      "handoffs_updated": [],
      "handoffs_created": [],
      "disposition_evidence": [
        "K3 records PR #33412 Vulkan epilogue fusion can preempt 3-op HC-post and slows speculative decode; not needed for ROCm/CPU."
      ]
    }
  ],
  "opportunity_reviews": {
    "P1": {
      "project_objective": "Close missed Qwen4/HIP decode fusion and scan gaps on MI210 (gfx90a) and isolate Qwen4 -ub determinism before v12 promotion.",
      "implementation_ref": "llama.cpp @ local HEAD checked in D01/W4A (v11 32a68f07a); handoffs/active/kernel-champion-and-promotion.md (INF-65).",
      "gap": "D01 confirmed 3-op SIGMOID->SCALE->DSV4_HC_POST fusion (#33707), CDNA2 DPP warp_prefix_inclusive_sum (#32867), and Qwen4 -ub/A/A determinism receipts (#33751/#33941) are absent locally; BF16 uint4 mmvf (#33953) is only partially present.",
      "operational_change": "Port #33707+#33710 tests and #32867 DPP scan onto experimental HIP branch, measure on MI210, run -ub + A/A determinism matrix, and diff #33953/#33868.",
      "benefit_direction": "Lower MI210 decode dispatch count (-160 dispatches/tok candidate), faster wave64 CUMSUM + INF-88 confirmation receipt, and reproducible Qwen4 A/B baselines; greedy/KLD <= 0.005 must remain intact.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Implementation: experimental HIP worktree only. Isolated probe: MI210 S1 slot + Zen 5 S2 slot after preflight. Production activation: full 12/12 MI210 gpu-gate + KLD <= 0.005.",
      "closure_basis": "Immediate experimental ports and determinism probes retained under P1; production promotion remains separately gated."
    },
    "P2": {
      "project_objective": "Improve Qwen4 low-bit (Q2_K/IQ3_XXS) quality-per-byte and np=8 MI210 VRAM headroom without admitting refusal-ablated packs.",
      "implementation_ref": "llama.cpp:src/llama-quant.cpp (PR #33685 absent locally per D01); handoffs/active/quantization-and-low-bit.md (INF-80).",
      "gap": "Local quantizer lacks PR #33685 hc_* Q8_0 floor + ~7.9 MB control-tensor BF16 protection, and unedited ISTA GSQ-RCO IQ3_XXS has no MI210/Zen 5 KLD or np=1/4/8 speed receipt vs Q4_K_M.",
      "operational_change": "Port PR #33685 quantizer policy with override tests and run a bounded ISTA-only IQ3_XXS/IQ3_S KLD + MI210/Zen 5 throughput/VRAM screen.",
      "benefit_direction": "Sharply lower low-bit KLD (upstream Q2_K 0.945 -> 0.458) and ~14 GB GPU core footprint at np=8; Q4_K_M speed and KLD baseline must not regress.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Implementation: experimental quantizer branch. Isolated probe: ISTA files only (alesha uncensored pack excluded per policy) on MI210 S1 and Zen 5 S2. Production activation: passes KLD <= 0.005 or explicit low-bit tier sign-off.",
      "closure_basis": "Immediate quantizer port and ISTA-only screen retained under P2; custom dense IQ3_XXS kernel authoring deferred until screen confirms dense MMVQ bottleneck."
    },
    "P3": {
      "project_objective": "Strengthen AutoKernel/AKX intra-kernel diagnosis, wave64 static/dispatch verification, and search-loop slot efficiency on MI210 and Zen 5.",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md (INF-82), handoffs/active/autokernel-loop.md (INF-06), docs/guides/kernel-performance-runbook.md.",
      "gap": "rocprofv3 lacks intra-kernel wave timelines on gfx90a; AKX lacks a labeled-corpus evaluation of wave64/LDS static hazards and emitted-assembly dispatch witnesses; live search loop lacks an offline census of backup-rescue and coarse-to-fine promotion value.",
      "operational_change": "Build a 2D-safe gfx90a s_memrealtime stage-stamp header, score curated wave64/dispatch checks on >= 20 labeled fixtures, and replay retained AutoKernel journals offline.",
      "benefit_direction": "Faster Stage-3 stall diagnosis, fewer silent fallback/wave64 bugs reaching GPU runs, and quantified slot savings before altering live search; zero false-negative escapes on keep gate.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Implementation: non-inference header/tests and offline replay scripts on S3 cores. Isolated probe: hipcc compile check + labeled corpus + offline journal replay. Production activation: blocking gate or search-loop change requires separate approval after offline precision/recall and rescue thresholds pass.",
      "closure_basis": "Immediate non-inference diagnostic primitive, offline gate calibration, and offline journal census retained under P3; live loop changes remain gated."
    },
    "P4": {
      "project_objective": "Reduce Qwen4 reasoning loops/stalls without sacrificing answer accuracy by testing phase-aware temperature switching on our own harness.",
      "implementation_ref": "handoffs/active/harness-program.md:L358 (open HARNESS-QWEN4-SAMPLER-AB-1 tests flat temperatures only).",
      "gap": "llama-server/orchestrator slot lacks an opt-in reasoning-state phase temperature switch (T_think vs T_answer) with speculative-boundary handling, and HARNESS-QWEN4-SAMPLER-AB-1 has no phase-aware arm.",
      "operational_change": "Implement and unit-test the opt-in phase-sampler seam, then run a paired phase-aware arm (0.90/0.93 -> 0.60) alongside flat 0.6 and 1.0 controls inside HARNESS-QWEN4-SAMPLER-AB-1.",
      "benefit_direction": "Lower hang/loop rate and cleaner final answers while keeping default OFF until paired MI210/CPU receipts pass predeclared thresholds.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Implementation: opt-in seam with unit tests (byte-identical when off). Isolated probe: gated on HARNESS-PHASE-SAMPLER-SEAM-1 and QWEN4-35B-MI210-CPU-BRINGUP-AND-KLD-1. Production activation: default sampler flip only if hang <= 10% and resolved rate improves.",
      "closure_basis": "Immediate seam implementation and paired harness arm retained under P4; thermal kick / 0.94-0.97 sweep deferred to M5."
    },
    "P5": {
      "project_objective": "Validate resting GDN prefix checkpoint compression safely while protecting FP32 running state and sizing Zen 5 rollback overhead.",
      "implementation_ref": "handoffs/active/kv-cache-program.md (RTG-58), handoffs/active/cpu-decode-roofline-program.md, llama.cpp:src/llama-memory-recurrent.cpp.",
      "gap": "D07 found our prior INT8 state smoke used top-3-prob KLD, showed a 4x state-byte discrepancy, lacked an A/A arm, and would compress CPU speculative-rollback snapshots; Zen 5 GDN snapshot wall-time share is unmeasured.",
      "operational_change": "Re-audit resting INT8 GDN checkpoints with full-vocab KLD + 8k post-restore per-head drift (keeping running state FP32 and excluding rollback slots) and profile Zen 5 state/snapshot decode share.",
      "benefit_direction": "Accurate prefix-checkpoint KLD decision and measured go/no-go for DeltaLog-style rollback on Zen 5; zero risk to FP32 running state accuracy.",
      "owner": "handoffs/active/kv-cache-program.md",
      "execution_conditions": "Implementation: instrumentation/audit only. Isolated probe: MI210 S1 + Zen 5 48T S2 with preflight. Production activation: resting INT8 checkpoint enablement requires full-vocab KLD <= 0.005 and 8k post-restore parity.",
      "closure_basis": "Immediate checkpoint audit and Zen 5 rollback profile retained under P5; running-state compression closed under K5 and batch >= 32 state quant monitored under M4."
    },
    "P6": {
      "project_objective": "Improve batched speculative decoding throughput at np=4/8 and agentic edit workloads on MI210 and Zen 5.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (INF-50; SPEC-NP-ONOFF-CURVE-1 done).",
      "gap": "Fixed draft depth leaves per-request acceptance variance unexploited at np=4/8 (CoRe-Draft's affine solver needs a floor guard per D08), and no clean-room longest-suffix cursor arm has been benchmarked against prompt-lookup/MTP.",
      "operational_change": "Replay a floor-guarded fractional draft-length solver offline on retained MI210/CPU traces and run a clean-room portable SuffixDrafter-v5 cursor benchmark on agentic edits.",
      "benefit_direction": "Higher net tok/s on heterogeneous np=4/8 batches and agentic code edits with exact lossless verification; no live server hook until offline gain >= 5%.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Implementation: standalone offline solver + clean-room portable suffix matcher. Isolated probe: offline replay on frozen traces + MI210/Zen 5 agentic edit screen. Production activation: >= 5% net tok/s gain with lossless greedy parity.",
      "closure_basis": "Immediate offline solver screen and portable suffix benchmark retained under P6; Strata DFlash2 CUDA port deferred to M6."
    },
    "P7": {
      "project_objective": "Test whether pure-harness evidence replay improves long-context retrieval on Qwen3.8/Qwen4 without model surgery or waiting for NoteBank code.",
      "implementation_ref": "handoffs/active/long-context-program.md (INF-59).",
      "gap": "NoteBank code is unreleased (M2) and ReContext's attention selector requires eager attention weights (W3C), yet D06 found BM25 beats NoteBank's native router on RULER.",
      "operational_change": "Run a bounded pure-harness BM25 chunk-selection + evidence-before-question replay screen against full-context, matched-token, and thinking-on controls.",
      "benefit_direction": "Potential training-free long-context accuracy gain on GDN hybrids with zero kernel changes; stop cleanly if gain < 3 pp or latency overhead > 15%.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Implementation: pure-harness script only. Isolated probe: frozen held-out long-context tasks on MI210/CPU. Production activation: >= 3 pp gain at <= 15% latency overhead.",
      "closure_basis": "Immediate harness-only BM25 replay screen retained under P7; NoteBank model-side prototype remains strictly gated on code release under M2."
    },
    "P8": {
      "project_objective": "Eliminate silent judge-truncation artifacts and refusal-only blind spots in eval harnesses, and prepare a grounded static audit of agent instruction files.",
      "implementation_ref": "handoffs/active/eval-tower-program.md (EVL-14), handoffs/active/context-and-token-economy.md (RTG-08), handoffs/active/engineering-hygiene-backlog.md:L355 (open AGENTFILE-INJECT-DEPLOY).",
      "gap": "Head/tail 4,000-char elision can still silently drop middle assertions without marking judgments inconclusive; <=Q3 evals lack harmful-answer/over-refusal drift controls next to KLD; CLAUDE.md/skills lack a static bucket inventory paired with a pre-registered blind ablation spec.",
      "operational_change": "Add start/middle/end judge-elision boundary tests + <=Q3 behavioral-drift checklist, and produce a read-only static instruction inventory + blind ablation spec.",
      "benefit_direction": "Higher eval validity (no grader-cap false negatives or undetected <=Q3 behavioral drift) and evidence-based token economy without risking permanent guardrails.",
      "owner": "handoffs/active/eval-tower-program.md",
      "execution_conditions": "Implementation: unit tests, checklist docs, and read-only inventory/spec only (no edits to ratified CLAUDE.md/skills). Isolated probe: pytest on judge assembly. Production activation: any instruction pruning requires separate operator approval after blind ablation.",
      "closure_basis": "Immediate non-inference judge audit, behavioral checklist, and read-only instruction inventory retained under P8; live instruction pruning remains gated."
    },
    "M1": {
      "project_objective": "Avoid adopting unverified pruned MoE checkpoints until like-for-like pass@1 quality and reproducible masks exist.",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md (EVL-02); D05 GGUF header audit overturned 2.50 core bpw to 4.73 bpw.",
      "gap": "Apprentice-19B-A3B card reports pass@3 vs unstated parent metric, Robinhood recipe is unpublished, and Chantless feat/qwen4-35b lacks main's eval guards.",
      "operational_change": "Monitor only; do not queue Apprentice-19B-A3B or port patch 59b71652.",
      "benefit_direction": "Avoids wasted eval/port effort while preserving option to revisit if verified pass@1 or mask recipe ships.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Reopen only when publisher releases averaged pass@1 parent-matched evals or a reproducible mask recipe on main@510b62e+.",
      "closure_basis": "Considered immediate Apprentice KLD/eval run; declined now because pass@3/bpw/recipe gaps leave no credible baseline and 7/9 patch files do not apply locally."
    },
    "M2": {
      "project_objective": "Track NoteBank model-side episodic memory for GDN hybrids without premature implementation before public code release.",
      "implementation_ref": "handoffs/active/long-context-program.md (INF-59); NanboLi/NoteBank @ c402f96 is README-only.",
      "gap": "No NoteBank implementation exists publicly, hybrid gains are modest (+1.1/+3.2 pts), and MARCH requires training from scratch (793M max).",
      "operational_change": "Monitor NanboLi/NoteBank for code release; separate harness-only BM25 replay runs immediately under P7.",
      "benefit_direction": "Honors operator steering ('prototype only after code release') while capturing the immediate harness-only signal via P7.",
      "owner": "handoffs/active/long-context-program.md",
      "execution_conditions": "Reopen model-side prototype only after public code release (with note-write latency timed separately and BM25/thinking-on controls).",
      "closure_basis": "Considered immediate NoteBank C++/HIP prototype; closed to monitor per operator steering and absent upstream code, while pure-harness BM25 replay runs in P7."
    },
    "M3": {
      "project_objective": "Retain sparse on-policy distillation methods (DWC, STOPD, DWE, KAT) without launching premature training infrastructure.",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md (EVL-02); D09 + W2E confirmed zero active weight-distillation consumers across handoffs/active/.",
      "gap": "No active local weight-distillation lane exists; MI210 64GB fits only ~1.7B students under DWC's recipe and requires a ROCm port.",
      "operational_change": "Monitor only; retain DWC/DWE/STOPD/KAT methodological controls as durable trigger prose.",
      "benefit_direction": "Prevents building unused training plumbing while preserving exact comparison controls if a local student distillation lane opens.",
      "owner": "handoffs/active/model-evaluation-queue.md",
      "execution_conditions": "Reopen only when an active local weight-distillation consumer opens with a defined target student and MI210 memory budget.",
      "closure_basis": "Considered MI210 1.7B DWC feasibility smoke; closed to monitor because no active weight-distillation consumer exists in EPYC."
    },
    "M4": {
      "project_objective": "Track batch-scale recurrent-state quantization and sparse-GDN prefill methods until measured MI210/CPU bottlenecks justify them.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); D07 measured GDN running state < 2% of MI210 64GB HBM at np=8.",
      "gap": "StateTier's elastic pool, HiState's tiered placement, STEPQuant/DAMP state quant, and SparseGDN target batch >= 32 or multi-100k prefill bottlenecks not currently binding at np <= 8.",
      "operational_change": "Monitor only; resting checkpoint audit and Zen 5 rollback profile run immediately under P5.",
      "benefit_direction": "Focuses immediate work on actual local bottlenecks (P5) while keeping clear quantitative triggers for batch >= 32.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Reopen STEPQuant/DAMP/HiState if served batch reaches >= 32 or GDN state exceeds 10% of MI210 HBM; reopen SparseGDN if chunked GDN scan becomes a dominant share of long prefill.",
      "closure_basis": "Considered immediate STEPQuant/SparseGDN HIP ports; closed to monitor because running state is < 2% HBM at np=8 and SparseGDN is lossy + n_ubatch-sensitive."
    },
    "M5": {
      "project_objective": "Avoid tuning secondary anti-loop hacks (thermal kick, T_think 0.94-0.97) before verifying whether base phase sampling leaves loops.",
      "implementation_ref": "handoffs/active/harness-program.md (UFH-01); SmallTide D04 audit.",
      "gap": "SmallTide thermal kick is opt-in and 0.94-0.97 is unmeasured thread advice.",
      "operational_change": "Monitor only; primary 0.90/0.93 -> 0.60 phase-aware screen runs under P4.",
      "benefit_direction": "Prevents premature hyperparameter sprawl before P4 measures baseline loop rate.",
      "owner": "handoffs/active/harness-program.md",
      "execution_conditions": "Reopen only if P4 (HARNESS-QWEN4-PHASE-SAMPLER-ARM-1) reproduces a persistent loop rate > 2% with verified phase switching.",
      "closure_basis": "Considered adding thermal-kick arm to P4 immediately; closed to monitor until base phase arm establishes a residual loop signal."
    },
    "M6": {
      "project_objective": "Defer CUDA-specific Strata DFlash2 port and SpecGen speculative-fork search until prerequisite baselines and infrastructure exist.",
      "implementation_ref": "handoffs/active/speculative-decoding.md (INF-50), handoffs/active/autokernel-loop.md (INF-06).",
      "gap": "Built-in Qwen4 MTP baseline on MI210/CPU must first be compared before porting Strata's CUDA DFlash2 path; SpecGen's early-termination cutoff actually hurt speedup (3.18x vs 5.08x) and needs streamed prefix cancellation.",
      "operational_change": "Monitor only; portable SuffixDrafter v5 and CoRe-Draft offline screen run immediately under P6.",
      "benefit_direction": "Avoids premature CUDA-to-HIP DFlash2 porting and harmful early-termination heuristics.",
      "owner": "handoffs/active/speculative-decoding.md",
      "execution_conditions": "Reopen DFlash2 port after built-in Qwen4 MTP baseline shows a gap; reopen SpecGen only if streamed prefix cancellation and spare validation slots exist.",
      "closure_basis": "Considered immediate DFlash2 Strata port and SpecGen fork loop; closed to monitor due to unmet prerequisite baselines and SpecGen's own ablation."
    },
    "K1": {
      "project_objective": "Enforce clean model-evaluation provenance by excluding refusal-ablated packs from quality A/Bs.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80); D02 + D10 (2612.06673v1).",
      "gap": "alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF bundles a default-on refusal-ablation control vector and reports non-comparable 3-benchmark means.",
      "operational_change": "Knowledge closure / explicit decline for quality A/Bs; evaluate only unedited ISTA-DASLab files under P2.",
      "benefit_direction": "Prevents confounded quality/safety comparisons and honors operator policy.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Durable policy record; no implementation task.",
      "closure_basis": "Considered including alesha-pro pack in P2; explicitly declined per operator steering and 2612.06673v1 behavioral-drift evidence."
    },
    "K2": {
      "project_objective": "Close the TensorLean 66-vs-72 bug count discrepancy and correct intake-3518's TileOPs misattribution.",
      "implementation_ref": "research/intake_index.yaml (intake-3453, intake-3518); handoffs/active/autokernel-akx-program.md (INF-82; AKX-MUTATION-KILL-TABLE-1 already done).",
      "gap": "Operator brief requested reconciling 66 bugs in paper vs 72 in repo table; D03 verified exact 66+6 split and flagged TileOPs #1584/#1727 error in intake-3518.",
      "operational_change": "Knowledge closure only (no re-ingest beyond index reconciliation; TensorLean is NVIDIA PTX-only and cannot gate HIP directly).",
      "benefit_direction": "Accurate KB provenance without duplicating closed AKX gate work.",
      "owner": "handoffs/active/autokernel-akx-program.md",
      "execution_conditions": "Durable KB reconciliation note; no active checkbox.",
      "closure_basis": "Considered HIP PTX-style formal verifier port; closed as knowledge-only per operator steering ('no re-ingest needed beyond reconciling the bug count') and existing AKX mutation gate."
    },
    "K3": {
      "project_objective": "Close upstream llama.cpp PRs already covered locally or inapplicable to EPYC's HIP/CPU stack without losing concrete test cases.",
      "implementation_ref": "llama.cpp @ local v11 (32a68f07a); W2A + W4A code audits.",
      "gap": "PR #33791 (PLE conv im2col unused locally), PR #33682 (qsa-sparse F16/Q8_0 already supported locally; multi-stream test folded into P1), PR #33412 (Vulkan epilogue fusion hurts spec decode), and P100 MoE staging (already in v11) need no port.",
      "operational_change": "Knowledge closure only; relevant test cases (#33710, #33682 multi-stream) are preserved inside P1.",
      "benefit_direction": "Prevents redundant upstream porting work while preserving regression tests.",
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "execution_conditions": "Durable KB/handoff record; no active checkbox.",
      "closure_basis": "Considered porting each PR; closed after W2A/W4A local code audits confirmed equivalence or inapplicability."
    },
    "K4": {
      "project_objective": "Keep INF-88 upstream contribution inventory fresh with merged #33707/#32867, open #33953, and AMD Repo2Reproduce context.",
      "implementation_ref": "handoffs/active/amd-upstream-contribution.md (INF-88; AMD-UP-0/3 open).",
      "gap": "Recent Dec 6 upstream merges change overlap status for INF-88 candidate selection; Repo2Reproduce gives AMD ROCm collaboration context.",
      "operational_change": "Knowledge closure feeding existing AMD-UP-0/AMD-UP-3 plus MI210 confirmation receipt generated by P1 (HIP-DPP-PREFIX-SUM-GFX90A-1).",
      "benefit_direction": "Prevents duplicate upstream PR proposals without spawning redundant boxes in INF-88.",
      "owner": "handoffs/active/amd-upstream-contribution.md",
      "execution_conditions": "Durable context note; MI210 DPP confirmation number produced by P1.",
      "closure_basis": "Considered creating a separate INF-88 checkbox; closed as knowledge-only because AMD-UP-0 and P1 already cover the overlap refresh and MI210 receipt."
    },
    "K5": {
      "project_objective": "Codify the GDN running-state FP32 retention invariant so short-PPL passes never trigger long-reasoning regressions.",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md (INF-80), handoffs/active/kv-cache-program.md (RTG-58); D07 + W2D + W3A (2611.01864v1).",
      "gap": "Short-PPL passes hide severe long-reasoning degradation under RTN INT8 (Qwen3.5-9B AIME 82.3 -> 54.0) and BF16 running GDN state.",
      "operational_change": "Knowledge closure establishing FP32 running GDN state as an architectural invariant across MI210 and Zen 5; resting checkpoint audit runs separately under P5.",
      "benefit_direction": "Prevents silent reasoning regressions on Qwen4 and Qwen3.8 hybrids.",
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "execution_conditions": "Durable architectural rule; no active checkbox.",
      "closure_basis": "Considered testing BF16/RTN-INT8 running GDN state; closed as knowledge-only because three independent papers (StateTier, STEPQuant, 2611.01864v1) establish severe long-reasoning loss."
    }
  },
  "opportunity_scan": [
    {
      "scan_id": "S1",
      "source_ref": "intake-3628 + intake-3656 (d01)",
      "implementation_ref": "llama.cpp:ggml/src/ggml-cuda/fusion.cu (absent locally)",
      "mechanism": "3-op SIGMOID->SCALE->DSV4_HC_POST fusion + 4 gate_prescaled=0 tests",
      "consumer": "MI210 Qwen4-35B-A3B decode",
      "application": "Port 3-op HC-post fusion & verify Wave 33E/HIP-graph interaction",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-01"
      ],
      "basis": "Verified absent on local llama.cpp; directly cuts 160 launches/tok on Qwen4."
    },
    {
      "scan_id": "S2",
      "source_ref": "intake-2962 (d01 re-dive)",
      "implementation_ref": "llama.cpp:ggml/src/ggml-cuda/common.cuh (absent locally)",
      "mechanism": "GCN/CDNA DPP warp_prefix_inclusive_sum (row_shr + row_bcast:15/31)",
      "consumer": "MI210 CUMSUM + INF-88",
      "application": "Port DPP wave64 prefix scan and emit gfx90a confirmation table",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-02"
      ],
      "basis": "Merged upstream 2026-12-06; CDNA2 path absent locally."
    },
    {
      "scan_id": "S3",
      "source_ref": "intake-3652 + 3654 + 3655 + 3677 + 3678 (d01/w4a)",
      "implementation_ref": "llama.cpp:mmvf.cu + gated_delta_net.cu + qwen4.cpp",
      "mechanism": "Qwen4 -ub chunk split vs A/A drift, BF16 uint4 mmvf, GDN conv fusion",
      "consumer": "MI210 & Zen 5 Qwen4 decode/evals",
      "application": "Run -ub + A/A determinism matrix and diff #33953/#33868 against v12",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-03",
        "D7-05",
        "D7-06",
        "D7-07",
        "D7-78"
      ],
      "basis": "Required to prevent confounded Qwen4 A/B runs and avoid redundant kernel ports."
    },
    {
      "scan_id": "S4",
      "source_ref": "intake-3653 (d01)",
      "implementation_ref": "llama.cpp:src/llama-quant.cpp (absent locally)",
      "mechanism": "hc_* Q8_0 floor + ~7.9 MB control-tensor BF16 protection",
      "consumer": "Qwen4 GGUF quantization (INF-80)",
      "application": "Port PR #33685 policy with override tests and measure 20k KLD/tg128",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-04"
      ],
      "basis": "Halves Q2_K KLD (0.945 -> 0.458) at +1% size; absent locally."
    },
    {
      "scan_id": "S5",
      "source_ref": "intake-3629 + 3436 + 3657 (d02/w2a)",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md + mmvq.cu",
      "mechanism": "ISTA GSQ-RCO per-tensor IQ3_XXS GGUF + dense vs MoE MMVQ",
      "consumer": "MI210 np=1/4/8 & Zen 5 Qwen4 serving",
      "application": "Benchmark ISTA-only IQ3_XXS/IQ3_S KLD + VRAM/speed vs Q4_K_M",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-09",
        "D7-10",
        "D7-11",
        "D7-46"
      ],
      "basis": "v11 already covers P100 MoE staging; dense IQ3_XXS MMVQ gap unmeasured."
    },
    {
      "scan_id": "S6",
      "source_ref": "intake-3632 + 3660 (d03/w2a)",
      "implementation_ref": "docs/guides/kernel-performance-runbook.md Stage 3",
      "mechanism": "Low-overhead intra-kernel wave64 stage timing with 2D-safe wave IDs",
      "consumer": "AutoKernel / Runbook Stage 3 on MI210",
      "application": "Build gfx90a s_memrealtime zero-LDS stage-stamp header",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-15"
      ],
      "basis": "Fills rocprofv3 intra-kernel blind spot while fixing IKP 1D collision."
    },
    {
      "scan_id": "S7",
      "source_ref": "intake-3633 + 3659 + 3663 + 3674 + 3675 (d03/w2a/w2b/w3b)",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md",
      "mechanism": "Wave64 static hazard rules + emitted-artifact dispatch witness + stage gating",
      "consumer": "AKX keep gate pre-filter",
      "application": "Offline confusion-matrix evaluation on >= 20 labeled HIP/CPU fixtures",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-48",
        "D7-49",
        "D7-52",
        "D7-73",
        "D7-74"
      ],
      "basis": "Must calibrate false alarms and reject Repo2Reproduce permissive Bash hook first."
    },
    {
      "scan_id": "S8",
      "source_ref": "intake-3631 + 3658 + 3661 (d03/w2a/w2b)",
      "implementation_ref": "handoffs/active/autokernel-loop.md (AK-CHAIN-ABT-FUTILITY)",
      "mechanism": "SKS core/extra backup preservation + KernelBrain coarse-to-fine promotion",
      "consumer": "AutoKernel search loop",
      "application": "Offline journal replay census before altering live search",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-16",
        "D7-47",
        "D7-50"
      ],
      "basis": "SKS beats greedy by only 2.8%; offline census quantifies actual rescue rate first."
    },
    {
      "scan_id": "S9",
      "source_ref": "intake-3634 (d04)",
      "implementation_ref": "handoffs/active/harness-program.md:L358 (HARNESS-QWEN4-SAMPLER-AB-1)",
      "mechanism": "Reasoning-state phase-aware temperature switch (T_think vs T_answer)",
      "consumer": "Qwen4 slot on MI210 & Zen 5",
      "application": "Build phase-sampler seam + paired A/B arm; defer thermal kick to M5",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-19",
        "D7-20"
      ],
      "basis": "Extends open flat-temperature A/B; catches speculative boundary crossing."
    },
    {
      "scan_id": "S10",
      "source_ref": "intake-3643 + 3647 + 3650 + 3666 + 3667 + 3670 + 3671 + 3673 (d07/w2d/w3a/w3b)",
      "implementation_ref": "handoffs/active/kv-cache-program.md + cpu-decode-roofline-program.md",
      "mechanism": "Resting INT8 GDN checkpoint KLD audit + Zen 5 rollback wall-time profile",
      "consumer": "Qwen4/Qwen3.8 hybrid serving",
      "application": "Re-audit resting INT8 checkpoints (excluding rollback) + profile Zen 5 rollback share",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-28",
        "D7-29",
        "D7-30",
        "D7-32",
        "D7-33",
        "D7-60",
        "D7-62",
        "D7-66",
        "D7-67",
        "D7-68",
        "D7-71",
        "D7-72"
      ],
      "basis": "Fixes D07 top-3-prob/4x-byte/rollback hazards; batch >= 32 deferred to M4."
    },
    {
      "scan_id": "S11",
      "source_ref": "intake-3644 (d08)",
      "implementation_ref": "handoffs/active/speculative-decoding.md (INF-50)",
      "mechanism": "Floor-guarded fractional batch draft-length router",
      "consumer": "MTP/DFlash2 at np=4/8 on MI210 & Zen 5",
      "application": "Offline trace replay with floor guard before live server hook",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-34",
        "D7-35",
        "D7-36",
        "D7-37"
      ],
      "basis": "Fixes D08 latency-floor counterexample; reuses retained SPEC-NP-ONOFF-CURVE-1 traces."
    },
    {
      "scan_id": "S12",
      "source_ref": "intake-3436 (d02)",
      "implementation_ref": "llama.cpp:common/speculative.cpp",
      "mechanism": "Portable SuffixDrafter v5 longest-suffix cursor matching",
      "consumer": "Agentic code-edit serving on MI210 & Zen 5",
      "application": "Clean-room portable suffix cursor benchmark separated from DFlash2",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-12"
      ],
      "basis": "Standalone C++17 unit tests passed; zero CUDA dependency."
    },
    {
      "scan_id": "S13",
      "source_ref": "intake-3638..3640 + 3642 + 3664 + 3665 + 3676 (d06/w2c/w3c)",
      "implementation_ref": "handoffs/active/long-context-program.md (INF-59)",
      "mechanism": "Pure-harness BM25 chunk selection + evidence-before-question replay",
      "consumer": "Qwen3.8-27B / Qwen4 long-context harness",
      "application": "Screen pure-harness BM25 replay now; hold NoteBank model prototype on M2",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-24",
        "D7-25",
        "D7-26",
        "D7-27",
        "D7-54",
        "D7-55",
        "D7-56",
        "D7-57",
        "D7-58",
        "D7-75",
        "D7-76"
      ],
      "basis": "D06 showed BM25 beats NoteBank router; NoteBank code unreleased and ReContext needs eager attention."
    },
    {
      "scan_id": "S14",
      "source_ref": "intake-3646 + 3649 + 3641 (d10)",
      "implementation_ref": "handoffs/active/eval-tower-program.md + context-and-token-economy.md",
      "mechanism": "Judge-elision boundary tests + <=Q3 behavioral-drift controls + read-only instruction inventory",
      "consumer": "Eval tower & agent context economy",
      "application": "Audit judge caps, add <=Q3 drift checklist, inventory CLAUDE.md/skills read-only",
      "disposition": "actionable",
      "ledger_ids": [
        "D7-42",
        "D7-44",
        "D7-45"
      ],
      "basis": "Addresses 4k head/tail middle-elision risk and <=Q3 refusal-rate blind spot."
    },
    {
      "scan_id": "S15",
      "source_ref": "intake-3635..3637 + 3645 + 3648 + 3651 + 3668 + 3669 (d05/d09/w2e)",
      "implementation_ref": "handoffs/active/model-evaluation-queue.md (EVL-02)",
      "mechanism": "Apprentice/Chantless subnetwork extraction + sparse on-policy distillation (DWC/STOPD/DWE/KAT)",
      "consumer": "Model portfolio & post-training",
      "application": "Monitor only (M1 Apprentice/Chantless, M3 OPD cluster)",
      "disposition": "declined",
      "ledger_ids": [
        "D7-21",
        "D7-22",
        "D7-23",
        "D7-38",
        "D7-39",
        "D7-40",
        "D7-41",
        "D7-63",
        "D7-64",
        "D7-65"
      ],
      "basis": "Apprentice 2.50 bpw overturned to 4.73 bpw & pass@3 uncomparable; zero active weight-distillation consumer."
    },
    {
      "scan_id": "S16",
      "source_ref": "intake-3630 + 3646 (d02/d10)",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md",
      "mechanism": "Refusal-ablated uncensored GGUF pack exclusion policy",
      "consumer": "Model evaluation & KLD gates",
      "application": "Close as K1 declined for quality A/Bs",
      "disposition": "declined",
      "ledger_ids": [
        "D7-14",
        "D7-43"
      ],
      "basis": "Operator steering + 2612.06673v1 behavioral-drift evidence exclude refusal-ablated packs."
    },
    {
      "scan_id": "S17",
      "source_ref": "intake-3453 + 3518 (d03)",
      "implementation_ref": "handoffs/active/autokernel-akx-program.md",
      "mechanism": "TensorLean 66-vs-72 bug table reconciliation & PTX-only scope",
      "consumer": "AKX keep gate / KB integrity",
      "application": "Close as K2 knowledge-only reconciliation",
      "disposition": "context-only",
      "ledger_ids": [
        "D7-17",
        "D7-18"
      ],
      "basis": "Exact 66+6 library split confirmed; TileOPs note corrected; PTX-only cannot gate HIP."
    },
    {
      "scan_id": "S18",
      "source_ref": "intake-3436 + 3662 (d02/w2b)",
      "implementation_ref": "handoffs/active/speculative-decoding.md + autokernel-loop.md",
      "mechanism": "Strata CUDA DFlash2 port & SpecGen speculative-fork search",
      "consumer": "Speculative serving & AutoKernel",
      "application": "Monitor only (M6)",
      "disposition": "declined",
      "ledger_ids": [
        "D7-13",
        "D7-51",
        "D7-53"
      ],
      "basis": "Needs built-in MTP baseline first; SpecGen early cutoff hurt speedup (3.18x vs 5.08x)."
    },
    {
      "scan_id": "S19",
      "source_ref": "intake-3679..3681 + 3633 + 3659 (d01/w4a)",
      "implementation_ref": "handoffs/active/kernel-champion-and-promotion.md + amd-upstream-contribution.md",
      "mechanism": "Already-covered/inapplicable upstream PRs + INF-88 overlap refresh",
      "consumer": "Champion rebase & INF-88",
      "application": "Close as K3/K4 knowledge-only",
      "disposition": "context-only",
      "ledger_ids": [
        "D7-08",
        "D7-77",
        "D7-79",
        "D7-80",
        "D7-81"
      ],
      "basis": "Local v11 already covers #33682/#33791; #33412 Vulkan hurts spec decode; INF-88 fed by P1."
    },
    {
      "scan_id": "S20",
      "source_ref": "intake-3672 + 3643 + 3647 + 3666 + 3667 (d07/w2d/w3a)",
      "implementation_ref": "handoffs/active/quantization-and-low-bit.md + kv-cache-program.md",
      "mechanism": "GDN running-state FP32 retention invariant",
      "consumer": "MI210 & Zen 5 hybrid serving",
      "application": "Close as K5 knowledge-only invariant",
      "disposition": "context-only",
      "ledger_ids": [
        "D7-31",
        "D7-59",
        "D7-61",
        "D7-69",
        "D7-70"
      ],
      "basis": "RTN INT8 collapses Qwen3.5-9B AIME 82.3->54.0 and BF16 loses long reasoning."
    }
  ],
  "actionable_additions": [
    {
      "ledger_id": "D7-01",
      "source": "d01.json (D01-A1) — ['intake-3628', 'intake-3656']",
      "action": "Prepare experimental HIP three-node HC-post consumer fusion plus prescaled/unprescaled graph fixtures; require memory guards, numerical outputs and fusion hit/launch counters before bounded ABBA.",
      "terminal_mapping": "P1 / QWEN4-HC-POST-3OP-FUSION-1"
    },
    {
      "ledger_id": "D7-02",
      "source": "d01.json (D01-A2) — ['intake-2962']",
      "action": "Port float DPP scan to experimental common.cuh after confirming #32215 prerequisites; screen float wave64 boundary/long-row correctness and real Qwen chunking CUMSUM frequency; do not count uint32 MMID as a beneficiary.",
      "terminal_mapping": "P1 / HIP-DPP-PREFIX-SUM-GFX90A-1"
    },
    {
      "ledger_id": "D7-03",
      "source": "d01.json (D01-A3) — ['intake-3652']",
      "action": "Diff generic BF16 MMVF/ID/gate/bias coverage against local M=1 and pair kernels; add only missing aligned vector path and multi-token fusion with strongest local baseline; retain local threshold8 until measured shape sweep justifies changing it.",
      "terminal_mapping": "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1"
    },
    {
      "ledger_id": "D7-04",
      "source": "d01.json (D01-A4) — ['intake-3653']",
      "action": "Prepare Qwen4 quantizer policy and synthetic override/type-map checks, then bounded fixed-corpus KLD plus held-out reasoning and CPU/MI210 throughput comparison of stock, Q8 HC+protected control, and BF16 HC artifacts.",
      "terminal_mapping": "P2 / QWEN4-CTRL-TENSOR-Q8-FLOOR-1"
    },
    {
      "ledger_id": "D7-05",
      "source": "d01.json (D01-A5) — ['intake-3654']",
      "action": "Freeze token stream/checkpoint/-ub matrix and record full per-layer conv/GDN arrays, logits and dispatch, including A/A controls, across CPU and HIP before and after each fusion; locate earliest differing element and predeclare tolerance/greedy divergence stop rule.",
      "terminal_mapping": "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1"
    },
    {
      "ledger_id": "D7-06",
      "source": "d01.json (D01-A6) — ['intake-3655']",
      "action": "Compare current GDN sublayer/cache fusion to channel-major conv fusion; port conv with safe alias/lifetime tests at tokens1,32,33, then implement a distinct wave64 prologue mapping with replay/sequence boundary tests and resource audit.",
      "terminal_mapping": "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1"
    },
    {
      "ledger_id": "D7-07",
      "source": "d01.json (D01-A7) — ['intake-3628', 'intake-3653', 'intake-3655']",
      "action": "Inspect existing CPU HC/GDN SIMD fusion overlap, then prepare AVX-512 gate/conv producer-consumer fusion deltas with fixed NPS4 placement comparisons; no extrapolated GPU percentages.",
      "terminal_mapping": "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1"
    },
    {
      "ledger_id": "D7-08",
      "source": "d01.json (D01-A8) — ['intake-3652', 'intake-2962', 'intake-3628']",
      "action": "Update AMD-UP contribution overlap analysis with merged upstream fixes and open BF16 MMVF PR before selecting local M=1 wave64 GEMV; distinguish shared vectorization principle from multi-token/gated scope.",
      "terminal_mapping": "K4 (knowledge-only: upstream contribution overlap refresh)"
    },
    {
      "ledger_id": "D7-09",
      "source": "d02.json (D02-A1)",
      "action": "Pinned ISTA mixed-type manifest plus matched Qwen4 quality/throughput control",
      "terminal_mapping": "P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1"
    },
    {
      "ledger_id": "D7-10",
      "source": "d02.json (D02-A2)",
      "action": "Separate kernel and end-to-end crossover for IQ3_XXS vs Q4_K_M at np=1/4/8 on MI210 and Zen 5",
      "terminal_mapping": "P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1"
    },
    {
      "ledger_id": "D7-11",
      "source": "d02.json (D02-A3)",
      "action": "gfx90a-specific codebook and interleaved activation prototype",
      "terminal_mapping": "P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1"
    },
    {
      "ledger_id": "D7-12",
      "source": "d02.json (D02-A4)",
      "action": "Portable suffix/cursor draft arm separated from learned DFlash2",
      "terminal_mapping": "P6 / SPEC-SUFFIX-V5-PORTABLE-ARM-1"
    },
    {
      "ledger_id": "D7-13",
      "source": "d02.json (D02-A5)",
      "action": "DFlash2 HIP/CPU port after measured built-in MTP baseline",
      "terminal_mapping": "M6 (monitor: Strata DFlash2 HIP/CPU port after MTP baseline)"
    },
    {
      "ledger_id": "D7-14",
      "source": "d02.json (D02-A6)",
      "action": "Preserve control-vector provenance and operator exclusion",
      "terminal_mapping": "K1 (declined for quality A/Bs: exclude refusal-ablated uncensored pack)"
    },
    {
      "ledger_id": "D7-15",
      "source": "d03.json (D03-A1)",
      "action": "{'id': 'D03-A1', 'owner': 'handoffs/active/autokernel-akx-program.md (kernel-performance-runbook Stage 3)', 'tag': 'inference', 'title': 'MI210 intra-kernel timeline: try rocprofv3 thread trace on one MMQ or FA kernel first; prototype s_memtime stage stamps only if it is unusable', 'done_when': 'Receipt states whether thread trace yields a per-wave stage ...",
      "terminal_mapping": "P3 / AKX-INTRAKERNEL-WAVE64-PROBE-1"
    },
    {
      "ledger_id": "D7-16",
      "source": "d03.json (D03-A2)",
      "action": "{'id': 'D03-A2', 'owner': 'handoffs/active/autokernel-loop.md', 'tag': 'non-inference', 'title': 'Offline census of rejected or failed multi-edit AK proposals: how many have a separable core, and what the extra measurement slots would cost', 'done_when': 'Counts filed with journal digest; backup retention is trialled only if separable cores are common eno...",
      "terminal_mapping": "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1"
    },
    {
      "ledger_id": "D7-17",
      "source": "d03.json (D03-A3)",
      "action": "{'id': 'D03-A3', 'owner': 'research/intake_index.yaml (integrator)', 'tag': 'non-inference', 'title': 'Mark intake-3453 claim 2 confirmed; correct the intake-3518 note calling TileOPs #1584/#1727 an LDS missing-barrier class', 'done_when': 'Index updated: #1584 is a wrong-stride shared-memory write-write race; #1727 is a global-memory race from a missing ...",
      "terminal_mapping": "K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected)"
    },
    {
      "ledger_id": "D7-18",
      "source": "d03.json (D03-A4)",
      "action": "{'id': 'D03-A4', 'owner': 'AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (existing box, S2)', 'tag': 'non-inference', 'title': 'State in the gate report that a repeat-determinism PASS is not race-freedom', 'done_when': 'Report text carries the limitation; no new box.'}",
      "terminal_mapping": "K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected)"
    },
    {
      "ledger_id": "D7-19",
      "source": "d04.json (D04-A1)",
      "action": "Extend existing paired A/B with phase-aware 0.9/0.6 and flat 0.6 control at matched top_p 0.95, top_k 20, min_p 0, plus existing official 1.0; implement and validate per-token phase switching in llama-server before claiming the arm exists. Screen separately on MI210 and EPYC CPU, then held-out tasks; freeze model/build/prompts/seeds and capture raw output...",
      "terminal_mapping": "P4 / HARNESS-PHASE-SAMPLER-SEAM-1 HARNESS-QWEN4-PHASE-SAMPLER-ARM-1"
    },
    {
      "ledger_id": "D7-20",
      "source": "d04.json (D04-A2)",
      "action": "Thermal kick and 0.94–0.97 sweep only after a reproduced loop signal and phase-switch control; no assumed benefit or production default.",
      "terminal_mapping": "M5 (monitor: thermal kick and 0.94-0.97 sweep only after reproduced loop signal)"
    },
    {
      "ledger_id": "D7-21",
      "source": "d05.json (D05-A1)",
      "action": "Do not queue Apprentice-19B-A3B yet. Reopen on a published mask/recipe or a like-for-like parent eval, or if the operator wants a non-key-role Qwen4 worker. Then: one-token load on the champion build (CPU and HIP, no Chantless patch), paired tasks vs Qwen4 Q8_0 and a byte-matched uniform quant, MI210 np=8 residency and CPU 4x24T speed.",
      "terminal_mapping": "M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe)"
    },
    {
      "ledger_id": "D7-22",
      "source": "d05.json (D05-A2)",
      "action": "Do not port the 59b71652 patch to the EPYC fork. If a per-layer expert-width qwen4exp GGUF ever appears, add the array KV read and use existing n_ff_exp_il.",
      "terminal_mapping": "M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe)"
    },
    {
      "ledger_id": "D7-23",
      "source": "d05.json (D05-A3)",
      "action": "If Chantless is tried, pin main@510b62e, not feat/qwen4-35b. Its flipped/shuffled-label control arms are a reusable design for feedback-adaptation gates.",
      "terminal_mapping": "M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe)"
    },
    {
      "ledger_id": "D7-24",
      "source": "d06.json (D06-A1)",
      "action": "Watch NanboLi/NoteBank for code or a peer-review decision; no prototype before release (operator steering).",
      "terminal_mapping": "M2 (monitor: NoteBank model-side prototype gated on code release)"
    },
    {
      "ledger_id": "D7-25",
      "source": "d06.json (D06-A2)",
      "action": "Record as published evidence on GDN retention past training length: pure 1.3B GDN falls to 1.7% RULER at 1M; this does not transfer directly to hybrids with full attention KV.",
      "terminal_mapping": "M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately)"
    },
    {
      "ledger_id": "D7-26",
      "source": "d06.json (D06-A3)",
      "action": "Prototype gates: paired plain vs NoteBank vs BM25 on the same archive on Qwen3.8/Qwen4 at matched context; time write, state snapshot/restore and replay separately on MI210 and EPYC CPU; keep K/Q scoring in-graph; test an evicted/windowed-attention arm.",
      "terminal_mapping": "M2 (monitor: NoteBank model-side prototype gated on code release)"
    },
    {
      "ledger_id": "D7-27",
      "source": "d06.json (D06-A4)",
      "action": "Apply d06 entry notes: oracle 75.7, single-needle and Mamba-2 multi-fact errors, 16M image-only, shallow-clone commit count.",
      "terminal_mapping": "M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately)"
    },
    {
      "ledger_id": "D7-28",
      "source": "d07.json (D07-A1)",
      "action": "Re-adjudicate the DASC INT8 result before any WEAVE work: full-vocabulary teacher-forced KLD, FP32-restore A/A arm, state-level check that each row error is at most row_max/254, zero-state positive control. Pass: INT8 <= max(1.5x A/A, 0.005). Stop and debug if BF16 error exceeds INT8. CPU first.",
      "terminal_mapping": "P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1"
    },
    {
      "ledger_id": "D7-29",
      "source": "d07.json (D07-A2)",
      "action": "Exclude speculative rollback checkpoints from `LLAMA_RS_CKPT_COMP` and add a test.",
      "terminal_mapping": "P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1"
    },
    {
      "ledger_id": "D7-30",
      "source": "d07.json (D07-A3)",
      "action": "The WEAVE trigger rests on a top-3 KLD; hold it until A1.",
      "terminal_mapping": "P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1"
    },
    {
      "ledger_id": "D7-31",
      "source": "d07.json (D07-A4)",
      "action": "Do not enable BF16 GDN running state without a long-generation accuracy gate; the PPL pass is insufficient.",
      "terminal_mapping": "K5 (knowledge-only: keep running GDN state FP32 on MI210 and Zen 5)"
    },
    {
      "ledger_id": "D7-32",
      "source": "d07.json (D07-A5)",
      "action": "Offline trace replay of HiState's interval and eviction rules against current checkpoint policy. No kernel work.",
      "terminal_mapping": "M4 (monitor: batch >= 32 state-pool and HiState placement)"
    },
    {
      "ledger_id": "D7-33",
      "source": "d07.json (D07-A6)",
      "action": "LeapQuant code release; revisit if GDN serving reaches large batches.",
      "terminal_mapping": "M4 (monitor: batch >= 32 state-pool and HiState placement)"
    },
    {
      "ledger_id": "D7-34",
      "source": "d08.json (D08-A1)",
      "action": "Extend the existing SpecFit controller simulation with calibrated batch cost plus survival reward, x=0, full step cost, and an additive-positivity guard; compare Dinkelbach against exhaustive search on small ragged batches including floor-binding cases. Prepare in experimental code only; reuse the existing controller contract rather than invent a new sche...",
      "terminal_mapping": "P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D7-35",
      "source": "d08.json (D08-A2)",
      "action": "On MI210 gfx90a scratch experimental server, compare joint router at np=4/8 against no draft, tuned fixed depth and existing p_min/SpecFit control, separately for 27B+DFlash2 and A3B+MTP at short and 32k context. Use DF2 depths 0/1/3/5/7 and legal MTP depths 0/1/2/4, after capability checks; never assume Draft-16 exists locally. Include homogeneous and mi...",
      "terminal_mapping": "P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D7-36",
      "source": "d08.json (D08-A3)",
      "action": "Fit a separate post-reset Zen 5 EPYC latency/reward model with full draft/verify cost, fixed threads and NUMA placement, np=4/8, matched mixed contexts; compare x=0 and tuned MTP D=4,p_min=.50 against router and p_min .0/.50/.75 depth controls. Treat CPU DFlash2 as a separate optional model arm, never reuse MTP coefficients.",
      "terminal_mapping": "P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1"
    },
    {
      "ledger_id": "D7-37",
      "source": "d08.json (D08-A4)",
      "action": "Continuous batching, SLO/fairness objective and online estimator refresh are follow-ons triggered by a successful net-throughput A2/A3 screen plus observed arrival/churn or calibration drift on a frozen later window.",
      "terminal_mapping": "M6 (monitor: live server draft-length router gated on >= 5% offline replay gain)"
    },
    {
      "ledger_id": "D7-38",
      "source": "d09.json (D09-A1)",
      "action": "Amend 3645/3648: STOPD contradiction is confounded; narrow 3648 gradient claim to the unnormalized sum.",
      "terminal_mapping": "M3 (monitor: on-policy distillation cluster gated on active local student consumer)"
    },
    {
      "ledger_id": "D7-39",
      "source": "d09.json (D09-A2)",
      "action": "If a distillation consumer appears, compare dense reverse, sampled-token reverse and K-way forward KL on full rollouts, >=3 seeds.",
      "terminal_mapping": "M3 (monitor: on-policy distillation cluster gated on active local student consumer)"
    },
    {
      "ledger_id": "D7-40",
      "source": "d09.json (D09-A3)",
      "action": "Prefer STOPD-style truncation over the full DWC stack for a first local trainer.",
      "terminal_mapping": "M3 (monitor: on-policy distillation cluster gated on active local student consumer)"
    },
    {
      "ledger_id": "D7-41",
      "source": "d09.json (D09-A4)",
      "action": "ROCm gfx90a spike for dwe-lab/DWC only if D09-A2 favors K-way.",
      "terminal_mapping": "M3 (monitor: on-policy distillation cluster gated on active local student consumer)"
    },
    {
      "ledger_id": "D7-42",
      "source": "d10.json (D10-A1)",
      "action": "Pair each eligible original and exact quant build on frozen harmful and benign prompts; record per-item outputs, refusal, harmfulness, capability, judge uncertainty and failures, matched same-build A/A and Q8 null, paired intervals and held-out replication; predeclare smallest effect, sample size and stop rule. KLD remains a separate quality gate.",
      "terminal_mapping": "P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1"
    },
    {
      "ledger_id": "D7-43",
      "source": "d10.json (D10-A2)",
      "action": "Retain operator exclusion of refusal-ablated uncensored packs from quality A/B; record model hashes, edits and provenance; compare the eligible unedited ISTA files.",
      "terminal_mapping": "K1 (declined for quality A/Bs: preserve exclusion of refusal-ablated uncensored pack)"
    },
    {
      "ledger_id": "D7-44",
      "source": "d10.json (D10-A3)",
      "action": "Audit actual judge prompt assembly and cap sites with late-position passing/failing assertions; require completeness or explicit inconclusive and retained truncation metadata before judge-based decisions.",
      "terminal_mapping": "P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1"
    },
    {
      "ledger_id": "D7-45",
      "source": "d10.json (D10-A4)",
      "action": "After verifying governance and ratification, inventory instruction loading and mechanically enforceable duplication; preregister isolated paired ablation with transcript-open evidence, blind complete-artifact judging, automated hidden probes and cost including cache; retain safety guardrails.",
      "terminal_mapping": "P8 / CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1"
    },
    {
      "ledger_id": "D7-46",
      "source": "w2a.json (W2A-A1)",
      "action": "Decide whether dense mul_mat_vec_q needs LDS grid staging for IQ3_XXS/IQ2* on gfx90a",
      "terminal_mapping": "P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1"
    },
    {
      "ledger_id": "D7-47",
      "source": "w2a.json (W2A-A2)",
      "action": "Composite kernel proposals carry a mechanically derived core-only backup",
      "terminal_mapping": "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1"
    },
    {
      "ledger_id": "D7-48",
      "source": "w2a.json (W2A-A3)",
      "action": "Declared run settings are checked against the rendered launch command",
      "terminal_mapping": "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1"
    },
    {
      "ledger_id": "D7-49",
      "source": "w2a.json (W2A-A4)",
      "action": "Opt-in gfx90a region-trace header for one stalled kernel",
      "terminal_mapping": "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1"
    },
    {
      "ledger_id": "D7-50",
      "source": "w2b.json (W2B-1) — ['intake-3661', 'intake-3631']",
      "action": "Offline replay a 4/16/60 promotion ladder against existing futility gates (and provisional SKS scoring) on retained candidates with per-sample timings; report false prunes and cost.",
      "terminal_mapping": "P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1"
    },
    {
      "ledger_id": "D7-51",
      "source": "w2b.json (W2B-2) — ['intake-3662']",
      "action": "Before any speculative-fork trial, check prefix streaming, cancellation and spare validation capacity; evaluate no-termination and historical-best, not only the mean cutoff. No autonomous search restart.",
      "terminal_mapping": "M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction)"
    },
    {
      "ledger_id": "D7-52",
      "source": "w2b.json (W2B-3) — ['intake-3663']",
      "action": "Audit retained actual dispatch and assembled-workload receipts for candidate attribution and matched-precision end-to-end effects on both devices.",
      "terminal_mapping": "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1"
    },
    {
      "ledger_id": "D7-53",
      "source": "w2b.json (W2B-4) — ['intake-3661', 'intake-3662', 'intake-3663']",
      "action": "Full reproductions only after a bounded replay shows material decision value and an authorized compute window exists.",
      "terminal_mapping": "M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction)"
    },
    {
      "ledger_id": "D7-54",
      "source": "w2c.json (W2C-A1)",
      "action": "Operator decision: text-only replay screen on Qwen3.8-27B (then Qwen4): prompt [context; BM25 spans; question] vs plain vs random spans vs repeated question, paired items at a length where plain leaves headroom. No kernel change. Stop at half the items if BM25 does not beat both controls. Separate from the NoteBank prototype hold (D06-A1).",
      "terminal_mapping": "P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1"
    },
    {
      "ledger_id": "D7-55",
      "source": "w2c.json (W2C-A2)",
      "action": "Only if replay helps: add an attention-signal selector arm (ReContext-style, global layers only). Needs score export in our fork; compare against BM25 on accuracy and added time on MI210 and EPYC CPU.",
      "terminal_mapping": "P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1"
    },
    {
      "ledger_id": "D7-56",
      "source": "w2c.json (W2C-A3)",
      "action": "Note that ReContext is not harness-only (needs attention weights) and does not reduce context tokens.",
      "terminal_mapping": "M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons)"
    },
    {
      "ledger_id": "D7-57",
      "source": "w2c.json (W2C-A4)",
      "action": "Add BM25 and thinking-on controls to the D06-A3 NoteBank prototype gates.",
      "terminal_mapping": "M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons)"
    },
    {
      "ledger_id": "D7-58",
      "source": "w2c.json (W2C-A5)",
      "action": "MARCH: reopen only on released weights/code or a frozen-backbone anchor variant.",
      "terminal_mapping": "M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons)"
    },
    {
      "ledger_id": "D7-59",
      "source": "w2d.json (W2D-A1)",
      "action": "Keep the GDN running state FP32 on MI210 and Zen 5. If 16-bit is trialled, use FP16 rather than BF16 and gate on long-generation accuracy (extends D07-A4).",
      "terminal_mapping": "K5 (knowledge-only: keep running GDN state FP32; never use BF16 on short PPL)"
    },
    {
      "ledger_id": "D7-60",
      "source": "w2d.json (W2D-A2)",
      "action": "Amend D07-A1: report restore error by head gate half-life; teacher-force a long decode after restore (8K tokens, a proposed value); if value-axis INT8 fails the gate, add key-row and dual-axis arms before WEAVE.",
      "terminal_mapping": "P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1"
    },
    {
      "ledger_id": "D7-61",
      "source": "w2d.json (W2D-A3)",
      "action": "Narrow D07 section 1: uniform per-token rounding is shown harmful; structured per-token formats are claimed near-FP32 by their authors and disputed by StateTier on Qwen3.5-9B.",
      "terminal_mapping": "K5 (knowledge-only: uniform per-token rounding harmful; structured formats unresolved)"
    },
    {
      "ledger_id": "D7-62",
      "source": "w2d.json (W2D-A4)",
      "action": "STEPQuant code: revisit only if GDN serving reaches batch >= 32 or state memory becomes binding.",
      "terminal_mapping": "M4 (monitor: STEPQuant code gated on batch >= 32 or binding state memory)"
    },
    {
      "ledger_id": "D7-63",
      "source": "w2e.json (W2E-A1)",
      "action": "When an active weight-distillation consumer exists, compare dense full-vocabulary forward KL, DWE with matched full forward KL, and DWC restricted forward KL at matched rollouts and seeds; test gradient expectation and variance first and measure complete wall time and memory.",
      "terminal_mapping": "M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer)"
    },
    {
      "ledger_id": "D7-64",
      "source": "w2e.json (W2E-A2)",
      "action": "For a future OPD consumer, test KAT against full, length-matched random/fixed and DWC/STOPD stopping with matched objective; audit early stops, correctness and per-item outcomes, include online teacher scoring cost.",
      "terminal_mapping": "M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer)"
    },
    {
      "ledger_id": "D7-65",
      "source": "w2e.json (W2E-A3)",
      "action": "Do not infer correctness or DWC failure from low KL alone; preserve trajectory and task-outcome evidence.",
      "terminal_mapping": "M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer)"
    },
    {
      "ledger_id": "D7-66",
      "source": "w3a.json (W3A-A1)",
      "action": "Zen 5: from a per-op profile of one served hybrid (Qwen3.8-Flash-Next, MTP on and off, shape stated) report GDN state write-back plus snapshot time as a share of the decode step. Stop if under 3% (proposed value). Otherwise prototype a factor-log K=1/verify path (read-only base, append (k, delta), rollback by truncation), gated on KLD vs the A/A floor.",
      "terminal_mapping": "P5 / CPU-GDN-STATE-ROLLBACK-PROFILE-1"
    },
    {
      "ledger_id": "D7-67",
      "source": "w3a.json (W3A-A2)",
      "action": "DeltaLog-style factor logs are a candidate for tree verify, where LLAMA_RS_REPLAY is refused and snapshot slots are required: keep per-node (k, delta, cumulative decay) and commit the accepted path. Not evaluated by the paper; only with an active tree lane.",
      "terminal_mapping": "M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead)"
    },
    {
      "ledger_id": "D7-68",
      "source": "w3a.json (W3A-A3)",
      "action": "Factor logs do not replace prefix checkpoints: one GDN entry (772-1028 B per head) reaches the 64 KiB FP32 head state after about 64-85 tokens, and the dense base must still be saved.",
      "terminal_mapping": "M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead)"
    },
    {
      "ledger_id": "D7-69",
      "source": "w3a.json (W3A-A4)",
      "action": "Extends D07-A2: 2611.01864 shows round-to-nearest INT8 on a repeatedly requantized state drops Qwen-3.5 9B AIME 82.3->54.0; supports excluding speculative rollback checkpoints from LLAMA_RS_CKPT_COMP. Value-axis scaling (the current compressor) is the preferred axis.",
      "terminal_mapping": "K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32)"
    },
    {
      "ledger_id": "D7-70",
      "source": "w3a.json (W3A-A5)",
      "action": "Narrows W2D-A3: uniform per-token INT8+SR with value-axis scales loses 1.0-2.8 AIME points on three hybrids in 2611.01864; DAMP's collapsed baseline used key-row scales. No head-to-head. Running state stays FP32.",
      "terminal_mapping": "K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32)"
    },
    {
      "ledger_id": "D7-71",
      "source": "w3a.json (W3A-A6)",
      "action": "SparseGDN: revisit if the MI210 chunked GDN scan is a measured material share of long prefill; any trial needs n_ubatch-invariance and KLD checks.",
      "terminal_mapping": "M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead)"
    },
    {
      "ledger_id": "D7-72",
      "source": "w3b.json (W3B-1) — ['intake-3673']",
      "action": "If state memory becomes binding, compare packed state and FP32 control under long-decode accuracy on MI210 and Zen 5; evaluate CPU implementation and ROCm port costs.",
      "terminal_mapping": "M4 (monitor: STEPQuant packed state gated on binding recurrent-state memory)"
    },
    {
      "ledger_id": "D7-73",
      "source": "w3b.json (W3B-2) — ['intake-3674']",
      "action": "Offline evaluate advisory wave64 scanner against labeled real HIP/CUDA examples and existing AKX gates, including false positives, missed patterns and LDS layout; do not make a hard gate without validation.",
      "terminal_mapping": "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1"
    },
    {
      "ledger_id": "D7-74",
      "source": "w3b.json (W3B-3) — ['intake-3675']",
      "action": "Extend W2B-3 dispatch and assembly audit with exact emitted-source hashes and precision, and validate ablation flags before interpreting component effects.",
      "terminal_mapping": "P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1"
    },
    {
      "ledger_id": "D7-75",
      "source": "w3c.json (W3C-A1)",
      "action": "Screen a harness-only external-selector replay baseline against full-context no replay and matched added-token controls; freeze inputs, record per-item outputs, accuracy, latency and token cost, include failures and abstentions, reserve held-out examples, and predeclare stopping and promotion criteria.",
      "terminal_mapping": "P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1"
    },
    {
      "ledger_id": "D7-76",
      "source": "w3c.json (W3C-A2)",
      "action": "Only if the external-selector replay screen helps, assess a separate selected-head attention readout with matched controls and measure its latency and memory cost.",
      "terminal_mapping": "M2 (monitor: attention-head readout gated on external-selector replay screen win)"
    },
    {
      "ledger_id": "D7-77",
      "source": "w4a.json (W4A-A1) — ['intake-3677']",
      "action": "Amend D01-A6: for any in-place conv-state fusion (H15 revival or #33868 port), require scheduler-path alias tests at tokens 1/8/9/32/33 and 2 sequences; snapshot history only if threads split a sequence.",
      "terminal_mapping": "K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable)"
    },
    {
      "ledger_id": "D7-78",
      "source": "w4a.json (W4A-A2) — ['intake-3678']",
      "action": "Amend D01-A5: run every -ub arm twice and require A/A identity or a declared floor before attributing divergence to split geometry.",
      "terminal_mapping": "P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1"
    },
    {
      "ledger_id": "D7-79",
      "source": "w4a.json (W4A-A3) — ['intake-3680']",
      "action": "Verify or add a qsa-sparse fixture with 2+ KV streams, q8_0, distinct content per stream.",
      "terminal_mapping": "K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable)"
    },
    {
      "ledger_id": "D7-80",
      "source": "w4a.json (W4A-A4) — ['intake-3680']",
      "action": "Profile 1 vs 2 deep unified-KV sequences on qwen4exp to size indexer block scoring before any scoping change.",
      "terminal_mapping": "K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable)"
    },
    {
      "ledger_id": "D7-81",
      "source": "w4a.json (W4A-A5) — ['intake-3681', 'intake-3656']",
      "action": "Amend D01-A1: gate HC-post fusion with a dispatch counter, and gate new fusions for consistency between ubatch 1 and verify-sized ubatches.",
      "terminal_mapping": "K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable)"
    }
  ],
  "steering_reconciliation": [
    {
      "seq": 1,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Scope: Dec 7 (Monday) morning brief, covering the weekend after the Dec 6 brief. Requested sources: @raspy135 -> SmallTide, @tokenbender -> Apprentice/Deus/Chantless (branch feat/qwen4-35b), @xiaoanlab -> TensorLean 2612.05654 (reconcile 66 vs 72), @ahatamiz1 -> NoteBank + inline commentary, @yeemio -> inline context ablation; watched @superalesha -> ISTA GSQ-RCO, alesha pack, Strata; re-encounter llama.cpp PR #32867 (merged 2026-12-06 with CDNA2 path).",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Brief scope and requested-source provenance preserved across all 54 new entries + 3 re-encounters."
    },
    {
      "seq": 2,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Extract the performance principles themselves (data layout, tiling, wavefront mapping, LDS use, fusion, quant packing and dispatch rules) and check whether each works on MI210 (gfx90a, CDNA2, wave64, 64 KB LDS, no FP8) or Zen 5 EPYC CPU (AVX-512, NPS4) for PR #33707, PR #32867, GSQ-RCO/Strata, TensorLean, and WeaveProfiler.",
      "disposition": "planned",
      "plan_ref": "P1",
      "reason": "Dual-hardware (MI210 gfx90a + Zen 5 AVX-512) performance principles extracted across D01/D02/D03/W2A/W4A and routed into P1, P2, P3."
    },
    {
      "seq": 3,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Compare only the ISTA files; treat the uncensored pack as out of scope for quality A/Bs.",
      "disposition": "planned",
      "plan_ref": "K1",
      "reason": "Uncensored alesha-pro pack explicitly excluded from quality A/Bs under K1; P2 evaluates unedited ISTA-DASLab GGUFs only."
    },
    {
      "seq": 4,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "TensorLean: no re-ingest needed beyond reconciling the bug count (66 paper vs 72 repo table).",
      "disposition": "planned",
      "plan_ref": "K2",
      "reason": "TensorLean 66-vs-72 bug count reconciled (66 in 3 paper libraries + 6 in Triton/TileLang/TileOPs) with no re-ingest under K2."
    },
    {
      "seq": 5,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "SmallTide: HARNESS-QWEN4-SAMPLER-AB-1 (pre-authored runner): add a phase-aware arm (0.9 or 0.93 / 0.6) in llama-server's sampler chain keyed on reasoning state, or as a two-phase orchestrator call; log loops, stalls and tokens.",
      "disposition": "planned",
      "plan_ref": "P4",
      "reason": "SmallTide phase-aware sampling routed to P4 (HARNESS-PHASE-SAMPLER-SEAM-1 + HARNESS-QWEN4-PHASE-SAMPLER-ARM-1 extending HARNESS-QWEN4-SAMPLER-AB-1)."
    },
    {
      "seq": 6,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Apprentice 19B A3B / Chantless: verify pass@1 before any adoption; check expert pruning as a memory lever for np=8 on MI210 and capability-specific extraction for orchestrator routing roles.",
      "disposition": "planned",
      "plan_ref": "M1",
      "reason": "Apprentice-19B-A3B and Chantless routed to M1 monitor after D05 overturned 2.50 core bpw to 4.73 bpw and confirmed pass@3 non-comparability."
    },
    {
      "seq": 7,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "NoteBank: prototype only after code release; evaluate CPU-side note archive addressed by GDN-layer queries with token replay paired with kv-cache-program prefix reuse.",
      "disposition": "planned",
      "plan_ref": "M2",
      "reason": "NoteBank model-side prototype held on M2 until public code release; pure-harness BM25 replay screened independently under P7."
    },
    {
      "seq": 8,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Context-ablation (@yeemio): epyc-root AGENTS.md and .claude skills audit; LLM-as-judge rigor in eval harnesses (check judge input caps); ms.search/ms.expand context budgets.",
      "disposition": "planned",
      "plan_ref": "P8",
      "reason": "Context-ablation inventory, judge-elision boundary audit, and <=Q3 behavioral-drift controls routed to P8 without modifying ratified agent files."
    },
    {
      "seq": 9,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "StateTier / CoRe-Draft / DWC / Abliteration & Quantization: ground against GDN state prefix caching & KLD gates, INF-50 MTP/DFlash2 np=4/8 serving rules, MI210 single-GPU distillation feasibility, and eval rigor next to KLD gates.",
      "disposition": "planned",
      "plan_ref": "P5",
      "reason": "StateTier/GDN state routed to P5+K5+M4, CoRe-Draft to P6, DWC/STOPD to M3, and Abliteration/Quantization eval rigor to P8+K1."
    },
    {
      "seq": 10,
      "stage": 1,
      "ts": "2026-12-07T07:18:24.596354Z",
      "verbatim": "Automatically accept every recommended deep dive and literature expansion for up to four Stage 2 sweeps.",
      "disposition": "context-only",
      "plan_ref": null,
      "reason": "Executed all 4 Stage-2 sweeps (Waves 1-4, 54 new entries + 3 re-encounters) while strictly preserving the Stage-3 plan review gate (0 handoff writes)."
    }
  ],
  "outcome_reviews": {
    "D7-01": {
      "required_outcome": "Prepare experimental HIP three-node HC-post consumer fusion plus prescaled/unprescaled graph fixtures; require memory guards, numerical outputs and fusion hit/launch counters before bounded ABBA.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-HC-POST-3OP-FUSION-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-HC-POST-3OP-FUSION-1",
          "task_text": "- [ ] **QWEN4-HC-POST-3OP-FUSION-1** [inference] Port upstream llama.cpp PR #33707 3-op SIGMOID->SCALE->DSV4_HC_POST (<false,true>) fusion plus PR #33710's 4 gate_prescaled=0 test-backend-ops cases onto the experimental HIP branch, verify Wave 33E HC tail-combine and HIP-graph compatibility, and measure MI210 rocprofv3 dispatches/tok, tg128, and Qwen4 20k KLD vs champion.",
          "acceptance": "4/4 gate_prescaled=0 backend-ops PASS, MI210 dispatch delta + paired tg128 + 20k KLD <= 0.005 receipt filed."
        }
      ]
    },
    "D7-02": {
      "required_outcome": "Port float DPP scan to experimental common.cuh after confirming #32215 prerequisites; screen float wave64 boundary/long-row correctness and real Qwen chunking CUMSUM frequency; do not count uint32 MMID as a beneficiary.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / HIP-DPP-PREFIX-SUM-GFX90A-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "HIP-DPP-PREFIX-SUM-GFX90A-1",
          "task_text": "- [ ] **HIP-DPP-PREFIX-SUM-GFX90A-1** [inference] Port merged llama.cpp PR #32867 GCN/CDNA DPP warp_prefix_inclusive_sum (row_shr 1/2/4/8 plus row_bcast:15/31) to experimental common.cuh, run test-backend-ops -o CUMSUM correctness and perf A/B on MI210 (gfx90a), and emit an upstream-ready CDNA2 confirmation table for INF-88.",
          "acceptance": "test-backend-ops -o CUMSUM PASS + MI210 A/B table + INF-88 confirmation receipt filed."
        }
      ]
    },
    "D7-03": {
      "required_outcome": "Diff generic BF16 MMVF/ID/gate/bias coverage against local M=1 and pair kernels; add only missing aligned vector path and multi-token fusion with strongest local baseline; retain local threshold8 until measured shape sweep justifies changing it.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1",
          "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.",
          "acceptance": "Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed."
        }
      ]
    },
    "D7-04": {
      "required_outcome": "Prepare Qwen4 quantizer policy and synthetic override/type-map checks, then bounded fixed-corpus KLD plus held-out reasoning and CPU/MI210 throughput comparison of stock, Q8 HC+protected control, and BF16 HC artifacts.",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / QWEN4-CTRL-TENSOR-Q8-FLOOR-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "QWEN4-CTRL-TENSOR-Q8-FLOOR-1",
          "task_text": "- [ ] **QWEN4-CTRL-TENSOR-Q8-FLOOR-1** [inference] Port PR #33685 qwen4exp control-tensor policy (floor hc_* to Q8_0 and keep ssm_beta/ssm_alpha/ple_conv1d BF16 while preserving --pure and --tensor-type overrides) to experimental llama-quantize, and run paired Qwen4 20k WikiText-2 KLD and MI210/Zen 5 tg128 A/B at Q4_K_M and Q2_K.",
          "acceptance": "Type-map unit tests PASS + paired 20k KLD/size/tg128 receipt filed."
        }
      ]
    },
    "D7-05": {
      "required_outcome": "Freeze token stream/checkpoint/-ub matrix and record full per-layer conv/GDN arrays, logits and dispatch, including A/A controls, across CPU and HIP before and after each fusion; locate earliest differing element and predeclare tolerance/greedy divergence stop rule.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1",
          "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.",
          "acceptance": "Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed."
        }
      ]
    },
    "D7-06": {
      "required_outcome": "Compare current GDN sublayer/cache fusion to channel-major conv fusion; port conv with safe alias/lifetime tests at tokens1,32,33, then implement a distinct wave64 prologue mapping with replay/sequence boundary tests and resource audit.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1",
          "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.",
          "acceptance": "Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed."
        }
      ]
    },
    "D7-07": {
      "required_outcome": "Inspect existing CPU HC/GDN SIMD fusion overlap, then prepare AVX-512 gate/conv producer-consumer fusion deltas with fixed NPS4 placement comparisons; no extrapolated GPU percentages.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1",
          "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.",
          "acceptance": "Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed."
        }
      ]
    },
    "D7-08": {
      "required_outcome": "Update AMD-UP contribution overlap analysis with merged upstream fixes and open BF16 MMVF PR before selecting local M=1 wave64 GEMV; distinguish shared vectorization principle from multi-token/gated scope.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K4 (knowledge-only: upstream contribution overlap refresh); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-09": {
      "required_outcome": "Pinned ISTA mixed-type manifest plus matched Qwen4 quality/throughput control",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1",
          "task_text": "- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5.",
          "acceptance": "Pinned RCO manifest + paired 20k KLD + MI210/Zen 5 throughput/VRAM receipt filed."
        }
      ]
    },
    "D7-10": {
      "required_outcome": "Separate kernel and end-to-end crossover for IQ3_XXS vs Q4_K_M at np=1/4/8 on MI210 and Zen 5",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1",
          "task_text": "- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5.",
          "acceptance": "Pinned RCO manifest + paired 20k KLD + MI210/Zen 5 throughput/VRAM receipt filed."
        }
      ]
    },
    "D7-11": {
      "required_outcome": "gfx90a-specific codebook and interleaved activation prototype",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1",
          "task_text": "- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5.",
          "acceptance": "Pinned RCO manifest + paired 20k KLD + MI210/Zen 5 throughput/VRAM receipt filed."
        }
      ]
    },
    "D7-12": {
      "required_outcome": "Portable suffix/cursor draft arm separated from learned DFlash2",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / SPEC-SUFFIX-V5-PORTABLE-ARM-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-SUFFIX-V5-PORTABLE-ARM-1",
          "task_text": "- [ ] **SPEC-SUFFIX-V5-PORTABLE-ARM-1** [inference] Benchmark a clean-room portable SuffixDrafter-v5-style longest-suffix cursor arm (strictly separated from learned DFlash2/MTP) on a frozen multi-turn agentic code-edit prompt set on MI210 and Zen 5 CPU against our incumbent prompt-lookup and MTP baselines.",
          "acceptance": "Paired MI210 + Zen 5 acceptance/tok/s/exact-match JSON receipt with GO/DROP verdict filed."
        }
      ]
    },
    "D7-13": {
      "required_outcome": "DFlash2 HIP/CPU port after measured built-in MTP baseline",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 (monitor: Strata DFlash2 HIP/CPU port after MTP baseline); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-14": {
      "required_outcome": "Preserve control-vector provenance and operator exclusion",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1 (declined for quality A/Bs: exclude refusal-ablated uncensored pack); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-15": {
      "required_outcome": "{'id': 'D03-A1', 'owner': 'handoffs/active/autokernel-akx-program.md (kernel-performance-runbook Stage 3)', 'tag': 'inference', 'title': 'MI210 intra-kernel timeline: try rocprofv3 thread trace on one MMQ or FA kernel first; prototype s_memtime stage stamps only if it is unusable', 'done_when': 'Receipt states whether thread trace yields a per-wave stage ...",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-INTRAKERNEL-WAVE64-PROBE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-INTRAKERNEL-WAVE64-PROBE-1",
          "task_text": "- [ ] **AKX-INTRAKERNEL-WAVE64-PROBE-1** [non-inference] Author and hipcc-compile a minimal gfx90a intra-kernel s_memtime/s_memrealtime wave64 stage-stamp header (zero LDS, 2D-block-safe warp indexing fixing IKP's 1D collision, explicit bounded global trace buffer per WeaveProfiler) for Kernel Performance Runbook Stage 3 stall diagnosis.",
          "acceptance": "hipcc gfx90a compile PASS + 2D wave-ID unit test PASS + runbook Stage 3 reference added."
        }
      ]
    },
    "D7-16": {
      "required_outcome": "{'id': 'D03-A2', 'owner': 'handoffs/active/autokernel-loop.md', 'tag': 'non-inference', 'title': 'Offline census of rejected or failed multi-edit AK proposals: how many have a separable core, and what the extra measurement slots would cost', 'done_when': 'Counts filed with journal digest; backup retention is trialled only if separable cores are common eno...",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1",
          "task_text": "- [ ] **AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1** [non-inference] Replay retained AutoKernel chain histories offline to measure how often SKS-style core/extra backup preservation or KernelBrain-style coarse-to-fine promotion would rescue a failed composite candidate or save evaluation slots versus current AK-CHAIN-ABT-FUTILITY, without modifying the live search loop.",
          "acceptance": "Offline replay JSON receipt with full denominators and predeclared GO/DROP verdict filed."
        }
      ]
    },
    "D7-17": {
      "required_outcome": "{'id': 'D03-A3', 'owner': 'research/intake_index.yaml (integrator)', 'tag': 'non-inference', 'title': 'Mark intake-3453 claim 2 confirmed; correct the intake-3518 note calling TileOPs #1584/#1727 an LDS missing-barrier class', 'done_when': 'Index updated: #1584 is a wrong-stride shared-memory write-write race; #1727 is a global-memory race from a missing ...",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-18": {
      "required_outcome": "{'id': 'D03-A4', 'owner': 'AK-TENSORLEAN-BOUNDARY-AND-CANARY-GATES-1 (existing box, S2)', 'tag': 'non-inference', 'title': 'State in the gate report that a repeat-determinism PASS is not race-freedom', 'done_when': 'Report text carries the limitation; no new box.'}",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K2 (knowledge-only: TensorLean 66-vs-72 reconciled; intake-3518 TileOPs note corrected); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-19": {
      "required_outcome": "Extend existing paired A/B with phase-aware 0.9/0.6 and flat 0.6 control at matched top_p 0.95, top_k 20, min_p 0, plus existing official 1.0; implement and validate per-token phase switching in llama-server before claiming the arm exists. Screen separately on MI210 and EPYC CPU, then held-out tasks; freeze model/build/prompts/seeds and capture raw output...",
      "review_status": "preserved",
      "review_basis": "Mapped to P4 / HARNESS-PHASE-SAMPLER-SEAM-1 HARNESS-QWEN4-PHASE-SAMPLER-ARM-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-PHASE-SAMPLER-SEAM-1",
          "task_text": "- [ ] **HARNESS-PHASE-SAMPLER-SEAM-1** [non-inference] Implement and unit-test a reasoning-state phase-aware temperature sampler seam for llama-server or the orchestrator slot client (switching T_think vs T_answer on think start/end token IDs, handling no-think prompts, client override precedence, and multi-token speculative accept boundaries on both MI210 and CPU).",
          "acceptance": "Unit tests for all 4 transition cases + disabled byte-identity check PASS."
        },
        {
          "owner": "handoffs/active/harness-program.md",
          "task_id": "HARNESS-QWEN4-PHASE-SAMPLER-ARM-1",
          "task_text": "- [ ] **HARNESS-QWEN4-PHASE-SAMPLER-ARM-1** [inference] Extend HARNESS-QWEN4-SAMPLER-AB-1 with a paired phase-aware arm (T_think=0.90 or 0.93, T_answer=0.60) against matched flat 0.6 and 1.0 controls at top_p 0.95, top_k 20, min_p 0 on the 48-long-task screen and held-out suite, recording per-item traces, loop/stall rates, phase transitions, tokens, and full error/cap denominators.",
          "acceptance": "Paired MI210 + CPU JSON receipts with raw per-item traces, loop/hang rates, and GO/DROP verdict filed."
        }
      ]
    },
    "D7-20": {
      "required_outcome": "Thermal kick and 0.94–0.97 sweep only after a reproduced loop signal and phase-switch control; no assumed benefit or production default.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M5 (monitor: thermal kick and 0.94-0.97 sweep only after reproduced loop signal); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-21": {
      "required_outcome": "Do not queue Apprentice-19B-A3B yet. Reopen on a published mask/recipe or a like-for-like parent eval, or if the operator wants a non-key-role Qwen4 worker. Then: one-token load on the champion build (CPU and HIP, no Chantless patch), paired tasks vs Qwen4 Q8_0 and a byte-matched uniform quant, MI210 np=8 residency and CPU 4x24T speed.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-22": {
      "required_outcome": "Do not port the 59b71652 patch to the EPYC fork. If a per-layer expert-width qwen4exp GGUF ever appears, add the array KV read and use existing n_ff_exp_il.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-23": {
      "required_outcome": "If Chantless is tried, pin main@510b62e, not feat/qwen4-35b. Its flipped/shuffled-label control arms are a reusable design for feedback-adaptation gates.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M1 (monitor: Apprentice-19B-A3B and Chantless gated on pass@1 / mask recipe); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-24": {
      "required_outcome": "Watch NanboLi/NoteBank for code or a peer-review decision; no prototype before release (operator steering).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank model-side prototype gated on code release); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-25": {
      "required_outcome": "Record as published evidence on GDN retention past training length: pure 1.3B GDN falls to 1.7% RULER at 1M; this does not transfer directly to hybrids with full attention KV.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-26": {
      "required_outcome": "Prototype gates: paired plain vs NoteBank vs BM25 on the same archive on Qwen3.8/Qwen4 at matched context; time write, state snapshot/restore and replay separately on MI210 and EPYC CPU; keep K/Q scoring in-graph; test an evicted/windowed-attention arm.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank model-side prototype gated on code release); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-27": {
      "required_outcome": "Apply d06 entry notes: oracle 75.7, single-needle and Mamba-2 multi-fact errors, 16M image-only, shallow-clone commit count.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank evidence and commentary errata recorded; harness-only replay handled separately); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-28": {
      "required_outcome": "Re-adjudicate the DASC INT8 result before any WEAVE work: full-vocabulary teacher-forced KLD, FP32-restore A/A arm, state-level check that each row error is at most row_max/254, zero-state positive control. Pass: INT8 <= max(1.5x A/A, 0.005). Stop and debug if BF16 error exceeds INT8. CPU first.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "GDN-RESTING-STATE-INT8-KLD-AUDIT-1",
          "task_text": "- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control.",
          "acceptance": "Byte-reconciliation + A/A + full-vocab KLD + 8k per-head drift receipt with GO/DROP verdict filed."
        }
      ]
    },
    "D7-29": {
      "required_outcome": "Exclude speculative rollback checkpoints from `LLAMA_RS_CKPT_COMP` and add a test.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "GDN-RESTING-STATE-INT8-KLD-AUDIT-1",
          "task_text": "- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control.",
          "acceptance": "Byte-reconciliation + A/A + full-vocab KLD + 8k per-head drift receipt with GO/DROP verdict filed."
        }
      ]
    },
    "D7-30": {
      "required_outcome": "The WEAVE trigger rests on a top-3 KLD; hold it until A1.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "GDN-RESTING-STATE-INT8-KLD-AUDIT-1",
          "task_text": "- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control.",
          "acceptance": "Byte-reconciliation + A/A + full-vocab KLD + 8k per-head drift receipt with GO/DROP verdict filed."
        }
      ]
    },
    "D7-31": {
      "required_outcome": "Do not enable BF16 GDN running state without a long-generation accuracy gate; the PPL pass is insufficient.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 (knowledge-only: keep running GDN state FP32 on MI210 and Zen 5); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-32": {
      "required_outcome": "Offline trace replay of HiState's interval and eviction rules against current checkpoint policy. No kernel work.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: batch >= 32 state-pool and HiState placement); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-33": {
      "required_outcome": "LeapQuant code release; revisit if GDN serving reaches large batches.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: batch >= 32 state-pool and HiState placement); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-34": {
      "required_outcome": "Extend the existing SpecFit controller simulation with calibrated batch cost plus survival reward, x=0, full step cost, and an additive-positivity guard; compare Dinkelbach against exhaustive search on small ragged batches including floor-binding cases. Prepare in experimental code only; reuse the existing controller contract rather than invent a new sche...",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1** [non-inference] Implement a standalone floor-guarded fractional draft-length router (fixing D08's latency-floor counterexample in CoRe-Draft's affine cost solver) and replay it offline on retained SPEC-NP-ONOFF-CURVE-1 and Chains #110-#123 MI210 (np=4/8) and Zen 5 traces against fixed-depth and p_min baselines.",
          "acceptance": "Solver unit tests (< 50 us/step) PASS + held-out offline replay JSON with GO/DROP decision filed."
        }
      ]
    },
    "D7-35": {
      "required_outcome": "On MI210 gfx90a scratch experimental server, compare joint router at np=4/8 against no draft, tuned fixed depth and existing p_min/SpecFit control, separately for 27B+DFlash2 and A3B+MTP at short and 32k context. Use DF2 depths 0/1/3/5/7 and legal MTP depths 0/1/2/4, after capability checks; never assume Draft-16 exists locally. Include homogeneous and mi...",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1** [non-inference] Implement a standalone floor-guarded fractional draft-length router (fixing D08's latency-floor counterexample in CoRe-Draft's affine cost solver) and replay it offline on retained SPEC-NP-ONOFF-CURVE-1 and Chains #110-#123 MI210 (np=4/8) and Zen 5 traces against fixed-depth and p_min baselines.",
          "acceptance": "Solver unit tests (< 50 us/step) PASS + held-out offline replay JSON with GO/DROP decision filed."
        }
      ]
    },
    "D7-36": {
      "required_outcome": "Fit a separate post-reset Zen 5 EPYC latency/reward model with full draft/verify cost, fixed threads and NUMA placement, np=4/8, matched mixed contexts; compare x=0 and tuned MTP D=4,p_min=.50 against router and p_min .0/.50/.75 depth controls. Treat CPU DFlash2 as a separate optional model arm, never reuse MTP coefficients.",
      "review_status": "preserved",
      "review_basis": "Mapped to P6 / SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/speculative-decoding.md",
          "task_id": "SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1",
          "task_text": "- [ ] **SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1** [non-inference] Implement a standalone floor-guarded fractional draft-length router (fixing D08's latency-floor counterexample in CoRe-Draft's affine cost solver) and replay it offline on retained SPEC-NP-ONOFF-CURVE-1 and Chains #110-#123 MI210 (np=4/8) and Zen 5 traces against fixed-depth and p_min baselines.",
          "acceptance": "Solver unit tests (< 50 us/step) PASS + held-out offline replay JSON with GO/DROP decision filed."
        }
      ]
    },
    "D7-37": {
      "required_outcome": "Continuous batching, SLO/fairness objective and online estimator refresh are follow-ons triggered by a successful net-throughput A2/A3 screen plus observed arrival/churn or calibration drift on a frozen later window.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 (monitor: live server draft-length router gated on >= 5% offline replay gain); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-38": {
      "required_outcome": "Amend 3645/3648: STOPD contradiction is confounded; narrow 3648 gradient claim to the unnormalized sum.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: on-policy distillation cluster gated on active local student consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-39": {
      "required_outcome": "If a distillation consumer appears, compare dense reverse, sampled-token reverse and K-way forward KL on full rollouts, >=3 seeds.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: on-policy distillation cluster gated on active local student consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-40": {
      "required_outcome": "Prefer STOPD-style truncation over the full DWC stack for a first local trainer.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: on-policy distillation cluster gated on active local student consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-41": {
      "required_outcome": "ROCm gfx90a spike for dwe-lab/DWC only if D09-A2 favors K-way.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: on-policy distillation cluster gated on active local student consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-42": {
      "required_outcome": "Pair each eligible original and exact quant build on frozen harmful and benign prompts; record per-item outputs, refusal, harmfulness, capability, judge uncertainty and failures, matched same-build A/A and Q8 null, paired intervals and held-out replication; predeclare smallest effect, sample size and stop rule. KLD remains a separate quality gate.",
      "review_status": "preserved",
      "review_basis": "Mapped to P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1",
          "task_text": "- [ ] **EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1** [non-inference] Audit active LLM-as-judge prompt assembly sites for truncation/elision caps (adding boundary unit tests for assertions at start, middle, and end so elided evidence fails-closed as inconclusive) and add a paired behavioral-drift protocol (harmful-answer share + benign over-refusal alongside KLD, with same-build A/A and Q8_0 null controls) for low-bit (<=Q3) model evaluations.",
          "acceptance": "Judge elision boundary tests PASS + <=Q3 behavioral-drift protocol documented."
        }
      ]
    },
    "D7-43": {
      "required_outcome": "Retain operator exclusion of refusal-ablated uncensored packs from quality A/B; record model hashes, edits and provenance; compare the eligible unedited ISTA files.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K1 (declined for quality A/Bs: preserve exclusion of refusal-ablated uncensored pack); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-44": {
      "required_outcome": "Audit actual judge prompt assembly and cap sites with late-position passing/failing assertions; require completeness or explicit inconclusive and retained truncation metadata before judge-based decisions.",
      "review_status": "preserved",
      "review_basis": "Mapped to P8 / EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/eval-tower-program.md",
          "task_id": "EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1",
          "task_text": "- [ ] **EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1** [non-inference] Audit active LLM-as-judge prompt assembly sites for truncation/elision caps (adding boundary unit tests for assertions at start, middle, and end so elided evidence fails-closed as inconclusive) and add a paired behavioral-drift protocol (harmful-answer share + benign over-refusal alongside KLD, with same-build A/A and Q8_0 null controls) for low-bit (<=Q3) model evaluations.",
          "acceptance": "Judge elision boundary tests PASS + <=Q3 behavioral-drift protocol documented."
        }
      ]
    },
    "D7-45": {
      "required_outcome": "After verifying governance and ratification, inventory instruction loading and mechanically enforceable duplication; preregister isolated paired ablation with transcript-open evidence, blind complete-artifact judging, automated hidden probes and cost including cache; retain safety guardrails.",
      "review_status": "preserved",
      "review_basis": "Mapped to P8 / CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/context-and-token-economy.md",
          "task_id": "CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1",
          "task_text": "- [ ] **CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1** [non-inference] Perform a read-only static inventory of CLAUDE.md, AGENTS.md, and .claude/skills/*/SKILL.md (classifying bytes into restates-code, lint-enforceable, on-demand manual, and permanent guardrail without modifying ratified files, coordinated with AGENTFILE-INJECT-DEPLOY) and draft a pre-registered blind paired ablation protocol with opened-file traces and cache-aware token accounting.",
          "acceptance": "Read-only static inventory JSON + pre-registered blind ablation protocol spec filed."
        }
      ]
    },
    "D7-46": {
      "required_outcome": "Decide whether dense mul_mat_vec_q needs LDS grid staging for IQ3_XXS/IQ2* on gfx90a",
      "review_status": "preserved",
      "review_basis": "Mapped to P2 / ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/quantization-and-low-bit.md",
          "task_id": "ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1",
          "task_text": "- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5.",
          "acceptance": "Pinned RCO manifest + paired 20k KLD + MI210/Zen 5 throughput/VRAM receipt filed."
        }
      ]
    },
    "D7-47": {
      "required_outcome": "Composite kernel proposals carry a mechanically derived core-only backup",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1",
          "task_text": "- [ ] **AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1** [non-inference] Replay retained AutoKernel chain histories offline to measure how often SKS-style core/extra backup preservation or KernelBrain-style coarse-to-fine promotion would rescue a failed composite candidate or save evaluation slots versus current AK-CHAIN-ABT-FUTILITY, without modifying the live search loop.",
          "acceptance": "Offline replay JSON receipt with full denominators and predeclared GO/DROP verdict filed."
        }
      ]
    },
    "D7-48": {
      "required_outcome": "Declared run settings are checked against the rendered launch command",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1",
          "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.",
          "acceptance": "Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS."
        }
      ]
    },
    "D7-49": {
      "required_outcome": "Opt-in gfx90a region-trace header for one stalled kernel",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1",
          "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.",
          "acceptance": "Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS."
        }
      ]
    },
    "D7-50": {
      "required_outcome": "Offline replay a 4/16/60 promotion ladder against existing futility gates (and provisional SKS scoring) on retained candidates with per-sample timings; report false prunes and cost.",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-loop.md",
          "task_id": "AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1",
          "task_text": "- [ ] **AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1** [non-inference] Replay retained AutoKernel chain histories offline to measure how often SKS-style core/extra backup preservation or KernelBrain-style coarse-to-fine promotion would rescue a failed composite candidate or save evaluation slots versus current AK-CHAIN-ABT-FUTILITY, without modifying the live search loop.",
          "acceptance": "Offline replay JSON receipt with full denominators and predeclared GO/DROP verdict filed."
        }
      ]
    },
    "D7-51": {
      "required_outcome": "Before any speculative-fork trial, check prefix streaming, cancellation and spare validation capacity; evaluate no-termination and historical-best, not only the mean cutoff. No autonomous search restart.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-52": {
      "required_outcome": "Audit retained actual dispatch and assembled-workload receipts for candidate attribution and matched-precision end-to-end effects on both devices.",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1",
          "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.",
          "acceptance": "Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS."
        }
      ]
    },
    "D7-53": {
      "required_outcome": "Full reproductions only after a bounded replay shows material decision value and an authorized compute window exists.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M6 (monitor: SpecGen speculative fork and broader kernel-search reproduction); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-54": {
      "required_outcome": "Operator decision: text-only replay screen on Qwen3.8-27B (then Qwen4): prompt [context; BM25 spans; question] vs plain vs random spans vs repeated question, paired items at a length where plain leaves headroom. No kernel change. Stop at half the items if BM25 does not beat both controls. Separate from the NoteBank prototype hold (D06-A1).",
      "review_status": "preserved",
      "review_basis": "Mapped to P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "LC-BM25-REPLAY-HARNESS-SCREEN-1",
          "task_text": "- [ ] **LC-BM25-REPLAY-HARNESS-SCREEN-1** [inference] Screen a pure-harness BM25 chunk-selection plus evidence-before-question replay baseline (requiring zero model surgery or unreleased NoteBank code) against full-context no-replay and matched-added-token controls on held-out long-context tasks for Qwen3.8-27B / Qwen4-35B-A3B.",
          "acceptance": "Paired accuracy/latency/token JSON receipt with full denominators and GO/DROP verdict filed."
        }
      ]
    },
    "D7-55": {
      "required_outcome": "Only if replay helps: add an attention-signal selector arm (ReContext-style, global layers only). Needs score export in our fork; compare against BM25 on accuracy and added time on MI210 and EPYC CPU.",
      "review_status": "preserved",
      "review_basis": "Mapped to P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "LC-BM25-REPLAY-HARNESS-SCREEN-1",
          "task_text": "- [ ] **LC-BM25-REPLAY-HARNESS-SCREEN-1** [inference] Screen a pure-harness BM25 chunk-selection plus evidence-before-question replay baseline (requiring zero model surgery or unreleased NoteBank code) against full-context no-replay and matched-added-token controls on held-out long-context tasks for Qwen3.8-27B / Qwen4-35B-A3B.",
          "acceptance": "Paired accuracy/latency/token JSON receipt with full denominators and GO/DROP verdict filed."
        }
      ]
    },
    "D7-56": {
      "required_outcome": "Note that ReContext is not harness-only (needs attention weights) and does not reduce context tokens.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-57": {
      "required_outcome": "Add BM25 and thinking-on controls to the D06-A3 NoteBank prototype gates.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-58": {
      "required_outcome": "MARCH: reopen only on released weights/code or a frozen-backbone anchor variant.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: NoteBank/ReContext/MARCH model-side long-context follow-ons); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-59": {
      "required_outcome": "Keep the GDN running state FP32 on MI210 and Zen 5. If 16-bit is trialled, use FP16 rather than BF16 and gate on long-generation accuracy (extends D07-A4).",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 (knowledge-only: keep running GDN state FP32; never use BF16 on short PPL); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-60": {
      "required_outcome": "Amend D07-A1: report restore error by head gate half-life; teacher-force a long decode after restore (8K tokens, a proposed value); if value-axis INT8 fails the gate, add key-row and dual-axis arms before WEAVE.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / GDN-RESTING-STATE-INT8-KLD-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kv-cache-program.md",
          "task_id": "GDN-RESTING-STATE-INT8-KLD-AUDIT-1",
          "task_text": "- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control.",
          "acceptance": "Byte-reconciliation + A/A + full-vocab KLD + 8k per-head drift receipt with GO/DROP verdict filed."
        }
      ]
    },
    "D7-61": {
      "required_outcome": "Narrow D07 section 1: uniform per-token rounding is shown harmful; structured per-token formats are claimed near-FP32 by their authors and disputed by StateTier on Qwen3.5-9B.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 (knowledge-only: uniform per-token rounding harmful; structured formats unresolved); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-62": {
      "required_outcome": "STEPQuant code: revisit only if GDN serving reaches batch >= 32 or state memory becomes binding.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: STEPQuant code gated on batch >= 32 or binding state memory); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-63": {
      "required_outcome": "When an active weight-distillation consumer exists, compare dense full-vocabulary forward KL, DWE with matched full forward KL, and DWC restricted forward KL at matched rollouts and seeds; test gradient expectation and variance first and measure complete wall time and memory.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-64": {
      "required_outcome": "For a future OPD consumer, test KAT against full, length-matched random/fixed and DWC/STOPD stopping with matched objective; audit early stops, correctness and per-item outcomes, include online teacher scoring cost.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-65": {
      "required_outcome": "Do not infer correctness or DWC failure from low KL alone; preserve trajectory and task-outcome evidence.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M3 (monitor: DWE/KAT/DWC distillation controls gated on active weight-distillation consumer); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-66": {
      "required_outcome": "Zen 5: from a per-op profile of one served hybrid (Qwen3.8-Flash-Next, MTP on and off, shape stated) report GDN state write-back plus snapshot time as a share of the decode step. Stop if under 3% (proposed value). Otherwise prototype a factor-log K=1/verify path (read-only base, append (k, delta), rollback by truncation), gated on KLD vs the A/A floor.",
      "review_status": "preserved",
      "review_basis": "Mapped to P5 / CPU-GDN-STATE-ROLLBACK-PROFILE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/cpu-decode-roofline-program.md",
          "task_id": "CPU-GDN-STATE-ROLLBACK-PROFILE-1",
          "task_text": "- [ ] **CPU-GDN-STATE-ROLLBACK-PROFILE-1** [inference] Profile one served hybrid model (Qwen3.8-Flash-Next or Qwen4-35B-A3B, MTP on vs off, pinned shape) on Zen 5 EPYC (48T) to measure the share of decode wall-time spent in GDN state writes and speculative-rollback snapshots before deciding whether DeltaLog-style deferred factor logs warrant a prototype.",
          "acceptance": "Zen 5 per-op profile JSON with state/snapshot wall-time share and GO/DROP decision filed."
        }
      ]
    },
    "D7-67": {
      "required_outcome": "DeltaLog-style factor logs are a candidate for tree verify, where LLAMA_RS_REPLAY is refused and snapshot slots are required: keep per-node (k, delta, cumulative decay) and commit the accepted path. Not evaluated by the paper; only with an active tree lane.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-68": {
      "required_outcome": "Factor logs do not replace prefix checkpoints: one GDN entry (772-1028 B per head) reaches the 64 KiB FP32 head state after about 64-85 tokens, and the dense base must still be saved.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-69": {
      "required_outcome": "Extends D07-A2: 2611.01864 shows round-to-nearest INT8 on a repeatedly requantized state drops Qwen-3.5 9B AIME 82.3->54.0; supports excluding speculative rollback checkpoints from LLAMA_RS_CKPT_COMP. Value-axis scaling (the current compressor) is the preferred axis.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-70": {
      "required_outcome": "Narrows W2D-A3: uniform per-token INT8+SR with value-axis scales loses 1.0-2.8 AIME points on three hybrids in 2611.01864; DAMP's collapsed baseline used key-row scales. No head-to-head. Running state stays FP32.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K5 (knowledge-only: RTN INT8 collapses AIME 82.3 -> 54.0; keep running GDN state FP32); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-71": {
      "required_outcome": "SparseGDN: revisit if the MI210 chunked GDN scan is a measured material share of long prefill; any trial needs n_ubatch-invariance and KLD checks.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: DeltaLog tree-verify and SparseGDN gated on measured overhead); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-72": {
      "required_outcome": "If state memory becomes binding, compare packed state and FP32 control under long-decode accuracy on MI210 and Zen 5; evaluate CPU implementation and ROCm port costs.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M4 (monitor: STEPQuant packed state gated on binding recurrent-state memory); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-73": {
      "required_outcome": "Offline evaluate advisory wave64 scanner against labeled real HIP/CUDA examples and existing AKX gates, including false positives, missed patterns and LDS layout; do not make a hard gate without validation.",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1",
          "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.",
          "acceptance": "Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS."
        }
      ]
    },
    "D7-74": {
      "required_outcome": "Extend W2B-3 dispatch and assembly audit with exact emitted-source hashes and precision, and validate ablation flags before interpreting component effects.",
      "review_status": "preserved",
      "review_basis": "Mapped to P3 / AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/autokernel-akx-program.md",
          "task_id": "AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1",
          "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels.",
          "acceptance": "Confusion-matrix receipt over >= 20 labeled fixtures + emitted-source dispatch witness test PASS."
        }
      ]
    },
    "D7-75": {
      "required_outcome": "Screen a harness-only external-selector replay baseline against full-context no replay and matched added-token controls; freeze inputs, record per-item outputs, accuracy, latency and token cost, include failures and abstentions, reserve held-out examples, and predeclare stopping and promotion criteria.",
      "review_status": "preserved",
      "review_basis": "Mapped to P7 / LC-BM25-REPLAY-HARNESS-SCREEN-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/long-context-program.md",
          "task_id": "LC-BM25-REPLAY-HARNESS-SCREEN-1",
          "task_text": "- [ ] **LC-BM25-REPLAY-HARNESS-SCREEN-1** [inference] Screen a pure-harness BM25 chunk-selection plus evidence-before-question replay baseline (requiring zero model surgery or unreleased NoteBank code) against full-context no-replay and matched-added-token controls on held-out long-context tasks for Qwen3.8-27B / Qwen4-35B-A3B.",
          "acceptance": "Paired accuracy/latency/token JSON receipt with full denominators and GO/DROP verdict filed."
        }
      ]
    },
    "D7-76": {
      "required_outcome": "Only if the external-selector replay screen helps, assess a separate selected-head attention readout with matched controls and measure its latency and memory cost.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under M2 (monitor: attention-head readout gated on external-selector replay screen win); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-77": {
      "required_outcome": "Amend D01-A6: for any in-place conv-state fusion (H15 revival or #33868 port), require scheduler-path alias tests at tokens 1/8/9/32/33 and 2 sequences; snapshot history only if threads split a sequence.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-78": {
      "required_outcome": "Amend D01-A5: run every -ub arm twice and require A/A identity or a declared floor before attributing divergence to split geometry.",
      "review_status": "preserved",
      "review_basis": "Mapped to P1 / QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1; exact proposed task package covers this operational outcome on the verified active owner without duplicating incumbent work.",
      "task_refs": [
        {
          "owner": "handoffs/active/kernel-champion-and-promotion.md",
          "task_id": "QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1",
          "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port.",
          "acceptance": "Determinism matrix JSON + multi-stream qsa-sparse check + PR #33953/#33868 gap diff filed."
        }
      ]
    },
    "D7-79": {
      "required_outcome": "Verify or add a qsa-sparse fixture with 2+ KV streams, q8_0, distinct content per stream.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-80": {
      "required_outcome": "Profile 1 vs 2 deep unified-KV sequences on qwen4exp to size indexer block scoring before any scoping change.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    },
    "D7-81": {
      "required_outcome": "Amend D01-A1: gate HC-post fusion with a dispatch counter, and gate new fusions for consistency between ubatch 1 and verify-sized ubatches.",
      "review_status": "closed-with-basis",
      "review_basis": "Closed under K3 (knowledge-only: W4A PRs #33595/#33791/#33682/#33412 covered locally or inapplicable); immediate task considered and deferred/closed per Stage-2 dive findings and opportunity review.",
      "task_refs": []
    }
  },
  "proposed_tasks": [
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QWEN4-HC-POST-3OP-FUSION-1** [inference] Port upstream llama.cpp PR #33707 3-op SIGMOID->SCALE->DSV4_HC_POST (<false,true>) fusion plus PR #33710's 4 gate_prescaled=0 test-backend-ops cases onto the experimental HIP branch, verify Wave 33E HC tail-combine and HIP-graph compatibility, and measure MI210 rocprofv3 dispatches/tok, tg128, and Qwen4 20k KLD vs champion."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **HIP-DPP-PREFIX-SUM-GFX90A-1** [inference] Port merged llama.cpp PR #32867 GCN/CDNA DPP warp_prefix_inclusive_sum (row_shr 1/2/4/8 plus row_bcast:15/31) to experimental common.cuh, run test-backend-ops -o CUMSUM correctness and perf A/B on MI210 (gfx90a), and emit an upstream-ready CDNA2 confirmation table for INF-88."
    },
    {
      "owner": "handoffs/active/kernel-champion-and-promotion.md",
      "task_text": "- [ ] **QWEN4-UBATCH-AND-BF16-MMVF-AUDIT-1** [inference] Run a frozen-prompt Qwen4-35B-A3B -ub sensitivity matrix with A/A repeat runs on MI210 and Zen 5 (separating Issue #33751 GDN chunk split from #33941 run-to-run drift, plus a multi-stream qsa-sparse check per #33682), and diff PR #33953 BF16 uint4 mmvf and PR #33868 GDN conv fusion against local v12 kernels before any port."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **QWEN4-CTRL-TENSOR-Q8-FLOOR-1** [inference] Port PR #33685 qwen4exp control-tensor policy (floor hc_* to Q8_0 and keep ssm_beta/ssm_alpha/ple_conv1d BF16 while preserving --pure and --tensor-type overrides) to experimental llama-quantize, and run paired Qwen4 20k WikiText-2 KLD and MI210/Zen 5 tg128 A/B at Q4_K_M and Q2_K."
    },
    {
      "owner": "handoffs/active/quantization-and-low-bit.md",
      "task_text": "- [ ] **ISTA-GSQ-RCO-IQ3XXS-KLD-SPEED-1** [inference] Inspect and benchmark ONLY unedited ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF IQ3_XXS and IQ3_S (explicitly excluding alesha-pro uncensored pack): extract per-tensor RCO type manifest, measure 20k WikiText-2 KLD vs local Q4_K_M, and separate dense vs MoE MMVQ/MMQ throughput and VRAM headroom at np=1/4/8 on MI210 and 48T Zen 5."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-INTRAKERNEL-WAVE64-PROBE-1** [non-inference] Author and hipcc-compile a minimal gfx90a intra-kernel s_memtime/s_memrealtime wave64 stage-stamp header (zero LDS, 2D-block-safe warp indexing fixing IKP's 1D collision, explicit bounded global trace buffer per WeaveProfiler) for Kernel Performance Runbook Stage 3 stall diagnosis."
    },
    {
      "owner": "handoffs/active/autokernel-akx-program.md",
      "task_text": "- [ ] **AKX-WAVE64-STATIC-AND-DISPATCH-GATE-1** [non-inference] Evaluate an advisory wave64/LDS static-check and emitted-artifact dispatch-witness verifier (incorporating ROCmPort-AI candidate hazard patterns, KernelOPT's silent-fallback/dispatch failure checks, and Repo2Reproduce's strict stage-order/settings provenance while rejecting its permissive Bash hook) on a frozen labeled corpus of positive and negative HIP/CPU kernels."
    },
    {
      "owner": "handoffs/active/autokernel-loop.md",
      "task_text": "- [ ] **AK-OFFLINE-BACKUP-PROMOTION-CENSUS-1** [non-inference] Replay retained AutoKernel chain histories offline to measure how often SKS-style core/extra backup preservation or KernelBrain-style coarse-to-fine promotion would rescue a failed composite candidate or save evaluation slots versus current AK-CHAIN-ABT-FUTILITY, without modifying the live search loop."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-PHASE-SAMPLER-SEAM-1** [non-inference] Implement and unit-test a reasoning-state phase-aware temperature sampler seam for llama-server or the orchestrator slot client (switching T_think vs T_answer on think start/end token IDs, handling no-think prompts, client override precedence, and multi-token speculative accept boundaries on both MI210 and CPU)."
    },
    {
      "owner": "handoffs/active/harness-program.md",
      "task_text": "- [ ] **HARNESS-QWEN4-PHASE-SAMPLER-ARM-1** [inference] Extend HARNESS-QWEN4-SAMPLER-AB-1 with a paired phase-aware arm (T_think=0.90 or 0.93, T_answer=0.60) against matched flat 0.6 and 1.0 controls at top_p 0.95, top_k 20, min_p 0 on the 48-long-task screen and held-out suite, recording per-item traces, loop/stall rates, phase transitions, tokens, and full error/cap denominators."
    },
    {
      "owner": "handoffs/active/kv-cache-program.md",
      "task_text": "- [ ] **GDN-RESTING-STATE-INT8-KLD-AUDIT-1** [inference] Audit our local INT8/BF16 GDN resting-state checkpoint path (keeping running GDN state strictly FP32, excluding speculative-rollback snapshots from compression, and resolving D07's 4x state-byte discrepancy and top-3-prob artifact) via full-vocab KLD and an 8k post-restore teacher-forced decode split by head decay half-life with an A/A control."
    },
    {
      "owner": "handoffs/active/cpu-decode-roofline-program.md",
      "task_text": "- [ ] **CPU-GDN-STATE-ROLLBACK-PROFILE-1** [inference] Profile one served hybrid model (Qwen3.8-Flash-Next or Qwen4-35B-A3B, MTP on vs off, pinned shape) on Zen 5 EPYC (48T) to measure the share of decode wall-time spent in GDN state writes and speculative-rollback snapshots before deciding whether DeltaLog-style deferred factor logs warrant a prototype."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-COREDRAFT-NP48-OFFLINE-SCREEN-1** [non-inference] Implement a standalone floor-guarded fractional draft-length router (fixing D08's latency-floor counterexample in CoRe-Draft's affine cost solver) and replay it offline on retained SPEC-NP-ONOFF-CURVE-1 and Chains #110-#123 MI210 (np=4/8) and Zen 5 traces against fixed-depth and p_min baselines."
    },
    {
      "owner": "handoffs/active/speculative-decoding.md",
      "task_text": "- [ ] **SPEC-SUFFIX-V5-PORTABLE-ARM-1** [inference] Benchmark a clean-room portable SuffixDrafter-v5-style longest-suffix cursor arm (strictly separated from learned DFlash2/MTP) on a frozen multi-turn agentic code-edit prompt set on MI210 and Zen 5 CPU against our incumbent prompt-lookup and MTP baselines."
    },
    {
      "owner": "handoffs/active/long-context-program.md",
      "task_text": "- [ ] **LC-BM25-REPLAY-HARNESS-SCREEN-1** [inference] Screen a pure-harness BM25 chunk-selection plus evidence-before-question replay baseline (requiring zero model surgery or unreleased NoteBank code) against full-context no-replay and matched-added-token controls on held-out long-context tasks for Qwen3.8-27B / Qwen4-35B-A3B."
    },
    {
      "owner": "handoffs/active/eval-tower-program.md",
      "task_text": "- [ ] **EVL-JUDGE-ELISION-AND-BEHAVIOR-GATE-1** [non-inference] Audit active LLM-as-judge prompt assembly sites for truncation/elision caps (adding boundary unit tests for assertions at start, middle, and end so elided evidence fails-closed as inconclusive) and add a paired behavioral-drift protocol (harmful-answer share + benign over-refusal alongside KLD, with same-build A/A and Q8_0 null controls) for low-bit (<=Q3) model evaluations."
    },
    {
      "owner": "handoffs/active/context-and-token-economy.md",
      "task_text": "- [ ] **CTX-INSTRUCTION-STATIC-AND-ABLATION-AUDIT-1** [non-inference] Perform a read-only static inventory of CLAUDE.md, AGENTS.md, and .claude/skills/*/SKILL.md (classifying bytes into restates-code, lint-enforceable, on-demand manual, and permanent guardrail without modifying ratified files, coordinated with AGENTFILE-INJECT-DEPLOY) and draft a pre-registered blind paired ablation protocol with opened-file traces and cache-aware token accounting."
    }
  ]
}
```
